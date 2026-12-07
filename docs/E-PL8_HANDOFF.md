# HANDOFF - Olympus E-PL8 firmware 1.1.0: Fujifilm-style art filters

Handoff date 2026-11-23. Target: continue locally (Google Antigravity as the agentic IDE, Unsloth Desktop with a 32K-context
local model). Everything here comes from work done on the real file `OLY_E_126_1100_0000_0000.BIN` and from the
user's camera reports. Tags used throughout:

* **[H]** observed on the user's camera  * **[V]** verified by running a tool on the firmware file
* **[I]** inference / hypothesis       * **[?]** unknown, not found

> **Read first.** (1) Nothing in this package proves that a modified image is safe on every screen or language; keep the
> stock restore card. (2) The project brief's 15-slot table (slots 0x034-0x042) is **superseded**: the E-PL8 has
> **14** art filters and the user agreed a 14-slot order (section 1.2). (3) The colour/LUT work has **not started** -
> no colour matrix, 3D LUT or tone-curve parameter table has been located (section 3.7).

## Quick start

```
unzip epl8_handoff.zip && cd epl8_handoff/epl8_toolkit
python3 selftest.py /path/to/OLY_E_126_1100_0000_0000.BIN      # must print 21/21 checks passed
python3 epl8_inspect.py art  /path/to/OLY_E_126_1100_0000_0000.BIN
```
Python 3.8+, standard library only (Pillow just for PNG import/export). Folder map: section 4.

---

## 1. Project goal

### 1.1 Exact target modifications
Replace the Olympus E-PL8's 14 **Art Filters** with Fujifilm film-simulation looks, in three layers:

| Layer | What | Status |
|---|---|---|
| A. Labels | Every place the camera shows an art-filter name (menu lists, Picture Mode label, `ARTn` labels) reads a Fuji name instead | **done** in 29 of 34 languages (the 5 CJK/Thai tables do not have room); Romanian camera accepted the builds [H] |
| B. Icons | Dial/mode badges, Picture-Mode strip icons (white + green selected), overlay/tile icons and inline symbols become "film canister" glyphs | **done** for the families found; live-view right-hand indicator and the art-menu photo thumbnails **not done** |
| C. Look | The image processing of each art filter is changed to a film look (colour matrix / LUT / tone curve / contrast-saturation-sharpness / WB shift / grain) | **not started** - parameters unlocated |

### 1.2 Agreed 14-slot order (user, 2026-11-19; supersedes the brief's table)
The brief listed 15 slots 0x034-0x042 starting with Velvia; the body has 14 filters, and the symbols are *not*
consecutive (section 3.3). Agreed order, with the recipe parameters from the brief where it gave them
(C/S/Sh = contrast / saturation / sharpness; A/G = WB shift amber-blue / green-magenta):

| ART | Stock filter | Fuji look (UI name) | Short label | Canister code | Recipe from the brief |
|---|---|---|---|---|---|
| 1 | Pop Art | PROVIA | PROVIA | P | - (not in brief) |
| 2 | Soft Focus | VELVIA | VELVIA | V | Vivid, Normal, +1/+2/+1, Daylight A+1 G-1 |
| 3 | Pale&Light Color | ASTIA | ASTIA | As | Portrait, Normal, -1/+1/-1, Auto A0 G+1 |
| 4 | Light Tone | REALA ACE | REALA | Ra | Natural, Gradation Auto, -1/0/0, Auto |
| 5 | Grainy Film | PRO Neg. Hi | PRO Hi | Nh | Custom, Low Key, +1/-1/0, Daylight A+1 G-1 |
| 6 | Pin Hole | PRO Neg. Std | PRO Std | Ns | Portrait, Normal, 0/-1/0, Auto |
| 7 | Diorama | CLASSIC CHROME | C.CHROME | Cc | Muted, Normal, -2/-2/-1, Daylight A+2 G-1 |
| 8 | Cross Process | CLASSIC Neg. | C.NEG | Nc | Custom, Normal, +2/-1/+1, Daylight A+3 G-2 |
| 9 | Gentle Sepia | NOSTALGIC Neg. | N.NEG | Nn | Muted, Auto, -1/-1/0, Daylight A+4 G-3 |
| 10 | Dramatic Tone | ETERNA | ETERNA | E | Muted, Auto, -3/-1/-2, Auto A+1 G+1 |
| 11 | Key Line | ETERNA BLEACH | E.BLEACH | Eb | Custom, Low Key, +2/-3/-1, Auto (bleach desaturation) |
| 12 | Watercolor | ACROS | ACROS | A | Monotone, Normal, +2/0/+2, Auto, fine grain |
| 13 | Vintage | MONOCHROME | MONO | B | - (not in brief) |
| 14 | Partial Color | SEPIA | SEPIA | Se | Monotone, Normal, 0/0/0, Daylight A+3 G-3 |

The brief's ACROS+Ye / +R / +G (slots 0x03B, 0x03E, 0x03F) have no slot in the 14-filter order; they could later be done
as the Monotone "colour filter" setting instead of slots [I]. Canister letter codes and short labels are the
assistant's choice (the user supplied the canister drawings in `epl8_canister_icons*.zip`).

### 1.3 Environment facts that shape the goal
* Camera UI language: **Romanian** (OSD string resource 26). English is resource 8. [H]
* No EVF on the E-PL8. TruePic VII image processor. Firmware **1.1.0**. [Spec / V]

---

## 2. Firmware architecture and findings

### 2.1 Image file
| Item | Value |
|---|---|
| File | `OLY_E_126_1100_0000_0000.BIN` (from the official Olympus updater zip) |
| Size | 66,060,288 bytes |
| SHA-256 | `923aab3d8e761c3b4a3108bcc6059b10ff6a9055a0630e0aea8a4707c59daeeb` |
| Model id | `12 60` (0x1260) at header bytes 2-3 |
| SoC / CPU | TruePic VII image processor; main program is 32-bit code of the MN103 family **[I]** by analogy with E-P7 / PEN-F (Caduceus, fishcu). The E-PL8 main block was **never disassembled** in this project. |

### 2.2 Container [V] - three blocks, no keys
Block = 32-byte header + payload + 32-byte trailer.

| # | kind (u16 @20) | container offset | payload size | header address (@8) | payload address | role |
|---|---|---|---|---|---|---|
| 0 | 0x0100 | 0x0000000 | 18,874,304 | 0x40300000 | 0x40300020 | main program + data |
| 1 | 0x0101 | 0x1200000 | 20,971,456 | 0x41500000 | 0x41500020 | OSD: bitmaps, symbols, strings, fonts |
| 2 | 0x0106 | 0x2600000 | 26,214,336 | 0x42900000 | 0x42900020 | common resources (tables, mask JPEGs) |

Header (little endian, 32 bytes): `"OE"` (4f 45) | model `12 60` | u32@4 = 0 | u32@8 address | u32@12 payload size
(0x011fffc0 / 0x013fffc0 / 0x018fffc0 = payload size, i.e. 0x1200000 / 0x1400000 / 0x1900000 minus 0x40) | u16@16 (0x1100 in
block 0 - looks like "1.1.0" [I]; 0x0000 in block 1, 0x0100 in block 2) | u16@18 = 0 | u16@20 kind | u16@22 = 0 | u32@24 = 0 | u32@28 = 0.
Trailer = header[0:28] repeated + u32@24 = 0 + **u32@28 = checksum fix-up word**. Block 0 header, bytes in order:
`4f45 1260 00000000 00003040 c0ff1f01 0011 0000 0001 0000 00000000 00000000`.

**Obfuscation (no keys, no encryption).** The payload is stored byte-inverted with a fixed 16-byte lane permutation:
```
DECODE_ORDER = (1,3,0,2, 6,4,7,5, 11,10,9,8, 13,14,12,15)
decoded[16*k + i] = ~stored[16*k + DECODE_ORDER[i]] & 0xFF      # for every 16-byte lane k
stored  = inverse of that (epl8fw.container.scramble)
```
**Checksum.** Let `sum32(x)` = sum of all little-endian u32 words of `x` mod 2^32. A block is valid iff
`sum32(header) + sum32(decoded_payload) + sum32(trailer) == 0 (mod 2^32)`. To repair, zero trailer[28:32],
compute `fix = (-(sum32(header)+sum32(payload)+sum32(trailer))) & 0xFFFFFFFF`, store it LE at trailer[28:32].
Stock fix-up words: block 0 `0x88e15f20`, block 1 `0xf31a9d7d`, block 2 `0x490a47ce`. Decode -> re-encode of the stock
file is byte-identical (selftest). There is no signature or hash beyond this sum that anything in this project could find.

**Address spaces.** OSD pointers are absolute in the 0x41500020 space (directory records) and in runtime banks
(`0xbf04a000` etc., section 2.4). The main block's CPU base for decoded offset 0 is **0x7d971020** (derived from 56 palette
self-pointers; differs from the E-P7's 0x60020020).

### 2.3 Update route [H]
SD card root `DCOLYMP/E1269999.BIN`; camera off, **hold OK, switch on while holding OK**; card formatted in the camera,
full battery. Accepted on this body (probe v2 on 2026-11-20). The main block contains the scanner strings: `DCOLYMP` at
decoded offsets 0x34d2a1 and 0x5e55d8, `E126` at 0x5e5614; accepted file patterns `E126????BIN`, `G126`, `H126`, `W126`,
`S126`, `A126`, `M126`, `V126`, `D126`, `T126` (and the same with `115`). LED behaviour was never reported.
Recovery = same route with the stock file. From the E-P7 project (not this body): a bad main/OSD package can bootloop.

### 2.4 OSD block (kind 0x101) [V]
Directory at payload offset 0: 128 x 16-byte records `<u32 address, u32 size, 0, 0>` (70 used; addresses in the
0x41500020 space; file offset = address - 0x41500020).

| res | OSD payload offset | size | runtime base | content |
|---|---|---|---|---|
| 0 | 0x0007e0 | 0x47ae00 | 0xbf04a000 | main bitmap bank (3570 slots) |
| 1-34 | res 1 at 0x47b5e0 (then consecutive) | varies per language (res 1 0x21a00, res 2 0x10200, res 8 0x1f600) | 0xbfd0a000 (one language at a time) | string tables |
| 8 | 0x540de0 | 0x1f600 | 0xbfd0a000 | **English** strings |
| 26 | 0x77dfe0 | 0x21600 | 0xbfd0a000 | **Romanian** strings |
| 35-68 | - | - | - | fonts (40-42 px cells), not parsed |
| 69 | 0xa2f9e0 | 0x3b6a00 | 0xbf54a000 | extra bitmap bank |

The main block references the string base 0xbfd0a000 once, at decoded offset 0x26d946.

**Bank 0 header** (5 x u32 at OSD 0x7e0): `0xbf4a04fc` (symbol-pointer table), `0xbf4c4278`, `0xbf4c426c`, `0xbf4c42a0`,
`0xbf49cd34` (bitmap-pointer table). Bitmap count = (word0 - word4)/4 = 3570. Bitmap table at OSD 0x453514, symbol
table at OSD 0x456cdc.

### 2.5 Bitmap formats [V]
**Descriptor** (first 20 bytes parsed as `<6H2I`): `fmt, width, height, field6 (= index bits), r1, r2, encoded_bytes, payload_ptr`
(`fmt` 5 / 14 = RLE bitmap; fmt 14 entries are longer - descriptor spacing in the bank is not a fixed stride, the extra bytes are not used by the tools;
fmt 1 with zeros = placeholder; table entry 0 is null). `payload_ptr` and descriptor pointers are runtime addresses in the 0xbf04a000 / 0xbf54a000 banks. Example, bitmap 1188 (ART1 dial badge):
descriptor 0xbf097aac (OSD 0x4e28c), fmt 14, 54x54, field6 8, 1414 bytes, payload 0xbf097524 (OSD 0x4dd04).

**RLE stream.** 4-byte header: `[(h-1)&255] [((h-1)>>8) | ((w-1)&15)<<4] [(w-1)>>4] [mode]`, then 64-bit little-endian
groups of tokens (last group truncated to the bytes used). Token = `(index << run_bits) | (run-1)`, runs may cross rows.

| mode | index bits | run bits | token bits | tokens / 64-bit group | used by |
|---|---|---|---|---|---|
| 3 | 8 | 2 (run 1-4) | 10 | 6 | 3141 bitmaps (icons, tiles) |
| 2 | 4 | 4 (run 1-16) | 8 | 8 | 428 bitmaps (battery, Wi-Fi, digits, panels); `field6 = 4` |
| 1 | 2 | 2 | 4 | 16 | the 272 inline symbols |
Modes 9, 10, 11 occur only on the E-P7. A replacement stream must fit in the original `encoded_bytes`
(zero padded), the descriptor is not edited. 3569 bitmaps + 272 symbols decode with zero errors (selftest).

**Symbols** (`@A0xx@` tokens inside strings, 272): pointer table entry -> descriptor `<HHI width, height, stream_ptr>`;
the 2-bit stream ends where the descriptor starts. Pixel values 0..3 = transparent / 1/3 / 2/3 / full text colour.

**Palettes** live in the *main* block: 56 blocks `[u32 0x100][u32 self_addr-0x408][256 x u32 AARRGGBB]`, entry 0 =
`00ffffff`, `0x01010101` = unpopulated. First entry array of palette #1 at main+0xc7a01c, #4 0xc7ac34, #6 0xc7b444, #7 0xc7b84c,
**#10 0xc7c464 (runtime 0x7e5ed484) = the yellow-green "selected strip glyph" palette**, #33 0xc8211c, #36 0xc82d34,
#43 0xc8496c, #46 0xc85584 (the lime ones). Which screen uses which palette is **not known** [?].

### 2.6 Common resources (kind 0x106) - what is known
Directory at offset 0 (8 records, addresses in 0x42900020 space): res0 0x42900400/0x7ffc00, res1 0x43100000/0x100000,
res2 0x43200000/0x100000, res3 0x43300000/0x100000, res4 0x43400000/0x600000, res5 0x43a00000/0x200000, res6
0x43c00000/0x10000, res7 0x43c10000/0x14000. Each starts with its own `OE 12 60` 32-byte header.
res0 (decoded offset 0x3e0) = a 6-bit random noise table (first ~2.3 MB, grain/dither [I]), then 29 JPEG **masks** (pure
black/white, 640x480 ... 4608x3072, stored twice) and 16-bit smooth tables. res1-5 are mostly zero with 0x800-aligned
table blocks (LUT/calibration [I]). res6 = three small UI JPEGs. No photographs anywhere.

---

## 3. Memory and data structures

### 3.1 String tables (OSD resources 1-34) [V]
```
+0x0000  u32 p0, u32 p1          runtime addresses: start / end of the pointer table (header, 8 bytes)
+0x0008  strings                 UTF-16LE, NUL-terminated, packed back to back in index order
+p0-base pointer table           2536 x u32 absolute runtime addresses (base 0xbfd0a000), one per string index
         ~74 B zero, footer "OlympusLanguage_xx...", zero padding to the resource size (0x200 multiple)
```
Every language has 2536 strings at **identical indices**. English res 8: p0 = 0xbfd26c68 (resource offset 0x1cc68, OSD
0x55da48), p1 = 0xbfd29408, run capacity **117,856 B and used 117,856 B** (zero free room). Romanian res 26: p0 = 0xbfd28c7c
(offset 0x1ec7c, OSD 0x79cc5c), capacity 126,068 B, used 126,068 B. So renaming = re-emit the whole run in index order,
rewrite all 2536 pointers, keep header/footer/size; the new run must be <= p0-8 bytes. `epl8fw.strings.StringTable.plan()`
does exactly that (identity rebuild is byte-identical, selftest).

Inline tokens `@A0xx@` are symbol glyphs (section 3.4). Translations differ per language, so a rename keeps leading tokens /
`N. ` list numbers and trailing symbol tokens and replaces only the name (`strings.swap_core`).

### 3.2 Where the art-filter names live (indices valid in all 34 languages) [V]
| ART | Stock name | Plain name | All indices that carry the name |
|---|---|---|---|
| 1 | Pop Art | 67 | 67, 597 (`@A034@Pop Art`), 1436 (`1. Pop Art`), 1468, 1469 (name + I/II symbol) |
| 2 | Soft Focus | 68 | 68, 598 |
| 3 | Pale&Light Color | 66 | 66, 599, 1482, 1483 |
| 4 | Light Tone | 65 | 65, 600, 1437 |
| 5 | Grainy Film | 64 | 64, 601, 1187, 1484, 1485 |
| 6 | Pin Hole | 69 | 69, 602, 1225, 1438, 2111, 2112, 2113 |
| 7 | Diorama | 61 | 61, 603, 1238, 2114, 2115 |
| 8 | Cross Process | 60 | 60, 582, 1439, 2116, 2117 |
| 9 | Gentle Sepia | 63 | 63, 650 |
| 10 | Dramatic Tone | 62 | 62, 583, 1261, 2120, 2121 |
| 11 | Key Line | 1584 | 1584, 1585, 2122, 2123 |
| 12 | Watercolor | 1849 | 1849, 1850, 2124, 2125 |
| 13 | Vintage | 1161 | 1161, 1163, 2126, 2127, 2128 |
| 14 | Partial Color | 1162 | 1162, 1164, 2133, 2134, 2135 |

Deliberately not renamed: 764 / 2136 "Soft Focus Effect", 765 / 2137 "Pin Hole Effect" (separate effect settings).
`ARTn` label strings (same text in all languages): **set A** = 341-348 (ART1-8), 352, 353 (ART9, 10), 1836 (11), 2093 (12),
1250 (13), 1251 (14); **set B** = 1781-1788 (ART1-8), 1808, 1809 (ART9, 10). Also contain ART text, not touched: 1827.
Fuji-rename fit per language (priority: names + A + B, then names + A, then names): 27 languages full, res 5 and 27 without
set B, res 2, 3, 17, 18, 32 (Chinese x2, Japanese, Korean, Thai) stay stock (names alone need +24 ... +518 B).
English name offsets (OSD payload): string 67 at resource+0x326 = OSD 0x541106.

### 3.3 Art-filter symbols (`@A0xx@`, 44x32, mode 1) [V]
ART1 A034, ART2 A036, ART3 A037, ART4 A038, ART5 A039, ART6 A03A, ART7 A03B, ART8 A03C, ART9 A03D, ART10 A035, ART11 A066,
ART12 A06C, ART13 A07E, ART14 A07F. Variant suffixes I / II / III = A08E / A08F / A090 (28x32); boxed I / II / III =
A010 / A011 / A012 (box in a 44x32 cell). **The slot symbols are not consecutive 0x034-0x042** (brief superseded).

### 3.4 Art-filter bitmap families (ART1..ART14 -> bitmap id) [V as ids; screen roles as marked]
| Family | Size | Role | ids |
|---|---|---|---|
| F0 | 54x54 | mode-dial / live-view mode badge **[H confirmed]** | 1188-1195, 1187, 1301, 2323, 1732, 601, 602 (ART BKT 2324) |
| F1 | 44x32 white alpha | Picture-Mode strip, unselected **[H via v6]** | 1507-1516, 2581, 1598, 159, 160 |
| SEL | 64x48 green gradient | Picture-Mode strip, selected **[H "worked great"]**, palette #10 | 551-560, 2373, 689, 123, 124 |
| F2 | 50x38 white + outline | overlay icon [I] | 568-577, 2376, 688, 596, 597 |
| F3 | 50x38 with glow | role unknown (ART7 missing) | 810, 811, 819, 858, 880, 906, -, 910, 970, 971, 992, 1024, 1473, 1474 |
| F4 | 50x38 white tile | tile icon [I] | 163, 186, 188, 190, 192, 194, 196, 198, 200, 202, 2374, 614, 599, 600 |
| T64 | 64x48 green tile | replaced in probe v1: **no visible change** [H]; role unknown | 164, 165, 187, 189, 191, 193, 195, 197, 199, 201, 2371, 623, 120, 121 (BKT 2372) |
Palette semantics (mode 3): 0 transparent; 4 / 5 / 6 white / light grey / dark grey; 16 black; 17 / 18 = 50 % / 25 % black; 22 / 23 / 24 = white at 100 / 50 / 25 % alpha;
84-96 vertical green gradient fill; 100 / 101 glow. 54x54 icons have only 1403-1504 bytes - hence pixel-snapped
1-2 px outlines.

### 3.5 Live-view indicator - unresolved [?]
The right-hand live-view text "ART 8" with a boxed **I** (lime green) above a white "Effect Off" with up/down arrows
is **not a stock bitmap**: every bitmap family was scanned (64x48, 50x38, 44x32, ...), strings and encodings searched, main
scanned for embedded RLE (chance hits only), 0x106 searched. Most likely scaled font text composed from string + symbols.
Candidate drivers (English / Romanian text): strings 545 and 1827 = `ART` / `ART`; 2151 = `Art Effect Off` / `Efect Artistic Inactiv`;
614, 1009, 2159 = `Effect` / `Efect`; 191, 329, 907, 1180, 1503, 1753 = `Off` / `Inactiv` or `Off`; symbols A010-A012 (boxed I / II / III);
digit bitmaps 135, 735, 2044, 1558, 1038, 675 (chosen earlier as digit-like; unconfirmed). `epl8_toolkit/recipes/marker_probe.py` builds the same-size marker probe
(builds offline, **not flashed**).

### 3.6 Art-menu photo thumbnails - unresolved [?]
The strip of sample photos in the art-filter menu is not stored as JPEG / PNG / zlib / raw in any block (all three blocks
searched; the 29 JPEGs in 0x106 are black/white masks). Either generated at run time or outside the update file.

### 3.7 Colour matrices, 3D LUTs, tone curves - NOT LOCATED [?]
There is **no verified byte layout** for any colour matrix, 3D LUT or tone curve on this body. What exists:
* Main, decoded offsets 0x5ab000, 0x367000, 0x616000, 0xc84000 render as smooth 16-bit tables [I, by eye only].
* 0x106 res1-5 hold 0x800-aligned blocks [I]; res0 starts with a noise table (section 2.6).
* Main debug strings: `IMGPRO_MDL_CREATE_PARAM` at 0x10185a2 and 0x101c34f, then `stArtEffect` at 0x101c381 followed by fields
  `ucSoftFocus` (0x101c3a5), `ucPinHole` (0x101c3cd), `ucDiorama`, `ucStarLight`, ... (also at 0x1018620 / 0x1018648 and 0x101a08b /
  0x101a0bd); `ArtFilterMode` at 0x58ca9f, 0x5a380f, 0x1024c87. These are the best leads for the per-filter parameter structure. Not analysed.
* Sibling-body knowledge (TruePic VIII, **E-P7**, not directly transferable): Caduceus docs `FILM_LOOK.md`, `LOOK_EDITOR.md`,
  `MONO_PRESETS.md`, `TONE_ENDS.md`, `PROFILE_INDEX_WB.md` describe per-profile settings, colour-profile keys and how a look is
  driven by code patches plus SD look files; fishcu `docs/color/` (PEN-F, E-M10) describes older generations.

---

## 4. File inventory

### 4.1 This package (`epl8_handoff/`)
| Path | What it is |
|---|---|
| `HANDOFF.md` | this file |
| `SYSTEM_PROMPT.md` | <1,500-word system prompt for Unsloth Desktop (32K context) |
| `epl8_toolkit/epl8_unpack.py` | `unpack` / `repack` / `sd`: decode the 3 blocks to files + manifest.json, rebuild from edited files, write `DCOLYMP/E1269999.BIN` |
| `epl8_toolkit/epl8_inspect.py` | read-only: `info dir palettes bitmap export symbols strings find art diff` |
| `epl8_toolkit/epl8_patch.py` | `strings`, `rename-fuji`, `bitmap`, `symbol`, `batch` - all re-validate checksums and prove blocks 0x100/0x106 untouched |
| `epl8_toolkit/epl8_checksum.py` | `verify` / `fix` the checksum word of every block |
| `epl8_toolkit/selftest.py` | 21 regression checks against your stock BIN |
| `epl8_toolkit/recipes/marker_probe.py` | builds the never-flashed marker probe for the live-view indicator |
| `epl8_toolkit/epl8fw/*.py` | library: container, rle, osd, strings, image, images, fuji; `README.md`, `NOTICE` |
| `legacy/scripts/` + `legacy/build_notes/` | 28 recovered one-off scripts (see `legacy/README.md`) + the READMEs of probe v1/v2 and builds v3-v6 (hard-coded paths, **not re-run**; see `legacy/README.md`) |
| `docs/` | the four project notes (snapshots; this file supersedes them where they conflict): `E-PL8_1.1_firmware_findings.md`, `E-PL8_string_rename_v4.md`, `E-PL8_v5_strip_icons.md`, `E-PL8_flash_attempts.md` |

### 4.2 Builds produced earlier (SD packages `DCOLYMP/E1269999.BIN`) - binaries NOT included
The working environment was reset; the binaries are in the zips you downloaded earlier (`epl8_SD_*.zip`). Hashes of the BINs:

| Build | Content | SHA-256 of E1269999.BIN | Camera |
|---|---|---|---|
| probe v1 | English "Pop Art"->"PROVIA" + 64x48 tiles | 9e325f5c190ba5613317aef5b7c9f275261b7c4bd54ea04e2b2fd36ef2c0cb40 | invisible (camera in Romanian) |
| probe v2 | "Pop Art"->"PROVIA" in 34 tables, same length | c7e5247d8f85c45c26275dc2bb84eb897ff9a04f61f1a8ee4c3e1817d8db61b1 | **name changed [H]** - update route proven |
| v3 | + 14 54x54 canister dial badges | fe7394c82eee4c6cfdca3d35d9b9dd2ed188eaf379aa369bc9f15c2f87d1361d | **badges show [H]** |
| v4 | + all 14 Fuji names (29 languages) | 52b348b9fdd0168c84982919658d28ec445c4e7d812744a1a5e98037812a8e9a | superseded by v5/v6 |
| v5 | + 69 strip/overlay/tile canisters, 14 symbols, ARTn labels | 76b98fb13ffe4c52d84989071dad8e9e729e6c9bdd62dc265c5f7a8abf8798bb | superseded by v6 |
| **v6** | v5 + 14 green selected strip canisters (SEL family) | 7f20f924b053166e3545324c364fbfff7e2a9b53d8da3ac891763c143a6706b6 | **"worked great" [H] - latest known-good** |
Zip SHA-256: v6 `1ec3995255dfb92d4b381f9ce6f092e1ad99578e189d05aaa9a9a0edfa4b0017`. The string layer of v4/v5/v6 is
reproducible with `epl8_patch.py rename-fuji` (verified byte-identical to the legacy `build_v5.py` for all 34 tables); the
icon layers need the legacy generators or a redraw as PNG + `epl8_patch.py bitmap`. **Use your v6 BIN as the base for
further edits** (the CLIs accept non-stock inputs and print a note; do not run `rename-fuji` again on it - the label
assertion will stop it).

### 4.3 Session files that are gone / regenerable
`dec/*.decoded.bin` (regenerate with `epl8_unpack.py unpack`), `work/bitmaps.pkl` (decode cache), contact sheets,
`recov/` (the 400 recovered tool-call files, of which the 28 scripts + 6 READMEs are in `legacy/`). Inputs the user supplied:
the stock zip, Caduceus 0.34a zip, canister PNGs (`epl8_canister_icons*.zip`), screenshots / photos of the camera menus, the photo of
the live-view indicator (`image.jpg`). Upstream repos used for reading only: `fishcu/oly_fw_analysis` (commit d565cb6), Caduceus 0.34a.

---

## 5. Verified vs unverified

### 5.1 Verified
| Claim | Evidence |
|---|---|
| Container = 3 scrambled blocks, checksum = word sum 0, no keys | decode -> re-encode byte-identical, selftest [V] |
| SD route `DCOLYMP/E1269999.BIN` + hold OK accepted | probe v2 changed the menu text [H] |
| Same-length string edits work | "PROVIA" shown [H] |
| 54x54 canister dial badges render | v3 [H] |
| Picture-Mode strip canisters (white) + green selected canisters render, and the larger string rebuild did not break the UI | v6 "worked great" [H] (no garbled text was reported; not every screen / language was enumerated) |
| 3569 RLE bitmaps + 272 symbols decode; 34 string tables parse (2536 strings each) | selftest [V] |
| Fuji rename fits 29 / 34 languages; new toolkit == legacy v5 strings | equivalence test [V] |
| Bitmap/symbol re-encode round trips, noise image rejected | selftest [V] |
| 64x48 tiles (T64) replaced without visible effect | probe v1/v2 [H] |

### 5.2 Unverified / open
| Item | Status |
|---|---|
| MN103 as the main-block CPU | [I] never disassembled here |
| Which palette each screen uses | [?] only #10 tied to selected strip glyphs |
| Roles of F2 / F3 / F4 / T64 families | [I] unconfirmed on screen |
| Live-view "ART n I / Effect Off" indicator | [?] source unknown; marker probe built, not flashed |
| Art-menu photo thumbnails | [?] not in the firmware file in any recognisable format |
| Colour matrices / 3D LUT / tone curves / per-filter parameters | [?] not located; leads in 3.7 |
| Behaviour in the 29 renamed languages other than Romanian; CJK/Thai remain stock | [I] |
| Whether main-block (0x100) patching is safe on this body | [?] never attempted; E-P7 evidence says bad main can bootloop |
| Whether the u16@16 field (0x1100) is checked by the updater | [?] |

---

## 6. Exact next steps (in order)

1. **Set up and prove the tools (15 min).** Unzip, run `python3 selftest.py <stock BIN>` -> 21/21. Keep the stock BIN and a stock restore SD card
   (`DCOLYMP/E1269999.BIN` = stock) at hand. Put your v6 BIN beside the stock one and run
   `python3 epl8_inspect.py diff stock.BIN v6.BIN` - expect only string tables and icon/symbol slots to differ (blocks 0x100 / 0x106 identical).
2. **Live-view indicator probe (the pending "v7" request).** Build on **v6**:
   `python3 recipes/marker_probe.py v6.BIN probe7.BIN`, then
   `python3 epl8_unpack.py sd probe7.BIN sd7/`; flash via the update route; with an art filter selected on the live view photograph
   (a) the right-hand "ART n I / Effect Off" block, (b) the strip, (c) the control panel. Note which marker text (`E45`, `E27`, `E2151-FX-OFF-X`,
   `R2151-EFECT-OFF-XXXXX`, `E614fx`, `a91` ... `f53`), which boxed symbol (A010-A012) or which solid block appears. Decision tree: a marker string shows ->
   edit that string (replace `ART` text with `@A0xx@` canister symbols; symbols are 2-bit white-only, so "green" needs the text colour, see step 3);
   a symbol shows -> redraw A010-A012 as canister + bar glyphs (44x32 mode 1, 232-256 B budget); a digit bitmap shows -> redraw it
   (mode 2/3 within its extent); nothing changes -> the text is font-rendered from a string not in the probe: extend the probe with the
   rest of the strings that contain `ART` / `Effect` (`epl8_inspect.py find FW "Effect"`), one batch of markers per flash.
3. **Colour of that indicator.** The lime green comes from a palette (candidates #1, 4, 7, 10, 33, 36, 43, 46). Probe it by replacing one palette
   entry in main - **this touches block 0x100**, so first do step 4's safety review; alternative without touching main: draw the indicator
   as a mode-3 bitmap if step 2 shows it is a bitmap.
4. **Look layer, phase 1 - locate the parameters (analysis only, no flashing).** Dump main decoded 0x1018500-0x101c500
   (`IMGPRO_MDL_CREATE_PARAM` / `stArtEffect`), 0x58ca00-0x58cb00, 0x5a3700-0x5a3900, 0x1024c00-0x1024d00 and find who points to them
   (scan main for u32 values 0x7d971020 + offset). Get a disassembler for the main code (MN103 / AM33 - check fishcu `tools/ida`,
   `tools/build_mn103_emulator.py`; confirm the CPU first). Goal: a table (one record per art filter) holding saturation/contrast/curve ids.
   Also scan main and 0x106 for 3x3 matrices (Q8 / Q12 / Q14 with row sums ~ 1.0), 17^3 / 33^3 LUTs (smooth monotone grids) and 256/1024/4096-entry
   monotone 16-bit curves; record offsets here.
5. **Look layer, phase 2 - safest possible edit.** If a per-filter record is found: change one numeric field of one slot (e.g. saturation of ART2), build with
   `epl8_unpack.py repack`, `epl8_checksum.py verify`, flash, compare a test shot. Only then scale to 14 slots. If no record is found, fall back to a
   non-firmware stopgap: set the E-PL8's own Picture Mode + contrast/saturation/sharpness + WB shift to the recipes in section 1.2 [I].
6. **Art-menu thumbnails.** Low priority: first try to find who draws the strip (references to bitmap/ART symbol ids in main); thumbnails are probably
   generated from the live view with the filter applied - then nothing to replace.
7. **Housekeeping.** Record each result in `docs/` and in the project; update the verified table (section 5); re-run `selftest.py` after any library change.

### Flashing checklist (every time)
Stock BIN + a restore card prepared; full battery; card formatted in the camera; `epl8_checksum.py verify OUT.BIN` OK;
`epl8_inspect.py diff stock.BIN OUT.BIN` shows only the intended resources; one change set per flash; photograph results.

## 7. Tool cheat-sheet
```
epl8_inspect.py bitmap FW 1188 --ascii           # quick look at a bitmap
epl8_inspect.py export FW out/ --ids 551-560 --palette 10 --sheet   # palette-10 contact sheet
epl8_inspect.py find FW "Effect"                  # every language table + main/common blocks
epl8_patch.py strings FW -o OUT.BIN --res 26 --set 2151="Efect oprit"      # one string, Romanian
epl8_patch.py bitmap FW -o OUT.BIN --id 551 --png sel1.png                # raw-index PNG from `export`
epl8_patch.py batch FW -o OUT.BIN recipe.json     # several ops in one build; add --sd-dir sd/ for the SD layout
```
