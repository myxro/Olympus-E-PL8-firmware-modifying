"""Parser / patcher for the OSD block (container kind 0x101) of the E-PL8 1.1.0 firmware.

Layout [verified]:
  * Block payload address 0x41500020 (= container header address 0x41500000 + 32).  All pointers inside the
    block are absolute addresses in that space.
  * Directory: 128 x 16-byte records <address, size, 0, 0> at offset 0 (70 used).
      res 0        bitmap bank, file offset 0x7e0, runtime base 0xbf04a000
      res 1..34    language string tables (English = 8, Romanian = 26), runtime base 0xbfd0a000 each
      res 35..68   fonts (40-42 px glyph cells; glyph streams, not used by these tools)
      res 69       extra bitmap bank, runtime base 0xbf54a000
  * Bank 0 header: 5 x u32; word0 = runtime address of the symbol-pointer table, word4 = of the bitmap-pointer
    table.  Bitmap count = (word0 - word4) / 4 = 3570 (3569 rle + placeholders).  A bitmap descriptor
    (20 B, 24 B for fmt 14):  <6H2I = fmt, w, h, field6 (= index bits), r1, r2, encoded_bytes, payload_ptr>.
    fmt 5 / 14 = RLE bitmap (428 of them are 4-bit 'mode 2'), fmt 1 with zeros = placeholder.
  * Symbols (@A0xx@ inline glyphs, 272 of them): descriptor <HHI = w, h, stream_ptr>; the 2-bit stream ends where
    the descriptor starts (length = descriptor - stream_ptr).
  * Palettes live in the MAIN block: [u32 0x100][u32 self-0x408][256 x u32 AARRGGBB], entry 0 = 00ffffff,
    0x01010101 = unpopulated entry.  Main base for decoded offset 0 is 0x7d971020.  Which palette a screen
    uses is NOT known; candidates: #10 (selected yellow-green strip glyphs), #0 / #1 (white UI).
"""
import re
import struct

from . import rle

COMPONENT_ADDR = 0x41500020        # runtime address of OSD payload offset 0
MAIN_BASE = 0x7D971020             # runtime address of main payload offset 0
BANK0_BASE = 0xBF04A000
BANK69_BASE = 0xBF54A000
STRING_BASE = 0xBFD0A000
STOCK_BIN_SHA256 = "923aab3d8e761c3b4a3108bcc6059b10ff6a9055a0630e0aea8a4707c59daeeb"


class OsdError(ValueError):
    pass


def argb_to_rgba(v):
    if v == 0x01010101:
        return (255, 0, 255, 255)           # unpopulated entry shown magenta
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255, v >> 24)


class OSD:
    def __init__(self, payload, main_payload=None):
        self.data = bytearray(payload)
        self.main = main_payload
        self.orig = bytes(payload)
        self.resources = self._directory()
        r0 = self.resources[0]
        self.bank0 = r0
        hdr = struct.unpack_from("<5I", self.data, r0["offset"])
        self.symbol_table, self.bitmap_table = hdr[0], hdr[4]
        self.bitmap_count = (self.symbol_table - self.bitmap_table) // 4
        self.base0, self.base69 = BANK0_BASE, BANK69_BASE
        self._check_bases()
        self._palettes = None

    # ---- directory / addressing ------------------------------------------------------------------
    def _directory(self):
        first, = struct.unpack_from("<I", self.data, 0)
        n = (first - COMPONENT_ADDR) // 16
        out = {}
        for i in range(n):
            p, size, x, y = struct.unpack_from("<4I", self.data, 16 * i)
            if size == 0:
                continue
            if x or y:
                raise OsdError("directory record %d has reserved words set" % i)
            off = p - COMPONENT_ADDR
            if not (16 * n <= off and off + size <= len(self.data)):
                raise OsdError("directory record %d out of bounds" % i)
            out[i] = dict(index=i, address=p, offset=off, size=size)
        return out

    def _bank(self, pointer):
        for res, base in ((0, self.base0), (69, self.base69)):
            r = self.resources[res]
            if 0 <= pointer - base < r["size"]:
                return r, pointer - base
        return None, None

    def _check_bases(self):
        """the hard-coded bank bases must make descriptor 0..n point at sane streams"""
        for i in range(0, self.bitmap_count, 97):
            d = self.descriptor(i)
            if d["kind"] == "rle":
                data = self.read(d["payload"], d["encoded_bytes"])
                if rle.header(data)[:2] != (d["width"], d["height"]):
                    raise OsdError("bank base check failed at bitmap %d - not an E-PL8 1.1.0 OSD?" % i)

    def read(self, pointer, size):
        r, off = self._bank(pointer)
        if r is None or off + size > r["size"]:
            raise OsdError("pointer 0x%x+%d outside the bitmap banks" % (pointer, size))
        return bytes(self.data[r["offset"] + off:r["offset"] + off + size])

    def file_offset(self, pointer):
        """OSD payload offset of a runtime pointer into bank 0 / 69 (None if outside)"""
        r, off = self._bank(pointer)
        return None if r is None else r["offset"] + off

    # ---- bitmaps ---------------------------------------------------------------------------------
    def descriptor(self, index):
        if not 0 <= index < self.bitmap_count:
            raise IndexError(index)
        p, = struct.unpack("<I", self.read(self.bitmap_table + 4 * index, 4))
        if p == 0:
            return dict(id=index, descriptor=0, kind="null")
        fmt, w, h, f6, u1, u2, size, payload = struct.unpack("<6H2I", self.read(p, 20))
        row = dict(id=index, descriptor=p, descriptor_offset=self.file_offset(p), fmt=fmt, width=w, height=h,
                   field6=f6, encoded_bytes=size, payload=payload)
        if fmt == 1 and not (w or h or size or payload):
            row["kind"] = "placeholder"
        elif fmt in (5, 14) and payload:
            row["kind"] = "rle"
            row["payload_offset"] = self.file_offset(payload)
        else:
            row["kind"] = "unknown"
        return row

    def stream_bytes(self, d):
        return self.read(d["payload"], d["encoded_bytes"])

    def decode_bitmap(self, index):
        """-> (pixels, descriptor)"""
        d = self.descriptor(index)
        if d["kind"] != "rle":
            raise OsdError("bitmap %d is %s" % (index, d["kind"]))
        px, w, h, mode, _ = rle.decode(self.stream_bytes(d), d["width"], d["height"])
        if rle.MODES[mode][0] != d["field6"]:
            raise OsdError("bitmap %d: field6 %d != mode %d index bits" % (index, d["field6"], mode))
        d["mode"] = mode
        return px, d

    def replace_bitmap(self, index, pixels, row_runs=False):
        """Re-encode `pixels` (row-major indices, same size) in place inside the original extent."""
        px, d = self.decode_bitmap(index)
        s = rle.fit(pixels, d["width"], d["height"], d["mode"], d["encoded_bytes"], row_runs)
        if s is None:
            need = len(rle.encode(pixels, d["width"], d["height"], d["mode"], row_runs))
            raise OsdError("bitmap %d does not fit: stream %d B > extent %d B (simplify the image)" %
                           (index, need, d["encoded_bytes"]))
        o = d["payload_offset"]
        self.data[o:o + len(s)] = s
        return dict(id=index, offset=o, extent=d["encoded_bytes"], used=len(rle.encode(pixels, d["width"], d["height"], d["mode"], row_runs)))

    # ---- symbols ---------------------------------------------------------------------------------
    @property
    def symbol_count(self):
        n = 0
        r0 = self.resources[0]
        while True:
            p, = struct.unpack("<I", self.read(self.symbol_table + 4 * n, 4))
            if not self.base0 <= p < self.base0 + r0["size"]:
                return n
            n += 1

    def symbol(self, index):
        p, = struct.unpack("<I", self.read(self.symbol_table + 4 * index, 4))
        w, h, ptr = struct.unpack("<HHI", self.read(p, 8))
        if not ptr < p:
            raise OsdError("symbol stream does not precede its descriptor")
        data = self.read(ptr, p - ptr)
        px, _w, _h, mode, _u = rle.decode(data, w, h)
        return dict(code="A%03X" % index, token="@A%03X@" % index, width=w, height=h, mode=mode,
                    payload_offset=self.file_offset(ptr), encoded_bytes=len(data)), px

    def replace_symbol(self, index, pixels, row_runs=False):
        d, _ = self.symbol(index)
        s = rle.fit(pixels, d["width"], d["height"], d["mode"], d["encoded_bytes"], row_runs)
        if s is None:
            raise OsdError("symbol A%03X does not fit in %d B" % (index, d["encoded_bytes"]))
        o = d["payload_offset"]
        self.data[o:o + len(s)] = s
        return dict(code=d["code"], offset=o, extent=d["encoded_bytes"])

    # ---- palettes (from main) ---------------------------------------------------------------------
    def palettes(self):
        if self.main is None:
            raise OsdError("main block payload needed for palettes")
        if self._palettes is None:
            m, out = bytes(self.main), []
            for hit in re.finditer(rb"\x00\x01\x00\x00....\xff\xff\xff\x00", m, re.DOTALL):
                off = hit.start() + 8
                if off % 4 or off + 1024 > len(m):
                    continue
                addr = MAIN_BASE + off
                if struct.unpack_from("<I", m, off - 4)[0] == addr - 0x408:
                    ent = list(struct.unpack_from("<256I", m, off))
                    out.append(dict(index=len(out), address=addr, offset=off, entries=ent,
                                    populated=sum(e != 0x01010101 for e in ent)))
            self._palettes = out
        return self._palettes

    # ---- strings ---------------------------------------------------------------------------------
    def string_resources(self):
        return [i for i in range(1, 35) if i in self.resources]

    def table(self, res):
        from .strings import StringTable
        return StringTable(self, res)

    def diff_spans(self, chunk=4096, merge_gap=32):
        """byte ranges (start, end) of the payload that differ from the original (see spans())"""
        return spans(self.orig, self.data, chunk, merge_gap)

    def resource_map(self):
        """{(start, end): name} of every bitmap stream, symbol stream and string table (OSD payload offsets)"""
        out = {}
        for res in self.string_resources():
            r = self.resources[res]
            out[(r["offset"], r["offset"] + r["size"])] = "string table res %d" % res
        for i in range(self.bitmap_count):
            d = self.descriptor(i)
            if d["kind"] == "rle":
                out[(d["payload_offset"], d["payload_offset"] + d["encoded_bytes"])] = "bitmap %d" % i
        for i in range(self.symbol_count):
            d, _ = self.symbol(i)
            out[(d["payload_offset"], d["payload_offset"] + d["encoded_bytes"])] = "symbol %s" % d["code"]
        return out


def spans(a, b, chunk=4096, merge_gap=32):
    """differing byte ranges between two equal-length buffers; ranges closer than merge_gap are merged"""
    out = []
    for c in range(0, len(a), chunk):
        if a[c:c + chunk] == b[c:c + chunk]:
            continue
        for i in range(c, min(c + chunk, len(a))):
            if a[i] != b[i]:
                if out and i - out[-1][1] <= merge_gap:
                    out[-1] = (out[-1][0], i + 1)
                else:
                    out.append((i, i + 1))
    return out
