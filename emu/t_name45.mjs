// p76 frame code in the CPU emulator: W0 for Quartz (design 2), Film (design 3) and Polaroid (0) on photos, in live
// view (shared entry, repaint marker in entry byte 6, Polaroid restore) and movie; route patch, key compare, pre-build.
// Hardware-facing firmware calls are stubbed and logged; picture size (0x450688), buffer size (0x45059d), the frame
// pair lookup (0x4620f1) and the token writer T run for real.
import * as H from './harness.mjs';
import fs from 'fs';
const S = '/path/to/workspace/';
const B = H.BASE, R = H.R;
const syms = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/syms.json')).syms;
H.setup(process.env.MAIN || ('/path/to/workspace/w/frame45/main_test.bin'), [[0x20000000, 0x100000], [0x60480000, 0x10000], [0xa0ab0000, 0x10000], [0xa0ac0000, 0x10000], [0x47000000, 0x10000]]);
// The COMMON block (0x42900020 .. 0x441fffe0) is NOT in CPU memory on the camera: it is only read through the resource
// loader (sector reads, 0x26df4a).  p78 read its piece table there and everything broke.  Any CPU access is a test failure.
const COM_LO = 0x42900000, COM_HI = 0x44200000;
function checkCommon(tag) { const bad = H.lazyPages ? H.lazyPages().filter(a => a >= COM_LO && a < COM_HI) : [];
  if (bad.length) { console.log('FAIL: CPU access into the COMMON block', tag, bad.map(a => a.toString(16))); process.exitCode = 1; } }
const STUB = { F_FRAME: [0x4618ee, [0xdf, 0xf0, 28]], F_DATE: [0x14098d, [0xdf, 0x00, 4]],
  F_LOAD: [0x46237f, [0xdf, 0xf0, 28]], F_DEC: [0x46243a, [0xdf, 0xf0, 16]], F_FREE: [0x44b135, [0xdf, 0x20, 8]],
  F_FILL: [0x44beb3, [0xdf, 0xf0, 60]], W_OLD: [0x194c20, [0xdf, 0xf0, 136]], ROUTE: [0x45138f, [0xdf, 0xf0, 36]],
  F_SUBMIT: [0x44e1c3, [0xdf, 0xf0, 40]], GETS: [0x55bf8, [0xdf, 0xc0, 12]],
  ALLOC: [0x44b0fd, [0xdf, 0x20, 8]], USEC: [0x1d56, [0xdf, 0x00, 4]], MALLOC: [0x20e7, [0xdf, 0x00, 4]] };
// keep the real buffer-size code reachable: it is called through 0x45067f below, before the stubs matter
const at = {};
const JOB = 0x20000000, REC = 0x20000100, KEY = 0x20000200, ENT = 0x20001000, P = 0x20010000;
const CBUF = 0x30000000, MBUF = 0x38000000, WA = 0x20003000;
const CORE = S + 'ext/om-emu-main/om-emu-main/emu/src/core/';
const cpu = await import(CORE + 'cpu.mjs');
let log = [];
const u32 = (a) => H.rd32(a) >>> 0;
function runAt(site, after, regs, stack = {}, limit = 2e7) {
  cpu.resetCpu(0); R[H.SP] = 0x100f0000; R[H.PC] = site;
  for (const [k, v] of Object.entries(regs)) R[{ d0: 0, d1: 1, d2: 2, d3: 3, a0: 4, a1: 5, a2: 6, a3: 7 }[k]] = v | 0;
  for (const [off, v] of Object.entries(stack)) H.wr32(0x100f0000 + (+off), v);
  let n = 0;
  while ((R[H.PC] >>> 0) !== (after >>> 0)) {
    const pc = R[H.PC] >>> 0; trace(pc);
    try { cpu.step(); } catch (e) { throw new Error('fault ' + (e.code ?? e) + ' at ' + pc.toString(16) + ' addr ' + ((e.addr >>> 0) || 0).toString(16)); }
    if (++n > limit) throw new Error('limit at ' + (R[H.PC] >>> 0).toString(16));
  }
  return { d0: R[0], a0: R[4], n };
}
function bufSize(code, type, b3) {       // real 0x45059d through its call site in 0x450670
  H.wr16(WA, 0); H.wr16(WA + 2, 0);
  const r = runAt(B + 0x45067f, B + 0x450684, { a0: WA, a1: WA + 2, d0: code, d1: type }, { 4: b3 });
  return (r.d0 & 0xff) ? [H.rd16(WA), H.rd16(WA + 2)] : null;
}
function picSize(code, type, b3, b4) {
  H.wr16(WA, 0); H.wr16(WA + 2, 0);
  const r = runAt(B + 0x194c56, B + 0x194c5d, { a0: WA, a1: WA + 2, d0: code, d1: type }, { 4: b3, 8: b4 });
  return (r.d0 & 0xff) ? [H.rd16(WA), H.rd16(WA + 2)] : null;
}
function installStubs() { [0xdf, 0xa0, 8].forEach((b, i) => H.wr8(0x47001cce + i, b)); at[0x47001cce] = 'MEMSET'; for (const [n, [off, ret]] of Object.entries(STUB)) { ret.forEach((b, i) => H.wr8(B + off + i, b)); at[B + off] = n; } }
let entryLive = false, dateTick = 0, CLOCK = 0;
// camera settings seen through the getter 0x55bf8 (id:index -> value); art filter 0x9481 (6 -> 0x9d11), effect 0x44d1[index]
let SET = {}, getsCalls = 0;
const ARTIDX = { 0x64: 0, 0x65: 4, 0x66: 5, 0x67: 8, 0x68: 1, 0x69: 2, 0x6a: 9, 0x6b: 6, 0x6c: 7, 0x6d: 3, 0x77: 10, 0x78: 11, 0x79: 12, 0x7a: 13 };
function setArt(art, eff, viaPM = false) { SET = {}; if (viaPM) { SET['9481:0'] = 6; SET['9d11:0'] = art; } else SET['9481:0'] = art;
  if (art in ARTIDX) SET['44d1:' + ARTIDX[art]] = eff; }
function trace(pc) {
  const n = at[pc]; if (!n) return;
  const sp = R[H.SP] >>> 0, a0 = R[4] >>> 0, a1 = R[5] >>> 0, d0 = R[0] >>> 0, d1 = R[1] >>> 0;
  if (n === 'MEMSET') { for (let i = 0; i < (d1 >>> 0); i++) H.wr8(a0 + i, d0 & 0xff); return; }
  const frame = STUB[n][1][2], arg = (k) => u32(sp + frame + 4 * k);
  if (n === 'F_FRAME') { log.push({ f: n, job: a0, key: [...Array(6).keys()].map(i => H.rd8(a1 + i)) }); R[4] = entryLive ? ENT : 0; }
  else if (n === 'F_DATE') { dateTick++; H.wr16(a0, 2026); H.wr8(a0 + 2, 12); H.wr8(a0 + 3, 1); H.wr8(a0 + 4, 22); H.wr8(a0 + 5, 40 + (dateTick >> 6) % 20); H.wr8(a0 + 6, (dateTick * 7) % 60); }
  else if (n === 'F_LOAD') { log.push({ f: n, id: d0 & 0xffff, w: d1 & 0xffff, h: arg(1) & 0xffff, ctx: a0, dir: [u32(DIR + 960), u32(DIR + 964)] }); R[0] = 0; }
  else if (n === 'F_DEC') { const d = d1; log.push({ f: n, buf: u32(d), fmt: H.rd16(d + 8), L: H.rd16(d + 10), x: (H.rd16(d + 12) - H.rd16(d + 16)) / 2, y: (H.rd16(d + 14) - H.rd16(d + 18)) / 2, w: H.rd16(d + 16), h: H.rd16(d + 18), flags: d0, ctx: a0 }); R[0] = 0; }
  else if (n === 'F_FREE') log.push({ f: n });
  else if (n === 'F_FILL') { log.push({ f: n, buf: a0, n: d0, v: d1 }); R[0] = 0; }
  else if (n === 'W_OLD') { log.push({ f: n, job: a0, key5: H.rd8(a1 + 5) }); R[4] = entryLive ? ENT : 0; }
  else if (n === 'ROUTE') log.push({ f: n, flags: u32(a0 + 16) });
  else if (n === 'GETS') { R[0] = SET[(d0 & 0xffff).toString(16) + ':' + (d1 & 0xffff)] ?? 0; getsCalls++; }
  else if (n === 'USEC') { CLOCK = (CLOCK + 1000) & 0x3fffffff; R[0] = CLOCK; }
  else if (n === 'MALLOC') { R[4] = 0x20080000; }
  else if (n === 'F_SUBMIT') { log.push({ f: n, req: a0, d0, a2: R[6] >>> 0, noted: u32(DIR + 988) }); R[0] = 0; }
  else if (n === 'ALLOC') { H.wr32(a1 + 64, H.rd16(a1 + 8) === 930 ? CBUF : MBUF); log.push({ f: n, fmt: H.rd16(a1 + 8), n: u32(a1 + 72) }); R[0] = 0; }
}
const DIR = 0x20020000;
function setEntry(key, buf) {
  const [bw, bh] = buf;
  for (let a = 0; a < 180; a += 4) H.wr32(ENT + a, 0);
  for (let i = 0; i < 6; i++) H.wr8(ENT + i, key[i]);
  const Lc = (bh + 31) & ~31, Lm = (bh + 63) & ~63;
  H.wr32(ENT + 8, CBUF); H.wr16(ENT + 16, 930); H.wr16(ENT + 18, Lc); H.wr16(ENT + 20, bw); H.wr16(ENT + 22, bh);
  H.wr16(ENT + 24, bw); H.wr16(ENT + 26, bh); H.wr16(ENT + 32, bw >> 1); H.wr16(ENT + 34, bh >> 1); H.wr32(ENT + 80, 2 * Lc * bw);
  H.wr32(ENT + 92, MBUF); H.wr16(ENT + 100, 932); H.wr16(ENT + 102, Lm); H.wr16(ENT + 104, bw); H.wr16(ENT + 106, bh);
  H.wr16(ENT + 108, bw); H.wr16(ENT + 110, bh); H.wr32(ENT + 164, Lm * bw);
  entryLive = true;
}
const PHOTO_CB = 0x7de1c4b8, LV_CB = 0x7de0ac2a;
let builder = 'photo';
function setJob(design) {
  for (let a = 0; a < 0x400; a += 4) H.wr32(JOB + a, 0);
  if (builder === 'photo') { H.wr32(JOB, PHOTO_CB); H.wr32(JOB + 4, REC); H.wr32(REC + 124, P); }
  else { H.wr32(JOB, LV_CB); H.wr32(JOB + 4, 0xdead0000); }   // live-view builder: +4 is not a record context (unmapped here)
  for (let a = 0x49c0; a < 0x49d0; a++) H.wr8(P + a, 0); H.wr8(P + 0x49bf, 1);   // an art effect is chosen
  if (design === 2) H.wr8(P + 0x49c6, 1); if (design === 3) H.wr8(P + 0x49c5, 1);
  H.wr32(P + 0x954, 14); H.wr32(P + 0x958, 1); H.wr32(P + 0x95c, 71); H.wr32(P + 0x960, 10);
  H.wr32(P + 0x934, 1); H.wr32(P + 0x938, 250); H.wr16(P + 0x966, 200);
}
function setKey(k) { H.wr16(KEY, k[0] | (k[1] << 8)); for (let i = 2; i < 6; i++) H.wr8(KEY + i, k[i]); }
const FLAG = { 0: 0x8000, 2: 0x100, 3: 0x200, 5: 0x2000, 6: 0x1000 };
function prepare(design, type = 0, job = JOB - 4) {   // RT through its call in the job prepare (a0 = job, request = job + 4)
  H.wr32(job + 16, FLAG[design] | 0x40000); H.wr8(job + 25, type);
  const keep = log; log = []; runAt(B + 0x44edf2, B + 0x44edf7, { a0: job }); const r = log; log = keep; return r;
}
function hook(design, key, { rt = true } = {}) {
  log = []; setJob(design); setKey(key);
  if (rt) { const r = prepare(design); log.push({ f: 'RT', flags: r[0].flags }); }
  const r = runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
  return { ret: (r.a0 >>> 0).toString(16), steps: r.n, key5: H.rd8(KEY + 5), mark: H.rd8(ENT + 6), log };
}
// sizes first, with the real code
const sizes = {};
const mk = (code, t, b3, b4) => [code & 0xff, code >> 8, t, b3, b4, 0x55];
const SC = { st43: mk(0, 0, 0, 1), st32: mk(0, 0, 0, 2), st169: mk(0, 0, 0, 3), st11: mk(0, 0, 0, 4), st34: mk(0, 0, 0, 9),
  lv43: mk(0x10, 0, 0, 1), lv32: mk(0x10, 0, 0, 2), lv169: mk(0x10, 0, 0, 3), lv11: mk(0x10, 0, 0, 4), lv34: mk(0x10, 0, 0, 9),
  lvbig: mk(0x10, 0, 3, 1), mov: mk(4, 0, 0, 0) };
for (const [k, key] of Object.entries(SC)) sizes[k] = { buf: bufSize(key[0], key[2], key[3]), pic: picSize(key[0], key[2], key[3], key[4]) };
installStubs();
H.wr8(0x6048b138, 0); H.wr32(0xa0ab2a78, DIR); for (let a = 0; a < 1040; a += 4) H.wr32(DIR + a, 0);
const out = { sizes, scenes: {} };
// ---------------- p105 film names ----------------
const rows = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/rows.json'));
const NM = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/nm.json'));       // {NM0, strings, kt}
const NM0 = NM.NM0, PIECE0 = syms.PIECE0;
function setNameKey(art, ver, type = 1) { const a = JOB + 0x2eac; H.wr8(a, art); H.wr8(a + 1, 0); H.wr8(a + 2, ver); H.wr8(a + 3, type); }
function decodes(L) {      // pair every F_LOAD (dir = piece address / size) with the following F_DEC
  const r = []; for (let i = 0; i < L.length; i++) if (L[i].f === 'F_LOAD') { const d = L.slice(i + 1).find(e => e.f === 'F_DEC'); r.push({ addr: L[i].dir[0], size: L[i].dir[1], w: L[i].w, h: L[i].h, x: d.x, y: d.y, dw: d.w, dh: d.h, buf: d.buf }); } return r; }
const pieceAt = (addr) => rows.findIndex(r => r[0] === addr);
let fails = 0; const fail = (...a) => { fails++; console.log('FAIL', ...a); };
const res = { fe: [], po: [], none: [], lv: [], table: [] };
// 1) table: every (art, version) through the real NMK (FNM's first steps: driven via a Film Edge photo)
const FE_GEO = { tb: 238 };
for (const k of ['st43', 'st32', 'st169', 'st11', 'st34']) for (const [art, ver] of [[0x78, 2], [0x6a, 2], [0x65, 1], [0x79, 3], [0x7a, 2]]) {
  setEntry(SC[k], sizes[k].buf); log = []; setJob(3); setKey(SC[k]); setNameKey(art, ver); prepare(3); setNameKey(art, ver);
  runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
  const D = decodes(log), want = NM.kt[(art - 0x64) * 3 + ver - 1], pc = NM0 + 2 * want;
  const nm = D.filter(d => pieceAt(d.addr) >= NM0);
  const [bw, bh] = sizes[k].buf, [pw0, ph0] = sizes[k].pic;
  const ox = Math.max(0, ((bw - pw0) >> 1) & ~1), oy = Math.max(0, ((bh - ph0) >> 1) & ~1), PW = bw - 2 * ox, PH = bh - 2 * oy;
  const row = rows[pc], w = row[2];
  // the settings line: the last decodes before the name at y = PH - tb
  const set = D.filter(d => pieceAt(d.addr) < NM0 && d.y === oy + PH - FE_GEO.tb && d.buf === CBUF);
  const setEnd = set.length ? Math.max(...set.slice(-12).map(d => d.x + 0)) : 0;
  let x = ((PW - w) >> 1) & ~1; const lastSet = set.length ? set[set.length - 1] : null;
  const r = { k, art: art.toString(16), ver, want, name: NM.strings[want], n: nm.length, pc: nm.length ? pieceAt(nm[0].addr) : -1, x: nm[0]?.x, y: nm[0]?.y, w: nm[0]?.dw, h: nm[0]?.dh, PW, PH, ox, oy, centred: ox + x, lastSetX: lastSet?.x, lastSetW: lastSet?.dw };
  res.fe.push(r);
  if (nm.length !== 1 || r.pc !== pc || r.y !== oy + PH - FE_GEO.tb || r.w !== w || r.h !== 72 || r.x < (lastSet ? lastSet.x + lastSet.dw : 0) + 64 || r.x + r.w > ox + PW - 480 || nm[0].buf !== CBUF) fail('fe', r);
}
// 2) Polaroid photos: name under the date at the strip's left margin
for (const k of ['st43', 'st32', 'st169', 'st11', 'st34']) for (const [art, ver] of [[0x64, 1], [0x69, 3], [0x6d, 2], [0x77, 2]]) {
  setEntry(SC[k], sizes[k].buf); log = []; setJob(0); setKey(SC[k]); prepare(0); setNameKey(art, ver);
  runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
  const D = decodes(log), want = NM.kt[(art - 0x64) * 3 + ver - 1], pc = NM0 + 2 * want + 1;
  const [bw, bh] = sizes[k].buf, [W, Hh] = sizes[k].pic;
  const top = (Hh - ((Hh >> 3) + (Hh >> 5))) & ~15, strip = Hh - top, offY = (bh - Hh) >> 1, offX = (bw - W) >> 1;
  const y = offY + top + (((strip - 128) >> 1) & ~15) + 64, x = offX + ((5 * strip >> 4) & ~31);
  const r = { k, art: art.toString(16), ver, name: NM.strings[want], calls: log.map(e => e.f).join(' '), n: D.length, pc: D.length ? pieceAt(D[0].addr) : -1, x: D[0]?.x, y: D[0]?.y, w: D[0]?.dw, h: D[0]?.dh, want: { x, y, pc }, buf: [bw, bh], pic: [W, Hh] };
  res.po.push(r);
  if (D.length !== 1 || r.pc !== pc || r.x !== x || r.y !== y || r.w !== rows[pc][2] || r.h !== 64 || D[0].buf !== CBUF || y + 64 > bh || x + r.w > bw) fail('po', r);
}
// 3) no name: type 0, art without a name, version 0 / 4, null-ish request, not a photo callback
for (const [art, ver, type, tag] of [[0x64, 1, 0, 'type 0'], [0x70, 1, 1, 'art 0x70'], [0x63, 1, 1, 'art 0x63'], [0x7b, 1, 1, 'art 0x7b'], [0x64, 0, 1, 'ver 0'], [0x64, 4, 1, 'ver 4'], [0x65, 2, 1, 'VELVIA II (no name row)']]) {
  for (const des of [0, 3]) {
    setEntry(SC.st43, sizes.st43.buf); log = []; setJob(des); setKey(SC.st43); prepare(des); setNameKey(art, ver, type);
    runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
    const nm = decodes(log).filter(d => pieceAt(d.addr) >= NM0);
    res.none.push({ tag, des, n: nm.length }); if (nm.length) fail('none', tag, des, nm);
  }
}
// 4) live view: Film Edge name (live-view piece NMLV0 + 2k) centred at PH - 40; Polaroid name (NMLV0 + 2k + 1) under the date
builder = 'lv'; H.wr32(DIR + 988, P);
const NMLV0 = NM.NMLV0;
for (const k of ['lv43', 'lv32', 'lv34', 'lv169', 'lv11', 'lvbig']) for (const des of [3, 0]) for (const [art, ver] of [[0x78, 2], [0x6a, 1], [0x65, 1]]) {
  const key0 = SC[k].slice(); key0[5] = 0; setEntry(key0, sizes[k].buf); log = []; setJob(des); setKey(SC[k]); prepare(des); setNameKey(art, ver);
  runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
  const D = decodes(log), want = NM.kt[(art - 0x64) * 3 + ver - 1], pc = NMLV0 + 2 * want + (des === 0 ? 1 : 0);
  const nm = D.filter(d => pieceAt(d.addr) >= NM0);
  const [bw, bh] = sizes[k].buf, [pw0, ph0] = sizes[k].pic;
  const ox = Math.max(0, ((bw - pw0) >> 1) & ~1), oy = Math.max(0, ((bh - ph0) >> 1) & ~1);
  let x, y;
  if (des === 3) { const PW = bw - 2 * ox, PH = bh - 2 * oy; x = ox + (((PW - rows[pc][2]) >> 1) & ~1); y = oy + PH - 40; }
  else { const strip = (ph0 * 5) >> 5, top = ph0 - strip, margin = (11 * strip) >> 5; x = ox + margin; y = oy + ((top + ((strip - 28) >> 1)) & ~1) + 12; }
  const r = { k, des, art: art.toString(16), ver, name: NM.strings[want], n: nm.length, pc: nm.length ? pieceAt(nm[0].addr) : -1, x: nm[0]?.x, y: nm[0]?.y, w: nm[0]?.dw, h: nm[0]?.dh, want: { pc, x, y }, b7: H.rd8(ENT + 7) };
  res.lv.push(r);
  if (k === 'lv43' && art === 0x6a) { res.lvlogs = res.lvlogs || {}; res.lvlogs[des === 3 ? 'fe_lv43' : 'po_lv43'] = { size: sizes[k], log }; }
  if (k === 'lv34' && art === 0x78) { res.lvlogs = res.lvlogs || {}; res.lvlogs[des === 3 ? 'fe_lv34' : 'po_lv34'] = { size: sizes[k], log }; }
  if (nm.length !== 1 || r.pc !== pc || r.x !== x || r.y !== y || r.w !== rows[pc][2] || r.h !== 16) fail('lv', r);
  if (des === 3 && r.b7 !== want) fail('lv b7', r);
}
// 7) live view keeps the frame while the film is the same, redraws on a film change (Film Edge: entry byte 7; Polaroid: checksum)
res.redraw = [];
for (const des of [3, 0]) {
  const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf);
  for (const [tag, art, ver] of [['PNH 400', 0x78, 2], ['same', 0x78, 2], ['CLASSIC CHROME 200', 0x6a, 1], ['same', 0x6a, 1], ['VELVIA', 0x65, 1]]) {
    log = []; setJob(des); setKey(SC.lv43); prepare(des); setNameKey(art, ver); runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
    const nm = decodes(log).filter(d => pieceAt(d.addr) >= NM0), want = NM.kt[(art - 0x64) * 3 + ver - 1];
    const r = { des, tag, loads: decodes(log).length, names: nm.map(d => (pieceAt(d.addr) - NMLV0) >> 1) };
    res.redraw.push(r);
    if (tag === 'same' ? r.loads !== 0 : (r.names.length !== 1 || r.names[0] !== want)) fail('redraw', r);
  }
}
builder = 'photo';
// 5) every (art, version): NMKT through Film Edge photos vs the build's table
for (let art = 0x64; art <= 0x7a; art++) for (let ver = 1; ver <= 3; ver++) {
  setEntry(SC.st43, sizes.st43.buf); log = []; setJob(3); setKey(SC.st43); prepare(3); setNameKey(art, ver);
  runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
  const nm = decodes(log).filter(d => pieceAt(d.addr) >= NM0), want = NM.kt[(art - 0x64) * 3 + ver - 1];
  const got = nm.length ? (pieceAt(nm[0].addr) - NM0) / 2 : 255; res.table.push([art.toString(16), ver, got]);
  if (got !== want || nm.length > 1) fail('table', art.toString(16), ver, got, want);
}
// 6) previews with the real W_OLD (Polaroid strip incl. the p105 date patch) and full logs
const mainBytes = fs.readFileSync(process.env.MAIN || ('/path/to/workspace/w/frame45/main_test.bin'));
res.logs = {};
for (const [tag, des, k, art, ver] of [['fe_st43', 3, 'st43', 0x78, 2], ['fe_st34', 3, 'st34', 0x6a, 2], ['po_st43', 0, 'st43', 0x78, 2], ['po_st32', 0, 'st32', 0x69, 3], ['po_st34', 0, 'st34', 0x64, 1]]) {
  if (des === 0) { for (let i = 0; i < 3; i++) H.wr8(B + 0x194c20 + i, mainBytes[0x194c20 + i]); delete at[B + 0x194c20]; }
  setEntry(SC[k], sizes[k].buf); log = []; setJob(des); setKey(SC[k]); prepare(des); setNameKey(art, ver);
  runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
  res.logs[tag] = { size: sizes[k], log };
  if (des === 0) { [0xdf, 0xf0, 136].forEach((b, i) => H.wr8(B + 0x194c20 + i, b)); at[B + 0x194c20] = 'W_OLD'; const D = decodes(log); console.log(tag, 'strip loads', D.length, 'ids', log.filter(e => e.f === 'F_LOAD').map(e => e.id).join(',')); }
}
fs.writeFileSync('/path/to/workspace/w/frame45/emu_name.json', JSON.stringify(res, null, 1));
for (const r of res.fe) console.log('FE', r.k, r.name.padEnd(18), 'x', r.x, 'y', r.y, 'w', r.w, 'PW', r.PW, 'centre', r.centred, 'settings end', (r.lastSetX ?? 0) + (r.lastSetW ?? 0));
for (const r of res.po) console.log('PO', r.k, r.name.padEnd(18), 'x', r.x, 'y', r.y, 'w', r.w, 'buf', r.buf.join('x'), 'pic', r.pic.join('x'));
console.log('none', JSON.stringify(res.none)); for (const r of res.lv) console.log('LV', r.k, r.des, r.name.padEnd(18), 'x', r.x, 'y', r.y, 'w', r.w, 'pc', r.pc, 'want', JSON.stringify(r.want)); console.log('redraw', JSON.stringify(res.redraw));
console.log('table entries', res.table.length, 'named', res.table.filter(t => t[2] !== 255).length, 'fails', fails);
checkCommon('names');
if (fails) process.exitCode = 1;
