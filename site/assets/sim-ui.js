// The "Simulate" panel under a 3D wiring view: start / pause / reset, speed, sliders for sensors, serial monitor, sound.
//   attachSim({ api, build, base, pid, el })   api = what mountWiring() returned, build = the page's wiring build, el = the 3D view's container
// The Circuit Builder can use the same two calls it sees here: createSim() from sim.js, then bindSim3D() from sim3d.js, then
// call sim.frame(dtMs) and binding.update(dtMs) once per rendered frame.
const CSS = `
.simbar{margin:12px 0 0;border:1px solid var(--line2);border-radius:14px;background:var(--panel);padding:14px 16px;display:grid;gap:12px}
.simbar .row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.simbar button,.simbar select{font:500 12px/1 var(--mono);letter-spacing:.04em;color:var(--ink2);background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:9px 14px;cursor:pointer}
.simbar button:hover:not(:disabled),.simbar select:hover{border-color:var(--brass);color:var(--brass2)}
.simbar button.primary{background:var(--brass);border-color:var(--brass);color:var(--bg)}
.simbar button.primary:hover{background:var(--brass2);color:var(--bg)}
.simbar button[aria-pressed="true"]{background:var(--brass-dim);color:var(--brass2);border-color:var(--brass)}
.simbar .stat{font:12px/1.3 var(--mono);color:var(--ink2);margin-left:auto}
.simbar .stat b{color:var(--brass2);font-weight:500}
.simbar .honest{font-size:12.5px;color:var(--ink3);margin:0}
.simbar .ctl{display:grid;grid-template-columns:minmax(120px,190px) 1fr 84px;gap:10px;align-items:center;font:12px/1.2 var(--mono);color:var(--ink2)}
.simbar .ctl input[type=range]{width:100%;accent-color:var(--brass)}
.simbar .ctl output{color:var(--brass2);text-align:right}
.simbar .ctl.actions{grid-template-columns:1fr;gap:6px}.simbar .ctl.actions button{margin:2px 4px 2px 0;padding:7px 11px}
.simbar .ctl small{grid-column:2/4;color:var(--ink3);margin-top:-6px;font-size:11px}
.simbar .serial{display:grid;gap:6px}
.simbar .serial pre{margin:0;height:130px;overflow:auto;background:#050506;border:1px solid var(--line);border-radius:10px;padding:10px 12px;font:12px/1.45 var(--mono);color:#b9e3c6;white-space:pre-wrap;word-break:break-all}
.simbar .serial .row input{flex:1;min-width:120px;font:12px var(--mono);background:var(--panel2);color:var(--ink);border:1px solid var(--line2);border-radius:999px;padding:8px 12px}
.simbar .hint{font:12px/1.4 var(--mono);color:var(--ink3)}
.simbar .warn{font:12px/1.4 var(--mono);color:var(--warn)}
`;
function css() { if (!document.getElementById('simcss')) { const s = document.createElement('style'); s.id = 'simcss'; s.textContent = CSS; document.head.appendChild(s); } }
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };

export async function attachSim({ api, build, base, pid, el }) {
  css();
  let entry = null;
  try { entry = (await (await fetch(base + 'sim/index.json')).json())[pid] || null; } catch (e) { /* no firmware built */ }
  const bar = h('div', { class: 'simbar' });
  el.appendChild(bar);
  if (!entry || !entry.file) {
    bar.append(h('p', { class: 'honest' }, entry?.why || 'This build has no compiled firmware for the in-browser simulator yet.', ' ',
      'The Wokwi export in the Simulate section below runs the same wiring and sketch there.'));
    return null;
  }
  const chip = /mega/.test(entry.fqbn) ? 'ATmega2560 (avr8js)' : /^esp32:/.test(entry.fqbn) ? 'ESP32 (esp32sim, WebAssembly)' : /rp2040/.test(entry.fqbn) ? 'RP2040 (rp2040js)' : 'ATmega328P (avr8js)';
  const names = Object.fromEntries(build.models.map(m => [m.key, m.name]));
  const start = h('button', { class: 'primary', type: 'button' }, 'Simulate this build');
  bar.append(h('div', { class: 'row' }, start, h('span', { class: 'hint' },
    `Runs the real compiled sketch (${entry.bytes ?? '?'} bytes, ${entry.fqbn}) on an emulated ${chip} in your browser.` + (entry.mcu === 'rp2040' ? ' Once it runs you can switch to MicroPython and edit the script.' : ''))));
  let sim = null, b3d = null, audio = null;

  start.onclick = async () => {
    start.disabled = true; start.textContent = 'Loading simulator...';
    try {
      const [{ createSim }, { bindSim3D }] = await Promise.all([import('./sim.js'), import('./sim3d.js')]);
      const host = await api.ready;
      sim = await createSim({
        boardKey: '@board', boardId: build.models[0].id,
        parts: build.models.filter(m => m.key !== '@board').map(m => ({ key: m.key, id: m.id })),
        wires: build.wires.map(w => ({ a: w.a, b: w.b, via: w.via })),
        firmware: { url: base + 'sim/' + entry.file, mcu: entry.mcu, fqbn: entry.fqbn },
      });
      b3d = bindSim3D(sim, host);
      window.iotSim = { sim, host, bind: b3d };   // handy in the console, and used by the browser tests
      buildPanel();
      try { const { createInstruments } = await import('./sim-instruments.js'); const inst = createInstruments({ sim, host, names }); inst.mount(instSlot); window.iotInstruments = inst.api; } catch (e) { console.error('instruments failed to load', e); }
      let last = performance.now();
      api.onFrame(() => { const now = performance.now(), dt = Math.min(now - last, 100); last = now; sim.frame(dt); b3d.update(dt); tick(); });
      sim.start(); sync();
      mountEditor(); mountPico();
    } catch (e) { console.error(e); start.disabled = false; start.textContent = 'Simulate this build'; bar.append(h('p', { class: 'warn' }, 'The simulator could not start: ' + e.message)); }
  };

  // Edit code: compile the visitor's version in the browser (compile.js) and swap the firmware under the running sim
  let codeUi = null;
  async function mountEditor() {
    if (codeUi) return;
    const src = (document.querySelector('.code pre code') || document.querySelector('.code pre'))?.textContent;
    if (!src || !(entry.mcu === 'avr')) return;
    const { mountCodePanel } = await import('./code-panel.js');
    const reload = async hex => {
      const { parseHex } = await import('./sim.js');
      sim.program = parseHex(hex, /mega/i.test(entry.fqbn) ? 0x20000 : 0x4000);
      sim.reset(); serialEl.textContent = ''; ctlBox.replaceChildren(...controls()); sim.start(); sync();
    };
    const orig = async () => { const t = await (await fetch(base + 'sim/' + entry.file)).text(); await reload(t); };
    reload.reset = orig;
    codeUi = mountCodePanel({ parent: el, fqbn: entry.fqbn, original: src.replace(/\s+$/, '') + '\n', libraries: [], name: pid.replace(/-/g, '_') + '.ino', onFirmware: Object.assign(hex => reload(hex), { reset: orig }),
      debug: { getSim: () => sim, originalInfo: async () => { const r = await fetch(base + 'sim/' + pid + '.dbg.json'); return r.ok ? r.json() : null; } } });
    window.iotCode = codeUi;
    mountBlocks(codeUi).catch(e => console.warn('blocks editor unavailable', e));
  }
  // Blocks / Code switch (AVR projects): the blocks come from this project's circuit; five projects also have a blocks version
  async function mountBlocks(panel) {
    const [{ attachBlocks }, { circuitItems }, core, ex] = await Promise.all([import('./blocks-ui.js'), import('./blocks-circuit.js'), import('./builder-core.js'), import('./blocks-examples.js')]);
    const pj = (await (await fetch(base + 'api/projects.json')).json())[pid]; if (!pj) return;
    const P = new Map();
    await Promise.all([...new Set([pj.board, ...pj.parts.map(p => p.id)])].map(async id => P.set(id, (await (await fetch(`${base}api/parts/${id}.json`)).json()).part)));
    const info = circuitItems(core.fromProject(pj), P), exState = ex.blocksFor(pid), KEY = 'iotv-blocks-' + pid;
    let saved = null; try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { /* private mode */ }
    window.iotBlocks = attachBlocks({ panel, info, state: saved, example: exState && { label: 'Blocks version of this project', state: exState },
      onState: s => { try { s ? localStorage.setItem(KEY, JSON.stringify(s)) : localStorage.removeItem(KEY); } catch { /* ignore */ } } });
  }

  // Raspberry Pi Pico pages: switch between the precompiled C++ and an editable MicroPython script (mpy-ui.js; the firmware is site/mpy/)
  async function mountPico() {
    if (entry.mcu !== 'rp2040') return;
    try {
      const { mountPicoLanguage } = await import('./mpy-ui.js'), { MPY_UF2 } = await import('./mpy.js');
      const hint = bar.querySelector('.serial .hint'), hint0 = hint && hint.textContent, refresh = () => { serialEl.textContent = ''; ctlBox.replaceChildren(...controls()); };
      window.iotPico = await mountPicoLanguage({ barParent: bar, panelParent: el, sim, uf2Url: base + 'mpy/' + MPY_UF2, exampleUrl: base + 'mpy/examples/' + pid + '.py', onSwitch: lang => {
        sim.onReset = lang === 'py' ? refresh : null;
        if (hint) hint.textContent = lang === 'py' ? "Serial monitor (MicroPython's REPL on the Pico's USB serial port)" : hint0;
        refresh(); sync();
      } });
    } catch (e) { console.error('MicroPython switch failed to load', e); }
  }

  let readout, playBtn, serialEl, ctlBox, soundBtn, unsup, instSlot;
  function sync() { playBtn.textContent = sim.running ? 'Pause' : 'Play'; }
  function buildPanel() {
    bar.replaceChildren();
    playBtn = h('button', { type: 'button', class: 'primary', onclick: () => { sim.running ? sim.pause() : sim.start(); sync(); } }, 'Pause');
    const reset = h('button', { type: 'button', onclick: () => { sim.reset(); serialEl.textContent = ''; ctlBox.replaceChildren(...controls()); } }, 'Reset');
    const spd = h('select', { 'aria-label': 'Simulation speed', onchange: e => { sim.speed = +e.target.value; } },
      ...[['0.1', '0.1x slow motion'], ['0.5', '0.5x'], ['1', '1x real time'], ['2', '2x']].map(([v, t]) => h('option', { value: v, ...(v === '1' ? { selected: '' } : {}) }, t)));
    soundBtn = h('button', { type: 'button', 'aria-pressed': 'false', onclick: toggleSound }, 'Sound off');
    readout = h('span', { class: 'stat' });
    bar.append(h('div', { class: 'row' }, playBtn, reset, spd, soundBtn, readout));
    ctlBox = h('div', { class: 'ctlbox' }, ...controls()); bar.append(ctlBox);
    const hasInteract = [...sim.parts.values()].some(p => p.interact);
    if (hasInteract) bar.append(h('div', { class: 'hint' }, 'Click buttons in the 3D view to press them (hold the mouse down), and drag a knob left or right to turn it.'));
    serialEl = h('pre', { 'aria-label': 'Serial monitor output' });
    const inp = h('input', { type: 'text', placeholder: 'Type to send to the board (Enter)', 'aria-label': 'Serial input' });
    inp.onkeydown = e => { if (e.key === 'Enter') { sim.serialSend(inp.value + '\n'); inp.value = ''; } };
    bar.append(h('div', { class: 'serial' }, h('div', { class: 'row' }, h('span', { class: 'hint' }, entry.baud ? `Serial monitor (the board\'s TX pin, ${entry.baud} baud)` : 'Serial monitor (the board\'s TX pin, 9600 baud assumed)'),
      h('button', { type: 'button', onclick: () => { sim.serialText = ''; serialEl.textContent = ''; } }, 'Clear')), serialEl, h('div', { class: 'row' }, inp)));
    sim.onSerial = c => { serialEl.textContent += c; if (serialEl.textContent.length > 8000) serialEl.textContent = serialEl.textContent.slice(-6000); serialEl.scrollTop = serialEl.scrollHeight; };
    unsup = sim.unsupported.length ? h('p', { class: 'hint' }, 'Not simulated yet (shown but inert): ' + [...new Set(sim.unsupported.map(p => names[p.key] || p.id))].join(', ')) : null;
    if (unsup) bar.append(unsup);
    instSlot = h('div', { class: 'instslot' }); bar.append(instSlot);
    bar.append(h('p', { class: 'honest' }, 'Simulated, timing approximate: the CPU runs cycle by cycle, but sensors, LEDs and wires are idealised (no analog noise, contact bounce or part tolerance) and your browser sets how close to real time it runs.'));
  }
  function controls() {
    const out = [];
    for (const p of sim.parts.values()) for (const c of p.controls) {
      const nm = (names[p.key] || p.id);
      if (c.kind === 'action' && c.group) {
        let row = out.find(e => e.dataset && e.dataset.grp === p.key + c.group);
        if (!row) { row = h('div', { class: 'ctl actions' }, h('span', {}, nm + ': ' + c.group)); row.dataset.grp = p.key + c.group; out.push(row); }
        row.append(h('button', { type: 'button', onclick: () => c.set() }, c.label)); continue;
      }
      if (c.kind === 'action') { out.push(h('div', { class: 'ctl' }, h('span', {}, nm), h('button', { type: 'button', onclick: () => c.set() }, c.label), c.note ? h('small', {}, c.note) : '')); continue; }
      if (c.kind === 'toggle') {
        const b = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { const v = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', String(v)); c.set(v); } }, c.label);
        out.push(h('div', { class: 'ctl' }, h('span', {}, nm), b));
        continue;
      }
      const o = h('output', {}, c.value + ' ' + c.unit);
      const r = h('input', { type: 'range', min: c.min, max: c.max, step: c.step, value: c.value, 'aria-label': nm + ' ' + c.label });
      r.oninput = () => { c.set(+r.value); o.textContent = r.value + ' ' + c.unit; };
      out.push(h('div', { class: 'ctl' }, h('span', {}, nm + ': ' + c.label), r, o));
      if (c.note) out.push(h('div', { class: 'ctl' }, h('small', {}, c.note)));
    }
    return out;
  }
  // sound: muted until the visitor asks for it (browsers block audio before a click anyway)
  function toggleSound() {
    if (!audio) {
      const AC = window.AudioContext || window.webkitAudioContext; const ctx = new AC();
      const osc = ctx.createOscillator(), gain = ctx.createGain(); osc.type = 'square'; gain.gain.value = 0; osc.connect(gain).connect(ctx.destination); osc.start();
      audio = { ctx, osc, gain, on: false };
    }
    audio.on = !audio.on; if (audio.on) audio.ctx.resume();
    soundBtn.setAttribute('aria-pressed', String(audio.on)); soundBtn.textContent = audio.on ? 'Sound on' : 'Sound off';
    if (!audio.on) audio.gain.gain.value = 0;
  }
  let tAcc = 0;
  function tick() {
    if (playBtn) sync();   // a breakpoint pauses the sim from inside the frame loop
    const f = Math.max(0, ...[...sim.parts.values()].map(p => p.state.freq || 0));
    if (audio && audio.on) { audio.gain.gain.setTargetAtTime(f ? 0.035 : 0, audio.ctx.currentTime, 0.01); if (f) audio.osc.frequency.setTargetAtTime(Math.min(f, 12000), audio.ctx.currentTime, 0.005); }
    if (performance.now() - tAcc < 250) return; tAcc = performance.now();
    const warns = [...sim.parts.values()].filter(p => p.state.over).length;
    readout.replaceChildren(h('b', {}, (sim.stats.speed || 0).toFixed(2) + 'x'), ` real time  |  sim ${sim.stats.simSeconds.toFixed(1)} s` + (f ? `  |  tone ${Math.round(f)} Hz${audio && audio.on ? '' : ' (sound off)'}` : '') + (warns ? `  |  ${warns} LED(s) with no resistor: too much current` : ''));
    const stat = [...sim.parts.values()].map(p => p.status && p.status()).filter(Boolean);
    if (stat.length) readout.append('  |  ' + stat.join('  |  '));
    if (sim.err) readout.append('  |  emulator error: ' + sim.err.message);
  }
  return { get sim() { return sim; } };
}
