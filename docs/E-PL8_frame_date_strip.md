# E-PL8 Frame effect -> info strip / Polaroid frame (item 6) - Polaroid, Quartz Date, Film Edge, Light Leak, Expired Film working (p86); Fisheye removed (p89); Halation v2 (p92, untested)

Tags: [V] verified with a tool on the file, [I] inference, [H] seen on the user's camera.

## User request
Replace the Frame art effect with a white strip at the bottom of the photo: date dd.mm.yyyy on the left; focal
length / f-number / shutter / ISO on the right with "Olympus E-PL8" as plain text under it (no logo).
A computer version (strip added below the photo, from EXIF) was delivered as the artifact page "Photo Info Strip".
**User verdict on p56 [H, 2026-11-27 20:34]: "I think it looks great."**
Name + icon: three options offered (A Info Strip / B Quartz Date / C Data Back); **user chose A** ("Info Strip" + icon
of a photo with a white strip and text lines).
2026-11-30: user asked for a **Polaroid-style frame** (white border all round, thick bottom; reference image with border
≈ 6 % of the width and bottom ≈ 3.7 × the side) for all sizes, with matching menu icons; "the date and all you put
before is great".
2026-12-01: "I love the current polaroid one" - keep it (with its live-view preview) and add a Quartz Date and a Film Edge
(negative rebate), both dd.mm.yyyy without the hour, on the two Blur effects, in every art mode, with new icons; names
Polaroid / Quartz Date / Film Edge. User then chose the **mock-up B / C styles** of frame2/frame_options.jpg ("like the fonts
and style of them") over the dot-matrix version.

## How Frame works [V + H]
- Still post-step chooser 0x454a12 returns ONE effect handler per job (Pin Hole 0x400, Frame 0x8000, White Edge 0x2000,
  0x10000, 0x20000, grain 0x40000, 0x1800). Frame handler 0x454572 = job stage 0x300, copies two 64-byte descriptors.
- Frame data cache: 4 entries x 180 B at 0xa0abd278, builder 0x4618ee (lock 0x461e93 / unlock 0x461eb0, key compare
  0x46203c), creator 0x462f5b. Entry +0 = 6-byte key {u16 size code, u8, u8, u8}. Entry +8 = colour picture descriptor
  (format 0x3a2, YCbCr 4:2:2, filled white 0x80ff80ff, then JPEG decoded in), entry +0x5c = 8-bit mask descriptor
  (format 0x3a4, filled 0, JPEG decoded in).
  Descriptor: +0 buffer, +8 format, +10 aligned height, +12 / +14 BUFFER W / H, +16 / +18 = JPEG W / H only while
  decoding; **after decoding 0x462f5b overwrites +16 / +18 with the buffer size** (0x4630af).
- **Buffer vs picture [H + V]:** for every 4608-wide still mode the buffer is 4608x3456; 3:2 (4608x3072), 16:9
  (4608x2592), 1:1 (3456x3456) and 3:4 (2592x3456) pictures sit centred in it. Picture size = 0x450688(a0 = &W,
  a1 = &H, d0 = key u16, d1 = key+2, stack = key+3, key+4), call [d2,d3,a2,a3],24 - the same call the creator makes at
  0x462f8e. Buffer size = 0x45059d.
- Callers of the builder: 0x452363 (still job setup 0x4522ed, only when flag 0x8000) and 0x44ec57 (pre-build at mode change).
- Mask JPEGs: 0x106 res0 (COMMON id 0x8001) entries 1-26 = 13 pairs (odd = colour, even = mask) for 4608x3072,
  2592x3456, 4608x3456, 3456x3456, 4608x2592, 640x480, 1280x720, 1920x1080, 1024x688, 576x768, 1024x768, 768x768,
  1024x576. Pair ids per size from table 0x5cc704 via 0x4620f1. Each entry = 0x40-byte header + baseline JFIF,
  q100 (all-1 DQT), 4:2:2, standard Huffman tables. Entry lookup = base + 16 x id, no bounds check. **The directory
  only has room for ids 0..61** (0x400..0x7e0; ids 62+ overlap the noise table of entry 0), so free ids are 40..61
  (p56 uses 40..59). Free data space: res0 tail 0x4303dc00 .. 0x430fffc0. Mask JPEGs must fit their entry: keep
  edges on 8-px block boundaries (the 1024x576 mask overflowed with an unaligned border).
- **p52 test [H]:** result = photo x m + colour x (1 - m), m = mask/255 (255 = photo, 0 = colour picture, 128 = 50 %),
  upright, live view behaves the same. So Frame can paint any colours and text. The photo is covered, not shrunk.
- JPEG decode into a descriptor 0x46243a(a0 = shot ctx, a1 = source desc, d1 = dest desc, d0 = 0xf006) places the
  picture at x = (dest+12 - dest+16)/2, y = (dest+14 - dest+18)/2. Source load 0x46237f(a0 = ctx, a1 = 84-byte desc,
  d0 = entry id, d1 = W, stack = H); free 0x44b135(a0 = ctx, a1 = desc). **Works at any 16-px offset [H].**
- Current date: 0x14098d(a0 = buffer) -> u16 year, u8 month, u8 day, u8 h, u8 min, u8 s (call [],4).
- **Shooting values [V + H]:** the Frame hook's ctx is the imgpro request built at 0x4a9eba: ctx+0 callback 0x4ab498,
  **ctx+4 = record context R**, ctx+12 = effect flags, ctx+16.. key fields. R+120 = module id, **R+124 = picture info P**
  (work area of module slot table 0x60704214, getter 0x212be4). P holds the EXIF block: +0x934 ExposureTime
  (u32 num, den), +0x95c FNumber, +0x954 FocalLength, +0x966 ISO u16 (tag table 0x5e6bb0); internal values
  +0x476c Tv, +0x4776 Av, +0x4738 Sv; EXIF fill 0x4c5b32 (converters 0x53a539 / 0x53a594 / 0x54c4a3).
  **Confirmed [H, p56]: these EXIF fields are already filled when the Frame job runs.**
- Code caves: main 0x194c14..0x194fe0 and 0x37cd30..0x37cfe0 (0xFF padding at the ends of mapped segments
  0x7da70000..0x7db06000 and 0x7db50000..0x7dcee000, segment table at main 0x59d4). Padding after a segment end is
  probably unmapped - not used. p56 uses 0x194c20..0x194eda and 0x37cd40..0x37ce8c. More free tails inside segments
  (used by p75): seg2 0x623478..0x6237e0, seg3 0xd2006c..0xd207e0, seg4 0xe9cc62..0xe9cfe0.

## Name and icons of the Frame effect [V]
- Strings (same index in all 34 tables): **767** 'Frame Effect' (EN res 8) / 'Efect Rama' (RO res 26), **2139**
  '@A094@Frame Effect'. Other strings containing "frame" (400, 401, 696, 739, 740, 742, 839, 1175, 1176, 1202, 1384,
  1479, 1499, 1538-1542, 1610, 1641, 1897, 2167 'Fun Frames', 2250, 2317, 2318, 2416, 2508) are about picture frames /
  frame rate - not this effect. Blur effects: 1266 / 2147 (@A096@) Top and Bottom, 1265 / 2148 (@A097@) Left and Right;
  Shade 1165 / 1166, 2149 / 2150.
- Icons (OSD palette 10): **825** 64x48 selected (yellow-green gradient tile, indices 82-96 by row, black 16,
  AA 85; extent 1495 B), **832** 50x38 not selected (white tile 4, black 16, AA 5; extent 879 B), **1742**
  64x48 info icon (black tile with the same white 42x34 inner tile as 832, offset +7,+5; extent 1275 B).
  Search over all 3570 OSD bitmaps (any palette index, scales 0.65-1.5) finds the frame glyph only in 825 / 832 / 1742.
  Effect icon set: 821-827 selected, 828-833 not selected, 1737-1743 info (1737 Star Light, 1740 White Edge,
  1741 Soft Focus, 1742 Frame, 1743 Pin Hole).
- **[H p57]: replacing them changed nothing visible in any menu** -> the art menu draws the effect icons with the C3D
  task from **COMMON 6** (see E-PL8_art_thumbnails.md): sheet 1 (56x48) 29 / 77 Off, 30 Soft Focus, 31 Pin Hole, 32 White
  Edge, 33 Frame, 34 Star, 35 Blur T&B, 36 Blur L&R, 37 / 38 Shade (white 29-38, lime 77-86); sheet 2 (80x64) white
  137-146, lime 157-166 in the same order.
- Icon drawing: workspace fx/icons.py make('strip' | 'polaroid'); p75 menu icons icons75/eff.py.

## Builds
- **p53** (on p44): masks colour = white, mask = 255 above the strip / 0 in it; strip top for still sizes =
  (H - (H/8 - H/64)) & ~15 (3456 -> 3072, 3072 -> 2736, 2592 -> 2304); live-view / movie sizes ~11.1 %.
  Glyphs Inter Regular 72 px grey, entries 40-50. Hook at 0x452363 -> cave. **Result [H]:** 4:3 perfect;
  3:2 / 16:9 date misplaced (buffer height used).
- **p54**: used desc +16/+18 as picture size -> **no change [H]**.
- **p55**: picture size from 0x450688; centring offsets added. SHA 014a95af...c6f94fc.
  **Result [H]:** 4:3, 3:2, 16:9, 1:1 and 3:4 all correct (strip + date inside it, no crash).
- **p56** (on p44, replaces p55's code): right block = settings line + "Olympus E-PL8" + thin divider, laid out
  like the computer page (block right-aligned at the same margin as the date, lines left-aligned in the block).
  20 glyph ids (40-59; id 16 = space, no entry): shared digits 0-9 and '.' (Inter SemiBold 66, #2b2b2b, 48x64 / 16x64 -
  the date uses these too, because only 22 free ids exist), 'mm' 128, 'f/' 64, '/' 32, 's' 48, 'ISO' 128,
  model line 352x64 (Inter Medium 42, #555), blank 1600x128 (clears the right area each shot), divider 16x128.
  Code: cave 1 = W (hook, frame 136) + G (draw one glyph, frame 144) + width/height tables (698 B);
  cave 2 = T (P -> token list, frame 24) + N (number -> digit tokens, frame 24) (332 B). Formats: mm = round(num/den);
  f = one decimal (dropped if .0); shutter = "1/" round(den/num) if that is >= 2, else seconds with one decimal; ISO
  as stored; fields with num or den 0 are skipped. Builder p56/build_p56.py + stripcode.py, layout emulator
  p56/sim_p56.py. SHA bf424939f118814d5d8520907953edb288e8e2fd827e17b7824fed4a1bae1830.
  **Result [H]:** 3:4, 1:1, 3:2, 16:9 and 4:3 all show "27.11.2026" and "14mm f/3.5 1/15s ISO 1600" / "Olympus E-PL8",
  no crash.
- **p57** (on p56, OSD only): strings 767 / 2139 -> "Info Strip" (prefix @A094@ kept) in all tables except
  CJK / Thai; Russian needed 2 bytes (trailing spaces in 775-778 removed). Bitmaps 825, 832, 1742 = icon A.
  SHA a7257672034d6f7735c397de4014c46c0051e46711ac499212f08f914bdccd76. **Result [H, 2026-11-30]:** flashed fine,
  the strip / date "great"; menu icons stayed stock (see above).
- **p58** (on p57): Polaroid masks (window inside a white border on all four sides) and cave-code geometry bottom
  strip = H/8 + H/32 (was H/8 - H/64), side margin = (5·strip/16) & ~31 (was 7/16) so the date and the settings block
  line up with the window edges: 3:2 border 128 / bottom 480, 4:3 · 1:1 · 3:4 160 / 544, 16:9 128 / 416; live-view
  masks 8-px aligned. Only 3 instructions differ in cave 1 [V objdump]. Icons 825 / 832 / 1742 redrawn as Polaroid
  (expected to stay invisible). Bundled with calibration round 1 (E-PL8_calibration.md).
  SHA 240adde60c1b3612d96d13771c833b5bf81dd972a1a7f58a81af8c59e248d20d. Builder p58/build_p58.py, frame.py,
  stripcode58.py; preview p58/sim58.py. **Result [H, 2026-12-01]: user loves the Polaroid - keeper.**
- Risk: code runs only on a shot with the Frame effect on; a fault would show at the shutter press. Recovery: p57.
- Possible next: paper tint (off-white), time of day, date in live view.

## p75 - Quartz Date + Film Edge (2026-12-01) - SHA 737e7b4c4f5b93ca4065ee28e4627e1805dcb31f41a0a2fca3aefb13d5fd8d18
**Result [H, 2026-12-01 18:54]:** icons fine, Polaroid works, **Quartz / Film do nothing** and are **missing from some
filters**; user also wants them in live view like Polaroid. Causes [V]: job type 2 = movie (size table 0x4498cf: type 1
1824x1024, type 2 1920x1080), photos and live view are type 0, so the `type == 2` tests never matched; the per-filter
setting value lists (below) were not extended, only the menus. The p75 2D rect fill call was also wrong (d1 = 0 makes
0x44da20 a plain linear fill of whole columns; the stock caller 0x44beda passes d1 = 1) - it never ran.
User choice (2026-12-01): keep Polaroid (with its live-view preview); add **Quartz Date** (mock-up B: orange seven-segment
glow digits, dd.mm.yyyy) on Blur Top & Bottom and **Film Edge** (mock-up C: rebate, sprocket holes, amber mono text, date
without the hour) on Blur Left & Right; all filters offer the three; names Polaroid / Quartz Date / Film Edge; new menu icons.
Builder p75/build_p75.py (on p74); code frame3/fx.s (GNU as / ld for mn10300 built from binutils 2.45 in bu/build2,
linker script frame3/fx.ld at runtime addresses); pieces frame3/pieces.py; icons icons75/eff.py.
- **Stills only [V emu]:** route builder stub 0x450527 -> RT: job type (ctx+25) == 2 and flags (ctx+16) & 0x300 ->
  flags = flags & ~0x300 | 0x8000, then 0x45138f. The route (post-step chooser 0x454a12) is decided here, before the setup
  0x4522ed builds the frame cache, so the Frame handler runs exactly as for Polaroid. Live view keeps 0x100/0x200 (identity).
- **W0** at hook 0x452363 (frame 144): still keys get byte 5 = design (0 Polaroid, 0xA2 Quartz from P+0x49c6, 0xA3 Film from
  P+0x49c5); Polaroid / live view -> old W unchanged. Quartz / Film: builder 0x4618ee (creates the Polaroid pictures),
  picture size 0x450688, date 0x14098d, then QZ / FE repaint. Key compare 0x46203c patched at 0x46204e -> CMP5: byte 4, and
  byte 5 only when byte 2 == 2, so the three designs never share a cache entry (LV keys compare as stock).
- **Unlimited pieces through res0 id 60 [V]:** the loader reads entry {addr, size} from RAM: dir = [0xa0ab2a78 + 4 * bank],
  bank = byte (0x6048b138) (group 0 = id 0x8001), entry = dir + 16 * id; dir = 32 + a fixed 1040-B buffer copied at boot
  (0x26d50c). GL writes {addr, size} of the wanted piece into entry 60, F_LOAD(60) / F_DEC(0xf006) / F_FREE like G, then
  zeroes it. 47 pieces (Quartz 11 mask + 11 colour 144x256 / 64x256; Film 18 mono glyphs 48x80, hole 96x96, 4 corners 48x48)
  stored after entry 59 in res0 (287 KB, 0x40 header + q100 4:2:2 JPEG, markers = glyph 40). Piece table PTAB in seg3.
- **Rect fill [V code, H pending]:** stock 2D fill 0x44da20(a0 = line desc, d0 = 32-bit value, d1 = 0), desc {0 buf,
  8 770, 10 line length, 12 extent in line, 14 lines, 16 offset in line, 18 first line}. Frame buffers are column-major
  (line = column, length = desc+10 = aligned height; 0x44c33f swaps +12/+14 into this form; 0x44cdec builds the same from a
  picture desc). The 8-bit mask is described as 16-bit with half line length / offsets. Memory-safe by construction
  (range = lines x .. x+w of the buffer). Film: mask filled 255, then 4 rects of 0 (bands 288, sides 96), so a failing
  rect fill leaves the plain photo.
- Quartz: mask filled 255, 10 cells at x = (W - W/20 - 1264) & ~15, y = (H - H/16 - 224) & ~15 (mask piece + colour piece
  per character). Film: colour filled YUYV 0x81107f10 (18,16,15); holes n = (W-160)/208 + 1, centred, at y 64 and H-160;
  "▶ dd.mm.yyyy" at (192,192); frame number N (1-36, counter = byte at entry 61 + 8 of the same RAM directory) right-aligned
  at W-192 top, "NA ▶" bottom; settings from the strip's token writer T (0x37cd40) expanded to mono glyphs at (192, H-272).
- Emulator (emu/t_frame.mjs, stubs for the hardware calls) + frame3/sim_emu.py rebuild the pictures from the logged
  fills / rects / decodes: 4:3, 16:9, 3:4 correct; route and compare cases correct. Calls: frame = 4 x regs + 4 + locals.
- Menus: per-filter effect lists for ART2, 5, 6, 7, 11, 12 rebuilt in seg3 (canonical order Off, Soft, Pin Hole, White
  Edge, Frame, Star, Quartz, Film [, Shade]); descriptors 0xcdac98 + 16k count / pointer (= list + 4) updated.
- Names: 767 / 2139 Polaroid, 1266 / 2147 Quartz Date, 1265 / 2148 Film Edge (symbol prefixes kept), all tables except
  CJK / Thai. Icons: C3D COMMON 6 sheet 1 cells 33 / 35 / 36 (white 56x48) and 81 / 83 / 84 (lime), sheet 2 cells
  141 / 143 / 144 (white 80x64) and 161 / 163 / 164 (lime) - stock Star tile with a new interior (Polaroid card, 7-seg
  "01.12" / "12" on a dark photo, film strip). Effect icon order 29/77 Off, 30 Soft, 31 Pin Hole, 32 White Edge, 33 Frame,
  34 Star, 35 Blur TB, 36 Blur LR, 37 / 38 Shade (sheet 2: 137-146 white, 157-166 lime).
- Recovery: battery out, mode dial P, reflash p74.

## p76 - Quartz Date + Film Edge on photos and in live view (2026-12-01) - SHA c37a1f53431aa3e70f8e2c6768d4704cdea66cda4fed0171954c8a1fd5a9bf5e
**Result [H, 2026-12-01 19:49]:** "the frame and date appear on every filter, and work on every size" (photos OK); **live view shows the
Polaroid border** for Quartz Date / Film Edge. Cause [V]: live-view requests are built by 0x49e768 (callers 0x496981, 0x4976b9;
callback 0x7de0ac2a; request +4 = a context from 0x49ef21, not the record context), so W0's P = (124, (4, req)) is not the picture
info there and read as "no design" -> old W -> Polaroid; the flags (from that builder's own picture info) still had 0x100/0x200, so RT
turned the route into Frame. Photo requests come from 0x4a9eba (callback 0x7de1c4b8, +4 = record context). Jobs: 0x44e1c3 allocates
a 14644-B job per request, runs prepare (RT) and execute (hook) back to back, job cleanup 0x452624 releases the frame entry.
Builder p76/build_p76.py (on p74); code frame4/fx.s + fx.ld; pieces frame4/pieces.py; emulator emu/t_frame4.mjs +
frame4/sim_emu.py (previews /path/to/workspace/p76_frames_preview.jpg). Icons and names as p75 (OSD block and icon sheets
byte-identical to p75).
- **Sizes [V emu, real code 0x450688 / 0x45059d / 0x4620f1]:** photos (key code 0, b4 = aspect) buffer 4608x3456,
  pictures 4608x3456 / x3072 / x2592, 3456 / 2592 x3456. Live view: the session pre-build key {code, 0, 0, b4} has byte 3 = 0
  -> buffer **640x480**, pictures 640x480, 640x426 (y 27), 640x360, 480x480 (x 80), 360x480 (x 140); byte 3 = 3 would give
  the 1024 class. Pair lookup out: +0/+2 picture, +4/+6 JPEG, +8/+10 ids (LV 4:3 = ids 21/22, JPEG 1024x768): **the decoder
  scales the JPEG to the destination rect** (+16/+18) and the stock creator decodes at odd offsets (y 27, x 140) in live view.
- **Route [V emu]:** RT at 0x450527 converts 0x300 -> 0x8000 for job type 0 (photos + live view); movie (1, 2) unchanged.
- **W0** (hook 0x452363, frame 160): design from P = (124, (4, req)) for every job. Design 0 -> key byte 5 = 0, old W, and if
  entry byte 6 != 0 -> RESTORE (pair lookup, white fill + colour JPEG, 0 fill + mask JPEG, exactly the creator's calls
  [V emu: identical F_FILL / F_LOAD / F_DEC parameters to 0x462f5b for all live-view sizes]) and byte 6 = 0. Designs 2 / 3:
  picture size 0x450688 from the key before the builder; photo = width >= 2000 -> key byte 5 = 0xA0 | design (own entry,
  repainted every shot); else live view -> byte 5 = 0, shared pre-built entry, repainted only when entry byte 6 (zeroed
  padding of the 180-B entry) != design, then byte 6 = design. Picture offset in the buffer rounded down to 8, effective
  picture = buffer - 2 x offset. Geometry rows GEO_ST / GEO_LV in seg3.
- **Pre-build 0x44ec57** -> PB: clears key byte 5 (stack garbage in stock), tail-jumps to the builder (same frame) [V emu].
  **CMP5** (0x46204e): byte 4, then byte 5 normalised (0xA2 / 0xA3 kept, anything else = 0). 0x46203c has no other caller.
- **Mask bands without 2D DMA:** mask filled 255, then all-zero mask tiles decoded side by side (last tile moved back to end at
  the edge): photo band tile 2304x288, side tile 96x864; live-view band 640x40, side 16x352. Bands span the whole buffer width,
  sides the whole buffer height. Every decode is bounds-checked against the buffer (GL).
- Pieces: 2 sets of 49 (photo set 0-48 as p75 + 2 tiles; live-view set 49-97): live-view Quartz digits 16x32 (h 22),
  dot advance 8; film glyphs 16x16 cells with advance 8 (right half background, next piece overlaps), mono 12 px; holes
  16x16 pitch 32 at y 8 / H-24; corners 16 (r 6); band 40, side 16, text x 32, top y 24, bottom y H-40; Quartz x =
  (W - W/20 - 144) & ~15, y = (H - H/16 - 28) & ~15. Live view shows the next frame number, no settings line.
  PTAB rows 8 B {u32 addr, u16 size/512, u8 w/16, u8 h/8 | kind << 7}. 98 pieces = 374 KB in res0 (to 0x430aa200).
- **Menus (all 14 filters offer Polaroid, Quartz, Film) [V]:** effect menu descriptors: ART5 -> stock list of ART8, ART6 / 7
  -> ART4's, ART11 -> ART14's, ART12 -> ART9's, ART2 -> new list [0,4,3,5,6,7] in seg3. **Setting value lists** (20-B entries
  {u32 ptr to u8 values, 0, u16 count, 1, 0x100, prop id} at 0x33c810 + 20k for 0x800173..0x80017c, 0x33c8d8 0x8001d3,
  0x33c8ec 0x800195, 0x33d3dc 0x800295, 0x33d3f0 0x800296; the menu only offers listed values): 0x800174 -> array 0x33a14f,
  0x800175 / 0x80017c -> 0x33a15c, 0x8001d3 -> 0x33a130, 0x800195 -> 0x33a148, 0x800177 -> new [0,4,3,5,6,7]. After the
  patch the 14 menus and the 14 value lists hold the same value sets (asserted).
- Caves used: seg2 692 / 872 B, seg4 632 / 894 B, seg3 1572 B + 78 B menu data / 1908 B.
- Emulator [V]: 5 photo aspects x 2 designs, 5 live-view aspects + 1024 class through the sequence Quartz, Quartz (no
  repaint), Film, Film (no repaint), Polaroid (restore), Polaroid, Film; movie 1920x1080; no-entry case; route, compare and
  pre-build cases; every decode checked for piece size, kind, 8-px alignment and buffer bounds.
- Not covered: movie recording (type 1 / 2 jobs keep the blur bits as stock).
- Recovery: battery out, mode dial P, reflash p74.

## p77 - live view shows Quartz Date / Film Edge (2026-12-01) - SHA c830c54b44e93412a44abd0cfce4da6901a44a86811a74b4101e3b1146e25af8
**Result [H, 2026-12-01 22:40]: "That worked great"** - photos PC010001 (Quartz Date, 4:3) and PC010002 (Film Edge: date, frame no. 1 /
"1A", settings "14mm f/3.5 1/3s ISO 200") correct; live view now shows both designs. Keeper.
Builder p77/build_p77.py (= p76 builder on frame5/); code frame5/fx.s; emulator emu/t_frame5.mjs + frame5/sim_emu.py; preview
/path/to/workspace/p77_liveview_preview.jpg. Menus, value lists, names and icons as p76 (OSD and icon sheets identical).
- **Design records [V emu]:** RT first calls REC(job): forgets the job's old record, then for a type-0 job with 0x100 / 0x200 stores
  job | 2 (Quartz) or job | 3 (Film) in a 3-word ring = unused words 0, 1, 3 of res0 RAM directory entry 61 (dir+976, +980, +988; the
  frame counter byte stays at dir+984). W0 calls LOOK(req - 4) (record used up); without a record it reads P only when request +0 is
  the photo builder's callback 0x7de1c4b8; otherwise design 0. The FE settings line has the same guard. Tested: photo / live-view
  requests with and without a record (live-view +4 unmapped in the emulator = never read), stale record dropped, two interleaved jobs,
  movie job (no record).
- **Live-view Film Edge** (picture <= 640 wide): one static frame pair per stock pair (colour id 17 / 19 / 21 / 23 / 25 = 3:2 / 3:4 / 4:3 /
  1:1 / 16:9, JPEG 1024x688 / 576x768 / 1024x768 / 768x768 / 1024x576 = the pair lookup's JPEG size) decoded scaled into the real
  picture rect exactly like the stock Polaroid pair (pieces 98-107), then the date and frame number glyphs: 17 decodes instead of 63.
  The 1024 class (byte 3 = 3) keeps the piece path. Offsets of the picture now rounded to even (stock decodes at y 27 / x 140 in live view).
- Pieces 108 = 695 KB in res0 (to 0x430f8800 of 0x430fffc0). Caves: seg2 779 / 872, seg4 778 / 894 (RESTORE moved there), seg3 1696 +
  78 menu data / 1908, **seg5 tail 0xfd1714 197 / 204 B (LVF, GLP; first use of this tail)**.
- Recovery: battery out, mode dial P, reflash p74 (or p76).

## p78 - Polaroid live-view text + Light Leak (2026-12-01) - SHA c6be4d78536a547c96ac0d3627fc05ddc52735d5e7ba117265193377c25eeba3
**Result [H, 2026-12-01 23:47]: broken** - Light Leak showed nothing; live-view Polaroid showed the frame but no text, and Polaroid
photos had no frame at all; Quartz Date showed nothing (live view and photos); Film Edge crashed the camera (reboot). Cause [V]: p78 put
the piece table PTAB in the COMMON block (0x430fda00) and HCHK read COMMON directly. **The COMMON block is not in CPU memory**: the
resource loader reads it with sector reads (0x26d6b6 -> 0x26df4a aligns the address to 512 / 1024 B and calls the storage read 0x528d8
with mode 0x101); its addresses are storage addresses, valid only as loader records. So every row was garbage: Quartz / text decodes
failed the bounds checks (nothing drawn, mask = all photo), Film's tile loop got garbage sizes (crash), HCHK always failed (no leak).
The emulator had mapped COMMON as RAM, so it could not see this. Polaroid photos without a frame [I]: either the guessed White Edge
byte P+0x49c3 (= setting 0x6a01, see p79) or a 0x2000 bit on Frame jobs made them design 5. Builder p78/build_p78.py (= p77 builder on frame7/, icons icons78/eff78.py); code frame7/fx.s + fx.ld; pieces
frame7/pieces.py + leak.py; emulator emu/t_frame7.mjs (MAIN= / COM= the built p78 payloads) + frame7/sim_emu.py; preview
/path/to/workspace/p78_preview.jpg. Main changes only at the patch sites, the 7 caves, the menu table and the value lists (asserted); COMMON
changes only in res0 pieces + PTAB, the two icon sheets and the group 4 / 5 tails (asserted). All 158 pieces read back from the built
image (header, JPEG decode, size, table row).
- **Polaroid live-view text [V emu]:** NOTE (0x194f88) replaces the call at 0x49e91a (the live-view builder's submit 0x44e1c3): it stores
  a2 = that builder's picture info P' (same layout as P) in dir+988, then jumps to the real submit with a0 / d0 restored. PLV (0xe9ceee,
  after the Polaroid path in W0; job type 0, picture <= 1024 wide): date + T tokens from P', checksum CSUM; redraws only when entry byte 6
  != 4 or byte 7 != checksum, else nothing. PLD (0xd20326) lays out as the photo strip: strip = 5H/32, margin = 11 strip/32, date left,
  settings block right with divider and "Olympus E-PL8" (pieces 108-125: Inter SemiBold 12 px #2b2b2b digits / units, model line Inter
  Medium 9 px #555, divider #bbb; proportional advances LPADV, TXP). RESTORE runs for entry byte 6 in {2, 3, 5}, not 4. Without P' only
  the date and the model line are drawn. **Open [?]: whether P' holds the live exposure values or the last shot's.**
- **Light Leak on White Edge [V emu]:** RT route bits 0x2300; REC code 0x2000 -> design 5; W0 falls back to P+0x49c3 for photos. LK
  (0xd203e0): state byte dir+985 (bit 7 seeded from the clock seconds, bits 0-2 = next variant). Photo: draws v, next = (v + 1 + (13 s +
  7 min + v) mod 7) & 7 (never the same twice). Live view: draws the next photo's variant, redraws only when entry byte 6 != 5 or byte 7
  != v. Mask filled 255 (all photo), then the variant's colour + mask pictures decoded scaled into its region (LKTAB in 1/256: L / R 92 of
  W x full H, T / B full W x 102 of H, corners 141 x 154, anchored right / bottom as named). Pieces 126-157: photo set 126-141 (max
  1664x3456 / 4608x1384 / 2544x2080), live-view set 142-157 (from 1024x768), JPEG q90 (worst PSNR 51 dB), 3.0 MB **in the zero tails of
  COMMON groups 4 (0x43820a00..) and 5 (0x43a1b600.. to 0x43b1fc00)** - first use of those tails; the piece table PTAB (8-B rows {u16
  offset/512 from PIECE0 0x4304ec00, u16 size/512, u16 w, u16 h | kind << 15}) moved to res0 0x430fda00. HCHK (0xd2052b) checks both
  pictures' record header (byte 8 = 0x20, byte 9 = index) and JPEG SOI before loading; if either is wrong the photo stays plain
  [V emu: corrupted header / JPEG cases]. Name 766 / 2138 "Light Leak"; icons sheet 1 cells 32 / 80, sheet 2 cells 140 / 160 (photo
  tile with a corner glow).
- Caves: seg2 798 / 872, seg4 880 / 894, seg3 1460 + 78 menu data / 1908, seg5 139 / 204, seg6 tail 0x1025704 197 / 220, seg1 tail
  0x37cf54 99 / 140, seg0 tail 0x194f88 23 / 88 (seg0 / seg1 / seg6 tails first used in p78).
- Risks: COMMON tails and q90 leak pictures untested on the camera; NOTE is the first patch in the live-view request path.
- Recovery: battery out, mode dial P, reflash p77.

## p79 - p78 fixed (2026-12-02) - SHA 2a66fc98bbb83622bd726f73d28bd22d6af788eaa988f80c8f65afa73152af48
**Result [H]: pending.** Builder p79/build_p79.py (= p78 builder on frame8/); code frame8/fx.s + fx.ld; emulator emu/t_frame8.mjs
(COMMON no longer mapped: any CPU access to 0x42900000..0x44200000 faults) + frame8/sim_emu.py; emu/t_prow8.mjs drives the real PROW for
all 158 pieces and compares with the placement. Pictures, names, icons, menus as p78 (same COMMON pieces at the same addresses).
- **Piece tables in the main block [V emu]:** PROW(d0 = piece, a3 = DC) -> a2 = DC+124 (new DC_ROW; W0 frame 168) = the 8-B row as before.
  Pieces 0..125 (res0, back to back from PIECE0 0x4304ec00): PTAB 3-B rows {u8 size/512, u8 w/16, u8 h/8 | kind << 7}, offset = sum
  of the sizes before (loop). Leak pieces 126..157: LKP 33 u16 offsets/512 (size = next - this; LK_SPLIT 9 = last picture in the group 4
  tail, own size 290), w / h from LKDIM per variant, kind = bit 0. Only static COMMON addresses left in the code: PIECE0 added to
  offsets for the loader record (GL, GLP). HCHK removed.
- Data spread over the caves: seg3 LKP + PTAB (444 B), seg2 TOKMAP, seg0 GEO_ST / GEO_LV, seg5 LKDIM, seg1 LKTAB, seg6 GEO_LP / LPADV.
  Free after: seg2 4, seg4 22, seg3 136 - 78 menu data, seg5 4, seg6 6, seg1 9, seg0 0 B. **The caves are now full.**
- **White Edge detection:** no picture-info fallback (P+0x49c3 is setting 0x6a01, not known to be White Edge; the picture-info effect
  bytes are filled at 0x21a99f from settings: +0x49bf 0x6201, +0x49c0 0x61c1, +0x49c1 0x61d1, +0x49c2 0x61e1, +0x49c3 0x6a01, +0x49c4
  0x6b11, +0x49c5 0xe891 (Blur L&R), +0x49c6 0xe881 (Blur T&B), +0x49c7 0xee41, +0x49c8 0xee31, +0x49c9 0x44c1). Leak only from the job's
  0x2000 bit (record).
- **Frame (Polaroid) jobs untouched:** RT does not re-route and REC does not record a job that already has 0x8000 [V emu: 0xa000,
  0x8100, 0x8200 unchanged, no record; 0x2000 / 0x2040 -> 0x8000 + leak record].
- Still unverified on the camera: leak pictures read by the loader from the COMMON group 4 / 5 tails; the live-view picture info P'.
- Recovery: battery out, mode dial P, reflash p77.

## p80 - all effects on every filter, Fisheye name / icon (2026-12-02) - SHA c906c77037288228f3bd6790680672bde5e49cca6ca706e5f92a4479bc3ae8e3
p79 result [H, 2026-12-02 00:12]: "It all works how is suppose to" - Polaroid (live-view text + photo frame), Quartz Date, Film Edge,
Light Leak all fine. User then chose: Light Leak keeps its name and icon A (corner glow); Pin Hole -> **"Fisheye"**, icon **B (round
view)**; and (00:20) "make all the filters available for all the art filters".
**Result [H]: pending.** Builder p80/build_p80.py (on frame8, code byte-identical to p79). Icons icons80/eff80.py (+ icons79/opts.py
fish_circle) on sheet 1 cells 31 / 79, sheet 2 cells 139 / 159; options sheet /path/to/workspace/p80_icon_options.jpg. Strings 765 / 2137
"Fisheye" (all name options were checked to fit every table).
- **Every art filter offers every effect** [0 Off, 1 Soft Focus, 2 Fisheye (Pin Hole), 4 Light Leak (White Edge), 3 Polaroid (Frame),
  5 Star Light, 6 Quartz Date, 7 Film Edge, 9 / 8 Shade]: all 14 menu descriptors point to the stock full list of ART13, all 14 setting
  value lists to the stock full array 0x33a536 (prop 0x800295's). No new menu data in seg3 any more.
- Untested combinations: effects a filter never offered in stock (e.g. Soft Focus / Star / Shade on most filters).

## p81 - Fisheye probe (2026-12-02) - SHA e614c7b87c7d02089090df9a71bd48ffb26913e25a60a6abc30bbd20bbb687df
**Result [H, 2026-12-02 17:04]:** all effects are offered in every filter (p80 part OK). **Fisheye: live view unchanged** (shows the stock
Pin Hole vignette only); **photos are written but playback says "picture error"** (only Fisheye shots; which art version was not said).
**CLASSIC CHROME II shows Film Edge in live view with no effect chosen.** PRO Neg. Hi: no fisheye, live view still slow (Watercolor's
stock live-view rule, known). Causes [V]: the CLASSIC CHROME slot is ART7 = stock Diorama (art id 0x6a); its key handler (0x44e403 /
0x44e414, hash 0x5cc09c) sets job flag 0x100 (I) / 0x200 (II) by itself - the same bits as the Blur effects - and the live-view request's
flags are rebuilt only from the picture-info bytes (request zeroed at 0x49e779, master P+0x49bf gates the bytes, so Diorama must set the
effect props too). The photo probe's own c0 / c3 broke the picture; live view does not seem to use O (or the probe never matched there). Builder p81/build_p81.py (= p80 builder on frame9/); code frame9/fx.s (FPH, FLV, FE_GO, FETAB in seg3);
emulator emu/t_fe9.mjs (both patch sites run for real: 14 cases, registers / stack / outputs) + the frame9 copies of the p80 suite.
COMMON byte-identical to p80.
- **Lens distortion correction path [V code]:** lens tables (zoom / focus encoder points) -> interpolator 0x129da5 / 0x129e29 /
  0x129eaa (soft float) -> 7 floats stored by 0x12f031 / 0x12f07e into the picture info: **P+0x1808 c0..c3** ("DistortionCancelCoef",
  default {0, 0, 0, 1.0} set by the init 0x3bd8ae) and **P+0x4d14 e0..e2**; P+0x17be & 7 == 3 = lens has correction. Soft-float
  helpers: 0x1032ba fmul, 0x103295 fadd, 0x10328e fsub (a - b), 0x1032a8 fdiv (a / b), 0x103363 / 0x103305 int -> float [V emu].
  Point mapper 0x129bc7 (used at 0x4b0e1d with centre 2304, 1728): p' = c + (p - c) (1 - e0 q - e1 q^2 - e2 q^3) / c3, q = r^2 /
  (cx^2 + cy^2).
- **Request builders copy the correction into their parameter block O = block + 128 [V code]:** photo 0x4ad6c7 (a0 = record context,
  P = (124, a0); callers 0x4a8db2, 0x4adaa0): O+0..12 = P+0x1808 c0..c3, O+28 = (P+0x17be & 8) >> 3, O+108 = 1 when P+0x17be & 7 == 3;
  O+109 / O+32.. = P+0x181c (6 words, CA?) when P+0x17be & 0x20. Live view 0x49b47e (a3 = P', O zeroed 116 B first): the same.
- **Effect bytes -> job flags [V code, LV builder 0x49e821]:** P+0x49bf = effects on; +0x49c0 bit 0 -> 0x80 (Soft Focus); **+0x49c1 ->
  0x400 (Pin Hole)**; +0x49c2 -> 0x8000 (Frame); **+0x49c3 -> 0x2000 (White Edge)**; +0x49c4 -> 0x40 (Star); +0x49c5 -> 0x200 (Blur L&R);
  +0x49c6 -> 0x100 (Blur T&B); +0x49c8 -> 0x800 / 0x1000 (Shade).
- **Probe:** 0x4ad71e (8 B) -> call FPH; 0x49b4b4 (7 B) -> call FLV (both replay the replaced instructions). When P+0x49bf and
  P+0x49c1 bit 0: O+0 = c0, O+12 = c3, c1 = c2 = 0, O+28 = 0, O+108 = 1. Art version P+0x49c9 <= 1 (I): c0 -0.30, c3 1.30 (centre
  magnified 1.3x, corners fixed, if the hardware maps output -> source like 0x129bc7); II / III: c0 +0.30, c3 1.0 (the other
  direction). The stock Pin Hole vignette (job flag 0x400) still runs.
- Unknown [?]: whether the hardware warp uses this formula / direction, its range (a warp too strong for its window could freeze it),
  whether art filters keep the correction step, whether the PRO Neg Hi filter (stock Pin Hole filter) sets P+0x49c1 too.
- Recovery: battery out, mode dial P, reflash p80.

## p82 - CLASSIC CHROME fix + Fisheye probe 2 (2026-12-02) - SHA c916c954a4e5f70643791c9ceba656cb6729f0218fc416e94e8368fcf7eaac13
**Result [H, 2026-12-02 17:42]:** CLASSIC CHROME I / II normal without effect, and "with filters applied it works great". **Fisheye version
I (lens c0..c2 x -1) works: PC020015 (PRO Neg. Std I, 14 mm, test pictures 9) shows a clear barrel bend** (monitor edges bow out) plus
the Pin Hole vignette. **II / III (x -4): "picture error"** - PC020016 / 17 are 41,984 B = only the APP1 (EXIF, maker note, thumbnail
length 0): the whole development failed. Live view: still no fisheye. Builder p82/build_p82.py (= p81 builder on frame10/); emulator emu/t_frame10.mjs (+ route2: 11 CLASSIC CHROME /
photo / live-view / other cases), emu/t_fe10.mjs (16 cases), t_prow10; COMMON identical to p81.
- **REC returns the code it recorded and RT re-routes only then** (one rule for both). New UEF(job): for photo requests P = (124, req+4),
  for live-view requests P' = dir+988 (NOTE); art id P+0x470b == 0x6a (CLASSIC CHROME / stock Diorama) and code Quartz / Film -> no record,
  stock route (its Diorama passes keep their flags). Light Leak (0x2000) and Polaroid on CLASSIC CHROME unchanged; Quartz Date / Film
  Edge cannot be told apart from its own blur there, so they are not offered in effect on that filter. Other requests: as p81.
- **Fisheye probe 2:** only when the lens correction is already on (O+108 == 1): c0..c2 of the lens x (-1) (version I) or x (-4)
  (II / III) by sign flip / exponent + 2 (zero stays zero); c3, O+28, O+108 unchanged; d1 kept (it may be live at both sites). FPH moved
  to the seg4 cave (jmp FE_GO). Caves now: seg3 4 B, seg4 5 B, seg2 4, seg5 4, seg6 6, seg1 9, seg0 0 free.
- Open [?]: ART6 (PRO Neg. Std, stock Pin Hole filter 0x69) might set P+0x49c1 itself (no room left for a guard): ask the user.
- Recovery: battery out, mode dial P, reflash p80.

## p83 - Fisheye probe 3 + new code cave (2026-12-02) - SHA 4e038f3559ce35a14624d17a0c5363a1165edaa282c1e24702d818f587748ec4
**Result [H, 2026-12-02 18:01]:** only **III works** ("some kind of zoom" = the centre magnified while the corners stay: PC020003, PRO
Neg. Std III, 14 mm, test pictures 10, 4608x3072, clear barrel on the window frames / sill / cabinet); I (x -2, c3 kept) and II
(x -4, c3 x A / A') give "picture error" (41,984-B files, no picture). Live view: still only the Pin Hole vignette. So **c3 divides**
(as in the point mapper) and the picture fails when the corners would sample outside the sensor picture (x -1 is just inside). Builder p83/build_p83.py (= p82 builder on frame11/); emulator emu/t_fe11.mjs (28 cases at both sites with the
firmware's own float helpers + the debug-dump call sites), t_frame11 (output identical to frame10), sim, t_prow11. COMMON identical to p82.
- **New cave .c7 = body of the distortion debug dump 0x12fb8c..0x130a66 (3.8 KB, segment 0)** [V]: only called from 0x12f6f5 / 0x12fa12,
  each guarded by `btst 1,(0x606eb4e8)` (a debug flag), with `call [d2,d3,a2,a3],16`; no other branch / call / pointer into it.
  Entry 0x12fb8c `add -280,sp` -> `ret [d2,d3,a2,a3],16; nop` (.p_dbg), so a set flag just returns [V emu, 6 steps]. The builder checks
  the stock SHA of the whole function first. 3564 B left after probe 3.
- Float helpers [V]: 0x1032ba fmul, 0x103295 fadd, 0x10328e fsub (a - b), 0x1032a8 fdiv (a / b) are 3-instruction wrappers around the
  AM33-2 FPU (`udf` opcodes), called `call ...,[],0`, return by retf (MDR), use only d0 / d1.
- **Probe 3** (all in .c7; FPH / FLV / FE_G2 / SUM3; frame 40 with d1, a1, a0 saved): only when P+0x49bf, P+0x49c1 bit 0 and O+108 == 1.
  A = 1 - (c0 + c1 + c2) of the lens. Art version I: c0..c2 x -2, c3 kept. II: x -4, c3 x A / A' (keeps the corner where the lens puts
  it if c3 multiplies). III: x -4, c3 x A' / A (if c3 divides, as the point mapper 0x129bc7 does). O+28 / O+108 kept. Live view reads
  the effect / version bytes from the request builder's picture info (dir+988) when one is noted (p81 / p82 used the copy's own a3).
- Recovery: battery out, mode dial P, reflash p82.

## p84 - Fisheye: the working method, three strengths, no vignette (2026-12-02) - SHA e1f6ba8067556ca6f15f69f9c87c8ec25525cf2b67415f35b779d030a62474dc
**Result [H]: all three strengths open and bend; the user keeps I (k = -4); live view looks normal (no Pin Hole vignette, no warp).**
Builder p84/build_p84.py (= p83 builder on frame12/); emulator t_fe12 (28 cases), t_frame12 (route + 6 cases
with 0x400), sim, t_prow12; COMMON identical to p83.
- Fisheye = lens c0..c2 x k and c3 x A' / A for every version (corner stays where the lens's own correction puts it); k = -4 (I, the p83
  III result), -6 (II), -8 (III). Only with the lens correction on (O+108 = 1), so its strength follows the lens's own distortion (strongest
  at 14 mm on the 14-42 EZ).
- **REC2** (c7) wraps REC in RT: photo / live-view jobs (type 0) lose job flag 0x400 = the stock Pin Hole vignette (the PRO Neg. Std
  filter's own 0x400 was removed in v18, so only the effect sets it). Movie jobs unchanged.
- Live view: no warp yet (the live-view block either has the correction off or the live-view hardware ignores it) - to investigate.
- Recovery: battery out, mode dial P, reflash p83 (or p82).

## p85 - 16 Light Leak looks, Fisheye I everywhere (2026-12-02) - SHA b90573c4b9cb2a1586bc43b8c85efc7e79d3271777cdaa10707d6975fa9f8564
**Result [H, 2026-12-02 19:20]: "the rest works great"** (16 Light Leak looks, Fisheye I). **Bug: CLASSIC CHROME I shows Quartz Date
and CLASSIC CHROME II shows Film Edge in live view with no effect chosen** (the p81 symptom, now on both versions; p82 had fixed it). The
code on that path (RT / REC / UEF / NOTE) is byte-identical to p82 apart from REC2 (p84) - cause not found yet; to be solved together
with Quartz Date / Film Edge on CLASSIC CHROME by reading the effect the user picked instead of the blur bits.
/path/to/workspace/epl8_SD_p85.zip; builder p85/build_p85.py (= p84 builder on frame13/); preview
/path/to/workspace/p85_light_leaks.jpg. Inspiration: the Fujifilm X half "Light Leak" filter (random red / yellow bursts, vintage flare)
and the instax mini Evo lens effects.
- **Looks (leak.LOOKS, state = RAM directory entry 61 byte 9 bits 0-3):** 1-8 as p78 (L, R, T, B side leaks; TL, TR, BL, BR corner
  burns), 9 S1 / 10 S2 vertical streaks, 11 D diagonal flare from the top-left, 12 O1 round burst at the top, 13 O2 round burst bottom
  left, 14 E double edge (= the L + R regions together), 15 H expired-film haze, 16 P prism flare from the right (violet-red-amber).
  Photo: next look = (v + 1 + (13 s + 7 min + v) mod 15) & 15 (never the same twice); live view shows the next one.
- **15 regions** (leak.REGIONS) x photo / live view x colour / mask = pieces 126..185, j = 4 g + 2 lv + kind. LKP: 4-B rows {u16 offset
  / 512, u16 size / 512} (no more back-to-back rule), LKDIM row 2 g + lv, LKREG {fw, fh, px, py} with px / py 0 = left / top, 255 =
  right / bottom, else ((free space) * p / 256) & ~1. LKLOOK {region A, region B or 255, mask fill, 0}.
- **Haze:** mask filled with 0xCC (photo weight 204 / 255) and the colour picture with HAZE_C 0xa9c552c5 (YCbCr 4:2:2 word, RGB 255 /
  184 / 115), then a bottom-right glow region whose borders are that veil. First use of a mask fill other than 0 / 255 and of a colour
  fill in the leak path (the Film Edge colour fill 0x81107f10 works on the camera, so F_FILL takes any 32-bit word).
- **Storage:** leak pictures 5.6 MB at q90 (worst PSNR 49.6 dB), first fit biggest first into the free tails of COMMON groups 1, 2, 3, 4,
  5 (groups 1-3 first used: 0x43128a00.., 0x4320e200.., 0x43332400..; ends kept at group start + size = ..fffc0). Free after: group 3
  773 KB, the others < 10 KB. Full-frame regions avoided (a 4608x3456 JPEG costs >= 311 KB even when flat).
- **Code:** LK + LKR + LKPOS moved to the c7 cave (1100 / 3798 B used), tables in .d7; PROW's leak branch shorter (c3 1446 / 1908 B).
  Fisheye: k = -4 on every art version (version byte no longer read).
- Checks: emulator t_frame13 (all 16 looks on a photo and in live view, plus the p84 cases), sim_emu (fills, both regions of E, rects for
  every look, emu_leakall.jpg / emu_lvall.jpg), t_prow13 (186 rows), t_fe13 (28 cases, all k = -4), forward-.set scan; main changes vs
  p84 only in the caves, COMMON changes only in the five tails, non-leak pieces identical to p84.
- Risks: groups 1-3 tails untested on the camera (same loader path as groups 4 / 5); the veil fill value.
- Recovery: battery out, mode dial P, reflash p84.

## p86 - design from the art effect menu (CLASSIC CHROME fix) + Expired Film (2026-12-02) - SHA eee5e03245d75a58df86d0f0ffcfd79a551d2607d0d7919e81d5af525616fed9
**Result [H, 2026-12-02 20:20]: all four checks "work great"** - CLASSIC CHROME I / II live view clean with effect Off, Quartz Date
and Film Edge on CLASSIC CHROME, Expired Film (casts, live view, other filters), Light Leak / Polaroid unchanged. Keeper.
/path/to/workspace/epl8_SD_p86.zip; builder p86/build_p86.py (= p85 builder on frame14/, icons icons86/eff86.py);
preview /path/to/workspace/p86_expired_film_preview.jpg. User choices (2026-12-02 19:39 / 19:42): Expired Film = look C (uneven fog) +
icon C ("EXP" stamp); Halation = all 3 looks (red halo, halo + bloom, lights only) in random rotation, icon F (glowing sun).
- **Effect settings [V objdump]:** picture-info fill 0x3bdab4: art id P+0x470b = setting **0x9481** (value 6 = art filter picked as
  picture mode -> setting **0x9d11**). ART path 0x3bde52: all effect bytes zeroed, then per art id (table 0x587fb0 {id, handler}) version
  = setting 0x44c1[i] and **effect = setting 0x44d1[i]** (getter **0x55bf8**(d0 = id, d1 = index, a0 = 0), call [d2,d3],12: RAM table
  lookups 0x55108 / 0x5604d only; unknown id -> 0x67cb). Index per art id: 0x64 0, 0x65 4, 0x66 5, 0x67 8, 0x68 1, 0x69 2, 0x6a 9, 0x6b 6,
  0x6c 7, 0x6d 3, 0x77 10, 0x78 11, 0x79 12, 0x7a 13. Effect value -> byte (table 0x587f8c): 1 +0x49c0, 2 +0x49c1, 3 +0x49c2, 4 +0x49c3,
  5 +0x49c4, 6 +0x49c6 (Blur T&B), 7 +0x49c5 (Blur L&R), **8 +0x49c8 = Shade Top & Bottom (job flag 0x800), 9 +0x49c7 = Shade Left &
  Right (0x1000)** (strings 1166 / 2150 T&B, 1165 / 2149 L&R; icons by value: T&B cells 145 / 165 / 37 / 85, L&R 146 / 166 / 38 / 86).
- **Third live-view request builder 0x49e93d** (caller 0x498d34, callback LV_CB too, flags copied from a struct +0x1a8, submit at
  0x49ec1e) does not pass through NOTE, so dir+988 can hold another request's picture info: the likely cause of the CLASSIC CHROME
  live-view bug (UEF read a stale P'). Builder 0x49e690 (callback LV_CB) masks its flags to 0 (no effects).
- **REC (c7) now:** type-0, non-Frame job with any of 0x3b00 -> EFF() = effect of the current art filter; 6 -> Quartz (needs 0x300), 7 ->
  Film (0x300), 4 -> Light Leak (0x2000), 9 -> Expired Film (0x1800, record code 3 like the leak; LK tells them apart with EFF); anything
  else -> no record (stock route). Not an art filter (EFF 255) -> the p82 rule from the bits. UEF removed. **RT:** clears 0x3800 and,
  except on CLASSIC CHROME (art id 0x6a), 0x300; sets 0x8000. CLASSIC CHROME keeps its Diorama bits (as Polaroid there) so **Quartz Date /
  Film Edge now work on CLASSIC CHROME**. RT / REC / EFF moved to c7; .p_route jumps there.
- **Expired Film** = LK family 2 (looks 16-18 = Green / Red / Neutral, state byte dir+986, never the same cast twice; live view shows
  the next): colour picture filled with the cast (LKCOL: 0x6c727772 G (86,132,98), 0xae677667 R (168,74,86), 0x87807680 N (138,126,110)),
  mask filled 255, then the fog region F (whole picture, **mask picture only**: photo weight 0.86 in the middle -> 0.62 at the edges +
  soft patches; 4608x3456 photo + 1024x768 live-view JPEGs; its colour piece is a 16x8 dummy, never decoded). Look rows now {A, B, mask
  fill, colour index | 0x80 mask-only}; the haze look uses colour index 1 (HAZE_C). Name "Expired Film" (1165 / 2149), icon C.
- Pieces 190 (fog in the COMMON group 3 tail); caves: c7 1588 / 3798, c2 712 / 872, c3 1390 / 1908.
- Checks: t_frame14 (+ route2: 26 cases incl. CLASSIC CHROME I / II with effect Off / Polaroid / Quartz / Film / leak / Expired / Shade,
  art filter as picture mode, non-art fallback, movie; Expired Film photo rotation + all 3 casts on photo and live view, live-view no
  redraw), sim_emu (fills / mask-only decode / rects for every look; emu_expired.jpg), t_prow14 (190 rows), t_fe14 (28), forward-.set
  scan; the same suites against the built p86 main.
- Not in p86: Halation (Shade Top & Bottom is still the stock shade), Fisheye live view.
- Recovery: battery out, mode dial P, reflash p85.

## p108 - SEPIA 200 + live-view rate probe (2026-12-06) - SHA 8bfce21718a47870b66e79cfed4d03e2e0c993942129c9d80561f234350dfeb2
**p107 result [H, 16:02]:** names fine (photos 02-12 print PROVIA 200, PRO NEG. HI 200, ETERNA BLEACH 200); user: "rename the sepia to
sepia 200". /path/to/workspace/epl8_SD_p108.zip, builder p108/build_p108.py (frame32; OSD asserted = p106b + strings107 + strings108).
- strings108: 63 'SEPIA' -> 'SEPIA 200', 650 '@A03D@SEPIA' -> '@A03D@SEPIA 200' (29 tables); the monochrome-tone 'Sepia' strings and the
  short labels 352 / 1808 unchanged. Frame names: SEPIA 200.
- Live-view rate probe FPSX: see E-PL8_live_view_fps.md (p108). Checks: t_fps32 15 cases, t_frame32 = t_frame31, t_name32, t_hal32,
  t_prow32 294 rows - all on the built p108 main. Recovery: battery out, dial P, reflash p107.

## p107 - live-view film names, photo names = menu names, version I = 200, live-view rate diagnostics (2026-12-06) - SHA bc1f66fe0c9609a2c4a1b5ac43005ddd94864d06e8018f41397a9f1b59075b4e
**p106b result [H, 15:33]: "worked great"** (badge names sharp, 400 / 800 labels). User then: version I -> 200, ETERNA -> ETERNA 200,
ETERNA blk -> ETERNA 200 blk; chose for the next test: film names in live view + the slow live view; frame names follow the menu; keep
KODAK GOLD. /path/to/workspace/epl8_SD_p107.zip; builder p107/build_p107.py (p105 builder on frame31 + the p106b badge step + p106 labels +
p107/strings107.py; asserts the OSD equals the strings-only p107s build = p106b + strings107). Preview /path/to/workspace/p107_names_preview.jpg.
**Result [H]: pending.**
- **Menu labels (strings107):** @A08E@ -> " 200" on 1468 PROVIA, 1482 ASTIA, 1484 ACROS, 2111 PRO Neg. Std, 2114 CLASSIC CHROME, 2116
  CLASSIC Neg., 2120 ETERNA, 2122 ETERNA BLEACH, 2124 PRO Neg. Hi; 2126 KODAK GOLD 200 loses the symbol; 2121 -> "ETERNA 200 blk";
  PARTIAL COLOR keeps I / II / III. 29 tables.
- **Photo names** = menu names (pieces.NM_NAMES: PROVIA 200, ..., ETERNA 200 / ETERNA 200 blk).
- **Live-view names (frame31):** pieces NMLV0 + 2k (Film Edge: Liberation Sans Bold 13, ink on the rebate, cell 16 / baseline 12) and
  + 2k + 1 (Polaroid: the live-view model-line style, Inter Medium 9 #555), NMLV0 = NM0 + 2 x 26 = 242; 294 pieces. NMTAB rows now 4 B
  {u16 offset / 512, u8 size / 512, u8 w / 16}, h from the class (72 / 64 / 16 / 16). FNM handles both sets (live view: centred at
  PH - 40, 80 px right margin; GL's piece base subtracted) and writes the shown name index to entry byte 7; W0 repaints a live-view
  Film Edge entry when byte 6 == 3 but byte 7 != NMK. PLV adds 37 x k to the strip checksum (film change -> wipe + redraw) and keeps k in
  DC_NM (132); PLD puts the date on the settings line (block y) and the name one LP_LINE under it.
- **Space:** light-leak pictures at LK_Q 87 (was 90; worst PSNR 49.0 dB) free 657 KB of the COMMON tails; names 560 KB.
- **c3 limit corrected:** 0xd20750..0xd207e0 is the calibration round-10 code / hues (cal90), so CAVE_END['.c3'] = 0xd20750 now; the
  diagnostics went to c2 / c4 / c7 (free after: c2 32, c4 39, c3 186, c7 14 B).
- Live-view rate diagnostics: see E-PL8_live_view_fps.md (p107).
- Checks [V]: t_name31 (photo names, live-view names at all 6 live-view sizes x Film Edge / Polaroid x 3 films with exact x / y /
  piece, redraw on film change and none for the same film, NMKT 69 pairs, diagnostics CUR / PRV / Film Edge top row "33/1003/13/23/43"),
  t_frame31 = t_frame30 apart from Polaroid checksums and getter counts, t_hal31 ALL OK, t_prow31 294 rows - all on the built p107 main.
- Recovery: battery out, dial P, reflash p106b.

## p106 - canister options on the real badge + version labels 400 / 800 (2026-12-06) - SHA 51d86545d3d075c6084a906fefa6327832090dcb531810238ebe05be692cb39d
**p105 result [H, 15:13]: Polaroid and Film Edge film names work; the menu icons were not found** - p104 / p105 had redrawn the 64x48 T64
tiles, which never showed on the camera (probe v1, findings section 7); the tile in the user's photo (white, "P" + PROVIA) is the 54x54
F0 mode badge (probe v3). /path/to/workspace/epl8_SD_p106.zip; builder p106/build_p106.py: starts from the p105 BIN and changes only the OSD
block (main and COMMON byte-identical to p105, asserted). Preview /path/to/workspace/p106_badge_preview.png. **Result [H]: pending.**
- **F0 badges (can/f0.py):** the 14 badges (1188-1195, 1187, 1301, 2323, 1732, 601, 602) redrawn: odd ART slots A (cassette + leader),
  even slots F (line art), shifted (-5, +4) from the 64x48 designs, name in 5x7 caps centred at row 43; white tile 4, glyph 16 / 6 / 5,
  1-px frame kept. Streams 1326-1404 B in extents 1403-1481 B; each decodes back exactly. (T64 tiles keep the p104 drawings - unseen.)
- **Version labels (user 14:09):** strings name + @A08F@ -> name + " 400" (1469 PROVIA, 1483 ASTIA, 1485 ACROS, 2112 PRO Neg. Std,
  2115 CLASSIC CHROME, 2117 CLASSIC Neg., 2123 ETERNA BLEACH, 2125 PRO Neg. Hi), 2113 PRO Neg. Std @A090@ -> " 800"; symbol dropped on
  2121 ETERNA blk (its own look, not a 400 version), 2127 KODAK GOLD 400, 2128 KODAK GOLD MAX (speed already in the name); PARTIAL
  COLOR 2133-2135 and every version I (@A08E@) unchanged. The II / III symbols themselves are untouched (also used by other strings,
  e.g. 2361 / 2362 / 2411). 29 tables (CJK / Thai stock); res 19 has PRO Neg. Std without symbols -> " 400" / " 800" appended. All
  other strings identical (asserted per table). Not covered: the live-view info line, if it draws the version with the symbol by code.
- **User [15:20]** (circled the F0 column in my family sheet): "replace just the one circled in yellow, the problem is with the writing
  is not sharp (i could manage with the actual icons really)". -> **p106b** (SHA 515e65d490250ba32e94a241e42eba4287816c4e94283c7c717e124c773df821,
  /path/to/workspace/epl8_SD_p106b.zip, builder p106b/build_p106b.py, before / after /path/to/workspace/p106b_badges_before_after.png): same as p106
  but the F0 badges keep their current canister + letter drawings; only the name rows 36-50 are cleared and redrawn in a bold 7-row
  pixel font (can/fontb7.py: 2-px stems, black only, no grey smoothing), rows 38-44, centred. Streams 1319-1380 B. Version labels as p106.
- Recovery: battery out, dial P, reflash p105.

## p105 - film names on Film Edge / Polaroid photos + p104 menu tiles (2026-12-06) - SHA e30e55043eec1e7b83d813b89ab420b1cc87acebba17282e42f71a5b195165e1
/path/to/workspace/epl8_SD_p105.zip; builder p105/build_p105.py (= p104 builder on frame30/ + main 0x194cb4); preview from the emulator (real
camera code incl. the real W_OLD strip, logged decodes rebuilt like sim_emu): /path/to/workspace/p105_name_preview.jpg (frame30/prev_names.py).
User choice [14:21]: Film Edge A, Polaroid B; [14:40] "bake a firmware with these icons on live art menu and the polaroid and film edge
with filter names". Menu tiles = p104 (A odd / F even ART slots). **Result [H]: pending.**
- **Name key [V emu]:** NMK(a0 = request) reads the job key at request + 0x2eac (= job + 0x2eb0, the word RTK swaps only during ROUTE;
  the frame hook 0x452363 sits in the setup 0x4522ed, called from 0x450539 after the route call, so it sees the original key):
  +0 art id, +2 version 1..3, +3 type (1 = art). NMKT[(id - 0x64) * 3 + version - 1] -> k (255 = none: not art, unknown id, version
  out of range, VELVIA II ...). 26 names: PROVIA (+400), VELVIA, ASTIA (+400), REALA ACE, ACROS (+400), PRO Neg. Std (+400 / 800),
  CLASSIC CHROME (+400), CLASSIC Neg. (+400), SEPIA, ETERNA, ETERNA blk, ETERNA BLEACH (+400), PRO Neg. Hi (+400), KODAK GOLD 200 / 400 /
  MAX, PARTIAL COLOR (all three versions). Film Edge prints them in upper case.
- **Pieces 190..241 (frame30/pieces.py nm_pieces):** NM0 + 2k Film Edge (film_glyph style: Liberation Sans Bold 64, ink + glow on the
  black rebate, cell 72 / baseline 60, text centred with >= 16 px padding, width 16-px multiple, JPEG q88), NM0 + 2k + 1 Polaroid (the
  model-line style: Inter Medium 42, #555, cell 64, baseline 44, track 2, 4 px left pad, **fixed width 512** so a shorter name covers a
  longer one on a reused photo frame entry, q85). 412 KB in the COMMON group 1 / 3 / 4 / 5 tails and the end of res0 (placed after the
  leak pictures, first fit). Rows NMTAB (8 B {u16 offset / 512, u16 size / 512, u16 w, u16 h}) + NMKT in .d7 (c7); PROW: piece >= NM0
  -> NMTAB row.
- **Film Edge (FNM, c7, called at the end of FE's photo settings line):** x = (PW - w) / 2 & ~1, but at least settings end + 96 (3:4:
  the name moves right of the settings), dropped if x + w + 480 > PW (frame number); y = PH - TB (the settings row). Photos only.
- **Polaroid (PNM, c7, called in W0 after W_OLD for photo requests with buffer >= 2000):** geometry as W_OLD (p58): top = (H - (H/8 +
  H/32)) & ~15, strip = H - top; y = offY + top + (((strip - 128) >> 1) & ~15) + 64 (one line under the date), x = offX + ((5 strip /
  16) & ~31) (the date's x); GLB. **Date patch main 0x194cb4 0xc0 -> 0x80:** the date line now uses strip - 128 like the settings line, so
  date / settings share a row and the name / "Olympus E-PL8" share the next (4:3: date y 3120, name y 3184, x 160).
- Live view: no names yet (Film Edge live-view frames and the live-view Polaroid text unchanged).
- Checks [V]: emulator t_name30 (Film Edge 5 aspects x 5 films, Polaroid 5 aspects x 4 films with the expected x / y / piece, no name for
  type 0 / ids 0x63 0x70 0x7b / version 0 / 4 / VELVIA II, none in live view 4:3 / 3:2 / 1024 class, all 69 (id, version) pairs = NMKT,
  no COMMON reads), t_frame30 output identical to t_frame29, t_hal30 ALL OK, t_prow30 242 rows - all on the built p105 main. Main vs
  p104 only in the caves (c7, c2 W0 call, c3 PROW / FE, relocated calls in c4 / c5 / c6) and 0x194cb4; COMMON only at the new pieces;
  the first 190 piece rows identical to p104. Caves free after: c2 148, c3 382 (menu data to 0xd20664), c7 238 B.
- Recovery: battery out, dial P, reflash p104.

## p95 - Film Edge restyle C1 (+ the p94 live-view probe) (2026-12-06) - SHA a360756aad9a9b193507ef341797e08ea705983afe7cb1bc68d60215b46c6b6a
/path/to/workspace/epl8_SD_p95.zip; builder p95/build_p95.py (= p94 builder on frame20/ after the C1 edits; p94's own main is p94/main_p94.bin).
Preview from the emulator (real camera code, logged decodes rebuilt by frame20/sim_emu.py): /path/to/workspace/p95_film_edge_preview.jpg.
**Result [H, 2026-12-06 01:34]: "film edge looks and works great"** - keeper.
- **Pieces (frame20/pieces.py):** Film slots FP0 + k: 0-9, '.', play triangle, 'A', 'm', 'f', 's', '/', 17 "ISO" (whole word), 18 model line
  "OLYMPUS  E-PL8", 19 blank wide space (T's space token). Liberation Sans Bold, ink (181,125,72), photo: 64 px, cell 72 high, baseline 60,
  glow (95,64,34) = Gaussian 6 x 0.55 faded to 0 at the advance box edges (pieces overlap: each is drawn at the pen position and the next
  one, one advance on, overwrites its right part); live view: 13 px, cell 16, baseline 12, no glow. Advances even (4:2:2), table FADV
  (fadv.inc, 21 halfwords per set; [20] = the 0xfe space): photo 36 digits, 18 '.', 36 play, 46 A, 56 m, 22 f, 36 s, 18 '/', 110 ISO,
  528 model, 36 blank, 14 space; live view 8 / 4 / 8 / 10 / 12 / 4 / 8 / 4 / 22 / 108 / 8 / 2. Perforations / live-view frames CREAM
  (242,237,224). The film glyph pieces are stored at JPEG q95 (piece_q; res0 had 9 KB too little at q100); res0 now ends 0x430f6800.
- **Geometry:** photo text rows TY 188 (caps 204..248), TB 238 (baseline H - 178) = mock-up C1; live view unchanged (TY 24, TB 40).
- **Code (fx.s):** TX / TXR moved from c4 to c7 and use ADV(a3 = DC, d0 = piece or 0xfe) -> FADV row of the DC's set (G_PBASE 0 / 49)
  instead of the fixed G_GA; FMOD draws slot 18 centred ((PW - width) / 2, even) at TY after the date (photos and live view); TOKMAP
  15 "ISO" -> FP_I, 16 space -> FP_O. Emulator: t_frame20 (all suites incl. route2 53 cases, Film Edge photos 3:2 / 4:3 / 16:9 / 1:1 / 3:4
  and live view 5 aspects), t_pxf20 66, t_hal20, t_prow20 190 rows - also on the built p95 main.

## p93 - name "Star Light" (2026-12-05) - SHA b7db2df95f48acd2ef5433f1dd4b06dce6b4987c700276b4fae4b770880bcfe4
**p92 result [H, 2026-12-05 23:40]: Halation (three looks), live view with Halation, the Soft Focus / Pin Hole names and icons "all
are great"** - keeper; the round-10 colours wait for a sunny day. User then asked to rename "Star Light Effect" to "Star Light".
/path/to/workspace/epl8_SD_p93.zip; builder p93/build_p93.py (= p92 builder + strings 768 / 2140 "Star Light", all tables except CJK / Thai).
Main and COMMON byte-identical to p92, only the OSD block differs [V]. Icon choice defaults in icons92/eff92.py now A / G.
**Result [H]: pending.**

## p91 - Halation on Shade Top & Bottom + calibration round 10 (2026-12-05) - SHA ddc4f2ca77abc9512e7db044ad99b00e68d853622987ab54fd07dc68862926a2
**Result [H, 2026-12-05 21:32, test pictures 13 = PROVIA I with every effect, PC050001-09]:** Soft Focus, Pin Hole (stock again), Light
Leak, Polaroid, Star Light, Quartz Date, Film Edge, Expired Film all fine. **Halation works on the photo but far too strong** (PC050009,
look B: white-hot blobs with orange-red rims over the TV and the LED strip ends: the 2D engine adds the stamps, and the stock finder put
one at every bright point next to something darker, every 2 px), and **live view freezes with Halation selected** (live-view jobs got
0x40 too). The tint / RGB order is right (red-orange rims). Maker-note effect codes: 0x8040 Soft Focus, 0x8020 Pin Hole, 0x8050 White
Edge, 0x8030 Frame, 0x8010 Star, 0x8080 / 0x8081 Blur T&B / L&R, 0x80a0 / 0x80a1 Shade L&R (Expired Film) / T&B (Halation).
User: rename the Pin Hole / Soft Focus effects to "Pin Hole" / "Soft Focus" (stock: "... Effect") and new icons for both (options
sheet /path/to/workspace/p92_icon_options.jpg, icons92/opts92.py: Soft Focus A dreamy photo, B sharp centre / soft edges, C soft flower,
D soft portrait; Pin Hole A vignetted photo, B pinhole camera, C round porthole, D light through a pin hole).
**p92 (built 2026-12-05, SHA a64f01c8949ce938374089feca2575e0049dd3cddbfacc293592da0197de6129, /path/to/workspace/epl8_SD_p92.zip; result [H] pending;
icons chosen: Soft Focus A dreamy photo, Pin Hole G small round view (second sheet /path/to/workspace/p92_pinhole_icons_2.jpg, E-H); names
"Soft Focus" / "Pin Hole" in all tables except CJK / Thai):** RT gives Halation only to photo requests (request +0
= PHOTO_CB; live view just loses 0x800); HAL no longer calls the finder for Halation: it writes the glow sprite and HCELL scans the
reduced photo in 8 x 8 cells (16 samples, Y = (R + 2G + B) >> 2 above the look's threshold 215 / 215 / 245), one stamp per cell, colour =
tint x coverage (full at a quarter of the cell), tint set so the edge glow of a large highlight is ~80-100 levels of red (frame19/hal.py,
preview /path/to/workspace/p92_halation_preview.jpg). Emulator: t_hal19 on the reduced PC050006 = exactly hal.py's stamps for all 3 looks
(783 / 783 / 524 stamps, ~3 M instructions), sprite exact, Star Light still to the stock finder; t_frame19 route2 38 cases (live-view
Halation keeps no 0x40); t_prow19 190 rows.
/path/to/workspace/epl8_SD_p91.zip; builder p91/build_p91.py (= p89 builder on frame18/, icons icons86/eff91.py, then
the p90 calibration edits through p91/cal90.py). Name "Halation" (strings 1166 / 2150), icon F (glowing sun) on cells 145 / 165 / 37 / 85.
Halation is photo-only like Star Light: live view shows no effect.
- **How Star Light draws [V objdump + emulator]:** the middle stage 0x456a8d makes the star layer 0x1083 (1152 x 864, 4 B / px, filled 0)
  and a 512 x 1024 8-bit sprite buffer 0x11084, then 0x4363df starts task 0x4368cd (ctx = (0xa0abc684): +0..43 descriptor copy,
  +0x2438 = request = job + 4, +0x243c = job + 0x2eba status word, which must stay 0 or the stage fails with 0x9e01). The task calls
  **0x435442(a0 = descriptor copy)**: +0 w, +2 h, +4 reduced photo 0x11081 (**RGB, 3 B / px**), +8 its stride, +12 layer, +16 layer
  stride (bytes), +20 star map 0x11082 (8 bit, from effect 0x101), +24 its stride, +28 sprite buffer, +32 its stride, +36 rays (4),
  +37 angle (-15), +38 1, +39 colour mode (0), +40 area budget (0x4438ff = 0x1e000000, unlimited). It draws the ray sprite (profile
  table from 0x434a03 = 0x5aaeb4, then an ISP rotation 0x436127 -> 0x4365e6), scans the map in 256 tiles (pseudo-random order
  0x5a5b90, step 2, value > 100, the map pixel is cleared as it is read) and for each point 0x434b23 looks along 62 offsets (0x5a5b14,
  up to ~20 px) for a pixel with a channel < 70; the first one found gives the colour (mode 0: its RGB x map value / 256), none = no
  star. 0x434a0c crops the sprite to radius d = first index where profile[d] x max(RGB) < 256 and queues a stamp {w, h, sprite x / y,
  layer x / y, R x 4, G x 4, B x 4} in a 512-entry ring (0x436148). Task 0x43627d feeds the ring to the 2D engine (request
  0x4333f6: layer format 0x405, sprite format 0x3a4 512 x 512), which draws the tinted sprite into the layer. Effect 0x105 upscales
  the layer to the photo size in format 0x3a2 (YCbCr 4:2:2) as 0x1085, effect 0x106 adds it to the photo (E-P7: combiner 136, gains 1/1).
  **So the stamp colour is chosen by the CPU: a red glow around white lights is possible here** (on the E-P7 the combiner route
  could only spread a light's own chroma, HALATION_RED.md).
- **Halation = the stock finder and engine with our sprite, crop and colour:** RT turns Shade Top & Bottom (EFF 8, flag 0x800) into
  the Star Light flag 0x40 for photo / live-view jobs (no record; CLASSIC CHROME keeps 0x300; movie unchanged). Hooks (frame18/fx.s,
  c7): **.p_star** 0x436906 (the task's call) -> HS -> HAL: EFF() == 8 -> pick the look, set state byte dir+987 (bit 7 seeded, bit 6
  active, bits 4-5 active look, bits 0-1 next look), call 0x435442, clear the active bit; else the stock call. **.p_spr** 0x435644
  (after the ray sprite is rotated) -> HSPR -> GLOW writes the look's round glow into the 2R x 2R square around the sprite centre
  (256, 256): S = min(255, (t1[dx] t1[dy] + t2[dx] t2[dy]) >> 8), two Gaussians stored separably (frame18/hal.py). **.p_prf** 0x434a03
  -> HPRF: crop profile 255 up to the look's R, then 0 (pointer into HPROF). **.p_col** 0x434a0c -> HCOL: stamp colour = map value x the
  look's tint / 256 (the map value is the caller's (25,sp) = our (65,sp)), value < the look's threshold -> colour 0 = no stamp. Stock
  Star Light (EFF 5) runs untouched. Look: never the same twice in a row; step 1 / 2 and the first look from the sum of 32 bytes of the
  reduced photo (sensor noise; no clock call in that task).
- Looks (1152-px units, x 4 on the photo; from the p86 previews): **A red halo** sigma 4 + 11, peak 120, R 33, tint (255, 51, 13), all
  points; **B halo + bloom** sigma 5 + 24, peak 109, R 72, tint (255, 100, 50); **C lights only** sigma 3 + 9, peak 199, R 30, tint
  (255, 77, 20), map value >= 220 only.
- Checks [V]: emulator **t_hal18** (HS -> HAL -> the real 0x435442 / 0x434b23 / 0x434d25 / 0x434a0c on a 256 x 192 scene; stubs for
  memset, alloc / free, rotation, ring): looks rotate A B C A ..., never twice, state byte as designed; every stamp's colour = value x
  tint / 256, crop 2R (clipped at the edges), look C stamps below 220 have colour 0 and crop 0 (0x436148 returns without queueing);
  the sprite square = hal.sprite() exactly; Star Light (EFF 5) keeps the stock colours / crops and the state byte. t_frame18 route2
  (35 cases incl. 9 Halation cases) and t_prow18 (190 rows) on the built p91 main. Main vs p90 differs only in c7, the 4 patch sites
  and two c3 calls into c7 (relocated); COMMON vs p89 only in the icon sheets; OSD only strings 1166 / 2150.
- Unknown until the camera test [?]: what the 0x101 map keeps (stock Star Light puts stars only on small bright points, so Halation will
  probably glow around lights / glints, not along every bright edge); the 2D engine's blend (add or max; stamps overlap, so add can
  saturate the red near big lights); RGB order of the stamp colour (a blue glow would mean BGR: swap the tint bytes). Tuning = hal.py.
- Risk: only the Star Light path with a Halation job uses the new code (plus four 5-6 byte hooks gated by the active bit). Recovery:
  battery out, dial P, reflash p90 (or p89).

## p89 - Fisheye removed (2026-12-05) - SHA f1037c70506fe5b89af52ef7ff27d51dbc7ae13b3b52799ccff50ea1b27b7519
User decision [2026-12-05]: "remove fisheye altogether". /path/to/workspace/epl8_SD_p89.zip, builder p89/build_p89.py on frame17/ (= frame14
minus the Fisheye code): distortion hooks 0x4ad71e / 0x49b4b4 back to stock, the Pin Hole vignette (job flag 0x400) no longer dropped,
stock Pin Hole name (strings 765 / 2137) and icons. CLASSIC CHROME fix, Expired Film, 16 Light Leaks as p86. **Result [H]: pending.**
p90 (calibration round 10, see E-PL8_calibration.md) is p89 + table edits only.

## p88 - Fisheye the same at every zoom (2026-12-02) - SHA a80c0d09d644c365531955d8dc7efd113e0d9a7f36b05d15e13b829016f3c667
**Result [H, 2026-12-05]: "picture error" at every focal length** (14 mm included, which p84-p87 rendered). Not pursued: Fisheye removed in p89. /path/to/workspace/epl8_SD_p88.zip; builder p88/build_p88.py (= p86 builder on frame16/); COMMON = p86.
- Cause of the zoomed "picture error" (p84-p87): c' = -4 c_lens; zoomed in, the lens's own correction is ~0 or pincushion (c < 0), so
  -4 c turns into the opposite warp (source factor falling with the radius) and the edge midpoints sample outside -> no picture.
- **Lens c0 at 14 mm measured [V]** (fishcal/edges15.py + fit15.py): monitor edges in PC020015 (p82 = c' = -c, c3 kept) straightened by
  the model; c0-only fit **0.1016** (c0, c1 fit 0.1141 / -0.0139), residual 21.2 -> 3.6 / 5.0 px on the left / right edges (R^2 =
  2304^2 + 1728^2). The test value 0.0412 used in the emulator before was a guess.
- Now: c0..c2 + **FISHD {-0.508, 0, 0}** (= -5 x 0.1016, so 14 mm gives exactly the p84 version I), c3 x A' / A as before. Emulator t_fe16:
  14 / 20 / 25 / 42 mm-like sets all monotone (pure barrel) with the corner kept, centre scale 0.64-0.67 (same look at every zoom).
- Live-view hook 0x49b4b4 removed (stock bytes 00f81210f81214 again).
- Recovery: battery out, dial P, reflash p86.

## p87 - probe: Fisheye in live view (2026-12-02) - SHA 3b838435252fe92bf7e05496681860026aeeecca4b9f75315cfbac51ebe6ecc1
**Result [H, 2026-12-02 22:06]: live view does not bend** -> the live-view hardware ignores the block's correction (route closed);
photos with Fisheye work at 14 mm, **"picture error" when zoomed** (also in p84-p86: see p88). User: Star Light shows only on the photo,
not in live view, and the slow live view on some filters (PRO Neg. Hi) is acceptable - dropped. /path/to/workspace/epl8_SD_p87.zip; builder p87/build_p87.py (= p86 builder on frame15/). COMMON identical to p86.
- FLV (live-view parameter builder, 0x49b4b4): Fisheye decided from the menu effect (EFF = 2) instead of the noted picture info.
  Lens correction on in the live-view block (O+108 = 1): lens c0..c2 x -4, c3 x A' / A as photos. Off: O+0..12 = FISH0 {-0.1648,
  -0.0332, 0.0044, 1.1936} (c3 = 1 - (c0 + c1 + c2): the corner maps to itself, centre x 1.19) and O+108 = 1. Photos unchanged.
- Reading the result: warp in live view -> the block had the correction off (fixed set used); still none -> the live-view hardware
  ignores O. If live view freezes or garbles: effect Off or another filter; else battery out, dial P, reflash p86.
- Emulator t_fe15 (12 cases: photo rule as p86; live view by menu effect, correction on / off, other effects, non-art), t_frame15,
  t_prow15, all also on the built p87 main.

## Fisheye live view - research (2026-12-02) [V objdump]
- LV parameter builder 0x49b47e: a3 = (124, (32,sp)) picture info; only when its lens flag (+0x17be & 7) == 3 are c0..c3 copied to O and
  O+108 = 1 (only writer of +0x17be: 0x12ed4d in the lens-correction path). FLV acts only when O+108 == 1 and takes "Fisheye chosen" from
  dir+988 (can be stale, see p86). Request executors 0x4ee028 / 0x4ee850 pass O+108 / O+109 (block +236 / +237) to 0x4cb54c for every
  request, so a forced enable should reach the hardware [I].
- Plan (probe, needs the user's go-ahead): FLV decides from EFF() == 2; if O+108 == 0 write a fixed corner-normalised fisheye set (the
  14 mm 14-42 EZ set x -4, c3 x A' / A) and O+108 = 1. The same fixed set in FPH would also make the photo strength independent of the
  zoom. Risk: live view freezes / garbles if the LV warp path rejects it (battery out recovers).

## Halation - research (2026-12-02) [V objdump]
- Star Light (job flag 0x40, work list 0x451c2d) on the E-PL8 has the E-P7 structure: passes 0x456720 (effect 0x100 reduce), 0x456868
  (0x101), **0x456a8d (CPU / driver stage on the small image: fills 0x44beb3, 0x4363df waits on 0x304 and allocates 0x2448 B, 0x43651f;
  probably the bright-point finder + star drawing)**, effect 0x105, then 0x456e19 / 0x456f8b (effect 0x106 = additive combine). A hook in
  the middle stage could draw a highlight-keyed red / orange glow instead of stars (the cross-channel step the ISP combiners cannot do,
  Caduceus HALATION_RED.md), with the Soft Focus passes (flag 0x80) added for the bloom look; random rotation as the leaks.
- [V objdump] 0x456720 (effect 0x100): reduced copy 0x11081 of the developed image 0x1000, format 0x408, 3 B / px, line (w + 63) & ~63,
  size 4608 / (k + 1) x 3456 / (k + 1) with k = byte 0x5bb284 = 3 -> **1152 x 864** (0x4438b7; the byte is the resizer filter entry's
  spacing). 0x456a8d: star layer **0x1083** allocated with the same record (same size / format), filled 0; work buffer 0x11084
  (desc 0x304, 0x200 x 0x200 ...), filled 0; then **0x4363df(d0 = 11, a0 = desc block sp+184, a1, d1 = job+0x2eba)** = a command to a
  separate engine (waits on 0x47959a(0x304), allocates 0x2448 B) that draws the stars; 0x43651f after; cache maintenance 0x44af69 x 4;
  then effect 0x105 (upscale x 4?) and 0x106 (combine with the photo).
- Halation plan: RT turns Shade Top & Bottom (0x800) into the Star Light passes (0x40) with a halation record; a hook at the engine
  call draws our own layer on the CPU from the 1152 x 864 copy instead of stars: highlight key (threshold), two blurs (halo radius,
  bloom radius), red-orange tint, strength - the three looks are three parameter sets in random rotation. Cost estimate: ~1 M pixels x
  a few passes, well under a second. Still unknown [?]: format 0x408 (RGB or YCbCr 4:4:4), the combine 0x106 (additive? gains per
  channel? signed chroma?), whether Star Light runs in live view. Next: emulate 0x456e19 / 0x456f8b (the 0x106 request) and the 0x408
  readers.

## Fish-eye (Pin Hole slot) - first research notes (2026-12-01; see p81 for the path found)
User chose **A, full-frame fish-eye** (real bending). The frame path cannot move photo pixels (it only blends a colour picture through a
mask), so a real bend needs the camera's **lens distortion-correction engine** [V code, I purpose]:
- Interpolation of the lens's distortion data over zoom / focus encoder points: 0x129da5 -> 0x129e29 -> 0x129eaa (lens struct +0xae8
  zoom points, +0xaf8 focus points, +0x25f count; soft-float calls 0x10328e / 0x1032ba / 0x103295). It only runs when lens flags
  (+0x230) & 0x300 and (+4) & 0x8000 are set. Output 7 words + 2 enable bytes.
- 0x12f031 / 0x12f07e store the output in the shot's image-processing context: +0x1808 DistortionCancelCoef[0..3], +0x4d14 3 words.
  Distortion[0..8] at +0x1228 (setter 0x12ec5f), MAG +0x1804, TD[0..2] +0x17fe, FLmin +0x17fc. The debug dump 0x12ff90..0x130690
  ("MakerNote / ImageProcessor(Distortion & CA)") lists them, with lens tables LD[12], R[4], M[4], E[12] and mfts_dis_c / mfts_dis_m.
- Unknown [?]: the fixed-point format and range of the coefficients, the code that programs the hardware from the context, whether
  art filters and live view use the engine, and how to read "Pin Hole selected" at that point.
- Possible probe: Pin Hole swaps in scaled / negated cancel coefficients, a different strength each shot, tested last. A lens with
  distortion data (M.Zuiko) is required.

## p86 plan (2026-12-02 19:20, user)
- Shade Left & Right -> **Expired Film** (random Green / Red / Neutral cast per photo, as the X half); Shade Top & Bottom -> **Halation**
  (red glow around bright highlights). Options sent for the user to choose: /path/to/workspace/p86_expired_film_options.jpg (A faded cast 20 %,
  B heavy fog 34 %, C uneven fog 14..38 %; casts RGB 86/132/98, 168/74/86, 138/126/110), /path/to/workspace/p86_halation_options.jpg (A red
  halo, B halo + bloom, C lights only), /path/to/workspace/p86_icon_options.jpg (Expired Film A-D, Halation A-D). Code: workspace fx86/looks.py,
  icons86/opts86.py + sheet86.py. Icon cells: Shade T&B = sheet 2 145 / 165, sheet 1 37 / 85; Shade L&R = 146 / 166, 38 / 86.
- Expired Film fits the Frame engine (fills as the leak haze; option C = one shared full-frame mask picture). Halation has to be keyed
  on each photo's highlights: candidate engines Star Light (finds bright points; additive layer with per-channel gains) or Soft Focus
  (reduce / upscale / blend glow, no cross-channel term - Caduceus E-P7 docs/BLOOM_HALATION.md, HALATION_RED.md). Research first.
- Then: CLASSIC CHROME live-view bug + Quartz / Film on CLASSIC CHROME, and Fisheye in live view - researched before any probe build.

## Future to-do
- Sunny day (user: Wednesday 2026-12-09): round-11 calibration test on p93 (the round-10 colours, E.BLEACH's real gain) and items
  1-5: stronger grain for the III versions (II / III share combiner 29, needs a key branch); ACROS colour filters at Fuji strength
  (round 8: Ye 0.75, R 0.78, G 0.49 - refit the p71 matrices on the base model); plain ACROS mix like Fuji (code hook at 0x474330,
  also changes P-mode Monotone without filter); CLASSIC CHROME blue sky +7..+11 brighter than Fuji; tint slots for PROVIA I, ASTIA,
  REALA; C.NEG cool shadows / strong orange glow (after round 11).
- 2026-12-06 user requests (in progress):
  - **Polaroid paper colour** choice white / off-white / black. Mock-ups from the camera's own Polaroid shot (PC050004):
    /path/to/workspace/p94_polaroid_paper_options.jpg (A white #ffffff ink #2b2b2b, B cream #f2ede0 ink #342e28, C black #161616 ink
    #e8e4dc; workspace paper/mock.py). Camera side [I]: the colour picture is YCbCr 4:2:2 (white fill 0x80ff80ff + glyph pieces),
    so the paper can be recoloured after the glyphs are drawn (only the border area, ~3.4 M px on 3:2). Selector still to choose:
    extra entries in the effect list (values 10 / 11 -> needs menu items, value lists, names, C3D icon cells, effect switch
    0x587f8c range, info icons) or an existing setting.
    **User [2026-12-06 00:49]: "The shades are perfect"** (A white / B cream / C black as in the mock-up).
  - **Film Edge restyle** (user 2026-12-06, test pictures 14: PC060005 = camera Photo Story Fun Frames "Film", PC060007 = our Film Edge):
    likes the camera frame's font, colour and frame; keep "OLYMPUS", add "E-PL8", date, frame numbers and the shooting values; asked
    for mock-ups first plus one of the current design with off-white instead of white. Stock Photo Story film [V pixels]: film base
    (52,45,27), black rounded perforations ~60 x 85 px at pitch ~135 with a lighter rim (to ~(75,64,44)), bold sans text (181,125,72)
    with a soft glow, mauve DX bars (135,112,106), text on the outer edge / perforations next to the photo; strips tilted (Photo
    Story composite - the Frame engine cannot tilt or shrink the photo). Mock-ups /path/to/workspace/p94_film_edge_options.jpg (workspace
    fe2/mock_fe.py, Liberation Sans Bold): A Photo Story style (perforations 64 x 90 pitch 150 next to the photo, "OLYMPUS  E-PL8",
    date, "01" + DX bars on top, settings + "01A" + bars at the bottom), B Photo Story colours in the current layout (perforations
    outside, text next to the photo, OLYMPUS E-PL8 centred), C current design with cream (242,237,224) perforations. Same geometry as
    the current Film Edge (bands 288, sides 96, window r 40). **User [2026-12-06 01:12]: "Photo story B"**, and asked for the off-white
    version with the same text, colour and fonts: /path/to/workspace/p94_film_edge_offwhite.jpg (fe2/mock_fe2.py): B, C1 black film (18,16,15)
    + cream (242,237,224) perforations + B text, C2 Photo Story film colour + cream perforations + B text. **User [01:15]: "C1 is perfect".**
    Note: the p93 perforations were already cream (236,232,221 measured on PC060007), C1's are (242,237,224) - nearly the same.

  - **Vintage I / II / III (KODAK GOLD 200 / 400 / 800) -> other films** from https://cfu288.github.io/EPM2Mod/films/ (user picks).
  - **PRO Neg Hi (Watercolor key) slow live view** - see E-PL8_live_view_fps.md (p94-p103, 2026-12-06): Soft Focus / Halation dark
    photos on PRO Neg Hi / E.BLEACH FIXED (RTK, p101, user: "look good"); live-view rate still open - p103 LVS (request flag 0x800)
    made no difference, so drop LVS / RT_0 in the next build.
- 2026-12-06 14:09 user requests (new):
  - **Variant names: "II" -> "400", "III" -> "800"** [built in p106: art-menu label strings] in the menus, except PARTIAL COLOR (keeps I / II / III). Starting points: the
    inline variant symbol (A08E, 2-bit SYM family) and the "name + variant symbol" strings 1468 / 1469 (findings doc); PARTIAL COLOR
    needs its own symbol / string path.
  - **Film name on Polaroid and Film Edge** - mock-ups /path/to/workspace/p103_film_edge_name_options.jpg (A name in the bottom band
    centre, B name on top + OLYMPUS E-PL8 to the bottom, C small edge print twice in the bottom band, dimmer) and
    /path/to/workspace/p103_polaroid_name_options.jpg (A centred like the date, tracked caps; B small line under the date, like
    "Olympus E-PL8"; C handwritten marker, centred). Example "PRO NEG. HI 400" (version I = name only). Scratchpad
    names/mock_names.py. Camera side [I]: one wide text piece per film name (and speed) per set (photo / live view) in the free
    COMMON tails, picked by key in FE / Polaroid text code. **User [2026-12-06 14:21]: Film Edge A (name centred in the bottom band),
    Polaroid B (small second line under the date, like "Olympus E-PL8").** **Built in p105** (see the p105 section; photos only).
  - **Menu tile canisters look cheap** [p106: the visible tile is the 54x54 F0 badge - A / F test moved there] (user photo of the 64x48 tile "P" + PROVIA, grey tile = T64 / F4 family) - mock-ups
    /path/to/workspace/p103_canister_options.png (workspace can/mock_can.py: 64x48 in the camera's glyph colours black / white at 100 /
    50 / 25 %, light / dark grey, on the grey list tile and the green selected tile; 5x7 pixel caps): A cassette + leader, name
    below; B film box (black face, white name, light stripe); C small cassette + film strip with the name on it; D slide mount with
    a tiny landscape, name below; E cassette 3/4 view + leader. Awaiting the user's choice (then all tile families: F1 / F2 / F4 /
    SEL / T64 / 54x54 badge as needed). **User [14:21]: four more options** -> /path/to/workspace/p104_canister_options_2.png (SET=2
    can/mock_can.py): F line art (thin outlines, cassette + leader), G 120 roll (flanges, paper band, tail), H negative strip (three
    grey frames with tiny hills, sprocket holes), I plastic film canister (black lid, white tub, dark label band). **User [14:24]: test
    A and F in the firmware** -> **p104 (SHA 34dbeba6c514bb58467088c7ec4e4b13bf88003a6d72d0234ca506bf13f719f4, zip c31599e3...,
    /path/to/workspace/epl8_SD_p104.zip, builder p104/build_p104.py)**: the 14 T64 tiles (ids 164 165 187 189 191 193 195 197 199 201 2371
    623 120 121 = ART1-14 PROVIA, VELVIA, ASTIA, REALA, ACROS, PRO STD, C.CHROME, C.NEG, SEPIA, ETERNA, E.BLEACH, PRO HI, K.GOLD,
    P.COLOR) redrawn: odd ART slots A (cassette + leader), even slots F (line art); name at rows 37-43 in 5x7 pixel caps (font5.py, +K).
    Quantised to the tile's own indices (can/t64.py): per-row gradient background read from column 3 of the current tile (83 / 84 / 103
    gloss rows 8-10 / 87 / 88 / 90 / 91 / 92 / 94 / 95 / 96), 16, 17 / 18, 4, 5, 6; frame unchanged. Streams 1369-1491 B vs extents
    1611-1646 B; each decodes back exactly; OSD differs from p103 only inside these 14 extents. Preview /path/to/workspace/p104_menu_tiles_preview.png.
    Main = p101 code (RTK) without p103's LVS / RT_0 (frame29); emulator t_frame29 / t_hal29 / t_prow29 on the built main (scenes = p95).
    Other icon families (54x54 badge, strip F1, overlay F2, F3, tile F4, selected SEL, symbols) unchanged for now.
  - **Photo Story Fun Frames "Film" frame**: replace with our Film Edge or add ours (with previews first). Photo Story frame
    strings [V]: 2165 'Combines two or more template images into one image', 2166 'Standard', 2167 'Fun Frames', frame styles
    2168 'White', 2169 'White/White Edge', 2170 'Black', 2171 'Black/Pin-Hole', 2172 'Film', 2173 'Instant', layouts 2174-2177
    (3 / 2 pics). COMMON holds no Photo Story JPEGs (all 29 decodable JPEGs = the 13 Frame pairs, 2 Vintage scratch / dust
    textures 2496x1920 / 2496x1536, a 4096x256 strip, 3 UI pictures) -> the Film frame is drawn by code or from non-JPEG data [I].
- Dropped by the user: Quartz Date / Film Edge in movies (2026-12-06); NOSTALGIC Neg. (Vintage slot gets other films instead).
- (Done: Halation v2 p92, names Soft Focus / Pin Hole / Star Light p92-p93. Dropped earlier: Fisheye (p89), Fisheye live view,
  tone curves.)

## p118 - Polaroid paper colours + Film Edge olive (2026-12-06 evening) - SHA 832a896500564759e797f418d808a1bfabc8bbc7c75b8b42ebe6333b64340518
/path/to/workspace/epl8_SD_p118.zip (zip 3cfa8ed0...), builder p118/build_p118.py (= p117 builder on frame39/). User request [20:55]: "work on paper
colour choice for polaroid frame and after that insert also the olive film frame". Read as: Polaroid white / cream / black (the mock-up
shades the user approved) + a second Film Edge in the Photo Story "Film" frame colour (olive base (52,45,27)) next to the black C1.
- **Selector = three new art-effect values** in every filter's effect menu and value list: 10 Polaroid Cream, 11 Polaroid Black (after
  Polaroid), 12 Film Edge Olive (after Film Edge); list order [0,1,2,4,3,10,11,5,6,7,12,9,8]. Names in strings **1626 / 1630 / 2144**
  (stock "Built-In EVF" / "Built-in EVF Style" / "Button/Dial/Lever" - features the E-PL8 lacks; the manual has neither) =
  "@A094@Polaroid Cream", "@A094@Polaroid Black", "@A097@Film Edge Olive" (inline symbols reused from Polaroid / Film Edge), 29 tables
  (CJK / Thai stock). Unknown [?]: which C3D art-menu icon the camera shows for values 10-12 (icons are value-indexed; 39-41 = "Filter"
  labels if it is base + value), and whether any UI reader of the effect value mis-handles > 9 (both stock decoders seen, Art BKT
  0x21c701 and play-EXIF 0x587f8c, range-check 1..9).
- **Route [V emu]:** the new values derive no stock effect bit, so REC asks EFF for every type-0 art job: 10 / 11 -> code 0x10 (Frame bit
  0x8000 in RT, no record; CLASSIC CHROME | 0x80 keeps its Diorama bits); 12 -> Film record (code 2) without needing 0x300. W0 then asks
  EFF again: design 3 + effect 12 -> 8 (olive), design 0 + effect 10 / 11 -> 6 / 7 (paper).
- **RECOL (c8)** recolours a frame-cache entry's whole colour picture (YUYV words, buffer entry+8, bytes entry+80): paper mode =
  exact white word -> paper word (fast path), others Y' = c + max(Y - 43, 0) m / 256, U / V from the pair's mean Y (cream #f2ede0 ink
  #342e28, black #161616 ink #e8e4dc); olive mode = rebate word BLACKW -> olive word, others get d x w / 256 added with w = clamp((100 - Y)
  x 819 / 256, 0, 256) (dark -> olive base, amber text and cream holes stay). Not repeatable, so: photo paper = own cache key byte 5 0xA6 /
  0xA7 (CMP5 now 0xA2..0xA8), entry byte 6 = design after recolouring, and a later shot on that entry calls RESTORE (stock pictures)
  before W_OLD draws; live-view paper keeps byte 6 = 4, PLV's checksum + 101 x design forces wipe + redraw on a paper change and
  RECOL runs only after a redraw; Film Edge olive: photo key 0xA8, FE repaints fully, then RECOL; live view mark 8 (film-name check for 3
  and 8; Polaroid path restores for marks 2..8 except 4).
- **New cave c8** = body of the IMGPRO_MDL_CREATE_PARAM debug dump 0x1009a0c..0x100a576 (only caller 0x100900c, only when (0x607757ca)
  bit 0; no other branch / pointer into it): entry patched to `ret [d2,d3,a2,a3],24`. W0 moved there (c2 overflowed); 14 value-list
  copies spilled there too. Free after: ~1.6 KB.
- Cost: a photo recolour = ~64 M instructions on the emulator (8 per white word, 7.96 M words on 4:3) - may add a noticeable save delay.
  Cache coherence of CPU writes into frame buffers untested [?] (Halation's CPU-written sprite works).
- Also in p118: **Soft Focus live view 60 fps** on all 14 films (user to-do 21:08).
- Emulator: t_frame39 (old scenes identical to frame33's log apart from step counts; route2 52 cases incl. 14 new; cmp 15 cases; p118
  block: photo cream / black words, keys, marks, RESTORE on reuse, full-size buffer, live view first / same / paper change / plain, olive
  photo + live view, cream after film = restore), t_hal39 ALL OK, t_prow39 294 rows, t_name39 0 fails, t_rate117 on main_p118.
  Main vs p117: caves c2 / c3 tail / c4 / c7 / c8, effect menus, value lists, rate table, 0x1009a0c, relocated call bytes. Recovery: reflash p117.
- **p118 result [H, 2026-12-06 23:04]:** live-view rate fixed (Soft Focus 60 fps too). The live-control effect strip (photo IMG_9265) shows
  Off, Soft Focus, Pin Hole, Light Leak, Polaroid, Star Light - user: "the effects appear only these ones": the new 10 / 11 / 12 do not
  appear (and possibly the entries after Star Light). Being clarified.
- **To-do (user 23:04): check the firmware names and everything added (effect names, film names, version labels, new strings) in every
  language** - the CJK / Thai tables (res 2, 3, 17, 18, 32) were skipped in every string step so far, and res 5 / 27 were short of space
  in v5.
- **p118 details [H, 23:12]:** in the live-control strip, Polaroid Cream / Black come after Polaroid (their names show) but no icon and no
  visible cursor move (the strip's icon lookup knows only values 0-9 [?]); in the menus all three appear. **Cream photo took ~10x longer
  to write, Black got stuck writing (battery out; the photo was fine after restart), Film Edge Olive ~10x longer and its perforations were
  cream - the user wants them black (like the Photo Story film).** Reading [I]: the frame buffers are slow to the CPU (uncached), so
  RECOL's 8 M words x 8 byte accesses took ~10-20 s.
- **p119 (SHA 7fd5795278cebbd1fc684267cfc73ad6343d64fa6d66a43b8489674cc1d4ff3a, zip 83f3fcf6..., /path/to/workspace/epl8_SD_p119.zip, builder
  p119/build_p119.py on frame40):** photo paper = F_FRAME, PFILL (stock DMA fill of the whole colour picture with the paper word; RESTORE
  dropped), W_OLD (text on the paper), PNM, then RECOL of only the 160 rows around the two text lines (PBND: row = offY + top + ((strip -
  128) / 2 & ~15) - 16, every column: ~0.37 M words instead of 8 M). Film Edge olive = FE_ST fills the rebate with OLIVEW (52,45,27), then
  photos recolour rows offY + 48 .. + 272 and offY + PH - 256 .. - 48 (holes and text rows) with the new film mode: neutral pixels map
  linearly black -> olive, cream -> black holes; coloured (amber text / glow) get the olive shift by darkness; live view: whole buffer.
  RECOL / SPAN: each word read once, worked on a stack copy, written once; words equal to the fill are skipped. Column-major layout
  assumed (column x at buffer + 2 x x x aligned height) [V code, not yet seen on the camera: a wrong layout would leave white text boxes
  on cream / black paper]. Emulator t_frame40 (paper 3 aspects x 2 papers: fill value / size, band rows, outside rows untouched, no restore
  on the second shot; live view first / same / change / plain; olive 2 aspects: holes black, base olive, amber kept, outside untouched;
  live-view olive), t_hal40, t_prow40, t_name40 on main_p119. Icons for 10-12 in the strip: not solved (lookup not found yet).
