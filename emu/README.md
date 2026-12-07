# Emulator tests

The tests run the camera's own code (the release main block, or a frame-only test image from `src/frame/mk_test.py`) on
the MN10300 / AM33 CPU core of [om-emu](https://flatpanda.github.io/om-emu/) (MIT, not included - clone it and point the
`CORE` path in `harness.mjs` / the tests at its `emu/src/core/`). Hardware-facing firmware calls (JPEG loader / decoder,
DMA fills, frame-cache builder, task delay) are stubbed and logged; picture-size, buffer-size and pair-lookup code runs for
real.

| Test | Covers |
|---|---|
| `t_frame45.mjs` | routing, every frame design on photos (5 aspect ratios) and live view, paper / olive recolouring, decode retries |
| `t_strip122.mjs` | the 13-item effect strip carousel, icons and name labels |
| `t_name45.mjs` | film names on Film Edge / Polaroid |
| `t_prow45.mjs` | every piece table row against the stored pieces |
| `t_hal45.mjs` | Halation stamps (needs a reduced test photo, not included) |

Run with `MAIN=/path/to/main.bin node t_frame45.mjs` (the decoded main block, e.g. from `toolkit/epl8_unpack.py unpack`).
