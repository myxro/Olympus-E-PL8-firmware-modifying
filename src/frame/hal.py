"""Halation v2 (p92).  p91 used the stock Star Light finder (a stamp at every bright point with a darker pixel within ~20 px,
every 2 px), and the 2D engine ADDS the stamps: test pictures 13 (PC050009) came out white-hot with orange rims, tens of times
too strong.  Now HAL places the stamps itself: the 1152-wide reduced photo (RGB, 3 B / px) is cut into 8 x 8 cells; per cell
s = sum over 16 samples (step 2) of max(0, Y - thr), Y = (R + 2 G + B) >> 2; a = min(255, s * KS >> 8) (KS: a = 255 at a
quarter of the cell fully above white), one stamp at the cell centre with colour = tint * a >> 8.  With stamps on an 8-px grid
the layer is a convolution of the highlight map with the sprite, so its strength can be set: inside a large highlight it is
(1/64) * sum_k 2 pi s_k^2 P_k * c / 255, at its edge half of that.  tint = the colour for a target edge glow (R channel).
Units: pixels of the 1152-wide reduced image (x 4 on the photo).  Sprite S = P1 exp(-r^2/2 s1^2) + P2 exp(-r^2/2 s2^2), stored
separably (t_k[d] = sqrt(256 P_k) exp(-d^2/2 s_k^2), S = (t1[dx] t1[dy] + t2[dx] t2[dy]) >> 8)."""
import math
CELL = 8
#        name               s1   P1   s2   P2   R   thr  edge glow (R)  tint ratios (R, G, B)
LOOKS = [('A red halo',      4.0, 80, 11.0, 60, 33, 215,  80,          (1.0, 0.20, 0.05)),
         ('B halo + bloom',  5.0, 70, 24.0, 14, 72, 215,  95,          (1.0, 0.42, 0.20)),
         ('C lights only',   3.0, 120, 9.0, 80, 30, 245,  100,         (1.0, 0.30, 0.08))]
RMAX = max(L[5] for L in LOOKS)

def tables(L):
    _, s1, p1, s2, p2, R = L[:6]
    t1 = [round(math.sqrt(256 * p1) * math.exp(-d * d / (2 * s1 * s1))) for d in range(R + 1)]
    t2 = [round(math.sqrt(256 * p2) * math.exp(-d * d / (2 * s2 * s2))) for d in range(R + 1)]
    assert max(t1) < 256 and max(t2) < 256
    return t1, t2

def sprite(L):
    t1, t2 = tables(L); R = L[5]
    return [[min(255, (t1[abs(x - R)] * t1[abs(y - R)] + t2[abs(x - R)] * t2[abs(y - R)]) >> 8) for x in range(2 * R)] for y in range(2 * R)]

def params(L):
    """tint (per-stamp colour at a = 255) and KS"""
    _, s1, p1, s2, p2, R, thr, edge, rat = L
    integ = 2 * math.pi * (s1 * s1 * p1 + s2 * s2 * p2)             # sum of the sprite (approx.)
    cR = edge * 2 * CELL * CELL * 255 / integ
    tint = tuple(min(255, round(cR * r)) for r in rat)
    full = 16 * (255 - thr)
    KS = min(65535, round(255 * 256 * 4 / full))
    return tint, KS

def inc():
    rows = []; data = []; off = 0
    for L in LOOKS:
        t1, t2 = tables(L); R, thr = L[5], L[6]; tint, KS = params(L)
        rows.append('\t.byte %d,%d,%d,%d,%d,0\n\t.short %d,%d\n' % (R, thr, tint[0], tint[1], tint[2], KS, off))
        data += t1 + t2; off += len(t1) + len(t2)
    s = '\t.set HAL_RMAX, %d\n\t.set HAL_CELL, %d\nHLOOK:\n' % (RMAX, CELL) + ''.join(rows)     # rows of 10 B
    s += 'HPROF:\t.byte %s\n' % ','.join(['255'] * RMAX + ['0'])
    s += 'HTAB:\t.byte %s\n' % ','.join(str(v) for v in data)
    return s

def stamps(rgb, L):
    """the camera code's cell scan on a reduced RGB image (uint8 h x w x 3): list of (x, y, (r, g, b))"""
    import numpy as np
    thr = L[6]; tint, KS = params(L); h, w = rgb.shape[:2]; out = []
    q = rgb.astype(np.int64); Y = (q[..., 0] + 2 * q[..., 1] + q[..., 2]) >> 2
    key = np.maximum(0, Y - thr)
    for cy in range(h // CELL):
        for cx in range(w // CELL):
            s = int(key[cy * CELL:(cy + 1) * CELL:2, cx * CELL:(cx + 1) * CELL:2].sum())
            if s == 0: continue
            a = min(255, (s * KS) >> 8)
            out.append((cx * CELL + CELL // 2, cy * CELL + CELL // 2, tuple((t * a) >> 8 for t in tint)))
    return out

def layer(shape, st, L):
    """additive layer the 2D engine would draw: sum of colour x sprite / 255 (crop: radius R, needs max colour >= 2)"""
    import numpy as np
    h, w = shape; R = L[5]; S = np.array(sprite(L), float) / 255; out = np.zeros((h + 2 * R, w + 2 * R, 3))
    for x, y, c in st:
        if max(c) < 2: continue
        out[y:y + 2 * R, x:x + 2 * R] += S[..., None] * np.array(c, float)
    return out[R:R + h, R:R + w]

if __name__ == '__main__':
    print(inc()[:400])
    for L in LOOKS:
        print(L[0], 'tint', params(L)[0], 'KS', params(L)[1], 'sprite peak', sprite(L)[L[5]][L[5]])
