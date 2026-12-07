# E-PL8 art-menu photo thumbnails - found (2026-11-25)

## Where they live [V]
- Not PIC flash: they are in the update file, component 0x106 (common), sub-block 4 = resource **COMMON 6**
  (directory at 0x43400000; mode 0x8006). Entries: 0 = 0x43400800 (128 KB, 256x128), 1 = 0x43420800 (1 MB, 512x512),
  2 = 0x43520800 (2 MB, 1024x512, the photo sheet), 3 = 0x43720800 (1 MB, 512x512).
- Pixel format: 32-bit **A,B,G,R premultiplied**, stored in **8x8 tiles, Morton (Z) order inside a tile, tiles row-major,
  rows bottom-up**. Codec: workspace `c6/sheet.py` (decode/encode, byte-exact round trip). Sub-blocks have no own checksum;
  only the outer 0x106 checksum (Block.set_payload repairs it).
- Earlier searches missed them because the data is swizzled (no row correlation).

## Code path [V]
GUI -> `disp_set_art_disp_param` 0x2a0fd0 (selectIcon[9]) -> api_play message 26 (mailbox (0x7d990eea), receiver 0xed05a3,
table 0xf8b228) -> sub-command 8 to the C3D draw task (mailbox (0x7d99105a), receiver 0xecdf42, table 0xf89aa8) ->
art draw 0xecfb0d -> per-icon blit 0xed01a6: icon list 0xf8a680 (category 5 = 180 entries {icon, index, group} at 0xf8a0e0),
group rect tables 0xf8a0a0 (group 2 rects {x,y,w,h} at 0xf89e00, y measured bottom-up), sheets loaded by 0xed0060
(COMMON 6, sizes 0xf89ae0).

## Thumbnail map (group 2, 96x72; icon = 97 + r - 43)
| r | filter | r | filter |
|---|---|---|---|
| 43 / 44 | ART1 I / II | 64 / 65 | ART8 I / II |
| 45 | ART2 | 66 | ART9 |
| 46 / 47 | ART3 I / II | 67 | ART10 I |
| 48 | ART4 | 68-72 | ART10 II, tones N / S / B / P / G |
| 49-53 | ART5 I, tones N/S/B/P/G | 73 / 74 | ART11 I / II |
| 54-58 | ART5 II, tones N/S/B/P/G | 75 / 76 | ART12 I / II |
| 59-61 | ART6 I / II / III | 77-79 | ART13 I / II / III |
| 62 / 63 | ART7 I / II | 80-82 | ART14 I / II / III |
| | | 83 (icon 177) | ART BKT |
The right part of sheet 2 (x >= 480, 80x64 / 56x48) holds the effect / tone / filter icons (white and green sets).

## Test build p43 (not yet camera-tested)
v23 + user canister thumbnails: ETERNA blk -> r68-72, K. GOLD 200 / 400 / MAX -> r77-79, PARTIAL COLOR I / II / III -> r80-82
(white background made transparent, fitted to 96x72), string 2121 -> `ETERNA blk@A08F@` (29 languages; res 5 / 27 trimmed
invisible spaces). Builder `p43/build_p43.py`; SHA-256 a9d41e3b7aff6132e91db92d0dd2e6134868b86270aa03203b3cf9a09bda0ea6.

**p43 result [H, 2026-11-25]: "It worked great"** - the strip shows the new canister thumbnails.

## Build p44 - RESULT [H, 2026-11-25]: "works great"
p43 + version-I canisters from the user's 12 drafts: PROVIA r43, VELVIA r45, ASTIA r46, REALA ACE r48, ACROS r49-53 (all tones),
PRO Neg. Std r59, CLASSIC CHROME r62, CLASSIC Neg. r64, SEPIA r66, ETERNA r67, ETERNA BLEACH r73, PRO Neg. Hi r75.
Only the 0x106 block differs from p43. Builder `p44/build_p44.py`; SHA-256 822bd6e92e8a820b9fca50d058a1d72d85b05f6dcbb5cd7c53d26d9362cf74c0.
Still stock photos: II / III slots r44, r47, r54-58, r60, r61, r63, r65, r74, r76, and ART BKT r83.

## Item 5 - Partial Color wheel in the art menu (2026-11-27)
- User: the wheel should stay visible while ART14 is highlighted in the art-filter menu (not on the shooting screen).
- Path [V]: GUI screen ids 0xfff4 / 0xfff5 / 0xfff6 = live-view colour ring for ART14 I / II / III (various-draw types 1-3 →
  C3D types 2-4, hue from props 0x296 / 0x297 / 0x298), 0xffeb = art menu (type 4 → C3D type 5); setter 0xa0ed38, table 0xcf7384.
  The art-menu draw request is built in CmpSqp_SequencePartsBase (0x785600..): request {u16 type, u8 ucpcDisp at +2, u16 part-colour
  variant at +4, ...} → C3D art info (sp+36: ucpcDisp, hue pointer at (40,sp)) → Draw_C3d_Async 0x2a3def → disp_set_art_disp_param
  0x2a0fd0 (ucpcDisp 1 = draw the ring with that hue).
- **Build p50** (on p44): 0x78564f..0x78567a rewritten — when the variant is 2..4 (ART14 I-III) ucpcDisp is forced to 1 and the hue
  is loaded as before; other filters unchanged. 44 bytes, disassembly checked. Builder p50/build_p50.py. SHA 5772f2b4….
- **p50 RESULT [H]:** no visible change (wheel only with INFO, as stock). Likely reason: the GUI fills the part-colour variant (+4)
  only after INFO, so the forced flag never triggered.
- **Build p51** (on p44, replaces p50): request layout [V] {+0 u16 type, +2 ucpcDisp, +4 variant, +6/+7 setting type, +8 settingIcon[4],
  +12 selectIcon[9] (u8), +21 layout, +22 cursor}. 0x78564f..0x78567d now take icon = selectIcon[cursor]; icons 134 / 135 / 136
  (ART14 I / II / III thumbnails, sheet r80-r82) → ucpcDisp = 1 + hue from prop 0x296 / 0x297 / 0x298; other icons → stock flag, no
  hue pointer. 26 bytes differ from p44. Builder p51/build_p51.py. SHA 504ebb10….
- **p51 RESULT [H] — UNSAFE:** camera locks up and restarts in a loop (probably on drawing the art menu with ART14 highlighted: with
  the mode dial on ART the menu opens at every start-up). Recovery given to the user: battery out, mode dial to P, reflash p44.
  Reading [I]: drawing the wheel from the play task without the GUI's INFO path (which presumably prepares the ring image /
  buffers first) crashes. Do not force ucpcDisp in 0x785600 again; item 5 needs a GUI-side change (trigger the INFO action when
  the cursor lands on ART14).

## Right-hand "ART n [I]" indicator - FOUND (2026-12-01) [V]
- The lime "ART 8 [I]" / "Effect Off" block on the right of the art menu (unresolved since 2026-11-23: not an OSD string, symbol
  or bitmap) is drawn by the same C3D task from **COMMON 6 sheets 0 and 1**. Icon list 0xf8a0e0 entries are 8 bytes
  {u32 icon, u16 rect index, u16 group}; groups 0xf8a0a0 = {rect table, count}: group 0 → 0xf89b00 (8 rects, sheet 0 256x128),
  group 1 → 0xf89b40 (88 rects, sheet 1 512x512, 9 columns × 10 rows of 56x48 at x = 0, 56 … 448, y bottom-up), group 2 →
  0xf89e00 (84 thumbnails, sheet 2).
- Icons: **1-28 white set**, ART1 I, ART1 II, ART2, ART3 I, ART3 II (group 0, sheet 0), ART4, ART5 I/II, ART6 I-III, ART7 I/II,
  ART8 I/II, ART9, ART10 I/II, ART11 I/II, ART12 I/II, ART13 I-III, ART14 I-III (group 1); 29 "Effect Off", 30-38 effect icons
  (frame, pin hole, soft focus, white edge, star light, blur top/bottom, left/right, …), 39-43 "Filter N / Ye / Or / R / G",
  44-48 "Color N / S / B / P / G". **49-76 lime set** in the same ART order, 77 lime "Effect Off", 78-86 lime effect icons,
  87-91 lime Filter labels, 92-93 lime Color N / S. Group 0 also holds the cursor frame (250, 104x80) and the up / down arrows
  (251 / 252). Sheet 1's right column (x = 448) and the right part of sheet 2 hold further lime Color labels / icons.
- Stock style: condensed bold text, vertical lime gradient (≈ 200,254,23 → 220,243,146) or white, 1 px dark outline + soft
  shadow, boxed numeral = filled lime / white box with a dark serif I / II / III.

## Build p73 (on p72) - SHA b42e214c7798d4dcf675ddb905a43e7625bd4fd38f94c300f4d9abadd71460c9 - **RESULT [H, 2026-12-01 13:21]: "look and work great"**
- All 56 ART cells (white 1-28, lime 49-76) redrawn [c7/ind.py]: top line "ART" → film-canister pictogram (body, spool top,
  film tongue with sprocket holes; label window and bands cut dark), second line slot number → look code (P, V, As, Ra, A, Ns, Cc,
  Nc, Se, E, Eb, Nh, KG, Pc - same codes as the strip canisters) in Roboto Condensed ExtraBold, same per-row colour ramp, outline
  and shadow as stock; the **stock boxed I / II / III is copied pixel for pixel** from each original cell. Single-version slots
  (ART2, ART4, ART9) show the code alone, like stock shows the number alone. Preview: c7/ind_all.png.
- Builder p73/build_p73.py: only block 0x106 changes, only inside sheets 0 / 1 and only inside those 56 cells (asserted; every
  other cell, Effect Off, filter / colour labels unchanged); encode → decode round trip exact; block checksums OK.
