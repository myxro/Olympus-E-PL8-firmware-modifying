#!/usr/bin/env python3
"""Self-test of the epl8fw toolkit against YOUR stock firmware (OLY_E_126_1100_0000_0000.BIN, 1.1.0).

  python3 selftest.py /path/to/OLY_E_126_1100_0000_0000.BIN [--quick]

Takes ~30 s.  Writes only to a temporary directory.  Exit status 0 = all checks passed.
Checks that depend on the exact stock image (numbers of languages that fit, bitmap counts ...) are only
asserted when the file's SHA-256 equals the known stock 1.1.0 hash; otherwise they are reported as SKIP.
"""
import argparse
import os
import random
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from epl8fw import container, fuji, osd as osdmod, rle
from epl8fw.image import Firmware
from epl8fw.strings import swap_core

results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print("[%s] %s%s" % ("PASS" if ok else "FAIL", name, ("  - " + info) if info else ""))


def skip(name, why):
    print("[SKIP] %s  - %s" % (name, why))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--quick", action="store_true", help="test every 7th bitmap instead of all of them")
    a = ap.parse_args()
    t0 = time.time()
    data = open(a.image, "rb").read()
    stock = container.sha256(data) == osdmod.STOCK_BIN_SHA256
    print("image %s (%d bytes) %s" % (a.image, len(data), "= stock 1.1.0" if stock else "is NOT the stock 1.1.0 hash - stock-specific checks will be skipped"))

    # 1. container ---------------------------------------------------------------------------------
    rnd = random.Random(1)
    blob = bytes(rnd.randrange(256) for _ in range(160))
    check("scramble/descramble are inverses", container.descramble(container.scramble(blob)) == blob)
    fw = Firmware(data)
    check("3 blocks, all checksums valid", len(fw.blocks) == 3 and all(b.checksum_ok() for b in fw.blocks),
          ", ".join("0x%x" % b.kind for b in fw.blocks))
    check("rebuild without edits is byte-identical", container.build(fw.blocks) == data)
    b0 = fw.blocks[0]
    saved = b0.trailer
    b0.trailer = saved[:28] + b"\0\0\0\0"
    bad = not b0.checksum_ok()
    b0.recompute_checksum()
    check("checksum fix-up restores the stock trailer word", bad and b0.trailer == saved)

    # 2. RLE codec ---------------------------------------------------------------------------------
    ok = True
    for mode, (ib, _rb, _tb) in rle.MODES.items():
        if mode not in (1, 2, 3):
            continue
        for w, h in ((54, 54), (44, 32), (17, 5), (64, 48)):
            px = bytes(rnd.choice((0, 0, 0, 1 % (1 << ib), (1 << ib) - 1)) for _ in range(w * h))
            for rr in (False, True):
                dec = rle.decode(rle.encode(px, w, h, mode, rr), w, h)[0]
                ok &= bytes(dec) == px
    check("RLE encode/decode round trip, modes 1/2/3, linear and row runs", ok)

    # 3. OSD ---------------------------------------------------------------------------------------
    o = fw.osd
    step = 7 if a.quick else 1
    n_ok = n_bad = n_fit = n_tested = 0
    for i in range(0, o.bitmap_count, step):
        d = o.descriptor(i)
        if d["kind"] != "rle":
            continue
        try:
            px, d = o.decode_bitmap(i)
            n_ok += 1
        except Exception:
            n_bad += 1
            continue
        if i % 11 == 0:                                  # re-encode a sample, check fit + round trip
            n_tested += 1
            s = rle.fit(px, d["width"], d["height"], d["mode"], d["encoded_bytes"])
            if s is not None:
                n_fit += 1
                assert bytes(rle.decode(s, d["width"], d["height"], exact=False)[0]) == bytes(px)
    if stock and not a.quick:
        check("all 3569 RLE bitmaps decode", n_ok == 3569 and n_bad == 0, "%d ok, %d bad" % (n_ok, n_bad))
    else:
        check("RLE bitmaps decode without errors", n_bad == 0 and n_ok > 0, "%d ok, %d bad" % (n_ok, n_bad))
    print("       re-encoding the unmodified pixels fits the original extent for %d of %d sampled bitmaps" % (n_fit, n_tested))
    ns = o.symbol_count
    sym_ok = all(o.symbol(i)[1] is not None for i in range(ns))
    check("symbols decode", sym_ok and (ns == 272 or not stock), "%d symbols" % ns)
    pals = o.palettes()
    check("palettes found in the main block", len(pals) == 56 if stock else len(pals) > 0, "%d palettes" % len(pals))
    tabs = [o.table(r) for r in o.string_resources()]
    check("34 string tables, packed, 2536 strings each (stock)" if stock else "string tables parse",
          len(tabs) == 34 and all(t.is_packed() for t in tabs) and (all(t.count == 2536 for t in tabs) or not stock),
          "%d tables" % len(tabs))
    ident = all(t.plan({})[0] == t.blob for t in tabs)
    check("string table rebuild with no edits is byte-identical", ident)

    # 4. patch dry runs ----------------------------------------------------------------------------
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import epl8_patch
    fw2 = Firmware(data)
    rep = epl8_patch.op_rename_fuji(fw2)
    summary = rep[-1]
    if stock:
        check("Fuji rename fits 29 of 34 languages (27 full, 2 without ART1-10 labels)",
              "'names+labels_a+labels_b': 27" in summary and "'names+labels_a': 2" in summary and "'stock': 5" in summary, summary)
    else:
        skip("Fuji rename language count", "not the stock image")
    en = fw2.osd.table(8)
    check("English names after rename", [en.strings[l[1]] for l in fuji.LOOKS] == [l[3] for l in fuji.LOOKS])
    check("English ARTn labels after rename", [en.strings[i] for i in fuji.LABELS_A] == fuji.SHORT_NAMES)
    check("swap_core keeps symbol tokens", swap_core("@A034@Pop Art", "PROVIA") == "@A034@PROVIA" and
          swap_core("1. Pop Art", "PROVIA") == "1. PROVIA" and swap_core("Pop Art@A08E@", "PROVIA") == "PROVIA@A08E@")
    out = fw2.build()
    chk = container.parse(out)
    orig = container.parse(data)
    check("patched image re-parses, size unchanged, blocks 0x100/0x106 identical",
          len(out) == len(data) and bytes(chk[0].payload) == bytes(orig[0].payload) and bytes(chk[2].payload) == bytes(orig[2].payload))

    fw3 = Firmware(data)
    px, d = fw3.osd.decode_bitmap(1188)
    new = bytearray(px)
    for k, v in enumerate(new):
        if v == 16:
            new[k] = 5
    fw3.osd.replace_bitmap(1188, bytes(new))
    px2, _ = fw3.osd.decode_bitmap(1188)
    sp = fw3.osd.diff_spans()
    lo, hi = d["payload_offset"], d["payload_offset"] + d["encoded_bytes"]
    check("bitmap replace: round trip OK and only the original extent changed",
          bytes(px2) == bytes(new) and sp and sp[0][0] >= lo and sp[-1][1] <= hi, "spans %s extent 0x%x-0x%x" % (sp, lo, hi))
    too_big = bytes(rnd.randrange(256) for _ in range(d["width"] * d["height"]))
    try:
        fw3.osd.replace_bitmap(1188, too_big)
        check("noise bitmap is rejected (does not fit)", False)
    except osdmod.OsdError:
        check("noise bitmap is rejected (does not fit)", True)

    # 5. CLIs --------------------------------------------------------------------------------------
    here = os.path.dirname(os.path.abspath(__file__))
    with tempfile.TemporaryDirectory() as tmp:
        import subprocess
        def run(*args):
            return subprocess.run([sys.executable, "-I"] + list(args), capture_output=True, text=True, cwd=here)
        r = run("epl8_unpack.py", "unpack", a.image, os.path.join(tmp, "u"))
        r2 = run("epl8_unpack.py", "repack", a.image, os.path.join(tmp, "u"), os.path.join(tmp, "r.BIN"))
        check("unpack + repack CLI round trip is byte-identical",
              r.returncode == 0 and r2.returncode == 0 and open(os.path.join(tmp, "r.BIN"), "rb").read() == data, r2.stderr.strip()[:100])
        r = run("epl8_patch.py", "strings", a.image, "-o", os.path.join(tmp, "p.BIN"), "--res", "8", "--set", "67=PROVIA")
        r2 = run("epl8_checksum.py", "verify", os.path.join(tmp, "p.BIN"))
        check("patch CLI output verifies", r.returncode == 0 and r2.returncode == 0, r.stderr.strip()[:100])
        # corrupt one payload byte of a copy, `fix` must repair the checksum
        bad = bytearray(open(os.path.join(tmp, "p.BIN"), "rb").read())
        bad[0x1200000 + 5000] ^= 0xFF
        open(os.path.join(tmp, "bad.BIN"), "wb").write(bad)
        v = run("epl8_checksum.py", "verify", os.path.join(tmp, "bad.BIN"))
        f = run("epl8_checksum.py", "fix", os.path.join(tmp, "bad.BIN"), "-o", os.path.join(tmp, "fixed.BIN"))
        v2 = run("epl8_checksum.py", "verify", os.path.join(tmp, "fixed.BIN"))
        check("checksum CLI: corrupted image fails verify, fix repairs it", v.returncode == 1 and f.returncode == 0 and v2.returncode == 0)
        r = run("epl8_inspect.py", "diff", a.image, os.path.join(tmp, "p.BIN"))
        check("inspect diff attributes the change to string table res 8", "string table res 8" in r.stdout, "")

    ok = all(results)
    print("\n%d/%d checks passed in %.0f s" % (sum(results), len(results), time.time() - t0))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
