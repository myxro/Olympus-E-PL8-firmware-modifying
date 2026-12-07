#!/usr/bin/env python3
"""Patch the OSD block (kind 0x101) of an Olympus E-PL8 1.1.0 firmware image and write a new image.

Every command reads FW.BIN, never modifies it, writes OUT.BIN (-o), fixes the OSD block checksum, and
refuses to write unless the rebuilt image re-parses with all checksums valid and blocks 0x100 / 0x106 are
byte-identical to the input.  Add --sd-dir DIR to also create DIR/DCOLYMP/E1269999.BIN (SD-card route).

  epl8_patch.py strings      FW.BIN -o OUT.BIN --res 8 --set 67=PROVIA --set 68=VELVIA   [--keep-tokens]
  epl8_patch.py rename-fuji  FW.BIN -o OUT.BIN [--groups names,labels_a,labels_b] [--langs 8,26]
  epl8_patch.py bitmap       FW.BIN -o OUT.BIN --id 1188 --png icon.png [--palette N] [--allowed 4,5,6] [--row-runs]
  epl8_patch.py symbol       FW.BIN -o OUT.BIN --code A034 --png glyph.png
  epl8_patch.py batch        FW.BIN -o OUT.BIN recipe.json

recipe.json = list of operations, e.g.
  [{"op":"rename-fuji"},
   {"op":"strings","res":8,"set":{"67":"PROVIA"},"keep_tokens":false},
   {"op":"bitmap","id":1188,"png":"badge.png"},
   {"op":"symbol","code":"A034","png":"glyph.png"}]

Size rules (hard limits of the format, not of this tool):
  * a string table is one packed run; the run may not grow beyond its resource (capacity = p0-8 bytes) -
    longer text in one place needs shorter text elsewhere; a language that does not fit is left stock;
  * a bitmap / symbol stream must re-encode into its ORIGINAL extent (descriptor is not edited).
Nothing here proves that an edited image boots on the camera; read HANDOFF.md before flashing.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from epl8fw import container, fuji, images
from epl8fw.image import Firmware
from epl8fw.strings import swap_core


# ---------------------------------------------------------------------------------------------------
def op_strings(fw, res, sets, keep_tokens=False):
    """sets: {index: text}; res: int or 'all'.  Returns a list of report lines."""
    targets = fw.osd.string_resources() if res == "all" else [int(res)]
    rep = []
    for r in targets:
        t = fw.osd.table(r)
        edits = {}
        for i, text in sets.items():
            i = int(i)
            edits[i] = swap_core(t.strings[i], text) if keep_tokens else text
        ok, delta, free = t.apply(edits)
        rep.append("res %2d: %d edit(s) %s (delta %+d B, free after %d B)" % (
            r, len(edits), "applied" if ok else "SKIPPED - does not fit", delta, free))
    return rep


def fuji_edits(t, groups):
    st = t.strings
    e = {}
    if "names" in groups:
        for _stock, _plain, idxs, new in fuji.LOOKS:
            for i in idxs:
                e[i] = swap_core(st[i], new)
    for key, idx in (("labels_a", fuji.LABELS_A), ("labels_b", fuji.LABELS_B)):
        if key in groups:
            for n, i in enumerate(idx, 1):
                if st[i] != "ART%d" % n:
                    raise ValueError("res %d string %d is %r, expected ART%d" % (t.res, i, st[i], n))
                e[i] = fuji.SHORT_NAMES[n - 1]
    return e


def op_rename_fuji(fw, groups=("names", "labels_a", "labels_b"), langs=None):
    """Priority fitting per language: names+A+B, then names+A, then names, else the table stays stock."""
    order = [g for g in ("labels_b", "labels_a", "names") if g in groups]          # drop order
    rep, tally = [], {}
    for r in (langs or fw.osd.string_resources()):
        t = fw.osd.table(r)
        chosen, tag, shortfall = None, "stock", 0
        trial = list(groups)
        while trial:
            try:
                e = fuji_edits(t, trial)
            except ValueError as err:
                raise SystemExit("rename-fuji: %s\nThe image looks already renamed (or is not stock 1.1.0). "
                                 "Run rename-fuji on the stock image only; apply other edits to a renamed image with "
                                 "the strings / bitmap / symbol commands." % err)
            ok, delta, free = t.apply(e)
            if ok:
                chosen, tag = e, "+".join(trial)
                break
            shortfall = -free                       # bytes missing for the smallest trial tried so far
            trial.remove(next(g for g in order if g in trial))
        tally[tag] = tally.get(tag, 0) + 1
        rep.append("res %2d: %s%s" % (r, tag, "" if chosen else "  (names alone need %d B more than the table holds)" % shortfall))
    rep.append("summary: %s" % tally)
    return rep


def op_bitmap(fw, bid, png, palette=None, allowed=None, row_runs=False):
    px, d = fw.osd.decode_bitmap(bid)
    pl = fw.osd.palettes()[palette]["entries"] if palette is not None else None
    new = images.png_to_indices(png, d["width"], d["height"], pl, set(allowed) if allowed else None)
    r = fw.osd.replace_bitmap(bid, new, row_runs)
    chk, _ = fw.osd.decode_bitmap(bid)
    if bytes(chk) != bytes(new):
        raise SystemExit("bitmap %d: round-trip check failed" % bid)
    return ["bitmap %d %dx%d mode %d: stream %d B of %d B at OSD+0x%x, round trip OK" % (
        bid, d["width"], d["height"], d["mode"], r["used"], r["extent"], r["offset"])]


def op_symbol(fw, code, png):
    idx = int(code.upper().lstrip("A@").rstrip("@"), 16)
    d, _ = fw.osd.symbol(idx)
    new = images.png_to_indices(png, d["width"], d["height"], symbol=True)
    fw.osd.replace_symbol(idx, new)
    chk = fw.osd.symbol(idx)[1]
    if bytes(chk) != bytes(new):
        raise SystemExit("symbol %s: round-trip check failed" % code)
    return ["symbol %s %dx%d patched, round trip OK" % (d["code"], d["width"], d["height"])]


def run_ops(fw, ops):
    rep = []
    for o in ops:
        k = o["op"]
        if k == "strings":
            rep += op_strings(fw, o.get("res", 8), o["set"], o.get("keep_tokens", False))
        elif k == "rename-fuji":
            rep += op_rename_fuji(fw, tuple(o.get("groups", ("names", "labels_a", "labels_b"))), o.get("langs"))
        elif k == "bitmap":
            rep += op_bitmap(fw, int(o["id"]), o["png"], o.get("palette"), o.get("allowed"), o.get("row_runs", False))
        elif k == "symbol":
            rep += op_symbol(fw, o["code"], o["png"])
        else:
            raise SystemExit("unknown op %r" % k)
    return rep


def finish(fw, out, sd_dir, report):
    for line in report:
        print(line)
    spans = fw.osd.diff_spans()
    nbytes = sum(e - s for s, e in spans)
    new = fw.build()
    open(out, "wb").write(new)
    print("OSD payload: %d changed span(s), %d bytes; blocks 0x100 / 0x106 untouched; all checksums valid" % (len(spans), nbytes))
    print("wrote %s  (%d bytes)  sha256 %s" % (out, len(new), container.sha256(new)))
    if sd_dir:
        print("SD package:", container.make_sd_package(new, sd_dir))
    print("REMINDER: keep a stock restore card.  Update route: DCOLYMP/E1269999.BIN, hold OK while switching on.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name):
        p = sub.add_parser(name)
        p.add_argument("image")
        p.add_argument("-o", "--out", required=True)
        p.add_argument("--sd-dir")
        return p
    p = add("strings")
    p.add_argument("--res", default="8", help="string table resource 1..34, or 'all' (English 8, Romanian 26)")
    p.add_argument("--set", action="append", required=True, metavar="IDX=TEXT")
    p.add_argument("--keep-tokens", action="store_true", help="keep leading @A0xx@ / 'N. ' and trailing @A0xx@ tokens")
    p = add("rename-fuji")
    p.add_argument("--groups", default="names,labels_a,labels_b")
    p.add_argument("--langs", help="comma list of string resources (default: all 34)")
    p = add("bitmap")
    p.add_argument("--id", type=lambda x: int(x, 0), required=True)
    p.add_argument("--png", required=True)
    p.add_argument("--palette", type=int)
    p.add_argument("--allowed", help="comma list of palette indices an RGBA PNG may use")
    p.add_argument("--row-runs", action="store_true", help="encode runs per row instead of the (camera-proven) linear runs")
    p = add("symbol")
    p.add_argument("--code", required=True)
    p.add_argument("--png", required=True)
    p = add("batch")
    p.add_argument("recipe")
    a = ap.parse_args()

    if os.path.abspath(a.out) == os.path.abspath(a.image):
        sys.exit("refusing to overwrite the input image")
    fw = Firmware.load(a.image)
    if not fw.is_stock:
        print("note: input is not the stock 1.1.0 image (sha256 differs); bank base checks passed.", file=sys.stderr)
    if a.cmd == "strings":
        sets = {}
        for s in a.set:
            k, _, v = s.partition("=")
            sets[int(k)] = v
        res = "all" if a.res == "all" else int(a.res)
        rep = op_strings(fw, res, sets, a.keep_tokens)
    elif a.cmd == "rename-fuji":
        rep = op_rename_fuji(fw, tuple(g.strip() for g in a.groups.split(",")),
                             [int(x) for x in a.langs.split(",")] if a.langs else None)
    elif a.cmd == "bitmap":
        rep = op_bitmap(fw, a.id, a.png, a.palette, [int(x) for x in a.allowed.split(",")] if a.allowed else None, a.row_runs)
    elif a.cmd == "symbol":
        rep = op_symbol(fw, a.code, a.png)
    else:
        rep = run_ops(fw, json.load(open(a.recipe)))
    finish(fw, a.out, a.sd_dir, rep)


if __name__ == "__main__":
    main()
