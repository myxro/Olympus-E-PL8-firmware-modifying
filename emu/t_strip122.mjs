// p122 effect strip carousel: real ring builder (0x9ae1d2) + window cave + draw 0x9ae7a9 with a fake 13-item list object
import * as H from './harness.mjs';
import fs from 'fs';
const S = '/path/to/workspace/';
const B = H.BASE, R = H.R;
const cpu = await import(S + 'ext/om-emu-main/om-emu-main/emu/src/core/cpu.mjs');
const MAIN = process.env.MAIN || (S + 'p122/main_p122.bin');
H.setup(MAIN, [[0x20000000, 0x40000], [0x604a0000, 0x10000]]);
const wb = (a, hex) => { for (let i = 0; i < hex.length; i += 2) H.wr8(a + i / 2, parseInt(hex.substr(i, 2), 16)); };
wb(B + 0x8de6c7, 'dfa010'); wb(B + 0x9ab601, 'dff018');             // stubs: touch area / name label
const LIST = 0x20000000, SUB = 0x20000040, VT1 = 0x20000100, VT2 = 0x20000200, CUR = 0x20000300, VALS = 0x20000310, CODE = 0x20000400;
wb(CODE, 'fcdc40000020f0fc' + 'fca400030020f0fc' + '800df0fc' + 'fcdc10030020f400f0fc');
H.wr32(LIST, VT1); H.wr32(VT1 + 28, CODE); H.wr32(SUB, VT2); H.wr32(VT2 + 4, CODE + 8); H.wr32(VT2 + 8, CODE + 16); H.wr32(VT2 + 16, CODE + 20);
const CANON = [0, 1, 2, 4, 10, 3, 11, 5, 6, 7, 12, 9, 8]; CANON.forEach((v, i) => H.wr8(VALS + i, v));
const SCR = 0x20010000, CTX = 0x20020000;
const m = fs.readFileSync(MAIN);
const site = 0x9aeac0, ET = m.readUInt32LE(site + 2) - B, NREC = m[0x9aeaf9 + 1];
const T = {}; for (let k = 0; k < NREC; k++) { const o = ET + 20 * k; T[m.readUInt32LE(o)] = [m.readUInt32LE(o + 4), m.readUInt32LE(o + 8)]; }
let fails = 0;
for (let c = 0; c < 13; c++) {
  for (let a = 0; a < 0x1000; a += 4) { H.wr32(SCR + a, 0); H.wr32(CTX + a, 0); }
  H.wr32(CUR, c); H.wr16(CTX + 1568, c); H.wr32(CTX + 1516, LIST); H.wr32(CTX + 1552, B + 0xcb3684);
  cpu.resetCpu(0); R[H.SP] = 0x100f0000; R[H.PC] = B + 0x9ae1d2; R[6] = CTX + 1568;
  H.wr32(0x100f0000 + 4, SUB); H.wr32(0x100f0000 + 16, SCR); H.wr32(0x100f0000 + 20, CTX); H.wr32(0x100f0000 + 28, 0);
  let n = 0, name = null, start = null;
  while ((R[H.PC] >>> 0) !== (B + 0x9ae7a6) >>> 0) {
    const pc = R[H.PC] >>> 0;
    if (pc === (B + 0x9ae7a9) >>> 0) start = R[0] & 0xffff;
    if (pc === (B + 0x9ab601) >>> 0) name = R[0] >>> 0;
    cpu.step(); if (++n > 2e6) throw new Error('limit');
  }
  const ring = []; for (let i = 0; i < 15; i++) ring.push(H.rd8(SCR + 1572 + i));
  const slots = []; for (let i = 0; i < 9; i++) slots.push(H.rd32(CTX + 4 + 1368 + 4 * i));
  const wantRing = [148, ...CANON, 148];
  const ws = Math.min(Math.max(c + 1 - 4, 0), 6);
  const want = []; for (let i = 0; i < 9; i++) { const ri = ws + i, v = wantRing[ri]; want.push(T[v][ri === c + 1 ? 0 : 1]); }
  const ok = JSON.stringify(ring) === JSON.stringify(wantRing) && start === ws && JSON.stringify(slots) === JSON.stringify(want) && name === CANON[c];
  if (!ok) fails++;
  console.log(c, ok ? 'OK' : 'FAIL', 'start', start, 'slots', slots.join(','), ok ? '' : 'want ' + want.join(',') + ' ring ' + ring.join(',') + ' name ' + name);
}
console.log(fails ? 'FAILS ' + fails : 'ALL OK');
