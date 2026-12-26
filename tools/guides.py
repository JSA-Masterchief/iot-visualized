"""Search-answer pages and community pages, all generated from the data the part pages already use.

  pins/<board>/              "Which pins can I use on <board>?"  safe pins, pins with a condition, pins to avoid, grouped by job
  wire/<part>-with-<board>/  one checked hookup (from a part's own wiring example or a guided project), with 2D/3D wiring
  compare/<group>/           board families side by side: specs, pins per function, traps
  guides/                    index of the above
  contributors/              credits (data/contributors.json from git, plus the optional 'contributor' field on parts/projects)

Nothing here holds a fact of its own: every sentence is assembled from components/*/component.json, pincaps.json,
data/chips (via tools/chipfacts.py, which puts traps on each pin) and projects/*/project.json.
build_site.py calls prepare() once, then build() after the part pages; B is the build_site module (passed in to avoid an import cycle).
"""
import html, json, re
from pathlib import Path

import check
import chip_ui

E = html.escape
ROOT = Path(__file__).resolve().parent.parent
S = {}                       # module state set by prepare()

IO_KINDS = {"gpio", "strap", "flash", "uart", "io", "input", "sig_in", "sig_out", "analog"}
SEV_RANK = {"danger": 2, "warn": 1}
TIER_WORD = {"ok": "Safe", "warn": "With a condition", "bad": "Avoid"}

COMPARE = [
    ("esp32-vs-esp32-s3-vs-esp32-c3-vs-esp32-c6", "ESP32 vs ESP32-S3 vs ESP32-C3 vs ESP32-C6",
     ["esp32-devkitc", "esp32-s3-devkitc-1", "esp32-c3-devkitm-1", "esp32-c6-devkitc-1"]),
    ("esp32-vs-esp8266", "ESP32 vs ESP8266", ["esp32-devkitc", "lolin-d1-mini"]),
    ("esp32-vs-raspberry-pi-pico", "ESP32 vs Raspberry Pi Pico", ["esp32-devkitc", "raspberry-pi-pico", "raspberry-pi-pico-w"]),
    ("arduino-uno-r3-vs-r4", "Arduino UNO R3 vs UNO R4 (Minima and WiFi)", ["arduino-uno-r3", "arduino-uno-r4-minima", "arduino-uno-r4-wifi"]),
    ("arduino-uno-vs-nano-vs-mega", "Arduino UNO vs Nano vs Mega 2560", ["arduino-uno-r3", "arduino-nano", "arduino-mega-2560"]),
    ("raspberry-pi-pico-vs-pico-2", "Raspberry Pi Pico vs Pico 2 (and the W models)",
     ["raspberry-pi-pico", "raspberry-pi-pico-w", "raspberry-pi-pico-2", "raspberry-pi-pico-2-w"]),
    ("arduino-nano-family", "Arduino Nano family: Nano, Every, ESP32 and RP2040 Connect",
     ["arduino-nano", "arduino-nano-every", "arduino-nano-esp32", "arduino-nano-rp2040-connect"]),
    ("seeed-xiao-boards", "Seeed XIAO boards compared: ESP32-C3, C6, S3, RP2040, RP2350",
     ["seeed-xiao-esp32c3", "seeed-xiao-esp32c6", "seeed-xiao-esp32s3", "seeed-xiao-rp2040", "seeed-xiao-rp2350"]),
]

JOBS = [  # key, title, [(sub label, caps set)], needs output
    ("dout", "Digital output", [("", None)], True),
    ("din", "Digital input", [("", None)], False),
    ("adc", "Analog input", [("", {"adc", "adc1", "adc2"})], False),
    ("pwm", "PWM output", [("", {"pwm"})], True),
    ("i2c", "I2C", [("SDA", {"i2c_sda"}), ("SCL", {"i2c_scl"})], False),
    ("spi", "SPI", [("SCK", {"spi_sck"}), ("MOSI", {"spi_mosi"}), ("MISO", {"spi_miso"}), ("CS", {"spi_cs"})], False),
    ("uart", "UART", [("TX", {"uart_tx"}), ("RX", {"uart_rx"})], False),
    ("touch", "Touch sensing", [("", {"touch"})], False),
    ("dac", "DAC (true analog out)", [("", {"dac"})], True),
]


# ------------------------------------------------------------------ analysis of one board

def analyse(b):
    """Every GPIO-like pin of a board with a tier: ok (no known trap), warn (works with a condition), bad (avoid)."""
    if b["id"] in S["an"]:
        return S["an"][b["id"]]
    pins = []
    for p in b["pins"]:
        if p["kind"] not in IO_KINDS:
            continue
        caps = set(p.get("caps", []))
        if p["kind"] == "analog" and not (caps & {"adc", "adc1", "adc2", "dac", "pwm"}) and not re.search(r"digital", p["text"], re.I):
            continue                                                  # AREF, ADC_VREF: not a pin you wire a part to
        traps = p.get("traps", [])
        worst = max([SEV_RANK.get(t["sev"], 0) for t in traps] + [0])
        if p["kind"] == "flash" or "flash" in caps:
            worst = 2
        in_only = bool(caps & {"input_only"}) or p["kind"] == "input" or any(t["kind"] in ("input_only", "analog_only") for t in traps)
        digital = p["kind"] != "analog" or bool(re.search(r"digital", p["text"], re.I))
        pins.append({"p": p, "caps": caps, "tier": ("ok", "warn", "bad")[worst], "traps": traps, "in_only": in_only,
                     "digital": digital, "key": p.get("chipio") or p["id"]})
    out = {"pins": pins, "n": {t: sum(1 for x in pins if x["tier"] == t) for t in ("ok", "warn", "bad")}}
    S["an"][b["id"]] = out
    return out


def job_pins(an, job):
    key, _, subs, needs_out = next(j for j in JOBS if j[0] == job)
    res = []
    for label, caps in subs:
        sel = []
        for x in an["pins"]:
            if x["tier"] == "bad":
                continue
            if key in ("dout", "din"):
                ok = x["digital"] and not (key == "dout" and x["in_only"])
            else:
                ok = bool(x["caps"] & caps) and not (needs_out and x["in_only"])
            if ok:
                sel.append(x)
        res.append((label, sel))
    return res


def uniq_count(sel):
    return len({x["key"] for x in sel})


# ------------------------------------------------------------------ small html helpers

def shell(B, title, desc, depth, path, body, ld=None, extra=""):
    page = B.head(title, desc, depth, path=path, ld=ld, cdn=bool(extra))
    return page + f'<body>{B.bar(depth)}<main class="wrap tool wide g">{body}</main>{B.FOOT}{extra}</body></html>'


def write(B, rel, html_text):
    t = re.search(r"<title>(.*?)</title>", html_text)
    d = re.search(r'<meta name="description" content="(.*?)">', html_text)
    if t:
        S["search"].append((rel.rstrip("/") + "/", html.unescape(t.group(1)), html.unescape(d.group(1)) if d else ""))
    out = B.SITE / rel / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_text, encoding="utf-8")
    S["urls"].append(B.SITE_URL + rel.rstrip("/") + "/")


def crumbs(items):
    return '<div class="crumbs">' + " / ".join(f'<a href="{h}">{E(t)}</a>' if h else E(t) for t, h in items) + "</div>"


def ld_graph(B, headline, desc, url, crumb, extra=()):
    nodes = [{"@type": "TechArticle", "headline": headline, "description": desc, "url": url,
              "author": {"@type": "Person", "name": "JSA-Masterchief", "url": "https://github.com/JSA-Masterchief"},
              "license": "https://creativecommons.org/licenses/by-sa/4.0/", "isAccessibleForFree": True, "inLanguage": "en"},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "name": n, "item": B.SITE_URL + h} for i, (n, h) in enumerate(crumb)]}]
    return {"@context": "https://schema.org", "@graph": nodes + list(extra)}


# Pin filters (the chips on every pin guide and in the planner). site/assets/pinfilters.js holds the same rules for the planner;
# tests/test_pinfilters_js.py checks that both give the same flags for every board.
FILTERS = [  # flag, chip label, what it means, needs data on the board to be shown
    ("safe-out", "Safe output", "No known trap, and the pin can drive a signal", False),
    ("safe-in", "Safe input", "No known trap, and the pin can read a signal", False),
    ("adc", "Analog in", "Has an ADC channel", False),
    ("adc-wifi", "Analog in that works with Wi-Fi", "Has an ADC channel the chip documents as unaffected by Wi-Fi (ESP32 ADC2 pins are not)", True),
    ("pwm", "PWM", "Can output PWM and is not input-only", False),
    ("touch", "Touch", "Has a capacitive touch channel", False),
    ("interrupt", "Interrupt-capable", "Marked interrupt-capable in the board's pin data (only some boards have this data)", True),
    ("tol5", "5 V tolerant", "A 5 V logic board, or a pin the chip documents as 5 V tolerant (only boards with that data)", True),
]


def pin_flags(b, x):
    """The filter flags of one analysed pin (see FILTERS). Mirrors pinFlags() in site/assets/pinfilters.js."""
    p, caps, kinds = x["p"], x["caps"], {t["kind"] for t in x["traps"]}
    ok = x["tier"] == "ok"
    usable = x["tier"] != "bad"
    out = []
    if ok and x["digital"] and not x["in_only"]:
        out.append("safe-out")
    if ok and x["digital"]:
        out.append("safe-in")
    adc = bool(caps & {"adc", "adc1", "adc2"}) and usable
    if adc:
        out.append("adc")
        if "adc_wifi" not in kinds:
            out.append("adc-wifi")
    if "pwm" in caps and usable and not x["in_only"]:
        out.append("pwm")
    if "touch" in caps and usable:
        out.append("touch")
    if "interrupt" in caps and usable:
        out.append("interrupt")
    if any(t["title"].startswith("5 V tolerant") for t in x["traps"]) or b.get("logic_v") == 5:
        out.append("tol5")
    return out


def board_filters(b, an):
    """Which chips this board gets: the data-dependent ones only when some pin has the data."""
    have = set()
    for x in an["pins"]:
        have.update(pin_flags(b, x))
    wifi = any(t["kind"] == "adc_wifi" for x in an["pins"] for t in x["traps"])
    return [f for f in FILTERS if (f[0] in have) and (not f[3] or f[0] != "adc-wifi" or wifi)]


def filter_section(B, b, an, up):
    fl = board_filters(b, an)
    if not fl:
        return ""
    chips = '<input class="pf-r" type="radio" name="pf" id="pf-all" value="" checked><label for="pf-all" class="pfc">All pins</label>'
    chips += "".join(f'<input class="pf-r" type="radio" name="pf" id="pf-{f}" value="{f}"><label for="pf-{f}" class="pfc" title="{E(tip)}">{E(lab)}</label>' for f, lab, tip, _ in fl)
    rows = ""
    for x in an["pins"]:
        p = x["p"]
        flags = " ".join(pin_flags(b, x))
        tags = "".join(f'<span class="tag cap">{E(B.cap_label(c))}</span>' for c in p.get("caps", [])) or '<span class="dim">plain GPIO</span>'
        rows += (f'<tr class="pr t-{x["tier"]}" data-f="{flags}"><td><a href="{up}components/{b["id"]}/#pin={E(p["id"])}">{E(p["name"])}</a></td>'
                 f'<td><span class="pc t-{x["tier"]}">{TIER_WORD[x["tier"]]}</span></td><td><div class="tg">{tags}</div></td></tr>')
    return (f'<section class="sec pf" id="pins"><div class="eyebrow"><b>●</b> Filter</div><h2>Filter the pins</h2>'
            f'<p class="note">Pick a filter to show only the pins that match. With JavaScript you can combine filters and choose to highlight instead of hide.</p>'
            f'<div class="pf-bar" role="group" aria-label="Pin filters">{chips}</div>'
            f'<p class="pf-count" aria-live="polite"></p>'
            f'<div class="box scroll"><table class="gt pf-table"><thead><tr><th>Pin</th><th>Verdict</th><th>Can be used as</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="note pf-none" hidden>No pin matches every filter you picked.</p></section>')


def chip(b, x, up):
    p = x["p"]
    tip = TIER_WORD[x["tier"]]
    why = [t["title"] for t in x["traps"] if t["sev"] in SEV_RANK]
    if why:
        tip += ": " + "; ".join(dict.fromkeys(why))
    return f'<a class="pc t-{x["tier"]}" data-f="{" ".join(pin_flags(b, x))}" href="{up}components/{b["id"]}/#pin={E(p["id"])}" title="{E(tip)}">{E(p["name"])}</a>'


def trap_groups(items, sevs):
    """items: analysed pins; groups the traps (of the given severities) so one row lists every pin it applies to."""
    g = {}
    for x in items:
        for t in x["traps"]:
            if t["sev"] in sevs:
                g.setdefault((t["sev"], t["kind"], t["title"], t["text"], t["ref"], tuple(t["src"])), []).append(x)
    return sorted(g.items(), key=lambda kv: (-SEV_RANK.get(kv[0][0], 0), -len(kv[1]), kv[0][2]))


def trap_table(b, groups, up, with_pins=True):
    chipd = b["_chip"]
    rows = ""
    for (sev, kind, title, text, ref, src), xs in groups:
        pins = " ".join(f'<a class="pinref" href="{up}components/{b["id"]}/#pin={E(x["p"]["id"])}">{E(x["p"]["name"])}</a>' for x in xs)
        rows += (f'<tr><td class="pn">{pins}</td><td><span class="sev sv-{sev}">{chip_ui.SEV_WORD[sev]}</span><b>{E(title)}</b><p>{E(text)}</p></td>'
                 f'<td class="src">{chip_ui._src(chipd, src, ref)}</td></tr>')
    return (f'<div class="box scroll"><table class="traps"><thead><tr><th>Pins</th><th>The condition</th><th>Where it is documented</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


# ------------------------------------------------------------------ 1. which pins can I use on <board>

def pins_page(B, b, boards_by_id):
    an = analyse(b)
    n = an["n"]
    total = len(an["pins"])
    chipd = b["_chip"]
    up = "../../"
    ok = [x for x in an["pins"] if x["tier"] == "ok"]
    warn = [x for x in an["pins"] if x["tier"] == "warn"]
    bad = [x for x in an["pins"] if x["tier"] == "bad"]
    wg = trap_groups(warn, {"warn"})
    bg = trap_groups(bad, {"danger"})
    kinds = list(dict.fromkeys(t[0][1] for t in wg))
    top = ", ".join(dict.fromkeys(chip_ui.KIND_LABEL.get(k, k).lower() for k in kinds[:3]))
    name = b["name"]
    title = f"Which pins can I use on the {name}? Safe pins, traps and pins to avoid"
    desc = (f"{n['ok']} of the {total} GPIO pins on the {name} have no known trap; {n['warn']} work with a condition"
            + (f" ({top})" if top else "") + f" and {n['bad']} should be avoided. Sourced from {chipd['name']} documents.")

    # jobs
    jobs_html = ""
    for key, jtitle, subs, _ in JOBS:
        groups = job_pins(an, key)
        if not any(sel for _, sel in groups):
            continue
        lines = ""
        for label, sel in groups:
            if not sel:
                continue
            sel = sorted(sel, key=lambda x: {"ok": 0, "warn": 1}[x["tier"]])
            lines += (f'<div class="jl">{f"<b>{label}</b>" if label else ""}'
                      + "".join(chip(b, x, up) for x in sel) + "</div>")
        jobs_html += f'<div class="job"><h3>{E(jtitle)}</h3>{lines}</div>'
    legend = ('<p class="legend-g"><span class="pc t-ok">safe</span><span class="pc t-warn">with a condition (hover for which)</span>'
              f'{"<span class=pc>" + str(n["bad"]) + " pins to avoid are left out</span>" if n["bad"] else ""}</p>')

    # safe table
    srows = ""
    for x in ok:
        p = x["p"]
        tags = "".join(f'<span class="tag cap">{E(B.cap_label(c))}</span>' for c in p.get("caps", []))
        notes = "; ".join(dict.fromkeys(t["title"] for t in x["traps"]))
        if p["kind"] in ("uart", "strap") or x["caps"] & {"led", "button"}:     # the pin's own sourced text says why it is special
            first = re.split(r"(?<=[.!?])\s", p["text"])[0]
            notes = (notes + "; " if notes else "") + first
        srows += (f'<tr><td><a href="{up}components/{b["id"]}/#pin={E(p["id"])}">{E(p["name"])}</a></td>'
                  f'<td><div class="tg">{tags or "<span class=dim>plain GPIO</span>"}</div></td><td class="dim">{E(notes)}</td></tr>')
    safe_sec = (f'<section class="sec" id="safe"><div class="eyebrow"><b>●</b> {n["ok"]} pins</div><h2>Safe to use</h2>'
                f'<p class="note">No boot, flash, voltage or reading trap is recorded for these pins in the documents listed under Sources. '
                f'Capabilities come from the board and chip documents; notes are low-risk remarks.</p>'
                f'<div class="box scroll"><table class="gt"><thead><tr><th>Pin</th><th>Can be used as</th><th>Note</th></tr></thead><tbody>{srows}</tbody></table></div></section>'
                if ok else "")
    warn_sec = (f'<section class="sec" id="conditions"><div class="eyebrow"><b>●</b> {n["warn"]} pins</div><h2>Usable with a condition</h2>'
                f'<p class="note">These pins work, but only if you respect the condition in the row (a boot level, Wi-Fi in use, input only, a voltage limit). '
                f'A pin can appear in more than one row.</p>{trap_table(b, wg, up)}</section>' if warn else "")
    bad_sec = (f'<section class="sec" id="avoid"><div class="eyebrow"><b>●</b> {n["bad"]} pins</div><h2>Pins to avoid</h2>'
               f'<p class="note">The documents list these as breaking things when used as ordinary I/O (typically the flash or a boot-critical pin).</p>'
               f'{trap_table(b, bg, up) if bg else ""}'
               + ("" if bg else '<div class="box"><ul class="plain">' + "".join(f'<li>{E(x["p"]["name"])}: {E(x["p"]["text"])}</li>' for x in bad) + "</ul></div>")
               + '</section>' if bad else "")
    rest = [t for t in (trap_groups(an["pins"], {"info"}))]
    info_sec = (f'<details class="more"><summary>{len(rest)} more note{"s" if len(rest) != 1 else ""} on this chip\'s pins (low risk)</summary>'
                f'{trap_table(b, rest, up)}</details>') if rest else ""
    gen = "".join(f'<div class="gen sv-{t["sev"]}"><b>{E(t["title"])}</b><p>{E(t["text"])}</p><span class="src">{chip_ui._src(chipd, t["src"], t["ref"])}</span></div>'
                  for t in chipd["general"])
    gen_sec = f'<h3 class="sub">Limits for every pin</h3><div class="gens">{gen}</div>' if gen else ""

    allsrc = "".join(f'<li><a href="{E(s["url"])}" rel="noopener">{E(s["label"])}</a><span>used for: {E(s["used_for"])}</span></li>' for s in chipd["sources"])
    capsrc = "".join(f'<li><a href="{E(s["url"])}" rel="noopener">{E(s["label"])}</a><span>{E(s["used_for"])}</span></li>'
                     for s in (b.get("_caps") or {}).get("sources", []))
    srcs_sec = (f'<section class="sec" id="sources"><div class="eyebrow"><b>●</b> Sources</div><h2>Where this comes from</h2>'
                f'<ul class="sources">{allsrc}{capsrc}</ul><p class="note">{E(chipd["map_note"])} {E(chipd.get("drop_why", ""))} '
                f'Found a mistake? <a href="{B.REPO}/issues/new?template=wrong_fact.yml&title=%5Bfact%5D+{b["id"]}%3A+pin+advice">Report it</a>.</p></section>')

    # links
    comp_links = "".join(f'<a class="btn" href="{up}compare/{slug}/">{E(t)}</a>' for slug, t, ids in COMPARE if b["id"] in ids)
    wires = S["by_board"].get(b["id"], [])
    wire_links = "".join(f'<li><a href="{up}wire/{S["slug"](pc, b["id"])}/">{E(S["by_id"][pc]["name"])} with {E(b["name"])}</a></li>' for pc in wires[:18])
    wire_sec = (f'<section class="sec" id="wiring"><div class="eyebrow"><b>●</b> {len(wires)} checked hookups</div><h2>Wiring guides for this board</h2>'
                f'<ul class="uses">{wire_links}</ul>'
                + (f'<p class="note"><a href="{up}wire/">All {len(S["pairs"])} wiring guides</a></p>' if len(wires) > 18 else "") + '</section>') if wires else ""

    ok_names = ", ".join(x["p"]["name"] for x in ok)
    bad_names = ", ".join(x["p"]["name"] for x in bad)
    faq = [{"@type": "Question", "name": f"Which pins are safe to use on the {name}?",
            "acceptedAnswer": {"@type": "Answer", "text": (f"With no known trap in the cited documents: {ok_names}." if ok else "Every GPIO pin on this board has at least one condition; see the page.")}},
           {"@type": "Question", "name": f"Which pins should I avoid on the {name}?",
            "acceptedAnswer": {"@type": "Answer", "text": (f"Avoid {bad_names}: the documents list them as flash or boot-critical pins." if bad else "No pin is listed as one to avoid; some need a condition.")}}]
    ld = ld_graph(B, title, desc, B.SITE_URL + f"pins/{b['id']}/", [("Guides", "guides/"), ("Pins", "pins/"), (name, f"pins/{b['id']}/")],
                  [{"@type": "FAQPage", "mainEntity": faq}])
    nav = ('<nav class="subnav" aria-label="On this page"><a href="#jobs">By job</a>'
           + ('<a href="#pins">Filter</a>' if board_filters(b, an) else "") + ('<a href="#safe">Safe</a>' if ok else "") + ('<a href="#conditions">Conditions</a>' if warn else "")
           + ('<a href="#avoid">Avoid</a>' if bad else "") + ('<a href="#wiring">Wiring guides</a>' if wires else "") + '<a href="#sources">Sources</a></nav>')
    body = f"""{crumbs([("Home", up), ("Guides", up + "guides/"), ("Pins", up + "pins/"), (name, None)])}
<div class="eyebrow"><b>●</b> Pin guide</div><h1>Which pins can I use on the {E(name)}?</h1>
<p class="lead">{n['ok']} of its {total} GPIO pins have no known trap, {n['warn']} are fine if you respect one condition, and {n['bad']} should be left alone. Built from the {E(chipd['name'])} documents, with the datasheet section next to every warning.</p>
<div class="g-top"><a class="btn primary" href="{up}components/{b['id']}/">See the {E(name)} in 3D</a><a class="btn" href="{up}plan/?board={b['id']}">Plan a build on it</a>{comp_links}</div>
{nav}
{filter_section(B, b, an, up)}
<section class="sec" id="jobs"><div class="eyebrow"><b>●</b> By job</div><h2>What do you want to connect?</h2>{legend}<div class="jobs">{jobs_html}</div>
<p class="note">Counts: {uniq_count(job_pins(an, 'dout')[0][1])} output-capable and {uniq_count(job_pins(an, 'din')[0][1])} input-capable pins outside the avoid list. Pins that share one chip pin (for example SDA and A4) are the same pin.</p></section>
{safe_sec}{warn_sec}{bad_sec}
<section class="sec">{gen_sec}{info_sec}</section>
{wire_sec}{srcs_sec}"""
    write(B, f"pins/{b['id']}", shell(B, title, desc, 2, f"pins/{b['id']}/", body, ld, extra='<script type="module" src="../../assets/pinfilters-ui.js"></script>' if board_filters(b, an) else ""))


def pins_index(B, boards):
    fams = {}
    for b in boards:
        fams.setdefault(B.board_family(b), []).append(b)
    secs = ""
    for f in sorted(fams, key=lambda f: (-len(fams[f]), f)):
        cards = ""
        for b in sorted(fams[f], key=lambda b: b["name"]):
            n = analyse(b)["n"]
            cards += (f'<a class="gcard" href="{b["id"]}/"><img src="../components/{b["id"]}/thumb.webp" alt="" width="96" height="72" loading="lazy">'
                      f'<span><b>{E(b["name"])}</b><i><s class="t-ok">{n["ok"]}</s> safe · <s class="t-warn">{n["warn"]}</s> careful · <s class="t-bad">{n["bad"]}</s> avoid</i></span></a>')
        secs += f'<section class="sec"><h2>{E(f)} <em>{len(fams[f])}</em></h2><div class="gcards">{cards}</div></section>'
    title = f"Which pins can I use? Pin guides for {len(boards)} boards"
    desc = f"For each of {len(boards)} boards: the pins with no known trap, the pins that need a condition (boot, Wi-Fi, input only) and the pins to avoid, with datasheet references."
    body = (crumbs([("Home", "../"), ("Guides", "../guides/"), ("Pins", None)])
            + f'<div class="eyebrow"><b>●</b> Pin guides</div><h1>Which pins can I use?</h1><p class="lead">Pick your board. Each guide sorts its pins into safe, usable with a condition and avoid, '
              f'then groups them by what you want to do: digital output, analog input, PWM, I2C, SPI, UART, touch, DAC.</p>{secs}')
    write(B, "pins", shell(B, title, desc, 1, "pins/", body, ld_graph(B, title, desc, B.SITE_URL + "pins/", [("Guides", "guides/"), ("Pins", "pins/")])))


# ------------------------------------------------------------------ 2. <part> with <board>

def slug(part, board):
    return f"{part}-with-{board}"


def supply_v(part, wl, board):
    bp = {q["id"]: q for q in board["pins"]}
    pp = {q["id"]: q for q in part["pins"]}
    sup, lead = None, 0
    for pin, bpin, via, tie in wl:
        q, sp = bp.get(bpin), pp.get(pin)
        if q and sp and q["kind"] == "power":
            if sp["kind"] == "power":
                return q.get("volts")
            lead = max(lead, q.get("volts") or 0)
    return lead or sup


def find_pairs(by_id, projects):
    pairs = {}
    for cid, c in by_id.items():
        if c["category"] == "board" or not c.get("wiring"):
            continue
        per = {}
        for w in c["wiring"]:
            bid, _, bp = w["to"].partition(":")
            per.setdefault(bid, []).append((w["pin"], bp, w.get("via"), w.get("tie")))
        for bid, wl in per.items():
            if len(wl) >= 2 and by_id.get(bid, {}).get("category") == "board":
                pairs[(cid, bid)] = {"wires": wl, "origin": "part", "projects": []}
    for pid, pj in projects.items():
        ids = [x["id"] for x in pj["parts"]]
        for x in pj["parts"]:
            if ids.count(x["id"]) != 1 or by_id[x["id"]]["category"] == "board":
                continue
            ref, wl, ok = x["ref"], [], True
            for w in pj["wiring"]:
                fr, _, pin = w["from"].partition(":")
                if ":" in w["to"]:
                    if fr == ref or w["to"].partition(":")[0] == ref:
                        ok = False
                elif fr == ref:
                    wl.append((pin, w["to"], w.get("via"), w.get("tie")))
            if not ok or len(wl) < 2:
                continue
            key = (x["id"], pj["board"])
            d = pairs.setdefault(key, {"wires": wl, "origin": "project", "origin_id": pid, "projects": []})
            d["projects"].append((pid, pj["title"]))
    return pairs


def wire_page(B, key, d):
    pid_, bid = key
    c, b = S["by_id"][pid_], S["by_id"][bid]
    up = "../../"
    pins = {p["id"]: p for p in c["pins"]}
    bpins = {p["id"]: p for p in b["pins"]}
    sv = supply_v(c, d["wires"], b)
    rows, steps, heads = "", [], []
    bpins_used = []
    for pin, bpn, via, tie in d["wires"]:
        w = {"via": via, "tie": tie, "supply_v": sv}
        probs = check.check_wire(c, pins[pin], b, bpins[bpn], w)
        if probs:
            return False                                   # never publish a hookup the checker rejects
        adv = check.pin_advice(pins[pin], b, bpins[bpn], w)
        bpins_used.append(bpins[bpn])
        extra = (f' <span class="via">via {E(via)}</span>' if via else "") + (' <span class="via">tied</span>' if tie else "")
        rows += (f'<tr><td>{E(pins[pin]["name"])}</td><td><a href="{up}components/{b["id"]}/#pin={E(bpn)}">{E(bpins[bpn]["name"])}</a>{extra}</td>'
                 f'<td><span class="badge ok">checked ✓</span>{"".join(f"<p class=dim>{E(a)}</p>" for a in adv)}</td></tr>')
        steps.append({"@type": "HowToStep", "text": f"Connect {c['name']} {pins[pin]['name']} to {b['name']} {bpins[bpn]['name']}" + (f" through {via}" if via else "") + "."})
    # traps on the board pins used
    seen, traps = set(), ""
    for q in bpins_used:
        for t in q.get("traps", []):
            if t["sev"] in SEV_RANK and (q["id"], t["kind"]) not in seen:
                seen.add((q["id"], t["kind"]))
                traps += (f'<li class="sv-{t["sev"]}"><b>{E(q["name"])}: {E(t["title"])}.</b> {E(t["text"])} '
                          f'<span class="src">{chip_ui._src(b["_chip"], t["src"], t["ref"])}</span></li>')
    traps_sec = (f'<section class="sec"><div class="eyebrow"><b>●</b> Heads up</div><h2>Traps on the {E(b["name"])} pins used here</h2>'
                 f'<ul class="plain traplist">{traps}</ul></section>') if traps else \
        (f'<section class="sec"><div class="eyebrow"><b>●</b> Heads up</div><h2>Pin traps</h2><p class="note">None of the {E(b["name"])} pins used here carries a boot, flash or voltage trap in the chip documents the site cites.</p></section>')
    build = B.build_of(b, [("part", c)], [("part", pin, "@" + bpn, via, tie) for pin, bpn, via, tie in d["wires"]])
    wsec, wjs = B.wiring_section(build, up, f"{c['name']} wired to the {b['name']}")
    title = f"{c['name']} with {b['name']}: wiring, pins and code"
    desc = f"How to wire the {c['name']} to the {b['name']}: {len(d['wires'])} checked connections, pin traps to watch for, a 3D wiring view and the code. {c['summary']}"[:300]
    code_href = f"{up}components/{pid_}/#code"
    if d["origin"] == "project":
        code_href = f"{up}projects/{d['origin_id']}/#code"
        code_line = f'<a href="{code_href}">the sketch in the {E(S["projects"][d["origin_id"]]["title"])} project</a>'
        build_href = f'{up}build/?project={d["origin_id"]}'
    else:
        code_line = f'<a href="{code_href}">{E(c["code"]["title"])}</a> (compiled for {E(c["code"]["fqbn"])})'
        build_href = f'{up}build/?add={pid_}'
    proj = "".join(f'<li><a href="{up}projects/{p}/">{E(t)}</a></li>' for p, t in d["projects"])
    proj_sec = (f'<section class="sec"><div class="eyebrow"><b>●</b> Projects</div><h2>Projects that use this pair</h2><ul class="uses">{proj}</ul></section>') if proj else ""
    howto = {"@type": "HowTo", "name": f"Wire the {c['name']} to the {b['name']}", "description": desc, "step": steps,
             "supply": [{"@type": "HowToSupply", "name": c["name"]}, {"@type": "HowToSupply", "name": b["name"]}]}
    ld = ld_graph(B, title, desc, B.SITE_URL + f"wire/{slug(pid_, bid)}/", [("Guides", "guides/"), ("Wiring", "wire/"), (f"{c['name']} with {b['name']}", f"wire/{slug(pid_, bid)}/")], [howto])
    body = f"""{crumbs([("Home", up), ("Guides", up + "guides/"), ("Wiring", up + "wire/"), (f"{c['name']} with {b['name']}", None)])}
<div class="eyebrow"><b>●</b> Wiring guide</div><h1>{E(c['name'])} with the {E(b['name'])}</h1>
<p class="lead">{E(c['summary'])}</p>
<div class="g-top"><a class="btn primary" href="{build_href}">Open in the Builder</a><a class="btn" href="{up}components/{pid_}/">{E(c['name'])} in 3D</a><a class="btn" href="{up}components/{bid}/">{E(b['name'])} in 3D</a><a class="btn" href="{up}pins/{bid}/">Which pins on the {E(b['name'])}?</a></div>
<section class="sec"><div class="eyebrow"><b>●</b> {len(d['wires'])} wires</div><h2>Every connection</h2>
<div class="box scroll"><table class="gt"><thead><tr><th>{E(c['name'])} pin</th><th>{E(b['name'])} pin</th><th>Check</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">Each wire is run through the same checker as the rest of the site: voltage against the pin's limit, pin role, series resistors, and pins that must be left alone. This hookup passes all {len(d['wires'])}.</p></section>
{wsec}{traps_sec}
<section class="sec"><div class="eyebrow"><b>●</b> Code</div><h2>The sketch</h2><p>Use {code_line}. Compiled with arduino-cli on every build.</p></section>
{proj_sec}{credit_html(c, up)}"""
    write(B, f"wire/{slug(pid_, bid)}", shell(B, title, desc, 2, f"wire/{slug(pid_, bid)}/", body, ld, extra=B.IMPORTMAP + wjs))
    return True


def wire_index(B):
    by_part = {}
    for (p, bd), d in sorted(S["pairs"].items()):
        by_part.setdefault(p, []).append(bd)
    cats = {}
    for p in sorted(by_part, key=lambda p: S["by_id"][p]["name"].lower()):
        cats.setdefault(S["by_id"][p]["category"], []).append(p)
    secs = ""
    for cat in B.CAT:
        if cat not in cats:
            continue
        items = ""
        for p in cats[cat]:
            links = " ".join(f'<a href="{slug(p, bd)}/">{E(S["by_id"][bd]["name"])}</a>' for bd in by_part[p])
            items += f'<div class="wrow"><b><a href="../components/{p}/">{E(S["by_id"][p]["name"])}</a></b><div class="chips2">{links}</div></div>'
        secs += f'<section class="sec"><h2>{E(B.CAT[cat])} <em>{len(cats[cat])}</em></h2><div class="box">{items}</div></section>'
    title = f"Part + board wiring guides: {len(S['pairs'])} checked hookups"
    desc = f"How to wire {len(by_part)} parts to boards like the Arduino UNO, ESP32 and Raspberry Pi Pico: every connection checked, with 3D wiring and code."
    body = (crumbs([("Home", "../"), ("Guides", "../guides/"), ("Wiring", None)])
            + f'<div class="eyebrow"><b>●</b> Wiring guides</div><h1>Wire a part to a board</h1><p class="lead">{len(S["pairs"])} hookups for {len(by_part)} parts. '
              f'Each comes from a guided project (a part\'s own example stays on its part page), and shows the wires, the traps on the pins used, a 3D view and the sketch.</p>{secs}')
    write(B, "wire", shell(B, title, desc, 1, "wire/", body, ld_graph(B, title, desc, B.SITE_URL + "wire/", [("Guides", "guides/"), ("Wiring", "wire/")])))


# ------------------------------------------------------------------ 3. board vs board

FUNCS = [("Digital output pins", "dout"), ("Digital input pins", "din"), ("Pins labelled analog (A0, A1 ...)", "adc_label"), ("ADC-capable header pins", "adc"), ("PWM pins", "pwm"),
         ("I2C SDA pins", ("i2c", 0)), ("I2C SCL pins", ("i2c", 1)), ("SPI SCK pins", ("spi", 0)), ("SPI MOSI pins", ("spi", 1)),
         ("SPI MISO pins", ("spi", 2)), ("UART TX pins", ("uart", 0)), ("UART RX pins", ("uart", 1)),
         ("Touch pins", "touch"), ("DAC pins", "dac")]


def count_func(an, f):
    if f == "adc_label":
        sel = [x for x in job_pins(an, "adc")[0][1] if x["p"]["kind"] == "analog"]
        return uniq_count([x for x in sel if x["tier"] == "ok"]), uniq_count([x for x in sel if x["tier"] == "warn"])
    job, idx = (f, 0) if isinstance(f, str) else f
    sel = job_pins(an, job)[idx][1]
    return uniq_count([x for x in sel if x["tier"] == "ok"]), uniq_count([x for x in sel if x["tier"] == "warn"])


def compare_page(B, slug_, title, ids):
    bs = [S["by_id"][i] for i in ids]
    up = "../../"
    ans = [analyse(b) for b in bs]
    th = "".join(f'<th><a href="{up}components/{b["id"]}/"><img src="{up}components/{b["id"]}/thumb.webp" alt="" width="96" height="72"><span>{E(b["name"])}</span></a></th>' for b in bs)
    head_row = f"<thead><tr><th></th>{th}</tr></thead>"
    keyspec = {}
    for b in bs:
        for k, _ in b["specs"]:
            keyspec.setdefault(k, 0)
            keyspec[k] += 1
    cur = []
    for b in bs:                                           # pin current is a chip property: take it from the chip document facts
        f = next((t for t in b["_chip"]["general"] if t["kind"] == "current"), None)
        cur.append(f'{f["title"]} ({f["ref"]})' if f else None)
    glance = [("Chip", [b["_chip"]["name"] for b in bs]),
              ("Logic level", [dict(b["specs"]).get("Logic level") or f'{b["logic_v"]:g} V' for b in bs]),
              ("Max input on a GPIO", [f'{b["max_input_v"]:g} V' for b in bs]), ("Header pins", [str(len(b["pins"])) for b in bs]),
              ("GPIO-type header pins", [str(len(a["pins"])) for a in ans])]
    if any(cur):
        glance.append(("Pin current (chip documents)", cur))
    for k in [k for k, v in keyspec.items() if v >= 2 and k not in ("Logic level", "Pin current")]:
        glance.append((k, [dict(b["specs"]).get(k) for b in bs]))
    miss = '<td class="dim" title="This board\'s page has no row for it">not listed</td>'
    gl = "".join(f'<tr><th scope="row">{E(k)}</th>' + "".join(f"<td>{E(v)}</td>" if v else miss for v in vals) + "</tr>" for k, vals in glance)
    onlyspec = ""
    for b in bs:
        extra = [(k, v) for k, v in b["specs"] if keyspec[k] < 2 and k != "Pin current"]
        if extra:
            onlyspec += f'<div class="gen"><b>{E(b["name"])}</b><p>' + "<br>".join(f"{E(k)}: {E(v)}" for k, v in extra) + "</p></div>"
    # pins per function
    fr = ""
    for label, f in FUNCS:
        cs = [count_func(a, f) for a in ans]
        if not any(o + w for o, w in cs):
            continue
        fr += f"<tr><th scope=\"row\">{label}</th>" + "".join(
            (f'<td><b>{o}</b>' + (f' <small>+{w} with a condition</small>' if w else "") + "</td>") if o + w else '<td class="dim">none recorded</td>' for o, w in cs) + "</tr>"
    extra_adc = ""
    for b, a in zip(bs, ans):                              # ADC-capable pins not labelled analog: name them so the count is no surprise
        sel = job_pins(a, "adc")[0][1]
        akeys = {x["key"] for x in sel if x["p"]["kind"] == "analog"}
        names = [x["p"]["name"] for x in sel if x["p"]["kind"] != "analog" and x["key"] not in akeys]
        if names and any(x["p"]["kind"] == "analog" for x in sel):
            extra_adc += f'<li>{E(b["name"])}: {E(", ".join(names))} have an ADC function in the pin capability data, though they are not labelled analog.</li>'
    ft = "<tr><th scope=\"row\">Safe pins (no known trap)</th>" + "".join(f'<td><b>{a["n"]["ok"]}</b></td>' for a in ans) + "</tr>"
    ft += "<tr><th scope=\"row\">With a condition</th>" + "".join(f'<td>{a["n"]["warn"]}</td>' for a in ans) + "</tr>"
    ft += "<tr><th scope=\"row\">To avoid</th>" + "".join(f'<td>{a["n"]["bad"]}</td>' for a in ans) + "</tr>"
    # trap matrix by kind
    kinds = {}
    for b, a in zip(bs, ans):
        for x in a["pins"]:
            for t in x["traps"]:
                if t["sev"] in SEV_RANK:
                    kinds.setdefault(t["kind"], {}).setdefault(b["id"], set()).add(x["key"])
    tm = ""
    for k in sorted(kinds, key=lambda k: -sum(len(v) for v in kinds[k].values())):
        tm += (f'<tr><th scope="row">{E(chip_ui.KIND_LABEL.get(k, k))}</th>'
               + "".join(f'<td>{len(kinds[k][b["id"]])} pin{"s" if len(kinds[k][b["id"]]) != 1 else ""}</td>' if b["id"] in kinds[k] else '<td class="dim">none recorded</td>' for b in bs) + "</tr>")
    chipw = "".join(f'<div class="gen"><b>{E(b["name"])}: chip-wide limits</b><p>' + " ".join(E(t["title"]) + "." for t in b["_chip"]["general"]) + "</p></div>"
                    for b in bs if b["_chip"]["general"])
    links = "".join(f'<li><a href="{up}pins/{b["id"]}/">Which pins can I use on the {E(b["name"])}?</a></li>' for b in bs)
    srcs = {}
    for b in bs:
        for s in b["_chip"]["sources"]:
            srcs.setdefault(s["url"], s["label"])
    srclist = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(l)}</a></li>' for u, l in srcs.items())
    desc = (f"{title}: specs, how many pins do each job (I2C, SPI, UART, ADC, PWM, touch, DAC), and which pins carry boot, flash or voltage traps. "
            f"Built from the chip documents and board pinouts the site cites.")
    t = f"{title}: pins, specs and traps compared"
    ld = ld_graph(B, t, desc, B.SITE_URL + f"compare/{slug_}/", [("Guides", "guides/"), ("Compare", "compare/"), (title, f"compare/{slug_}/")],
                  [{"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": b["name"], "url": B.SITE_URL + f"components/{b['id']}/"} for i, b in enumerate(bs)]}])
    body = f"""{crumbs([("Home", up), ("Guides", up + "guides/"), ("Compare", up + "compare/"), (title, None)])}
<div class="eyebrow"><b>●</b> Compare</div><h1>{E(title)}</h1>
<p class="lead">{len(bs)} boards side by side, from the same data as their pinout pages. Counts are chip pins, so a pin that appears twice on the header (SDA and A4) is counted once.</p>
<section class="sec"><div class="eyebrow"><b>●</b> At a glance</div><h2>Specs</h2><div class="box scroll"><table class="cmp">{head_row}<tbody>{gl}</tbody></table></div>
{f'<details class="more"><summary>Specs listed for only one of these boards</summary><div class="gens">{onlyspec}</div></details>' if onlyspec else ''}</section>
<section class="sec"><div class="eyebrow"><b>●</b> Pins</div><h2>How many pins do each job</h2>
<div class="box scroll"><table class="cmp">{head_row}<tbody>{fr}{ft}</tbody></table></div>
<p class="note">The bold number is pins with no known trap. "+N with a condition" counts pins that work only if you respect a boot, Wi-Fi or voltage condition. Pins to avoid are never counted. "Pins labelled analog" are the board's own A-numbered pins; "ADC-capable" counts every header pin whose sourced capabilities include an ADC, so it can be higher.</p>{f'<ul class="plain">{extra_adc}</ul>' if extra_adc else ''}
<p class="note">Specs come from each board's own page. "not listed" means that page has no row with that name; the value may be given inside another row (for example inside Microcontroller). "none recorded" means the board's pin capability data lists no such pin; that is a gap in what is recorded, not proof the chip cannot do it (PWM on chips that can route it to any pin, for example).</p></section>
<section class="sec"><div class="eyebrow"><b>●</b> Traps</div><h2>Where each board bites</h2>
<div class="box scroll"><table class="cmp">{head_row}<tbody>{tm}</tbody></table></div>{f'<div class="gens">{chipw}</div>' if chipw else ''}</section>
<section class="sec"><div class="eyebrow"><b>●</b> Go deeper</div><h2>Pin guides for each board</h2><ul class="plain">{links}</ul></section>
<section class="sec" id="sources"><div class="eyebrow"><b>●</b> Sources</div><h2>Documents behind these numbers</h2><ul class="sources">{srclist}</ul></section>"""
    write(B, f"compare/{slug_}", shell(B, t, desc, 2, f"compare/{slug_}/", body, ld))


def compare_index(B):
    cards = ""
    for slug_, title, ids in S["compare"]:
        names = ", ".join(S["by_id"][i]["name"] for i in ids)
        cards += f'<a class="uses-card" href="{slug_}/"><b>{E(title)}</b><span>{E(names)}</span></a>'
    title = "Compare boards: ESP32, Arduino, Raspberry Pi Pico, XIAO"
    desc = "Board families compared from the same sourced data: specs, pins per function (I2C, SPI, UART, ADC, PWM) and pin traps."
    body = (crumbs([("Home", "../"), ("Guides", "../guides/"), ("Compare", None)])
            + f'<div class="eyebrow"><b>●</b> Compare</div><h1>Compare boards</h1><p class="lead">Families people choose between, side by side, with the pin counts and traps that decide a project.</p><div class="ucards">{cards}</div>')
    write(B, "compare", shell(B, title, desc, 1, "compare/", body, ld_graph(B, title, desc, B.SITE_URL + "compare/", [("Guides", "guides/"), ("Compare", "compare/")])))


# ------------------------------------------------------------------ 4. hub, links from part pages

def hub(B, boards):
    title = "Guides: pin guides, wiring guides and board comparisons"
    desc = "Answers to common questions, built from the site's sourced data: which pins to use, how to wire a part to a board, and how boards compare."
    body = (crumbs([("Home", "../"), ("Guides", None)])
            + f'''<div class="eyebrow"><b>●</b> Guides</div><h1>Guides</h1><p class="lead">Generated from the same checked data as every part page, so they cannot drift from it.</p>
<div class="ucards">
<a class="uses-card" href="../pins/"><b>Which pins can I use?</b><span>{len(boards)} boards: safe pins, pins with a condition, pins to avoid, by job.</span></a>
<a class="uses-card" href="../wire/"><b>Part + board wiring</b><span>{len(S["pairs"])} checked hookups with 2D and 3D wiring and code.</span></a>
<a class="uses-card" href="../compare/"><b>Compare boards</b><span>{len(S["compare"])} comparisons: ESP32 family, UNO R3 vs R4, Pico vs Pico 2, Nano, XIAO.</span></a>
<a class="uses-card" href="../contributors/"><b>Contributors</b><span>The people who added and fixed parts and projects.</span></a>
</div>''')
    write(B, "guides", shell(B, title, desc, 1, "guides/", body, ld_graph(B, title, desc, B.SITE_URL + "guides/", [("Guides", "guides/")])))


def page_links(c):
    """HTML section for a part or board page: links to the generated pages that mention it ('' when there are none)."""
    cid, up = c["id"], "../../"
    items = []
    if c["category"] == "board" and cid in S["boards_with_pins"]:
        items.append(f'<li><a href="{up}pins/{cid}/"><b>Which pins can I use on the {E(c["name"])}?</b><span>Safe pins, pins with a condition and pins to avoid, by job</span></a></li>')
        for slug_, title, ids in S["compare"]:
            if cid in ids:
                items.append(f'<li><a href="{up}compare/{slug_}/"><b>{E(title)}</b><span>Specs, pin counts and traps side by side</span></a></li>')
        for p in S["by_board"].get(cid, [])[:6]:
            items.append(f'<li><a href="{up}wire/{slug(p, cid)}/"><b>{E(S["by_id"][p]["name"])} with {E(c["name"])}</b><span>Checked wiring, 3D view and code</span></a></li>')
        more = len(S["by_board"].get(cid, [])) - 6
        if more > 0:
            items.append(f'<li><a href="{up}pins/{cid}/#wiring"><b>{more} more wiring guides</b><span>Parts wired to this board</span></a></li>')
    else:
        for bd in S["by_part"].get(cid, []):
            items.append(f'<li><a href="{up}wire/{slug(cid, bd)}/"><b>{E(c["name"])} with {E(S["by_id"][bd]["name"])}</b><span>Checked wiring, pin traps, 3D view and code</span></a></li>')
    if not items:
        return ""
    return (f'<section class="sec" id="guides"><div class="eyebrow"><b>●</b> Guides</div><h2>Related guides</h2><ul class="uses guidelinks">{"".join(items)}</ul></section>')


# ------------------------------------------------------------------ 6/8. contributors

GH = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")


def handles(obj):
    v = obj.get("contributor")
    if not v:
        return []
    return [v] if isinstance(v, str) else list(v)


def credit_html(obj, up="../../"):
    hs = handles(obj)
    if not hs:
        return ""
    links = ", ".join(f'<a href="https://github.com/{E(h)}" rel="noopener">@{E(h)}</a>' for h in hs)
    return f'<p class="credit">Contributed by {links}. <a href="{up}contributors/">All contributors</a></p>'


def contributors_page(B, projects):
    f = ROOT / "data" / "contributors.json"
    people = {}
    if f.exists():
        for e in json.loads(f.read_text(encoding="utf-8")):
            people[e["handle"]] = {"role": e.get("role", ""), "commits": e.get("commits", 0), "parts": [], "projects": []}
    for cid, c in S["by_id"].items():
        for h in handles(c):
            people.setdefault(h, {"role": "", "commits": 0, "parts": [], "projects": []})["parts"].append(c)
    for pid, pj in projects.items():
        for h in handles(pj):
            people.setdefault(h, {"role": "", "commits": 0, "parts": [], "projects": []})["projects"].append((pid, pj))
    cards = ""
    for h, d in sorted(people.items(), key=lambda kv: (-kv[1]["commits"] - 5 * (len(kv[1]["parts"]) + len(kv[1]["projects"])), kv[0].lower())):
        bits = []
        if d["commits"]:
            bits.append(f'{d["commits"]} commit{"s" if d["commits"] != 1 else ""}')
        if d["parts"]:
            bits.append(f'{len(d["parts"])} part{"s" if len(d["parts"]) != 1 else ""}')
        if d["projects"]:
            bits.append(f'{len(d["projects"])} project{"s" if len(d["projects"]) != 1 else ""}')
        works = "".join(f'<a href="../components/{c["id"]}/">{E(c["name"])}</a>' for c in d["parts"][:12]) + "".join(f'<a href="../projects/{p}/">{E(pj["title"])}</a>' for p, pj in d["projects"][:12])
        cards += (f'<div class="gcard stack"><span><b><a href="https://github.com/{E(h)}" rel="noopener">@{E(h)}</a></b>'
                  f'<i>{E(d["role"] + " · " if d["role"] else "")}{E(", ".join(bits))}</i></span>{f"<div class=chips2>{works}</div>" if works else ""}</div>')
    title = "Contributors · IoT Visualized"
    desc = "The people who added and corrected parts, projects and pin facts on IoT Visualized."
    body = (crumbs([("Home", "../"), ("Guides", "../guides/"), ("Contributors", None)])
            + f'''<div class="eyebrow"><b>●</b> Community</div><h1>Contributors</h1>
<p class="lead">Everything here is checked by the maintainer before it ships, and credited to whoever brought it. Names are public GitHub handles only; no personal details are stored.</p>
<div class="gcards">{cards}</div>
<section class="sec"><h2>Add your name</h2><p>Send a part or project and set <code>"contributor": "your-github-handle"</code> in its JSON. The credit then shows on its page. See <a href="{B.REPO}/blob/main/CONTRIBUTING.md">how to contribute</a>.</p></section>''')
    write(B, "contributors", shell(B, title, desc, 1, "contributors/", body, ld_graph(B, title, desc, B.SITE_URL + "contributors/", [("Guides", "guides/"), ("Contributors", "contributors/")])))


# ------------------------------------------------------------------ entry points

def prepare(B, comps, projects, by_id):
    """Compute what part pages need to link to (call before the part pages are written)."""
    S.clear()
    S.update(an={}, urls=[], search=[], by_id=by_id, projects=projects, slug=slug)
    boards = [c for c in comps if c["category"] == "board" and c.get("_chip")]
    S["boards"] = boards
    S["boards_with_pins"] = {b["id"] for b in boards}
    pairs = find_pairs(by_id, projects)
    # drop pairs the checker rejects (wire_page re-checks while writing; this keeps the link lists exact)
    ok = {}
    for (p, bd), d in pairs.items():
        c, b = by_id[p], by_id[bd]
        pp, bp = {q["id"]: q for q in c["pins"]}, {q["id"]: q for q in b["pins"]}
        sv = supply_v(c, d["wires"], b)
        if all(pin in pp and bpn in bp and not check.check_wire(c, pp[pin], b, bp[bpn], {"via": via, "tie": tie, "supply_v": sv})
               for pin, bpn, via, tie in d["wires"]):
            ok[(p, bd)] = d
    # Only pairs that come from a guided project are published. A part's own wiring example (usually on the Uno) is already
    # on the part page, so a second page for it would only duplicate content.
    # TODO: add NEW cross-board hookups here (a part on an ESP32 or Pico, pins chosen by the planner engine in assets/planner.js /
    # rules.js and then run through check.check_wire), each as {"wires": [...], "origin": "computed", "projects": []}. wire_page()
    # already renders any pair that has "wires" and passes the checker; only the source of those pairs is missing.
    S["pairs"] = {k: d for k, d in ok.items() if d["origin"] == "project"}
    S["by_part"], S["by_board"] = {}, {}
    for (p, bd) in sorted(ok):
        S["by_part"].setdefault(p, []).append(bd)
        S["by_board"].setdefault(bd, []).append(p)
    S["compare"] = [(s, t, ids) for s, t, ids in COMPARE if all(i in S["boards_with_pins"] for i in ids)]


def build(B, comps, projects, by_id):
    """Write every guide page; returns the number of pages per kind and fills S['urls'] for the sitemap."""
    boards = S["boards"]
    for b in boards:
        pins_page(B, b, by_id)
    pins_index(B, boards)
    wire_dir = B.SITE / "wire"
    keep = {slug(p, bd) for p, bd in S["pairs"]}
    if wire_dir.exists():                                  # no stale folders from earlier runs
        import shutil
        for d in wire_dir.iterdir():
            if d.is_dir() and d.name not in keep:
                shutil.rmtree(d)
    n = 0
    for key, d in S["pairs"].items():
        n += bool(wire_page(B, key, d))
    wire_index(B)
    for s, t, ids in S["compare"]:
        compare_page(B, s, t, ids)
    compare_index(B)
    contributors_page(B, projects)
    hub(B, boards)
    return {"pins": len(boards), "wire": n, "compare": len(S["compare"]), "search": index_search(B)}


def index_search(B):
    """Add the guide pages to site/search.json (and parts/search.json) under 'guide:<path>' keys; the catalogue search lists them above the parts."""
    entries = {f"guide:{u}": {"t": t.split(" · ")[0], "x": B.norm(t + " " + d)} for u, t, d in S["search"]}
    for f in (B.SITE / "search.json", B.SITE / "parts" / "search.json"):
        if f.exists():
            idx = {k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if not k.startswith("guide:")}
            idx.update(entries)
            f.write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(entries)


def sitemap_urls():
    return list(S.get("urls", []))
