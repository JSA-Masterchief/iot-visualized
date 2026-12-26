// The MicroPython editor panel and the "C++ / MicroPython" switch for Raspberry Pi Pico pages. Pure UI: the runner is mpy.js.
//   mountMpyPanel({ parent, original, getRunner, name })  ->  { el, getCode, setOriginal(text, keepText), say(text, cls), run() }
//       getRunner(): Promise<MpyRunner>  (the page creates its sim on demand; the panel never touches the sim itself)
//   mountPicoLanguage({ barParent, panelParent, sim, uf2Url, exampleUrl, onSwitch(lang) }) -> Promise<{ el, lang, set(lang) } | null>   null = no MicroPython example for this page
//   mpyStarter(cppStarter) -> MicroPython starter text made from the Builder's generated pin list
import { createEditor } from './code-editor.js';
import { MpyRunner, uf2ToFlash, MPY_VERSION } from './mpy.js';

const CSS = `
.mpylang{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 4px}
.mpylang .lbl{font:500 11px/1 var(--mono);letter-spacing:.08em;color:var(--ink3);text-transform:uppercase;margin-right:4px}
.mpylang button,.mpypanel button{font:500 12px/1 var(--mono);letter-spacing:.04em;color:var(--ink2);background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:9px 14px;cursor:pointer}
.mpylang button:hover:not(:disabled),.mpypanel button:hover:not(:disabled){border-color:var(--brass);color:var(--brass2)}
.mpylang button[aria-pressed="true"]{background:var(--brass-dim);color:var(--brass2);border-color:var(--brass)}
.mpypanel{margin:12px 0 0;border:1px solid var(--line2);border-radius:14px;background:var(--panel);padding:14px 16px;display:grid;gap:10px}
.mpypanel .ttl{font:500 12px/1 var(--mono);letter-spacing:.06em;color:var(--brass2)}
.mpypanel .row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.mpypanel button:disabled{opacity:.55;cursor:default}
.mpypanel button.primary{background:var(--brass);border-color:var(--brass);color:var(--bg)}.mpypanel button.primary:hover:not(:disabled){background:var(--brass2);color:var(--bg)}
.mpypanel .cstat{font:12px/1.4 var(--mono);color:var(--ink2)}.mpypanel .cstat.ok{color:#7fd6a0}.mpypanel .cstat.bad{color:#ff8a80}.mpypanel .cstat.off{color:var(--warn)}
.mpypanel .cerrs{margin:0;padding:0;list-style:none;display:grid;gap:4px;font:12px/1.4 var(--mono)}
.mpypanel .cerrs li{padding:6px 10px;border-radius:8px;background:rgba(179,38,30,.16);color:#ffb4ab;cursor:pointer}.mpypanel .cerrs li b{color:inherit;margin-right:8px}
.mpypanel .cnote{font-size:12px;color:var(--ink3);margin:0;line-height:1.5}
`;
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };
const css = () => { if (!document.getElementById('mpycss')) { const s = document.createElement('style'); s.id = 'mpycss'; s.textContent = CSS; document.head.appendChild(s); } };

export const MPY_NOTE = `This is real MicroPython ${MPY_VERSION} (the official Raspberry Pi Pico firmware, MIT licence) running on an emulated RP2040 in your browser; nothing is uploaded. `
  + 'Your script is typed into its REPL over the emulated USB serial port, the way Thonny or mpremote do it, so it is not saved on the board\'s flash: Reset (or Run again) starts it fresh. '
  + 'Wi-Fi, PIO and the second core are not emulated, and timing is approximate. Parts that react here: LEDs, buttons, pots, analog sensors, PWM, I2C devices (MPU6050, BME280, INA219, OLED, ...) and the DS18B20 on OneWire.';

export function mountMpyPanel({ parent, original, getRunner, name = 'main.py' }) {
  css();
  const root = h('div', { class: 'mpypanel' });
  const host = h('div');
  const runBtn = h('button', { type: 'button', class: 'primary' }, 'Run script');
  const stopBtn = h('button', { type: 'button', disabled: '' }, 'Stop');
  const resetBtn = h('button', { type: 'button' }, 'Reset to original');
  const stat = h('span', { class: 'cstat', role: 'status', 'aria-live': 'polite' });
  const errs = h('ul', { class: 'cerrs', 'aria-label': 'MicroPython errors' });
  root.append(h('div', { class: 'ttl' }, `MicroPython script (${name})`), host, h('div', { class: 'row' }, runBtn, stopBtn, resetBtn, stat), errs, h('p', { class: 'cnote' }, MPY_NOTE));
  parent.appendChild(root);
  let orig = original, ed = createEditor(host, { value: orig, height: '340px', lang: 'python' });
  const say = (t, cls = '') => { stat.textContent = t; stat.className = 'cstat ' + cls; };
  const showErrors = list => {
    errs.replaceChildren(...list.map(e => { const li = h('li', {}, h('b', {}, e.line ? `line ${e.line}` : 'error'), e.message); li.onclick = () => e.line && ed.focusLine(e.line); return li; }));
    ed.setMarks(list);
    const first = list.find(e => e.line); if (first) ed.reveal(first.line);
  };
  const report = r => {
    stopBtn.disabled = true; runBtn.disabled = false;
    if (r.error) {
      const n = ed.value.split('\n').length, line = r.error.line ? Math.min(r.error.line, n) : 0;
      showErrors([{ line, severity: 'error', message: `${r.error.type}: ${r.error.message}` }]);
      say(`Your script stopped with ${r.error.type}${line ? ' on line ' + line : ''}. Fix it and run again.`, 'bad');
    } else if (r.stopped) say('Stopped (Ctrl-C). The REPL prompt is back; Run starts the script again.');
    else say('The script finished and the REPL prompt is back. Run (or Reset) starts it again.', 'ok');
  };
  const go = async code => {
    runBtn.disabled = true; showErrors([]); say(`Rebooting the board and starting MicroPython ${MPY_VERSION}...`);
    try {
      const runner = await getRunner();
      runner.onResult = report; runner.onStart = () => { stopBtn.disabled = false; runBtn.disabled = false; say('Running your script. Output appears in the serial monitor.', 'ok'); };
      runner.restart(code);
    } catch (e) { console.error(e); runBtn.disabled = false; say('Could not start: ' + e.message, 'bad'); }
  };
  runBtn.onclick = () => go(ed.value);
  stopBtn.onclick = async () => { const r = await getRunner(); r.stop(); };
  resetBtn.onclick = () => { ed.setValue(orig); go(orig); };
  return { el: root, get editor() { return ed; }, getCode: () => ed.value, run: () => go(ed.value), say, setOriginal(t, keepText) { orig = t; if (!keepText) { ed.setValue(t); showErrors([]); } }, report };
}

// "const int LED_A = 15;   // A -> GP15" lines of the Builder's C++ pin plan -> the same plan as MicroPython (pin numbers are GP numbers)
export function mpyStarter(cpp) {
  const out = ['# Pin plan from IoT Visualized. MicroPython takes GP numbers: Pin(15) is GP15.', '# Check each pin against the board page before you wire it.', '', 'from machine import Pin', 'import time', ''];
  for (const l of String(cpp).split('\n')) {
    const m = /^const int (\w+) = (\w+);\s*\/\/\s*(.*)$/.exec(l);
    if (m) out.push(`${m[1]} = ${/^A\d+$/.test(m[2]) ? m[2].slice(1) : m[2]}   # ${m[3]}`);
    else if (/^\/\/ .*\(no Arduino pin number/.test(l)) out.push(l.replace(/^\/\/ /, '# ').replace(/ \(no Arduino pin number for this pad\)/, ' (no GP number for this pad)'));
  }
  out.push('', '# Example: Pin(15, Pin.OUT).value(1) drives GP15 high; Pin(14, Pin.IN, Pin.PULL_UP).value() reads it.', '# machine.ADC(26) is GP26 (ADC0), machine.PWM(Pin(15)) fades GP15, machine.I2C(0, sda=Pin(4), scl=Pin(5)) is I2C0.', '',
    'while True:', '    print("hello from the Pico")', '    time.sleep(1)', '');
  return out.join('\n');
}

// The language switch under a Pico project's 3D view. The page's simulator already runs the precompiled C++ (.bin); "MicroPython" swaps the flash for
// the MicroPython firmware, boots it and runs the example script, which the visitor can edit. Switching back restores the C++ firmware.
export async function mountPicoLanguage({ barParent, panelParent, sim, uf2Url, exampleUrl, onSwitch }) {
  let example;
  try { const r = await fetch(exampleUrl); if (!r.ok) return null; example = await r.text(); } catch { return null; }
  css();
  const cppFlash = sim.flash; let uf2 = null, runner = null, panel = null, lang = 'cpp';
  const bCpp = h('button', { type: 'button', 'aria-pressed': 'true' }, 'C++ (precompiled)');
  const bPy = h('button', { type: 'button', 'aria-pressed': 'false' }, 'MicroPython (edit and run)');
  const msg = h('span', { class: 'cstat', role: 'status' });
  const bar = h('div', { class: 'mpylang' }, h('span', { class: 'lbl' }, 'Language'), bCpp, bPy, msg);
  const slot = h('div'); slot.hidden = true;
  barParent.prepend(bar); panelParent.append(slot);
  async function set(next) {
    if (next === lang) return;
    bCpp.disabled = bPy.disabled = true; msg.textContent = '';
    try {
      if (next === 'py') {
        if (!uf2) { msg.textContent = 'Loading MicroPython...'; uf2 = uf2ToFlash(new Uint8Array(await (await fetch(uf2Url)).arrayBuffer())); }
        sim.flash = uf2; runner = new MpyRunner(sim);
        if (!panel) panel = mountMpyPanel({ parent: slot, original: example, getRunner: async () => runner });
        slot.hidden = false; lang = 'py'; onSwitch && onSwitch('py');
        panel.run();
      } else {
        runner.detach(); runner = null; sim.flash = cppFlash; slot.hidden = true; lang = 'cpp';
        sim.reset(); sim.start(); onSwitch && onSwitch('cpp');
      }
      bCpp.setAttribute('aria-pressed', String(lang === 'cpp')); bPy.setAttribute('aria-pressed', String(lang === 'py')); msg.textContent = '';
    } catch (e) { console.error(e); msg.textContent = 'Could not switch: ' + e.message; msg.className = 'cstat bad'; }
    bCpp.disabled = bPy.disabled = false;
  }
  bCpp.onclick = () => set('cpp'); bPy.onclick = () => set('py');
  return { el: bar, get lang() { return lang; }, set, get panel() { return panel; }, get runner() { return runner; } };
}
