"""Frame part of p100 (frame33 = frame24 with the diagnostics in RAM dir entry 56, the empty one: entry 58 holds a stock picture 0x4304d200, p98 / p99 saw it and stayed off); p99 (frame24 = frame23 + status words in RAM dir entry 58 words 2 / 3, callback table, live view = the first non-photo callback, format-driven rows, status printed when there is no buffer); p98 (frame23 = p95 code + diagnostics at RT only, printed on Film Edge photos; no EXIF hook (p96 / p97 hung at start-up)); p95 (frame20 = frame19 + live-view probe PXF / PXQ + Film Edge C1 text: bold amber proportional font, model line); p92 (frame19: Halation v2 = own highlight cells, photo-only route); p91 frame18; earlier p86 (frame14: p85 + design from the art effect menu (CLASSIC CHROME fix), Expired Film; earlier: frame13: p84 frame code, 16 light-leak looks from 15 regions, Fisheye k = -4 on every version) (on p74): Quartz Date (mock-up B) on Blur Top&Bottom, Film Edge (mock-up C) on Blur Left&Right,
on photos and in live view / movie; Polaroid (Frame) unchanged, and repainted when live view comes back from a design.
apply(main, com) patches both payloads in place and returns a report.  Code: frame13/fx.s (GNU as for MN10300, linked
by fx.ld at the firmware's runtime addresses)."""
import sys, struct, io, os, subprocess, hashlib
C7_SHA = 'a1ee03afab8053b31d12264a442d2892b75b78921f57c7b6da697afa2265fb04'
C8_SHA = '60270f0ba687ad6581d6afaaa38af0d666d52992acf20dd9d8bf10ea9e29db92'
S = '/path/to/workspace'
sys.path.insert(0, '/path/to/workspace/w/frame45')
import pieces as PC
B = 0x7D971020
BASE = 0x42900020                      # COMMON res0 runtime base (com offset = addr - BASE)
RES_END = 0x42900400 + 0x7ffbc0
A = S + '/bu/build2'
D = '/path/to/workspace/w/frame45'
SECT = {'.p_route': (0x450527, bytes.fromhex('cd680ef0241cdf0004')),
        '.p_hook': (0x452363, bytes.fromhex('ddbd28d4fff088')),
        '.p_cmp': (0x46204e, bytes.fromhex('f84604f84304a1c804ca1d')),
        '.p_pb': (0x44ec57, bytes.fromhex('dd972c0100f01c')),
        '.p_note': (0x49e91a, bytes.fromhex('dda9f8fafff028')),
        '.p_dbg': (0x12fb8c, bytes.fromhex('fafee8fe')),
        '.p_star': (0x436906, bytes.fromhex('cd3cebf0a4')),
        '.p_prf': (0x434a03, bytes.fromhex('fcdcd4bef17d')),
        '.p_dbg2': (0x1009a0c, bytes.fromhex('430470dd')),
        '.c2': (0x623478, None), '.c4': (0xe9cc62, None), '.c3': (0xd2006c, None), '.c5': (0xfd1714, None), '.c6': (0x1025704, None), '.c1': (0x37cf54, None), '.c0': (0x194f88, None), '.c7': (0x12fb90, None), '.c8': (0x1009a10, None)}
CAVE_END = {'.c2': 0x6237e0, '.c4': 0xe9cfe0, '.c3': 0xd20750, '.c5': 0xfd17e0, '.c6': 0x10257e0, '.c1': 0x37cfe0, '.c0': 0x194fe0, '.c7': 0x130a66, '.c8': 0x100a576}
def markers(j):
    i = 2; out = []
    while True:
        mk = j[i + 1]; L = struct.unpack_from('>H', j, i + 2)[0]; out.append(mk)
        if mk == 0xda: return out
        i += 2 + L
def jpeg(im, q=100):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, subsampling=1, optimize=False, progressive=False); return b.getvalue()
# pieces go after entry 59 in res0, except the big light-leak pictures, which go to the free tails of COMMON groups 1 .. 5
# (first fit, biggest first; every leak piece has its own {offset, size} row, so the order does not matter)
TAILS = [(0x43820a00, 0x439fffc0), (0x43a1b600, 0x43bfffc0), (0x43128a00, 0x431fffc0), (0x4320e200, 0x432fffc0), (0x43332400, 0x433fffc0)]
def place_pieces(com):
    """append every piece as a res0-style record (0x40 header + JPEG); return the PTAB rows"""
    a59, s59 = struct.unpack_from('<II', com, 0x400 + 16 * 59); addr = a59 + s59
    hdr11 = bytes(com[0x42ef0e00 - BASE:0x42ef0e00 - BASE + 0x40])
    ref = markers(bytes(com[0x4303dc00 - BASE + 0x40:0x4303dc00 - BASE + 0xc00]))      # stock-style glyph 40
    rows = []; total = 0; free = [list(t) for t in TAILS]
    enc = []
    for i, (name, kind, im) in enumerate(PC.all_pieces()):
        w, h = im.size; assert w % 16 == 0 and h % 8 == 0 and w < 65536 and h < 32768, (name, w, h)
        big = name.startswith('lk_') or name.startswith('nm_')      # p105: film-name pieces also go to the COMMON tails
        j = jpeg(im.convert('RGB'), PC.LK_Q if name.startswith('lk_') else PC.piece_q(name)); assert markers(j) == ref, name
        enc.append((name, kind, w, h, big, j, (0x40 + len(j) + 0x1ff) & ~0x1ff))
    spot = {}; res0_end = addr + sum(e[6] for e in enc if not e[4]); nm_free = False
    for i in sorted((i for i, e in enumerate(enc) if e[4]), key=lambda i: (enc[i][0].startswith('nm_'), -enc[i][6])):   # leak pieces as before, names after
        if enc[i][0].startswith('nm_') and not nm_free: free.append([res0_end, RES_END]); nm_free = True   # p105: names may also use the end of res0
        size = enc[i][6]; t = next(t for t in free if t[0] + size <= t[1]); spot[i] = (t[0], t[1]); t[0] += size
    for i, (name, kind, w, h, big, j, size) in enumerate(enc):
        if big:
            at, end = spot[i]
        else:
            at = addr; addr += size; end = RES_END
        o = at - BASE
        assert not any(com[o:o + size]) and at + size <= end, name
        hdr = bytearray(hdr11); hdr[8] = 0x20; hdr[9] = i & 0xff
        com[o:o + 0x40] = hdr; com[o + 0x40:o + 0x40 + len(j)] = j
        rows.append((at, size >> 9, w, h, 1 if kind == 'm' else 0, name)); total += size
    return rows, total, None
def geo_row(g): return [g.pbase, g.qdw, g.qpw, g.qk1, g.qk2, g.band, g.side, g.cr, g.hw, g.hp, g.hy, g.hn, g.ga, g.tx, g.ty, g.tb]
def assemble(rows, pt):
    with open(D + '/geo.inc', 'w') as f:
        for lab, g in (('GEO_ST', PC.STILL), ('GEO_LV', PC.LIVE)):
            f.write('%s:\t.short %s\n' % (lab, ','.join(str(v) for v in geo_row(g))))
    P_, adv, mw = PC.lp_pieces()
    # piece tables in the main block (the COMMON block is only reachable through the resource loader, not by CPU loads)
    LK0 = PC.LK0; P0 = rows[0][0]; at = P0; ptab = []
    for i, (a, s9, w, h, k, name) in enumerate(rows[:LK0]):
        assert a == at and not name.startswith('lk_') and s9 < 256 and w % 16 == 0 and w // 16 < 256 and h % 8 == 0 and h // 8 < 128, (i, name)
        ptab.append('%d,%d,%d' % (s9, w // 16, (h // 8) | (k << 7))); at += s9 << 9
    LKM = PC.LKM; G = LKM.NREG; lkp = []; dims = {}
    NM0 = PC.NM0; S_, KT = PC.nm_strings(); NS = PC.NM_NS; nmt = []
    for j, (a, s9, w, h, k, name) in enumerate(rows[NM0:]):
        cls = ['fe', 'po', 'fl', 'pl'][(j % 2) + 2 * (j >= 2 * NS)]
        assert name == 'nm_%s_%d' % (cls, (j % (2 * NS)) // 2) and k == 0, (j, name)
        assert h == {'fe': 72, 'po': 64, 'fl': 16, 'pl': 16}[cls], (name, h)       # PR_NM derives h from the class
        off = a - P0; assert off % 512 == 0 and 0 < off >> 9 < 65536 and 0 < s9 < 256 and w % 16 == 0 and w // 16 < 256
        nmt.append('%d,%d,%d' % (off >> 9, s9, w // 16))
    assert len(nmt) == 4 * NS and len(KT) == 69 and max(k for k in KT if k != 255) == NS - 1
    with open(D + '/nm.inc', 'w') as f:      # p107: 4-B rows {u16 offset / 512, u8 size / 512, u8 w / 16}
        f.write('\t.balign 2\nNMTAB:\n%s\nNMKT:\t.byte %s\n' % ('\n'.join('\t.short %s\n\t.byte %s,%s' % tuple(r.split(',')[:1] + r.split(',')[1:]) for r in nmt), ','.join(str(k) for k in KT)))
    for j, (a, s9, w, h, k, name) in enumerate(rows[LK0:NM0]):
        g, st, kd = j >> 2, (j >> 1) & 1, j & 1
        assert name == 'lk_%s_%s_%s' % ('st' if st == 0 else 'lv', LKM.REGIONS[g][0], 'c' if kd == 0 else 'm') and k == kd, (j, name)
        off = a - P0; assert off % 512 == 0 and 0 < off >> 9 < 65536 and 0 < s9 < 65536
        lkp.append('%d,%d' % (off >> 9, s9))
        if LKM.REGIONS[g][5] == 'fog' and kd == 0: assert (w, h) == (16, 8), name; continue      # dummy colour piece (never decoded)
        if LKM.REGIONS[g][5] == 'fog': dims[(g, st)] = (w, h); continue
        assert dims.setdefault((g, st), (w, h)) == (w, h), name
    assert len(lkp) == 4 * G
    with open(D + '/lkp.inc', 'w') as f:
        f.write('LKP:\t.short %s\n' % ','.join(lkp))
    with open(D + '/lkdim.inc', 'w') as f:
        f.write('LKDIM:\t.short %s\n' % ','.join('%d,%d,%d,%d' % (dims[(g, 0)] + dims[(g, 1)]) for g in range(G)))
    with open(D + '/ptab.inc', 'w') as f:
        f.write('PTAB:\t.byte %s\n' % ','.join(ptab))
    with open(D + '/lpc.inc', 'w') as f:
        f.write('\t.set PIECE0, 0x%08x\n\t.set LK_N, %d\n\t.set EX_N, %d\n' % (P0, LKM.N, LKM.EX_N))
        f.write('\t.set LK0, %d\n\t.set NM0, %d\n\t.set NM_NS, %d\n\t.set NMLV0, %d\n\t.set LP0, %d\n' % (PC.LK0, PC.NM0, PC.NM_NS, PC.NM0 + 2 * PC.NM_NS, PC.LP0))
        for k, v in dict(LP_MODEL_W=mw, LP_CELL=PC.LP_CELL, LP_BLOCK=PC.LP_BLOCK, LP_LINE=PC.LP_LINE, LP_DIVGAP=PC.LP_DIVGAP, LP_MODEL=16, LP_DIV=17).items():
            f.write('\t.set %s, %d\n' % (k, v))
    assert LKM.N == 16 and len(LKM.LOOKS) == LKM.N + LKM.EX_N and all(len(r) in (1, 2) and all(g < G for g in r) for _, r, _, _ in LKM.LOOKS)
    with open(D + '/lkd.inc', 'w') as f:
        f.write('LKREG:\t.byte %s\n' % ','.join('%d,%d,%d,%d' % (fw & 255, fh & 255, px, py) for _, fw, fh, px, py, _ in LKM.REGIONS))
        f.write('LKLOOK:\t.byte %s\n' % ','.join('%d,%d,%d,%d' % (r[0], r[1] if len(r) > 1 else 255, mf, cf) for _, r, mf, cf in LKM.LOOKS))
        f.write('\t.balign 4\nLKCOL:\t.long %s\n' % ','.join('0x%08x' % v for v in LKM.LKCOL))
    with open(D + '/lpd.inc', 'w') as f:
        f.write('GEO_LP:\t.short %d\nLPADV:\t.byte %s\n' % (PC.LP0, ','.join(str(a) for a in adv)))
    with open(D + '/fadv.inc', 'w') as f:
        f.write(PC.fadv_inc())
    import hal
    with open(D + '/hal.inc', 'w') as f:
        f.write(hal.inc())
    os.chdir(D)
    subprocess.run([A + '/gas/as-new', 'fx.s', '-o', 'fx.o'], check=True)
    subprocess.run([A + '/ld/ld-new', '-T', 'fx.ld', 'fx.o', '-o', 'fx.elf', '--no-warn-rwx-segments'], check=True)
    out = {}
    for sec in SECT:
        subprocess.run([A + '/binutils/objcopy', '-O', 'binary', '--only-section=' + sec, 'fx.elf', sec[1:] + '.bin'], check=True)
        out[sec] = open(sec[1:] + '.bin', 'rb').read()
    syms = {}
    for line in subprocess.run([A + '/binutils/nm-new', 'fx.elf'], capture_output=True, text=True).stdout.split('\n'):
        p = line.split()
        if len(p) == 3: syms[p[2]] = int(p[0], 16)
    dis = subprocess.run([A + '/binutils/objdump', '-d', 'fx.elf'], capture_output=True, text=True).stdout
    open('fx.dis', 'w').write(dis)
    return out, syms
LAST_ROWS = LAST_PT = None
def apply(m, com):
    global LAST_ROWS, LAST_PT
    rows, total, pt = place_pieces(com); LAST_ROWS, LAST_PT = rows, pt
    code, syms = assemble(rows, pt)
    rep = {'pieces': len(rows), 'piece_bytes': total, 'res0_end': hex(max(r[0] + (r[1] << 9) for r in rows if r[5][:3] not in ('lk_', 'nm_'))),
           'tail_end': hex(max(r[0] + (r[1] << 9) for r in rows if r[5][:3] in ('lk_', 'nm_')))}
    assert hashlib.sha256(bytes(m[0x12fb8c:0x130a66])).hexdigest() == C7_SHA, 'debug dump 0x12fb8c is not stock'
    assert hashlib.sha256(bytes(m[0x1009a0c:0x100a579])).hexdigest() == C8_SHA, 'debug dump 0x1009a0c is not stock'
    for sec, (off, old) in SECT.items():
        b = code[sec]
        if old is not None:
            assert len(b) == len(old) and bytes(m[off:off + len(old)]) == old, sec
        else:
            if sec in ('.c7', '.c8'):      # body of the debug dump 0x12fb8c (only run when (0x606eb4e8) bit 0; entry patched to return)
                assert off + len(b) <= CAVE_END[sec], sec
            else:
                assert off + len(b) <= CAVE_END[sec] and all(x == 0xff for x in m[off:CAVE_END[sec]]), sec
        m[off:off + len(b)] = b; rep[sec] = (hex(off), len(b), 'free after: %d' % ((CAVE_END[sec] - off - len(b)) if old is None else 0))
    rep['syms'] = syms
    rep['c3_end'] = 0xd2006c + len(code['.c3'])
    return rep
