// Small code editor for Arduino (C++) sketches: a transparent <textarea> over a highlighted <pre>, line numbers, per-line error marks.
// No dependencies. Tab inserts two spaces (Esc then Tab moves focus on), Enter keeps indentation.
//   const ed = createEditor(parent, { value, onChange });  ed.value  ed.setValue(text)  ed.setMarks([{ line, severity, message }])  ed.focusLine(n)
const CSS = `
.ced{position:relative;display:grid;grid-template-columns:auto 1fr;border:1px solid var(--line2);border-radius:10px;background:#0a0a0c;overflow:hidden;font:12.5px/1.55 var(--mono);height:var(--ced-h,320px);resize:vertical}
.ced .gut{padding:10px 8px 40px 10px;text-align:right;color:var(--ink3);user-select:none;overflow:hidden;border-right:1px solid var(--line);background:#08080a}
.ced .gut div{height:1.55em;white-space:pre}
.ced .gut div.err{color:#fff;background:#b3261e;border-radius:3px}.ced .gut div.warn{color:#111;background:var(--warn,#d9a21b);border-radius:3px}
.ced .pane{position:relative;overflow:auto}
.ced pre,.ced textarea{margin:0;padding:10px 12px;font:inherit;letter-spacing:0;tab-size:2;white-space:pre;border:0;min-width:100%;box-sizing:border-box}
.ced pre{position:absolute;inset:0 auto auto 0;pointer-events:none;color:#d6d6dc;min-height:100%}
.ced textarea{position:relative;display:block;width:100%;height:100%;min-height:100%;resize:none;background:transparent;color:transparent;caret-color:#f2f2f5;outline:none;overflow:hidden}
.ced textarea::selection{background:rgba(214,170,80,.35);color:transparent}
.ced .k{color:#e0a85a}.ced .t{color:#7fb7d9}.ced .c{color:#7d8590;font-style:italic}.ced .s{color:#a5d6a0}.ced .n{color:#d9a0c8}.ced .p{color:#c3a6ff}.ced .f{color:#f0d98a}
.ced .ln{display:block;height:1.55em;margin:0 -12px;padding:0 12px;width:calc(100% + 24px)}
.ced .gut div{position:relative}
.ced.dbg .gut div{cursor:pointer}.ced.dbg .gut div:hover::before{content:"";position:absolute;left:1px;top:50%;width:8px;height:8px;margin-top:-4px;border-radius:50%;background:rgba(229,83,75,.35)}
.ced .gut div.bp::before,.ced.dbg .gut div.bp:hover::before{content:"";position:absolute;left:1px;top:50%;width:8px;height:8px;margin-top:-4px;border-radius:50%;background:#e5534b}
.ced .gut div.bp.bad::before{background:transparent;border:1.5px solid #e5534b;box-sizing:border-box}
.ced .gut div.cur{color:#111;background:#e0a85a;border-radius:3px;font-weight:700}
.ced .ln.cur{background:rgba(224,168,90,.22);box-shadow:inset 3px 0 #e0a85a}.ced .ln.bp{background:rgba(229,83,75,.10)}
.ced .ln.err{background:rgba(179,38,30,.28);box-shadow:inset 3px 0 #e5534b}.ced .ln.warn{background:rgba(217,162,27,.18);box-shadow:inset 3px 0 #d9a21b}
`;
const KW = /^(?:if|else|for|while|do|switch|case|break|continue|return|goto|default|const|static|volatile|extern|struct|class|enum|union|typedef|namespace|using|template|public|private|protected|new|delete|sizeof|inline|true|false|HIGH|LOW|INPUT|OUTPUT|INPUT_PULLUP|LED_BUILTIN|NULL|nullptr|this|void|bool|boolean|char|byte|int|long|short|float|double|unsigned|signed|word|auto|size_t|String|uint8_t|uint16_t|uint32_t|int8_t|int16_t|int32_t)$/;
const TYPES = /^(?:Serial|Wire|SPI|Servo|Stepper|LiquidCrystal\w*|Adafruit_\w+|DHT|OneWire|DallasTemperature|Keypad|NewPing|CRGB)$/;
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const RE = /(\/\/[^\n]*|\/\*[\s\S]*?(?:\*\/|$))|("(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)|(^[ \t]*#[^\n]*)|(\b0[xX][0-9a-fA-F]+\b|\b\d[\d_.]*(?:[eE][+-]?\d+)?[uUlLfF]*\b)|([A-Za-z_]\w*)(\s*\()?/gm;
export function highlight(src) {
  let out = '', last = 0, m; RE.lastIndex = 0;
  while ((m = RE.exec(src))) {
    out += esc(src.slice(last, m.index)); last = RE.lastIndex;
    const [all, com, str, pre, num, id, call] = m;
    if (com) out += `<span class="c">${esc(com)}</span>`;
    else if (str) out += `<span class="s">${esc(str)}</span>`;
    else if (pre) out += `<span class="p">${esc(pre)}</span>`;
    else if (num) out += `<span class="n">${esc(num)}</span>`;
    else if (id) { const cls = KW.test(id) ? 'k' : TYPES.test(id) ? 't' : call ? 'f' : ''; out += (cls ? `<span class="${cls}">${esc(id)}</span>` : esc(id)) + esc(call || ''); }
    else out += esc(all);
  }
  return out + esc(src.slice(last));
}
// MicroPython / Python highlighting for the same editor: createEditor(parent, { lang: 'python' })
const PYKW = /^(?:and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield|True|False|None)$/;
const PYTYPES = /^(?:machine|Pin|PWM|ADC|I2C|SoftI2C|SPI|UART|Timer|time|math|onewire|ds18x20|dht|neopixel|random)$/;
const PYRE = /(#[^\n]*)|("""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)|(\b0[xXbB][0-9a-fA-F_]+\b|\b\d[\d_.]*(?:[eE][+-]?\d+)?\b)|(@\w+)|([A-Za-z_]\w*)(\s*\()?/g;
export function highlightPy(src) {
  let out = '', last = 0, m; PYRE.lastIndex = 0;
  while ((m = PYRE.exec(src))) {
    out += esc(src.slice(last, m.index)); last = PYRE.lastIndex;
    const [all, com, str, num, deco, id, call] = m;
    if (com) out += `<span class="c">${esc(com)}</span>`;
    else if (str) out += `<span class="s">${esc(str)}</span>`;
    else if (num) out += `<span class="n">${esc(num)}</span>`;
    else if (deco) out += `<span class="p">${esc(deco)}</span>`;
    else if (id) { const cls = PYKW.test(id) ? 'k' : PYTYPES.test(id) ? 't' : call ? 'f' : ''; out += (cls ? `<span class="${cls}">${esc(id)}</span>` : esc(id)) + esc(call || ''); }
    else out += esc(all);
  }
  return out + esc(src.slice(last));
}
// block comments and strings span lines; highlighting once and then wrapping each source line keeps that right:
// split the highlighted HTML on newlines, re-opening spans that cross a line break.
function perLine(html, marks, cur, bps) {
  const lines = html.split('\n'), open = []; const out = [];
  lines.forEach((ln, i) => {
    let s = open.map(c => `<span class="${c}">`).join('') + ln;
    for (const m of ln.matchAll(/<span class="(\w+)">|<\/span>/g)) { if (m[1]) open.push(m[1]); else open.pop(); }
    s += '</span>'.repeat(open.length);
    const mk = marks.get(i + 1);
    out.push(`<span class="ln${mk ? ' ' + mk.severity.replace('warning', 'warn') : ''}${cur === i + 1 ? ' cur' : ''}${bps && bps.has(i + 1) ? ' bp' : ''}">${s || ' '}</span>`);
  });
  return out.join('');
}
export function createEditor(parent, { value = '', onChange, height, lang } = {}) {
  const py = lang === 'python', hl = py ? highlightPy : highlight;
  if (!document.getElementById('cedcss')) { const s = document.createElement('style'); s.id = 'cedcss'; s.textContent = CSS; document.head.appendChild(s); }
  const root = document.createElement('div'); root.className = 'ced'; if (height) root.style.setProperty('--ced-h', height);
  const gut = document.createElement('div'); gut.className = 'gut'; gut.setAttribute('aria-hidden', 'true');
  const pane = document.createElement('div'); pane.className = 'pane';
  const pre = document.createElement('pre'); pre.setAttribute('aria-hidden', 'true');
  const ta = document.createElement('textarea'); ta.spellcheck = false; ta.setAttribute('aria-label', py ? 'MicroPython code' : 'Sketch code'); ta.setAttribute('autocapitalize', 'off'); ta.setAttribute('autocomplete', 'off'); ta.wrap = 'off';
  pane.append(pre, ta); root.append(gut, pane); parent.appendChild(root);
  let marks = new Map(), tabTrap = true, cur = null, bps = new Map(), gutterCb = null;
  const render = () => {
    const src = ta.value, n = src.split('\n').length;
    pre.innerHTML = perLine(hl(src), marks, cur, new Set(bps.keys())) + '\n';
    gut.replaceChildren(...Array.from({ length: n }, (_, i) => { const d = document.createElement('div'); d.textContent = i + 1; const mk = marks.get(i + 1); if (mk) { d.className = mk.severity === 'warning' ? 'warn' : 'err'; d.title = mk.message; } if (bps.has(i + 1)) { d.classList.add('bp'); if (bps.get(i + 1) === false) { d.classList.add('bad'); d.title = 'No code on this line'; } } if (cur === i + 1) d.classList.add('cur'); return d; }));
    const lh = parseFloat(getComputedStyle(ta).lineHeight) || 19;
    ta.style.height = Math.max(n * lh + 20, pane.clientHeight) + 'px'; pre.style.width = ta.scrollWidth + 'px';
  };
  ta.addEventListener('input', () => { if (marks.size) marks = new Map(); render(); onChange && onChange(ta.value); });
  pane.addEventListener('scroll', () => { gut.scrollTop = pane.scrollTop; });
  gut.addEventListener('mousedown', e => {   // click a line number (debug mode): toggle a breakpoint
    if (!gutterCb) return; const lh = parseFloat(getComputedStyle(ta).lineHeight) || 19;
    const n = Math.floor((e.clientY - gut.getBoundingClientRect().top + gut.scrollTop - 10) / lh) + 1;
    if (n >= 1 && n <= ta.value.split('\n').length) { e.preventDefault(); gutterCb(n); }
  });
  ta.addEventListener('keydown', e => {
    if (e.key === 'Escape') { tabTrap = false; return; }
    if (e.key === 'Tab' && tabTrap && !e.ctrlKey && !e.altKey) {
      e.preventDefault(); const s = ta.selectionStart, t = ta.selectionEnd;
      ta.setRangeText(py ? '    ' : '  ', s, t, 'end'); ta.dispatchEvent(new Event('input')); return;
    }
    tabTrap = true;
    if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey) {
      const s = ta.selectionStart, before = ta.value.slice(0, s), ln = before.slice(before.lastIndexOf('\n') + 1), ind = /^[ \t]*/.exec(ln)[0] + (py ? (/:\s*(#.*)?$/.test(ln) ? '    ' : '') : /\{\s*$/.test(ln) ? '  ' : '');
      e.preventDefault(); ta.setRangeText('\n' + ind, s, ta.selectionEnd, 'end'); ta.dispatchEvent(new Event('input'));
    }
  });
  ta.value = value; render();
  return {
    el: root, textarea: ta,
    get value() { return ta.value; },
    setValue(v) { ta.value = v; marks = new Map(); render(); },
    setMarks(list) { marks = new Map(); for (const m of list) if (m.line > 0 && (!marks.has(m.line) || m.severity === 'error')) marks.set(m.line, m); render(); },
    focusLine(n) { const ls = ta.value.split('\n'); let off = 0; for (let i = 0; i < n - 1 && i < ls.length; i++) off += ls[i].length + 1; ta.focus(); ta.setSelectionRange(off, off + (ls[n - 1] || '').length); const lh = parseFloat(getComputedStyle(ta).lineHeight) || 19; pane.scrollTop = Math.max(0, (n - 3) * lh); },
    reveal(n) { const lh = parseFloat(getComputedStyle(ta).lineHeight) || 19; pane.scrollTop = Math.max(0, (n - 4) * lh); gut.scrollTop = pane.scrollTop; },
    refresh: render,
    // debugger: onGutter(fn(line)) makes the gutter clickable; setBreakpoints(Map line -> true | false (no code there)); setCurrent(line | null)
    onGutter(fn) { gutterCb = fn; root.classList.toggle('dbg', !!fn); },
    setBreakpoints(m) { bps = m; render(); },
    setCurrent(n) { cur = n; render(); if (n) { const lh = parseFloat(getComputedStyle(ta).lineHeight) || 19, top = (n - 1) * lh + 10; if (top < pane.scrollTop + lh || top > pane.scrollTop + pane.clientHeight - 2 * lh) { pane.scrollTop = Math.max(0, top - pane.clientHeight / 2); gut.scrollTop = pane.scrollTop; } } },
    get cursorLine() { return ta.value.slice(0, ta.selectionStart).split('\n').length; },
  };
}
