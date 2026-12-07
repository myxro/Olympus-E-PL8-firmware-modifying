#!/usr/bin/env python3
"""Unpack / repack the Olympus E-PL8 firmware container.

  epl8_unpack.py unpack FW.BIN OUTDIR            decode the 3 blocks to OUTDIR/block<N>_<kind>.bin + manifest.json
  epl8_unpack.py repack FW.BIN OUTDIR OUT.BIN    re-scramble the (edited, same-size) decoded blocks from OUTDIR
                                                 into a copy of FW.BIN, recompute the checksums, write OUT.BIN
  epl8_unpack.py sd OUT.BIN SDDIR                copy OUT.BIN to SDDIR/DCOLYMP/E1269999.BIN (SD-card update route)

Blocks: 0 = main program (kind 0x100), 1 = OSD (0x101), 2 = common resources (0x106).
Update route (camera-proven): SD root /DCOLYMP/E1269999.BIN, hold OK while switching the camera on.
Nothing here proves that an edited image boots.  Keep the stock restore card.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from epl8fw import container


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("unpack")
    u.add_argument("image")
    u.add_argument("outdir")
    r = sub.add_parser("repack")
    r.add_argument("image")
    r.add_argument("outdir")
    r.add_argument("out")
    s = sub.add_parser("sd")
    s.add_argument("image")
    s.add_argument("sddir")
    a = ap.parse_args()

    if a.cmd == "sd":
        data = open(a.image, "rb").read()
        container.parse(data)
        print(container.make_sd_package(data, a.sddir))
        return
    data = open(a.image, "rb").read()
    blocks = container.parse(data)
    names = ["block%d_%04x.bin" % (b.index, b.kind) for b in blocks]
    if a.cmd == "unpack":
        if os.path.isdir(a.outdir) and os.listdir(a.outdir):
            sys.exit("output directory %s is not empty" % a.outdir)
        os.makedirs(a.outdir, exist_ok=True)
        man = dict(source=os.path.basename(a.image), size=len(data), sha256=container.sha256(data), blocks=[])
        for b, n in zip(blocks, names):
            open(os.path.join(a.outdir, n), "wb").write(b.payload)
            d = b.describe()
            d.update(file=n, header_hex=b.header.hex(), trailer_hex=b.trailer.hex())
            man["blocks"].append(d)
        json.dump(man, open(os.path.join(a.outdir, "manifest.json"), "w"), indent=1)
        print("unpacked %d blocks to %s" % (len(blocks), a.outdir))
        for d in man["blocks"]:
            print("  %s  %s  %d B  @0x%s" % (d["file"], d["role"], d["payload_size"], d["payload_address"][2:]))
        return
    # repack
    if os.path.abspath(a.out) == os.path.abspath(a.image):
        sys.exit("refusing to overwrite the input image")
    changed = []
    for b, n in zip(blocks, names):
        p = os.path.join(a.outdir, n)
        new = open(p, "rb").read()
        if new != bytes(b.payload):
            b.set_payload(new)                    # same size required; repairs the checksum
            changed.append(b.index)
    out = container.build(blocks)
    container.parse(out)
    open(a.out, "wb").write(out)
    print("repacked; changed blocks: %s; size %d (%s); sha256 %s" % (
        changed or "none", len(out), "unchanged" if len(out) == len(data) else "DIFFERENT", container.sha256(out)))


if __name__ == "__main__":
    main()
