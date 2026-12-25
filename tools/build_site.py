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


SITE_URL = "https://jsa-masterchief.github.io/iot-visualized/"


def head(title, desc, depth, path="", image=None, ld=None, noindex=False):
    """path: the page's path under SITE_URL (for canonical and share tags); image: absolute share image URL."""
    up = "../" * depth
    url = SITE_URL + path
    img = image or SITE_URL + "assets/og.png"
    social = (f'<link rel="canonical" href="{url}">'
              f'<meta property="og:type" content="website"><meta property="og:site_name" content="IoT Visualized">'
              f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">'
              f'<meta property="og:url" content="{url}"><meta property="og:image" content="{img}">'
              f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}">'
              f'<meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{img}">'
              f'<link rel="license" href="https://creativecommons.org/licenses/by-sa/4.0/">'
              + ('<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'))
    if ld:
        social += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>'
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title><meta name="description" content="{E(desc)}">'
            f'<meta name="theme-color" content="#09090b"><link rel="icon" href="{up}assets/favicon.svg">'
            f'{social}{FONTS}<link rel="stylesheet" href="{up}assets/style.css">'
            f'<link rel="manifest" href="{up}manifest.webmanifest">'
            f'<script>if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("{up}sw.js"))</script></head>')


def part_ld(c):
    """schema.org data for a part page: a TechArticle about the part, with breadcrumbs and the licence."""
    url = SITE_URL + f"components/{c['id']}/"
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "TechArticle", "headline": f"{c['name']} pinout in 3D", "description": c["summary"], "url": url,
         "image": url + "thumb.webp", "about": {"@type": "Thing", "name": c["name"]},
         "author": {"@type": "Person", "name": "JSA-Masterchief", "url": "https://github.com/JSA-Masterchief"},
         "license": "https://creativecommons.org/licenses/by-sa/4.0/", "isAccessibleForFree": True,
         "citation": [s["url"] for s in c["sources"]][:20]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Parts", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": CAT[c["category"]], "item": SITE_URL + f"?cat={c['category']}"},
            {"@type": "ListItem", "position": 3, "name": c["name"], "item": url}]}]}


def bar(depth):
    up = "../" * depth
    return (f'<header class="bar"><div class="wrap"><a class="brand" href="{up}">{LOGO}IoT Visualized</a>'
            f'<nav><a href="{up}#parts">Parts</a><a href="{up}compat/">Will it work?</a><a href="{up}plan/">Plan a build</a><a href="{up}projects/">Projects</a><a href="{up}#rules">How it stays right</a><a href="{REPO}">GitHub</a></nav></div></header>')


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
    page = head(f"IoT Visualized: interactive 3D pinouts for Arduino, ESP32, Raspberry Pi and {len(comps)} parts",
                f"IoT Visualized: free interactive 3D pinout diagrams for {len(comps)} Arduino, ESP32, Raspberry Pi Pico boards, sensors, chips and modules. Tap any pin to see what it does, sourced from the datasheet, with checked wiring and compiled sketches.", 0,
                path="", ld={"@context": "https://schema.org", "@type": "WebSite", "name": "IoT Visualized", "alternateName": ["IoT Visualised", "iot-visualized"], "url": SITE_URL,
                             "description": "Interactive 3D pinout diagrams for IoT boards, sensors and modules.",
                             "sameAs": ["https://github.com/JSA-Masterchief/iot-visualized"],
                             "author": {"@type": "Person", "name": "JSA-Masterchief", "url": "https://github.com/JSA-Masterchief"},
                             "license": "https://creativecommons.org/licenses/by-sa/4.0/",
                             "potentialAction": {"@type": "SearchAction", "target": SITE_URL + "?q={query}",
                                                 "query-input": "required name=query"}})
    page += f"""<body>{bar(0)}<main>
<section class="hero"><div class="wrap">
<div class="eyebrow"><b>●</b> IoT Visualized · 3D pinouts for Arduino, ESP32, Raspberry Pi and more</div>
<h1>Every pin,<br><span>in 3D.</span></h1>
<p class="lead">Interactive 3D pinout diagrams for {len(comps)} boards, sensors, chips and modules. Rotate a board, tap a pin, and see what it can do and the mistake people make with it. Every fact links to the datasheet it came from, every wiring example is checked by a script, and every sketch compiles.</p>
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


CAP_NAMES = {"adc": "ADC", "adc1": "ADC1", "adc2": "ADC2", "dac": "DAC", "pwm": "PWM", "touch": "Touch",
             "interrupt": "Interrupt", "wake": "Wake", "rtc": "RTC", "i2c_sda": "I2C SDA", "i2c_scl": "I2C SCL",
             "spi_sck": "SPI SCK", "spi_mosi": "SPI MOSI", "spi_miso": "SPI MISO", "spi_cs": "SPI CS",
             "uart_tx": "UART TX", "uart_rx": "UART RX", "i2s": "I2S", "can_tx": "CAN TX", "can_rx": "CAN RX",
             "usb_dp": "USB D+", "usb_dm": "USB D-", "jtag": "JTAG", "swd": "SWD", "led": "LED", "rgb_led": "RGB LED",
             "button": "Button", "strap": "Strapping", "flash": "Flash", "psram": "PSRAM",
             "input_only": "Input only", "output_only": "Output only"}


def cap_label(cap):
    return CAP_NAMES.get(cap, cap)


def merge_caps(c):
    """Copy pincaps.json data onto the pins (so the viewer and the table see it) and append its sources."""
    pc = c.get("_caps")
    if not pc:
        return
    base = len(c["sources"])
    for s in pc.get("sources", []):
        c["sources"].append(dict(s, used_for="pin capabilities: " + s["used_for"]))
    info = pc.get("pins", {})
    for p in c["pins"]:
        if p["id"] in info:
            p["caps"] = info[p["id"]].get("caps", [])
            if info[p["id"]].get("note"):
                p["capnote"] = info[p["id"]]["note"]
    c["_capsrc0"] = base


# ---------- wiring: one structure, drawn twice (a static SVG diagram, and 3D wires in assets/wire3d.js) ----------
WIRE_POWER, WIRE_GND = "#e5484d", "#8a8f98"
WIRE_SIG = ["#4fb3ff", "#f5a524", "#3ccf91", "#c47bff", "#ff7ab6", "#2dd4bf", "#facc15", "#fb923c", "#a3e635", "#60a5fa"]


def build_of(board, parts, wires):
    """board: component; parts: [(ref, component)]; wires: [(ref, pin, dest, via, tie)] with dest '@<boardpin>' or '<ref2>:<pin>'.
    Returns the shared structure: models to load, and wires with ends, colours and labels."""
    comp = {"@board": board, **{r: c for r, c in parts}}
    dup = {c["id"] for _, c in parts if sum(1 for _, d in parts if d["id"] == c["id"]) > 1}
    label = {"@board": board["name"], **{r: (f'{c["name"]} ({r.replace("_", " ").replace("-", " ")})' if c["id"] in dup else c["name"]) for r, c in parts}}
    pin = lambda key, pid: next(p for p in comp[key]["pins"] if p["id"] == pid)
    out, sig = [], 0
    for ref, pid, dest, via, tie in wires:
        a = pin(ref, pid)
        bkey, bpid = ("@board", dest[1:]) if dest.startswith("@") else tuple(dest.split(":", 1))
        b = pin(bkey, bpid)
        kinds = {a["kind"], b["kind"]}
        if "gnd" in kinds:
            col = WIRE_GND
        elif "power" in kinds:
            col = WIRE_POWER
        else:
            col = WIRE_SIG[sig % len(WIRE_SIG)]; sig += 1
        out.append({"a": [ref, pid], "b": [bkey, bpid], "color": col, "via": via, "tie": bool(tie),
                    "an": f'{label[ref]} {a["name"]}', "bn": f'{label[bkey]} {b["name"]}',
                    "apin": a["name"], "bpin": b["name"]})
    models = [{"key": "@board", "id": board["id"], "name": board["name"]}] + [{"key": r, "id": c["id"], "name": label[r]} for r, c in parts]
    return {"models": models, "wires": out}


def wiring_svg(build):
    """A readable wiring diagram: the board on the left, each part on the right, one coloured wire per connection.
    Resistors in a wire are drawn on it with their value. Works without JavaScript (and search engines can read it)."""
    W, BX, BW, PX, PW, ROW, HEAD, GAP = 760, 16, 210, 534, 210, 26, 40, 18
    names = {m["key"]: m["name"] for m in build["models"]}
    bpins, ppins = [], {}
    for w in build["wires"]:
        for key, pid, pname in ((w["a"][0], w["a"][1], w["apin"]), (w["b"][0], w["b"][1], w["bpin"])):
            if key == "@board":
                if pid not in [p for p, _ in bpins]: bpins.append((pid, pname))
            else:
                lst = ppins.setdefault(key, [])
                if pid not in [p for p, _ in lst]: lst.append((pid, pname))
    pos = {}
    y = HEAD + 14
    for pid, _ in bpins:
        pos[("@board", pid)] = (BX + BW, y); y += ROW
    bh = y - ROW + 22
    y, pblocks = 0, []
    for key, lst in ppins.items():
        top = y
        y += HEAD
        for pid, _ in lst:
            pos[(key, pid)] = (PX, y + 14); y += ROW
        pblocks.append((key, top, y - top + 8)); y += GAP + 8
    H = max(bh, y - GAP) + 12
    s = [f'<svg class="wdiag" viewBox="0 0 {W} {H}" role="img" aria-label="Wiring diagram: {E(names["@board"])} and {E(", ".join(names[k] for k in ppins))}" xmlns="http://www.w3.org/2000/svg">']
    s.append(f'<rect class="blk" x="{BX}" y="0" width="{BW}" height="{bh}" rx="10"/><text class="bt" x="{BX + 14}" y="26">{E(names["@board"])}</text>')
    for pid, pname in bpins:
        x, yy = pos[("@board", pid)]
        s.append(f'<text class="pn" x="{x - 14}" y="{yy + 4}" text-anchor="end">{E(pname)}</text><circle class="pd" cx="{x}" cy="{yy}" r="4"/>')
    for key, top, h in pblocks:
        s.append(f'<rect class="blk" x="{PX}" y="{top}" width="{PW}" height="{h}" rx="10"/><text class="bt" x="{PX + 14}" y="{top + 26}">{E(names[key])}</text>')
        for pid, pname in ppins[key]:
            x, yy = pos[(key, pid)]
            s.append(f'<text class="pn" x="{x + 14}" y="{yy + 4}">{E(pname)}</text><circle class="pd" cx="{x}" cy="{yy}" r="4"/>')
    for w in build["wires"]:
        (x1, y1), (x2, y2) = pos[tuple(w["a"])], pos[tuple(w["b"])]
        if x1 > x2: (x1, y1), (x2, y2) = (x2, y2), (x1, y1)
        if x1 == x2:          # part to part: loop out into the gap
            d = f"M{x1},{y1} C{x1 - 110},{y1} {x2 - 110},{y2} {x2},{y2}"; mx, my = x1 - 83, (y1 + y2) / 2
        else:
            d = f"M{x1},{y1} C{x1 + 150},{y1} {x2 - 150},{y2} {x2},{y2}"; mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        tip = f'{w["an"]} to {w["bn"]}' + (f', through a {w["via"]} resistor' if w["via"] else "") + (" (tied)" if w["tie"] else "")
        g = [f'<g class="wr"><title>{E(tip)}</title><path d="{d}" stroke="{w["color"]}"/>']
        if w["via"]:
            g.append(f'<g transform="translate({mx:.1f},{my:.1f})"><rect class="res" x="-15" y="-6" width="30" height="12" rx="4"/>'
                     f'<rect x="-8" y="-6" width="3" height="12" fill="#8b5a2b"/><rect x="-1" y="-6" width="3" height="12" fill="#c0392b"/>'
                     f'<rect x="6" y="-6" width="3" height="12" fill="#d4a017"/><text class="rv" y="-11" text-anchor="middle">{E(w["via"])}</text></g>')
        s.append("".join(g) + "</g>")
    s.append("</svg>")
    return "".join(s)


def wiring_section(build, base, title="Wiring diagram"):
    """The diagram plus a 3D view that loads only when asked (two or more models are a lot to fetch up front)."""
    data = json.dumps(build, ensure_ascii=False).replace("</", "<\\/")
    return f"""<section class="sec wiring-views"><div class="eyebrow"><b>●</b> Wiring</div><h2>{E(title)}</h2>
<div class="vtabs" role="tablist"><button type="button" role="tab" aria-selected="true" data-v="2d">Diagram</button><button type="button" role="tab" aria-selected="false" data-v="3d">3D wiring</button></div>
<div class="wview" data-v="2d">{wiring_svg(build)}</div>
<div class="wview" data-v="3d" hidden><div class="w3d"><div class="loading">LOADING MODELS</div></div><p class="note">Drag to rotate, scroll to zoom. Hover a wire in the list below to light it up.</p></div>
<script type="application/json" class="wbuild">{data}</script></section>""", f"""<script type="module">
import {{ mountWiring }} from '{base}assets/wire3d.js';
const sec = document.querySelector('.wiring-views');
const build = JSON.parse(sec.querySelector('.wbuild').textContent);
let api = null;
sec.querySelectorAll('.vtabs button').forEach(b => b.onclick = async () => {{
  sec.querySelectorAll('.vtabs button').forEach(x => x.setAttribute('aria-selected', String(x === b)));
  sec.querySelectorAll('.wview').forEach(v => v.hidden = v.dataset.v !== b.dataset.v);
  if (b.dataset.v === '3d' && !api) api = mountWiring({{ el: sec.querySelector('.w3d'), build, base: '{base}' }});
}});
if (new URLSearchParams(location.search).get('view') === '3d') {{ sec.querySelector('.vtabs [data-v="3d"]').click(); sec.scrollIntoView({{ block: 'start' }}); }}
document.querySelectorAll('[data-wi]').forEach(li => {{
  li.onmouseenter = () => {{ api && api.highlight(+li.dataset.wi); sec.querySelectorAll('.wr')[+li.dataset.wi]?.classList.add('hot'); }};
  li.onmouseleave = () => {{ api && api.highlight(-1); sec.querySelectorAll('.wr.hot').forEach(x => x.classList.remove('hot')); }};
}});
</script>"""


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
        tg += "".join(f'<span class="tag cap">{E(cap_label(t))}</span>' for t in p.get("caps", []))
        capnote = f'<p class="capnote">{E(p["capnote"])}</p>' if p.get("capnote") else ""
        rows.append(f'<tr data-pin="{p["id"]}"><td>{E(p["name"])}</td><td><span class="k"><i style="background:{colors[p["kind"]]}"></i>{from_kind[p["kind"]]}</span></td>'
                    f'<td>{E(p["text"])}{capnote}{f"<div class=tg>{tg}</div>" if tg else ""}</td></tr>')

    wiring, wjs, pbuild = "", "", None
    if c.get("wiring"):
        pins = {p["id"]: p for p in c["pins"]}
        ws = []
        for w in c["wiring"]:
            bid, _, bp = w["to"].partition(":")
            b = comps_by_id[bid]
            bpin = next(p for p in b["pins"] if p["id"] == bp)
            probs = check.check_wire(c, pins[w["pin"]], b, bpin, dict(w, supply_v=check.supply_of(c, comps_by_id)))
            badge = '<span class="badge ok">checked ✓</span>' if not probs else f'<span class="badge bad" title="{E("; ".join(probs))}">fails check</span>'
            wi = sum(1 for x in c["wiring"][:len(ws)] if x["to"].partition(":")[0] == c["wiring"][0]["to"].partition(":")[0])
            wattr = f' data-wi="{wi}"' if bid == c["wiring"][0]["to"].partition(":")[0] else ""
            ws.append(f'<div class="wire"{wattr}><span>{E(pins[w["pin"]]["name"])}</span><span class="arrow">→</span>'
                      f'<span><a href="../{bid}/#pin={bp}">{E(b["name"])}</a> · {E(bpin["name"])}'
                      f'{(" <span class=via>via " + E(w["via"]) + "</span>") if w.get("via") else ""}'
                      f'{" <span class=via>tied</span>" if w.get("tie") else ""}</span>{badge}</div>')
        good, care = [], []
        for b, probs, notes in compat(c, boards):
            if probs:
                care.append(f'<div class="row"><span class="badge bad">needs care</span><div><b><a href="../{b["id"]}/">{E(b["name"])}</a></b>'
                            + "".join(f"<p>{E(x)}</p>" for x in probs) + "</div></div>")
            else:
                good.append(f'<a class="cb" href="../{b["id"]}/" title="{E("; ".join(notes)) or "Direct connection is fine."}">{E(b["name"])}</a>')
        crow = []
        if good:
            crow.append(f'<div class="cgroup"><div class="ch"><span class="badge ok">works</span> Connects directly to {len(good)} of {len(good) + len(care)} boards</div>'
                        f'<div class="cbs">{"".join(good)}</div></div>')
        if care:
            crow.append(f'<details class="cgroup"><summary><span class="badge bad">needs care</span> {len(care)} boards need a level shifter, divider or other change</summary>{"".join(care)}</details>')
        wiring = f"""<section class="sec"><div class="eyebrow"><b>●</b> Wiring</div><h2>Hook it up</h2>
<div class="two"><div><div class="wires">{''.join(ws)}</div><p class="note">Each wire above is run through the same checker that guards the build: voltage, pin role, and pins that must be left alone.</p></div>
<div><div class="compat">{''.join(crow)}</div></div></div></section>"""
        bid0 = c["wiring"][0]["to"].partition(":")[0]
        same = [w for w in c["wiring"] if w["to"].partition(":")[0] == bid0]
        pbuild = build_of(comps_by_id[bid0], [("part", c)],
                          [("part", w["pin"], "@" + w["to"].partition(":")[2], w.get("via"), w.get("tie")) for w in same])
        wsec, wjs = wiring_section(pbuild, "../../", f"{c['name']} wired to the {comps_by_id[bid0]['name']}")
        wiring += wsec

    sources = "".join(f'<li><a href="{E(s["url"])}" rel="noopener">{E(s["label"])}</a><span>used for: {E(s["used_for"])}</span></li>' for s in c["sources"])
    libs = c["code"].get("libraries") or []
    libline = f'<span>libraries: {E(", ".join(libs))}</span>' if libs else f'<span>{E(c["code"]["fqbn"])}</span>'
    data = json.dumps({k: c[k] for k in ("id", "name", "pins", "parts", "camera", "effect") if k in c}, ensure_ascii=False).replace("</", "<\\/")
    effect_btn = '<button class="tbtn" id="fx" aria-pressed="true" type="button">Sound pulse</button>' if c.get("effect") == "ultrasonic" else ""
    diagram = wokwi_from_build(pbuild) if pbuild and c["category"] != "board" else None
    wokwi_link = ""
    if diagram:
        (SITE / "components" / cid).mkdir(parents=True, exist_ok=True)
        wiring += simulate_section(diagram, libs, SITE / "components" / cid)
        wokwi_link = (f'<a href="wokwi-diagram.json" download="diagram.json" title="Start a new Wokwi project for the same board, '
                      f'replace its diagram.json with this file and paste the sketch">simulate in Wokwi (diagram.json)</a>')
    page = head(f"{c['name']} pinout: interactive 3D diagram · IoT Visualized",
                f"{c['name']} pinout in 3D: what every one of its {len(c['pins'])} pins does, from the datasheet. " + c["summary"], 2, path=f"components/{cid}/",
                image=SITE_URL + f"components/{cid}/thumb.webp", ld=part_ld(c))
    page += f"""<body>{bar(2)}<main class="wrap">
<div class="crumbs"><a href="../../">Parts</a> / {E(CAT[c['category']])} / {E(c['name'])}</div>
<div class="stage-wrap"><div id="stage"></div><div id="labels"></div><div class="loading" id="loading">LOADING MODEL</div>
<div class="hud"><div class="eyebrow"><b>●</b> {E(ONE[c['category']])}</div><h1>{E(c['name'])}</h1></div>
<aside class="info" id="info" aria-live="polite"><div class="t">Drag to rotate · scroll to zoom</div><h2>Tap a pin</h2><p>Every pin is labelled and coloured by what it does. The numbered dots are the parts on the board.</p></aside>
<div class="legend" id="legend"></div><div class="tools">{effect_btn}<button class="tbtn" id="reset" type="button">Reset view</button></div></div>

<section class="intro"><div><p class="lead">{E(c['summary'])}</p>
<div class="tg" style="display:flex;flex-wrap:wrap;gap:6px">{''.join(f'<span class="tag">{E(t)}</span>' for t in c.get('interfaces', []))}</div></div>
<dl class="facts">{facts}</dl></section>
<nav class="downloads" aria-label="Downloads"><span>Download</span><a href="model.glb" download="{cid}.glb">3D model (.glb)</a><a href="../../api/parts/{cid}.json" download="{cid}.json">pin data (.json)</a><a href="card.html">printable pinout card</a>{wokwi_link}<span class="lic">CC BY-SA 4.0: credit IoT Visualized</span></nav>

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
</script>{wjs}</body></html>"""
    out = SITE / "components" / cid / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")


CREDIT = "IoT Visualized by JSA-Masterchief, https://jsa-masterchief.github.io/iot-visualized/ (CC BY-SA 4.0)"
PUBLIC = ("id", "name", "category", "summary", "interfaces", "logic_v", "max_input_v", "specs", "pins", "parts",
          "gotchas", "wiring", "sources", "model_notes", "code")


def write_api(comps):
    """Open data: api/parts.json (index) and api/parts/<id>.json (one part), each carrying its licence and credit line."""
    d = SITE / "api" / "parts"
    d.mkdir(parents=True, exist_ok=True)
    meta = {"license": "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)", "credit": CREDIT}
    index = []
    for c in comps:
        part = {k: c[k] for k in PUBLIC if k in c}
        part["url"] = SITE_URL + f"components/{c['id']}/"
        part["model"] = SITE_URL + f"components/{c['id']}/model.glb"
        (d / f"{c['id']}.json").write_text(json.dumps(dict(meta, part=part), ensure_ascii=False, indent=1), encoding="utf-8")
        index.append({"id": c["id"], "name": c["name"], "category": c["category"], "summary": c["summary"],
                      "pins": len(c["pins"]), "interfaces": c.get("interfaces", []), "url": part["url"],
                      "data": SITE_URL + f"api/parts/{c['id']}.json"})
    (SITE / "api" / "parts.json").write_text(json.dumps(dict(meta, count=len(index), parts=index), ensure_ascii=False), encoding="utf-8")
    boards = {c["id"]: {k: c[k] for k in ("id", "name", "max_input_v", "logic_v", "pins") if k in c}
              for c in comps if c["category"] == "board"}
    (SITE / "api" / "boards.json").write_text(json.dumps(dict(meta, boards=boards), ensure_ascii=False), encoding="utf-8")


def compat_page(n_parts, n_boards):
    page = head("Will it work? Board and part compatibility · IoT Visualized",
                f"Check whether any of {n_parts} parts can connect directly to any of {n_boards} boards: supply voltage, "
                "logic levels and signal limits, with the same rules the site's checker uses.", 1, path="compat/")
    page += f"""<body>{bar(1)}<main class="wrap tool">
<div class="eyebrow"><b>●</b> Will it work?</div><h1>Board + part compatibility</h1>
<p class="lead">Pick a board and a part. You get the same answer the build's checker gives: supply voltage, logic levels, and outputs that would overload a pin.</p>
<form class="pick" onsubmit="return false"><label>Board<input id="board" list="boards" placeholder="Arduino UNO R3" autocomplete="off"></label>
<label>Part<input id="part" list="parts" placeholder="BME280, HC-SR04, 74HC595..." autocomplete="off"></label>
<button id="go" type="button">Check</button><datalist id="boards"></datalist><datalist id="parts"></datalist></form>
<div id="result" aria-live="polite"></div></main>{FOOT}
<script type="module" src="../assets/compat.js"></script></body></html>"""
    d = SITE / "compat"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")


def project_pages(projects, by_id):
    """projects/ index and one page per guided build (data checked by tools/check.py check_project)."""
    root = SITE / "projects"
    root.mkdir(exist_ok=True)
    cards = []
    for pid, pj in projects.items():
        board = by_id[pj["board"]]
        refs = {p["ref"]: by_id[p["id"]] for p in pj["parts"]}
        bp = {q["id"]: q for q in board["pins"]}
        parts_html = "".join(
            f'<a class="pchip" href="../../components/{c["id"]}/"><img src="../../components/{c["id"]}/thumb.webp" alt="" width="96" height="72" loading="lazy">'
            f'<span>{E(c["name"])}</span></a>' for c in [board, *refs.values()])
        rows = []
        for w in pj["wiring"]:
            ref, _, pin = w["from"].partition(":")
            sp = next(q for q in refs[ref]["pins"] if q["id"] == pin)
            extra = f' <span class="via">via {E(w["via"])}</span>' if w.get("via") else ""
            if ":" in w["to"]:                                   # part-to-part wire
                r2, _, p2 = w["to"].partition(":")
                tp = next(q for q in refs[r2]["pins"] if q["id"] == p2)
                dest = f'{E(refs[r2]["name"])} {E(tp["name"])}'
            else:
                dest = E(bp[w["to"]]["name"])
            rows.append([ref, sp["name"], dest, extra])
        wl = []
        for w in pj["wiring"]:
            ref, _, pin = w["from"].partition(":")
            wl.append((ref, pin, w["to"] if ":" in w["to"] else "@" + w["to"], w.get("via"), w.get("tie")))
        bld = build_of(board, list(refs.items()), wl)
        wsec, wjs = wiring_section(bld, "../../", "Wiring diagram") if bld["wires"] else ("", "")
        nm = {m["key"]: m["name"] for m in bld["models"]}
        rows = [f'<tr data-wi="{i}"><td><span class="k"><i style="background:{bld["wires"][i]["color"]}"></i>{E(nm[ref])}</span></td><td>{E(pn)}</td><td>{dest}{extra}</td></tr>'
                for i, (ref, pn, dest, extra) in enumerate(rows)]
        steps = "".join(f"<li>{E(s)}</li>" for s in pj["steps"])
        code_src = (ROOT / "projects" / pid / pj["code"]["file"]).read_text(encoding="utf-8")
        libs = pj["code"].get("libraries") or []
        plan = f'../../plan/?board={pj["board"]}&parts={",".join(p["id"] for p in pj["parts"])}'
        page = head(f"{pj['title']} · IoT Visualized projects", pj["summary"], 2, path=f"projects/{pid}/")
        page += f"""<body>{bar(2)}<main class="wrap tool">
<div class="crumbs"><a href="../">Projects</a> / {E(pj['title'])}</div>
<div class="eyebrow"><b>●</b> {E(pj['level'])} project</div><h1>{E(pj['title'])}</h1><p class="lead">{E(pj['summary'])}</p>
<div class="pchips">{parts_html}</div>
{wsec}
<section class="sec"><h2>Every wire</h2><div class="box scroll"><table class="pins"><thead><tr><th>Part</th><th>Pin</th><th>Connects to ({E(board['name'])} pin or another part)</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p class="note">Every wire is run through the same checker that guards the part pages. <a href="{plan}">Open this build in the planner</a> to change pins.</p></section>
<section class="sec"><h2>Steps</h2><ol class="steps">{steps}</ol></section>
<!--SIM-->
<section class="sec"><h2>Code</h2><div class="code"><header>{E(Path(pj['code']['file']).name)}<span>{E(', '.join(libs) if libs else pj['code']['fqbn'])}</span><button class="copy" type="button">copy</button></header><pre><code>{highlight(code_src)}</code></pre></div>
<p class="note">Compiled for {E(pj['code']['fqbn'])} with arduino-cli on every build.</p></section>
</main>{FOOT}
<script>document.querySelector('.copy').onclick=e=>{{navigator.clipboard.writeText(document.querySelector('.code pre').innerText);e.target.textContent='copied';setTimeout(()=>e.target.textContent='copy',1400)}}</script>
{IMPORTMAP}{wjs}</body></html>"""
        (root / pid).mkdir(exist_ok=True)
        page = page.replace("<!--SIM-->", simulate_section(wokwi_from_build(bld), libs, root / pid))
        (root / pid / "index.html").write_text(page, encoding="utf-8")
        thumb = next(iter(refs.values()), board)["id"]          # a board-only project shows the board
        cards.append(f'<a class="card" href="{pid}/"><img class="thumb" src="../components/{thumb}/thumb.webp" alt="" loading="lazy" width="800" height="600">'
                     f'<div class="body"><div class="cat">{E(pj["level"])} · {E(board["name"])}</div><h3>{E(pj["title"])}</h3><p>{E(pj["summary"])}</p></div></a>')
    page = head("Projects: guided builds with checked wiring · IoT Visualized",
                f"{len(projects)} guided builds: every wire checked by the site's rules, every sketch compiled.", 1, path="projects/")
    page += f"""<body>{bar(1)}<main class="wrap tool wide"><div class="eyebrow"><b>●</b> Projects</div><h1>Guided builds</h1>
<p class="lead">Small builds that combine parts from the site. Every wire passes the same checks as the part pages, and every sketch compiles.</p>
<div class="grid">{''.join(cards) or '<p class="note">Projects are on the way.</p>'}</div></main>{FOOT}</body></html>"""
    (root / "index.html").write_text(page, encoding="utf-8")


def plan_page():
    page = head("Plan a build: pin planner and wiring checker · IoT Visualized",
                "Pick a board, add parts, and get a pin assignment that is checked wire by wire with the site's rules, "
                "plus a starter Arduino sketch.", 1, path="plan/")
    page += f"""<body>{bar(1)}<main class="wrap tool wide">
<div class="eyebrow"><b>●</b> Plan a build</div><h1>Pin planner + wiring checker</h1>
<p class="lead">Choose a board and add your parts. Pins are assigned for you (I2C and SPI on the board's default pins, analog outputs on ADC pins, boot and flash pins avoided), and you can change any of them. Every connection is checked as you go, and you get a starter sketch.</p>
<form class="pick" onsubmit="return false"><label>Board<input id="board" list="boards" autocomplete="off"></label>
<label>Add a part<input id="part" list="parts" placeholder="BME280, SG90 servo, 74HC595..." autocomplete="off"></label>
<button id="add" type="button">Add</button><datalist id="boards"></datalist><datalist id="parts"></datalist></form>
<div class="plan-grid"><div id="plan" aria-live="polite"></div>
<aside class="code"><header>starter sketch<button class="copy" id="copy" type="button">copy sketch</button></header><pre><code id="sketch"></code></pre></aside></div>
</main>{FOOT}
<script type="module" src="../assets/planner.js"></script></body></html>"""
    d = SITE / "plan"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")


def write_sitemap(comps):
    urls = [SITE_URL, SITE_URL + "compat/", SITE_URL + "plan/", SITE_URL + "projects/"]
    urls += [SITE_URL + f"projects/{p}/" for p in check.load_projects()] + [SITE_URL + f"components/{c['id']}/" for c in comps]
    today = __import__("datetime").date.today().isoformat()
    body = "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>'
                                      f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>', encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")


WOKWI = json.loads((ROOT / "tools" / "wokwi_map.json").read_text(encoding="utf-8"))["parts"] if (ROOT / "tools" / "wokwi_map.json").exists() else {}


WOKWI_COLORS = ["green", "blue", "orange", "purple", "gold", "cyan", "magenta", "limegreen", "violet", "brown"]


def ohms(via):
    """'220 Ohm' -> '220', '10 kOhm' -> '10000', '4.7k' -> '4700'. None when the text isn't a plain resistor value."""
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*([kKmM]?)\s*(?:ohms?|Ω)?\s*", str(via), re.I)
    if not m:
        return None
    v = float(m.group(1)) * {"": 1, "k": 1e3, "m": 1e6}[m.group(2).lower()]
    return str(int(v)) if v == int(v) else str(v)


def wokwi_from_build(build):
    """A Wokwi diagram.json for a build (part page example or project), when every part and pin maps to Wokwi.
    Resistors in a wire become real Wokwi resistors. Returns None rather than guess at anything unmapped."""
    ids = {m["key"]: m["id"] for m in build["models"]}
    if any(i not in WOKWI for i in ids.values()):
        return None
    wid = {k: ("board" if k == "@board" else re.sub(r"[^a-z0-9]", "", k.lower()) or "p") for k in ids}
    parts, x = [], 0
    for m in build["models"]:
        e = WOKWI[m["id"]]
        top, left = (0, 0) if m["key"] == "@board" else (-220, x)
        if m["key"] != "@board": x += 130
        parts.append({"type": e["type"], "id": wid[m["key"]], "top": top, "left": left, "attrs": dict(e.get("attrs", {}))})
    conns, sig, nres = [], 0, 0
    for w in build["wires"]:
        ea, eb = WOKWI[ids[w["a"][0]]]["pins"], WOKWI[ids[w["b"][0]]]["pins"]
        pa, pb = ea.get(w["a"][1]), eb.get(w["b"][1])
        if not pa or not pb:
            return None
        col = "red" if w["color"] == WIRE_POWER else "black" if w["color"] == WIRE_GND else WOKWI_COLORS[sig % len(WOKWI_COLORS)]
        if w["color"] not in (WIRE_POWER, WIRE_GND): sig += 1
        A, B = f'{wid[w["a"][0]]}:{pa}', f'{wid[w["b"][0]]}:{pb}'
        if w["via"]:
            val = ohms(w["via"])
            if not val:
                return None                     # a capacitor or a divider: not a single resistor, don't guess
            nres += 1
            parts.append({"type": "wokwi-resistor", "id": f"r{nres}", "top": -110, "left": 40 + nres * 60, "rotate": 90, "attrs": {"value": val}})
            conns += [[A, f"r{nres}:1", col, []], [f"r{nres}:2", B, col, []]]
        else:
            conns.append([A, B, col, []])
    return {"version": 1, "author": "IoT Visualized (CC BY-SA 4.0)", "editor": "wokwi", "parts": parts, "connections": conns}


WOKWI_NEW = {"wokwi-arduino-uno": "arduino-uno", "wokwi-arduino-nano": "arduino-nano", "wokwi-arduino-mega": "arduino-mega",
             "wokwi-esp32-devkit-v1": "esp32", "wokwi-pi-pico": "pi-pico"}


def simulate_section(diagram, libs, outdir):
    """Write diagram.json (+ libraries.txt) next to the page and return a 'Simulate it' section, or '' if there's no diagram."""
    if not diagram:
        return ""
    (outdir / "wokwi-diagram.json").write_text(json.dumps(diagram, indent=1), encoding="utf-8")
    libfile = ""
    if libs:
        (outdir / "libraries.txt").write_text("\n".join(libs) + "\n", encoding="utf-8")
        libfile = '<a class="btn" href="libraries.txt" download="libraries.txt">libraries.txt</a>'
    new = WOKWI_NEW.get(diagram["parts"][0]["type"])
    open_link = f'<a class="btn primary" href="https://wokwi.com/projects/new/{new}" target="_blank" rel="noopener">Open a new Wokwi project</a>' if new else ""
    return f"""<section class="sec"><div class="eyebrow"><b>●</b> Simulate</div><h2>Try it in your browser first</h2>
<div class="simbox"><div class="simbtns">{open_link}<a class="btn" href="wokwi-diagram.json" download="diagram.json">diagram.json</a>{libfile}</div>
<ol class="steps"><li>Open a new Wokwi project for this board (the button opens one in a new tab).</li>
<li>In Wokwi, replace the contents of <code>diagram.json</code> with the downloaded file: the parts and every wire appear{', with the resistors' if any(x["type"] == "wokwi-resistor" for x in diagram["parts"]) else ''}.</li>
<li>Paste the sketch below into <code>sketch.ino</code>{'. Add a <code>libraries.txt</code> file with the downloaded contents so Wokwi installs the libraries' if libs else ''}.</li>
<li>Press the green play button.</li></ol>
<p class="note">Wokwi is a free online simulator run by a separate company. Its parts are close stand-ins: the mapping notes for each part are in <a href="https://github.com/JSA-Masterchief/iot-visualized/blob/main/tools/wokwi_map.json">wokwi_map.json</a>.</p></div></section>"""


def card_page(c):
    """A one-page printable pinout card (A4 or Letter): pins with roles and capabilities, key specs, top mistakes."""
    cid = c["id"]
    rows = "".join(
        f'<tr><td class="pn">{E(p["name"])}</td><td>{E(KIND_SHORT.get(p["kind"], p["kind"]))}</td>'
        f'<td>{E(", ".join(cap_label(x) for x in p.get("caps", [])))}</td></tr>' for p in c["pins"])
    specs = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}</dd>" for k, v in c["specs"][:8])
    gotchas = "".join(f"<li>{E(g)}</li>" for g in c["gotchas"][:3])
    page = head(f"{c['name']} pinout card · IoT Visualized", f"Printable pinout card for the {c['name']}.", 2, noindex=True,
                path=f"components/{cid}/card.html", image=SITE_URL + f"components/{cid}/thumb.webp")
    page += f"""<body class="card-page"><main class="pcard">
<header><div><div class="eyebrow">IoT Visualized · {E(ONE[c['category']])}</div><h1>{E(c['name'])}</h1><p>{E(c['summary'])}</p></div>
<img src="thumb.webp" alt="" width="240" height="180"></header>
<div class="cols"><table class="ctab"><thead><tr><th>Pin</th><th>Kind</th><th>Can also do</th></tr></thead><tbody>{rows}</tbody></table>
<div><dl class="cfacts">{specs}</dl><h2>Watch out</h2><ul>{gotchas}</ul></div></div>
<footer>{E(CREDIT)} · {E(SITE_URL)}components/{cid}/ · sources listed on the part page</footer>
<button class="print" type="button" onclick="print()">Print</button></main></body></html>"""
    (SITE / "components" / cid / "card.html").write_text(page, encoding="utf-8")


KIND_SHORT = {"power": "Power", "gnd": "Ground", "gpio": "GPIO", "analog": "Analog", "input": "Input only",
              "strap": "Strapping", "flash": "Flash", "uart": "USB serial", "ctl": "Reset/enable", "sig_in": "In",
              "sig_out": "Out", "io": "I/O", "nc": "NC", "lead": "Lead", "anode": "Anode", "cathode": "Cathode"}


def main():
    loaded = check.load_all()
    comps = [loaded[k] for k in sorted(loaded)]
    for c in comps:
        merge_caps(c)
    order = {k: i for i, k in enumerate(CAT)}
    comps.sort(key=lambda c: (order[c["category"]], c["name"]))
    by_id = {c["id"]: c for c in comps}
    boards = [c for c in comps if c["category"] == "board"]
    for c in comps:
        component_page(c, by_id, boards)
        card_page(c)
    gallery(comps)
    write_api(comps)
    compat_page(len(comps), len(boards))
    plan_page()
    projects = check.load_projects()
    project_pages(projects, by_id)
    write_sitemap(comps)
    (SITE / "assets" / "favicon.svg").write_text(LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"'), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site: {len(comps)} component pages + gallery")


if __name__ == "__main__":
    main()
