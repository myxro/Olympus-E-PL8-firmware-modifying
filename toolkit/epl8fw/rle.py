"""Olympus OSD bitmap stream codec (bitmaps, 2-bit symbols, font glyphs).

Stream layout [verified on all 3141 + 428 bitmaps and 272 symbols of E-PL8 1.1.0]:

    byte 0   : (height-1) & 0xFF
    byte 1   : ((height-1) >> 8) & 3  |  ((width-1) & 15) << 4        (bits 2-3 must be 0)
    byte 2   : (width-1) >> 4                                          (bits 6-7 must be 0)
    byte 3   : mode
    then     : little-endian 64-bit groups, each holding floor(64 / token_bits) tokens, token 0 in the
               lowest bits; unused top bits of a group are 0.  The LAST group is truncated to the bytes
               really needed.  Token = (index << run_bits) | (run - 1).  Runs may cross row ends and
               are limited only by the total pixel count.  Pixel order: row-major, top row first.

    mode  index bits  run bits  token bits  tokens/group   used by
      1        2         2          4           16         2-bit symbols (A0xx glyph levels 0..3)
      2        4         4          8            8         E-PL8 4-bit bitmaps (428 of them)
      3        8         2         10            6         E-PL8 8-bit bitmaps (3141 of them)
      9        2         6          8            8         font glyphs (E-P7; not used here)
     10        4         4          8            8         E-P7 mode 10 (same layout as mode 2)
     11        8         4         12            5         E-P7

A stream must fit inside its original extent (descriptor field `encoded_bytes`); the rest of the extent is
zero padding.  The descriptor is not changed when a stream is replaced.
"""
from itertools import groupby

MODES = {1: (2, 2, 4), 2: (4, 4, 8), 3: (8, 2, 10), 9: (2, 6, 8), 10: (4, 4, 8), 11: (8, 4, 12)}


class RleError(ValueError):
    pass


def header(data):
    """-> (width, height, mode) from the 4-byte stream header"""
    if len(data) < 4:
        raise RleError("stream shorter than its header")
    h = (data[0] | ((data[1] & 3) << 8)) + 1
    w = ((data[1] >> 4) | ((data[2] & 63) << 4)) + 1
    return w, h, data[3]


def decode(data, width=None, height=None, exact=True):
    """Decode one stream -> (pixels bytes w*h, width, height, mode, used_bytes).

    exact=True  : `data` is the whole extent; everything after the last token must be zero.
    exact=False : `data` may continue with other data (packed glyph streams)."""
    w, h, mode = header(data)
    if width is not None and (w, h) != (width, height):
        raise RleError("header %dx%d != descriptor %dx%d" % (w, h, width, height))
    if mode not in MODES:
        raise RleError("unsupported stream mode %d" % mode)
    ibits, rbits, tbits = MODES[mode]
    per = 64 // tbits
    rmask, tmask = (1 << rbits) - 1, (1 << tbits) - 1
    total = w * h
    out = bytearray()
    pos = 4
    ntok = 0
    word = 0
    slot = per - 1
    while len(out) < total:
        chunk = data[pos:pos + 8]
        need = (tbits + 7) // 8
        if len(chunk) < need:
            raise RleError("truncated after %d/%d pixels" % (len(out), total))
        word = int.from_bytes(chunk, "little")
        if len(chunk) == 8 and word >> (tbits * per):
            raise RleError("nonzero group padding")
        for slot in range(per):
            if len(chunk) < (tbits * (slot + 1) + 7) // 8:
                raise RleError("truncated after %d/%d pixels" % (len(out), total))
            tok = (word >> (tbits * slot)) & tmask
            run = (tok & rmask) + 1
            if len(out) + run > total:
                raise RleError("run crosses the declared image end")
            out += bytes((tok >> rbits,)) * run
            ntok += 1
            if len(out) >= total:
                break
        group_pos = pos
        pos += 8
    used_bits = 32 + 64 * ((ntok - 1) // per) + tbits * ((ntok - 1) % per + 1)
    used = (used_bits + 7) // 8
    if exact:
        if slot + 1 < per and word >> (tbits * (slot + 1)):
            raise RleError("nonzero bits after the last token")
        if any(data[group_pos + 8:]):
            raise RleError("nonzero trailing padding")
    return bytes(out), w, h, mode, used


def encode(pixels, width, height, mode, row_runs=False):
    """Encode row-major pixel indices -> stream bytes (last group truncated, no padding).

    row_runs=False (default) lets runs cross row ends (what the camera-tested v3..v6 icons used);
    row_runs=True ends every run at the row end (slightly longer)."""
    if mode not in MODES:
        raise RleError("unsupported stream mode %d" % mode)
    pixels = bytes(pixels)
    if len(pixels) != width * height:
        raise RleError("pixel count %d != %dx%d" % (len(pixels), width, height))
    ibits, rbits, tbits = MODES[mode]
    if pixels and max(pixels) >= (1 << ibits):
        raise RleError("pixel index %d does not fit %d bits (mode %d)" % (max(pixels), ibits, mode))
    per, maxrun = 64 // tbits, 1 << rbits
    toks = []
    rows = [pixels[y * width:(y + 1) * width] for y in range(height)] if row_runs else [pixels]
    for row in rows:
        for v, g in groupby(row):
            n = sum(1 for _ in g)
            while n:
                r = min(n, maxrun)
                toks.append((v << rbits) | (r - 1))
                n -= r
    out = bytearray(bytes(((height - 1) & 255, (((height - 1) >> 8) & 3) | (((width - 1) & 15) << 4),
                           ((width - 1) >> 4) & 63, mode)))
    for g in range(0, len(toks), per):
        chunk = toks[g:g + per]
        word = 0
        for s, t in enumerate(chunk):
            word |= t << (tbits * s)
        nbytes = 8 if len(chunk) == per else (tbits * len(chunk) + 7) // 8
        out += word.to_bytes(8, "little")[:nbytes]
    return bytes(out)


def fit(pixels, width, height, mode, extent, row_runs=False):
    """encode() and zero-pad to `extent`; returns None when it does not fit."""
    s = encode(pixels, width, height, mode, row_runs)
    if len(s) > extent:
        return None
    return s + bytes(extent - len(s))


def min_tokens(width, height, mode):
    """lower bound of tokens for a w*h bitmap (every run is at most 2**run_bits pixels)"""
    return -(-width * height // (1 << MODES[mode][1]))
