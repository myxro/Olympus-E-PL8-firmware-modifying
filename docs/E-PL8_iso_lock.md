# E-PL8: lock ISO per art version on the ART dial (2026-11-30) - **p69 WORKS [H]** (p67 wrong prop, p68 one stop low)

Request [user 2026-11-30 20:12]: in the art filters only, force ISO 200 for version I, 400 for II, 800 for III (matching the p66
thumbnails). Tags: [V] verified on the file / emulator, [H] camera, [I] inference.

## Decisions [user, 2026-11-30 20:15]
- KODAK GOLD 200 / 400 / MAX → ISO 200 / 400 / 800. PARTIAL COLOR I-III: not locked. Lock **only with the mode dial on ART**
  (film looks picked from the Picture Mode list in P/A/S/M keep the user's ISO). Mapping: version I 200, II 400, III 800
  (ETERNA blk = "200 blk" → 200).

## Findings [V objdump]
- **Prop getter** 0x55bf8 (d0 = prop id, d1 = index, a0 = 0; ~2300 callers). Prop id low bits: & 7 = size (4 word, 2 half, else
  byte), & 8 = signed. Setter 0x55ccf (d0 = id, a1 = value).
- ~~ISO setting = prop 0x9a9a~~ (wrong, see p67 result: 0x9a9a = ISO-Auto Default, 0x949a = ISO-Auto High Limit). ISO value
  encoding [V, corrected after p68]: 0 = Auto, 1 = High Auto, else **Sv × 256 with ISO = 3.125 · 2^(v/256)** (APEX; debug
  converter 0x3ebb35 labels 1280 "ISO-100", 1536 "ISO-200", 1792 "ISO-400", 2048 "ISO-800", 2304 "ISO-1,600"; still-AE clamp
  0x530e32 min 1280 = LOW, flash code max 3328 = 25600). ISO bracket = props 0x9dd1 / 0x9dea.
  Camera control reads prop 0x9a9a in **exactly two places**:
  - 0x1eee1b: AE mode struct M (fill function 0x1eeb92) +22 "iso_standard" (+20 "iso_limiter" = 0x949a); names from the still-AE
    debug dump 0x53ea37 ("exp_cal_still[mode]"), snapshot hook 0x53e909 called from the still AE 0x530fbf.
  - 0x21eda9: shooting struct (fill 0x21e7a6) +206 → RAM 0x6070167c / the still AE's own struct (+20) via 0x530c89.
- **Shooting mode = prop 0xc011** (u8). P 3, A 4, S 5, M 6 (76 / 77 / 89 / 90 and 193 are P/A/S/M-like variants in the imgpro key
  builder 0x4ace9b). On the ART dial it holds the art mode value of GUI table 0xc9e7a0 ({mode, version setting}): Soft Focus 69,
  Pop Art 70 / 102, Pale&Light 71 / 145, Light Tone 72, Pin Hole 73 / 106 / 108, Grainy 74 / 104, Cross Process 85 / 167,
  Diorama 86 (I and II), Gentle Sepia 91, Dramatic 96 / 165, Key Line 163 / 169, Watercolor 181 / 182, Vintage 194 (I-III),
  Partial Color 196 (I-III). ART BKT's menu value is 3 (= P). Cross-checks: the still-AE program switch 0x530cfc (table
  0x5fbccc, key = mode − 7) maps variants to these base values; the RAW-edit EXIF path 0x3bd4a3 keeps exactly the base set.
- **Art id / version used for the imgpro key** (0x4ace9b, key = 0x01VV00NN): NN = picture info +0x470b = prop 0x9481 (picture
  mode; 6 → prop 0x9d11 = art id), VV = picture info +0x49c9 = **prop 0x44c1[0]** (0 → 1). Prop 0x44c1[k] = version of filter
  k, 0x44d1[k] = its Art Effect (RAW-edit path 0x3bdf0a..).
- The art filter list does not tell the dial apart from the Picture Mode list (both give art id ≥ 100), so the dial test uses
  prop 0xc011.

## Build p67 (on p66) [superseded: wrong prop and values one stop low] - SHA 8beee70ba47722ba28e3aba9b8a4645d4de1e64bef9debe0a5c2ed9f4f874ae9, NOT camera-tested
Builder p67/build_p67.py, edits p67/p67_edits.json; 179 bytes of main (165-byte cave + two 7-byte calls), OSD / COMMON identical
to p66, block checksums OK.
- Cave 1 **0x194ee0..0x194f84** (free run 0x194ed6..0x194fe0, same mapped segment as the working frame-strip code): entered like
  the getter (`call ...,[d2,d3],12`); reads prop 0x9a9a with the caller's registers, then prop 0xc011; if the mode is one of the
  22 ART-dial art modes above (Partial Color 196 excluded) it returns 1024 for Dramatic 96 / 165 (ETERNA, ETERNA blk), else by
  prop 0x44c1[0]: ≤ 1 → 1024, 2 → 1280, ≥ 3 → 1536; otherwise the user's value. Ends `ret [d2,d3],12`.
- 0x1eee1b and 0x21eda9: `call 0x55bf8` → `call 0x194ee0` (same register list / frame).
- Emulator test emu/t_iso.mjs (prop getter stubbed, both real call sites run): 26 cases - P / M / ART BKT / movie (78) /
  Partial Color keep the user's ISO; every art version gives 1024 / 1280 / 1536 as planned; d2 / d3 / sp restored; p66 unchanged.
- Expected limits [I]: the on-screen ISO indicator is drawn by the GUI from its own copy of the setting, so it may still show the
  user's ISO (the shot's EXIF should show the locked value). ART BKT (dial on ART, P program) is not locked.
- Test plan: (1) dial on ART, ISO set to AUTO, PROVIA I → shoot → EXIF ISO 200; (2) PROVIA II → 400; PRO Neg Std III → 800;
  ETERNA blk → 200; KODAK GOLD MAX → 800; PARTIAL COLOR → still AUTO; (3) dial on P with an art picture mode → user's ISO;
  (4) change ISO on the ART dial to 1600 → still the locked value. Watch live-view brightness at ISO 800 outdoors (shutter limit
  1/4000 may blink).
- Recovery if the camera hangs or loops: battery out, dial to P, reflash p66 (or the stock restore card).

## p67 RESULT [H, 2026-11-30 20:57] - no lock
- User: Auto shows ISO 1600 everywhere (evening, indoors), a manual ISO is used as set. Cause [V]: **prop 0x9a9a is not the ISO
  setting.** The GUI settings table **0x34dfb0** (869 × {u16 prop, u16 index}; entry k = GUI setting k) gives GUI setting 6 (the
  ISO setting used by SCP change_mode_iso 0x9938bd) = **prop 0x810a**; setting 112 = 0x949a, 172 = 0x9a9a, 174 = 0x9aba sit with the
  custom-menu ISO-Auto Set items → 0x949a = ISO-Auto High Limit, **0x9a9a = ISO-Auto Default** (the AE's "iso_limiter" /
  "iso_standard"). Same table: setting 24 = 0xc011 (shooting mode), 111 = 0x9481 (picture mode), 211 = 0x9d11, **362 = 0x44c1[0]**,
  363-369 / 468 / 595 / 658 / 660 = 0x44c1[1..11] = version of Pop Art, Grainy, Pin Hole, Pale&Light, Cross Process, Dramatic,
  Key Line, Watercolor, Diorama, Vintage, Partial Color (= the art menu's filter codes 363001.. etc.).
- Prop 0x810a reads in camera control: accessor 0x1f01c8 (used by the AE input fills 0x1ee20c → +36 and 0x1eef1f), shot info
  0x21a33c (+0x46e8; 0 → 1280), shooting struct 0x21e84e (+20), 0x4af06b, 0x53d651 (+36), and **0x212146 = settings backup**
  (save / restore of ISO and EV via setter 0x55ccf at 0x212208 - must not be hooked, it would store the forced value).

## Build p68 (on p66, replaces p67) [superseded: values one stop low] - SHA c25690768cacbaef83dd0cf553f486e20e2aa77e5071901d4ab0716cf2c63187, NOT camera-tested
Builder p68/build_p68.py. Same 165-byte cave at 0x194ee0 (generic wrapper: reads the prop the caller asked for, same art test),
now called from 0x1f01d1, 0x21a33c, 0x21e84e, 0x4af06b, 0x53d651; 0x1eee1b / 0x21eda9 (ISO-Auto Default) stay stock; 0x212146
untouched. 177 bytes of main; OSD / COMMON identical to p66; checksums OK. Emulator emu/t_iso68.mjs: 26 cases × 5 sites agree,
d2 / d3 / sp restored, backup read returns the user's value. Still unverified on the camera: that prop 0xc011 holds the ART-dial
values listed above (if p68 does not lock either, that is the next suspect).

## p68 RESULT [H, 2026-11-30 21:11] - lock active, value wrong
- User: manual ISO 1600 and 800 on the ART dial → photo info "ISO LOW". So the hook fires and the ART-dial detection works; the
  written 1024 is ISO 50 (displayed as LOW): my value table was one stop low.

## Build p69 (on p66, replaces p68) - SHA 0e2f9bfc1b0901adb47dc81afa0bd7862e34d762d13fb874edc024676aae512b 
p69/build_p69.py = p68 with 1536 (200) / 1792 (400) / 2048 (800). Same cave and sites; checksums OK; emulator t_iso69.mjs passes.
- **p69 RESULT [H, 2026-11-30 21:19]: "That worked great"** - the ISO lock works on the camera. p69 = current build (p66 + ISO lock).

## Dead ends
- g_drive_iso (RAM 0x60742874, set at 0x3e2f.. from an ISO number by a debug command) is only read back for its own print.
- The STB (flash) exposure struct dump 0x28431a ("expose->mode_iso", +20) is a strobe-module input, not where the setting enters.
- Searching the {setting, value} rule records for ISO values found only round-number coincidences.
