"""Batch: Adafruit parts from the adafruit4 round (batch 4).

Geometry: Adafruit's own Eagle .brd files, read with tools/eagle.py. A header is only used when its silkscreen labels
line up with the pads (eagle.read reports label_match). Every pin text comes from the Adafruit product page or
learn.adafruit.com guide named in that part's sources; anything the sources do not state is drawn as a pad but not
listed as a pin.

    python batch_adafruit_4.py <folder with the adafruit-boards brd/ tree>
"""
import math
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path(sys.argv[1])
GH = "https://github.com/adafruit/"


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = s.replace("+", "P").replace("-", "M")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


# ----------------------------------------------------------------- geometry
def read_board(path, header_names, main_key):
    d = eagle.read(str(path))
    els = {e["name"]: e for e in d["elements"]}
    rows, seen = [], set()
    for nm in header_names:
        e = els[nm]
        if not e.get("label_match"):
            raise SystemExit(f"{path.name} {nm}: silkscreen labels do not line up with the pads")
        th = sorted([q for q in e["pads"] if q["drill"] > 0], key=lambda q: int(q["name"]))
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q in th:
            i = pid_of(q["label"])
            while i in seen:
                i += "_2"
            seen.add(i)
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=q["label"]))
        rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e["name"] in header_names:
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
    main = next((e["name"] for e in smd if main_key.upper() in e["value"].upper()), None)
    if main is None:
        main = max(smd, key=lambda e: len(e["pads"]))["name"]
    return dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd,
                main=main)


# ----------------------------------------------------------------- build.py helper (copied into each build.py)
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
        if "TERMBLOCK" in pk or "USB" in pk or "MICROSD" in pk:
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


def simple_board(cid, path, header_names, main_key, name, category, summary, specs, gotchas, sources,
                 spec_map, parts, parts_at, interfaces, wiring, code, sketch_name, sketch, note="",
                 camera=(18, 36, 34), colour=(0.02, 0.02, 0.025), repo=""):
    g = read_board(path, header_names, main_key=main_key)
    pins_by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in spec_map if k not in pins_by_id]
    assert not missing, f"{cid}: spec ids not on the board: {missing}"
    pins = [pin(pid, pins_by_id[pid]["label"], kind, text, [], **ex) for pid, (kind, text, ex) in spec_map.items()]
    names = {e["name"] for e in g["smd"]}
    for pid, ename in parts_at.items():
        assert ename in names, f"{cid}: part {pid} element {ename} not found"
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels and the component "
                       f"positions come from Adafruit's Eagle file {path.name}. Components are simplified boxes. "
                       f"Header pins are drawn fitted. " + note,
                       g, colour, parts_at, set(spec_map))
    d = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
             parts=parts, gotchas=gotchas,
             model_notes=(f"Outline, holes, header pads with silkscreen labels and component positions are exact, from "
                          f"{GH}{repo} ({path.name}). Component bodies are simplified boxes sized to their pads. "
                          "Pins are only those the product page or guide describes; header pads without a "
                          "described function are drawn but not listed. " + note),
             sources=sources, code=dict(title=code["title"], fqbn=code["fqbn"], libraries=list(code.get("libraries", []))),
             camera=list(camera))
    if category == "board":
        d["max_input_v"] = 3.3
    if wiring:
        d["wiring"] = wiring
    emit(cid, build, d, sketch_name, sketch)


# ================================================================= 0.96 in 160x80 colour TFT with microSD (ST7735)
TFT96_SKETCH = """
// Reset and wake a 0.96 inch 160x80 ST7735 TFT, then turn its backlight to half brightness.
// This sketch sends three display commands over hardware SPI and draws nothing.
// Wiring: Vin -> 5V, GND -> GND, TFTCS -> D10, RST -> D9, DC -> D8, MOSI -> D11, SCK -> D13, LIT -> D6.
// The Vin pin takes 3 to 5 V. The guide says the SPI pins use 3 to 5 V logic, so the Uno can drive them directly.

#include <SPI.h>

const int TFT_CS = 10;
const int TFT_DC = 8;
const int TFT_RST = 9;
const int TFT_LITE = 6;

void tftCommand(uint8_t c) {
  digitalWrite(TFT_DC, LOW);
  digitalWrite(TFT_CS, LOW);
  SPI.transfer(c);
  digitalWrite(TFT_CS, HIGH);
}

void setup() {
  pinMode(TFT_CS, OUTPUT);
  digitalWrite(TFT_CS, HIGH);
  pinMode(TFT_DC, OUTPUT);
  pinMode(TFT_RST, OUTPUT);
  pinMode(TFT_LITE, OUTPUT);
  SPI.begin();

  // Hardware reset: the guide says the RST pin resets the TFT when pulled low.
  digitalWrite(TFT_RST, HIGH);
  delay(10);
  digitalWrite(TFT_RST, LOW);
  delay(10);
  digitalWrite(TFT_RST, HIGH);
  delay(120);

  tftCommand(0x01);   // SWRESET: software reset
  delay(150);
  tftCommand(0x11);   // SLPOUT: leave sleep mode
  delay(500);
  tftCommand(0x29);   // DISPON: display on

  analogWrite(TFT_LITE, 128);   // the Lite pin takes PWM for the backlight
}

void loop() {
}
"""

TFT96_SPECS = [
    ["Panel", "0.96 in colour TFT, 160 x 80 pixels, 16-bit colour (guide)"],
    ["Driver", "ST7735R (product page)"],
    ["Interface", "4-wire SPI, plus a microSD card holder on the same bus (guide)"],
    ["Supply", "3 to 5 V in (Vin); onboard 3.3 V regulator, 150 mA LDO (guide)"],
    ["Logic", "3/5 V level shifter on the signal pins (guide)"],
]

simple_board(
    "adafruit-tft-0-96-160x80", BRD / "Adafruit-0.96-160x80-TFT-Display-Breakout-PCB" / "Adafruit 0.96in 160x80 TFT Display.brd",
    ["JP1"], "74HC4050", "0.96 in 160x80 colour TFT with microSD (Adafruit)", "display",
    "A 0.96 inch 160x80 colour TFT on a breakout with a 4-wire SPI interface, a microSD card holder and a backlight input.",
    TFT96_SPECS,
    ["The guide says the TFT is write-only: MISO is only used by the microSD card (guide).",
     "The Lite pin is pulled high by default, so the backlight is on until you pull it low or drive it with PWM (guide).",
     "Adafruit revised this board in January 2023. The new panel needs different initialisation code, otherwise the picture appears offset and inverted (product page)."],
    [S("Adafruit product 3533: 0.96 160x80 Color TFT Display w/ MicroSD Card Breakout [ST7735]", "https://www.adafruit.com/product/3533",
       "product name, 160x80 pixels, ST7735R driver, microSD holder, the January 2023 revision note"),
     S("Adafruit Mini TFT - 0.96 inch 160x80 guide, pinouts", "https://learn.adafruit.com/adafruit-mini-tft-0-dot-96-inch-180x60-breakout/pinouts",
       "meaning of each pin: 3-5V/Vin with reverse-polarity protection, 3.3V output, GND, SCK, MISO, MOSI, TFT_CS, RST, D/C, SD Card CS, Lite; 3.3V @ 150mA regulator; 3/5V level shifter"),
     S("Adafruit 0.96 160x80 TFT Eagle file (Adafruit-0.96-160x80-TFT-Display-Breakout-PCB)", GH + "Adafruit-0.96-160x80-TFT-Display-Breakout-PCB",
       "board outline, holes, 11-pin header pads and silkscreen labels (Vin, 3V, GND, SCK, MISO, MOSI, TFTCS, RST, DC, SDCS, LIT)")],
    {"Vin": ("power", "Power in, 3 to 5 VDC. The guide says it has reverse polarity protection, but wire it the right way round (guide).", dict(accepts=[3.0, 5.0])),
     "3V": ("power", "3.3 V output from the onboard regulator (guide: 3.3V @ 150mA LDO). Do not feed power into it.", dict(volts=3.3)),
     "GND": ("gnd", "Ground: the power and signal ground (guide).", {}),
     "SCK": ("sig_in", "SPI clock input. Use 3 to 5 V logic (guide).", {}),
     "MISO": ("sig_out", "SPI data from the board to the microcontroller. Used by the microSD card; the TFT does not use it. It is 3.3 V logic out (guide).", dict(drives_v=3.3)),
     "MOSI": ("sig_in", "SPI data from the microcontroller to the TFT and the microSD card. Use 3 to 5 V logic (guide).", {}),
     "TFTCS": ("sig_in", "TFT chip select. Use 3 to 5 V logic (guide).", {}),
     "RST": ("sig_in", "TFT reset. Pull it low to reset the TFT. An automatic reset chip resets it at power-up (guide).", {}),
     "DC": ("sig_in", "TFT data or command select. Use 3 to 5 V logic (guide).", {}),
     "SDCS": ("sig_in", "microSD card chip select, used only when you read the card. Use 3 to 5 V logic (guide).", {}),
     "LIT": ("sig_in", "Backlight PWM input. It is pulled high by default (backlight on). PWM it, or pull it low to turn the backlight off (guide).", {})},
    [part("level_shifter", "74HC4050 level shifter (Eagle file)", "The 74HC4050 buffer on the board (part number from the Eagle file). The guide says the breakout has a 3/5 V level shifter, and this chip is the level shifter on the signal pins."),
     part("regulator", "3.3 V regulator (Eagle file)", "The MIC5225-3.3 low-dropout regulator (part number from the Eagle file) that makes the 3V pin. The guide gives its output as 3.3 V @ 150 mA."),
     part("reset", "Automatic reset chip (Eagle file)", "The APX803 reset chip (part number from the Eagle file). The guide says it resets the TFT on power-up."),
     part("sd_socket", "microSD card holder", "The microSD socket on the board. It shares the SPI bus, and the card is not included (guide).")],
    {"level_shifter": "U3", "regulator": "U2", "reset": "IC5", "sd_socket": "CN1"}, ["SPI"],
    [dict(pin="Vin", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCK", to=f"{UNO}:D13"), dict(pin="MOSI", to=f"{UNO}:D11"),
     dict(pin="TFTCS", to=f"{UNO}:D10"), dict(pin="RST", to=f"{UNO}:D9"),
     dict(pin="DC", to=f"{UNO}:D8"), dict(pin="LIT", to=f"{UNO}:D6")],
    dict(title="Reset and wake the 0.96 TFT over SPI", fqbn="arduino:avr:uno", libraries=[]), "tft_wake",
    TFT96_SKETCH,
    repo="Adafruit-0.96-160x80-TFT-Display-Breakout-PCB",
    note="The 11-pin header is the only header on the board, and all of its pins are labelled and listed.")


# ================================================================= BSS138 4-channel I2C-safe level shifter
SHIFT4_SKETCH = """
// Scan the I2C bus on the 5 V side of the BSS138 level shifter and print each address that answers.
// Wiring: HV -> 5V, LV -> 3V3, GND -> GND, B1 -> SDA, B2 -> SCL. A 3.3 V I2C device goes on the A side.
// The 10K pull-ups on the board make the bus slower than a TXB0108 or 74LVC245 (product page).

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }
  }
  if (!found) Serial.println("nothing found: check power, the level shifter and SDA/SCL");
  Serial.println();
  delay(3000);
}
"""

simple_board(
    "adafruit-bss138-4ch-level-shifter", BRD / "4-Channel-Level-Shifter-PCB" / "Adafruit FET 4-Channel Shifter.brd",
    ["JP3", "JP4"], "BSS138", "4-channel I2C-safe bi-directional level shifter, BSS138 (Adafruit)", "module",
    "Four bi-directional logic channels with BSS138 MOSFETs and 10K pull-ups, for I2C, serial or slow SPI between a 3.3 V and a 5 V side.",
    [["Channels", "4 bi-directional channels (product page)"], ["Low side", "works down to 1.8 V (product page)"],
     ["High side", "works up to 10 V (product page)"], ["Pull-ups", "10K on each channel (product page)"],
     ["Speed", "slow: the 10K pull-ups limit the speed; the product page suggests a TXB0108 or 74LVC245 for high speed"]],
    ["The 10K pull-ups make the bus slower than a TXB0108 or 74LVC245 level shifter, so use those for fast SPI (product page).",
     "The product page says the board is not good for driving heavy loads, so it is for signal lines only.",
     "The board works for I2C, TTL serial and slow SPI (under 2 MHz) as well as other digital interfaces (product page)."],
    [S("Adafruit product 757: 4-channel I2C-safe Bi-directional Logic Level Converter [BSS138]", "https://www.adafruit.com/product/757",
       "product name, 4 BSS138 channels, 10K pull-ups, 1.8 V low side and 10 V high side, the TXB0108 comparison, the 2 x 6-pin header note"),
     S("Adafruit 4-Channel Level Shifter Eagle file (4-Channel-Level-Shifter-PCB)", GH + "4-Channel-Level-Shifter-PCB",
       "board outline, holes, the two 6-pin headers and their silkscreen labels (GND, A1 to A4, LV on one side; GND, B1 to B4, HV on the other), and the four BSS138 FET positions")],
    {"GND": ("gnd", "Ground: the common ground for both sides.", {}),
     "A4": ("io", "Low-side channel 4. It is the 3.3 V or 1.8 V side of the converter.", {}),
     "A3": ("io", "Low-side channel 3.", {}),
     "A2": ("io", "Low-side channel 2.", {}),
     "A1": ("io", "Low-side channel 1.", {}),
     "LV": ("power", "Low-side reference: connect the lower logic voltage (for example 3.3 V). The product page says the board works down to 1.8 V on the low side and up to 10 V on the high side; LV must be the lower of the two.", dict(accepts=[1.8, 10.0])),
     "GND_2": ("gnd", "Ground: the common ground for both sides.", {}),
     "B4": ("io", "High-side channel 4. Pulled up to HV by 10K (product page).", dict(drives_v="vcc")),
     "B3": ("io", "High-side channel 3. Pulled up to HV by 10K (product page).", dict(drives_v="vcc")),
     "B2": ("io", "High-side channel 2. Pulled up to HV by 10K (product page).", dict(drives_v="vcc")),
     "B1": ("io", "High-side channel 1. Pulled up to HV by 10K (product page).", dict(drives_v="vcc")),
     "HV": ("power", "High-side reference: connect the higher logic voltage (for example 5 V). The product page gives up to 10 V on the high side; HV must be higher than LV.", dict(accepts=[1.8, 10.0]))},
    [part("fet_1", "BSS138 FET, channel 1 (Eagle file Q1)", "One of the four BSS138 MOSFETs. Each one is a bi-directional switch for one signal line (product page: four BSS138 FETs with 10K pull-ups)."),
     part("fet_2", "BSS138 FET, channel 2 (Eagle file Q2)", "One of the four BSS138 MOSFETs (product page)."),
     part("fet_3", "BSS138 FET, channel 3 (Eagle file Q3)", "One of the four BSS138 MOSFETs (product page)."),
     part("fet_4", "BSS138 FET, channel 4 (Eagle file Q4)", "One of the four BSS138 MOSFETs (product page).")],
    {"fet_1": "Q1", "fet_2": "Q2", "fet_3": "Q3", "fet_4": "Q4"}, ["I2C"],
    [dict(pin="LV", to=f"{UNO}:3V3"), dict(pin="HV", to=f"{UNO}:5V"),
     dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="B1", to=f"{UNO}:SDA"), dict(pin="B2", to=f"{UNO}:SCL")],
    dict(title="Scan the I2C bus through the level shifter", fqbn="arduino:avr:uno", libraries=[]), "scan_5v_side",
    SHIFT4_SKETCH,
    repo="4-Channel-Level-Shifter-PCB",
    note="Both 6-pin headers are labelled and fully listed. The 10K pull-up resistors and the four BSS138 FETs are drawn from the Eagle file.")


# ================================================================= Micro-Lipo charger, USB-C version (MCP73831)
MICROLIPO_SKETCH = """
// No firmware: the Micro-Lipo charger is a passive charger, so there is nothing to program.
// This sketch only prints a reminder for the sketch folder and does nothing else.
// Wiring: connect a single LiPo or LiIon cell to the JST battery connector, and a USB-C cable to the USB-C jack.

void setup() {
  Serial.begin(9600);
  Serial.println("Micro-Lipo USB-C charger: no firmware needed. The charger works without a microcontroller.");
}

void loop() {
}
"""

simple_board(
    "adafruit-microlipo-usbc-charger", BRD / "Adafruit-MicroLipo-PCB" / "Adafruit USB C microlipo charger.brd",
    ["JP4"], "MCP73831", "Micro-Lipo charger for LiPoly battery, USB-C jack (Adafruit)", "power",
    "A single-cell LiPo / LiIon charger with a USB-C jack, a JST battery connector and an MCP73831 charge chip.",
    [["Input", "5 V from a USB Type C connector (guide)"], ["Battery", "single Li-ion or LiPo cell, 3.7 to 4.2 V, on a 2-pin JST connector (guide)"],
     ["Charge chip", "MCP73831 (Eagle file)"], ["Data pins", "D+ and D- are on the USB-C version only (guide)"]],
    ["The guide says the data pins D+ and D- are only on the USB-C version. The micro-B charger does not expose them.",
     "The guide says the JST connector takes single 3.7 V / 4.2 V lithium cells, and is not for older 3.6 V / 4.1 V cells."],
    [S("Adafruit product 4410: Micro-Lipo Charger for LiPoly Batt with USB Type C Jack", "https://www.adafruit.com/product/4410",
       "product name and USB Type C jack"),
     S("Adafruit Micro-Lipo and Mini-Lipo battery chargers guide, pinouts (USB-C version)", "https://learn.adafruit.com/adafruit-microlipo-and-minilipo-battery-chargers/pinouts",
       "meaning of the 5V, D+, D-, GND and BAT pins; 5V input via a USB Type C connector; single LiIon/LiPoly 3.7/4.2 V battery on the JST connector"),
     S("Adafruit Micro-Lipo charger Eagle file (Adafruit-MicroLipo-PCB)", GH + "Adafruit-MicroLipo-PCB",
       "board outline, holes, the 5-pin header (5V, D-, D+, GND, BAT) and its silkscreen labels; the MCP73831T charge chip and the USB-C connector positions")],
    {"5V": ("power", "5 V input from the USB Type C connector (guide: 5V input via a USB Type C connector).", dict(accepts=[5.0, 5.0])),
     "DM": ("io", "USB data minus, D-. The guide says it is only on the USB-C version.", {}),
     "DP": ("io", "USB data plus, D+. The guide says it is only on the USB-C version.", {}),
     "GND": ("gnd", "Ground: the common ground for the USB input and the battery (guide: GND pin).", {}),
     "BAT": ("power", "Battery node, VBAT (guide). It takes a single lithium cell of 3.7 to 4.2 V.", dict(accepts=[3.7, 4.2]))},
    [part("charger", "MCP73831 charge chip (Eagle file U1)", "The MCP73831T charge-management chip (part number from the Eagle file) that charges the single cell from the USB input."),
     part("usb_c", "USB Type C connector (Eagle file X2)", "The USB-C jack (USB_C_CUSB31 footprint, from the Eagle file) that takes 5 V input."),
     part("status_leds", "status LEDs (Eagle file LED1, LED2)", "Two status LEDs on the board (Eagle file LED1 and LED2). The guide does not give their colours in the sources used here, so the model does not state them.")],
    {"charger": "U1", "usb_c": "X2", "status_leds": "LED1"}, [],
    None,
    dict(title="No firmware: passive charger", fqbn="arduino:avr:uno", libraries=[]), "no_firmware",
    MICROLIPO_SKETCH,
    repo="Adafruit-MicroLipo-PCB",
    note="The 5-pin header is the only one on the board and it is fully labelled. The battery JST connector is drawn but not listed as a header pin.")

print("adafruit batch 4 written")
