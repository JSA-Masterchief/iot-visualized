// Circuit Builder: the "Run" tab. The starter sketch is editable; "Compile & run" compiles it (compile.js: in the browser for AVR boards)
// and simulates the visitor's own circuit with the same createSim() / bindSim3D() the project pages use.
//   initRun({ stage, getCircuit, P }) -> { changed() }   call changed() after every circuit change
// Everything here is added to the page at run time (tab + pane), so the page HTML does not change.
import { sketchOf, flatWires } from './builder-core.js';
import { isBreadboard } from './breadboard.js';
import { mountCodePanel } from './code-panel.js';

const CSS = `
.runpane .rnote{font-size:12.5px;color:var(--ink3);margin:0 0 10px}
.runpane .rsim{margin-top:14px;display:grid;gap:10px}
.runpane .rsim .row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.runpane .rsim button{font:500 12px/1 var(--mono);color:var(--ink2);background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:8px 13px;cursor:pointer}
.runpane .rsim button:hover{border-color:var(--brass);color:var(--brass2)}.runpane .rsim button[aria-pressed=true]{background:var(--brass-dim);color:var(--brass2);border-color:var(--brass)}
.runpane .rsim pre{margin:0;height:110px;overflow:auto;background:#050506;border:1px solid var(--line);border-radius:10px;padding:8px 10px;font:12px/1.45 var(--mono);color:#b9e3c6;white-space:pre-wrap;word-break:break-all}
.runpane .rsim .stat{font:12px/1.3 var(--mono);color:var(--ink2)}.runpane .rsim .stat b{color:var(--brass2);font-weight:500}
.runpane .rsim .ctl{display:grid;grid-template-columns:1fr 1.2fr 64px;gap:8px;align-items:center;font:12px/1.2 var(--mono);color:var(--ink2)}
.runpane .rsim .ctl input[type=range]{width:100%;accent-color:var(--brass)}.runpane .rsim .ctl output{color:var(--brass2);text-align:right}
.runpane .rsim .hint{font:12px/1.4 var(--mono);color:var(--ink3)}
.runpane .codepanel{margin:0;padding:10px;border-radius:10px}
`;
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };

export function initRun({ stage, getCircuit, P }) {
  const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  const tab = h('button', { type: 'button', role: 'tab', 'data-tab': 'run', 'aria-selected': 'false' }, 'Run');
  const pane = h('div', { class: 'bd-pane runpane', 'data-pane': 'run', hidden: '' });
  document.querySelector('.bd-tabs [data-tab="export"]').before(tab);
  document.querySelector('.bd-pane[data-pane="export"]').before(pane);

  const lead = h('p', { class: 'rnote' });
  const body = h('div'), simBox = h('div', { class: 'rsim' });
  pane.append(lead, body, simBox);
  let panel = null, panelFqbn = null, starter = '', sim = null, b3d = null, unhook = null, serialEl = null, readout = null, url = null;

  const boardOf = c => c.parts.find(p => P.get(p.id)?.category === 'board');
  const fqbnOf = c => { const b = boardOf(c); return b ? P.get(b.id)?.code?.fqbn || null : null; };

  function stopSim(msg) {
    if (unhook) { unhook(); unhook = null; }
    if (b3d) { try { b3d.dispose(); } catch (e) { console.warn(e); } b3d = null; }
    if (sim) { sim.pause(); sim = null; }
    simBox.replaceChildren(); window.iotRun = null;
    if (msg && panel) panel.say(msg, 'off');
  }

  async function runHex(hex) {
    stopSim();
    const c = getCircuit(), board = boardOf(c); if (!board) throw new Error('Add a board first.');
    const { createSim } = await import('./sim.js'), { bindSim3D } = await import('./sim3d.js');
    const key = u => 'u' + u;
    const parts = c.parts.filter(p => p.uid !== board.uid && !isBreadboard(P.get(p.id))).map(p => ({ key: key(p.uid), id: p.id }));
    const wires = flatWires(c, P).map(w => ({ a: [key(w.a[0]), w.a[1]], b: [key(w.b[0]), w.b[1]], via: w.via || null }));
    if (url) URL.revokeObjectURL(url);
    url = URL.createObjectURL(new Blob([hex], { type: 'text/plain' }));
    sim = await createSim({ boardKey: key(board.uid), boardId: board.id, parts, wires, firmware: { url, mcu: 'avr', fqbn: fqbnOf(c) } });
    b3d = bindSim3D(sim, stage.simHost());
    unhook = stage.addFrameHook(dt => { sim.frame(dt); b3d.update(dt); tick(); });
    buildSimBox(c); sim.start();
    window.iotRun = { sim, bind: b3d };
  }

  let acc = 0;
  function tick() {
    if (performance.now() - acc < 250 || !readout) return; acc = performance.now();
    readout.replaceChildren(h('b', {}, (sim.stats.speed || 0).toFixed(2) + 'x'), ` real time | sim ${sim.stats.simSeconds.toFixed(1)} s` + (sim.err ? ' | emulator error: ' + sim.err.message : ''));
  }
  function buildSimBox(c) {
    const names = new Map(c.parts.map(p => [('u' + p.uid), P.get(p.id)?.name || p.id]));
    serialEl = h('pre', { 'aria-label': 'Serial monitor output' });
    const play = h('button', { type: 'button', onclick: () => { sim.running ? sim.pause() : sim.start(); play.textContent = sim.running ? 'Pause' : 'Play'; } }, 'Pause');
    const reset = h('button', { type: 'button', onclick: () => { sim.reset(); serialEl.textContent = ''; } }, 'Restart');
    const stop = h('button', { type: 'button', onclick: () => { stopSim(); panelSay('Stopped. Edit the circuit or the code and run again.'); } }, 'Stop');
    readout = h('span', { class: 'stat' });
    const ctl = [];
    for (const p of sim.parts.values()) for (const k of p.controls) {
      const nm = names.get(p.key) || p.id;
      if (k.kind === 'toggle') { const b = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { const v = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', String(v)); k.set(v); } }, k.label); ctl.push(h('div', { class: 'ctl' }, h('span', {}, nm), b)); }
      else if (k.kind === 'action') ctl.push(h('div', { class: 'ctl' }, h('span', {}, nm), h('button', { type: 'button', onclick: () => k.set() }, k.label)));
      else { const o = h('output', {}, k.value + ' ' + k.unit), r = h('input', { type: 'range', min: k.min, max: k.max, step: k.step, value: k.value, 'aria-label': nm + ' ' + k.label }); r.oninput = () => { k.set(+r.value); o.textContent = r.value + ' ' + k.unit; }; ctl.push(h('div', { class: 'ctl' }, h('span', {}, nm + ': ' + k.label), r, o)); }
    }
    sim.onSerial = ch => { serialEl.textContent += ch; if (serialEl.textContent.length > 8000) serialEl.textContent = serialEl.textContent.slice(-6000); serialEl.scrollTop = serialEl.scrollHeight; };
    const unsup = [...new Set(sim.unsupported.map(p => names.get(p.key) || p.id))];
    simBox.replaceChildren(h('div', { class: 'row' }, play, reset, stop, readout), ...ctl,
      h('div', { class: 'hint' }, 'Click a button in the 3D view to press it (hold the mouse down); drag a knob to turn it.'),
      h('div', { class: 'hint' }, 'Serial monitor'), serialEl,
      ...(unsup.length ? [h('div', { class: 'hint' }, 'Not simulated yet (shown but inert): ' + unsup.join(', '))] : []));
  }
  const panelSay = (t, c) => panel && panel.say(t, c);

  function render() {
    const c = getCircuit(), fqbn = fqbnOf(c);
    starter = sketchOf(c, P);
    if (!fqbn) { lead.textContent = 'Add a board (Arduino Uno, Nano or Mega) to write and run a sketch for your circuit.'; body.replaceChildren(); panel = null; panelFqbn = null; return; }
    lead.textContent = 'Write the sketch for the circuit you built, then compile and run it: your wires and parts are simulated in the 3D view. The editor starts from the generated pin list; changing the circuit refreshes it until you edit it.';
    if (panel && panelFqbn === fqbn) { panel.setOriginal(starter, panel.getCode() !== prevStarter); prevStarter = starter; return; }
    body.replaceChildren(); panelFqbn = fqbn; prevStarter = starter;
    panel = mountCodePanel({ parent: body, fqbn, original: starter, name: 'sketch.ino', open: true, runLabel: 'Compile & run', onFirmware: Object.assign(hex => runHex(hex), { reset: async () => { stopSim(); } }) });
  }
  let prevStarter = '';
  render();
  return {
    changed() {
      const was = !!sim; if (was) stopSim();
      render();
      if (was && panel) panelSay('The circuit changed, so the simulation was stopped. Press Compile & run to start it again.', 'off');
    },
    tab, pane,
  };
}
