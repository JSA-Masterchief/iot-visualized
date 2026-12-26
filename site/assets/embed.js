// The embed view (site/embed/): no navigation, just the 3D scene and a link back.
//   embed/?part=<id>      a part's 3D model with its pins (same viewer as the part page)
//   embed/?project=<id>   a project's wiring in 3D, with a Run button when the project has firmware for the simulator
//   embed/#b=<share>      a circuit shared from the Circuit Builder (3D only; open it in the Builder to run code)
// Options: ?theme is not needed (the page is dark); width and height come from the iframe.
const ROOT = new URL('../', import.meta.url).href;
const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id);
const say = t => { $('loading')?.remove(); const m = document.createElement('div'); m.className = 'msg'; m.textContent = t; $('wrap').append(m); };
const link = (href, text) => { $('credit').href = href; $('credit-t').textContent = text; };
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };

async function partView(id) {
  if (!/^[a-z0-9][a-z0-9-]*$/.test(id)) return say('Unknown part.');
  link(`${ROOT}components/${id}/`, 'IoT Visualized');
  let data;
  try {
    const t = await (await fetch(`${ROOT}components/${id}/`)).text();
    const m = t.match(/<script type="application\/json" id="data">([\s\S]*?)<\/script>/);
    data = m ? JSON.parse(m[1]) : (await (await fetch(`${ROOT}api/parts/${id}.json`)).json()).part;
  } catch { return say('Could not load that part.'); }
  document.title = `${data.name} pinout: 3D · IoT Visualized`;
  $('eyebrow').textContent = 'pinout'; $('title').textContent = data.name; $('hud').hidden = false; $('info').hidden = false;
  $('info').innerHTML = '<div class="t">Drag to rotate · scroll to zoom</div><h2>Tap a pin</h2><p>Every pin is labelled and coloured by what it does.</p>';
  const { mountViewer } = await import('./viewer.js');
  const V = mountViewer({ el: $('stage'), labelsEl: $('labels'), infoEl: $('info'), legendEl: $('legend'), data, modelUrl: `${ROOT}components/${id}/model.glb` });
  V.ready.then(() => $('loading')?.remove());
}

async function circuitView({ circuit, P, title, home, sim }) {
  $('stage').hidden = true; $('bd3d').hidden = false;
  const [{ createStage }, core] = await Promise.all([import('./builder3d.js'), import('./builder-core.js')]);
  await Promise.all([...new Set(circuit.parts.map(p => p.id))].filter(i => !P.has(i)).map(async i => P.set(i, (await (await fetch(`${ROOT}api/parts/${i}.json`)).json()).part)));
  circuit.wires = circuit.wires.filter(w => core.pinInfo(circuit, P, ...w.a) && core.pinInfo(circuit, P, ...w.b));
  for (const w of circuit.wires) if (!w.color) w.color = core.autoColor(circuit, P, w.a, w.b);
  const stage = createStage({ el: $('bd3d'), base: ROOT, P, on: {} });
  await stage.sync(circuit, { orient: circuit.parts.some(p => p.x == null) });
  stage.fit(); $('loading')?.remove();
  $('title').textContent = title; $('eyebrow').textContent = sim ? 'wiring + simulation' : 'circuit'; $('hud').hidden = false;
  document.title = `${title} · IoT Visualized`; link(home, 'IoT Visualized');
  window.iotEmbed = { stage, circuit, P };
  if (sim) simBar({ circuit, P, stage, core, sim });
}

async function simBar({ circuit, P, stage, core, sim }) {
  const bar = $('simbar'); bar.hidden = false;
  const run = h('button', { type: 'button', class: 'primary' }, 'Run simulation');
  bar.append(h('div', { class: 'row' }, run));
  let s = null, b3d = null, unhook = null;
  run.onclick = async () => {
    run.disabled = true; run.textContent = 'Loading...';
    try {
      const [{ createSim }, { bindSim3D }] = await Promise.all([import('./sim.js'), import('./sim3d.js')]);
      const board = circuit.parts.find(p => P.get(p.id)?.category === 'board'), key = u => 'u' + u;
      const parts = circuit.parts.filter(p => p.uid !== board.uid).map(p => ({ key: key(p.uid), id: p.id }));
      const wires = core.flatWires(circuit, P).map(w => ({ a: [key(w.a[0]), w.a[1]], b: [key(w.b[0]), w.b[1]], via: w.via || null }));
      s = await createSim({ boardKey: key(board.uid), boardId: board.id, parts, wires, firmware: { url: `${ROOT}sim/${sim.file}`, mcu: sim.mcu, fqbn: sim.fqbn } });
      b3d = bindSim3D(s, stage.simHost());
      unhook = stage.addFrameHook(dt => { s.frame(dt); b3d.update(dt); });
      s.start(); window.iotEmbed.sim = s;
      const pause = h('button', { type: 'button', onclick: () => { s.running ? s.pause() : s.start(); pause.textContent = s.running ? 'Pause' : 'Play'; } }, 'Pause');
      const reset = h('button', { type: 'button', onclick: () => { s.reset(); ser.textContent = ''; } }, 'Restart');
      const ser = h('pre', { 'aria-label': 'Serial monitor' });
      s.onSerial = ch => { ser.textContent += ch; if (ser.textContent.length > 4000) ser.textContent = ser.textContent.slice(-3000); ser.scrollTop = ser.scrollHeight; };
      const names = new Map(circuit.parts.map(p => ['u' + p.uid, P.get(p.id)?.name || p.id]));
      const ctl = [];
      for (const p of s.parts.values()) for (const k of p.controls) {
        const nm = names.get(p.key) || p.id;
        if (k.kind === 'toggle') { const t = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { const v = t.getAttribute('aria-pressed') !== 'true'; t.setAttribute('aria-pressed', String(v)); k.set(v); } }, k.label); ctl.push(h('div', { class: 'ctl' }, h('span', {}, nm), t)); }
        else if (k.kind === 'action') ctl.push(h('div', { class: 'ctl' }, h('span', {}, nm), h('button', { type: 'button', onclick: () => k.set() }, k.label)));
        else { const o = h('output', {}, k.value + ' ' + k.unit), r = h('input', { type: 'range', min: k.min, max: k.max, step: k.step, value: k.value, 'aria-label': nm + ' ' + k.label }); r.oninput = () => { k.set(+r.value); o.textContent = r.value + ' ' + k.unit; }; ctl.push(h('div', { class: 'ctl' }, h('span', {}, nm + ': ' + k.label), r, o)); }
      }
      const det = h('details', {}, h('summary', {}, ctl.length ? 'Controls and serial monitor' : 'Serial monitor'), ...ctl, ser);
      bar.replaceChildren(h('div', { class: 'row' }, pause, reset), det);
    } catch (e) { console.error(e); run.disabled = false; run.textContent = 'Run simulation'; bar.append(h('div', { class: 'row' }, 'The simulator could not start: ' + e.message)); }
  };
}

async function projectView(id) {
  const core = await import('./builder-core.js');
  let pj, sim;
  try { pj = (await (await fetch(`${ROOT}api/projects.json`)).json())[id]; sim = (await (await fetch(`${ROOT}sim/index.json`)).json())[id]; } catch { return say('Could not load that project.'); }
  if (!pj) return say('Unknown project.');
  const P = new Map();
  await Promise.all([...new Set([pj.board, ...pj.parts.map(p => p.id)])].map(async i => P.set(i, (await (await fetch(`${ROOT}api/parts/${i}.json`)).json()).part)));
  await circuitView({ circuit: core.fromProject(pj), P, title: pj.title, home: `${ROOT}projects/${id}/`, sim: sim && sim.file ? sim : null });
}

async function sharedView() {
  const core = await import('./builder-core.js');
  let c; try { c = await core.decodeShare(location.hash); } catch { return say('That share link is damaged.'); }
  if (!c) return say('Nothing to show.');
  const P = new Map();
  await Promise.all([...new Set(c.parts.map(p => p.id))].map(async i => { try { P.set(i, (await (await fetch(`${ROOT}api/parts/${i}.json`)).json()).part); } catch { /* custom part */ } }));
  c.parts = c.parts.filter(p => P.has(p.id)); c.plugs = (c.plugs || []).filter(g => c.parts.some(p => p.uid === g.a) && c.parts.some(p => p.uid === g.bb));
  await circuitView({ circuit: c, P, title: c.name, home: `${ROOT}build/${location.hash}`, sim: null });
}

(async () => {
  try {
    if (Q.get('part')) await partView(Q.get('part'));
    else if (Q.get('project')) await projectView(Q.get('project'));
    else if (/^#[bj]=/.test(location.hash)) await sharedView();
    else say('Add ?part=<id>, ?project=<id> or #b=<shared circuit> to this address.');
  } catch (e) { console.error(e); say('Something went wrong loading this view.'); }
  document.body.dataset.ready = '1';
})();
