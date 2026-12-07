// p92 Halation v2 in the CPU emulator: HS (the patched call in the Star Light task 0x4368cd) -> HAL on the reduced test-13
// photo PC050006 (1152 x 768 RGB): Halation writes the glow sprite (GLOW), scans 8 x 8 cells (HCELL) and stamps through the
// real 0x434a0c (crop by our HPRF); the stamp queue 0x436148 is stubbed and logged.  Expected stamps = frame42/hal.py stamps().
// Star Light (effect 5) must still go to the stock finder 0x435442 (stubbed here: only the call is checked).
import * as H from './harness.mjs';
import fs from 'fs';
const S = '/path/to/workspace/';
const B = H.BASE, R = H.R;
const syms = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/syms.json')).syms;
H.setup(process.env.MAIN || ('/path/to/workspace/w/frame45/main_test.bin'), [[0x20000000, 0x200000], [0x30000000, 0x1000000], [0x60480000, 0x10000],
  [0x60740000, 0x10000], [0xa0ab0000, 0x10000], [0xa0ac0000, 0x10000]]);
const CORE = S + 'ext/om-emu-main/om-emu-main/emu/src/core/';
const cpu = await import(CORE + 'cpu.mjs');
const STUB = { GETS: [B + 0x55bf8, [0xdf, 0xc0, 12]], STAMP: [B + 0x436148, [0xdf, 0xf0, 68]], STAR: [B + 0x435442, [0xdf, 0xf0, 0xa4]] };
const at = {}; for (const [n, [a, b]] of Object.entries(STUB)) { b.forEach((x, i) => H.wr8(a + i, x)); at[a] = n; }
const ARTIDX = { 0x64: 0, 0x6d: 3 }; let SET = {};
function setArt(art, eff) { SET = { '9481:0': art }; SET['44d1:' + ARTIDX[art]] = eff; }
let stamps = [], starCalls = 0;
const W = 1152, Hh = 768, STR = 3456, RED = 0x30000000, MAP = 0x30300000, LAY = 0x30600000, WORK = 0x30c00000, DESC = 0x20001000;
function trace(pc) {
  const n = at[pc]; if (!n) return;
  const a1 = R[5] >>> 0, d0 = R[0] >>> 0, d1 = R[1] >>> 0;
  if (n === 'GETS') R[0] = SET[(d0 & 0xffff).toString(16) + ':' + (d1 & 0xffff)] ?? 0;
  else if (n === 'STAR') starCalls++;
  else if (n === 'STAMP') {
    const r = d0, w = H.rd16(r), h = H.rd16(r + 2), sx = H.rd16(r + 4), sy = H.rd16(r + 6), lx = H.rd16(r + 8) << 16 >> 16, ly = H.rd16(r + 10) << 16 >> 16;
    stamps.push({ w, h, sx, sy, lx, ly, cx: lx - sx + 256, cy: ly - sy + 256, rgb: [H.rd16(a1), H.rd16(a1 + 2), H.rd16(a1 + 4)] });
    R[0] = 3 * w * h;
  }
}
function run(fn, regs, stop, limit = 6e8) {
  cpu.resetCpu(0); R[H.SP] = 0x100f0000; R[H.PC] = fn;
  for (const [k, v] of Object.entries(regs)) R[{ d0: 0, d1: 1, d2: 2, d3: 3, a0: 4, a1: 5, a2: 6, a3: 7 }[k]] = v | 0;
  R[cpu.MDR] = H.RET; H.wr32(R[H.SP], H.RET);
  let n = 0;
  while ((R[H.PC] >>> 0) !== (stop >>> 0)) {
    const pc = R[H.PC] >>> 0; trace(pc);
    try { cpu.step(); } catch (e) { throw new Error('fault ' + (e.code ?? e) + ' at ' + (pc - B >>> 0).toString(16)); }
    if (++n > limit) throw new Error('limit at ' + (R[H.PC] >>> 0).toString(16));
  }
  return n;
}
const DIR = 0x20020000; H.wr8(0x6048b138, 0); H.wr32(0xa0ab2a78, DIR);
const img = fs.readFileSync('/path/to/workspace/w/frame45/red_0006.rgb');
for (let y = 0; y < Hh; y++) for (let x = 0; x < W * 3; x++) H.wr8(RED + y * STR + x, img[(y * W) * 3 + x]);
function desc() {
  for (let i = 0; i < 64; i += 4) H.wr32(DESC + i, 0);
  H.wr16(DESC, W); H.wr16(DESC + 2, Hh); H.wr32(DESC + 4, RED); H.wr32(DESC + 8, STR); H.wr32(DESC + 12, LAY); H.wr32(DESC + 16, W * 4);
  H.wr32(DESC + 20, MAP); H.wr32(DESC + 24, W); H.wr32(DESC + 28, WORK); H.wr32(DESC + 32, 512);
  H.wr8(DESC + 36, 4); H.wr8(DESC + 37, 0xf1); H.wr8(DESC + 38, 1); H.wr8(DESC + 39, 0); H.wr32(DESC + 40, 0x1e000000);
}
const EXP = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/hal_expect.json'));   // per look: R, stamps [[x, y, [r, g, b]]], sprite
let fails = 0; const fail = (...a) => { console.log('FAIL', ...a); fails++; };
H.wr8(DIR + 987, 0);
let prev = -1;
for (let k = 0; k < 7; k++) {
  const eff = (k === 3) ? 5 : 8;
  setArt(k % 2 ? 0x6d : 0x64, eff); desc(); stamps = []; starCalls = 0;
  for (let i = 0; i < 512 * 512; i += 4) H.wr32(WORK + i, 0);
  H.wr8(RED + 7 * 3, 20 + 5 * k);                    // vary the noise sum
  const st0 = H.rd8(DIR + 987);
  const n = run(syms.HS, { a0: DESC }, B + 0x43690b);
  const st1 = H.rd8(DIR + 987);
  const r = { k, eff, st0: st0.toString(16), st1: st1.toString(16), steps: n, starCalls, stamps: stamps.length };
  if (eff === 8) {
    const look = (st1 >> 0) & 0x80 ? null : null;
    const used = EXP.findIndex(E => E.stamps.length === stamps.length && E.stamps.every((s, i) => s[0] === stamps[i].cx && s[1] === stamps[i].cy && s[2].join() === stamps[i].rgb.join()));
    r.look = used;
    if (used < 0) { fail('stamps differ from hal.py for every look', r, stamps.slice(0, 3)); continue; }
    if (starCalls) fail('finder called on Halation', r);
    if ((st0 & 0x80) && used !== (st0 & 3)) fail('look != state next', r);
    if (used === prev) fail('same look twice', r); prev = used;
    if ((st1 & 0x40) || !(st1 & 0x80) || (st1 & 3) === used || (st1 & 3) > 2) fail('state after', r);
    const Rr = EXP[used].R; let bad = 0;
    for (const s of stamps) {
      const small = Math.max(...s.rgb) < 2;
      const clipped = s.cx - Rr < 0 || s.cy - Rr < 0 || s.cx + Rr > W || s.cy + Rr > Hh;
      if (small ? (s.w || s.h) : (!clipped && (s.w !== 2 * Rr || s.h !== 2 * Rr || s.sx !== 256 - Rr || s.sy !== 256 - Rr))) bad++;
      if (!small && (s.w > 2 * Rr || s.h > 2 * Rr)) bad++;
    }
    if (bad) fail('crop', bad, r);
    const sp = EXP[used].sprite; let sbad = 0, outside = 0;
    for (let y = 0; y < 2 * Rr; y++) for (let x = 0; x < 2 * Rr; x++) if (H.rd8(WORK + (256 - Rr + y) * 512 + 256 - Rr + x) !== sp[y][x]) sbad++;
    for (let y = 0; y < 512; y += 7) for (let x = 0; x < 512; x += 5) {
      const inside = x >= 256 - Rr && x < 256 + Rr && y >= 256 - Rr && y < 256 + Rr; if (!inside && H.rd8(WORK + y * 512 + x)) outside++;
    }
    if (sbad || outside) fail('sprite', sbad, outside, r);
    r.drawn = stamps.filter(s => s.w).length;
  } else {
    if (starCalls !== 1 || stamps.length || st1 !== st0) fail('Star Light path', r);
  }
  console.log(JSON.stringify(r));
}
console.log(fails ? 'FAILED ' + fails : 'ALL OK');
if (fails) process.exitCode = 1;
