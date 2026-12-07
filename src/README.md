# Sources

- `frame/` - the frame / effect engine that runs inside the camera: MN10300 (AM33) assembly `fx.s`, linker script `fx.ld`
  (runtime addresses of the code caves; base `0x7d971020`), and the Python generators for the JPEG pieces it draws
  (`pieces.py` glyphs, holes, frames and film names; `leak.py` light leaks and expired-film fog; `hal.py` halation sprites),
  plus `build_frames.py`, which assembles the code, encodes the pieces and patches both blocks. `*.inc` are generated tables.
- `builder/build_p131.py` - the release builder. It starts from the earlier image p74 and adds every later step (menus,
  value lists, icons, names in all languages, strip carousel, frame engine). It is published as used: it expects the
  development workspace (earlier build images, icon generators, fonts) and documents the exact steps rather than offering a
  one-command build. To get the release image, apply `patch/epl8_p131.epl8patch` with `tools/epl8_delta.py`.

Requirements to assemble: GNU binutils 2.45 configured with `--target=mn10300-elf` (`as`, `ld`, `objcopy`), Python 3 with
Pillow and NumPy, and the fonts Inter, Liberation Sans, Fira Sans and DejaVu Sans.
