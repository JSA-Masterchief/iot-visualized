// ELF + DWARF reader for the AVR step debugger (debugger.js). No dependencies; used in the browser and from Node
// (tools/dwarf_pack.mjs makes the compact site/sim/<id>.dbg.json files that build_sim.py ships next to each .hex).
//   const info = buildDebugInfo(elfBytes, { user: ['sketch.ino'] })     // user = base names of the files the visitor can see
//   info = { v, ra, rows, funcs, globals, locals, types, cfi, files }     (plain JSON)
// Reads ELF32 little endian (avr-gcc), .debug_line (DWARF 2-4), .debug_info/.debug_abbrev/.debug_str (2-4, 32-bit),
// .debug_loc (location lists) and .debug_frame (call frame information), .symtab (function names for code without DWARF).
class R {
  constructor(b, o = 0) { this.b = b; this.o = o; this.dv = new DataView(b.buffer, b.byteOffset, b.byteLength); }
  u8() { return this.b[this.o++]; }
  s8() { const v = this.dv.getInt8(this.o); this.o += 1; return v; }
  u16() { const v = this.dv.getUint16(this.o, true); this.o += 2; return v; }
  u32() { const v = this.dv.getUint32(this.o, true); this.o += 4; return v; }
  u64() { const lo = this.u32(), hi = this.u32(); return hi * 4294967296 + lo; }
  uleb() { let r = 0, s = 0, c; do { c = this.b[this.o++]; r += (c & 0x7f) * 2 ** s; s += 7; } while (c & 0x80); return r; }
  sleb() { let r = 0, s = 0, c; do { c = this.b[this.o++]; r += (c & 0x7f) * 2 ** s; s += 7; } while (c & 0x80); if (c & 0x40) r -= 2 ** s; return r; }
  cstr() { let e = this.o; while (this.b[e]) e++; const s = new TextDecoder().decode(this.b.subarray(this.o, e)); this.o = e + 1; return s; }
  bytes(n) { const v = this.b.subarray(this.o, this.o + n); this.o += n; return v; }
  get eof() { return this.o >= this.b.length; }
}

export function parseElf(bytes) {
  const b = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  if (b[0] !== 0x7f || b[1] !== 0x45 || b[2] !== 0x4c || b[3] !== 0x46) throw new Error('not an ELF file');
  if (b[4] !== 1 || b[5] !== 1) throw new Error('only 32-bit little-endian ELF (avr-gcc) is supported');
  const dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
  const shoff = dv.getUint32(0x20, true), shentsize = dv.getUint16(0x2e, true), shnum = dv.getUint16(0x30, true), shstr = dv.getUint16(0x32, true);
  const raw = [];
  for (let i = 0; i < shnum; i++) { const o = shoff + i * shentsize; raw.push({ name: dv.getUint32(o, true), type: dv.getUint32(o + 4, true), addr: dv.getUint32(o + 12, true), off: dv.getUint32(o + 16, true), size: dv.getUint32(o + 20, true), link: dv.getUint32(o + 24, true) }); }
  const strs = raw[shstr], sections = {};
  for (const s of raw) { const r = new R(b, strs.off + s.name); s.nm = r.cstr(); s.data = s.type === 8 ? new Uint8Array(0) : b.subarray(s.off, s.off + s.size); sections[s.nm] = s; }
  const syms = [];
  if (sections['.symtab']) {
    const st = sections['.symtab'], so = raw[st.link];
    for (let o = 0; o + 16 <= st.size; o += 16) {
      const r = new R(st.data, o), nm = r.u32(), value = r.u32(), size = r.u32(), info = r.u8(); r.u8(); const shndx = r.u16();
      if (nm) syms.push({ name: new R(b, so.off + nm).cstr(), value, size, type: info & 15, bind: info >> 4, shndx });
    }
  }
  return { sections, syms };
}

// ---------- .debug_line ----------
export function parseLines(elf) {
  const sec = elf.sections['.debug_line']; if (!sec) return { rows: [], units: [] };
  const r = new R(sec.data), rows = [], units = [];
  while (!r.eof) {
    const len = r.u32(), end = r.o + len, ver = r.u16(), hlen = r.u32(), prog = r.o + hlen;
    const minInst = r.u8(); if (ver >= 4) r.u8();
    const defStmt = r.u8(), lineBase = r.s8(), lineRange = r.u8(), opBase = r.u8(), oplen = [0];
    for (let i = 1; i < opBase; i++) oplen.push(r.u8());
    const dirs = [''], files = [{ name: '', dir: 0 }];
    for (let d; (d = r.cstr()) !== '';) dirs.push(d);
    for (let f; (f = r.cstr()) !== '';) { const dir = r.uleb(); r.uleb(); r.uleb(); files.push({ name: f, dir }); }
    const path = i => { const f = files[i]; if (!f) return '?'; return f.name.startsWith('/') || !dirs[f.dir] ? f.name : dirs[f.dir].replace(/\/$/, '') + '/' + f.name; };
    units.push({ files: files.map((f, i) => path(i)) });
    r.o = prog;
    let addr = 0, file = 1, line = 1, stmt = !!defStmt;
    const emit = last => rows.push({ addr, file: path(file), line, stmt, end: !!last });
    while (r.o < end) {
      const op = r.u8();
      if (op >= opBase) { const a = op - opBase; addr += Math.floor(a / lineRange) * minInst; line += lineBase + (a % lineRange); emit(); }
      else if (op === 0) {
        const l = r.uleb(), e = r.o + l, sub = r.u8();
        if (sub === 1) { emit(true); addr = 0; file = 1; line = 1; stmt = !!defStmt; }
        else if (sub === 2) { addr = l - 1 === 2 ? r.u16() : r.u32(); }
        else if (sub === 3) { const nm = r.cstr(), dir = r.uleb(); r.uleb(); r.uleb(); files.push({ name: nm, dir }); units[units.length - 1].files.push(path(files.length - 1)); }
        r.o = e;
      } else if (op === 1) emit();
      else if (op === 2) addr += r.uleb() * minInst;
      else if (op === 3) line += r.sleb();
      else if (op === 4) file = r.uleb();
      else if (op === 6) stmt = !stmt;
      else if (op === 8) addr += Math.floor((255 - opBase) / lineRange) * minInst;
      else if (op === 9) addr += r.u16();
      else if (op === 5 || op === 12) r.uleb();
      else for (let i = 0; i < oplen[op]; i++) r.uleb();
    }
    r.o = end;
  }
  return { rows, units };
}

// ---------- .debug_info ----------
const FORM = { ADDR: 1, BLOCK2: 3, BLOCK4: 4, DATA2: 5, DATA4: 6, DATA8: 7, STRING: 8, BLOCK: 9, BLOCK1: 10, DATA1: 11, FLAG: 12, SDATA: 13, STRP: 14, UDATA: 15, REF_ADDR: 16, REF1: 17, REF2: 18, REF4: 19, REF8: 20, REF_UDATA: 21, INDIRECT: 22, SEC_OFFSET: 23, EXPRLOC: 24, FLAG_PRESENT: 25 };
const AT = { sibling: 1, location: 2, name: 3, byte_size: 0x0b, stmt_list: 0x10, low_pc: 0x11, high_pc: 0x12, const_value: 0x1c, upper_bound: 0x2f, abstract_origin: 0x31, count: 0x37, member_loc: 0x38, decl_file: 0x3a, decl_line: 0x3b, declaration: 0x3c, encoding: 0x3e, external: 0x3f, frame_base: 0x40, specification: 0x47, type: 0x49, ranges: 0x55, bit_size: 0x0d, linkage: 0x6e };
const TAG = { array: 1, class: 2, enum: 4, param: 5, inlined: 0x1d, block: 0x0b, member: 0x0d, pointer: 0x0f, ref: 0x10, cu: 0x11, struct: 0x13, subrtype: 0x15, typedef: 0x16, union: 0x17, subrange: 0x21, base: 0x24, const: 0x26, enumerator: 0x28, subprogram: 0x2e, variable: 0x34, volatile: 0x35, restrict: 0x37, namespace: 0x39 };

function parseAbbrevs(sec, off) {
  const r = new R(sec.data, off), out = new Map();
  for (;;) {
    const code = r.uleb(); if (!code) break;
    const tag = r.uleb(), kids = r.u8(), attrs = [];
    for (;;) { const at = r.uleb(), form = r.uleb(); if (!at && !form) break; attrs.push([at, form]); }
    out.set(code, { tag, kids: !!kids, attrs });
  }
  return out;
}

export function parseInfo(elf) {
  const info = elf.sections['.debug_info'], abbr = elf.sections['.debug_abbrev'], str = elf.sections['.debug_str'];
  const dies = new Map(), cus = [];
  if (!info || !abbr) return { dies, cus };
  const r = new R(info.data), abCache = new Map();
  while (!r.eof) {
    const start = r.o, len = r.u32(), end = r.o + len, ver = r.u16(), abOff = r.u32(), asz = r.u8();
    if (!abCache.has(abOff)) abCache.set(abOff, parseAbbrevs(abbr, abOff));
    const ab = abCache.get(abOff), stack = [];
    const cu = { off: start, ver, asz, die: null }; cus.push(cu);
    const val = form => {
      switch (form) {
        case FORM.ADDR: return asz === 4 ? r.u32() : asz === 2 ? r.u16() : r.u8();
        case FORM.BLOCK2: return r.bytes(r.u16());
        case FORM.BLOCK4: return r.bytes(r.u32());
        case FORM.DATA2: return r.u16(); case FORM.DATA4: return r.u32(); case FORM.DATA8: return r.u64();
        case FORM.STRING: return r.cstr();
        case FORM.BLOCK: case FORM.EXPRLOC: return r.bytes(r.uleb());
        case FORM.BLOCK1: return r.bytes(r.u8());
        case FORM.DATA1: return r.u8(); case FORM.FLAG: return r.u8();
        case FORM.SDATA: return r.sleb(); case FORM.UDATA: return r.uleb();
        case FORM.STRP: { const o = r.u32(); return str ? new R(str.data, o).cstr() : ''; }
        case FORM.REF_ADDR: return ver <= 2 ? (asz === 4 ? r.u32() : r.u16()) : r.u32();
        case FORM.REF1: return start + r.u8(); case FORM.REF2: return start + r.u16(); case FORM.REF4: return start + r.u32(); case FORM.REF8: return start + r.u64();
        case FORM.REF_UDATA: return start + r.uleb();
        case FORM.SEC_OFFSET: return r.u32();
        case FORM.FLAG_PRESENT: return 1;
        case FORM.INDIRECT: return val(r.uleb());
        default: throw new Error('unsupported DWARF form 0x' + form.toString(16));
      }
    };
    const refForms = new Set([FORM.REF_ADDR, FORM.REF1, FORM.REF2, FORM.REF4, FORM.REF8, FORM.REF_UDATA]);
    while (r.o < end) {
      const off = r.o, code = r.uleb();
      if (!code) { stack.pop(); continue; }
      const a = ab.get(code); if (!a) throw new Error('bad abbrev ' + code);
      const die = { off, tag: a.tag, at: {}, kids: [], parent: stack[stack.length - 1] || null, cu };
      for (const [at, form] of a.attrs) {
        const v = val(form);
        die.at[at] = v;
        if (at === AT.high_pc && form !== FORM.ADDR) die.highRel = true;
        if (refForms.has(form) && ver <= 2 && form === FORM.REF_ADDR) die.at[at] = v;
      }
      if (die.highRel && die.at[AT.low_pc] !== undefined) die.at[AT.high_pc] = die.at[AT.low_pc] + die.at[AT.high_pc];
      dies.set(off, die);
      if (die.parent) die.parent.kids.push(die); else cu.die = die;
      if (a.kids) stack.push(die);
    }
    r.o = end;
  }
  return { dies, cus };
}

// ---------- .debug_frame ----------
export function parseFrames(elf) {
  const sec = elf.sections['.debug_frame']; if (!sec) return { fdes: [], ra: 2 };
  const r = new R(sec.data), cies = new Map(), fdes = []; let ra = 0;
  while (!r.eof) {
    const off = r.o, len = r.u32(); if (!len) break; const end = r.o + len, id = r.u32();
    if (id === 0xffffffff) {
      const ver = r.u8(), aug = r.cstr(); if (ver >= 4) { r.u8(); r.u8(); }
      const ca = r.uleb(), da = r.sleb(); if (ver === 1) r.u8(); else r.uleb();
      cies.set(off, { ca, da, aug, init: sec.data.subarray(r.o, end) });
    } else {
      const cie = cies.get(id); if (!cie) { r.o = end; continue; }
      const low = r.u32(), range = r.u32();
      fdes.push({ low, high: low + range, cie, prog: sec.data.subarray(r.o, end) });
    }
    r.o = end;
  }
  // run a CFA program: returns [[pc, cfaReg, cfaOfs, saved28, saved29], ...]
  const run = (prog, cie, st, pcStart, collect) => {
    const p = new R(prog); let pc = pcStart; const stack = [];
    const push = () => collect && collect.push([pc, st.reg, st.ofs, st.s28, st.s29]);
    const adv = n => { push(); pc += n * cie.ca; };
    while (!p.eof) {
      const op = p.u8(), hi = op & 0xc0, lo = op & 0x3f;
      if (hi === 0x40) adv(lo);
      else if (hi === 0x80) { const o = p.uleb() * cie.da; if (lo === 28) st.s28 = o; if (lo === 29) st.s29 = o; }
      else if (hi === 0xc0) { if (lo === 28) st.s28 = null; if (lo === 29) st.s29 = null; }
      else switch (op) {
        case 0x00: break;
        case 0x01: push(); pc = p.u32(); break;
        case 0x02: adv(p.u8()); break; case 0x03: adv(p.u16()); break; case 0x04: adv(p.u32()); break;
        case 0x05: { const rg = p.uleb(), o = p.uleb() * cie.da; if (rg === 28) st.s28 = o; if (rg === 29) st.s29 = o; break; }
        case 0x06: { const rg = p.uleb(); if (rg === 28) st.s28 = null; if (rg === 29) st.s29 = null; break; }
        case 0x07: case 0x08: p.uleb(); break;
        case 0x09: p.uleb(); p.uleb(); break;
        case 0x0a: stack.push({ ...st }); break;
        case 0x0b: Object.assign(st, stack.pop()); break;
        case 0x0c: st.reg = p.uleb(); st.ofs = p.uleb(); break;
        case 0x0d: st.reg = p.uleb(); break;
        case 0x0e: st.ofs = p.uleb(); break;
        case 0x0f: p.bytes(p.uleb()); st.reg = -1; break;
        case 0x10: p.uleb(); p.bytes(p.uleb()); break;
        case 0x11: { const rg = p.uleb(), o = p.sleb() * cie.da; if (rg === 28) st.s28 = o; if (rg === 29) st.s29 = o; break; }
        case 0x12: st.reg = p.uleb(); st.ofs = p.sleb() * cie.da; break;
        case 0x13: st.ofs = p.sleb() * cie.da; break;
        case 0x2e: p.uleb(); break;
        default: return;
      }
    }
    if (collect) collect.push([pc, st.reg, st.ofs, st.s28, st.s29]);
  };
  const out = [];
  for (const f of fdes) {
    const st = { reg: 32, ofs: 0, s28: null, s29: null };
    run(f.cie.init, f.cie, st, f.low, null); if (!ra) ra = st.ofs;
    const init = { ...st };
    out.push([f.low, f.high, normalize(f.cie, f.prog, run, init)]);
  }
  return { fdes: out, ra: ra || 2 };
}
// state in force from each pc: replay the program and record the state AFTER every advance
function normalize(cie, prog, run, init) {
  const rows = [], st = { ...init }; let pcs = null;
  const p = new R(prog); let pc = 0; const stack = [];
  // re-implemented tiny interpreter that records [offsetFromStart, reg, ofs, s28, s29] whenever the state changes
  const note = () => { const last = rows[rows.length - 1]; const row = [pc, st.reg, st.ofs, st.s28, st.s29]; if (last && last[0] === pc) rows[rows.length - 1] = row; else rows.push(row); };
  note();
  while (!p.eof) {
    const op = p.u8(), hi = op & 0xc0, lo = op & 0x3f;
    const set = (rg, o) => { if (rg === 28) st.s28 = o; if (rg === 29) st.s29 = o; };
    if (hi === 0x40) pc += lo * cie.ca;
    else if (hi === 0x80) { set(lo, p.uleb() * cie.da); note(); }
    else if (hi === 0xc0) { set(lo, null); note(); }
    else switch (op) {
      case 0x00: break;
      case 0x02: pc += p.u8() * cie.ca; break; case 0x03: pc += p.u16() * cie.ca; break; case 0x04: pc += p.u32() * cie.ca; break;
      case 0x05: { const rg = p.uleb(); set(rg, p.uleb() * cie.da); note(); break; }
      case 0x06: set(p.uleb(), null); note(); break;
      case 0x07: case 0x08: p.uleb(); break;
      case 0x09: p.uleb(); p.uleb(); break;
      case 0x0a: stack.push({ ...st }); break;
      case 0x0b: Object.assign(st, stack.pop()); note(); break;
      case 0x0c: st.reg = p.uleb(); st.ofs = p.uleb(); note(); break;
      case 0x0d: st.reg = p.uleb(); note(); break;
      case 0x0e: st.ofs = p.uleb(); note(); break;
      case 0x0f: p.bytes(p.uleb()); st.reg = -1; note(); break;
      case 0x10: p.uleb(); p.bytes(p.uleb()); break;
      case 0x11: { const rg = p.uleb(); set(rg, p.sleb() * cie.da); note(); break; }
      case 0x12: st.reg = p.uleb(); st.ofs = p.sleb() * cie.da; note(); break;
      case 0x13: st.ofs = p.sleb() * cie.da; note(); break;
      case 0x2e: p.uleb(); break;
      default: p.o = prog.length;
    }
  }
  return rows;   // pcs are offsets from the function start
}

// ---------- types ----------
function makeTypes(dies) {
  const list = [], memo = new Map();
  const nameOf = d => d && (d.at[AT.name] ?? (d.at[AT.abstract_origin] !== undefined ? nameOf(dies.get(d.at[AT.abstract_origin])) : d.at[AT.specification] !== undefined ? nameOf(dies.get(d.at[AT.specification])) : undefined));
  const typeOf = d => { const t = d.at[AT.type]; return t === undefined ? null : dies.get(t) || null; };
  function idx(die) {
    if (!die) return -1;
    if (memo.has(die.off)) return memo.get(die.off);
    const t = {}, i = list.length; list.push(t); memo.set(die.off, i);
    const fill = o => { for (const k of Object.keys(t)) delete t[k]; Object.assign(t, o); };
    switch (die.tag) {
      case TAG.base: {
        const enc = die.at[AT.encoding], sz = die.at[AT.byte_size], n = die.at[AT.name];
        fill(enc === 4 ? { k: 'f', n, sz } : enc === 2 ? { k: 'b', n, sz } : enc === 6 || enc === 8 ? { k: 'c', n, sz, s: enc === 6 ? 1 : 0 } : { k: 'i', n, sz, s: enc === 5 ? 1 : 0 });
        break;
      }
      case TAG.typedef: { const u = list[idx(typeOf(die))] || { k: 'v', n: 'void' }; fill({ ...u, n: die.at[AT.name] }); break; }
      case TAG.const: case TAG.volatile: case TAG.restrict: { const ti = idx(typeOf(die)); if (ti < 0) fill({ k: 'v', n: 'void' }); else { const u = list[ti]; fill({ ...u }); } break; }
      case TAG.pointer: case TAG.ref: { const to = typeOf(die); const sz = die.at[AT.byte_size] || 2; fill({ k: 'p', to: idx(to), sz, ref: die.tag === TAG.ref ? 1 : 0 }); break; }
      case TAG.array: {
        const subs = die.kids.filter(k => k.tag === TAG.subrange), el = idx(typeOf(die));
        const dims = subs.map(s => s.at[AT.count] ?? (s.at[AT.upper_bound] !== undefined ? s.at[AT.upper_bound] + 1 : 0));
        let cur = el;
        for (let k = dims.length - 1; k >= 1; k--) { list.push({ k: 'a', of: cur, n: dims[k] }); cur = list.length - 1; }
        fill({ k: 'a', of: cur, n: dims[0] ?? 0 });
        break;
      }
      case TAG.struct: case TAG.class: case TAG.union: {
        const f = [];
        for (const m of die.kids) if (m.tag === TAG.member && m.at[AT.name] !== undefined) {
          let off = m.at[AT.member_loc]; if (off && off.length !== undefined) off = off.length > 1 && off[0] === 0x23 ? new R(off, 1).uleb() : 0;
          f.push([m.at[AT.name], off || 0, idx(typeOf(m))]);
        }
        fill({ k: 's', n: die.at[AT.name] || (die.tag === TAG.union ? '(union)' : '(struct)'), sz: die.at[AT.byte_size] || 0, f });
        break;
      }
      case TAG.enum: fill({ k: 'e', n: die.at[AT.name] || '(enum)', sz: die.at[AT.byte_size] || 2, e: die.kids.filter(k => k.tag === TAG.enumerator).map(k => [k.at[AT.name], k.at[AT.const_value]]) }); break;
      default: fill({ k: 'v', n: 'void' });
    }
    return i;
  }
  return { list, idx, typeOf, nameOf };
}

// ---------- the compact info the debugger uses ----------
export function buildDebugInfo(bytes, opts = {}) {
  const elf = parseElf(bytes), { rows: raw } = parseLines(elf);
  const userNames = new Set((opts.user || []).map(s => s.split(/[\\/]/).pop()));
  const isUser = p => userNames.has(String(p).split(/[\\/]/).pop());
  // line rows: sorted by address, consecutive non-user rows collapsed into one "not user code" marker (file -1)
  const files = []; const fileIdx = new Map();
  const fi = p => { const b = String(p).split(/[\\/]/).pop(); if (!fileIdx.has(b)) { fileIdx.set(b, files.length); files.push(b); } return fileIdx.get(b); };
  const seq = raw.map((r, i) => ({ ...r, i })).sort((a, b) => a.addr - b.addr || a.i - b.i);
  const rows = [];
  for (const r of seq) {
    const e = r.end || !isUser(r.file) ? [r.addr, -1, 0, 0] : [r.addr, fi(r.file), r.line, r.stmt ? 1 : 0];
    const last = rows[rows.length - 1];
    if (last && last[0] === e[0]) rows[rows.length - 1] = e;
    else if (last && last[1] === -1 && e[1] === -1) continue;
    else if (last && last[1] === e[1] && last[2] === e[2] && last[3] === e[3]) continue;
    else rows.push(e);
  }
  const { dies, cus } = parseInfo(elf), T = makeTypes(dies);
  const A = AT;
  const userDie = d => {   // declared in one of the visitor's files
    const cu = d.cu.die, stmt = cu && cu.at[A.stmt_list];
    let df = d.at[A.decl_file]; if (df === undefined && d.at[A.specification] !== undefined) { const s = dies.get(d.at[A.specification]); df = s && s.at[A.decl_file]; }
    if (df === undefined || stmt === undefined) return false;
    return isUser(unitFiles(stmt)[df] || '');
  };
  const lineUnits = (() => { const sec = elf.sections['.debug_line']; const m = new Map(); if (!sec) return m; const { units } = parseLines(elf); const r = new R(sec.data); let i = 0; while (!r.eof) { const o = r.o, len = r.u32(); m.set(o, units[i++]); r.o += len; } return m; })();
  const unitFiles = off => (lineUnits.get(off) || { files: [] }).files;
  const scopeName = d => { const parts = []; for (let p = d.parent; p && p.tag !== TAG.cu; p = p.parent) if (p.tag === TAG.namespace || p.tag === TAG.class || p.tag === TAG.struct) { const n = p.at[A.name]; if (n) parts.unshift(n); } return parts; };
  const qualName = d => { let o = d; while (o && o.at[A.name] === undefined) o = dies.get(o.at[A.abstract_origin] ?? o.at[A.specification]) || null; if (!o) return null; return [...scopeName(o), o.at[A.name]].join('::'); };
  // functions
  const funcs = [];
  for (const d of dies.values()) {
    if (d.tag !== TAG.subprogram || d.at[A.low_pc] === undefined || d.at[A.high_pc] === undefined) continue;
    const nm = qualName(d); if (!nm) continue;
    funcs.push([d.at[A.low_pc], d.at[A.high_pc], nm, userDie(d) ? 1 : 0]);
  }
  for (const s of elf.syms) if (s.type === 2 && s.size && !funcs.some(f => f[0] === s.value)) funcs.push([s.value, s.value + s.size, s.name, 0]);
  funcs.sort((a, b) => a[0] - b[0]);
  // inlined calls (-Os inlines setup() / loop() into main and small helpers into their callers): [low, high, name, user, callLine]
  const inl = [];
  const rangesOfDie = d => {
    if (d.at[A.low_pc] !== undefined && d.at[A.high_pc] !== undefined) return [[d.at[A.low_pc], d.at[A.high_pc]]];
    if (d.at[A.ranges] !== undefined && elf.sections['.debug_ranges']) {
      const r = new R(elf.sections['.debug_ranges'].data, d.at[A.ranges]), out = []; let base = d.cu.die && d.cu.die.at[A.low_pc] || 0;
      for (;;) { const a = r.u32(), b = r.u32(); if (!a && !b) break; if (a === 0xffffffff) { base = b; continue; } out.push([base + a, base + b]); }
      return out;
    }
    return [];
  };
  for (const d of dies.values()) {
    if (d.tag !== TAG.inlined) continue;
    const o = dies.get(d.at[A.abstract_origin]); const nm = o && qualName(o); if (!nm) continue;
    for (const [lo, hi] of rangesOfDie(d)) inl.push([lo, hi, nm, userDie(o) ? 1 : 0, d.at[0x59] || 0]);
  }
  inl.sort((a, b) => a[0] - b[0]);
  // globals and static locals (a fixed address in data memory)
  const globals = [];
  const addrOf = d => { const l = d.at[A.location]; if (!l || !l.length || l[0] !== 0x03) return null; return new R(l, 1).u32() & 0xffff; };
  const wantVar = d => d.tag === TAG.variable && userDie(d) && !d.at[A.declaration];
  const fnOf = d => { for (let p = d.parent; p; p = p.parent) if (p.tag === TAG.subprogram) return qualName(p); return null; };
  for (const d of dies.values()) {
    if (!wantVar(d)) continue;
    let a = addrOf(d); if (a == null || a < 0x100) continue;
    const nm = qualName(d) || (d.at[A.specification] !== undefined ? qualName(dies.get(d.at[A.specification])) : null); if (!nm) continue;
    const spec = d.at[A.specification] !== undefined ? dies.get(d.at[A.specification]) : d;
    globals.push({ n: nm, a, t: T.idx(T.typeOf(d) || T.typeOf(spec)), f: fnOf(d) });
  }
  // locals: variables and parameters of the visitor's functions, with the pc range they are in scope and a location (expression or list)
  const locals = [];
  const locSec = elf.sections['.debug_loc'];
  const cuBase = d => d.cu.die && d.cu.die.at[A.low_pc] !== undefined ? d.cu.die.at[A.low_pc] : 0;
  const rangesOf = d => {
    if (d.at[A.low_pc] !== undefined && d.at[A.high_pc] !== undefined) return [[d.at[A.low_pc], d.at[A.high_pc]]];
    if (d.at[A.ranges] !== undefined && elf.sections['.debug_ranges']) {
      const r = new R(elf.sections['.debug_ranges'].data, d.at[A.ranges]), out = []; let base = cuBase(d);
      for (;;) { const a = r.u32(), b = r.u32(); if (!a && !b) break; if (a === 0xffffffff) { base = b; continue; } out.push([base + a, base + b]); }
      return out;
    }
    return null;
  };
  const locOf = (d, scope) => {
    const l = d.at[A.location]; if (l === undefined) return null;
    if (l.length !== undefined) return { e: Array.from(l) };
    if (!locSec) return null;   // a location list (sec_offset / data4 offset into .debug_loc)
    const r = new R(locSec.data, l), out = []; let base = cuBase(d);
    for (;;) { const a = r.u32(), b = r.u32(); if (!a && !b) break; if (a === 0xffffffff) { base = b; continue; } const n = r.u16(); out.push([base + a, base + b, Array.from(r.bytes(n))]); }
    return { l: out };
  };
  const walk = (d, ranges, fn, fb) => {
    for (const k of d.kids) {
      if (k.tag === TAG.variable || k.tag === TAG.param) {
        const o = k.at[A.abstract_origin] !== undefined ? dies.get(k.at[A.abstract_origin]) : k; if (!o || o.at[A.name] === undefined) continue;
        if (addrOf(k) != null) continue;
        if (!userDie(o)) continue;
        const loc = locOf(k); if (!loc) continue;
        locals.push({ n: o.at[A.name], t: T.idx(T.typeOf(o)), r: ranges, f: fn, p: k.tag === TAG.param || o.tag === TAG.param ? 1 : 0, fb: fb && fb.length ? Array.from(fb) : null, ...loc });
      } else if (k.tag === TAG.block) walk(k, rangesOf(k) || ranges, fn, fb);
      else if (k.tag === TAG.inlined) walk(k, rangesOf(k) || ranges, qualName(k) || fn, fb);
    }
  };
  for (const d of dies.values()) {
    if (d.tag !== TAG.subprogram || !d.at[A.low_pc]) continue;
    walk(d, rangesOf(d), qualName(d), d.at[A.frame_base]);
  }
  // the inlined calls of user functions are scopes too: their variables hang under the inlined_subroutine DIE (handled by walk above)
  const fr = parseFrames(elf);
  const types = T.list;
  return { v: 1, ra: fr.ra, files, rows, funcs, inl, globals, locals, types, cfi: fr.fdes };
}
