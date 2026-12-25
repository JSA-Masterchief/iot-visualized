"""Batch: Adafruit parts from the adafruit-retry list, round 2 (adafruit-retry group, part 2).

Round 1 (batch_adaretry_1.py) skipped these: the silkscreen label of at least one pad was not matched by the
automatic label matcher, or the guide spelled a pin differently. In this round the rule is:

  * a pad's name is the silkscreen label; the guide's spelling is quoted in the pin text;
  * a different spelling of the same pin (3V3 vs 3Vo, ADR vs ADDR, CLK vs SCK, DO vs SDO) counts as a match;
  * a pin the guide does not describe is drawn and not listed;
  * a pad that carries two labels (SDA and MISO on the CAP1188) is named with both, as "SDA/MISO".

Geometry comes from the Eagle files in the adafruit download folder, read with tools/eagle.py's layout
conventions. The library-based SPI sketches (MAX31856, MAX31865) use the Library Manager names given in code.libraries.

    python batch_adaretry_2.py <scratchpad>/agents   (the folder that holds adafruit/ and adafruit-boards/)
"""
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path(sys.argv[1])
GH = "https://github.com/adafruit/"
LEARN = "https://learn.adafruit.com/"
PRODUCT = "https://www.adafruit.com/product/"


def pid_of(label):
    s = label.strip()
    if s.isdigit():
        return "E" + s
    s = s.replace("+", "P").replace("-", "M")
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")


# ----------------------------------------------------------------- geometry (same conventions as batch_adaretry_1.py)
def read_rows(folder, fname, rows_spec, main_el):
    d = eagle.read(str(BRD / folder / fname))
    els = {e["name"]: e for e in d["elements"]}
    main = els[main_el]
    assert any(q["drill"] == 0 for q in main["pads"]), f"{fname}: {main_el} is not a surface-mount part"
    rows, seen, labelled = [], set(), set()
    for el_name, labels in rows_spec:
        e = els[el_name]
        th = [q for q in e["pads"] if q["drill"] > 0]
        names = {q["name"] for q in th}
        assert set(labels) <= names, f"{fname} {el_name}: labels for missing pads {set(labels) - names}"
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q in sorted(th, key=lambda q: int(q["name"]) if q["name"].isdigit() else 0):
            if q["name"] not in labels:
                continue
            i = pid_of(labels[q["name"]])
            while i in seen:
                i += "_2"
            seen.add(i)
            labelled.add((round(q["x"], 2), round(q["y"], 2)))
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=labels[q["name"]]))
        rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        for q in e["pads"]:
            key = (round(q["x"], 2), round(q["y"], 2))
            if q["drill"] > 0 and key not in labelled and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy \
                    and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = []
    for e in d["elements"]:
        if e.get("bottom") or not e["pads"] or any(q["drill"] for q in e["pads"]):
            continue
        smd.append(dict(name=e["name"], value=e["value"] or "", package=e["package"] or "",
                        pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6)) for q in e["pads"]]))
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd, main=main_el)
    return g


# ----------------------------------------------------------------- build.py helper (copied from batch_adaboards_1.py)
HELPER = '''
import math
import kit, fam


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more labelled header rows.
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
        x, y = cx[ename]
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


SCAN = """
// Find the {name} on the I2C bus and print its address.
// Wiring: {wiring_text}
// {expect}

#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
}}

void loop() {{
  int found = 0;
  for (byte a = 1; a < 127; a++) {{
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {{
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }}
  }}
  if (!found) Serial.println("nothing found: check power, SDA and SCL");
  Serial.println();
  delay(3000);
}}
"""

SPI_MAX31856 = """
// Read the thermocouple temperature from a MAX31856 over SPI, using the Adafruit library.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, SDI -> D11, SDO -> D12, CS -> D10.
// Thermocouple type K is set in setup(); change it to match your thermocouple.
#include <Adafruit_MAX31856.h>

// CS, MOSI (SDI), MISO (SDO), SCK
Adafruit_MAX31856 thermo(10, 11, 12, 13);

void setup() {
  Serial.begin(115200);
  if (!thermo.begin()) {
    Serial.println("MAX31856 not found: check wiring");
    while (1) delay(10);
  }
  thermo.setThermocoupleType(MAX31856_TCTYPE_K);
}

void loop() {
  Serial.print("thermocouple C: ");
  Serial.println(thermo.readThermocoupleTemperature());
  delay(1000);
}
"""

SPI_MAX31865 = """
// Read an RTD (PT100) temperature from a MAX31865 over SPI, using the Adafruit library.
// Wiring: VIN -> 5V, GND -> GND, CLK -> D13, SDI -> D11, SDO -> D12, CS -> D10.
// The board is wired for 4-wire RTD use by default (the guide), so the code uses 4-wire.
#include <Adafruit_MAX31865.h>

#define RREF      430.0   // reference resistor on the board, ohms
#define RNOMINAL  100.0   // PT100 nominal resistance at 0 C

// CS, MOSI (SDI), MISO (SDO), SCK (CLK)
Adafruit_MAX31865 thermo(10, 11, 12, 13);

void setup() {
  Serial.begin(115200);
  thermo.begin(MAX31865_4WIRE);
}

void loop() {
  Serial.print("RTD C: ");
  Serial.println(thermo.temperature(RNOMINAL, RREF));
  delay(1000);
}
"""

BLINK_13 = """
// Blink the red LED on pin 13 and print a counter over USB serial.
// No wiring needed. The guide says the red LED labelled #13 is pin 13.

void setup() {
  pinMode(13, OUTPUT);
  Serial.begin(115200);
  delay(1000);
}

void loop() {
  static unsigned long count = 0;
  digitalWrite(13, HIGH);
  Serial.print("tick ");
  Serial.println(count++);
  delay(500);
  digitalWrite(13, LOW);
  delay(500);
}
"""

I2C_PINS = {
    "VIN": None,  # filled per part
}


def supply_pin(spec):
    return next(pid for pid, v in spec.items() if v[0] == "power" and "accepts" in v[2])


def i2c_wiring(spec, sda="SDA", scl="SCL"):
    return [dict(pin=supply_pin(spec), to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
            dict(pin=scl, to=f"{UNO}:SCL"), dict(pin=sda, to=f"{UNO}:SDA")]


def build_part(cid, *, folder, fname, repo, brd_label, name, category, summary, interfaces, main, rows, spec,
               parts, parts_at, specs, gotchas, sources, sketch, sketch_name="find_it", title="Find it on the I2C bus",
               fqbn="arduino:avr:uno", libraries=(), wiring=None, product=None, learn=None, note="",
               board_fields=None, colour=(0.02, 0.02, 0.025), camera=(18, 36, 34), model_extra=""):
    g = read_rows(folder, fname, rows, main)
    for pid, ename in parts_at.items():
        assert ename in {e["name"] for e in g["smd"]}, f"{cid}: part element {ename} not found"
    listed = [h for r in g["headers"] for h in r["pins"]]
    assert {h["id"] for h in listed} == set(spec), f"{cid}: listed pins {sorted(h['id'] for h in listed)} != {sorted(spec)}"
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels, and component positions "
                       f"come from Adafruit's Eagle file {brd_label} in {repo}. Chips and connectors are simplified boxes. "
                       f"Header pins are drawn fitted." + note + model_extra,
                       g, colour, parts_at, set(spec))
    order = {h["id"]: i for i, h in enumerate(listed)}
    pins = [pin(pid, next(h["label"] for h in listed if h["id"] == pid), spec[pid][0], spec[pid][1], [], **spec[pid][2])
            for pid in sorted(spec, key=lambda k: order[k])]
    srcs = []
    if product:
        srcs.append(S(f"Adafruit product {product}", PRODUCT + str(product), "specifications and supply range on the product page"))
    if learn:
        slug = [s for s in learn.split("/") if s][-1]
        slug = [s for s in learn.split("/") if s][-2] if slug == "pinouts" else slug
        srcs.append(S(f"Adafruit learn guide: {slug}", learn, "pin names and their descriptions (the pinout page)"))
    srcs += list(sources)
    srcs.append(S(f"Adafruit PCB files: {repo}", GH + repo, f"board outline, holes, header pads and labels from {brd_label}"))
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
                parts=parts, gotchas=gotchas, sources=srcs, camera=list(camera),
                model_notes=(f"Board outline, mounting holes, header pads and their silkscreen labels are exact, from "
                             f"{brd_label} in {GH}{repo}. Each label was read from the file beside its pad and matched to the "
                             f"guide's pin name. Chips and connectors are simplified boxes. Pads without a listed pin are drawn only."
                             + note),
                code=dict(title=title, fqbn=fqbn, libraries=list(libraries)))
    if board_fields:
        data.update(board_fields)
    if wiring is None:
        wiring = i2c_wiring(spec)
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def i2c_scan(name, expect, wiring_text):
    return SCAN.format(name=name, wiring_text=wiring_text, expect=expect)


VIN35 = lambda: ("power", "Power in, 3 to 5 V. Give it the same voltage as your microcontroller's logic.", dict(accepts=[3.0, 5.0]))
GND = ("gnd", "Ground, shared with your microcontroller.", {})
SCL = ("sig_in", "I2C clock. Level shifted and pulled up on the board.", {})
SDA = ("io", "I2C data. Level shifted and pulled up on the board.", dict(drives_v=0))
THREE_V3 = ("power", "3.3 V output from the onboard regulator, for other 3.3 V parts (about 100 mA, per the guide).", dict(volts=3.3))
QT = lambda: part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")
SPI_WIRE = lambda names: names  # documentation only


# ----------------------------------------------------------------- 1. Feather ESP32 V2 (board)
build_part(
    "adafruit-feather-esp32-v2", folder="adafruit-boards/brd/Adafruit-ESP32-Feather-V2-PCB", fname="Adafruit ESP32 Feather V2.brd",
    repo="Adafruit-ESP32-Feather-V2-PCB", brd_label="Adafruit ESP32 Feather V2.brd",
    name="Feather ESP32 V2 (Adafruit)", category="board",
    summary="A Feather-format board with an ESP32 (Wi-Fi and Bluetooth, 8 MB flash, 2 MB PSRAM) and USB-C, for projects that need wireless in a small footprint.",
    interfaces=["Wi-Fi", "USB", "I2C", "SPI", "UART"], main="X3",
    rows=[("JP1", {"1": "37", "2": "TX", "3": "RX", "4": "MI", "5": "MO", "6": "SCK", "7": "A5", "8": "A4", "9": "A3",
                   "10": "A2", "11": "A1", "12": "A0", "13": "GND", "15": "3V", "16": "RST"}),
          ("JP3", {"2": "EN", "4": "13", "5": "12", "6": "27", "7": "33", "8": "15", "9": "32", "10": "14", "11": "SCL", "12": "SDA"})],
    spec={
        "E37": ("input", "GPIO 37 (the guide writes D37; it is also pin I37). Input only, ADC1, no internal pull-up or pull-down.", {}),
        "TX": ("gpio", "UART transmit, GPIO 8. Connect to the RX of a breakout. Separate from the USB serial console.", {}),
        "RX": ("gpio", "UART receive, GPIO 7. Connect to the TX of a breakout.", {}),
        "MI": ("sig_out", "SPI MISO (the guide's MI: microcontroller in, serial out), GPIO 21.", dict(drives_v=3.3)),
        "MO": ("sig_in", "SPI MOSI (the guide's MO: microcontroller out), GPIO 19.", {}),
        "SCK": ("sig_in", "SPI clock, GPIO 5.", {}),
        "A5": ("analog", "Analog input, GPIO 4, ADC2.", {}),
        "A4": ("analog", "Analog input, GPIO 36. Input and ADC only (ADC1); no internal pull-up or pull-down.", {}),
        "A3": ("analog", "Analog input, GPIO 39. Input and ADC only (ADC1); no internal pull-up or pull-down.", {}),
        "A2": ("analog", "Analog input, GPIO 34. Input and ADC only (ADC1); no internal pull-up or pull-down.", {}),
        "A1": ("analog", "Analog input and DAC1 output, GPIO 25, ADC2.", {}),
        "A0": ("analog", "Analog input and DAC2 output, GPIO 26, ADC2.", {}),
        "GND": ("gnd", "Ground, shared with the circuit you connect.", {}),
        "3V": ("power", "3.3 V output from the regulator. The guide says it can supply 500 mA peak, but the ESP32 draws much of it.", dict(volts=3.3)),
        "RST": ("ctl", "Reset: tie to ground to reset the board. The reset button is on the same line.", {}),
        "EN": ("ctl", "Enable for the 3.3 V regulator. Pulled up on the board; connect to ground to switch the regulator off.", {}),
        "E13": ("gpio", "GPIO 13. The red LED labelled #13 on the silkscreen is on this pin.", {}),
        "E12": ("strap", "GPIO 12, a boot strapping pin: the guide says it must be low when the board powers on or resets.", {}),
        "E27": ("gpio", "GPIO 27, ADC2.", {}),
        "E33": ("gpio", "GPIO 33, ADC1.", {}),
        "E15": ("strap", "GPIO 15, ADC2. Strapping pin (ESP32 datasheet, MTDO): read at reset, so keep external loads off it during power-up. The guide says it may output a PWM signal during boot.", {}),
        "E32": ("gpio", "GPIO 32, ADC1.", {}),
        "E14": ("gpio", "GPIO 14, ADC2. The guide says it may output a PWM signal during boot.", {}),
        "SCL": ("io", "I2C clock, GPIO 20 in the guide. In MicroPython, use pin 14 for I2C clock instead.", dict(drives_v=3.3)),
        "SDA": ("io", "I2C data, GPIO 22.", dict(drives_v=3.3)),
    },
    parts=[part("chip", "ESP32 module", "The ESP32 module: the Wi-Fi computer on the board, with its own flash and PSRAM."),
           part("batt", "JST lipoly connector", "A 2-pin JST connector for an optional lipoly battery (the guide's BAT pin is on this connector).")],
    parts_at={"chip": "X3", "batt": "X1"},
    specs=[["Chip", "ESP32, dual-core 240 MHz; 8 MB flash and 2 MB PSRAM (guide)"], ["Logic", "3.3 V"],
           ["Power in", "USB-C, or a lipoly cell on the JST connector"], ["Regulator", "3.3 V, switched by EN; 500 mA peak per guide"]],
    gotchas=["GPIO 12 is a boot strapping pin: it must be low at power-up or reset, or the board may not start.",
             "GPIO 34 to 39 (A2, A3, A4 and 37) are input only: they cannot drive an LED or an output.",
             "The guide says the pin numbers for I2C, UART and SPI changed from the original Feather ESP32, so check any old code."],
    sources=[S("Adafruit learn guide: Feather ESP32 V2 pinouts", LEARN + "adafruit-esp32-feather-v2/pinouts",
               "meaning of every header label: GND, EN, 3V, RST, TX, RX, MI, MO, SCK, A0-A5, GPIO numbers, input-only pins, boot strapping pin 12")],
    sketch=BLINK_13, sketch_name="blink_serial", title="Blink pin 13 and print over USB serial",
    fqbn="esp32:esp32:adafruit_feather_esp32_v2", wiring=[],
    product=None,
    board_fields=dict(logic_v=3.3, max_input_v=3.3, interfaces=["Wi-Fi", "USB", "I2C", "SPI", "UART"]),
    camera=(45, 100, 80), colour=(0.02, 0.02, 0.025),
    note=" The BAT and USB pads are drawn but not listed: the guide gives no voltage range for them. The NC pad is drawn only.",
)


# ----------------------------------------------------------------- 2. CAP1188 (8-key touch, I2C or SPI)
build_part(
    "cap1188", folder="adafruit/brd", fname="cap1188.brd", repo="Adafruit-CAP1188-PCB", brd_label="Adafruit CAP1188.brd",
    name="CAP1188 8-key touch sensor (Adafruit)", category="sensor",
    summary="An 8-key capacitive touch sensor that runs on I2C or SPI, with an LED driver on each key, for touch buttons with no moving parts.",
    interfaces=["I2C", "SPI"], main="U1",
    rows=[("JP3", {"1": "MOSI", "2": "CS", "3": "RST", "4": "3Vo", "5": "C1", "6": "C2", "7": "C3", "8": "C4", "9": "C5",
                   "10": "C6", "11": "C7", "12": "C8", "13": "AD"}),
          ("JP4", {"1": "SDA/MISO", "2": "SCK", "3": "VIN", "4": "GND", "5": "L1", "6": "L2", "7": "L3", "8": "L4",
                   "9": "L5", "10": "L6", "11": "L7", "12": "L8", "13": "IRQ"})],
    spec={
        "MOSI": ("sig_in", "SPI data from your microcontroller to the chip (guide: MOSI).", {}),
        "CS": ("sig_in", "SPI chip select (guide: CS).", {}),
        "RST": ("sig_in", "Reset (guide: RST). Optional, but the guide says using it makes the system more reliable.", {}),
        "3Vo": ("power", "3 V regulator output (guide: 3Vo, up to 150 mA). The guide calls the regulator a 3 V one.", dict(volts=3.0)),
        "C1": ("analog", "Touch sensor input C1: the part you touch. The board recalibrates the sensors at restart, so do not touch them while powering up.", {}),
        "C2": ("analog", "Touch sensor input C2 (see C1).", {}),
        "C3": ("analog", "Touch sensor input C3 (see C1).", {}),
        "C4": ("analog", "Touch sensor input C4 (see C1).", {}),
        "C5": ("analog", "Touch sensor input C5 (see C1).", {}),
        "C6": ("analog", "Touch sensor input C6 (see C1).", {}),
        "C7": ("analog", "Touch sensor input C7 (see C1).", {}),
        "C8": ("analog", "Touch sensor input C8 (see C1).", {}),
        "AD": ("ctl", "Selects SPI or I2C, and the I2C address when on I2C (the guide's wiring page has the details).", {}),
        "SDA_MISO": ("io", "Shared pad: the board labels it both SDA and MISO. The guide describes SDA (I2C data, 5 V safe) and MISO (SPI data out from the chip).", dict(drives_v=0)),
        "SCK": ("sig_in", "I2C clock (the guide: SCK, i.e. SCL) and SPI clock.", {}),
        "VIN": VIN35(),
        "GND": GND,
        "L1": ("sig_out", "LED driver and sensor output for key C1 (guide: L1). It sits at 3 V until its key is touched, then drops to 0 V.", dict(drives_v=3.0)),
        "L2": ("sig_out", "LED driver and sensor output for key C2 (see L1).", dict(drives_v=3.0)),
        "L3": ("sig_out", "LED driver and sensor output for key C3 (see L1).", dict(drives_v=3.0)),
        "L4": ("sig_out", "LED driver and sensor output for key C4 (see L1).", dict(drives_v=3.0)),
        "L5": ("sig_out", "LED driver and sensor output for key C5 (see L1).", dict(drives_v=3.0)),
        "L6": ("sig_out", "LED driver and sensor output for key C6 (see L1).", dict(drives_v=3.0)),
        "L7": ("sig_out", "LED driver and sensor output for key C7 (see L1).", dict(drives_v=3.0)),
        "L8": ("sig_out", "LED driver and sensor output for key C8 (see L1).", dict(drives_v=3.0)),
        "IRQ": ("sig_out", "Interrupt: goes low when a key is touched. The guide's examples do not use it.", dict(drives_v="vcc")),
    },
    parts=[part("chip", "CAP1188 touch chip", "The CAP1188 chip: it senses the eight touch inputs and drives the eight LED outputs."),
           part("reg", "3 V regulator", "Makes the 3 V the chip needs from VIN.")],
    parts_at={"chip": "U1", "reg": "U2"},
    specs=[["Keys", "8 touch inputs, C1 to C8"], ["Interface", "I2C or SPI, chosen with AD"], ["Supply", "3 to 5 V into VIN (guide)"],
           ["Regulator", "3V output, up to 150 mA (guide)"]],
    gotchas=["The board recalibrates the touch inputs at power-up, so do not touch them while the board starts.",
             "The shared SDA/MISO pad means you choose I2C or SPI in your wiring, not on the pad.",
             "The eight L outputs show touches by lighting the on-board LEDs; they can also drive other things, per the guide."],
    sources=[S("Adafruit guide: CAP1188 breakout pinouts", LEARN + "adafruit-cap1188-breakout/pinouts",
               "pin names (VIN, GND, 3Vo, SCK, SDA, MOSI, MISO, CS, AD, IRQ, RST, C1-C8, L1-L8), 3-5 V input, I2C/SPI description, recalibration note")],
    product=1602, sketch=i2c_scan("CAP1188 8-key touch sensor", "The AD pin sets the interface and address; the guide's wiring page covers it.",
                                  "VIN -> 5V, GND -> GND, SCK -> SCL, SDA/MISO -> SDA"),
    wiring=[dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
            dict(pin="SCK", to=f"{UNO}:SCL"), dict(pin="SDA_MISO", to=f"{UNO}:SDA")],
    note=" The chip's regulator value in the Eagle file is MIC5225-3; the guide calls the output 3V.",
)


# ----------------------------------------------------------------- 3. INA260 (current, voltage, power)
build_part(
    "ina260", folder="adafruit/brd", fname="ina260.brd", repo="Adafruit-INA260-PCB", brd_label="Adafruit INA260.brd",
    name="INA260 current and power sensor (Adafruit)", category="sensor",
    summary="A high- or low-side current, voltage and power monitor on I2C, with the shunt resistor built in.",
    interfaces=["I2C"], main="IC1",
    rows=[("JP2", {"1": "Vcc", "2": "GND", "3": "SCL", "4": "SDA", "5": "Alert", "6": "VBus", "7": "Vin+", "8": "Vin-"})],
    spec={
        "Vcc": ("power", "Power in. The product page says it works with 3 V or 5 V logic; the guide says to match your microcontroller.", dict(accepts=[3.0, 5.0])),
        "GND": GND,
        "SCL": ("sig_in", "I2C clock. The logic level is the same as Vcc, with a 10K pull-up already on the board.", {}),
        "SDA": ("io", "I2C data. The logic level is the same as Vcc, with a 10K pull-up already on the board.", dict(drives_v=0)),
        "Alert": ("sig_out", "Interrupt output: trips on configured current, voltage or power limits, and also signals a finished one-shot conversion. Level is the same as Vcc.", dict(drives_v="vcc")),
        "VBus": ("analog", "Bus voltage input. Tied to Vin+ by default; for low-side measurement, cut the VB jumper and connect VBus to the power bus.", {}),
        "VinP": ("analog", "Positive current-sense input. Connect to the supply for high-side sensing, or to the load's ground for low-side sensing.", {}),
        "VinM": ("analog", "Negative current-sense input. Connect to the load for high-side sensing, or to board ground for low-side sensing.", {}),
    },
    parts=[part("chip", "INA260 chip", "The INA260 chip: it measures the voltage across an internal shunt resistor and reports current, voltage and power over I2C.")],
    parts_at={"chip": "IC1"},
    specs=[["Measures", "current, bus voltage and power"], ["Supply", "3 V or 5 V logic (product page)"], ["Interface", "I2C, with an Alert output"],
           ["Address", "set by the A0 and A1 solder jumpers (guide table)"]],
    gotchas=["Vin+ and Vin- are the current-sense path: the load goes between them, not across the supply by mistake.",
             "For low-side measurement, cut the VB jumper and connect VBus to the power bus, as the guide describes.",
             "The A0 and A1 solder jumpers change the I2C address; check the guide's table before you put two boards on one bus."],
    sources=[S("Adafruit guide: INA260 current + voltage + power sensor pinouts", LEARN + "adafruit-ina260-current-voltage-power-sensor-breakout/pinouts",
               "pin names (Vcc, GND, SCL, SDA, Vin+, Vin-, Alert, VBus), high- and low-side wiring, VB jumper, A0/A1 address jumpers")],
    product=4226, sketch=i2c_scan("INA260 current and power sensor", "The address depends on the A0 and A1 jumpers (guide table).",
                                  "Vcc -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA"),
    note=" The A0 and A1 jumper labels are not header pads and are not listed. The eight header labels alternate above and below the row; each was matched by row and order and checked against the guide's names.",
)


# ----------------------------------------------------------------- 4. MCP9600 (thermocouple amplifier, I2C)
build_part(
    "mcp9600", folder="adafruit/brd2", fname="mcp9600.brd", repo="Adafruit-MCP9600-PCB", brd_label="Adafruit MCP9600.brd",
    name="MCP9600 thermocouple amplifier (Adafruit)", category="sensor",
    summary="An I2C thermocouple amplifier: it turns a K, J, T, N, S, E, B or R type thermocouple into a temperature reading, with four alert outputs.",
    interfaces=["I2C"], main="U1",
    rows=[("JP3", {"1": "ADR", "2": "A4", "3": "A3", "4": "A2", "5": "A1", "6": "SDA", "7": "SCL", "8": "GND", "9": "VIN"})],
    spec={
        "ADR": ("ctl", "I2C address select (the guide calls it ADDR). Tied to VIN by default, which gives 0x67; tie it to GND, or use the jumpers, for another address.", {}),
        "A4": ("sig_out", "Alert 4 output (guide: A1 to A4 are the alert pins).", dict(drives_v="vcc")),
        "A3": ("sig_out", "Alert 3 output.", dict(drives_v="vcc")),
        "A2": ("sig_out", "Alert 2 output.", dict(drives_v="vcc")),
        "A1": ("sig_out", "Alert 1 output.", dict(drives_v="vcc")),
        "SDA": ("io", "I2C data. The guide says it has a 10K pull-up on the board.", dict(drives_v=0)),
        "SCL": ("sig_in", "I2C clock. The guide says it has a 10K pull-up on the board.", {}),
        "GND": GND,
        "VIN": ("power", "Power in, 2.7 V to 5 V (guide). Give it the same voltage as your microcontroller's logic.", dict(accepts=[2.7, 5.0])),
    },
    parts=[part("amp", "MCP9600 amplifier", "The MCP9600 chip: it reads the thermocouple, compensates for the cold junction and reports the temperature over I2C.")],
    parts_at={"amp": "U1"},
    specs=[["Thermocouples", "K, J, T, N, S, E, B, R (product name)"], ["Supply", "2.7 to 5 V (guide)"], ["Interface", "I2C"],
           ["Default address", "0x67 (guide)"]],
    gotchas=["The silkscreen says ADR and the guide says ADDR: it is the same pin, the address select.",
             "The A1 to A4 alert pins are outputs; leave them unconnected unless you use them.",
             "The default address is 0x67. Two boards on one bus need the ADR pin or the jumpers changed."],
    sources=[S("Adafruit guide: MCP9600 I2C thermocouple amplifier pinouts", LEARN + "adafruit-mcp9600-i2c-thermocouple-amplifier/pinouts",
               "pin names (VIN, GND, SCL, SDA, A1-A4 alert pins, ADDR), 2.7-5 V input, default address 0x67")],
    product=4101, sketch=i2c_scan("MCP9600 thermocouple amplifier", "Expect 0x67 (the default address).",
                                  "VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA"),
    note=" The silkscreen label ADR is the guide's ADDR pin.",
)


# ----------------------------------------------------------------- 5. MAX31865 (RTD amplifier, SPI, Adafruit library)
build_part(
    "max31865", folder="adafruit/brd", fname="max31865.brd", repo="Adafruit-MAX31865-PCB", brd_label="Adafruit MAX31865.brd",
    name="MAX31865 RTD amplifier (Adafruit)", category="sensor",
    summary="An SPI amplifier for PT100 and PT1000 platinum resistance thermometers: it converts the RTD's resistance to a temperature.",
    interfaces=["SPI"], main="U1",
    rows=[("JP1", {"1": "VIN", "2": "GND", "3": "3V3", "4": "CLK", "5": "SDO", "6": "SDI", "7": "CS", "8": "RDY"})],
    spec={
        "VIN": ("power", "Power in, 3 to 5 V (guide). Give it the same voltage as your microcontroller's logic.", dict(accepts=[3.0, 5.0])),
        "GND": GND,
        "3V3": THREE_V3,
        "CLK": ("sig_in", "SPI clock (the guide calls it SCK).", {}),
        "SDO": ("sig_out", "SPI data out, from the MAX31865 to your microcontroller (guide: SDO).", dict(drives_v="vcc")),
        "SDI": ("sig_in", "SPI data in, from your microcontroller to the MAX31865 (guide: SDI).", {}),
        "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction (guide: CS).", {}),
        "RDY": ("sig_out", "Data-ready indicator (guide: RDY). The Arduino driver does not use it.", dict(drives_v="vcc")),
    },
    parts=[part("chip", "MAX31865 chip", "The MAX31865 chip: it drives the RTD and turns its resistance into a digital reading over SPI."),
           part("reg", "3.3 V regulator", "Makes the 3.3 V the chip needs from VIN.")],
    parts_at={"chip": "U1", "reg": "U3"},
    specs=[["Sensor", "PT100 or PT1000 RTD"], ["Interface", "SPI"], ["Supply", "3 to 5 V into VIN (guide)"],
           ["Wiring default", "4-wire RTD (guide); 2- or 3-wire by jumpers"]],
    gotchas=["The guide says the board is wired for 4-wire RTD use by default; solder the jumpers for 2- or 3-wire sensors.",
             "The RTD and fault pads are on the terminal blocks, not the header.",
             "The silkscreen says 3V3 and CLK; the guide says 3Vo and SCK. They are the same pins."],
    sources=[S("Adafruit guide: MAX31865 RTD PT100 or PT1000 amplifier pinouts", LEARN + "adafruit-max31865-rtd-pt100-amplifier/pinouts",
               "pin names and roles (Vin, 3Vo, GND, SCK, SDO, SDI, CS, RDY), the 3-5 V input, the 4-wire default and the jumpers")],
    product=3328, libraries=["Adafruit MAX31865 library"], sketch=SPI_MAX31865, sketch_name="rtd_read",
    title="Read an RTD over SPI (Adafruit MAX31865 library)", fqbn="arduino:avr:uno",
    wiring=[dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="CLK", to=f"{UNO}:D13"),
            dict(pin="SDI", to=f"{UNO}:D11"), dict(pin="SDO", to=f"{UNO}:D12"), dict(pin="CS", to=f"{UNO}:D10")],
    note=" The RTD+, RTD-, F+ and F- pads are on the terminal blocks and are drawn, not listed.",
)


# ----------------------------------------------------------------- 6. MAX31856 (thermocouple amplifier, SPI, Adafruit library)
build_part(
    "max31856", folder="adafruit/brd2", fname="max31856.brd", repo="Adafruit-MAX31856-PCB", brd_label="Adafruit MAX31856.brd",
    name="MAX31856 thermocouple amplifier (Adafruit)", category="sensor",
    summary="An SPI universal thermocouple amplifier with cold-junction compensation: it reads K, J, T, N, S, E, B and R thermocouples.",
    interfaces=["SPI"], main="U2",
    rows=[("JP1", {"1": "DRDY", "2": "FLT", "3": "CS", "4": "SDI", "5": "SDO", "6": "SCK", "7": "GND", "8": "3Vo", "9": "VIN"})],
    spec={
        "DRDY": ("sig_out", "Data-ready pin (guide: DRDY). Advanced use: the guide's library waits with a delay instead.", dict(drives_v="vcc")),
        "FLT": ("sig_out", "Fault output (guide: FLT). It goes low when a fault is detected.", dict(drives_v="vcc")),
        "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction (guide: CS).", {}),
        "SDI": ("sig_in", "SPI data in, from your microcontroller to the MAX31856 (guide: SDI).", {}),
        "SDO": ("sig_out", "SPI data out, from the MAX31856 to your microcontroller (guide: SDO).", dict(drives_v="vcc")),
        "SCK": ("sig_in", "SPI clock (guide: SCK).", {}),
        "GND": GND,
        "3Vo": THREE_V3,
        "VIN": ("power", "Power in, 3 to 5 V (guide). Give it the same voltage as your microcontroller's logic.", dict(accepts=[3.0, 5.0])),
    },
    parts=[part("chip", "MAX31856 chip", "The MAX31856 chip: it reads the thermocouple's small voltage and compensates for the cold junction.")],
    parts_at={"chip": "U2"},
    specs=[["Thermocouples", "K, J, T, N, S, E, B, R (product name)"], ["Interface", "SPI"], ["Supply", "3 to 5 V into VIN (guide)"]],
    gotchas=["Several MAX31856 can share SDI, SDO and SCK; give each its own CS (guide).",
             "FLT and DRDY are optional: the Adafruit library does not need them.",
             "Do not wire the thermocouple to the header: it goes to the terminal block."],
    sources=[S("Adafruit guide: MAX31856 thermocouple amplifier pinouts", LEARN + "adafruit-max31856-thermocouple-amplifier/pinouts",
               "pin names (Vin, 3Vo, GND, SCK, SDO, SDI, CS, FLT, DRDY) and the shared-bus note")],
    product=3263, libraries=["Adafruit MAX31856 library"], sketch=SPI_MAX31856, sketch_name="thermocouple_read",
    title="Read a thermocouple over SPI (Adafruit MAX31856 library)", fqbn="arduino:avr:uno",
    wiring=[dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SCK", to=f"{UNO}:D13"),
            dict(pin="SDI", to=f"{UNO}:D11"), dict(pin="SDO", to=f"{UNO}:D12"), dict(pin="CS", to=f"{UNO}:D10")],
)


# ----------------------------------------------------------------- 7. AS7262 (6-channel visible light, I2C)
build_part(
    "as7262", folder="adafruit/brd2", fname="as7262.brd", repo="Adafruit-AS7262-Breakout-PCB", brd_label="Adafruit AS7262.brd",
    name="AS7262 6-channel visible light sensor (Adafruit)", category="sensor",
    summary="A six-channel spectral sensor for visible light on I2C: it reports the brightness of six colour bands, from violet to red.",
    interfaces=["I2C", "UART"], main="U2",
    rows=[("JP2", {"1": "VIN", "2": "3V3", "3": "GND", "4": "SCL", "5": "SDA", "6": "RST"})],
    spec={
        "VIN": VIN35(),
        "3V3": THREE_V3,
        "GND": GND,
        "SCL": ("sig_in", "I2C clock. Level shifted, so 3 to 5 V logic works. In UART mode this pin is RX (guide).", {}),
        "SDA": ("io", "I2C data. Level shifted, so 3 to 5 V logic works. In UART mode this pin is TX (guide).", dict(drives_v=0)),
        "RST": ("sig_in", "Reset: pulled to ground resets the sensor. Level shifted, so 3 to 5 V logic works.", {}),
    },
    parts=[part("chip", "AS7262 chip", "The AS7262 chip: six visible-light channels with their own filters and an I2C interface."),
           part("reg", "3.3 V regulator", "Makes the 3.3 V the sensor needs from VIN.")],
    parts_at={"chip": "U2", "reg": "U3"},
    specs=[["Channels", "six visible colour bands"], ["Interface", "I2C (or UART with the UART jumper)"], ["Supply", "3 to 5 V into VIN (guide)"]],
    gotchas=["The guide says solder the UART SELECT jumper to switch the sensor to UART mode; then SCL and SDA become RX and TX.",
             "The INT pad on the header is not described in the guide, so this part does not list it.",
             "The guide gives no I2C address, so the scan is the only check."],
    sources=[S("Adafruit guide: AS7262 6-channel visible light sensor pinouts", LEARN + "adafruit-as7262-6-channel-visible-light-sensor/pinouts",
               "pin names (Vin, 3Vo, GND, SCL, SDA, RST), 3-5 V input, UART mode with SCL/SDA as RX/TX")],
    sketch=i2c_scan("AS7262 6-channel visible light sensor", "The guide gives no address; the scan prints the one the chip answers on.",
                    "VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA"),
    note=" The INT pad and the FTDI-friend header are drawn and not listed.",
)


# ----------------------------------------------------------------- 8. LIS3MDL (magnetometer, I2C)
build_part(
    "lis3mdl", folder="adafruit/brd", fname="lis3mdl.brd", repo="Adafruit-LIS3MDL-PCB", brd_label="Adafruit LIS3MDL.brd",
    name="LIS3MDL magnetometer (Adafruit)", category="sensor",
    summary="A three-axis magnetometer (compass chip) on I2C or SPI, with a STEMMA QT connector.",
    interfaces=["I2C", "SPI"], main="IC1",
    rows=[("JP4", {"1": "VIN", "2": "3Vo", "3": "GND", "4": "SCL", "5": "SDA"})],
    spec={"VIN": VIN35(), "3Vo": THREE_V3, "GND": GND, "SCL": SCL, "SDA": SDA},
    parts=[part("mag", "LIS3MDL chip", "The LIS3MDL chip: a three-axis magnetic sensor with I2C and SPI interfaces."),
           part("reg", "3.3 V regulator", "Lets the board run from 3 to 5 V; the chip itself needs 3.3 V."),
           QT()],
    parts_at={"mag": "IC1", "reg": "U2", "qt": "CONN3"},
    specs=[["Interface", "I2C or SPI"], ["Supply", "3 to 5 V into VIN (guide)"], ["I2C address", "0x1C by default; 0x1E with the DO/AD1 jumper (guide)"]],
    gotchas=["The default I2C address is 0x1C; the DO/AD1 jumper on the back changes it to 0x1E.",
             "The INT pad on the header is not listed: the guide names the same kind of pin DRDY (data ready), which is a different function.",
             "The STEMMA QT cable carries power and I2C, so the board needs no soldering to connect."],
    sources=[S("Adafruit guide: LIS3MDL triple-axis magnetometer pinouts", LEARN + "lis3mdl-triple-axis-magnetometer/pinouts",
               "pin names (Vin, 3Vo, GND, SCL, SDA) and roles for I2C and SPI, the 3-5 V input, the DO/AD1 address jumper (0x1C to 0x1E)")],
    sketch=i2c_scan("LIS3MDL magnetometer", "Expect 0x1C (the default); a jumper on the back changes it to 0x1E (guide).",
                    "VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA"),
    note=" The INT pad (guide: DRDY) and the four-pad header JP1 are drawn and not listed.",
)


# ----------------------------------------------------------------- 9. MCP9601 (thermocouple amplifier, I2C)
build_part(
    "mcp9601", folder="adafruit/brd2", fname="mcp9601.brd", repo="Adafruit-MCP9601-PCB", brd_label="Adafruit MCP9601.brd",
    name="MCP9601 thermocouple amplifier (Adafruit)", category="sensor",
    summary="An I2C thermocouple amplifier with four alert outputs and a choice of eight addresses: the newer version of the MCP9600 board.",
    interfaces=["I2C"], main="IC1",
    rows=[("JP3", {"1": "ADDR", "2": "A4", "3": "A3", "4": "A2", "5": "A1", "6": "SDA", "7": "SCL", "8": "GND", "9": "VIN"})],
    spec={
        "ADDR": ("ctl", "I2C address select. Not connected gives 0x67 (the default); tied to GND gives 0x60; resistors to GND give the in-between addresses (see the guide).", {}),
        "A4": ("sig_out", "Alert 4 output (the guide: the alert pins).", dict(drives_v="vcc")),
        "A3": ("sig_out", "Alert 3 output.", dict(drives_v="vcc")),
        "A2": ("sig_out", "Alert 2 output.", dict(drives_v="vcc")),
        "A1": ("sig_out", "Alert 1 output.", dict(drives_v="vcc")),
        "SDA": ("io", "I2C data. The guide says it has a 10K pull-up on this pin.", dict(drives_v=0)),
        "SCL": ("sig_in", "I2C clock. The guide says it has a 10K pull-up on this pin.", {}),
        "GND": GND,
        "VIN": ("power", "Power in, 3 V to 5 V (the guide: 3V or 5V). Give it the same voltage as your microcontroller's logic.", dict(accepts=[3.0, 5.0])),
    },
    parts=[part("amp", "MCP9601 amplifier", "The MCP9601 chip: it reads the thermocouple, compensates for the cold junction and reports over I2C."),
           part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
    parts_at={"amp": "IC1", "qt": "CONN3"},
    specs=[["Interface", "I2C"], ["Supply", "3 V or 5 V (guide)"], ["Addresses", "0x60 to 0x67 (guide)"], ["Default address", "0x67"]],
    gotchas=["The default address is 0x67. Tie ADDR to GND for 0x60; the other addresses need a resistor, from the datasheet's table.",
             "The jumpers labelled 43k and 22k on the back also change the address (guide).",
             "The alert pins are outputs; leave them unconnected unless you use them."],
    sources=[S("Adafruit guide: MCP9601 I2C thermocouple amplifier pinouts", LEARN + "adafruit-mcp9601/pinouts",
               "pin names (VIN, GND, SCL, SDA, ADDR, A1-A4 alert pins), the 3 V or 5 V input, the address options and the default 0x67")],
    sketch=i2c_scan("MCP9601 thermocouple amplifier", "Expect 0x67 (the default address).",
                    "VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA"),
    note=" The guide lists 0x60 and 0x67 only; the in-between addresses need resistor values from the datasheet, which this part does not give.",
)

print("adaretry batch 2 written")
