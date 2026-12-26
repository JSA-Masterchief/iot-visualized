// Blocks / Code switch around a code panel (code-panel.js): in Blocks mode the panel's editor shows the C++ generated from the
// blocks (read only) next to the block workspace, and its "Compile & run" button builds that code. In Code mode it is the
// ordinary editable panel. Used by the Circuit Builder's Run tab and by project pages.
//   const ui = attachBlocks({ panel, info, state, onState(state|null), example: { label, state }, mode })
//   ui.setInfo(info)   ui.setState(state)   ui.mode
const CSS = `
.blkwrap{container-type:inline-size;margin-top:12px;display:grid;gap:10px}
.blkwrap .blktools{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.blkwrap .blktools .seg{display:inline-flex;border:1px solid var(--line2);border-radius:999px;overflow:hidden}
.blkwrap .blktools .seg button{font:500 12px/1 var(--mono);letter-spacing:.04em;color:var(--ink2);background:var(--panel2);border:0;padding:9px 15px;cursor:pointer}
.blkwrap .blktools .seg button[aria-pressed=true]{background:var(--brass);color:var(--bg)}
.blkwrap .blktools .bt{font:500 12px/1 var(--mono);color:var(--ink2);background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:9px 13px;cursor:pointer}
.blkwrap .blktools .bt:hover{border-color:var(--brass);color:var(--brass2)}
.blkwrap .blkwarn{font:12px/1.4 var(--mono);color:var(--warn);margin:0}
.blkwrap .blkgrid{display:grid;gap:12px;grid-template-columns:minmax(0,1fr);align-items:start}
.blkwrap[data-mode=blocks] .blkgrid{grid-template-columns:minmax(0,3fr) minmax(0,2fr)}
.blkwrap .blkhost{display:none;position:relative;height:clamp(420px,62vh,640px);border:1px solid var(--line2);border-radius:12px;overflow:hidden;background:#0d0d10}
.blkwrap[data-mode=blocks] .blkhost{display:block}
.blkwrap .blkhost .blkmsg{position:absolute;inset:0;display:grid;place-items:center;font:12px var(--mono);color:var(--ink3);text-align:center;padding:20px}
.blkwrap .codepanel{margin:0}
.blkwrap[data-mode=blocks] .codepanel .ced{--ced-h:clamp(300px,50vh,560px)}
@container (max-width:760px){.blkwrap[data-mode=blocks] .blkgrid{grid-template-columns:minmax(0,1fr)}.blkwrap .blkhost{height:clamp(380px,60vh,560px)}}
.blkwrap .blocklyToolboxDiv{font-family:var(--mono)}
`;
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };
const hasContent = s => { const bl = s?.blocks?.blocks || []; return bl.length > 2 || bl.some(b => b.inputs || b.next); };

export function attachBlocks({ panel, info, state = null, onState, example = null, mode = null }) {
  if (!document.getElementById('blkcss')) { const s = document.createElement('style'); s.id = 'blkcss'; s.textContent = CSS; document.head.appendChild(s); }
  const wrap = h('div', { class: 'blkwrap', 'data-mode': 'code' });
  const bBlocks = h('button', { type: 'button', 'aria-pressed': 'false' }, 'Blocks'), bCode = h('button', { type: 'button', 'aria-pressed': 'true' }, 'Code');
  const warnEl = h('p', { class: 'blkwarn', role: 'status' });
  const tools = h('div', { class: 'blktools' }, h('div', { class: 'seg', role: 'group', 'aria-label': 'Editor' }, bBlocks, bCode));
  const grid = h('div', { class: 'blkgrid' }), host = h('div', { class: 'blkhost' });
  panel.el.replaceWith(wrap); grid.append(host, panel.el); wrap.append(tools, warnEl, grid);
  let ed = null, cur = info, lastCode = '', want = state, cfgMode = 'code', creating = null, lastGood = state;
  const bad = e => { host.replaceChildren(h('div', { class: 'blkmsg' }, 'The blocks editor could not load (' + e.message + '). If you are offline, open the Builder once while online first, or use Code.')); };

  const emit = s => { lastGood = hasContent(s) ? s : null; onState && onState(lastGood); };
  function ensure() {
    if (ed) return Promise.resolve(ed);
    return creating ||= (async () => {
      host.replaceChildren(h('div', { class: 'blkmsg' }, 'Loading blocks...'));
      const { createBlocksEditor } = await import('./blocks.js');
      const msg = host.firstChild;
      const e = await createBlocksEditor({
        host, info: cur, state: want,
        onChange(s, code, warns) {
          lastCode = code; emit(s);
          warnEl.textContent = warns.length ? warns.join(' ') : '';
          if (cfgMode === 'blocks') panel.editor.setValue(code);
        },
      });
      msg && msg.remove(); ed = e; return e;
    })().catch(e => { creating = null; bad(e); throw e; });
  }
  async function setMode(m, force = false) {
    if (m === cfgMode) return true;
    if (m === 'blocks') {
      if (!force && lastCode && panel.getCode() !== lastCode && !confirm('Switching back to Blocks replaces the code you edited with the code made from your blocks. Continue?')) return false;
      cfgMode = 'blocks'; wrap.dataset.mode = 'blocks'; bBlocks.setAttribute('aria-pressed', 'true'); bCode.setAttribute('aria-pressed', 'false');
      panel.lock(true, 'Generated C++ (read only: it follows your blocks)');
      try { const e = await ensure(); e.resize(); e.regenerate(); } catch { /* message shown in the host */ }
    } else {
      cfgMode = 'code'; wrap.dataset.mode = 'code'; bBlocks.setAttribute('aria-pressed', 'false'); bCode.setAttribute('aria-pressed', 'true');
      panel.lock(false); warnEl.textContent = '';
    }
    onMode && onMode(cfgMode); return true;
  }
  let onMode = null;
  bBlocks.onclick = () => setMode('blocks'); bCode.onclick = () => setMode('code');
  if (example) {
    const b = h('button', { type: 'button', class: 'bt' }, example.label);
    b.onclick = async () => { if (hasContent(lastGood) && !confirm('Replace your blocks with this example?')) return; want = example.state; await setMode('blocks', true); (await ensure()).setState(example.state); };
    tools.append(b);
  }
  const clear = h('button', { type: 'button', class: 'bt' }, 'Clear blocks');
  clear.onclick = async () => { if (hasContent(lastGood) && !confirm('Remove all blocks?')) return; await setMode('blocks', true); (await ensure()).setState(null); };
  tools.append(clear);
  if (mode === 'blocks' || hasContent(state)) setMode('blocks', true);
  return {
    get mode() { return cfgMode; }, el: wrap, setMode,
    set onMode(f) { onMode = f; },
    setInfo(i) { cur = i; if (ed) ed.setCircuit(i); },
    async setState(s) { want = s; if (ed) ed.setState(s); if (s && hasContent(s) && cfgMode !== 'blocks') await setMode('blocks', true); lastGood = hasContent(s) ? s : null; },
    get editor() { return ed; },
    dispose() { ed && ed.dispose(); wrap.replaceWith(panel.el); },
  };
}
