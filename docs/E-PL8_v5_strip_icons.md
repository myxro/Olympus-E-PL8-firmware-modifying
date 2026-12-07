# E-PL8 v5/v6: strip icons, symbols, ARTn labels, green selected glyph (2026-11-21)

Tags: [V] = verified by running a tool on the file; [I] = inference; [H] = observed on the user's camera.
Builds on E-PL8_string_rename_v4.md (names) and E-PL8_1.1_firmware_findings.md (OSD bitmap/stream formats).

## What v5 changes
Package epl8_SD_v5.zip -> DCOLYMP/E1269999.BIN, SHA-256 76b98fb13ffe4c52d84989071dad8e9e729e6c9bdd62dc265c5f7a8abf8798bb (zip SHA e9d4e50c...f3089). Contains v3 (54x54 dial badges, camera-proven) + v4 (names) + the items below. NOT yet camera-tested.

1. 69 ART icon bitmaps re-drawn as film canisters (bottle + cartridge, letter code P V As Ra Nh Ns Cc Nc Nn E Eb A B Se), same drawing as the 54x54 badge. Each stream is re-encoded in place inside its original extent (zero padded).
2. "ARTn" label strings (the text on the big green control-panel tile and the other ARTn labels) -> short names PROVIA, VELVIA, ASTIA, REALA, PRO Hi, PRO Std, C.CHROME, C.NEG, N.NEG, ETERNA, E.BLEACH, ACROS, MONO, SEPIA.
   - Label sets (identical "ARTn" text in all 34 languages): set A = indices 341-348 (ART1-8), 352, 353, 1836, 2093, 1250, 1251 (ART9-14); set B = 1781-1788 (ART1-8), 1808, 1809 (ART9-10).
   - 27 languages get names + A + B, resources 5 and 27 only names + A (free room 58 B / 64 B < 76 B needed), resources 2, 3, 17, 18, 32 stay stock (CJK/Thai).

## Icon families (all ART-n bitmaps) [V]
Palette semantics read from the stock data: 0 transparent; 4 / 5 / 6 = white / light grey / dark grey (AA ramp); 16 black; 17 / 18 = 50 % / 25 % black (shadow); 22 / 23 / 24 = white at 100 / 50 / 25 % alpha; 100 / 101 = glow (palette dependent; yellow-green in the selected strip palette).

| Family | Size | Use (from screenshots / structure) | ART n -> bitmap id |
|---|---|---|---|
| F0 | 54x54 | mode-dial badge (white tile) - v3, camera-proven | 1188-1195, 1187, 1301, 2323, 1732, 601, 602 |
| F1 | 44x32 white alpha (22/23/24) | Picture Mode strip, unselected | 1=1507 2=1508 3=1509 4=1510 5=1511 6=1512 7=1513 8=1514 9=1515 10=1516 11=2581 12=1598 13=159 14=160 |
| F2 | 50x38 white + black outline + 25 % shadow | overlay icon | 568-577 (1-10), 2376 (11), 688 (12), 596 (13), 597 (14) |
| F3 | 50x38 same as F2 with glow (100/101) | role NOT confirmed (was assumed to be the selected strip icon; it is not, see SEL) | 1=810 2=811 3=819 4=858 5=880 6=906 8=910 9=970 10=971 11=992 12=1024 13=1473 14=1474; **ART7 missing** |
| F4 | 50x38 white tile, black glyph | tile icon | 1=163 2=186 3=188 4=190 5=192 6=194 7=196 8=198 9=200 10=202 11=2374 12=614 13=599 14=600 |
| SYM | 44x32, 2-bit (mode 1; 3/2/1 = full / 2/3 / 1/3 alpha) | inline symbols in strings and lists | 1=A034 2=A036 3=A037 4=A038 5=A039 6=A03A 7=A03B 8=A03C 9=A03D 10=A035 11=A066 12=A06C 13=A07E 14=A07F |
| SEL | 64x48, fill = vertical green gradient (indices 84-96), black outline 16, halo 100/101 | **Picture Mode strip, selected (enlarged yellow-green) icon** - found 2026-11-21 from the user's report; rendered with palette #10 (palette index 10 at 0x7e5ed484) | 1=551 2=552 3=553 4=554 5=555 6=556 7=557 8=558 9=559 10=560 11=2373 12=689 13=123 14=124 |
| T64 | 64x48 tile: green gradient tile (palette 10), black glyph, rounded frame | tile in mode grids/lists (same family as the scene-mode tiles 203-247); replaced in probe v1 with canister + name, appears green in palette 10 | 1=164 2=165 3=187 4=189 5=191 6=193 7=195 8=197 9=199 10=201 11=2371 12=623 13=120 14=121 (2372 = ART BKT) |

F3 ART7 (not needed for the strip): searched every decoded bitmap (all 3141 mode-3 + 428 mode-2 bitmaps are decoded, none undecoded) for a 50x38 bitmap with glow indices whose white/black structure matches F2 ART7 (id 574): none. Candidate id 1915 has the same extent (1003 B) but is a different icon. [V] The strip's selected ART7 is bitmap 557 (SEL family), which v6 replaces, so this gap only affects the unconfirmed F3 role [I].

## Stream encoder notes [V]
- Stream = 4-byte header (h-1 low byte, (h-1)>>8 | ((w-1)&15)<<4, (w-1)>>4, mode) + 64-bit groups; last group is truncated to the bytes actually used (stock extents are exact, e.g. 606, 619 B), so capacity = 4 + 8*groups + partial bytes.
- Mode 3: 8-bit index + 2-bit run + 10-bit token, 6 tokens per 8 bytes. Mode 1 (2-bit symbols): 2-bit index + 2-bit run + 4-bit token, 16 tokens per 8 bytes. Max run is 4 pixels in both, so a WxH bitmap needs at least W*H/4 tokens; the 44x32 icons have ~100 tokens of slack, hence pixel-snapped edges, 1-2 px walls and thresholded anti-aliasing.
- All 69 new streams fit (e.g. symbols 232-256 B available); each decodes back exactly with decode_rle from the final payload and through the OSD loader (o.symbol / descriptor lookups).

## Checks run on the final image [V]
- parse() re-validates all 3 block checksums; file size unchanged; main (0x100) and resources (0x106) payloads identical to stock.
- Differences from stock in the OSD payload lie only in: string tables (rebuilt per language), the 69 new icon slots, and exactly the bytes v3 already changed (14 x 54x54 badges + 64x48 tiles; set equality checked).
- For all 34 tables the strings equal stock + the planned edits; skipped languages byte-identical to stock.

## Risk notes [I]
- The string-run rebuild (v4 method, now with 24 more strings per language) is still not camera-proven; if names/labels are garbled, DCOLYMP from epl8_SD_probe3.zip is the last camera-confirmed state, epl8_SD_restore_stock.zip is stock.
- Family roles: F1 = strip unselected (matches the screenshot), SEL = strip selected (found in v6, replaces the earlier F3 assumption); F2 = live-view overlay (white ART n with shadow, top right in the screenshot) is likely but unconfirmed; the screens for F3 and F4 are not confirmed.
- The photo thumbnails of the ART-mode menu are still not located; film-look processing is untouched (stock engine).

## v6 (epl8_SD_v6.zip, 2026-11-21): green selected canisters
- Trigger: user said that in the strip, the icon under the cursor ("it highlights what mode before you can select") still showed the old ART lettering and asked for the same canisters in green; in the circled strip photo the unselected glyphs are white and the selected one turns yellow-green. [H, user wording; they picked "grid/list of picture-mode tiles" in my question but described the strip behaviour]
- Found [V]: the enlarged selected glyph is the 64x48 SEL family (table above), NOT F3. Palette 10 renders its fill ramp (indices 84-96, dominant index per row 6..42 = 84,85,87,88,90,91,92,94,95,96 from top to bottom) as yellow-green; index 16 black outline; 100 / 101 halo (corner / edge pixels).
- 14 new glyphs: canister drawing (K = 1.12, centre (32, 24.2), dashes kept, 1-px outline, 1-px halo), fill index taken from the stock row ramp. Streams 1419-1488 B vs extents 1480-1600 B (mode 3), all decode back exactly. v6 differs from v5 only in these 14 slots (verified), file SHA-256 7f20f924b053166e3545324c364fbfff7e2a9b53d8da3ac891763c143a6706b6, zip SHA-256 1ec3995255dfb92d4b381f9ce6f092e1ad99578e189d05aaa9a9a0edfa4b0017.
- NOT camera-tested. If the user meant a different screen (the tile grid), the T64 tiles are the black-on-green ones from probe v1.
