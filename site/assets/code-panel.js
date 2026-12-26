// "Edit code" panel shared by project pages (sim-ui.js) and the Circuit Builder: editor + Compile & run + Reset to original + errors.
//   mountCodePanel({ parent, fqbn, original, libraries, name, onFirmware(hexText, result) -> Promise|void, runLabel, debug })  ->  { setOriginal(text), getCode(), editor }
// debug = { getSim: () => sim, originalInfo?: () => Promise<debug info> } adds the Debug button (debug-ui.js): breakpoints, stepping, variables
// onFirmware is called with the compiled Intel HEX text; the caller reloads its simulator with it.
import { createEditor } from './code-editor.js';
import { compileSketch, canCompile, unavailableReason, CompileUnavailable, preload } from './compile.js';

const CSS = `
.codepanel{margin:12px 0 0;border:1px solid var(--line2);border-radius:14px;background:var(--panel);padding:14px 16px;display:grid;gap:10px}
.codepanel>summary{cursor:pointer;font:500 12px/1 var(--mono);letter-spacing:.06em;color:var(--brass2);list-style:none}
.codepanel>summary::-webkit-details-marker{display:none}.codepanel>summary::before{content:"+ ";color:var(--brass)}.codepanel[open]>summary::before{content:"- "}
.codepanel .row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:12px}
.codepanel .cerrs,.codepanel .cnote{margin-top:10px}
.codepanel button{font:500 12px/1 var(--mono);letter-spacing:.04em;color:var(--ink2);background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:9px 14px;cursor:pointer}
.codepanel button:hover:not(:disabled){border-color:var(--brass);color:var(--brass2)}.codepanel button:disabled{opacity:.55;cursor:default}
.codepanel button.primary{background:var(--brass);border-color:var(--brass);color:var(--bg)}.codepanel button.primary:hover:not(:disabled){background:var(--brass2);color:var(--bg)}
.codepanel .cstat{font:12px/1.4 var(--mono);color:var(--ink2)}.codepanel .cstat.ok{color:#7fd6a0}.codepanel .cstat.bad{color:#ff8a80}.codepanel .cstat.off{color:var(--warn)}
.codepanel .cerrs{margin:0;padding:0;list-style:none;display:grid;gap:4px;font:12px/1.4 var(--mono)}
.codepanel .cerrs li{padding:6px 10px;border-radius:8px;background:rgba(179,38,30,.16);color:#ffb4ab;cursor:pointer}.codepanel .cerrs li.warning{background:rgba(217,162,27,.14);color:#f0d98a}
.codepanel .cerrs li b{color:inherit;margin-right:8px}
.codepanel .cnote{font-size:12px;color:var(--ink3);margin:10px 0 0}
`;
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };

export function mountCodePanel({ parent, fqbn, original, libraries = [], name = 'sketch.ino', onFirmware, runLabel = 'Compile & run', open = false, debug = null }) {
  if (!document.getElementById('codepanelcss')) { const s = document.createElement('style'); s.id = 'codepanelcss'; s.textContent = CSS; document.head.appendChild(s); }
  const det = h('details', { class: 'codepanel' }); if (open) det.open = true;
  det.append(h('summary', {}, 'Edit the code and run your own version'));
  const host = h('div'); det.append(host);
  let orig = original, ed = null;
  const runBtn = h('button', { type: 'button', class: 'primary' }, runLabel);
  const resetBtn = h('button', { type: 'button' }, 'Reset to original');
  const stat = h('span', { class: 'cstat', role: 'status', 'aria-live': 'polite' });
  const errs = h('ul', { class: 'cerrs', 'aria-label': 'Compiler messages' });
  const mode = canCompile(fqbn);
  const note = h('p', { class: 'cnote' }, mode === 'browser'
    ? 'Compiled in your browser with a WebAssembly avr-gcc: nothing is uploaded. The first build downloads the toolchain (a few MB, cached afterwards).'
    : mode === 'server' ? 'Compiled on the configured compile server.' : '');
  const row = h('div', { class: 'row' }, runBtn, resetBtn, stat);
  det.append(row, errs, note);
  let dbgUi = null;
  parent.appendChild(det);
  const say = (t, cls = '') => { stat.textContent = t; stat.className = 'cstat ' + cls; };
  const makeEditor = () => { if (ed) return; ed = createEditor(host, { value: orig, height: '340px' }); };
  det.addEventListener('toggle', () => { if (det.open) { makeEditor(); ed.refresh(); if (mode === 'browser') preload(); } });
  if (!mode) { say(unavailableReason(fqbn), 'off'); runBtn.disabled = true; }
  if (open) { makeEditor(); }

  const showErrors = list => {
    errs.replaceChildren(...list.map(e => { const li = h('li', { class: e.severity }, h('b', {}, e.line ? `line ${e.line}` : 'error'), e.message); li.onclick = () => e.line && ed.focusLine(e.line); return li; }));
    ed.setMarks(list);
    const first = list.find(e => e.severity === 'error' && e.line); if (first) ed.reveal(first.line);
  };
  runBtn.onclick = async () => {
    makeEditor(); runBtn.disabled = true; showErrors([]); say('Compiling...');
    try {
      const code = ed.value, r = await compileSketch({ fqbn, code, name, libraries });
      const list = r.errors || [];
      if (!r.ok) { showErrors(list); say(`Build failed: ${list.filter(e => e.severity === 'error').length} error(s). Fix them and run again.`, 'bad'); return; }
      showErrors(list.filter(e => e.severity === 'warning'));
      say(`Compiled in ${(r.ms / 1000).toFixed(1)} s. Loading it into the simulator...`, 'ok');
      if (onFirmware) await onFirmware(r.hex, r);
      if (dbgUi) await dbgUi.built(r, code);
      say(`Running your code (compiled in ${(r.ms / 1000).toFixed(1)} s).`, 'ok');
    } catch (e) {
      if (e instanceof CompileUnavailable) say(e.message + ' The rest of the page works as before.', 'off');
      else { console.error(e); say('Could not run: ' + e.message, 'bad'); }
    } finally { runBtn.disabled = !canCompile(fqbn); }
  };
  resetBtn.onclick = async () => {
    makeEditor(); ed.setValue(orig); showErrors([]); say('Original code restored.');
    if (onFirmware && onFirmware.reset) { try { await onFirmware.reset(); if (dbgUi) await dbgUi.original(); say('Original code restored and running.', 'ok'); } catch (e) { say('Restored the text; ' + e.message, 'bad'); } }
  };
  const api = { el: det, row, get original() { return orig; }, get debug() { return dbgUi; }, get editor() { makeEditor(); return ed; }, getCode: () => (ed ? ed.value : orig), setOriginal(t, keepText) { orig = t; if (ed && !keepText) ed.setValue(t); }, say, open() { det.open = true; makeEditor(); ed.refresh(); },
    // used by the Blocks editor (blocks-ui.js): compile what is in the editor now, and show the code as read-only generated text
    run: () => runBtn.onclick(),
    lock(on, title) { makeEditor(); ed.textarea.readOnly = !!on; resetBtn.hidden = !!on; note.hidden = !!on; det.querySelector('summary').textContent = on ? (title || 'Generated C++ (read only)') : 'Edit the code and run your own version'; if (on) det.open = true; } };
  if (debug && mode === 'browser') import('./debug-ui.js').then(m => { dbgUi = m.mountDebug({ panel: api, name, ...debug }); }).catch(e => console.warn('debugger unavailable', e));
  return api;
}
