"""Generate the static site from components/*/component.json.

    python tools/build_site.py

Writes site/index.html (gallery) and site/components/<id>/index.html. The 3D models are
built separately (tools/build_models.py) and thumbnails by tools/thumbs.py.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check  # noqa: E402

SITE = ROOT / "site"
REPO = "https://github.com/JSA-Masterchief/iot-visualized"
CAT = {"board": "Boards", "sensor": "Sensors", "module": "Modules", "output": "Outputs", "display": "Displays",
       "wireless": "Wireless", "power": "Power", "ic": "Chips", "basic": "Basics"}
ONE = {"board": "Board", "sensor": "Sensor", "module": "Module", "output": "Output", "display": "Display",
       "wireless": "Wireless", "power": "Power", "ic": "Chip", "basic": "Basic"}
E = html.escape

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;1,9..144,400;1,9..144,500'
         '&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">')
IMPORTMAP = ('<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",'
             '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>')
LOGO = ('<svg viewBox="0 0 24 24" fill="none" stroke="#c9a45c" stroke-width="1.4" aria-hidden="true">'
        '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 6V3M12 6V3M15 6V3M9 21v-3M12 21v-3M15 21v-3M6 9H3M6 12H3M6 15H3M21 9h-3M21 12h-3M21 15h-3"/>'
        '<circle cx="12" cy="12" r="2.2" fill="#c9a45c" stroke="none"/></svg>')


def head(title, desc, depth):
    up = "../" * depth
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title><meta name="description" content="{E(desc)}">'
            f'<meta name="theme-color" content="#09090b"><link rel="icon" href="{up}assets/favicon.svg">'
            f'{FONTS}<link rel="stylesheet" href="{up}assets/style.css"></head>')


def bar(depth):
    up = "../" * depth
    return (f'<header class="bar"><div class="wrap"><a class="brand" href="{up}">{LOGO}IoT Visualized</a>'
            f'<nav><a href="{up}#parts">Parts</a><a href="{up}#rules">How it stays right</a><a href="{REPO}">GitHub</a></nav></div></header>')


FOOT = (f'<footer><div class="wrap"><span>IoT Visualized · every pin from a datasheet, every wire checked, every sketch compiled.</span>'
        f'<span>© JSA-Masterchief · content <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="license">CC BY-SA 4.0</a>, code MIT: '
        f'reuse with credit (<a href="{REPO}#using-this-project">how to credit</a>) · <a href="{REPO}">source</a> · '
        f'<a href="{REPO}/issues/new/choose">report a mistake</a></span></div></footer>')

# ---------- small C++ highlighter for the sketches ----------
KW = r"\b(void|int|long|unsigned|float|double|char|bool|const|if|else|for|while|return|true|false|HIGH|LOW|INPUT|OUTPUT|INPUT_PULLUP|LED_BUILTIN)\b"


def highlight(src):
    out, i = [], 0
    tok = re.compile(r'(?P<c>//[^\n]*|/\*[\s\S]*?\*/)|(?P<pp>^\s*#\w+[^\n]*)|(?P<s>"(?:\\.|[^"\\])*")|(?P<n>\b\d+(?:\.\d+)?(?:UL|L|U)?\b)|(?P<kw>' + KW[2:-2] + r')', re.M)
    for m in tok.finditer(src):
        out.append(E(src[i:m.start()]))
        kind = m.lastgroup
        word = m.group(0)
        if kind == "kw":
            out.append(f'<span class="kw">{E(word)}</span>')
        else:
            out.append(f'<span class="{kind}">{E(word)}</span>')
        i = m.end()
    out.append(E(src[i:]))
    return "".join(out)


# ---------- "works with" boards, from the checker's own rules ----------
def compat(c, boards):
    rows = []
    for b in boards:
        probs, notes = [], []
        bpins = b["pins"]
        supply = None
        for p in c["pins"]:
            if p["kind"] == "power" and "accepts" in p:
                lo, hi = p["accepts"]
                ok = [bp for bp in bpins if bp["kind"] == "power" and lo <= bp.get("volts", -1) <= hi and bp["id"] not in ("IOREF",)]
                supply = min((bp["volts"] for bp in ok), default=None)
        for p in c["pins"]:
            if p["kind"] == "power" and "accepts" in p:
                lo, hi = p["accepts"]
                ok = [bp for bp in bpins if bp["kind"] == "power" and lo <= bp.get("volts", -1) <= hi and bp["id"] not in ("IOREF",)]
                if ok:
                    notes.append(f"{p['name']} from {ok[0]['name']}")
                else:
                    probs.append(f"{p['name']} needs {lo}-{hi} V; {b['name']} has no supply pin in that range")
            elif p["kind"] in ("sig_out", "io") and (p.get("drives_v", 0) if p.get("drives_v") != "vcc" else (supply or 0)) > b["max_input_v"]:
                d = p["drives_v"] if p.get("drives_v") != "vcc" else supply
                probs.append(f"{p['name']} outputs {d:g} V, above {b['name']}'s {b['max_input_v']:g} V limit: add a voltage divider or level shifter")
            elif p["kind"] in ("sig_in", "io") and p.get("min_high_v", 0) > b.get("logic_v", 0):
                probs.append(f"{p['name']} needs {p['min_high_v']:g} V for a high; {b['name']} gives {b['logic_v']:g} V")
        rows.append((b, probs, notes))
    return rows



UNIT = re.compile(r"(\d+(?:\.\d+)?)\s+(v|mv|ma|a|ua|mhz|khz|hz|ohm|kohm|mm|mw|w|bit|bits|uf|nf|pf)\b")


def norm(text):
    """Lower-case, keep letters/digits, and glue numbers to their units so '5 V' and '5V' match."""
    t = re.sub(r"[^a-z0-9.]+", " ", text.lower())
    return re.sub(r"\s+", " ", UNIT.sub(r"\1\2", t)).strip()


def search_text(c):
    bits = [c["id"], c["id"].replace("-", ""), c["name"], c["category"], ONE[c["category"]], c["summary"],
            *c.get("interfaces", [])]
    for p in c["pins"]:
        bits += [p["id"], p.get("name", "")]
    for k, v in c.get("specs", []):
        bits += [k, v]
    return norm(" ".join(bits))


def gallery(comps):
    n_pins = sum(len(c["pins"]) for c in comps)
    n_wires = sum(len(c.get("wiring", [])) for c in comps)
    n_src = sum(len(c["sources"]) for c in comps)
    cats = [k for k in CAT if any(c["category"] == k for c in comps)]
    cards = []
    for c in comps:
        tags = "".join(f'<span class="tag">{E(t)}</span>' for t in c.get("interfaces", [])[:3])
        v = f'<span class="tag v">{c["logic_v"]:g} V logic</span>' if c.get("logic_v") else ""
        cards.append(
            f'<a class="card" href="components/{c["id"]}/" data-cat="{c["category"]}" data-id="{c["id"]}" data-name="{E(norm(c["name"] + " " + c["id"]))}">'
            f'<img class="thumb" src="components/{c["id"]}/thumb.webp" alt="3D model of the {E(c["name"])}" loading="lazy" decoding="async" width="800" height="600">'
            f'<div class="body"><div class="cat">{E(ONE[c["category"]])} · {len(c["pins"])} pins</div>'
            f'<h3>{E(c["name"])}</h3><p>{E(c["summary"])}</p><div class="foot">{v}{tags}</div></div></a>')
    chips = '<button class="chip" aria-pressed="true" data-cat="all">All</button>' + "".join(
        f'<button class="chip" aria-pressed="false" data-cat="{k}">{CAT[k]}</button>' for k in cats)
    page = head("IoT Visualized: every pin, in 3D",
                "Interactive 3D models of boards, sensors and modules, with every pin explained from its datasheet.", 0)
    page += f"""<body>{bar(0)}<main>
<section class="hero"><div class="wrap">
<div class="eyebrow"><b>●</b> IoT Visualized</div>
<h1>Every pin,<br><span>in 3D.</span></h1>
<p class="lead">Rotate a board, tap a pin, and see what it can do and the mistake people make with it. Every fact links to the datasheet it came from, every wiring example is checked by a script, and every sketch compiles.</p>
<div class="stats"><span class="stat"><b>{len(comps)}</b> parts</span><span class="stat"><b>{n_pins}</b> pins explained</span><span class="stat"><b>{n_wires}</b> wires checked</span><span class="stat"><b>{n_src}</b> sources cited</span></div>
</div></section>
<section class="wrap" id="parts">
<div class="filters" role="toolbar" aria-label="Filter parts">{chips}<input class="search" type="search" placeholder="Search parts, pins or specs: i2c 3.3v, 74hc595, servo...  ( / )" aria-label="Search parts" autocomplete="off" spellcheck="false"></div>
<p class="count" aria-live="polite"></p>
<div class="grid">{''.join(cards)}</div><p class="empty" hidden>Nothing matches yet.</p>
</section>
<section class="rules" id="rules"><div class="wrap">
<div class="eyebrow"><b>●</b> How it stays right</div><h2>Built so it can't lie to you</h2>
<ol>
<li><b>Facts have sources</b>Every pin explanation and spec comes from a datasheet or official drawing, linked on the part's page with what it was used for.</li>
<li><b>Models match the data</b>Each model is built by a Blender script from published dimensions. The checker fails if a pin in the data has no place on the model.</li>
<li><b>Wiring is checked</b>Every example is tested against the pins' voltages and roles: 5 V into a 3.3 V pin, an input-only pin driven, a flash pin used, an LED with no resistor: all fail the build.</li>
<li><b>Code compiles</b>Every sketch is compiled for its board with arduino-cli before it ships.</li>
</ol></div></section>
</main>{FOOT}
<script src="assets/gallery.js" defer></script></body></html>"""
    (SITE / "index.html").write_text(page, encoding="utf-8")
    idx = {c["id"]: search_text(c) for c in comps}
    (SITE / "search.json").write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def component_page(c, comps_by_id, boards):
    cid = c["id"]
    code_src = (ROOT / "components" / cid / c["code"]["file"]).read_text(encoding="utf-8")
    facts = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}</dd>" for k, v in c["specs"])
    gotchas = "".join(f"<li>{E(g)}</li>" for g in c["gotchas"])
    rows = []
    from_kind = {"power": "Power", "gnd": "Ground", "gpio": "GPIO", "analog": "Analog", "input": "Input only",
                 "strap": "Boot strapping", "flash": "Flash: do not use", "uart": "USB serial", "ctl": "Reset / enable",
                 "sig_in": "Signal in", "sig_out": "Signal out", "io": "Data (both ways)", "nc": "Not connected", "lead": "Lead", "anode": "Anode (+)", "cathode": "Cathode (-)"}
    colors = {"power": "#c9a45c", "gnd": "#6d695f", "gpio": "#8fb8a8", "analog": "#9fc6e0", "input": "#7aa2d6", "strap": "#d98b4f",
              "flash": "#c9644c", "uart": "#b59bd6", "ctl": "#ece7dd", "sig_in": "#8fb8a8", "sig_out": "#e2c387", "io": "#9fd0b8", "nc": "#3d3a35", "lead": "#b9b2a6", "anode": "#e2876b", "cathode": "#7d8aa0"}
    for p in c["pins"]:
        tg = "".join(f'<span class="tag">{E(t)}</span>' for t in p.get("tags", []))
        rows.append(f'<tr data-pin="{p["id"]}"><td>{E(p["name"])}</td><td><span class="k"><i style="background:{colors[p["kind"]]}"></i>{from_kind[p["kind"]]}</span></td>'
                    f'<td>{E(p["text"])}{f"<div class=tg>{tg}</div>" if tg else ""}</td></tr>')

    wiring = ""
    if c.get("wiring"):
        pins = {p["id"]: p for p in c["pins"]}
        ws = []
        for w in c["wiring"]:
            bid, _, bp = w["to"].partition(":")
            b = comps_by_id[bid]
            bpin = next(p for p in b["pins"] if p["id"] == bp)
            probs = check.check_wire(c, pins[w["pin"]], b, bpin, dict(w, supply_v=check.supply_of(c, comps_by_id)))
            badge = '<span class="badge ok">checked ✓</span>' if not probs else f'<span class="badge bad" title="{E("; ".join(probs))}">fails check</span>'
            ws.append(f'<div class="wire"><span>{E(pins[w["pin"]]["name"])}</span><span class="arrow">→</span>'
                      f'<span><a href="../{bid}/#pin={bp}">{E(b["name"])}</a> · {E(bpin["name"])}'
                      f'{(" <span class=via>via " + E(w["via"]) + "</span>") if w.get("via") else ""}'
                      f'{" <span class=via>tied</span>" if w.get("tie") else ""}</span>{badge}</div>')
        crow = []
        for b, probs, notes in compat(c, boards):
            if probs:
                crow.append(f'<div class="row"><span class="badge bad">needs care</span><div><b>{E(b["name"])}</b>'
                            + "".join(f"<p>{E(x)}</p>" for x in probs) + "</div></div>")
            else:
                crow.append(f'<div class="row"><span class="badge ok">works</span><div><b>{E(b["name"])}</b><p>{E("; ".join(notes)) or "Direct connection is fine."}</p></div></div>')
        wiring = f"""<section class="sec"><div class="eyebrow"><b>●</b> Wiring</div><h2>Hook it up</h2>
<div class="two"><div><div class="wires">{''.join(ws)}</div><p class="note">Each wire above is run through the same checker that guards the build: voltage, pin role, and pins that must be left alone.</p></div>
<div><div class="compat">{''.join(crow)}</div></div></div></section>"""

    sources = "".join(f'<li><a href="{E(s["url"])}" rel="noopener">{E(s["label"])}</a><span>used for: {E(s["used_for"])}</span></li>' for s in c["sources"])
    libs = c["code"].get("libraries") or []
    libline = f'<span>libraries: {E(", ".join(libs))}</span>' if libs else f'<span>{E(c["code"]["fqbn"])}</span>'
    data = json.dumps({k: c[k] for k in ("id", "name", "pins", "parts", "camera", "effect") if k in c}, ensure_ascii=False).replace("</", "<\\/")
    effect_btn = '<button class="tbtn" id="fx" aria-pressed="true" type="button">Sound pulse</button>' if c.get("effect") == "ultrasonic" else ""
    page = head(f"{c['name']} pinout in 3D · IoT Visualized", c["summary"], 2)
    page += f"""<body>{bar(2)}<main class="wrap">
<div class="crumbs"><a href="../../">Parts</a> / {E(CAT[c['category']])} / {E(c['name'])}</div>
<div class="stage-wrap"><div id="stage"></div><div id="labels"></div><div class="loading" id="loading">LOADING MODEL</div>
<div class="hud"><div class="eyebrow"><b>●</b> {E(ONE[c['category']])}</div><h1>{E(c['name'])}</h1></div>
<aside class="info" id="info" aria-live="polite"><div class="t">Drag to rotate · scroll to zoom</div><h2>Tap a pin</h2><p>Every pin is labelled and coloured by what it does. The numbered dots are the parts on the board.</p></aside>
<div class="legend" id="legend"></div><div class="tools">{effect_btn}<button class="tbtn" id="reset" type="button">Reset view</button></div></div>

<section class="intro"><div><p class="lead">{E(c['summary'])}</p>
<div class="tg" style="display:flex;flex-wrap:wrap;gap:6px">{''.join(f'<span class="tag">{E(t)}</span>' for t in c.get('interfaces', []))}</div></div>
<dl class="facts">{facts}</dl></section>

<section class="sec"><div class="eyebrow"><b>●</b> Watch out</div><h2>Mistakes people make</h2><ul class="gotchas">{gotchas}</ul></section>

<section class="sec" id="pins"><div class="eyebrow"><b>●</b> {len(c['pins'])} pins</div><h2>Every pin</h2>
<div class="box scroll"><table class="pins"><thead><tr><th>Pin</th><th>Kind</th><th>What it does</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>
{wiring}
<section class="sec"><div class="eyebrow"><b>●</b> Code</div><h2>{E(c['code']['title'])}</h2>
<div class="code"><header>{E(Path(c['code']['file']).name)}{libline}<button class="copy" type="button">copy</button></header><pre><code>{highlight(code_src)}</code></pre></div>
<p class="note">Compiled for {E(c['code']['fqbn'])} with arduino-cli on every build.</p></section>

<section class="sec"><div class="eyebrow"><b>●</b> Sources</div><h2>Where every fact comes from</h2>
<ul class="sources">{sources}</ul><p class="note">About the model: {E(c['model_notes'])}</p></section>
</main>{FOOT}
<script type="application/json" id="data">{data}</script>
{IMPORTMAP}
<script type="module">
import {{ mountViewer }} from '../../assets/viewer.js';
const data = JSON.parse(document.getElementById('data').textContent);
const thumb = new URLSearchParams(location.search).has('thumb');
if (thumb) document.body.classList.add('thumb');
if (thumb && new URLSearchParams(location.search).has('clear')) document.body.classList.add('clear');
const rows = new Map([...document.querySelectorAll('tr[data-pin]')].map(r => [r.dataset.pin, r]));
const V = mountViewer({{ el: document.getElementById('stage'), labelsEl: document.getElementById('labels'), infoEl: document.getElementById('info'),
  legendEl: document.getElementById('legend'), data, modelUrl: 'model.glb', thumb,
  onSelect(id) {{ rows.forEach((r, k) => r.classList.toggle('on', k === id)); }} }});
V.ready.then(() => {{
  document.getElementById('loading').remove();
  const m = location.hash.match(/pin=([\\w]+)/); if (m) V.selectPin(m[1]);
}});
rows.forEach((r, id) => r.onclick = () => {{ V.selectPin(id); document.querySelector('.stage-wrap').scrollIntoView({{ behavior: 'smooth', block: 'center' }}); }});
document.getElementById('reset').onclick = () => location.reload();
const fx = document.getElementById('fx');
if (fx) fx.onclick = () => {{ const on = fx.getAttribute('aria-pressed') !== 'true'; fx.setAttribute('aria-pressed', String(on)); V.effects.forEach(e => e.on = on); }};
document.querySelector('.copy').onclick = e => {{ navigator.clipboard.writeText(document.querySelector('.code pre').innerText); e.target.textContent = 'copied'; setTimeout(() => e.target.textContent = 'copy', 1400); }};
</script></body></html>"""
    out = SITE / "components" / cid / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")


def main():
    comps = [check.load_all()[k] for k in sorted(check.load_all())]
    order = {k: i for i, k in enumerate(CAT)}
    comps.sort(key=lambda c: (order[c["category"]], c["name"]))
    by_id = {c["id"]: c for c in comps}
    boards = [c for c in comps if c["category"] == "board"]
    for c in comps:
        component_page(c, by_id, boards)
    gallery(comps)
    (SITE / "assets" / "favicon.svg").write_text(LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"'), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site: {len(comps)} component pages + gallery")


if __name__ == "__main__":
    main()
