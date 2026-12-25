"""Batch: Adafruit nRF52840 boards (nrf52-mbed group, part 1).

Two boards: Feather nRF52840 Sense and ItsyBitsy nRF52840 Express.

Geometry: Adafruit's own Eagle .brd files (outline, holes, header pads, SMD parts), read with tools/eagle.py.
The header pads carry no names in those files, so each pad is named by its position, matched to Adafruit's
pinout drawing (sources). Pin GPIO numbers and analog channels come from the same drawing and are checked
against the core's variant.cpp (Adafruit nRF52 core 1.7.0). The nRF52840 chip outline is not in the Eagle
files for these boards: it is a simplified box placed by eye.

Chip facts: nRF52840 Product Specification v1.1 (SparkFun CDN copy), as cited in each entry's sources.

    python tools/gen/batch_nrf_1.py      (from the repo root; writes components/<id>/)
"""
import json
import sys
from pathlib import Path

from common import S, pin, part, emit, COMP

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402
import eaglebig  # noqa: E402

emit = eaglebig.wrap_emit(emit)

BRD = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path(__file__).resolve().parents[2] / ".cache" / "eagle" / "batch_nrf_1" / "arg1")  # see fetch_eagle.py
GH = "https://github.com/adafruit/"
CORE = "https://github.com/adafruit/Adafruit_nRF52_Arduino/blob/1.7.0/variants/"
PS = "https://cdn.sparkfun.com/assets/d/2/6/2/6/nRF52840_PS_v1.1.pdf"
LEARN_ITSY = "https://learn.adafruit.com/adafruit-itsybitsy-nrf52840-express/pinouts"
PINOUT_SENSE = GH + "Adafruit-Feather-nRF52840-Sense-PCB/blob/master/Adafruit%20Feather%20nRF52840%20Sense%20pinout.pdf"
PINOUT_ITSY = GH + "Adafruit-ItsyBitsy-nRF52840-Express-PCB/blob/master/Adafruit%20ItsyBitsy%20nRF52840%20pinout.pdf"
BRD_SENSE = GH + "Adafruit-Feather-nRF52840-Sense-PCB/blob/master/Adafruit%20Feather%20nRF52840%20Sense.brd"
BRD_ITSY = GH + "Adafruit-ItsyBitsy-nRF52840-Express-PCB/blob/master/Adafruit%20ItsyBitsy%20nRF52840%20Express.brd"
PS_GPIO_PAGE = "PDF page 149 (GPIO: 'All pins can be individually mapped to interface blocks'; 'Trigger interrupt on state changes on any pin')"
PS_ABSMAX = "PDF page 612, Table 173 (I/O pin voltage: VDD + 0.3 V for VDD <= 3.6 V)"
PS_NFC = "section 4.5.1.6 NFCPINS (GPIO function disabled on NFC pins when NFC protection is on)"


# ----------------------------------------------------------------- geometry
def header_row(els, element, ids, ycond=None):
    """One straight header row: the numbered pads of `element` that pass `ycond`, sorted by x ascending.
    Pad order = pinout order (left to right in the Eagle board, which is the drawing turned 90 degrees)."""
    e = els[element]
    th = [q for q in e["pads"] if q["drill"] > 0 and q["name"].isdigit() and (ycond is None or ycond(q))]
    th.sort(key=lambda q: q["x"])
    assert len(th) == len(ids), f"{element}: {len(th)} pads, {len(ids)} names"
    edge = sum(q["y"] for q in th) / len(th)
    return dict(horiz=True, out=-1 if edge < 0 else 1,
                pins=[dict(x=q["x"], y=q["y"], id=i, label=i) for q, i in zip(th, ids)])


def load(fname, rows, usb_el):
    d = eagle.read(str(BRD / fname))
    _big = eaglebig.extract(str(BRD / fname), d)
    els = {e["name"]: e for e in d["elements"]}
    headers, seen = [], set()
    for hr in rows:
        row = header_row(els, hr["el"], hr["ids"], hr.get("ycond"))
        for p in row["pins"]:
            assert p["id"] not in seen, p["id"]
            seen.add(p["id"])
        headers.append(row)
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    used = {hr["el"] for hr in rows}
    other = []
    for e in d["elements"]:
        if e["name"] in used:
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
    ux = [q["x"] for q in els[usb_el]["pads"] if q["drill"] > 0]
    uy = [q["y"] for q in els[usb_el]["pads"] if q["drill"] > 0]
    usb_xy = (sum(ux) / len(ux), sum(uy) / len(uy))
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=headers, other_th=other,
             smd=smd, big=_big, main=None)
    return g, usb_xy


# ----------------------------------------------------------------- build.py text
HELPER = '''
import math
import kit, fam


def eagle_rows(g, colour, anchored, t=1.6):
    """Breakout from Eagle geometry: outline, holes, SMD parts (boxes sized to pads), header pads.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = kit.palette()
    bigs = {b["name"] for b in g.get("big", []) if not b.get("bottom")}
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if e["name"] in bigs:
            continue
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t,
                    kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (
                kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
    eagle_big(g, t, p)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"])
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)
''' + eaglebig.HELPER


def build_text(doc, g, anchored, chip_xy, usb_xy):
    return f'''"""{doc}"""
{HELPER}

kit.start()
g = {g!r}
T = 1.6
eagle_rows(g, colour=(0.02, 0.02, 0.025), anchored={sorted(anchored)!r})
P = kit.palette()
UX, UY = {usb_xy[0]!r}, {usb_xy[1]!r}
mod = next(b for b in g["big"] if b["kind"] == "rfmod")      # the MDBT50 module (nRF52840) from the Eagle package outline
CX, CY = mod["x"], mod["y"]
fam.chip_text("nRF52840", 0.9, CX, CY, T + mod["d"] + 0.02)
kit.part_anchor("chip", CX, CY, T + mod["d"] + 0.5)
kit.part_anchor("usb", UX, UY, T + 1.8)
kit.export()
'''


def sketch_text(title, body):
    return f"""
// {title}
// No wiring needed. LED_BUILTIN is the board's onboard LED (active high in the Adafruit nRF52 core).

void setup() {{
  pinMode(LED_BUILTIN, OUTPUT);
}}

void loop() {{
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}}
"""


# ----------------------------------------------------------------- pincaps
def caps_for(pid, gpio, adc, extra):
    """Every GPIO on these boards can take the peripheral roles the PS maps by PSEL; PWM and interrupt are
    listed for each pad, and the default bus/UART/ADC roles only where the core or the drawing says so."""
    caps = ["interrupt", "pwm"] + list(extra)
    if adc:
        caps.append("adc")
    return sorted(set(caps))


def write_pincaps(cid, sources, pins):
    data = dict(sources=sources, pins=pins)
    (COMP / cid / "pincaps.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def pc(caps, src, note=None):
    d = dict(caps=caps, src=src)
    if note:
        d["note"] = note
    return d


# =============================================================== 1. Feather nRF52840 Sense
SENSE_LEFT = ["RST", "3V", "AREF", "GND", "A0", "A1", "A2", "A3", "A4", "A5", "SCK", "MOSI", "MISO", "RX", "TX", "D2"]
SENSE_RIGHT = ["VBAT", "EN", "VBUS", "D13", "D12", "D11", "D10", "D9", "D6", "D5", "SCL", "SDA"]
# Pads 1-16 form the bottom row (y = -10.16) and pads 28-17 the top row (y = +10.16). Sorted by x ascending,
# the top row runs from pad 28 (VBAT, nearest the USB end) to pad 17 (SDA), which is the drawing's order.
SENSE_ROWS = [
    dict(el="MS1", ids=SENSE_LEFT, ycond=lambda q: q["y"] < 0),
    dict(el="MS1", ids=SENSE_RIGHT, ycond=lambda q: q["y"] > 0),
]

SENSE_PINS = [
    pin("RST", "Rst", "sig_in", "Reset. The pinout drawing labels this RESET. Leave it alone for normal use.", []),
    pin("3V", "3.3V", "power", "3.3 V output from the on-board regulator. The pinout drawing gives no current limit.", [], volts=3.3),
    pin("AREF", "AREF", "analog", "P0.31, the A7 pin (AIN7, low speed). The core's AREF pin is this same pin (variant.h: PIN_AREF = PIN_A7).", []),
    pin("GND", "GND", "gnd", "Ground, shared with your circuit.", []),
    pin("A0", "A0", "analog", "P0.04, Arduino pin 14 (D14). Analog input AIN2, high speed. Also a normal digital pin.", []),
    pin("A1", "A1", "analog", "P0.05, Arduino pin 15 (D15). Analog input AIN3, high speed.", []),
    pin("A2", "A2", "analog", "P0.30, Arduino pin 16 (D16). Analog input AIN6, low speed (interference warning on the drawing).", []),
    pin("A3", "A3", "analog", "P0.28, Arduino pin 17 (D17). Analog input AIN4, low speed.", []),
    pin("A4", "A4", "analog", "P0.02, Arduino pin 18 (D18). Analog input AIN0, low speed.", []),
    pin("A5", "A5", "analog", "P0.03, Arduino pin 19 (D19). Analog input AIN1, low speed.", []),
    pin("SCK", "SCK", "sig_out", "P0.14, Arduino pin 26 (D26), the default SPI clock.", [], drives_v=3.3),
    pin("MOSI", "MO", "sig_out", "P0.13, Arduino pin 25 (D25), the default SPI MOSI (data from the board to the device).", [], drives_v=3.3),
    pin("MISO", "MI", "sig_in", "P0.15, Arduino pin 24 (D24), the default SPI MISO (data from the device into the board).", []),
    pin("RX", "RX", "uart", "P0.24, Arduino pin 1 (D1): the Serial1 receive pin in the core (variant.h: PIN_SERIAL1_RX = 1). Connect to the TX of a module.", []),
    pin("TX", "TX", "uart", "P0.25, Arduino pin 0 (D0): the Serial1 transmit pin in the core (variant.h: PIN_SERIAL1_TX = 0). Connect to the RX of a module.", [], drives_v=3.3),
    pin("D2", "D2", "gpio", "P0.10, Arduino pin 2 (D2). This is the NFC2 pin, low speed. See the NFC note in the gotchas before using it.", []),
    pin("VBAT", "VBAT", "lead", "Battery pad (VBAT on the pinout drawing). The drawing gives no voltage range for it: check the board documentation before you connect a cell.", []),
    pin("EN", "EN", "ctl", "Enable pin for the on-board 3.3 V regulator (EN on the pinout drawing). The drawing gives no voltage or pull-up details for it.", []),
    pin("VBUS", "USB", "lead", "USB 5 V pad (VBUS on the pinout drawing), present while USB is connected. The drawing gives no voltage range for it here.", []),
    pin("D13", "13", "gpio", "P1.09, Arduino pin 13 (D13). This is the red LED: LED_BUILTIN in the core (variant.h: PIN_LED1 = 13). High speed.", []),
    pin("D12", "12", "gpio", "P0.08, Arduino pin 12 (D12). High speed.", []),
    pin("D11", "11", "gpio", "P0.06, Arduino pin 11 (D11). High speed.", []),
    pin("D10", "10", "gpio", "P0.27, Arduino pin 10 (D10). High speed.", []),
    pin("D9", "9", "gpio", "P0.26, Arduino pin 9 (D9). High speed.", []),
    pin("D6", "6", "gpio", "P0.07, Arduino pin 6 (D6). High speed.", []),
    pin("D5", "5", "gpio", "P1.08, Arduino pin 5 (D5). High speed.", []),
    pin("SCL", "SCL", "sig_in", "P0.11, Arduino pin 23 (D23): the default I2C clock (variant.h: PIN_WIRE_SCL = 23). High speed.", []),
    pin("SDA", "SDA", "io", "P0.12, Arduino pin 22 (D22): the default I2C data line (variant.h: PIN_WIRE_SDA = 22). High speed.", [], drives_v=3.3),
]

SENSE_CAPS = {
    "AREF": pc(caps_for("AREF", 0, True, []), [0, 1, 2], "P0.31 (A7, AIN7). The AREF pad is this same pin."),
    "A0": pc(caps_for("A0", 0, True, []), [0, 1, 2], "AIN2 (SAADC input). Also the default analog pin A0."),
    "A1": pc(caps_for("A1", 0, True, []), [0, 1, 2], "AIN3 (SAADC input)."),
    "A2": pc(caps_for("A2", 0, True, []), [0, 1, 2], "AIN6 (SAADC input). Low speed pin."),
    "A3": pc(caps_for("A3", 0, True, []), [0, 1, 2], "AIN4 (SAADC input). Low speed pin."),
    "A4": pc(caps_for("A4", 0, True, []), [0, 1, 2], "AIN0 (SAADC input). Low speed pin."),
    "A5": pc(caps_for("A5", 0, True, []), [0, 1, 2], "AIN1 (SAADC input). Low speed pin."),
    "SCK": pc(caps_for("SCK", 0, False, ["spi_sck"]), [0, 1, 2], "Default SPI clock (core: PIN_SPI_SCK = 26)."),
    "MOSI": pc(caps_for("MOSI", 0, False, ["spi_mosi"]), [0, 1, 2], "Default SPI MOSI (core: PIN_SPI_MOSI = 25)."),
    "MISO": pc(caps_for("MISO", 0, False, ["spi_miso"]), [0, 1, 2], "Default SPI MISO (core: PIN_SPI_MISO = 24)."),
    "RX": pc(caps_for("RX", 0, False, ["uart_rx"]), [0, 1, 2], "Serial1 receive (core: PIN_SERIAL1_RX = 1)."),
    "TX": pc(caps_for("TX", 0, False, ["uart_tx"]), [0, 1, 2], "Serial1 transmit (core: PIN_SERIAL1_TX = 0)."),
    "D2": pc(caps_for("D2", 0, False, []), [0, 1], "NFC2 pin. The GPIO function is disabled while NFC protection is on (PS NFCPINS)."),
    "D13": pc(caps_for("D13", 0, False, ["led"]), [0, 1, 2], "The red LED (LED_BUILTIN). Active high in the core (LED_STATE_ON = 1)."),
    "D12": pc(caps_for("D12", 0, False, []), [0, 1]),
    "D11": pc(caps_for("D11", 0, False, []), [0, 1]),
    "D10": pc(caps_for("D10", 0, False, []), [0, 1]),
    "D9": pc(caps_for("D9", 0, False, []), [0, 1]),
    "D6": pc(caps_for("D6", 0, False, []), [0, 1]),
    "D5": pc(caps_for("D5", 0, False, []), [0, 1]),
    "SCL": pc(caps_for("SCL", 0, False, ["i2c_scl"]), [0, 1, 2], "Default I2C clock (core: PIN_WIRE_SCL = 23). The board has no I2C pull-up note in the pinout: add pull-ups if the bus needs them."),
    "SDA": pc(caps_for("SDA", 0, False, ["i2c_sda"]), [0, 1, 2], "Default I2C data (core: PIN_WIRE_SDA = 22)."),
}

SENSE_GOTCHAS = [
    "All GPIO is 3.3 V in and out, as the pinout drawing states. The nRF52840 datasheet's absolute maximum for an I/O pin is VDD + 0.3 V when VDD is 3.6 V or less (PS page 612), so a 5 V signal can damage the pin. Use a level shifter.",
    "D2 is the NFC2 pin (P0.10), and P0.09 (NFC1) is only on a test point. With NFC protection on, the chip disables the GPIO function on the NFC pins (PS section 4.5.1.6). Do not count on D2 as a plain digital pin until you have checked that.",
    "The AREF pad is the same pin as A7 (P0.31, AIN7), not a separate reference pin. The core defines AREF as A7.",
    "D2 and A2 to A5 are low speed pins. The pinout drawing warns that they can interfere with radio reception above about 10 kHz.",
    "D13 is the red LED. It is also the Arduino LED_BUILTIN, so blinking it is a quick first test.",
    "RX and TX are the Serial1 pins. The USB serial port (Serial) is separate and does not use them.",
]

SENSE_CHIP = (-4.0, 0.0)
SENSE_SPECS = [
    ["Board", "50.8 x 22.86 mm, Feather format (Eagle file)"],
    ["Chip", "nRF52840: ARM Cortex-M4 at 64 MHz, 256 kB RAM and 1 MB flash (pinout drawing and PS page 20)"],
    ["Logic", "3.3 V on every GPIO (pinout drawing)"],
    ["Sensors", "APDS-9960 proximity, light and gesture; SHT30 humidity and temperature; BMP280 pressure (part values in the Eagle file)"],
    ["Other", "Microphone data and clock lines, accelerometer/gyro interrupt and a NeoPixel on P0.16 (D8), all on the pinout drawing"],
    ["Charger", "MCP73831 single-cell LiPo charger on the board (Eagle file); JST PH 2-pin battery connector"],
]

SENSE_SOURCES = [
    S("Adafruit product 4516: Feather nRF52840 Sense", "https://www.adafruit.com/product/4516",
      "product name, Feather format and the nRF52840 chip"),
    S("Adafruit Feather nRF52840 Sense pinout (PDF in the Eagle repo)", PINOUT_SENSE,
      "every header pad name, its Arduino number, P0.xx GPIO, AIN channel and high/low speed; 'All GPIO is 3.3V in/out max unless otherwise stated'"),
    S("Adafruit Feather nRF52840 Sense Eagle board", BRD_SENSE,
      "board outline, mounting holes, header pad positions (pads named by position, see the pinout drawing), SMD parts and their values"),
    S("nRF52840 Product Specification v1.1 (SparkFun CDN copy of Nordic's document)", PS,
      "GPIO: any pin can be mapped to interface blocks (PS page 149); absolute maximum I/O pin voltage (PS page 612); 1 MB flash, 256 kB RAM (PS page 20); NFC pin protection (PS section 4.5.1.6)"),
    S("Adafruit nRF52 core 1.7.0 variants/feather_nrf52840_sense/variant.cpp", CORE + "feather_nrf52840_sense/variant.cpp",
      "Arduino digital number to P0.xx map (D0 to D36), used for the Arduino pin numbers in the pin text"),
    S("Adafruit nRF52 core 1.7.0 variants/feather_nrf52840_sense/variant.h", CORE + "feather_nrf52840_sense/variant.h",
      "PIN_LED1 = 13 (LED_BUILTIN), Serial1 RX 1 and TX 0, SPI 24/25/26, Wire SDA 22 and SCL 23, PIN_AREF = PIN_A7"),
]


def build_sense():
    g, usb_xy = load("sense.brd", SENSE_ROWS, "X1")
    doc = ("Feather nRF52840 Sense. Units: mm. Outline, holes and header pads come from Adafruit's Eagle file "
           "Adafruit Feather nRF52840 Sense.brd (Adafruit-Feather-nRF52840-Sense-PCB). Header pads have no names in that "
           "file: each is named by its position, matched to Adafruit's pinout drawing (sources). The chip is a simplified box "
           "placed by eye (the nRF52840 is not a named element in the Eagle file). The USB port is a simplified box at the "
           "X1 connector.")
    return g, usb_xy, build_text(doc, g, {p["id"] for p in SENSE_PINS}, SENSE_CHIP, usb_xy)


# =============================================================== 2. ItsyBitsy nRF52840 Express
ITSY_LEFT = ["RST", "3V", "EN", "VHI", "A0", "A1", "A2", "A3", "A4", "A5", "SCK", "MOSI", "MISO", "D2"]
ITSY_RIGHT = ["VBAT", "GND", "VBUS", "D13", "D12", "D11", "D10", "D9", "D7", "D5", "SCL", "SDA", "TX", "RX"]
ITSY_ROWS = [
    dict(el="JP4", ids=ITSY_LEFT),
    dict(el="JP2", ids=ITSY_RIGHT),
]

ITSY_PINS = [
    pin("RST", "RST", "sig_in", "Reset. The pinout drawing labels it RESET. Leave it alone for normal use.", []),
    pin("3V", "3.3V", "power", "Regulated 3.3 V output from the on-board regulator, up to 500 mA, whether powered by USB or battery (learn guide).", [], volts=3.3),
    pin("EN", "EN", "ctl", "Connected to the regulator enable. It lets you shut off power when running on battery only; it does not affect power from USB (learn guide).", []),
    pin("VHI", "VHI", "lead", "Dual-Schottky output from BAT and USB. Not regulated: about 5 V when powered by USB, 3.5 V to 6 V from a battery (learn guide). Do not connect it to a 3.3 V pin.", []),
    pin("A0", "A0", "analog", "P0.04, Arduino pin 14 (D14). Analog input AIN2, high speed.", []),
    pin("A1", "A1", "analog", "P0.30, Arduino pin 15 (D15). Analog input AIN6, low speed.", []),
    pin("A2", "A2", "analog", "P0.28, Arduino pin 16 (D16). Analog input AIN4, low speed.", []),
    pin("A3", "A3", "analog", "P0.31, Arduino pin 17 (D17). Analog input AIN7, low speed.", []),
    pin("A4", "A4", "analog", "P0.02, Arduino pin 18 (D18). Analog input AIN0, low speed.", []),
    pin("A5", "A5", "analog", "P0.03, Arduino pin 19 (D19). Analog input AIN1, low speed.", []),
    pin("SCK", "SCK", "sig_out", "P0.13, Arduino pin 25 (D25): the default SPI clock (variant.h: PIN_SPI_SCK = 25).", [], drives_v=3.3),
    pin("MOSI", "MO", "sig_out", "P0.15, Arduino pin 24 (D24): the default SPI MOSI (variant.h: PIN_SPI_MOSI = 24).", [], drives_v=3.3),
    pin("MISO", "MI", "sig_in", "P0.20, Arduino pin 23 (D23): the default SPI MISO (variant.h: PIN_SPI_MISO = 23).", []),
    pin("D2", "D2", "gpio", "P1.02, Arduino pin 2 (D2). Low speed pin: the drawing warns about radio interference above about 10 kHz.", []),
    pin("VBAT", "BAT", "lead", "Battery input. The learn guide gives 3.5 V to 6 V DC for it.", []),
    pin("GND", "GND", "gnd", "Ground, shared with your circuit.", []),
    pin("VBUS", "USB", "lead", "The 5 V pin of the micro USB connector. The guide says to use it as an output to power 5 V parts when USB is plugged in.", []),
    pin("D13", "13", "gpio", "P0.12, Arduino pin 13 (D13). High speed.", []),
    pin("D12", "12", "gpio", "P0.11, Arduino pin 12 (D12). High speed.", []),
    pin("D11", "11", "gpio", "P0.26, Arduino pin 11 (D11). High speed.", []),
    pin("D10", "10", "analog", "P0.05, Arduino pin 10 (D10), also A6. Analog input AIN3, high speed. The guide calls it A6.", []),
    pin("D9", "9", "gpio", "P0.07, Arduino pin 9 (D9). High speed.", []),
    pin("D7", "7", "gpio", "P1.08, Arduino pin 7 (D7). High speed.", []),
    pin("D5", "5", "gpio", "P0.27, Arduino pin 5 (D5). Output only. Level-shifted up to VHI (about 5 V on USB), so it is not a 3.3 V pin (learn guide).", []),
    pin("SCL", "SCL", "sig_in", "P0.14, Arduino pin 22 (D22): the default I2C clock (variant.h: PIN_WIRE_SCL = 22). No pull-up on the board: add one for I2C.", []),
    pin("SDA", "SDA", "io", "P0.16, Arduino pin 21 (D21): the default I2C data line (variant.h: PIN_WIRE_SDA = 21). No pull-up on the board: add one for I2C.", [], drives_v=3.3),
    pin("TX", "TX", "uart", "P0.24, Arduino pin 1 (D1): Serial1 transmit (variant.h: PIN_SERIAL1_TX = 1). Connect to the RX of a module.", [], drives_v=3.3),
    pin("RX", "RX", "uart", "P0.25, Arduino pin 0 (D0): Serial1 receive (variant.h: PIN_SERIAL1_RX = 0). Connect to the TX of a module.", []),
]

ITSY_CAPS = {
    "A0": pc(caps_for("A0", 0, True, []), [0, 1, 2], "AIN2 (SAADC input)."),
    "A1": pc(caps_for("A1", 0, True, []), [0, 1, 2], "AIN6 (SAADC input). Low speed pin."),
    "A2": pc(caps_for("A2", 0, True, []), [0, 1, 2], "AIN4 (SAADC input). Low speed pin."),
    "A3": pc(caps_for("A3", 0, True, []), [0, 1, 2], "AIN7 (SAADC input). Low speed pin."),
    "A4": pc(caps_for("A4", 0, True, []), [0, 1, 2], "AIN0 (SAADC input). Low speed pin."),
    "A5": pc(caps_for("A5", 0, True, []), [0, 1, 2], "AIN1 (SAADC input). Low speed pin."),
    "SCK": pc(caps_for("SCK", 0, False, ["spi_sck"]), [0, 2, 3], "Default SPI clock (variant.h: PIN_SPI_SCK = 25)."),
    "MOSI": pc(caps_for("MOSI", 0, False, ["spi_mosi"]), [0, 2, 3], "Default SPI MOSI (variant.h: PIN_SPI_MOSI = 24)."),
    "MISO": pc(caps_for("MISO", 0, False, ["spi_miso"]), [0, 2, 3], "Default SPI MISO (variant.h: PIN_SPI_MISO = 23)."),
    "D2": pc(caps_for("D2", 0, False, []), [0, 1], "Low speed pin."),
    "D13": pc(caps_for("D13", 0, False, []), [0, 1]),
    "D12": pc(caps_for("D12", 0, False, []), [0, 1]),
    "D11": pc(caps_for("D11", 0, False, []), [0, 1]),
    "D10": pc(caps_for("D10", 0, True, []), [0, 1], "AIN3 (SAADC input). The learn guide calls this pin A6."),
    "D9": pc(caps_for("D9", 0, False, []), [0, 1]),
    "D7": pc(caps_for("D7", 0, False, []), [0, 1]),
    "D5": pc(["output_only", "pwm"], [0, 1], "Output only, level-shifted up to VHI (about 5 V on USB). Not a 3.3 V input."),
    "SCL": pc(caps_for("SCL", 0, False, ["i2c_scl"]), [0, 2, 3], "Default I2C clock (variant.h: PIN_WIRE_SCL = 22). Needs an external pull-up (learn guide)."),
    "SDA": pc(caps_for("SDA", 0, False, ["i2c_sda"]), [0, 2, 3], "Default I2C data (variant.h: PIN_WIRE_SDA = 21). Needs an external pull-up (learn guide)."),
    "TX": pc(caps_for("TX", 0, False, ["uart_tx"]), [0, 2, 3], "Serial1 transmit (variant.h: PIN_SERIAL1_TX = 1)."),
    "RX": pc(caps_for("RX", 0, False, ["uart_rx"]), [0, 2, 3], "Serial1 receive (variant.h: PIN_SERIAL1_RX = 0)."),
}

ITSY_GOTCHAS = [
    "Almost every GPIO is 3.3 V in and out. D5 is the exception: it is output only and is level-shifted up to VHI, about 5 V on USB (learn guide). Do not feed it into a 3.3 V input without a level shifter.",
    "The nRF52840 datasheet's absolute maximum for an I/O pin is VDD + 0.3 V when VDD is 3.6 V or less (PS page 612). Do not connect VHI or the battery pin to a GPIO.",
    "The SDA and SCL pins have no pull-up resistors on this board (learn guide). Add 2.2 kOhm to 10 kOhm pull-ups to 3.3 V for a bus that has none.",
    "The 3V pin is the regulated 3.3 V output: the guide says not to connect the 3V pins to 5 V.",
    "D2 and A1 to A5 are low speed pins. The learn guide warns that they can interfere with radio reception above about 10 kHz.",
    "The on-board LED is on P0.06 (LED_BUILTIN, Arduino pin 3). It is not on a header pin, so the blink sketch shows it on the board itself.",
]

ITSY_CHIP = (0.0, 0.0)
ITSY_SPECS = [
    ["Board", "35.56 x 17.78 mm (Eagle file)"],
    ["Chip", "nRF52840: ARM Cortex-M4 at 64 MHz, 256 kB RAM and 1 MB flash (PS page 20 and the pinout drawing)"],
    ["Logic", "3.3 V on every GPIO except D5 (output only, level-shifted up to VHI)"],
    ["Power in", "Micro USB, or battery on BAT (3.5 V to 6 V, learn guide)"],
    ["Regulator", "3.3 V on the 3V pin, up to 500 mA (learn guide)"],
    ["Memory", "2 MB QSPI flash on the board, not on the headers (learn guide)"],
]

ITSY_SOURCES = [
    S("Adafruit product 4481: ItsyBitsy nRF52840 Express", "https://www.adafruit.com/product/4481",
      "product name and the nRF52840 chip"),
    S("Adafruit ItsyBitsy nRF52840 Express pinouts guide", LEARN_ITSY,
      "3V pin (500 mA), EN and VHI behaviour, BAT 3.5 V to 6 V, all logic 3.3 V except pin 5 (output only, level-shifted to VHI), low speed pins D2 and A1-A5, I2C pull-ups not fitted, the ADC pins including D10 as A6"),
    S("Adafruit ItsyBitsy nRF52840 pinout (PDF in the Eagle repo)", PINOUT_ITSY,
      "every header pad name, its Arduino number, P0.xx GPIO, AIN channel and high/low speed"),
    S("Adafruit ItsyBitsy nRF52840 Express Eagle board", BRD_ITSY,
      "board outline (35.56 x 17.78 mm), mounting holes, the two 14-pad header rows (pads named by position, see the pinout drawing)"),
    S("nRF52840 Product Specification v1.1 (SparkFun CDN copy of Nordic's document)", PS,
      "GPIO: any pin can be mapped to interface blocks (PS page 149); absolute maximum I/O pin voltage (PS page 612); 1 MB flash, 256 kB RAM (PS page 20)"),
    S("Adafruit nRF52 core 1.7.0 variants/itsybitsy_nrf52840_express/variant.cpp", CORE + "itsybitsy_nrf52840_express/variant.cpp",
      "Arduino digital number to P0.xx map (D0 to D26 and A0 to A6)"),
    S("Adafruit nRF52 core 1.7.0 variants/itsybitsy_nrf52840_express/variant.h", CORE + "itsybitsy_nrf52840_express/variant.h",
      "PIN_LED1 = 3 (LED_BUILTIN, active high), Serial1 RX 0 and TX 1, SPI MISO 23 / MOSI 24 / SCK 25, Wire SDA 21 and SCL 22"),
]


def build_itsy():
    g, usb_xy = load("itsy.brd", ITSY_ROWS, "X1")
    doc = ("ItsyBitsy nRF52840 Express. Units: mm. Outline, holes and header pads come from Adafruit's Eagle file "
           "Adafruit ItsyBitsy nRF52840 Express.brd (Adafruit-ItsyBitsy-nRF52840-Express-PCB). Header pads have no names in "
           "that file: each is named by its position, matched to Adafruit's pinout drawing (sources). The chip is a simplified "
           "box placed by eye. The USB connector is a simplified box at the X1 connector.")
    return g, usb_xy, build_text(doc, g, {p["id"] for p in ITSY_PINS}, ITSY_CHIP, usb_xy)


# ----------------------------------------------------------------- emit
def emit_board(cid, name, summary, fqbn, specs, pins, sources, gotchas, model_notes, sketch_title, build_fn, caps, pincaps_sources):
    g, usb_xy, build = build_fn()
    parts = [part("chip", "nRF52840 chip", "The microcontroller: an ARM Cortex-M4 with Bluetooth Low Energy. Everything on the header pins is driven by it."),
             part("usb", "USB connector", "The USB port: power, programming and the USB serial port (Serial in the sketch).")]
    data = dict(name=name, category="board", summary=summary,
                interfaces=["USB", "BLE", "UART", "I2C", "SPI"],
                logic_v=3.3, max_input_v=3.3, camera=[30, 60, 50], specs=specs, pins=pins, parts=parts,
                gotchas=gotchas, model_notes=model_notes, sources=sources,
                code=dict(title=sketch_title, fqbn=fqbn, libraries=[]))
    emit(cid, build, data, "blink", sketch_text(sketch_title, ""))
    write_pincaps(cid, pincaps_sources, caps)


SENSE_MODEL_NOTES = (
    "Board outline (50.8 x 22.86 mm), mounting holes, header pad positions and SMD parts come from Adafruit's Eagle file "
    "(exact). The header pads are named by position, matched to the pinout drawing: the drawing is turned 90 degrees on "
    "the Eagle board, with the 16-pin row along the bottom edge and the 12-pin row along the top. The nRF52840 chip is a "
    "simplified box placed by eye. The USB connector is a simplified box at the X1 connector."
)
ITSY_MODEL_NOTES = (
    "Board outline (35.56 x 17.78 mm), mounting holes, header pad positions and SMD parts come from Adafruit's Eagle file "
    "(exact). The two 14-pad rows are named by position, matched to the pinout drawing: the drawing is turned 90 degrees on "
    "the Eagle board, with the pinout's left column along the lower edge and the right column along the upper edge. The "
    "nRF52840 chip is a simplified box placed by eye. The USB connector is a simplified box at the X1 connector."
)

SENSE_PINCAPS_SOURCES = [
    dict(label="Adafruit Feather nRF52840 Sense pinout (PDF)", url=PINOUT_SENSE,
         used_for="header pad names, GPIO numbers, AIN channel, high/low speed, NFC pins"),
    dict(label="nRF52840 PS v1.1 (SparkFun CDN copy), GPIO page 149", url=PS,
         used_for="any pin can be mapped to interface blocks; interrupt on any pin; PWM is a PSEL interface"),
    dict(label="Adafruit nRF52 core 1.7.0 feather_nrf52840_sense variant.cpp", url=CORE + "feather_nrf52840_sense/variant.cpp",
         used_for="Arduino digital number to P0.xx map"),
    dict(label="Adafruit nRF52 core 1.7.0 feather_nrf52840_sense variant.h", url=CORE + "feather_nrf52840_sense/variant.h",
         used_for="default SPI, Wire, Serial1 and LED pins"),
]
ITSY_PINCAPS_SOURCES = [
    dict(label="Adafruit ItsyBitsy nRF52840 pinout (PDF)", url=PINOUT_ITSY,
         used_for="header pad names, GPIO numbers, AIN channel, high/low speed"),
    dict(label="Adafruit ItsyBitsy nRF52840 Express pinouts guide", url=LEARN_ITSY,
         used_for="D5 output-only and level-shifted to VHI; low speed pins; I2C pull-ups not fitted; D10 as A6"),
    dict(label="Adafruit nRF52 core 1.7.0 itsybitsy_nrf52840_express variant.cpp", url=CORE + "itsybitsy_nrf52840_express/variant.cpp",
         used_for="Arduino digital number to P0.xx map"),
    dict(label="Adafruit nRF52 core 1.7.0 itsybitsy_nrf52840_express variant.h", url=CORE + "itsybitsy_nrf52840_express/variant.h",
         used_for="default SPI, Wire and Serial1 pins"),
]


def main():
    emit_board(
        "adafruit-feather-nrf52840-sense", "Feather nRF52840 Sense (Adafruit)",
        "A Feather-format board with the nRF52840 chip (Bluetooth Low Energy), a LiPo charger and a set of onboard sensors: proximity, light, humidity, temperature, pressure, plus a microphone.",
        "adafruit:nrf52:feather52840sense", SENSE_SPECS, SENSE_PINS, SENSE_SOURCES, SENSE_GOTCHAS, SENSE_MODEL_NOTES,
        "Blink the red LED on D13", build_sense, SENSE_CAPS, SENSE_PINCAPS_SOURCES)
    emit_board(
        "adafruit-itsybitsy-nrf52840-express", "ItsyBitsy nRF52840 Express (Adafruit)",
        "A small board with the nRF52840 chip (Bluetooth Low Energy), USB and a battery input, in the ItsyBitsy format.",
        "adafruit:nrf52:itsybitsy52840", ITSY_SPECS, ITSY_PINS, ITSY_SOURCES, ITSY_GOTCHAS, ITSY_MODEL_NOTES,
        "Blink the onboard LED", build_itsy, ITSY_CAPS, ITSY_PINCAPS_SOURCES)


if __name__ == "__main__":
    main()
