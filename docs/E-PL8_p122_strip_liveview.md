# E-PL8 p122: live view follows Cream / Black / Olive, 13-item effect strip carousel, strip names (2026-12-07)

Continues E-PL8_p121_effect_icons_languages.md. Tags: [V] verified with a tool on the file, [I] inference, [H] seen on the camera.

## p121 result [H, 2026-12-07 00:38]
- Strip icons for Polaroid Cream / Black show. Live view: Cream -> Black did not change the frame; Star Light -> Black did; Black -> Cream
  stayed black until going through White. After Film Edge (index 9) no more icons: Olive, Expired, Halation (indices 10-12) blank, and
  going back from Expired to Olive the label still read "Expired Film". Save times: cream = white, black ~1.5x, olive ~3x.

## p122 - SHA 3ed36563d7e2824ac4f9097120e96e63cfc0c5bdc04bc46c35bea7f76b3bd886 (zip 94a0105d...)
/path/to/workspace/epl8_SD_p122.zip (also Downloads); builder p122/build_p122.py (= p121 builder on frame42 + step 12).
**Result [H]: pending.**
- **Live view not following 10 <-> 11 <-> 12 [V code + I]:** the live-view module restarts only when its subscribed effect flags change
  (soft / frame / blur / shade / star / pin / white edge, from the picture-info effect bytes). The ART path of the picture-info fill
  (0x3bde52; value -> byte switch at 0x3be050, values 1..9 only) set no byte for 10-12, so Off / Cream / Black / Olive all looked the same
  to it. Fix: 0x3be051 jumps to a cave (c8 0x100a098) that sets, for 10 Frame + Shade L&R, 11 Frame + White Edge, 12 Blur L&R + White
  Edge (+ master +0x49bf). RT (frame42) clears 0x3800 from any Frame job, so the jobs still run Frame only; olive: REC records Film as
  before. Live-view rate lookup with two flags = error = rate unchanged (as for other zero entries). Emulator route2: 10 new cases OK.
- **Strip = wrap-around carousel [V objdump + emulator]:** handler 0x9ae00a builds a ring at screen +1572: count 8 -> 9 entries, else
  12 x u16 = {9876, values of items 0..9, 9876} (hard-coded for 10 items), then a 10-item state machine picks the 9-slot window start;
  draw 0x9ae7a9 (count >= 8) reads ring[start..start+8]. Items 10-12 were never in the ring. Fix: ring as u8 (writes f073 -> f053,
  add 2 -> 1, sentinels at +9 / +14, loop to 13; reader 0x9ae8a8 movhu -> movbu), sentinel byte 148 with its own blank record in the
  effect icon table (15 records now), and at 0x9ae20a a jump to a cave (0x100a0dc): window start = clamp(cursor + 1 - 4, 0, 6)
  (cursor centred, ends clamped), then the stock draw. Emulator t_strip122 (real builder + cave + draw, fake 13-item list): ring, start,
  all 9 slot icons (lime large on the cursor slot) and the name-label value correct for every cursor 0..12.
- **Strip label:** 0x9ab601 searches the strip name list (screen +1552 -> descriptor 0xcb3684 = 10 items) -> new 13-item list at
  0x1018d38 (D9 space), names 10 -> 1629, 11 -> 1631, 12 -> 1641 = plain "Polaroid Cream" / "Polaroid Black" / "Film Edge Olive"
  (built-in EVF help texts), translated in CJK / Thai (those three removed from the trim list; zh trims 8, ja 3, ko 4).
- Not changed: save time of black / olive (CPU recolour of 160 rows / ~2 M words); possible speed-up = olive holes by DMA rect fills.

## Recovery
Battery out, mode dial P, reflash p120 (confirmed 2026-12-07).

## p122 result [H, 2026-12-07 01:11]: all strip icons show; Cream -> Black still kept the cream frame until a half-press
- Reading [I]: the live-view module restarts for frame / soft / pin / blur / star changes but not for Shade / White Edge alone (Cream =
  Frame + Shade L&R -> Black = Frame + White Edge changed only those two).

## p123 - SHA 5b83ed82c74dd38811c466dc54102edb2cb689552f32a1876606beb95c608208 (zip 41c4340e...)
/path/to/workspace/epl8_SD_p123.zip (also Downloads); builder p123/build_p123.py (frame43). Signatures: cream = Frame + Soft Focus (+0x49c0),
black = Frame + Pin Hole (+0x49c1), olive = Blur L&R + Pin Hole. RT drops 0x80 / 0x400 / 0x3800 from Frame jobs and from recorded jobs
(stock Soft Focus / Pin Hole alone untouched). Emulator: route2 incl. 10 new cases, strip, Halation, piece rows, names all OK.
**Result [H]: pending.**

## p123 result [H, 2026-12-07 01:25]: still the same (Cream -> Black keeps cream until a half-press)

## p124 - SHA 299347c1d6593aa18c8fb802ad8a22f37dde01ab79ad30e428ec583e8e52b723 (zip ba3d4fce...)
/path/to/workspace/epl8_SD_p124.zip (sent in chat; the computer was offline, so not copied to Downloads); builder p124/build_p124.py (frame44).
**Result [H]: pending.**
- **Real cause [V objdump + emulator]:** the live-view module follows the art-effect *state block* filled by **0x21c701**(a0 = block,
  d0 = art effect, called e.g. at 0x21be84 with setting 0x44d1): +12 any, +13 soft, +14 pin, +15 frame, +16 white edge, +17 star,
  +18 blur L&R, +19 blur T&B, +20 shade L&R, +21 shade T&B, switch on 1..9 only (jump table 0x2d0d88). Values 10 / 11 / 12 all gave
  "any" alone - identical, so no restart (emulator t_state124 on p123: duplicate states). The picture-info bytes changed in p122 / p123
  are not what it watches.
- Fix: 0x21c75b jumps to a cave (0x100a19d): 10 = frame + shade L&R, 11 = frame + white edge, 12 = blur L&R + white edge; the picture-info
  cave back to the same pairs (p122). RT (frame43/44) removes 0x80 / 0x400 / 0x3800 from Frame and recorded jobs. t_state124: all 13
  values give distinct states, 1..9 unchanged.
- **Olive photo save time:** frame44 OLR recolours the two text rows (TY and PH - TB, 72 rows) over the whole width and the sprocket holes
  (96 x 96 at HY / PH - HY - 96, same n / x as FE) only in their own columns; RECOL takes a column range in a1 (x0 << 16 | x1, 0 = all).
  Emulator: 116 M -> 62 M instructions for a 4:3 olive photo; holes black, base olive, amber kept, outside untouched. (Assembler note:
  `clr a1` is an AM33 extension the emulator rejects - use `mov 0,a1`.)
- Not changed yet: black / cream paper recolour band (160 rows x all columns); could be limited to the date / settings columns.

## p124 result [H, 2026-12-07 15:52]: Cream -> Black still not refreshed; photos clean; olive save ~2x the black Polaroid
- Finding [V objdump]: 0x21c701 is the *maker-note* effect record (caller 0x21bd86 fills a block in the picture info: art info,
  effect bytes), not live-view state. The live-view module subscribes (table 0x5ec428..0x5ec650, {setting, code}) to the P-mode effect
  settings 0x6201 / 0x61c1 / 0x61e1 / 0xe891 / 0xe881 / 0x6b11 / 0x61d1 / 0x6a01 / 0xee41 / 0xee31 and to art id 0x9481 / version 0x44c1,
  but **not to the art effect 0x44d1**; how a stock effect change reaches it is still unknown. Observed rule: a change with a stock value on
  one side refreshes the live view, new <-> new (10 / 11 / 12) does not.

## p125 - SHA 114a5050f7ea87e2119f97c54dbeff9919d1c631b29970fbe3a654b79de401cc (zip 6effb504...)
/path/to/workspace/epl8_SD_p125.zip (also Downloads); builder /path/to/workspace/w/p125/build_p125.py (frame45 in /path/to/workspace/w; the old workspace
is read-only now). **Result [H]: pending.**
- Effect order Off, Soft, Pin, Light Leak, **Cream, Polaroid, Black**, Star, Quartz, Film Edge, Olive, Expired, Halation (menus, value
  lists, strip names): no two new effects are neighbours. The p122-p124 experiments removed (0x3be051, 0x21c75b stock again).
- Olive photo save time: GLH fills each sprocket hole black with one DMA fill per column of the rounded 92 x 92 shape (HOLR table, 92
  fills per hole, 4048 per 4:3 photo) instead of decoding the cream hole; GLCO recolours each decoded glyph cell (olive mode) right after
  its decode; no band recolour left. Emulator: 9.7 M instructions (p123 116 M, p124 62 M); holes covered, text recoloured, amber kept.
- Frame bug fixed on the way: OLR (p124) stored a local at (8,sp) of a 24-byte frame = a saved register slot (a call with [d2,d3,a2,a3]
  saves them at the top of the new frame); new routines use frames 40 / 48.

## p125 result [H, 2026-12-07 16:10]: Polaroid paper live view works in the strip (new order); olive still ~1.8x the black Polaroid,
plain Film Edge faster than olive -> the 4048 per-column DMA fills cost more than the 44 hole decodes they replaced.

## p126 - SHA 3e1ad69f93b6639140a975c346737a61f28ad5907f734bc96121fcebc535d4f4 (zip 0c51f43c...)
/path/to/workspace/epl8_SD_p126.zip (also Downloads); builder /path/to/workspace/w/p126/build_p126.py (frame45). **Result [H]: pending.**
- New colour piece in slot 48 of both piece sets (the side tile, unused since p120's SIDEF): black rounded hole on the olive base
  (52,45,27), 96 x 96 photo / 16 x 16 live view; stored JPEG decodes to YCbCr (45,117,132) around (OLIVEW 45,118,133) and (16,126,128)
  inside. GLH: olive photos set DC.pc = 48, call GL, restore FP_HOLE -> the same 44 decodes as plain Film Edge; GLCO skips piece 48.
  Olive extra over plain Film Edge = the per-glyph recolour only. Emulator: olive 9.7 M instructions, 44 hole decodes, no hole fills.

## p126 result [H, 2026-12-07 16:33, test pictures 30 = PC070001-05: cream, white, black Polaroid, Film Edge, Film Edge olive]
- Olive photo: 3 of 44 holes missing (pure olive: top x 697, bottom x 281 / 489 - the decode never landed); plain Film Edge all 22 + 22
  holes. Emulator: no RECOL rect ever touches a hole (RECOL entry logged: rows = caller's (4,sp) = (RCF + 4, sp) at entry).
- User: write times still high (no numbers); list items 3 (KODAK slot), 5 (Photo Story frame), 7 (review spots) dropped; 4 (paper
  speed) "done"; 6 (menu symbols) fine as is; 8 (menu Cream -> Black) works.

## p127 - SHA b286a1030e866642219623713ff7a735b1677f5dcb44c2905474fd45e7198005 (zip d411095a...)
FE picks the hole piece itself (FP_HOLE, or 48 for olive photos) and calls GL as for plain Film Edge (GLH and its extra frame
removed): the olive hole sequence is now the plain one apart from the piece. Pending: camera test + a timing comparison.

## p127 result [H, 2026-12-07 16:51, test pictures 31 = PC070001, olive]
- Save times: White Polaroid 5 s, Black Polaroid 5.5 s, plain Film Edge 5.5 s, **Film Edge olive 9.3 s**.
- Olive photo: top hole 4 (x 697) missing again (pure olive, no partial pixels); test 30 (p126) lost top 4 + bottom 2 / 3. Same
  photo-start positions each time, never on plain Film Edge.
- Cause [V code]: GLC ignored failures. F_LOAD (0x46237f) / F_DEC (0x46243a) both return u16 != 0 when the work request 0x43fa74(d0 = 18)
  through 0x44b0fd fails (0x9e01 no buffer, 0x9ec3 no address) or the decode 0x44f053 fails; GLC skipped the piece on a load error and
  never checked F_DEC. Failures only on olive photos (and p120's missing side tile was also on an olive photo) -> memory pressure:
  olive photos had their own full-size frame-cache entry (key byte 5 0xA8) next to Film Edge's 0xA3.
- OS service [V]: **0x1070b = dly_tsk(d0 = ticks)** (`call 0x1070b,[d2,a2,a3],16`; timed wait, E_TMOUT -50 -> 0, E_CTX -25 outside a task).
  Found through the "per_alex_sio_tx_open tslp_tsk" message (string 0xdf264, xref 0x5d63c, call at 0x5d62d with d0 = 1).

## p128 - SHA 1ace8700006560eb0975ef0966d02e1f7975e6324d67b181d7f613181ec58dea (zip 7ce01fb0...)
- Olive photos use the Film Edge photo key 0xA3 (W0_K: design 8 -> 3 before `or 0xa0`): both redraw the whole entry each shot, so one
  full-size entry less in memory during the save. Live-view keys unchanged.
- GLC retries: F_LOAD error -> dly_tsk(5) and load again from a re-zeroed descriptor; F_DEC != 0 -> dly_tsk(5) and decode again;
  at most 20 tries per piece, then skipped as before. Applies to every piece decode (glyphs, holes, corners, band tiles).
- Emulator: t_frame45 76 checks OK (olive key 0xA3, injected load / decode failures land the same decodes, waits = failures, frees
  balanced, give-up after 20); strip / hal / prow / name suites OK; t_state124 5 fails = the p124 experiment removed in p125 (same on p127).
- Pending: camera re-time (olive vs plain Film Edge) and hole completeness.

## p128 result [H, 2026-12-07 17:22]: olive holes all there, but the camera hung while saving (battery pull; the picture was written OK)
- Reading [V code + I]: F_DEC = submit (0x44f016 -> 0x44fb1c) + wait (0x44eef2, 0x44b4d1 with 1000) and returns the submit / wait /
  hardware status. Only 0x9e01 (0x44f07c / 0x44b0fd no buffer) and 0x9ec3 (no address) mean nothing was queued; p128 retried any status,
  so a wait / decode status led to a second decode behind one that may still be pending -> decoder stuck after the frame was done.
  dly_tsk itself keeps d3 (0x18267 saves d2 / d3 with movm).

## p129 - SHA 02f023672e521c7c1c99bc779946f7729880282b8dd3aaca14954e26c10e0fb8 (zip c2fbad9a...)
- = p128 with the F_DEC retry only for 0x9e01 / 0x9ec3 (any other status: piece given up, as p127). F_LOAD retry and the shared 0xA3
  photo entry kept. DIR60 moved from .c4 (full by 10 bytes) to .c2.
- Emulator: t_frame45 all OK incl. "0x9e01 retried, 0x9ec8 not"; strip / hal / prow / name OK.
- Recovery if it hangs: battery out, dial P, reflash p127.

## p129 result [H, 2026-12-07 17:32, test pictures 32 = PC070002, olive]: no hang; holes top 18, bottom 18 / 21 missing; save ~2x the black Polaroid
- Early holes now land (no-memory retries work); the late ones fail after submission (not retried, by design since p128 hung).
- Emulator with realistic decoded pixels (near-black JPEG noise in the buffer): olive photo 7.7 M instructions, **olive live-view rebuild
  16.0 M** (whole-buffer RECOL; plain Film Edge live view 15 k). The live view rebuilds around every shot, in parallel with the save:
  CPU + decoder contention = the extra time and the late hole failures [I].

## p130 - SHA f1004c3ed76a0618c019218b833ad0eb2bbb666243d69afe33063dd9c2fc4641 (zip 8d73e568...)
- SPAN fast path (olive mode only): word + 0x04000400, & 0xf8e0f8e0 == 0x80008000 (Y < 32, Cb / Cr 0x7c..0x83) -> OLIVEW directly;
  ink / edges keep the blend. No false positives from carries (checked: Y bytes get no add).
- LVOR: live-view olive recolours top / bottom band (all columns) + window rows of columns < OX + SIDE + CR and >= OX + PW - SIDE - CR.
- HOLC: GLC (moved .c4 -> .c8) sets DC.fl (byte 134, W0 frame spare) when a piece is not decoded; after each olive photo hole FE calls
  HOLC, which draws the rounded 92 x 92 hole as 92 colour DMA fills of BLACKW (inset table HOLV, radius 24, even rows).
- Emulator (noise): olive photo 7.7 M -> 1.5 M, olive live view 16.0 M -> 0.75 M; all frame checks OK incl. failed hole -> 92 fills,
  live-view window untouched; strip / hal / prow / name OK.

## p130 result [H, 2026-12-07 17:48]: "no effects work now"
- Cause [V]: the new failure-flag clear in GLC (`clr d0; movbu d0,(DC_FL,a3)`) went in before `mov d0,d2` (picture id), so every
  F_LOAD asked for picture 0 instead of 60 (GL / LVF always pass 60 = RAM directory entry 60, which holds the piece). The emulator's
  loader stub ignored the id. New check: all olive-photo loads ask for 60, same list as p129 (fails on p130).

## p131 - SHA 10c0a42867ab9efe9b90e62758994f7fa7f9f12da7d8b196fde67150b4803e46 (zip d978b98e...)
- = p130 with GLC's entry order fixed. All frame checks OK, scene call logs identical to p129 (only the getter count of the added runs
  differs); strip / hal / prow / name OK; olive photo 1.5 M / live view 0.75 M instructions (noise run).

## p131 result [H, 2026-12-07 18:04]: all effects OK, pictures OK (holes complete), olive save speed OK. **p131 = current good build**
(recovery: battery out, dial P, reflash p131).
