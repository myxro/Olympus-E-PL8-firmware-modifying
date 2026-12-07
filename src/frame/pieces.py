"""Picture pieces for the Quartz Date (mock-up B) and Film Edge (mock-up C) frames (p76): one set for photos (pictures
>= 2000 px wide) and one for live view / movie, plus all-zero mask tiles that paint the rebate bands.  Every piece is a
small JPEG decoded into the frame engine's colour picture ('c', RGB) or its mask ('m', grey: 255 = photo, 0 = frame).
Piece k of set s has index 49 * s + k; the camera code (frame13/fx.s) uses the same order and the GEO values below."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
FILM_CHARS = '0123456789.▶Amfs/ISO'
BLACK = (18, 16, 15); AMBER = (235, 150, 45); CREAM = (242, 237, 224)      # p95: perforations = mock-up C1 cream
# p95 Film Edge text (mock-up C1, user 2026-12-06): the camera's Photo Story film font look - bold sans (Liberation Sans Bold),
# amber (181, 125, 72) with a soft glow (95, 64, 34) on the black rebate; proportional advances (FADV, even numbers).
FBOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
F_INK = (181, 125, 72); F_GLOW = (95, 64, 34)
F_MODEL = 'OLYMPUS  E-PL8'
# piece slots FP0 + k: 0-9 digits, 10 '.', 11 play triangle, 12 'A', 13 'm', 14 'f', 15 's', 16 '/', 17 "ISO" (whole word),
# 18 the model line (drawn centred), 19 blank wide space (T's space token); FADV[20] = the 0xfe space (after / before the triangle)
GLOW = (255, 80, 10); CORE = (255, 150, 45)
NSET = 49
# ---------------- geometry shared with the camera code (GEO tables in fx.s) ----------------
class Geo:
    def __init__(s, **k): s.__dict__.update(k)
# photo set: pictures >= 2000 px wide (buffer 4608 x 3456).  Live-view set: drawn for the 640 x 480 live-view buffer
# (scale 0.139); glyph / dot advance 8 with 16-wide pieces whose right half is background, so a piece overlaps the next.
STILL = Geo(pbase=0, qdh=184, qpad=36, qch=256, qdw=144, qpw=64, qk1=1264, qk2=224, band=288, side=96, cr=48, crr=40,
            hw=96, hrr=24, hp=208, hy=64, hn=160, gw=48, ga=48, gh=80, font=78, tx=192, ty=188, tb=238, zb=(2304, 288), zs=(96, 864))
LIVE = Geo(pbase=NSET, qdh=22, qpad=5, qch=32, qdw=16, qpw=8, qk1=144, qk2=28, band=40, side=16, cr=16, crr=6,
           hw=16, hrr=3, hp=32, hy=8, hn=48, gw=16, ga=8, gh=16, font=12, tx=32, ty=24, tb=40, zb=(640, 40), zs=(16, 352))
def geo_for(picw): return STILL if picw >= 2000 else LIVE
# ---------------- Quartz: seven-segment glyphs with glow (mock-up B) ----------------
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def _seg_mask(g, ch, cw):
    """alpha of one character centred in a cw x g.qch cell, drawn at 4x and sheared 10 % like mock-up B"""
    Z = 4 if g is STILL else 16; h = g.qdh * Z; w = 0.54 * h; t = 0.15 * h; gap = 0.03 * h; sh = 0.10
    m = Image.new('L', (cw * Z, g.qch * Z), 0); d = ImageDraw.Draw(m)
    x = (cw * Z - (w + sh * h)) / 2 + sh * h / 2; y0 = g.qpad * Z
    def hseg(x0, x1, yc): return [(x0, yc), (x0 + t / 2, yc - t / 2), (x1 - t / 2, yc - t / 2), (x1, yc), (x1 - t / 2, yc + t / 2), (x0 + t / 2, yc + t / 2)]
    def vseg(xc, a, b): return [(xc, a), (xc + t / 2, a + t / 2), (xc + t / 2, b - t / 2), (xc, b), (xc - t / 2, b - t / 2), (xc - t / 2, a + t / 2)]
    if ch == '.':
        s = t * 1.05; cx = cw * Z / 2 - sh * h / 2 * 0.9; yb = y0 + h - t / 2
        d.polygon([(cx - s / 2, yb - s / 2), (cx + s / 2, yb - s / 2), (cx + s / 2, yb + s / 2), (cx - s / 2, yb + s / 2)], fill=255)
    else:
        L, R, T, M, Bt = x + t / 2, x + w - t / 2, y0 + t / 2, y0 + h / 2, y0 + h - t / 2
        segs = {'a': hseg(L + gap, R - gap, T), 'g': hseg(L + gap, R - gap, M), 'd': hseg(L + gap, R - gap, Bt), 'f': vseg(L, T + gap, M - gap),
                'b': vseg(R, T + gap, M - gap), 'e': vseg(L, M + gap, Bt - gap), 'c': vseg(R, M + gap, Bt - gap)}
        for n in SEG[ch]: d.polygon(segs[n], fill=255)
    yc = y0 + h / 2   # shear about the digit centre so it stays inside the cell
    m = m.transform(m.size, Image.AFFINE, (1, sh, -sh * yc, 0, 1, 0), resample=Image.BICUBIC)
    return m.resize((cw, g.qch), Image.LANCZOS)
def quartz_piece(g, ch):
    cw = g.qpw if ch == '.' else g.qdw
    a = _seg_mask(g, ch, cw)
    pw = (cw + 15) & ~15
    glow = np.array(a.filter(ImageFilter.GaussianBlur(g.qdh * 0.075)), float) / 255 * 0.55
    core = np.array(a.filter(ImageFilter.GaussianBlur(max(0.6, g.qdh * 0.015))), float) / 255
    # the glow fades out at the cell edges, so neighbouring cells meet without a seam
    fe = 14.0 * g.qdh / 184
    x = np.arange(cw); e = np.clip(np.minimum(x, cw - 1 - x) / fe, 0, 1); glow *= (e * e * (3 - 2 * e))[None, :]
    keep = (1 - glow) * (1 - core)                                   # photo weight = the mask
    G, C = np.array(GLOW, float), np.array(CORE, float)
    num = G[None, None] * (glow * (1 - core))[..., None] + C[None, None] * core[..., None]
    col = np.where((1 - keep)[..., None] > 1e-3, num / np.maximum(1 - keep, 1e-3)[..., None], G[None, None])
    if pw > cw:                                                      # piece wider than the advance: photo on the right
        keep = np.pad(keep, ((0, 0), (0, pw - cw)), constant_values=1.0); col = np.pad(col, ((0, 0), (0, pw - cw), (0, 0)), mode='edge')
    mask = Image.fromarray(np.clip(np.round(keep * 255), 0, 255).astype(np.uint8)).convert('RGB')
    colour = Image.fromarray(np.clip(np.round(col), 0, 255).astype(np.uint8))
    return mask, colour
# ---------------- Film edge pieces (mock-up C) ----------------
FSIZE = {'st': 64, 'lv': 13}           # px: photo = mock-up C1 (4608-wide), live view = the old live-view text size
FCELL = {'st': (72, 60), 'lv': (16, 12)}   # cell height, baseline
def _even(v): return int(2 * round(v / 2))
def film_metrics(g):
    k = 'st' if g is STILL else 'lv'; size = FSIZE[k]; f = ImageFont.truetype(FBOLD, size)
    cap = f.getbbox('H', anchor='ls'); cap = -cap[1]
    tri_h = cap * 0.9; tri_w = tri_h * 0.87
    adv = [_even(f.getlength(c)) for c in '0123456789.'] + [_even(tri_w + (2 if k == 'st' else 1))]
    adv += [_even(f.getlength(c)) for c in 'Amfs/'] + [_even(f.getlength('ISO')), _even(f.getlength(F_MODEL)), _even(size * 0.56)]
    adv += [_even(size * 0.22) if k == 'st' else 2]
    return dict(k=k, size=size, f=f, cap=cap, tri_h=tri_h, tri_w=tri_w, adv=adv)
FILM_SLOT = list('0123456789.') + ['play', 'A', 'm', 'f', 's', '/', 'ISO', 'model', 'blank']
def film_glyph(g, ch):
    """slot ch (FILM_CHARS order) -> colour piece: ink from x = 0 (no left padding: the piece is drawn at the pen position and
    the next piece, one advance on, overwrites the part beyond the advance); glow faded out at the advance box edges"""
    M = film_metrics(g); slot = FILM_SLOT[FILM_CHARS.index(ch)]; i = FILM_SLOT.index(slot); adv = M['adv'][i]
    ch_, bl = FCELL[M['k']]; K = 4; f = ImageFont.truetype(FBOLD, M['size'] * K)
    w = max(16, (adv + 15) & ~15)
    a = Image.new('L', (w * K, ch_ * K), 0); d = ImageDraw.Draw(a)
    if slot == 'play':
        th, tw = M['tri_h'] * K, M['tri_w'] * K; yc = (bl - M['cap'] / 2) * K
        d.polygon([(0, yc - th / 2), (tw, yc), (0, yc + th / 2)], fill=255)
    elif slot != 'blank':
        txt = {'ISO': 'ISO', 'model': F_MODEL}.get(slot, slot)
        d.text((0, bl * K), txt, font=f, fill=255, anchor='ls')
    a = a.resize((w, ch_), Image.LANCZOS)
    al = np.asarray(a, float) / 255
    if M['k'] == 'st':
        gl = np.asarray(a.filter(ImageFilter.GaussianBlur(6)), float) / 255 * 0.55
        x = np.arange(w); e = np.clip(np.minimum(x + 1, adv - x) / 6.0, 0, 1); gl *= (e * e * (3 - 2 * e))[None, :]
    else:
        gl = np.zeros_like(al)
    B_, G_, I_ = (np.array(c, float) for c in (BLACK, F_GLOW, F_INK))
    col = B_ * (1 - gl[..., None]) + G_ * gl[..., None]
    col = col * (1 - al[..., None]) + I_ * al[..., None]
    return Image.fromarray(np.clip(np.round(col), 0, 255).astype(np.uint8))
def piece_q(name):
    """JPEG quality of a res0 piece: the p95 Film Edge glyphs at 95 (res0 is full at 100), everything else 100 as before"""
    film = name.startswith('f_') or name.startswith('lv_f_')
    return 95 if film and not ('hole' in name or 'corner' in name) else 100
def fadv_inc():
    rows = []
    for g in (STILL, LIVE):
        M = film_metrics(g); assert len(M['adv']) == 21 and all(v % 2 == 0 and 0 < v < 65536 for v in M['adv']), M['adv']
        rows.append(','.join(str(v) for v in M['adv']))
    return '\t.set FADV_N, 21\nFADV:\t.short %s\n\t.short %s\n' % tuple(rows)
def film_hole(g):
    K = 8; S_ = g.hw; im = Image.new('RGB', (S_ * K, S_ * K), BLACK); i = max(1, S_ // 48)
    ImageDraw.Draw(im).rounded_rectangle((i * K, i * K, (S_ - i) * K - 1, (S_ - i) * K - 1), radius=g.hrr * K, fill=CREAM)
    return im.resize((S_, S_), Image.LANCZOS)
OLIVE_BASE = (52, 45, 27)     # p125b: Film Edge olive rebate (= OLIVEW 0x852d762d)
def film_hole_olive(g):
    """p125b: olive rebate with a black hole (the olive design's sprocket hole, decoded like the cream one)"""
    K = 8; S_ = g.hw; im = Image.new('RGB', (S_ * K, S_ * K), OLIVE_BASE); i = max(1, S_ // 48)
    ImageDraw.Draw(im).rounded_rectangle((i * K, i * K, (S_ - i) * K - 1, (S_ - i) * K - 1), radius=g.hrr * K, fill=BLACK)
    return im.resize((S_, S_), Image.LANCZOS)
def film_corner(g, q):
    """window corner q: 0 top-left, 1 top-right, 2 bottom-left, 3 bottom-right; 255 = photo inside the rounded window"""
    K = 8; r = g.crr * K; S_ = g.cr * K
    im = Image.new('L', (S_, S_), 255); d = ImageDraw.Draw(im)
    cx = r if q in (0, 2) else S_ - r; cy = r if q in (0, 1) else S_ - r
    ox = 0 if q in (0, 2) else S_ - r; oy = 0 if q in (0, 1) else S_ - r
    d.rectangle((ox, oy, ox + r - 1, oy + r - 1), fill=0); d.ellipse((cx - r, cy - r, cx + r - 1, cy + r - 1), fill=255)
    return im.resize((g.cr, g.cr), Image.LANCZOS).convert('RGB')
def zero_tile(wh): return Image.new('RGB', wh, (0, 0, 0))
def piece_set(g, tag):
    P = []
    for ch in '0123456789.':
        m, c = quartz_piece(g, ch); P.append((tag + 'q_m' + ch, 'm', m)); P.append((tag + 'q_c' + ch, 'c', c))
    for ch in FILM_CHARS: P.append((tag + 'f_' + ch, 'c', film_glyph(g, ch)))
    P.append((tag + 'f_hole', 'c', film_hole(g)))
    for q in range(4): P.append((tag + 'f_corner%d' % q, 'm', film_corner(g, q)))
    P.append((tag + 'z_band', 'm', zero_tile(g.zb)))
    P.append((tag + 'f_ohole', 'c', film_hole_olive(g)))   # p125b: slot of the side tile (unused since p120's SIDEF)
    assert len(P) == NSET
    return P
# ---------------- live-view Film Edge: whole static frame (rebate, holes, rounded window) per stock pair ----------------
# Decoded like the stock Polaroid live-view pair: JPEG of the pair's size, scaled by the decoder into the picture rect.
# Order = stock colour id 17, 19, 21, 23, 25 (index (id - 17) / 2): colour piece 98 + 2k, mask piece 99 + 2k.
LV_FRAMES = [((1024, 688), (640, 426)), ((576, 768), (360, 480)), ((1024, 768), (640, 480)), ((768, 768), (480, 480)), ((1024, 576), (640, 360))]
LV_FRAME0 = 2 * NSET
def lv_holes_x(g, pw):
    n = (pw - g.hn) // g.hp + 1; span = (n - 1) * g.hp + g.hw; x0 = ((pw - span) // 2) & ~7
    return [x0 + k * g.hp for k in range(n)]
def lv_frame(jpeg, pic, g=LIVE):
    """colour and mask of the static Film Edge frame for a live-view picture pic, drawn at the JPEG size"""
    (jw, jh), (pw, ph) = jpeg, pic; K = 4; sx, sy = jw * K / pw, jh * K / ph
    col = Image.new('RGB', (jw * K, jh * K), BLACK); dc = ImageDraw.Draw(col)
    r = g.hrr; i = 2
    for x in lv_holes_x(g, pw):
        for y in (g.hy, ph - g.hy - g.hw):
            dc.rounded_rectangle(((x + i) * sx, (y + i) * sy, (x + g.hw - i) * sx - 1, (y + g.hw - i) * sy - 1), radius=r * sx, fill=CREAM)
    msk = Image.new('L', (jw * K, jh * K), 0); dm = ImageDraw.Draw(msk)
    dm.rounded_rectangle((g.side * sx, g.band * sy, (pw - g.side) * sx - 1, (ph - g.band) * sy - 1), radius=g.crr * sx, fill=255)
    return col.resize((jw, jh), Image.LANCZOS), msk.resize((jw, jh), Image.LANCZOS).convert('RGB')
def lv_frame_pieces():
    P = []
    for (jpeg, pic) in LV_FRAMES:
        c, m = lv_frame(jpeg, pic); P.append(('lvf_c%dx%d' % pic, 'c', c)); P.append(('lvf_m%dx%d' % pic, 'm', m))
    return P
# ---------------- live-view Polaroid strip text (p78): the photo strip's look at live-view size ----------------
# Pieces 108 + token (T tokens 0..15: digits, '.', mm, f/, /, s, ISO), 124 model line, 125 divider.  Each piece is a 16-px
# multiple wide with the glyph at the left and white paper to the right, so the next piece (one advance on) overlaps it.
LP0 = LV_FRAME0 + 10
INTER = '/usr/share/fonts/opentype/inter/'
SET_INK = (0x2b, 0x2b, 0x2b); MOD_INK = (0x55, 0x55, 0x55); DIV_INK = (0xbb, 0xbb, 0xbb)
LP_TOK = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.', 'mm', 'f/', '/', 's', 'ISO']
LP_SPACE = 4; LP_CELL = 16; LP_SET_PX = 12; LP_SET_BASE = 12; LP_MOD_PX = 9; LP_MOD_BASE = 10
LP_LINE = 12; LP_BLOCK = 28; LP_DIVGAP = 8
def lp_text(txt, font, px, ink, base, track=0.0):
    K = 8; f = ImageFont.truetype(INTER + font, px * K)
    adv = sum(f.getlength(c) for c in txt) / K + track * (len(txt) - 1)
    a = int(round(adv)); w = (a + 15) & ~15
    im = Image.new('RGB', (w * K, LP_CELL * K), (255, 255, 255)); d = ImageDraw.Draw(im); x = 0.0
    for c in txt: d.text((x * K, base * K), c, font=f, fill=ink, anchor='ls'); x += f.getlength(c) / K + track
    return im.resize((w, LP_CELL), Image.LANCZOS), a
def lp_pieces():
    P = []; adv = []
    for t in LP_TOK:
        im, a = lp_text(t, 'Inter-SemiBold.otf', LP_SET_PX, SET_INK, LP_SET_BASE, track=0.2 if len(t) > 1 else 0); P.append(('lp_' + t, 'c', im)); adv.append(a)
    im, a = lp_text('Olympus E-PL8', 'Inter-Medium.otf', LP_MOD_PX, MOD_INK, LP_MOD_BASE, track=0.15); P.append(('lp_model', 'c', im)); model_w = a
    dv = Image.new('RGB', (16, 32), (255, 255, 255)); ImageDraw.Draw(dv).line((0, 3, 0, 28), fill=DIV_INK, width=1); P.append(('lp_divider', 'c', dv))
    return P, adv + [LP_SPACE], model_w
# ---------------- light leaks on the White Edge slot (p85) + Expired Film fog (p86, region 15; its colour piece is a dummy): 16 regions x (photo, live view) x (colour, mask) ----------------
# Piece LK0 + 4 * g + 2 * lv (colour), + 1 (mask); the 16 looks (leak.LOOKS) draw one or two regions each.  Photo pieces are drawn at the largest picture's region size and live-view
# pieces at the 1024-class size, so the decoder only ever scales down into the picture's region.  Stored at JPEG q90 in
# the free tails of the other COMMON resource groups (too big for res0).
import leak as LKM
LK0 = LP0 + 18
LK_Q = 87      # p107: was 90 (worst PSNR 49.6 dB); 87 frees 657 KB of the COMMON tails for the live-view film names
def lk_pieces():
    P = []
    for g, v in enumerate(LKM.REGIONS):
        for lv, full in ((0, LKM.FULL_ST), (1, LKM.FULL_LV)):
            c, m = LKM.render(v, LKM.region_size(full, v), 100 + g)
            tag = 'lk_%s_%s' % ('lv' if lv else 'st', v[0])
            P.append((tag + '_c', 'c', c)); P.append((tag + '_m', 'm', m.convert('RGB')))
    return P
_cache = None
def all_pieces():
    """ordered list of (name, kind, image): photo set 0..48, live-view set 49..97, live-view Film frames 98..107,
    live-view Polaroid text 108..125, light leaks + fog 126..189"""
    global _cache
    if _cache is None: _cache = piece_set(STILL, '') + piece_set(LIVE, 'lv_') + lv_frame_pieces() + lp_pieces()[0] + lk_pieces()
    return _cache
# ---------------- p105: film names on Film Edge (bottom band, centred) and Polaroid (second line under the date) ----------------
# one name per (art id, version); Film Edge in the film-edge font (upper case), Polaroid in the strip's model-line style
# ("Olympus E-PL8": Inter Medium 42, #555, cell 64, baseline 44, track 2, 4 px left pad).  Pieces NM0 + 2 k (Film Edge) and
# NM0 + 2 k + 1 (Polaroid); NMKT[(art id - 0x64) * 3 + version - 1] = k or 255.  Stored in the free COMMON tails + the end of res0 (JPEG q88 / q85).
NM_NAMES = [   # (art id, versions, Polaroid names per version); Film Edge = upper case.  p107: version I = "200" like the menu
    (0x64, ['PROVIA 200', 'PROVIA 400']), (0x65, ['VELVIA']), (0x66, ['ASTIA 200', 'ASTIA 400']), (0x67, ['REALA ACE']),
    (0x68, ['ACROS 200', 'ACROS 400']), (0x69, ['PRO Neg. Std 200', 'PRO Neg. Std 400', 'PRO Neg. Std 800']),
    (0x6a, ['CLASSIC CHROME 200', 'CLASSIC CHROME 400']), (0x6b, ['CLASSIC Neg. 200', 'CLASSIC Neg. 400']), (0x6c, ['SEPIA 200']),
    (0x6d, ['ETERNA 200', 'ETERNA 200 blk']), (0x77, ['ETERNA BLEACH 200', 'ETERNA BLEACH 400']), (0x78, ['PRO Neg. Hi 200', 'PRO Neg. Hi 400']),
    (0x79, ['KODAK GOLD 200', 'KODAK GOLD 400', 'KODAK GOLD MAX']), (0x7a, ['PARTIAL COLOR', 'PARTIAL COLOR', 'PARTIAL COLOR'])]
def nm_strings():
    S = []; kt = [255] * (23 * 3)
    for aid, names in NM_NAMES:
        for v, n in enumerate(names):
            if n not in S: S.append(n)
            kt[(aid - 0x64) * 3 + v] = S.index(n)
    return S, kt
def nm_fe(txt):
    """Film Edge name: film_glyph style (Liberation Sans Bold 64, ink + glow on the black rebate), 72 high, baseline 60,
    text centred in a 16-px multiple with >= 16 px on each side"""
    size = FSIZE['st']; ch_, bl = FCELL['st']; K = 4; f = ImageFont.truetype(FBOLD, size * K)
    tw = f.getlength(txt) / K; w = (int(tw) + 32 + 15) & ~15
    a = Image.new('L', (w * K, ch_ * K), 0); ImageDraw.Draw(a).text(((w - tw) / 2 * K, bl * K), txt, font=f, fill=255, anchor='ls')
    a = a.resize((w, ch_), Image.LANCZOS); al = np.asarray(a, float) / 255
    gl = np.asarray(a.filter(ImageFilter.GaussianBlur(6)), float) / 255 * 0.55
    B_, G_, I_ = (np.array(c, float) for c in (BLACK, F_GLOW, F_INK))
    col = B_ * (1 - gl[..., None]) + G_ * gl[..., None]
    col = col * (1 - al[..., None]) + I_ * al[..., None]
    return Image.fromarray(np.clip(np.round(col), 0, 255).astype(np.uint8))
NM_PO_W = 512
def nm_po(txt):
    """Polaroid name: as the p56 model glyph text_glyph('Olympus E-PL8', 'Inter-Medium.otf', 42, #555, 64, 44, track=2, left)"""
    K = 4; f = ImageFont.truetype(INTER + 'Inter-Medium.otf', 42 * K)
    adv = [f.getlength(c) for c in txt]; total = sum(adv) + 2 * K * (len(txt) - 1)
    w = NM_PO_W; assert int(total / K) + 2 + 4 <= w, txt     # p105: one width for all, so a shorter name covers a longer one
    im = Image.new('RGB', (w * K, 64 * K), (255, 255, 255)); d = ImageDraw.Draw(im); x = 4 * K   # (photo frame entries are reused)
    for c, a_ in zip(txt, adv): d.text((x, 44 * K), c, fill=MOD_INK, font=f, anchor='ls'); x += a_ + 2 * K
    return im.resize((w, 64), Image.LANCZOS)
def nm_fl(txt):
    """p107 live-view Film Edge name: film_glyph live-view style (Liberation Sans Bold 13, ink, no glow) on the black rebate, cell 16 /
    baseline 12, centred with >= 4 px on each side"""
    size = FSIZE['lv']; ch_, bl = FCELL['lv']; K = 8; f = ImageFont.truetype(FBOLD, size * K)
    tw = f.getlength(txt) / K; w = (int(tw) + 8 + 15) & ~15
    a = Image.new('L', (w * K, ch_ * K), 0); ImageDraw.Draw(a).text(((w - tw) / 2 * K, bl * K), txt, font=f, fill=255, anchor='ls')
    al = np.asarray(a.resize((w, ch_), Image.LANCZOS), float)[..., None] / 255
    col = np.array(BLACK, float) * (1 - al) + np.array(F_INK, float) * al
    return Image.fromarray(np.clip(np.round(col), 0, 255).astype(np.uint8))
def nm_pl(txt):
    """p107 live-view Polaroid name: the live-view model line style (lp_text Inter Medium 9, #555, cell 16, baseline 10, track 0.15)"""
    return lp_text(txt, 'Inter-Medium.otf', LP_MOD_PX, MOD_INK, LP_MOD_BASE, track=0.15)[0]
def nm_pieces():
    """NM0 + 2k / 2k + 1: photo Film Edge / Polaroid; NM0 + 2 NM_NS + 2k / 2k + 1: live-view Film Edge / Polaroid (p107)"""
    S, _ = nm_strings(); P = []
    for k, s in enumerate(S):
        P.append(('nm_fe_%d' % k, 'c', nm_fe(s.upper()))); P.append(('nm_po_%d' % k, 'c', nm_po(s)))
    for k, s in enumerate(S):
        P.append(('nm_fl_%d' % k, 'c', nm_fl(s.upper()))); P.append(('nm_pl_%d' % k, 'c', nm_pl(s)))
    return P
NM_NS = len(nm_strings()[0])
NM0 = LK0 + 64
_all0 = all_pieces
def all_pieces():
    global _cache
    if _cache is None or len(_cache) == NM0: _cache = None; base = _all0(); _cache = base + nm_pieces()
    return _cache
_pq0 = piece_q
def piece_q(name): return {'nm_fe': 88, 'nm_po': 85, 'nm_fl': 92, 'nm_pl': 92}.get(name[:5]) or _pq0(name)   # fits the free COMMON space
