"""High-level handle on a firmware image: blocks + OSD parser + safe rebuild."""
from . import container
from .osd import OSD, STOCK_BIN_SHA256


class Firmware:
    """fw = Firmware.load(path); edit fw.osd (bitmaps / strings / symbols); out = fw.build()

    build() writes the edited OSD back, repairs its checksum and refuses to continue unless
    the main block (0x100) and common-resources block (0x106) are byte-identical to the input
    and the result re-parses with all checksums valid."""

    def __init__(self, data):
        self.original = bytes(data)
        self.blocks = container.parse(self.original)
        self.is_stock = container.sha256(self.original) == STOCK_BIN_SHA256
        self.main = self._find(0x100)
        self.osd_block = self._find(0x101)
        self.common = self._find(0x106)
        self.osd = OSD(self.osd_block.payload, self.main.payload if self.main else None)
        self.main_data = bytearray(self.main.payload) if self.main else None   # edit for look patches

    @classmethod
    def load(cls, path):
        with open(path, "rb") as f:
            return cls(f.read())

    def _find(self, kind):
        for b in self.blocks:
            if b.kind == kind:
                return b
        if kind == 0x101:
            raise container.ContainerError("image has no OSD block (kind 0x101)")
        return None

    def build(self, allow_main=False):
        """allow_main=True also writes self.main_data (data-only look patches); otherwise the main block
        must stay byte-identical"""
        osd_new = bytes(self.osd.data)
        if osd_new != bytes(self.osd_block.payload):
            self.osd_block.set_payload(osd_new)
        if self.main is not None and bytes(self.main_data) != bytes(self.main.payload):
            if not allow_main:
                raise container.ContainerError("main block edited but allow_main is False")
            self.main.set_payload(bytes(self.main_data))
        out = container.build(self.blocks)
        if len(out) != len(self.original):
            raise container.ContainerError("rebuilt image changed size")
        chk = container.parse(out)                     # all checksums must be valid
        orig = container.parse(self.original)
        for a, b in zip(orig, chk):
            if a.kind == 0x100 and allow_main:
                continue
            if a.kind != 0x101 and bytes(a.payload) != bytes(b.payload):
                raise container.ContainerError("block %d (kind 0x%x) changed unexpectedly" % (a.index, a.kind))
            if (a.header != b.header) or (a.trailer[:28] != b.trailer[:28]):
                raise container.ContainerError("block %d header/trailer changed unexpectedly" % a.index)
        return out
