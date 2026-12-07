// every piece row through the real PROW (driven from GLP's call instruction), compared with the build's placement
import * as H from './harness.mjs';
import fs from 'fs';
const S = '/path/to/workspace/';
const syms = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/syms.json')).syms;
const rows = JSON.parse(fs.readFileSync('/path/to/workspace/w/frame45/rows.json'));
H.setup(process.env.MAIN || ('/path/to/workspace/w/frame45/main_test.bin'), [[0x20000000, 0x100000]]);
const site = syms.GLP + 2, after = site + 7, DC = 0x20000000;
let bad = 0;
rows.forEach(([addr, s9, w, h, k, name], i) => {
  H.wr32(DC + 124, 0xdeadbeef); H.wr32(DC + 128, 0xdeadbeef);
  const r = H.callAt(site, after, { d0: i, a3: DC, d2: 0x1234, d3: 0x5678, a1: 0x4321 });
  const R = H.R, off = H.rd16(DC + 124), sz = H.rd16(DC + 126), ww = H.rd16(DC + 128), hk = H.rd16(DC + 130);
  const dummy = /_F_c$/.test(name);   // Expired Film fog: dummy colour piece (never decoded; the row carries the mask size)
  const ok = syms.PIECE0 + off * 512 === addr && sz === s9 && (dummy || (ww === w && (hk & 0x7fff) === h)) && (hk >> 15) === k &&
    R[2] === 0x1234 && R[3] === 0x5678 && R[5] === 0x4321 && R[7] === DC && (R[6] >>> 0) === DC + 124;
  if (!ok) { bad++; console.log('BAD', i, name, { off, sz, ww, hk, want: [addr.toString(16), s9, w, h, k] }); }
});
const com = H.lazy.filter(a => a >= 0x42900000 && a < 0x44200000);
console.log('rows checked', rows.length, 'bad', bad, 'COMMON reads', com.length);
if (bad || com.length) process.exitCode = 1;
