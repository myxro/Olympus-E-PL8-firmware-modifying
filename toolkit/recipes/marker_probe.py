#!/usr/bin/env python3
"""Marker probe (built offline, NEVER flashed): find out which resources draw the live-view indicator
"ART n  I" / "Effect Off".  Flash it, look at the live view with an art filter selected, and note which marker
text / block shows up where.  Changes ONLY same-size data:

  * same-length marker texts in strings 545 / 1827 ("ART"), 2151 ("Art Effect Off" / "Efect Artistic Inactiv"),
    614 / 1009 / 2159 ("Effect"), and six "Off" strings (191, 329, 907, 1180, 1503, 1753) of English (res 8) and
    Romanian (res 26); each marker starts with E (English) / R (Romanian) or a letter a-f so a photo identifies the string
  * boxed-numeral symbols A010 / A011 / A012  -> plain filled boxes with 1 / 2 / 3 bars cut out
  * digit-like bitmaps 135, 735, 2044, 1558, 1038, 675 -> solid blocks of their dominant palette index

usage:  python3 recipes/marker_probe.py STOCK.BIN OUT.BIN
The probe plan comes from the earlier session; the indices are candidates, not verified drivers of the indicator.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from epl8fw.image import Firmware

MARK = {
    8: {545: "E45", 1827: "E27", 2151: "E2151-FX-OFF-X", 614: "E614fx", 1009: "E009fx", 2159: "E159fx",
        191: "a91", 329: "b29", 907: "c07", 1180: "d80", 1503: "e03", 1753: "f53"},
    26: {545: "R45", 1827: "R27", 2151: "R2151-EFECT-OFF-XXXXX", 614: "R614x", 1009: "R009x", 2159: "R159x",
         191: "rA191__", 329: "B29", 907: "rC907__", 1180: "rD180__", 1503: "rE503__", 1753: "F53"},
}
DIGIT_BITMAPS = (135, 735, 2044, 1558, 1038, 675)


def fit(text, n):
    return (text + "_" * n)[:n]


def box(kind, w=44, h=32):
    a = [[0] * w for _ in range(h)]
    for y in range(4, 28):
        for x in range(6, 38):
            a[y][x] = 3
    holes = {1: [(8, 24, 20, 24)], 2: [(14, 18, 10, 34)], 3: [(8, 24, 10, 14), (8, 24, 30, 34)]}[kind]
    for y0, y1, x0, x1 in holes:
        for y in range(y0, y1):
            for x in range(x0, x1):
                a[y][x] = 0
    return bytes(v for row in a for v in row)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    fw = Firmware.load(sys.argv[1])
    o = fw.osd
    for res, marks in MARK.items():
        t = o.table(res)
        edits = {}
        for idx, text in marks.items():
            edits[idx] = fit(text, len(t.strings[idx]))
        ok, delta, _ = t.apply(edits)
        assert ok and delta == 0, (res, delta)
    for code, kind in ((0x10, 1), (0x11, 2), (0x12, 3)):
        d, _ = o.symbol(code)
        assert (d["width"], d["height"]) == (44, 32)
        o.replace_symbol(code, box(kind))
    for i in DIGIT_BITMAPS:
        px, d = o.decode_bitmap(i)
        dom = Counter(v for v in px if v).most_common(1)[0][0]
        o.replace_bitmap(i, bytes([dom]) * (d["width"] * d["height"]))
    out = fw.build()
    open(sys.argv[2], "wb").write(out)
    print("wrote %s; %d bytes of the OSD payload changed" % (sys.argv[2], sum(e - s for s, e in o.diff_spans(merge_gap=0))))


if __name__ == "__main__":
    main()
