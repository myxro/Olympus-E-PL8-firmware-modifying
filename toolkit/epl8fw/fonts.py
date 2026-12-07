"""OSD fonts (resources 35-68), decoded 2026-11-23.

Layout: [u32 p0][u32 p1] header; at p0 one 24-byte record per font face:
<u32 id, u32 cell_height, u32 glyph_base, u32 ?, u32 ?, u32 ?>; just before p0 a pointer to a 256-entry first-level
map (u32 per high byte -> page address); each page = 256 x <u32 info, u32 glyph_ptr>, info = (height << 16) | width.
Glyph = 4-byte header [h-1][((w-1) << 4) & 0xff][(w-1) >> 4][?] then a 2-bit-level RLE byte stream:
byte = level << 6 | (run - 1), level 0 transparent .. 3 full; rows are filled left to right, runs do not cross rows.
Runtime base of every font resource: 0xbfc8a000 (one font loaded at a time)."""
import struct

FONT_BASE = 0xBFC8A000


def glyph_stream(b, q, w, h):
    px = []
    pos = q + 4
    for _ in range(h):
        row = []
        while len(row) < w:
            v = b[pos]; pos += 1
            row += [v >> 6] * ((v & 63) + 1)
        if len(row) != w:
            raise ValueError("row overrun")
        px += row
    return px, pos - q


def parse(blob):
    p0, p1 = struct.unpack_from("<2I", blob, 0)
    a = p0 - FONT_BASE
    top = struct.unpack_from("<I", blob, a - 12)[0]
    glyphs = {}
    if not top:
        return glyphs
    first = struct.unpack_from("<256I", blob, top - FONT_BASE)
    for hi, page in enumerate(first):
        if not page:
            continue
        ent = struct.unpack_from("<512I", blob, page - FONT_BASE)
        for lo in range(256):
            info, ptr = ent[2 * lo], ent[2 * lo + 1]
            if ptr:
                glyphs[(hi << 8) | lo] = (info & 0xFFFF, info >> 16, ptr - FONT_BASE)
    return glyphs
