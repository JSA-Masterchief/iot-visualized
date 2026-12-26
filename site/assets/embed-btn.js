// "Embed" button for part pages, project pages and the Circuit Builder: shows an <iframe> snippet for the lightweight embed view (site/embed/).
// Loaded by offline.js on every page; does nothing on pages it does not know.
const ROOT = new URL('../', import.meta.url).href;
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else e.setAttribute(k, v); } for (const c of kids.flat()) e.append(c); return e; };
const CSS = `
dialog.embdlg{background:var(--panel,#14141a);color:var(--ink,#eee);border:1px solid var(--line2,#333);border-radius:16px;padding:0;width:min(560px,calc(100vw - 24px))}
dialog.embdlg::backdrop{background:rgba(0,0,0,.6)}
.embdlg form{display:grid;gap:12px;padding:20px 22px}
.embdlg h2{margin:0;font:400 22px/1.2 var(--serif,Georgia,serif)}
.embdlg p{margin:0;font-size:13.5px;color:var(--ink2,#bbb)}
.embdlg textarea{width:100%;box-sizing:border-box;height:104px;font:12px/1.5 var(--mono,monospace);background:#0a0a0c;color:#d6d6dc;border:1px solid var(--line2,#333);border-radius:10px;padding:10px;resize:vertical}
.embdlg .row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.embdlg label.sz{font:12px var(--mono,monospace);color:var(--ink2,#bbb);display:flex;gap:6px;align-items:center}
.embdlg label.sz input{width:72px;font:12px var(--mono,monospace);background:var(--panel2,#1b1b22);color:var(--ink,#eee);border:1px solid var(--line2,#333);border-radius:8px;padding:6px 8px}
.embdlg button.b,.embdlg a.b{font:500 12px/1 var(--mono,monospace);color:var(--ink2,#ccc);background:var(--panel2,#1b1b22);border:1px solid var(--line2,#333);border-radius:999px;padding:9px 14px;cursor:pointer;text-decoration:none}
.embdlg button.b.primary{background:var(--brass,#c9a45c);border-color:var(--brass,#c9a45c);color:var(--bg,#09090b)}
`;
export function showEmbed({ src, what, title }) {
  if (!document.getElementById('embcss')) { const s = document.createElement('style'); s.id = 'embcss'; s.textContent = CSS; document.head.appendChild(s); }
  const w = h('input', { type: 'number', min: 240, max: 2000, value: 720, 'aria-label': 'Width in pixels' }), ht = h('input', { type: 'number', min: 200, max: 1600, value: 460, 'aria-label': 'Height in pixels' });
  const ta = h('textarea', { readonly: '', spellcheck: 'false', 'aria-label': 'Embed code' });
  const snippet = () => `<iframe src="${src}" width="${w.value}" height="${ht.value}" style="border:0;border-radius:12px;max-width:100%" loading="lazy" allowfullscreen title="${title.replace(/"/g, '&quot;')} (IoT Visualized)"></iframe>`;
  const upd = () => { ta.value = snippet(); };
  w.oninput = ht.oninput = upd; upd();
  const copy = h('button', { type: 'button', class: 'b primary' }, 'Copy code');
  copy.onclick = async () => { ta.select(); try { await navigator.clipboard.writeText(ta.value); copy.textContent = 'Copied'; } catch { document.execCommand && document.execCommand('copy'); copy.textContent = 'Copied'; } setTimeout(() => { copy.textContent = 'Copy code'; }, 1500); };
  const dlg = h('dialog', { class: 'embdlg' }, h('form', { method: 'dialog' },
    h('h2', {}, 'Embed this ' + what),
    h('p', {}, 'Paste this into a web page, blog post or course site. The view is interactive, has no menus, and links back to IoT Visualized (content CC BY-SA 4.0). It sets no cookies and asks for no sign-in.'),
    ta,
    h('div', { class: 'row' }, h('label', { class: 'sz' }, 'Width', w), h('label', { class: 'sz' }, 'Height', ht)),
    h('div', { class: 'row' }, copy, h('a', { class: 'b', href: src, target: '_blank', rel: 'noopener' }, 'Preview'), h('button', { type: 'submit', class: 'b' }, 'Close'))));
  document.body.append(dlg); dlg.addEventListener('close', () => dlg.remove()); dlg.showModal();
}

const path = location.pathname.replace(/\/index\.html$/, '/');
const rel = path.startsWith(new URL(ROOT).pathname) ? path.slice(new URL(ROOT).pathname.length) : null;
function mount() {
  let m;
  if (rel && (m = rel.match(/^components\/([^/]+)\/$/))) {
    const tools = document.querySelector('.stage-wrap .tools'); if (!tools || document.getElementById('embed-btn')) return;
    const b = h('button', { class: 'tbtn', id: 'embed-btn', type: 'button', title: 'Get an <iframe> snippet for this 3D view' }, 'Embed');
    b.onclick = () => showEmbed({ src: `${ROOT}embed/?part=${m[1]}`, what: 'part', title: document.querySelector('h1')?.textContent || m[1] });
    tools.prepend(b);
  } else if (rel && (m = rel.match(/^projects\/([^/]+)\/$/))) {
    const tabs = document.querySelector('.wiring-views .vtabs'); if (!tabs || document.getElementById('embed-btn')) return;
    const b = h('button', { type: 'button', id: 'embed-btn', title: 'Get an <iframe> snippet for the 3D wiring and simulation' }, 'Embed');
    b.onclick = () => showEmbed({ src: `${ROOT}embed/?project=${m[1]}`, what: 'project', title: document.querySelector('h1')?.textContent || m[1] });
    tabs.append(b);
  } else if (rel === 'build/') {
    const pop = document.querySelector('.bd-file .menu-pop'); if (!pop || document.getElementById('embed-btn')) return;
    const b = h('button', { type: 'button', id: 'embed-btn' }, h('b', {}, 'Embed this circuit'), h('span', {}, 'An <iframe> snippet for a blog or course page'));
    b.onclick = async () => {
      document.querySelectorAll('details.bd-file').forEach(d => { d.open = false; });
      const c = window.__builder?.circuit; if (!c || !c.parts.length) return alert('Add some parts to the stage first.');
      const { encodeShare } = await import('./builder-core.js');
      showEmbed({ src: `${ROOT}embed/#${await encodeShare(c)}`, what: 'circuit', title: c.name });
    };
    pop.append(b);
  }
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
addEventListener('load', mount);
