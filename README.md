# Olympus PEN E-PL8 — film-simulation firmware modification

A community firmware modification for the **Olympus PEN E-PL8 (firmware 1.1.0)** that turns the camera's 14 Art
Filters into film looks inspired by Fujifilm's film simulations and Kodak Gold. It also adds a set of new
in-camera art effects (instant-film frames, Film Edge rebates, a date imprint, light leaks, expired film, halation)
and documents the research and tooling behind it, so that others can study, reproduce and extend it.

> **Unofficial project.** Not affiliated with, endorsed by or supported by OM Digital Solutions, Olympus,
> Fujifilm or Kodak. Product and film names are trademarks of their owners and are used here only to describe
> the looks. **Flashing modified firmware can make a camera unusable. You do this at your own risk.**

---

## Contents

- [What the mod does](#what-the-mod-does)
- [Gallery](#gallery)
- [What's new in p140](#whats-new-in-p140)
- [Install](#install)
- [Recovery](#recovery)
- [How it works](#how-it-works)
- [Repository layout](#repository-layout)
- [Tools and reproducing the research](#tools-and-reproducing-the-research)
- [Known limitations](#known-limitations)
- [Credits and acknowledgements](#credits-and-acknowledgements)
- [License](#license)
- [Support the project](#support-the-project)

---

## What the mod does

### Film looks on the 14 Art Filter slots

Each slot keeps its place on the mode dial and in the Art menu, with a new name, new icons and its own tone
curve, colour (saturation / hue per hue sector), chroma gain and RGB curves. The stock art-filter side effects
(Soft Focus glow, Pin Hole vignette, Diorama blur, Dramatic Tone local contrast, Watercolor wash, Key Line
outlines, Vintage colour overlay) are removed, so each slot behaves like a plain picture style.

| Slot | Stock filter | Film look | Versions |
|---|---|---|---|
| ART1 | Pop Art | PROVIA | 200 / 400 |
| ART2 | Soft Focus | VELVIA | — |
| ART3 | Pale & Light Color | ASTIA | 200 / 400 |
| ART4 | Light Tone | REALA ACE | — |
| ART5 | Grainy Film | ACROS (black & white) | 200 / 400 |
| ART6 | Pin Hole | PRO Neg. Std | 200 / 400 / 800 |
| ART7 | Diorama | CLASSIC CHROME | 200 / 400 |
| ART8 | Cross Process | CLASSIC Neg. | 200 / 400 |
| ART9 | Gentle Sepia | SEPIA 200 | — |
| ART10 | Dramatic Tone | ETERNA 200 / ETERNA 200 blk (black & white) | 2 |
| ART11 | Key Line | ETERNA BLEACH (bleach bypass) | 200 / 400 |
| ART12 | Watercolor | PRO Neg. Hi | 200 / 400 |
| ART13 | Vintage | KODAK GOLD | 200 / 400 / MAX |
| ART14 | Partial Color | PARTIAL COLOR (stock effect, renamed) | I / II / III |

- **Versions = film speeds.** With the mode dial on ART, version I locks the camera to ISO 200, II to ISO 400 and
  III to ISO 800; the higher versions add film grain. In P/A/S/M (looks picked from the Picture Mode list) your
  own ISO setting is kept. PARTIAL COLOR is not locked.
- **Calibration.** The looks were tuned over twelve rounds of test shots against colour targets built from
  Fujifilm's official film-simulation LUTs and Stuart Sowerby's measured X-Trans III profiles (relative to the
  camera's PROVIA look). KODAK GOLD was tuned by hand from published recipes, as no measured camera LUT exists.
- **Names** appear in the menus, the Picture Mode list and the shooting screen in 29 languages; the Chinese,
  Japanese, Korean and Thai menus carry the names as well (translated where the tables have room).
- **Icons:** mode-dial badges, the Picture Mode strip (normal and selected), overlay icons, inline symbols and the
  Art-menu thumbnails (film boxes and canisters).

### New art effects (available on every film look)

The Art Effect menu of every slot offers 13 entries. Effects that the E-PL8 had are kept or renamed; the others
replace stock effects that the looks no longer need.

| Effect | What it does | Live-view preview |
|---|---|---|
| Soft Focus | stock glow (renamed) | yes |
| Pin Hole | stock vignette (renamed) | yes |
| Light Leak | 16 light-leak looks (edges, corners, streaks, bursts, prism flare, haze), never the same twice in a row | yes (next look) |
| Instant | white instant-film border with date, shooting settings, "Olympus E-PL8" and the film name | yes |
| Instant Cream / Instant Black | the same frame on cream or black paper | yes |
| Star Light | stock star filter | photo only |
| Quartz Date | orange seven-segment date imprint (dd.mm.yyyy) | yes |
| Film Edge | 35 mm negative rebate: sprocket holes, date, frame number, settings, "OLYMPUS E-PL8", film name | yes |
| Film Edge Olive | the same rebate on an olive film base with black sprocket holes | yes |
| Expired Film | random green / red / neutral cast with uneven fog | yes |
| Halation | red-orange glow around highlights (three looks in rotation) | photo only |

All frames work in every aspect ratio (4:3, 3:2, 16:9, 1:1, 3:4). The frame number, date and shooting values
come from the camera.

### Other changes

- The live-control effect strip shows all 13 effects with their icons and names.
- Live-view frame-rate fixes: PRO Neg. Hi (stock Watercolor slot) now refreshes at the normal rate, and Soft Focus
  runs at 60 fps on every look.

---

## Gallery

Every film look and every effect on the same scene, straight out of the camera:
**[open the full gallery →](GALLERY.md)**

| PROVIA 200 | VELVIA | CLASSIC CHROME 200 | CLASSIC Neg. 200 |
|---|---|---|---|
| <a href="gallery/looks/01_provia_200.jpg"><img src="gallery/thumbs/01_provia_200.jpg" width="200" alt="PROVIA 200"></a> | <a href="gallery/looks/03_velvia.jpg"><img src="gallery/thumbs/03_velvia.jpg" width="200" alt="VELVIA"></a> | <a href="gallery/looks/12_classic_chrome_200.jpg"><img src="gallery/thumbs/12_classic_chrome_200.jpg" width="200" alt="CLASSIC CHROME 200"></a> | <a href="gallery/looks/14_classic_neg_200.jpg"><img src="gallery/thumbs/14_classic_neg_200.jpg" width="200" alt="CLASSIC Neg. 200"></a> |
| **ETERNA 200** | **ACROS 200** | **KODAK GOLD 200** | **SEPIA 200** |
| <a href="gallery/looks/17_eterna_200.jpg"><img src="gallery/thumbs/17_eterna_200.jpg" width="200" alt="ETERNA 200"></a> | <a href="gallery/looks/07_acros_200.jpg"><img src="gallery/thumbs/07_acros_200.jpg" width="200" alt="ACROS 200"></a> | <a href="gallery/looks/23_kodak_gold_200.jpg"><img src="gallery/thumbs/23_kodak_gold_200.jpg" width="200" alt="KODAK GOLD 200"></a> | <a href="gallery/looks/16_sepia_200.jpg"><img src="gallery/thumbs/16_sepia_200.jpg" width="200" alt="SEPIA 200"></a> |
| **Instant** | **Film Edge** | **Light Leak** | **Quartz Date** |
| <a href="gallery/effects/12_instant.jpg"><img src="gallery/thumbs/12_instant.jpg" width="200" alt="Instant"></a> | <a href="gallery/effects/16_film_edge.jpg"><img src="gallery/thumbs/16_film_edge.jpg" width="200" alt="Film Edge"></a> | <a href="gallery/effects/07_light_leak_5.jpg"><img src="gallery/thumbs/07_light_leak_5.jpg" width="200" alt="Light Leak"></a> | <a href="gallery/effects/15_quartz_date.jpg"><img src="gallery/thumbs/15_quartz_date.jpg" width="200" alt="Quartz Date"></a> |

---

## What's new in p140

Changes since the first release (p131):

- **ETERNA and CLASSIC Neg. colour now reach the photo.** Calibration rounds showed that edits to these two looks
  changed nothing on the saved pictures. The cause was two firmware colour paths that had not been mapped:
  - **ETERNA (Dramatic Tone slot):** a separate still-photo colour stage (0x469e53) is called last and overrides
    every other colour setting for this slot. It sets the colour from its own ISO-interpolated table. That table now
    holds ETERNA's recipe, which brings saturation down to about 0.65× PROVIA, like the Fuji reference, from 0.9×.
  - **CLASSIC Neg. (Cross Process slot):** its hue list is recomputed from a per-stage table, so fixed hue lists had
    no effect. A small hook now applies the hue correction after that step, which turns the sky from teal to a
    pale blue.
  - Both were found with marker test builds and per-pixel measurement against PROVIA. Details are in
    [`docs/E-PL8_calibration.md`](docs/E-PL8_calibration.md).
- **Polaroid → Instant.** The three frame effects are now called Instant, Instant Cream and Instant Black in all
  languages, to stay clear of a trademark.
- **Film Edge Olive.** If a band tile fails to decode, its area is now filled in, so the photo never shows through
  the rebate.
- The build tools now refuse any edit outside the firmware segments the camera actually loads. One test build
  placed code there and froze the camera in live view; it never left testing.

---

## Install

You need the **official** E-PL8 firmware 1.1.0 file `OLY_E_126_1100_0000_0000.BIN` (66,060,288 bytes,
SHA-256 `923aab3d8e761c3b4a3108bcc6059b10ff6a9055a0630e0aea8a4707c59daeeb`) from Olympus / OM Digital Solutions'
update package. **This repository does not contain any Olympus firmware**; the patch only stores the bytes this
project wrote and copies everything else from your own file.

1. Install Python 3.8 or newer (no extra packages are needed to apply the patch).
2. Build the firmware image:
   ```
   python3 tools/epl8_delta.py apply OLY_E_126_1100_0000_0000.BIN patch/epl8_p140.epl8patch E1269999.BIN --sd sd/
   ```
   The tool refuses any input that is not the official 1.1.0 file and checks the result against the published
   SHA-256 (`3c23c8125c62e0c7006cb08d8822c1ba478c224c1754e6173f79d1421da2c6ff`) before writing it.
3. Format an SD card **in the camera**, then copy the folder `sd/DCOLYMP` to the card's root
   (`DCOLYMP/E1269999.BIN`).
4. Charge the battery fully. Set the mode dial to **P**.
5. With the camera off, **hold OK and switch the camera on**; keep holding until the update screen appears, then
   confirm. Do not remove the battery or card during the update.

---

## Recovery

- If the camera hangs while saving or does not respond: take the battery out, set the mode dial to **P**, put the
  battery back and flash again (the last good image, or the stock firmware).
- To go back to stock: copy the official `OLY_E_126_1100_0000_0000.BIN` to the card as `DCOLYMP/E1269999.BIN` and
  run the same update procedure.
- Keep a card with the stock image ready before you flash anything.

---

## How it works

The work is documented in detail in [`docs/`](docs/). In short:

1. **Container.** The firmware file holds three blocks (main program, OSD resources, common resources), each
   byte-inverted with a fixed 16-byte lane permutation and protected by a 32-bit word-sum checksum — no keys or
   signatures. The scheme was published by Altsoph and mx3 and is implemented independently in
   [`toolkit/epl8fw`](toolkit/epl8fw).
2. **Text and icons (OSD block).** All 34 language tables are rebuilt in index order with new names; bitmaps
   and symbols are re-encoded in the camera's own RLE formats (including a 4-bit "mode 2" stream identified in
   this project).
3. **Image processing (main block, data).** The art-filter pipeline was mapped with GNU binutils' `objdump`
   (MN10300 / AM33) and a CPU emulator: tone-curve banks, the luminance-LUT selector, per-sector saturation and
   hue lists, chroma gains, RGB gamma rows, effect-flag hash tables and the work-list routing. Most looks are
   data edits; a few routing entries send a slot down the camera's plain development path.
4. **New effects (main block, code).** The Frame effect's picture cache (a colour picture blended through a
   mask) is driven by new MN10300 assembly placed in unused code space: it draws frames, text and holes from
   small JPEG pieces stored in free space of the common-resource block, picks the effect from the Art Effect
   setting, and hooks the Star Light engine for Halation.
5. **Testing.** Every build was exercised in an emulator (the om-emu MN10300 CPU core running the camera's own
   functions with stubbed hardware calls) before it was flashed, and then on a real E-PL8.

---

## Repository layout

```
patch/        epl8_p140.epl8patch — the release patch (+ SHA256SUMS)
gallery/      sample photos of every look and effect (see GALLERY.md)
tools/        epl8_delta.py — applies / creates patches against the official firmware
toolkit/      epl8fw library + CLIs: unpack / repack, inspect, string and bitmap patching, checksum, self-test
src/frame/    MN10300 assembly of the frame / effect engine (fx.s, fx.ld) and the piece generators (Python)
emu/          emulator harness and regression tests for the frame engine (needs om-emu, see below)
docs/         research notes: firmware format, look calibration, tone curves, frames, live view, icons, ...
```

---

## Tools and reproducing the research

- **Toolkit** (`toolkit/`): pure Python, standard library (Pillow only for PNG import/export). Start with
  `python3 toolkit/selftest.py OLY_E_126_1100_0000_0000.BIN`.
- **Disassembler / assembler:** GNU binutils 2.45 built for `mn10300-elf`
  (`objdump -D -b binary -m am33-2 …` on the decoded main block; base address `0x7d971020`). The frame engine is
  assembled with `as` / `ld` from the same build using `src/frame/fx.ld`.
- **Emulator:** the tests in `emu/` import the CPU core of [om-emu](https://flatpanda.github.io/om-emu/)
  (`emu/src/core/cpu.mjs`); clone om-emu and point `harness.mjs` at it.
- **Colour references** (not included; download them from their authors): Fujifilm's official F-Log2 film
  simulation LUTs, Stuart Sowerby's X-Trans III profiles via lightcraft-fuji-profiles, and the G'MIC film LUTs.
- The build scripts in `src/` are published as they were used during development and expect that workspace
  layout; they document the exact steps rather than form a one-command build.

---

## Known limitations

- Firmware 1.1.0 only; other bodies and versions are not supported.
- Star Light and Halation show on the photo only, not in live view.
- Quartz Date / Film Edge are not drawn in movies.
- Saving a framed photo takes a few seconds longer than a plain one.

---

## Credits and acknowledgements

**Author and camera testing:** [myxro](https://github.com/myxro) — every build was tested and photographed on a
real E-PL8.

**Developed with Claude** (Anthropic's AI assistant), which did the firmware analysis, wrote the tools, the
MN10300 code and the emulator tests, and kept the research notes.

This project builds on the work of others. Thank you:

- **Altsoph and mx3** — the Olympus firmware container research
  ([CHDK forum](https://chdk.setepontos.com/d/2471-olympus-emjustylus-series-fw-analysis)).
- **fishcu** — [oly_fw_analysis](https://github.com/fishcu/oly_fw_analysis) (Apache-2.0): PEN-F / E-M10 firmware
  research, container tools and the binutils / MN103 tooling approach.
- **cakelesscoder** — [Caduceus for the E-P7](https://github.com/cakelesscoder/caduceus-ep7) (Apache-2.0): the
  OSD format description and the E-P7 documentation that served as a map for the E-PL8's pipeline (tone
  selectors, combiners, Star Light, halation).
- **om-emu contributors** — [om-emu](https://flatpanda.github.io/om-emu/) (MIT): the MN10300 / AM33 CPU core used
  by the emulator tests.
- **Meghnus** — [om10mi-mods](https://github.com/Meghnus/om10mi-mods) (Apache-2.0 code): film looks on the E-M10,
  reviewed for approach.
- **GNU binutils** (GPL-3.0) — the MN10300 assembler, linker and disassembler.
- **Colour references:** FUJIFILM Corporation's official film-simulation LUTs;
  [Stuart Sowerby](https://blog.sowerby.me/fuji-film-simulation-profiles/)'s measured Fuji profiles via
  [lightcraft-fuji-profiles](https://github.com/do-hobby-account/lightcraft-fuji-profiles) (do-hobby-account, MIT);
  [Film-Luts](https://github.com/YahiaAngelo/Film-Luts) (YahiaAngelo, MIT);
  [FujifilmCameraProfiles](https://github.com/abpy/FujifilmCameraProfiles) (abpy, CC BY-NC-SA 4.0, cross-check only);
  [spectral_film_lut](https://github.com/JanLohse/spectral_film_lut) (Jan Lohse, MIT);
  [EmulsionPresets](https://github.com/peva3/EmulsionPresets) (peva3, MIT);
  [filmr](https://github.com/W-Mai/filmr) (W-Mai, MIT);
  [Analog 35mm Film Simulation](https://analog35mm.com/) (CC0). No LUT or preset data from these projects is
  included in this repository.
- **Film recipes:** the Fuji X Weekly community recipes and published Kodak Gold descriptions used for KODAK GOLD.
- **Fonts** rendered into the frame pieces: Inter (Rasmus Andersson), Liberation Sans, Fira Sans and DejaVu Sans —
  all under the SIL Open Font License or compatible free licenses.

See [`NOTICE`](NOTICE) for the license details of third-party material.

---

## License

The code, documentation and patch contents written for this project are released under the
[Apache License 2.0](LICENSE). Third-party projects keep their own licenses (see `NOTICE`). The official
firmware is © OM Digital Solutions / Olympus and is not distributed here.

---

## Support the project

This mod is free, and it will stay free. It took weeks of reverse engineering and a lot of test flashes on a real
camera, and every new effect or film look means more risky experiments on actual hardware.

**Next projects:** the same kind of film-look and effects work for the **Panasonic Lumix GX80** (GX85) and the
**Olympus OM-D E-M10 Mark IV**.

If the project is useful to you and you'd like to help it continue (and reach those cameras), a donation goes
directly to:

- **Test hardware and components.** Development boards, sensors, spare cards and batteries, and spare camera
  bodies, so experimental firmware can be tested on dedicated gear without risking the cameras I shoot with every
  day.
- **AI and development tools.** The subscriptions and tools used to analyse the firmware, map the camera's image
  pipeline, and speed up research and testing.

**[Donate via Revolut → revolut.me/eugenpse8z](https://revolut.me/eugenpse8z)**

Donating is entirely optional. Starring the repository, sharing your photos, reporting results from your own
camera, and contributing improvements help just as much. Thank you!
