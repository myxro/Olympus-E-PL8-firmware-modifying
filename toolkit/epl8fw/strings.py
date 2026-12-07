"""Language string tables (OSD resources 1..34).

Layout [verified on all 34 tables]:
    [u32 p0][u32 p1]                       8-byte header; p0/p1 = runtime address of the start / end of the pointer table
    strings                                UTF-16LE, NUL-terminated, packed in index order from offset 8
    pointer table @ p0 - base              2536 x u32 absolute runtime addresses (base 0xbfd0a000 for every language)
    ~74 B zero, footer 'OlympusLanguage_xx...', zero padding up to the resource size

The string run is packed: there is no free room.  A rename therefore re-emits the whole run in index order
and rewrites all pointers.  The pointer table, header, footer and resource size never move, so the new run
must not be longer than (p0 - 8) bytes.  Tokens like @A034@ are inline symbol glyphs (see osd.symbol).
"""
import re
import struct

from .osd import STRING_BASE


class StringTableError(ValueError):
    pass


class StringTable:
    def __init__(self, osd, res):
        self.osd, self.res = osd, res
        r = osd.resources[res]
        self.off, self.size = r["offset"], r["size"]
        self.blob = bytes(osd.data[self.off:self.off + self.size])
        self.p0_addr, self.p1_addr = struct.unpack_from("<2I", self.blob, 0)
        self.base = STRING_BASE
        if not 0 < self.p0_addr - self.base < self.size:
            self.base = self._solve_base()
        self.p0 = self.p0_addr - self.base               # offset of the pointer table inside the resource
        self.count = (self.p1_addr - self.p0_addr) // 4
        self.ptrs = [struct.unpack_from("<I", self.blob, self.p0 + 4 * k)[0] - self.base for k in range(self.count)]
        self.raw = []                                     # bytes of every string including its NUL
        for q in self.ptrs:
            if not 0 <= q < self.size:
                raise StringTableError("res %d: pointer outside the resource" % res)
            z = q
            while self.blob[z:z + 2] != b"\0\0":
                z += 2
            self.raw.append(self.blob[q:z + 2])
        self.strings = [r_[:-2].decode("utf-16le") for r_ in self.raw]

    def _solve_base(self):
        hits = set()
        for t in range(0, len(self.blob) - 4, 2):
            e0, = struct.unpack_from("<I", self.blob, t)
            for k in (8, 10):
                if self.p0_addr - (e0 - k) == t:
                    hits.add(e0 - k)
        if len(hits) != 1:
            raise StringTableError("res %d: string base not unique %s" % (self.res, hits))
        return hits.pop()

    @property
    def capacity(self):
        """bytes available for the packed run (p0 - 8)"""
        return self.p0 - 8

    @property
    def used(self):
        return sum(len(r) for r in self.raw)

    def is_packed(self):
        """true when pointers are strictly increasing (each string stored once, in index order)"""
        return all(b > a for a, b in zip(self.ptrs, self.ptrs[1:])) and self.ptrs[0] >= 8

    def plan(self, edits):
        """edits: {index: new text}.  -> (new_blob or None, delta_bytes, free_after)"""
        if not self.is_packed():
            raise StringTableError("res %d: strings are not stored once in index order" % self.res)
        raws = list(self.raw)
        for i, text in edits.items():
            raws[i] = text.encode("utf-16le") + b"\0\0"
        total = sum(len(r) for r in raws)
        delta = total - self.used
        if total > self.capacity:
            return None, delta, self.capacity - total
        blob = bytearray(self.blob)
        pos, newptrs = 8, []
        for r in raws:
            blob[pos:pos + len(r)] = r
            newptrs.append(self.base + pos)
            pos += len(r)
        blob[pos:self.p0] = bytes(self.p0 - pos)
        for k, v in enumerate(newptrs):
            struct.pack_into("<I", blob, self.p0 + 4 * k, v)
        if bytes(blob[:8]) != self.blob[:8] or bytes(blob[self.p0 + 4 * self.count:]) != self.blob[self.p0 + 4 * self.count:]:
            raise StringTableError("res %d: header/footer would change" % self.res)
        return bytes(blob), delta, self.capacity - total

    def apply(self, edits):
        """apply edits to the OSD payload; returns (ok, delta, free_after).  ok=False leaves the table stock."""
        blob, delta, free = self.plan(edits)
        if blob is None:
            return False, delta, free
        self.osd.data[self.off:self.off + self.size] = blob
        return True, delta, free


# ---- name substitution helpers (used by the Fuji rename) ---------------------------------------------
_TOK = r"(?:@A[0-9A-Fa-f]{3,4}@)"
_RX = re.compile(r"^((?:" + _TOK + r"|\d+\.\s)*)(\s*)(.*?)(\s*)((?:" + _TOK + r")*)$", re.S)


def swap_core(s, new_name):
    """keep leading symbol tokens / 'N. ' list numbers and trailing symbol tokens (I / II / III), replace the rest"""
    m = _RX.match(s)
    if not m or not m.group(3):
        raise StringTableError("cannot split %r" % s)
    pre, ws, _core, ws2, suf = m.groups()
    return pre + ws + new_name + ws2 + suf
