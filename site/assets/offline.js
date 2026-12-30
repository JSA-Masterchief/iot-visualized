// Offline support, page side (the worker is sw.js). Loaded on every page after the service worker is registered.
//  - makes sure what this page used is saved (the first visit is not controlled by the worker yet)
//  - footer pill: "Available offline" / "Saving..." and a "Download for offline use" dialog (Builder, simulator, compiler, chosen projects)
//  - an "offline" bar when the connection drops, and a "new version" bar after a release is installed
//  - on the Builder page, fetches the compiler in the background once (not on metered/slow connections)
const ROOT = new URL('../', import.meta.url).href;
import('./embed-btn.js').catch(() => { /* the Embed button is optional */ });
const MB = n => (n / 1048576 < 10 ? (n / 1048576).toFixed(1) : Math.round(n / 1048576)) + ' MB';
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };
const CSS = `
.offl{display:inline-flex;gap:10px;align-items:center;flex-wrap:wrap}
.offl .dot{width:8px;height:8px;border-radius:50%;background:var(--ink3,#777);display:inline-block;margin-right:6px}
.offl[data-s=ready] .dot{background:#5fd08a}.offl[data-s=saving] .dot{background:#d9b25f}
.offl button{font:inherit;color:var(--brass2,#d9b25f);background:none;border:0;padding:0;cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.offbar{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:60;background:var(--panel2,#1b1b22);color:var(--ink,#eee);border:1px solid var(--line2,#333);border-radius:12px;padding:10px 14px;font:13px/1.4 var(--sans,system-ui);display:flex;gap:12px;align-items:center;box-shadow:0 8px 30px rgba(0,0,0,.45);max-width:calc(100vw - 24px)}
.offbar button{font:500 12px/1 var(--mono,monospace);color:var(--bg,#09090b);background:var(--brass,#c9a45c);border:0;border-radius:999px;padding:8px 12px;cursor:pointer}
dialog.offdlg{background:var(--panel,#14141a);color:var(--ink,#eee);border:1px solid var(--line2,#333);border-radius:16px;padding:0;width:min(560px,calc(100vw - 24px));max-height:calc(100vh - 32px)}
dialog.offdlg::backdrop{background:rgba(0,0,0,.6)}
.offdlg form{display:grid;gap:12px;padding:20px 22px}
.offdlg h2{margin:0;font:400 22px/1.2 var(--serif,Georgia,serif)}
.offdlg p{margin:0;font-size:13.5px;color:var(--ink2,#bbb)}
.offdlg label.opt{display:grid;grid-template-columns:auto 1fr;gap:2px 10px;align-items:start;font-size:14px}
.offdlg label.opt small{grid-column:2;color:var(--ink3,#888);font-size:12px}
.offdlg .plist{max-height:190px;overflow:auto;border:1px solid var(--line,#2a2a33);border-radius:10px;padding:8px 10px;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:4px 12px;font-size:12.5px}
.offdlg .plist label{display:flex;gap:6px;align-items:center}
.offdlg .row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.offdlg button.b{font:500 12px/1 var(--mono,monospace);color:var(--ink2,#ccc);background:var(--panel2,#1b1b22);border:1px solid var(--line2,#333);border-radius:999px;padding:9px 14px;cursor:pointer}
.offdlg button.b.primary{background:var(--brass,#c9a45c);border-color:var(--brass,#c9a45c);color:var(--bg,#09090b)}
.offdlg progress{width:100%;height:8px;accent-color:var(--brass,#c9a45c)}
.offdlg .msg{font:12px/1.4 var(--mono,monospace);color:var(--ink2,#bbb);min-height:1.4em}
`;
const supported = () => 'serviceWorker' in navigator && 'caches' in window && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1');
const hasPage = async () => !!(await caches.match(location.href.split('#')[0], { ignoreSearch: true }));

// ---------- keep this page's files
const HOSTS = /^https:\/\/(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;
async function saveThisPage() {
  const urls = new Set([location.href.split('#')[0]]);
  for (const e of performance.getEntriesByType('resource')) if (e.name.startsWith(ROOT) || HOSTS.test(e.name)) urls.add(e.name.split('#')[0]);
  for (const u of urls) {
    try { if (await caches.match(u)) continue; await fetch(u); } catch { /* offline or blocked: skip */ }
  }
}

// ---------- download lists
async function loadManifest() { return (await fetch(ROOT + 'precache.json', { cache: 'no-store' })).json(); }
const THREE_DEFAULT = { three: 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js', 'three/addons/': 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/' };
async function threeFiles() {
  let map = THREE_DEFAULT;
  try { const im = document.querySelector('script[type=importmap]'); if (im) map = JSON.parse(im.textContent).imports || map; } catch { /* default */ }
  const todo = [map.three, ...['controls/OrbitControls.js', 'loaders/GLTFLoader.js', 'libs/meshopt_decoder.module.js', 'environments/RoomEnvironment.js'].map(f => map['three/addons/'] + f)], seen = new Set(), out = [];
  while (todo.length) {
    const u = todo.pop(); if (seen.has(u)) continue; seen.add(u); out.push(u);
    try {
      const t = await (await fetch(u)).text();
      for (const m of t.matchAll(/(?:from|import)\s*['"](\.{1,2}\/[^'"]+)['"]/g)) todo.push(new URL(m[1], u).href);
    } catch { /* offline */ }
  }
  return out;
}
async function fontFiles() {
  const out = [];
  for (const l of document.querySelectorAll('link[rel=stylesheet][href*="fonts.googleapis.com"]')) {
    out.push(l.href);
    try { const css = await (await fetch(l.href)).text(); for (const m of css.matchAll(/url\((https:[^)]+)\)/g)) out.push(m[1]); } catch { /* offline */ }
  }
  return out;
}
const BASE_LIBS = ['Servo', 'Wire', 'SPI', 'EEPROM', 'SoftwareSerial', 'Stepper', 'LiquidCrystal'];
async function compilerFiles({ all = false } = {}) {
  const m = await loadManifest(), core = [...Object.keys(m.big).filter(p => !p.startsWith('avrc/libs/')), 'avrc/libs/libs.json'];
  let libs = [];
  try {
    const j = await (await fetch(ROOT + 'avrc/libs/libs.json')).json(), names = all ? Object.keys(j.libs) : [], seen = new Set();
    const want = all ? names : BASE_LIBS.filter(n => j.libs[n]);
    const add = n => { if (seen.has(n) || !j.libs[n]) return; seen.add(n); (j.libs[n].deps || []).forEach(add); };
    want.forEach(add);
    for (const n of seen) for (const b of ['uno', 'nano', 'mega']) libs.push(`avrc/libs/${n}.${b}.bin.gz`);
  } catch { /* libs.json missing */ }
  const all_ = [...core, ...libs].filter(p => m.big[p]);
  return { files: all_, bytes: all_.reduce((a, p) => a + (m.big[p]?.s || 0), 0) };
}
async function projectFiles(ids, projects, sim) {
  const urls = [];
  const parts = new Set();
  for (const id of ids) {
    const pj = projects[id]; if (!pj) continue;
    urls.push(`projects/${id}/`);
    if (sim[id]?.file) urls.push('sim/' + sim[id].file);
    for (const p of [pj.board, ...pj.parts.map(x => x.id)]) parts.add(p);
  }
  for (const p of parts) urls.push(`components/${p}/model.glb`, `api/parts/${p}.json`);
  return urls;
}

async function runQueue(urls, onProgress, conc = 4) {
  let i = 0, done = 0, failed = 0;
  const worker = async () => { while (i < urls.length) { const u = urls[i++]; try { const r = await fetch(/^https?:/.test(u) ? u : ROOT + u); if (!r.ok) failed++; } catch { failed++; } onProgress(++done, urls.length); } };
  await Promise.all(Array.from({ length: conc }, worker));
  return failed;
}

// ---------- UI
function mountUi() {
  if (!document.getElementById('offcss')) { const s = document.createElement('style'); s.id = 'offcss'; s.textContent = CSS; document.head.appendChild(s); }
  const foot = document.querySelector('.site-foot .flegal');
  const pill = h('span', { class: 'offl', 'data-s': 'saving', role: 'status' }, h('span', {}, h('span', { class: 'dot' }), h('span', { class: 'txt' }, 'Saving for offline use...')));
  const btn = h('button', { type: 'button' }, 'Download for offline use');
  pill.append(btn);
  if (foot) foot.append(pill);
  const set = (s, t) => { pill.dataset.s = s; pill.querySelector('.txt').textContent = t; };
  const refresh = async () => { if (await hasPage()) set('ready', 'Available offline'); else set('saving', 'Saving for offline use...'); };
  btn.onclick = () => openDialog(refresh);
  return { refresh, set, pill };
}

async function openDialog(done) {
  let m, projects = {}, sim = {};
  try {
    [m, projects, sim] = await Promise.all([loadManifest(), fetch(ROOT + 'api/projects.json').then(r => r.json()), fetch(ROOT + 'sim/index.json').then(r => r.json())]);
  } catch (e) { alert('Could not read the file list (are you offline?). Open the page online once, then try again.'); return; }
  const dlg = h('dialog', { class: 'offdlg' });
  const builderBytes = m.extra.reduce((a, e) => a + e.s, 0);
  const comp = await compilerFiles(), compAll = await compilerFiles({ all: true });
  const cb = (label, sub, checked = true) => { const i = h('input', { type: 'checkbox' }); i.checked = checked; return [i, h('label', { class: 'opt' }, i, h('span', {}, label), h('small', {}, sub))]; };
  const [iB, lB] = cb('Circuit Builder, blocks editor and simulator', `the app code, 3D libraries, fonts and parts index. About ${MB(builderBytes + 2.5 * 1048576)} to download.`);
  const [iC, lC] = cb('In-browser compiler (Arduino C++ to AVR)', `needed to press Compile & run offline. About ${MB(comp.bytes)} before compression, with the Servo, Wire, SPI, EEPROM, SoftwareSerial, Stepper and LiquidCrystal libraries.`);
  const [iL, lL] = cb('Every compiler library', `all ${Object.keys(m.big).filter(p => p.startsWith('avrc/libs/')).length} library files for Uno, Nano and Mega, about ${MB(compAll.bytes - comp.bytes)} more.`, false);
  const ids = Object.keys(projects).sort((a, b) => projects[a].title.localeCompare(projects[b].title));
  const pbox = h('div', { class: 'plist' }), pin = {};
  for (const id of ids) { const i = h('input', { type: 'checkbox' }); pin[id] = i; pbox.append(h('label', {}, i, projects[id].title)); }
  const avr = ids.filter(id => sim[id]?.mcu === 'avr');
  const prog = h('progress', { value: 0, max: 1, hidden: '' }), msg = h('div', { class: 'msg', role: 'status' });
  const go = h('button', { class: 'b primary', type: 'button' }, 'Download');
  const close = h('button', { class: 'b', type: 'button', onclick: () => dlg.close() }, 'Close');
  const wipe = h('button', { class: 'b', type: 'button' }, 'Remove saved copies');
  const sel = (label, f) => h('button', { class: 'b', type: 'button', onclick: () => ids.forEach(id => { pin[id].checked = f(id); }) }, label);
  dlg.append(h('form', { method: 'dialog' },
    h('h2', {}, 'Use IoT Visualized offline'),
    h('p', {}, 'Pages you open are saved automatically. Download more here so the Builder, the simulator and the compiler work on a plane or in a workshop with no signal. Everything stays on this device.'),
    lB, lC, lL,
    h('p', {}, 'Projects to save (page, firmware and 3D models of their parts):'),
    h('div', { class: 'row' }, sel('Arduino projects', id => avr.includes(id)), sel('None', () => false)),
    pbox, prog, msg, h('div', { class: 'row' }, go, close, wipe)));
  document.body.append(dlg); dlg.showModal(); dlg.addEventListener('close', () => { dlg.remove(); done && done(); });
  go.onclick = async () => {
    go.disabled = true; prog.hidden = false; msg.textContent = 'Working out what to download...';
    try {
      const urls = [];
      if (iB.checked) { urls.push(...m.core.map(u => (u === '' ? '' : u)), ...m.extra.map(e => e.u), ...(await threeFiles()), ...(await fontFiles())); }
      if (iC.checked) urls.push(...(iL.checked ? compAll : comp).files);
      const chosen = ids.filter(id => pin[id].checked);
      urls.push(...(await projectFiles(chosen, projects, sim)));
      const uniq = [...new Set(urls)];
      const failed = await runQueue(uniq, (d, t) => { prog.max = t; prog.value = d; msg.textContent = `Saved ${d} of ${t} files...`; });
      msg.textContent = failed ? `Done, but ${failed} of ${uniq.length} files could not be fetched. Try again when the connection is steady.` : `Done: ${uniq.length} files saved. You can go offline now.`;
      try { localStorage.setItem('iotv-offline', JSON.stringify({ v: m.version, builder: iB.checked, compiler: iC.checked, projects: chosen.length, at: Date.now() })); } catch { /* private mode */ }
    } catch (e) { msg.textContent = 'Download stopped: ' + e.message; }
    go.disabled = false;
  };
  wipe.onclick = async () => {
    for (const k of await caches.keys()) if (k.startsWith('iotv')) await caches.delete(k);
    try { localStorage.removeItem('iotv-offline'); localStorage.removeItem('iotv-compiler-prefetch'); } catch { /* ignore */ }
    msg.textContent = 'Saved copies removed. Pages are saved again as you open them.';
  };
}

// ---------- banners
function bar(text, label, onclick) {
  const b = h('div', { class: 'offbar', role: 'status' }, h('span', {}, text));
  if (label) b.append(h('button', { type: 'button', onclick }, label));
  document.body.append(b); return b;
}
function banners() {
  let off = null;
  const upd = () => { if (!navigator.onLine && !off) off = bar('You are offline. Saved pages, the Builder and downloaded projects still work.'); else if (navigator.onLine && off) { off.remove(); off = null; } };
  addEventListener('online', upd); addEventListener('offline', upd); upd();
  let had = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (had) bar('A new version was installed.', 'Reload', () => location.reload()); had = true; });
}

// The Builder and the project pages also use the simulator and blocks libraries (assets/vendor, ~1.4 MB): fetched once in the background, only from
// those pages and only on an unmetered connection. The in-browser compiler (12 MB unpacked, ~6 MB over the wire) is NOT fetched on a plain visit any
// more: the Code panel loads it the moment someone compiles, and "Download for offline use" fetches it for people who ask. Only a visitor who
// already chose "compiler" in that dialog gets it refreshed here after a release.
async function prefetch() {
  const builder = /\/build\/?$/.test(location.pathname), project = /\/projects\/[^/]+\/?$/.test(location.pathname);
  if (!builder && !project) return;
  const c = navigator.connection; if (c && (c.saveData || c.type === 'cellular' || /(^|-)2g|3g/.test(c.effectiveType || ''))) return;
  let m; try { m = await loadManifest(); } catch { return; }
  for (const e of m.extra) { try { if (!(await caches.match(ROOT + e.u))) await fetch(ROOT + e.u); } catch { return; } }
  if (!builder) return;
  try { if (!JSON.parse(localStorage.getItem('iotv-offline') || 'null')?.compiler) return; } catch { return; }      // only for someone who asked for offline use
  try { if (localStorage.getItem('iotv-compiler-prefetch') === m.version) return; } catch { /* private mode: fetch anyway */ }
  const { files } = await compilerFiles();
  for (const u of files) { try { if (!(await caches.match(ROOT + u))) await fetch(ROOT + u); } catch { return; } }
  try { localStorage.setItem('iotv-compiler-prefetch', m.version); } catch { /* ignore */ }
}

if (supported()) {
  const ui = mountUi();
  banners();
  navigator.serviceWorker.ready.then(async () => {
    await saveThisPage();
    await ui.refresh();
    if ('requestIdleCallback' in window) requestIdleCallback(() => prefetch(), { timeout: 8000 }); else setTimeout(prefetch, 4000);
  });
  addEventListener('load', () => setTimeout(() => ui.refresh(), 1500));
  window.iotOffline = { refresh: ui.refresh, saveThisPage, compilerFiles, openDialog };
}
