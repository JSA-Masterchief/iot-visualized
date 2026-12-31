"""Batch wireless_1: shared helpers for batches wireless_1..wireless_N (radio and positioning modules), then the
Espressif ESP32 family modules.

Pin names, numbers and functions: the maker's datasheet pin-definition table of each module (named in each part's
`sources`), text extracted with PyMuPDF; the pin layout drawings were rendered and read to check the numbering.
Pad centres and sizes: the KiCad RF_Module footprint where one exists (read from the scratchpad copy at generation
time), otherwise the "Recommended PCB Land Pattern" drawing in the datasheet (stated in model_notes).
"""
import re
from pathlib import Path
from common import S, pin, part, kicad, emit, UNO

KMOD = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/scratchpad/agents/wireless/kicad")
ESPD = "https://www.espressif.com/sites/default/files/documentation/"


# ------------------------------------------------------------------------------------------------ footprint reading
def fp_read(name):
    """(pads, fab bbox) from a KiCad footprint. y is flipped so the top view has pin 1 at the top left.
    pad = dict(n, t, x, y, w, h, drill)."""
    t = (KMOD / f"{name}.kicad_mod").read_text(encoding="utf-8")
    pads = []
    for m in re.finditer(r'\(pad "([^"]*)" (smd|thru_hole|np_thru_hole) (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([\d.]+) ([\d.]+)\)(?:\s*\(drill ([\d.]+)\))?', t):
        rot = float(m.group(6) or 0)
        w, h = float(m.group(7)), float(m.group(8))
        if rot in (90.0, 270.0):
            w, h = h, w
        if not m.group(1):
            continue
        pads.append(dict(n=m.group(1), t=m.group(2), x=float(m.group(4)), y=-float(m.group(5)), w=w, h=h, drill=float(m.group(9) or 0)))
    xs, ys = [], []
    for m in re.finditer(r'\((?:fp_rect|fp_line)\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_|\(pad).)*?\(layer "F\.Fab"\)', t, re.S):
        xs += [float(m.group(1)), float(m.group(3))]
        ys += [float(m.group(2)), float(m.group(4))]
    fab = (min(xs), -max(ys), max(xs), -min(ys)) if xs else None
    return pads, fab


def pad_table(pads):
    return {p["n"]: p for p in reversed(pads)}      # first pad of each number wins


# ------------------------------------------------------------------------------------------------ model builder
def rf_build(title, pads, pinpad, body, can, ant, label, pcb="pcb", can_label_size=None, extra=(), th_len=3.0):
    """Generate the build.py text of a module.
    body = (x0, y0, x1, y1, pcb_thickness, total_height); can = (x0, y0, x1, y1) shield box or None;
    ant = None | ("pcb", x0, y0, x1, y1) printed antenna zone | ("ufl", x, y); pinpad = {pin id: pad number}."""
    x0, y0, x1, y1, T, H = body
    lines = [f'"""{title} Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""',
             "import kit, fam", "kit.start()", "P = kit.palette()",
             f"PADS = {[(p['n'], round(p['x'], 4), round(p['y'], 4), p['w'], p['h'], p['drill']) for p in pads]!r}",
             f"PINPAD = {pinpad!r}",
             "for n, x, y, w, h, d in PADS:",
             "    if d:",
             "        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)",
             f"        kit.box('lead', 0.64, 0.64, {th_len + T + 0.3}, x, y, -{th_len}, P['gold'], 0.04)",
             "    else:",
             "        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])",
             f"kit.box('pcb', {round(x1 - x0, 3)}, {round(y1 - y0, 3)}, {T}, {round((x0 + x1) / 2, 3)}, {round((y0 + y1) / 2, 3)}, 0.05, P[{pcb!r}], 0.05)"]
    top = 0.05 + T
    if can:
        cx0, cy0, cx1, cy1 = can
        ch = H - top
        lines.append(f"kit.box('can', {round(cx1 - cx0, 3)}, {round(cy1 - cy0, 3)}, {round(ch, 3)}, {round((cx0 + cx1) / 2, 3)}, {round((cy0 + cy1) / 2, 3)}, {round(top, 3)}, P['steel'], 0.06)")
        size = can_label_size or round(min(cx1 - cx0, cy1 - cy0) * 0.13, 2)
        lines.append(f"fam.chip_text({label!r}, {size}, {round((cx0 + cx1) / 2, 3)}, {round((cy0 + cy1) / 2, 3)}, {round(H + 0.01, 3)})")
        lines.append(f"kit.part_anchor('can', {round((cx0 + cx1) / 2, 3)}, {round((cy0 + cy1) / 2, 3)}, {round(H + 1.0, 3)})")
    if ant and ant[0] == "pcb":
        _, ax0, ay0, ax1, ay1 = ant
        aw, al = ax1 - ax0, ay1 - ay0
        lines.append(f"AM = kit.mat('ant_gold', (0.85, 0.65, 0.3), 1, .3)")
        n = 6
        for k in range(n):
            yy = ay0 + al * (k + 0.5) / n
            lines.append(f"kit.box('ant', {round(aw * 0.8, 3)}, 0.3, 0.03, {round((ax0 + ax1) / 2, 3)}, {round(yy, 3)}, {round(top, 3)}, AM)")
        for k in range(n - 1):
            yy = ay0 + al * (k + 1) / n
            sx = (ax1 - aw * 0.1) if k % 2 == 0 else (ax0 + aw * 0.1)
            lines.append(f"kit.box('ant', 0.3, {round(al / n, 3)}, 0.03, {round(sx, 3)}, {round(yy, 3)}, {round(top, 3)}, AM)")
        lines.append(f"kit.part_anchor('antenna', {round((ax0 + ax1) / 2, 3)}, {round((ay0 + ay1) / 2, 3)}, {round(top + 1.0, 3)})")
    elif ant and ant[0] == "ufl":
        _, ux, uy = ant
        lines.append(f"kit.box('ufl_base', 3.0, 3.0, 1.2, {ux}, {uy}, {round(top, 3)}, P['steel'], 0.1)")
        lines.append(f"kit.cyl('ufl_ring', 0.9, 0.5, {ux}, {uy}, {round(top + 1.2, 3)}, P['gold'], 24)")
        lines.append(f"kit.part_anchor('antenna', {ux}, {uy}, {round(top + 2.4, 3)})")
    for e in extra:
        lines.append(e)
    lines += ["PADXY = {}", "for n, x, y, w, h, d in PADS:", "    PADXY.setdefault(n, (x, y))",
              "for pid, n in PINPAD.items():", "    x, y = PADXY[n]", "    kit.pin_anchor(pid, x, y, 0.4)",
              f"kit.part_anchor('pads', {round((x0 + x1) / 2, 3)}, {round(y0 - 0.5, 3)}, 0.3)",
              "kit.export()"]
    return "\n".join(lines) + "\n"


def blink_sketch(name, fqbn_note, pin, modpin):
    return f'''// {name}: blink an LED on the module's IO{pin} (module pin {modpin}) and print the chip info.
// Wire an LED with a 330 ohm resistor from IO{pin} to GND. The module is a 3.3 V part: power it from a 3.3 V supply
// (or a dev board), never from 5 V.
const int LED_PIN = {pin};

void setup() {{
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  Serial.printf("%s, revision %d, %d core(s), %u MHz\\n", ESP.getChipModel(), ESP.getChipRevision(), ESP.getChipCores(), ESP.getCpuFreqMHz());
}}

void loop() {{
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}}
'''


def module(cid, name, category, summary, interfaces, specs, pins, parts_text, gotchas, sources, fqbn, code_title,
           sketch_name, sketch, build, model_notes, libraries=(), wiring=None, size=30, logic_v=3.3, max_input_v=None):
    """pins: list of pin dicts (private key '_pad' popped); parts_text: dict can/antenna/pads -> text."""
    pins = [dict(p) for p in pins]
    pinpad = {}
    for p in pins:
        pinpad[p["id"]] = p.pop("_pad")
    ids = [p["id"] for p in pins]
    assert len(set(ids)) == len(ids), cid
    parts = [part(k, v[0], v[1]) for k, v in parts_text.items()]
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces),
                camera=[size, round(size * 1.75), round(size * 1.5)], specs=specs, pins=pins, parts=parts,
                gotchas=gotchas, model_notes=model_notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libraries)), logic_v=logic_v)
    if max_input_v is not None:
        data["max_input_v"] = max_input_v
    if wiring:
        data["wiring"] = wiring
    return data, pinpad


# ------------------------------------------------------------------------------------------------ Espressif tables
# "pad|name|type|function" rows copied from each datasheet's pin-definition table (type: P power, I input, I/O/T
# bidirectional with high-impedance state). Footnote letters in the PDF are stripped.
ESP_T = {
    "wroom32e": """1|GND|P|Ground
2|3V3|P|Power supply
3|EN|I|High: On; enables the chip. Low: Off; the chip shuts down. Note: Do not leave the pin floating.
4|SENSOR_VP|I|GPIO36, ADC1_CH0, RTC_GPIO0
5|SENSOR_VN|I|GPIO39, ADC1_CH3, RTC_GPIO3
6|IO34|I|GPIO34, ADC1_CH6, RTC_GPIO4
7|IO35|I|GPIO35, ADC1_CH7, RTC_GPIO5
8|IO32|I/O|GPIO32, XTAL_32K_P (32.768 kHz crystal oscillator input), ADC1_CH4, TOUCH9, RTC_GPIO9
9|IO33|I/O|GPIO33, XTAL_32K_N (32.768 kHz crystal oscillator output), ADC1_CH5, TOUCH8, RTC_GPIO8
10|IO25|I/O|GPIO25, DAC_1, ADC2_CH8, RTC_GPIO6, EMAC_RXD0
11|IO26|I/O|GPIO26, DAC_2, ADC2_CH9, RTC_GPIO7, EMAC_RXD1
12|IO27|I/O|GPIO27, ADC2_CH7, TOUCH7, RTC_GPIO17, EMAC_RX_DV
13|IO14|I/O|GPIO14, ADC2_CH6, TOUCH6, RTC_GPIO16, MTMS, HSPICLK, HS2_CLK, SD_CLK, EMAC_TXD2
14|IO12|I/O|GPIO12, ADC2_CH5, TOUCH5, RTC_GPIO15, MTDI, HSPIQ, HS2_DATA2, SD_DATA2, EMAC_TXD3
15|GND|P|Ground
16|IO13|I/O|GPIO13, ADC2_CH4, TOUCH4, RTC_GPIO14, MTCK, HSPID, HS2_DATA3, SD_DATA3, EMAC_RX_ER
17|NC|-|See note 2 (GPIO6 to GPIO11 are connected to the on-module SPI flash and are not led out)
18|NC|-|See note 2 (GPIO6 to GPIO11 are connected to the on-module SPI flash and are not led out)
19|NC|-|See note 2 (GPIO6 to GPIO11 are connected to the on-module SPI flash and are not led out)
20|NC|-|See note 2 (GPIO6 to GPIO11 are connected to the on-module SPI flash and are not led out)
21|NC|-|See note 2 (GPIO6 to GPIO11 are connected to the on-module SPI flash and are not led out)
22|NC|-|See note 2 (GPIO6 to GPIO11 are connected to the on-module SPI flash and are not led out)
23|IO15|I/O|GPIO15, ADC2_CH3, TOUCH3, MTDO, HSPICS0, RTC_GPIO13, HS2_CMD, SD_CMD, EMAC_RXD3
24|IO2|I/O|GPIO2, ADC2_CH2, TOUCH2, RTC_GPIO12, HSPIWP, HS2_DATA0, SD_DATA0
25|IO0|I/O|GPIO0, ADC2_CH1, TOUCH1, RTC_GPIO11, CLK_OUT1, EMAC_TX_CLK
26|IO4|I/O|GPIO4, ADC2_CH0, TOUCH0, RTC_GPIO10, HSPIHD, HS2_DATA1, SD_DATA1, EMAC_TX_ER
27|IO16|I/O|GPIO16, HS1_DATA4, U2RXD, EMAC_CLK_OUT (on modules with embedded PSRAM, IO16 is connected to the PSRAM and cannot be used)
28|IO17|I/O|GPIO17, HS1_DATA5, U2TXD, EMAC_CLK_OUT_180
29|IO5|I/O|GPIO5, VSPICS0, HS1_DATA6, EMAC_RX_CLK
30|IO18|I/O|GPIO18, VSPICLK, HS1_DATA7
31|IO19|I/O|GPIO19, VSPIQ, U0CTS, EMAC_TXD0
32|NC|-|Not connected
33|IO21|I/O|GPIO21, VSPIHD, EMAC_TX_EN
34|RXD0|I/O|GPIO3, U0RXD, CLK_OUT2
35|TXD0|I/O|GPIO1, U0TXD, CLK_OUT3, EMAC_RXD2
36|IO22|I/O|GPIO22, VSPIWP, U0RTS, EMAC_TXD1
37|IO23|I/O|GPIO23, VSPID, HS1_STROBE
38|GND|P|Ground""",
}


def parse_rows(block):
    rows = []
    for ln in block.strip().split("\n"):
        n, nm, ty, fn = ln.split("|", 3)
        rows.append((int(n), nm, ty, fn))
    return rows


def esp_pins(rows, strap, extra_notes=None, accepts=(3.0, 3.6), vtxt="3.0 to 3.6 V (datasheet features, Operating Conditions)",
             strap_text="", ctl_note=""):
    """Turn datasheet rows into pin dicts. strap: set of pin names that are strapping pins (text says how)."""
    extra_notes = extra_notes or {}
    out = []
    for n, nm, ty, fn in rows:
        tag = [f"pad {n}"]
        if nm in ("GND", "EPAD"):
            pid = f"GND_{n}" if nm == "GND" else "EPAD"
            out.append(pin(pid, "GND" if nm == "GND" else "EPAD", "gnd",
                           ("Ground" if nm == "GND" else "Exposed ground pad under the module (the pad numbered " + str(n) + " in the datasheet)")
                           + f" (pad {n}). Connect every ground pad to the ground plane.", tag, _pad=str(n)))
        elif nm in ("3V3", "VBAT"):
            txt = "Power supply, 3.0 V to 3.6 V (datasheet operating conditions). " if nm == "3V3" else ""
            if nm == "VBAT":
                txt = "Datasheet: " + fn + " "
            out.append(pin(nm, nm, "power", txt + "Put a 10 uF capacitor close to this pad and keep the supply able to deliver the Wi-Fi transmit peaks.",
                           tag + [f"{accepts[0]}-{accepts[1]} V"], accepts=list(accepts), _pad=str(n)))
        elif nm == "EN":
            out.append(pin("EN", "EN", "ctl", "Chip enable, active high (datasheet: " + fn + "). Pull it up to 3V3 through a resistor, or the module may not start or may reset at random.",
                           tag, _pad=str(n)))
        elif nm == "NC":
            out.append(pin(f"NC_{n}", "NC", "nc", "Not connected inside the module (datasheet: " + fn + "). Leave it unconnected.", tag, _pad=str(n)))
        else:
            io_only_in = (ty.strip() == "I")
            gp = re.search(r'GPIO(\d+)', fn)
            kind = "input" if io_only_in else "io"
            note = extra_notes.get(nm, "")
            if nm in strap:
                kind = "strap"
                note = (strap_text and extra_notes.get(nm, strap_text)) or note
            base = f"Datasheet function column: {fn}."
            if io_only_in:
                base = "Input only (datasheet type I). " + base
            else:
                base += " 3.3 V logic."
            if note:
                base += " " + note
            d = dict(_pad=str(n))
            if not io_only_in:
                d["drives_v"] = 3.3
            if kind == "strap":
                d["warn"] = True
            out.append(pin(nm, nm, kind, base, tag, **d))
    return out

ESP_T.update({
    "wrover": """1|GND|P|Ground
2|3V3|P|Power supply
3|EN|I|Module-enable signal. Active high.
4|SENSOR_VP|I|GPIO36, ADC1_CH0, RTC_GPIO0
5|SENSOR_VN|I|GPIO39, ADC1_CH3, RTC_GPIO3
6|IO34|I|GPIO34, ADC1_CH6, RTC_GPIO4
7|IO35|I|GPIO35, ADC1_CH7, RTC_GPIO5
8|IO32|I/O|GPIO32, XTAL_32K_P (32.768 kHz crystal oscillator input), ADC1_CH4, TOUCH9, RTC_GPIO9
9|IO33|I/O|GPIO33, XTAL_32K_N (32.768 kHz crystal oscillator output), ADC1_CH5, TOUCH8, RTC_GPIO8
10|IO25|I/O|GPIO25, DAC_1, ADC2_CH8, RTC_GPIO6, EMAC_RXD0
11|IO26|I/O|GPIO26, DAC_2, ADC2_CH9, RTC_GPIO7, EMAC_RXD1
12|IO27|I/O|GPIO27, ADC2_CH7, TOUCH7, RTC_GPIO17, EMAC_RX_DV
13|IO14|I/O|GPIO14, ADC2_CH6, TOUCH6, RTC_GPIO16, MTMS, HSPICLK, HS2_CLK, SD_CLK, EMAC_TXD2
14|IO12|I/O|GPIO12, ADC2_CH5, TOUCH5, RTC_GPIO15, MTDI, HSPIQ, HS2_DATA2, SD_DATA2, EMAC_TXD3
15|GND|P|Ground
16|IO13|I/O|GPIO13, ADC2_CH4, TOUCH4, RTC_GPIO14, MTCK, HSPID, HS2_DATA3, SD_DATA3, EMAC_RX_ER
17|NC|-|See note 2
18|NC|-|See note 2
19|NC|-|See note 2
20|NC|-|See note 2
21|NC|-|See note 2
22|NC|-|See note 2
23|IO15|I/O|GPIO15, ADC2_CH3, TOUCH3, MTDO, HSPICS0, RTC_GPIO13, HS2_CMD, SD_CMD, EMAC_RXD3
24|IO2|I/O|GPIO2, ADC2_CH2, TOUCH2, RTC_GPIO12, HSPIWP, HS2_DATA0, SD_DATA0
25|IO0|I/O|GPIO0, ADC2_CH1, TOUCH1, RTC_GPIO11, CLK_OUT1, EMAC_TX_CLK
26|IO4|I/O|GPIO4, ADC2_CH0, TOUCH0, RTC_GPIO10, HSPIHD, HS2_DATA1, SD_DATA1, EMAC_TX_ER
27|NC|-|-
28|NC|-|-
29|IO5|I/O|GPIO5, VSPICS0, HS1_DATA6, EMAC_RX_CLK
30|IO18|I/O|GPIO18, VSPICLK, HS1_DATA7
31|IO19|I/O|GPIO19, VSPIQ, U0CTS, EMAC_TXD0
32|NC|-|-
33|IO21|I/O|GPIO21, VSPIHD, EMAC_TX_EN
34|RXD0|I/O|GPIO3, U0RXD, CLK_OUT2
35|TXD0|I/O|GPIO1, U0TXD, CLK_OUT3, EMAC_RXD2
36|IO22|I/O|GPIO22, VSPIWP, U0RTS, EMAC_TXD1
37|IO23|I/O|GPIO23, VSPID, HS1_STROBE
38|GND|P|Ground""",
    "s3wroom1": """1|GND|P|GND
2|3V3|P|Power supply
3|EN|I|High: on, enables the chip. Low: off, the chip powers off. Note: Do not leave the EN pin floating.
4|IO4|I/O/T|RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3
5|IO5|I/O/T|RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4
6|IO6|I/O/T|RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5
7|IO7|I/O/T|RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6
8|IO15|I/O/T|RTC_GPIO15, GPIO15, U0RTS, ADC2_CH4, XTAL_32K_P
9|IO16|I/O/T|RTC_GPIO16, GPIO16, U0CTS, ADC2_CH5, XTAL_32K_N
10|IO17|I/O/T|RTC_GPIO17, GPIO17, U1TXD, ADC2_CH6
11|IO18|I/O/T|RTC_GPIO18, GPIO18, U1RXD, ADC2_CH7, CLK_OUT3
12|IO8|I/O/T|RTC_GPIO8, GPIO8, TOUCH8, ADC1_CH7, SUBSPICS1
13|IO19|I/O/T|RTC_GPIO19, GPIO19, U1RTS, ADC2_CH8, CLK_OUT2, USB_D-
14|IO20|I/O/T|RTC_GPIO20, GPIO20, U1CTS, ADC2_CH9, CLK_OUT1, USB_D+
15|IO3|I/O/T|RTC_GPIO3, GPIO3, TOUCH3, ADC1_CH2
16|IO46|I/O/T|GPIO46
17|IO9|I/O/T|RTC_GPIO9, GPIO9, TOUCH9, ADC1_CH8, FSPIHD, SUBSPIHD
18|IO10|I/O/T|RTC_GPIO10, GPIO10, TOUCH10, ADC1_CH9, FSPICS0, FSPIIO4, SUBSPICS0
19|IO11|I/O/T|RTC_GPIO11, GPIO11, TOUCH11, ADC2_CH0, FSPID, FSPIIO5, SUBSPID
20|IO12|I/O/T|RTC_GPIO12, GPIO12, TOUCH12, ADC2_CH1, FSPICLK, FSPIIO6, SUBSPICLK
21|IO13|I/O/T|RTC_GPIO13, GPIO13, TOUCH13, ADC2_CH2, FSPIQ, FSPIIO7, SUBSPIQ
22|IO14|I/O/T|RTC_GPIO14, GPIO14, TOUCH14, ADC2_CH3, FSPIWP, FSPIDQS, SUBSPIWP
23|IO21|I/O/T|RTC_GPIO21, GPIO21
24|IO47|I/O/T|SPICLK_P_DIFF,GPIO47, SUBSPICLK_P_DIFF
25|IO48|I/O/T|SPICLK_N_DIFF,GPIO48, SUBSPICLK_N_DIFF
26|IO45|I/O/T|GPIO45
27|IO0|I/O/T|RTC_GPIO0, GPIO0
28|IO35|I/O/T|SPIIO6, GPIO35, FSPID, SUBSPID
29|IO36|I/O/T|SPIIO7, GPIO36, FSPICLK, SUBSPICLK
30|IO37|I/O/T|SPIDQS, GPIO37, FSPIQ, SUBSPIQ
31|IO38|I/O/T|GPIO38, FSPIWP, SUBSPIWP
32|IO39|I/O/T|MTCK, GPIO39, CLK_OUT3, SUBSPICS1
33|IO40|I/O/T|MTDO, GPIO40, CLK_OUT2
34|IO41|I/O/T|MTDI, GPIO41, CLK_OUT1
35|IO42|I/O/T|MTMS, GPIO42
36|RXD0|I/O/T|U0RXD, GPIO44, CLK_OUT2
37|TXD0|I/O/T|U0TXD, GPIO43, CLK_OUT1
38|IO2|I/O/T|RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1
39|IO1|I/O/T|RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0
40|GND|P|GND
41|EPAD|P|GND""",
    "s3mini1": """1|GND|P|GND
2|GND|P|GND
3|3V3|P|Power supply
4|IO0|I/O/T|RTC_GPIO0, GPIO0
5|IO1|I/O/T|RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0
6|IO2|I/O/T|RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1
7|IO3|I/O/T|RTC_GPIO3, GPIO3, TOUCH3, ADC1_CH2
8|IO4|I/O/T|RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3
9|IO5|I/O/T|RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4
10|IO6|I/O/T|RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5
11|IO7|I/O/T|RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6
12|IO8|I/O/T|RTC_GPIO8, GPIO8, TOUCH8, ADC1_CH7, SUBSPICS1
13|IO9|I/O/T|RTC_GPIO9, GPIO9, TOUCH9, ADC1_CH8, FSPIHD, SUBSPIHD
14|IO10|I/O/T|RTC_GPIO10, GPIO10, TOUCH10, ADC1_CH9, FSPICS0, FSPIIO4, SUBSPICS0
15|IO11|I/O/T|RTC_GPIO11, GPIO11, TOUCH11, ADC2_CH0, FSPID, FSPIIO5, SUBSPID
16|IO12|I/O/T|RTC_GPIO12, GPIO12, TOUCH12, ADC2_CH1, FSPICLK, FSPIIO6, SUBSPICLK
17|IO13|I/O/T|RTC_GPIO13, GPIO13, TOUCH13, ADC2_CH2, FSPIQ, FSPIIO7, SUBSPIQ
18|IO14|I/O/T|RTC_GPIO14, GPIO14, TOUCH14, ADC2_CH3, FSPIWP, FSPIDQS, SUBSPIWP
19|IO15|I/O/T|RTC_GPIO15, GPIO15, U0RTS, ADC2_CH4, XTAL_32K_P
20|IO16|I/O/T|RTC_GPIO16, GPIO16, U0CTS, ADC2_CH5, XTAL_32K_N
21|IO17|I/O/T|RTC_GPIO17, GPIO17, U1TXD, ADC2_CH6
22|IO18|I/O/T|RTC_GPIO18, GPIO18, U1RXD, ADC2_CH7, CLK_OUT3
23|IO19|I/O/T|RTC_GPIO19, GPIO19, U1RTS, ADC2_CH8, CLK_OUT2, USB_D-
24|IO20|I/O/T|RTC_GPIO20, GPIO20, U1CTS, ADC2_CH9, CLK_OUT1, USB_D+
25|IO21|I/O/T|RTC_GPIO21, GPIO21
26|IO26|I/O/T|SPICS1, GPIO26
27|IO47|I/O/T|SPICLK_P_DIFF, GPIO47, SUBSPICLK_P_DIFF
28|IO33|I/O/T|SPIIO4, GPIO33, FSPIHD, SUBSPIHD
29|IO34|I/O/T|SPIIO5, GPIO34, FSPICS0, SUBSPICS0
30|IO48|I/O/T|SPICLK_N_DIFF, GPIO48, SUBSPICLK_N_DIFF
31|IO35|I/O/T|SPIIO6, GPIO35, FSPID, SUBSPID
32|IO36|I/O/T|SPIIO7, GPIO36, FSPICLK, SUBSPICLK
33|IO37|I/O/T|SPIDQS, GPIO37, FSPIQ, SUBSPIQ
34|IO38|I/O/T|GPIO38, FSPIWP, SUBSPIWP
35|IO39|I/O/T|MTCK, GPIO39, CLK_OUT3, SUBSPICS1
36|IO40|I/O/T|MTDO, GPIO40, CLK_OUT2
37|IO41|I/O/T|MTDI, GPIO41, CLK_OUT1
38|IO42|I/O/T|MTMS, GPIO42
39|TXD0|I/O/T|U0TXD, GPIO43, CLK_OUT1
40|RXD0|I/O/T|U0RXD, GPIO44, CLK_OUT2
41|IO45|I/O/T|GPIO45
42|GND|P|GND
43|GND|P|GND
44|IO46|I/O/T|GPIO46
45|EN|I|High: on, enables the chip. Low: off, the chip powers off. Note: Do not leave the EN pin floating.
46|GND|P|GND
47|GND|P|GND
48|GND|P|GND
49|GND|P|GND
50|GND|P|GND
51|GND|P|GND
52|GND|P|GND
53|GND|P|GND
54|GND|P|GND
55|GND|P|GND
56|GND|P|GND
57|GND|P|GND
58|GND|P|GND
59|GND|P|GND
60|GND|P|GND
61|GND|P|GND
62|GND|P|GND
63|GND|P|GND
64|GND|P|GND
65|GND|P|GND""",
    "c3wroom02": """1|3V3|P|Power supply
2|EN|I|High: on, enables the chip. Low: off, the chip powers off. Note: Do not leave the EN pin floating.
3|IO4|I/O/T|GPIO4, ADC1_CH4, FSPIHD, MTMS
4|IO5|I/O/T|GPIO5, ADC2_CH0, FSPIWP, MTDI
5|IO6|I/O/T|GPIO6, FSPICLK, MTCK
6|IO7|I/O/T|GPIO7, FSPID, MTDO
7|IO8|I/O/T|GPIO8
8|IO9|I/O/T|GPIO9
9|GND|P|Ground
10|IO10|I/O/T|GPIO10, FSPICS0
11|RXD|I/O/T|GPIO20, U0RXD
12|TXD|I/O/T|GPIO21, U0TXD
13|IO18|I/O/T|GPIO18, USB_D-
14|IO19|I/O/T|GPIO19, USB_D+
15|IO3|I/O/T|GPIO3, ADC1_CH3
16|IO2|I/O/T|GPIO2, ADC1_CH2, FSPIQ
17|IO1|I/O/T|GPIO1, ADC1_CH1, XTAL_32K_N
18|IO0|I/O/T|GPIO0, ADC1_CH0, XTAL_32K_P
19|GND|P|Ground""",
    "c6wroom1": """1|GND|P|Ground
2|3V3|P|Power supply
3|EN|I|High: on, enables the chip. Low: off, the chip powers off. Note: Do not leave the EN pin floating.
4|IO4|I/O/T|MTMS, GPIO4, LP_GPIO4, LP_UART_RXD, ADC1_CH4, FSPIHD
5|IO5|I/O/T|MTDI, GPIO5, LP_GPIO5, LP_UART_TXD, ADC1_CH5, FSPIWP
6|IO6|I/O/T|MTCK, GPIO6, LP_GPIO6, LP_I2C_SDA, ADC1_CH6, FSPICLK
7|IO7|I/O/T|MTDO, GPIO7, LP_GPIO7, LP_I2C_SCL, FSPID
8|IO0|I/O/T|GPIO0, XTAL_32K_P, LP_GPIO0, LP_UART_DTRN, ADC1_CH0
9|IO1|I/O/T|GPIO1, XTAL_32K_N, LP_GPIO1, LP_UART_DSRN, ADC1_CH1
10|IO8|I/O/T|GPIO8
11|IO10|I/O/T|GPIO10
12|IO11|I/O/T|GPIO11
13|IO12|I/O/T|GPIO12, USB_D-
14|IO13|I/O/T|GPIO13, USB_D+
15|IO9|I/O/T|GPIO9
16|IO18|I/O/T|GPIO18, SDIO_CMD, FSPICS2
17|IO19|I/O/T|GPIO19, SDIO_CLK, FSPICS3
18|IO20|I/O/T|GPIO20, SDIO_DATA0, FSPICS4
19|IO21|I/O/T|GPIO21, SDIO_DATA1, FSPICS5
20|IO22|I/O/T|GPIO22, SDIO_DATA2
21|IO23|I/O/T|GPIO23, SDIO_DATA3
22|NC|-|NC
23|IO15|I/O/T|GPIO15
24|RXD0|I/O/T|U0RXD, GPIO17, FSPICS1
25|TXD0|I/O/T|U0TXD, GPIO16, FSPICS0
26|IO3|I/O/T|GPIO3, LP_GPIO3, LP_UART_CTSN, ADC1_CH3
27|IO2|I/O/T|GPIO2, LP_GPIO2, LP_UART_RTSN, ADC1_CH2, FSPIQ
28|GND|P|Ground
29|EPAD|P|Ground""",
    "c6mini1": """1|GND|P|Ground
2|GND|P|Ground
3|3V3|P|Power supply
4|NC|-|NC
5|IO2|I/O/T|GPIO2, LP_GPIO2, LP_UART_RTSN, ADC1_CH2, FSPIQ
6|IO3|I/O/T|GPIO3, LP_GPIO3, LP_UART_CTSN, ADC1_CH3
7|NC|-|NC
8|EN|I|High: on, enables the chip. Low: off, the chip powers off. Note: Do not leave the EN pin floating.
9|IO4|I/O/T|MTMS, GPIO4, LP_GPIO4, LP_UART_RXD, ADC1_CH4, FSPIHD
10|IO5|I/O/T|MTDI, GPIO5, LP_GPIO5, LP_UART_TXD, ADC1_CH5, FSPIWP
11|GND|P|Ground
12|IO0|I/O/T|GPIO0, XTAL_32K_P, LP_GPIO0, LP_UART_DTRN, ADC1_CH0
13|IO1|I/O/T|GPIO1, XTAL_32K_N, LP_GPIO1, LP_UART_DSRN, ADC1_CH1
14|GND|P|Ground
15|IO6|I/O/T|MTCK, GPIO6, LP_GPIO6, LP_I2C_SDA, ADC1_CH6, FSPICLK
16|IO7|I/O/T|MTDO, GPIO7, LP_GPIO7, LP_I2C_SCL, FSPID
17|IO12|I/O/T|GPIO12, USB_D-
18|IO13|I/O/T|GPIO13, USB_D+
19|IO14|I/O/T|GPIO14
20|IO15|I/O/T|GPIO15
21|NC|-|NC
22|IO8|I/O/T|GPIO8
23|IO9|I/O/T|GPIO9
24|IO18|I/O/T|GPIO18, SDIO_CMD, FSPICS2
25|IO19|I/O/T|GPIO19, SDIO_CLK, FSPICS3
26|IO20|I/O/T|GPIO20, SDIO_DATA0, FSPICS4
27|IO21|I/O/T|GPIO21, SDIO_DATA1, FSPICS5
28|IO22|I/O/T|GPIO22, SDIO_DATA2
29|IO23|I/O/T|GPIO23, SDIO_DATA3
30|RXD0|I/O/T|U0RXD, GPIO17, FSPICS1
31|TXD0|I/O/T|U0TXD, GPIO16, FSPICS0
32|NC|-|NC
33|NC|-|NC
34|NC|-|NC
35|NC|-|NC
36|GND|P|Ground
37|GND|P|Ground
38|GND|P|Ground
39|GND|P|Ground
40|GND|P|Ground
41|GND|P|Ground
42|GND|P|Ground
43|GND|P|Ground
44|GND|P|Ground
45|GND|P|Ground
46|GND|P|Ground
47|GND|P|Ground
48|GND|P|Ground
49|GND|P|Ground
50|GND|P|Ground
51|GND|P|Ground
52|GND|P|Ground
53|GND|P|Ground""",
    "h2mini1": """1|GND|P|Ground
2|GND|P|Ground
3|3V3|P|Power supply
4|NC|-|NC
5|IO2|I/O/T|GPIO2, FSPIWP, ADC1_CH1, MTMS
6|IO3|I/O/T|GPIO3, FSPIHD, ADC1_CH2, MTDO
7|NC|-|NC
8|EN|I|High: on, enables the chip. Low: off, the chip powers off. Note: Do not leave the EN pin floating.
9|IO0|I/O/T|GPIO0, FSPIQ
10|IO1|I/O/T|GPIO1, FSPICS0, ADC1_CH0
11|GND|P|Ground
12|IO13|I/O/T|GPIO13, XTAL_32K_P
13|IO14|I/O/T|GPIO14, XTAL_32K_N
14|GND|P|Ground
15|VBAT|P|Connected to internal 3V3 power supply (Default) or external battery power supply (3.0 ~ 3.6 V).
16|IO12|I/O/T|GPIO12
17|NC|-|NC
18|IO4|I/O/T|GPIO4, FSPICLK, ADC1_CH3, MTCK
19|IO5|I/O/T|GPIO5, FSPID, ADC1_CH4, MTDI
20|IO10|I/O/T|GPIO10, ZCD0
21|IO11|I/O/T|GPIO11, ZCD1
22|IO8|I/O/T|GPIO8
23|IO9|I/O/T|GPIO9
24|IO22|I/O/T|GPIO22
25|IO25|I/O/T|GPIO25, FSPICS3
26|IO26|I/O/T|GPIO26, FSPICS4, USB_D-
27|IO27|I/O/T|GPIO27, FSPICS5, USB_D+
28|NC|-|NC
29|NC|-|NC
30|RXD0|I/O/T|GPIO23, FSPICS1, U0RXD
31|TXD0|I/O/T|GPIO24, FSPICS2, U0TXD
32|NC|-|NC
33|NC|-|NC
34|NC|-|NC
35|NC|-|NC
36|GND|P|Ground
37|GND|P|Ground
38|GND|P|Ground
39|GND|P|Ground
40|GND|P|Ground
41|GND|P|Ground
42|GND|P|Ground
43|GND|P|Ground
44|GND|P|Ground
45|GND|P|Ground
46|GND|P|Ground
47|GND|P|Ground
48|GND|P|Ground
49|GND|P|Ground
50|GND|P|Ground
51|GND|P|Ground
52|GND|P|Ground
53|GND|P|Ground""",
    "c3mini1": """1|GND|P|Ground
2|GND|P|Ground
3|3V3|P|Power supply
4|NC|-|NC
5|IO2|I/O/T|GPIO2, ADC1_CH2, FSPIQ
6|IO3|I/O/T|GPIO3, ADC1_CH3
7|NC|-|NC
8|EN|I|High: on, enables the chip. Low: off, the chip powers off. Note: Do not leave the EN pin floating.
9|NC|-|NC
10|NC|-|NC
11|GND|P|Ground
12|IO0|I/O/T|GPIO0, ADC1_CH0, XTAL_32K_P
13|IO1|I/O/T|GPIO1, ADC1_CH1, XTAL_32K_N
14|GND|P|Ground
15|NC|-|NC
16|IO10|I/O/T|GPIO10, FSPICS0
17|NC|-|NC
18|IO4|I/O/T|GPIO4, ADC1_CH4, FSPIHD, MTMS
19|IO5|I/O/T|GPIO5, ADC2_CH0, FSPIWP, MTDI
20|IO6|I/O/T|GPIO6, FSPICLK, MTCK
21|IO7|I/O/T|GPIO7, FSPID, MTDO
22|IO8|I/O/T|GPIO8
23|IO9|I/O/T|GPIO9
24|NC|-|NC
25|NC|-|NC
26|IO18|I/O/T|GPIO18, USB_D-
27|IO19|I/O/T|GPIO19, USB_D+
28|NC|-|NC
29|NC|-|NC
30|RXD0|I/O/T|GPIO20, U0RXD
31|TXD0|I/O/T|GPIO21, U0TXD
32|NC|-|NC
33|NC|-|NC
34|NC|-|NC
35|NC|-|NC
36|GND|P|Ground
37|GND|P|Ground
38|GND|P|Ground
39|GND|P|Ground
40|GND|P|Ground
41|GND|P|Ground
42|GND|P|Ground
43|GND|P|Ground
44|GND|P|Ground
45|GND|P|Ground
46|GND|P|Ground
47|GND|P|Ground
48|GND|P|Ground
49|GND|P|Ground
50|GND|P|Ground
51|GND|P|Ground
52|GND|P|Ground
53|GND|P|Ground""",
})
