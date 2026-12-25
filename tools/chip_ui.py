"""HTML for the chip-level pin knowledge on a board page: per-pin warning badges and the 'Pins to be careful with' table.
Used by tools/build_site.py (component_page); the data comes from tools/chipfacts.py via check.load_all()."""
import html

E = lambda s: html.escape(str(s), quote=True)

KIND_LABEL = {"strap": "Strapping", "flash": "Flash", "psram": "PSRAM", "usb": "USB", "jtag": "JTAG", "uart": "UART0",
              "input_only": "Input only", "analog_only": "Analog only", "no_pull": "No pull-up", "adc_wifi": "ADC2 + Wi-Fi",
              "adc_unstable": "ADC2 unstable", "adc": "ADC", "voltage": "Voltage", "current": "Current", "pull": "Pull-up/down",
              "spi_ss": "SPI SS", "board": "Board wiring", "nfc": "NFC", "lowfreq": "Low speed", "dac": "DAC"}
SEV_WORD = {"danger": "Breaks things", "warn": "Careful", "info": "Good to know"}


def badges(p):
    """Small tags for a pin row: only the traps that can bite (danger and warn), colour by severity."""
    out, seen = [], set()
    for t in p.get("traps", []):
        if t["sev"] == "info" or t["kind"] in seen or t["kind"] in p.get("caps", []):    # pincaps already tags strap, flash ...
            continue
        seen.add(t["kind"])
        out.append(f'<span class="tag trap sv-{t["sev"]}" title="{E(t["title"] + ": " + t["text"])}">{E(KIND_LABEL.get(t["kind"], t["kind"]))}</span>')
    return "".join(out)


def _src(chip, idxs, ref):
    links = ", ".join(f'<a href="{E(chip["sources"][i]["url"])}" rel="noopener">{E(chip["sources"][i]["label"])}</a>' for i in idxs)
    return f'<span class="ref">{E(ref)}</span><span class="from">{links}</span>'


def section(c):
    chip = c.get("_chip")
    if not chip:
        return ""
    groups = {}                                   # (title, text, ref, src) -> [pin names]; one row per trap, pins listed together
    for p in c["pins"]:
        for t in p.get("traps", []):
            key = (t["sev"], t["kind"], t["title"], t["text"], t["ref"], tuple(t["src"]))
            groups.setdefault(key, []).append(p)
    order = {"danger": 0, "warn": 1, "info": 2}
    rows = {"main": [], "more": []}
    for key in sorted(groups, key=lambda k: (order[k[0]], -len(groups[k]), k[2])):
        sev, kind, title, text, ref, src = key
        pins = " ".join(f'<a class="pinref" href="#pin={E(p["id"])}" data-pin="{E(p["id"])}">{E(p["name"])}</a>' for p in groups[key])
        row = (f'<tr class="sv-{sev}"><td class="pn">{pins}</td><td><span class="sev sv-{sev}">{SEV_WORD[sev]}</span>'
               f'<b>{E(title)}</b><p>{E(text)}</p></td><td class="src">{_src(chip, src, ref)}</td></tr>')
        rows["more" if sev == "info" else "main"].append(row)
    head = '<thead><tr><th>Pins</th><th>The trap</th><th>Where it is documented</th></tr></thead>'
    table = lambda rs: f'<div class="box scroll"><table class="traps">{head}<tbody>{"".join(rs)}</tbody></table></div>'
    general = "".join(
        f'<div class="gen sv-{t["sev"]}"><b>{E(t["title"])}</b><p>{E(t["text"])}</p><span class="src">{_src(chip, t["src"], t["ref"])}</span></div>'
        for t in chip["general"])
    n_main = len({p["id"] for k in groups if k[0] != "info" for p in groups[k]})
    intro = (f'<p class="note">From the {E(chip["name"])} documents: {n_main} of this board\'s pins carry a trap (boot, flash, voltage or a wrong reading). '
             f'Each row says where in the datasheet it comes from.</p>' if rows["main"] else
             f'<p class="note">No pin on this board is a boot or flash trap; the chip-wide limits below still apply.</p>')
    extra = (f'<details class="more"><summary>{len(rows["more"])} more note{"s" if len(rows["more"]) != 1 else ""} on this chip&#39;s pins</summary>{table(rows["more"])}</details>'
             if rows["more"] else "")
    return (f'<section class="sec careful" id="careful"><div class="eyebrow"><b>●</b> Pin traps</div><h2>Pins to be careful with</h2>{intro}'
            f'{table(rows["main"]) if rows["main"] else ""}'
            f'{f"<h3 class=sub>Limits for every pin</h3><div class=gens>{general}</div>" if general else ""}{extra}'
            f'<script>document.querySelectorAll("a.pinref").forEach(a=>a.addEventListener("click",e=>{{e.preventDefault();const r=document.querySelector(`tr[data-pin="${{a.dataset.pin}}"]`);if(r)r.click();}}));</script>'
            f'<p class="note">{E(chip["map_note"])} {E(chip.get("drop_why", ""))} Facts are written per chip; a board that wires a pin differently '
            f'(a level shifter, a different module) can change the picture.</p></section>')
