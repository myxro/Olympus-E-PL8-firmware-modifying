# E-PL8 firmware 1.1.0 (OLY_E_126_1100_0000_0000.BIN) - analysis findings

Tags: [V] = verified by running a tool on the file in this session; [I] = inference; [?] = not found / unknown; [H] = observed on the user's camera.

## 1. Container [V]
- 66,060,288 B, SHA-256 923aab3d8e761c3b4a3108bcc6059b10ff6a9055a0630e0aea8a4707c59daeeb.
- Same container as E-P7 / PEN-F (Altsoph + mx3 CHDK scheme, as implemented in fishcu/oly_fw_analysis `tools/oly_container.py`): each component = 32 B header ("OE" + model 0x1260) + payload + 32 B trailer; bytes inverted and 16-byte lanes permuted; checksum = 32-bit LE word sum (over header + DECODED payload + trailer) == 0. Decode/re-encode round trip is byte-identical; all checksums valid.
- Components:
  | idx | kind | container offset | payload | role |
  |---|---|---|---|---|
  | 0 | 0x100 | 0x0 | 18,874,304 | main program (MN103) |
  | 1 | 0x101 | 0x1200000 | 20,971,456 | OSD: bitmaps, strings, fonts |
  | 2 | 0x106 | 0x2600000 | 26,214,336 | common resources (tables, JPEG templates; see section 6) |
- Decoded files were produced with `oly_container.py --out`. No 0x102 picture block on this body.
- Main program CPU base: palette self-pointers give base 0x7d971020 for decoded offset 0 [V, 56/56 palette blocks agree]. This differs from E-P7 (0x60020020).
- **Update route works [H, 2026-11-20]:** SD card, `DCOLYMP/E1269999.BIN`, start-up with OK held. A modified OSD (menu string "Pop Art" -> "PROVIA") was accepted and showed on the camera. See E-PL8_flash_attempts.md.

## 2. OSD component (kind 0x101) [V]
Same layout as E-P7 (Caduceus `docs/OSD.md`), parsed with Caduceus `tools/osd_extract.py` with the component address changed to 0x41500020 and hash checks off.
- Directory: 128 x 16 B records, 70 used. Resource 0 = main bitmap bank (file offset 0x7e0, size 0x47ae00, runtime base 0xbf04a000). Resource 69 = extra bank (base 0xbf54a000). Resources 1-34 = language string tables; English = resource 8 (file offset 0x540de0, base 0xbfd0a000, 2536 strings), **Romanian = resource 26**. Resources 35-68 = fonts.
- 3570 bitmap descriptors, 272 symbols. Both banks are fully covered by bitmap payloads and descriptors (no hidden image data).
- **Stream modes (corrected 2026-11-20):** 3141 bitmaps use mode 3 (8-bit palette index, 2-bit run 1-4, 10-bit token, 6 tokens per LE 64-bit group, 4-byte header). **428 bitmaps (424 fmt-14 + 4 fmt-5, all `field6 = 4`) use stream mode 2**, which Caduceus does not decode. Mode 2 = 4-bit index, 4-bit run (1-16), 8-bit token, 8 tokens per 64-bit group (same token layout as Caduceus mode 10). All 428 decode with exact extents and zero padding under this layout; (run,token) bits (1,5) (2,6) (2,7) (2,8) (3,8) (4,9) (4,10) etc. were tried and fail on all 428 [V]. They are small UI parts (battery, Wi-Fi, digits, rounded boxes, ...) plus large panels (640x480 x29, 417x56 x10, ...). Not used by the ART work. Decoder snippet: own `mode2.py` (`mydecode(data, 4, 8)`).
- 56 palette blocks in main; the screen-to-palette mapping is not verified. Mode-3 icons use indices 82-103 as a shared gradient ramp in the 64x48 tiles, plus 16 (black), 17 / 18 (50% / 25% black), 0 transparent. **The 54x54 mode icons use 4 = white, 5 / 6 = light / dark grey AA, 16 = black, 0 = transparent** (4/5/6 form the white ramp fefefe/aaaaaa/555555 in Caduceus' glyph palette; monotone ramp confirmed by edge pixels).

## 3. Art filters on this body [V]
- **The E-PL8 has 14 art filters, not 15.** There is no "Bleach Bypass" string in any language table. Filters present: Pop Art, Soft Focus, Pale&Light Color, Light Tone, Grainy Film, Pin Hole, Diorama, Cross Process, Gentle Sepia, Dramatic Tone, Key Line, Watercolor, Vintage, Partial Color.
- Slot symbols are NOT consecutive 0x034-0x042. Symbols (2-bit, mostly 44x32 "ART n" badges):
  A034 ART1, A036 ART2, A037 ART3, A038 ART4, A039 ART5, A03A ART6, A03B ART7, A03C ART8, A03D ART9, A035 ART10, A066 ART11, A06C ART12, A07E ART13, A07F ART14.
  Menu strings that use them: string 597 `@A034@Pop Art`, 598 Soft Focus, 599 Pale&Light Color, 600 Light Tone, 601 Grainy Film, 602 Pin Hole, 603 Diorama, 582 Cross Process, 650 Gentle Sepia, 583 Dramatic Tone, 1585 `@A066@Key Line`, 1850 `@A06C@Watercolor`, 1163 `@A07E@Vintage`, 1164 `@A07F@Partial Color`.
  Plain-name strings: 60-69 (Cross Process, Diorama, Dramatic Tone, Gentle Sepia, Grainy Film, Light Tone, Pale&Light Color, Pop Art, Soft Focus, Pin Hole), 1584 Key Line, 1849 Watercolor, 1161 Vintage, 1162 Partial Color. Variant suffix symbols A08E/A08F/A090 = I / II / III (strings 1468-1485, 2111-2135). All string indices are the same in every language table (67 = plain Pop Art name, 597 `@A034@name`, 1436 `1. name`, 1468/1469 name + variant symbol).
  Labels "ART1".."ART14": strings 341-353, 1250-1251, 1781-1788, 1808-1809, 1827, 1836, 2093.
- **CORRECTION (2026-11-20): the circled live-view badge (screenshot_1, bottom-left; white rounded square with hand-drawn "ART" over a small number) is NOT the 64x48 tile.** It is the **54x54 mode-dial icon family** (white rounded square; same family as the P / A / S / M, iAUTO and scene-mode icons, ids 601-604, 1147-1195, 1301, 1732, 2288-2324 ...). ART icons [V by template match, whole bitmap set searched; exactly these 15 contain the lettering, no other sizes]:
  ART1=1188, ART2=1189, ART3=1190, ART4=1191, ART5=1192, ART6=1193, ART7=1194, ART8=1195, ART9=1187, ART10=1301, ART11=2323, ART12=1732, ART13=601, ART14=602, ART BKT=2324. Original extents 1403-1504 B each (very tight).
  The earlier 64x48 tiles (164, 165, 187, 189, 191, 193, 195, 197, 199, 201, 2371, 623, 120, 121; BKT 2372) were replaced and **did not change anything the user saw on the live view [H]**; where those tiles are drawn (if anywhere on screen) is unknown. Other outline-style ART bitmaps: 122-124, 551-560, 689 (untouched).
- The live-view right-hand indicator "ART 1 I" (screenshot_2) and list entries use the 2-bit symbols (A034 etc. + A08E variant) drawn in the text colour [I, from screenshot]. Not replaced.
- Agreed look-to-slot order (user, 2026-11-19): ART1 PROVIA, ART2 Velvia, ART3 ASTIA, ART4 REALA ACE, ART5 PRO Neg Hi, ART6 PRO Neg Std, ART7 CLASSIC CHROME, ART8 CLASSIC Neg, ART9 NOSTALGIC Neg, ART10 ETERNA, ART11 ETERNA BLEACH, ART12 ACROS, ART13 MONOCHROME, ART14 SEPIA. All 14 canister images exist (epl8_canister_icons_v2.zip).

## 4. What is NOT done
- Done: 14 mode icons replaced (section 8); "Pop Art" -> "PROVIA" in all language tables (marker only). Not yet seen on the camera: the new mode icons (build v3 pending user report).
- The photo thumbnails of the art-filter strip (screenshot_2) are NOT replaced; location unknown (section 6).
- Names of the other 13 filters, symbol icons (A034 ...), and the image look are unchanged.
- The actual image look (contrast / saturation / sharpness / WB / gradation) lives in main-program code and the image engine. No parameter table for art filters has been located. A table edit may not exist; Caduceus (E-P7) needed new code patches plus SD-card look files.
- Renaming strings in place works (same-length edits verified on the camera for 1 name). Longer Fuji names need repointing.
- Safety: Caduceus found that a bad main/OSD package can bootloop. Keep the exact stock file for restore (epl8_SD_restore_stock.zip). fishcu's tooling states that checksum repair does not establish that a modified image boots or recovers.

## 5. Tools used
fishcu/oly_fw_analysis `tools/oly_container.py` (parse / replace_payload / encode; parse() re-validates checksums); Caduceus E-P7 0.34a `tools/osd_extract.py` (OSD class, RLE decoder), `docs/FIRMWARE_GUIDE.md`, `docs/OSD.md`. Own scripts: mini_icons.py (64x48 tile generator and mode-3 encoder), mode_icons.py (54x54 icon generator), mode2.py (mode-2 decoder), patch_icons*.py, patch_badges.py, probe_build2.py.

## 6. Search for the art-menu sample photos (screenshot_2) - STILL NOT FOUND
What the menu is [from screenshot_2]: a strip of ~7 visible photo thumbnails (gerbera flowers for Pop Art I / II, a pale rock, a blue ferris wheel, a building, ...) along the bottom of live view, name above ("VELVIA I" in the user's mock-up), "ART 1 I / Effect Off" at the right. Each filter has its own sample picture with the effect applied.
Searched, all [V]:
- OSD (0x101): no photographic bitmaps; only 2 bitmaps with >40 colours (ids 2600 and 2708, UI art). Banks fully covered (section 2). The 428 mode-2 bitmaps contain no photos either (small ones viewed: UI parts).
- Common resources (0x106): directory at offset 0 lists 8 resources (offsets in the decoded file): res0 0x3e0 (8 MB), res1 0x7fffe0 (1 MB), res2 0x8fffe0, res3 0x9fffe0, res4 0xafffe0 (6 MB), res5 0x10fffe0 (2 MB), res6 0x12fffe0 (64 KB), res7 0x130ffe0 (80 KB). Each starts with its own "OE 12 60" 32-byte header.
  - res0 holds 29 real JPEGs (re-extracted and viewed 2026-11-20: all are pure black or pure white masks, sizes 4608x3072 ... 640x480, 4096x256, each stored twice; no photographs). Other FFD8FF-looking hits at 0x80546c..0x827629 and 0xdbce02 are chance patterns in table data (not decodable JPEGs). Before the JPEGs (first ~2.3 MB) is a repeating 6-bit random noise table (grain / dither [I]); after them 16-bit smooth tables.
  - res1-5 are mostly zero with 0x800-aligned table blocks (LUT / calibration data [I]). res6 holds three small UI JPEGs (1x920, 626x180, 638x57).
  - Block-statistics map of 0x106: non-zero data only in the above; nothing image-like.
- Main (0x100): one stray FFD8 hit (0xfbcc72) and one "JFIF" string (0x5f25dd), no decodable JPEG; no PNG / BMP / GIF streams. Raw-looking stretches (decoded offsets 0x5ab000, 0x367000, 0x616000, 0xc84000 ...) rendered as images are 16-bit tone curves / lookup tables, not photos.
- zlib: 0 real inflatable streams in any of the three components (every `78 xx` candidate tested).
- OSD (0x101): similar smooth-looking regions at 0x881000, 0x7a3000, 0x48d000 are bitmap-bank data (RLE), not raw images.
- Conclusion [I]: the carousel samples are NOT stored as JPEG / PNG / zlib / raw pictures in this firmware file. They are either generated at run time from other data, or stored in an unrecognised compressed format, or held outside the firmware update file. Not resolved.
- Possible leads for the actual look: main has a debug structure `IMGPRO_MDL_CREATE_PARAM` with `stArtEffect` fields (ucStarLight, ucSoftFocus, ucDiorama, ucPinHole, ...) at decoded offset ~0x101c383, and `ArtFilterMode` strings near 0x58ca9f / 0x5a380f. Not analysed further.

## 7. Test build: canister 64x48 tiles (2026-11-19) [V offline; flashed 2026-11-20 as part of probe builds: NO visible change in live view]
- Replaced the 14 tiles listed in the old section 3 (ids 164 ... 121). Layout follows the user's reference tile (Screenshot_4): bottle-shaped canister with cap on the left, film cartridge on the right with sprocket dashes top and bottom and a bold letter inside (+ small subscript for two-letter codes), wide bold short name underneath, ~2 px outlines (tools/mini_icons.py `draw_glyph`).
- Tile frame / gradient kept; dither noise flattened so every stream fits its original extent.
- Codes: PROVIA P, Velvia V, ASTIA As, REALA Ra, PRO Neg Hi Nh, PRO Neg Std Ns, CLASSIC CHROME Cc, CLASSIC Neg Nc, NOSTALGIC Neg Nn, ETERNA E, ETERNA BLEACH Eb, ACROS A, MONOCHROME B, SEPIA Se. Names under the tile: PROVIA, VELVIA, ASTIA, REALA, PRO Hi, PRO Std, C.CHROME, C.NEG, N.NEG, ETERNA, E.BLEACH, ACROS, MONO, SEPIA. (Codes and short names are my choice.)
- Build output at that time: SHA-256 a5b76c714bfad9cc0c9faa470037551e10eb73b6184e4e089da172928cc1e347.

## 8. Test build v3: canister 54x54 mode icons (2026-11-20) [V offline; NOT yet seen on the camera]
- Replaced the 14 ART mode icons of section 3 (ids 1188-1195, 1187, 1301, 2323, 1732, 601, 602). White tile + black frame kept; interior flattened to index 4; glyph drawn at 8x supersampling and quantised to 4 / 5 / 6 / 16 (thresholds per icon, gentlest that fits; ART11 needed the tighter set). Canister shapes snapped to the pixel grid (otherwise 11 of 14 overflowed their extents by up to ~100 B). New sizes 1372-1444 B vs extents 1403-1504 B. Letter sits between the sprocket dashes (first attempt collided with them).
- Same codes / short names as section 7; "ART BKT" (2324) untouched.
- Checks [V]: payload differs from probe v2 only inside the 14 extents (14962 bytes); 35839 bytes differ from stock overall; the target slot held the stock stream of that very bitmap before overwriting; all 14 slots decode with the stock decoder (mode 3, 54x54, exact extent); parse() validates all three block checksums; size 66,060,288 B unchanged.
- Package: epl8_SD_probe3.zip -> DCOLYMP/E1269999.BIN, SHA-256 fe7394c82eee4c6cfdca3d35d9b9dd2ed188eaf379aa369bc9f15c2f87d1361d. Contains the probe-v2 "PROVIA" name marker and the earlier 64x48 tiles.
