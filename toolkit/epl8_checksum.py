#!/usr/bin/env python3
"""Verify or repair the checksums of an Olympus E-PL8 firmware image.

  epl8_checksum.py verify FW.BIN            print stored / computed checksum word of every block (exit 1 if bad)
  epl8_checksum.py fix FW.BIN -o OUT.BIN    recompute the checksum word of every block and write OUT.BIN

Algorithm: sum of all little-endian 32-bit words of header + DECODED payload + trailer must be 0 mod 2**32;
the correcting word is trailer[28:32] (header[28:32] is 0).  `fix` only repairs the sums - it does not
make an edited image safe to flash.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from epl8fw import container


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify")
    v.add_argument("image")
    f = sub.add_parser("fix")
    f.add_argument("image")
    f.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    data = open(a.image, "rb").read()
    blocks = container.parse(data, verify=False)
    bad = 0
    for b in blocks:
        d = b.describe()
        print("block %d kind %s @0x%x size %d  stored %s computed %s  %s" % (
            b.index, d["kind"], b.offset, d["payload_size"], d["stored_checksum"], d["computed_checksum"],
            "OK" if d["checksum_ok"] else "BAD"))
        bad += 0 if d["checksum_ok"] else 1
    print("image size %d  sha256 %s" % (len(data), container.sha256(data)))
    if a.cmd == "verify":
        sys.exit(1 if bad else 0)
    if os.path.abspath(a.out) == os.path.abspath(a.image):
        sys.exit("refusing to overwrite the input; choose another -o")
    for b in blocks:
        b.recompute_checksum()
    out = container.build(blocks)
    container.parse(out)                      # re-validates every block
    open(a.out, "wb").write(out)
    print("wrote %s (%d bytes, %d block checksum(s) were wrong)  sha256 %s" % (a.out, len(out), bad, container.sha256(out)))


if __name__ == "__main__":
    main()
