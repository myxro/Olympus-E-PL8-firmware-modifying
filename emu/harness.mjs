// E-PL8 function harness on om-emu's MN10300 core: main image at 0x7D971020, lazily mapped zero RAM elsewhere.
import fs from 'fs';
const CORE = '/path/to/workspace/ext/om-emu-main/om-emu-main/emu/src/core/';
const mem = await import(CORE + 'mem.mjs');
const cpu = await import(CORE + 'cpu.mjs');
export const BASE = 0x7D971020;
export const { R, PC, SP, D0, A0, MDR, PSW } = cpu;
export const lazy = [];
let next = mem.DRAM_OFF;
export function setup(mainPath, extraRam = []) {
  mem.initMemory(256 << 20);
  const img = fs.readFileSync(mainPath);
  const base = 0x7D970000, size = (img.length + 0x1020 + 0xffff) & ~0xffff;
  mem.addRegion({ base, size, kind: mem.K_RAM, off: next, name: 'main' });
  mem.U8.set(img, next + 0x1020); next += size;
  for (const [b, s] of extraRam) map(b, s);
  map(0x10000000, 0x100000);                       // stack
}
export function map(b, s) { b = b & ~0xffff; s = (s + 0xffff) & ~0xffff; mem.addRegion({ base: b, size: s, kind: mem.K_RAM, off: next, name: 'ram' }); next += s; }
export const rd32 = (a) => mem.ld32(a), wr32 = (a, v) => mem.st32(a, v), rd8 = (a) => mem.ld8(a), wr8 = (a, v) => mem.st8(a, v), rd16 = (a) => mem.ld16(a), wr16 = (a, v) => mem.st16(a, v);
export const RET = 0x10080000;                     // return sentinel: mapped RAM holding 0xff
export function call(fn, regs = {}, { limit = 2e6, trace = null, onStep = null } = {}) {
  cpu.resetCpu(0);
  R[SP] = 0x100f0000; R[PC] = fn;
  for (const [k, v] of Object.entries(regs)) R[{ d0: 0, d1: 1, d2: 2, d3: 3, a0: 4, a1: 5, a2: 6, a3: 7 }[k]] = v | 0;
  R[cpu.MDR] = RET; wr32(R[SP], RET); // return address (retf uses MDR, ret/rets the stack) at (sp) for MN103 call convention (ret pops it)
  let n = 0;
  while ((R[PC] >>> 0) !== RET) {
    const pc = R[PC] >>> 0;
    if (trace) trace(pc);
    try { cpu.step(); }
    catch (e) {
      if (e instanceof mem.Fault && e.code === 2 && !mem.findRegion(e.addr)) { lazy.push(e.addr >>> 0); map(e.addr, 0x10000); continue; }
      throw new Error(`fault ${e.code ?? e} at pc ${pc.toString(16)} addr ${(e.addr >>> 0).toString(16)}`);
    }
    if (onStep) onStep(pc);
    if (++n > limit) throw new Error('limit at ' + (R[PC] >>> 0).toString(16));
  }
  return { d0: R[0], a0: R[4], n };
}
// Run a real call instruction at `site` (so the call's register save / frame setup is the firmware's own) and stop at `ret`.
export function callAt(site, after, regs = {}, stack = {}, { limit = 2e6 } = {}) {
  cpu.resetCpu(0);
  R[SP] = 0x100f0000; R[PC] = site;
  for (const [k, v] of Object.entries(regs)) R[{ d0: 0, d1: 1, d2: 2, d3: 3, a0: 4, a1: 5, a2: 6, a3: 7 }[k]] = v | 0;
  for (const [off, v] of Object.entries(stack)) wr32(0x100f0000 + (+off), v);
  let n = 0;
  while ((R[PC] >>> 0) !== (after >>> 0)) {
    try { cpu.step(); }
    catch (e) {
      if (e instanceof mem.Fault && e.code === 2 && !mem.findRegion(e.addr)) { lazy.push(e.addr >>> 0); map(e.addr, 0x10000); continue; }
      throw new Error(`fault ${e.code ?? e} at pc ${(R[PC] >>> 0).toString(16)}`);
    }
    if (++n > limit) throw new Error('limit at ' + (R[PC] >>> 0).toString(16));
  }
  return { d0: R[0], a0: R[4], n };
}
