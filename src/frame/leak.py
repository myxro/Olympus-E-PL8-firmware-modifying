"""Light-leak pictures for the White Edge slot.  p78: 8 variants (4 side leaks L, R, T, B; 4 corner burns TL, TR, BL, BR).
p85: + 8 more, after the Fujifilm X half / instax Evo "Light Leak" (random red / yellow bursts) and real film leaks: two
vertical streaks (S1, S2), a diagonal flare from the top-left corner (D), two round bursts (O1 at the top, O2 at the bottom
left), an end-of-roll double edge burn (E), a warm expired-film fog (H) and a prism flare from the right edge (P).
Each variant = one colour + one mask picture covering a region; the rest of the frame keeps the photo (mask 255).
Camera mixing: photo * m + colour * (1 - m).  Region: fw / fh of the picture in 1/256 (256 = whole side, stored as 0);
position px / py: 0 = left / top, 255 = right / bottom edge, else (free space) * p / 256."""
import numpy as np
from PIL import Image, ImageFilter
# A look draws one or two regions; every region = one colour + one mask picture (photo and live-view size).
REGIONS = [  # name, fw/256, fh/256, position x, position y (0 left / top, 255 right / bottom), kind
    ('L', 92, 256, 0, 0, 'side'), ('R', 92, 256, 255, 0, 'side'), ('T', 256, 102, 0, 0, 'side'), ('B', 256, 102, 0, 255, 'side'),
    ('TL', 141, 154, 0, 0, 'corner'), ('TR', 141, 154, 255, 0, 'corner'), ('BL', 141, 154, 0, 255, 'corner'), ('BR', 141, 154, 255, 255, 'corner'),
    ('S1', 72, 256, 44, 0, 'streak'), ('S2', 56, 256, 205, 0, 'streak'), ('D', 200, 188, 0, 0, 'flare'), ('O1', 150, 176, 168, 0, 'orb'),
    ('O2', 140, 168, 30, 255, 'orb'), ('P', 104, 256, 255, 0, 'prism'), ('Hg', 168, 180, 255, 255, 'haze'),
    ('F', 256, 256, 0, 0, 'fog')]                 # p86: Expired Film fog (mask picture only; the cast is a colour fill)
# The haze look first fills the whole mask with VEIL (photo weight 204 / 255) and the colour picture with HAZE (a warm fog
# over everything); its region's borders are the same veil, not pure photo.
VEIL = 204
HAZE = (255, 184, 115)
def yuyv(rgb):
    r, g, b = rgb; y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b; cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    Y, U, V = (int(round(min(255, max(0, q)))) for q in (y, cb, cr))
    return (V << 24) | (Y << 16) | (U << 8) | Y                        # bytes Y0 Cb Y1 Cr (the colour picture's YCbCr 4:2:2)
HAZE_C = yuyv(HAZE)
# p86 Expired Film (Shade Left & Right): uneven base fog (mask picture F) over a cast colour fill, one cast per photo at random
CASTS = [('Green', (86, 132, 98)), ('Red', (168, 74, 86)), ('Neutral', (138, 126, 110))]
COLS = [HAZE] + [c for _, c in CASTS]                                    # colour fill index 1.. (0 = none)
LKCOL = [yuyv(c) for c in COLS]
LOOKS = [  # name, regions, mask fill (255 = all photo), colour fill index | 0x80 = region A is a mask picture only
    ('L', (0,), 255, 0), ('R', (1,), 255, 0), ('T', (2,), 255, 0), ('B', (3,), 255, 0), ('TL', (4,), 255, 0), ('TR', (5,), 255, 0),
    ('BL', (6,), 255, 0), ('BR', (7,), 255, 0), ('S1', (8,), 255, 0), ('S2', (9,), 255, 0), ('D', (10,), 255, 0), ('O1', (11,), 255, 0),
    ('O2', (12,), 255, 0), ('E', (0, 1), 255, 0), ('H', (14,), VEIL, 1), ('P', (13,), 255, 0),
    ('EG', (15,), 255, 0x82), ('ER', (15,), 255, 0x83), ('EN', (15,), 255, 0x84)]
N = 16; EX_N = 3; NREG = len(REGIONS)
VARIANTS = REGIONS
FULL_ST = (4608, 3456); FULL_LV = (1024, 768)
def region_size(full, v):
    _, fw, fh, _, _, _ = v; W, H = full
    return ((W * fw // 256 + 15) & ~15, (H * fh // 256 + 7) & ~7)
def _noise(seed, shape, cells):
    rng = np.random.default_rng(seed); h, w = shape
    n = rng.random((max(2, h * cells // max(h, w)) + 2, max(2, w * cells // max(h, w)) + 2))
    return np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
def ramp(t, stops):
    """t in [0,1] -> colour along stops [(t, (r,g,b)), ...]"""
    out = np.zeros(t.shape + (3,), np.float32)
    for (t0, c0), (t1, c1) in zip(stops[:-1], stops[1:]):
        sel = (t >= t0) & (t <= t1); u = ((t - t0) / max(t1 - t0, 1e-6))[..., None]
        out[sel] = ((1 - u) * np.array(c0, np.float32) + u * np.array(c1, np.float32))[sel]
    return out
def render(v, size, seed):
    """colour (RGB uint8) and mask (L uint8) of variant v drawn at size (w, h) of its region"""
    name, fw, fh, px, py, kind = v; w, h = size; ax, ay = int(px == 255), int(py == 255)
    if kind not in ('side', 'corner'): return render2(v, size, seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if kind == 'side':
        vert = name in ('L', 'R')
        d = (xx / w if name == 'L' else (w - 1 - xx) / w) if vert else (yy / h if name == 'T' else (h - 1 - yy) / h)   # 0 at the edge
        along = (yy / h) if vert else (xx / w)
        n = _noise(seed, (h, w), 7); n2 = _noise(seed + 1, (h, w), 14)
        reach = 0.80 + 0.30 * (n - 0.5) + 0.20 * np.sin(along * 3.1 + seed) + 0.03 * (n2 - 0.5)       # fraction of the region depth
        t = np.clip(d / np.maximum(reach, 0.2), 0, 1)
        a = (1 - t) ** 2.2
        m = 1 - 0.80 * a
        col = ramp(t, [(0, (0.95, 0.20, 0.07)), (0.45, (1.0, 0.52, 0.14)), (1.0, (1.0, 0.86, 0.45))])
    else:
        cx = 0 if ax == 0 else w - 1; cy = 0 if ay == 0 else h - 1
        dx = np.abs(xx - cx) / w; dy = np.abs(yy - cy) / h
        n = _noise(seed, (h, w), 6)
        r = np.hypot(dx, dy * 0.95)
        core = np.clip(1 - r / (0.78 + 0.18 * (n - 0.5)), 0, 1) ** 1.3
        tail = np.clip(1 - dy / (0.22 + 0.10 * n), 0, 1) ** 2 * np.clip(1 - dx / 1.0, 0, 1) ** 1.2
        a = np.clip(np.maximum(core, 0.7 * tail), 0, 1)
        m = 1 - 0.93 * a
        c = np.where((core > 0.55)[..., None], np.array([1.0, 0.93, 0.70], np.float32),
                     np.where((core > 0.25)[..., None], np.array([1.0, 0.55, 0.12], np.float32), np.array([0.82, 0.16, 0.06], np.float32)))
        k = max(2, int(min(w, h) * 0.05))
        col = np.array(Image.fromarray((c * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k)), np.float32) / 255
    # the region's inner borders must be pure photo (seamless with the rest of the frame)
    fade = np.ones_like(m)
    e = 0.04
    if not (kind == 'side' and name in ('T', 'B')):
        fade *= np.clip(((xx / w) if ax == 1 else ((w - 1 - xx) / w)) / e, 0, 1) if not (kind == 'side' and name in ('L', 'R') and False) else 1
    if not (kind == 'side' and name in ('L', 'R')):
        fade *= np.clip(((yy / h) if ay == 1 else ((h - 1 - yy) / h)) / e, 0, 1)
    m = 1 - (1 - m) * fade
    colour = Image.fromarray(np.clip(col * 255 + 0.5, 0, 255).astype(np.uint8))
    mask = Image.fromarray(np.clip(m * 255 + 0.5, 0, 255).astype(np.uint8))
    return colour, mask
WARM = [(0.0, (0.80, 0.10, 0.05)), (0.35, (0.97, 0.32, 0.08)), (0.65, (1.0, 0.62, 0.18)), (0.88, (1.0, 0.86, 0.52)), (1.0, (1.0, 0.97, 0.86))]
PRISM = [(0.0, (0.45, 0.10, 0.55)), (0.22, (0.90, 0.20, 0.45)), (0.45, (1.0, 0.30, 0.12)), (0.68, (1.0, 0.66, 0.15)),
         (0.86, (1.0, 0.90, 0.45)), (1.0, (1.0, 0.98, 0.85))]
def _out(a, col, amax, xx, yy, w, h, keep=()):
    """mask / colour from leak strength a in [0, 1]; region borders not in keep fade to pure photo"""
    e = 0.05; fade = np.ones_like(a)
    if 'l' not in keep: fade *= np.clip((xx / w) / e, 0, 1)
    if 'r' not in keep: fade *= np.clip(((w - 1 - xx) / w) / e, 0, 1)
    if 't' not in keep: fade *= np.clip((yy / h) / e, 0, 1)
    if 'b' not in keep: fade *= np.clip(((h - 1 - yy) / h) / e, 0, 1)
    m = 1 - amax * np.clip(a, 0, 1) * fade
    colour = Image.fromarray(np.clip(col * 255 + 0.5, 0, 255).astype(np.uint8))
    mask = Image.fromarray(np.clip(m * 255 + 0.5, 0, 255).astype(np.uint8))
    return colour, mask
def render2(v, size, seed):
    """the p85 variants: smooth shapes (no fine noise, so the JPEGs stay small)"""
    name, fw, fh, px, py, kind = v; w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, t = xx / w, yy / h
    n = _noise(seed, (h, w), 5); n2 = _noise(seed + 7, (h, w), 3)
    if kind == 'streak':                       # vertical band, a little wavy, hot core, soft halo
        x0 = 0.5 + 0.07 * np.sin(t * 2.4 + seed) + 0.05 * (n2 - 0.5)
        sig = 0.17 + 0.04 * np.sin(t * 3.7 + 1.3 * seed) + 0.03 * (n - 0.5)
        d = np.abs(u - x0) / sig
        a = np.exp(-d ** 2) * (0.80 + 0.20 * np.sin(t * 1.7 + seed)) + 0.30 * np.exp(-(d / 1.8) ** 2)
        a = a * (0.60 + 0.40 * np.clip(1 - t * 0.6 + 0.3 * n, 0, 1)) * np.clip(np.minimum(u, 1 - u) / 0.22, 0, 1)
        col = ramp(np.clip(0.80 * a, 0, 1), WARM); return _out(a, col, 0.85, xx, yy, w, h, keep='tb')
    if kind == 'flare':                        # diagonal band from the top-left corner, warm, fading along its length
        ang = np.deg2rad(34); along = u * np.cos(ang) * (w / h) + t * np.sin(ang); along = along / along.max()
        across = (-u * np.sin(ang) * (w / h) + t * np.cos(ang)) * 1.0
        c0 = 0.02 + 0.10 * along
        d = np.abs(across - c0) / (0.12 + 0.14 * along)
        a = np.exp(-d ** 2) * np.clip(1 - along / (0.80 + 0.08 * n2), 0, 1) ** 1.3
        core = np.clip(1 - np.hypot(u * w / h, t) / 0.55, 0, 1) ** 1.4
        a = np.maximum(a, core) * (0.85 + 0.15 * n)
        col = ramp(np.clip(a, 0, 1), WARM); return _out(a, col, 0.92, xx, yy, w, h, keep='lt')
    if kind == 'orb':                          # round soft burst touching its edge (top or bottom)
        top = py != 255; cx, cy = 0.5, (0.0 if top else 1.0)
        R = 0.92 * min(0.5 * w / h, 1.0)                          # reaches 0 inside the region on every side
        r = np.hypot((u - cx) * w / h, (t - cy)) / (R * (1 + 0.10 * (n - 0.5)))
        a = np.clip(1 - r, 0, 1) ** 1.6 + 0.25 * np.clip(1 - r / 1.05, 0, 1) ** 3
        col = ramp(np.clip(a, 0, 1), WARM); return _out(a, col, 0.92, xx, yy, w, h, keep=('t' if top else 'b') + ('l' if px == 0 else ''))
    if kind == 'double':                       # end-of-roll burn on both sides
        dl, dr = u, 1 - u
        reach = 0.22 + 0.06 * np.sin(t * 2.9 + seed) + 0.05 * (n - 0.5)
        a = np.maximum(np.clip(1 - dl / reach, 0, 1) ** 1.8, 0.8 * np.clip(1 - dr / (reach * 0.8), 0, 1) ** 1.8)
        col = ramp(np.clip(a, 0, 1), WARM); return _out(a, col, 0.88, xx, yy, w, h, keep='lrtb')
    if kind == 'haze':                         # expired-film fog: the warm veil (filled), thicker towards the bottom right
        g = np.clip(1 - np.hypot((1 - u) * w / h * 0.75, 1 - t) / 1.0, 0, 1)
        g = g * g * (3 - 2 * g) * (0.9 + 0.2 * (n - 0.5))
        e = 0.06; fade = np.clip(u / e, 0, 1) * np.clip(t / e, 0, 1)      # left / top borders: exactly the veil
        g = g * fade
        veil = 1 - VEIL / 255
        a = veil + (0.62 - veil) * g                                     # 1 - photo weight
        hz = np.array(HAZE, np.float32) / 255; hot = np.array((1.0, 0.80, 0.55), np.float32)
        col = hz[None, None] * (1 - g[..., None]) + hot[None, None] * g[..., None]
        m = 1 - a
        return (Image.fromarray(np.clip(col * 255 + 0.5, 0, 255).astype(np.uint8)),
                Image.fromarray(np.clip(m * 255 + 0.5, 0, 255).astype(np.uint8)))
    if kind == 'fog':                          # Expired Film: base fog, light in the middle, heavier to the edges / in patches
        yy2, xx2 = np.mgrid[0:h, 0:w].astype(np.float32); uu, vv = xx2 / w - 0.5, yy2 / h - 0.5
        r = np.sqrt(uu ** 2 + (vv * 1.25) ** 2) / 0.62
        nn = _noise(seed, (h, w), 7)
        k = np.clip(r, 0, 1) ** 2.2 * 0.75 + 0.25 * nn
        m = 0.86 - (0.86 - 0.62) * np.clip(k, 0, 1)
        return Image.new('RGB', (16, 8)), Image.fromarray(np.clip(m * 255 + 0.5, 0, 255).astype(np.uint8))
    if kind == 'prism':                        # prism flare from the right edge: colour bands across the depth
        d = (1 - u)                            # 0 at the right edge
        reach = 0.85 + 0.15 * np.sin(t * 2.2 + seed) + 0.10 * (n - 0.5)
        tt = np.clip(d / reach, 0, 1)
        a = (1 - tt) ** 1.3 * (0.80 + 0.20 * np.sin(t * 4.1 + seed))
        col = ramp(np.clip(1 - tt, 0, 1), PRISM); return _out(a, col, 0.85, xx, yy, w, h, keep='rtb')
    raise ValueError(kind)
def _pos(free, p):
    return 0 if p == 0 else free if p == 255 else (free * p >> 8) & ~1
def place(v, pic):
    """region rect (x, y, w, h) of variant v in a picture of size pic (same maths as the camera code)"""
    name, fw, fh, px, py, kind = v; PW, PH = pic
    w = (PW * fw >> 8) & ~1; h = (PH * fh >> 8) & ~1             # fw / fh 256 = the whole side (stored as 0)
    return (_pos(PW - w, px), _pos(PH - h, py), w, h)

def look_layers(li, pic, seed0=100):
    """(mask fill, colour fill RGB or None, [(rect, colour, mask)]) of look li in a picture of size pic, at that size"""
    name, regs, mfill, cf = LOOKS[li]; out = []
    for g in regs:
        r = REGIONS[g]; x, y, w, h = place(r, pic); c, m = render(r, (w, h), seed0 + g)
        out.append(((x, y, w, h), None if (cf & 0x80 and g == regs[0]) else c, m))
    return mfill, (COLS[(cf & 0x7f) - 1] if cf & 0x7f else None), out
def apply_look(photo, li, seed0=100):
    """photo (PIL RGB) with look li, rendered directly at the photo's size (preview)"""
    W, H = photo.size; mfill, cf, layers = look_layers(li, (W, H), seed0)
    P = np.asarray(photo, np.float32); col = np.zeros_like(P); msk = np.full((H, W), mfill / 255, np.float32)
    if cf is not None: col[:] = np.array(cf, np.float32)
    for (x, y, w, h), c, m in layers:
        if c is not None: col[y:y + h, x:x + w] = np.asarray(c, np.float32)
        msk[y:y + h, x:x + w] = np.asarray(m, np.float32) / 255
    return Image.fromarray(np.clip(P * msk[..., None] + col * (1 - msk[..., None]), 0, 255).astype(np.uint8))
