# E-PL8 1.1.0  Quartz Date + Film Edge + light leak on the Frame engine (p78).
# Art effect "Blur Top&Bottom" (picture info +0x49c6) -> Quartz Date, "Blur Left&Right" (+0x49c5) -> Film Edge.
# Photo and live-view jobs (type 0) with a blur bit (0x300) get the Frame bit (0x8000) instead, so the camera builds
# its Polaroid frame picture; W0 then repaints that picture's colour and mask for the chosen design.
# Photo = picture >= 2000 px wide: own cache entry (key byte 5 = 0xA0 | design), repainted for every shot.
# Live view / movie: the entry is shared by the three designs (the session pre-builds it), so W0 repaints it in place
# once and notes the design in entry byte 6 (zero padding of the 180-byte entry); Polaroid repaints the stock frame.
# p77: the design comes from the job's own effect flags, noted by RT (live-view requests come from another request
# builder, 0x49e768, whose request +4 is not the record context, so the picture info cannot be read there).
# p78: live-view Polaroid gets the photo strip's text (date; settings from the live-view builder's picture info, noted at
# its submit call; "Olympus E-PL8"), redrawn when the date or the settings change.  White Edge (flag 0x2000)
# -> light leak (design 5): one of 8 side / corner leaks, picked at random for every photo; live view shows the next one.
# p85: 16 leak looks (leak.LOOKS) from 15 regions (two regions for the double edge, a filled warm veil for the haze); LK moved
# to the c7 cave; Fisheye k = -4 on every art version.
# p86: the design comes from the effect the user picked in the art effect menu for the current art filter (EFF: settings
# 0x9481 / 0x9d11 = art filter, 0x44d1[index] = its effect), not from the job's blur bits (CLASSIC CHROME = the stock Diorama sets
# 0x100 / 0x200 itself; one live-view builder, 0x49e93d, submits without NOTE).  CLASSIC CHROME keeps its Diorama bits, so
# Quartz Date / Film Edge work there too.  Shade Left & Right (effect 9, job flag 0x1000) -> Expired Film (LK family 2).
# p89: Fisheye removed (user, 2026-12-05): the Pin Hole effect is the stock one again (no distortion hooks, its vignette 0x400
# kept, stock name and icon).
	.am33_2
	.include "lpc.inc"                    # live-view Polaroid text: piece numbers and layout constants (pieces.py)

	.set DC_CTX, 0          # imgpro request (hook a0)
	.set DC_ENT, 4          # frame cache entry
	.set DC_X, 8
	.set DC_Y, 10
	.set DC_PC, 12          # piece index inside the set
	.set DC_KIND, 14        # 0 colour picture, 1 mask
	.set DC_PW, 16          # picture (effective: buffer minus 2 x 16-aligned offset)
	.set DC_PH, 18
	.set DC_OX, 20          # picture offset in the buffer (even)
	.set DC_OY, 22
	.set DC_DES, 24         # 2 quartz, 3 film
	.set DC_LV, 26          # 1 live view / movie geometry
	.set DC_YEAR, 28
	.set DC_MON, 30
	.set DC_DAY, 31
	.set DC_STR, 32         # 40 bytes: piece string, 0xfe = space, 0xff = end
	.set DC_TOK, 72         # 32 bytes: settings tokens from T
	.set DC_GEO, 104        # geometry row
	.set DC_JW, 108         # decode: JPEG size for the loader
	.set DC_JH, 110
	.set DC_R12, 112        # decode: destination descriptor +12 .. +18
	.set DC_R14, 114
	.set DC_R16, 116
	.set DC_R18, 118
	.set DC_RPW, 120        # real picture size (before the 2-px rounding of the offsets)
	.set DC_RPH, 122
	.set DC_FL, 134         # p130: byte, 1 = the last GLC decode failed (spare bytes after DC_NM)
	.set DC_NM, 132         # p107: film-name index for PLD (W0's frame has 4 spare bytes after DC_ROW)
	.set LVA_CB, 0x7de42d2d     # request +0 of the art live-view jobs (the live-view module's handler B+0x4d1d0d, p100)
	.set DC_ROW, 124        # PROW: the looked-up piece row {u16 offset / 512, u16 size / 512, u16 w, u16 h | kind << 15}
	.set FEF, 40                     # frame of FPH / FLV: 24 B locals (a1 4, a0 8, A 12, k 16, d1 20) + 4 saved registers
	.set RCF, 40            # p119: RECOL frame (4 saved registers + 24 B locals)
	.set W0F, 168           # W0 frame: args at 4/8, DC at 16..148, 4 saved registers
	.set PHOTO_CB, 0x7de1c4b8   # request +0 of the photo request builder 0x4a9eba (request +4 = record context)
	.set LV_CB, 0x7de0ac2a      # request +0 of the live-view request builders 0x49e768 (its picture info: NOTE, dir+988), 0x49e93d
	.set EFFF, 20               # frame of EFF: 4 saved registers + 4 B
	.set DGF, 24                # frames of the p96 diagnostics helpers
	.set DHF, 40
	.set LVF0, 98           # first live-view Film frame picture (colour 98 + 2k, mask 99 + 2k, k = (pair colour id - 17) / 2)
	.set DCO, 16

	.set G_PBASE, 0         # geometry rows (u16)
	.set G_QDW, 2
	.set G_QPW, 4
	.set G_QK1, 6
	.set G_QK2, 8
	.set G_BAND, 10
	.set G_SIDE, 12
	.set G_CR, 14
	.set G_HW, 16
	.set G_HP, 18
	.set G_HY, 20
	.set G_HN, 22
	.set G_GA, 24
	.set G_TX, 26
	.set G_TY, 28
	.set G_TB, 30

	.set FP0, 22            # pieces inside a set: quartz 0..21 (mask 2v, colour 2v+1), film glyphs from 22
	.set FP_DOT, 32
	.set FP_PLAY, 33
	.set FP_A, 34
	.set FP_M, 35
	.set FP_F, 36
	.set FP_S, 37
	.set FP_SL, 38
	.set FP_I, 39
	.set FP_SS, 40
	.set FP_O, 41
	.set FP_HOLE, 42
	.set FP_CORNER, 43
	.set Z_BAND, 47
	.set Z_SIDE, 48
	.set NTRY, 20                    # p128: decode tries
	.set DLYT, 5                     # p128: dly_tsk ticks between tries
	.set BLACKW, 0x81107f10  # YUYV (18,16,15)
	.set WHITEW, 0x80ff80ff  # the creator's white
	.set OLIVEW, 0x852d762d  # p119: YUYV (52,45,27) Photo Story film base

# ======================= patch sites (exact sizes) =======================
	.section .p_route,"ax"           # 0x450527, 9 bytes: was call 0x45138f ; exthu d0 ; ret [],4
	jmp RT
	nop
	nop
	nop
	nop
	.section .p_hook,"ax"            # 0x452363, 7 bytes: was call W (0x194c20),[d2,d3,a2,a3],136
	call W0,[d2,d3,a2,a3],W0F
	.section .p_cmp,"ax"             # 0x46204e, 11 bytes: was the key byte 4 compare
	call CMP5,[],4
	cmp 1,d0
	bne CMP_NE
	.section .p_pb,"ax"              # 0x44ec57, 7 bytes: was call 0x4618ee,[d2,d3,a2,a3],28 (live-view pre-build)
	call PB,[d2,d3,a2,a3],28
	.section .p_note,"ax"            # 0x49e91a, 7 bytes: was call 0x44e1c3,[d2,d3,a2,a3],40 (live-view request submit)
	call NOTE,[d2,d3,a2,a3],40
	.section .p_dbg,"ax"             # 0x12fb8c, 4 bytes: was add -280,sp = entry of the distortion debug dump (called only when
	ret [d2,d3,a2,a3],16             #   (0x606eb4e8) bit 0 is set, by 0x12f6f5 / 0x12fa12 with call [d2,d3,a2,a3],16): returns at once,
	nop                              #   its body 0x12fb90..0x130a66 is the seg0 cave .c7

# ======================= cave in segment 2 =======================
	.section .c2,"ax"

# ---- design records: 2 words (job | design) in the unused words 0 and 1 of RAM directory entry 61 (res0); word 3 = the
#      live-view builder's picture info (NOTE); byte 0 of word 2 = the Film Edge frame counter
	.macro RMS off                   # forget slot \off if it is job d3
	mov (\off,a3),d0
	and ~3,d0
	cmp d3,d0
	bne 1f
	clr d0
	mov d0,(\off,a3)
1:
	.endm
	.macro LKS off                   # slot \off is job d3: d2 = its design code (1 Quartz, 2 Film, 3 leak), slot cleared
	mov (\off,a3),d0
	mov d0,d1
	and ~3,d1
	cmp d3,d1
	bne 1f
	and 3,d0
	mov d0,d2
	clr d0
	mov d0,(\off,a3)
1:
	.endm
# LOOK(a0 = request = job + 4) -> d0 = design noted for the job (0 = none); the record is used up
LOOK:	mov a0,d3
	add -4,d3
	call DIR60,[],4
	add 16,a0
	mov a0,a3
	clr d2
	LKS 0
	LKS 4
	mov d2,d0                        # code -> design: 1 -> 2, 2 -> 3, 3 -> 5
	cmp 0,d0
	beq LK_0
	inc d0
	cmp 4,d0
	bne LK_0
	inc d0
LK_0:	ret [d2,d3,a2,a3],24

# ---- live-view pre-build: the key's byte 5 is not initialised there; make it 0, then the stock builder
PB:	clr d0
	movbu d0,(5,a1)
	jmp F_FRAME

# ---- frame cache key compare, bytes 4 and 5 (0xA2..0xA8 = photo design marker, anything else counts as 0)
CMP5:	movbu (4,a2),d1
	movbu (4,a3),d0
	cmp d0,d1
	bne C5_NE
	movbu (5,a2),d1
	cmp 0xa2,d1
	bcs C5_1
	cmp 0xa8,d1
	bls C5_2
C5_1:	clr d1
C5_2:	movbu (5,a3),d0
	cmp 0xa2,d0
	bcs C5_3
	cmp 0xa8,d0
	bls C5_4
C5_3:	clr d0
C5_4:	cmp d0,d1
	bne C5_NE
	mov 1,d0
	ret [],4
C5_NE:	clr d0
	ret [],4

	.section .c8,"ax"                # p118: W0 moved to the c8 cave (it grew)
# ---- W0(a0 = request, a1 = key) -> a0 = frame cache entry
W0:	mov a0,(DCO+DC_CTX,sp)
	mov a1,a3
	call LOOK,[d2,d3,a2,a3],24       # design noted by RT from this job's flags
	mov d0,d2
	cmp 0,d2
	bne W0_D
	mov (DCO+DC_CTX,sp),a0           # none: photo requests only, the picture info P = (124, (4, request))
	mov (a0),d0
	cmp PHOTO_CB,d0
	bne W0_D
	mov (4,a0),a2
	cmp 0,a2
	beq W0_D
	mov (124,a2),a2
	cmp 0,a2
	beq W0_D
	movbu (0x49c6,a2),d0
	cmp 0,d0
	beq W0_1
	mov 2,d2
	bra W0_D
W0_1:	movbu (0x49c5,a2),d0
	cmp 0,d0
	beq W0_D
	mov 3,d2
W0_D:	cmp 3,d2                         # p118: the effect refines the design: Film Edge olive (12) = 8, Polaroid cream (10) /
	beq W0_E                         #   black (11) = 6 / 7 (W0 runs after RT, so the effect is the one the job was routed for)
	cmp 0,d2
	bne W0_D2
W0_E:	call EFF,[d2,d3,a2,a3],EFFF
	cmp 3,d2
	bne W0_E1
	cmp 12,d0
	bne W0_D2
	mov 8,d2
	bra W0_D2
W0_E1:	cmp 10,d0
	bcs W0_D2
	cmp 11,d0
	bhi W0_D2
	mov d0,d2
	add -4,d2
W0_D2:	movhu d2,(DCO+DC_DES,sp)
	cmp 0,d2
	beq W0_PO
	cmp 6,d2
	bcs W0_Q
	cmp 7,d2
	bhi W0_Q
	# ---- Polaroid (paper 6 / 7 too): the stock path (strip on photos), then undo a live-view repaint
W0_PO:	clr d0
	cmp 0,d2
	beq W0_P0
	mov (DCO+DC_CTX,sp),a0           # p118 paper on a photo: own cache entry (key byte 5 = 0xA6 / 0xA7); an entry recoloured
	mov (a0),d1                      #   by an earlier shot gets the stock pictures back first (RECOL is not repeatable)
	cmp PHOTO_CB,d1
	bne W0_P0
	mov d2,d0
	or 0xa0,d0
	movbu d0,(5,a3)
	mov a3,a1
	call F_FRAME,[d2,d3,a2,a3],28
	cmp 0,a0
	beq W0_OUT
	mov a0,(DCO+DC_ENT,sp)
	mov sp,a0                        # p119: the whole colour picture = paper (DMA fill); W_OLD then draws the text on it
	add DCO,a0
	mov d2,d0
	call PFILL,[d2,d3,a2,a3],24
	bra W0_P1
W0_P0:	movbu d0,(5,a3)
W0_P1:	mov (DCO+DC_CTX,sp),a0
	mov a3,a1
	call W_OLD,[d2,d3,a2,a3],136
	cmp 0,a0
	beq W0_OUT
	mov a0,(DCO+DC_ENT,sp)
	cmp 6,d2                         # p120: paper photo: W0 took its own reference with F_FRAME above; give it back (each builder
	bcs W0_P3                        #   call adds one to entry +176, the job cleanup 0x452624 releases one: p118 / p119 leaked an
	mov (DCO+DC_CTX,sp),a1           #   entry per paper shot and the second one hung the camera)
	mov (a1),d0
	cmp PHOTO_CB,d0
	bne W0_P3
	mov a0,a1
	mov (DCO+DC_CTX,sp),a0
	call F_REL,[a2,a3],12
	mov (DCO+DC_ENT,sp),a0
W0_P3:
	mov sp,a0                        # p105: photos: the film name under the date
	add DCO,a0
	call PNM,[d2,d3,a2,a3],40
	cmp 6,d2                         # p118: paper photo: recolour the whole colour picture, note it in entry byte 6
	bcs W0_P2
	mov (DCO+DC_CTX,sp),a0
	mov (a0),d0
	cmp PHOTO_CB,d0
	bne W0_P2
	mov sp,a0                        # p119: recolour only the two text lines (160 rows of every column)
	add DCO,a0
	call PBND,[d2,d3,a2,a3],40
	mov d0,d1
	mov 160,d0
	mov d0,(4,sp)
	mov 0,a1
	mov (DCO+DC_ENT,sp),a0
	mov d2,d0
	call RECOL,[d2,d3,a2,a3],RCF
	mov (DCO+DC_ENT,sp),a0
	movbu d2,(6,a0)
	bra W0_RET
W0_P2:	mov (DCO+DC_ENT,sp),a0
	movbu (6,a0),d0                  # live-view entry painted as Quartz (2) / Film (3) / leak (5) / olive (8): stock Polaroid
	cmp 2,d0
	bcs W0_PT
	cmp 8,d0
	bhi W0_PT
	cmp 4,d0
	beq W0_PT
	mov sp,a0
	add DCO,a0
	call RESTORE,[d2,d3,a2,a3],48
	mov (DCO+DC_ENT,sp),a0
	clr d0
	movbu d0,(6,a0)
W0_PT:	mov sp,a0                        # live view: the strip text
	add DCO,a0
	call PLV,[d2,d3,a2,a3],32
	bra W0_RET
W0_Q:	clr d0                           # picture size of the key, as the frame creator asks for it
	movhu d0,(DCO+DC_PW,sp)
	movhu d0,(DCO+DC_PH,sp)
	movhu (a3),d0
	movbu (3,a3),d1
	mov d1,(4,sp)
	movbu (4,a3),d1
	mov d1,(8,sp)
	movbu (2,a3),d1
	mov sp,a0
	add DCO+DC_PW,a0
	mov sp,a1
	add DCO+DC_PH,a1
	call F_SIZE,[d2,d3,a2,a3],24
	movhu (DCO+DC_PW,sp),d0
	movhu d0,(DCO+DC_RPW,sp)
	movhu (DCO+DC_PH,sp),d0
	movhu d0,(DCO+DC_RPH,sp)
	mov 1,d3                         # d3 = 1: live view / movie, unless the picture is >= 2000 wide
	clr d0
	movhu (DCO+DC_PW,sp),d1
	cmp 2000,d1
	bcs W0_K
	clr d3
	mov d2,d0
	cmp 8,d0                         # p128: olive photos share the Film Edge photo entry (key 0xA3): both redraw everything,
	bne W0_K0                        #   and a second full-size entry (0xA8) only took memory from the save / decoder pool
	mov 3,d0
W0_K0:	or 0xa0,d0
W0_K:	movbu d0,(5,a3)
	movhu d3,(DCO+DC_LV,sp)
	mov (DCO+DC_CTX,sp),a0
	mov a3,a1
	call F_FRAME,[d2,d3,a2,a3],28
	cmp 0,a0
	beq W0_OUT
	mov a0,(DCO+DC_ENT,sp)
	mov a0,a2
	cmp 0,d3
	beq W0_DR
	cmp 5,d2                         # live view: leak decides itself (it shows the next variant)
	beq W0_DR
	movbu (6,a2),d0                  # live view: already showing this design?
	cmp d2,d0
	bne W0_DR
	cmp 3,d2                         # p107: Film Edge (p118: or olive): and the same film name (entry byte 7, FNM)?
	beq W0_NM
	cmp 8,d2
	bne W0_RET
W0_NM:
	mov (DCO+DC_CTX,sp),a0
	call NMK,[],4
	movbu (7,a2),d1
	cmp d0,d1
	beq W0_RET
W0_DR:	movhu (20,a2),d0                 # offsets of the picture in the buffer, rounded down to even
	movhu (DCO+DC_PW,sp),d1
	sub d1,d0
	bcc W0_X
	clr d0
W0_X:	lsr 1,d0
	and ~1,d0
	movhu d0,(DCO+DC_OX,sp)
	add d0,d0
	movhu (20,a2),d1
	sub d0,d1
	movhu d1,(DCO+DC_PW,sp)
	movhu (22,a2),d0
	movhu (DCO+DC_PH,sp),d1
	sub d1,d0
	bcc W0_Y
	clr d0
W0_Y:	lsr 1,d0
	and ~1,d0
	movhu d0,(DCO+DC_OY,sp)
	add d0,d0
	movhu (22,a2),d1
	sub d0,d1
	movhu d1,(DCO+DC_PH,sp)
	mov GEO_ST,a0
	cmp 0,d3
	beq W0_G
	mov GEO_LV,a0
W0_G:	mov a0,(DCO+DC_GEO,sp)
	mov sp,a0
	add DCO+DC_YEAR,a0
	call F_DATE,[],4
	mov sp,a0
	add DCO,a0
	call DSTR,[d2,d3,a2,a3],24
	mov sp,a0
	add DCO,a0
	cmp 2,d2
	bne W0_FE
	call QZ,[d2,d3,a2,a3],24
	bra W0_M
W0_FE:	cmp 5,d2
	beq W0_LK
	call FE,[d2,d3,a2,a3],24
	cmp 8,d2                         # p118: olive film base (p119: FE filled the rebate olive; photos: only the hole / text rows)
	bne W0_M
	cmp 0,d3
	beq W0_OB
	mov sp,a0                        # p130: live view: only the rebate (bands, sides + corners), not the whole buffer
	add DCO,a0
	call LVOR,[d2,d3,a2,a3],48
	bra W0_M
W0_OB:	bra W0_M                         # p125: olive photo: holes filled black by GLH, glyph cells recoloured by GLCO as decoded
W0_LK:	call LK,[d2,d3,a2,a3],40
W0_M:	cmp 0,d3
	beq W0_RET
	mov (DCO+DC_ENT,sp),a0
	movbu d2,(6,a0)
W0_RET:	mov (DCO+DC_ENT,sp),a0
W0_OUT:	ret [d2,d3,a2,a3],W0F

	.section .c4,"ax"
# ---- RESTORE(a0 = DC with CTX, ENT): paint the stock Polaroid pictures again, exactly as the frame creator does
RESTORE: mov a0,a3
	mov (DC_ENT,a3),a2
	mov a2,a0                        # pair lookup -> sp+16: +4 W, +6 H, +8 colour id, +10 mask id
	mov sp,a1
	add 16,a1
	call PAIR,[d2,d3,a2,a3],28
	extbu d0
	cmp 0,d0
	beq RS_E
	clr d0
	movhu d0,(DC_PW,a3)
	movhu d0,(DC_PH,a3)
	movhu (a2),d0                    # picture size of the entry's key
	movbu (3,a2),d1
	mov d1,(4,sp)
	movbu (4,a2),d1
	mov d1,(8,sp)
	movbu (2,a2),d1
	mov a3,a0
	add DC_PW,a0
	mov a3,a1
	add DC_PH,a1
	call F_SIZE,[d2,d3,a2,a3],24
	extbu d0
	cmp 0,d0
	beq RS_E
	movhu (20,a2),d0                 # destination: buffer, picture centred in it
	movhu d0,(DC_R12,a3)
	movhu (22,a2),d0
	movhu d0,(DC_R14,a3)
	movhu (DC_PW,a3),d0
	movhu d0,(DC_R16,a3)
	movhu (DC_PH,a3),d0
	movhu d0,(DC_R18,a3)
	movhu (20,sp),d0
	movhu d0,(DC_JW,a3)
	movhu (22,sp),d0
	movhu d0,(DC_JH,a3)
	clr d1                           # colour: white, then the colour JPEG
	mov WHITEW,d0
	mov a3,a0
	call FILL,[d2,d3,a2,a3],24
	movhu (24,sp),d0
	clr d1
	mov a3,a0
	call GLC,[d2,d3,a2,a3],144
	mov 1,d1                         # mask: 0, then the mask JPEG
	clr d0
	mov a3,a0
	call FILL,[d2,d3,a2,a3],24
	movhu (26,sp),d0
	mov 1,d1
	mov a3,a0
	call GLC,[d2,d3,a2,a3],144
RS_E:	ret [d2,d3,a2,a3],48
	.section .c2,"ax"

# ---- DSTR(a0 = DC): DC.str = d d 10 m m 10 y y y y 0xff (digit values, 10 = '.')
DSTR:	mov a0,a3
	mov a3,a2
	add DC_STR,a2
	movbu (DC_DAY,a3),d0
	call DIV10,[],4
	movbu (DC_MON,a3),d0
	call DIV10,[],4
	movhu (DC_YEAR,a3),d0
	mov 100,d1
	ext d0
	div d1,d0                        # d0 = year / 100, mdr = year % 100
	mov mdr,d2
	call DIV10N,[],4
	mov d2,d0
	call DIV10N,[],4
	mov 0xff,d0
	movbu d0,(a2)
	ret [d2,d3,a2,a3],24
# DIV10(d0 = value, a2 = ptr): writes tens, units, 10; a2 += 3.  DIV10N: tens, units; a2 += 2
DIV10:	mov 10,d1
	ext d0
	div d1,d0
	movbu d0,(a2)
	mov mdr,d0
	movbu d0,(1,a2)
	mov 10,d0
	movbu d0,(2,a2)
	add 3,a2
	ret [],4
DIV10N:	mov 10,d1
	ext d0
	div d1,d0
	movbu d0,(a2)
	mov mdr,d0
	movbu d0,(1,a2)
	add 2,a2
	ret [],4

# ---- FILL(a0 = DC, d1 = kind, d0 = 32-bit value): whole colour picture or mask (as the creator does)
FILL:	mov a0,a3
	mov (DC_ENT,a3),a2
	add 8,a2
	cmp 0,d1
	beq FL_0
	add 84,a2
FL_0:	mov d0,d1
	mov (a2),a0
	mov (72,a2),d0
	call F_FILL,[d2,d3,a2,a3],60
	ret [d2,d3,a2,a3],24

	.section .c4,"ax"
# ---- GL(a0 = DC): piece DC.pc of the DC's set at picture position (DC.x, DC.y); GLB: at buffer position (DC.x, DC.y)
#      The piece's {addr, size} goes into RAM directory entry 60 of the frame picture bank, the loader reads id 60.
GL:	mov a0,a3
	movhu (DC_OX,a3),d2
	movhu (DC_OY,a3),d3
	bra GL_1
GLB:	mov a0,a3
	clr d2
	clr d3
GL_1:	movhu (DC_X,a3),d0
	add d0,d2                        # d2 = x in the buffer
	movhu (DC_Y,a3),d0
	add d0,d3                        # d3 = y in the buffer
	movhu (DC_PC,a3),d0
	mov (DC_GEO,a3),a1
	movhu (G_PBASE,a1),d1
	add d1,d0
	call PROW,[d2],8                   # a2 = row: u16 offset / 512, u16 size / 512, u16 w, u16 h | kind << 15
	movhu (4,a2),d0                  # w
	movhu d0,(DC_JW,a3)
	movhu d0,(DC_R16,a3)
	add d2,d0                        # inside the buffer?
	mov (DC_ENT,a3),a0
	movhu (20,a0),d1
	cmp d1,d0
	bhi GL_E
	movhu (6,a2),d0
	and 0x7fff,d0                    # h
	movhu d0,(DC_JH,a3)
	movhu d0,(DC_R18,a3)
	add d3,d0
	movhu (22,a0),d1
	cmp d1,d0
	bhi GL_E
	add d2,d2                        # +12 = 2x + w, +14 = 2y + h
	movhu (DC_JW,a3),d0
	add d0,d2
	movhu d2,(DC_R12,a3)
	add d3,d3
	movhu (DC_JH,a3),d0
	add d0,d3
	movhu d3,(DC_R14,a3)
	call DIR60,[],4
	movhu (a2),d0
	asl 9,d0
	add PIECE0,d0
	mov d0,(a0)
	movhu (2,a2),d0
	asl 9,d0
	mov d0,(4,a0)
	movhu (6,a2),d1
	lsr 15,d1
	mov 60,d0
	mov a3,a0
	call GLCO,[d2,d3,a2,a3],48       # p125: GLC + olive-photo recolour of the decoded cell
	call DIR60,[],4
	clr d0
	mov d0,(a0)
	mov d0,(4,a0)
GL_E:	ret [d2,d3,a2,a3],24
# ---- GLC(a0 = DC, d0 = picture id, d1 = kind): load id (DC.jw x DC.jh) and decode it into the entry's colour
#      picture or mask with the destination descriptor's +12 .. +18 = DC.r12 .. r18 (as the p56 glyph code G)

# ---- ZR(a0 = DC, d0 = tile piece, d2 = w, d3 = h): cover the mask rectangle at buffer (DC.x, DC.y) with the
#      all-zero tile, repeated (the last tile of a row / column is moved back so it ends at the edge)
ZR:	mov a0,a3
	movhu d0,(DC_PC,a3)
	mov (DC_GEO,a3),a0
	movhu (G_PBASE,a0),d1
	add d1,d0
	call PROW,[d2],8
	movhu (4,a2),d0
	mov d0,(20,sp)                   # tile w
	movhu (6,a2),d1
	and 0x7fff,d1
	mov d1,(24,sp)                   # tile h
	cmp d0,d2
	bcs ZR_E
	cmp d1,d3
	bcs ZR_E
	movhu (DC_X,a3),d0
	mov d0,(8,sp)                    # x0
	add d2,d0
	mov (20,sp),d1
	sub d1,d0
	mov d0,(12,sp)                   # last x
	movhu (DC_Y,a3),d0
	add d3,d0
	mov (24,sp),d1
	sub d1,d0
	mov d0,(16,sp)                   # last y
	movhu (DC_Y,a3),d3
ZR_Y:	mov (16,sp),d0
	cmp d0,d3
	bls ZR_Y1
	mov d0,d3
ZR_Y1:	movhu d3,(DC_Y,a3)
	mov (8,sp),d2
ZR_X:	mov (12,sp),d0
	cmp d0,d2
	bls ZR_X1
	mov d0,d2
ZR_X1:	movhu d2,(DC_X,a3)
	mov a3,a0
	call GLB,[d2,d3,a2,a3],24
	mov (12,sp),d0
	cmp d0,d2
	beq ZR_XE
	mov (20,sp),d0
	add d0,d2
	bra ZR_X
ZR_XE:	mov (16,sp),d0
	cmp d0,d3
	beq ZR_E
	mov (24,sp),d0
	add d0,d3
	bra ZR_Y
ZR_E:	ret [d2,d3,a2,a3],48

# ---- PLV(a0 = DC with CTX, ENT): live-view Polaroid strip text, laid out like the photo strip (date at the left margin;
#      settings line over "Olympus E-PL8" right-aligned, divider before them).  Entry byte 6 = 4 while drawn, byte 7 =
#      checksum of what was drawn; redrawn (after a white fill) only when it changes.  Photos / movie: nothing.
PLV:	mov a0,a3
	mov (DC_ENT,a3),a2
	movbu (2,a2),d0
	cmp 0,d0
	bne PL_E
	clr d0
	movhu d0,(DC_PW,a3)
	movhu d0,(DC_PH,a3)
	movhu (a2),d0
	movbu (3,a2),d1
	mov d1,(4,sp)
	movbu (4,a2),d1
	mov d1,(8,sp)
	movbu (2,a2),d1
	mov a3,a0
	add DC_PW,a0
	mov a3,a1
	add DC_PH,a1
	call F_SIZE,[d2,d3,a2,a3],24
	movhu (DC_PW,a3),d0
	cmp 0,d0
	beq PL_E
	cmp 1024,d0
	bhi PL_E
	movhu (20,a2),d1                 # picture offset in the buffer (even)
	sub d0,d1
	bcs PL_E
	lsr 1,d1
	and ~1,d1
	movhu d1,(DC_OX,a3)
	movhu (22,a2),d1
	movhu (DC_PH,a3),d0
	sub d0,d1
	bcs PL_E
	lsr 1,d1
	and ~1,d1
	movhu d1,(DC_OY,a3)
	mov GEO_LP,a0
	mov a0,(DC_GEO,a3)
	mov a3,a0
	add DC_YEAR,a0
	call F_DATE,[],4
	mov a3,a0
	call DSTR,[d2,d3,a2,a3],24
	mov 0xff,d0
	movbu d0,(DC_TOK,a3)
	call DIR60,[],4
	mov (28,a0),a0                   # picture info of the live-view request builder
	cmp 0,a0
	beq PL_1
	mov a3,a1
	add DC_TOK,a1
	call T_TOK,[d2,d3,a2,a3],24
PL_1:	mov a3,a0                        # checksum: date (10) + tokens up to 255
	add DC_STR,a0
	call CSUM,[d2,d3,a2,a3],24
	mov d0,(12,sp)                   # p107: + 37 x the film-name index (NMK), so a film change redraws
	mov (DC_CTX,a3),a0
	call NMK,[],4
	movbu d0,(DC_NM,a3)
	mov 37,d1
	mul d1,d0
	mov (12,sp),d1
	add d1,d0
	movhu (DC_DES,a3),d1             # p118: + 101 x the paper design (6 / 7), so a paper change redraws
	mov 101,d2
	mul d2,d1
	add d1,d0
	extbu d0
	movbu (6,a2),d1
	cmp 4,d1
	bne PL_D
	movbu (7,a2),d1
	cmp d0,d1
	beq PL_E
	mov d0,(12,sp)
	clr d1                           # wipe the old text (the Polaroid colour picture is plain white)
	mov WHITEW,d0
	mov a3,a0
	call FILL,[d2,d3,a2,a3],24
	mov (12,sp),d0
PL_D:	movbu d0,(7,a2)
	mov 4,d0
	movbu d0,(6,a2)
	mov a3,a0
	call PLD,[d2,d3,a2,a3],40
	movhu (DC_DES,a3),d0             # p118: paper: recolour the freshly drawn picture (white + text only)
	cmp 6,d0
	bcs PL_E
	clr d1
	mov d1,(4,sp)
	mov 0,a1
	mov (DC_ENT,a3),a0
	call RECOL,[d2,d3,a2,a3],RCF
PL_E:	ret [d2,d3,a2,a3],32

	.section .c3,"ax"
# ---- FE(a0 = DC): film edge
FE:	mov a0,a3
	movhu (DC_LV,a3),d0               # live view (<= 640 wide): the whole static frame as one picture pair
	cmp 0,d0
	beq FE_ST
	movhu (DC_RPW,a3),d0
	cmp 640,d0
	bhi FE_ST
	call LVF,[d2,d3,a2,a3],48
	cmp 0,d0
	beq FE_ST
	mov (DC_GEO,a3),a2
	bra FE_NH
FE_ST:	mov BLACKW,d0                     # colour picture: rebate black (p119: olive for design 8)
	movhu (DC_DES,a3),d1
	cmp 8,d1
	bne FE_S1
	mov OLIVEW,d0
FE_S1:	mov 0,d1
	call FILL,[d2,d3,a2,a3],24
	mov 1,d1                          # mask: all photo, then the rebate bands and sides
	mov -1,d0
	mov a3,a0
	call FILL,[d2,d3,a2,a3],24
	mov (DC_GEO,a3),a2
	clr d0                            # top band, whole buffer width
	movhu d0,(DC_X,a3)
	movhu (DC_OY,a3),d0
	movhu d0,(DC_Y,a3)
	mov (DC_ENT,a3),a0
	movhu (20,a0),d2
	movhu (G_BAND,a2),d3
	mov Z_BAND,d0
	mov a3,a0
	call ZR,[d2,d3,a2,a3],48
	clr d0                            # bottom band
	movhu d0,(DC_X,a3)
	movhu (DC_OY,a3),d0
	movhu (DC_PH,a3),d1
	add d1,d0
	sub d3,d0
	movhu d0,(DC_Y,a3)
	mov Z_BAND,d0
	mov a3,a0
	call ZR,[d2,d3,a2,a3],48
	movhu (DC_OX,a3),d0               # p120: left / right side = whole mask columns: DMA fills (SIDEF) instead of tile decodes
	movhu (G_SIDE,a2),d1              #   (one side tile went missing on a camera photo: the photo showed through)
	mov a3,a0
	call SIDEF,[d2,d3,a2,a3],24
	movhu (DC_OX,a3),d0
	movhu (DC_PW,a3),d1
	add d1,d0
	movhu (G_SIDE,a2),d1
	sub d1,d0
	movhu (G_SIDE,a2),d1
	mov a3,a0
	call SIDEF,[d2,d3,a2,a3],24
	# rounded window corners (picture coordinates from here on)
	movhu (G_SIDE,a2),d0
	movhu d0,(DC_X,a3)
	movhu (G_BAND,a2),d0
	movhu d0,(DC_Y,a3)
	mov FP_CORNER,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24          # top left
	movhu (DC_PW,a3),d0
	movhu (G_SIDE,a2),d1
	sub d1,d0
	movhu (G_CR,a2),d1
	sub d1,d0
	movhu d0,(DC_X,a3)
	mov FP_CORNER+1,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24          # top right
	movhu (DC_PH,a3),d0
	movhu (G_BAND,a2),d1
	sub d1,d0
	movhu (G_CR,a2),d1
	sub d1,d0
	movhu d0,(DC_Y,a3)
	mov FP_CORNER+3,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24          # bottom right
	movhu (G_SIDE,a2),d0
	movhu d0,(DC_X,a3)
	mov FP_CORNER+2,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24          # bottom left
	# sprocket holes: n = (W - HN) / HP + 1, centred, every HP px, HY px from both edges
	movhu (DC_PW,a3),d0
	movhu (G_HN,a2),d1
	cmp d1,d0
	bls FE_NH
	sub d1,d0
	movhu (G_HP,a2),d1
	clr d2
	mov d2,mdr
	divu d1,d0
	mov d0,d2                         # d2 = n - 1
	movhu (G_HP,a2),d1
	mul d2,d1                         # d1 = (n-1) * HP
	movhu (G_HW,a2),d0
	add d0,d1                         # span
	movhu (DC_PW,a3),d0
	sub d1,d0
	lsr 1,d0
	and ~7,d0
	movhu d0,(DC_X,a3)
	inc d2                            # n
	mov FP_HOLE,d0
	movhu (DC_DES,a3),d1              # p126b: olive photos use the olive / black hole piece (slot 48), straight from FE
	cmp 8,d1
	bne FE_HP
	movhu (DC_LV,a3),d1
	cmp 0,d1
	bne FE_HP
	mov Z_SIDE,d0
FE_HP:	movhu d0,(DC_PC,a3)
FE_H:	movhu (G_HY,a2),d0
	movhu d0,(DC_Y,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
	mov a3,a0
	call HOLC,[d2,d3,a2,a3],48       # p130: olive photo hole whose decode failed -> black fills
	movhu (DC_PH,a3),d0
	movhu (G_HY,a2),d1
	sub d1,d0
	movhu (G_HW,a2),d1
	sub d1,d0
	movhu d0,(DC_Y,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
	mov a3,a0
	call HOLC,[d2,d3,a2,a3],48
	movhu (DC_X,a3),d0
	movhu (G_HP,a2),d1
	add d1,d0
	movhu d0,(DC_X,a3)
	add -1,d2
	bne FE_H
FE_NH:	# top left: "> dd.mm.yyyy"
	mov a3,a2
	add DC_STR,a2
	mov 10,d1                         # move the 10 date values up by 2 and map them to film pieces
FE_D:	add -1,d1
	mov a2,a0
	add d1,a0
	movbu (a0),d0
	add FP0,d0
	movbu d0,(2,a0)
	cmp 0,d1
	bne FE_D
	mov FP_PLAY,d0
	movbu d0,(a2)
	mov 0xfe,d0
	movbu d0,(1,a2)
	mov 0xff,d0
	movbu d0,(12,a2)
	mov (DC_GEO,a3),a2
	movhu (G_TX,a2),d0
	movhu d0,(DC_X,a3)
	movhu (G_TY,a2),d0
	movhu d0,(DC_Y,a3)
	mov a3,a0
	call TX,[d2,d3,a2,a3],24
	mov a3,a0                         # p95: "OLYMPUS  E-PL8" centred in the top band (p107: or the live-view diagnostics)
	call FMOD,[d2,d3,a2,a3],24
	# frame number 1..36 (one roll, counts Film Edge photos since power-on; live view shows the next one),
	# top right: "N", bottom right: "NA >"
	call DIR60,[],4                   # the counter lives in the unused words of res0 directory entry 61 (RAM)
	add 24,a0
	movbu (a0),d0
	cmp 36,d0
	bcs FE_F
	clr d0
FE_F:	inc d0
	movhu (DC_LV,a3),d1
	cmp 0,d1
	bne FE_F0
	movbu d0,(a0)
FE_F0:	mov a3,a2
	add DC_STR,a2
	mov 10,d1
	ext d0
	div d1,d0
	mov mdr,d1
	cmp 0,d0
	beq FE_F1
	add FP0,d0
	movbu d0,(a2)
	inc a2
FE_F1:	add FP0,d1
	movbu d1,(a2)
	mov 0xff,d0
	movbu d0,(1,a2)
	mov (DC_GEO,a3),a0
	movhu (G_TX,a0),d1
	movhu (DC_PW,a3),d0
	sub d1,d0
	movhu d0,(DC_X,a3)
	movhu (G_TY,a0),d0
	movhu d0,(DC_Y,a3)
	mov a3,a0
	call TXR,[d2,d3,a2,a3],24
	mov FP_A,d0                       # append "A >" to the number
	movbu d0,(1,a2)
	mov 0xfe,d0
	movbu d0,(2,a2)
	mov FP_PLAY,d0
	movbu d0,(3,a2)
	mov 0xff,d0
	movbu d0,(4,a2)
	mov (DC_GEO,a3),a0
	movhu (G_TX,a0),d1
	movhu (DC_PW,a3),d0
	sub d1,d0
	movhu d0,(DC_X,a3)
	movhu (G_TB,a0),d1
	movhu (DC_PH,a3),d0
	sub d1,d0
	movhu d0,(DC_Y,a3)
	mov a3,a0
	call TXR,[d2,d3,a2,a3],24
	# bottom left (photos): the shooting settings, from the Polaroid strip's token writer T
	movhu (DC_LV,a3),d0
	cmp 0,d0
	bne FE_N
	mov (DC_CTX,a3),a0
	mov (a0),d0
	cmp PHOTO_CB,d0
	bne FE_E
	mov (4,a0),a0
	cmp 0,a0
	beq FE_E
	mov (124,a0),a0
	cmp 0,a0
	beq FE_E
	mov a3,a1
	add DC_TOK,a1
	call T_TOK,[d2,d3,a2,a3],24
	mov a3,a1                         # expand tokens -> film pieces
	add DC_TOK,a1
	mov a3,a2
	add DC_STR,a2
FE_T:	movbu (a1),d0
	cmp 16,d0
	bhi FE_TE                          # 255 = end (or anything unknown)
	asl2 d0
	mov TOKMAP,a0
	add d0,a0
	movbu (a0),d1                      # count
FE_TC:	inc a0
	movbu (a0),d0
	movbu d0,(a2)
	inc a2
	add -1,d1
	bne FE_TC
	inc a1
	mov a3,a0
	add DC_STR+36,a0
	cmp a0,a2
	bcs FE_T
FE_TE:	mov 0xff,d0
	movbu d0,(a2)
	mov (DC_GEO,a3),a0
	movhu (G_TX,a0),d0
	movhu d0,(DC_X,a3)
	movhu (G_TB,a0),d1
	movhu (DC_PH,a3),d0
	sub d1,d0
	movhu d0,(DC_Y,a3)
	mov a3,a0
	call TX,[d2,d3,a2,a3],24
FE_N:	mov a3,a0                         # p105 / p107: the film name, centred in the bottom band (photos and live view)
	call FNM,[d2,d3,a2,a3],24
FE_E:	ret [d2,d3,a2,a3],24

	.section .c5,"ax"                # segment 5 tail
# ---- LVF(a0 = DC) -> d0 = 1 if the live-view Film frame pair for this picture was decoded (scaled into the picture
#      rect, exactly like the stock Polaroid pair), 0 if there is none for this size
LVF:	mov a0,a3
	mov (DC_ENT,a3),a0
	mov sp,a1
	add 16,a1
	call PAIR,[d2,d3,a2,a3],28       # sp+16: +4 W, +6 H, +8 colour id
	extbu d0
	cmp 0,d0
	beq LV_N
	movhu (24,sp),d0
	add -17,d0
	cmp 8,d0
	bhi LV_N
	btst 1,d0
	bne LV_N
	add LVF0,d0
	mov d0,d2                        # colour piece
	call PROW,[d2],8
	movhu (4,a2),d0                  # the stored picture must have the pair's JPEG size
	movhu (20,sp),d1
	cmp d1,d0
	bne LV_N
	movhu (6,a2),d0
	and 0x7fff,d0
	movhu (22,sp),d1
	cmp d1,d0
	bne LV_N
	movhu (20,sp),d0
	movhu d0,(DC_JW,a3)
	movhu (22,sp),d0
	movhu d0,(DC_JH,a3)
	mov (DC_ENT,a3),a0               # destination: buffer, real picture centred in it
	movhu (20,a0),d0
	movhu d0,(DC_R12,a3)
	movhu (22,a0),d0
	movhu d0,(DC_R14,a3)
	movhu (DC_RPW,a3),d0
	movhu d0,(DC_R16,a3)
	movhu (DC_RPH,a3),d0
	movhu d0,(DC_R18,a3)
	mov d2,d0
	clr d1
	mov a3,a0
	call GLP,[d2,d3,a2,a3],24
	mov d2,d0
	inc d0
	mov 1,d1
	mov a3,a0
	call GLP,[d2,d3,a2,a3],24
	mov 1,d0
	ret [d2,d3,a2,a3],48
LV_N:	clr d0
	ret [d2,d3,a2,a3],48
	.section .c6,"ax"
# ---- GLP(a0 = DC, d0 = piece number, d1 = kind): decode that stored picture with DC.jw/jh/r12..r18
GLP:	mov a0,a3
	mov d1,d3
	call PROW,[d2],8
	call DIR60,[],4
	movhu (a2),d0
	asl 9,d0
	add PIECE0,d0
	mov d0,(a0)
	movhu (2,a2),d0
	asl 9,d0
	mov d0,(4,a0)
	mov d3,d1
	mov 60,d0
	mov a3,a0
	call GLCO,[d2,d3,a2,a3],48       # p125: GLC + olive-photo recolour of the decoded cell
	call DIR60,[],4
	clr d0
	mov d0,(a0)
	mov d0,(4,a0)
	ret [d2,d3,a2,a3],24

	.section .c0,"ax"                # segment 0 tail
# ---- NOTE: the live-view request builder's submit call; a2 = its picture info -> RAM directory entry 61 word 3
NOTE:	mov a0,(8,sp)                    # the request and d0 are 0x44e1c3's arguments (its frame is ours until the jump)
	mov d0,(12,sp)
	call DIR60,[],4
	mov a2,(28,a0)
	mov (8,sp),a0
	mov (12,sp),d0
	jmp F_SUBMIT


	.section .c6,"ax"                # segment 6 tail
# ---- QZ(a0 = DC): quartz date, bottom right
QZ:	mov a0,a3
	mov 1,d1                          # mask: all photo
	mov -1,d0
	call FILL,[d2,d3,a2,a3],24
	mov (DC_GEO,a3),a2
	movhu (DC_PW,a3),d0               # x = (W - W/20 - K1) & ~15
	mov d0,d1
	mov 20,d2
	clr d3
	mov d3,mdr
	divu d2,d1
	sub d1,d0
	movhu (G_QK1,a2),d1
	sub d1,d0
	and ~15,d0
	movhu d0,(DC_X,a3)
	movhu (DC_PH,a3),d0               # y = (H - H/16 - K2) & ~15
	mov d0,d1
	lsr 4,d1
	sub d1,d0
	movhu (G_QK2,a2),d1
	sub d1,d0
	and ~15,d0
	movhu d0,(DC_Y,a3)
	mov a3,a2
	add DC_STR,a2
QZ_L:	movbu (a2),d0
	cmp 10,d0
	bhi QZ_E                          # 0xff = end
	add d0,d0                         # mask piece 2v, colour piece 2v+1
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
	movhu (DC_PC,a3),d0
	add 1,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
	mov (DC_GEO,a3),a0
	movhu (G_QDW,a0),d1
	movbu (a2),d0
	cmp 10,d0
	bne QZ_W
	movhu (G_QPW,a0),d1
QZ_W:	movhu (DC_X,a3),d0
	add d1,d0
	movhu d0,(DC_X,a3)
	inc a2
	bra QZ_L
QZ_E:	ret [d2,d3,a2,a3],24

	.section .c1,"ax"                # segment 1 tail
# ---- CSUM(a0 = DC.str) -> d0 = 8-bit checksum of the 10 date values and the tokens (DC.tok) up to 255
CSUM:	clr d2
	mov 10,d1
CS_1:	movbu (a0),d0
	mov d2,d3
	add d3,d2
	add d3,d2
	add d0,d2
	inc a0
	add -1,d1
	bne CS_1
	add DC_TOK-DC_STR-10,a0
	mov 32,d1
CS_2:	movbu (a0),d0
	cmp 0xff,d0
	beq CS_3
	mov d2,d3
	add d3,d2
	add d3,d2
	add d0,d2
	inc a0
	add -1,d1
	bne CS_2
CS_3:	mov d2,d0
	lsr 8,d0
	add d0,d2
	lsr 8,d0
	add d0,d2
	lsr 8,d0
	add d0,d2
	extbu d2
	mov d2,d0
	ret [d2,d3,a2,a3],24
# ---- TXP(a0 = DC, a1 = string of tokens 0..16, 255 end): proportional text from (DC.x, DC.y), advances LPADV
TXP:	mov a0,a3
	mov a1,a2
TP_L:	movbu (a2),d0
	cmp 16,d0
	bhi TP_E
	beq TP_N
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
TP_N:	movbu (a2),d0
	mov LPADV,a0
	add d0,a0
	movbu (a0),d1
	movhu (DC_X,a3),d0
	add d1,d0
	movhu d0,(DC_X,a3)
	inc a2
	bra TP_L
TP_E:	ret [d2,d3,a2,a3],24

	.section .c3,"ax"
# ---- PLD(a0 = DC): draw the live-view Polaroid text.  strip = 5 H / 32, top = H - strip, margin = 11 strip / 32
#      (= the window's side border of the stock live-view Polaroid pictures, or a little inside it)
PLD:	mov a0,a3
	movhu (DC_PH,a3),d0
	mov d0,d1
	asl2 d1
	add d0,d1
	lsr 5,d1                         # strip
	mov d1,d3
	sub d1,d0
	mov d0,d2                        # top
	mov d3,d0
	mov 11,d1
	mul d1,d0
	lsr 5,d0
	mov d0,(12,sp)                   # margin
	movhu d0,(DC_X,a3)               # date at the left margin, on the settings line (p107; was centred in the strip)
	mov d3,d0
	add -LP_BLOCK,d0
	lsr 1,d0
	add d2,d0
	and ~1,d0
	movhu d0,(DC_Y,a3)
	mov a3,a1
	add DC_STR,a1
	mov a3,a0
	call TXP,[d2,d3,a2,a3],24
	mov a3,a1                        # settings width
	add DC_TOK,a1
	clr d0
PD_W:	movbu (a1),d1
	cmp 16,d1
	bhi PD_W1
	mov LPADV,a0
	add d1,a0
	movbu (a0),d1
	add d1,d0
	inc a1
	bra PD_W
PD_W1:	cmp LP_MODEL_W,d0
	bcc PD_W2
	mov LP_MODEL_W,d0
PD_W2:	movhu (DC_PW,a3),d1              # block x = W - margin - width
	sub d0,d1
	mov (12,sp),d0
	sub d0,d1
	mov d1,(16,sp)
	mov d3,d0                        # block y = top + (strip - LP_BLOCK) / 2
	add -LP_BLOCK,d0
	lsr 1,d0
	add d2,d0
	and ~1,d0
	mov d0,(20,sp)
	mov (16,sp),d0                   # divider
	add -LP_DIVGAP,d0
	movhu d0,(DC_X,a3)
	mov (20,sp),d0
	add -2,d0
	movhu d0,(DC_Y,a3)
	mov LP_DIV,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
	mov (16,sp),d0                   # settings line
	movhu d0,(DC_X,a3)
	mov (20,sp),d0
	movhu d0,(DC_Y,a3)
	mov a3,a1
	add DC_TOK,a1
	mov a3,a0
	call TXP,[d2,d3,a2,a3],24
	mov (16,sp),d0                   # model line under it
	movhu d0,(DC_X,a3)
	mov (20,sp),d0
	add LP_LINE,d0
	movhu d0,(DC_Y,a3)
	mov LP_MODEL,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
	movbu (DC_NM,a3),d0              # p107: the film name under the date
	cmp 255,d0
	beq PD_E
	add d0,d0
	add NMLV0+1-LP0,d0
	movhu d0,(DC_PC,a3)
	mov (12,sp),d0
	movhu d0,(DC_X,a3)
	mov (20,sp),d0
	add LP_LINE,d0
	movhu d0,(DC_Y,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
PD_E:	ret [d2,d3,a2,a3],40

	.section .c3,"ax"
# ---- PROW(d0 = piece, a3 = DC) -> a2 = DC.row {u16 offset / 512 from PIECE0, u16 size / 512, u16 w, u16 h | kind << 15}
#      (d0, d1, a0 used; d2, d3, a1, a3 kept).  Pieces below LK0 (res0, stored back to back): PTAB 3-B rows {u8 size / 512,
#      u8 w / 16, u8 h / 8 | kind << 7}, offset = sum of the sizes before.  Light-leak pieces j = 4 g + 2 lv + kind: LKP
#      4-B rows {u16 offset / 512, u16 size / 512} (placed anywhere in the tails), w / h from LKDIM row 2 g + lv.  Tables:
#      the COMMON block is not in CPU memory (it is read through the resource loader only).
PROW:	mov a3,a2
	add DC_ROW,a2
	cmp LK0,d0
	bcc PR_LK
	mov PTAB,a0
	clr d1                           # offset / 512 = sum of the sizes of the pieces before
	cmp 0,d0
	beq PR_2
PR_1:	movbu (a0),d2
	add d2,d1
	add 3,a0
	add -1,d0
	bne PR_1
PR_2:	movhu d1,(a2)
	movbu (a0),d0
	movhu d0,(2,a2)                  # size / 512
	movbu (1,a0),d0
	asl 4,d0
	movhu d0,(4,a2)                  # w
	movbu (2,a0),d0
	mov d0,d1
	and 0x7f,d0
	asl 3,d0
	and 0x80,d1
	asl 8,d1
	or d1,d0
	movhu d0,(6,a2)                  # h | kind << 15
	ret [d2],8
PR_LK:	cmp NM0,d0                       # p105: film-name pieces, rows copied from NMTAB
	bcc PR_NM
	add -LK0,d0                      # j = 4 g + 2 lv + kind
	mov d0,d1
	asl2 d0
	mov LKP,a0
	add d0,a0
	movhu (a0),d0
	movhu d0,(a2)                    # offset / 512
	movhu (2,a0),d0
	movhu d0,(2,a2)                  # size / 512
	mov d1,d0                        # LKDIM row 2 g + lv (4 B): byte (j & ~1) * 2
	and ~1,d0
	add d0,d0
	mov LKDIM,a0
	add d0,a0
	movhu (a0),d0
	movhu d0,(4,a2)
	movhu (2,a0),d0
	btst 1,d1
	beq PR_4
	or 0x8000,d0
PR_4:	movhu d0,(6,a2)
	ret [d2],8
PR_NM:	add -NM0,d0                      # p107: NMTAB 4-B rows {u16 offset / 512, u8 size / 512, u8 w / 16}
	mov d0,d1
	asl2 d0
	mov NMTAB,a0
	add d0,a0
	movhu (a0),d0
	movhu d0,(a2)
	movbu (2,a0),d0
	movhu d0,(2,a2)
	movbu (3,a0),d0
	asl 4,d0
	movhu d0,(4,a2)
	mov 16,d0                        # h: live-view names 16, photo Film Edge 72, photo Polaroid 64
	cmp 2*NM_NS,d1
	bcc PR_N1
	mov 72,d0
	btst 1,d1
	beq PR_N1
	mov 64,d0
PR_N1:	movhu d0,(6,a2)
	ret [d2],8

	.section .c3,"ax"

	.section .c7,"ax"
# ---- LK(a0 = DC): light leak / Expired Film (design 5; family from EFF: 9 = Expired Film).  Family row LKFAM {state byte
#      offset in RAM directory entry 61 (dir+985 leak, dir+986 Expired Film), N looks, first look}.  State bit 7 = seeded from
#      the clock, bits 0-6 = next look v (0..N-1).  Photo: draws v and picks the next, never the same (step 1..N-1 from the
#      clock).  Live view: draws v unless the entry already shows it (entry byte 7 = look index).  Look row LKLOOK {region A,
#      region B (255 = none), mask fill, colour fill index (LKCOL, 0 none) | 0x80 region A is a mask picture only}.
LK:	mov a0,a3
	call EFF,[d2,d3,a2,a3],EFFF
	mov LKFAM,a2
	cmp 9,d0
	bne LK_F
	add 4,a2
LK_F:	movbu (1,a2),d0
	mov d0,(4,sp)                    # N
	movbu (2,a2),d0
	mov d0,(8,sp)                    # first look
	movbu (a2),d2                    # state byte offset
	mov sp,a0
	add 12,a0
	call F_DATE,[],4                 # sp+12: u16 year, month, day, hour, minute (sp+17), second (sp+18)
	call DIR60,[],4
	add d2,a0
	mov a0,a2
	movbu (a2),d2
	btst 0x80,d2
	bne LK_1
	movbu (18,sp),d0                 # first use: seconds mod N
	mov (4,sp),d1
	clr d3
	mov d3,mdr
	divu d1,d0
	mov mdr,d2
	or 0x80,d2
	movbu d2,(a2)
LK_1:	and 0x7f,d2
	mov (8,sp),d0
	add d2,d0
	mov d0,(20,sp)                   # look index
	movhu (DC_LV,a3),d0
	cmp 0,d0
	bne LK_LV
	movbu (18,sp),d0                 # photo: next = (v + 1 + (13 s + 7 min + v) mod (N - 1)) mod N
	mov 13,d1
	mul d1,d0
	movbu (17,sp),d1
	mov d1,d3
	asl 3,d1
	sub d3,d1
	add d1,d0
	add d2,d0
	mov (4,sp),d1
	add -1,d1
	clr d3
	mov d3,mdr
	divu d1,d0
	mov mdr,d0
	add d2,d0
	inc d0
	mov (4,sp),d1
	clr d3
	mov d3,mdr
	divu d1,d0
	mov mdr,d0
	or 0x80,d0
	movbu d0,(a2)
	bra LK_DR
LK_LV:	mov (DC_ENT,a3),a0
	movbu (6,a0),d0
	cmp 5,d0
	bne LK_DR
	movbu (7,a0),d0
	mov (20,sp),d1
	cmp d1,d0
	beq LK_E
LK_DR:	mov (20,sp),d2
	mov (DC_ENT,a3),a0
	movbu d2,(7,a0)
	mov d2,d0
	asl2 d0
	mov LKLOOK,a2
	add d0,a2
	movbu (3,a2),d0                  # colour fill (haze, Expired Film casts)
	and 0x7f,d0
	beq LK_M
	add -1,d0
	asl2 d0
	mov LKCOL,a0
	add d0,a0
	mov (a0),d0
	clr d1
	mov a3,a0
	call FILL,[d2,d3,a2,a3],24
LK_M:	movbu (2,a2),d2                  # mask fill
	mov 0x01010101,d0
	mul d2,d0
	mov 1,d1
	mov a3,a0
	call FILL,[d2,d3,a2,a3],24
	movbu (3,a2),d1
	lsr 7,d1                         # region A: mask picture only
	movbu (a2),d0
	call LKR,[d2,d3,a2,a3],24
	movbu (1,a2),d0
	cmp 255,d0
	beq LK_E
	clr d1
	call LKR,[d2,d3,a2,a3],24
LK_E:	ret [d2,d3,a2,a3],40
# ---- LKR(d0 = region g, d1 = 1: mask picture only, a3 = DC): region rect from LKREG {u8 fw, u8 fh (1/256 of W / H, 0 = all), u8 px, u8 py} with
#      x = px 0 ? 0 : px 255 ? W - w : ((W - w) px / 256) & ~1 (y the same), then its colour + mask pictures decoded into it.
LKR:	mov d0,d2
	mov d1,d3
	asl2 d0
	mov LKREG,a2
	add d0,a2
	movbu (a2),d0                    # w = W * fw / 256, h = H * fh / 256 (even; 0 = the whole side)
	cmp 0,d0
	bne LR_W
	mov 256,d0
LR_W:	movhu (DC_PW,a3),d1
	mul d1,d0
	lsr 8,d0
	and ~1,d0
	movhu d0,(DC_R16,a3)
	movbu (1,a2),d0
	cmp 0,d0
	bne LR_H
	mov 256,d0
LR_H:	movhu (DC_PH,a3),d1
	mul d1,d0
	lsr 8,d0
	and ~1,d0
	movhu d0,(DC_R18,a3)
	movhu (DC_PW,a3),d0              # x ; +12 = 2 (x + OX) + w
	movhu (DC_R16,a3),d1
	sub d1,d0
	movbu (2,a2),d1
	call LKPOS,[],4
	movhu (DC_OX,a3),d1
	add d1,d0
	add d0,d0
	movhu (DC_R16,a3),d1
	add d1,d0
	movhu d0,(DC_R12,a3)
	movhu (DC_PH,a3),d0              # y ; +14 = 2 (y + OY) + h
	movhu (DC_R18,a3),d1
	sub d1,d0
	movbu (3,a2),d1
	call LKPOS,[],4
	movhu (DC_OY,a3),d1
	add d1,d0
	add d0,d0
	movhu (DC_R18,a3),d1
	add d1,d0
	movhu d0,(DC_R14,a3)
	mov d2,d0                        # pieces LK0 + 4 g + 2 lv (colour), + 1 (mask)
	asl2 d0
	add LK0,d0
	movhu (DC_LV,a3),d1
	cmp 0,d1
	beq LR_P
	add 2,d0
LR_P:	mov d0,d2
	add d3,d0                        # size from the picture that is decoded first
	call PROW,[d2],8
	movhu (4,a2),d0
	movhu d0,(DC_JW,a3)
	movhu (6,a2),d0
	and 0x7fff,d0
	movhu d0,(DC_JH,a3)
	cmp 0,d3
	bne LR_M
	mov d2,d0
	clr d1
	mov a3,a0
	call GLP,[d2,d3,a2,a3],24
LR_M:	mov d2,d0
	inc d0
	mov 1,d1
	mov a3,a0
	call GLP,[d2,d3,a2,a3],24
	ret [d2,d3,a2,a3],24
# LKPOS(d0 = free space, d1 = p) -> d0 = p 0 ? 0 : p 255 ? free : (free p / 256) & ~1
LKPOS:	cmp 255,d1
	beq KP_E
	mul d1,d0
	lsr 8,d0
	and ~1,d0
KP_E:	ret [],4
	.section .c3,"ax"
# RTK(a0 = job) = ROUTE; for PRO Neg Hi / ETERNA BLEACH jobs (art ids 0x78 / 0x77) that are not simple (0x40 / 0x80 / 0x300 /
# 0x4000: Soft Focus, Halation ...) the step list is built for the plain key 0x01010064 (outside the builder's per-art tables
# 0x01010068 .. 0x01020078 -> generic list 0x451b49: base step + the effect passes), so the stock Watercolor / Key Line passes
# (0x45396a .. / 0x452e0c ..) are left out - they made those photos very dark (test pictures 19).  The key is put back at once
# (the passes read it when they run).
RTK:	mov a0,a2
	mov (0x2eb0,a2),d2
	mov d2,d0
	and 0xff0000ff,d0
	cmp 0x01000077,d0
	beq RK_1
	cmp 0x01000078,d0
	bne RK_N
RK_1:	mov (16,a2),d0
	and 0x43c0,d0
	beq RK_N
	mov 0x01010064,d0
	mov d0,(0x2eb0,a2)
	mov a2,a0
	call ROUTE,[d2,d3,a2,a3],36
	mov d2,(0x2eb0,a2)
	ret [d2,d3,a2,a3],24
RK_N:	mov a2,a0
	call ROUTE,[d2,d3,a2,a3],36
	ret [d2,d3,a2,a3],24
	.section .c7,"ax"

# ---- route builder entry (jumped to from 0x450527, its frame): photo / live-view job (type 0; 1 and 2 are movie) whose
#      art effect is one of ours -> Frame bit (0x8000) instead of its effect bits; CLASSIC CHROME keeps 0x100 / 0x200 (its own
#      Diorama passes must run, as with Polaroid there)
RT:	call REC,[d2,d3,a2,a3],24        # note the design of this job: d0 = its code (0 = none: stock route) | 0x80 keep 0x300,
	cmp 0,d0                         #   or 0x40 = Halation photo (-> the Star Light passes, flag 0x40), 0x20 = Halation live view
	bne RT_X
	mov (16,a0),d1                   # p122: Polaroid cream / black carry Frame + Shade L&R / White Edge in the picture info (so the
	btst 0x8000,d1                   #   live view restarts on a paper change); a Frame job keeps only its Frame bit
	beq RT_GO                        #   p123: cream = Frame + Soft Focus (0x80), black = Frame + Pin Hole (0x400)
	and ~0x3c80,d1
	mov d1,(16,a0)
	bra RT_GO
RT_X:	mov (16,a0),d1
	btst 0x40,d0
	bne RT_H
	btst 0x20,d0
	bne RT_L
	btst 0x80,d0
	bne RT_1
	and ~0x300,d1
RT_1:	and ~0x3c80,d1                   # p123: + Soft Focus / Pin Hole (olive = Blur L&R + Pin Hole in the picture info)
	or 0x8000,d1
RT_S:	mov d1,(16,a0)
RT_GO:	call RTK,[d2,d3,a2,a3],24
	exthu d0
	ret [],4
RT_H:	or 0x40,d1
RT_L:	and ~0x800,d1
	bra RT_S
# REC(a0 = job): drop the job's old record; a photo / live-view job (type 0, not a Frame job) carrying an effect bit
#   (0x100 / 0x200 Blur, 0x2000 White Edge, 0x800 / 0x1000 Shade) gets a record of the design the user picked in the art
#   effect menu of the current art filter (EFF): 6 Quartz Date (code 1, needs 0x300), 7 Film Edge (2, 0x300), 4 Light Leak and
#   9 Expired Film (3, 0x2000 / 0x1800; LK tells them apart).  Not an art filter: from the bits as before.
#   Returns d0 = code (0 = none) | 0x80 on CLASSIC CHROME (art id 0x6a); a0 kept.
REC:	mov a0,d3
	call DIR60,[],4
	add 16,a0
	mov a0,a3
	RMS 0
	RMS 4
	mov d3,a2
	clr d2
	movbu (25,a2),d0
	cmp 0,d0
	bne RC_E
	mov (16,a2),d0
	btst 0x8000,d0                   # Frame (Polaroid) job: no record
	bne RC_E
	and 0x3b00,d0
	mov d3,d1
	btst 3,d1
	bne RC_E
	mov d0,(4,sp)
	call EFF,[d2,d3,a2,a3],EFFF      # d0 = the chosen effect (255: not an art filter), d1 = art id
	mov d1,a1
	mov (4,sp),d1
	cmp 255,d0                       # not an art filter: the bits as before
	beq RC_NA
	cmp 10,d0                        # p118: Polaroid cream / black (10 / 11): no stock effect bit; code 0x10 = Frame bit, no
	bcs RC_B                         #   record (W0 asks EFF for the paper); Film Edge olive (12): a Film record (code 2)
	cmp 11,d0
	bhi RC_12
	mov 0x10,d2
	mov a1,d0                        # CLASSIC CHROME keeps its own Diorama bits, as with the stock Polaroid
	cmp 0x6a,d0
	bne RC_E
	or 0x80,d2
	bra RC_E
RC_12:	cmp 12,d0
	bne RC_E
	mov 2,d2
	bra RC_R
RC_NA:	cmp 0,d1
	beq RC_E
	bra RC_OLD
RC_B:	cmp 0,d1                         # the stock effects need their bits
	beq RC_E
	cmp 6,d0
	bne RC_7
	btst 0x300,d1
	beq RC_E
	mov 1,d2
	bra RC_R
RC_7:	cmp 7,d0
	bne RC_4
	btst 0x300,d1
	beq RC_E
	mov 2,d2
	bra RC_R
RC_4:	cmp 4,d0
	bne RC_9
	btst 0x2000,d1
	beq RC_E
	mov 3,d2
	bra RC_R
RC_9:	cmp 9,d0
	bne RC_8
	btst 0x1800,d1
	beq RC_E
	mov 3,d2
	bra RC_R
RC_8:	cmp 8,d0                         # Halation (Shade Top & Bottom), no record: photos get the Star Light passes (0x40),
	bne RC_E                         #   live view only loses the shade (0x20; p91 gave live view 0x40 too and it froze)
	btst 0x800,d1
	beq RC_E
	mov 0x20,d2
	mov (4,a2),d0                    # request +0 (request = job + 4)
	cmp PHOTO_CB,d0
	bne RC_E
	mov 0x40,d2
	bra RC_E
RC_OLD:	mov 3,d0                         # not an art filter: as p82 (bits)
	btst 0x2000,d1
	bne RC_O
	btst 0x300,d1
	beq RC_E
	mov 1,d0
	btst 0x200,d1
	beq RC_O
	mov 2,d0
RC_O:	mov d0,d2
RC_R:	mov d3,d0                        # record job | code
	or d2,d0
	mov (a3),d1
	mov d1,(4,a3)
	mov d0,(a3)
	mov a1,d0
	cmp 0x6a,d0
	bne RC_E
	or 0x80,d2
RC_E:	mov d3,a0
	mov d2,d0
	ret [d2,d3,a2,a3],24
# EFF() -> d0 = the art effect chosen for the current art filter (0 Off, 1 Soft Focus, 2 Fisheye, 3 Polaroid, 4 Light Leak,
#   5 Star Light, 6 Quartz Date, 7 Film Edge, 8 Shade T&B, 9 Shade L&R = Expired Film), 255 when it is not an art filter;
#   d1 = art id.  Art id = setting 0x9481 (6: the art filter picked as picture mode = setting 0x9d11), as the picture-info fill
#   0x3bdab4 does; effect = setting 0x44d1 [index of the art filter] (0x3bdf0a.. handlers, table ARTIDX).  Getter 0x55bf8
#   (d0 = id, d1 = index, a0 = 0): RAM table lookups only.  a0, a1 used.
EFF:	mov 0x9481,d0
	mov 0,a0
	clr d1
	call GETS,[d2,d3],12
	extbu d0
	cmp 6,d0
	bne EF_1
	mov 0x9d11,d0
	mov 0,a0
	clr d1
	call GETS,[d2,d3],12
	extbu d0
EF_1:	mov d0,d2
	mov 255,d3
	add -0x64,d0
	cmp 0x16,d0
	bhi EF_E
	mov ARTIDX,a0
	add d0,a0
	movbu (a0),d1
	cmp 255,d1
	beq EF_E
	mov 0x44d1,d0
	mov 0,a0
	call GETS,[d2,d3],12
	extbu d0
	mov d0,d3
EF_E:	mov d3,d0
	mov d2,d1
	ret [d2,d3,a2,a3],EFFF

# ---- Halation v2 (Shade Top & Bottom = EFF 8; RT gave photo jobs the Star Light flag 0x40 instead of 0x800).  The Star Light
#      middle stage 0x456a8d fills the star layer and the 512 x 1024 sprite buffer with 0 and starts task 0x4368cd, which calls
#      the bright-point finder / stamper 0x435442(a0 = 44-B descriptor copy: +0 w, +2 h, +4 reduced photo (RGB, 3 B / px), +8 its
#      stride, +12 layer, +16 layer stride, +20 star map, +24 its stride, +28 sprite buffer, +32 its stride, ...).  Stamps go
#      through 0x434a0c(a0 = descriptor, d0 = x, d1 = y, a1 = RGB halfwords): crop by the profile 0x434a03, queue for the 2D
#      engine, which ADDS colour x sprite / 255 into the layer (0x105 / 0x106 upscale it and add it to the photo).
#      For Halation HAL does not call the finder (p91 did: far too many overlapping stamps): it writes a round glow sprite (GLOW),
#      scans the reduced photo in 8 x 8 cells (HCELL) and queues one stamp per cell with the highlight in it, colour = the look's
#      tint x coverage; HPRF (hook on 0x434a03) crops at the look's radius while the state byte dir+987 has bit 6 set
#      (bit 7 seeded, bit 6 active, bits 4-5 active look, bits 0-1 next look).
	.set STAR, B + 0x435442
	.set LAY, B + 0x434a0c
	.set HS_RET, B + 0x43690b
	.set PROF0, B + 0x5aaeb4
	.set HALF, 24
	.set GLF, 52
	.set HCF, 72
	.section .p_star,"ax"
	jmp HS
	.section .p_prf,"ax"
	jmp HPRF
	nop
	.section .c7,"ax"
HS:	call HAL,[d2,d3,a2,a3],HALF      # task 0x4368cd's frame: replaces call 0x435442,[d2,d3,a2,a3],164
	jmp HS_RET
# HAL(a0 = descriptor): stock stars unless the current art effect is Halation.  Look: never the same twice in a row; the
#   step (1 or 2) and the first look come from a sum of 32 bytes of the reduced photo (sensor noise), no clock call.
HAL:	mov a0,a2
	call EFF,[d2,d3,a2,a3],EFFF
	cmp 8,d0
	beq HA_1
	mov a2,a0
	call STAR,[d2,d3,a2,a3],164
	ret [d2,d3,a2,a3],HALF
HA_1:	mov (4,a2),a0                    # e = sum of 32 bytes: rows k h / 32, byte k * 48
	movhu (2,a2),d0
	lsr 5,d0
	mov (8,a2),d1
	mul d0,d1
	add 48,d1
	clr d2
	mov 32,d3
HA_E:	movbu (a0),d0
	add d0,d2
	add d1,a0
	add -1,d3
	bne HA_E
	mov d2,(4,sp)                    # e
	call DIR60,[],4
	mov a0,a3
	movbu (27,a3),d1
	btst 0x80,d1
	bne HA_2
	mov (4,sp),d0                    # first use: e mod 3
	mov 3,d1
	clr d3
	mov d3,mdr
	divu d1,d0
	mov mdr,d1
HA_2:	and 3,d1
	cmp 3,d1
	bcs HA_3
	clr d1
HA_3:	mov d1,d0                        # d0 = this look v
	mov (4,sp),d2
	and 1,d2
	add d0,d2
	inc d2                           # next = (v + 1 + (e & 1)) mod 3
	cmp 3,d2
	bcs HA_4
	add -3,d2
HA_4:	mov d0,(4,sp)                    # v
	asl 4,d0
	or d0,d2
	or 0xc0,d2
	movbu d2,(27,a3)
	mov (28,a2),a0                   # glow sprite into the (zero-filled) sprite buffer
	mov (32,a2),d0
	mov (4,sp),d1
	call GLOW,[d2,d3,a2,a3],GLF
	mov a2,a0                        # one stamp per highlight cell
	mov (4,sp),d0
	call HCELL,[d2,d3,a2,a3],HCF
	call DIR60,[],4
	movbu (27,a0),d0
	and 0x83,d0                      # not active any more (seeded + next kept)
	movbu d0,(27,a0)
	ret [d2,d3,a2,a3],HALF
# GLOW(a0 = sprite buffer, d0 = stride, d1 = look): the 2R x 2R square around the centre (256, 256) gets
#   S(dx, dy) = min(255, (t1[dx] t1[dy] + t2[dx] t2[dy]) >> 8), dx = |x - R|, dy = |y - R|
GLOW:	mov d0,(4,sp)                    # stride
	mov d1,d2
	asl 3,d1
	add d2,d1
	add d2,d1                        # look x 10 (row size)
	mov HLOOK,a1
	add d1,a1
	movbu (a1),d2                    # R
	mov d2,(8,sp)
	movhu (8,a1),d0
	mov HTAB,a2
	add d0,a2                        # a2 = t1
	mov a2,a3
	add d2,a3
	inc a3                           # a3 = t2 = t1 + R + 1
	mov 256,d0
	sub d2,d0                        # 256 - R
	mov (4,sp),d1
	mul d0,d1
	add d0,d1
	add d1,a0                        # first pixel of the square
	mov a0,(12,sp)
	clr d3                           # y
GW_Y:	mov (8,sp),d2
	mov d3,d0
	sub d2,d0
	bge GW_1
	not d0
	inc d0
GW_1:	movbu (d0,a2),d1
	mov d1,(16,sp)                   # t1[dy]
	movbu (d0,a3),d1
	mov d1,(20,sp)                   # t2[dy]
	mov (12,sp),a0
	mov d3,(24,sp)
	clr d3                           # x
GW_X:	mov d3,d0
	sub d2,d0
	bge GW_2
	not d0
	inc d0
GW_2:	movbu (d0,a3),d1                 # t2[dx]
	movbu (d0,a2),d0                 # t1[dx]
	mov d2,(28,sp)
	mov (16,sp),d2
	mul d2,d0                        # t1[dx] t1[dy]
	mov (20,sp),d2
	mul d2,d1                        # t2[dx] t2[dy]
	add d0,d1
	mov (28,sp),d2                   # R
	lsr 8,d1
	cmp 255,d1
	bls GW_3
	mov 255,d1
GW_3:	movbu d1,(a0)
	inc a0
	inc d3
	mov d2,d0
	add d0,d0
	cmp d0,d3
	bcs GW_X
	mov (24,sp),d3
	mov (12,sp),a0
	mov (4,sp),d0
	add d0,a0
	mov a0,(12,sp)
	inc d3
	mov d2,d0
	add d0,d0
	cmp d0,d3
	bcs GW_Y
	ret [d2,d3,a2,a3],GLF
# HCELL(a0 = descriptor, d0 = look): 8 x 8 cells of the reduced photo; s = sum over 16 samples (step 2) of max(0, Y - thr),
#   Y = (R + 2G + B) >> 2; a = min(255, s x KS >> 8); stamp at the cell centre with colour = tint x a >> 8.
#   Locals: 4 descriptor, 8 look row, 12 cells across, 16 cells down, 20 cy, 24 cx, 28 cell-row base, 32 stride,
#   36 cell base, 44 / 46 / 48 RGB halfwords.  a2 = 2 x stride, a3 = thr (saved / restored by the 0x434a0c call).
	.macro SAMP o
	movbu (\o,a0),d0
	movbu (\o+1,a0),d1
	add d1,d0
	add d1,d0
	movbu (\o+2,a0),d1
	add d1,d0
	lsr 2,d0
	cmp a3,d0
	bls SM_\@
	sub a3,d0
	add d0,d2
SM_\@:
	.endm
HCELL:	mov a0,(4,sp)
	mov d0,d1
	asl 3,d0
	add d1,d0
	add d1,d0                        # look x 10
	mov HLOOK,a1
	add d0,a1
	mov a1,(8,sp)
	movbu (1,a1),d0
	mov d0,a3                        # thr
	mov (8,a0),d0
	mov d0,(32,sp)                   # stride
	add d0,d0
	mov d0,a2                        # 2 x stride
	movhu (a0),d0
	lsr 3,d0
	mov d0,(12,sp)
	movhu (2,a0),d0
	lsr 3,d0
	mov d0,(16,sp)
	mov (4,a0),d0
	mov d0,(28,sp)
	clr d0
	mov d0,(20,sp)
HC_Y:	mov (20,sp),d0
	mov (16,sp),d1
	cmp d1,d0
	bcc HC_END
	clr d0
	mov d0,(24,sp)
	mov (28,sp),d0
	mov d0,(36,sp)
HC_X:	mov (24,sp),d0
	mov (12,sp),d1
	cmp d1,d0
	bcc HC_YN
	mov (36,sp),a0
	clr d2
	mov 4,d3
HC_J:	SAMP 0
	SAMP 6
	SAMP 12
	SAMP 18
	add a2,a0
	add -1,d3
	bne HC_J
	cmp 0,d2
	beq HC_XN
	mov (8,sp),a1
	movhu (6,a1),d0                  # KS
	mul d0,d2
	lsr 8,d2
	cmp 255,d2
	bls HC_A
	mov 255,d2
HC_A:	movbu (2,a1),d0
	mul d2,d0
	lsr 8,d0
	movhu d0,(44,sp)
	movbu (3,a1),d0
	mul d2,d0
	lsr 8,d0
	movhu d0,(46,sp)
	movbu (4,a1),d0
	mul d2,d0
	lsr 8,d0
	movhu d0,(48,sp)
	mov (24,sp),d0
	asl 3,d0
	add 4,d0                         # x
	mov (20,sp),d1
	asl 3,d1
	add 4,d1                         # y
	mov (4,sp),a0
	mov sp,a1
	add 44,a1
	call LAY,[d2,d3,a2,a3],40
HC_XN:	mov (24,sp),d0
	inc d0
	mov d0,(24,sp)
	mov (36,sp),d0
	add 24,d0                        # next cell: 8 px x 3 B
	mov d0,(36,sp)
	bra HC_X
HC_YN:	mov (20,sp),d0
	inc d0
	mov d0,(20,sp)
	mov (32,sp),d0
	asl 3,d0
	mov (28,sp),d1
	add d0,d1                        # next cell row: 8 lines
	mov d1,(28,sp)
	bra HC_Y
HC_END:	ret [d2,d3,a2,a3],HCF
# HPRF: replaces 0x434a03 (mov 0x5aaeb4,a0; retf): the crop / ray profile; for Halation 255 up to the look's R, then 0.
#   Only d0 / a0 are touched (both callers keep d1 - d3, a1 - a3 live).
HPRF:	movbu (BANKS),d0
	asl2 d0
	mov DIRS,a0
	mov (d0,a0),a0
	movbu (987,a0),d0
	btst 0x40,d0
	bne HR_H
	mov PROF0,a0
	retf [],0
HR_H:	lsr 4,d0
	and 3,d0
	mov d0,a0
	asl 3,d0
	add a0,d0
	add a0,d0                        # look x 10
	mov HLOOK,a0
	add d0,a0
	movbu (a0),d0
	mov HPROF+HAL_RMAX,a0
	sub d0,a0
	retf [],0

# ---- data, spread over the caves (all main-block RAM; the COMMON block is not CPU-readable)
	.section .d3,"aw"
	.balign 2
	.include "ptab.inc"                   # PTAB: 3-B rows of pieces 0 .. LK0 - 1
	.section .d2,"aw"
	.balign 4
TOKMAP:                                   # T tokens 0..16 -> count, film pieces
	.byte 1,FP0+0,0,0, 1,FP0+1,0,0, 1,FP0+2,0,0, 1,FP0+3,0,0, 1,FP0+4,0,0
	.byte 1,FP0+5,0,0, 1,FP0+6,0,0, 1,FP0+7,0,0, 1,FP0+8,0,0, 1,FP0+9,0,0
	.byte 1,FP_DOT,0,0                    # 10 '.'
	.byte 2,FP_M,FP_M,0                   # 11 "mm"
	.byte 2,FP_F,FP_SL,0                  # 12 "f/"
	.byte 1,FP_SL,0,0                     # 13 "/"
	.byte 1,FP_S,0,0                      # 14 "s"
	.byte 1,FP_I,0,0                      # 15 "ISO" (one piece, p95)
	.byte 1,FP_O,0,0                      # 16 space = the blank wide-space piece (p95)
	.section .d0,"aw"
	.balign 2
	.include "geo.inc"                    # GEO_ST, GEO_LV
	.section .d7,"aw"
	.balign 2
	.include "fadv.inc"                   # p95: Film Edge advances per piece slot (photo set, live-view set), [20] = 0xfe space
	.balign 4
	.include "lkp.inc"                    # LKP: per light-leak picture {u16 offset / 512, u16 size / 512}
	.include "lkdim.inc"                  # LKDIM: per region {u16 w, u16 h} photo, then live view
	.include "lkd.inc"                    # LKREG: per region {fw, fh, px, py}; LKLOOK: per look {A, B, mask fill, colour}
	.balign 4
LKFAM:	.byte 25, LK_N, 0, 0, 26, EX_N, LK_N, 0   # families: leak (dir+985), Expired Film (dir+986)
ARTIDX:	.byte 0,4,5,8,1,2,9,6,7,3, 255,255,255,255,255,255,255,255,255, 10,11,12,13   # art id 0x64.. -> 0x44d1 index
	.balign 4
	.include "hal.inc"                    # Halation: HLOOK rows {R, thr, tint R, G, B, 0, u16 KS, u16 table offset}, HPROF, HTAB
	.section .d6,"aw"
	.balign 2
	.include "lpd.inc"                    # GEO_LP (piece base of the live-view Polaroid text) and LPADV (advances)

# ---- p95 Film Edge text (mock-up C1): proportional advances.  ADV(a3 = DC, d0 = string byte: piece FP0..FP0+19 or 0xfe)
#      -> d1 = advance (FADV row of the DC's set); leaf, uses d0, d1, a0, a1.
	.section .c7,"ax"
ADV:	mov FADV,a0
	mov (DC_GEO,a3),a1
	movhu (G_PBASE,a1),d1
	cmp 0,d1
	beq AD_1
	add 2*FADV_N,a0
AD_1:	cmp 0xfe,d0
	bne AD_2
	mov FP0+20,d0
AD_2:	add -FP0,d0
	add d0,d0
	add d0,a0
	movhu (a0),d1
	ret [],4
# ---- TX(a0 = DC): draw DC.str (pieces, 0xfe space) from (DC.x, DC.y), each piece's own advance apart
TX:	mov a0,a3
	mov a3,a2
	add DC_STR,a2
TX_L:	movbu (a2),d0
	cmp 0xff,d0
	beq TX_E
	cmp 0xfe,d0
	beq TX_N
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
TX_N:	movbu (a2),d0
	call ADV,[],4
	movhu (DC_X,a3),d0
	add d1,d0
	movhu d0,(DC_X,a3)
	inc a2
	bra TX_L
TX_E:	ret [d2,d3,a2,a3],24
# ---- TXR(a0 = DC): same, right-aligned so that it ends at DC.x
TXR:	mov a0,a3
	mov a3,a2
	add DC_STR,a2
	movhu (DC_X,a3),d2
TR_L:	movbu (a2),d0
	cmp 0xff,d0
	beq TR_D
	call ADV,[],4
	sub d1,d2
	inc a2
	bra TR_L
TR_D:	movhu d2,(DC_X,a3)
	mov a3,a0
	call TX,[d2,d3,a2,a3],24
	ret [d2,d3,a2,a3],24
# ---- FMOD(a0 = DC): the model line piece (slot 18), centred in the picture width at the top text row
FMOD:	mov a0,a3
	mov FP_SS,d0
	call ADV,[],4
	movhu (DC_PW,a3),d0
	sub d1,d0
	lsr 1,d0
	and ~1,d0
	movhu d0,(DC_X,a3)
	mov (DC_GEO,a3),a0
	movhu (G_TY,a0),d0
	movhu d0,(DC_Y,a3)
	mov FP_SS,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
	ret [d2,d3,a2,a3],24


# ======================= p105: film names =======================
	.section .c7,"ax"
# ---- NMK(a0 = request) -> d0 = film-name index k (255 = none): job key at request + 0x2eac {art id, -, version 1..3, type 1 = art}
NMK:	mov 255,d0
	cmp 0,a0
	beq NK_E
	movbu (0x2eaf,a0),d1
	cmp 1,d1
	bne NK_E
	movbu (0x2eac,a0),d1
	add -0x64,d1
	cmp 23,d1
	bcc NK_E
	mov d1,d0
	add d0,d0
	add d1,d0                        # 3 (art id - 0x64)
	movbu (0x2eae,a0),d1
	add -1,d1
	cmp 3,d1
	bcc NK_0
	add d1,d0
	mov NMKT,a0
	add d0,a0
	movbu (a0),d0
	ret [],4
NK_0:	mov 255,d0
NK_E:	ret [],4
# ---- FNM(a0 = DC): Film Edge photo: name piece NM0 + 2k centred in the bottom text row (moved right of the settings line,
#      which ends at DC.x, if they would meet; dropped if it would reach the frame number at the right)
FNM:	mov a0,a3
	mov (DC_CTX,a3),a0
	call NMK,[],4
	mov (DC_ENT,a3),a0               # p107: the name shown, in entry byte 7 (W0 redraws live view when it changes)
	movbu d0,(7,a0)
	cmp 255,d0
	beq FN_E
	add d0,d0
	movhu (DC_LV,a3),d1
	cmp 0,d1
	beq FN_P
	add NMLV0,d0                     # live view: no settings line; 80 px kept for the frame number
	clr d3
	mov 80,d2
	bra FN_0
FN_P:	add NM0,d0                       # photo: right of the settings line (+ 96); 480 px for the frame number
	movhu (DC_X,a3),d3
	add 96,d3
	mov 480,d2
FN_0:	mov d0,(4,sp)
	call PROW,[d2],8
	movhu (4,a2),d1                  # w
	movhu (DC_PW,a3),d0
	sub d1,d0
	bcs FN_E
	lsr 1,d0
	and ~1,d0
	cmp d3,d0
	bcc FN_1
	mov d3,d0
FN_1:	movhu d0,(DC_X,a3)
	add d1,d0
	add d2,d0
	movhu (DC_PW,a3),d1
	cmp d1,d0
	bhi FN_E
	mov (DC_GEO,a3),a0
	movhu (G_TB,a0),d1
	movhu (DC_PH,a3),d0
	sub d1,d0
	movhu d0,(DC_Y,a3)
	mov (4,sp),d0                    # GL adds the set's piece base
	movhu (G_PBASE,a0),d1
	sub d1,d0
	movhu d0,(DC_PC,a3)
	mov a3,a0
	call GL,[d2,d3,a2,a3],24
FN_E:	ret [d2,d3,a2,a3],24
# ---- PNM(a0 = DC with CTX, ENT): Polaroid photo (buffer >= 2000 wide): name piece NM0 + 2k + 1 one line (64) under the date,
#      at the strip's left margin; geometry exactly as W_OLD (p58): top = (H - (H/8 + H/32)) & ~15, strip = H - top,
#      date / settings line y = top + (((strip - 128) >> 1) & ~15) (p105 date patch), x = offX + ((5 strip / 16) & ~31)
PNM:	mov a0,a3
	mov (DC_ENT,a3),a2
	movhu (20,a2),d0
	cmp 2000,d0
	bcs PN_E
	mov (DC_CTX,a3),a0
	mov (a0),d0
	cmp PHOTO_CB,d0
	bne PN_E
	call NMK,[],4
	cmp 255,d0
	beq PN_E
	add d0,d0
	add NM0+1,d0
	movhu d0,(DC_PC,a3)
	clr d0
	movhu d0,(DC_PW,a3)
	movhu d0,(DC_PH,a3)
	movhu (a2),d0
	movbu (3,a2),d1
	mov d1,(4,sp)
	movbu (4,a2),d1
	mov d1,(8,sp)
	movbu (2,a2),d1
	mov a3,a0
	add DC_PW,a0
	mov a3,a1
	add DC_PH,a1
	call F_SIZE,[d2,d3,a2,a3],24
	movhu (DC_PW,a3),d0
	cmp 0,d0
	beq PN_E
	movhu (DC_PH,a3),d0              # H
	mov d0,d1
	lsr 3,d1
	mov d0,d2
	lsr 5,d2
	add d2,d1
	mov d0,d2
	sub d1,d2
	and ~15,d2                       # top
	sub d2,d0                        # strip
	mov d0,d3
	add -128,d0
	lsr 1,d0
	and ~15,d0
	add d0,d2
	add 64,d2                        # second line
	movhu (22,a2),d1
	movhu (DC_PH,a3),d0
	sub d0,d1
	lsr 1,d1                         # offY
	add d1,d2
	movhu d2,(DC_Y,a3)
	mov d3,d0
	asl2 d0
	add d3,d0
	lsr 4,d0
	and ~31,d0                       # margin
	movhu (20,a2),d1
	movhu (DC_PW,a3),d2
	sub d2,d1
	lsr 1,d1                         # offX
	add d1,d0
	movhu d0,(DC_X,a3)
	mov GEO_ST,a0
	mov a0,(DC_GEO,a3)
	mov a3,a0
	call GLB,[d2,d3,a2,a3],24
PN_E:	ret [d2,d3,a2,a3],40
	.section .d7,"aw"
	.include "nm.inc"                     # NMTAB: per name piece {u16 offset / 512, u16 size / 512, u16 w, u16 h}; NMKT: (art, version) -> k


# ======================= p118: paper colours (Polaroid) and olive film base (Film Edge) =======================
	.section .p_dbg2,"ax"            # 0x1009a0c, 4 bytes: entry of the IMGPRO_MDL_CREATE_PARAM debug dump (called only from
	ret [d2,d3,a2,a3],24             #   0x100900c when (0x607757ca) bit 0 is set): returns at once; its body 0x1009a10..0x100a576
	nop                              #   is the cave .c8
	.section .c8,"ax"
# RECOL(a0 = frame cache entry, d0 = design 6 cream / 7 black / 8 olive, d1 = first row, (4, caller sp) = rows; 0 rows = the whole
#   buffer): recolours the entry's colour picture (YUYV words, buffer (entry + 8), size in bytes (entry + 80), column-major: column x
#   = (entry + 18) aligned-height pixels at buffer + 2 x x x that height).  p119: each word is read and written once (the frame
#   buffers are slow to the CPU: p118 took ~10x longer to save), words equal to the replacement (the fill) are skipped.
#   Parameters RCP + 40 (design - 6): {match, replacement, mode, lo, c_Y, m_Y, c_U, m_U, c_V, m_V, hi, k, d_Y, d_U, d_V, T}.
#   Mode 0 (paper): match (white) -> replacement; others Y' = c_Y + max(Y - lo, 0) m_Y / 256, U' / V' the same from the pair's
#   mean Y.  Mode 2 (film): neutral pixels (|U - 128| + |V - 128| <= T: the black rebate, the cream holes) the same linear map
#   (black -> olive, cream -> black holes); coloured ones (the amber text and glow) get d x w / 256 added, w = clamp((hi - Y) k /
#   256, 0, 256).  Not repeatable on recoloured pixels: callers recolour freshly drawn pictures.
	.macro RCLMP
	cmp 0,d0
	bge 1f
	clr d0
1:	cmp 255,d0
	ble 2f
	mov 255,d0
2:
	.endm
	.macro RLIN c, m                 # d0 = Y -> d0 = clamp(c + max(Y - lo, 0) * m >> 8); d1 used
	movhu (10,a1),d1
	sub d1,d0
	bcc 1f
	clr d0
1:	movhu (\m,a1),d1
	exth d1
	mul d1,d0
	asr 8,d0
	movhu (\c,a1),d1
	exth d1
	add d1,d0
	RCLMP
	.endm
	.macro RWGT                      # d0 = Y -> d0 = clamp((hi - Y) * k >> 8, 0, 256); d1 used
	movhu (24,a1),d1
	sub d0,d1
	mov d1,d0
	movhu (26,a1),d1
	mul d1,d0
	asr 8,d0
	cmp 0,d0
	bge 1f
	clr d0
1:	cmp 256,d0
	ble 2f
	mov 256,d0
2:
	.endm
	.macro RADD off, d               # byte (off, sp) += d * w >> 8, w = d0; d1 used
	movhu (\d,a1),d1
	exth d1
	mul d1,d0
	asr 8,d0
	movbu (\off,sp),d1
	add d1,d0
	RCLMP
	movbu d0,(\off,sp)
	.endm
RECOL:	mov a0,a3                        # entry
	mov a1,(8,sp)                    # p124: columns x0 << 16 | x1 (a1 = 0: all)
	add -6,d0
	mov 40,d2
	mul d2,d0
	add RCP,d0
	mov d0,(16,sp)                   # parameters
	mov (RCF+4,sp),d2                # rows (the caller's (4, sp))
	mov d1,(12,sp)                   # first row
	mov (8,a3),a0                    # buffer
	mov (80,a3),d0
	and ~3,d0
	mov a0,a2
	add d0,a2                        # end of the buffer
	mov a2,(20,sp)
	mov (16,sp),a1
	cmp 0,d2
	bne RO_B
	call SPAN,[d2,d3,a2,a3],32       # whole buffer
	ret [d2,d3,a2,a3],RCF
RO_B:	mov (8,sp),d3                    # first column
	lsr 16,d3
RO_C:	movhu (20,a3),d0                 # columns
	mov (8,sp),d1
	exthu d1
	cmp 0,d1
	beq RO_C1
	cmp d0,d1
	bcc RO_C1
	mov d1,d0                        # end column
RO_C1:	cmp d0,d3
	bcc RO_X
	movhu (18,a3),d0                 # column start (pixels) = x * aligned height + first row
	mul d3,d0
	mov (12,sp),d1
	add d1,d0
	add d0,d0                        # bytes
	mov (8,a3),a0
	add d0,a0
	mov d2,d0
	add d0,d0
	mov a0,a2
	add d0,a2
	mov (20,sp),d0                   # clamp to the buffer
	mov a2,d1
	cmp d0,d1
	bls RO_E
	mov d0,a2
RO_E:	mov (16,sp),a1
	call SPAN,[d2,d3,a2,a3],32
	inc d3
	bra RO_C
RO_X:	ret [d2,d3,a2,a3],RCF
# SPAN(a0 = first word, a2 = end, a1 = parameters): the words of [a0, a2); locals (4, sp) the word, (8, sp) mean Y / w
SPAN:	mov (a1),d2
	mov (4,a1),d3
SP_L:	cmp a2,a0
	bcc SP_X
	mov (a0),d0
	cmp d3,d0
	beq SP_N
	cmp d2,d0
	bne SP_S
	mov d3,(a0)
	bra SP_N
SP_S:	mov d0,d1                        # p130: near-black neutral (Y < 32, Cb / Cr 0x7c..0x83) in olive mode -> olive at once
	add 0x04000400,d1
	and 0xf8e0f8e0,d1
	cmp 0x80008000,d1
	bne SP_S0
	cmp OLIVEW,d3
	bne SP_S0
	mov d3,(a0)
	bra SP_N
SP_S0:	mov d0,(4,sp)
	movbu (4,sp),d0                  # mean Y of the pair
	movbu (6,sp),d1
	add d1,d0
	lsr 1,d0
	mov d0,(8,sp)
	movhu (8,a1),d0
	cmp 0,d0
	beq SP_P
	movbu (5,sp),d0                  # film: neutral?
	add -128,d0
	bge 1f
	not d0
	inc d0
1:	mov d0,(12,sp)
	movbu (7,sp),d0
	add -128,d0
	bge 2f
	not d0
	inc d0
2:	mov (12,sp),d1
	add d1,d0
	movhu (34,a1),d1
	cmp d1,d0
	ble SP_P
	movbu (4,sp),d0                  # coloured: add the olive shift
	RWGT
	RADD 4, 28
	movbu (6,sp),d0
	RWGT
	RADD 6, 28
	mov (8,sp),d0
	RWGT
	mov d0,(8,sp)
	RADD 5, 30
	mov (8,sp),d0
	RADD 7, 32
	bra SP_W
SP_P:	movbu (4,sp),d0                  # linear map
	RLIN 12, 14
	movbu d0,(4,sp)
	movbu (6,sp),d0
	RLIN 12, 14
	movbu d0,(6,sp)
	mov (8,sp),d0
	RLIN 16, 18
	movbu d0,(5,sp)
	mov (8,sp),d0
	RLIN 20, 22
	movbu d0,(7,sp)
SP_W:	mov (4,sp),d0
	mov d0,(a0)
SP_N:	inc4 a0
	bra SP_L
SP_X:	ret [d2,d3,a2,a3],32
# PFILL(a0 = DC, d0 = design 6 / 7): the entry's colour picture filled with that paper (FILL = stock DMA fill)
# SIDEF(a0 = DC, d0 = first column, d1 = columns): those whole mask columns = 0 (frame), stock DMA fill (p120)
SIDEF:	mov (DC_ENT,a0),a1
	movhu (102,a1),d2                # mask aligned height = bytes per column
	mul d2,d0
	mul d2,d1
	mov (92,a1),a0
	add d0,a0
	mov d1,d0
	clr d1
	call F_FILL,[d2,d3,a2,a3],60
	ret [d2,d3,a2,a3],24
PFILL:	add -6,d0
	mov 40,d1
	mul d1,d0
	add RCP+4,d0
	mov d0,a1
	mov (a1),d0
	clr d1
	call FILL,[d2,d3,a2,a3],24
	ret [d2,d3,a2,a3],24
# PBND(a0 = DC) -> d0 = buffer row 16 above the Polaroid photo strip's first text line (as W_OLD / PNM: top = (H - H/8 - H/32)
#   & ~15, strip = H - top, line = top + ((strip - 128) / 2 & ~15), + offY)
PBND:	mov a0,a3
	mov (DC_ENT,a3),a2
	clr d0
	movhu d0,(DC_PW,a3)
	movhu d0,(DC_PH,a3)
	movhu (a2),d0
	movbu (3,a2),d1
	mov d1,(4,sp)
	movbu (4,a2),d1
	mov d1,(8,sp)
	movbu (2,a2),d1
	mov a3,a0
	add DC_PW,a0
	mov a3,a1
	add DC_PH,a1
	call F_SIZE,[d2,d3,a2,a3],24
	movhu (DC_PH,a3),d0              # H
	mov d0,d1
	lsr 3,d1
	mov d0,d2
	lsr 5,d2
	add d2,d1
	mov d0,d2
	sub d1,d2
	and ~15,d2                       # top
	sub d2,d0                        # strip
	add -128,d0
	lsr 1,d0
	and ~15,d0
	add d0,d2                        # first text line
	movhu (22,a2),d1
	movhu (DC_PH,a3),d0
	sub d0,d1
	lsr 1,d1                         # offY
	add d1,d2
	add -16,d2
	and ~1,d2
	mov d2,d0
	ret [d2,d3,a2,a3],40
	.balign 4
RCP:	.long 0x80ff80ff, 0x84ed79ed     # 6 cream #f2ede0, ink #342e28
	.short 0, 43, 47, 229, 124, -4, 132, 0, 0, 0, 0, 0, 0, 0, 0, 0
	.long 0x80ff80ff, 0x80168016     # 7 black #161616, ink #e8e4dc
	.short 0, 43, 228, -249, 123, 6, 131, -3, 0, 0, 0, 0, 0, 0, 0, 0
	.long 0x81107f10, OLIVEW         # 8 olive #342d1b (Photo Story film base), black holes
	.short 2, 16, 45, -34, 118, 10, 133, -5, 100, 819, 29, -9, 4, 24, 0, 0

	.section .c8,"ax"
# ---- GLCO(a0 = DC, d0 = picture id, d1 = kind): GLC, then for an olive photo (design 8, not live view) the decoded colour cell
#      (buffer x = (r12 - w) / 2, y = (r14 - h) / 2, w x h) goes through RECOL's olive mode: black rebate -> olive, amber kept.
#      Overlapping glyph cells: each decode rewrites its whole cell, which is then recoloured once.
GLCO:	mov a0,a3
	mov d1,(8,sp)
	call GLC,[d2,d3,a2,a3],144
	mov (8,sp),d1
	cmp 0,d1
	bne GO_X
	movhu (DC_DES,a3),d0
	cmp 8,d0
	bne GO_X
	movhu (DC_LV,a3),d0
	cmp 0,d0
	bne GO_X
	movhu (DC_PC,a3),d0              # p125b: the olive hole piece is already olive / black
	cmp Z_SIDE,d0
	beq GO_X
	movhu (DC_JW,a3),d1              # w
	movhu (DC_R12,a3),d0             # 2 x + w
	sub d1,d0
	lsr 1,d0                         # x
	mov d0,d2
	add d1,d2                        # x + w
	asl 16,d0
	or d2,d0
	mov d0,a1
	movhu (DC_JH,a3),d1              # h
	mov d1,(4,sp)
	movhu (DC_R14,a3),d0             # 2 y + h
	sub d1,d0
	lsr 1,d0
	mov d0,d1                        # first row
	mov (DC_ENT,a3),a0
	mov 8,d0
	call RECOL,[d2,d3,a2,a3],RCF
GO_X:	ret [d2,d3,a2,a3],48
	.section .d8,"aw"
# (p125 HOLR hole-shape table removed in p125b)

	.section .c2,"ax"                # p129: DIR60 moved out of .c4 (full after the F_DEC code check)
# DIR60 -> a0 = RAM directory entry 60 of the frame picture bank (res0)
DIR60:	movbu (BANKS),d0
	asl2 d0
	mov DIRS,a0
	mov (d0,a0),a0
	add 960,a0
	ret [],4

	.section .c8,"ax"
# ---- GLC(a0 = DC, d0 = picture id, d1 = kind) (p130: moved from .c4; DC.fl = 1 when the piece was not decoded)
GLC:	mov a0,a3
	movhu d1,(DC_KIND,a3)
	mov d0,d2
	clr d0                           # p130: decode-failed flag (HOLC) (p131: after d2 = picture id; p130 cleared d0 first -> every load asked for piece 0)
	movbu d0,(DC_FL,a3)
	clr d3                           # p128: tries (F_LOAD / F_DEC can fail while the save holds the work pool)
GC_R:	mov sp,a0                        # zero the 84-byte source descriptor at sp+12
	add 12,a0
	clr d0
	mov 21,d1
GC_Z:	mov d0,(a0)
	inc4 a0
	add -1,d1
	bne GC_Z
	movhu (DC_JH,a3),d0
	mov d0,(4,sp)
	mov d2,d0
	movhu (DC_JW,a3),d1
	mov (DC_CTX,a3),a0
	mov sp,a1
	add 12,a1
	call F_LOAD,[d2,d3,a2,a3],28
	exthu d0
	cmp 0,d0
	beq GC_L
	inc d3                           # p128: wait a few ticks (dly_tsk) and load again
	cmp NTRY,d3
	bcc GC_FE
	mov DLYT,d0
	call F_DLY,[d2,a2,a3],16
	bra GC_R
GC_L:	mov (DC_ENT,a3),a0               # 32 bytes of the target picture descriptor -> sp+96
	add 8,a0
	movhu (DC_KIND,a3),d0
	cmp 0,d0
	beq GC_K
	add 84,a0
GC_K:	mov sp,a1
	add 96,a1
	mov 8,d1
GC_C:	mov (a0),d0
	mov d0,(a1)
	inc4 a0
	inc4 a1
	add -1,d1
	bne GC_C
	mov sp,a2
	add 96,a2
	movhu (DC_R12,a3),d0
	movhu d0,(12,a2)
	movhu (DC_R14,a3),d0
	movhu d0,(14,a2)
	movhu (DC_R16,a3),d0
	movhu d0,(16,a2)
	movhu (DC_R18,a3),d0
	movhu d0,(18,a2)
GC_D:	mov (DC_CTX,a3),a0
	mov sp,a1
	add 12,a1
	mov a2,d1
	mov 0xf006,d0
	call F_DEC,[d2,d3,a2,a3],16
	exthu d0
	cmp 0,d0
	beq GC_F
	cmp 0x9e01,d0                    # p129: retry only "no work memory" (0x44b0fd / 0x44f016, before anything is queued);
	beq GC_RD                        #   p128 retried every status and could queue a second decode behind a pending one: save hung
	cmp 0x9ec3,d0
	bne GC_FD
GC_RD:	inc d3                           # p128: no work memory: wait and decode again
	cmp NTRY,d3
	bcc GC_FD
	mov DLYT,d0
	call F_DLY,[d2,a2,a3],16
	bra GC_D
	bra GC_F
GC_FD:	mov 1,d0                         # p130: decode failed: note it, free the source
	movbu d0,(DC_FL,a3)
GC_F:	mov (DC_CTX,a3),a0
	mov sp,a1
	add 12,a1
	call F_FREE,[a2],8
GC_E:	ret [d2,d3,a2,a3],144
GC_FE:	mov 1,d0                         # p130: load failed 20 times
	movbu d0,(DC_FL,a3)
	bra GC_E

# ---- HOLC(a0 = DC): olive photo, the hole just drawn by GL failed to decode -> the rounded 92 x 92 black hole as one colour
#      DMA fill per column (inset table HOLV, radius 24, even rows); clears DC.fl
HOLC:	mov a0,a3
	movbu (DC_FL,a3),d0
	clr d1
	movbu d1,(DC_FL,a3)
	cmp 0,d0
	beq HO_X
	movhu (DC_DES,a3),d0
	cmp 8,d0
	bne HO_X
	movhu (DC_LV,a3),d0
	cmp 0,d0
	bne HO_X
	movhu (DC_OX,a3),d0              # x = OX + DC.x + 2, y = OY + DC.y + 2 (buffer)
	movhu (DC_X,a3),d1
	add d1,d0
	add 2,d0
	mov d0,(12,sp)
	movhu (DC_OY,a3),d0
	movhu (DC_Y,a3),d1
	add d1,d0
	add 2,d0
	mov d0,(16,sp)
	clr d3
HO_L:	mov HOLV,a0
	add d3,a0
	movbu (a0),d2                    # inset v
	mov (DC_ENT,a3),a2
	movhu (18,a2),d0                 # aligned height (pixels)
	mov (12,sp),d1
	add d3,d1
	mul d1,d0                        # (x + c) * AH
	mov (16,sp),d1
	add d1,d0
	add d2,d0
	add d0,d0                        # bytes
	mov (8,a2),a0
	add d0,a0
	mov 92,d0
	sub d2,d0
	sub d2,d0
	add d0,d0                        # 2 * (92 - 2v) bytes
	mov BLACKW,d1
	call F_FILL,[d2,d3,a2,a3],60
	inc d3
	cmp 92,d3
	bcs HO_L
HO_X:	ret [d2,d3,a2,a3],48
# ---- LVOR(a0 = DC): live-view olive recolour of the rebate only: top / bottom band (all columns), then the window rows of the
#      columns up to OX + SIDE + CR and from OX + PW - SIDE - CR (sides + rounded corners)
LVOR:	mov a0,a3
	mov (DC_GEO,a3),a2
	movhu (G_BAND,a2),d0
	mov d0,(4,sp)
	movhu (DC_OY,a3),d1
	mov 0,a1
	mov (DC_ENT,a3),a0
	mov 8,d0
	call RECOL,[d2,d3,a2,a3],RCF
	movhu (G_BAND,a2),d0
	mov d0,(4,sp)
	movhu (DC_OY,a3),d1
	movhu (DC_PH,a3),d0
	add d0,d1
	movhu (G_BAND,a2),d0
	sub d0,d1
	mov 0,a1
	mov (DC_ENT,a3),a0
	mov 8,d0
	call RECOL,[d2,d3,a2,a3],RCF
	movhu (DC_PH,a3),d0              # window rows
	movhu (G_BAND,a2),d1
	sub d1,d0
	sub d1,d0
	cmp 0,d0
	ble LO_X
	mov d0,(8,sp)
	mov d0,(4,sp)
	movhu (DC_OX,a3),d0              # left: columns 0 .. OX + SIDE + CR
	movhu (G_SIDE,a2),d1
	add d1,d0
	movhu (G_CR,a2),d1
	add d1,d0
	mov d0,a1
	movhu (DC_OY,a3),d1
	movhu (G_BAND,a2),d0
	add d0,d1
	mov (DC_ENT,a3),a0
	mov 8,d0
	call RECOL,[d2,d3,a2,a3],RCF
	mov (8,sp),d0
	mov d0,(4,sp)
	movhu (DC_OX,a3),d0              # right: OX + PW - SIDE - CR .. end
	movhu (DC_PW,a3),d1
	add d1,d0
	movhu (G_SIDE,a2),d1
	sub d1,d0
	movhu (G_CR,a2),d1
	sub d1,d0
	asl 16,d0
	mov d0,a1
	movhu (DC_OY,a3),d1
	movhu (G_BAND,a2),d0
	add d0,d1
	mov (DC_ENT,a3),a0
	mov 8,d0
	call RECOL,[d2,d3,a2,a3],RCF
LO_X:	ret [d2,d3,a2,a3],48
	.section .d8,"aw"
HOLV:	.byte 20,16,14,12,10,8,8,6,6,4,4,4,2,2,2,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,2,2,2,4,4,4,6,6,8,8,10,12,14,16,20
