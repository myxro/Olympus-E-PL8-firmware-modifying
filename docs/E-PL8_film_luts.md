# E-PL8: Fuji film LUTs as colour targets (2026-11-30)

Source [user]: Film-Luts-main.zip (github.com/YahiaAngelo/Film-Luts; G'MIC film LUT collection, repo MIT, README disclaims
ownership of the LUTs). 296 .cube files, all 13³. Unpacked at workspace/filmluts/; tools filmluts/lut.py (load / trilinear apply),
rel.py (relative LUT), cmp5.py (round-5 check).

## Coverage of our 15 looks
- Real Fuji film-simulation LUTs (folder fujixtransiii, X-Trans III generation): PROVIA, VELVIA, ASTIA, CLASSIC CHROME,
  PRO Neg. Std, PRO Neg. Hi, ACROS (+Ye, +R, +G), SEPIA, MONOCHROME.
- Not covered: REALA ACE, CLASSIC Neg., ETERNA, ETERNA BLEACH BYPASS, KODAK GOLD (no Gold LUT; Ektar, Portra, Superia,
  Superia Reala 100 film stocks exist - only loose proxies).

## Method
- The LUT input is not a plain camera JPEG: the grey axis is not identity (0.125 → 22, 0.5 → 145, 0.875 → 234 for PROVIA).
  So each look is used **relative to PROVIA**: R_k = LUT_k ∘ LUT_PROVIA⁻¹ (inverse by scattered linear interpolation on a 21³
  sample, 33³ result; PROVIA → PROVIA error 2e-12). Applied to our calibrated PROVIA I shot it gives the target for look k.
  PROVIA itself stays as calibrated to the recipe.

## What Fuji does relative to PROVIA (colour set: hue every 10°, 2 saturations × 3 values; chroma ratio, hue shift, luma change)
| Look | Grey 16/32/64/128/192/224/240 → | R | Y | G | C | B | M |
|---|---|---|---|---|---|---|---|
| VELVIA | 12 / 27 / 61 / 128 / 189 / 226 / 245 | ×1.21 | ×1.31 | ×1.23 −4° | ×1.16 | ×1.34 +5° | ×1.32 −6° |
| ASTIA | 16 / 31 / 64 / 130 / 190 / 220 / 237 | ×0.98 | ×1.05 | ×0.90 −11° | ×0.97 | ×1.27 −9° | ×0.96 −9° |
| CLASSIC CHROME | 16 / 29 / 61 / 131 / 196 / 227 / 242 | ×0.78 | ×0.70 −6° | ×0.67 | ×0.83 | ×0.76 −12° | ×0.66 |
| PRO Neg. Std | 23 / 39 / 68 / 130 / 193 / 225 / 241 | ×0.75 | ×0.80 | ×0.76 −6° | ×0.72 | ×0.84 −5° | ×0.81 −7° |
| PRO Neg. Hi | 14 / 28 / 59 / 128 / 193 / 226 / 244 | ×0.83 | ×0.91 | ×0.85 −8° | ×0.82 | ×0.96 | ×0.90 −8° |
| SEPIA | 20 / 34 / 66 / 131 / 194 / 225 / 237 | chroma ×0.68-0.71, all hues turned to a single warm tone |
| ACROS | 19 / 31 / 61 / 129 / 194 / 226 / 243 | mono |
ACROS filters vs plain ACROS (luma by hue): +Ye R +10 Y +4 G −5 C −11 B −8 M +5; +R R +21 Y +9 G −10 C −22 B −19 M +8;
+G R −10 Y −1 G +6 C +4 B 0 M −7.

## Round-5 check (test pictures 4, p61, PROVIA I frame 2 as base) - indicative only
Shot at dusk 17:09-17:15 in M mode with the light falling between frames (and clouds / cars moving), so tone and chroma are
confounded. Sky only (enough pixels): ASTIA cyan ×0.85, blue ×1.16 of target; PRO Neg Std cyan ×0.98, blue ×1.31, sky +8;
CLASSIC CHROME cyan ×0.46, sky −17; PRO Neg Hi cyan ×0.46, blue ×0.66, sky −21 (frame 5 min later, darkest light).
Sheet: filmluts/lut_vs_camera_round5.jpg.

## Next
- Daylight LUT set (stable light, M mode, one exposure, quick succession, a colourful static scene): PROVIA I, VELVIA, ASTIA I,
  PRO Neg Std I, CLASSIC CHROME I, PRO Neg Hi I, SEPIA, ACROS I with filter off / Ye / R / G. Then fit per look: luma LUT,
  6-sector sat / hue lists and gain to R_k(PROVIA shot).
- **Decision [user, 2026-11-30 21:45]: the Fuji LUTs win over the recipe sheets** ("taken with a Fujifilm camera, the most
  accurate"). PROVIA I stays as calibrated; the other covered looks are tuned to R_k(PROVIA shot).
- Second source [user]: github.com/do-hobby-account/lightcraft-fuji-profiles - 15 × 33³ .cube "Fujifilm Camera Matching"
  profiles that map **PROVIA-rendered colour → simulation** directly (S ∘ P⁻¹ by local linear regression on the pairs, out-of-gamut
  colours filled smoothly; mono looks kept a function of brightness), built from Stuart Sowerby's X-Trans III HaldCLUTs measured
  from Fujifilm's RAW FILE CONVERTER - same source as the G'MIC 13³ set, higher resolution. Covers VELVIA, ASTIA, CLASSIC CHROME,
  PRO Neg Hi / Std, ACROS and MONOCHROME (plain, Ye, R, G), SEPIA (+ PROVIA identity). Repo MIT covers only script / docs; the LUT
  data has no stated licence (shared with credit). Downloaded by the user (lightcraft-fuji-profiles-main.zip, 4.3 MB), unpacked at
  workspace/lightcraft/; loader filmluts/lc.py (target_lut(k)).
- **Cross-check [V]:** my G'MIC-derived relative LUTs and the LightCraft ones agree - colour-set difference mean 1.0-1.6, p95 2.7-4.5
  levels (of 255) for VELVIA, ASTIA, CLASSIC CHROME, PRO Neg Std / Hi, SEPIA; grey curves within ±1-2; per-sector chroma within
  ±0.05. LightCraft PROVIA = exact identity. **The LightCraft 33³ set is the calibration target from now on.**

## Fujifilm official + abpy sets (2026-11-30 21:56) - final target set v1
- **Fujifilm official** gfx-eterna-55-3d-lut-v110.zip (dl.fujifilm-x.com, user download, 45.8 MB): F-Log / F-Log2 / F-Log2 C → film
  simulation, gamut F-Gamut → BT.709, 33 and 65 grid, "FUJIFILM Corporation". F-Log2 sims: PROVIA, Velvia, ASTIA, CLASSIC CHROME,
  REALA ACE, PRO Neg.std, CLASSIC Neg., ETERNA, ETERNA BLEACH BYPASS, ACROS (+ WDR-709, FLog2-709 neutral). No PRO Neg Hi,
  NOSTALGIC Neg, SEPIA, ACROS filters. Unpacked workspace/fujiofficial/.
- **abpy/FujifilmCameraProfiles** (user download, CC BY-NC-SA 4.0; built from Adobe's camera-matching profiles, X-Trans IV):
  cube LUTs expecting a linear-contrast render (provia, velvia, astia, classic chrome, reala ace, pro neg std / hi, eterna) and
  "provia conversion luts" PROVIA → Classic Neg / Nostalgic Neg / Bleach Bypass (sRGB). Unpacked workspace/abpy/.
- Relative LUTs: filmluts/rel2.py (official(k) = LUT_k ∘ LUT_PROVIA⁻¹ on the F-Log2 65³ domain, clipped samples dropped;
  abpy(k) likewise or direct).
- **Agreement [V]** (colour set mean / p95 difference in levels): Velvia fuji-lcft 2.4/7.9, fuji-abpy 3.8/11.1; ASTIA 2.2/6.6,
  2.3/7.3; C.CHROME 2.6/8.0, 2.6/7.9; PRO Neg Std 1.7/4.9, 1.3/3.9; PRO Neg Hi lcft-abpy 1.6/4.6; REALA ACE fuji-abpy 2.2/5.1;
  CLASSIC Neg 2.8/6.6; ETERNA 1.5/3.7; ETERNA BB 1.7/5.1; ACROS fuji-lcft 2.4/6.0. The official set has deeper blacks (grey
  16 → 5-9 vs 11-15) and slightly lower Velvia saturation than X-Trans III.
- **Final target set v1** (filmluts/targets/*.cube, 33³, PROVIA-rendered sRGB → look): Fujifilm official for VELVIA, ASTIA,
  CLASSIC CHROME, REALA ACE, PRO Neg Std, CLASSIC Neg, ETERNA, ETERNA BLEACH BYPASS, ACROS; LightCraft (Sowerby X-Trans III) for
  PRO Neg Hi, ACROS+Ye / +R / +G, SEPIA. KODAK GOLD: no camera LUT exists - stays on the recipe. Preview: filmluts/target_preview.jpg.
- What the official set says vs PROVIA (chroma ×, grey 16/32/64/128/192/224/240): REALA ACE R 0.94 Y 0.99 G 0.84 C 0.88 B 1.01
  M 0.93, grey 19/37/66/130/203/231/246 (lifted shadows, bright highlights); CLASSIC Neg Y 0.65 G 0.70 (+22°) C 0.82 B 0.61 M 0.74
  (+26°), grey 15/29/54/134/212/238/247 (hard); ETERNA all ≈ 0.62-0.69, grey 27/43/68/128/188/220/238 (flat); ETERNA BB 0.40-0.50,
  grey 18/29/52/133/212/237/246 (hard, desaturated).
- Shot list addition for the daylight LUT set: REALA, C.NEG I, ETERNA, E.BLEACH I.

## analog-35mm-film-simulation (user download, CC0) - checked for KODAK GOLD, not usable as a target
- darktable styles only (21 .dtstyle, "LUTs: idea, not built yet"); Kodak Gold 200 is described by its author as "Inspired look,
  not an official profile" - hand-set, not measured from film or a camera. Its settings: sigmoid contrast 1.42 / skew 0.65;
  color balance rgb shadows chroma 0.01 @ 45°, midtones 0.008 @ 60°, global 0.006 @ 70° (small yellow-orange tint), vibrance
  +0.10, no saturation change; grain strength ~22. KODAK GOLD stays on the user's recipe.
- github.com/peva3/EmulsionPresets (checked 2026-11-30 22:06, MIT): 451 Lightroom .xmp presets, no LUTs; per-preset "research
  dossiers" built from film characteristics, community recipes and "datasheet analysis where available" - no scans, charts or camera
  measurements. Has Kodak Gold 200 (and Reala 100 / Eterna film-stock presets, not the Fuji simulations). Not a measured target;
  could serve only as a second opinion for KODAK GOLD if downloaded.
- EmulsionPresets-main.zip [user download, checked 22:08]: 467 .xmp, no LUTs. Kodak Gold 200 dossier (research/Kodak-Gold-200:
  characteristics / community-recipes / datasheet .md) = written synthesis of community recipes (Reddit, YouTube, Mastin, VSCO,
  RNI) + Kodak's marketing text; no measurements. Preset "Kodak Gold 200.xmp": Contrast −5, Highlights −50, Shadows +27.5,
  Whites −20, Blacks +20; HSL sat R +10 O +15 Y +20 G −15 Aqua −5 B −15 Purple / M −22.5; hue R +7.5 O −2.5 Y −12.5 G −22.5
  Aqua −12.5 B −10 P / M −15; lum O +15 Y +10 G −7.5 B −10; colour grading highlights 50° sat 15, shadows 207.5° sat 17.5,
  balance −30; grain 35. Versus the user's recipe (Natural, C+1 S+1 Sh−1, Highlights −2, Shadows −1, Daylight 5300K A+4 G+2):
  both warm; the preset lifts shadows and tints them teal, boosts only warm hues and mutes blue / green / magenta.
- Film-Luts-main (1).zip = byte-identical to Film-Luts-main.zip (sha256 60104585…).
- **spectral_film_lut-main.zip** [user download, checked 22:12; github JanLohse/spectral_film_lut, MIT]: a LUT generator that
  simulates film from **digitized Kodak / Fuji datasheets** (log spectral sensitivity, characteristic curves, dye densities;
  negative → print paper → display). Has data/negative_film/kodak_gold_200.py (Kodak Gold 200, status M, 2007 datasheet) and
  print papers incl. Kodak Endura Premier / Portra Endura / Supra Endura. README caveats: accuracy limited by the published data;
  interlayer effects / masking couplers simplified. **Best available KODAK GOLD source.** Cannot run here: needs colour-science,
  numba, PySide6 (not installed, no network for pip). Plan: user runs the Windows .exe from the releases page and exports a 33³
  .cube (input sRGB, Exposure 0, WB 6500, Tint 0, negative Kodak Gold 200, print Kodak Endura Premier Paper (+ a Portra Endura
  version), output Rec. 709 gamut + sRGB gamma); target = LUT(P Natural shot).
- **filmr-main.zip** [checked 22:12; github W-Mai/filmr]: Rust physics-style engine; its Gold 200 preset is parametric (per-channel
  gamma 0.56 / 0.63 / 0.70, D-min 0.14-0.19, D-max 2.7, near-identity colour matrix, the generic "color negative standard"
  spectral model) - less grounded than spectral_film_lut; Rust crates cannot be fetched here. Not used.
- KODAK GOLD II / III targets [2026-11-30 22:19]: spectral_film_lut has **Kodak Ultramax 400** (status M, 2007 datasheet; the
  user's recipe sheet itself names Gold 400 = Ultramax 400) → GOLD 400. No Gold MAX / Max 800 datasheet in the tool (800-speed
  Kodak there = Portra 800, a pro portrait film, not the Gold look) → GOLD MAX proxy = Ultramax 400 with Push/pull +1 (the tool
  shifts the characteristic curve: push contrast). Exports asked: kodak_gold_200_endura.cube (Gold 200), kodak_gold_400_endura.cube
  (Ultramax 400), kodak_gold_max_endura.cube (Ultramax 400, push +1); all: input sRGB, Exposure 0, WB 6500, Tint 0, print Kodak
  Endura Premier Paper, output Rec. 709 + sRGB, 33³; optional kodak_gold_200_portra.cube (Portra Endura paper).

## KODAK GOLD decision [user 2026-12-01 12:12]: "keep what is in the camera for kodak"
- The four spectral_film_lut exports (goldluts/kodak_gold_200_endura.cube, _200_portra, _400_endura, _max_endura; 33³, sRGB in)
  were compared on the round-6 P Natural frame (cal6/gold_preview.jpg): the Endura print look is dark and contrasty (grey axis
  0 → 12, 64 → 26, 128 → 137, 255 → 226). Options offered: full LUT match / colour only / keep. **Chosen: keep** - KODAK GOLD I-III
  stay as in p69; the .cube files stay available if the look is revisited.

## Round 6 / p70 use of the targets
- p70 (see E-PL8_calibration.md) tunes 14 looks to target set v1 relative to the camera's PROVIA I. C.NEG's target is very
  muted on an overcast scene; its main difference was a tone-dependent cast, fixed with split-tone RGB rows rather than gain.
