# E-PL8 calibration (item 3): recipe sheets rounds 1-5 (2026-11-30), Fuji-LUT targets round 6 → p70 (2026-12-01)

Tags: [V] verified on the file / by measurement, [I] inference, [H] user's camera.

## Input
- Round 1: 28 test shots PB300001..28 (user's test pictures), same scene (park from a balcony), all **1/100 s f/16 ISO 200, EV 0, AWB**, taken within 4 min in menu order ART1 I .. ART14 III [V EXIF]. Frames are aligned within a few px (tripod/rail).
- Targets = the user's sheets `Olympus_E-PL8_Fujifilm_Film_Recipes.pdf` / `..._Fujifilm_and_Kodak_Recipes.pdf` (Downloads): each film look = an Olympus Picture Mode + C/S/Sh + gradation + WB shift (PROVIA Natural 0/0; Velvia Vivid C+1 S+2 Daylight A+1; ASTIA Portrait C-1 S+1 B+1; REALA ACE Natural Grad Auto (contrast locked at 0; sheet 2: "Tone Curve Highlights -1 for C-1"); PRO Neg Hi Natural Low Key C+1 S-1 A+1; PRO Neg Std Portrait S-1; CLASSIC CHROME Muted C-2 S-2 A+2; CLASSIC Neg Natural C+2 S-1 A+3 G-2; ETERNA Muted Auto S-1 A+1 M+1; ETERNA BLEACH Muted Low Key C+2 S-2(-3); ACROS Monotone C+2 Sh+2 Grad Normal; SEPIA Monotone sepia C0).
- User's idea (2026-11-30): **II variants = the ISO-400 version, III = the ISO-800 version** of the same look (like KODAK GOLD 200/400/MAX). ETERNA blk and PARTIAL COLOR keep their own meaning.

## Key findings [V]
- **The luminance LUT is the final tone stage**: JPEG luma = LUT(x)/1023·255 with x = the same pre-LUT value for modes with the same upstream (PRO Std I vs II predicted within 1-3 levels). So each mode's upstream can be measured as x_m = U_m(x_ref) and a new LUT = target ∘ U_m⁻¹ (scripts workspace cal/measure.py, upstream.py, design.py).
- **Stock LUTs were still in use** for PROVIA II (0x5b740e), ASTIA I/II (Pale&Light 0x5b620e / 0x5b720e, black lifted to 184 / 200 = the washed look), PRO Std II/III (0x5b760e), CLASSIC Neg II (0x5b8a0e), SEPIA (Gentle Sepia 0x5b700e, black crushed 0..32, white 854), ACROS (Grainy 0x5b920e / 0x5b940e, very steep). The luma selector 0x5d43ac (key − 0x01010063) gives each version its own handler; earlier notes that ART1 II / ART6 II share 0x5b600e were wrong.
- PROVIA II upstream is darker (x 68 → 41, 132 → 93, 196 → 172) although exposure is identical: Pop Art II processing [V measured, cause I]. Its chroma is also lower (round 2: 0.8 × PROVIA I with the same gain and lists).
- ASTIA I upstream = RGB-gamma row 2 (analytic U = row2(row0⁻¹) matches the measurement). REALA (Light Tone) upstream lifts highlights strongly (U 149 → 176, 227 → 244) - **but see round 3: it is a local (region-dependent) operator, and the round-2 measurement included +1/3 EV**.
- **Olympus Picture-Mode curves** (default path 0x477172): Vivid/Natural/Muted/Monotone set C-3 0x5b4a0e, C-2 0x5b4c0e, C-1 0x5b400e, C0 linear 0x5acc04 (0x5b3c0e with flag 0x4799dd = linear to 192, then a shoulder), C+1 0x5b3e0e, C+2 0x5b4e0e; Portrait / e-Portrait set C-2..C+2 = 0x5b500e / 0x5b520e / 0x5b540e / 0x5b560e / 0x5b580e (Portrait curves are strongly lifted: C-1 at input 32 = 186 vs Natural 128); i-Enhance 0x5b480e. Per-mode contrast base table 0x5ba414 (Muted −1).
- **Picture-Mode colour**: chroma gain ramp 0x5c1438.. (11 steps 141..422, index = base + saturation + 5; Vivid base +1 → 310 at S0, Natural / Muted / Portrait / Monotone 282, i-Enhance 338) and 6-sector sat / hue lists (order R Y G C B M): Vivid (key 1) 0x5c1200 [2,−12,4,0,8,−12] / [−2,2,4,1,−4,0]; Natural (2) 0x5c11d0 [−16,−16,−20,0,0,−20] / [−2,0,0,2,2,0]; Muted (3) 0x5c1230 [−38,−12,−36,0,4,−28] / [1,0,−3,9,10,10]; Portrait (4) 0x5c1260 [−2,−16,−20,5,0,−20] / [−3,0,2,0,2,0]. Art keys use the same machinery (gain hash 0x5d4088, list switch 0x5d3b08; cases are `mov imm32,a1; mov imm32,d0; jmp 0x475487`), CLASSIC Neg / SEPIA / ACROS keys are not in the list switch (default lists 0x5c11b8 Natural-like). Key numbering confirmed against fishcu PEN-F MODES.md.
- **But each art key has extra hidden colour processing** [V round 2]: with Picture-Mode gain + lists copied, the foliage chroma came out (vs P Natural) ASTIA ×0.55, PRO Std ×0.7, PRO Neg Hi ×1.6, ETERNA (Dramatic key) ×1.9, E.BLEACH (Key Line key) ×2.1, C.NEG ×1.4, C.CHROME sky ×0.45 (Diorama). So per-key gains / lists must be calibrated against a Picture-Mode reference shot, not copied.
- **WB tint picker 0x479c30** (only per-key WB knob found): multiplies the R / B WB gains (×/256) for Pale&Light I (0x5c0c2c, stock 200/278 = the cyan cast), 0x6e and Pale&Light II (0x5c0c34, 264/218 = the warm cast), Pin Hole I/II/III (0x5c0c30/38/3c). Compare immediates can be pointed at other keys.
- Effect-flag hash 0x5cc09c: 16 slots, all used; Grainy I/II carried the 0x80000 shading flag (ACROS vignette).
- **Code cave 2 (0x37ce8c..0x37cfd0) can hold extra handlers + data** (runtime 0x7dcedeac..; segment ends at 0x7dcee000): used in p59 for an own gain handler and an own colour-list case.
- The camera's black-and-white path (ACROS, ETERNA blk) renders this scene with brighter blue sky and darker orange foliage than a desaturated colour image (PARTIAL COLOR III) [V round 2]. Round 3 against a real P Monotone C+2 shot: foliage equal, sky only ~+4 L* brighter, so the recipe's Monotone uses nearly the same mix.

## Build p58 (on p57) - SHA 240adde60c1b3612d96d13771c833b5bf81dd972a1a7f58a81af8c59e248d20d
Builder p58/build_p58.py (+ cal/design.py, p58/frame.py, p58/stripcode58.py); 75 main edits logged in p58/p58_edits.json; main diff = only those [V].
- **Tone (luma LUTs)**: PROVIA I/II Natural C0 (linear; II with its darker upstream compensated); VELVIA Vivid C+1; ASTIA I/II Portrait C-1 (I compensated for row 2); PRO Std I and II/III Portrait C0; C.CHROME Muted C-2; C.NEG I/II Natural C+2 (compensated for their RGB rows, analytic); SEPIA Monotone C0; ACROS I/II Monotone C+2; PRO Neg Hi Natural C+1 + Low Key (output gamma 1.12). ETERNA, ETERNA blk, E.BLEACH, REALA, KODAK GOLD, PARTIAL COLOR unchanged.
- **Colour**: gains PROVIA I+II 264 (Natural 282 / Pop Art matrix E ×1.07), VELVIA 366 (Vivid S+2), ASTIA I+II 310 (Portrait S+1), C.CHROME 226 (Muted S-2), PRO Std I/II and PRO Neg Hi I/II 253 (S-1; handler 0x476259 re-pointed to ramp words 0x5c1448/4a), PRO Std III 226 (ISO-800 S-2), ETERNA 256 (≈ Muted S-1), REALA 281. Lists: PROVIA I/II, REALA, PRO Neg Hi = Natural; VELVIA = Vivid; ASTIA I/II, PRO Std = Portrait; C.CHROME + ETERNA (shared case) = Muted. C.NEG II colour table → default (like C.NEG I).
- **WB**: ASTIA I+II 252/260 (B+1; II re-branched to I's pair), ETERNA 264/256 (A+1 M+1, slot of 0x6e), C.CHROME I and II 264/248 (A+2, Pin Hole I/II slots), VELVIA 260/252 (A+1, Pin Hole III slot); Pin Hole keys fall through to no tint (= their 256/256). CLASSIC Neg RGB rows: cross-process offsets halved + R ×1.025, G ×0.99, B ×0.965 (A+3 G-2). PRO Neg Hi A+1 not done (no slot left).
- **ACROS**: Grainy I/II on the plain route (predicate 0x5cc2d4/0x5cc2dc → 0x450d12), fixed LUT handlers (0x47706a / 0x4770c2), grain flag 0x40000 instead of the 0x80000 vignette.
- **ISO variants**: grain (0x40000 → stage 0x0901) added to PROVIA II, ASTIA II, PRO Std II and III, C.NEG II, E.BLEACH II, PRO Neg Hi II (and ACROS I/II). C.CHROME II cannot get grain (its Diorama flags must stay). Grain strength is fixed in combiner 29 (one level for all), so II and III differ only in saturation (III S-2). Hidden key 0x73 (Star Light flag) dropped from the hash to make room.
- **Polaroid frame** and Polaroid icons: see E-PL8_frame_date_strip.md.

## p58 RESULTS [H, 2026-11-30]
- Polaroid frame with date / settings / model correct in 3:2, 1:1, 3:4, 16:9 and 4:3.
- **PROVIA vs the user's P-mode shot** (#6, presumably Natural) on the same 4:3 window: luma within 1-3 levels, chroma 7.7 vs 7.6 [V cal/ref58.py]. i-Enhance (#7) ~17 % more saturated.
- **Round 2** (test pictures 2, PB300008-35 = ART1 I .. ART14 III, 4:3, P/auto 1/320 f/7.1 ISO 200 except ART3 I/II, ART4, ART5 I/II at 1/250 = +1/3 EV: light change or the filters' own exposure bias, unknown) vs P Natural [V cal2/m2.py, stats2.json]: all modes work, no faults; **ACROS on the plain route works** (mono, fine grain 2.8, no vignette, I = II); grain on every II variant and PRO Std III (sky noise 2.8 vs 0.4); PROVIA II tone = PROVIA I; SEPIA shadows normal; tones follow the recipe curves (ASTIA soft / lifted, C.CHROME flat, C.NEG / PRO Neg Hi / E.BLEACH darker). Foliage chroma vs Natural 5.4: PROVIA I 4.9, II 3.9, VELVIA 7.8 (target ≈ 7.9), ASTIA 3.3 (target 6.5), REALA 5.3, PRO Std 3.7 (target 5.3), C.CHROME 4.6 (3.9), C.NEG 7.0-7.4 (4.9), ETERNA 8.2 (4.4), E.BLEACH 6.8 (≈ 3.2), PRO Neg Hi 7.9 (4.9). REALA sky L* 88.6 vs Natural 74.9 (Light Tone upstream). C.CHROME sky chroma 6.3 vs Natural 17.4. C.NEG sky hue 211-219 (teal) vs 253 - not changed by halving the row offsets, so it comes from somewhere else in the Cross Process key. (The round-2 P Natural reference was a separate shot, so the bright-object bins of the round-2 maps mix moving cars.)

## Build p59 (on p58) - SHA b78e1bf6070140eb8e944c417b6fda6d1ab8fc7eb852423678c66dd84542f183
Builder p59/build_p59.py, edits in p59/p59_edits.json (431 bytes of main; OSD and COMMON unchanged).
- Lists scaled (target / measured): PROVIA I ×1.10, PROVIA II ×1.38, ASTIA I ×1.34 / II ×1.32 with ASTIA gain 310 → 450, PRO Std I-III ×1.35, PRO Neg Hi ×0.62, E.BLEACH ×0.47 (−76..−81), C.CHROME ×0.84 with C ×1.35 and B ×1.6 for its sky.
- Cave 2: CLASSIC Neg I/II own gain handler at 0x37cea0 (words 0x37ced0 = 191, ×0.68); ETERNA own colour-list case at 0x37ceb4 (Muted lists ×0.54 at 0x37ced4, Muted hues at 0x37cee0), so ETERNA no longer shares C.CHROME's lists. Disassembly checked (jmp 0x4763b1 / 0x475487).
- REALA ACE LUT = Natural with the auto-gradation shoulder (0x5b3c0e) through its measured upstream, smoothed above input 200 (slopes ≤ 8 per step).

## Round 3 (p59 on the camera) [H, 2026-11-30 ~15:15]
- 6 shots (chat attachments, EXIF stripped, 4:3 2576×1932): ASTIA, REALA ACE, ACROS in **M 1/320** (art filters picked as Picture Mode in M), then P-mode references Natural, Monotone C+2, Vivid C+1 S+2. **The light changed during the series** (user: sun went into clouds and started to set): ASTIA (first) has sun on the ground, the rest are overcast; the P shots were re-metered, the M shots were not. So colour comparisons between frames are confounded; only tone shape and grain are usable [V cal3/m3.py, r3.json].
- ASTIA shot has grain (sky noise 1.4-3.0, same pattern as ACROS) → it was ASTIA II, as designed. Tone vs Natural = Portrait C-1 as designed (predicted Natural→ASTIA 29>43, 44>60, 67>84 vs measured 47, 60, 82). The lifted shadows are the Portrait curve itself. Chroma 2× Natural but shot in sun: not judgeable.
- **ACROS ≈ P Monotone C+2**: foliage percentiles equal (p50 11.3 vs 11.8 L*, p75 17.1 vs 17.1), mid tones within 2-4 levels, sky +4 L*, fine grain present. Accepted.
- **REALA ACE**: mids match Natural (60>60, 100>96), sky now only +2 L* (88.6 → 85.3 vs 83.2, the p59 shoulder worked), but the **deep shadows are crushed** (ground Natural 8/14/21 → REALA 3/6/13), the same as in round 2 with the stock LUT (7>1, 14>6, 21>16) despite +1/3 EV there → a property of the Light Tone key, not of the light. Upper mids 108-148 are 5-9 levels below Natural in round 3, which may be the round-2 +1/3 EV built into the p59 curve or the light change: left alone until the exposure-bias test.
- Light Tone's upstream is a local operator: the round-2 global mapping is non-monotonic in the mids (66>61, 90>73, 114>98, 138>144), so REALA can only be matched on average with a global LUT.
- VELVIA was not shot in round 3; round-2 VELVIA (7.8 vs target ≈ 7.9) stands.

## Build p60 (on p59) - SHA a76a83c11fe2d526caf4ec5f004b9023e900c1ab41f14a0fe1cfdf763846431d, NOT camera-tested
Builder p60/build_p60.py (+ cal3/reala_fix.py), edits p60/p60_edits.json; only 70 bytes of main changed (0x5b6410..0x5b649c), OSD and COMMON identical [V].
- REALA ACE LUT 0x5b640e entries 1..71: output-domain correction F(REALA → Natural) from the round-3 ground, blended into identity above output 50-70, slope capped at 9 per step (stock maximum is 9: 0x5b880e / PROVIA II), knee smoothed with a cubic Hermite to input 40. New values at 0, 8, 16 .. 72: 0, 60, 99, 127, 148, 172, 200, 225, 248, 279 (p59: 0, 33, 66, 98, 130, 163, 195, 226, 250, 279). Simulated on the round-3 frame: ground luma p2/p10/p25/p50 = 8.5/23.1/32.6/42.0 vs Natural 15.0/24.1/32.8/42.1 (p59 4.2/14.7/25.9/38.9).

## Round 4 (p60 on the camera, inferred) [H, 2026-11-30, test pictures 3]
- 7 frames PB300001-07, all **M 1/320 f/5.0 ISO 200, AWB, no WB shift**, 2 min in total; frames identified from the Olympus maker notes (CameraSettings 0x2020: 0x520 PictureMode, 0x521 sat, 0x523 contrast, 0x50f gradation, 0x529 ArtFilter, 0x52f ArtFilterEffect = the exact variant) [V cal4/mn.py]: 1 Portrait C-1 S+1, 2 **ASTIA II** (Pale&Light, effect 15 = II; grain 2.8), 3 Natural, 4 REALA (Light Tone), 5 Vivid C+1 **S0** (not S+2), 6 VELVIA (Soft Focus), 7 Natural again.
- Light drift between the two Natural frames (90 s): sky chroma ×1.07, ground ×0.88, neutral objects b* +1.1, and a band of distant mid tones (luma 60-125) changes by up to 12 levels → that band is ignored; error bar for pair ratios ≈ ±10 %.
- Method [V cal4/m4b.py]: chroma = |Cb + iCr| of the JPEG (the camera's gain acts there; Lab chroma is tone-dependent), median ratio test/reference per region (sky; ground restricted to luma 40-140 where tones agree) and per CbCr hue sector; recipe WB shifts simulated on the reference (sRGB-linear R/B gains: B+1 → sky ×1.10, ground ×0.91; A+1 → sky ×0.90, ground ×1.09; the in-camera tint effect on neutrals looks ~2× this model). A complex affine fit with a WB offset is ill-conditioned on this near-neutral scene (not used).
- **Tone**: ASTIA ground percentiles = Portrait C-1 (4.7/10.0/15.6/20.8/25.8 vs 4.9/10.1/15.6/20.8/26.0); VELVIA = Vivid C+1 (2.6/4.3/6.8/10.4/15.4 vs 2.5/4.3/6.8/10.7/15.6); REALA matches Natural from 13 to 108 (21>22, 28>30, 52>50, 84>84, 100>99; p59 gave 21>13), deepest black still lower (p2 0.8 vs 3.3 L*, slope cap), sky +1.4 L*. All accepted.
- **Colour**: ASTIA II vs Portrait C-1 S+1 + B+1: sky ×1.74, ground ×1.53 (R 1.51, Y 1.66) → the p59 boost (gain 310 → 450, lists ×1.34) overshot; the round-2 target for ASTIA (1.2 × Natural) was a guess. REALA vs Natural: ground ×1.42 (R 1.39, Y 1.48), sky ×0.78; the same direction in rounds 2 and 3 (sky 0.57 / 0.51 Lab) → the Light Tone key boosts warm and mutes blue; neutrals slightly warm too (objects b* +1.8 vs Natural, partly drift). VELVIA vs Vivid S0 + A+1: sky ×1.105, ground ×1.21 vs the S+2 step 366/310 = ×1.18 → within the error bar, unchanged. VELVIA's warm cast on clouds (Δb* +1.8) is as strong as ~A+2 in the sRGB model.

## Build p61 (on p60) - SHA ecdd0012fad5fb63d76708daaad63fcef3a7f135e90f663ed15faa6011fb03bb, NOT camera-tested
Builder p61/build_p61.py, edits p61/p61_edits.json; 12 bytes of main, OSD and COMMON identical [V].
- ASTIA I/II gain pair 0x5c1472: 450 → 292 (×0.65; stock 256, p58 310). Also read by the 0x504/0x505 sub-mode path at 0x4764cc (now closer to stock).
- ASTIA I sat 0x5c12d8 → [31, 4, 7, 25, 19, 7], ASTIA II 0x5c1350 → [29, 2, 6, 24, 17, 6] (Y ×0.92, C/B ×0.89).
- REALA sat 0x5c12f0 → [−40, −41, −20, 25, 25, −20] (R ×0.72, Y ×0.70, C/B ×1.25); REALA has its own list (single reference 0x475303), gain stays on the shared default word 0x5c146a.
- Expected (linear model, confirmed by the p58 → p59 sky change ×1.89 vs ×1.94 predicted): ASTIA sky 1.01, ground R 0.98 / Y 0.99 of target; REALA ground 1.00-1.04, sky 0.97 of Natural.

## Round 5 (p61 on the camera) [H, 2026-11-30, test pictures 4]
- 16 frames, all **M 1/320 f/5.0 ISO 200, AWB, no WB shift**, 17:09-17:15 camera time (dusk; the camera clock runs ~1 h ahead). Maker notes [V cal5/mn5.py]: 1 Natural → 2 PROVIA I; 3 Portrait **S+1** → 4 PRO Std **III**; 5 Muted C-2 **S0** → 6 C.CHROME **II**; 7 Natural C+2 S0 → 8 C.NEG **II**; 9 Muted → 10 ETERNA **blk** (Dramatic Tone II, mono); 11 Muted C+2 S0 → 12 E.BLEACH **II**; 13 Natural C+1 S0 (Normal gradation) → 14 PRO Neg Hi **II**; 15 ASTIA II, 16 REALA. The art menu remembers the last variant per filter (II/III from round 2). The Olympus ArtFilterEffect tag (0x52f, first value) names the exact variant.
- Conditions: the ground is almost black (median L* 3-9), the framing moved between groups (wrap-around alignment put ground rows into the sky - fixed by pairwise crop alignment), and the sunset clouds change between frames; at fixed exposure the light fell ~7 %/min on the ground. Usable: static ground tones, sky statistics per frame (blue-sky / warm-cloud pixels by CbCr hue, mean |CbCr|), static white objects for WB [V cal5/m5b.py]. Pair-to-pair sky-chroma noise ≈ ±15 %.
- Sky chroma also falls with higher contrast (Natural C0 / C+1 / C+2: 13.9 / 12.2 / 10.8, not monotone in time) → the tone stage does affect CbCr; compare modes only against references with the same contrast.
- No vignetting in any look (test/reference brightness ratio flat over the radius). Key Line drawing not visible in E.BLEACH. Dramatic Tone II (ETERNA blk) keeps its local "dramatic" contrast.
- Results (blue-sky chroma ratio vs reference, target from the S steps):
  - PROVIA I 1.15 (target 1.0), tone equal - borderline, unchanged (round 2 said 0.91 on foliage).
  - PRO Std III 0.86 (target S-2 vs S+1 = 0.73) - borderline (+17 %), unchanged; tone = Portrait C0.
  - C.CHROME II 0.74 (target S-2 × A+2 ≈ 0.65-0.75), neutrals Δb* +2.0 (A+2 works), tone = Muted C-2 → OK.
  - C.NEG II 0.87 with the sky hue turned 13° toward cyan (teal again) and **no warm cast on neutrals** (Δb* −0.7; A+3 G-2 not effective); mid tones ~15-20 % darker than Natural C+2 at dusk, but round 2 (daylight) matched C+2 → curve unchanged, teal / WB still open.
  - ETERNA blk: about half the reference in shadows / mids (also darker in round 2: p10 4.0 vs 7.2) - stock Dramatic Tone II; left as is until the user decides what ETERNA blk should look like.
  - **E.BLEACH II: shadows crushed by the stock Key Line LUT** (0x5b7c0e maps inputs 0..12 to 0: Muted C+2 13.9 → 3.2, 26.7 → 10.3) while its upstream is almost neutral (x_EB = 0.94-0.97 x_ref); sky chroma 0.50 (target S-2/S-3 ≈ 0.70-0.80).
  - PRO Neg Hi II 0.65 (target ≈ 0.73-0.81) and ~30 % darker than Natural C+1 in shadows/mids (more than the gamma-1.12 Low Key model) - needs a real Natural C+1 Low Key reference; unchanged.
  - p61 check: ASTIA II 1.04 vs Portrait S+1 (target 1.10 with B+1; was 1.74) ✓; REALA 1.11 vs Natural (was 0.78) ✓. REALA still crushes the deepest shadows at dusk (Light Tone upstream).
- Luma-LUT selector, Key Line LUT 0x5b7c0e: handler 0x4770d4, keys 0x01010077 / 0x01020077 (E.BLEACH I/II) and hidden 0x01010072 (no visible look has that tone).

## Build p62 (on p61) - SHA 669f77aa0e33885f816cee30a3d3314b3b77b0c6ec044029cc8cd638ffa214b8, NOT camera-tested
Builder p62/build_p62.py (+ cal5/eb_lut.py), edits p62/p62_edits.json; main changes only 0x5b7c0e..0x5b7e0e and 0x5c1408..0x5c1414 [V].
- E.BLEACH LUT 0x5b7c0e = Low Key (gamma 1.12) of the C+1 curve (Muted C+2 with the Muted −1 base) through the measured upstream (fit residual ≤ 1.4): values at 0, 8, 16, 32, 64, 128, 192, 255 = 0, 21, 42, 93, 214, 496, 791, 1023 (stock 0, 0, 7, 52, 171, 483, 803, 1023); max slope 6. Predicted on round 5: Muted C+2 13.9 / 28.4 / 56.7 → 9.8 / 21.8 / 47.4 (was 3.2 / 11.6 / 36.9).
- E.BLEACH sat 0x5c1408 → [−74, −77, −81, −71, −71, −77] (R/Y/M ×1.1, C/B ×1.4).

## Build p63 (on p62) - SHA 4c8e5d537707b0eaef5a4b61dd3e50cf0faf2c36f06922822009660368cf6fdb, NOT camera-tested
Builder p63/build_p63.py, edits p63/p63_edits.json (21 edits, 3625 bytes of main, nothing outside them; OSD and COMMON identical) [V].
- **WB tint picker extended** (no free compare slot left in 0x479c30): the no-tint fall-through 0x479c7e `bra 0x479c88` → `jmp 0x37cef0` and the ETERNA `beq` 0x479c4a → 0x479c7e. Cave-2 handler 0x37cef0..0x37cf3f: ETERNA 0x0101006d → 0x5c0c34 (as before); **C.NEG I/II 0x0101006b / 0x0102006b → 0x37cf50 = 272/248 (A+3 G-2)**; **PRO Neg Hi I/II 0x01010078 / 0x01020078 → 0x5c0c3c = 260/252 (A+1, VELVIA's pair)**; else a0 = 0 → 0x479c8a. Emulated (emu/t_tint.mjs, callAt 0x479c30 → 0x479cb0): every existing key keeps its pair (ASTIA 252/260, ETERNA 264/256, C.CHROME 264/248, VELVIA 260/252), the four new keys get theirs, PROVIA / ETERNA blk / P Natural stay 256/256.
- **CLASSIC Neg teal sky - cause** [V file + round 2/5]: the Cross Process RGB gamma rows 4-6 / 8-10 (per channel, applied before the luma LUT) clip R at 1023 from input 192 while B stays ≤ 958-987: bright tones turn yellow-green (round-2 clouds b* +2.6 vs Natural −4.5) and bright blue sky loses blue → cyan (hue 211-219 vs 253); mid tones are nearly neutral (dusk white objects showed no warmth). **p63 sets all 12 C.NEG rows (normal + variant) to the standard row 0** (0x5ace04 / 0x5ad004), the C.NEG I/II luma LUTs (0x5b6c0e / 0x5b8a0e, one reader each) to the Natural C+2 curve 0x5b4e0e, and its own gain words 0x37ced0 191 → 253 (Natural S-1), and does A+3 G-2 with the raw WB tint above. C.NEG keeps the default lists 0x5c11b8 (≈ Natural). So C.NEG = the recipe Natural C+2 S-1 A+3 G-2 without the cross-process curves.

## Round 6 (p69 on the camera) [H, 2026-12-01, test pictures 5] - first round against the Fuji-camera LUT targets
- 30 frames, overcast with some sun, tripod; first = P Natural (cloudy WB), last = P Natural (auto WB); maker notes read for
  every frame (0x529 / 0x52f exact variant, WB) [V cal6/mn6.py, meta6.json]. Frames aligned to the PROVIA I frame 0010 (ECC
  translation); masks: flat areas, sky above row 385.
- Targets [user decision 2026-11-30: the Fuji-camera LUTs win over the recipe sheets]: R_k = LUT_k ∘ LUT_PROVIA⁻¹ applied to
  the camera's own PROVIA I frame, so PROVIA I stays the anchor and every other look is tuned relative to it (filmluts/targets).
- Tone [V cal6/d6b.py]: LUT_new = 4·G_k(L_P(U_k⁻¹(x))/4), with G_k = the target's grey axis, L_P = PROVIA I LUT 0x5b600e and U_k
  = the look's own upstream fitted on the frames (x + x(1−x)(a+bx+cx²)). Predicted median luma error ≈ 0 for all looks.
- Colour [V cal6/d6c.py]: sector lists rescaled with chroma ∝ slope^0.5 (round-5 slope test inconclusive; with 0.5 the error
  band for α = 0..1 is about ±12 %), hue = half the measured R / Y offset, sky tints by the R/B model.
- C.NEG [V cal6/d6d.py, d6f-h.py]: near-neutral Cb/Cr vs target by luma band shows a clear split: the camera is too warm
  in the shadows/mids (Y 35-125: Cb −2..−3.7, Cr +4.2..+6.9) and too cool at Y 185-225 (Cb +0.7..+2.2, Cr −2.4..−4.1).
  The C.NEG target is very muted (p90 |CbCr| = 5 levels), so the earlier "chroma 1.21-1.29 × too high" came from this cast:
  once the cast is removed the chroma already matches at gain 253 (least squares 1.00-1.03). **Gain stays 253** (not 196).

## Build p70 (on p69) - SHA 92fcccb68745458c39d1187aaec25943fe11b80834cc766a8f104264dd5df450, NOT camera-tested
Builder p70/build_p70.py, edits p70/p70_edits.json (53 edits, 6729 bytes of main, nothing outside them; OSD and COMMON identical
to p69; block checksums OK; ISO-lock cave unchanged) [V]. Package /path/to/workspace/epl8_SD_p70.zip. Prediction p70/p70_prediction.jpg.
- **Luma LUTs** (16): VELVIA 0x5b5e0e, ASTIA I 0x5b620e / II 0x5b720e, REALA 0x5b640e, ACROS I 0x5b920e / II 0x5b940e, PRO Std I
  0x5b660e / II+III 0x5b760e, C.CHROME I+II 0x5b6a0e, C.NEG I 0x5b6c0e / II 0x5b8a0e, SEPIA 0x5b700e (white 978 kept), ETERNA
  0x5b7a0e, E.BLEACH I+II 0x5b7c0e, PRO Neg Hi I+II 0x5d3740, PROVIA II 0x5b740e (→ PROVIA I tone). White ramped to 1023 over
  the last 24 entries (not SEPIA). Values at 0/32/64/128/192/255 e.g. VELVIA 0/73/240/533/756/1023, C.CHROME 0/89/246/572/803/1023,
  ETERNA 15/157/270/533/752/1023, ACROS I 0/113/227/470/748/1023.
- **Sat / hue lists** (R Y G C B M): VELVIA [−32 −31 −27 −30 −25 −39] / [1 −3 4 1 −4 0]; ASTIA I [33 24 15 34 28 15] / [0 0 2 0 2 0];
  ASTIA II [4 −2 −8 8 2 −8] / [−1 0 2 0 2 0]; REALA [−50 −55 −36 1 1 −36] / [4 3 0 2 2 0]; PRO Std I-III [−17 −17 −26 −3 −8 −26] /
  [−1 −2 2 0 2 0]; C.CHROME I+II (+ ETERNA blk) [−54 −45 −54 16 43 −48] / [9 3 −3 9 10 10]; ETERNA (cave 0x37ced4) [−79 −65 −76
  −63 −61 −73] / [1 −7 −3 9 10 10]; E.BLEACH [−56 −61 −68 −51 −51 −61]; PRO Neg Hi [−36 −32 −35 −20 −20 −35] / [1 −5 0 2 2 0];
  PROVIA II [21 29 17 47 47 17] / [0 −3 0 2 2 0].
- **WB tints**: ASTIA 252/260 → 256/258; C.CHROME I and II 264/248 → 262/251; VELVIA + PRO Neg Hi 260/252 → 259/254; ETERNA
  264/256 → 261/255. C.NEG 272/248 unchanged.
- **PRO Std III gain**: hash slot 0x5d40f0 (key 0x20006) handler 0x476235 (226, C.CHROME words) → 0x476259 (253, = PRO Std I/II).
- **C.NEG I/II split tone**: their 12 RGB rows (normal R,G,B at 0x5ade04 / 0x5aee04 +0/+0x200/+0x400, variant at 0x5ae404 /
  0x5af404) = standard row + 4·K·ΔRGB(Y_out)/√slope, K = 0.8 (80 % of the measured correction), Y_out = LUT_new(U(v/4))/4:
  R row down by up to 32 in the shadows and up by up to 19 in the upper mids, B the opposite (+19 / −13), G ≤ 13; rows stay
  monotonic, 0 and 1023 kept.
- Unchanged: PROVIA I (anchor), **KODAK GOLD I-III [user 2026-12-01: keep what is in the camera]**, PARTIAL COLOR, ETERNA blk tone,
  SEPIA toning bytes, ACROS colour, all ISO-lock code.
- Predicted on the round-6 frames [I, cal6/pred6.py] median |ΔY| before → after: VELVIA 5.2 → 2.0, ASTIA II 8.4 → 2.8, PRO Std I
  7.3 → 2.8, C.CHROME 17.3 → 3.5, ACROS I 9.7 → 3.3, E.BLEACH 5.8 → 3.1; chroma ratio vs target: VELVIA 1.27 → 0.96, REALA 1.34 →
  0.97, PRO Std I 1.42 → 0.98, ETERNA 1.41 → 0.93, E.BLEACH 0.57 → 1.00, PRO Neg Hi 0.72 → 0.93; C.NEG |ΔCbCr| 3.4 → 1.3.
- Risks: only tables changed (no code); the luma and RGB rows are monotonic. Worst case = a look that is off in colour, not a hang.
  Recovery as always: battery out, dial to P, reflash p69 (or the stock restore card).

## ACROS colour filters (test pictures 6, p69 on the camera) and build p71 [2026-12-01]
- 3 frames PC010001-03, 13:23, ACROS I (Grainy Film I) with the camera's own B&W colour-filter art effect: maker note 0x52f entry
  0x8060 = 1 / 3 / 4 = Yellow / Red / Green (0 = none, 2 = Orange) [V cal7/mn7.py]. The same overcast scene, framing moved 4-13 px,
  30 min after round 6 - so absolute comparisons with the round-6 PROVIA / plain ACROS frames are confounded; the scene chroma is
  tiny (median |CbCr| 1 level), so the filters cannot be fitted from these frames alone.
- **Firmware** [V objdump]: maker-note writer 0x4a6820 (filter = picture info +0x470c, Pict. Tone +0x470d) → imgpro +5470 /
  +5471 (0x49a4a4, 0x4a91c0; P-mode Monotone filter copied at 0x49a498 when picture mode = 5) → +582 → **0x47432c**: for mono
  processing ((48,·) = 5) the selector **0x474198** returns a 3×3 RGB matrix (s16, ×256, rows sum 256) that 0x473ec6 multiplies
  into the colour matrix: **Ye 0x5c113a, Or 0x5c114c, R 0x5c115e, G 0x5c1170** (one reader each, nothing else references them);
  filter 0 → no matrix. Stock effective mono weights w·M: Ye 0.35/0.59/0.06, R 0.66/0.31/0.03, G 0.17/0.75/0.08.
- **Model** [cal7/model7*.py]: linear = per-channel neutral inversion of PROVIA I (row 0 + LUT 0x5b600e), mono =
  LUT_ACROS(Σ w_i row0((M·lin)_i)/4). Validated on the same-session R − G difference: measured = 0.94-1.17 × model.
- **Design** [cal7/design7d.py]: fit M (6 free entries, rows sum 256, ridge λ 10) so the camera's filter effect vs plain ACROS
  matches LightCraft ACROS+X − ACROS (one source) on 36 hues × 3 saturations × 3 values, jointly over 4 model variants (base,
  saturation matrix 0x5c1194 first, chroma × 1.3, sRGB linearisation). rms of the effect (levels): Ye 5.6 → 2.1, R 12-16 →
  3.5-5.0, G 6.6-10 → 1.3-2.6. Fuji's R darkens greens / cyans much less than the stock R (cyan −19 vs −25, green −5 vs −22);
  Fuji's G is mild (greens +5, reds −10; stock greens +14, magenta −14).

## Build p71 (on p70) - SHA 461992a215587d2d66c857c238100b988e9a58efdf290df94d4a5a8729e4bfc8, NOT camera-tested
Builder p71/build_p71.py, edits p71/p71_edits.json: 36 bytes of main vs p70 (OSD / COMMON identical; checksums OK).
Package /path/to/workspace/epl8_SD_p71.zip (contains all of p70). Chart: cal7/acros_filter_chart.png (stock | p71 | Fuji).
- Ye 0x5c113a [275 −27 8 / 9 265 −18 / 15 29 212] → [277 0 −21 / 26 243 −13 / 28 −8 236]
- R 0x5c115e [332 −115 39 / 97 200 −41 / 116 −36 176] → [294 −12 −26 / 74 233 −51 / 1 9 246]
- G 0x5c1170 [195 31 30 / −5 280 −19 / −101 168 189] → [249 9 −2 / −20 274 2 / −36 14 278]
- Orange unchanged (no Fuji equivalent). Greys unchanged. Also affects the P-mode Monotone filters and ETERNA blk with a filter.
- Still open: **plain ACROS mix** - same-session round 6 says the camera's plain ACROS renders reds / blues brighter and greens
  darker than Fuji's ACROS (fit vs PROVIA: Cr +0.88, Cb +0.70 per level vs Fuji +0.22 / +0.01; the model shows greens −12..−18).
  Filter 0 uses no matrix; a fix needs a code hook at 0x474330 (would also change P-mode Monotone with filter off).

## Round 7 (p70/p71 on the camera) [H, 2026-12-01 13:44-13:48, test pictures 7]
- 33 frames, same overcast scene (no blue sky), program AE (1/250 f/7.1 ISO 200 for most; II / III at ISO 400 / 800 = equal
  exposure, so the ISO lock works; **C.NEG I and ETERNA got f/6.3 = +1/3 EV** from AE): 1 P Natural, 2 PROVIA I (base), 3 II,
  4 VELVIA, 5/6 ASTIA I/II, 7 REALA, 8 ACROS I plain, 9/10/11 + Ye / R / G, 12 ACROS II, 13-15 PRO Std I-III, 16/17 C.CHROME I/II,
  18/19 C.NEG I/II, 20 SEPIA, 21 ETERNA, 22 ETERNA blk, 23/24 E.BLEACH I/II, 25/26 PRO Neg Hi I/II, 27-29 GOLD I-III, 30-32
  PARTIAL COLOR I-III, 33 P Natural [V cal8/mn8.py]. WB levels in the maker notes carry p70's tints (VELVIA 259/254 etc.).
- **Light drift**: P Natural 13:44 vs 13:48 differs by up to −8 levels in the sky (200-250) and ±1 in the mids, so later frames have
  darker skies; residuals corrected linearly in time per band [cal8/m8c.py].
- **Tone vs target (drift-corrected)**: within ±3-4 for PROVIA II (±1), ASTIA I, PRO Std I-III, SEPIA, ETERNA, E.BLEACH I/II,
  PRO Neg Hi I/II, ACROS II, C.NEG II (−2..−5). Off: **C.CHROME I/II mids +4..+10**, **REALA deep shadows −7..−11 and 95-125 −4..−12**,
  VELVIA −3..−5 (shadows/mids), ASTIA II −2..−4 overall, ACROS I −3..−5 scattered; C.NEG I +5..+11 (= its +1/3 EV).
- **Chroma model corrected: α = 0** - round 6 → 7 changes (same metric, cmp68.py) follow the list change alone (VELVIA ×0.66,
  PRO Std ×0.74-0.78, REALA ×0.81, ASTIA II ×0.86-0.89, PRO Neg Hi ×1.14-1.17), not list × slope^0.5: the luma LUT does not scale
  CbCr. So p70 over-reduced chroma where the curve got steeper. Round-7 chroma vs target: VELVIA 0.85, ASTIA I 0.93, ASTIA II 0.98,
  REALA 1.14, PRO Std 0.99-1.06, C.CHROME 0.80-0.86, PRO Neg Hi 0.85, PROVIA II 0.85 (vs PROVIA I).
- **Sat-list floor**: ETERNA (−61..−79) and E.BLEACH (−51..−68) list changes had no visible effect, while values down to −55 worked:
  the hardware register (written by 0x475108, no clamp in code) evidently floors around −60. Keep lists ≥ −55; go further with gain.
- ETERNA / C.NEG: once the ground-neutral cast is removed, their chroma matches (LS 1.01 / ~1.0); their remaining problem is a
  warm shadow / mid cast. C.NEG I/II cast at Y 50-130: round 6 Cr +6.5..+6.9 → round 7 +2.2..+3.3 (split tone ~70 % effective);
  ETERNA Cb −3.5 / Cr +3.9 at Y 50-150 (sky ~ +1). Every look incl. PROVIA II and P Natural is ~Cb −1 / Cr +1.2 warmer than PROVIA
  I in shadows / mids, so PROVIA I (the anchor) is the slightly cool one; this common offset also explains most R / Y hue
  errors (it pulls low-chroma browns toward orange). Hue lists act as assumed (+1 → lower angle, ~1-2° per unit).
- **Fixed**: E.BLEACH II chroma = I (LS 0.88 vs 0.90; the round-5 "grey" II is gone); PRO Neg Hi II = I (0.95 vs 0.94).
- ACROS filters (frames 8-11, 30 s apart): the scene has no green / blue / sky colour (all chroma at hue 90-225), so stock vs p71
  cannot be separated (fit slopes R 0.51 stock / 0.79 p71, G 0.43 / 0.65, Ye 0.63 / 0.45). Still needs a colourful scene.

## Build p72 (on p71) - SHA 55c810d9cc537a7498bf1f84b63aafccb1959d60c28207e31b4bce9c24e54392, NOT camera-tested
Builder p72/build_p72.py, design cal8/d8.py, edits p72/p72_edits.json (26 edits, 1549 bytes of main vs p71; OSD / COMMON identical;
checksums OK; ISO-lock cave unchanged). Package /path/to/workspace/epl8_SD_p72.zip.
- Sat lists (α = 0, 75 % of the step, floor −55): VELVIA [−25 −16 −17 −21 −15 −31]; ASTIA I [35 38 21 41 35 21]; ASTIA II [0 5 −7 9 3 −7];
  REALA [−54 −55 −42 −9 −9 −42]; PRO Std I-III [−22 −18 −28 −6 −10 −28]; C.CHROME I/II [−46 −44 −47 34 65 −40]; PRO Neg Hi I/II
  [−30 −22 −27 −10 −10 −27]; PROVIA II [35 46 32 66 66 32].
- Luma LUTs (70 % of the drift-corrected error, bands ≥ 2000 px, slope cap 9, whites kept): VELVIA (0/16/32/64/128/255 →
  0/17/80/252/539/1023), ASTIA II (… 51/113/256/541 …), REALA (deep shadows lifted: 16 → 106 from 83, 32 → 166 from 152), ACROS I
  (16 → 70 from 61), C.CHROME I/II (mids darker: 64 → 239 from 246, 128 → 555 from 572).
- C.NEG I/II 12 RGB rows: shadow / mid part of the split-tone deltas ×1.45 (Y_out < 150, blended to ×1.0 at 175); max delta 46.
- ETERNA tint 261/255 → 258/257.

## Build p74 (on p73) - ETERNA blk = soft ETERNA-like B&W - SHA f7bf533047fd55fb6778860d0378d7987a932a991ff10dc5378fb26d9a25fe2e, NOT camera-tested
- User decision [2026-12-01 13:21]: ETERNA blk (ART10 II) → a soft ETERNA-like black and white (instead of the contrasty ACROS-style S).
- Design [cal8/eblk.py]: target = luma of Fuji ETERNA on round 7's PROVIA I frame (grey axis 16/32/64/128/192/224 → 27/43/68/128/189/220,
  i.e. flat, lifted shadows, soft highlights); LUT = 4·G(L_P(U⁻¹(x))/4) with U fitted on frame 0022 vs 0002 (rms 2.4). Predicted luma vs
  target: now p10/50/90 −24/−8/+18 → −9/+0.5/+9 (bands: shadows −20 → ±3, highlights +15 → ±4); deep-shadow lift trimmed 70 % of the
  predicted +6. LUT 0x5b6e0e at 0/8/16/32/64/128/192/255: 0/48/96/167/271/510/756/1023 (was 0/15/33/76/191/488/798/1023).
- Builder p74/build_p74.py: 286 bytes of main, only inside 0x5b6e0e..0x5b700e (other reader: hidden key 0x70); OSD / COMMON = p73.
  Mono path, colour filters and tints, ISO lock (ETERNA blk → 200) unchanged.

## Highlight & Shadow control in ART modes ("advanced tone curves", investigation) [V objdump, E-P7 TONE_ENDS.md as map]
- Luma-LUT stage 0x477427: (art override object at request+956 → its LUT) else 0x4773c9 → selector 0x476dff (stores the LUT at out+0x1230, skip flag byte). If the flag is 0 and 0x44a4d0(request+948 tone block) finds a non-zero halfword (+0/+2/+4/+6), the LUT is copied to out+0x1234 and bent in place by **0x44a81b** (knot deltas at context+60), out+0x1230 → the bent copy - the same scheme as the E-P7's Highlight/Shadow bend.
- The selector sets the skip flag only for job type 0x101 and formats 0xf00d / 0xf012; **the art-key handlers (hash 0x5d43ac) never set it, so ART curves are bendable**.
- request+948 (tone block) is set by 0x44f36b only when the block's enable byte (+120 of job+36+5328) is non-zero. Who fills it, and whether ART modes are excluded there or in the UI, is not traced yet. Maker notes of ART frames carry the same ToneLevel ranges (H −7..7, S −7..7) as P frames.
- **Camera test [H, 2026-11-30 16:51, p62/p63]: stock Highlight & Shadow Control works on the film looks**, both in P with a look picked as Picture Mode and on the ART dial (Up/F button → INFO → Low tone / High tone, −7..+7, manual p. 50). So per-shot H/S already sits on top of every look; no firmware change needed. Beyond the E-P7 feature set only Midtone (not in the E-PL8 UI) and Blacks / Whites end points (no UI; per-look end points are baked into our LUTs) would be new, and both need new menu controls (GUI risk).

## Open
- **p70 check (round 7)**: same scene and order as round 6 (P Natural first and last, then every look I/II/III), ideally with
  some blue sky (B / C / M sectors are untested) and a red / yellow / blue object in frame. Check C.NEG shadows (cool, not teal)
  and its upper mids (warm), VELVIA / PRO Std saturation, ASTIA I chroma (predicted 8 % high).
- (resolved in round 7: E.BLEACH II and PRO Neg Hi II now match their I versions.)
- PROVIA I is ~Cb −1 / Cr +1.2 cooler than P Natural and every other look (shadows / mids); a PROVIA I tint slot (cave-2 picker)
  would make the anchor match Natural - only worth it if the user sees it.
- ACROS filters: p71 check needs a colourful scene (blue sky, foliage, a red object) shot with ACROS I plain, Ye, R, G in
  quick succession without moving the camera. Plain ACROS mix vs Fuji: see p71 notes (code hook needed).
- **Exposure-bias test** (30 s, settles the +1/3 EV question for ART3-5 and the REALA upper mids): P mode, fixed scene, note the shutter speed with Natural, then with ASTIA, REALA ACE and ACROS selected, without moving the camera.
- Next round in **daylight**, references set exactly to the recipe (same S and gradation): Muted C+2 S-2 Low Key → E.BLEACH I (p62 check); Natural C+1 S-1 Low Key → PRO Neg Hi I; Muted S-1 Auto → ETERNA (colour, not shot yet); Portrait S-1 → PRO Std I; Natural C+2 S-1 → C.NEG I.
- (resolved in round 9: ETERNA blk on p74+ matches ETERNA's tones.)
- p63 checks in the next daylight set: C.NEG I vs Natural C+2 S-1 (sky hue, clouds neutral-warm, chroma), PRO Neg Hi I vs Natural C+1 S-1 Low Key (warmth A+1).
- Grain strength: II and III share stage 0x0901 / combiner 29 (one level); a stronger III would need a key branch in cave code.
- REALA warm cast and ASTIA green-cyan clouds (Δa* −2.6 vs Portrait): would need a tint slot; the picker chain is full (cave-2 extension possible, also for PRO Neg Hi A+1).
- C.NEG teal sky source; PRO Neg Hi WB A+1; grain strength per variant; C.CHROME II grain; KODAK GOLD vs the sheet.
- User request: E-P7 "advanced tone curves". Feasible subset: let the stock Highlight/Shadow tone control act in ART modes.

## Round 8 (camera on p73 = p72's colour, user 2026-12-01 19:36) [H, 2026-12-01 16:18-16:23, test pictures 8]
- 32 frames, same view, blue sky with clouds, low sun (sunset ~16:40): 1 PROVIA I, 2 II, 3 VELVIA, 4/5 ASTIA I/II (maker note also
  carries art effect 0x8081 = Blur L&R: identity, no effect), 6 REALA, 7 ACROS I, 8/9/10 + Ye / R / G, 11 ACROS II, 12-14 PRO Std I-III,
  15/16 C.CHROME I/II, 17/18 C.NEG I/II, 19 SEPIA, 20 ETERNA, 21 ETERNA blk, 22/23 E.BLEACH I/II, 24/25 PRO Neg Hi I/II, 26-28 GOLD,
  29-31 PARTIAL, 32 P Natural [cal9/mn9.py]. No P Natural first, so no drift pair.
- **Light was unstable**: AE flips between 1/250 f/6.3 (frames 1, 19, 24, 26, 29-32) and 1/200 (or ISO-equivalent) = +1/3 EV for the rest;
  PROVIA II - PROVIA I = +5 shadows / +6 highlights (round 7: ±1). Tone is therefore judged against PROVIA II 0002 (same tone as I,
  same AE) for the 1/200 frames [cal9/m9b.py]; uncertainty about ±1/6 EV. No LUT changes from this round.
- **ACROS filters (blue sky, first usable test)** [cal9/acros9.py]: measured effect = p71 model exactly (fit slope Ye 1.00, R 1.00; stock
  model would need 1.79 / 0.75) -> the p71 matrices are live and the base model is right. Versus Fuji: Ye 0.75, R 0.78, G 0.49 of the
  strength (sky Ye −4.0 vs −5.4, R −8.6 vs −11.9; R lifts reds +4.7 vs +3.4). The p71 design averaged 4 model variants; refit on the
  base model alone (+ this scene) to reach Fuji's strength.
- Tone vs PROVIA II base: ASTIA I, PRO Std I-III, C.CHROME I/II (+1..+4, **round-7 +4..+10 fixed**), C.NEG I/II within ±3-4 except the
  brightest sky; VELVIA −6 at 80-130 / 180-220, REALA −9 at 80-130, ACROS I/II +6 in the sky. Top band (220-256) gets more negative with
  time (−3 early, −10 at 16:22) = the sky darkening toward sunset, not a look error.
- **Blue-sky chroma** (median |CbCr| in the sky, frame 1 base): PROVIA I 9.0, **PROVIA II 21.3 (2.4x - p72's C/B list entries 66
  overshoot)**, VELVIA 13.7 (Fuji 13.3), REALA 5.8 (8.0), PRO Std I 8.7 (7.1), ETERNA 10.6 (6.2), **E.BLEACH I 7.1 (2.6)**, PRO Neg Hi I 8.2
  (9.2), Natural 10.6. ETERNA / E.BLEACH lists are at the −60 floor -> need the chroma-gain route for a desaturated sky.
- **ETERNA blk looks unchanged** (ground median 31 vs ETERNA 52 seven seconds earlier; −16..−22 vs the ETERNA-luma target in shadows /
  mids) -> **explained: the camera had p73, not p74** (user 2026-12-01 19:36), so round 8 is the camera test of p72's calibration
  and the soft ETERNA blk (p74) is still untested. p76 is built on p74 and carries it: next test = one ETERNA blk (ART10 II) frame
  next to an ETERNA frame.

## Round 9 - ETERNA blk on the camera (p85) [H, 2026-12-02 20:18, test pictures 11]
- 2 frames, kitchen at night (tungsten), 14 mm 1/2 s f/3.5 ISO 200, 11 s apart, same framing: PC020034 = ETERNA (ArtFilterEffect 20 =
  Dramatic Tone I), PC020035 = ETERNA blk (32 = Dramatic Tone II, mono, colour filter / tint entries 0x8060 / 0x8070 = 0 = none).
- **ETERNA blk luma vs ETERNA, binned by ETERNA luma** (frames aligned, 576x384 box-downsampled): 27 > 31, 49 > 52, 78 > 78, 113 > 109,
  145 > 140, 174 > 173, 209 > 209, 237 > 239 - within -4.4..+3.4 levels everywhere (round 8 on p73: -16..-22). Percentiles 1/25/50/75/99:
  ETERNA 25/52/94/155/252, ETERNA blk 26/54/88/149/252. **The p74 soft ETERNA blk works as designed; no change.**


## Round 10 (camera on p86 = p72/p74 colour) [H, 2026-12-03 16:38-16:42, test pictures 12]
- 28 frames PC030003-30, same view as round 8, clear sky at sunset (blue above, orange glow at the horizon), every frame at the
  PROVIA I exposure (1/250 f/6.3 ISO 200; II / III at ISO 400 / 800 = equal EV): 3/4 PROVIA I/II, 5 VELVIA, 6/7 ASTIA I/II, 8 REALA,
  9/10 ACROS I/II, 11-13 PRO Std I-III, 14/15 C.CHROME I/II, 16/17 C.NEG I/II (Quartz Date stamp, masked), 18 SEPIA, 19 ETERNA, 20 ETERNA
  blk, 21/22 E.BLEACH I/II, 23/24 PRO Neg Hi I/II, 25-27 GOLD, 28-30 PARTIAL [cal10/mn10.py, meta10.json]. No P Natural, no ACROS filters.
- Base = PROVIA I 0003 (ECC aligned, cal10/load10.py); masks: sky rows 8-378 (upper blue 8-200, lower glow 300-378), ground rows >= 500
  without the road crossing (traffic: a white van left after frame 8) and the date stamp [cal10/c10.py, m10.py, tone10.py].
- **Light drift**: the sunlit horizon strip faded and the plaza (rows 500-620, Y ~ 44) lost ~25 % of its light after 16:39:50 (every
  look -9..-12 there, deep shadows unchanged) -> tone judged on deep shadows and sky only, relative to ASTIA II (16:39:22, on target).
- **Chroma follows the list arithmetic in this strong sky** (round 7's overcast numbers did not): PROVIA II / PROVIA I list ratio 1.51
  -> measured 1.55; ASTIA I / II 1.27 -> 1.22. So p72's PROVIA II and ASTIA I raises (from round 7) overshot.
- Blue-sky |CbCr| camera / target (rows 8-200): PROVIA II 1.55 (vs PROVIA I), VELVIA 0.89 (C 0.87, B 0.93), ASTIA I 1.30, ASTIA II 1.09,
  REALA 0.88, PRO Std I-III 0.96-0.98, C.CHROME 1.02-1.05, **C.NEG 1.55** (glow 1.87), **ETERNA 1.47**, **E.BLEACH 1.65**, PRO Neg Hi 0.76.
  Sky hue camera - target: VELVIA B -5.8 deg, C.CHROME -6.5 / -5.8, **C.NEG -8.3 (teal)**, ETERNA +7.1, E.BLEACH +9.9..+10.6, others within ±2.
- Tone (deep shadows / sky): within ±3 for every look except **REALA deep shadows -9..-11** (Y 6-25; p72's lift barely moved it, the Light
  Tone upstream crushes them to LUT input 1-7) and sky -3..-4, **ACROS I/II sky +5 (Y 180) .. +17 (Y 210-230)** (round 8: +6), ACROS I
  deep shadows +2..+3 (p72 lift overshoot). ASTIA I and C.CHROME skies are +5..+11 brighter: the sat stage brightens a boosted blue
  (C/B lists +35..+65), so luma follows the C/B list; ASTIA I's goes away with its lower lists, C.CHROME's is left (its chroma is right).
- ETERNA blk = ETERNA tone (round 9) confirmed again (sky 187 / 202 vs 187 / 199).

## Build p90 (on p89) - SHA 221b3367e57f026684228b2938019f3a9ce210c7a6290120f85c45d26695e7c5, NOT camera-tested
Builder p90/build_p90.py, design cal10/d10.py (80 % of the log step for chroma, 70 % for tone), edits p90/p90_edits.json (22 edits,
555 bytes of main; OSD / COMMON = p89, frames unchanged). Package /path/to/workspace/epl8_SD_p90.zip. Preview /path/to/workspace/p90_calibration_preview.jpg.
- Sat lists (R Y G C B M): PROVIA II = PROVIA I [-8 -8 -12 10 10 -12]; ASTIA I [9 12 -2 14 9 -2] (x0.81); ASTIA II [-5 -1 -12 3 -2 -12];
  PRO Neg Hi I/II C/B -10 -> +12; VELVIA C/B -21/-15 -> -12/-10; REALA C/B -9 -> 0.
- Hue lists (+1 unit = lower angle, ~1.5 deg): VELVIA B -4 -> -7; C.CHROME I/II C/B 9/10 -> 6/7; ETERNA C/B 9/10 -> 13/14; E.BLEACH C/B 0 -> 5.
- **One lower chroma gain 191** (C.NEG's cave-2 handler 0x37cea0, word 0x37ced0 253 -> 191): ETERNA's gain-hash slot 0x5d4100 (key 0xa,
  was the 256 default) -> that handler; E.BLEACH I/II (Key Line, art keys 0x1010077 / 0x1020077) had no gain-hash entry (gain key 0x14,
  default path = ramp[base + saturation + 5], most likely 282) -> new entries in the fallback gain table 0x5d3f88 (slots 0x5d4058 /
  0x5d4068). Gain key = art key - 0x1010063, 32-slot open-addressing tables (bucket = key & 31; key 0 = empty, a full table would
  loop forever - the gain hash has only 2 empties, so nothing was added there).
- **C.NEG own colour-list case** (c3 cave 0xd20790, 44 bytes + hue lists 0xd207c0 / 0xd207cc): replicates the default path for art
  keys (flag 0x41b (from settings +0x155d) set -> Natural lists 0x5c11d0, clear -> default lists 0x5c11b8) with hue C/B -4 in both;
  list-switch entries 0x101006b / 0x102006b in their first empty probe slots 0x5d3bf8 / 0x5d3c10 (table 0x5d3b08, 128 slots, bucket
  = key & 127). PARTIAL / ACROS / SEPIA keep the default lists.
- Luma LUTs (black / white kept, slope cap 9): REALA 0x5b640e toe lift (input 2/4/8: 10/20/46 -> 18/36/69) and highlights +2.5;
  ACROS I 0x5b920e highlights (input 208/224/240: 827/912/978 -> 799/863/957) and shadows -2 (16: 70 -> 62); ACROS II 0x5b940e highlights
  (819/906/975 -> 796/860/954).
- Checks [V]: emulator t_cal90.mjs (gain function via call site 0x47647b, list switch from 0x4751cd) for 22 art keys x flag 0/1: only the
  intended looks change (GOLD, PARTIAL, PROVIA I, PRO Std, ACROS, SEPIA identical); Python probe of all 3 hash tables over 128 keys:
  only C.NEG I/II (list), ETERNA (gain), E.BLEACH I/II (fallback) resolve differently, no loops, empties left 54 / 2 / 6.
- Predicted on the round-10 frames: sky chroma vs target PROVIA II 1.03, ASTIA I 1.05, ASTIA II 1.01, ETERNA 1.08, E.BLEACH 1.09 (if its
  stock gain is 282), C.NEG 1.09, PRO Neg Hi 0.95, VELVIA 0.97-0.99, REALA 0.97; sky hues within ±2.5 deg; ACROS sky +9..+18 -> +2..+5;
  REALA deep shadows -9..-10 -> -3..-8 (the toe cap limits it), REALA sky -3..-5 -> -1..-2.
- Risks: tables plus one 44-byte list case reached only for C.NEG keys; worst case a look off in colour. Recovery: battery out, dial P,
  reflash p89. Future frame builds start from p74 + frames: re-apply the p90 edits on top (c3 cave tail 0xd20790-0xd207e0 now used).
- **p91** (2026-12-05) carries exactly these edits on top of the frame code (p91/cal90.py = this build as a reusable pass; future frame
  builds should call it the same way). p91 SHA ddc4f2ca77abc9512e7db044ad99b00e68d853622987ab54fd07dc68862926a2.
- Still open: E.BLEACH's real stock gain (RAM pointer table 0x6048d564); C.NEG shadows slightly cool (Cb +2.2 vs +1 for other looks,
  sunset shade) and its orange glow 1.4x after the gain; ACROS filters (no frames this round); C.CHROME blue-sky luma +7..+11.

## Round 11 (camera on p131) [H, 2026-12-09 14:04-14:08, Test pictures 33]
- 29 frames PC090001-29, same view as rounds 8 / 10, clear sky at noon. 1 P i-Enhance, 2/3 PROVIA 200/400, 4 VELVIA, 5/6 ASTIA, 7 REALA,
  8/9 ACROS, 10-12 PRO Std 200/400/800, 13/14 C.CHROME, 15/16 C.NEG, 17 SEPIA, 18 ETERNA, 19 ETERNA blk, 20/21 E.BLEACH, 22/23 PRO Neg Hi,
  24-26 GOLD, 27-29 PARTIAL. M 1/400 f/8 ISO 200; 400s 1/500 f/9 (+1/3 EV), 800s 1/800 f/11. PRO Std slot still had **Halation** on
  (maker note 0x80a1): frame 10 shows a pink glow in the bright sky near the sun (look A/B), 11/12 drew look C (no stamp).
- Tools workspace/cal11 (load11 = load10 on base 0002, c11 / m11 = c10 / m10 with HZ 386, frame 10 sky right half / lower sky masked).
- Sky chroma vs target: PROVIA 400 1.06, VELVIA 0.93, ASTIA I 0.87 / II 0.89, REALA 0.88, PRO Std 0.90-0.92, C.CHROME 0.86 / 0.84,
  **C.NEG 1.07 (was 1.55; hue -8, B 1.34x -13 deg)**, **ETERNA 1.39 (was 1.47; hue +8)**, **E.BLEACH 1.01 (was 1.65; hue +8..+9)**,
  PRO Neg Hi 0.82. Unchanged looks run ~10 % lower than at round 10's sunset -> scene dependence; steps halved.
- Tone: C.CHROME sky +9..+12 (ground 80-130 -4..-8), ACROS sky -3..-4 (p90 overshoot), SEPIA -5, others within ±4 except E.BLEACH -5..-7.
- **ETERNA does not follow its tables [V emu + H]:** p90 gave it gain 191 (hash slot 0x5d4100) and hue C/B +4; emulator (t_cal11: gain fn
  0x4761a3 via 0x47647b, list switch 0x4751cd) resolves ETERNA to sat 0x37ced4 [-79,-65,-76,-63,-61,-73], hue [1,-7,-3,13,14,10], gain 191 -
  that would make it ~0.2x PROVIA, yet it measures ~0.9x PROVIA with unchanged hue. Second caller of 0x4761a3 at 0x4695ed (param builder
  0x469586) rewrites the object key to 0x0002 (picture mode) before the gain lookup. ETERNA's still colour must come from a path that
  does not use the art key's gain: to trace. (Its lists sit below the ~-60 hardware floor found in round 7, so list cuts cannot help;
  only a working gain route can.)

## Build p132 (on p131) - SHA 7a0db35279e4388ef55cecf5e2028e582990558bd2add1aad143f934039f0960 (zip 29e47913...), NOT camera-tested
Builder workspace/p132/build_p132.py, design cal11/d11.py (STEP 0.5). Main only (447 bytes), OSD / COMMON = p131.
- PRO Neg Hi I/II sat 0x5c13f0 [-30,-22,-27,12,12,-27] -> [-30,-16,-27,24,24,-27]; E.BLEACH hue 0x5c1414 C/B 5 -> 9;
  C.NEG hue (own case) flag set [-2,0,0,-2,-2,0] -> [-2,0,0,-5,-6,0], flag clear [-2,5,0,-2,-4,0] -> [-2,5,0,-5,-8,0];
  C.CHROME luma LUT 0x5b6a0e (sky output -6..-8, low mid +3: 96 402->413, 160 680->649, 192 790->766, 224 906->895);
  ACROS I / II LUTs 0x5b920e / 0x5b940e highlights +2 (160 615->622, 192 744->752).
- Checks [V]: emulator t_cal132: only C.NEG / E.BLEACH / PRO Neg Hi change (34 other key/flag cases identical); each edited curve is
  referenced once (0x477075 C.CHROME, 0x47706c ACROS I, 0x4770c4 ACROS II).

## Round 12 (camera on p132) [H, 2026-12-09 14:26-14:30, test pictures 34] + effect set
- Frames 1-29 = the round-11 order again (PRO Std without Halation); frames 30-41 = PROVIA 200 with each effect in menu order (Soft
  Focus, Pin Hole, Light Leak, Polaroid Cream, Polaroid, Polaroid Black, Star Light, Quartz Date, Film Edge, Olive, Expired, Halation).
- Tools workspace/cal12 (= cal11 on the new frames). Sky chroma r11 -> r12: C.CHROME I/II 0.86 / 0.84 -> 0.78 / 0.78 and sky luma
  +9 / +12 -> +7 / +9 (LUT edit works); ACROS sky -3.7 / -3.4 -> -2.8 / -1.6 (works); E.BLEACH hue +8.2 / +8.9 -> +5.3 / +5.9 (half the
  planned move); **C.NEG hue -8.0 -> -7.6 (own-case hue lists still without visible effect)**; **PRO Neg Hi 0.82 -> 0.79 (C/B list
  12 -> 24 without effect)**; ETERNA 1.40 -> 1.29 (unchanged tables). Unchanged C.NEG chroma moved 1.07 -> 0.91 between the sets
  (20 min apart): session noise ±10-15 %, so finer chroma tuning needs same-session references.
- Effect set: all fine except **frame 39 Film Edge Olive: left top band tile missing** (photo shows through; the right tile drawn) =
  a band-tile decode failing after submission (no fallback before p133).

## Build p133 (frame45 + ZRF, then the p132 table edits) - SHA 5db603500bfb4be0a8ec700cfdf6b40c235044b6f0f736ba6a06372e375f8983 (zip e179cc74...)
- ZRF (c8): after each ZR band-tile GLB, if DC.fl (decode failed) -> mask rows DC.y .. +h of columns DC.x .. +w set to 0 by one DMA
  fill per column (mask base entry+92, bytes per column entry+102). Builders workspace/p133/base_p133.py (= p131 builder) +
  build_p133.py (d11 edits). Emulator: frame suite ALL OK incl. "failed band tile -> 2304 mask column fills"; strip / hal / prow /
  name OK; colour lookups identical to p132 (44 cases).

## p134 PROBE (on p133) - SHA 029ccc57dfc39314eebaf2d1ea9fcda686f4a3d6d2f662c91d7e717278e8dfb3 (zip 487d759c...) [2026-12-13]
- Keeper part: effect names Polaroid / Polaroid Cream / Polaroid Black -> **Instant / Instant Cream / Instant Black** (user 2026-12-13,
  trademark), strings 767 / 2139 / 1626 / 1629 / 1630 / 1631 in all 34 tables (zh-CN 即时成像, zh-TW 即時成像, ja インスタント, ko 인스턴트,
  th อินสแตนต์; only glyphs each table already had). Stock Thai 2173 (Photo Story "Instant" frame, Olympus's own โพลารอยด์) untouched.
- Markers (why do C.NEG hue, PRO Neg Hi sat and ETERNA gain / hue not react on the camera while the emulator resolves them?):
  C.NEG I / II own-case hue lists 0xd207c0 / 0xd207cc = +40 all sectors; PRO Neg Hi sat 0x5c13f0 = -55 all; ETERNA hue 0x37cee0 = +40 all
  and gain slot 0x5d4100 -> VELVIA handler 0x476248 (366 vs 191). Emulator t_cal134: only those three looks differ (36 cases identical).
- Test: indoor colourful scene, same framing: PROVIA 200 (reference), C.NEG 200 and 400, PRO Neg Hi 200, ETERNA 200. A strong hue turn /
  grey-out / ~2x saturation means the table is read; no change means the look's colour comes from elsewhere.

## p134 probe RESULT [H, 2026-12-13 12:14, test pictures 35] - the colour-path bug found
- 5 frames, indoor, tripod, 1/40 f/3.5: 1 PROVIA 200, 2 C.NEG 200, 3 C.NEG 400, 4 PRO Neg Hi 200, 5 ETERNA 200 (Instant names OK).
- Per-pixel vs PROVIA (CbCr chroma ratio / hue shift by CbCr sector): **C.NEG 0.63x, no +60 deg turn** (sector shifts -15..+4) -> its own
  list-switch case was never used; **PRO Neg Hi 0.44-0.51x evenly** -> its lists ARE read; **ETERNA 0.90x, hue unchanged, no 2x** ->
  neither its lists nor its gain slot are used. ETERNA 0.90x = default gain 256 x default lists vs PROVIA (264, [-8,-8,-12,10,10,-12]).
- **Cause [V objdump]:** the list dispatcher 0x47517a uses the art key only when (a) no override object at ctx+956 (set from job+5024 only
  for picture mode 7) and (b) **obj+56 & 0x602006**; else 0x4754f1: Cross Process keys (0x0101006b / 0x0102006b) take a branch with lists
  0x5c1338 / 0x5c1344 (shared with PARTIAL COLOR) + per-stage table ctx+212, every other key gets no lists. 0x4754f1 also runs after the
  keyed lookup (common later stage). The gain caller 0x47644f (called right after, 0x477ccb / 0x477cd2) gates on **obj+56 & 0x2000806**
  (else 0x47648c, no art gain); the gain function takes the key from ctx+8..11. ETERNA's develop jobs pass neither gate; C.NEG's pass
  the gain gate only. Earlier emulator checks entered at 0x4751cd / 0x47647b, after both gates - so they could not see it.

## Build p135 (on p133 + p134's OSD) - SHA 2fc2a97cce1ea7916a2506bd2516447caf70fa218d0c7ca46f7995bb179b8f9b (zip 8266ab69...), NOT camera-tested
Builder workspace/p135/build_p135.py + etfix.s / etfix.ld (61 bytes at c2 0x623780).
- ETL: 0x4751b8 (stock `btst 0x602006,d0; bne 0x4751c3; jmp 0x4754f1`) -> jmp ETL: flags or key 0x0101006d -> keyed 0x4751c3, else
  0x4754f1. (A first version patched 0x4754f1 itself and looped for ever in the emulator, because 0x4754f1 is re-entered after the keyed
  lookup - caught by the new full-entry test before any flash.) ETG: 0x476469 -> flags & 0x2000806 or key 0x0101006d -> gain lookup.
- ETERNA first real colour: gain 191 (slot 0x5d4100 -> 0x37cea0), sat 0x37ced4 [-17,-17,-21,-1,-1,-21] (~0.65 x PROVIA = Fuji
  ETERNA), hue 0x37cee0 [0,0,0,5,5,0] (sky +8 deg).
- C.NEG: Cross Process branch hue immediate 0x47551c -> 0xd207cc [-2,5,0,-4,-5,0] (stock 0x5c1344 + sky -4 / -5); 0xd207c0 [-2,0,0,-4,-5,0].
- Names: Instant / Instant Cream / Instant Black (OSD = p134). PRO Neg Hi lists = p133.
- Checks [V]: emu t_et135.mjs runs the real calls 0x477ccb / 0x477cd2 with obj+56 = 0 and = 2 for 7 keys: only ETERNA (flags 0: lists
  0x37ced4 + gain 191, returns normally) and C.NEG (flags 0: branch hue 0xd207cc) differ from p133. Frame / strip / name suites OK.
- Test: indoor like test pictures 35 (PROVIA 200, C.NEG 200, ETERNA 200; expected ETERNA ~0.65 x PROVIA, C.NEG blues turned ~6 deg toward
  blue), then the outdoor calibration round.

## p135 RESULT [H, 2026-12-13 12:28, test pictures 36] - no change from p134
- 1/2 PROVIA 200, 3 C.NEG 200, 4 ETERNA 200 (indoor). ETERNA still 0.90 x PROVIA (default gain x default lists), C.NEG blue sector still
  -13..-14 deg: identical to the p134 probe. (Not confirmed that p135 was flashed - both builds show the Instant names.)

## Why p135 could not act [V objdump + emulator, 2026-12-13]
- **C.NEG (Cross Process key 0x6b):** the no-flag branch 0x4754f1 starts from the hue immediate (0x47551c) but, whenever the per-stage
  table ctx+212 exists and the stage is not 0x40, replaces it with a hue list interpolated from that table (0x479a44 / 0x4799bc ->
  0x434165 or 0x434177, result in the frame buffer sp+72). Only the sat immediate 0x5c1338 is always used. So every C.NEG hue edit since
  p90 (own case, immediate) was overridden on the camera. Emulator t_cnh136: with a fake interpolated list, p135 passes it unchanged.
- **ETERNA (Dramatic Tone key 0x6d) is a two-pass look** like Key Line (0x77 = E.BLEACH): predicate 0x45054a and stage setter 0x477d97
  name exactly 0x6d / 0x77. Job dispatcher 0x4727fc: job type 0/14 -> builder 0x477c39 (first colour pass: 0x47517a lists, 0x47644f
  gain); job type 3 -> 0x477d04, which (ctx+586 == 0) runs a second colour pass: lists 0x47560f, gain 0x47648f. Stock 0x47560f / 0x47648f
  give Key Line I/II (stages 0x504 / 0x505) lists 0x5c13d8 / 0x5c13e4 and gain 0x5c1472 (292); **every other key, ETERNA included,
  gets cleared lists + default gain (256)** - the exact "0.90 x PROVIA" measured. (ctx+586 != 0 -> default colour path 0x475160 /
  0x476436.) 0x4728ed (default colour in the first pass) is true only for ctx+1059 in {1,2} and source type 0xa200 / 0xa600.
- ctx+956 colour override = job+13088 (set when job+5024 / job+4988 holds a handle, 0x460c9f / 0x46103f).

## Build p136 (on p135) - SHA 3e3a52796308eb0e0204ca191fb35b44a1348d890140fd1e735d811985d4b8aa (zip e5ecbfb1...), NOT camera-tested
Builder workspace/p136/build_p136.py + fix136.s / fix136.ld (178 bytes at c3 0xd20800). Main only; OSD = p135 (Instant names).
- CNH: 0x4755fe (Cross Process tail, 7 bytes `mov (16,sp),a0; mov (12,sp),a1; mov (12,a0),a0`) -> jmp CNH: keys 0x0101006b / 0x0102006b
  copy the chosen hue list (immediate or interpolated) to sp+72 and add [0,0,0,-4,-5,0]; then the replaced 3 instructions, jmp 0x475605.
  Hue immediate 0x47551c back to stock 0x5c1344 (else the delta would count twice on the immediate path).
- ET3L: 0x475615 (`cmp 0x01010077,a2`, 6 bytes) -> jmp ET3L: key 0x0101006d -> sat ZERO6 + hue [0,0,0,5,5,0] -> 0x475659 (list setter
  0x475108); else the replaced cmp and jmp 0x47561b.
- **Split ETERNA probe, usable either way:** pass 1 keeps p135's sat 0x37ced4 [-17,-17,-21,-1,-1,-21] + gain 191; its hue 0x37cee0 ->
  zeros; pass 2 carries the hue. Reading: chroma ~0.65 x PROVIA = pass 1 acts; blue / cyan ~+8 deg vs p135 = pass 2 acts; both = full
  recipe; neither = colour set elsewhere (then also check that p135/p136 really were flashed).
- Checks [V]: emulator t_et136 (both passes, 8 keys x flags 0/2 x stage 0/0x40): only ETERNA's pass-1 hue (-> 0) and pass-2 hue (->
  [0,0,0,5,5,0]) differ from p135; t_cnh136: C.NEG I/II interpolated list [7,-3,11,20,-9,4] -> [7,-3,11,16,-14,4], source list
  untouched, call returns; t_cal133 identical to p135 (44 lines); main diff = the 5 listed edits only.
- Test: indoor like test pictures 35/36 - PROVIA 200 (reference), C.NEG 200, ETERNA 200, same framing, a blue object in frame.

## p136 RESULT [H, 2026-12-13 13:51]: camera locks -> cause and p137
- **Cause [V segment table main 0x59d4]:** p136's hook code sat at 0xd20800, past the end of loaded segment 3 (0x63efe0..0xd207e0), so
  the camera jumped into unloaded memory. The emulator loads the whole file, so it could not see this. (The p90 C.NEG own case at
  0xd20790..0xd207e0 was inside, but it never ran on the camera.)
- **p137** = p136 with fix code at seg2 tail **0x623600** (178 bytes; seg2 ends 0x6237e0, frame .c2 ends 0x6235cc, p135 etfix at 0x623780).
  Builders now assert every edit lies inside a loaded segment; whole-image check vs stock: 30030 changed bytes, 0 outside segments.
  SHA 613357b50a37844a6c3e96e1ec91a98307cf03f917af42e4e204cd87a20ba0e1 (zip fadba213...). Emulator: colour passes identical to p136,
  t_cnh136 OK, keyed suite identical to p135. Test as for p136.

## p137 RESULT [H, 2026-12-13 15:09-15:11 camera time, test pictures 37] - no lock; colour unchanged
- 1-3 indoor (1/50 f/3.5), 4-6 outdoor (1/320 f/8, the round-8..12 view): PROVIA, C.NEG (Cross Process), ETERNA (Dramatic Tone), ISO 200.
- Sky vs PROVIA (upper / lower band): ETERNA 0.87x +5.1 deg / 0.95x +5.1 (round 12 on p132: 0.84x +4.5 / 0.87x +7.1); C.NEG 0.58x -2.8 /
  0.44x +4.6 (r12 0.53x -3.2 / 0.37x +8.2) -> **no change from p132 for either look**. Indoor ETERNA 0.88x (light moved between frames).
- User: p136 locked **in live view** -> the 0x47517a / 0x47560f colour code (where p136's unloaded hook sat) runs for the live-view
  picture; saved photos take their colour from elsewhere.

## ETERNA's real still colour [V objdump + emulator, 2026-12-13]
- Still setup 0x4374xx ends with `call 0x469e53` (0x43751b). 0x469e53: keys 0x0101006d / 0x0102006d (Dramatic Tone I/II = ETERNA /
  ETERNA blk) -> x = ctx+1028 (u16, from the shot record +270 / +288), table struct {x; gain base 0x5c147e (294,294); gain factor
  0x5c1482 (384,384 @x0; 256,256 @x1); x-range 0x5c1380 (256, 1536); sat 0x5c1384 [x0: -28,2,0,-7,0,-20 | x1: 0,2,0,0,0,0]; hue 0x5c139c
  [-2,5,0,0,0,0 | same]} -> interpolator 0x434189 -> lists 0x475108 and gain 0x47640b (same 0x4763bc scale as the keyed path). Partial
  Color I-III (0x7a) have their own branch 0x46a0bd. Called last, so it overrides 0x47517a for those keys. Each table address is read only
  there. Emulator (callAt 0x437519 -> 0x437522, t_dr138.mjs): p137 ETERNA = gain 441 (x <= 256) .. 294 (x >= 1536). Measured 0.87x PROVIA
  sky -> x >= 1536 most likely (with ~0.86 extra attenuation from Dramatic's own processing).
- C.NEG: no 0x6b compare anywhere else in code; its still colour source is still open (gain via 0x37cea0 works on stills, every hue-list
  route has not).

## Build p138 (on p137) - SHA 01555680569354444c29e1c4573d72a6cf5806bc27504f3a4a11da1b8b8985a0 (zip 2ed5e607...), NOT camera-tested
Builder workspace/p138/build_p138.py (segment-checked, 60 bytes of data): Dramatic tables x-independent = ETERNA: sat [-12,-12,-16,-1,
-1,-16], hue [-2,5,0,5,5,0] (stock + C/B +5 = sky about -7 deg), gain base 225 with factor 256 (expected about 0.66x PROVIA sky, 0.60x warm,
if x >= 1536 as assumed). ETERNA blk shares the tables (mono, no visible effect expected). Emulator: t_dr138 all x -> the same lists,
gain 225; live-view passes (t_et136) = p137; keyed suite = p135.

## p138 RESULT [H, 2026-12-13 15:52 camera time, test pictures 38] - **ETERNA fixed**
- 3 frames, outdoor view, 1/320 f/7.1 ISO 200: PROVIA, ETERNA (Dramatic Tone), ETERNA blk (Dramatic Tone II).
- ETERNA vs PROVIA sky: **0.63x / 0.66x** (p137 0.87x / 0.95x; target ~0.65), hue +0.2 / +3.6 deg (p137 +5.1 / +5.1; target ~ -2).
  Ground (vs PROVIA): orange/yellow 0.65x (-7 deg), red 0.62x, green 0.78x, blue 0.42x; ground luma 34 vs 25 (ETERNA's lifted tone).
  ETERNA blk: still neutral mono (sky chroma 0.0), unchanged. So the 0x469e53 table is ETERNA's still colour and x >= 1536 holds.
- Left open: C.NEG still colour path; the full outdoor calibration round on the final build.

## C.NEG route probe p139 (on p138) - SHA 1bff9169748bdeacdd2a394193990f28e0a060b6d5550e97aabc9024105c5023 (zip 55fe5e2e...) [2026-12-13]
- Lead [V objdump]: 0x47517a with ctx+956 (override object) set takes fixed lists 0x5c11f0/0x5c11fc (ctx+1051 set) or 0x5c11d8/0x5c11e4 and
  jumps straight to the setter 0x475607 - past the CNH hook at 0x4755fe; 0x47644f then takes the gain from the override object (+24/+26).
- Probe: blob at 0x623600 rebuilt (fix139.s, 226 bytes): CNH delta = hue +30 all sectors; new OVH at 0x4751ab (8 bytes -> jmp + 3 nop)
  gives C.NEG I/II sat -50 on the override route. Emulator t_ov139: C.NEG normal route hue 28,35,30,30,30,30; override route sat -50 x6;
  PROVIA / ETERNA / PRO Neg Hi identical to p138 on both routes.
- Reading: C.NEG photo hue-turned = normal route (CNH works; the p137 delta was too small to see); grey = override route; unchanged =
  these lists are not C.NEG's still colour at all. Test only; reflash p138 afterwards.

## p139 probe RESULT [H, 2026-12-13 16:00-16:01 camera time, test pictures 39] - C.NEG route found
- PROVIA 200 + C.NEG 200, outdoor view. C.NEG sky turned teal-cyan, trees pink (hue +30 marker), not grey: **the CNH route (Cross
  Process tail 0x4755fe) sets C.NEG's still hue; the override route is not used.** Sky vs PROVIA: upper 0.91x -20.2 deg (p137 -2.8),
  lower 0.58x -15.2 deg (p137 +4.6) -> about 0.6 deg per hue unit in the sky (+units = lower angle). The p137 delta (-4/-5) was
  real but only ~+3 deg, inside the day-to-day noise.

## Build p140 (on p138) - SHA 3c23c8125c62e0c7006cb08d8822c1ba478c224c1754e6173f79d1421da2c6ff (zip 6c1f214e...), NOT camera-tested
- Builder workspace/p140/build_p140.py: only CND (0x62368e, in the p137 blob) [0,0,0,-4,-5,0] -> [0,0,0,-12,-14,0] = about +8 deg
  on the sky (round 11/12: C.NEG sky -8 deg from the Fuji target). No probe code (0x4751ab stock). ETERNA = p138.
- Emulator: t_cnh136 interpolated list [7,-3,11,20,-9,4] -> [7,-3,11,8,-23,4]; immediate route -> [-2,5,0,-12,-14,0]; PROVIA / override
  route unchanged; t_dr138 ETERNA unchanged.

## p140 RESULT [H, 2026-12-13 16:05-16:06 camera time, test pictures 40] - **C.NEG fixed**, ETERNA confirmed
- PROVIA 200, C.NEG 200, ETERNA 200, outdoor view. C.NEG sky vs PROVIA: upper 0.57x **+1.6 deg** (p137 -2.8), lower 0.45x +13.9 (p137
  +4.6): the teal is gone (pale blue sky); target about +4..+5 upper (round 12 -3.2 with camera - target -7.6) -> ~3 deg short, inside the
  day-to-day noise, left as is until the full round. Ground orange 0.43x, +22 deg (C.NEG's muted olive foliage, C/B delta does not touch it).
- ETERNA repeat: sky 0.64x / 0.76x, +0.8 / +1.8 deg; ground orange 0.67x -4 deg (p138: 0.63x / 0.66x) -> stable.
- Colour-path work done: both looks now follow their tables on saved photos. Next: full outdoor calibration round on p140.
