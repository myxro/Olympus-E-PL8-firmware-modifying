# E-PL8 art menu: hiding versions II / III (2026-11-30)

Companion to E-PL8_art_thumbnails.md. Tags: [V] verified on the file, [H] camera, [I] inference.
- User: keep only version I, except KODAK GOLD (ART13 I-III) and PARTIAL COLOR (ART14 I-III). Hidden but still in the firmware:
  PROVIA II, ASTIA II, ACROS II, PRO Neg Std II/III, CLASSIC CHROME II, CLASSIC Neg II, ETERNA blk, ETERNA BLEACH II, PRO Neg Hi II.
- Stock option checked first: Custom Menu "Picture Mode Settings" (manual p. 90) hides whole picture modes in the P/A/S/M list only.
- **Art-menu item list [V]:** 12-byte items {u32 value, u16 type 4, u16 name string id, u32 parent 0x7e6244c4} at **0xcb34a8**, in menu
  order; descriptor **0xcb3604 = {ptr 0x7e6244c8, count 29}**, stored at screen context +1548 by the init 0x9ac6c0 (+1552 / +1556 /
  +1560 = other descriptors: 0xcb3684, 0xcb36c8, 0xcb370c). Item value = filter code × 1000 + version: Pop Art 363001/2, Grainy
  364001/2, Pin Hole 365001-3, Pale&Light 366001/2, Cross Process 367001/2, Dramatic 368001/2, Key Line 369001/2, Watercolor
  468001/2, Diorama 595001/2, Vintage 658001-3, Partial Color 660001-3; single-version filters Soft Focus 69, Light Tone 72, Gentle
  Sepia 91; ART BKT = 3.
- The list widget (0x9af30e.., "update_horizontal_items_effect_touch") gets count / cursor through virtual calls and shows a 7-thumbnail
  window; left / right handlers 0x9af520 / 0x9af5ee compare a field at context +1536 with 29 only for edge-margin scrolling.
- Lookup table **0xcb3714**: 29 × 28-byte records {value, setting id, mono filter id, mono tone id, thumbnail icon, setting icon,
  setting icon 2} (e.g. Pop Art I = 363001, setting 0x172, -, -, icon 97, 1, 0x31; Grainy I has 0x1cd / 0x1cf, Dramatic 0x1ce / 0x1d0);
  searched by value with fixed loops of 29 (0x9acb.., 0x9ad2ed, 0x9ad54d, 0x9ad7bf, 0x9ada97, 0x9adfa6) - unchanged.
- Three other 49-entry copies (0xb771c0, 0xc9e54c, 0xcb2510: the 29 art items + 20 other values) serve other screens (probably the
  Picture Mode list / SCP / live control); not changed yet - see which screens still show II / III after p64.

## Build p64 (on p63) - SHA 7d0d61d8139896e495418e01119f2db451ad08402eb9e29589c0e24a13406460, NOT camera-tested
Builder p64/build_p64.py, edits p64/p64_edits.json; 77 bytes of main, data only (no code), OSD / COMMON identical [V].
- 0xcb34a8.. = the 19 kept items in stock order [363001, 69, 366001, 72, 364001, 365001, 595001, 367001, 91, 368001, 369001, 468001,
  658001-3, 660001-3, 3]; descriptor count 0xcb3608 29 → 19; the 10 old entries after position 19 stay (valid values, unused).
- Safety (menu-side change, p51 lesson): before flashing select a version-I look in the art menu; flash with the dial on P; first
  open the art menu from P → ART. If the camera loops on start-up: battery out, dial to P, reflash p63.

## p64 RESULT [H, 2026-11-30 19:46] - partial, harmless, revert to p63
- No crash or loop. **All 29 thumbnails are still in the strip** and the cursor still visits them; on a hidden thumbnail the
  **name label keeps the previous look** (PROVIA I → [PROVIA II slot] still reads "PROVIA I"; VELVIA → [PROVIA II slot] reads "VELVIA").
- Why [V objdump]: the 0xcb34a8 list (descriptor at context +1548) only feeds **0x9ab601 = set the name label from a value**
  (search value in the list → string id at +6); a missing value leaves the old label. The strip and the cursor come from the
  **list object at context +1516**, handed to the screen constructor 0x9ac671 by the menu framework (factory 0x9ac651 registered
  at 0xcb2a38 as part 0x62, param {object, u16 → +1534}); its virtual methods give count (+8), cursor (+4), value of item k
  (+16) and sub-objects (+28). The strip builder 0x9ad180.. asks that object for each visible slot's value and maps it to a
  thumbnail through 0xcb3714. So the look actually applied on a "hidden" thumbnail is probably still the hidden version.
- The three 49-entry lists (0xb771c0, 0xc9e54c, 0xcb2510) are not referenced by any code or pointer (whole main disassembled
  and scanned); the object at +1516 is probably built at run time. Table after the 0xc9e54c list (0xc9e7a0): {Picture Mode
  value, setting id} per art item, e.g. Pop Art I/II = 70 / 102 (setting 370), Soft Focus 69, Pale&Light 71 / 145, Light Tone 72,
  Grainy 74 / 104, Diorama 86, Gentle Sepia 91, Pin Hole 73 / 106 / 108, Cross Process 85 / 167, Dramatic 96 / 165, Key Line
  163 / 169, Watercolor 181 / 182, Vintage 194, Partial Color 196.
- Next: find the class of the +1516 object (trace the framework's part creation for id 0x62, or run the screen setup in the
  emulator) and where its item values come from; alternatively a navigation patch that skips hidden items (thumbnails would
  still show; GUI code change, p51-class risk).

## Decision [user, 2026-11-30 19:56]: keep II / III as the ISO-400 / ISO-800 versions
- p64 dropped (back to p63). Versions II / III stay in the menu; II = ISO 400 (grain), III = ISO 800 (grain + S-2; only
  PRO Neg Std has a III). ETERNA blk keeps its own thumbnails; KODAK GOLD and PARTIAL COLOR keep theirs.
- Thumbnails: the user's version-I canister draft with the speed in the box's band, canister untouched; font and size matched
  to the user's K. GOLD set (white digits 46 px in a 62 px band, centred on the box x 10..235): Fira Sans ExtraBold (best match
  of all installed fonts, IoU 0.91 on the "200" / "400" digits).

## Build p65 (on p63) - SHA 1498e2b7bd284058d6d38b43ae0d2ba03b21d33be5e1d6bac980f5df0163eb95, NOT camera-tested
Builder p65/build_p65.py + p65/gen65.py (draft + text → same flatten / crop / 96x72 premultiplied pipeline as p43 thumbprep).
Only COMMON 6 sheet 2 differs from p63; main and OSD identical; only the 13 planned cells changed [V].
| cell r | look | label | band (draft px) | digits |
|---|---|---|---|---|
| 44 | PROVIA II | 400 | dark bottom band y 189-245 | white 46 px |
| 47 | ASTIA II | 400 | blue bottom band y 201-248 | white 39 px |
| 54-58 | ACROS II (tones N/S/B/P/G) | 400 | green top square x 95-232, y 30-116 | white 46 px |
| 60 / 61 | PRO Neg Std II / III | 400 / 800 | dark bottom band y 204-257 | white 46 px |
| 63 | CLASSIC CHROME II | 400 | yellow area under the banner y 184-244 | dark brown (banner text colour) 46 px |
| 65 | CLASSIC Neg II | 400 | blue / green bottom area y 199-258 | white 46 px |
| 74 | ETERNA BLEACH II | 400 | black top band y 24-72 | white 41 px |
| 76 | PRO Neg Hi II | 400 | dark / purple bottom band y 199-256 | white 46 px |
- Note: CLASSIC CHROME II still has no grain (its Diorama flags must stay), so its "400" is only a label.
