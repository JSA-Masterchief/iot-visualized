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
import chip_ui  # noqa: E402  (pin-trap badges and table for board pages)
import guides  # noqa: E402  (pin guides, wiring guides, comparisons, contributors)
import toolhub  # noqa: E402  (tool screenshots: home grid, /tools/, menu, action bars)

SITE = ROOT / "site"
REPO = "https://github.com/JSA-Masterchief/iot-visualized"
CAT = {"board": "Boards", "sensor": "Sensors", "module": "Modules", "output": "Outputs", "display": "Displays",
       "wireless": "Wireless", "power": "Power", "ic": "Chips", "basic": "Basics"}
ONE = {"board": "Board", "sensor": "Sensor", "module": "Module", "output": "Output", "display": "Display",
       "wireless": "Wireless", "power": "Power", "ic": "Chip", "basic": "Basic"}
E = html.escape

_FONT_CSS = ("https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;1,9..144,400;1,9..144,500"
             "&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap")
# the font stylesheet is loaded without blocking the first paint (text shows in the fallback font, then swaps: font-display=swap)
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         f'<link href="{_FONT_CSS}" rel="stylesheet" media="print" onload="this.media=\'all\'"><noscript><link href="{_FONT_CSS}" rel="stylesheet"></noscript>')
# Optional visitor counter. Leave "provider" empty and no tracking code is added to any page. To switch it on, set
# "provider": "goatcounter" and "code": "<your goatcounter code>" in tools/analytics.json and rebuild (see CONTRIBUTING.md, "Visitor statistics").
# GoatCounter: free for non-commercial sites, no cookies, no personal data. The snippet is skipped for visitors whose browser sends
# Do Not Track or Global Privacy Control, and it is never added to the embed pages' iframes (those are static files, not built here).
ANALYTICS = {"provider": "", "code": ""}
ANALYTICS_FILE = ROOT / "tools" / "analytics.json"          # the owner's switch: same two keys, overrides the (empty) defaults here


def analytics_snippet():
    cfg = dict(ANALYTICS)
    if ANALYTICS_FILE.exists():
        cfg.update(json.loads(ANALYTICS_FILE.read_text(encoding="utf-8")))
    prov, code = str(cfg.get("provider", "")).strip().lower(), str(cfg.get("code", "")).strip().lower()
    if not prov or not code:
        return ""
    if prov != "goatcounter":
        raise SystemExit(f'ANALYTICS provider "{prov}" is not supported (only "goatcounter")')
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", code):
        raise SystemExit(f'ANALYTICS code "{code}": a GoatCounter code is letters, digits and hyphens only')
    # official snippet: <script data-goatcounter="https://CODE.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>,
    # added here by a loader so Do Not Track / Global Privacy Control visitors are never counted (count.js has no DNT check of its own)
    return ('<script>(function(n){if(n.doNotTrack==="1"||window.doNotTrack==="1"||n.msDoNotTrack==="1"||n.globalPrivacyControl)return;'
            'var s=document.createElement("script");s.async=true;s.src="https://gc.zgo.at/count.js";'
            f's.setAttribute("data-goatcounter","https://{code}.goatcounter.com/count");document.head.appendChild(s)}})(navigator)</script>')


IMPORTMAP = ('<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",'
             '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>')
LOGO = ('<svg viewBox="0 0 24 24" fill="none" stroke="#c9a45c" stroke-width="1.4" aria-hidden="true">'
        '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 6V3M12 6V3M15 6V3M9 21v-3M12 21v-3M15 21v-3M6 9H3M6 12H3M6 15H3M21 9h-3M21 12h-3M21 15h-3"/>'
        '<circle cx="12" cy="12" r="2.2" fill="#c9a45c" stroke="none"/></svg>')


_3 = "https://cdn.jsdelivr.net/npm/three@0.160.0/"
VIEWER_PRELOAD = (IMPORTMAP,) + tuple(f'<link rel="modulepreload" href="{_3}{f}" crossorigin>' for f in ("build/three.module.js", "examples/jsm/controls/OrbitControls.js", "examples/jsm/loaders/GLTFLoader.js", "examples/jsm/libs/meshopt_decoder.module.js", "examples/jsm/environments/RoomEnvironment.js"))   # the part page's hero is 3D: start these now
# The import map must come BEFORE any modulepreload: once a module fetch starts, Chrome ignores a later import map and
# bare "three" imports fail (seen on the 2nd page opened in a tab, when the preloads come from cache). Part pages carry it
# in <head> via VIEWER_PRELOAD and not again in <body>.
CDN_HINT = '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>'      # pages that load three.js
SITE_URL = "https://jsa-masterchief.github.io/iot-visualized/"


def head(title, desc, depth, path="", image=None, ld=None, noindex=False, cdn=False, preload=()):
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
            f'{social}{FONTS}{CDN_HINT if cdn else ""}{"".join(preload)}<link rel="stylesheet" href="{up}assets/style.css">'
            f'<link rel="manifest" href="{up}manifest.webmanifest">'
            f'{analytics_snippet()}'
            f'<script>if("serviceWorker" in navigator)addEventListener("load",()=>{{navigator.serviceWorker.register("{up}sw.js");import("{up}assets/offline.js").catch(()=>0)}})</script></head>')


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


N_PARTS = 0              # set in main(); shown in the header search box
PROJ_USES = {}           # part id -> [(project id, title)], set in main()


def bar(depth):
    """Site header: brand, a search box that works without JavaScript (it submits to the catalogue), and the main menu."""
    up = "../" * depth
    return (f'<header class="bar"><div class="wrap"><a class="brand" href="{up}">{LOGO}IoT Visualized</a>'
            f'<form class="hsearch" action="{up}parts/" role="search"><input type="search" name="q" '
            f'placeholder="Search {N_PARTS:,} parts" aria-label="Search parts" autocomplete="off"></form>'
            f'<nav aria-label="Main"><a href="{up}parts/">Parts</a><a href="{up}projects/">Projects</a>'
            f'<a class="hl" href="{up}build/">Build</a><a href="{up}pins/">Pins</a>{toolhub.menu(up)}'
            f'<a class="gh" href="{REPO}">GitHub</a></nav></div></header>')


def foot(depth):
    up = "../" * depth
    cats = "".join(f'<li><a href="{up}parts/?cat={k}">{v}</a></li>' for k, v in list(CAT.items())[:6])
    return (f'<footer class="site-foot"><div class="wrap fcols">'
            f'<div class="fbrand"><a class="brand" href="{up}">{LOGO}IoT Visualized</a>'
            f'<p>Interactive 3D pinouts. Every pin from a datasheet, every wire checked, every sketch compiled.</p></div>'
            f'<div><h4>Explore</h4><ul><li><a href="{up}parts/">All parts</a></li><li><a href="{up}projects/">Projects</a></li>{cats}</ul></div>'
            f'{toolhub.foot_col(up)}'
            f'<div><h4>Guides</h4><ul><li><a href="{up}pins/">Which pins can I use?</a></li><li><a href="{up}wire/">Part + board wiring</a></li>'
            f'<li><a href="{up}compare/">Compare boards</a></li><li><a href="{up}contributors/">Contributors</a></li></ul></div>'
            f'<div><h4>About</h4><ul><li><a href="{up}#how">How it stays right</a></li><li><a href="{REPO}#using-this-project">How to credit</a></li>'
            f'<li><a href="{REPO}/blob/main/CONTRIBUTING.md">Contribute</a></li><li><a href="{REPO}/issues/new/choose">Report a mistake</a></li></ul></div>'
            f'</div><div class="wrap flegal"><span>© JSA-Masterchief · content <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="license">CC BY-SA 4.0</a>, '
            f'code MIT</span><a href="{REPO}">Source on GitHub</a></div></footer>')


FOOT = "<!--FOOT-->"     # pages write this marker; write_page() swaps in foot(depth)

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


POPULAR_BOARDS = ["arduino-uno-r3", "esp32-devkitc", "raspberry-pi-pico", "arduino-nano", "esp32-s3-devkitc-1",
                  "raspberry-pi-pico-w", "arduino-uno-r4-wifi", "nucleo-f401re"]
POPULAR_PARTS = ["hc-sr04", "dht22", "bme280", "mpu6050", "ds18b20", "servo-sg90", "ws2812b", "74hc595"]
FEATURED_PROJECTS = ["rgb-colour-mixer", "knight-rider-595", "esp32-bme280-web-dashboard", "ultrasonic-distance-lcd",
                     "esp32-wifi-web-led", "pico-pwm-led-fade", "temperature-alarm", "simon-says"]
CAT_BLURB = {"board": "Arduino, ESP32, Pico, STM32 and more", "sensor": "Temperature, motion, light, distance",
             "module": "Breakouts, HATs and add-ons", "output": "Motors, relays, buzzers, LEDs",
             "display": "OLED, LCD and e-paper", "wireless": "Radios and transceivers", "power": "Regulators and supplies",
             "ic": "Logic, memory, drivers, op-amps", "basic": "Resistors, diodes, transistors, buttons"}


def card(c, up):
    tags = "".join(f'<span class="tag">{E(t)}</span>' for t in c.get("interfaces", [])[:3])
    v = f'<span class="tag v">{c["logic_v"]:g} V logic</span>' if c.get("logic_v") else ""
    ifs = " ".join(norm(t).replace(" ", "") for t in c.get("interfaces", []))
    return (f'<a class="card" href="{up}components/{c["id"]}/" data-cat="{c["category"]}" data-id="{c["id"]}" '
            f'data-if="{E(ifs)}" data-v="{c.get("logic_v") or ""}" data-name="{E(norm(c["name"] + " " + c["id"]))}">'
            f'<img class="thumb" src="{up}components/{c["id"]}/thumb.webp" alt="3D model of the {E(c["name"])}" loading="lazy" decoding="async" width="800" height="600">'
            f'<div class="body"><div class="cat">{E(ONE[c["category"]])} · {len(c["pins"])} pins</div>'
            f'<h3>{E(c["name"])}</h3><p>{E(c["summary"])}</p><div class="foot">{v}{tags}</div></div></a>')


def mini(c, up):
    return (f'<a class="mini" href="{up}components/{c["id"]}/"><img src="{up}components/{c["id"]}/thumb.webp" alt="" loading="lazy" width="160" height="120">'
            f'<span><b>{E(c["name"])}</b><small>{E(ONE[c["category"]])} · {len(c["pins"])} pins</small></span></a>')


def pcard(pid, pj, by_id, up):
    board = by_id[pj["board"]]
    thumb = next((p["id"] for p in pj["parts"]), board["id"])
    fam = board_family(board)
    return (f'<a class="card projcard" href="{up}projects/{pid}/" data-fam="{fam}" data-level="{E(pj["level"])}">'
            f'<img class="thumb" src="{up}components/{thumb}/thumb.webp" alt="" loading="lazy" width="800" height="600">'
            f'<div class="body"><div class="cat">{E(pj["level"])} · {E(board["name"])}</div><h3>{E(pj["title"])}</h3><p>{E(pj["summary"])}</p></div></a>')


def board_family(b):
    i = b["id"]
    if i.startswith(("esp32", "lolin", "um-", "m5-", "seeed-xiao-esp", "dfrobot-", "adafruit-feather-esp", "adafruit-qt-py-esp",
                     "sparkfun-thing", "waveshare-esp", "arduino-nano-esp32")) or "esp32" in i or "esp8266" in i:
        return "ESP32 / ESP8266"
    if "pico" in i or "rp2040" in i or "rp2350" in i:
        return "Raspberry Pi Pico / RP2040"
    if i.startswith("raspberry-pi"):
        return "Raspberry Pi"
    if i.startswith("nucleo") or "stm32" in i:
        return "STM32"
    if i.startswith("arduino") or i.startswith("sparkfun-pro"):
        return "Arduino"
    return "Adafruit, SparkFun and others"


def home(comps, projects, by_id):
    n_pins = sum(len(c["pins"]) for c in comps)
    n_wires = sum(len(c.get("wiring", [])) for c in comps)
    n_src = sum(len(c["sources"]) for c in comps)
    counts = {k: sum(1 for c in comps if c["category"] == k) for k in CAT}
    rep = {}
    for c in comps:
        rep.setdefault(c["category"], c["id"])
    for i in POPULAR_BOARDS[:1] + POPULAR_PARTS:
        if i in by_id:
            rep[by_id[i]["category"]] = i
    tiles = "".join(
        f'<a class="tile" href="parts/?cat={k}"><img src="components/{rep[k]}/thumb.webp" alt="" loading="lazy" width="160" height="120">'
        f'<span><b>{CAT[k]}</b><small>{counts[k]} · {E(CAT_BLURB[k])}</small></span></a>'
        for k in CAT if counts.get(k))
    boards = "".join(mini(by_id[i], "") for i in POPULAR_BOARDS if i in by_id)
    parts = "".join(mini(by_id[i], "") for i in POPULAR_PARTS if i in by_id)
    feat = [p for p in FEATURED_PROJECTS if p in projects][:6]
    projs = "".join(pcard(p, projects[p], by_id, "") for p in feat)
    page = head(f"IoT Visualized: interactive 3D pinouts for Arduino, ESP32, Raspberry Pi and {len(comps)} parts",
                f"IoT Visualized: free interactive 3D pinout diagrams for {len(comps)} Arduino, ESP32, Raspberry Pi Pico boards, sensors, chips and modules. Tap any pin to see what it does, sourced from the datasheet, with checked wiring and compiled sketches.", 0,
                path="", ld={"@context": "https://schema.org", "@type": "WebSite", "name": "IoT Visualized", "alternateName": ["IoT Visualised", "iot-visualized"], "url": SITE_URL,
                             "description": "Interactive 3D pinout diagrams for IoT boards, sensors and modules.",
                             "sameAs": ["https://github.com/JSA-Masterchief/iot-visualized"],
                             "author": {"@type": "Person", "name": "JSA-Masterchief", "url": "https://github.com/JSA-Masterchief"},
                             "license": "https://creativecommons.org/licenses/by-sa/4.0/",
                             "potentialAction": {"@type": "SearchAction", "target": SITE_URL + "parts/?q={query}",
                                                 "query-input": "required name=query"}})
    page += f"""<body class="home">{bar(0)}<main>
<section class="hero"><div class="wrap">
<div class="eyebrow"><b>●</b> 3D pinouts for Arduino, ESP32, Raspberry Pi and more</div>
<h1>Every pin,<br><span>in 3D.</span></h1>
<p class="lead">Interactive 3D pinout diagrams for {len(comps):,} boards, sensors, chips and modules. Rotate a board, tap a pin, and see what it does, which mistake people make with it, and the datasheet it came from.</p>
<div class="ctas"><a class="btn primary big" href="build/">Open the Circuit Builder</a><a class="btn big" href="projects/">Try a project</a><a class="ctalink" href="#tools">See everything you can do ↓</a></div>
<form class="bigsearch" action="parts/" role="search"><input type="search" name="q" placeholder="Search parts, pins or specs: ESP32, i2c 3.3v, 74hc595, servo" aria-label="Search parts" autocomplete="off"><button type="submit">Search</button></form>
<div class="stats"><span class="stat"><b>{len(comps):,}</b> parts</span><span class="stat"><b>{n_pins:,}</b> pins explained</span><span class="stat"><b>{n_wires:,}</b> wires checked</span><span class="stat"><b>{n_src:,}</b> sources cited</span><span class="stat"><b>{len(projects)}</b> projects</span></div>
</div></section>

{toolhub.home_section("", len(comps), len(guides.S.get("boards", [])), len(projects), projects)}

<section class="wrap band"><div class="bandhead"><h2>Browse by category</h2><a href="parts/">All {len(comps):,} parts →</a></div>
<div class="tiles">{tiles}</div></section>

<section class="wrap band"><div class="bandhead"><h2>Popular boards</h2><a href="parts/?cat=board">All boards →</a></div>
<div class="minis">{boards}</div></section>

<section class="wrap band"><div class="bandhead"><h2>Popular parts</h2><a href="parts/?cat=sensor">All sensors →</a></div>
<div class="minis">{parts}</div></section>

<section class="wrap band"><div class="bandhead"><h2>Projects to try</h2><a href="projects/">All {len(projects)} projects →</a></div>
<div class="grid three">{projs}</div></section>

<section class="rules" id="how"><div class="wrap">
<div class="eyebrow"><b>●</b> How it stays right</div><h2>Built so it can't lie to you</h2>
<ol>
<li><b>Facts have sources</b>Every pin explanation and spec comes from a datasheet or official drawing, linked on the part's page with what it was used for.</li>
<li><b>Models match the data</b>Each model is built by a Blender script from published dimensions. The checker fails if a pin in the data has no place on the model.</li>
<li><b>Wiring is checked</b>Every example is tested against the pins' voltages and roles: 5 V into a 3.3 V pin, an input-only pin driven, a flash pin used, an LED with no resistor: all fail the build.</li>
<li><b>Code compiles</b>Every sketch is compiled for its board with arduino-cli before it ships.</li>
</ol>
<p class="note">Found a mistake? <a href="{REPO}/issues/new/choose">Report it on GitHub</a>: every fix is checked the same way.</p></div></section>
</main>{FOOT}</body></html>"""
    (SITE / "index.html").write_text(page, encoding="utf-8")


def parts_page(comps):
    """The catalogue: sidebar filters (category, interface, logic level), search, sort, and 48 results at a time."""
    root = SITE / "parts"
    root.mkdir(exist_ok=True)
    counts = {k: sum(1 for c in comps if c["category"] == k) for k in CAT}
    ifc = {}
    for c in comps:
        for t in c.get("interfaces", []):
            key = norm(t).replace(" ", "")
            if key:
                ifc.setdefault(key, [t, 0])[1] += 1
    top_if = sorted(ifc.items(), key=lambda kv: -kv[1][1])[:10]
    cat_opts = (f'<label><input type="radio" name="cat" value="all" checked><span>All parts</span><em>{len(comps)}</em></label>'
                + "".join(f'<label><input type="radio" name="cat" value="{k}"><span>{CAT[k]}</span><em>{counts[k]}</em></label>'
                          for k in CAT if counts.get(k)))
    if_opts = "".join(f'<label><input type="checkbox" name="if" value="{E(k)}"><span>{E(v[0])}</span><em>{v[1]}</em></label>' for k, v in top_if)
    v_opts = ('<label><input type="radio" name="v" value="" checked><span>Any</span></label>'
              '<label><input type="radio" name="v" value="3.3"><span>3.3 V</span></label>'
              '<label><input type="radio" name="v" value="5"><span>5 V</span></label>')
    cards = "".join(card(c, "../") for c in comps)
    page = head(f"All {len(comps):,} parts: boards, sensors, chips and modules in 3D · IoT Visualized",
                f"Browse {len(comps):,} parts with interactive 3D pinouts: filter by category, interface (I2C, SPI, UART) and logic level.",
                1, path="parts/")
    page += f"""<body>{bar(1)}<main class="wrap catalog">
<div class="crumbs"><a href="../">Home</a> / Parts</div>
<div class="cathead"><h1>Parts</h1><p class="count" aria-live="polite"></p></div>
<div class="catgrid">
<aside class="facets" aria-label="Filters">
<details open><summary>Category</summary><div class="opts" data-f="cat">{cat_opts}</div></details>
<details open><summary>Interface</summary><div class="opts" data-f="if">{if_opts}</div></details>
<details open><summary>Logic level</summary><div class="opts" data-f="v">{v_opts}</div></details>
<button type="button" class="clear" hidden>Clear filters</button>
</aside>
<section class="results">
<div class="toolbar"><input class="search" type="search" placeholder="Search parts, pins or specs  ( / )" aria-label="Search parts" autocomplete="off" spellcheck="false">
<label class="sort">Sort <select aria-label="Sort"><option value="rel">Best match</option><option value="az">Name A to Z</option><option value="pins">Most pins</option></select></label>
<button type="button" class="ftoggle" aria-expanded="false">Filters</button></div>
<div class="grid">{cards}</div>
<p class="empty" hidden>Nothing matches. Try fewer words, or clear the filters.</p>
<div class="more"><button type="button" hidden>Show more</button></div>
</section></div></main>{FOOT}
<script src="../assets/catalog.js" defer></script></body></html>"""
    (root / "index.html").write_text(page, encoding="utf-8")
    idx = {c["id"]: search_text(c) for c in comps}
    data = json.dumps(idx, ensure_ascii=False, separators=(",", ":"))
    (root / "search.json").write_text(data, encoding="utf-8")
    (SITE / "search.json").write_text(data, encoding="utf-8")       # kept for anything linking the old path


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


def wiring_section(build, base, title="Wiring diagram", pid=None, anchor=None):
    """The diagram plus a 3D view that loads only when asked (two or more models are a lot to fetch up front)."""
    data = json.dumps(build, ensure_ascii=False).replace("</", "<\\/")
    # project pages get a Simulate panel under the 3D view (assets/sim-ui.js checks at run time whether firmware was built)
    sim_js = (f"import('{base}assets/sim-ui.js').then(m => m.attachSim({{ api, build, base: '{base}', pid: {json.dumps(pid)}, "
              f"el: sec.querySelector('.wview[data-v=\"3d\"]') }}));" if pid else "")
    return f"""<section class="sec wiring-views"{f' id="{anchor}"' if anchor else ''}><div class="eyebrow"><b>●</b> Wiring</div><h2>{E(title)}</h2>
<div class="vtabs" role="tablist"><button type="button" role="tab" aria-selected="true" data-v="2d">Diagram</button><button type="button" role="tab" aria-selected="false" data-v="3d">3D wiring</button></div>
<div class="wview" data-v="2d">{wiring_svg(build)}</div>
<div class="wview" data-v="3d" hidden><div class="w3d"><div class="loading">LOADING MODELS</div></div><p class="note">Drag to rotate, scroll to zoom. Hover a wire in the list below to light it up.</p></div>
<script type="application/json" class="wbuild">{data}</script></section>""", f"""<script type="module">
const sec = document.querySelector('.wiring-views');
const build = JSON.parse(sec.querySelector('.wbuild').textContent);
let api = null, loading = false;
sec.querySelectorAll('.vtabs button').forEach(b => b.onclick = async () => {{
  sec.querySelectorAll('.vtabs button').forEach(x => x.setAttribute('aria-selected', String(x === b)));
  sec.querySelectorAll('.wview').forEach(v => v.hidden = v.dataset.v !== b.dataset.v);
  if (b.dataset.v === '3d' && !api && !loading) {{
    loading = true;     // three.js (1.3 MB) and the models are fetched here, on the first click, not when the page opens
    const {{ mountWiring }} = await import('{base}assets/wire3d.js');
    api = mountWiring({{ el: sec.querySelector('.w3d'), build, base: '{base}' }});
    {sim_js}
  }}
}});
if (new URLSearchParams(location.search).get('view') === '3d') {{ sec.querySelector('.vtabs [data-v="3d"]').click(); sec.scrollIntoView({{ block: 'start' }}); }}
document.querySelectorAll('[data-wi]').forEach(li => {{
  li.onmouseenter = () => {{ api && api.highlight(+li.dataset.wi); sec.querySelectorAll('.wr')[+li.dataset.wi]?.classList.add('hot'); }};
  li.onmouseleave = () => {{ api && api.highlight(-1); sec.querySelectorAll('.wr.hot').forEach(x => x.classList.remove('hot')); }};
}});
</script>"""


_HIST = None


def history(cid):
    """[(date, subject)] of the commits that touched components/<cid>/, newest first (one git call for all parts)."""
    global _HIST
    if _HIST is None:
        import subprocess
        _HIST = {}
        try:
            out = subprocess.run(["git", "log", "--format=@%cs%x09%s", "--name-only", "--", "components"],
                                 cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        except OSError:
            out = ""
        cur = None
        for line in out.splitlines():
            if line.startswith("@"):
                d, _, subj = line[1:].partition(chr(9))
                cur = (d, subj)
            elif line.startswith("components/") and cur:
                k = line.split("/")[1]
                if not _HIST.get(k) or _HIST[k][-1] != cur:
                    _HIST.setdefault(k, []).append(cur)
    return _HIST.get(cid, [])


def trust_block(cid, name):
    """Last-updated date, recent changes and a pre-filled 'report a mistake' link for a part page."""
    from urllib.parse import quote
    h = history(cid)
    report = (f"{REPO}/issues/new?template=wrong_fact.yml&labels=wrong+fact"
              f"&title={quote('[fact] ' + cid + ': ')}&part={quote(SITE_URL + 'components/' + cid + '/')}")
    hist = "".join(f"<li><time>{E(d)}</time> {E(s)}</li>" for d, s in h[:5])
    when = f"Last updated <time>{E(h[0][0])}</time>. " if h else ""
    more = f' <a href="{REPO}/commits/main/components/{cid}" rel="noopener">Full history</a>' if h else ""
    return (f'<div class="trust"><p>{when}Spotted something wrong on the {E(name)} page? '
            f'<a class="report" href="{E(report)}" rel="noopener">Report a mistake</a> with a source, and it gets fixed.{more}</p>'
            + (f'<details><summary>Recent changes</summary><ul class="hist">{hist}</ul></details>' if hist else "") + "</div>")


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
        tg += chip_ui.badges(p)
        cn = p.get("capnote") or ""
        cw = set(re.findall(r"[a-z0-9]+", cn.lower())); tw = set(re.findall(r"[a-z0-9]+", p["text"].lower()))
        capnote = f'<p class="capnote">{E(cn)}</p>' if cn and len(cw - tw) > max(2, len(cw) // 3) else ""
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
        wiring = f"""<section class="sec" id="wiring"><div class="eyebrow"><b>●</b> Wiring</div><h2>Hook it up</h2>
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
    uses = PROJ_USES.get(cid, [])
    glinks = guides.page_links(c)
    used = glinks + ("" if not uses else
            f'<section class="sec" id="projects"><div class="eyebrow"><b>●</b> Projects</div><h2>Projects that use the {E(c["name"])}</h2>'
            f'<ul class="uses">{"".join(f"<li><a href=../../projects/{p}/>{E(t)}</a></li>" for p, t in uses)}</ul></section>')
    links = [("overview", "Overview"), ("mistakes", "Mistakes"), ("pins", "Pins")]
    if c.get("_chip"): links.append(("careful", "Pin traps"))
    if wiring: links.append(("wiring", "Wiring"))
    if diagram: links.append(("simulate", "Simulate"))
    links.append(("code", "Code"))
    if glinks: links.append(("guides", "Guides"))
    if uses: links.append(("projects", f"Projects ({len(uses)})"))
    links.append(("sources", "Sources"))
    subnav = '<nav class="subnav" aria-label="On this page">' + "".join(f'<a href="#{a}">{t}</a>' for a, t in links) + "</nav>"
    page = head(f"{c['name']} pinout: interactive 3D diagram · IoT Visualized",
                f"{c['name']} pinout in 3D: what every one of its {len(c['pins'])} pins does, from the datasheet. " + c["summary"], 2, path=f"components/{cid}/",
                image=SITE_URL + f"components/{cid}/thumb.webp", ld=part_ld(c), cdn=True, preload=VIEWER_PRELOAD)
    page += f"""<body>{bar(2)}<main class="wrap">
<div class="crumbs"><a href="../../">Home</a> / <a href="../../parts/">Parts</a> / <a href="../../parts/?cat={c['category']}">{E(CAT[c['category']])}</a> / {E(c['name'])}</div>
<div class="stage-wrap"><div id="stage"></div><div id="labels"></div><div class="loading" id="loading">LOADING MODEL</div>
<div class="hud"><div class="eyebrow"><b>●</b> {E(ONE[c['category']])}</div><h1>{E(c['name'])}</h1></div>
<aside class="info" id="info" aria-live="polite"><div class="t">Drag to rotate · scroll to zoom</div><h2>Tap a pin</h2><p>Every pin is labelled and coloured by what it does. The numbered dots are the parts on the board.</p></aside>
<div class="legend" id="legend"></div><div class="tools">{effect_btn}<a class="tbtn" href="../../build/?add={cid}" title="Add this part to a new circuit in the Circuit Builder">Open in Builder</a><button class="tbtn" id="reset" type="button">Reset view</button></div></div>

{toolhub.part_links(c, sys.modules[__name__], guides)}
{subnav}
<section class="intro" id="overview"><div><p class="lead">{E(c['summary'])}</p>
<div class="tg" style="display:flex;flex-wrap:wrap;gap:6px">{''.join(f'<span class="tag">{E(t)}</span>' for t in c.get('interfaces', []))}</div></div>
<dl class="facts">{facts}</dl></section>
<nav class="downloads" aria-label="Downloads"><span>Download</span><a href="model.glb" download="{cid}.glb">3D model (.glb)</a><a href="../../api/parts/{cid}.json" download="{cid}.json">pin data (.json)</a><a href="card.html">printable pinout card</a>{wokwi_link}<span class="lic">CC BY-SA 4.0: credit IoT Visualized</span></nav>

<section class="sec" id="mistakes"><div class="eyebrow"><b>●</b> Watch out</div><h2>Mistakes people make</h2><ul class="gotchas">{gotchas}</ul></section>

<section class="sec" id="pins"><div class="eyebrow"><b>●</b> {len(c['pins'])} pins</div><h2>Every pin</h2>
<div class="box scroll"><table class="pins"><thead><tr><th>Pin</th><th>Kind</th><th>What it does</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>
{chip_ui.section(c)}
{wiring}
<section class="sec" id="code"><div class="eyebrow"><b>●</b> Code</div><h2>{E(c['code']['title'])}</h2>
<div class="code"><header>{E(Path(c['code']['file']).name)}{libline}<button class="copy" type="button">copy</button></header><pre><code>{highlight(code_src)}</code></pre></div>
<p class="note">Compiled for {E(c['code']['fqbn'])} with arduino-cli on every build.</p></section>

{used}
<section class="sec" id="sources"><div class="eyebrow"><b>●</b> Sources</div><h2>Where every fact comes from</h2>
<ul class="sources">{sources}</ul><p class="note">About the model: {E(c['model_notes'])}</p>
{guides.credit_html(c)}{trust_block(c['id'], c['name'])}</section>
</main>{FOOT}
<script type="application/json" id="data">{data}</script>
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
        if c.get("_chip"): part["chip"] = c["_chip"]          # chip facts: name, sources, chip-wide limits (pin traps are on the pins)
        part["url"] = SITE_URL + f"components/{c['id']}/"
        part["model"] = SITE_URL + f"components/{c['id']}/model.glb"
        (d / f"{c['id']}.json").write_text(json.dumps(dict(meta, part=part), ensure_ascii=False, indent=1), encoding="utf-8")
        index.append({"id": c["id"], "name": c["name"], "category": c["category"], "summary": c["summary"],
                      "pins": len(c["pins"]), "interfaces": c.get("interfaces", []), "url": part["url"],
                      "data": SITE_URL + f"api/parts/{c['id']}.json"})
    (SITE / "api" / "parts.json").write_text(json.dumps(dict(meta, count=len(index), parts=index), ensure_ascii=False), encoding="utf-8")
    boards = {c["id"]: {k: c[k] for k in ("id", "name", "max_input_v", "logic_v", "interfaces", "pins") if k in c}
              for c in comps if c["category"] == "board"}
    for b in boards.values():                      # the planner only needs what each trap is (rules.js pinAdvice), not its prose
        b["pins"] = [dict(p, traps=[{k: t[k] for k in ("kind", "sev", "title")} for t in p["traps"]]) if p.get("traps") else p for p in b["pins"]]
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
        wsec, wjs = wiring_section(bld, "../../", "Wiring diagram", pid=pid, anchor="wiring") if bld["wires"] else ("", "")
        nm = {m["key"]: m["name"] for m in bld["models"]}
        rows = [f'<tr data-wi="{i}"><td><span class="k"><i style="background:{bld["wires"][i]["color"]}"></i>{E(nm[ref])}</span></td><td>{E(pn)}</td><td>{dest}{extra}</td></tr>'
                for i, (ref, pn, dest, extra) in enumerate(rows)]
        steps = "".join(f"<li>{E(s)}</li>" for s in pj["steps"])
        code_src = (ROOT / "projects" / pid / pj["code"]["file"]).read_text(encoding="utf-8")
        libs = pj["code"].get("libraries") or []
        plan = f'../../plan/?board={pj["board"]}&parts={",".join(p["id"] for p in pj["parts"])}'
        page = head(f"{pj['title']} · IoT Visualized projects", pj["summary"], 2, path=f"projects/{pid}/", cdn=True)
        page += f"""<body>{bar(2)}<main class="wrap tool">
<div class="crumbs"><a href="../">Projects</a> / {E(pj['title'])}</div>
<div class="eyebrow"><b>●</b> {E(pj['level'])} project</div><h1>{E(pj['title'])}</h1><p class="lead">{E(pj['summary'])}</p>{guides.credit_html(pj)}
{toolhub.project_bar(pid, pj, board["name"])}
<div class="pchips">{parts_html}</div>
<nav class="subnav" aria-label="On this page"><a href="#wiring">Wiring</a><a href="#wiring" data-go="sim">Simulate</a><a href="#wires">Every wire</a><a href="#steps">Steps</a><a href="#code">Code</a><a href="#simulate">Wokwi</a></nav>
{wsec}
<section class="sec" id="wires"><h2>Every wire</h2><div class="box scroll"><table class="pins"><thead><tr><th>Part</th><th>Pin</th><th>Connects to ({E(board['name'])} pin or another part)</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p class="note">Every wire is run through the same checker that guards the part pages. <a href="{plan}">Open this build in the planner</a> to change pins.</p></section>
<section class="sec" id="steps"><h2>Steps</h2><ol class="steps">{steps}</ol></section>
<!--SIM-->
<section class="sec" id="code"><h2>Code</h2><div class="code"><header>{E(Path(pj['code']['file']).name)}<span>{E(', '.join(libs) if libs else pj['code']['fqbn'])}</span><button class="copy" type="button">copy</button></header><pre><code>{highlight(code_src)}</code></pre></div>
<p class="note">Compiled for {E(pj['code']['fqbn'])} with arduino-cli on every build.</p></section>
</main>{FOOT}
<script>document.querySelector('.copy').onclick=e=>{{navigator.clipboard.writeText(document.querySelector('.code pre').innerText);e.target.textContent='copied';setTimeout(()=>e.target.textContent='copy',1400)}}</script>
{IMPORTMAP}{wjs}{toolhub.PROJECT_JS}</body></html>"""
        (root / pid).mkdir(exist_ok=True)
        page = page.replace("<!--SIM-->", simulate_section(wokwi_from_build(bld), libs, root / pid))
        (root / pid / "index.html").write_text(page, encoding="utf-8")
        cards.append((board_family(board), pj["level"], pcard(pid, pj, by_id, "../")))
    page = head("Projects: guided builds with checked wiring · IoT Visualized",
                f"{len(projects)} guided builds: every wire checked by the site's rules, every sketch compiled.", 1, path="projects/")
    fams = sorted({f for f, _, _ in cards}, key=lambda f: (-sum(1 for x in cards if x[0] == f), f))
    levels = sorted({l for _, l, _ in cards})
    fchips = ('<button class="chip" aria-pressed="true" data-fam="all">All boards</button>'
              + "".join(f'<button class="chip" aria-pressed="false" data-fam="{E(f)}">{E(f)} <em>{sum(1 for x in cards if x[0] == f)}</em></button>' for f in fams))
    lchips = ('<button class="chip" aria-pressed="true" data-level="all">Any level</button>'
              + "".join(f'<button class="chip" aria-pressed="false" data-level="{E(l)}">{E(l.capitalize())}</button>' for l in levels))
    groups = "".join(f'<section class="pgroup" data-fam="{E(f)}"><h2>{E(f)} <em>{sum(1 for x in cards if x[0] == f)}</em></h2>'
                     f'<div class="grid three">{"".join(h for ff, _, h in cards if ff == f)}</div></section>' for f in fams)
    page += f"""<body>{bar(1)}<main class="wrap tool wide">
<div class="crumbs"><a href="../">Home</a> / Projects</div>
<div class="eyebrow"><b>●</b> Projects</div><h1>Guided builds</h1>
<p class="lead">{len(projects)} small builds that combine parts from the site. Each has a wiring diagram, 3D wiring, steps and a sketch that compiles, and every wire passes the same checks as the part pages.</p>
<div class="pfilters"><div class="chips" role="group" aria-label="Board">{fchips}</div><div class="chips" role="group" aria-label="Level">{lchips}</div></div>
{groups or '<p class="note">Projects are on the way.</p>'}
<p class="empty" hidden>No projects match these filters.</p></main>{FOOT}
<script>
(()=>{{const st={{fam:'all',level:'all'}};
const apply=()=>{{let any=false;document.querySelectorAll('.pgroup').forEach(g=>{{let n=0;g.querySelectorAll('.projcard').forEach(c=>{{const ok=(st.fam==='all'||c.dataset.fam===st.fam)&&(st.level==='all'||c.dataset.level===st.level);c.hidden=!ok;if(ok)n++;}});g.hidden=!n;if(n)any=true;}});document.querySelector('.empty').hidden=any;}};
document.querySelectorAll('.pfilters .chip').forEach(b=>b.onclick=()=>{{const k=b.dataset.fam!==undefined?'fam':'level';st[k]=b.dataset[k];b.parentElement.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));apply();}});}})();
</script></body></html>"""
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


def write_builder_data(projects):
    """api/projects.json (every project's parts and wires) and api/wokwi.json (the Wokwi mapping): what the Circuit Builder
    loads in the browser for "Open in Builder" and "Export to Wokwi"."""
    d = SITE / "api"
    d.mkdir(exist_ok=True)
    pj = {pid: {"title": p["title"], "board": p["board"], "parts": [{"ref": x["ref"], "id": x["id"]} for x in p["parts"]],
                "wiring": [{k: w[k] for k in ("from", "to", "via", "tie") if w.get(k)} for w in p["wiring"]]}
          for pid, p in projects.items()}
    (d / "projects.json").write_text(json.dumps(pj, ensure_ascii=False), encoding="utf-8")
    wk = {"parts": {k: {"type": v["type"], "pins": v["pins"], **({"attrs": v["attrs"]} if v.get("attrs") else {})} for k, v in WOKWI.items()},
          "new": WOKWI_NEW, "source": "tools/wokwi_map.json"}
    (d / "wokwi.json").write_text(json.dumps(wk, ensure_ascii=False), encoding="utf-8")


def builder_page():
    page = head("Circuit Builder: wire any parts together in 3D · IoT Visualized",
                f"Build any circuit from {N_PARTS:,} parts in 3D: drag parts, click pin to pin, and every wire is checked live. "
                "Netlist, bill of materials, share by link, export to Wokwi.", 1, path="build/", cdn=True)
    page += f"""<body class="bd-page">{bar(1)}<main class="bd" id="bd">
<div class="bd-bar" role="toolbar" aria-label="Builder tools">
<input id="bd-name" class="bd-name" value="Untitled circuit" aria-label="Circuit name" maxlength="80" autocomplete="off">
<div class="seg" role="group" aria-label="Tool"><button type="button" id="t-move" aria-pressed="true" title="Drag parts across the floor (V)">Move</button><button type="button" id="t-wire" aria-pressed="false" title="Click a pin, then another pin (W)">Wire</button></div>
<div class="seg" role="group" aria-label="View"><button type="button" id="v-3d" aria-pressed="true">3D</button><button type="button" id="v-2d" aria-pressed="false">Diagram</button><button type="button" id="v-sch" aria-pressed="false">Schematic</button></div>
<div class="grp"><button type="button" id="b-rot" disabled title="Rotate the selected part (R)">Rotate</button><button type="button" id="b-del" disabled title="Delete the selection (Delete)">Delete</button><button type="button" id="b-undo" disabled title="Undo (Ctrl+Z)">Undo</button>
<button type="button" id="b-fit" title="Frame everything (F)">Fit</button><button type="button" id="b-top" title="Look straight down">Top</button></div>
<select id="b-proj" aria-label="Load a project"><option value="">Load a project…</option></select>
<details class="menu bd-file"><summary>File</summary><div class="menu-pop">
<button type="button" data-do="new"><b>New circuit</b><span>Clear the stage</span></button>
<button type="button" data-do="save"><b>Save as JSON</b><span>Download this circuit to keep or send</span></button>
<button type="button" data-do="open"><b>Open JSON…</b><span>Load a saved circuit</span></button>
<button type="button" data-do="share"><b>Copy share link</b><span>The whole circuit is in the link</span></button></div></details></div>
<div class="bd-grid" id="bd-grid" data-tab="checks">
<aside class="bd-side bd-pane" data-pane="parts" id="bd-side" aria-label="Parts">
<div class="srch"><input id="q" type="search" placeholder="Search {N_PARTS:,} parts: BME280, servo, ESP32…" aria-label="Search parts" autocomplete="off"></div>
<div class="chips" id="cats" role="group" aria-label="Category"></div>
<div class="cnt"><span id="res-n"></span></div>
<ul class="results" id="results"></ul><div class="more" id="more" hidden><button type="button">Show more</button></div>
<h3 class="ph">On the stage <em id="placed-n">0</em></h3><ul class="placed" id="placed"></ul></aside>
<section class="bd-stage" id="bd-stage" data-tool="move" aria-label="Circuit">
<div id="bd-3d" class="bd-3d"></div><div id="bd-2d" class="bd-2d" hidden></div><div id="bd-sch" class="bd-2d bd-sch" hidden></div>
<div id="bd-hint" class="bd-hint" hidden role="status"></div>
<div id="bd-empty" class="bd-empty"><div><h2>Start with a board</h2><p>Search for a board in the parts list, add parts, then switch to <b>Wire</b> and click a pin and then another pin. Every wire is checked against the datasheet data as you draw it.</p>
<p class="ex">Or open a ready-made circuit: <button type="button" data-ex="rgb-colour-mixer">RGB colour mixer</button><button type="button" data-ex="ultrasonic-distance-lcd">Ultrasonic + LCD</button><button type="button" data-ex="knight-rider-595">Knight Rider (74HC595)</button></p></div></div>
<div id="bd-tip" class="bd-tip" hidden></div><div id="bd-card" class="bd-card" hidden></div>
<div id="bd-toast" class="bd-toast" role="status" aria-live="polite"></div></section>
<aside class="bd-panel" aria-label="Circuit details">
<div class="bd-tabs" role="tablist" aria-label="Panels"><button type="button" role="tab" id="tab-parts" data-tab="parts" aria-selected="false" class="only-narrow">Parts</button>
<button type="button" role="tab" id="tab-checks" data-tab="checks" aria-selected="true">Checks <span class="n"></span></button><button type="button" role="tab" data-tab="wires" aria-selected="false">Wires</button>
<button type="button" role="tab" data-tab="nets" aria-selected="false">Netlist</button><button type="button" role="tab" data-tab="bom" aria-selected="false">BOM</button>
<button type="button" role="tab" data-tab="sketch" aria-selected="false">Sketch</button><button type="button" role="tab" data-tab="export" aria-selected="false">Export</button></div>
<div class="bd-pane" data-pane="checks"><div id="checks" aria-live="polite"></div></div>
<div class="bd-pane" data-pane="wires" hidden><form id="wform" onsubmit="return false"><div id="wform-parts" class="wf"></div></form><ul class="wlist" id="wlist"></ul></div>
<div class="bd-pane" data-pane="nets" hidden><div id="nets"></div><div class="row"><button type="button" data-do="netlist" class="btn">Download netlist (.txt)</button><button type="button" data-do="kicad" class="btn">KiCad netlist (.net)</button></div></div>
<div class="bd-pane" data-pane="bom" hidden><div id="bom"></div><div class="row"><button type="button" data-do="bom" class="btn">Download BOM (.csv)</button></div></div>
<div class="bd-pane" data-pane="sketch" hidden><div class="code"><header>starter sketch<button class="copy" id="copy-sketch" type="button">copy sketch</button></header><pre><code id="sketch"></code></pre></div>
<p class="note">Pin numbers come from the wires between the board and each part. Check each pin on the board's page before you wire it.</p></div>
<div class="bd-pane" data-pane="export" hidden><div id="share-row" hidden><label for="share-url">Share link</label><input id="share-url" readonly></div><div class="exp"><button type="button" data-do="save" class="btn">Save JSON</button><button type="button" data-do="open" class="btn">Open JSON</button><button type="button" data-do="share" class="btn">Copy share link</button><button type="button" data-do="png" class="btn">Download image (PNG)</button></div>
<h3 class="ph">Schematic and other tools</h3><p class="note">The schematic is drawn from the nets (Schematic view). KiCad reads the netlist with File &gt; Import &gt; Netlist in its PCB editor; footprints are not assigned, because the site has no footprint for most parts. Fritzing cannot import netlists and needs its own part file for every part, which this site does not have, so there is no Fritzing file: the wiring list (CSV) gives you every connection to recreate in its breadboard view.</p><div class="exp"><button type="button" data-do="svg" class="btn">Schematic (SVG)</button><button type="button" data-do="kicad" class="btn">KiCad netlist (.net)</button><button type="button" data-do="wiringcsv" class="btn">Wiring list (CSV)</button></div>
<h3 class="ph">Wokwi</h3><p class="note">Exports the parts that have a Wokwi equivalent, with their wires and resistors. Anything without one is listed, not guessed.</p><div class="exp"><button type="button" data-do="wokwi" class="btn primary">Export to Wokwi</button></div><div id="wokwi-out"></div></div>
</aside></div>
<input type="file" id="file" accept=".json,application/json" hidden>
<datalist id="bd-ohms"><option value="100 Ohm"><option value="220 Ohm"><option value="330 Ohm"><option value="1 kOhm"><option value="4.7 kOhm"><option value="10 kOhm"></datalist>
</main>{FOOT}
{IMPORTMAP}<script type="module" src="../assets/builder.js"></script></body></html>"""
    d = SITE / "build"
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")


def write_sitemap(comps):
    urls = [SITE_URL, SITE_URL + "parts/", SITE_URL + "tools/", SITE_URL + "compat/", SITE_URL + "plan/", SITE_URL + "build/", SITE_URL + "projects/"]
    urls += [SITE_URL + f"projects/{p}/" for p in check.load_projects()] + [SITE_URL + f"components/{c['id']}/" for c in comps]
    urls += guides.sitemap_urls()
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
        # a pin mapped to null has no Wokwi counterpart by design (e.g. a Grove buzzer's VCC on a bare piezo): its wire
        # is left out, as the map's note says. A pin missing from the map is unknown, so no diagram is made.
        if (w["a"][1] in ea and ea[w["a"][1]] is None) or (w["b"][1] in eb and eb[w["b"][1]] is None):
            continue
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
    return f"""<section class="sec" id="simulate"><div class="eyebrow"><b>●</b> Simulate</div><h2>Try it in your browser first</h2>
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
    projects = check.load_projects()
    global N_PARTS
    N_PARTS = len(comps)
    for pid, pj in projects.items():
        for i in {pj["board"], *(x["id"] for x in pj["parts"])}:
            PROJ_USES.setdefault(i, []).append((pid, pj["title"]))
    guides.prepare(sys.modules[__name__], comps, projects, by_id)
    for c in comps:
        component_page(c, by_id, boards)
        card_page(c)
    home(comps, projects, by_id)
    parts_page(comps)
    write_api(comps)
    compat_page(len(comps), len(boards))
    plan_page()
    builder_page()
    write_builder_data(projects)
    project_pages(projects, by_id)
    toolhub.hub_page(sys.modules[__name__], projects, {"boards": len(guides.S["boards"]), "pairs": len(guides.S["pairs"]), "compare": len(guides.S["compare"])})
    print("guides:", guides.build(sys.modules[__name__], comps, projects, by_id))
    write_sitemap(comps)
    for f in SITE.rglob("*.html"):                 # the footer's links depend on how deep each page sits
        t = f.read_text(encoding="utf-8")
        if FOOT in t:
            f.write_text(t.replace(FOOT, foot(len(f.relative_to(SITE).parts) - 1)), encoding="utf-8")
    (SITE / "assets" / "favicon.svg").write_text(LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"'), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    import stamp_sw
    stamp_sw.main()                                # service worker version + precache.json (after every asset is final)
    print(f"site: {len(comps)} component pages + gallery")


if __name__ == "__main__":
    main()
