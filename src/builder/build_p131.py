"""p131 = p130 with the GLC entry fixed: p130 cleared d0 (the new failure flag) before saving the picture id in d2, so every piece load asked for
picture 0 instead of 60 (RAM directory entry 60) and no frame effect drew.
p130 = p129 + olive speed and holes: SPAN near-black fast path (olive mode), live-view olive recolours only the rebate (LVOR, not the
whole buffer), olive photo holes whose decode failed are drawn as black DMA fills (HOLC), GLC moved to .c8 with a failure flag.
p129 = p128 with the F_DEC retry limited to the two no-work-memory codes 0x9e01 / 0x9ec3 (p128 retried any status and hung the camera after
an olive shot: a status from the decode wait means the job may still be queued).
p128 = p127 with olive photos sharing the Film Edge photo cache entry (key 0xA3 instead of their own 0xA8: one full-size entry less
in memory during the save) and every piece decode retried after a dly_tsk wait (0x1070b) when F_LOAD / F_DEC fails (p126 / p127 olive
photos lost 3 / 1 of 44 hole decodes: the decoder work-pool request 0x43fa74 failed while the save held memory).
p127 = p126 with the olive hole piece chosen in FE itself (GLH wrapper removed; p126 lost 3 of 44 olive hole decodes on the camera,
plain Film Edge none).
p126 = p125 with olive sprocket holes decoded from an olive / black hole piece (slot 48 = the side tile unused since p120)
instead of 92 DMA fills per hole (p125 test: olive still 1.8x the black Polaroid, plain Film Edge faster).
p125 = p124 without the two live-view experiments (picture-info cave 0x3be051 and maker-note state cave 0x21c75b: neither
made the live view follow Cream <-> Black), with the effect order changed so that no two new effects are neighbours in the
strip: Off, Soft, Pin, Light Leak, Cream, Polaroid, Black, Star, Quartz, Film Edge, Olive, Expired, Halation (stock <-> new changes
refresh the live view; new <-> new did not); frame45: olive photos fill the sprocket holes black by DMA (per column of the rounded
shape) and recolour only each decoded glyph cell (9.7 M instead of 62 M instructions on the emulator).
p124 = p123 + (a) the effect state block the live-view module follows (0x21c701: +12 any, +13 soft, +14 pin, +15 frame, +16 white edge,
+17 star, +18 blur L&R, +19 blur T&B, +20 shade L&R, +21 shade T&B; values 1..9 only) gets cream = frame + shade L&R, black = frame + white edge, olive =
blur L&R + white edge (post effects that RT removes; the picture info back to the p122 pairs), so a change between 10 / 11 / 12 restarts live view (p122 / p123 changed only the picture info, which the module does
not watch); (b) frame44: olive photos recolour the two text rows over the whole width and the sprocket holes only in their own columns
(RECOL takes a column range in a1): about half the work of p119-p123.
p123 = p122 with new picture-info signatures: cream = Frame + Soft Focus, black = Frame + Pin Hole, olive = Blur L&R + Pin Hole
(p122 used Shade L&R / White Edge, which the live-view module does not restart for: cream -> black stayed cream until a half-press);
RT (frame43) drops 0x80 / 0x400 / 0x3800 from Frame and recorded jobs.
p122 = p121 + (a) live view follows a change between the new effects: values 10 / 11 / 12 now set picture-info effect bytes
(cream = Frame + Shade L&R, black = Frame + White Edge, olive = Blur L&R + White Edge; the live-view module restarts only when its
subscribed effect flags change, and 10-12 set none, so cream <-> black <-> olive kept the old frame); RT (frame42) drops 0x3800 from
Frame jobs.  (b) effect strip carousel for 13 items: the ring at screen +1572 (12 x u16: sentinel, 10 values, sentinel) becomes 15 x u8
(sentinel 148, 13 values, sentinel), window start = clamp(cursor + 1 - 4, 0, 6) instead of the stock 10-item state machine.  (c) name
list of the strip (descriptor 0xcb3684, 10 items) -> 13 items; plain names in strings 1629 / 1631 / 1641 (built-in EVF help texts).
p121 = p120 + strip / indicator icons for the new effect values 10 / 11 / 12: the effect value -> C3D icon table (B+0xcb3300,
11 records x 20 B, searched by 7 loops with cmp 11) moved to 14 records; 12 new C3D icons (ids 178-189) in cells freed by pointing
pixel-identical icons at one cell (N / G large labels, ACROS 200 / 400 and ETERNA thumbnails); the C3D icon list (180 x 8 B) moved to
192 entries; both moved tables live in the dead IMGPRO_MDL_CREATE_PARAM dump strings (0x101860c..0x10193ac, used only by c8's old body).
p120 = p119 with frame41: the paper photo path gives back its extra frame-cache reference (0x461d82 after W_OLD; each builder call
adds one to entry +176 and the job cleanup releases one, so p118 / p119 leaked an entry per paper shot -> the second one hung); Film Edge
sides = DMA fills of whole mask columns instead of tile decodes (a missing side tile showed the photo through on the olive test).
p119 = p118 with frame40: paper photos = DMA fill + recolour of the 160 text rows only (p118 recoloured the whole 32 MB picture
word by word: ~10x save time, black got stuck), Film Edge olive = olive rebate fill + black holes, recolour of the hole / text rows
only; every recoloured word read and written once.
p118 = p117 + Polaroid paper colours (cream / black) and Film Edge olive as new art-effect values 10 / 11 / 12 (frame39: REC,
W0, PLV, RECOL in the new cave c8 = body of the IMGPRO_MDL_CREATE_PARAM debug dump 0x1009a0c), menu items and value lists with
the new values, names in strings 1626 / 1630 / 2144 (built-in EVF / lever texts, not used on the E-PL8), Soft Focus live view 60.
p117 = p116 + one live-view rate rule for all 14 films (see the p117 block).
p116 = p109 + live-view frame-rate table fix.  The live-view module picks the rate it asks the camera for from a table
B+0x5eb7a8 [art row 0..17][effect 0..9][17 bytes] (lookup 0x4cb7db; art id -> row 0x4cb685; effect = the one effect flag set:
1 soft, 2 pin, 3 frame, 4 white edge, 5 star, 6 / 7 blur, 8 / 9 shade); byte 0 = still live view, byte 1 = alternative (+301 bit 3),
bytes 2..16 = movie rates.  Watercolor (0x78 = PRO Neg. Hi) had 15 / 15 / 15 / 30 / 30 and Key Line (0x77 = ETERNA BLEACH)
30 / 15 / 15 / 15 / 15 / 30 (byte 1 = 30) - exactly the slow / fast pattern seen on the camera.  Both rows' bytes 0 / 1 for the
listed effects now take Pop Art's (PROVIA's) values: 60 / 30 (soft) / 60 / 60 / 60 (/ 60 star), byte 1 = 60.  Movie bytes unchanged.
p109 = p108 without the live-view probe FPSX and without the p107 live-view diagnostics (frame33: 0x4cf49f stock, "OLYMPUS
E-PL8" back on Film Edge photos).  p108 result: FPSX ran (+206 = 60) but every effect on PRO Neg Hi / ETERNA BLEACH became slow.
p108 = p107 + live-view rate probe FPSX (start message 30 fps -> 60 on PRO Neg. Hi / ETERNA BLEACH, frame32) + SEPIA 200 (menu
strings 63 / 650 and the frame names).
p107 = p106b + strings107 (version I -> 200, ETERNA 200 / ETERNA 200 blk) + frame31: film names also in live view (Film Edge
bottom band, Polaroid under the date, redrawn on a film change), photo names = menu names (PROVIA 200 ...), light-leak pictures at
q87 (room for the live-view names), live-view rate diagnostics (DGL / FMD2: record +206 +204 +296 +297 +305 on Film Edge photos).
p105 = p104 (frame30) + film names on photos: Film Edge = the name centred in the bottom band (option A, film-edge font, moved
right of the settings line on 3:4), Polaroid = a second line under the date in the "Olympus E-PL8" style (option B; date moved up to
the settings line: main 0x194cb4 0xc0 -> 0x80).  52 name pieces (26 names) in the free COMMON tails + the end of res0.
p108 = p95 + RTK (Soft Focus / Halation fix on PRO Neg Hi / ETERNA BLEACH, kept from p101) without the p103 live-view experiment
(frame29), + menu tile test: the 14 T64 tiles (64x48) redrawn as canister options A (cassette + leader, odd ART slots) and F (line art,
even ART slots), name below in 5x7 pixel caps (can/t64.py, can/candes.py)."""
import sys, struct, os, json
import numpy as np
S = '/path/to/workspace'
for p in ('/handoff/epl8_toolkit', '/w/frame45', '/icons75', '/icons78', '/icons80', '/icons86', '/icons92', '/icons121', '/c6'): sys.path.insert(0, S + p)
from epl8fw.image import Firmware
from epl8fw import container
from epl8fw.strings import swap_core
import build_frames as BF, eff92 as eff
from sheet import decode, encode, SHEETS, BASE as C6BASE
B = 0x7D971020
SRC = S + '/p74/sd_p74/DCOLYMP/E1269999.BIN'
fw = Firmware.load(SRC); o = fw.osd
m = fw.main_data; com = bytearray(fw.common.payload)
m0, com0, osd0 = bytes(m), bytes(com), bytes(o.data)
# ---------------- 1. frame code + pieces ----------------
rep = BF.apply(m, com)
print('frames:', {k: v for k, v in rep.items() if k != 'syms'})
# p108: Polaroid photo strip (W_OLD, p58 code): date line y = top + (((strip - 128) >> 1) & ~15), the settings line's y, so the
# film name fits one line under it (was strip - 64: date centred in the strip)
assert bytes(m[0x194cb0:0x194cb8]) == bytes.fromhex('f8bc5e28c0f8c401') and bytes(m[0x194d8b:0x194d93]) == bytes.fromhex('f8bc5e2880f8c401')
m[0x194cb4] = 0x80; rep['extra'] = [(0x194cb4, 0x194cb5)]
# p117: live-view rate table B+0x5eb7a8 (row 170 B, effect 17 B), bytes 0 / 1 of effects 0-9 for the 14 film rows (byte 1 = alternative rate: 60 like stock PROVIA)
T = 0x5eb7a8; PATCH = []
ROWS = {0x64: 0, 0x65: 1, 0x66: 2, 0x67: 3, 0x68: 4, 0x69: 5, 0x6a: 6, 0x6b: 7, 0x6c: 8, 0x6d: 9, 0x77: 14, 0x78: 15, 0x79: 16, 0x7a: 17}
for art, row in ROWS.items():
    for e in range(10):
        for k in (0, 1):
            want = 60 if k == 1 else 30 if art == 0x6a and e in (6, 7) else 60      # p118: Soft Focus 60 too
            off = T + 170 * row + 17 * e + k
            assert m0[off] in (0, 15, 30, 60)
            if m[off] != want: PATCH.append((hex(art), e, k, m[off], want)); m[off] = want; rep['extra'].append((off, off + 1))
print('p118 rate table: %d bytes' % len(PATCH))

pos = (rep['c3_end'] + 3) & ~3          # seg3 cave after the code: new menu data
C3_END = 0xd207e0
POS8 = (0x1009a10 + rep['.c8'][1] + 3) & ~3   # p118: c8 cave (dead debug-dump body) after the frame code
def put(blob, align=4):
    global pos, POS8
    pos = (pos + align - 1) & ~(align - 1)
    if pos + len(blob) <= 0xd20750 and all(x == 0xff for x in m[pos:pos + len(blob)]):
        a = pos; m[a:a + len(blob)] = blob; pos += len(blob); return a
    POS8 = (POS8 + align - 1) & ~(align - 1)
    assert POS8 + len(blob) <= BF.CAVE_END['.c8']
    a = POS8; m[a:a + len(blob)] = blob; POS8 += len(blob); return a
# ---------------- 2. effect menus: every filter offers Frame (3), Quartz (6) and Film (7) ----------------
NAME = {0: 0x5df, 1: 2136, 2: 2137, 4: 2138, 3: 2139, 5: 2140, 6: 2147, 7: 2148, 9: 2149, 8: 2150, 10: 1626, 11: 1630, 12: 2144}
CANON = [0, 1, 2, 4, 10, 3, 11, 5, 6, 7, 12, 9, 8]      # p125: Cream, Polaroid, Black (no two new effects side by side); olive after Film Edge
PARENT = 0x7e64b130
def read_list(k):
    d = 0xcdac98 + 16 * k; did, cnt, p1, items, p2 = struct.unpack_from('<HHIII', m, d)
    o_ = items - B - 4; L = []
    for i in range(cnt):
        par, val, typ, name = struct.unpack_from('<IIHH', m, o_ + 12 * i); assert par == PARENT and typ == 4 and name == NAME[val]; L.append(val)
    return d, cnt, items, L
stock = {tuple(read_list(k)[3]): read_list(k)[2] for k in range(14)}     # value list -> items pointer
menus = {}
for k in range(14):
    d, cnt, items, L = read_list(k)
    want = list(CANON)
    if want == L: continue
    if tuple(want) in stock: ptr = stock[tuple(want)]; how = 'stock list of ART%d' % (1 + [read_list(j)[2] for j in range(14)].index(ptr))
    else:
        a = put(b''.join(struct.pack('<IIHH', PARENT, v, 4, NAME[v]) for v in want)); ptr = B + a + 4; how = 'new list at %s' % hex(a)
        stock[tuple(want)] = ptr
    struct.pack_into('<H', m, d + 2, len(want)); struct.pack_into('<I', m, d + 8, ptr)
    menus['ART%d' % (k + 1)] = (L, want, how)
for k in range(14):
    L = read_list(k)[3]; assert L == CANON, (k, L)
print('menus:', json.dumps(menus))
# ---------------- 3. setting value lists of the 14 effect settings (the menu only offers values listed here) ----------------
PROPS = [0x33c810 + 20 * k for k in range(10)] + [0x33c8d8, 0x33c8ec, 0x33d3dc, 0x33d3f0]
ARR_LO, ARR_HI = 0x33a100, 0x33a560
def find_arr(seq):
    bs = bytes(seq); i = m.find(bs, ARR_LO, ARR_HI)
    return i if i >= 0 else None
vals = {}
for e in PROPS:
    p, z, cnt, one, x, pid = struct.unpack_from('<IIHHII', m, e)
    assert z == 0 and one == 1 and x == 0x100 and (0x800173 <= pid <= 0x80017c or pid in (0x8001d3, 0x800195, 0x800295, 0x800296))
    arr = list(m[p - B:p - B + cnt]); assert arr == [v for v in CANON if v in arr], (hex(pid), arr)
    want = list(CANON)
    if want == arr: vals[hex(pid)] = (arr, 'unchanged'); continue
    a = find_arr(want)
    how = 'stock array %s' % hex(a) if a is not None else None
    if a is None: a = put(bytes(want), 1); how = 'new array %s' % hex(a)
    struct.pack_into('<I', m, e, B + a); struct.pack_into('<H', m, e + 8, len(want))
    vals[hex(pid)] = (arr, want, how)
for e in PROPS:
    p, z, cnt, one, x, pid = struct.unpack_from('<IIHHII', m, e); arr = list(m[p - B:p - B + cnt])
    assert arr == CANON, (hex(pid), arr)
print('value lists:', json.dumps(vals))
# each menu's values are now all valid settings of some filter list (the menus and lists match one to one as in stock)
menu_sets = sorted(tuple(read_list(k)[3]) for k in range(14))
prop_sets = sorted(tuple(m[struct.unpack_from('<I', m, e)[0] - B:struct.unpack_from('<I', m, e)[0] - B + struct.unpack_from('<H', m, e + 8)[0]]) for e in PROPS)
assert menu_sets == prop_sets, (menu_sets, prop_sets)
# ---------------- 4. art-menu effect icons (as p75) ----------------
sh = {1: decode(com, 1), 2: decode(com, 2)}; stock_sh = {1: sh[1].copy(), 2: sh[2].copy()}
new = eff.make(stock_sh); mask = {1: np.zeros(sh[1].shape[:2], bool), 2: np.zeros(sh[2].shape[:2], bool)}
for icon, cell in new.items():
    eff.put(sh, icon, cell); g, x, y, w, h = eff.rect(icon); mask[g][y:y + h, x:x + w] = True
for g in (1, 2):
    dd = (sh[g] != stock_sh[g]).any(2); assert not (dd & ~mask[g]).any()
    a, s, W_, H_ = SHEETS[g]; enc = encode(sh[g], g); assert len(enc) == s; com[a - C6BASE:a - C6BASE + s] = enc
    assert (decode(com, g) == sh[g]).all()
    print('sheet', g, 'pixels changed', int(dd.sum()))
# ---------------- 5. names (as p75) ----------------
SKIP = {2, 3, 17, 18, 32}
REN = {767: 'Polaroid', 2139: 'Polaroid', 1266: 'Quartz Date', 2147: 'Quartz Date', 1265: 'Film Edge', 2148: 'Film Edge',
       766: 'Light Leak', 2138: 'Light Leak', 1165: 'Expired Film', 2149: 'Expired Film',
       1166: 'Halation', 2150: 'Halation', 764: 'Soft Focus', 2136: 'Soft Focus', 765: 'Pin Hole', 2137: 'Pin Hole',
       768: 'Star Light', 2140: 'Star Light'}
for res in o.string_resources():
    if res in SKIP: continue
    tb = o.table(res); e = {i: swap_core(tb.strings[i], n) for i, n in REN.items()}
    ok, dl, free = tb.apply(e); assert ok, (res, free)
    t2 = o.table(res); assert all(t2.strings[i] == e[i] for i in e)
en = o.table(8); print('EN:', {i: en.strings[i] for i in REN})
# ---------------- 6. calibration round 10 (= p90's table edits) ----------------
sys.path.insert(0, S + '/p91'); import cal90
CAL = cal90.apply(m, [])
print('calibration edits', len(CAL))
# ---------------- 7. menu tiles T64: canister options A (odd slots) / F (even slots) ----------------
sys.path.insert(0, S + '/can'); import t64, candes
T64 = []
for k, (bid, nm) in enumerate(zip(t64.IDS, t64.NAMES)):
    px, d = o.decode_bitmap(bid); base = np.frombuffer(bytes(px), np.uint8).reshape(d['height'], d['width']).copy()
    new = t64.tile(base, candes.d1 if k % 2 == 0 else candes.d6, nm)
    r = o.replace_bitmap(bid, bytes(new.ravel()))
    px2, _ = o.decode_bitmap(bid); assert bytes(px2) == bytes(new.ravel())
    T64.append((bid, nm, 'AF'[k % 2], r['used'], r['extent']))
print('T64 tiles:', T64)
# ---------------- 8. F0 badges: names in the bold 7-row pixel font (as p106b) ----------------
sys.path.insert(0, S + '/can'); import f0, fontb7 as FN
F0 = []
for k, (bid, nm) in enumerate(zip(f0.IDS, f0.NAMES)):
    px, d = o.decode_bitmap(bid); base = np.frombuffer(bytes(px), np.uint8).reshape(54, 54).copy()
    new = base.copy(); new[36:51, 2:52] = 4
    assert not (base[33:36, 2:52] != 4).any(), nm
    lay = np.zeros((54, 54)); w = FN.width(nm); x = (54 - w) // 2; FN.draw(lay, x, 38, nm, 1)
    new[lay > 0] = 16
    r = o.replace_bitmap(bid, bytes(new.ravel()))
    px2, _ = o.decode_bitmap(bid); assert bytes(px2) == bytes(new.ravel())
    F0.append((bid, nm, r['used'], r['extent']))
print('F0 badges:', F0)
# ---------------- 9. art-menu version labels: II / III -> 400 / 800 (p106), I -> 200 (p108) ----------------
SKIP9 = {2, 3, 17, 18, 32}
V400 = [1469, 1483, 1485, 2112, 2115, 2117, 2123, 2125]; V800 = [2113]; DROP = [2121, 2127, 2128]
for res in o.string_resources():
    if res in SKIP9: continue
    tb = o.table(res); St = tb.strings; e = {}
    for i in V400 + V800 + DROP:
        s_ = St[i]; tok = '@A090@' if i in V800 or i == 2128 else '@A08F@'
        if tok in s_: assert s_.count(tok) == 1 and s_.endswith(tok), (res, i, s_); s_ = s_[:-len(tok)]
        else: assert '@' not in s_ and i in (2112, 2113), (res, i, s_)
        e[i] = s_.rstrip() + ('' if i in DROP else (' 800' if i in V800 else ' 400'))
    ok, dl, free = tb.apply(e); assert ok, (res, free)
sys.path.insert(0, S + '/p107'); import strings107
strings107.apply(o)
sys.path.insert(0, S + '/p108'); import strings108
strings108.apply(o)
en = o.table(8).strings
print('EN labels:', {i: en[i] for i in strings107.V200 + strings107.DROP + [2121] + V400 + V800 + [2133, 2134, 2135]})

# ---------------- 10. p122: icons for effect values 10 / 11 / 12 in the effect strip and the right-hand indicator ----------------
import eff121, hashlib
D9_LO, D9_HI = 0x101860c, 0x10193ac              # dead strings of the IMGPRO_MDL_CREATE_PARAM dump (only users: 0x1009a10..0x100a576)
assert bytes(m[D9_LO:D9_LO + 12]) == b'ucStarLight ' and bytes(m[D9_HI - 20:D9_HI]) == b'aulDstAEOut[4]     \x00' and bytes(m[D9_LO:D9_HI]) == m0[D9_LO:D9_HI]
import re as _re
for v in range(D9_LO, D9_HI):                    # no aligned data pointer to any byte of the range outside the dead body
    i = m0.find(struct.pack('<I', B + v))
    while i >= 0: assert i % 4 or 0x1009a0c <= i < 0x100a579, (hex(v), hex(i)); i = m0.find(struct.pack('<I', B + v), i + 1)
for L_ in open(S + '/full2.dis'):                # and no instruction immediate outside it (whole-main disassembly)
    for n_ in _re.findall(r'\b(\d{10})\b', L_):
        if D9_LO <= int(n_) - B < D9_HI: a_ = int(L_.split(':')[0], 16); assert 0x1009a0c <= a_ < 0x100a579, L_
d9 = D9_LO + 4 - (D9_LO & 3) if D9_LO & 3 else D9_LO
RT2 = 0xf89e00; ILIST, IDESC = 0xf8a0e0, 0xf8a6a8; GT2 = 0xf8a0b0
assert struct.unpack_from('<II', m, GT2) == (B + RT2, 84) and struct.unpack_from('<II', m, IDESC) == (B + ILIST, 180)
rects = [list(struct.unpack_from('<4H', m, RT2 + 8 * i)) for i in range(84)]
ents = [list(struct.unpack_from('<IHH', m, ILIST + 8 * k)) for k in range(180)]
eidx = {e[0]: k for k, e in enumerate(ents)}
sh2 = decode(com, 2); sh2_old = sh2.copy(); H2 = 512
def cell(r): x, y, w, h = rects[r]; return sh2[H2 - y - h:H2 - y, x:x + w]
ALIAS = {152: 147, 156: 151, 172: 167, 176: 171, 104: 103, 105: 103, 106: 103, 107: 103, 109: 108, 110: 108, 111: 108, 112: 108,
         123: 122, 124: 122, 125: 122, 126: 122}
freed = []
for ic, keep in ALIAS.items():
    a, b_ = ents[eidx[ic]], ents[eidx[keep]]; assert a[2] == b_[2] == 2
    assert rects[a[1]][2:] == rects[b_[1]][2:] and (cell(a[1]) == cell(b_[1])).all(), (ic, keep)
    freed.append(a[1]); a[1] = b_[1]
used = {e[1] for e in ents if e[2] == 2}; assert not (set(freed) & used)
L_FREE = [r for r in freed if rects[r][2:] == [80, 64]] + [r for r in freed if rects[r][2:] == [96, 72]][:2]
S_FREE = [r for r in freed if rects[r][2:] == [96, 72]][2:8]
assert len(L_FREE) == 6 and len(S_FREE) == 6
for r in freed:                                   # clear the freed cells
    x, y, w, h = rects[r]; sh2[H2 - y - h:H2 - y, x:x + w] = 0
cells = eff121.make({1: decode(com, 1), 2: sh2_old})
NEWE = []; ICON = {}
for (name, key), c in sorted(cells.items(), key=lambda t: eff121.IDS[t[0][0]][t[0][1]]):
    ic = eff121.IDS[name][key]; r = (L_FREE if key[0] == 'L' else S_FREE).pop(0)
    h, w = c.shape[:2]; rects[r][2:] = [w, h]; x, y = rects[r][:2]
    sh2[H2 - y - h:H2 - y, x:x + w] = c; NEWE.append([ic, r, 2]); ICON[(name, key)] = ic
ents2 = ents + NEWE; assert len({e[0] for e in ents2}) == len(ents2) and max(e[0] for e in ents2) < 253
for i, rc in enumerate(rects): struct.pack_into('<4H', m, RT2 + 8 * i, *rc)
blob = b''.join(struct.pack('<IHH', *e) for e in ents2)
LIST9 = d9; m[LIST9:LIST9 + len(blob)] = blob; struct.pack_into('<II', m, IDESC, B + LIST9, len(ents2))
# effect value -> icon table: 11 stock records (sentinel 9876 + values 0-9) + 10 / 11 / 12
ET = 0xcb3300; ET9 = (LIST9 + len(blob) + 3) & ~3
old = [list(struct.unpack_from('<5I', m, ET + 20 * k)) for k in range(11)]
assert old[0][0] == 9876 and sorted(r[0] for r in old[1:]) == list(range(10))
newr = [[eff121.VALUE[n], ICON[(n, ('L', 1))], ICON[(n, ('L', 0))], ICON[(n, ('S', 1))], ICON[(n, ('S', 0))]] for n in ('cream', 'black', 'olive')]
newr.append([148, 0, 0, 0, 0])                  # p122: sentinel of the u8 carousel ring (blank slot, like 9876)
tb = b''.join(struct.pack('<5I', *r) for r in old + newr); m[ET9:ET9 + len(tb)] = tb
assert ET9 + len(tb) <= D9_HI
SITES = [(0x9acc1a, 0x9acc49), (0x9ae8b7, 0x9ae8f8), (0x9ae949, 0x9ae98a), (0x9aeac0, 0x9aeaf9), (0x9aebdf, 0x9aec18), (0x9aece1, 0x9aed1a), (0x9aef71, 0x9aefa4)]
for add, cmpa in SITES:
    assert m[add] == 0xfc and m[add + 1] in (0xd0, 0xd2) and struct.unpack_from('<I', m, add + 2)[0] == B + ET
    assert m[cmpa] in (0xa0, 0xaa, 0xaf) and m[cmpa + 1] == 11
    struct.pack_into('<I', m, add + 2, B + ET9); m[cmpa + 1] = len(old) + len(newr)
rep['extra'] += [(D9_LO, D9_HI), (RT2, RT2 + 8 * 84), (IDESC, IDESC + 8)] + [(a + 2, a + 6) for a, _ in SITES] + [(c_ + 1, c_ + 2) for _, c_ in SITES]
a_, s_, W_, H_ = SHEETS[2]; enc = encode(sh2, 2); assert len(enc) == s_; com[a_ - C6BASE:a_ - C6BASE + s_] = enc
assert (decode(com, 2) == sh2).all()
ICONREP = {'list': (hex(LIST9), len(ents2)), 'table': hex(ET9), 'new': NEWE, 'freed': freed, 'rects': {r: rects[r] for r, _ in [(e[1], 0) for e in NEWE]}}
print('p121 icons:', json.dumps(ICONREP))

# ---------------- 12. p122: live-view restart on a change between 10 / 11 / 12, strip carousel for 13 items, strip names ----------------
import subprocess, tempfile
BU = S + '/bu/build2'
def asm(src, addr):
    d = tempfile.mkdtemp(dir='/path/to/workspace/w/work'); open(d + '/a.s', 'w').write('\t.text\n' + src)
    subprocess.run([BU + '/gas/as-new', d + '/a.s', '-o', d + '/a.o'], check=True)
    subprocess.run([BU + '/ld/ld-new', '-Ttext=0x%x' % (B + addr), d + '/a.o', '-o', d + '/a.elf', '--no-warn-rwx-segments', '-e', '0'], check=True)
    subprocess.run([BU + '/binutils/objcopy', '-O', 'binary', '-j', '.text', d + '/a.elf', d + '/a.bin'], check=True)
    code = bytearray(open(d + '/a.bin', 'rb').read())
    # gas / ld left absolute jump targets as plain 32-bit values: make every 'jmp d32' to a listed target pc-relative
    for t in JT:
        i = code.find(b'\xdc' + struct.pack('<I', t))
        while i >= 0:
            struct.pack_into('<i', code, i + 1, t - (B + addr + i)); i = code.find(b'\xdc' + struct.pack('<I', t), i + 1)
    assert all(code.find(b'\xdc' + struct.pack('<I', t)) < 0 for t in JT)
    return bytes(code)
JT = [B + 0x3be059, B + 0x3be0a6, B + 0x9ae793, B + 0x21c763, B + 0x21c7a4]
P122 = {}
# (a) picture-info bytes for 10 / 11 / 12 (ART path of the picture-info fill: after the effect value is read, 0x3be050)
# p125: no picture-info cave (p122-p124 experiment removed)
# (b) carousel ring: u8 entries, 13 values, centred window
RING = [(0x9ae0a1, 'f073', 'f053'), (0x9ae0a3, 'f87312', 'f85309'), (0x9ae0a6, '2302', '2301'), (0x9ae0b6, 'f073', 'f053'), (0x9ae0ba, '2302', '2301'),
        (0x9ae1e0, 'f073', 'f053'), (0x9ae1e2, 'f87316', 'f8530e'), (0x9ae1e5, '2302', '2301'), (0x9ae1f5, 'f073', 'f053'), (0x9ae1f9, '2302', '2301'),
        (0x9ae1fb, 'af0a', 'af0d'), (0x9ae8a8, 'e0f490', 'cbf410')]
for a, o_, n_ in RING:
    assert bytes(m[a:a + len(o_) // 2]).hex() == o_, hex(a); m[a:a + len(n_) // 2] = bytes.fromhex(n_)
assert bytes(m[0x9ae0a1 - 4:0x9ae0a1]) == bytes.fromhex('fad32406') and bytes(m[0x9ae1d2:0x9ae1d4]) == bytes.fromhex('8009')
WIN_SITE = 0x9ae20a                                   # after "cursor + 1 -> (+1596)": a0 = screen + 1596
assert bytes(m[WIN_SITE:WIN_SITE + 5]) == bytes.fromhex('581cfcc80a') and bytes(m[0x9ae201:0x9ae20a]) == bytes.fromhex('5c1040fad03c06f070')
WIN_SRC = """
	movhu (a0),d0           # cursor + 1 = ring index of the cursor
	add -4,d0               # centred in the 9-slot window
	cmp 0,d0
	bge W_1
	clr d0
W_1:	cmp 6,d0                # ring of 15 (sentinel, 13 values, sentinel) - 9
	ble W_2
	mov 6,d0
W_2:	mov d0,d2
	jmp 0x%x
""" % (B + 0x9ae793)
w_len = len(asm(WIN_SRC, 0x1009a10))
WIN = put(b'\xcb' * w_len, 1)
code = asm(WIN_SRC, WIN); m[WIN:WIN + len(code)] = code
m[WIN_SITE:WIN_SITE + 5] = b'\xdc' + struct.pack('<i', WIN - WIN_SITE)
P122['win'] = (hex(WIN), len(code))
# (c) strip name list: 13 items {u32 value, u16 4, u16 name, u32 parent}
ND = 0xcb3684; np_, nc_ = struct.unpack_from('<II', m, ND); assert nc_ == 10
items = {struct.unpack_from('<I', m, np_ - B + 12 * k)[0]: struct.unpack_from('<IHHI', m, np_ - B + 12 * k) for k in range(10)}
PARN = items[1][3]; assert all(items[v][1] == 4 and items[v][3] == PARN for v in items)
NAMES = {v: items[v][2] for v in items}; NAMES.update({10: 1629, 11: 1631, 12: 1641})
NL = (ET9 + 300 + 3) & ~3; nblob = b''.join(struct.pack('<IHHI', v, 4, NAMES[v], PARN) for v in CANON)
assert NL + len(nblob) <= D9_HI; m[NL:NL + len(nblob)] = nblob
struct.pack_into('<II', m, ND, B + NL, len(CANON))
P122['names'] = (hex(NL), {v: NAMES[v] for v in CANON})
rep['extra'] += [(WIN_SITE, WIN_SITE + 5), (ND, ND + 8)] + [(a, a + len(n_) // 2) for a, _, n_ in RING]

# p125: no maker-note state cave (p124 experiment removed)
print('p122:', json.dumps(P122))
# ---------------- build ----------------
fw.main.set_payload(bytes(m)); fw.common.set_payload(bytes(com)); fw.osd_block.set_payload(bytes(o.data))
out = container.build(fw.blocks); chk = container.parse(out); orig = container.parse(open(SRC, 'rb').read())
assert len(out) == len(open(SRC, 'rb').read())
for a, b in zip(orig, chk): print(hex(a.kind), 'same' if bytes(a.payload) == bytes(b.payload) else 'changed')
md = [i for i in range(len(m)) if chk[0].payload[i] != m0[i]]
allowed = [(off, off + len(old)) for off, old in [(v[0], v[1]) for v in BF.SECT.values() if v[1] is not None]] + \
          [(BF.SECT[k][0], BF.CAVE_END[k]) for k in BF.CAVE_END] + [(0xcdac98, 0xcdac98 + 16 * 14)] + \
          [(e, e + 10) for e in PROPS] + [(int(o, 16), int(o, 16) + n) for o, n, _ in CAL] + rep.get('extra', [])
bad = [hex(i) for i in md if not any(a <= i < b for a, b in allowed)]
assert not bad, ('main changed outside the plan', bad[:20])
print('main bytes changed', len(md), 'seg3 cave used to', hex(pos))
O7 = bytes(chk[[x.kind for x in chk].index(0x101)].payload)
O7s = bytes([x for x in container.parse(open(S + '/p108/sd_p108s/DCOLYMP/E1269999.BIN', 'rb').read()) if x.kind == 0x101][0].payload)
assert O7 == O7s, 'OSD differs from p106b + strings107 + strings108'
print('OSD identical to p106b + strings107 + strings108')
# p118: names of the new effect values (built-in EVF / lever strings: features the E-PL8 does not have); CJK / Thai stay stock
NEW = {1626: '@A094@Polaroid Cream', 1630: '@A094@Polaroid Black', 2144: '@A097@Film Edge Olive',
       1629: 'Polaroid Cream', 1631: 'Polaroid Black', 1641: 'Film Edge Olive'}   # p122: plain names for the strip label
for res in o.string_resources():
    if res in SKIP: continue
    tb = o.table(res); ok, dl, free = tb.apply(dict(NEW)); assert ok, (res, free)
    t2 = o.table(res); assert all(t2.strings[i] == NEW[i] for i in NEW)
print('new effect names:', {i: o.table(8).strings[i] for i in NEW}, 'stock EN was', {i: Firmware.load(SRC).osd.table(8).strings[i] for i in NEW})
# ---------------- 11. p122: the same names in the Chinese (2, 3), Japanese (17), Korean (18) and Thai (32) tables ----------------
sys.path.insert(0, S + '/cjk'); import names as CJK
stk = Firmware.load(S + '/fw/OLY_E_126_1100_0000_0000.BIN').osd
s8, c8 = stk.table(8).strings, o.table(8).strings
changed = [i for i in range(len(s8)) if s8[i] != c8[i]]
CJKREP = {}
for res in (2, 3, 17, 18, 32):
    tb = o.table(res); assert tb.strings == stk.table(res).strings, res          # still stock before this step
    E_ = CJK.edits_for(res, tb.strings, s8, c8, changed)
    chars = set(''.join(tb.strings)) | {chr(c) for c in range(32, 127)}       # only glyphs the table already uses + ASCII
    assert set(''.join(E_.values())) <= chars, (res, set(''.join(E_.values())) - chars)
    n = 0
    while tb.plan(E_)[0] is None: E_[CJK.TRIM[n]] = '-'; n += 1
    ok, dl, free = tb.apply(E_); assert ok
    t2 = o.table(res); assert all(t2.strings[i] == E_[i] for i in E_)
    assert all(t2.strings[i] == stk.table(res).strings[i] for i in range(len(t2.strings)) if i not in E_)
    CJKREP[res] = {'edits': len(E_), 'trimmed': CJK.TRIM[:n], 'free': free}
SETB = [1781, 1782, 1783, 1784, 1785, 1786, 1787, 1788, 1808, 1809]
for res in (5, 27):                               # the two tables that had no room for the second ARTn label set (v5)
    tb = o.table(res); assert all(tb.strings[i] == stk.table(res).strings[i] for i in SETB + CJK.TRIM)
    E_ = {i: c8[i] for i in SETB}; n = 0
    while tb.plan(E_)[0] is None: E_[CJK.TRIM[n]] = '-'; n += 1
    ok, dl, free = tb.apply(E_); assert ok
    t2 = o.table(res); assert all(t2.strings[i] == E_[i] for i in E_)
    CJKREP[res] = {'edits': len(E_), 'trimmed': CJK.TRIM[:n], 'free': free}
print('CJK / Thai names:', CJKREP)
print('ja sample:', {i: o.table(17).strings[i] for i in (67, 1468, 767, 2139, 1626, 2144, 1266, 341)})
fw.osd_block.set_payload(bytes(o.data))
out = container.build(fw.blocks); chk = container.parse(out)
C = bytes(chk[[b.kind for b in chk].index(0x106)].payload)
cdiff = np.frombuffer(C, np.uint8) != np.frombuffer(com0, np.uint8)
cd = np.nonzero(cdiff)[0]
rows = BF.LAST_ROWS
res0_end = max(r[0] + (r[1] << 9) for r in rows if r[5][:3] not in ('lk_', 'nm_'))
ok_c = [(rows[0][0] - BF.BASE, res0_end - BF.BASE)] + [(a - BF.BASE, b - BF.BASE) for a, b in BF.TAILS] + \
       [(a - C6BASE, a - C6BASE + s_) for a, s_, _, _ in SHEETS] + [(r[0] - BF.BASE, r[0] + (r[1] << 9) - BF.BASE) for r in rows if r[5].startswith('nm_')]
badc = [hex(int(i)) for i in cd if not any(a <= i < b for a, b in ok_c)]
assert not badc, ('common changed outside the plan', badc[:20])
print('common bytes changed', len(cd), hex(int(cd.min())), hex(int(cd.max())))
# read every piece back from the built image: record header, JPEG decodes, same picture; and the piece table
import io
from PIL import Image
PP = BF.PC.all_pieces(); worst = {}
for i, (at, s9, w, h, k, name) in enumerate(rows):
    o_ = at - BF.BASE; assert C[o_ + 8] == 0x20 and C[o_ + 9] == i & 0xff and C[o_ + 0x40:o_ + 0x42] == b'\xff\xd8', name
    assert PP[i][0] == name, name
    im = Image.open(io.BytesIO(C[o_ + 0x40:o_ + (s9 << 9)])); im.load(); assert im.size == (w, h), name
    a_ = np.asarray(im.convert('RGB'), float); b_ = np.asarray(PP[i][2].convert('RGB'), float)
    mse = ((a_ - b_) ** 2).mean(); psnr = 99 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
    g = 'leak' if name.startswith('lk_') else 'name' if name.startswith('nm_') else 'other'; worst[g] = min(worst.get(g, 99), psnr)
print('pieces read back', len(rows), 'worst PSNR', {k: round(v, 1) for k, v in worst.items()}, 'tail end', hex(max(r[0] + (r[1] << 9) for r in rows)))
os.chdir('/path/to/workspace/w/p131')
open('main_p131.bin', 'wb').write(bytes(chk[0].payload)); open('com_p131.bin', 'wb').write(C)
json.dump([list(r) for r in rows], open('rows_p131.json', 'w'))
json.dump({'menus': menus, 'values': vals, 'frames': {k: v for k, v in rep.items() if k != 'syms'},
           'syms': {k: v for k, v in rep['syms'].items() if not k.startswith('.')}, 'calibration': CAL, 'icons': eff.CHOICE, 'p121_icons': ICONREP, 'p121_cjk': CJKREP, 'p122': P122}, open('p131_report.json', 'w'), indent=1)
print(container.make_sd_package(out, 'sd_p131'), container.sha256(out))
