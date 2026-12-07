#!/usr/bin/env python3
"""Read-only inspection of an Olympus E-PL8 firmware image (nothing is ever written to FW.BIN).

  epl8_inspect.py info    FW.BIN
  epl8_inspect.py dir     FW.BIN                         OSD resource directory
  epl8_inspect.py palettes FW.BIN [--show N]
  epl8_inspect.py bitmap  FW.BIN ID [--ascii] [--png OUT.png] [--palette N]
  epl8_inspect.py export  FW.BIN OUTDIR [--ids 100-200,551] [--palette N] [--sheet]     (PNG needs Pillow)
  epl8_inspect.py symbols FW.BIN [--code A034] [--ascii] [--sheet OUT.png]
  epl8_inspect.py strings FW.BIN [--res 8] [--index 67,68] [--grep TEXT] [--limit 50]
  epl8_inspect.py find    FW.BIN TEXT                    TEXT in every language table + main/common blocks (UTF-16LE and ASCII)
  epl8_inspect.py art     FW.BIN                         Art-filter names / ARTn labels / bitmap families (English + Romanian)
  epl8_inspect.py diff    A.BIN B.BIN                    block-level and OSD-level differences
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from epl8fw import container, fuji, images, osd as osdmod
from epl8fw.image import Firmware

EN, RO = 8, 26


def parse_ids(spec, limit):
    if not spec:
        return list(range(limit))
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a, 0), int(b, 0) + 1))
        else:
            out.append(int(part, 0))
    return [i for i in out if 0 <= i < limit]


def pal(fw, n):
    if n is None:
        return None
    p = fw.osd.palettes()
    if not 0 <= n < len(p):
        sys.exit("palette %d out of range (0..%d)" % (n, len(p) - 1))
    return p[n]["entries"]


def cmd_info(a):
    data = open(a.image, "rb").read()
    fw = Firmware(data)
    print("file %s  %d bytes  sha256 %s%s" % (a.image, len(data), container.sha256(data),
                                                "  (= stock 1.1.0)" if fw.is_stock else ""))
    for b in fw.blocks:
        d = b.describe()
        print(" block %d  kind %s  %-44s @0x%07x  header-addr %s  payload %d B  checksum %s" % (
            b.index, d["kind"], d["role"], b.offset, d["header_address"], d["payload_size"],
            "OK" if d["checksum_ok"] else "BAD"))
    o = fw.osd
    print("OSD: %d resources, %d bitmap slots, %d symbols" % (len(o.resources), o.bitmap_count, o.symbol_count))
    kinds = {}
    for i in range(o.bitmap_count):
        k = o.descriptor(i)["kind"]
        kinds[k] = kinds.get(k, 0) + 1
    print("bitmap kinds:", kinds)
    print("string tables:", len(o.string_resources()), " English res %d / Romanian res %d" % (EN, RO))
    print("palettes in main block:", len(o.palettes()))


def cmd_dir(a):
    fw = Firmware.load(a.image)
    print("res  address     offset     size")
    for i, r in sorted(fw.osd.resources.items()):
        kind = "bitmap bank" if i in (0, 69) else ("strings" if i < 35 else "font")
        print("%3d  0x%08x  0x%07x  %9d  %s" % (i, r["address"], r["offset"], r["size"], kind))


def cmd_palettes(a):
    fw = Firmware.load(a.image)
    for p in fw.osd.palettes():
        if a.show is not None and p["index"] != a.show:
            continue
        print("palette %2d  main+0x%x (runtime 0x%08x)  populated %d" % (p["index"], p["offset"], p["address"], p["populated"]))
        if a.show is not None:
            for i, v in enumerate(p["entries"]):
                if v != 0x01010101:
                    print("   %3d  %08x" % (i, v))


def cmd_bitmap(a):
    fw = Firmware.load(a.image)
    d = fw.osd.descriptor(a.id)
    print({k: (hex(v) if isinstance(v, int) and k in ("descriptor", "payload", "payload_offset", "descriptor_offset") else v) for k, v in d.items()})
    if d["kind"] != "rle":
        return
    px, d = fw.osd.decode_bitmap(a.id)
    print("decoded %dx%d mode %d, stream %d B at OSD+0x%x, distinct indices %s" % (
        d["width"], d["height"], d["mode"], d["encoded_bytes"], d["payload_offset"], sorted(set(px))))
    if a.ascii:
        print(images.ascii_preview(px, d["width"], d["height"]))
    if a.png:
        images.indices_to_png(px, d["width"], d["height"], pal(fw, a.palette), a.png, raw=a.palette is None)
        print("wrote", a.png)


def cmd_export(a):
    fw = Firmware.load(a.image)
    os.makedirs(a.outdir, exist_ok=True)
    pl = pal(fw, a.palette)
    sheet, n = [], 0
    for i in parse_ids(a.ids, fw.osd.bitmap_count):
        d = fw.osd.descriptor(i)
        if d["kind"] != "rle":
            continue
        px, d = fw.osd.decode_bitmap(i)
        images.indices_to_png(px, d["width"], d["height"], pl, os.path.join(a.outdir, "bmp_%04d.png" % i), raw=pl is None)
        n += 1
        if a.sheet:
            from PIL import Image
            tmp = Image.new("RGBA", (d["width"], d["height"]))
            lut = [osdmod.argb_to_rgba(v) for v in (pl or [0xFF000000 | (k * 0x010101) for k in range(256)])]
            tmp.putdata([lut[v] for v in px])
            sheet.append((i, tmp))
    print("exported %d bitmaps to %s" % (n, a.outdir))
    if a.sheet and sheet:
        images.contact_sheet(sheet, os.path.join(a.outdir, "sheet.png"))
        print("contact sheet:", os.path.join(a.outdir, "sheet.png"))


def cmd_symbols(a):
    fw = Firmware.load(a.image)
    o = fw.osd
    n = o.symbol_count
    items = []
    for i in range(n):
        d, px = o.symbol(i)
        if a.code and d["code"] != a.code.upper():
            continue
        print("%s  %2dx%-2d mode %d  stream %4d B @OSD+0x%x" % (d["code"], d["width"], d["height"], d["mode"], d["encoded_bytes"], d["payload_offset"]))
        if a.ascii:
            print(images.ascii_preview(px, d["width"], d["height"], symbol=True))
        if a.sheet:
            from PIL import Image
            im = Image.new("RGBA", (d["width"], d["height"]))
            lv = {0: (0, 0, 0, 0), 3: (255, 255, 255, 255), 2: (255, 255, 255, 170), 1: (255, 255, 255, 85)}
            im.putdata([lv[v] for v in px])
            items.append((d["code"], im))
    if a.sheet and items:
        images.contact_sheet(items, a.sheet, cols=16, cell=(72, 56))
        print("wrote", a.sheet)


def cmd_strings(a):
    fw = Firmware.load(a.image)
    t = fw.osd.table(a.res)
    print("res %d: %d strings, run capacity %d B, used %d B, packed %s" % (a.res, t.count, t.capacity, t.used, t.is_packed()))
    idx = [int(x, 0) for x in a.index.split(",")] if a.index else range(t.count)
    shown = 0
    for i in idx:
        s = t.strings[i]
        if a.grep and a.grep.lower() not in s.lower():
            continue
        print("%5d  @pool+0x%05x  %r" % (i, t.ptrs[i], s))
        shown += 1
        if shown >= a.limit:
            print("... (use --limit)")
            break


def cmd_find(a):
    fw = Firmware.load(a.image)
    needle = a.text
    print("== string tables (every language) ==")
    hits = 0
    for res in fw.osd.string_resources():
        t = fw.osd.table(res)
        for i, s in enumerate(t.strings):
            if needle.lower() in s.lower():
                print("res %2d idx %5d  %r" % (res, i, s))
                hits += 1
                if hits > a.limit:
                    print("... truncated")
                    break
        if hits > a.limit:
            break
    for blk, base, name in ((fw.main, osdmod.MAIN_BASE, "main"), (fw.common, 0x42900020, "common")):
        if blk is None:
            continue
        data = bytes(blk.payload)
        for enc, pat in (("utf-16le", needle.encode("utf-16le")), ("ascii", needle.encode("ascii", "ignore"))):
            pos = data.find(pat)
            n = 0
            while pos >= 0 and n < 20:
                print("%s block %s @decoded 0x%07x (runtime 0x%08x)" % (name, enc, pos, base + pos))
                pos = data.find(pat, pos + 1)
                n += 1


def cmd_art(a):
    fw = Firmware.load(a.image)
    o = fw.osd
    en, ro = o.table(EN), o.table(RO)
    print("slot  stock filter       English                 Romanian")
    for n, (stock, plain, idxs, new) in enumerate(fuji.LOOKS, 1):
        print("ART%-2d %-17s %-22r %r   [indices %s]" % (n, stock, en.strings[plain], ro.strings[plain], idxs))
    print("\nARTn label strings (res 8):")
    print("  LABELS_A", [(i, en.strings[i]) for i in fuji.LABELS_A])
    print("  LABELS_B", [(i, en.strings[i]) for i in fuji.LABELS_B])
    print("\nbitmap families (ART1..ART14 -> bitmap id):")
    for fam, ids in fuji.ART_BITMAPS.items():
        print("  %-24s %s" % (fam, ids))
    print("art symbols (@A0xx@):", ["A%03X" % s for s in fuji.ART_SYMBOLS])


def cmd_diff(a):
    A, B = Firmware(open(a.a, "rb").read()), Firmware(open(a.b, "rb").read())
    print("sizes %d / %d" % (len(A.original), len(B.original)))
    for x, y in zip(A.blocks, B.blocks):
        same = bytes(x.payload) == bytes(y.payload)
        print("block %d kind 0x%x: %s" % (x.index, x.kind, "identical" if same else "DIFFERENT"))
        if same:
            continue
        pa, pb = bytes(x.payload), bytes(y.payload)
        sp = osdmod.spans(pa, pb)
        print("   %d changed span(s) (gaps < 32 B merged), %d bytes inside them; first 12:" % (len(sp), sum(e - s_ for s_, e in sp)))
        for s_, e in sp[:12]:
            print("     0x%07x .. 0x%07x (%d B)" % (s_, e, e - s_))
        if x.kind == 0x101:                       # attribute spans to bitmaps / symbols / string tables
            names = A.osd.resource_map()
            touched = {}
            for s_, e in sp:
                for (lo, hi), nm in names.items():
                    if s_ < hi and e > lo:
                        touched[nm] = touched.get(nm, 0) + 1
            print("   touched resources: %d" % len(touched))
            for nm in sorted(touched)[:60]:
                print("      ", nm)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *args):
        p = sub.add_parser(name)
        p.add_argument("image")
        p.set_defaults(fn=fn)
        return p
    add("info", cmd_info)
    add("dir", cmd_dir)
    p = add("palettes", cmd_palettes)
    p.add_argument("--show", type=int)
    p = add("bitmap", cmd_bitmap)
    p.add_argument("id", type=lambda x: int(x, 0))
    p.add_argument("--ascii", action="store_true")
    p.add_argument("--png")
    p.add_argument("--palette", type=int)
    p = add("export", cmd_export)
    p.add_argument("outdir")
    p.add_argument("--ids")
    p.add_argument("--palette", type=int)
    p.add_argument("--sheet", action="store_true")
    p = add("symbols", cmd_symbols)
    p.add_argument("--code")
    p.add_argument("--ascii", action="store_true")
    p.add_argument("--sheet")
    p = add("strings", cmd_strings)
    p.add_argument("--res", type=int, default=EN)
    p.add_argument("--index")
    p.add_argument("--grep")
    p.add_argument("--limit", type=int, default=50)
    p = add("find", cmd_find)
    p.add_argument("text")
    p.add_argument("--limit", type=int, default=60)
    add("art", cmd_art)
    p = sub.add_parser("diff")
    p.add_argument("a")
    p.add_argument("b")
    p.set_defaults(fn=cmd_diff)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
