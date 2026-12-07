# E-PL8 string tables and the Fuji rename (build v4, 2026-11-21)

Tags: [V] = verified by running a tool on the file; [I] = inference; [H] = observed on the user's camera.
This note supersedes the "names unchanged" lines in E-PL8_1.1_firmware_findings.md sections 4 / 7.

## String table layout (OSD resources 1-34) [V]
- 34 language tables, 2536 strings each, same indices in every language. All load at the same runtime base 0xbfd0a000 (one language at a time). English = res 8, Romanian = res 26.
- Resource layout: `[8-byte header: p0, p1][strings, contiguous, index order, UTF-16LE, null-terminated][pointer table at p0, 2536 x u32, absolute][~74 B zero][footer ~69 B: "OlympusLanguage_<xx>tft" ...][zero padding to 512 B]`. p0/p1 = start/end of the pointer table, read only from this header (no other reference to a table address exists in the OSD; main references the base 0xbfd0a000 once at decoded offset 0x26d946).
- The strings region is packed: sum of string lengths = p0 - 8 (2-byte gap in a few tables). So there is NO free room inside a table; the zero padding after the footer is not known to be loaded by the camera, so it was not used.
- Free room per table is tiny (17 B ... ~600 B of padding after the footer), so longer names can only be accommodated by shortening other text in the same table or repacking.

## Where the 14 filter names appear (per look: plain / `@A0xx@name` / `N. name` / name+`@A08E@` variants) [V]
- Plain names: 60-69, 1584, 1849, 1161, 1162. With ART symbol: 597-603, 582, 583, 650, 1585, 1850, 1163, 1164. Numbered lists: 1436-1439 ("1. Pop Art" ... "4. Cross Process"). Another list with symbols A042-A045: 1187 (Grainy Film), 1225 (Pin Hole), 1238 (Diorama), 1261 (Dramatic Tone). Variant forms (name + I/II/III symbol A08E / A08F / A090): 1468, 1469, 1482-1485, 2111-2117, 2120-2128, 2133-2135.
- NOT renamed on purpose: 764 / 2136 "Soft Focus Effect" and 765 / 2137 "Pin Hole Effect" (separate effect settings).
- Translations differ between strings of the same language (e.g. Romanian 1225 is the English "Pin Hole" while 69 is "Stenopa"), so the rename splits each string into prefix tokens (`@A0xx@`, `N. `), name, and trailing symbols, and replaces only the name.

## Method used for v4 [V offline]
1. For each language: take the stock strings (raw bytes for unchanged ones), replace the name in the 61 listed strings, and re-emit the whole string run in the same order from offset 8. Update all 2536 pointers to the new addresses. Keep p0, p1, the pointer-table position, the footer and the resource size unchanged; zero the freed tail of the string run.
2. Condition: the new run must not be longer than the old one. Result: net size change per language is negative for 29 tables (English -116 B, Romanian -310 B), positive for 5 which are left exactly stock: Simplified Chinese (res 2, +518 B), Traditional Chinese (res 3, +464), Japanese (res 17, +302), Korean (res 18, +488), Thai (res 32, +24).
3. Mapping (slot -> name): ART1 PROVIA, ART2 VELVIA, ART3 ASTIA, ART4 REALA ACE, ART5 PRO Neg. Hi, ART6 PRO Neg. Std, ART7 CLASSIC CHROME, ART8 CLASSIC Neg., ART9 NOSTALGIC Neg., ART10 ETERNA, ART11 ETERNA BLEACH, ART12 ACROS, ART13 MONOCHROME, ART14 SEPIA (user's agreed look order).
4. Checks [V]: parse() validates all three block checksums; for all 34 tables the decoded strings equal "stock + intended edits" (skipped tables byte-identical to stock); pointers strictly increasing and contiguous from 8; bytes after the pointer table (padding, footer) identical to stock; main (0x100) and resources (0x106) identical to stock.
- Package: epl8_SD_names_v4.zip, DCOLYMP/E1269999.BIN, SHA-256 52b348b9fdd0168c84982919658d28ec445c4e7d812744a1a5e98037812a8e9a (includes the v3 canister mode icons and the earlier 64x48 tiles).

## Risk note [I]
- Same-length in-place string edits are camera-proven on the E-PL8 (PROVIA, 2026-11-20) and on the E-P7 (Caduceus). Rebuilding the string run (all pointers change) is not proven on any body; it relies on the UI reading strings only through the pointer table. If the camera shows garbage text or hangs in menus, restore with epl8_SD_restore_stock.zip and fall back to same-length-only edits.

## Not done yet
- Small "ART n" symbols in the Picture Mode strip (2-bit symbols A034 ... drawn in text colour), the big green picture-mode tile in the control panel, the photo thumbnails of the ART-mode menu (not found in the firmware, findings section 6), and the image look itself.
