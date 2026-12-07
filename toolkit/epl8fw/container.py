"""Olympus 'OE' firmware container: descramble / scramble, checksum, block parse / build.

Format (verified on E-PL8 1.1.0, 66,060,288 bytes, 3 blocks; same scheme as E-P7 / PEN-F, documented by
Altsoph and mx3 in CHDK forum thread 2471 and implemented in fishcu/oly_fw_analysis):

    block   = header (32 B) | scrambled payload (size B) | trailer (32 B)
    header  : 'OE' | model (12 60) | ... | u32 address @8 | u32 payload size @12 | u16 version @16 |
              u16 kind @20 | ... | u32 @28 = 0
    trailer : header[0:28] | u32 checksum @28
    scramble: every byte is inverted (x ^ 0xFF) and, inside each 16-byte lane group, byte positions are
              permuted:  decoded[i] = ~encoded[DECODE_ORDER[i]]  (see below)
    checksum: 32-bit little-endian word sum over header + DECODED payload + trailer must be 0 (mod 2**32).

There is no encryption and there are no keys: only the inversion + permutation above.
"""
import hashlib
import struct
import sys
from array import array

DECODE_ORDER = (1, 3, 0, 2, 6, 4, 7, 5, 11, 10, 9, 8, 13, 14, 12, 15)
_INV = bytes(i ^ 0xFF for i in range(256))
BLOCK_KINDS = {0x100: "main program (MN103 code + data)", 0x101: "OSD (bitmaps, symbols, strings, fonts)",
               0x106: "common resources (LUT / noise tables, mask JPEGs)"}


class ContainerError(ValueError):
    pass


def descramble(enc):
    """scrambled payload bytes -> decoded payload bytes"""
    if len(enc) % 16:
        raise ContainerError("payload is not a multiple of 16 bytes")
    out = bytearray(len(enc))
    for dst, src in enumerate(DECODE_ORDER):
        out[dst::16] = enc[src::16].translate(_INV)
    return bytes(out)


def scramble(dec):
    """decoded payload bytes -> scrambled payload bytes (exact inverse of descramble)"""
    if len(dec) % 16:
        raise ContainerError("payload is not a multiple of 16 bytes")
    out = bytearray(len(dec))
    for src, dst in enumerate(DECODE_ORDER):
        out[dst::16] = dec[src::16].translate(_INV)
    return bytes(out)


def sum32(data):
    if len(data) % 4:
        raise ContainerError("checksum data is not a multiple of 4 bytes")
    words = array("I")
    if words.itemsize != 4:
        raise ContainerError("host unsigned int is not 32 bit")
    words.frombytes(bytes(data))
    if sys.byteorder != "little":
        words.byteswap()
    return sum(words) & 0xFFFFFFFF


def sha256(data):
    return hashlib.sha256(bytes(data)).hexdigest()


class Block:
    """One container block.  `payload` is the DECODED payload (bytes or bytearray)."""

    def __init__(self, index, offset, header, payload, trailer):
        self.index, self.offset = index, offset
        self.header, self.payload, self.trailer = bytes(header), payload, bytes(trailer)

    # header fields
    @property
    def address(self):
        return struct.unpack_from("<I", self.header, 8)[0]

    @property
    def size(self):
        return struct.unpack_from("<I", self.header, 12)[0]

    @property
    def version_raw(self):
        return struct.unpack_from("<H", self.header, 16)[0]

    @property
    def kind(self):
        return struct.unpack_from("<H", self.header, 20)[0]

    @property
    def stored_checksum(self):
        return struct.unpack_from("<I", self.trailer, 28)[0]

    def computed_checksum(self):
        """the checksum word the trailer SHOULD hold for the current payload"""
        t = bytearray(self.trailer)
        t[28:32] = b"\0\0\0\0"
        return (-(sum32(self.header) + sum32(self.payload) + sum32(t))) & 0xFFFFFFFF

    def checksum_ok(self):
        return (sum32(self.header) + sum32(self.payload) + sum32(self.trailer)) & 0xFFFFFFFF == 0

    def recompute_checksum(self):
        """rewrite trailer[28:32] so that the block checksums to zero"""
        t = bytearray(self.trailer)
        t[28:32] = struct.pack("<I", self.computed_checksum())
        self.trailer = bytes(t)

    def set_payload(self, new_payload):
        """replace the decoded payload (same size only) and repair the checksum"""
        if len(new_payload) != len(self.payload):
            raise ContainerError("replacement payload must keep the size (%d != %d)" % (len(new_payload), len(self.payload)))
        self.payload = new_payload
        self.recompute_checksum()

    def to_bytes(self):
        return self.header + scramble(bytes(self.payload)) + self.trailer

    def describe(self):
        return dict(index=self.index, container_offset=hex(self.offset), kind=hex(self.kind),
                    role=BLOCK_KINDS.get(self.kind, "?"), header_address=hex(self.address),
                    payload_address=hex(self.address + 32), payload_size=len(self.payload),
                    version_raw=hex(self.version_raw), stored_checksum=hex(self.stored_checksum),
                    computed_checksum=hex(self.computed_checksum()), checksum_ok=self.checksum_ok(),
                    decoded_sha256=sha256(self.payload))


def parse(data, verify=True):
    """Split a firmware image into Blocks (decoded payloads).  verify=False tolerates bad checksums
    (use it to repair a file whose payload was edited by other tools)."""
    if not data:
        raise ContainerError("empty image")
    blocks, off, model = [], 0, None
    while off < len(data):
        if len(data) - off < 64:
            raise ContainerError("truncated block at 0x%x" % off)
        header = bytes(data[off:off + 32])
        if header[:2] != b"OE":
            raise ContainerError("bad signature at 0x%x (only scrambled 'OE' blocks are supported)" % off)
        if struct.unpack_from("<H", header, 20)[0] == 0:
            raise ContainerError("unscrambled block at 0x%x is not supported" % off)
        if model is None:
            model = header[2:4]
        elif model != header[2:4]:
            raise ContainerError("mixed model ids at 0x%x" % off)
        size = struct.unpack_from("<I", header, 12)[0]
        if not size or size % 16:
            raise ContainerError("invalid payload size at 0x%x" % off)
        end = off + size + 64
        if end > len(data):
            raise ContainerError("payload exceeds image at 0x%x" % off)
        trailer = bytes(data[end - 32:end])
        if verify and header[:28] != trailer[:28]:
            raise ContainerError("header/trailer mismatch at 0x%x" % off)
        payload = descramble(bytes(data[off + 32:end - 32]))
        blk = Block(len(blocks), off, header, payload, trailer)
        if verify and not blk.checksum_ok():
            raise ContainerError("checksum mismatch in block %d at 0x%x" % (len(blocks), off))
        blocks.append(blk)
        off = end
    return blocks


def build(blocks):
    return b"".join(b.to_bytes() for b in blocks)


def make_sd_package(firmware_bytes, out_dir, name="E1269999.BIN"):
    """Write <out_dir>/DCOLYMP/<name>.  Camera-proven route (E-PL8, 2026-11-20): copy DCOLYMP to the SD
    card root, insert, hold OK while switching the camera on.  Keep a stock restore card ready."""
    import os
    d = os.path.join(out_dir, "DCOLYMP")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "wb") as f:
        f.write(firmware_bytes)
    return p
