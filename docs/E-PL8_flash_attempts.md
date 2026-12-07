# E-PL8 flash attempts log (companion to E-PL8_1.1_firmware_findings.md)

## Flash attempts (user report, 2026-11-19/20)
- Attempt 1: user flashed the zip containing OLY_E_126_1100_0000_0000.BIN; nothing changed (method not stated). The SD updater would not have seen that name.
- Attempt 2: user used DCOLYMP/E1269999.BIN (epl8_SD_patched.zip, 64x48 tile build); camera still looked stock. Not stated whether OK was held at power-on, or what the LED did.
- Checked offline [V]: patched vs stock container headers identical; trailers identical except the OSD checksum word; no version field in the 32-byte header; checksums valid.
- E-PL8 main strings [V]: updater scans folder `DCOLYMP` for `E126????BIN`, `G126`, `H126`, `W126`, `S126`, `A126`, `M126`, `V126`, `D126`, `T126` and the same with `115`.
- From Caduceus (E-P7) and fishcu (PEN-F) [not E-PL8]: the SD updater needs the special power-on mode (hold OK while switching on). On the E-P7 a steady LED then ~2 Hz blink = success, fast blink with no steady phase = rejected.
- Probe v1 (epl8_SD_probe.zip): tile build plus English "Pop Art" -> "PROVIA " in 5 strings. SHA-256 9e325f5c190ba5613317aef5b7c9f275261b7c4bd54ea04e2b2fd36ef2c0cb40. Invisible to the user because the camera is set to Romanian.

## Update 2026-11-20 - camera language is Romanian
- Camera UI language is **Romanian** (OSD res 26). Probe v1 only edited English (res 8), so it could not show. Romanian examples: 598 "Focalizare Fina", 60 "Procesare incrucisata", 63 "Sepia Pal"; its "Pop Art" is still "Pop Art". [V]
- Art-filter names are at the same string indices in every language table (67 plain, 597 `@A034@name`, 1436 `1. name`, 1468/1469 name + variant symbol).
- Probe v2 (epl8_SD_probe2.zip, SHA-256 c7e5247d8f85c45c26275dc2bb84eb897ff9a04f61f1a8ee4c3e1817d8db61b1): tile build + "Pop Art" -> "PROVIA" in all 34 string tables (170 strings, same length). Parse re-validates all block checksums.

## Result of probe v2 (user, 2026-11-20) [H]
- **The name changed to PROVIA in the menu -> the SD update ran and was accepted.** File name `DCOLYMP/E1269999.BIN`, OK-held start-up, card and validator are all fine on the E-PL8. (LED behaviour not reported.)
- **No canisters anywhere**: not the small black/white badge (circled in screenshot_1), not in the art-filter menu strip.
- Diagnosis [V offline]: the 64x48 "ART n" tiles I replaced are not what the live view draws. The circled badge is the 54x54 mode icon family (ids 1188 ... , see findings section 3 / 8). The menu strip uses photo thumbnails that are not in the firmware in any recognisable form (findings section 6).

## Probe v3 (epl8_SD_probe3.zip, 2026-11-20) - RESULT [H, user 2026-11-21]
- v2 + 14 new 54x54 canister mode icons (findings section 8). SHA-256 fe7394c82eee4c6cfdca3d35d9b9dd2ed188eaf379aa369bc9f15c2f87d1361d.
- **User: "that worked, the icons are good in that menu"** (the ART mode badge now shows the canisters). 54x54 mode-icon location confirmed on hardware.
- User then reported two screens that still show the old content (photos picture_mode_menu1 / picture_mode_menu2, Picture Mode in P/A/S/M): (1) Super Control Panel with the big picture-mode tile (green gradient, "ART2") and the label "Soft Focus" above it; (2) the Picture Mode strip along the bottom (small "ART 1 ... ART 6" symbols, selected one enlarged and yellow) with the label "Grainy Film" above it. Also: in the art selection menu only the first name (PROVIA) was renamed.
- Decision (user): rename everything first and test; the big tile / thumbnails ("big colour canisters") come after.

## Build v4 (epl8_SD_names_v4.zip, 2026-11-21) - names
- All 14 art-filter names -> Fuji names in 29 of 34 language tables (details and method: E-PL8_string_rename_v4.md). v3 icons kept. SHA-256 52b348b9fdd0168c84982919658d28ec445c4e7d812744a1a5e98037812a8e9a.
- Offline checks [V]: all block checksums valid; every string of all 34 tables compared with stock (only the intended ones differ); pointer tables contiguous/ordered; header and footer of each table untouched; changes outside string tables are only the 14 new 54x54 icons and the 14 older 64x48 tiles.
- NOT camera-tested: this rebuilds each language's string run (strings shift, pointer values change). Same-length in-place edits are the only string edit proven on an Olympus body (Caduceus, E-P7).
- Awaiting: does the Romanian UI show the Fuji names in the Picture Mode label (screens 1 and 2), the art-filter menu and lists? Any garbled text elsewhere in the menus?

## Build v5 (epl8_SD_v5.zip, 2026-11-21) - strip icons, inline symbols, ARTn labels
- User asked (twice) to "continue with the rest and strip's small symbols change"; no feedback on v4 was reported, so v5 stacks on v4 (names) + v3 (badges).
- New: 69 canister bitmaps for the Picture Mode strip (unselected + selected), overlay, tile and the 14 inline symbols; "ARTn" label strings -> short Fuji names (29 languages; 5 CJK/Thai stay stock). Details, family map and checks: E-PL8_v5_strip_icons.md.
- SHA-256 of DCOLYMP/E1269999.BIN: 76b98fb13ffe4c52d84989071dad8e9e729e6c9bdd62dc265c5f7a8abf8798bb. Offline checks [V]: block checksums valid, all 69 new streams decode back exactly from the final payload, no change outside string tables / new icon slots / v3's bytes.
- NOT camera-tested. Known gap: ART7 (Classic Chrome) has no selected-state strip bitmap in the firmware data, so it may keep the old text when selected.
- Awaiting: Picture Mode strip icons (unselected, selected yellow), big tile label, ART-mode overlay, lists with inline symbols; any garbled text from the larger string rebuild.

## Build v6 (epl8_SD_v6.zip, 2026-11-21) - green selected canisters
- User: the strip icon under the cursor still shows the old ART lettering; wants the same canisters but green (white when not selected, as in the stock strip). Cause: the selected glyph is a separate 64x48 family (ids 551-560, 2373, 689, 123, 124), not the 50x38 "F3" set I had assumed. Details in E-PL8_v5_strip_icons.md.
- v6 = v5 + those 14 bitmaps redrawn as green gradient canisters. SHA-256 of DCOLYMP/E1269999.BIN: 7f20f924b053166e3545324c364fbfff7e2a9b53d8da3ac891763c143a6706b6. Offline checks [V]: block checksums valid, only the 14 slots differ from v5, all 83 icon slots decode exactly.
- NOT camera-tested. No user feedback on v5 had been received when v6 was built.

## Build v7 (epl8_SD_v7.zip, 2026-11-23) - RESULT: no visible change [H]
- v6 (user's own file, SHA-256 7f20f924... confirmed) + strings 545 / 1827 ("ART") -> `@A041@` (symbol A041, a JPEG-Edit icon, redrawn as a letterless canister) in 29 languages. SHA-256 148125625d2dd6db93901b3e86ac76d93fee4375c9d53a02184b93dd8f5f35a9.
- User (camera in **English** now): the live-view "ART 8 [I] / Effect Off" indicator still shows ART. So strings 545 / 1827 do not draw it.
- Searched again [V]: no stock bitmap carries that indicator's "ART" lettering (exact-index template from ART BKT 3358 matches only 3358); no "Effect Off" bitmap; main contains no UTF-16 "ART"/"Effect"; the ASCII "ART" in main (0x172e24 etc.) are debug key-name tables. Remaining candidates: OSD fonts (res 35-68, glyph format not decoded) or code-drawn.

## Probe 8 (epl8_SD_probe8.zip, 2026-11-23) - diagnostic, awaiting photos
- v6 + same-length markers in res 8 / 26 for "ART", "Art Effect Off", "Effect" (614 / 1009 / 2159), six "Off" strings; symbols A010-A012 -> barred boxes; bitmaps 135, 735, 2044, 1558, 1038, 675, 839, 840, 821, 3502-3504 -> solid blocks. SHA-256 c8f3c046e1723a98483bd842aa5c42a38fcc45e08a68a1cf839372b010d9ae54.

## Probe 8 result (user, 2026-11-23) [H]
- No marker appeared in the art-selection screen. Photos of all 14 modes + ART BKT (IMG_9147-9176): the right-hand indicator still shows "ART n" + boxed I / II / III and "Effect Off" in every mode. The boxed II still reads II although probe 8 replaced symbol A011 -> the indicator does NOT use OSD symbols A010-A012, the OSD strings ("ART", "Effect", "Off"), or the digit / boxed-numeral bitmaps tried. "Effect Off" is drawn in a different (humanist) font than the condensed OSD icon text. Not a stock bitmap either (template + IoU searches over all 3569 bitmaps, 2026-11-23). Remaining candidates: OSD fonts res 35-68 (per-language fonts loaded at 0xbfc8a000; format not decoded) or graphics built by code (`OSDEffect::LVguidePlate` at main 0xa461ed).

## Build v8 (epl8_SD_v8.zip, 2026-11-23) - ART BKT canisters
- v6 + bitmap 2324 (ART BKT 54x54 live-view mode badge, seen in IMG_9176) and 2372 (ART BKT 64x48 green tile) redrawn as canisters: code "Bk", label "BKT". Only these 2 bitmaps differ from v6. SHA-256 e4eee46e789c38f5d61d7c12e02d39ef9edaec58ab3701ab98a3a416cfe1330f. NOT camera-tested. v7 / probe 8 changes not included.

## Probe 9 (epl8_SD_probe9.zip, 2026-11-23) - RESULT [H]
- v8 + same-length markers in every English / Romanian string containing PROVIA / Effect / Off / OFF / ART / Art (93 + 34 strings). SHA-256 1ca0489915239f4014fe9e64144d153f24d9341362cc10fa64dc0c67d6c55280.
- Installed (strip label read "PR#VIA I"; effect-menu labels "A#t FX#FX# Q#Q", "Blur FX#FX#: Top and Bottom"). The right-hand indicator still read "ART 1 [I] / Effect Off", and the big "Off" at the start of the effect strip stayed too.
- Conclusion [V+H]: the indicator does not come from the OSD string tables, the 272 symbols, or any of the 3569 bitmaps (every bitmap now viewed or template-searched). The 34 OSD fonts (res 35-68, format decoded: see toolkit epl8fw/fonts.py) hold plain text glyphs only. Main / 0x106 contain no "Effect"/"Off" UI text and no embedded mode-3 images. Remaining unexplained data: a 110 KB high-entropy blob with a "CMIO" header at main 0x178220-0x193000, and the 0x106 res4 tables (1-2 MB, 32-bit values, not images). Most likely the indicator lives outside the update file or in a packed form; not editable with the current tools.
