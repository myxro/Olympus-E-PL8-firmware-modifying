#!/usr/bin/env python3
"""epl8_delta - make / apply a firmware patch that contains no Olympus code.

The patch works on the three decoded blocks (main 0x100, OSD 0x101, common resources 0x106).  Every changed span of a
modified block is stored as a list of operations: COPY (bytes taken from the *stock* block, at a given offset) or ADD
(new bytes written by this project).  Bytes that exist in the official firmware are therefore never stored in the
patch - the user's own copy of OLY_E_126_1100_0000_0000.BIN supplies them.

  epl8_delta.py make  STOCK.BIN MODDED.BIN out.epl8patch     (developer side)
  epl8_delta.py apply STOCK.BIN in.epl8patch OUT.BIN [--sd DIR] (user side; checks both SHA-256 values)
  epl8_delta.py info  in.epl8patch

File format (lzma-compressed): magic b'EPL8DLT1', u32 header length, JSON header {stock_sha, out_sha, blocks: [...]},
then the op stream per block: u32 span count, per span u32 target offset, u32 op count, ops (u8 kind, u32 a, u32 b):
kind 0 COPY a = stock offset, b = length; kind 1 ADD a = length, followed by the bytes.
"""
import hashlib, json, lzma, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'toolkit'))
from epl8fw import container                                     # noqa: E402

MAGIC = b'EPL8DLT1'
MINCOPY = 24          # shortest run worth a COPY op
WINDOW = 1 << 19      # search window around the span (string tables move inside their own resource)
GAP = 64              # equal bytes shorter than this between two changes are kept inside one span


def sha(b): return hashlib.sha256(b).hexdigest()


def spans(p, q):
    """changed spans of q against p (same length), merged when closer than GAP"""
    import numpy as np
    d = np.flatnonzero(np.frombuffer(p, np.uint8) != np.frombuffer(q, np.uint8))
    out = []
    if not len(d): return out
    s = e = int(d[0])
    for i in d[1:]:
        i = int(i)
        if i - e > GAP: out.append((s, e + 1)); s = i
        e = i
    out.append((s, e + 1)); return out


def encode_span(stock, tgt, t0, t1):
    lo, hi = max(0, t0 - WINDOW), min(len(stock), t1 + WINDOW)
    idx = {}
    for o in range(lo, hi - 8, 2):
        idx.setdefault(stock[o:o + 8], o)
    ops = []; lit = bytearray(); t = t0
    while t < t1:
        best = (0, 0)
        key = tgt[t:t + 8]
        o = idx.get(key) if len(key) == 8 else None
        for cand in ((o,) if o is not None else ()) + ((t,) if stock[t:t + 8] == key else ()):
            n = 0
            while t + n < t1 and cand + n < len(stock) and stock[cand + n] == tgt[t + n]: n += 1
            if n > best[1]: best = (cand, n)
        if best[1] >= MINCOPY:
            if lit: ops.append((1, bytes(lit))); lit = bytearray()
            ops.append((0, best[0], best[1])); t += best[1]
        else:
            lit.append(tgt[t]); t += 1
    if lit: ops.append((1, bytes(lit)))
    return ops


def make(stock_path, mod_path, out_path):
    a = open(stock_path, 'rb').read(); b = open(mod_path, 'rb').read()
    A = container.parse(a); B = container.parse(b)
    head = {'stock_sha': sha(a), 'out_sha': sha(b), 'blocks': []}; body = bytearray(); stats = []
    for x, y in zip(A, B):
        p, q = bytes(x.payload), bytes(y.payload)
        assert x.kind == y.kind and len(p) == len(q)
        sp = spans(p, q); body += struct.pack('<I', len(sp)); cp = ad = 0
        for t0, t1 in sp:
            ops = encode_span(p, q, t0, t1)
            body += struct.pack('<II', t0, len(ops))
            for op in ops:
                if op[0] == 0: body += struct.pack('<BII', 0, op[1], op[2]); cp += op[2]
                else: body += struct.pack('<BII', 1, len(op[1]), 0) + op[1]; ad += len(op[1])
        head['blocks'].append({'kind': x.kind, 'payload_sha': sha(q), 'spans': len(sp), 'copied': cp, 'added': ad})
        stats.append((hex(x.kind), len(sp), cp, ad))
    h = json.dumps(head).encode()
    open(out_path, 'wb').write(lzma.compress(MAGIC + struct.pack('<I', len(h)) + h + bytes(body), preset=9))
    for s in stats: print('block %s: %d spans, %d bytes copied from stock, %d bytes added' % s)
    print('patch', out_path, os.path.getsize(out_path), 'bytes')


def read(path):
    raw = lzma.decompress(open(path, 'rb').read())
    assert raw[:8] == MAGIC, 'not an epl8 patch'
    n = struct.unpack_from('<I', raw, 8)[0]
    return json.loads(raw[12:12 + n]), raw[12 + n:]


def apply(stock_path, patch_path, out_path, sd_dir=None):
    head, body = read(patch_path)
    a = open(stock_path, 'rb').read()
    if sha(a) != head['stock_sha']:
        sys.exit('input is not the official E-PL8 1.1.0 firmware (SHA-256 %s, expected %s)' % (sha(a), head['stock_sha']))
    fw = container.parse(a); pos = 0
    for blk, info in zip(fw, head['blocks']):
        stock = bytes(blk.payload); out = bytearray(stock)
        nsp = struct.unpack_from('<I', body, pos)[0]; pos += 4
        for _ in range(nsp):
            t, nops = struct.unpack_from('<II', body, pos); pos += 8
            for _ in range(nops):
                k, x, y = struct.unpack_from('<BII', body, pos); pos += 9
                if k == 0: out[t:t + y] = stock[x:x + y]; t += y
                else: out[t:t + x] = body[pos:pos + x]; pos += x; t += x
        assert sha(bytes(out)) == info['payload_sha'], 'block %#x does not match after patching' % info['kind']
        blk.set_payload(bytes(out))
    data = container.build(fw) if hasattr(container, 'build') else container.serialize(fw)
    if sha(data) != head['out_sha']: sys.exit('result SHA-256 mismatch - nothing written')
    open(out_path, 'wb').write(data); print('wrote', out_path, head['out_sha'])
    if sd_dir:
        d = os.path.join(sd_dir, 'DCOLYMP'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'E1269999.BIN'), 'wb').write(data); print('SD layout:', os.path.join(d, 'E1269999.BIN'))


if __name__ == '__main__':
    if len(sys.argv) >= 5 and sys.argv[1] == 'make': make(*sys.argv[2:5])
    elif len(sys.argv) >= 5 and sys.argv[1] == 'apply':
        sd = sys.argv[sys.argv.index('--sd') + 1] if '--sd' in sys.argv else None
        apply(sys.argv[2], sys.argv[3], sys.argv[4], sd)
    elif len(sys.argv) == 3 and sys.argv[1] == 'info': print(json.dumps(read(sys.argv[2])[0], indent=1))
    else: sys.exit(__doc__)
