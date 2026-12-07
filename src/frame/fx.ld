B = 0x7D971020;
F_FRAME = B + 0x4618ee; F_SIZE = B + 0x450688; F_DATE = B + 0x14098d; F_LOAD = B + 0x46237f; F_DEC = B + 0x46243a; F_DLY = B + 0x1070b;
F_FREE = B + 0x44b135; F_FILL = B + 0x44beb3; W_OLD = B + 0x194c20; T_TOK = B + 0x37cd40; PAIR = B + 0x4620f1; F_SUBMIT = B + 0x44e1c3;
ROUTE = B + 0x45138f; GETS = B + 0x55bf8; FMUL = B + 0x1032ba; FADD = B + 0x103295; FSUB = B + 0x10328e; FDIV = B + 0x1032a8; CMP_NE = B + 0x462074; F_REL = B + 0x461d82; BANKS = 0x6048b138; DIRS = 0xa0ab2a78;
SECTIONS {
  .p_route B + 0x450527 : { *(.p_route) }
  .p_hook  B + 0x452363 : { *(.p_hook) }
  .p_cmp   B + 0x46204e : { *(.p_cmp) }
  .p_pb    B + 0x44ec57 : { *(.p_pb) }
  .p_note  B + 0x49e91a : { *(.p_note) }
  .p_dbg   B + 0x12fb8c : { *(.p_dbg) }
  .p_star  B + 0x436906 : { *(.p_star) }
  .p_prf   B + 0x434a03 : { *(.p_prf) }
  .p_dbg2  B + 0x1009a0c : { *(.p_dbg2) }
  .c2 B + 0x623478 : { *(.c2) *(.d2) }
  .c4 B + 0xe9cc62 : { *(.c4) }
  .c3 B + 0xd2006c : { *(.c3) . = ALIGN(4); *(.d3) }
  .c5 B + 0xfd1714 : { *(.c5) *(.d5) }
  .c6 B + 0x1025704 : { *(.c6) *(.d6) }
  .c1 B + 0x37cf54 : { *(.c1) *(.d1) }
  .c0 B + 0x194f88 : { *(.c0) *(.d0) }
  .c7 B + 0x12fb90 : { *(.c7) *(.d7) }
  .c8 B + 0x1009a10 : { *(.c8) *(.d8) }
  /DISCARD/ : { *(*) }
}
