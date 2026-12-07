// p76 frame code in the CPU emulator: W0 for Quartz (design 2), Film (design 3) and Polaroid (0) on photos, in live
// view (shared entry, repaint marker in entry byte 6, Polaroid restore) and movie; route patch, key compare, pre-build.
// Hardware-facing firmware calls are stubbed and logged; picture size (0x450688), buffer size (0x45059d), the frame
// pair lookup (0x4620f1) and the token writer T run for real.
import * as H from './harness.mjs';
import fs from 'fs';
const S = '/path/to/workspace/';
const B = H.BASE, R = H.R;
const syms = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/syms.json')).syms;
H.setup(process.env.MAIN || ('/path/to/workspace/w/frame45/main_test.bin'), [[0x20000000, 0x100000], [0x60480000, 0x10000], [0xa0ab0000, 0x10000], [0xa0ac0000, 0x10000], [0x47000000, 0x10000], [0x30000000, 0x2000000], [0x38000000, 0x1000000]]);
// The COMMON block (0x42900020 .. 0x441fffe0) is NOT in CPU memory on the camera: it is only read through the resource
// loader (sector reads, 0x26df4a).  p78 read its piece table there and everything broke.  Any CPU access is a test failure.
const COM_LO = 0x42900000, COM_HI = 0x44200000;
function checkCommon(tag) { const bad = H.lazyPages ? H.lazyPages().filter(a => a >= COM_LO && a < COM_HI) : [];
  if (bad.length) { console.log('FAIL: CPU access into the COMMON block', tag, bad.map(a => a.toString(16))); process.exitCode = 1; } }
const STUB = { F_FRAME: [0x4618ee, [0xdf, 0xf0, 28]], F_DATE: [0x14098d, [0xdf, 0x00, 4]],
  F_LOAD: [0x46237f, [0xdf, 0xf0, 28]], F_DEC: [0x46243a, [0xdf, 0xf0, 16]], F_FREE: [0x44b135, [0xdf, 0x20, 8]],
  F_FILL: [0x44beb3, [0xdf, 0xf0, 60]], W_OLD: [0x194c20, [0xdf, 0xf0, 136]], ROUTE: [0x45138f, [0xdf, 0xf0, 36]],
  F_SUBMIT: [0x44e1c3, [0xdf, 0xf0, 40]], GETS: [0x55bf8, [0xdf, 0xc0, 12]],
  ALLOC: [0x44b0fd, [0xdf, 0x20, 8]], F_REL: [0x461d82, [0xdf, 0x30, 12]], USEC: [0x1d56, [0xdf, 0x00, 4]], F_DLY: [0x1070b, [0xdf, 0xb0, 16]], MALLOC: [0x20e7, [0xdf, 0x00, 4]] };
// keep the real buffer-size code reachable: it is called through 0x45067f below, before the stubs matter
const at = {};
const JOB = 0x20000000, REC = 0x20000100, KEY = 0x20000200, ENT = 0x20001000, P = 0x20010000;
const CBUF = 0x30000000, MBUF = 0x38000000, WA = 0x20003000;
const CORE = S + 'ext/om-emu-main/om-emu-main/emu/src/core/';
const cpu = await import(CORE + 'cpu.mjs');
let log = [];
const u32 = (a) => H.rd32(a) >>> 0;
function runAt(site, after, regs, stack = {}, limit = 2e8) {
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
const FAIL = { load: [], dec: [] };
let entryLive = false, dateTick = 0, CLOCK = 0;
// camera settings seen through the getter 0x55bf8 (id:index -> value); art filter 0x9481 (6 -> 0x9d11), effect 0x44d1[index]
let SET = {}, getsCalls = 0;
const ARTIDX = { 0x64: 0, 0x65: 4, 0x66: 5, 0x67: 8, 0x68: 1, 0x69: 2, 0x6a: 9, 0x6b: 6, 0x6c: 7, 0x6d: 3, 0x77: 10, 0x78: 11, 0x79: 12, 0x7a: 13 };
function setArt(art, eff, viaPM = false) { SET = {}; if (viaPM) { SET['9481:0'] = 6; SET['9d11:0'] = art; } else SET['9481:0'] = art;
  if (art in ARTIDX) SET['44d1:' + ARTIDX[art]] = eff; }
const RECOL_A = syms.RECOL >>> 0;
function trace(pc) {
  if (pc === RECOL_A && globalThis.RECLOG) { const a1 = R[5] >>> 0, sp = R[H.SP] >>> 0; globalThis.RECLOG.push({ y: R[1], n: H.rd32(sp + 44), x0: a1 >>> 16, x1: a1 & 0xffff, d0: R[0] }); }
  const n = at[pc]; if (!n) return;
  const sp = R[H.SP] >>> 0, a0 = R[4] >>> 0, a1 = R[5] >>> 0, d0 = R[0] >>> 0, d1 = R[1] >>> 0;
  if (n === 'MEMSET') { for (let i = 0; i < (d1 >>> 0); i++) H.wr8(a0 + i, d0 & 0xff); return; }
  const frame = STUB[n][1][2], arg = (k) => u32(sp + frame + 4 * k);
  if (n === 'F_FRAME') { log.push({ f: n, job: a0, key: [...Array(6).keys()].map(i => H.rd8(a1 + i)) }); R[4] = entryLive ? ENT : 0; }
  else if (n === 'F_DATE') { dateTick++; H.wr16(a0, 2026); H.wr8(a0 + 2, 12); H.wr8(a0 + 3, 1); H.wr8(a0 + 4, 22); H.wr8(a0 + 5, 40 + (dateTick >> 6) % 20); H.wr8(a0 + 6, (dateTick * 7) % 60); }
  else if (n === 'F_LOAD') { const fail = FAIL.load.length ? FAIL.load.shift() : 0; log.push({ f: n, id: d0 & 0xffff, w: d1 & 0xffff, h: arg(1) & 0xffff, ctx: a0, dir: [u32(DIR + 960), u32(DIR + 964)], fail, z: H.rd32(a1) | H.rd32(a1 + 64) }); R[0] = fail ? 0x9e01 : 0; }
  else if (n === 'F_DEC') { const d = d1; const fail = FAIL.dec.length ? FAIL.dec.shift() : 0; log.push({ f: n, buf: u32(d), fmt: H.rd16(d + 8), L: H.rd16(d + 10), x: (H.rd16(d + 12) - H.rd16(d + 16)) / 2, y: (H.rd16(d + 14) - H.rd16(d + 18)) / 2, w: H.rd16(d + 16), h: H.rd16(d + 18), flags: d0, ctx: a0, fail }); R[0] = fail === 2 ? 0x9ec8 : fail === 3 ? 0x9e01 : fail ? 0x9ec3 : 0; }
  else if (n === 'F_DLY') { log.push({ f: n, t: d0 }); R[0] = 0; }
  else if (n === 'F_FREE') log.push({ f: n });
  else if (n === 'F_REL') log.push({ f: n, ctx: a0, ent: a1 });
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
// p130: realistic decoded content for timing: near-black JPEG noise in the colour buffer (column-major, rows y0..y1 of every column)
function noise(x1, ah, y0, y1) { let r = 12345; for (let x = 0; x < x1; x++) for (let y = y0 & ~1; y < y1; y += 2) { r = (r * 1103515245 + 12345) & 0x7fffffff;
  const a = 14 + (r & 7), b = 14 + ((r >> 3) & 7), cb = 0x7d + ((r >> 6) & 3), cr = 0x7e + ((r >> 8) & 3); H.wr32(CBUF + 2 * (x * ah + y), a | (cb << 8) | (b << 16) | (cr << 24)); } }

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
const FLAG = { 0: 0x8000, 2: 0x100, 3: 0x200, 5: 0x2000, 6: 0x1000, 10: 0 };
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
// photos: fresh entry per shot
for (const [name, des] of [['quartz', 2], ['film', 3]]) for (const k of ['st43', 'st32', 'st169', 'st11', 'st34']) {
  setEntry(SC[k], sizes[k].buf); out.scenes[name + '_' + k] = { ...hook(des, SC[k]), size: sizes[k], des };
}
setEntry(SC.st43, sizes.st43.buf); out.scenes.polaroid_st43 = { ...hook(0, SC.st43), size: sizes.st43, des: 0 };
// live view: one entry kept across frames and design changes
builder = 'lv';
H.wr32(DIR + 988, P);
for (const k of ['lv43', 'lv32', 'lv169', 'lv11', 'lv34', 'lvbig']) {
  const key0 = SC[k].slice(); key0[5] = 0; setEntry(key0, sizes[k].buf);
  const seq = [];
  for (const des of [2, 2, 3, 3, 0, 0, 3]) seq.push({ des, ...hook(des, SC[k]) });
  out.scenes[k] = { size: sizes[k], seq };
}
builder = 'photo';
// live-view Polaroid text: first frame draws, same settings -> nothing, new shutter speed -> wipe + redraw,
// Quartz -> Polaroid -> restore + text, no picture info noted -> date and model only
{ builder = 'lv'; const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf); const seq = [];
  const step = (des, tag) => { const r = hook(des, SC.lv43); seq.push({ tag, des, mark: r.mark, b7: H.rd8(ENT + 7), calls: r.log.map(e => e.f), log: r.log }); };
  step(0, 'first'); step(0, 'same');
  setJob(0); H.wr32(P + 0x938, 60); const keepP = []; // shutter 1/60 (setJob rewrites P each time, so patch after)
  { log = []; setKey(SC.lv43); prepare(0); H.wr32(P + 0x938, 60); const r = runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY }); seq.push({ tag: 'new shutter', des: 0, mark: H.rd8(ENT + 6), b7: H.rd8(ENT + 7), calls: log.map(e => e.f), log }); }
  step(2, 'quartz'); step(0, 'back to polaroid');
  H.wr32(DIR + 988, 0); step(0, 'no picture info (same date)');
  H.wr8(ENT + 6, 0); step(0, 'no picture info, fresh entry');
  H.wr32(DIR + 988, P);
  out.lvpol = { size: sizes.lv43, seq }; builder = 'photo'; }
for (const k of ['lv32', 'lv34', 'lv169', 'lv11']) { builder = 'lv'; const key0 = SC[k].slice(); key0[5] = 0; setEntry(key0, sizes[k].buf);
  const r = hook(0, SC[k]); out['lvpol_' + k] = { size: sizes[k], log: r.log, mark: r.mark }; builder = 'photo'; }
// light leak: photos (a new variant per shot), live view (shows the next one; redraws only when it changes)
out.leak = [];
H.wr8(DIR + 985, 0);
for (const [k, n] of [['st43', 6], ['st32', 2], ['st34', 2], ['st169', 1], ['st11', 1]]) for (let i = 0; i < n; i++) {
  builder = 'photo'; setEntry(SC[k], sizes[k].buf); const before = H.rd8(DIR + 985); const r = hook(5, SC[k]);
  out.leak.push({ k, size: sizes[k], v: H.rd8(ENT + 7), next: H.rd8(DIR + 985) & 15, key5: r.key5, log: r.log }); }
{ builder = 'lv'; const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf); const seq = [];
  for (const tag of ['first', 'same']) { const r = hook(5, SC.lv43); seq.push({ tag, mark: r.mark, b7: H.rd8(ENT + 7), next: H.rd8(DIR + 985) & 15, log: r.log }); }
  H.wr8(DIR + 985, 0x80 | ((H.rd8(DIR + 985) + 3) & 15));    // as if a photo had been taken
  { const r = hook(5, SC.lv43); seq.push({ tag: 'after photo', mark: r.mark, b7: H.rd8(ENT + 7), next: H.rd8(DIR + 985) & 15, log: r.log }); }
  { const r = hook(0, SC.lv43); seq.push({ tag: 'polaroid', mark: r.mark, b7: H.rd8(ENT + 7), next: H.rd8(DIR + 985) & 15, log: r.log }); }
  out.lvleak = { size: sizes.lv43, seq }; builder = 'photo'; }
for (const k of ['lv32', 'lv34', 'lv169', 'lv11']) { builder = 'lv'; const key0 = SC[k].slice(); key0[5] = 0; setEntry(key0, sizes[k].buf);
  H.wr8(DIR + 985, 0x80 | (['lv32', 'lv34', 'lv169', 'lv11'].indexOf(k) * 2 + 1)); const r = hook(5, SC[k]); out['lvleak_' + k] = { size: sizes[k], log: r.log, v: H.rd8(ENT + 7) }; builder = 'photo'; }
// p85: every look once, on a photo and in live view (fresh entry each time)
out.leakall = [];
for (let v = 0; v < 16; v++) { builder = 'photo'; setEntry(SC.st43, sizes.st43.buf); H.wr8(DIR + 985, 0x80 | v); const r = hook(5, SC.st43);
  out.leakall.push({ want: v, size: sizes.st43, v: H.rd8(ENT + 7), next: H.rd8(DIR + 985), log: r.log }); }
out.lvall = [];
for (let v = 0; v < 16; v++) { builder = 'lv'; const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf); H.wr8(DIR + 985, 0x80 | v);
  const r = hook(5, SC.lv43); out.lvall.push({ want: v, size: sizes.lv43, v: H.rd8(ENT + 7), next: H.rd8(DIR + 985), log: r.log }); builder = 'photo'; }
// p86 Expired Film: LK with the art effect 9 -> family 2 (looks 16..18), own state byte dir+986
out.expired = []; setArt(0x64, 9); H.wr8(DIR + 986, 0);
for (let i = 0; i < 7; i++) { builder = 'photo'; setEntry(SC.st43, sizes.st43.buf); const r = hook(6, SC.st43);
  out.expired.push({ k: 'st43', size: sizes.st43, v: H.rd8(ENT + 7), state: H.rd8(DIR + 986), leak: H.rd8(DIR + 985), log: r.log }); }
for (const k of ['st32', 'st169', 'st34']) { builder = 'photo'; setEntry(SC[k], sizes[k].buf); const r = hook(6, SC[k]);
  out.expired.push({ k, size: sizes[k], v: H.rd8(ENT + 7), state: H.rd8(DIR + 986), leak: H.rd8(DIR + 985), log: r.log }); }
out.exlv = [];
for (const k of ['lv43', 'lv32', 'lv169']) { builder = 'lv'; const key0 = SC[k].slice(); key0[5] = 0; setEntry(key0, sizes[k].buf);
  for (const tag of ['first', 'same']) { const r = hook(6, SC[k]); out.exlv.push({ k, tag, size: sizes[k], v: H.rd8(ENT + 7), state: H.rd8(DIR + 986), log: r.log }); } builder = 'photo'; }
out.exall = [];
for (let v = 0; v < 3; v++) for (const [k, b] of [['st43', 'photo'], ['lv43', 'lv']]) { builder = b; const key = SC[k].slice(); if (b === 'lv') key[5] = 0;
  setEntry(key, sizes[k].buf); H.wr8(DIR + 986, 0x80 | v); const r = hook(6, SC[k]);
  out.exall.push({ want: 16 + v, k, size: sizes[k], v: H.rd8(ENT + 7), next: H.rd8(DIR + 986), log: r.log }); builder = 'photo'; }
SET = {};
// photo Polaroid: no live-view text
setEntry(SC.st43, sizes.st43.buf); out.polaroid_photo_text = hook(0, SC.st43).log.map(e => e.f);
// NOTE at the live-view builder's submit call: a2 (its picture info) noted, then the real submit with a0 / d0 intact
{ log = []; H.wr32(DIR + 988, 0); runAt(B + 0x49e91a, B + 0x49e921, { a0: 0x20008000, d0: 0, a2: 0x20009000, d2: 7, d3: 8, a3: 9 });
  out.note = { log, dir988: u32(DIR + 988).toString(16), d2: R[2], d3: R[3], a2: (R[6] >>> 0).toString(16), a3: R[7], sp: (R[H.SP] >>> 0).toString(16) }; H.wr32(DIR + 988, P); }
// records: no record -> photo builder falls back to P, live-view builder -> Polaroid (and must not touch +4)
out.rec = {};
setEntry(SC.st43, sizes.st43.buf); out.rec.photo_norec = { ...hook(3, SC.st43, { rt: false }) };
builder = 'lv'; { const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf); out.rec.lv_norec = { ...hook(2, SC.lv43, { rt: false }) }; } builder = 'photo';
// stale record: RT notes Film for the job, the job is prepared again as Polaroid -> the record is dropped
setEntry(SC.st43, sizes.st43.buf); prepare(3); setJob(0); prepare(0); log = []; setKey(SC.st43);
{ const r = runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY }); out.rec.stale = { log: log.map(e => e.f), key5: H.rd8(KEY + 5) }; }
// interleaved jobs: A (Quartz) and B (Film) prepared, then A and B executed; C prepared as a movie job (type 2): no record
{ const JA = 0x20030000, JB = 0x20031000; prepare(2, 0, JA); prepare(3, 0, JB); prepare(2, 2, 0x20032000);
  const dirw = [976, 980].map(o => u32(DIR + o).toString(16));
  const res = [];
  for (const [J, nm] of [[JA, 'A'], [JB, 'B'], [0x20032000, 'C'], [JA, 'A again']]) {
    for (let a = 0; a < 0x40; a += 4) H.wr32(J + 4 + a, 0); H.wr32(J + 4, PHOTO_CB); H.wr32(J + 8, REC); for (let a = 0x49c0; a < 0x49d0; a++) H.wr8(P + a, 0);
    setEntry(SC.st43, sizes.st43.buf); setKey(SC.st43); log = [];
    runAt(B + 0x452363, B + 0x45236a, { a0: J + 4, a1: KEY }); res.push({ job: nm, key5: H.rd8(KEY + 5), calls: log.map(e => e.f).join(' ').slice(0, 40) });
  }
  out.rec.interleave = { slots_after_prepare: dirw, res };
}
{ const key0 = SC.mov.slice(); key0[5] = 0; setEntry(key0, sizes.mov.buf); out.scenes.movie = { size: sizes.mov, seq: [{ des: 3, ...hook(3, SC.mov) }] }; }
// no entry (builder failed): must return 0 without touching anything
entryLive = false; out.scenes.noentry = hook(3, SC.st43); entryLive = true;
// route patch
const CTX = 0x20005000; out.route = [];
for (const [type, flags] of [[0, 0x100], [0, 0x200], [0, 0x8000], [2, 0x100], [1, 0x200], [0, 0x40], [0, 0x340], [0, 0x2000], [2, 0x2000], [0, 0xa000], [0, 0x8100], [0, 0x8200], [0, 0x2040], [0, 0x400], [0, 0x440], [2, 0x400], [1, 0x400], [0, 0x8400], [0, 0x2400]]) {
  log = []; H.wr8(CTX + 25, type); H.wr32(CTX + 16, flags); H.wr32(DIR + 976, 0); H.wr32(DIR + 980, 0);
  runAt(B + 0x44edf2, B + 0x44edf7, { a0: CTX });
  const rec = [976, 980].map(o => u32(DIR + o)).filter(w => (w & ~3) === CTX).map(w => w & 3);
  out.route.push({ type, flags: flags.toString(16), seen: log[0].flags.toString(16), after: u32(CTX + 16).toString(16), rec: rec.length ? rec[0] : 0 });
}
// p86 route: the design comes from the effect picked in the art menu (getter), never from CLASSIC CHROME's own Diorama bits;
// CLASSIC CHROME (0x6a) keeps 0x300 when one of ours is chosen
out.route2 = []; { const J = 0x20007000;
  const cases = [  // kind, flags, art, effect, viaPictureMode, want record, keep300
    ['photo', 0x100, 0x6a, 0, 0, 0], ['photo', 0x200, 0x6a, 0, 0, 0], ['lv', 0x100, 0x6a, 0, 0, 0], ['lv', 0x200, 0x6a, 0, 0, 0],
    ['lv', 0x100, 0x6a, 3, 0, 0], ['lv', 0x8100, 0x6a, 3, 0, 0],
    ['photo', 0x100, 0x6a, 6, 0, 1], ['lv', 0x300, 0x6a, 6, 0, 1], ['photo', 0x300, 0x6a, 7, 0, 2], ['lv', 0x200, 0x6a, 7, 0, 2],
    ['lv', 0x2100, 0x6a, 4, 0, 3], ['photo', 0x1100, 0x6a, 9, 0, 3], ['lv', 0x900, 0x6a, 8, 0, 0], ['lv', 0x100, 0x6a, 6, 1, 1],
    ['photo', 0x100, 0x64, 6, 0, 1], ['lv', 0x200, 0x64, 7, 0, 2], ['lv', 0x100, 0x64, 0, 0, 0], ['photo', 0x2000, 0x64, 6, 0, 0],
    ['lv', 0x1000, 0x64, 9, 0, 3], ['photo', 0x2000, 0x79, 4, 0, 3], ['lv', 0x200, 0x79, 7, 1, 2], ['lv', 0x800, 0x78, 8, 0, 0],
    ['lv', 0x100, 2, 0, 0, 1], ['photo', 0x2000, 0, 0, 0, 3], ['lv', 0x1000, 0, 0, 0, 0], ['movie', 0x100, 0x64, 6, 0, 0],
    // p91 Halation (effect 8 = Shade Top & Bottom): 0x800 -> 0x40 (Star Light passes), no record; CLASSIC CHROME keeps 0x300
    ['photo', 0x800, 0x64, 8, 0, 0], ['photo', 0x40800, 0x69, 8, 0, 0], ['photo', 0x900, 0x6a, 8, 0, 0], ['lv', 0x800, 0x6d, 8, 1, 0],
    ['movie', 0x800, 0x64, 8, 0, 0], ['photo', 0x8800, 0x64, 8, 0, 0], ['photo', 0x40, 0x64, 5, 0, 0], ['photo', 0x800, 0, 0, 0, 0],
    ['photo', 0x1000, 0x64, 8, 0, 0], ['lv', 0x800, 0x64, 8, 0, 0], ['lv', 0x900, 0x6a, 8, 0, 0], ['lv', 0x40800, 0x69, 8, 0, 0],
    // p118: 10 / 11 Polaroid cream / black (no stock bit): Frame bit, no record; 12 Film Edge olive: Film record (2) + Frame bit
    ['photo', 0, 0x64, 10, 0, 0], ['lv', 0, 0x64, 11, 0, 0], ['photo', 0x40000, 0x78, 10, 0, 0], ['lv', 0, 0x6a, 10, 0, 0], ['lv', 0x100, 0x6a, 11, 0, 0],
    ['photo', 0, 0x64, 12, 0, 2], ['lv', 0, 0x77, 12, 0, 2], ['lv', 0x300, 0x6a, 12, 0, 2], ['photo', 0, 0x6d, 12, 1, 2], ['movie', 0, 0x64, 10, 0, 0],
    ['photo', 0x8000, 0x64, 10, 0, 0], ['photo', 0, 0x64, 13, 0, 0],
    // p122: picture-info signatures cream = Frame + Shade L&R, black = Frame + White Edge, olive = Blur L&R + White Edge
    ['photo', 0x9000, 0x64, 10, 0, 0], ['lv', 0x9000, 0x64, 10, 0, 0], ['lv', 0xa000, 0x64, 11, 0, 0], ['photo', 0xa000, 0x78, 11, 0, 0], ['lv', 0xa300, 0x6a, 11, 0, 0],
    ['photo', 0x2200, 0x64, 12, 0, 2], ['lv', 0x2200, 0x64, 12, 0, 2], ['lv', 0x2200, 0x6a, 12, 0, 2], ['movie', 0x9000, 0x64, 10, 0, 0], ['lv', 0x8000, 0x64, 3, 0, 0],
    // p123: cream = Frame + Soft (0x8080), black = Frame + Pin (0x8400), olive = Blur L&R + Pin (0x600); stock Soft / Pin alone untouched
    ['lv', 0x8080, 0x64, 10, 0, 0], ['photo', 0x8080, 0x6b, 10, 0, 0], ['lv', 0x8400, 0x64, 11, 0, 0], ['lv', 0x8780, 0x6a, 11, 0, 0], ['photo', 0x600, 0x64, 12, 0, 2],
    ['lv', 0x600, 0x64, 12, 0, 2], ['lv', 0x600, 0x6a, 12, 0, 2], ['lv', 0x80, 0x64, 1, 0, 0], ['photo', 0x400, 0x64, 2, 0, 0], ['lv', 0x400, 0x69, 2, 0, 0], ['photo', 0, 0x64, 0, 0, 0], ['lv', 0, 0, 0, 0, 0]];

  for (const [kind, flags, art, eff, pm, wrec] of cases) {
    for (let a = 0; a < 0x40; a += 4) H.wr32(J + a, 0);
    setArt(art, eff, !!pm);
    H.wr8(J + 25, kind === 'movie' ? 2 : 0); H.wr32(J + 16, flags); H.wr32(DIR + 976, 0); H.wr32(DIR + 980, 0);
    H.wr32(J + 4, kind === 'photo' ? PHOTO_CB : LV_CB); H.wr32(J + 8, 0xdead0000); H.wr32(DIR + 988, 0);   // no picture info needed
    log = []; runAt(B + 0x44edf2, B + 0x44edf7, { a0: J });
    const rec = [976, 980].map(o => u32(DIR + o)).filter(w => (w & ~3) === J).map(w => w & 3);
    const after = u32(J + 16), cc = art === 0x6a;
    let want = flags;   // p89: the Pin Hole vignette 0x400 is kept (stock Pin Hole effect)
    if (wrec || ((eff === 10 || eff === 11) && kind !== 'movie' && !(flags & 0x8000) && (art in ARTIDX))) want = ((want & ~(cc ? 0x3c80 : 0x3f80)) | 0x8000) >>> 0;
    if (eff === 8 && (flags & 0x800) && kind !== 'movie' && !(flags & 0x8000) && (art in ARTIDX)) want = ((want & ~0x800) | (kind === 'photo' ? 0x40 : 0)) >>> 0;   // p92: live view only loses the shade
    if (flags & 0x8000) want = (want & ~0x3c80) >>> 0;   // p122 / p123: Frame jobs keep only the Frame bit
    const ok = after === want >>> 0 && (rec.length ? rec[0] : 0) === wrec && log[0].flags === want >>> 0;
    out.route2.push({ kind, flags: flags.toString(16), art: art.toString(16), eff, pm, after: after.toString(16), rec: rec.length ? rec[0] : 0, ok });
    if (!ok) { console.log('FAIL route2', out.route2[out.route2.length - 1], 'want', want.toString(16), wrec); process.exitCode = 1; }
  }
  SET = {};
}
console.log('route2', JSON.stringify(out.route2));
// key compare 0x46203c(a0 = key, a1 = entry key) through its call in the builder
const K1 = 0x20006000, K2 = 0x20006010; out.cmp = [];
for (const [b5a, b5b, want] of [[0, 0, 1], [0xa2, 0, 0], [0xa2, 0xa2, 1], [0xa3, 0xa2, 0], [0x11, 0x55, 1], [0xa2, 0x33, 0], [0, 0xa3, 0], [0xa4, 0xa1, 0], [0xa5, 0xa5, 1], [0xa6, 0xa1, 0], [0xa6, 0xa6, 1], [0xa8, 0xa3, 0], [0xa9, 0, 1], [0xff, 0, 1]]) {
  for (const k of [K1, K2]) { H.wr16(k, 0x10); H.wr8(k + 2, 0); H.wr8(k + 3, 0); H.wr8(k + 4, 1); }
  H.wr8(K1 + 5, b5a); H.wr8(K2 + 5, b5b);
  const r = runAt(B + 0x461911, B + 0x461916, { a0: K1, a1: K2 });
  out.cmp.push({ b5a, b5b, match: r.d0 & 0xff, want });
}
for (const [b4a, b4b] of [[1, 2]]) { H.wr8(K1 + 4, b4a); H.wr8(K2 + 4, b4b); H.wr8(K1 + 5, 0); H.wr8(K2 + 5, 0); out.cmp.push({ b4a, b4b, match: runAt(B + 0x461911, B + 0x461916, { a0: K1, a1: K2 }).d0 & 0xff, want: 0 }); }
// live-view pre-build site: byte 5 of the key is cleared, then the builder runs with the same frame
{ log = []; const SK = 0x20007000; for (let i = 0; i < 6; i++) H.wr8(SK + i, [0x10, 0, 0, 0, 1, 0x9c][i]);
  const r = runAt(B + 0x44ec57, B + 0x44ec5e, { a0: 0x20007100, a1: SK, d2: 0x1234, d3: 0x5678, a2: 0x20007200, a3: 0x20007300 });
  out.pb = { key: log[0].key, d2: (R[2] >>> 0).toString(16), d3: (R[3] >>> 0).toString(16), a2: (R[6] >>> 0).toString(16), a3: (R[7] >>> 0).toString(16), sp: (R[H.SP] >>> 0).toString(16) }; }
// the stock creator 0x462f5b on the same live-view keys (through its call in the builder): RESTORE must match it
out.creator = {};
for (const k of ['lv43', 'lv32', 'lv169', 'lv11', 'lv34', 'lvbig', 'st32']) {
  const key0 = SC[k].slice(); key0[5] = 0; setEntry(key0, sizes[k].buf);
  for (const o of [8, 92]) { H.wr32(ENT + o, 0); for (let i = 8; i < 84; i += 2) H.wr16(ENT + o + i, 0); }
  log = []; const r = runAt(B + 0x4619ba, B + 0x4619bf, { a0: ENT, a1: JOB });
  out.creator[k] = { ret: r.d0 & 0xffff, log: log.filter(e => e.f !== 'F_FREE') };
}

// ======================= p118 / p119: paper colours and olive film base =======================
const WH = 0x80ff80ff, BK = 0x81107f10, INK = 0x802b802b, MID = 0x80968096, AMB = 0xa0885c88, OL = 0x852d762d, HOLE = 0x84ed79ed;
const yuv = (w) => [w & 255, (w >>> 8) & 255, (w >>> 16) & 255, w >>> 24];
out.p118 = []; let p118fail = 0;
const chk = (tag, cond, info) => { out.p118.push({ tag, ok: !!cond, info }); if (!cond) { p118fail++; console.log('FAIL p118', tag, JSON.stringify(info)); } };
const AH = () => H.rd16(ENT + 18), BW = () => H.rd16(ENT + 20);
const wa = (x, y) => CBUF + 2 * (x * AH() + y);          // word address of pixel pair (x, y), y even
function stillGeo(k) { const [pw, ph] = sizes[k].pic, [bw, bh] = sizes[k].buf; return { pw, ph, bw, bh, oy: ((bh - ph) >> 1), ox: ((bw - pw) >> 1) }; }
// photo paper: own key, DMA fill with the paper word, then only the 160 text rows of every column are recoloured
for (const k of ['st43', 'st32', 'st34']) for (const [eff, des, paper] of [[10, 6, 0x84ed79ed], [11, 7, 0x80168016]]) {
  builder = 'photo'; setArt(0x64, eff); setEntry(SC[k], sizes[k].buf);
  const g = stillGeo(k); const top = (g.ph - ((g.ph >> 3) + (g.ph >> 5))) & ~15, strip = g.ph - top;
  const r0 = ((g.oy + top + (((strip - 128) >> 1) & ~15) - 16) & ~1);
  for (const x of [0, 1000, g.bw - 1]) { H.wr32(wa(x, r0 - 2), WH); H.wr32(wa(x, r0), WH); H.wr32(wa(x, r0 + 20), INK); H.wr32(wa(x, r0 + 40), paper); H.wr32(wa(x, r0 + 158), MID); H.wr32(wa(x, r0 + 160), WH); }
  const r = hook(10, SC[k]);
  const calls = r.log.map(e => e.f).join(' ');
  chk(k + ' paper ' + des + ' calls', calls === 'RT F_FRAME F_FILL W_OLD F_REL' && r.log[4].ent === ENT && r.log[4].ctx === JOB, calls);
  const fill = r.log.find(e => e.f === 'F_FILL');
  chk(k + ' paper ' + des + ' fill', fill && (fill.v >>> 0) === paper && fill.buf === CBUF && fill.n === u32(ENT + 80), fill);
  chk(k + ' paper ' + des + ' key5', r.log[1].key[5] === (0xa0 | des) && r.log[3].key5 === (0xa0 | des), [r.log[1].key, r.log[3].key5]);
  for (const x of [0, 1000, g.bw - 1]) {
    const w = [u32(wa(x, r0 - 2)), u32(wa(x, r0)), u32(wa(x, r0 + 20)), u32(wa(x, r0 + 40)), u32(wa(x, r0 + 158)), u32(wa(x, r0 + 160))];
    chk(k + ' paper ' + des + ' band x' + x, w[0] === WH && w[1] === paper && w[2] !== INK && w[3] === paper && w[4] !== MID && w[5] === WH, w.map(v => v.toString(16)));
    if (x === 0) out.p118.push({ tag: 'band words ' + k + ' ' + des, r0, ink: yuv(w[2]), mid: yuv(w[4]), steps: r.steps });
  }
  const r2 = hook(10, SC[k]); chk(k + ' paper ' + des + ' again: no restore', r2.log.map(e => e.f).join(' ') === 'RT F_FRAME F_FILL W_OLD F_REL', r2.log.map(e => e.f).join(' '));
}
// live-view paper: PLV draws (wipe only on a change), then the whole (small) buffer is recoloured; no change -> nothing
{ builder = 'lv'; H.wr32(DIR + 988, P); const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf); const nw = u32(ENT + 80) >>> 2;
  const step = (eff, tag) => { setArt(0x64, eff); for (let i = 0; i < nw; i++) H.wr32(CBUF + 4 * i, WH); H.wr32(CBUF + 4 * (nw - 1), INK); const r = hook(eff === 0 ? 0 : 10, SC.lv43);
    out.p118.push({ tag, mark: H.rd8(ENT + 6), b7: H.rd8(ENT + 7), w0: u32(CBUF).toString(16), wl: u32(CBUF + 4 * (nw - 1)).toString(16), after: u32(CBUF + 4 * nw).toString(16), steps: r.steps }); return r; };
  let r = step(10, 'lv cream first'); chk('lv cream first', u32(CBUF) === 0x84ed79ed && u32(CBUF + 4 * (nw - 1)) === 0x842f7c2f && H.rd8(ENT + 6) === 4, out.p118.at(-1));
  r = step(10, 'lv cream same'); chk('lv cream same: no redraw', u32(CBUF) === WH && !r.log.some(e => e.f === 'F_DEC'), out.p118.at(-1));
  r = step(11, 'lv black'); chk('lv black: redraw', u32(CBUF) === 0x80168016 && r.log.some(e => e.f === 'F_FILL'), out.p118.at(-1));
  r = step(0, 'lv plain'); chk('lv plain: redraw white', u32(CBUF) === WH && r.log.some(e => e.f === 'F_FILL'), out.p118.at(-1));
  builder = 'photo'; }
// Film Edge olive photo: olive rebate fill, then the hole / text rows of every column
for (const k of ['st43', 'st169']) { builder = 'photo'; setArt(0x64, 12); setEntry(SC[k], sizes[k].buf); const g = stillGeo(k);
  log = []; setJob(10); setKey(SC[k]); const rr = prepare(10);
  const pts = { above: [5, g.oy + 46], hole: [700, g.oy + 100], holebg: [701, g.oy + 64], text: [300, g.oy + 220], amber: [301, g.oy + 220], side: [g.ox + 40, g.oy + 1000],
    btext: [300, g.oy + g.ph - 200], bhole: [702, g.oy + g.ph - 110], below: [5, g.oy + g.ph - 46] };
  const val = { above: BK, hole: 0x80f080f0, holebg: 0x81147f14, text: 0x80208020, amber: AMB, side: BK, btext: 0x81187f18, bhole: 0x80ec80ec, below: BK };
  for (const [n, [x, y]] of Object.entries(pts)) H.wr32(wa(x, y & ~1), val[n]);
  globalThis.RECLOG = [];
  if (process.env.NOISE) { noise(4608, H.rd16(ENT + 18), 0, 600); noise(4608, H.rd16(ENT + 18), g.oy + g.ph - 600, g.oy + g.ph); for (const [n, [x, y]] of Object.entries(pts)) H.wr32(wa(x, y & ~1), val[n]); }
  const r = runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
  { const fills = log.filter(e => e.f === 'F_DEC').map(e => [e.x, e.y, e.w, e.h]);
    const holes = fills.filter(f => f[2] === 96 && f[3] === 96);
    const bad = RECLOG.filter(rc => holes.some(h => rc.x0 < h[0] + 96 && rc.x1 > h[0] && rc.y < h[1] + 96 && rc.y + rc.n > h[1]));
    out.p118.push({ tag: 'olive recol ' + k, recs: RECLOG.length, overlapHoles: bad.slice(0, 5), sample: RECLOG.slice(0, 6), all: RECLOG }); 
    chk(k + ' olive recolour never touches a hole', bad.length === 0, bad.slice(0, 5)); }
  const got = Object.fromEntries(Object.entries(pts).map(([n, [x, y]]) => [n, u32(wa(x, y & ~1))]));
  const fills = log.filter(e => e.f === 'F_FILL').map(e => (e.v >>> 0).toString(16));
  chk(k + ' olive route', rr[0].flags === 0x48000, rr[0].flags.toString(16));
  chk(k + ' olive key5 (p128: shares Film Edge 0xA3)', H.rd8(KEY + 5) === 0xa3, H.rd8(KEY + 5));
  chk(k + ' olive rebate fill', fills[0] === 'ffffffff' || fills.includes((OL >>> 0).toString(16)), fills);
  const Y = (w) => w & 255;
  chk(k + ' olive outside bands untouched', got.above === BK && got.side === BK && got.below === BK, Object.fromEntries(Object.entries(got).map(([a, b]) => [a, b.toString(16)])));
  // p125b: holes = decodes of the olive / black hole piece (2 per hole position), not recoloured; no DMA hole fills
  const nh = Math.floor((g.pw - 160) / 208) + 1;
  const hd = log.filter(e => e.f === 'F_DEC' && e.w === 96 && e.h === 96);
  chk(k + ' olive hole decodes', hd.length === 2 * nh && !log.some(e => e.f === 'F_FILL' && (e.v >>> 0) === 0x81107f10) && got.hole === 0x80f080f0 && got.bhole === 0x80ec80ec,
    { decodes: hd.length, want: 2 * nh, hole: got.hole.toString(16) });
  chk(k + ' olive base', Math.abs(Y(got.text) - 44) < 6 && Math.abs(Y(got.btext) - 44) < 6 && got.holebg === 0x81147f14, [got.holebg.toString(16), got.text.toString(16), got.btext.toString(16)]);
  chk(k + ' olive amber kept', Y(got.amber) === 136 && ((got.amber >>> 8) & 255) === 0x5c, got.amber.toString(16));
  out.p118.push({ tag: 'olive ' + k, fills, got: Object.fromEntries(Object.entries(got).map(([a, b]) => [a, yuv(b)])), steps: r.n }); }
{ builder = 'lv'; const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf);
  const st = (eff, flags, tag) => { setArt(0x64, eff); log = []; setJob(3); setKey(SC.lv43); H.wr32(JOB - 4 + 16, flags | 0x40000); H.wr8(JOB - 4 + 25, 0);
    runAt(B + 0x44edf2, B + 0x44edf7, { a0: JOB - 4 }); if (process.env.NOISE) noise(640, 480, 0, 480); H.wr32(CBUF, BK); H.wr32(CBUF + 4, 0x80ee80ee); const r = runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY });
    out.p118.push({ tag, mark: H.rd8(ENT + 6), w0: u32(CBUF).toString(16), w1: u32(CBUF + 4).toString(16), calls: log.map(e => e.f).join(' ').slice(0, 60), steps: r.n, dec: log.filter(e => e.f === 'F_DEC').length }); return log; };
  let L = st(12, 0, 'lv olive'); chk('lv olive mark + whole buffer', H.rd8(ENT + 6) === 8 && u32(CBUF) === OL && (u32(CBUF + 4) & 255) < 24, out.p118.at(-1));
  { const ah = 480; const w = (x, y) => u32(CBUF + 2 * (x * ah + y));
    H.wr32(CBUF + 2 * (320 * ah + 240), BK); H.wr32(CBUF + 2 * (5 * ah + 240), BK); H.wr32(CBUF + 2 * (634 * ah + 240), BK); H.wr32(CBUF + 2 * (320 * ah + 476), BK);
    const key0 = SC.lv43.slice(); key0[5] = 0; setEntry(key0, sizes.lv43.buf); L = st(12, 0, 'lv olive regions');
    chk('p130 lv olive: rebate olive, window untouched', w(320, 240) === BK && w(5, 240) === OL && w(634, 240) === OL && w(320, 476) === OL, [w(320, 240), w(5, 240), w(634, 240), w(320, 476)].map(v => v.toString(16))); }
  L = st(12, 0, 'lv olive same'); chk('lv olive same: nothing', !L.some(e => e.f === 'F_DEC') && u32(CBUF) === BK, out.p118.at(-1));
  L = st(7, 0x200, 'lv black film'); chk('lv black film redraw', H.rd8(ENT + 6) === 3 && L.some(e => e.f === 'F_DEC') && u32(CBUF) === BK, out.p118.at(-1));
  L = st(10, 0, 'lv cream after film'); chk('lv cream after film: restore', H.rd8(ENT + 6) === 4 && L.filter(e => e.f === 'F_FILL').length >= 2, out.p118.at(-1));
  builder = 'photo'; SET = {}; }
for (const k of ['st43', 'st32', 'st34', 'st169', 'st11']) { const s = out.scenes['film_' + k]; const g = stillGeo(k);
  const fills = s.log.filter(e => e.f === 'F_FILL'); const sideDec = s.log.filter(e => e.f === 'F_DEC' && e.fmt === 932 && e.w === 96);
  const Lm = (g.bh + 63) & ~63;
  chk('film ' + k + ' side fills', fills.length === 4 && sideDec.length === 0 && fills[2].buf === MBUF + g.ox * Lm && fills[2].n === 96 * Lm && fills[2].v === 0 &&
    fills[3].buf === MBUF + (g.ox + g.pw - 96) * Lm && fills[3].n === 96 * Lm, fills.map(f => [f.buf.toString(16), f.n, f.v])); }

// ======================= p128: decode retries (F_LOAD / F_DEC fail while the save holds the work pool) =======================
{ builder = 'photo'; const k = 'st43'; setArt(0x64, 12); setEntry(SC[k], sizes[k].buf);
  const run = (load, dec) => { FAIL.load = load.slice(); FAIL.dec = dec.slice(); log = []; setJob(10); setKey(SC[k]); prepare(10);
    runAt(B + 0x452363, B + 0x45236a, { a0: JOB, a1: KEY }); const L = log; FAIL.load = []; FAIL.dec = []; return L; };
  const ok = (L) => L.filter(e => e.f === 'F_DEC' && !e.fail).map(e => [e.x, e.y, e.w, e.h].join(',')).join(' ');
  const base = run([], []);
  chk('p128 no failure: no waits', !base.some(e => e.f === 'F_DLY'), null);
  // p131: GLC must ask for the right pieces (p130 cleared d0 before saving the picture id: every load was piece 0)
  { const ids = base.filter(e => e.f === 'F_LOAD').map(e => e.id); if (process.env.WRITEIDS) fs.writeFileSync('/path/to/workspace/w/emu/olive_ids_p129.json', JSON.stringify(ids)); const ref = JSON.parse(fs.readFileSync('/path/to/workspace/w/emu/olive_ids_p129.json', 'utf8'));
    chk('p131 load ids = p129', JSON.stringify(ids) === JSON.stringify(ref) && ids.every(i => i === 60), { n: ids.length, uniq: new Set(ids).size, first: ids.slice(0, 8) }); }
  // first 6 loads fail once each on every other call, a decode fails 3 times, another 2 times
  const L1 = run([0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 0], [0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 0]);
  const waits = L1.filter(e => e.f === 'F_DLY'), lf = L1.filter(e => e.f === 'F_LOAD' && e.fail).length, df = L1.filter(e => e.f === 'F_DEC' && e.fail).length;
  chk('p128 retried: same decodes land', ok(L1) === ok(base) && waits.length === lf + df && waits.every(w => w.t === 5), { waits: waits.length, lf, df });
  chk('p128 load retry starts from a zeroed descriptor', L1.filter(e => e.f === 'F_LOAD').every(e => e.z === 0), null);
  chk('p128 frees balanced', L1.filter(e => e.f === 'F_FREE').length === base.filter(e => e.f === 'F_FREE').length, [L1.filter(e => e.f === 'F_FREE').length, base.filter(e => e.f === 'F_FREE').length]);
  // p129: 0x9e01 also retried; a status after the job was queued (0x9ec8, wait) is NOT retried: the piece is given up
  const L3 = run([], [0, 0, 3, 0, 0, 2, 0]);
  const d3 = L3.filter(e => e.f === 'F_DEC'), bd = base.filter(e => e.f === 'F_DEC');
  chk('p129 0x9e01 retried, 0x9ec8 not', d3.length === bd.length + 1 && L3.filter(e => e.f === 'F_DLY').length === 1 && ok(L3).split(' ').length === bd.length - 1, { dec: d3.length, base: bd.length });
  // p130: the failed piece of L3 (6th decode = a hole) is drawn by HOLC: 92 colour fills of BLACKW, rounded (first column 2 * (92 - 40) bytes)
  { const hi = base.filter(e => e.f === 'F_DEC').findIndex(e => e.w === 96 && e.h === 96 && e.fmt !== 932);
    const L4 = run([], Array(hi).fill(0).concat([2]));
    const hf = L4.filter(e => e.f === 'F_FILL' && (e.v >>> 0) === 0x81107f10); const lens = hf.map(e => e.n);
    chk('p130 failed hole -> 92 black column fills', hf.length === 92 && lens[0] === 2 * (92 - 40) && lens[46] === 184 && lens[91] === lens[0] && !base.some(e => e.f === 'F_FILL' && (e.v >>> 0) === 0x81107f10),
      { n: hf.length, first: lens[0], mid: lens[46], hi, failed: L4.filter(e => e.f === 'F_DEC' && e.fail).map(e => [e.w, e.h, e.fmt, e.fail]) }); }
  // a piece that never loads: 20 tries, then skipped, and the rest still drawn
  const L2 = run(Array(5).fill(0).concat(Array(20).fill(1)), []);
  const nLoad = L2.filter(e => e.f === 'F_LOAD').length, nBase = base.filter(e => e.f === 'F_LOAD').length;
  chk('p128 give up after 20 tries', nLoad === nBase + 19 && L2.filter(e => e.f === 'F_DLY').length === 19 && L2.filter(e => e.f === 'F_DEC').length === base.filter(e => e.f === 'F_DEC').length - 1, { nLoad, nBase });
  builder = 'photo'; SET = {}; }
console.log('p118', p118fail ? 'FAILURES ' + p118fail : 'ALL OK', JSON.stringify(out.p118));
if (p118fail) process.exitCode = 1;

fs.writeFileSync('/path/to/workspace/w/frame45/emu_log.json', JSON.stringify(out, null, 1));
const cnt = (L) => { const c = {}; L.forEach(e => c[e.f] = (c[e.f] || 0) + 1); return JSON.stringify(c); };
for (const [k, v] of Object.entries(out.scenes)) {
  if (v.seq) { console.log(k, JSON.stringify(v.size)); v.seq.forEach((s) => console.log('   des', s.des, 'ret', s.ret, 'key5', s.key5, 'mark', s.mark, 'steps', s.steps, cnt(s.log))); }
  else console.log(k, 'ret', v.ret, 'key5', v.key5, 'mark', v.mark, 'steps', v.steps, cnt(v.log));
}
console.log('records', JSON.stringify({ photo_norec: [out.rec.photo_norec.key5, cnt(out.rec.photo_norec.log)], lv_norec: [out.rec.lv_norec.key5, cnt(out.rec.lv_norec.log)], stale: out.rec.stale, interleave: out.rec.interleave }));
console.log('lvpol', JSON.stringify(out.lvpol.seq.map(x => [x.tag, x.mark, x.b7, cnt(x.log)])));
for (const k of ['lv32', 'lv34', 'lv169', 'lv11']) console.log('lvpol_' + k, out['lvpol_' + k].mark, cnt(out['lvpol_' + k].log));
console.log('photo polaroid', JSON.stringify(out.polaroid_photo_text)); console.log('note', JSON.stringify(out.note));
console.log('expired', JSON.stringify(out.expired.map(x => [x.k, x.v, x.state & 127, x.leak, cnt(x.log)])), JSON.stringify(out.exlv.map(x => [x.k, x.tag, x.v, cnt(x.log)])), 'getter calls', getsCalls);
console.log('leak all', JSON.stringify(out.leakall.map(x => [x.want, x.v, x.next & 15, cnt(x.log)])), JSON.stringify(out.lvall.map(x => [x.want, x.v, x.next, cnt(x.log)])));
console.log('leak photos', JSON.stringify(out.leak.map(x => [x.k, x.v, x.next, x.key5, cnt(x.log)])));
console.log('leak lv', JSON.stringify(out.lvleak.seq.map(x => [x.tag, x.mark, x.b7, x.next, cnt(x.log)])));
console.log('route', JSON.stringify(out.route)); console.log('cmp', JSON.stringify(out.cmp)); console.log('pb', JSON.stringify(out.pb));
checkCommon('end of run');
