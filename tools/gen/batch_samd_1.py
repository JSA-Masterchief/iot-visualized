"""Batch: Adafruit SAMD51 boards (samd group, part 1).

Geometry: Adafruit's own Eagle .brd files (github.com/adafruit/<repo>), read with tools/eagle.py.
These files carry no pad names, so each header pad is named by its order along its row. Each order
comes from Adafruit's pinout drawing for that board (quoted in each entry's sources).
The chip is the ATSAMD51 (Microchip SAM D5x/E5x datasheet DS60001507N). Pin capabilities
(pincaps.json) come from the core's variant.cpp for the board and from the datasheet's multiplexing table.

    python tools/gen/batch_samd_1.py      (from the repo root; writes components/<id>/)
"""
import sys
from pathlib import Path

from common import S, pin, part, emit, COMP

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/"
           "scratchpad/agents/samd/dl")
GH = "https://github.com/adafruit/"
RAW = "https://raw.githubusercontent.com/adafruit/"
CORE = "https://github.com/adafruit/ArduinoCore-samd/blob/1.7.17/variants/"
DATASHEET = ("https://ww1.microchip.com/downloads/aemDocuments/documents/MCU32/ProductDocuments/DataSheets/"
             "SAM-D5x-E5x-Family-Data-Sheet-DS60001507.pdf")
LEARN = "https://learn.adafruit.com/"


# ----------------------------------------------------------------- geometry
def load_board(folder, fname, rows, main_key, usb_key=None, main_name=None, chip_label=None):
    """rows: {element name: (order, [pin ids])}. order 'x' = pads left to right, 'y' = top to bottom.
    Only the numbered pads are used; castellated edge pads (named 1C, 2C ...) are not headers."""
    d = eagle.read(str(BRD / folder / fname))
    els = {e["name"]: e for e in d["elements"]}
    header_rows, seen = [], set()
    for nm, (order, ids) in rows.items():
        e = els[nm]
        th = [q for q in e["pads"] if q["drill"] > 0 and q["name"].isdigit()]
        assert len(th) == len(ids), f"{fname} {nm}: {len(th)} pads, {len(ids)} names"
        th.sort(key=(lambda q: q["x"]) if order == "x" else (lambda q: -q["y"]))
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q, i in zip(th, ids):
            assert i not in seen, i
            seen.add(i)
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=i))
        header_rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e["name"] in rows:
            continue
        for q in e["pads"]:
            if q["drill"] > 0 and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = []
    for e in d["elements"]:
        if e.get("bottom") or not any(q["drill"] == 0 for q in e["pads"]):
            continue
        smd.append(dict(name=e["name"], value=e["value"] or "", package=e["package"] or "",
                        pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6))
                              for q in e["pads"] if q["drill"] == 0]))
    main = main_name or next((e["name"] for e in smd if main_key.upper() in e["value"].upper()), None)
    if main is None:
        main = max(smd, key=lambda e: len(e["pads"]))["name"]
    if chip_label:
        for e in smd:
            if e["name"] == main:
                e["value"] = chip_label
    usb = None
    if usb_key:
        usb = next((e["name"] for e in smd if usb_key in e["package"].upper()), None)
        assert usb, f"{fname}: no {usb_key} element"
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=header_rows, other_th=other, smd=smd,
             main=main)
    return g, usb


# ----------------------------------------------------------------- build.py helper (copied into each build.py)
HELPER = '''
import math
import kit, fam


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more header rows.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = fam._p()
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    cx = {}
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        cx[e["name"]] = (mx, my)
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t,
                    kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if "TERMBLOCK" in pk:
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (
                kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            if name.startswith("LED") or "LED" in pk:
                m = kit.mat("led_smd", (0.9, 0.9, 0.85), 0, .3)
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
            if e["name"] == g["main"] and e.get("value"):
                fam.chip_text(e["value"][:10], min(bw, bh) * 0.2 + 0.25, mx, my, t + 0.92)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"])
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            if row["horiz"]:
                kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)
            else:
                kit.pin_anchor(h["id"], h["x"] + row["out"] * st, h["y"], t + 0.8)
    for pid, ename in parts_at.items():
        x, y = cx.get(ename, (0.0, 0.0))
        kit.part_anchor(pid, x, y, t + 2.2)
'''


def build_text(doc, g, colour, parts_at, anchored):
    return f'''"""{doc}"""
{HELPER}

kit.start()
g = {g!r}
eagle_multi(g, colour={colour!r}, parts_at={parts_at!r}, anchored={sorted(anchored)!r})
kit.export()
'''



# ----------------------------------------------------------------- one SAMD51 board
def samd_board(cid, folder, fname, name, summary, fqbn, specs, gotchas, sources, rows, main_key,
               spec_map, sketch_title, sketch, model_notes, interfaces, chip_label, camera=(30, 60, 50)):
    """Like dev_board in batch_adadev_1.py, but the only drawn part is the chip (the micro-USB
    jack is a through-hole part the Eagle geometry helper does not draw, so it is named in the
    USB pin's text instead)."""
    g, _ = load_board(folder, fname, rows, main_key, None, None, chip_label)
    by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in spec_map if k not in by_id]
    assert not missing, f"{cid}: spec ids not on the board: {missing}"
    pins = [pin(pid, nm, kind, text, [], **extra) for pid, (nm, kind, text, extra) in spec_map.items()]
    parts = [part("chip", "ATSAMD51 microcontroller",
                  "The microcontroller: an ATSAMD51 with an ARM Cortex-M4F core running at up to 120 MHz. "
                  "Every pin on the headers is wired to it.")]
    build = build_text(
        f"{name}. Units: mm. Outline, holes and header pads come from Adafruit's Eagle file {fname} in {folder}. "
        "Header pad names come from Adafruit's pinout drawing (see sources). The ATSAMD51 chip and the other "
        "parts are simplified boxes sized to their pads.",
        g, (0.02, 0.02, 0.025), {"chip": g["main"]}, set(spec_map))
    data = dict(name=name, category="board", summary=summary, interfaces=interfaces,
                logic_v=3.3, max_input_v=3.3, camera=list(camera), specs=specs, pins=pins, parts=parts,
                gotchas=gotchas, model_notes=model_notes, sources=sources,
                code=dict(title=sketch_title, fqbn=fqbn, libraries=[]))
    emit(cid, build, data, "blink_led", sketch)


BLINK_LED = """
// Blink the on-board LED on pin 13 once a second. No wiring needed.
// LED_BUILTIN is pin 13 on this board (variant.h: PIN_LED_13).

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
"""

# =============================================================== 1. Feather M4 Express (ATSAMD51J)
# Eagle rows (JP1: 16 pads, JP3: 12 pads). Each list runs in the order of the pads by x, from the
# end of the row that the pinout drawing puts at the top (RST, then BAT) down to the bottom
# (D4, then SDA). The drawing of the pinout lists the 16-pin row on the right and the 12-pin row on the left.
FEATHER_M4_ROWS = {
    "JP1": ("x", ["RST", "3V", "AREF", "GND", "A0", "A1", "A2", "A3", "A4", "A5",
                  "SCK", "MOSI", "MISO", "D0", "D1", "D4"]),
    "JP3": ("x", ["BAT", "EN", "USB", "D13", "D12", "D11", "D10", "D9", "D6", "D5", "SCL", "SDA"]),
}
FEATHER_M4_PINS = {
    "BAT": ("BAT", "lead", "Battery positive: the JST PH connector for an optional LiPo cell (Adafruit guide). "
            "The product page gives a 100 mA LiPo charger. The guide gives no voltage range here, so check the "
            "board documentation before you connect a cell.", {}),
    "EN": ("EN", "ctl", "Enable for the 3.3 V regulator. It is pulled up on the board. Tie it to ground to switch "
           "the 3.3 V regulator off (Adafruit guide).", {}),
    "USB": ("USB", "lead", "The positive voltage to and from the micro-USB jack when USB is connected (Adafruit guide). "
            "The guide gives no voltage range for this pin.", {}),
    "D13": ("D13", "gpio", "PA23, the red LED next to the USB jack (Adafruit guide and product page). It is also a PWM "
            "output (TCC0 channel 3 in variant.cpp).", {}),
    "D12": ("D12", "gpio", "PA22, a PWM output (TCC0 channel 2 in variant.cpp).", {}),
    "D11": ("D11", "gpio", "PA21, a PWM output (TCC0 channel 1 in variant.cpp).", {}),
    "D10": ("D10", "gpio", "PA20, a PWM output (TCC0 channel 0 in variant.cpp).", {}),
    "D9": ("D9", "gpio", "PA19, a PWM output (TCC1 channel 3 in variant.cpp).", {}),
    "D6": ("D6", "gpio", "PA18, a PWM output (TCC1 channel 2 in variant.cpp).", {}),
    "D5": ("D5", "gpio", "PA16, a PWM output (TCC1 channel 0 in variant.cpp).", {}),
    "SCL": ("SCL", "sig_in", "PA13, the default I2C clock (SERCOM2 pad 1, the Wire SCL in variant.cpp). The board "
            "has no pull-up on this pin. Add a 2.2 K to 10 K pull-up to 3.3 V for I2C (Adafruit guide).", {}),
    "SDA": ("SDA", "io", "PA12, the default I2C data (SERCOM2 pad 0, the Wire SDA in variant.cpp). The board has no "
            "pull-up on this pin. Add a 2.2 K to 10 K pull-up to 3.3 V for I2C (Adafruit guide).", dict(drives_v=3.3)),
    "3V": ("3V", "power", "3.3 V output from the on-board regulator, 500 mA peak (Adafruit product page and guide).",
           dict(volts=3.3)),
    "GND": ("GND", "gnd", "Ground, shared with your circuit.", {}),
    "RST": ("RST", "sig_in", "Reset. Tie this pin to ground to reset the ATSAMD51 by hand and to start the bootloader "
            "(Adafruit guide). Leave it open for normal use.", {}),
    "AREF": ("AREF", "analog", "The analog reference pin (DAC/VREFP in variant.cpp). Adafruit's guide says it is tied "
             "to 3.3 V on this board, because a silicon bug stops the DACs working otherwise. Never give it more than 3.3 V.", {}),
    "A0": ("A0", "analog", "PA02, ADC input channel 0. It is also the DAC output VOUT0, and the guide says it can be set "
           "from 0 to 3.3 V (Adafruit guide, variant.cpp).", {}),
    "A1": ("A1", "analog", "PA05, ADC input channel 5. It is also the second DAC output, VOUT1 (Adafruit guide, variant.cpp).", {}),
    "A2": ("A2", "analog", "PB08, ADC input channel 2 and a PWM output (TC4 channel 0 in variant.cpp). The guide says A2, "
           "A4 and A5 cannot do PWM in CircuitPython, but the Arduino core does map a PWM channel to them.", {}),
    "A3": ("A3", "analog", "PB09, ADC input channel 3 and a PWM output (TC4 channel 1 in variant.cpp).", {}),
    "A4": ("A4", "analog", "PA04, ADC input channel 4 and a PWM output (TC0 channel 0 in variant.cpp). See the CircuitPython "
           "note under A2.", {}),
    "A5": ("A5", "analog", "PA06, ADC input channel 6 and a PWM output (TC1 channel 0 in variant.cpp). See the CircuitPython "
           "note under A2.", {}),
    "SCK": ("SCK", "sig_out", "PA17, the default SPI clock (SERCOM1 pad 1, PIN_SPI_SCK 25 in variant.h). Drives 3.3 V.",
            dict(drives_v=3.3)),
    "MOSI": ("MOSI", "sig_out", "PB23, the default SPI data out (SERCOM1 pad 3, PIN_SPI_MOSI 24 in variant.h). Drives 3.3 V.",
             dict(drives_v=3.3)),
    "MISO": ("MISO", "sig_in", "PB22, the default SPI data in (SERCOM1 pad 2, PIN_SPI_MISO 23 in variant.h).", {}),
    "D0": ("D0", "gpio", "PB17, Serial1 receive (SERCOM5 pad 1, the RX of Serial1 in variant.h), and a PWM output. The "
           "guide lists this pin as #0 / RX.", {}),
    "D1": ("D1", "gpio", "PB16, Serial1 transmit (SERCOM5 pad 0, the TX of Serial1 in variant.h), and a PWM output. The "
           "guide lists this pin as #1 / TX.", {}),
    "D4": ("D4", "gpio", "PA14, a PWM output (TC3 channel 0 in variant.cpp).", {}),
}
FEATHER_M4_SOURCES = [
    S("Adafruit product 3857: Feather M4 Express", "https://www.adafruit.com/product/3857",
      "product name, ATSAMD51 with a 120 MHz Cortex-M4 core, 512 KB flash and 192 KB RAM, 3.3 V logic and power, "
      "3.3 V regulator with 500 mA peak output, 100 mA LiPo charger, 21 GPIO, 16 PWM outputs, 6 SERCOM, 2 DAC outputs, "
      "2 MB SPI flash, red LED on pin 13"),
    S("Adafruit Feather M4 Express pinouts guide", LEARN + "adafruit-feather-m4-express-atsamd51/pinouts",
      "the meaning of BAT, USB, EN, 3V (500 mA), RST and ARef; 'All logic is 3.3V'; A0 and A1 as DAC outputs; "
      "no pull-ups on SDA and SCL; RST and AREF notes"),
    S("Adafruit Feather M4 Express pinout drawing (PDF)", RAW + "Adafruit-Feather-M4-Express-PCB/master/"
      "Adafruit%20Feather%20M4%20Express%20Pinout.pdf",
      "pin names along the two header rows, their order from top to bottom, and the PA port of each pin"),
    S("Adafruit Feather M4 Express Eagle file (Adafruit Feather M4 Express.brd)", GH + "Adafruit-Feather-M4-Express-PCB",
      "board outline 50.8 x 22.86 mm, header pad positions and counts (16 and 12 pads), chip position"),
    S("ArduinoCore-samd 1.7.17 variants/feather_m4/variant.cpp", CORE + "feather_m4/variant.cpp",
      "per-pin port, PWM channel, ADC channel, DAC channel, SERCOM pad and external interrupt for every Dn and An"),
    S("ArduinoCore-samd 1.7.17 variants/feather_m4/variant.h", CORE + "feather_m4/variant.h",
      "LED_BUILTIN is pin 13 (PIN_LED_13); A0 is pin 14; Wire SDA 21 and SCL 22; SPI MISO 23, MOSI 24, SCK 25; "
      "Serial1 RX 0 and TX 1"),
    S("SAM D5x/E5x Family datasheet DS60001507N", DATASHEET,
      "I/O multiplexing (Table 6-1: AIN, SERCOM, TC and TCC signals per PA/PB pin) and the VDDIO supply range "
      "1.71 V to 3.63 V (section 7, power supply pins)"),
]
FEATHER_M4_SPECS = [
    ["Processor", "ATSAMD51 (product page), Cortex-M4F core at 120 MHz; the Eagle file names it ATSAMD51J"],
    ["Memory", "512 KB flash and 192 KB RAM on the chip, plus a 2 MB SPI flash on the board (product page)"],
    ["Logic level", "3.3 V on all I/O pins (product page and Adafruit guide: 'All logic is 3.3V')"],
    ["Power in", "micro-USB, or a LiPo cell on the JST PH connector with a 100 mA charger (product page)"],
    ["3.3 V output", "500 mA peak from the regulator (product page and guide)"],
    ["Peripherals", "21 GPIO, 16 PWM outputs, 6 SERCOM (I2C, SPI or UART), 2 DAC outputs, 6 analog inputs (product page)"],
    ["Board", "50.8 x 22.86 mm, Feather format (Eagle file outline)"],
]
FEATHER_M4_GOTCHAS = [
    "The pins are 3.3 V logic. Do not connect a 5 V signal to a pin. Use a level shifter for 5 V sensors.",
    "Pin 13 is the red LED next to the USB jack, so a sensor on D13 also switches that LED.",
    "SDA and SCL have no pull-up resistors on this board. Add 2.2 K to 10 K pull-ups to 3.3 V for I2C devices.",
    "Pulling EN to ground switches off the 3.3 V regulator, so the board and anything it powers lose 3.3 V.",
]
FEATHER_M4_NOTES = (
    "Board outline (50.8 x 22.86 mm), both header rows (16 and 12 pads) and the chip's pad row come from "
    "Adafruit's Eagle file (exact). The Eagle file has no pad names, so each name is matched to a pad by its order "
    "along its row, with Adafruit's pinout drawing as the reference (the 16-pin row is the right-hand row in "
    "that drawing and the 12-pin row is the left). Pin names are the drawing's and the guide's. The ATSAMD51 chip, "
    "the regulator, the charger and the micro-USB jack are simplified boxes placed from the Eagle file. The "
    "micro-USB jack is a through-hole part the geometry helper does not draw, so only the chip is listed as a part."
)

# ----------------------------------------------------------------- pin capabilities (pincaps.json)
CORE_CAPS = S("ArduinoCore-samd 1.7.17 variants/feather_m4/variant.cpp", CORE + "feather_m4/variant.cpp",
              "per-pin PWM channel, ADC channel, DAC output, SERCOM pad and external interrupt for every Dn and An")
DS_CAPS = S("SAM D5x/E5x Family datasheet DS60001507N", DATASHEET,
            "Table 6-1 multiplexed peripheral signals: the AIN, SERCOM, TC and TCC functions of each PA/PB pin")
GUIDE_CAPS = S("Adafruit Feather M4 Express pinouts guide", LEARN + "adafruit-feather-m4-express-atsamd51/pinouts",
               "'All pins can be interrupt inputs'; 'Nearly all pins can do PWM output'; A2, A4 and A5 are not PWM in CircuitPython")


def write_caps(cid, sources, pins):
    """pins: {pin id: (caps, note, src indexes)}. Writes components/<cid>/pincaps.json."""
    import json
    out = {"sources": sources, "pins": {}}
    for pid, (caps, note, src) in pins.items():
        d = {"caps": caps.split()}
        if note:
            d["note"] = note
        d["src"] = src
        out["pins"][pid] = d
    (COMP / cid / "pincaps.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


FEATHER_M4_CAPS = {
    "D0": ("uart_rx pwm interrupt", "Serial1 RX on the default pin 0 (variant.h).", [0, 1, 2]),
    "D1": ("uart_tx pwm interrupt", "Serial1 TX on the default pin 1 (variant.h).", [0, 1, 2]),
    "D4": ("pwm interrupt", "", [0, 1, 2]),
    "D5": ("pwm interrupt", "", [0, 1, 2]),
    "D6": ("pwm interrupt", "", [0, 1, 2]),
    "D9": ("pwm interrupt", "", [0, 1, 2]),
    "D10": ("pwm interrupt", "", [0, 1, 2]),
    "D11": ("pwm interrupt", "", [0, 1, 2]),
    "D12": ("pwm interrupt", "", [0, 1, 2]),
    "D13": ("pwm interrupt led", "The red LED next to the USB jack, which LED_BUILTIN names.", [0, 1, 2]),
    "A0": ("adc dac interrupt", "Also the DAC output VOUT0 (variant.cpp).", [0, 1, 2]),
    "A1": ("adc dac interrupt", "Also the second DAC output VOUT1 (variant.cpp).", [0, 1, 2]),
    "A2": ("adc pwm interrupt", "The guide says A2, A4 and A5 are not PWM in CircuitPython; the Arduino core does map PWM here.", [0, 1, 2]),
    "A3": ("adc pwm interrupt", "", [0, 1, 2]),
    "A4": ("adc pwm interrupt", "Not PWM in CircuitPython, per the guide (see A2).", [0, 1, 2]),
    "A5": ("adc pwm interrupt", "Not PWM in CircuitPython, per the guide (see A2).", [0, 1, 2]),
    "SCL": ("i2c_scl pwm interrupt", "The default Wire SCL. The board has no pull-up here.", [0, 1, 2]),
    "SDA": ("i2c_sda pwm interrupt", "The default Wire SDA. The board has no pull-up here.", [0, 1, 2]),
    "SCK": ("spi_sck interrupt", "The default SPI clock.", [0, 1, 2]),
    "MOSI": ("spi_mosi interrupt", "The default SPI data out.", [0, 1, 2]),
    "MISO": ("spi_miso interrupt", "The default SPI data in.", [0, 1, 2]),
    "AREF": ("", "Analog reference input. The guide says it is tied to 3.3 V on this board.", [2]),
}

# =============================================================== build the Feather M4 Express entry
samd_board(
    "adafruit-feather-m4-express", "Adafruit-Feather-M4-Express-PCB", "Adafruit Feather M4 Express.brd",
    "Feather M4 Express (Adafruit)",
    "A Feather-format board with the ATSAMD51 Cortex-M4F at 120 MHz, 2 MB of SPI flash, a LiPo charger and USB, for CircuitPython and Arduino projects.",
    "adafruit:samd:adafruit_feather_m4",
    FEATHER_M4_SPECS,
    FEATHER_M4_GOTCHAS,
    FEATHER_M4_SOURCES,
    FEATHER_M4_ROWS,
    "ATSAMD51",
    FEATHER_M4_PINS,
    "Blink the on-board LED on pin 13",
    BLINK_LED,
    FEATHER_M4_NOTES,
    ["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"],
    "ATSAMD51J",
)
write_caps("adafruit-feather-m4-express", [CORE_CAPS, DS_CAPS, GUIDE_CAPS], FEATHER_M4_CAPS)

# =============================================================== 2. ItsyBitsy M4 Express (ATSAMD51G, 48-pin QFN)
ITSY_M4_ROWS = {
    "JP2": ("x", ["RST", "3V", "AREF", "VHI", "A0", "A1", "A2", "A3", "A4", "A5", "SCK", "MOSI", "MISO", "D2"]),
    "JP4": ("x", ["BAT", "GND", "USB", "D13", "D12", "D11", "D10", "D9", "D7", "D5", "SCL", "SDA", "D1", "D0"]),
    "JP1": ("y", ["EN", "SWDIO", "SWCLK", "D3", "D4"]),
}
ITSY_M4_PINS = {
    "RST": ("RST", "sig_in", "Reset. Tie this pin to ground to reset the ATSAMD51 by hand and to start the bootloader (Adafruit guide).", {}),
    "3V": ("3V", "power", "3.3 V output from the onboard regulator, 500 mA, whether the board runs from USB or battery (Adafruit guide).",
           dict(volts=3.3)),
    "AREF": ("AREF", "analog", "The analog reference pin (DAC/AREF in the pinout). Normally the chip's 3.3 V logic level; never give it more than 3.3 V.", {}),
    "VHI": ("VHI", "power", "The Vhi pin: a diode-combined output from BAT and USB that always carries the higher of the two. "
            "The guide gives about 5 V on USB power and 3.5 to 6 V on battery power. It is not regulated and can supply high current, "
            "for NeoPixels and servos (Adafruit guide).", dict(volts=5.0)),
    "A0": ("A0", "analog", "PA02, ADC input channel 0. Also the first DAC output, set from 0 to 3.3 V (variant.cpp and the guide).", {}),
    "A1": ("A1", "analog", "PA05, ADC input channel 5. Also the second DAC output (variant.cpp and the guide).", {}),
    "A2": ("A2", "analog", "PB08, ADC input channel 2 and a digital pin. The core lists no PWM channel for it (variant.cpp).", {}),
    "A3": ("A3", "analog", "PB09, ADC input channel 3 and a digital pin. The core lists no PWM channel for it (variant.cpp).", {}),
    "A4": ("A4", "analog", "PA04, ADC input channel 4 and a PWM output (TC0 channel 0 in variant.cpp).", {}),
    "A5": ("A5", "analog", "PA06, ADC input channel 6 and a PWM output (TC1 channel 0 in variant.cpp).", {}),
    "SCK": ("SCK", "sig_out", "PA01, the default SPI clock (SERCOM1 pad 1, PIN_SPI_SCK 24 in variant.h). Drives 3.3 V.",
            dict(drives_v=3.3)),
    "MOSI": ("MOSI", "sig_out", "PA00, the default SPI data out (SERCOM1 pad 0, PIN_SPI_MOSI 25 in variant.h). Drives 3.3 V.",
             dict(drives_v=3.3)),
    "MISO": ("MISO", "sig_in", "PB23, the default SPI data in (SERCOM1 pad 3, PIN_SPI_MISO 23 in variant.h).", {}),
    "D2": ("D2", "gpio", "PA07, ADC input channel 7 (also A6) and a PWM output (TC1 channel 1 in variant.cpp).", {}),
    "BAT": ("BAT", "power", "Battery input. The guide says the voltage on this pin, when it is the power source instead of USB, "
            "must be 3.5 to 6 V DC. The circuitry switches between BAT and USB automatically.", dict(accepts=[3.5, 6.0])),
    "GND": ("GND", "gnd", "Ground, shared with your circuit.", {}),
    "USB": ("USB", "power", "The 5 V pin of the micro-USB connector. The guide says to use it as an output to take 5 V from the USB port.",
            dict(volts=5.0)),
    "D13": ("D13", "gpio", "PA22, the on-board LED pin (LED_BUILTIN is pin 13 in variant.h) and a PWM output (TCC0 channel 2 in variant.cpp).", {}),
    "D12": ("D12", "gpio", "PA23, a PWM output (TCC0 channel 3 in variant.cpp).", {}),
    "D11": ("D11", "gpio", "PA21, a PWM output (TCC0 channel 1 in variant.cpp).", {}),
    "D10": ("D10", "gpio", "PA20, a PWM output (TCC0 channel 0 in variant.cpp).", {}),
    "D9": ("D9", "gpio", "PA19, a PWM output (TCC1 channel 3 in variant.cpp).", {}),
    "D7": ("D7", "gpio", "PA18, a PWM output (TCC1 channel 2 in variant.cpp).", {}),
    "D5": ("D5", "gpio", "PA15, a PWM output. The guide calls it a special output-only pin, level-shifted to Vhi, for NeoPixels that need about 5 V.", {}),
    "SCL": ("SCL", "sig_in", "PA13, the default I2C clock (SERCOM2 pad 1, the Wire SCL in variant.h). No pull-up on the board: add 2.2 K to 10 K to 3.3 V (guide).", {}),
    "SDA": ("SDA", "io", "PA12, the default I2C data (SERCOM2 pad 0, the Wire SDA in variant.h). No pull-up on the board: add 2.2 K to 10 K to 3.3 V (guide).",
            dict(drives_v=3.3)),
    "D1": ("D1", "gpio", "PA17, the Serial1 transmit pin (SERCOM3 pad 0, the TX of Serial1 in variant.h). The guide lists this pin as #1 / TX.", {}),
    "D0": ("D0", "gpio", "PA16, the Serial1 receive pin (SERCOM3 pad 1, the RX of Serial1 in variant.h). The guide lists this pin as #0 / RX.", {}),
    "EN": ("EN", "ctl", "Enable for the 3.3 V regulator. It switches the regulator off only when running on battery; it does not affect USB power (guide).", {}),
    "SWDIO": ("SWDIO", "ctl", "Debug data line (SWD) for a debugger or for reprogramming the chip directly (guide).", {}),
    "SWCLK": ("SWCLK", "ctl", "Debug clock line (SWD) for a debugger or for reprogramming the chip directly (guide).", {}),
    "D3": ("D3", "gpio", "PB22, a digital pin with an external interrupt. The core lists no PWM channel for it (variant.cpp).", {}),
    "D4": ("D4", "gpio", "PA14, a PWM output (TCC2 channel 0 in variant.cpp).", {}),
}
ITSY_M4_SOURCES = [
    S("Adafruit product 3800: ItsyBitsy M4 Express", "https://www.adafruit.com/product/3800",
      "product name (ATSAMD51), 3.3 V logic and power, 23 GPIO, 18 PWM outputs, 6 SERCOM, 7 analog inputs, the Vhigh pin, no I2S"),
    S("Adafruit ItsyBitsy M4 Express pinouts guide", LEARN + "introducing-adafruit-itsybitsy-m4/pinouts",
      "BAT (3.5 to 6 V on battery), USB (5 V output), Vhi, 3V (500 mA), EN, 'All logic is 3.3V', D5 as an output-only pin on Vhi, "
      "no pull-ups on SDA and SCL, SWCLK and SWDIO, the RST pin"),
    S("Adafruit ItsyBitsy M4 Express pinout drawing (PDF)", RAW + "Adafruit-ItsyBitsy-M4-Express-PCB/master/"
      "Adafruit%20ItsyBitsy%20M4%20Pinout.pdf",
      "the pin names, the Dn to PA port numbers, and the order of the pads on each row"),
    S("Adafruit ItsyBitsy M4 Express Eagle file (Adafruit ItsyBitsy M4.brd)", GH + "Adafruit-ItsyBitsy-M4-Express-PCB",
      "board outline 35.56 x 17.78 mm, header pad positions (14, 14 and 5 pads), chip position"),
    S("ArduinoCore-samd 1.7.17 variants/itsybitsy_m4/variant.cpp", CORE + "itsybitsy_m4/variant.cpp",
      "per-pin port, PWM channel, ADC channel, DAC channel, SERCOM pad and external interrupt for every Dn and An"),
    S("ArduinoCore-samd 1.7.17 variants/itsybitsy_m4/variant.h", CORE + "itsybitsy_m4/variant.h",
      "LED_BUILTIN is pin 13; A0 is pin 14; Wire SDA 21 and SCL 22; SPI MISO 23, SCK 24, MOSI 25; Serial1 RX 0 and TX 1"),
    S("SAM D5x/E5x Family datasheet DS60001507N", DATASHEET,
      "I/O multiplexing (Table 6-1: AIN, SERCOM, TC and TCC signals per PA/PB pin) and the VDDIO supply range 1.71 V to 3.63 V "
      "(section 7, power supply pins)"),
]
ITSY_M4_SPECS = [
    ["Processor", "ATSAMD51G in a 48-pin QFN package (Eagle file: ATSAMD51G_TQFN48; the guide says the 48-pin version lacks I2S)"],
    ["Logic level", "3.3 V on all I/O pins ('All logic is 3.3V', Adafruit guide)"],
    ["Power in", "micro-USB 5 V, or BAT at 3.5 to 6 V DC when used as the source instead of USB (guide)"],
    ["3.3 V output", "500 mA from the regulator, on USB or battery (guide)"],
    ["Vhi output", "the higher of BAT and USB through a diode pair: about 5 V on USB, 3.5 to 6 V on battery (guide)"],
    ["Flash", "2 MB QSPI flash on the board (guide)"],
    ["Peripherals", "23 GPIO, 18 PWM outputs, 6 SERCOM (I2C, SPI or UART), 7 analog inputs, 2 DAC outputs (product page)"],
    ["Board", "35.56 x 17.78 mm (Eagle file outline)"],
]
ITSY_M4_GOTCHAS = [
    "The pins are 3.3 V logic. Vhi and USB carry about 5 V, so a pin wired to them is not a 3.3 V pin. Do not feed Vhi or USB into a 3.3 V input.",
    "D5 is output-only, level-shifted to Vhi, so use it for NeoPixels or other 5 V-logic outputs, not as an input (guide).",
    "SDA and SCL have no pull-up resistors on this board. Add 2.2 K to 10 K pull-ups to 3.3 V for I2C devices (guide).",
    "EN switches the 3.3 V regulator off only when the board runs from battery. It does not stop USB power (guide).",
]
ITSY_M4_NOTES = (
    "Board outline (35.56 x 17.78 mm), the two 14-pad rows, the 5-pad debug and EN row, and the chip position come from "
    "Adafruit's Eagle file (exact). The Eagle file has no pad names, so each name is matched to a pad by its order "
    "along its row, with Adafruit's pinout drawing as the reference: the left row is RST to D2 from top to bottom, the right row "
    "is BAT to D0 from top to bottom, and the bottom row is EN, SWDIO, SWCLK, D3, D4 from left to right. The chip, the "
    "regulator and the micro-USB jack are simplified boxes placed from the Eagle file. The micro-USB jack is a through-hole "
    "part the geometry helper does not draw, so only the chip is listed as a part."
)


CORE_CAPS_ITSY = S("ArduinoCore-samd 1.7.17 variants/itsybitsy_m4/variant.cpp", CORE + "itsybitsy_m4/variant.cpp",
                   "per-pin PWM channel, ADC channel, DAC output, SERCOM pad and external interrupt for every Dn and An")
GUIDE_CAPS_ITSY = S("Adafruit ItsyBitsy M4 Express pinouts guide", LEARN + "introducing-adafruit-itsybitsy-m4/pinouts",
                    "'All pins can be interrupt inputs'; 'Nearly all pins can do PWM output'; D5 is output-only")

ITSY_M4_CAPS = {
    "D0": ("uart_rx pwm interrupt", "Serial1 RX on the default pin 0 (variant.h).", [0, 1, 2]),
    "D1": ("uart_tx pwm interrupt", "Serial1 TX on the default pin 1 (variant.h).", [0, 1, 2]),
    "D2": ("adc pwm interrupt", "Also analog input A6 (variant.cpp).", [0, 1, 2]),
    "D3": ("interrupt", "The core lists no PWM channel for this pin (variant.cpp).", [0, 2]),
    "D4": ("pwm interrupt", "", [0, 1, 2]),
    "D5": ("pwm interrupt output_only", "Output-only and level-shifted to Vhi, per the guide.", [0, 2]),
    "D7": ("pwm interrupt", "", [0, 1, 2]),
    "D9": ("pwm interrupt", "", [0, 1, 2]),
    "D10": ("pwm interrupt", "", [0, 1, 2]),
    "D11": ("pwm interrupt", "", [0, 1, 2]),
    "D12": ("pwm interrupt", "", [0, 1, 2]),
    "D13": ("pwm interrupt led", "The on-board LED pin (LED_BUILTIN).", [0, 1, 2]),
    "A0": ("adc dac interrupt", "Also the DAC output VOUT0 (variant.cpp).", [0, 1, 2]),
    "A1": ("adc dac interrupt", "Also the DAC output VOUT1 (variant.cpp).", [0, 1, 2]),
    "A2": ("adc interrupt", "The core lists no PWM channel for this pin (variant.cpp).", [0, 1, 2]),
    "A3": ("adc interrupt", "The core lists no PWM channel for this pin (variant.cpp).", [0, 1, 2]),
    "A4": ("adc pwm interrupt", "", [0, 1, 2]),
    "A5": ("adc pwm interrupt", "", [0, 1, 2]),
    "SCL": ("i2c_scl interrupt", "The default Wire SCL. No pull-up on the board.", [0, 1, 2]),
    "SDA": ("i2c_sda interrupt", "The default Wire SDA. No pull-up on the board.", [0, 1, 2]),
    "SCK": ("spi_sck pwm interrupt", "The default SPI clock.", [0, 1, 2]),
    "MOSI": ("spi_mosi pwm interrupt", "The default SPI data out.", [0, 1, 2]),
    "MISO": ("spi_miso interrupt", "The default SPI data in.", [0, 1, 2]),
    "AREF": ("", "Analog reference input. Keep it at or below 3.3 V.", [0]),
}


# =============================================================== build the ItsyBitsy M4 entry
samd_board(
    "adafruit-itsybitsy-m4", "Adafruit-ItsyBitsy-M4-Express-PCB", "Adafruit ItsyBitsy M4.brd",
    "ItsyBitsy M4 Express (Adafruit)",
    "A small ATSAMD51 board with a 120 MHz Cortex-M4F, a battery input with a Vhi output, 2 MB of QSPI flash and USB, for CircuitPython and Arduino projects.",
    "adafruit:samd:adafruit_itsybitsy_m4",
    ITSY_M4_SPECS,
    ITSY_M4_GOTCHAS,
    ITSY_M4_SOURCES,
    ITSY_M4_ROWS,
    "ATSAMD51",
    ITSY_M4_PINS,
    "Blink the on-board LED on pin 13",
    BLINK_LED,
    ITSY_M4_NOTES,
    ["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"],
    "ATSAMD51G",
)
write_caps("adafruit-itsybitsy-m4", [CORE_CAPS_ITSY, DS_CAPS, GUIDE_CAPS_ITSY], ITSY_M4_CAPS)
