# E-PL8 p120 / p121: paper-shot hang fix, strip icons for effects 10-12, CJK / Thai names (2026-12-07)

Continues E-PL8_frame_date_strip.md (p118 / p119). Tags: [V] verified with a tool on the file, [I] inference, [H] seen on the camera.

## p119 result [H, test pictures 29] and p120
- Cream paper: normal save time. Black paper: still stuck writing (battery out; photo fine). Olive Film Edge OK but a black bar on the left.
- p120 (SHA 96eb0aaa60c22d632a94d8b8f02cdb7ccca4ce7b33f5d91aa1c0ac714fedc1b3, frame41):
  - Cause of the hang [V code]: the frame-cache builder 0x4618ee adds 1 to entry +176 (refcount) on every call; the job cleanup 0x452624
    releases one through F_REL 0x461d82. The paper path called the builder twice (F_FRAME + W_OLD) -> one leaked reference per paper shot,
    so the next shot that needed the entry waited for ever. Fix: W0 calls F_REL(request, entry) after W_OLD for paper photos.
  - Olive bar: a side mask tile was missing on the left; Film Edge sides are now DMA fills of whole mask columns (SIDEF).
- **p120 result [H, 2026-12-07 00:25, test pictures 29: PC070001-03 Polaroid white / cream / black, PC070004 Film Edge,
  PC070005 Film Edge Olive]: "all works well"** - no hang. Olive takes longer to save (it recolours ~2 M words of hole / text rows on
  the CPU; possible speed-up: black holes as DMA rect fills, recolour only the text rows). On the play-back review screen right after a
  shot, Film Edge / Olive show two faint white spots near the top-left / top-right ends and (olive) one top-left hole missing; the
  saved JPEGs are clean (22 regular holes in both bands, checked [V]) - review preview only, left as is.

## p121 - SHA 05830a2f93427b2c1404f4cde98ae21f05e632ee6343a4ae202d870a0abb94b0
Builder p121/build_p121.py = p120 builder + steps 10 / 11. **Result [H]: see E-PL8_p122_strip_liveview.md.**

### Effect strip / indicator icons for values 10 / 11 / 12 [V]
- The live-control effect strip and the right-hand indicator map effect value -> C3D icon through **B+0xcb3300**: 11 records x 20 B
  {u32 value, u32 large lime (cursor), u32 large white, u32 small lime, u32 small white}; record 0 = sentinel 9876, then values
  0,1,2,4,3,5,6,7,9,8 (icons 157-166 / 137-146 / 77-86 / 29-38). Followed by the mono Color table (+220, 5 records) and Filter table
  (+320). Searched by 7 loops `add 2120368928,aN ... cmp 11,dN` at 0x9acc1a/0x9acc49 (indicator: small icons), 0x9ae8b7/0x9ae8f8,
  0x9ae949/0x9ae98a, 0x9aeac0/0x9aeaf9 (strip: cursor slot = large lime, others large white), 0x9aebdf/0x9aec18, 0x9aece1/0x9aed1a,
  0x9aef71/0x9aefa4. Values 10-12 were not in it -> no icon and no visible cursor in the strip (the p118 symptom).
- C3D icon draw 0xed01a6(d0 = list 0..5, d1 = icon id < 253): descriptor array B+0xf8a680 (list 5 = {B+0xf8a0e0, 180} = the menu icon
  list, 8-B entries {u32 id, u16 rect, u16 group}, linear search, first match wins); groups table B+0xf8a0a0 {rect table, count}: group 0
  sheet 0 (8 rects), 1 sheet 1 (88), 2 sheet 2 (84 at B+0xf89e00); rect = 4 x u16 {x, y bottom-up, w, h}. All rects used; ids 178-249 free.
- Room on the sheets: pixel-identical cells now share one rect - large N / G labels 152->147, 156->151, 172->167, 176->171; ACROS 200
  thumbnails 104-107 -> 103, ACROS 400 109-112 -> 108, ETERNA 123-126 -> 122. Freed rects 18, 22, 38, 42 (80x64) and 50-58, 69-72
  (96x72; 50 / 51 resized to 80x64, 52 / 53 / 55-58 to 56x48; 69-72 spare).
- **12 new icons** (icons121/eff121.py, stock Star-tile template): ids 178 / 179 Cream large white / lime, 180 / 181 Black, 182 / 183 Olive;
  184-189 the small ones. Cream = Polaroid card in cream; Black = black card with a light outline and text lines; Olive = olive rebate with
  black holes (inverse of Film Edge).
- **Space: dead strings of the IMGPRO_MDL_CREATE_PARAM dump, main 0x101860c..0x10193ac (3488 B)** - referenced only by c8's old body
  (no aligned pointer, no instruction immediate elsewhere; 0x10185bc..0x10185f8 and >= 0x10193ac are shared with other dumps and kept).
  Holds the new icon list (192 entries at 0x101860c; descriptor 0xf8a6a8 -> it) and the new 14-record effect table (0x1018c0c; the 7 add
  immediates point there, the 7 bounds are 14).
- Checks [V]: Python model of the C3D lookup: all 180 old icons resolve to identical pixels in p120 and p121; the 12 new ones are the
  generated cells; every icon in the new table resolves.

### Names in every language [V]
- CJK / Thai (res 2 zh-CN, 3 zh-TW, 17 ja, 18 ko, 32 th) now get the same edits as English (film names, ARTn labels, version labels
  200 / 400 / 800) with translated effect names (cjk/names.py). Glyph rule: only characters the table already uses + ASCII (the
  per-language OSD fonts 35-68 are ASCII-only; CJK glyphs come from elsewhere, so unused CJK characters were avoided).
  - zh-CN: 柔焦 / 针孔 / 进光 / 拍立得 / 星光 / 过期胶片 / 光环 / 胶片边框 / 日期印记 / 拍立得 暖白 / 拍立得 黑色 / 胶片边框 褐绿.
  - zh-TW: 柔焦 / 針孔 / 雜光 / 拍立得 / 星光 / 過期底片 / 光環 / 底片邊框 / 日期印記 / 拍立得 暖白 / 拍立得 黑色 / 底片邊框 褐綠.
  - ja: ソフトフォーカス / ピンホール / ライトリーク / ポラロイド / スターライト / 期限切れフィルム / ハレーション / フィルムエッジ /
    デート写し込み / ポラロイド クリーム / ポラロイド ブラック / フィルムエッジ オリーブ.
  - ko: 소프트 포커스 / 핀홀 / 빛샘 / 폴라로이드 / 스타라이트 / 만료 필름 / 할레이션 / 필름 테두리 / 날짜 각인 / 폴라로이드 크림 /
    폴라로이드 블랙 / 필름 테두리 올리브.
  - th: ซอฟต์โฟกัส / รูเข็ม / แสงรั่ว / โพลารอยด์ / แสงดาว / ฟิล์มหมดอายุ / ฮาเลชัน / ขอบฟิล์ม / ประทับวันที่ / โพลารอยด์ ครีม /
    โพลารอยด์ ดำ / ขอบฟิล์ม มะกอก.
- Room: the CJK tables are packed; help texts of features the E-PL8 lacks (built-in EVF / eye sensor, power battery holder, lever) are
  set to "-" in those tables only as far as needed: zh 11 strings (1253 1629 1631 1641 1639 1640 2215 2216 1617 1620 2359), ja 5, ko 6,
  th 0. Tables stay packed (pointers increasing).
- res 5 / 27 now also have the second ARTn label set (1781-1788, 1808, 1809). Audit: every language has every rename.

## Recovery
Battery out, mode dial P, reflash p120 or p117.
