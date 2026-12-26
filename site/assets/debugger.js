// Step debugger core for the avr8js simulation (no DOM). The line table, function ranges, variables and call frame
// information come from dwarf.js (buildDebugInfo) or from a site/sim/<id>.dbg.json made by tools/dwarf_pack.mjs.
//   const dbg = new AvrDebugger(sim); sim.dbg = dbg; dbg.setInfo(info); dbg.setBreakpoints([25]);
//   dbg.resume('run' | 'over' | 'into' | 'out'); dbg.onStop = reason => ...; dbg.frames(); dbg.registers(); dbg.globals(); dbg.locals()
// AvrMcu.run() (sim.js) hands control to dbg.run() while breakpoints are set or a step is in progress; otherwise the emulator
// runs its normal fast loop. Needs only sim.pause()/start()/mcu.cpu (an avr8js CPU) and sim.listeners.

const isCallWord = w => (w & 0xfe0e) === 0x940e || (w & 0xf000) === 0xd000 || w === 0x9509 || w === 0x9519;
const callWords = w => ((w & 0xfe0e) === 0x940e ? 2 : 1);
const isRetWord = w => w === 0x9508 || w === 0x9518;

export class AvrDebugger {
  constructor(sim) {
    this.sim = sim; this.info = null; this.bpLines = new Map(); this.bpAddr = new Set();
    this.step = null; this.skip = false; this.stopped = null; this.onStop = null; this.onReset = null;
    this.lastRows = null;
    if (sim && sim.listeners) sim.listeners.push(this._l = type => { if (type === 'reset') { this.step = null; this.skip = false; this.stopped = null; this.onReset && this.onReset(); } });
  }
  dispose() { if (this.sim && this.sim.listeners && this._l) { const i = this.sim.listeners.indexOf(this._l); if (i >= 0) this.sim.listeners.splice(i, 1); } if (this.sim && this.sim.dbg === this) this.sim.dbg = null; }
  get cpu() { return this.sim.mcu && this.sim.mcu.cpu; }

  setInfo(info) {
    this.info = info || null; this.step = null; this.starts = new Map(); this.span = []; this.vmemo = new Map();
    if (info) {
      for (const r of info.rows) if (r[1] >= 0 && r[3]) this.starts.set(r[0], r);
      // the first and last source line of every function of the visitor's: the compiler leaves gaps in an inlined function's
      // address ranges (the increment of a for loop in loop() sits outside them), so a user line there is named from this table
      const sp = new Map();
      for (const f of [...info.funcs, ...info.inl]) if (f[3]) for (let i = this.rowIndexAt(f[0]); i >= 0 && i < info.rows.length && info.rows[i][0] < f[1]; i++) {
        const r = info.rows[i]; if (r[1] < 0 || r[0] < f[0]) continue; const c = sp.get(f[2]) || [1e9, 0]; c[0] = Math.min(c[0], r[2]); c[1] = Math.max(c[1], r[2]); sp.set(f[2], c);
      }
      this.span = [...sp].map(([n, [a, b]]) => [n, a, b]).sort((x, y) => (x[2] - x[1]) - (y[2] - y[1]));
    }
    this.setBreakpoints([...this.bpLines.keys()]);
  }
  // ---- lines
  rowIndexAt(addr) {   // index of the last row with row.addr <= addr
    const rows = this.info ? this.info.rows : []; let lo = 0, hi = rows.length - 1, ans = -1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (rows[m][0] <= addr) { ans = m; lo = m + 1; } else hi = m - 1; }
    return ans;
  }
  lineAt(addr) { const i = this.rowIndexAt(addr); if (i < 0) return null; const r = this.info.rows[i]; return r[1] >= 0 ? { line: r[2], file: this.info.files[r[1]] } : null; }
  // address(es) where the code of a source line starts: every row of that line whose predecessor is another line
  addrsOfLine(line) {
    const out = [], rows = this.info ? this.info.rows : [];
    for (let i = 0; i < rows.length; i++) if (rows[i][1] >= 0 && rows[i][2] === line && rows[i][3] && !(i && rows[i - 1][1] >= 0 && rows[i - 1][2] === line)) out.push(rows[i][0]);
    return out;
  }
  hasCode(line) { return this.addrsOfLine(line).length > 0; }
  // sets the breakpoints (source lines); a line without code moves to the next line that has some. Returns Map wanted -> actual (or null)
  setBreakpoints(lines) {
    const res = new Map(); this.bpLines = new Map(); this.bpAddr = new Set();
    const max = this.info ? Math.max(0, ...this.info.rows.map(r => r[2])) : 0;
    for (const l of lines) {
      let a = l; while (this.info && a <= max && !this.hasCode(a)) a++;
      if (!this.info) { this.bpLines.set(l, l); res.set(l, l); continue; }   // no line table yet: keep the wish
      if (a > max) { res.set(l, null); this.bpLines.set(l, null); continue; }
      res.set(l, a); this.bpLines.set(l, a);
      for (const ad of this.addrsOfLine(a)) this.bpAddr.add(ad >> 1);
    }
    return res;
  }
  armed() { return this.step !== null || this.bpAddr.size > 0; }

  // ---- control
  resume(kind) {
    const cpu = this.cpu; if (!cpu) return;
    this.stopped = null; this.skip = true;
    if (kind === 'run') this.step = null;
    else {
      const pc = cpu.pc * 2, here = this.lineAt(pc), fr = this.frames();
      this.step = { kind, curLine: here ? here.line : -1, cfa0: fr.length ? fr[0].cfa ?? null : null, runTo: null, inl: fr.length ? fr[0].inl : null, fn: fr.length ? fr[0].name : null };
    }
    this.sim.start();
  }
  halt(reason) {
    this.step = null; this.skip = false; this.stopped = { reason, pc: this.cpu.pc * 2 };
    this.sim.pause(); this.onStop && this.onStop(reason, this.stopped);
  }
  // called from AvrMcu.run while armed
  run(mcu, cycles, deadline, AVR) {
    const cpu = mcu.cpu, end = cpu.cycles + cycles;
    while (cpu.cycles < end) {
      for (let i = 0; i < 2000; i++) {
        const pc = cpu.pc;
        if (this.skip) this.skip = false; else if (this.bpAddr.has(pc)) { this.halt('breakpoint'); return; }
        const st = this.step;
        if (!st) { AVR.avrInstruction(cpu); cpu.tick(); continue; }
        const w = cpu.progMem[pc], sp0 = cpu.SP, call = isCallWord(w), ret = isRetWord(w);
        AVR.avrInstruction(cpu);
        const pcAfter = cpu.pc, spI = cpu.SP;
        cpu.tick();
        const intr = cpu.pc !== pcAfter;
        if (st.runTo) {
          if (cpu.pc === st.runTo.pc && cpu.SP === st.runTo.sp) st.runTo = null; else continue;
        } else if (intr) { st.runTo = { pc: pcAfter, sp: spI }; continue; }   // an interrupt handler runs as one step
        else if (call) {
          const user = st.kind !== 'over' && this.lineAt(cpu.pc * 2);
          if (st.kind === 'over' || st.kind === 'out' || !user) { st.runTo = { pc: pc + callWords(w), sp: sp0 }; continue; }
          st.curLine = user.line; st.kind = 'over'; st.cfa0 = null; continue;   // inside the callee: stop at its next line
        }
        const here = cpu.pc * 2;
        if (ret && st.cfa0 != null && cpu.SP >= st.cfa0) {   // returned out of the frame the step started in
          if (this.lineAt(here)) { this.halt('step'); return; }
          st.kind = 'over'; st.curLine = -1; st.cfa0 = null; continue;
        }
        if (st.kind === 'out') {
          // an inlined function (setup() / loop() inside main) has no return instruction: leave its address ranges instead
          if (st.inl && !this.inRanges(here, st.fn)) { if (this.starts.has(here) && this.lineAt(here)) { this.halt('step'); return; } st.kind = 'over'; st.curLine = -1; }
          continue;
        }
        const row = this.starts.get(here);
        if (row && (row[2] !== st.curLine || cpu.pc <= pc)) { this.halt('step'); return; }
      }
      if (performance.now() > deadline) break;
    }
  }
  inRanges(addr, fn) {
    let n = this.vmemo.get(addr);
    if (n === undefined) { const l = this.lineAt(addr); n = this.virtual(addr, l ? l.line : null)[0].name; this.vmemo.set(addr, n); }
    return n === fn;
  }

  // ---- call stack: DWARF call frame information (.debug_frame); inlined functions become virtual frames
  fdeFor(addr) { const c = this.info && this.info.cfi; if (!c) return null; let lo = 0, hi = c.length - 1; while (lo <= hi) { const m = (lo + hi) >> 1; if (c[m][0] <= addr) { if (addr < c[m][1]) return c[m]; lo = m + 1; } else hi = m - 1; } return null; }
  funcAt(addr) { let best = null; for (const f of this.info.funcs) if (addr >= f[0] && addr < f[1] && (!best || f[1] - f[0] < best[1] - best[0])) best = f; return best; }
  virtual(addr, line) {   // innermost first: [{ name, line, user }]
    const inl = this.info.inl.filter(x => addr >= x[0] && addr < x[1]).sort((a, b) => (a[1] - a[0]) - (b[1] - b[0]));
    const fn = this.funcAt(addr), out = [];
    for (let k = 0; k <= inl.length; k++) {
      const name = k < inl.length ? inl[k][2] : fn ? fn[2] : '?(' + addr.toString(16) + ')';
      const user = k < inl.length ? inl[k][3] : fn ? fn[3] : 0;
      out.push({ name, line: k === 0 ? line : user ? inl[k - 1][4] : null, user: !!user, inl: k < inl.length ? inl : null });
    }
    if (line != null && !out[0].user) { const s = this.span.find(x => line >= x[1] && line <= x[2]); if (s) { out[0].line = null; out.unshift({ name: s[0], line, user: true, inl: inl.length ? inl : [[0, 0, s[0], 1, 0]] }); } }
    if (!out[0].user) out[0].line = null;
    return out;
  }
  frames() {
    const cpu = this.cpu, info = this.info; if (!cpu || !info) return [];
    const d = cpu.data, n = info.ra || 2, out = [];
    let pc = cpu.pc * 2, sp = cpu.SP, y = d[28] | d[29] << 8;
    for (let depth = 0; depth < 24; depth++) {
      const look = depth ? pc - 1 : pc, ln = this.lineAt(look);
      const fde = this.fdeFor(look);
      let cfa = null, next = null;
      if (fde) {
        let rule = fde[2][0]; for (const r of fde[2]) if (r[0] <= look - fde[0]) rule = r;
        const base = rule[1] === 32 ? sp : rule[1] === 28 ? y : null;
        if (base != null) {
          cfa = (base + rule[2]) & 0xffff;
          let ra = 0; for (let b = n - 1; b >= 0; b--) ra = ra * 256 + d[cfa - b];
          next = { pc: ra * 2, sp: cfa, y: rule[3] != null && rule[4] != null ? d[cfa + rule[3]] | d[cfa + rule[4]] << 8 : y };
        }
      }
      const virt = this.virtual(look, ln ? ln.line : null);
      virt.forEach((v, k) => out.push({ ...v, pc: depth ? pc : cpu.pc * 2, cfa: k === virt.length - 1 ? cfa : cfa, depth, virtual: k < virt.length - 1 }));
      if (!next || !next.pc || next.pc >= cpu.progMem.length * 2 || /^main$/.test(virt[virt.length - 1].name)) break;
      ({ pc, sp, y } = next);
    }
    return out;
  }
  registers() {
    const cpu = this.cpu, d = cpu.data, sreg = d[0x5f];
    return { r: Array.from(d.subarray(0, 32)), sp: cpu.SP, pc: cpu.pc * 2, sreg, flags: 'ITHSVNZC'.split('').map((c, i) => [c, (sreg >> (7 - i)) & 1]), x: d[26] | d[27] << 8, y: d[28] | d[29] << 8, z: d[30] | d[31] << 8, cycles: cpu.cycles };
  }

  // ---- values
  typeName(i) {
    const t = this.info.types[i]; if (!t) return 'void';
    if (t.k === 'p') return (t.to < 0 ? 'void' : this.typeName(t.to)) + '*';
    if (t.k === 'a') return this.typeName(t.of) + '[' + t.n + ']';
    return t.n || '?';
  }
  // a decoded value: { type, text, kids?: [{ name, ...value }] }
  decode(ti, bytes, off = 0, depth = 0) {
    const t = this.info.types[ti] || { k: 'v', n: 'void' }, ty = this.typeName(ti);
    const rd = (sz, signed) => { let v = 0n; for (let i = sz - 1; i >= 0; i--) v = (v << 8n) | BigInt(bytes[off + i] ?? 0); if (signed && sz && (v >> BigInt(sz * 8 - 1)) & 1n) v -= 1n << BigInt(sz * 8); return v; };
    switch (t.k) {
      case 'i': return { type: ty, text: String(rd(t.sz, t.s)), raw: Number(rd(t.sz, t.s)) };
      case 'b': return { type: ty, text: bytes[off] ? 'true' : 'false', raw: bytes[off] ? 1 : 0 };
      case 'c': { const v = Number(rd(t.sz || 1, t.s)); const c = v & 255; return { type: ty, text: v + (c >= 32 && c < 127 ? " '" + String.fromCharCode(c) + "'" : ''), raw: v }; }
      case 'f': { const dv = new DataView(new Uint8Array(Array.from({ length: t.sz }, (_, i) => bytes[off + i] ?? 0)).buffer); const v = t.sz === 8 ? dv.getFloat64(0, true) : dv.getFloat32(0, true); return { type: ty, text: Number.isFinite(v) ? String(+v.toPrecision(7)) : String(v), raw: v }; }
      case 'e': { const v = Number(rd(t.sz, false)), m = t.e.find(x => x[1] === v); return { type: ty, text: m ? m[0] + ' (' + v + ')' : String(v), raw: v }; }
      case 'p': { const v = Number(rd(t.sz || 2, false)); let text = '0x' + v.toString(16).padStart(4, '0'); const to = this.info.types[t.to];
        if (to && to.k === 'c' && v >= 0x100 && v + 1 < this.cpu.data.length) { let s = ''; for (let a = v; a < v + 40 && this.cpu.data[a]; a++) s += String.fromCharCode(this.cpu.data[a]); text += ' "' + s + '"'; }
        return { type: ty, text, raw: v }; }
      case 'a': {
        const el = this.info.types[t.of], esz = this.sizeOf(t.of), kids = [], max = Math.min(t.n, 64);
        if (depth < 4) for (let k = 0; k < max; k++) kids.push({ name: '[' + k + ']', ...this.decode(t.of, bytes, off + k * esz, depth + 1) });
        const chars = el && el.k === 'c' && t.n <= 64;
        let text = t.n + ' items';
        if (chars) { let s = ''; for (let k = 0; k < t.n && bytes[off + k]; k++) s += String.fromCharCode(bytes[off + k]); text = '"' + s + '"'; }
        else if (kids.length && kids.every(x => !x.kids) && kids.length <= 16) text = '{' + kids.map(x => x.text).join(', ') + '}';
        return { type: ty, text, kids: kids.length > 16 || !kids.every(x => !x.kids) || chars ? kids : kids, more: t.n > max };
      }
      case 's': {
        const kids = depth < 4 ? t.f.map(([n, o, ft]) => ({ name: n, ...this.decode(ft, bytes, off + o, depth + 1) })) : [];
        return { type: ty, text: '{' + (t.f.length) + ' fields}', kids };
      }
      default: return { type: ty, text: '?' };
    }
  }
  sizeOf(ti) {
    const t = this.info.types[ti]; if (!t) return 1;
    if (t.k === 'a') return t.n * this.sizeOf(t.of);
    if (t.k === 'p') return t.sz || 2;
    return t.sz || 1;
  }
  readMem(addr, n) { addr &= 0xffff; return this.cpu.data.subarray(addr, addr + n); }
  globals() {
    return (this.info ? this.info.globals : []).map(g => ({ name: g.f ? g.f + '::' + g.n : g.n, addr: g.a, ...this.decode(g.t, this.readMem(g.a, this.sizeOf(g.t))) }));
  }
  // locals in scope at the current pc (top frame), evaluated from their DWARF location (register / stack / location list)
  locals() {
    const cpu = this.cpu, info = this.info; if (!cpu || !info) return [];
    const pc = cpu.pc * 2, out = [], seen = new Set();
    for (const l of info.locals) {
      if (!l.r || !l.r.some(([a, b]) => pc >= a && pc < b)) continue;
      const sz = this.sizeOf(l.t); let expr = null;
      if (l.e) expr = l.e; else if (l.l) { const e = l.l.find(([a, b]) => pc >= a && pc < b); expr = e ? e[2] : null; }
      let v;
      try { const bytes = expr ? this.evalLoc(expr, l.fb, sz, pc) : null; v = bytes ? this.decode(l.t, bytes) : { type: this.typeName(l.t), text: '<optimized out>' }; } catch (e) { v = { type: this.typeName(l.t), text: '<' + e.message + '>' }; }
      const key = l.f + '|' + l.n; if (seen.has(key)) continue; seen.add(key);
      out.push({ name: l.n, fn: l.f, param: !!l.p, ...v });
    }
    return out;
  }
  reg16(n) { const d = this.cpu.data; return n === 32 ? this.cpu.SP : d[n] | d[n + 1] << 8; }
  // DWARF expression -> bytes of the value (little endian) or throws 'optimized out'
  evalLoc(e, fb, size, pc) {
    const cpu = this.cpu, d = cpu.data; let i = 0; const st = [], pieces = []; let cur = null, isValue = false;
    const uleb = () => { let r = 0, s = 0, c; do { c = e[i++]; r += (c & 0x7f) * 2 ** s; s += 7; } while (c & 0x80); return r; };
    const sleb = () => { let r = 0, s = 0, c; do { c = e[i++]; r += (c & 0x7f) * 2 ** s; s += 7; } while (c & 0x80); if (c & 0x40) r -= 2 ** s; return r; };
    const frameBase = () => { if (!fb) throw new Error('no frame base'); return this.evalAddr(fb, 0, pc); };
    const flush = sz => {   // finish one location description (before a piece or at the end)
      let bytes;
      if (cur && cur.reg !== undefined) bytes = Array.from({ length: sz }, (_, k) => d[cur.reg + k] ?? 0);
      else if (cur && cur.val !== undefined) bytes = Array.from({ length: sz }, (_, k) => Math.floor(cur.val / 2 ** (8 * k)) & 255);
      else if (cur && cur.addr !== undefined) bytes = Array.from({ length: sz }, (_, k) => d[(cur.addr + k) & 0xffff]);
      else throw new Error('optimized out');
      pieces.push(...bytes); cur = null;
    };
    while (i < e.length) {
      const op = e[i++];
      if (op >= 0x50 && op <= 0x6f) { cur = { reg: op - 0x50 }; }
      else if (op >= 0x70 && op <= 0x8f) { const o = sleb(); st.push((this.reg16(op - 0x70) + o) & 0xffff); cur = { addr: st[st.length - 1] }; }
      else if (op === 0x92) { const r = uleb(), o = sleb(); st.push((this.reg16(r) + o) & 0xffff); cur = { addr: st[st.length - 1] }; }
      else if (op === 0x91) { const o = sleb(); st.push((frameBase() + o) & 0xffff); cur = { addr: st[st.length - 1] }; }
      else if (op === 0x03) { let a = 0; for (let k = 3; k >= 0; k--) a = a * 256 + e[i + k]; i += 4; st.push(a & 0xffff); cur = { addr: a & 0xffff }; }
      else if (op >= 0x30 && op <= 0x4f) { st.push(op - 0x30); cur = { val: op - 0x30 }; }
      else if (op === 0x08) { st.push(e[i++]); cur = { val: st[st.length - 1] }; }
      else if (op === 0x0a) { const v = e[i] | e[i + 1] << 8; i += 2; st.push(v); cur = { val: v }; }
      else if (op === 0x23) { const v = (st.pop() + uleb()); st.push(v); cur = { addr: v & 0xffff }; }
      else if (op === 0x9f) { cur = { val: st.pop() }; }
      else if (op === 0x93) { flush(uleb()); }
      else if (op === 0x06) { const a = st.pop(); st.push(d[a & 0xffff] | d[(a + 1) & 0xffff] << 8); cur = { addr: st[st.length - 1] }; }
      else throw new Error('optimized out');
    }
    if (cur) flush(size);
    if (!pieces.length) throw new Error('optimized out');
    return Uint8Array.from(pieces);
  }
  evalAddr(e, _, pc) {   // frame base expression -> number
    let i = 0, v = 0; const sleb = () => { let r = 0, s = 0, c; do { c = e[i++]; r += (c & 0x7f) * 2 ** s; s += 7; } while (c & 0x80); if (c & 0x40) r -= 2 ** s; return r; };
    const uleb = () => { let r = 0, s = 0, c; do { c = e[i++]; r += (c & 0x7f) * 2 ** s; s += 7; } while (c & 0x80); return r; };
    const op = e[i++];
    if (op === 0x92) { const r = uleb(); return this.reg16(r) + sleb(); }
    if (op >= 0x70 && op <= 0x8f) return this.reg16(op - 0x70) + sleb();
    if (op === 0x9c) { const f = this.frames()[0]; if (f && f.cfa != null) return f.cfa; }
    throw new Error('no frame base');
  }
}
