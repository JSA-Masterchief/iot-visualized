// Debug mode for the code panel (code-panel.js): breakpoints in the line-number gutter, Continue / Pause / Step over / Step into / Step out,
// the current line highlighted in the editor, and panes for variables, registers + SREG and the call stack. The engine is debugger.js
// (runs inside the avr8js loop); the line table comes from dwarf.js (parsed from the ELF the in-browser compiler returns) or from
// site/sim/<id>.dbg.json for the precompiled project firmware.
//   const dbg = mountDebug({ panel, getSim: () => sim, user: ['sketch.ino'], originalInfo: () => Promise<info|null> })
//   dbg.built(compileResult, codeText)   after a Compile & run (the panel calls it)      dbg.original()   after "Reset to original"
const CSS = `
.dbgbox{display:none;gap:10px;margin:10px 0 0}
.dbgbox.on{display:grid}
.dbgbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.dbgbar button{font:500 12px/1 var(--mono);letter-spacing:.03em;color:var(--ink2);background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:8px 12px;cursor:pointer}
.dbgbar button:hover:not(:disabled){border-color:var(--brass);color:var(--brass2)}.dbgbar button:disabled{opacity:.45;cursor:default}
.dbgbar button kbd{font:inherit;color:var(--ink3);margin-left:6px}
.dbgbar .dstat{font:12px/1.4 var(--mono);color:var(--ink2);margin-left:6px}.dbgbar .dstat.hit{color:#e0a85a}.dbgbar .dstat.warn{color:var(--warn,#d9a21b)}
.dbgpanes{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px}
.dbgpane{border:1px solid var(--line);border-radius:10px;background:#0a0a0c;padding:8px 10px;font:12px/1.5 var(--mono);color:var(--ink2);min-width:0;max-height:260px;overflow:auto}
.dbgpane h4{margin:0 0 4px;font:500 11px/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--brass2)}
.dbgpane .none{color:var(--ink3)}
.dbgpane table{border-collapse:collapse;width:100%}.dbgpane td{padding:1px 6px 1px 0;vertical-align:top;word-break:break-word}
.dbgpane td.t{color:var(--ink3)}.dbgpane td.v{color:#b9e3c6}.dbgpane tr.chg td.v{color:#f0d98a;background:rgba(224,168,90,.14)}
.dbgpane .sub{margin:0 0 0 12px}.dbgpane details>summary{cursor:pointer;list-style:none}.dbgpane details>summary::before{content:"+ ";color:var(--brass)}.dbgpane details[open]>summary::before{content:"- "}
.dbgregs{display:grid;grid-template-columns:repeat(4,1fr);gap:0 8px}.dbgregs span b{color:var(--ink3);font-weight:400;margin-right:4px}
.dbgflags{display:flex;gap:4px;margin:4px 0}.dbgflags i{font-style:normal;padding:0 6px;border-radius:4px;border:1px solid var(--line2);color:var(--ink3)}.dbgflags i.on{background:var(--brass);border-color:var(--brass);color:var(--bg)}
.dbgstack div{padding:2px 4px;border-radius:5px;cursor:pointer}.dbgstack div:hover{background:var(--panel2)}.dbgstack div.virt{color:var(--ink3)}.dbgstack div b{color:var(--brass2);font-weight:500}
.dbgnote{font:12px/1.4 var(--mono);color:var(--ink3);margin:0}
`;
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };
const hex = (n, w = 2) => n.toString(16).toUpperCase().padStart(w, '0');

export function mountDebug({ panel, getSim, user = [], originalInfo, name = 'sketch.ino' }) {
  if (!document.getElementById('dbgcss')) { const s = document.createElement('style'); s.id = 'dbgcss'; s.textContent = CSS; document.head.appendChild(s); }
  const state = { enabled: false, info: null, source: null, origTried: false, err: '' };
  const bps = new Set(); let timer = null, Dbg = null, lastPaused = null, prev = new Map(); const open = new Set();
  const toggle = h('button', { type: 'button', 'aria-pressed': 'false', title: 'Breakpoints and stepping through your code' }, 'Debug');
  panel.row.append(toggle);
  const btn = (label, key, fn) => h('button', { type: 'button', onclick: fn }, label, h('kbd', {}, key));
  const bCont = btn('Continue', 'F5', () => act('run')), bPause = btn('Pause', '', () => pauseNow()), bOver = btn('Step over', 'F10', () => act('over')),
    bInto = btn('Step into', 'F11', () => act('into')), bOut = btn('Step out', '⇧F11', () => act('out'));
  const stat = h('span', { class: 'dstat', role: 'status', 'aria-live': 'polite' });
  const note = h('p', { class: 'dbgnote' });
  const pVars = h('div', { class: 'dbgpane' }), pRegs = h('div', { class: 'dbgpane' }), pStack = h('div', { class: 'dbgpane' });
  const box = h('div', { class: 'dbgbox' }, h('div', { class: 'dbgbar' }, bCont, bPause, bOver, bInto, bOut, stat), note, h('div', { class: 'dbgpanes' }, pVars, pRegs, pStack));
  panel.el.querySelector('.ced') ? panel.el.querySelector('.ced').after(box) : panel.row.before(box);
  const ed = () => panel.editor;
  const sim = () => { try { return getSim(); } catch { return null; } };
  const dbgOf = () => { const s = sim(); return s && s.dbg && s.dbg.sim === s ? s.dbg : null; };

  async function loadEngine() { if (!Dbg) Dbg = (await import('./debugger.js')).AvrDebugger; }
  async function ensureInfo() {
    if (state.info || state.origTried || !originalInfo) return;
    state.origTried = true;
    try {
      state.info = await originalInfo(); state.source = panel.getCode();
      // the line table belongs to the exact file that was compiled: if the page shows an older copy of it and the visitor has not edited, show that file
      if (state.info && state.info.src && state.info.src !== panel.getCode()) {
        if (panel.getCode() === panel.original) { panel.setOriginal(state.info.src); state.source = state.info.src; } else state.source = state.info.src;
      }
    } catch (e) { console.warn('no debug info', e); }
  }
  function attach() {
    const s = sim(); if (!state.enabled || !s || !s.mcu || !s.mcu.cpu) return null;
    if (!s.dbg || s.dbg.sim !== s) { s.dbg = new Dbg(s); s.dbg.onStop = () => refresh(true); s.dbg.onReset = () => { lastPaused = null; refresh(true); }; }
    const d = s.dbg; if (d.info !== state.info) d.setInfo(state.info);
    pushBreakpoints(d); return d;
  }
  function pushBreakpoints(d) {
    if (!d.info) { d.bpLines = new Map([...bps].map(l => [l, l])); d.bpAddr = new Set(); } else d.setBreakpoints([...bps]);
    const m = new Map(); for (const l of bps) m.set(l, d.info ? d.bpLines.get(l) !== null : true); ed().setBreakpoints(m);
  }
  function toggleLine(n) {
    const d = dbgOf(); let line = n;
    if (d && d.info) { let a = n; const max = Math.max(...d.info.rows.map(r => r[2])); while (a <= max && !d.hasCode(a)) a++; if (a > max) { say('Line ' + n + ' has no code to stop at.', 'warn'); return; } line = a; }
    bps.has(line) ? bps.delete(line) : bps.add(line);
    const dd = dbgOf(); if (dd) pushBreakpoints(dd); else ed().setBreakpoints(new Map([...bps].map(l => [l, true])));
    say(bps.size ? `${bps.size} breakpoint${bps.size > 1 ? 's' : ''}. Continue runs until one is hit.` : 'No breakpoints.', '');
  }
  const say = (t, cls = '') => { stat.textContent = t; stat.className = 'dstat ' + cls; };

  async function setEnabled(on) {
    state.enabled = on; window.iotDebugActive = on; toggle.setAttribute('aria-pressed', String(on)); box.classList.toggle('on', on);
    panel.open && panel.open();
    if (on) {
      await loadEngine(); await ensureInfo();
      ed().onGutter(toggleLine); wireKeys();
      attach(); refresh(true); timer = setInterval(poll, 200);
      if (!state.info) say(sim() ? 'This build has no line table (only the in-browser compiler and the project firmware have one). Compile & run to get one.' : 'Compile & run first: the debugger works on the running program.', 'warn');
    } else {
      clearInterval(timer); timer = null; ed().onGutter(null); ed().setCurrent(null); ed().setBreakpoints(new Map());
      const d = dbgOf(), s = sim(); const wasStopped = d && d.stopped;
      if (d) d.dispose(); if (s && wasStopped) s.start();
      say(''); note.textContent = '';
    }
  }
  toggle.onclick = () => setEnabled(!state.enabled);
  let keysWired = false;
  function wireKeys() {
    if (keysWired) return; keysWired = true;
    ed().textarea.addEventListener('keydown', e => {
      if (!state.enabled) return;
      const k = e.key;
      if (k === 'F9') { e.preventDefault(); toggleLine(ed().cursorLine); }
      else if (k === 'F5') { e.preventDefault(); act('run'); }
      else if (k === 'F10') { e.preventDefault(); act('over'); }
      else if (k === 'F11') { e.preventDefault(); act(e.shiftKey ? 'out' : 'into'); }
    });
  }
  function act(kind) {
    const d = attach(), s = sim(); if (!d || !s) { say('Compile & run first.', 'warn'); return; }
    if (!d.info) { say('No line table for this build.', 'warn'); return; }
    if (s.running && kind !== 'run') return;                 // steps start from a pause
    if (kind === 'run' && s.running) return;
    ed().setCurrent(null); say(kind === 'run' ? 'Running. It stops at the next breakpoint.' : 'Stepping...', '');
    d.resume(kind); refresh(true);
  }
  function pauseNow() { const s = sim(); if (s && s.running) { s.pause(); refresh(true); } }

  // ---- panes
  function valueRows(list, base) {
    const rows = h('table'), add = (e, path, depth) => {
      const p = base + '/' + path, changed = prev.has(p) && prev.get(p) !== e.text; prev.set(p, e.text);
      if (e.kids && e.kids.length) {
        const det = h('details', { 'data-p': p }); if (open.has(p)) det.open = true;
        det.addEventListener('toggle', () => { det.open ? open.add(p) : open.delete(p); });
        det.append(h('summary', {}, h('span', {}, e.name), h('span', { class: 't' }, ' ' + e.type + ' = '), h('span', { class: 'v' }, e.text)));
        const t = h('div', { class: 'sub' }); for (const k of e.kids) t.append(...rowOf(k, path + '.' + k.name)); if (e.more) t.append(h('div', { class: 'none' }, '...'));
        det.append(t); return [det];
      }
      return [h('div', { class: changed ? 'chg' : '' }, h('span', {}, e.name), h('span', { class: 't' }, ' ' + e.type + ' = '), h('span', { class: 'v', style: changed ? 'color:#f0d98a;background:rgba(224,168,90,.14)' : '' }, e.text))];
    };
    const rowOf = (e, path) => add(e, path, 0);
    return list.flatMap(e => rowOf(e, e.name));
  }
  function paintVars(d, paused) {
    const frag = [h('h4', {}, 'Variables')];
    let g = []; try { g = d.globals(); } catch (e) { console.warn(e); }
    if (g.length) frag.push(h('div', { class: 'none' }, 'Globals'), ...valueRows(g, 'g')); else frag.push(h('div', { class: 'none' }, 'No global variables in your code.'));
    if (paused) {
      let l = []; try { l = d.locals(); } catch (e) { console.warn(e); }
      frag.push(h('div', { class: 'none', style: 'margin-top:6px' }, 'Locals' + (l.length ? '' : ': none in scope here, or kept only in registers')), ...valueRows(l, 'l'));
    } else frag.push(h('div', { class: 'none', style: 'margin-top:6px' }, 'Locals show while paused.'));
    pVars.replaceChildren(...frag);
  }
  function paintRegs(d) {
    const r = d.registers();
    pRegs.replaceChildren(h('h4', {}, 'Registers'),
      h('div', { class: 'dbgregs' }, ...r.r.map((v, i) => h('span', {}, h('b', {}, 'r' + i), hex(v)))),
      h('div', {}, h('b', { style: 'color:var(--ink3);font-weight:400' }, 'PC '), '0x' + hex(r.pc, 4), '   ', h('b', { style: 'color:var(--ink3);font-weight:400' }, 'SP '), '0x' + hex(r.sp, 4)),
      h('div', {}, 'X 0x' + hex(r.x, 4) + '  Y 0x' + hex(r.y, 4) + '  Z 0x' + hex(r.z, 4)),
      h('div', { class: 'dbgflags', title: 'SREG status register' }, ...r.flags.map(([c, v]) => h('i', { class: v ? 'on' : '' }, c)), h('span', { style: 'margin-left:6px' }, 'SREG 0x' + hex(r.sreg))),
      h('div', { class: 'none' }, `${r.cycles} cycles`));
  }
  let frames = [];
  function paintStack(d, paused) {
    if (!paused) { pStack.replaceChildren(h('h4', {}, 'Call stack'), h('div', { class: 'none' }, 'Running. Pause or hit a breakpoint to see it.')); return; }
    frames = d.frames();
    pStack.replaceChildren(h('h4', {}, 'Call stack'), h('div', { class: 'dbgstack' }, ...frames.map((f, i) => {
      const e = h('div', { class: f.user ? '' : 'virt' }, h('b', {}, f.name + '()'), f.line ? ' line ' + f.line : f.user ? '' : ' (library code)');
      if (f.line) e.onclick = () => ed().setCurrent(f.line);
      return e;
    })), h('div', { class: 'none' }, 'Inlined functions are listed as their own frames; a frame whose code the compiler merged shows as library code.'));
  }

  function refresh(force) {
    const d = dbgOf(), s = sim(); if (!state.enabled || !s) return;
    if (!d) { attach(); return; }
    const paused = !s.running;
    if (!d.info) { pVars.replaceChildren(h('h4', {}, 'Variables'), h('div', { class: 'none' }, 'No line table: Compile & run your sketch in this browser to get one.')); return; }
    paintVars(d, paused);
    if (paused) {
      paintRegs(d); paintStack(d, true);
      const top = frames[0], where = d.lineAt(d.cpu.pc * 2);
      ed().setCurrent(where ? where.line : null);
      if (where) say(d.stopped && d.stopped.reason === 'breakpoint' ? `Breakpoint hit at line ${where.line} in ${top ? top.name + '()' : '?'}` : `Paused at line ${where.line} in ${top ? top.name + '()' : '?'}`, 'hit');
      else say(`Paused in ${top ? top.name + '()' : 'library code'} (not your code). Step out or Continue.`, 'warn');
    } else {
      ed().setCurrent(null);
      if (force || lastPaused !== false) { pRegs.replaceChildren(h('h4', {}, 'Registers'), h('div', { class: 'none' }, 'Running. Pause to read them.')); paintStack(d, false); }
      if (!stat.className.includes('warn') || force) say(bps.size ? `Running. ${bps.size} breakpoint${bps.size > 1 ? 's' : ''} set.` : 'Running. Click a line number to set a breakpoint.', '');
    }
    lastPaused = paused;
    for (const b of [bOver, bInto, bOut]) b.disabled = !paused;
    bCont.disabled = !paused; bPause.disabled = paused;
    const mismatch = state.source != null && panel.getCode() !== state.source;
    note.textContent = mismatch ? 'The editor text differs from the program that is running, so line numbers can be off. Compile & run to update it.' : '';
  }
  function poll() {
    const s = sim(); if (!s) return;
    const d = dbgOf(); if (!d) { attach(); return; }
    if (!s.running !== lastPaused) refresh(true);          // paused or resumed from outside (the simulator's own Pause / Play)
    else if (s.running) { try { paintVars(d, false); } catch { /* ignore */ } }
  }

  return {
    get enabled() { return state.enabled; },
    toggle: setEnabled,
    // called by the code panel after a Compile & run: r.elf is the linked ELF of what now runs
    async built(r, code) {
      state.origTried = true; state.source = code; state.info = null; prev = new Map();
      if (r && r.elf) {
        try { const { buildDebugInfo } = await import('./dwarf.js'); state.info = buildDebugInfo(r.elf, { user: [name, ...user] }); } catch (e) { console.error('debug info failed', e); state.err = e.message; }
      }
      if (state.enabled) { await loadEngine(); attach(); refresh(true); if (!state.info) say('This build has no line table.', 'warn'); }
    },
    async original() {
      state.info = null; state.origTried = false; prev = new Map(); await ensureInfo();
      if (state.enabled) { attach(); refresh(true); }
    },
    simChanged() { if (state.enabled) { attach(); refresh(true); } },
    setBreakpoints(lines) { bps.clear(); for (const l of lines) bps.add(l); const d = dbgOf(); if (d) pushBreakpoints(d); },
  };
}
