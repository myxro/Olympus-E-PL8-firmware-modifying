# epl8_toolkit - standalone tools for the Olympus E-PL8 firmware 1.1.0

Pure Python 3.8+ (tested with 3.11), standard library only. **Pillow is needed only for PNG import/export**
(`pip install pillow`). No network access, no cloud calls, no keys. Written for the stock image
`OLY_E_126_1100_0000_0000.BIN` (66,060,288 bytes, SHA-256 `923aab3d8e761c3b4a3108bcc6059b10ff6a9055a0630e0aea8a4707c59daeeb`).
The tools never modify their input file.

```
python3 selftest.py  OLY_E_126_1100_0000_0000.BIN          # 21 checks, ~25 s - run this first
python3 epl8_inspect.py info   OLY_E_126_1100_0000_0000.BIN
python3 epl8_inspect.py art    OLY_E_126_1100_0000_0000.BIN   # the 14 art filters: names, labels, bitmap ids
python3 epl8_unpack.py  unpack OLY_E_126_1100_0000_0000.BIN work/dec
python3 epl8_patch.py   rename-fuji OLY_E_126_1100_0000_0000.BIN -o out.BIN --sd-dir sd/
python3 epl8_checksum.py verify out.BIN
```

| Script | Purpose |
|---|---|
| `epl8_unpack.py` | `unpack` (decode the 3 blocks to files + manifest.json), `repack` (re-scramble edited same-size blocks, fix checksums), `sd` (write `DCOLYMP/E1269999.BIN`) |
| `epl8_inspect.py` | read-only: `info dir palettes bitmap export symbols strings find art diff` |
| `epl8_patch.py` | `strings`, `rename-fuji`, `bitmap`, `symbol`, `batch recipe.json`; every run re-validates all checksums and proves blocks 0x100/0x106 are untouched |
| `epl8_checksum.py` | `verify` / `fix` the per-block 32-bit checksum word |
| `selftest.py` | regression test against your stock BIN |
| `recipes/marker_probe.py` | builds the (never flashed) marker probe for the live-view "ART n I / Effect Off" indicator |
| `epl8fw/` | the library: `container.py` (OE blocks, scramble, checksum), `rle.py` (bitmap codec), `osd.py` (OSD parser), `strings.py` (string-table rebuild), `image.py` (safe rebuild), `images.py` (PNG helpers), `fuji.py` (slot/name tables) |

## Bitmaps as PNG
`epl8_inspect.py export FW OUTDIR --ids 1188` writes **palette-mode PNGs whose pixel values are the firmware's raw
palette indices** (what the camera stores). Edit them in an editor that preserves indexed colour (do not convert to
RGB), then `epl8_patch.py bitmap FW -o OUT --id 1188 --png edited.png`. RGBA PNGs are accepted too with
`--palette N [--allowed i,j,k]` (nearest colour among the palette's entries; alpha < 128 = index 0).
The new RLE stream must fit in the original extent (zero padded) - the tool says so and refuses otherwise.

## Limits (hard facts of the format)
* A string table is a packed run: the new text of a whole language must not be longer than the old run
  (capacity = p0 - 8 bytes). `rename-fuji` therefore skips 5 languages (res 2, 3, 17, 18, 32 = CJK/Thai) and drops the
  `ART1..10` label group for res 5 and 27.
* A bitmap/symbol cannot grow: 54x54 mode-3 icons have only 1403-1504 bytes.
* Nothing here proves an edited image boots. Keep a stock restore card.

## Credits and licences
The container scheme (byte inversion + 16-byte lane permutation + 32-bit word-sum checksum) was published by
Altsoph and mx3 and is implemented in fishcu/oly_fw_analysis (`tools/oly_container.py`) and in Caduceus
(cakelesscoder, E-P7). Both are Apache-2.0. `epl8fw` is an independent re-implementation written for the E-PL8
(it shares no code with either), and it contains no Olympus firmware. See `NOTICE`.
