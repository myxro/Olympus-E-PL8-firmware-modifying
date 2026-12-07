# E-PL8 - ART12 live-view frame rate (item 7)

Companion to E-PL8_tone_curves.md (Watercolor work: rounds 5-6, probes 23-34). Tags as there.

- Ruled out as the cause [V]: imgpro step lists (ART12 already on the fast plain route, no effect flags, 0x450ba9 count 0); Watercolor
  key compares 0x4738d3 / 0x47974a (stage 0x600 / 0x602 only), 0x4779c5 (range check), 0x46dab0 (ISO extra-pass skip);
  usFpsImgpro (job +0x1574) is only copied from the LV/exposure info; LV-mode byte (+51 of the 70-byte struct 0x60790c9a) comes from
  a mode callback; properties 0x8551 / 0x8561 are movie settings.
- Art ids = key low byte: 100 Pop Art … 109 Dramatic, 119 Key Line, **120 Watercolor**, 121 Vintage, 122 Partial Color.
- **Exposure-module art switch [V]:** 0x5455fa (in 0x54558b, called from the AE request builders) maps art id 100-120 to an id byte
  (tables 0x601f08 / 0x601eb4): 100→79/70, 101→78/69, 102→80/71, 103→81/72, 104→83/74, 105→82/73, 106→88/86, 107→87/85,
  108→93/91, 109→97/96, 110→146/145, 119 (Key Line)→164/163, **120 (Watercolor)→183/181**; 121/122 not listed. Probably the AE
  program-line / LV exposure id per art filter.
- **Probe 45** (on p44, 2 bytes): Watercolor ids → Key Line's (0x545650 0xb7→0xa4, 0x54569f 0xb5→0xa3). Diagnostic for the slow
  ART12 live view. Builder p45/build_p45.py. SHA 3d7a0936….
- **Probe 45 RESULT [H]:** ART12 live view still slow; stills fine (indoor kitchen shots). The exposure art ids are not the cause.
- **Watercolor live-view specials in the ISP request scheduler [V]** (art type byte +8 == 1, art id u16 +10 == 120):
  - 0x437a49: for job types &0xf00 == 0x100 or &0xf0 == 0x40 (live view) sets bit 1 at +108 and request filter/resize mode
    (req+33) = 5 (filter 0x5bb268).
  - 0x43d0b0: job type 0x110 → buffer margins +16 / +16; 0x43d1c7: −16 when +14 has no 0xf0 bits.
  - Key Line has no such code, which fits its normal live view after the fast route.
- **Probe 46** (on p44, p45 not included): the three compares cmp 120 → cmp 127 (no such art id), bytes 0x437a4a, 0x43d0b1,
  0x43d1c8. Builder p46/build_p46.py. SHA ea835c6b….
- **Probe 46 RESULT [H]:** live view still slow; everything else normal. The scheduler specials are not the cause (kept harmless).
- Other art-id users checked and ruled out [V]: 0x4a6221 (table 0x5dfaac) = Olympus makernote ArtFilter / picture-mode values
  (Watercolor 33 / 34, Key Line 25 / 26, same numbering as exiftool); 0x4a60a1 (table 0x5df850) and 0x3bd3d2 (0x587cb0) classify
  Watercolor and Key Line the same; 0x46a5b8 maps fps 15-120 × 50/60 Hz (not art); 0x4cf0fd / 0x4d95a6 / 0x4dda91 compare movie
  frame rates 120 / 240; 0x12e5c7 (120/121/122/124/126) is not in the LV path.
- Status: no Watercolor-only rule left in imgpro or exposure that static tracing can see. Waiting for the user's observations
  (bright vs dim light, half-press, other modes) before the next probe.
- User observations [H]: ART12 live view is slow in any light, also while half-pressing and in focus magnification; looks like half
  the frame rate of the other modes; no other mode is affected.
- **New lead [V]:** the three detail / noise-parameter builders 0x46e860 (I) / 0x46e9da (II), 0x470ca6 / 0x470d94, 0x471030 /
  0x47111e take their Watercolor branch when the job type has **0xf00 == 0x100 (live view)** or stage 0x600, i.e. ART12 live view
  gets Watercolor-only ISO tables (0x5bc294 / 0x5bc2ac / 0x5bc2b8 / 0x5bbb80) even on the fast route. Key Line's branch in
  0x46e74e only applies to stage 0x503, which fits its normal live view.
- **Probe 47** (on p44): the six Watercolor key compares → unused key 0x01xx00ff (bytes 0x46e763, 0x46e76e, 0x470c92, 0x470c9a,
  0x47101c, 0x471024), so every job uses the default branch. Probe 31 did the same for Watercolor I stills without faults.
  Builder p47/build_p47.py. SHA 7025d75e….
- **Probe 47 RESULT [H]:** still slow. The detail builders are not the cause.
- **Likely explanation [V strings, I behaviour]:** the E-PL8 menu has **Art LV Mode** (string 59): help 739 "Continuous viewing of an
  Art Filter effect. Some filters show at a slower frame rate." (mode1) / 740 "The Art Filter effect is lightened on the LCD and the
  viewing frame rate is faster." (mode2); also "Frame Rate" (1499 / 1897 "Select frame rate of Live View") and "Live View Boost"
  (184). OM System documents the same Art LV Mode (mode2 favours display rate). So the half rate is Olympus's documented mode1 rule
  for heavy filters, applied to the Watercolor slot by art id outside the image pipeline. Next: user tests mode2 / frame-rate setting;
  then find the mode1 per-filter list (property behind string 59).
- User [H]: with Art LV Mode = mode2 ART12 is still slow, but **fast while the shutter is half-pressed** (mode2 hides the filter
  effect then). The E-PL8 manual (p. 90, Custom Menu D Disp/PC) lists Art LV Mode (mode2: "Filter effects are not visible in the
  monitor while the shutter button is pressed halfway"), Live View Boost and Frame Rate (Normal / High); the user's menu shows no
  Frame Rate item.
- Reading [I]: the slow rate follows "Watercolor effect shown in live view", so live-view frames probably still go through
  Watercolor's main work list (0x451aa6: 4 passes 0x45396a / 0x453a7a / 0x453b81 / 0x453cdc unless job+16 has 0x100 or 0x40, which
  is likely the mode2 half-press "effect off" type). The step builder 0x45138f only uses the fast path when the predicate is true
  **and** 0x450bf3 ("simple") is true; otherwise it falls through to the work list.
- **Probe 48** (diagnostic, on p44): Watercolor stage-0x0600 combiner tables 0x5cd010 / 0x5cd01a → 0,0,0,255,0 (probe 24 values,
  known safe: dark red image). If ART12 live view turns dark red, live view runs Watercolor's passes. Builder p48/build_p48.py.
  SHA 29998d21….
- **Probe 48 RESULT [H]:** ART12 live view normal colour (and still slow), photo normal → live view does **not** run Watercolor's
  own passes any more (on v20 probe 24 had turned live view dark red). ART12 live-view processing is the plain path; the half
  rate is decided outside the image pipeline (or by something keyed on the art id, not the passes).
- Per-art Art Effect settings [V]: 0x3bdedb (hash 0x587fb0 on the art id at shot struct +0x470b) reads each filter's own Art Effect
  setting (props 0x44c1 / 0x44d1, Watercolor index 11 / Key Line 10) and turns value 1..9 into one of 9 effect flags (switch
  0x587f8c). An Art Effect left on for ART12 (e.g. soft focus / pin-hole / starlight) would slow its live view — to be checked on
  the camera.
- Remaining idea if not: give the ART12 slot a different art id (e.g. hidden id 110, present in every art-id switch) via the menu
  value lists (prop 111 / 505 / 506), so no Watercolor-specific rule can apply. Large change; needs UI checks.

## 2026-11-27
- User [H]: ART12 Art Effect was **Off** (still slow). With Art Effect **Soft Focus** ART12 turns red / inverted ("infra-red"),
  live view slow; **Pin Hole** slow; **White Edge** or **Frame** → live view at **normal speed**.
- Reading [V]: in the step builder's live-view fast path (0x4513f1..0x451423), when job+0x2ebc is set (size classes from table
  0x5cc11c, written at 0x44e356) and 0x450c1e reports "no effect flag at all", job+0x2ebd = 1, which makes 0x450d40 skip the
  0x302 resize step. White Edge (0x2000) / Frame (0x8000) flags keep 0x2ebd = 0 (cheap overlays, so fast). Soft Focus (0x80) makes
  the job "not simple" → main work list → Watercolor's own passes still run (with our ART12 tables → red / inverted look): separate bug.
- **Probe 49** (on p44): 0x450c68 `mov 1,d0` → `mov 0,d0` (byte 0x450c69), so 0x450c1e always reports "effects present" and no live
  view takes the 0x2ebd shortcut (all modes behave as with White Edge / Frame). Callers 0x451411 (fast path) and 0x4515ea (second
  key list). Builder p49/build_p49.py. SHA 28e5463b….
- **Probe 49 RESULT [H]:** ART12 live view still slow; Soft Focus effect on ART12 now in colour but walls / objects reddish
  (p49 also changes the Soft Focus path through 0x4515ea); other modes and P normal. Pin Hole is normal on other modes, slow only on
  ART12. Dropped (back to p44).
- Art-effect flag map [V]: shot struct +0x49bf any effect, +0x49c0 Soft Focus (job flag 0x80), +0x49c1 Pin Hole (0x400), +0x49c2
  Frame (0x8000), +0x49c3 White Edge (0x2000), +0x49c4..0x49c8 others; filled from props 0x6201 / 0x61c1 / 0x61d1 / 0x61e1 /
  0x6a01 / 0x6b11 (0x21a98c) or the per-filter Art Effect value (0x3bdedb, switch 0x587f8c), copied into the imgpro request at
  0x49e821 and 0x4ad0ae.
- Status: ART12 is slow with Effect Off / Soft Focus / Pin Hole and fast only with White Edge or Frame; no code found that combines
  the Watercolor key with those two flags (direct compares searched). Parked. Next diagnostic if resumed: remap art id 120 → 119
  inside imgpro only (key build at 0x44e2e6, needs a small code cave) to tell imgpro-side from camera-control-side.

## 2026-12-06 - reopened (user: "try again to figure out why the live view slow refresh is happening")
- In the current builds the slow slot is **PRO Neg. Hi** (Watercolor key, ART12, art id 120). Earlier the user had accepted it (p87).
- **Post-step effect chooser 0x454a12 [V]:** returns ONE handler per job, first match wins: 0x400 Pin Hole (0x454520, stage 0x200)
  > 0x8000 Frame (0x454572, stage 0x300) > 0x2000 White Edge (0x4545f2, stage 0x500) > 0x10000 (0x45464a) > 0x20000 (0x454726)
  > 0x40000 (0x45481a) > 0x1800 (0x4548d6). 0x450ba9 counts these flags; 0x450bf3 "simple" = no 0x40 / 0x80 / 0x300 / 0x4000 and
  count <= 1; 0x450c1e = no effect flag at all.
- **Per-art flags at imgpro submit [V]:** 0x44e374 (key type byte 1 = art) clears 0x20000 / 0x40000, then hash 0x5cc09c (16 x 8 B,
  key - 0x01010064) adds flags per art key: 0x40000 (handler 0x44e436) for Pop Art II, Pale & Light II, Grainy I / II, Pin Hole II /
  III, Cross Process II, Key Line II, Watercolor II, Vintage I / II / III; Diorama I 0x100, Diorama II 0x200 (+ clears 0x80); key 0xd
  -> 0x80. Watercolor I (0x01010078) has no entry. Then for job types (type & 0xf0) == 0x40 or (type & 0xf00) == 0x100 it clears
  0x40, 0x80, 0x300, 0x4000, 0x40000, and for 0x40 also 0x400, 0x1800, 0x2000, 0x8000, 0x20000.
- Art-effect bytes in the shot struct (+0x49bf..+0x49c9) are read only by setters, the makernote writer (0x4a663d: codes 0x8040 Soft,
  0x8020 Pin Hole, 0x8030 Frame, 0x8050 White Edge, 0x8010 Star), the Art BKT list builder (0x21bd86) and the request builders
  (live view 0x49e821: bytes -> flags 0x80, 0x400, 0x8000, 0x2000, 0x40, 0x300, 0x1800; 0x470c / 0x470d -> 0x80000). No reader
  treats Frame / White Edge differently from Pin Hole outside imgpro.
- Open question: why Frame / White Edge (stages 0x300 / 0x500) make ART12 live view fast while Off and Pin Hole (stage 0x200) do not.
  Asked the user (no flash needed, p93): on PRO Neg Hi, which effects give a fast live view (Off, Soft Focus, Pin Hole, Polaroid,
  Light Leak, Star Light, Quartz Date, Film Edge, Halation, Expired Film). If Quartz / Film (identity 0x100 / 0x200 in live view) or
  Polaroid are fast, a live-view-only invisible flag on ART12 jobs is a candidate fix.
- **User test [H, 2026-12-06 00:49, p93]:** PRO Neg Hi live view is slow only with **Off, Soft Focus, Pin Hole**; fast with Polaroid,
  Light Leak, Star Light, Quartz Date, Film Edge, Halation, Expired Film. **ETERNA BLEACH I / II (Key Line key 0x77)**: Soft Focus
  slow and the picture very dark, Pin Hole slow (Off not reported slow).
- Reading [V code, I]: Halation's live-view job has **no effect flag after RT** (REC code 0x20 -> RT_L clears 0x800), exactly like Off,
  yet it is fast. So the imgpro job flags at the step builder do not decide the rate; what differs is the effect state before RT:
  the picture-info effect bytes (+0x49bf any, +0x49c8 Shade T&B) and the request flag 0x800 at submit 0x44e1c3. The settings
  0x44d1 / 0x44c1 / 0x6201.. are read only by the two fills (0x21a98c, 0x3bdbf7 / ART path 0x3bde52 in "play_exif_set_exif_default_raw"
  0x3bd97b, called from 0x3bcf88 <- 0x3bcd51 / 0x3c5b92 / 0x3c62b2) and our EFF [V: getter-call scan of all of main].
- **p94 probe (2026-12-06) - SHA 8919b2c5f3d7cc8bc7799cd495fca5ad810c670f399f67434269152e575bccec**, /path/to/workspace/epl8_SD_p94.zip, builder
  p94/build_p94.py (= p93 builder on frame20/). **PXF** (c7; patch 0x3be050 `exthu d0; cmp 1,d0; blt 0x3be0a6` -> `jmp PXF`, in the
  ART-path fill after the effect value is read): effect 0 / 1 / 2 on art id 0x77 or 0x78 also writes 1 to P+0x49c8 and P+0x49bf
  ((12,sp) / d2 of the fill's frame), then continues as stock. **PXQ** (first call in RT, frame 20): job flag 0x800 and EFF() <= 2 ->
  clear 0x800 (photo, live view and movie jobs; movie jobs never reach REC). So these two filters present the Halation effect state
  to the camera while the image stays Off / Soft Focus / Pin Hole. Emulator: t_pxf20 (66 cases: 6 art ids x effects 0-10, bytes as
  designed, stock bytes for 1-9), t_frame20 route2 53 cases (15 new), t_hal20, t_prow20 (190 rows). Main vs p93: c7 + 0x3be050 +
  relocated calls into c7 (0x434a04, 0x436907, 0xd20429, 0xd20443); COMMON / OSD identical.
  Side effects: maker note / playback info may list the Shade effect on those two filters with Off / Soft / Pin Hole.
  Reading the result: fast with Off -> the rate follows the effect state (keep, and look at Soft Focus / Pin Hole); still slow -> it
  depends on something else (next: the 36-byte art record 0x493660 and the live-view manager's request type (8,a3) of 0x49e768).
  **Result [H, 2026-12-06 01:30, test pictures 15 = PC060003-11]: no change** - PRO Neg Hi still slow with Off / Soft Focus / Pin Hole;
  ETERNA BLEACH fast with Off, **slow with Soft Focus, Pin Hole and Polaroid**. Cause of the null result [V]: the hooked fill 0x3bd97b
  is "play_exif_set_exif_default_raw" (playback / RAW-edit defaults), not the shooting path: the maker notes of PC060003 (E.BLEACH Off)
  and PC060008 (PRO Neg Hi Off) carry no Shade code (0x80a1), and PC060004 / 09 (Soft Focus) only 0x8040. **The probe never ran.**
  Shooting fill [V]: 0x21a992.. reads the effect PROPERTIES 0x6201 any, 0x61c1 soft, 0x61d1 pin, 0x61e1 frame, 0x6a01 white edge, 0x6b11
  star, 0xe891 / 0xe881 blur, 0xee41 / 0xee31 shade (index 0) into P+0x49bf..; no code writes these props by id (no setter calls found;
  derived by the property system). Module subscription table 0x5ec428 (69 x {u32 type << 16 | prop id, u32 state offset}, registered by
  0x4df898 / copied by 0x4df8c6 from 0x4cc3ed / 0x4cecbd) copies them into a module state: soft +0x19, frame +0x1a, blur L&R +0x1b,
  T&B +0x1c, shade L&R +0x1d, T&B +0x1e, star +0x20, pin +0x21, white edge +0x23; 0x4cf3b3.. compares old / new state (change detector).
- Photos [H, test pictures 15]: **Soft Focus on PRO Neg Hi and ETERNA BLEACH ruins the photo too** (PC060009 / PC060004: very dark,
  Key Line-like contrast on E.BLEACH): with 0x80 the job is "not simple" and the stock Watercolor / Key Line passes run with our tables.
  Pin Hole, Light Leak, Polaroid photos on both look normal.
- Reading [I]: E.BLEACH slows with any imgpro effect (Soft / Pin Hole / Frame) and PRO Neg Hi only without one of the overlay effects, so the
  rate depends on each stock filter's own processing, not on one camera-wide rule. p95 still contains PXF / PXQ (harmless, inactive in
  shooting); drop them in the next build.
- User [2026-12-06 01:36]: keep trying to make Soft Focus work on PRO Neg Hi / ETERNA BLEACH, and dig more into the slow live view.
- **p96 diagnostics build (2026-12-06) - SHA 39e736a005367f1e0bd9a3b237de84a46ee0b1b4f04acc0cdffcc706a2fcca4c**, /path/to/workspace/epl8_SD_p96.zip,
  builder p96/build_p96.py (= p95 builder on frame21/: p94 probe removed, Film Edge C1 kept). Temporary code (c7, 210 B left):
  - **DGR0** (first call in RT) for jobs whose request callback is LV_CB / LVW: live-view period EMA (1/8) from the us clock
    USEC = B+0x1d56 (0x3fffffff - (0x98900074), 30-bit), job count, job type (job +20 = request +16), flags before RT (job +16), key
    (job +0x2eb0). Buffer 256 B from malloc 0x20e7 (first live-view job), pointer in the unused word 2 of res0 RAM directory entry 60
    (dir+968; words 2 / 3 are 0 in every stored entry).
  - **RTW** (RT_GO -> RTW -> ROUTE): flags after RT and the step list ROUTE built (job +0x2d78, 12-B entries {fn, ..}, count job
    +0x2eb6; 0x45138f's fast path writes 3 steps 0x450e0f / 0x450d9f / 0x450e1d + the chooser's handler at entry 2 +4).
  - **LVW**: all 24 `mov 0x7de0ac2a,d0` (LV_CB = the live-view module's message handler 0x499c0a, d0 = event code 2 / 11 / 18 / 19 /
    12 / 31 ...) now load LVW: movm [other] (d0, d1, a0, a1, mdr, lir, lar), count per event code + latency EMA after the last
    live-view job (8 slots), movm back, jmp 0x499c0a.
  - **DBGH** (0x4c542a, was call 0x140759,[d2,d3],8 in the EXIF fill, d3 = picture info P): the original call, then the text, space
    padded + NUL: ImageDescription P+0x5a8 (32 B) "P<period us> J<jobs> t<type hex> f<flags in>><flags out>", Artist P+0x568 (64 B)
    "L<key> <steps>:<fn - B> ...", Copyright P+0x824 (64 B) up to 4 x "<code> <count> <latency us>"; then the window restarts. The
    camera's own Copyright setting must be off (0x4c6a71 copies props 0x5f01 / 0x5f11 over them when on).
  - Emulator: t_diag21 (40 live-view jobs at 33.3 / 16.7 ms -> period, step list, a photo job ignored; LVW leaves every register,
    mdr and the stack as on entry; DBGH text exact; nothing written outside the fields), t_frame21 (38 route2 cases), t_hal21,
    t_prow21 - also on the built p96 main. Main vs p95: c7, the 24 LV_CB sites, 0x4c542a, 0x3be050 back to stock, relocated calls.
  - Test asked: 5 s of live view then one photo, for PROVIA Off (reference), PRO Neg Hi Off / Soft / Pin / Polaroid / Halation,
    ETERNA BLEACH Off / Soft / Pin / Polaroid / Light Leak.
  - **Result [H, 2026-12-06 02:10]: the camera does not boot after flashing p96 - the power button LED blinks blue.** Recovery
    sent: battery out, p95 on the card, OK held at power-on. Likely cause [I]: LVW runs for every message of the live-view module,
    already during start-up, and DGE -> DGQ -> DIR60 reads the res0 RAM directory pointer (0xa0ab2a78)[bank] before it is set up
    (0 or garbage) -> it reads "dir+968" from a random address and, if non-zero, writes the event slots into random memory. The
    emulator test pre-set the directory, so it could not see this. Rule for any retry: nothing in a handler that runs from boot
    may depend on the frame code's RAM directory; keep diagnostics in RT / EXIF paths only, or guard with a magic-tagged buffer.
- User [02:13]: p95 reflashed, all good (recovery worked).
- **p97 diagnostics, safe version (2026-12-06) - SHA e440a6a603176c7bf1997b8aee29f9fb19984891ae28e6534275db99484454e6**,
  /path/to/workspace/epl8_SD_p97.zip, builder p97/build_p97.py (p95 builder on frame22/). No LVW and no LV_CB patches; code runs only in RT
  (art jobs, after live view started) and in the EXIF fill of a photo. Buffer pointer in word 0 of RAM directory entry 58 (dir+928,
  empty entry, nothing loads id 58) + magic "DIAG" at +252 checked on every use; a foreign value there = no diagnostics.
  Text: ImageDescription "P<period EMA> m<min> M<max> J<live-view jobs>" (us, window since the last photo); Artist (live view)
  "L<key> t<type> f<flags in>><flags out> <steps>:<fn - B> x5"; Copyright (last photo job) "F<key> <in>><out> <steps>:<fn - B> x6".
  Emulator: t_diag22 (foreign entry 58, 60 live-view jobs at 33.3 / 16.7 ms, photo job with 7 steps, window restart, nothing outside
  the fields), t_frame22 / t_hal22 / t_prow22 - also on the built p97 main. Main vs p95: c7, 0x4c542a, 0x3be050 back to stock,
  relocated calls; COMMON identical. Flash / test protocol: dial on P for flashing and the first start, then ART.
  **Result [H, 2026-12-06 02:32 / 02:42]: hangs at start-up exactly like p96, with the dial on P** (p96 had been started on ART);
  p95 reflashed, fine. In P no art job reaches RT, so the only new code that can run is DBGH: **the EXIF-string fill around 0x4c53xx
  (0x4c535c, called from 0x4c429c) also runs during start-up**, before the RAM directory exists (pointer set by the resource-loader
  init at 0x26d50c: buffer from 0x5e42d(0xa0b05070), stored at (0xa0ab2a3c) / +32 at (0xa0ab2a40)), so DGQ -> DIR60 read a bad
  address. Both hangs are explained by start-up-time code reading the frame code's RAM directory. **Never hook the EXIF fill.**
- **p98 diagnostics, start-up-safe (2026-12-06) - SHA ab94fa5809a9290c4176686ae05fe08d745ec880ae9eeb6323357a1655a01915**
  (zip 9d20ce0c...), /path/to/workspace/epl8_SD_p98.zip, builder p98/build_p98.py (p95 builder on frame23/). No EXIF hook, no live-view
  handler hook: the only new code runs in RT (art jobs; RT already calls DIR60 in REC on every art job in p95, so the directory is
  valid there even when the camera starts on ART) and in the Film Edge photo text (FE). Buffer 512 B from malloc 0x20e7 (pool
  allocator, 425 callers) on the first art live-view job, pointer in RAM directory entry 58 word 0, magic "DIAG" at +508.
  - DGR0 (RT, before the route): live-view jobs -> CUR record: period EMA 1/8 (gaps >= 1 s ignored), min, max, job count, request
    type (job +20), flags before RT, key, effect. On a change of key or effect CUR becomes PRV **only if CUR has >= 60 jobs**
    (DG_NMIN; the effects passed while scrolling a menu do not replace the mode really used), then CUR restarts.
  - RTW (after ROUTE): live view -> CUR flags after RT, step count, first 5 step fns; photo jobs whose effect is not Film Edge ->
    PH record (flags in / out, key, steps, first 6 fns).
  - FE_NH: a Film Edge **photo** (not live view) with the buffer present prints two rows instead of its normal text:
    top `<art id>.<variant>.<effect> <period>/<min>/<max> <jobs> m<type> f<flags in>/<out> s<steps>/<fn-B> x5` (PRV, us,
    decimal), bottom `<art id>.<variant> f<in>/<out> s<steps>/<fn-B> x6` (last non-Film-Edge photo). Portrait frames clip the end of
    the rows (GL skips pieces outside the buffer), so the test photos are taken in landscape.
  - Emulator: t_diag23 (80 PRO Neg Hi live-view jobs at 33.3 ms, Soft Focus photo with 7 steps, menu-scroll transients of 20 / 59
    jobs that must not replace PRV, Film Edge live view, then Film Edge photos st32 / st34 rendered with the rows), t_frame23
    (scenes identical to p95 apart from step counts; Film Edge photos after a live-view job print the rows), t_hal23 ALL OK,
    t_prow23 190 rows OK; t_diag23 also on the built p98 main. Main vs p95: c7, c3 (moved data), 0x3be050 back to stock, two
    relocated call bytes (0x434a04, 0x436907); COMMON identical.
  - Test protocol: first start with the dial on P; then ART. Per mode: take a normal photo, watch live view 10 s, change only the
    effect to Film Edge, take a landscape Film Edge photo. Modes: PROVIA Off (reference), PRO Neg Hi Off / Soft / Pin / Polaroid /
    Halation, ETERNA BLEACH Off / Soft / Pin / Polaroid / Light Leak. If it hangs when the dial goes to ART: battery out, dial P,
    reflash p95 (P never reaches RT).
  **Result [H, 2026-12-06 03:10, test pictures 17 = PC060001-21]: the camera works, but every Film Edge photo shows its normal
  text: no buffer existed, so nothing was measured.** Shots (maker note art 2 = PROVIA, 33 = PRO Neg Hi, 25 = ETERNA BLEACH; effect
  0x8081 Film Edge, 0x8040 Soft, 0x8020 Pin Hole, 0x8030 Polaroid, 0x80a1 Halation, 0x8050 Light Leak): 01 PROVIA Off; 02-11 PRO Neg Hi
  Off / Soft / Pin / Polaroid / Halation, each followed by a Film Edge shot; 12-21 ETERNA BLEACH Off / Soft / Pin / Polaroid / Light
  Leak, each + Film Edge. Possible causes [I]: art live-view jobs do not carry LV_CB at job +4 (p98 made the buffer only for LV_CB),
  malloc returned 0, entry 58 not empty on the camera, or p98 not running.
- **p99 diagnostics (2026-12-06) - SHA 5b41dde7345172fbc1b5866523e700e578c93ab1b4f3ab3992b7e972ad87729d** (zip f15a32df...),
  /path/to/workspace/epl8_SD_p99.zip, builder p99/build_p99.py (p95 builder on frame24/). Changes from p98:
  - Status words in RAM dir entry 58 words 2 / 3 (only while word 0 is 0 or our buffer): u16 non-photo type-0 art jobs, u8 photo
    jobs, u8 flags (1 malloc tried, 2 malloc gave 0, 4 buffer made), last non-photo callback.
  - Buffer made on any type-0 art job (photo or not). Non-photo callbacks go into a 3-slot table {cb, count}; live view = the
    callback of slot 0 (first non-photo art job); the LV record and RTW's live-view capture only use that callback.
  - Rows built by a small format interpreter FMT (format bytes: piece, space, end, or number {u32, u8, u16, u32 - B, step list}).
    Top band = PRV as in p98; bottom band = last photo + `>` + 3 x `<cb - B>/<count>`. Without a buffer a Film Edge photo prints
    the normal text plus, right of the model line, `><flags>.<non-photo jobs>.<photo jobs> <last cb - B> <entry 58 word 0>`
    (string in FGS's own stack frame: DC.str still holds FE's date values; the first try overwrote the date).
  - Lesson: `mov sp,dN` assembles to an AM33 extended opcode (f9 e8 0c) that the emulator faults on; use `mov sp,aN`. New code
    scanned: no f9 / fb / fd / fe opcodes outside data.
  - Emulator: t_diag24 (malloc 0 -> status words 3 / 3 / 1 / LV_CB, movie job not counted, Film Edge photo with the status line and
    the date intact; then buffer, 80 live-view jobs + 10 jobs of another callback (table 164 / 10, PRV N 80), Soft Focus photo,
    menu transients, Film Edge photos with both rows), t_frame24 (film scenes now print rows: the photo job makes the buffer; live
    view / movie differ only by the test's date digits), t_hal24 ALL OK, t_prow24 190 rows; t_diag24 also on the built p99 main.
    Main vs p95: c7, c3, 0x3be050 stock, 0x434a04 / 0x436907; COMMON identical.
  **Result [H, 2026-12-06 03:36, test pictures 18 = PC060001-22, PROVIA Off + Film Edge, then the 10 modes each + Film Edge]: every
  Film Edge photo shows the status line `>00.00000.000 7915232 1124389376`**: flags 0, no counts, entry 58 word 0 = 0x4304d200 =
  a stock picture. The stored res0 directory (COMMON 0x400 + 16 x id, 62 entries 0..61) has entry 58 = {0x4304d200, 0x1400}; the
  empty entries are **56, 60 and 61** only (p97's "entry 58 is empty" was wrong). So p98 / p99 found a foreign entry and stayed off
  (correctly: nothing was written; the CPU read of 0x4304d200 + 508 for the magic did not fault). p99 itself ran fine.
- **p100 (2026-12-06) - SHA 35b6ec4fea043e1e45deb7022a28f753014cb7c5b8ac608433c92f53a76b4028** (zip 66431329...),
  /path/to/workspace/epl8_SD_p100.zip, builder p100/build_p100.py (p95 builder on frame25/): p99 with the diagnostics in **entry 56**
  (dir+896: word 0 buffer, words 2 / 3 status); 16 bytes differ from p99 (the offsets). t_diag25 now pre-sets entry 58 to the
  stock picture and checks it is never touched; t_frame25 / t_hal25 / t_prow25 identical to p99's runs; t_diag25 on the built main.
  **Result [H, 2026-12-06 12:57, test pictures 19 = PC060001-22, same order as 18]: rows printed.** Readings (Film Edge photo ->
  last other photo; flags decimal; fn - B):
  | photo | mode | photo flags in / out | photo steps | live-view cb count |
  |---|---|---|---|---|
  | 02 | PROVIA Off (100.1) | 0 / 0 | 1: 0x450dad | 38 |
  | 04 | PRO Neg Hi Off (120.1) | 0 / 0 | 1: 0x450dad | 71 |
  | 06 | PNH Soft | 0x80 / 0x80 | 5: 0x45396a 0x453a7a 0x453b81 (Watercolor passes) 0x456006 0x4561ed (soft focus) | 85 |
  | 08 | PNH Pin Hole | 0x400 / 0x400 | 1: 0x450dad | 98 |
  | 10 | PNH Polaroid | 0x8000 / 0x8000 | 1 | 108 |
  | 12 | PNH Halation | 0x800 / 0x40 | 7: Watercolor passes + 0x456720 0x456868 0x456a8d .. (0x40 passes) | 116 |
  | 14 | E.BLEACH Off (119.1) | 0 / 0 | 1 | 135 |
  | 16 | EB Soft | 0x80 / 0x80 | 7: 0x452e0c 0x452e70 0x45308c 0x452f80 0x4531b6 (Key Line passes) 0x456006 .. | 149 |
  | 18 | EB Pin Hole | 0x400 / 0x400 | 1 | 163 |
  | 20 | EB Polaroid | 0x8000 / 0x8000 | 1 | 173 |
  | 22 | EB Light Leak | 0x2000 / 0x8000 | 1 | 185 |
  - The top row (PRV) stayed empty: **art live-view jobs are rare** - one callback only, **B+0x4d1d0d** (message handler of the
    live-view module 0x4c..0x4e; request built at 0x4e360d, flags from an effect bit word: bit0 0x40, 1 0x80, 2-3 0x300, 4 0x400,
    5-6 0x1800, 7 0x2000, 8 0x4000, 9 0x8000, 10 0x10000, 11 0x80000), 8-33 jobs per mode = live-view (re)starts, never 60, so
    CUR never became PRV. Live-view frames are not one job each: the rate is set by the live-view job's settings / the module.
  - Step builder 0x45138f [V]: predicate 0x450c6d + simple 0x450bf3 -> ONE step 0x450dad with the chooser's handler (photo and live
    view; the 3-step list is only for job +25 == 2); otherwise per-art lists by key (tables B+0x5cc3c4 / B+0x5cc344, keys 0x01010068
    .. 0x01020078) or the generic list 0x451b49 (base 0x450edd + one pass group per flag: 0x20000, 0x40000, 0x40, 0x80, 0x300,
    0x400, 0x1800, 0x2000, 0x4000, 0x8000, 0x10000 ...).
  - **Dark photos explained [H + V]: Soft Focus and Halation photos on PRO Neg Hi (06 mean 29, 12 mean 30 vs 105 for Off) and Soft
    Focus on E.BLEACH (16, mean 19) run the stock Watercolor / Key Line passes** because the job is not simple. Halation on PNH was
    dark too (not reported before).
  - fps field [V]: job +0x1574 u16 (usFpsImgpro) is filled by the live-view module (0x4e5df6 from its info +0x6c8, with +0x1558 ..
    +0x1573 nearby) and copied into the ISP parameters at 0x44f47c.
- **p101 (2026-12-06) - SHA 61a5352e122fccac518f809ac0ce4dc8d1224b2551302d40a753192cbce3bbcb** (zip 2b782ac7...),
  /path/to/workspace/epl8_SD_p101.zip, builder p101/build_p101.py (p95 builder on frame26/).
  - **Fix (keep): RTK** (c3, called instead of ROUTE): art id 0x77 / 0x78 (any variant) and job flags & 0x43c0 -> job key set to
    0x01010064 while ROUTE builds the list (-> generic list, no Watercolor / Key Line passes), then put back. Other arts and simple
    jobs untouched.
  - Diagnostics: each live-view job (slot-0 callback) overwrites CUR {count, type, flags in / out, key, effect, steps, step 0 fn /
    handler, 32 bytes job +0x1558 ..}; a normal (non-Film-Edge) photo copies CUR to PRV if live-view jobs came since the last photo.
    Film Edge photo: top `<art>.<var>.<eff> <jobs> m<type> f<in>/<out> s<n>/<fn0>.<h0> <+0x1574> <+0x1570> <+0x156c>`, bottom the 20
    bytes +0x1558 .. +0x156b in groups of 4.
  - Emulator: t_diag26 (status phase; mode A / B live view with distinct +0x1558 patterns; route keys: PNH Off 0x1010078, PNH Soft
    builder sees 0x1010064 and the key is back after, EB II Halation 0x1010064 / back, PROVIA Soft and EB Polaroid untouched; PRV =
    mode B, CUR = Film Edge), t_frame26 / t_hal26 ALL OK / t_prow26 190; on the built main too. Main vs p95: c7, c3, 0x3be050, the
    two relocated bytes; COMMON identical.
  **Result [H, 2026-12-06 13:24, test pictures 20 = PC060001-24]: Soft Focus and Halation photos on PRO Neg Hi / ETERNA BLEACH
  look good (means 92-96, like Off), soft glow normal in live view - RTK works.** Live-view job per mode (PRV): every mode type
  0x30, one step 0x450dad; flags in / out and handler: PROVIA / PNH / EB Off 0/0 none; Soft 0x80/0x80 with 2 steps (0x450edd generic
  base, RTK); Pin 0x400 handler 0x454520; Polaroid 0x8000 handler 0x454572; Halation 0x800/0 none; EB Light Leak 0x2000/0x8000
  0x454572. job +0x1558 .. +0x1577 all 0 (not the fps fields in art live-view jobs). **PNH Off (slow) and PNH Halation (fast) have
  identical live-view jobs** (also = EB Off, fast) -> the rate is chosen in the live-view module, not by the imgpro job.
  Live-view module state [V]: records of 636 B at 0xa0ac48c8 + index * 636, index (0xa0ac4878) (other index 0xa0ac4876); 0x4cec0d
  copies the 27 subscribed effect properties to record +328 .. (0x4cecbd), then 0x4cee66 / 0x4ceea4 / 0x4ced4c derive more fields.
- **p102 (2026-12-06) - SHA 34fd869bbf6d59ee1970f0b62b1ee861c6f02ea50c5e727408a0615fb301805f** (zip 8617c231...),
  /path/to/workspace/epl8_SD_p102.zip, builder p102/build_p102.py (p95 builder on frame27/; RTK kept). Diagnostics: buffer 2048 B; each art
  live-view job copies record (0xa0ac4878 < 8) to SNAP; the first normal photo makes SNAP the reference, each later normal photo
  stores up to 30 differing bytes {offset, now, ref} and the total. Film Edge photo: top `<art>.<var>.<eff> <total> <index>` + 9
  pairs `<offset>.<now>/<ref>`, bottom 11 more. FMT gained op 0x90 (pairs). t_diag27 (REF, 3 differences in record 1 only, 43
  differences -> 30 stored, index 9 ignored, Film Edge photo leaves the list), t_frame27 / t_hal27 ALL OK / t_prow27 190 (tests map
  0xa0ac0000); on the built main too.
  **Result [H, 2026-12-06 13:52, test pictures 21 = PC060001-26]:** user: slow = PRO Neg Hi Off / Soft / Pin; ETERNA BLEACH Soft /
  Pin / Polaroid / **Light Leak** (LL on EB is slow); fast = PROVIA, PNH Polaroid / Halation / Light Leak, EB Off / Halation. The
  record index changed between snapshots (1 REF, then 3 / 3 / 3 / 4 / 3 / 0 / 2 / 1 / 2 / 3 / 2 / 1): (0xa0ac4878) is a rolling
  slot, so REF and SNAP were often different records; 45-62 bytes differed, the visible ones (+48/49, +70..77, +128..161) are
  exposure / WB-like values that change with every shot - no slow / fast marker among the first 20. Dropped.
  Reading [I]: ETERNA BLEACH follows imgpro cost (Off / Halation = base step only: fast; any extra stage - Soft 0x450edd list, Pin
  0x454520, Frame 0x454572 for Polaroid / LL: slow). PRO Neg Hi is slow even with the base step only, but fast whenever the request
  arrives with an overlay bit (0x800 Halation, 0x2000 / 0x8000 LL / Polaroid), even though RT later turns 0x800 off - so a
  submit-time decision on the request flags (before RT) may set a cheaper path.
- **p103 experiment (2026-12-06) - SHA 74934eaa7da41b1854bccc2be0904e4421c8be6d45175fdb37623db71c237b89** (zip c46307ef...),
  /path/to/workspace/epl8_SD_p103.zip, builder p103/build_p103.py (p95 builder on frame28/). No diagnostics (Film Edge text as p95), RTK
  kept. **LVS** hooks the live-view module's art request submit 0x4e3772 (`call 0x44e1c3,[d2,d3,a2,a3],40`, request built by
  0x4e360d; flags at request +16): request +25 == 0 and EFF() <= 2 and art id 0x78 -> flags |= 0x800 (Shade, like Halation).
  **RT_0** (stock route branch of RT): live-view job (not PHOTO_CB, +25 == 0) with (flags & 0x1800) == 0x800, EFF() <= 2, art id
  0x78 -> 0x800 off before ROUTE (nothing drawn). Emulator t_frame28: LVS 8 cases (PNH 0 / 1 / 2 -> 0x800 added, PNH Polaroid /
  Halation, EB, movie request, PROVIA untouched; a0 / d0 / a1 / d2 / d3 / a2 / a3 / sp kept), RT_0 6 cases (live view cleared,
  photo / EB / 0x1800 untouched); scenes identical to p95; t_hal28 ALL OK, t_prow28 190; t_frame28 also on the built main.
  Main vs p95: c7 / c3, 0x4e3772 (LVS), 0x3be050 stock, relocated bytes 0x434a04, 0x436907/8, 0x450528; COMMON identical.
  Reading the result: PNH Off fast -> the submit-time flag decides (extend to Soft / Pin / EB); still slow -> the module decides
  before the request (next: fake the effect state the module subscribes to).
  **Result [H, 2026-12-06 14:09]: live view still slow on PRO Neg Hi Off / Soft / Pin Hole; photos fine, no dark edges or
  stripes (RT_0 works).** So the request flag at submit is not what sets the rate: the module decides before it builds the
  request (sensor / live-view drive, or a per-filter / per-effect table). Next if resumed: give the module's effect state (record
  +328 .., subscriptions 0x5ec428 copied by 0x4cecbd) a Shade value for PNH Off / Soft / Pin while keeping the request and photo
  flags as they are; or look for the module's per-art drive choice near 0x4d77e2 (globals 0xa0ac66fc .. 0xa0ac67a8, art byte
  0xa0ac6790, ETERNA / Key Line specials 0x4d77e7 / 0x4ece02). LVS / RT_0 to be removed in the next build.
- p104 (2026-12-06): LVS / RT_0 removed again (frame29 = frame28 without them); RTK kept. Live-view rate parked.
- **2026-12-06 15:40 (user chose "slow live view fix" for p107)** - static lead [V objdump, lv107/lvmod.dis]: the module's subscribed
  state (table 0x5ec428, copied by 0x4cecbd into the record) holds the art filter 0x9481 at +0x58, 0x9d11 at +0x73, version 0x44c1 at
  +0x22, effect props soft +0x19, frame +0x1a, blur +0x1b / +0x1c, shade +0x1d / +0x1e, star +0x20, pin +0x21, white edge +0x23. The
  record's **+206 (u16) is a frame rate** (compared with 120 / 240 at 0x4cb73e, 0x4cf0fd, 0x4cfdaf, 0x4d187b), written at 0x4cf4a4 from the
  module's start message +20 (0x4cf426, called from 0x4cca62 / 0x4ccb1f; +204 <- msg +16, +296 <- +123, +297 <- +121, +305 <- +55,
  +180 / +184 <- +0 / +4). p102's record diff only showed the first 20 of 45-62 differing bytes (offsets < 162), so this region was
  never compared. 0x4d77e2 tests the art bytes 0xa0ac6790 / 0xa0ac67a8 for 109 (Dramatic = ETERNA) and 119 (Key Line = ETERNA BLEACH).
- **p107 diagnostics (with the live-view names, SHA bc1f66fe...):** DGL (first call in RT): art live-view job (request +0 = LVA_CB
  0x7de42d2d) -> RAM dir entry 56 words 0 / 1 = record (0xa0ac4878 < 5) {u16 +206, u16 +204, u8 +296, +297, +305, 0x5a}; a photo job
  whose effect is not Film Edge copies it to words 2 / 3 (DGP, c4). FMD2: a Film Edge photo with a valid copy prints
  "+206/+204/+296/+297/+305" in place of "OLYMPUS  E-PL8" (top row centre). Protocol per mode: select the mode, take a normal photo,
  switch the effect to Film Edge, take a Film Edge photo. Modes: PROVIA Off (fast), PRO Neg Hi Off / Pin Hole (slow), PRO Neg Hi
  Polaroid (fast), ETERNA BLEACH Off (fast), ETERNA BLEACH Polaroid (slow). Reading: a +206 that differs between slow and fast = the
  rate is chosen by the module's caller (find who fills the start message +20); same numbers = look elsewhere (+0x58.. state rules).
- **p107 result [H, 2026-12-06 16:02, test pictures 22 = PC060001-12]:** names work; the diagnostics (Film Edge photo, previous mode's
  live-view record) read **+206 = 60 for PROVIA Off, 30 for PRO Neg Hi Off / Pin Hole / Polaroid and ETERNA BLEACH Off / Polaroid**;
  +204 / +296 / +297 / +305 = 0 everywhere. So the camera asks the live-view module for 30 fps on both slots (stock Watercolor /
  Key Line = Art LV Mode 1 "slower frame rate" filters) whatever the effect; the "fast" cases at 30 are just cheaper per frame.
- **p108 probe (SHA 8bfce21718a47870b66e79cfed4d03e2e0c993942129c9d80561f234350dfeb2, /path/to/workspace/epl8_SD_p108.zip, builder
  p108/build_p108.py on frame32):** .p_fps 0x4cf49f (9 B: movhu (20,a0),d0 ; mov (4,sp),a0 ; movhu d0,(206,a0)) -> call FPSX (c3):
  start message +20 == 30 and EFF's art id 0x77 / 0x78 -> 60, written to record +206 and back to message +20; any other rate or filter
  unchanged; a1 kept. No RAM-directory use, safe at start-up. The p107 diagnostics stay (Film Edge photo shows +206 of the previous
  mode: 60 = the probe ran). Emulator t_fps32: 15 cases (30 -> 60 on 0x77 / 0x78 incl. via picture mode and with effects; PROVIA,
  ETERNA, KODAK GOLD, non-art 30 kept; 60 / 120 / 240 / 24 / 0 kept; registers, stack and the rest of the message untouched).
  Unknown [?]: whether the module drives the sensor from this value (if the camera control set the sensor to 30 itself, live view may
  stutter or freeze on those two filters); movie recording on them not covered. Recovery: battery out, dial P, reflash p107.
- **p108 result [H, 2026-12-06 18:11, test pictures 23]:** first download arrived damaged (camera: "card error"); a copy written straight to
  the user's Downloads flashed. FPSX ran (Film Edge photo: 60/0/0/0/0 after PRO Neg Hi Off) but **PRO Neg Hi and ETERNA BLEACH became slow
  with every effect** (before: some effects fast). Reading [I]: the camera control sets the sensor / live-view drive for 30 itself; the
  module told 60 runs out of step with it. The rate has to be changed where the start message is filled (its +20), not in the module.
- **p109 (SHA 33bc6f85fc58aa25ad707d771725d7b25861747cd555db5e9cd4d3194031fd0e, builder p109/build_p109.py on frame33):** p108 minus FPSX
  (0x4cf49f stock) and minus the p107 diagnostics ("OLYMPUS  E-PL8" back on Film Edge photos); names, SEPIA 200 etc. kept. Live-view
  rate parked again; next lead: find the producer of the start message (+20 = 30 for art ids 119 / 120).
- **Research 2026-12-06 18:20 [V objdump, lv107/big.dis = main 0x100000-0x700000]:**
  - 0x13e064 (sensor / timing driver 0x13a000..0x13e100) maps a frame period in us to an fps class: < 6000 -> 240, < 12000 -> 120,
    < 25000 -> 60, else 30; ~19 callers in that driver, which take the period from their request (+4).
  - **Imager drive-mode table** at 0x2e58f8: 9 records x 84 B, looked up by id with 0x250700 (17 callers, 0x221xxx-0x24fxxx = the
    imager control). Ids / names (strings at 0x2e5790: STILL, STILL_HS, MOVIE_HS, MOVIE_HSSC, MOVIE_MSSC, MOVIE_LSSC, MOVIE_HSHR,
    MOVIE_HSMR, MOVIE_CLIP, ...) and periods: **0 STILL 33366 us (29.97 fps), 1 STILL_HS 16683 us (59.94 fps)**, 2 8341 (120), 3 4173
    (240), 4 / 5 33366, 6 16683, 7 8341, 8 16683. So PROVIA's live view runs the sensor in STILL_HS and PRO Neg Hi / ETERNA BLEACH in
    STILL - the choice is made in the imager / camera control, which also explains why p108 (module told 60) broke the timing.
  - Imager control state (0x6070a840): +168 request {+6 count, +7 rotating index, +8 flags, +12 ptr}; 0x239deb (sensor setup) takes
    mode 0 / 1 from flags bits 1 / 2 or the index; drive structs passed to 0x221531 / 0x221552 carry the mode id at +12 (types 513,
    524, 525 at +0: 0x20a0f1..). 0x210823: Key Line-only predicate (art id 119 -> request flag 0x2000 at 0x21072d, 0x60704140).
  - Not yet found: the code that writes STILL (0) instead of STILL_HS (1) for art ids 119 / 120. Next: writers of the drive struct
    +12 in the camera control (0x208xxx-0x21fxxx), and the readers of the Art LV Mode property (menu item 59, values 320 / 321).
- **Research 2026-12-06 19:00 [V objdump]: where the drive mode is chosen.** Imager configuration table 0x2d13fc: 18 x 48 B, keyed by u16
  type at +0 (looked up by 0x21e49e; masked & ~0x800), **u16 +24 = drive-mode id** for 0x250700. Types: 0x100 7, 0x1100 2, 0x2100 7,
  0x10e 7, 0x210e 7, **0x201 (513) 1**, 0x206 (518) 1, 0x1206 0, 0x204 / 0x205 3, **0x212 (530) 1**, **0x207 (519) 0**, 0x208 1, 0x20b 7,
  0x20c (524) 0, 0x20d (525) 1, **0x210 (528) 0, 0x211 (529) 0**. 513 / 518 / 530 share all values (60 fps group); 519 / 528 / 529 share
  all values (30 fps group; they differ from the 60 group at +6 / +10 / +14 / +22 = 0x11 / 0x38 / 6 / 346 vs 0x14 / 0x44 / 0x0a / 696).
  The live-view control's configuration handler 0x2093ce (handler slot 0 of the task table built at 0x208a54; message word 0 = index)
  maps the index with 0x21e22d (jump table 0x2d18a4): 0 513, 1 518, 2 519, 3 520, 4 517, 5 525 / 524 (flag from 0x221298), 7 529, 10 530,
  11 527, 12 528, else 512 + log. The sender of the index (the place that picks a 30 fps index for art ids 119 / 120) is not found yet.
  No stock code stores to the 0x7dxxxxxx image area (no absolute 32-bit stores found), so no RAM variables in the caves.
- **p110 probe 2 (SHA ac456796f2eb1dc966aa5728a4c51a3be0bee7a56e54dbdbd49f6edcf157d3c4, /path/to/workspace/epl8_SD_p110.zip, builder
  p110/build_p110.py on frame34):** .p_cfg 0x2093e0 (call 0x21e22d,[d2],16) -> CFGX (c3): stock type, then on art id 0x77 / 0x78 519 ->
  513, 528 -> 518, 529 -> 530 (d1 / d2 kept). So those filters run the sensor in STILL_HS like PROVIA, if they use one of those three
  types; any other type unchanged. t_cfg34: 196 cases (7 art settings x 14 indices x 2 flags, real 0x21e22d). Recovery: reflash p109.
- **p110 result [H, 2026-12-06 19:14]: live view still slow on PRO Neg Hi / ETERNA BLEACH, and taking a picture blocks the camera
  (switch to P -> it restarts).** Reading: the capture path of those two filters uses one of 519 / 528 / 529 (swapping it broke the
  capture), while their live view does not go through these three types - so the live-view rate is set elsewhere (another type, e.g.
  0x1206 = 4614 (drive 0, has the 0x1000 variant bit handled at 0x21e5c5), or a divisor: 0x221692 / 0x2216be divide by property 0xd4f4 /
  0xd504 (GETS; only readers found) and the drive record's +16 / +18 / +20). User told to reflash p109. CFGX dropped.
- Lessons: both module-level (p108) and configuration-level (p110) swaps without knowing the live-view path caused side effects. Next
  step must be a read-only diagnostic at RT (safe context, entry 56 as p107) that records camera-control state for slow vs fast modes
  (candidates: properties 0xd4f4 / 0xd504 via GETS, the live-view module record +204 / +206 / +294..+305 again, globals 0x60701d1e..d22,
  0x60701d40 / d42 / d70, 0x60701e60 / e64 / e6c) before any further change.
- **p111 read-only diagnostics (SHA 0eb90a25b470a95b92fd924e697b814020d5ee91d33d7c7a796d38606aa187d3, /path/to/workspace/epl8_SD_p111.zip,
  builder p111/build_p111.py on frame35 = p109 + DGL / DGP / FMD2):** art live-view job -> CUR (entry 56) = [GETS 0xd4f4, GETS 0xd504,
  record +206 low byte, (0x60701d22), (0x60701d40) low, (0x60701d42) low, (0x60701d70) low, 0x5a]; a normal photo copies to PRV; a Film
  Edge photo prints the 7 numbers top centre. Patches 0x2093e0 / 0x4cf49f stock. t_dg35 + the frame35 suites on the built main.
  Protocol as p107: PROVIA Off, PNH Off, PNH Polaroid, EB Off, EB Polaroid (normal photo, then Film Edge photo).
- **p111 result [H, 2026-12-06 19:30, test pictures 24 = PC060001-10: PROVIA Off, PNH Off, PNH Polaroid, EB Off, EB Polaroid, each +
  Film Edge]:** every Film Edge photo prints **204/204/30/0/2/4/0** - properties 0xd4f4 = 0xd504 = 204, record +206 = 30, 0x60701d22 = 0,
  d40 = 2, d42 = 4, d70 = 0 for all five modes, PROVIA included (p107 had read +206 = 60 for PROVIA Off; here the PROVIA value is 30
  too, so either PROVIA's live view ran at 30 in this session or the snapshot did not refresh between modes [?]). None of the read
  values separates slow from fast. Live-view rate parked; p109 remains the keeper.
- Option not tried: host the PRO Neg Hi / ETERNA BLEACH looks on art slots whose stock filter runs at 60 fps (the rate follows the
  slot / art id 119 / 120, Watercolor / Key Line), i.e. re-map looks to slots - large (calibration tables are per art id).
- **Second layer found [V objdump + emulator]: 0x4cfd77 (display rate for 0x4cef65 and the frame-interval sum at 0x4ceadd) = record +206,
  but /2 when record +184 == 12** (0x4cfd88: mov (184,a2),d1; cmp 12,d1); /2 at 120 fps with +295 == +297 == 1; /4 at 240. +184 = start
  message +4 (0x4cf47e), a live-view mode enum (other readers test 2 / 4 / 5; only 0x4cfd8c tests 12). Emulator on p109's main: +184 = 12
  with +206 = 30 gives 15. Reading [I]: mode 12 = Olympus's Art LV Mode 1 "slower frame rate" for heavy filters (camera control picks
  it per filter / effect), which would explain PRO Neg Hi Off / Soft / Pin (and ETERNA BLEACH with effects) looking half as fast as the
  30 fps "fast" cases. Other context: 0x4d01b8 picks the period 16683 (60 fps) or 8341 when record +628 == 8.
- **p112 (SHA 924bdf29e1eecb05a5fc3f555be81ff097bfe706a9eccf79d8001791459551f3, /path/to/workspace/epl8_SD_p112.zip, builder p112/build_p112.py on
  frame36):** p109 + 0x4cfd8d 0x0c -> 0xff (cmp -1: the mode-12 halving never applies, any filter) + readout (Film Edge photo top centre):
  record index / +184 / +206 / +628 / +295 / +297 / +303 of the previous mode's live-view record. t_dg36 (readout, helper: 12/30 -> 30,
  12/60 -> 60, 120 / 240 rules unchanged; p109 main gives 15 / 30), frame36 suites on the built main. No sensor or configuration change.
- **p112 result [H, 2026-12-06 19:54, test pictures 25: PROVIA Off, PNH Off, PNH Polaroid, each + Film Edge]:** readout 4/1/30/1/0/0/0,
  3/1/30/1/0/0/0, 2/1/30/1/0/0/0 = record index (0xa0ac4878) 4 -> 3 -> 2, +184 = 1, +206 = 30, +628 = 1 in all three modes (PROVIA
  too). Not mode 12, so the p112 patch had nothing to act on in these readings. The index steps down on every reading: (0xa0ac4878)
  is not the newest slot - 0x4cca00 writes each new start message to slot (0xa0ac4876) + 1 (wraps after 4) and stores that index in
  0xa0ac4876 - so p107 / p111 / p112 read an older record (PROVIA's 60 in p107 was one such sample).
- **p113 (SHA f933b1007f47eae5a31f704d2855d522bba119d50546b98d96444cc7671ec007, /path/to/workspace/epl8_SD_p113.zip, frame37):** p112 + readout
  of both slots: newest (0xa0ac4876) index / +184 / +206 / +628, other (0xa0ac4878) index / +184 / +206.
- **p113 result [H, 2026-12-06 20:07, test pictures 26]:** live view still slow (also p112). Readout 4/1/60/1/4/1/60, 3/1/60/1/3/1/60,
  2/1/60/1/2/1/60 for PROVIA Off / PNH Off / PNH Polaroid: both slot indices equal (and step down 4 -> 3 -> 2), mode +184 = 1, +206 = 60,
  +628 = 1 in all three - now 60 where p111 / p112 read 30 from the same field (the record is rewritten between starts; the RT-time
  sample is not a stable measure). Either way the live-view module shows no difference between slow PNH Off and fast PROVIA / PNH
  Polaroid: mode 12 (halving) does not occur. **The slowness is per-frame processing**, which also fits "fast with an overlay handler".
- Live-view job = one step 0x450dad -> 0x450786 (develop, d0 = 1; key-dependent parameters at run time), then the chooser's handler.
- **p114 diagnostic (SHA f597593f6e9293478cbee778a2fe9c875fc43d5b156c2821dc6cc2f82cba1c6e, /path/to/workspace/epl8_SD_p114.zip, frame38 = p109 +):**
  RTK: an art live-view job (request +0 = LVA_CB) with art id 0x77 / 0x78 gets key 0x01010064 (PROVIA I) for the whole job (not
  restored), any effect; photos unchanged. Live view of those two filters then shows PROVIA colours (and the PROVIA name in live-view
  Film Edge / Polaroid). Fast -> the cost is in those keys' develop parameters (bisect the per-key tables next); still slow -> not
  key-dependent develop. t_rk38 11 cases; frame38 suites on the built main.
- **p114 result [H, 2026-12-06 20:17]: still slow** (PROVIA key on the art live-view jobs) -> not the key-dependent develop of that job.
- **p115 probe (SHA 96287722774e1ffe3d5b9423a26951b8d9da76053c5bff3057de54a2c375507d, /path/to/workspace/epl8_SD_p115.zip, = p109 + 4 bytes):**
  exposure-program id switch 0x5455fa: Key Line (ETERNA BLEACH) 164 / 163 and Watercolor (PRO Neg Hi) 183 / 181 -> Pop Art's 79 / 70
  (0x54564b, 0x545650, 0x54569a, 0x54569f). Probe 45 had only moved Watercolor to Key Line's ids (both slow -> no information).
  Possible side effect: those two filters expose with Pop Art's program (should be normal).

- **p115 result [H, 2026-12-06 21:29, test pictures 27 = PC060001-06]: still slow.** Exposures normal (1/10-1/20 s, f/3.5, ISO 200,
  program 5), so the Pop Art exposure ids are harmless but not the cause.
- **FOUND [V objdump + emulator, 2026-12-06 evening]: the live-view module's art x effect frame-rate table.** The module's start-request
  builder (0x4cae5b ..) copies the effect state (block = record +328, subscriptions 0x5ec608 copied by 0x4cef4b: soft 0x19, frame 0x1a,
  blur 0x1b / 0x1c, shade 0x1d / 0x1e, any 0x1f, star 0x20, pin 0x21, white edge 0x23) into a descriptor at record +532 (+540 art,
  +552..561 effects, filled at 0x4cce0b), then for art ids >= 100 calls 0x4cb685 (art id -> row: 100..109 -> 0..9, 111 10, 115 11,
  117 12, 118 13, **119 14, 120 15**, 121 16, 122 17; jump table 0x5eb74c) and 0x4cb78c / 0x4cb7db: effect = the single flag set
  (1 soft, 2 pin, 3 frame, 4 white edge, 5 star, 6 / 7 blur, 8 / 9 shade; two flags -> error), **rate = table B+0x5eb7a8
  [row x 170 + effect x 17]**: byte 0 = still live view, byte 1 when record +301 bit 3 (probably Art LV mode2 half-press), bytes 2..13
  movie 60 / 50 / 30 / 25 / 24 (0x4cb9c5 / 0x4cba17, +606 = 6 / 3), 14..16 mode 4. The result goes to 0x4d839c / 0x4d826f (request to
  the camera control, which then picks STILL 30 or STILL_HS 60 - the drive-mode finding above). Byte 0 per effect (none soft pin frame
  white-edge star):
  - Pop Art 0x64 (PROVIA): 60 30 60 60 60 60; 0x6d (ETERNA): 60 - 60 60 60 60.
  - **Watercolor 0x78 (PRO Neg Hi): 15 15 15 30 30 -** = user's "slow Off / Soft / Pin, fast Polaroid / LL".
  - **Key Line 0x77 (ETERNA BLEACH): 30 15 15 15 15 30 (byte 1 = 30)** = "fast Off / Halation, slow Soft / Pin / Polaroid / LL".
  - Zero entries (e.g. Watercolor star / blur / shade) -> error path, rate left as before (user: fast).
  This explains every earlier result: p108 told the module 60 after the request (out of step with the camera), p110 swapped capture
  types, p114 / p115 changed processing / exposure, none touched this request. PNH Off live view is the single plain step (p100), same
  as PROVIA, so 60 fps is within the pipeline's reach.
- **p116 (SHA be1bd598696f29a8a6ff33f1831319ff3b4ffacc11d05486e5ece3f11f62fec7, zip aee25193..., /path/to/workspace/epl8_SD_p116.zip,
  builder p116/build_p116.py) = p109 + 17 data bytes:** rows 0x78 (effects 0-4) and 0x77 (effects 0-5), bytes 0 / 1 <- Pop Art's
  (byte 0: 60 / 30 soft / 60 ...; byte 1: 60). Movie bytes and zero entries unchanged; COMMON / OSD identical to p109; main differs from
  p109 only at 0x5ec0f4..0x5ec1e2. Emulator t_rate116 (real 0x4cb685 + 0x4cb78c): p109 reproduces the stock rows (78: 15 15 15 30 30),
  p116 gives 77: 60 30 60 60 60 60, 78: 60 30 60 60 60. Risk [?]: if the camera control also limits these art ids on its own, the result
  could look like p108 (all slow) - recovery: reflash p109.
- **p116 RESULT [H, 2026-12-06 20:48, test pictures 28 = PC060001-20]: "pro neg hi and eterna bleach now work at full framerate". SOLVED.**
  The 20 photos (ETERNA BLEACH then PRO Neg. Hi, each with Off / Soft / Pin / Light Leak / Polaroid / Star / Quartz / Film Edge /
  Expired / Halation) all captured normally (1/3-1/4 s, ISO 200, frames and names drawn). **p116 is the new keeper** (recovery from
  now on: reflash p116). Future builds start from the p116 builder (p109 builder + the 17-byte rate-table patch).
  Note for later slot work: any look moved to another art slot inherits that slot's row of table B+0x5eb7a8 (e.g. Diorama 0x69 = 30,
  Pin Hole 0x6a frame = 15, Grainy 0x6b / Cross 0x6c = 30, rows 0x6f / 0x73 / 0x75 / 0x76 = 30); patch the row the same way.
- **p117 (SHA 7eb7cf69bfc31b59846fb03a7a2f5d4ad4722522368fda5a180984033b50dec1, zip 5cb9c02d..., /path/to/workspace/epl8_SD_p117.zip, builder
  p117/build_p117.py) = p116 + one rate rule for all 14 films** (198 table bytes, rows 0x64-0x6d, 0x77-0x7a): byte 0 = 60 for every effect,
  Soft Focus 30, CLASSIC CHROME blur (Quartz / Film Edge, Diorama passes kept) 30; byte 1 = 60 everywhere. Before, Soft Focus had no entry on
  VELVIA / REALA / ACROS / PRO Neg. Std / CLASSIC CHROME / CLASSIC Neg. / ETERNA (zero entry -> 0x4cae44 returns an error and the outputs
  0x60a3b294 / 0x60a3b296 keep the PREVIOUS mode's rate), VELVIA / PRO Neg. Std / CLASSIC CHROME / CLASSIC Neg. / SEPIA ran Off at 30, and
  Quartz / Film / Halation / Expired were 30 or inherited. Emulator t_rate117 (all 14 rows x 10 effects, both bytes; byte 1 is used when
  record +301 & 3).
  **Result [H, 2026-12-06 21:08]: "All working as it should". p117 is the new keeper** (recovery: reflash p117).
- **To-do (user 21:08): try Soft Focus at 60 fps too** (byte 0 of effect 1 in the 14 rows; the soft passes run in live view - check for
  stutter / dropped frames).
