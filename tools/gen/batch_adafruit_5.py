"""Batch: Adafruit LED backpacks, STEMMA QT sensors and a few breakouts (adafruit5 group, batch 5).

Geometry: Adafruit's own Eagle .brd files, read with tools/eagle.py. A header is only used when its silkscreen
labels line up with the pads (eagle.read reports label_match). Every pin text comes from the Adafruit product page
or the learn.adafruit.com guide named in that part's sources. Pads the sources do not describe are drawn but not
listed as pins. Some Eagle files are an earlier board revision than the current product page; each part's
model_notes says so.

    python batch_adafruit_5.py <folder with agents/ downloads: .../scratchpad/agents>
"""
import math
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

AG = Path(sys.argv[1])
GH = "https://github.com/adafruit/"
PRODUCT = "https://www.adafruit.com/product/"
LED_DIR = AG / "adafruit-boards" / "brd" / "Adafruit-LED-Backpacks"
CHIP_DIR = AG / "adafruit"


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


# ----------------------------------------------------------------- geometry
def read_board(path, header_names, rename):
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
            i = rename.get(q["label"], pid_of(q["label"]))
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
    return dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd)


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


def add_board(cid, path, header_names, rename, name, category, summary, interfaces, specs, gotchas, sources,
              pin_spec, parts, parts_at, wiring, code, sketch_name, sketch, file_note, repo, note="",
              colour=(0.02, 0.02, 0.025)):
    g = read_board(path, header_names, rename)
    pins_by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in pin_spec if k not in pins_by_id]
    assert not missing, f"{cid}: pin ids not on the board: {missing} (have {sorted(pins_by_id)})"
    unlisted = [k for k in pins_by_id if k not in pin_spec]
    pins = []
    for pid, (kind, text, ex) in pin_spec.items():
        pins.append(pin(pid, pins_by_id[pid]["label"], kind, text, [], **ex))
    names = {e["name"] for e in g["smd"]}
    for pid, ename in parts_at.items():
        assert ename in names, f"{cid}: part {pid} element {ename} not found"
    assert set(parts_at) == {p["id"] for p in parts}, f"{cid}: parts and anchors differ"
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels and the "
                       f"surface-mount positions come from Adafruit's Eagle file {file_note}. Components are simplified "
                       f"boxes. " + note, g, colour, parts_at, set(pin_spec))
    model = (f"Outline, holes, header pads with silkscreen labels and surface-mount positions are exact, from "
             f"{GH}{repo} ({file_note}). Component bodies are simplified boxes sized to their pads. Pins are only those "
             f"the product page or guide describes; header pads without a described function are drawn but not "
             f"listed ({', '.join(unlisted) if unlisted else 'none'}). " + note)
    d = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
             parts=parts, gotchas=gotchas, model_notes=model, sources=sources,
             code=dict(title=code["title"], fqbn=code["fqbn"], libraries=list(code.get("libraries", []))),
             camera=[18, 36, 34])
    if wiring:
        d["wiring"] = wiring
    emit(cid, build, d, sketch_name, sketch)


# ----------------------------------------------------------------- shared sketches
def scan_sketch(what, expect):
    return f"""
// Scan the I2C bus and print each address that answers. Library-free: only Wire.
// {what}
// {expect}
// Wiring: VIN (or the 3.3 V / 5 V pad the guide names) -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA.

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
  if (!found) Serial.println("nothing found: check power, GND, SDA and SCL");
  Serial.println();
  delay(3000);
}}
"""


SENSOR_WIRING = [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
                 dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")]


LPS_WIRING = [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
              dict(pin="SCK", to=f"{UNO}:SCL"), dict(pin="SDI", to=f"{UNO}:SDA")]


def sensor_code(title):
    return dict(title=title, fqbn="arduino:avr:uno", libraries=[])


# ================================================================= 1. BMP388 (STEMMA QT)
add_board(
    "bmp388", AG / "adafruit" / "brd2" / "bmp388.brd", ["JP1"], {},
    "BMP388 barometric pressure sensor (Adafruit, STEMMA QT)", "sensor",
    "A BMP388 barometric pressure and altitude sensor on a breakout with a 3.3 V regulator, level-shifted pins and STEMMA QT connectors.",
    ["I2C", "SPI"],
    [["Sensor", "BMP388 barometric pressure sensor (product page, guide)"],
     ["Relative accuracy", "8 Pa, about 0.5 m of altitude (product page)"],
     ["Default I2C address", "0x77; 0x76 with the ADDR jumper shorted (guide)"],
     ["Supply", "3 to 5 V in on Vin, 3.3 V regulator output (guide)"],
     ["Interfaces", "I2C or SPI, chosen by the CS and SDO pins (guide)"]],
    ["The default I2C address is 0x77. Short the ADDR jumper on the back to get 0x76 (guide).",
     "Leave CS and SDO disconnected for I2C. The guide says the pins are for SPI only (guide).",
     "The guide says the logic level of the I2C pins follows Vin: use the same voltage as your microcontroller (guide)."],
    [S("Adafruit product 3966: BMP388 - Precision Barometric Pressure and Altimeter [STEMMA QT]", PRODUCT + "3966",
       "product name, 8 Pa relative accuracy, 3.3 V regulator and level shifting, STEMMA QT connectors, the pinout is identical to the older non-QT board"),
     S("Adafruit BMP388/BMP390/BMP3xx learn guide, pinouts", "https://learn.adafruit.com/adafruit-bmp388-bmp390-bmp3xx",
       "meaning of Vin, 3Vo, GND, SCK, SDO, SDA, CS, INT and the ADDR jumper address (0x77 default, 0x76 shorted); logic levels"),
     S("Adafruit BMP388 Eagle file (Adafruit-BMP3xx-PCB, Adafruit BMP388 QT.brd)", GH + "Adafruit-BMP3xx-PCB",
       "board outline, holes, 8-pin header and its silkscreen labels, the IC and regulator positions"),
     S("BMP388 datasheet (Bosch Sensortec)", "https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp388-ds001.pdf",
       "I2C slave address 0x77 (SDO to VDDIO) or 0x76 (SDO to GND)")],
    {"VIN": ("power", "Power in, 3 to 5 V. The guide says to use the same voltage as your microcontroller logic: 5 V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
     "3Vo": ("power", "3.3 V output from the onboard regulator, up to 100 mA (guide). Do not feed power into it.", dict(volts=3.3)),
     "GND": ("gnd", "Ground for power and logic (guide).", {}),
     "SCL": ("sig_in", "I2C clock. The guide calls this pad SCK and says it is also the I2C clock. Level shifted: use the logic level on Vin (guide).", {}),
     "SDO": ("sig_out", "SPI data out. Leave it disconnected for I2C (guide). It is a 3.3 V logic output (guide).", dict(drives_v=3.3)),
     "SDA": ("io", "I2C data. The guide calls this pad SDA and says it is SDI on the original board (guide). Level shifted: use the logic level on Vin.", {}),
     "CS": ("sig_in", "SPI chip select. Drop it low to start an SPI transaction. Leave it disconnected for I2C (guide).", {}),
     "INT": ("sig_out", "Interrupt output. The guide says it is a 3.3 V output that 5 V logic can read, and it is not used by the Adafruit library (guide).", dict(drives_v=3.3))},
    [part("chip", "BMP388 sensor (Eagle file IC1)", "The BMP388 pressure sensor chip (Eagle file IC1). The guide describes its pins; the package is not modelled exactly."),
     part("regulator", "3.3 V regulator (Eagle file U1)", "The AP2112K-3.3 regulator (Eagle file U1). The guide says it makes the 3Vo pin from Vin (3 to 5 V).")],
    {"chip": "IC1", "regulator": "U1"}, SENSOR_WIRING,
    sensor_code("Find the BMP388 on the I2C bus"),
    "find_bmp388", scan_sketch("Expect 0x77 (the default; 0x76 with the ADDR jumper shorted).", "The guide sets the default address to 0x77."),
    "Adafruit BMP388 QT.brd", "Adafruit-BMP3xx-PCB",
    note="The Eagle file is the STEMMA QT revision. The product page says the pinout matches the earlier non-QT board.")


# ================================================================= 2. ADXL343 (STEMMA QT)
add_board(
    "adxl343", AG / "adafruit" / "brd2" / "adxl343.brd", ["JP1"], {},
    "ADXL343 triple-axis accelerometer (Adafruit, STEMMA QT)", "sensor",
    "An ADXL343 three-axis accelerometer (+-2, 4, 8 or 16 g) on a breakout with I2C and SPI, a 3.3 V regulator and STEMMA QT connectors.",
    ["I2C", "SPI"],
    [["Sensor", "ADXL343 3-axis accelerometer (product page)"],
     ["Range", "+-2 g, 4 g, 8 g or 16 g (product page)"],
     ["Chip supply", "2.0 to 3.6 V (product page)"],
     ["Default I2C address", "0x53; 0x1D with SDO/ALT ADDR high (guide)"],
     ["Regulator", "3.3 V output on 3V3, under 100 mA (guide)"]],
    ["The guide says only SCL and SDA are 5 V safe. INT needs level shifting by you on a 5 V board (guide).",
     "Pull SDO/ALT ADDR high and reset to change the I2C address from 0x53 to 0x1D (guide).",
     "CS must stay high for I2C. Pulling it low and resetting puts the board in SPI mode (guide)."],
    [S("Adafruit product 4097: ADXL343 - Triple-Axis Accelerometer [STEMMA QT / Qwiic]", PRODUCT + "4097",
       "product name, +-2/4/8/16 g ranges, STEMMA QT connectors, 3.3 V regulator and logic-level shifting, chip input voltage 2.0 to 3.6 V"),
     S("Adafruit ADXL343 Breakout Learning Guide, pinout", "https://learn.adafruit.com/adxl343-breakout-learning-guide",
       "VIN (3.3 or 5 V by MCU), 3V3 output, GND, SCL, SDA, SDO/ALT ADDR (0x53 or 0x1D), CS (I2C or SPI), INT1/INT2, and the 5 V-safe note"),
     S("Adafruit ADXL343 Eagle file (Adafruit_ADXL343_PCB, Adafruit ADXL343 STEMMA QT.brd)", GH + "Adafruit_ADXL343_PCB",
       "board outline, holes, 6-pin header and its labels (VIN, 3Vo, GND, SCL, SDA, INT), the IC and regulator positions"),
     S("ADXL343 datasheet (Analog Devices Rev. 0, copy at MIT)", "https://fab.cba.mit.edu/classes/863.17/EECS/people/akaspar/w11/ADXL343.pdf",
       "I2C address 0x53 (ALT ADDRESS grounded) or 0x1D (ALT ADDRESS high); supply 2.0 to 3.6 V")],
    {"VIN": ("power", "Input to the 3.3 V regulator. Use 3.3 V on 3.3 V boards (Feathers) or 5 V on 5 V Arduinos (guide). It also sets the logic level of SCL and SDA (guide).", dict(accepts=[3.3, 5.0])),
     "3Vo": ("power", "Output of the 3.3 V regulator, under 100 mA (guide). Do not feed power into it.", dict(volts=3.3)),
     "GND": ("gnd", "Ground for power and logic (guide).", {}),
     "SCL": ("io", "I2C clock. It has an internal pull-up on the board (guide). It is SCK in SPI mode (guide).", {}),
     "SDA": ("io", "I2C data. It has an internal pull-up on the board (guide). It is MOSI in SPI mode (guide).", {}),
     "INT": ("sig_out", "One of the two interrupt outputs (the guide names INT1 and INT2; this header pad is labelled INT). The guide says INT pins need level shifting on a 5 V board.", {})},
    [part("chip", "ADXL343 sensor (Eagle file U1)", "The ADXL343 accelerometer chip (Eagle file U1, 14-pin LGA)."),
     part("regulator", "3.3 V regulator (Eagle file U2)", "The AP2112K-3.3 regulator (Eagle file U2) that makes 3V3 from VIN, as the guide describes.")],
    {"chip": "U1", "regulator": "U2"}, SENSOR_WIRING,
    sensor_code("Find the ADXL343 on the I2C bus"),
    "find_adxl343", scan_sketch("Expect 0x53 (the default; 0x1D when SDO/ALT ADDR is high).", "The guide gives 0x53 as the default address."),
    "Adafruit ADXL343 STEMMA QT.brd", "Adafruit_ADXL343_PCB",
    note="Pins on the header are the ones this breakout labels. The guide's second interrupt pin is not on this header.")


# ================================================================= 3. ADXL375 (STEMMA QT)
add_board(
    "adxl375", AG / "adafruit" / "brd2" / "adxl375.brd", ["JP1"], {},
    "ADXL375 high-g accelerometer (Adafruit, STEMMA QT)", "sensor",
    "An ADXL375 +-200 g three-axis accelerometer on a breakout with I2C and SPI, a 3.3 V regulator and STEMMA QT connectors.",
    ["I2C", "SPI"],
    [["Sensor", "ADXL375 +-200 g three-axis accelerometer (product page)"],
     ["Range", "+-200 g, fixed; cannot be changed (guide)"],
     ["Default I2C address", "0x53 (default) or 0x1D (product page)"],
     ["Chip supply", "2.0 to 3.6 V (guide)"],
     ["Survival", "10,000 g shock (product page)"]],
    ["The range is fixed at +-200 g and cannot be changed. The guide says code written for the ADXL345 or ADXL343 will mostly just work (guide).",
     "CS is tied to 3V by default to select I2C mode (guide).",
     "The guide describes two interrupt pins; this header carries the one labelled INT (guide)."],
    [S("Adafruit product 5374: ADXL375 - High G Accelerometer (+-200g) [STEMMA QT / Qwiic]", PRODUCT + "5374",
       "product name, +-200 g, I2C address 0x53 or 0x1D, 10,000 g shock survival, STEMMA QT connectors"),
     S("Adafruit ADXL375 learn guide, pinouts", "https://learn.adafruit.com/adafruit-adxl375",
       "VIN (5 V or 3 V by MCU), 3Vo output under 100 mA, GND, SCL, SDA, CS tied to 3V for I2C, INT pins, 2.0 to 3.6 V chip supply"),
     S("Adafruit ADXL375 Eagle file (Adafruit_ADXL375_PCB, Adafruit ADXL375.brd)", GH + "Adafruit_ADXL375_PCB",
       "board outline, holes, 6-pin header and its labels (VIN, 3Vo, GND, SCL, SDA, INT)")],
    {"VIN": ("power", "Power in. Use the same voltage as your microcontroller logic: 5 V for an Arduino, 3 V for a Feather (guide).", dict(accepts=[3.0, 5.0])),
     "3Vo": ("power", "3.3 V output of the regulator, up to 100 mA (guide). Do not feed power into it.", dict(volts=3.3)),
     "GND": ("gnd", "Ground for power and logic (guide).", {}),
     "SCL": ("io", "I2C clock, level shifted for 3 to 5 V logic, with a 10K pull-up (guide). It is SPI clock in SPI mode (guide).", {}),
     "SDA": ("io", "I2C data, level shifted for 3 to 5 V logic, with a 10K pull-up (guide). It is MOSI in SPI mode (guide).", {}),
     "INT": ("sig_out", "Interrupt output. The guide describes two interrupt pins that can each be mapped to any interrupt; this header carries the one labelled INT.", {})},
    [part("chip", "ADXL375 sensor (Eagle file U1)", "The accelerometer chip (Eagle file U1). The Eagle file labels this element ADXL343: the board is the same layout as the ADXL343 breakout, so the chip box is generic."),
     part("regulator", "3.3 V regulator (Eagle file U2)", "The AP2112K-3.3 regulator (Eagle file U2) that makes 3Vo from VIN.")],
    {"chip": "U1", "regulator": "U2"}, SENSOR_WIRING,
    sensor_code("Find the ADXL375 on the I2C bus"),
    "find_adxl375", scan_sketch("Expect 0x53 (the default; 0x1D with the address pin high).", "The product page gives 0x53 as the default."),
    "Adafruit ADXL375.brd", "Adafruit_ADXL375_PCB",
    note="The Eagle file's chip element is named ADXL343 (the board is a copy of the ADXL343 layout). The header and outline are the ADXL375 board's own file.")


# ================================================================= 4. LTR390 UV sensor (STEMMA QT)
add_board(
    "ltr390", CHIP_DIR / "brd" / "ltr390.brd", ["JP1"], {},
    "LTR390 UV and ambient light sensor (Adafruit, STEMMA QT)", "sensor",
    "An LTR390 UVA and ambient light sensor on a STEMMA QT breakout with a 3.3 V regulator and level-shifted I2C.",
    ["I2C"],
    [["Sensor", "LTR390 ambient light and UVA sensor (product page)"],
     ["Spectral peak", "UVA, 300 to 350 nm (product page)"],
     ["Default I2C address", "0x53 (guide)"],
     ["Supply", "3 to 5 V on VIN, 3.3 V regulator output on 3Vo (guide)"],
     ["Interface", "I2C with a 10K pull-up on each line (guide)"]],
    ["The LTR390 gives UVA and ambient light readings, not a UV index: the Si1145 is the part that gives an approximate UV index (product page).",
     "The default I2C address is 0x53 (guide). A scan should show it.",
     "The INT pin pulls low when new data or a threshold event is ready. The guide points to the datasheet for how to set it up (guide)."],
    [S("Adafruit product 4831: Adafruit LTR390 UV Light Sensor - STEMMA QT / Qwiic", PRODUCT + "4831",
       "product name, UVA and ambient light sensing, 300 to 350 nm peak, STEMMA QT form factor, 5 V compatibility note"),
     S("Adafruit LTR390 UV Sensor learn guide, pinouts", "https://learn.adafruit.com/adafruit-ltr390-uv-sensor",
       "VIN (3 to 5 V), 3Vo output, GND, SCL and SDA (10K pull-ups), INT, and the default address 0x53"),
     S("Adafruit LTR390 Eagle file (Adafruit-LTR390-PCB, Adafruit_LTR390.brd)", GH + "Adafruit-LTR390-PCB",
       "board outline, holes, 6-pin header and its labels (VIN, 3Vo, GND, SCL, SDA, INT), the IC and regulator positions"),
     S("LTR-390UV-01 datasheet (Lite-On, copy at LCSC)", "https://atta.szlcsc.com/upload/public/pdf/source/20201105/C492374_F0AC27CF6A86145264A4B61A7E3DC40A.pdf",
       "7-bit I2C slave address 0x53")],
    {"VIN": ("power", "Power in, 3 to 5 V. Use the same voltage as your microcontroller logic (guide).", dict(accepts=[3.0, 5.0])),
     "3Vo": ("power", "3.3 V output of the regulator, up to 100 mA (guide). Do not feed power into it.", dict(volts=3.3)),
     "GND": ("gnd", "Ground for power and logic (guide).", {}),
     "SCL": ("io", "I2C clock, level shifted, with a 10K pull-up (guide).", {}),
     "SDA": ("io", "I2C data, level shifted, with a 10K pull-up (guide).", {}),
     "INT": ("sig_out", "Primary interrupt pin. The sensor pulls it low when its conditions are met, such as new data (guide). The guide gives no logic level, so check the datasheet before using it on a 5 V board.", {})},
    [part("chip", "LTR390 sensor (Eagle file X1)", "The LTR390 light sensor chip (Eagle file X1)."),
     part("regulator", "3.3 V regulator (Eagle file U2)", "The AP2112K-3.3 regulator (Eagle file U2) that makes 3Vo from VIN.")],
    {"chip": "X1", "regulator": "U2"}, SENSOR_WIRING,
    sensor_code("Find the LTR390 on the I2C bus"),
    "find_ltr390", scan_sketch("Expect 0x53, the default address on the LTR390.", "The guide shows 0x53 in its I2C scan."),
    "Adafruit_LTR390.brd", "Adafruit-LTR390-PCB",
    note="The product page says the board uses the STEMMA QT form factor; the Eagle file is the QT board.")


# ================================================================= 5. TMP117 (STEMMA QT)
add_board(
    "tmp117", CHIP_DIR / "brd" / "tmp117.brd", ["JP1"], {},
    "TMP117 high-accuracy temperature sensor (Adafruit, STEMMA QT)", "sensor",
    "A TMP117 I2C temperature sensor, accurate to 0.1 C in its best range, on a STEMMA QT breakout.",
    ["I2C"],
    [["Sensor", "TMP117 (not N or M variant), 16-bit resolution (product page)"],
     ["Accuracy", "+-0.1 C maximum from -20 to 50 C; +-0.3 C maximum from -55 to 150 C (product page)"],
     ["Default I2C address", "0x48; 0x49 with the ADDR jumper bridged (guide)"],
     ["Supply", "power from VIN, same voltage as the microcontroller logic (guide)"]],
    ["The product page says this is the TMP117 variant without the N or M suffix. The accuracy figures are for that variant only.",
     "The default I2C address is 0x48. Bridge the solder jumper on the back, or pull ADDR high, for 0x49 (guide).",
     "The INT pin is the primary interrupt output: it goes low for new data or a temperature alert (guide)."],
    [S("Adafruit product 4821: Adafruit TMP117 High Accuracy I2C Temperature Sensor [STEMMA QT / Qwiic]", PRODUCT + "4821",
       "product name, TMP117 variant, +-0.1 C accuracy figures, STEMMA QT form factor"),
     S("Adafruit TMP117 High Accuracy I2C Temperature Monitor learn guide, pinouts", "https://learn.adafruit.com/adafruit-tmp117-high-accuracy-i2c-temperature-monitor/pinouts",
       "VCC (named VCC in the guide; VIN on the board), GND, SCL and SDA with 10K pull-ups, INT, and the ADDR jumper (0x48 to 0x49)"),
     S("Adafruit TMP117 Eagle file (Adafruit-TMP117-PCB, Adafruit_TMP117.brd)", GH + "Adafruit-TMP117-PCB",
       "board outline, holes, 6-pin header and its labels (VIN, GND, SCL, SDA, INT, ADDR) and the sensor position")],
    {"VIN": ("power", "Power in. The guide names this pad VCC; the board file labels it VIN. Use the same voltage as your microcontroller logic: 5 V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
     "GND": ("gnd", "Ground for power and logic (guide).", {}),
     "SCL": ("io", "I2C clock, level shifted, with a 10K pull-up (guide).", {}),
     "SDA": ("io", "I2C data, level shifted, with a 10K pull-up (guide).", {}),
     "INT": ("sig_out", "Primary interrupt output. It pulls low when new data is ready or a temperature alert trips (guide).", {}),
     "ADDR": ("strap", "I2C address pin. Pulling it high, or bridging the solder jumper on the back, changes the address from 0x48 to 0x49 (guide).", {})},
    [part("chip", "TMP117 sensor (Eagle file X1)", "The TMP117 temperature sensor chip (Eagle file X1, WSON-6 package).")],
    {"chip": "X1"}, SENSOR_WIRING,
    sensor_code("Find the TMP117 on the I2C bus"),
    "find_tmp117", scan_sketch("Expect 0x48, the default address (0x49 with the ADDR jumper bridged).", "The guide gives 0x48 as the default."),
    "Adafruit_TMP117.brd", "Adafruit-TMP117-PCB",
    note="The product page shows the QT board. The Eagle file is the same board family (STEMMA QT connectors on the outline).")


# ================================================================= 6. LPS22 pressure sensor (STEMMA QT)
LPS_PINS = {
    "VIN": ("power", "Power in, 3 to 5 V. The guide says to use the same voltage as your microcontroller: 5 V for an Arduino, 3.3 V for a Feather (guide).", dict(accepts=[3.0, 5.0])),
    "3Vo": ("power", "3.3 V output from the regulator, up to 100 mA (guide). Do not feed power into it.", dict(volts=3.3)),
    "GND": ("gnd", "Ground for power and logic (guide).", {}),
    "SCK": ("io", "I2C clock. The guide calls this SCK and says it is also the SPI clock. Level shifted, with a 10K pull-up (guide).", {}),
    "SDO": ("strap", "I2C address pin (SDO on the board; it is also SPI data out). Pulling it low to GND changes the I2C address from 0x5D to 0x5C (guide).", {}),
    "SDI": ("io", "I2C data. The guide calls this SDI, the SPI data-in pin, and says it is level shifted with a 10K pull-up (guide).", {}),
    "CS": ("sig_in", "SPI chip select. The guide describes it for SPI use; drop it low to start an SPI transaction (guide).", {}),
    "INT": ("sig_out", "Interrupt output. The guide says its voltage level is the same as Vcc (guide).", dict(drives_v="vcc")),
}
LPS_GOTCHAS = ["The default I2C address is 0x5D. Connecting SDO to GND gives 0x5C (guide).",
               "Vin decides the regulated 3.3 V for the sensor, and the logic level follows the supply you give it (guide).",
               "The guide covers both the LPS25 and the LPS22; the pinout is the same on both."]
LPS_SOURCES = lambda prod, title, extra: [
    S(f"Adafruit product {prod}: {title}", PRODUCT + prod, "product name, sensor part number, STEMMA QT form factor"),
    S("Adafruit LPS25 and LPS22 Barometric Pressure and Temperature Sensors learn guide, pinouts",
      "https://learn.adafruit.com/adafruit-lps25-pressure-sensor",
      "Vin, 3Vo, GND, SCK, SDO (I2C address 0x5D or 0x5C), SDI, CS (SPI), INT and its level, 10K pull-ups"),
    S("Adafruit LPS2X Eagle file (Adafruit-LPS2X-PCB, " + extra + ")", GH + "Adafruit-LPS2X-PCB",
      "board outline, holes, 8-pin header and its labels, the sensor and regulator positions")]

add_board(
    "lps22", CHIP_DIR / "brd2" / "lps22.brd", ["JP3"], {},
    "LPS22 pressure and temperature sensor (Adafruit, STEMMA QT)", "sensor",
    "An LPS22HB barometric pressure and temperature sensor on a STEMMA QT breakout with a 3.3 V regulator.",
    ["I2C", "SPI"],
    [["Sensor", "LPS22HB barometric pressure and temperature (product page)"],
     ["Default I2C address", "0x5D; 0x5C with SDO pulled to GND (guide)"],
     ["Supply", "3 to 5 V on Vin, 3.3 V regulator output on 3Vo (guide)"],
     ["Interfaces", "I2C, or SPI with CS (guide)"]],
    LPS_GOTCHAS,
    LPS_SOURCES("4633", "Adafruit LPS22 Pressure Sensor - STEMMA QT / Qwiic [LPS22HB]", "Adafruit-LPS22-Rev-A.brd"),
    LPS_PINS,
    [part("chip", "LPS22HB sensor (Eagle file U$2)", "The LPS22HB pressure sensor chip (Eagle file U$2, HLGA-10 package)."),
     part("regulator", "3.3 V regulator (Eagle file U2)", "The AP2112K-3.3 regulator (Eagle file U2) that makes 3Vo from Vin.")],
    {"chip": "U$2", "regulator": "U2"}, LPS_WIRING,
    sensor_code("Find the LPS22 on the I2C bus"),
    "find_lps22", scan_sketch("Expect 0x5D (the default; 0x5C with SDO pulled low).", "The guide gives 0x5D as the default."),
    "Adafruit-LPS22-Rev-A.brd", "Adafruit-LPS2X-PCB",
    note="The Eagle file is the QT revision of the LPS22 board. The guide's pinout is shared with the LPS25.")


# ================================================================= 7. LPS25 pressure sensor (STEMMA QT)
add_board(
    "lps25", CHIP_DIR / "brd2" / "lps25.brd", ["JP3"], {},
    "LPS25 pressure and temperature sensor (Adafruit, STEMMA QT)", "sensor",
    "An LPS25HB barometric pressure and temperature sensor on a STEMMA QT breakout with a 3.3 V regulator.",
    ["I2C", "SPI"],
    [["Sensor", "LPS25HB barometric pressure and temperature (product page)"],
     ["Default I2C address", "0x5D; 0x5C with SDO pulled to GND (guide)"],
     ["Supply", "3 to 5 V on Vin, 3.3 V regulator output on 3Vo (guide)"],
     ["Interfaces", "I2C, or SPI with CS (guide)"]],
    LPS_GOTCHAS,
    LPS_SOURCES("4530", "Adafruit LPS25 Pressure Sensor - STEMMA QT / Qwiic [LPS25HB]", "Adafruit-LPS25-Rev-A.brd")
    + [S("LPS25HB datasheet (STMicroelectronics)", "https://www.st.com/resource/en/datasheet/lps25hb.pdf",
        "slave address 0x5C (SA0 low) or 0x5D (SA0 high)")],
    LPS_PINS,
    [part("chip", "LPS25HB sensor (Eagle file U$2)", "The LPS25HB pressure sensor chip (Eagle file U$2, HLGA-10 package)."),
     part("regulator", "3.3 V regulator (Eagle file U2)", "The AP2112K-3.3 regulator (Eagle file U2) that makes 3Vo from Vin.")],
    {"chip": "U$2", "regulator": "U2"}, LPS_WIRING,
    sensor_code("Find the LPS25 on the I2C bus"),
    "find_lps25", scan_sketch("Expect 0x5D (the default; 0x5C with SDO pulled low).", "The guide gives 0x5D as the default."),
    "Adafruit-LPS25-Rev-A.brd", "Adafruit-LPS2X-PCB",
    note="The Eagle file is the QT revision of the LPS25 board. The guide's pinout is shared with the LPS22.")


# ================================================================= 8. TPL5110 power timer
TPL_SKETCH = """
// Do a short job, then tell the TPL5110 you are finished so it cuts power to your project.
// Wiring: VDD -> 5V, GND -> GND, Done -> D3. The DRV pin is the switched supply for your project (not wired here).
// The guide: "when the DONE pin goes from low to high, that will turn off the TPL's power transistor."

const int DONE_PIN = 3;

void setup() {
  pinMode(DONE_PIN, OUTPUT);
  digitalWrite(DONE_PIN, LOW);
  Serial.begin(9600);
  Serial.println("Working for 5 seconds before telling the TPL5110 to switch off...");
  delay(5000);
  Serial.println("Done: sending DONE high.");
  digitalWrite(DONE_PIN, HIGH);
}

void loop() {
  // Stay high, so the TPL5110 sees the DONE edge and keeps power off until its next cycle.
  digitalWrite(DONE_PIN, HIGH);
  delay(1000);
}
"""

add_board(
    "tpl5110", CHIP_DIR / "brd2" / "tpl5110.brd", ["JP1"], {},
    "TPL5110 low power timer breakout (Adafruit)", "power",
    "A TPL5110 timer breakout that switches power to your project on a set delay, and cuts it again when your project says DONE.",
    ["digital"],
    [["Chip", "TPL5110 nano-power timer (Eagle file U2)"],
     ["Supply", "3 to 5 V on VDD (guide). Do not use 9 V (guide)."],
     ["Delay", "set by a resistor from Delay to GND; the on-board trimpot is 200 kOhm (guide, Eagle file)"],
     ["Switch", "on-board push-button to start it (guide)"]],
    ["Do not give it 9 V. Use 3 to 5 V only (guide).",
     "The Delay pin reads its resistor only once, at power-up. Set the delay first, then power the board (guide).",
     "If DONE never goes high, the TPL5110 resets the board with a short ENABLE toggle at the timeout (guide)."],
    [S("Adafruit product 3435: Adafruit TPL5110 Low Power Timer Breakout", PRODUCT + "3435",
       "product name and the breakout's purpose"),
     S("Adafruit TPL5110 Power Timer Breakout learn guide, pinouts", "https://learn.adafruit.com/adafruit-tpl5110-power-timer-breakout",
       "VDD (3 to 5 V), GND, Delay (resistance not voltage), DRV (follows VDD when active), Done (lightly pulled down), the push-button, and the delay notes"),
     S("Adafruit TPL5110 Power Timer Breakout Eagle file (Adafruit-TPL5110-Power-Timer-Breakout-PCB, Adafruit TPL5110.brd)",
       GH + "Adafruit-TPL5110-Power-Timer-Breakout-PCB", "board outline, holes, 5-pin header and its labels, the chip, the power transistor and the switch positions")],
    {"VDD": ("power", "Power input for both the TPL5110 and the device you control. Must be 3 to 5 V (guide).", dict(accepts=[3.0, 5.0])),
     "GND": ("gnd", "Shared ground for power and signal (guide).", {}),
     "Delay": ("analog", "Delay setting. Connect a resistor from here to GND, not a voltage (guide). The guide says the resistance, not a voltage, sets the time.", {}),
     "DRV": ("sig_out", "Drive output. It takes the same voltage as VDD when the timer fires (guide).", dict(drives_v="vcc")),
     "Done": ("sig_in", "Signal from your project. Take it from low to high when you are finished, and the TPL5110 cuts power (guide). It is lightly pulled down (guide).", {})},
    [part("chip", "TPL5110 timer (Eagle file U2)", "The TPL5110 timer chip (Eagle file U2, SOT-23-6)."),
     part("power_fet", "power switch transistor (Eagle file Q1, DMG3415)", "The power transistor that switches the DRV output (Eagle file Q1, DMG3415)."),
     part("button", "push-button (Eagle file SW1)", "The on-board push-button that starts the timer (guide: 'we have a pushbutton on board').")],
    {"chip": "U2", "power_fet": "Q1", "button": "SW1"},
    [dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="Done", to=f"{UNO}:D3")],
    dict(title="Finish and tell the TPL5110 to cut power", fqbn="arduino:avr:uno", libraries=[]), "tpl_done",
    TPL_SKETCH,
    "Adafruit TPL5110.brd", "Adafruit-TPL5110-Power-Timer-Breakout-PCB",
    note="The trimpot (Eagle file VR1) is drawn but not a listed part: the guide says it is the delay control and can be replaced by a resistor.")


# ================================================================= 9. VEML6070 UV sensor
add_board(
    "veml6070", CHIP_DIR / "brd2" / "veml6070.brd", ["JP1"], {"G": "GND"},
    "VEML6070 UV index sensor (Adafruit)", "sensor",
    "A VEML6070 UV sensor breakout with an I2C interface and an alert (ACK) output.",
    ["I2C"],
    [["Sensor", "VEML6070 UV index sensor (product page, guide)"],
     ["Supply", "3 to 5 V on Vin (guide)"],
     ["Interface", "I2C with 10K pull-ups (guide)"],
     ["Alert", "ACK output, interrupt/alert on a high or low UV level (guide)"]],
    ["The ACK pin is an interrupt/alert output. Its logic level is the same as the Vin you supply (guide).",
     "The board has 10K pull-ups on SCL and SDA (guide), so you do not need to add your own.",
     "The board labels ground G; the guide calls it GND. Both are ground."],
    [S("Adafruit product 2899: Adafruit VEML6070 UV Index Sensor Breakout", PRODUCT + "2899",
       "product name and the UV index sensor purpose"),
     S("Adafruit VEML6070 UV Light Sensor Breakout learn guide, pinouts", "https://learn.adafruit.com/adafruit-veml6070-uv-light-sensor-breakout",
       "Vin (3 to 5 V), GND, SCL and SDA with 10K pull-ups (3 V or 5 V logic), ACK as the alert output at the Vin level"),
     S("Adafruit VEML6070 Eagle file (Adafruit-VEML6070-PCB, Adafruit VEML6070.brd)", GH + "Adafruit-VEML6070-PCB",
       "board outline, holes, 5-pin header and its labels (VIN, G, SCL, SDA, ACK), the sensor and resistor positions")],
    {"VIN": ("power", "Power in, 3 to 5 V (guide). Use the same voltage as your microcontroller logic.", dict(accepts=[3.0, 5.0])),
     "GND": ("gnd", "Ground for power and logic. The board labels this pad G; the guide calls it GND.", {}),
     "SCL": ("io", "I2C clock, usable with 3 V or 5 V logic, with a 10K pull-up (guide).", {}),
     "SDA": ("io", "I2C data, usable with 3 V or 5 V logic, with a 10K pull-up (guide).", {}),
     "ACK": ("sig_out", "Interrupt/alert output. You can set it to warn on a high or low UV level. Its logic level is the same as the Vin you supply (guide).", dict(drives_v="vcc"))},
    [part("chip", "VEML6070 sensor (Eagle file U1)", "The VEML6070 UV sensor chip (Eagle file U1).")],
    {"chip": "U1"}, [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
                     dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")],
    sensor_code("Scan for the VEML6070 on the I2C bus"),
    "scan_veml6070", scan_sketch("Lists any device that answers on the bus. The guide does not give the address in the text used here.", "Compare with the datasheet before trusting an address."),
    "Adafruit VEML6070.brd", "Adafruit-VEML6070-PCB",
    note="Header pins are the ones the guide describes. The product page and guide both say the sensor uses 3 to 5 V.")


# ================================================================= 10. MS8607 (PHT sensor, STEMMA QT)
add_board(
    "ms8607", CHIP_DIR / "brd" / "ms8607.brd", ["JP2"], {},
    "MS8607 pressure, humidity and temperature sensor (Adafruit, STEMMA QT)", "sensor",
    "An MS8607 pressure, humidity and temperature (PHT) sensor on a STEMMA QT breakout with a 3.3 V regulator and level-shifted I2C.",
    ["I2C"],
    [["Sensor", "MS8607 pressure, humidity and temperature (product page, guide)"],
     ["Supply", "3 to 5 V on Vin, 3.3 V output on 3Vo, under 100 mA (guide)"],
     ["Interface", "I2C with 10K pull-ups on SCL and SDA (guide)"]],
    ["The 3Vo pad is the regulator output: do not feed power into it (guide).",
     "The guide says the I2C pins are level shifted: use the Vin voltage that matches your microcontroller logic (guide).",
     "All three measurements come from one chip (product page), so you read pressure, humidity and temperature over the same bus."],
    [S("Adafruit product 4716: Adafruit MS8607 Pressure Humidity Temperature PHT Sensor [STEMMA QT / Qwiic]", PRODUCT + "4716",
       "product name, pressure, humidity and temperature measurements, STEMMA QT connectors"),
     S("Adafruit TE MS8607 PHT Sensor learn guide, pinouts", "https://learn.adafruit.com/adafruit-te-ms8607-pht-sensor",
       "VIN (3 to 5 V, regulator), 3Vo output, GND, SCL and SDA with 10K pull-ups"),
     S("Adafruit MS8607 Eagle file (Adafruit-MS8607-PCB, Adafruit MS8607.brd)", GH + "Adafruit-MS8607-PCB",
       "board outline, holes, 5-pin header and its labels (VIN, 3Vo, GND, SCL, SDA), the sensor, regulator and STEMMA QT connector positions")],
    {"VIN": ("power", "Power in, 3 to 5 V. Use the same voltage as your microcontroller logic: 5 V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
     "3Vo": ("power", "3.3 V output from the regulator, up to 100 mA (guide). Do not feed power into it.", dict(volts=3.3)),
     "GND": ("gnd", "Ground for power and logic (guide).", {}),
     "SCL": ("io", "I2C clock, level shifted, with a 10K pull-up (guide).", {}),
     "SDA": ("io", "I2C data, level shifted, with a 10K pull-up (guide).", {})},
    [part("chip", "MS8607 sensor (Eagle file X1)", "The MS8607 pressure, humidity and temperature chip (Eagle file X1)."),
     part("regulator", "3.3 V regulator (Eagle file U2)", "The AP2112K-3.3 regulator (Eagle file U2) that makes 3Vo from Vin.")],
    {"chip": "X1", "regulator": "U2"}, SENSOR_WIRING,
    sensor_code("Find the MS8607 on the I2C bus"),
    "find_ms8607", scan_sketch("Lists the devices on the bus. The guide's text used here does not give the address.", "Check the datasheet for the address; do not guess."),
    "Adafruit MS8607.brd", "Adafruit-MS8607-PCB",
    note="The Eagle file's header is the QT board's 5-pin header; the QT connectors are drawn as the QT shape.")


# ================================================================= 11. DS1307 RTC
add_board(
    "ds1307", CHIP_DIR / "final" / "ds1307.brd", ["JP2"], {},
    "DS1307 real time clock breakout (Adafruit)", "module",
    "A DS1307 battery-backed real time clock on a small breakout with a CR1220 coin cell holder, on I2C.",
    ["I2C"],
    [["Chip", "DS1307 real time clock (product page)"],
     ["Supply", "5 V to the RTC chip; runs on the coin cell when there is no 5 V (guide)"],
     ["Default I2C address", "0x68 (product page)"],
     ["Battery", "CR1220 coin cell, not included (product page)"],
     ["Accuracy", "may lose or gain up to 2 seconds a day (product page)"]],
    ["The DS1307 needs 5 V to work, although it works with 3.3 V logic (product page).",
     "The coin cell is not included. Buy a CR1220 (product page).",
     "It is a simple RTC, not a precise one: the product page says it can gain or lose up to 2 seconds a day, and suggests the DS3231 for better accuracy."],
    [S("Adafruit product 3296: Adafruit DS1307 Real Time Clock Assembled Breakout Board", PRODUCT + "3296",
       "product name, 5 V power, 0x68 address, CR1220 battery not included, accuracy note, dimensions"),
     S("DS1307 Real Time Clock Breakout Board Kit learn guide, wiring", "https://learn.adafruit.com/ds1307-real-time-clock-breakout-board-kit",
       "the five pins 5V, GND, SCL, SDA, SQW and what each does; SQW is optional"),
     S("DS1307 breakout Eagle file (DS1307-breakout-board, DS1307 Rev B.brd)", GH + "DS1307-breakout-board",
       "board outline, holes, 5-pin header and its labels (5V, GND, SDA, SCL, SQW), the RTC chip and coin cell holder positions")],
    {"5V": ("power", "5 V supply to the RTC chip. Without it the chip sleeps on the coin cell (guide).", dict(accepts=[5.0, 5.0])),
     "GND": ("gnd", "Ground (guide).", {}),
     "SCL": ("sig_in", "I2C clock (guide). The guide gives A5 on an Uno.", {}),
     "SDA": ("io", "I2C data (guide). The guide gives A4 on an Uno.", {}),
     "SQW": ("sig_out", "Optional square-wave output. It only works if you configure it (guide).", {})},
    [part("chip", "DS1307 real time clock (Eagle file U1)", "The DS1307 real time clock chip (Eagle file U1, SOIC-8)."),
     part("coin_cell", "CR1220 coin cell holder (Eagle file B1)", "The CR1220 coin cell position (Eagle file B1). The cell is not included (product page).")],
    {"chip": "U1", "coin_cell": "B1"},
    [dict(pin="5V", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")],
    sensor_code("Find the DS1307 on the I2C bus"),
    "find_ds1307", scan_sketch("Expect 0x68, the DS1307's address (product page).", "The product page gives 0x68."),
    "DS1307 Rev B.brd", "DS1307-breakout-board",
    note="The Eagle file is the board the product page describes (the pinout is the same).")


# ================================================================= 12. DRV8871 motor driver
DRV_SKETCH = """
// Run a brushed DC motor forward and back with PWM on the DRV8871 inputs. Library-free.
// Wiring: IN1 -> D9, IN2 -> D10, GND -> GND. The motor supply goes to VM and the motor to OUT (not the Uno).
// The guide: the motor power must be 6.5 to 45 V; do not connect an external supply to the Arduino.

const int IN1 = 9;
const int IN2 = 10;

void forward(int speed) {
  digitalWrite(IN2, LOW);
  analogWrite(IN1, speed);
}

void reverse(int speed) {
  digitalWrite(IN1, LOW);
  analogWrite(IN2, speed);
}

void coast() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
}

void setup() {
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  coast();
}

void loop() {
  for (int s = 0; s <= 255; s += 5) { forward(s); delay(30); }
  coast();
  delay(500);
  for (int s = 0; s <= 255; s += 5) { reverse(s); delay(30); }
  coast();
  delay(500);
}
"""

add_board(
    "drv8871", CHIP_DIR / "final" / "drv8871.brd", ["JP2"], {},
    "DRV8871 brushed DC motor driver breakout (Adafruit)", "output",
    "A DRV8871 single brushed DC motor driver with PWM inputs, a resistor-set current limit and screw terminals for the motor and supply.",
    ["PWM", "digital direction"],
    [["Motor supply", "6.5 to 45 V on VM (product page, guide)"],
     ["Logic inputs", "up to 5.5 V on IN1 and IN2 (product page)"],
     ["Peak current", "3.6 A (product page)"],
     ["Current limit", "about 2 A with the default 30 kOhm Rlim (product page)"],
     ["PWM", "inputs take PWM up to 200 kHz (guide)"]],
    ["Do not connect an external motor supply to the Arduino. The guide warns that doing so sends the supply voltage into the board (guide).",
     "The default 30 kOhm Rlim sets a limit of about 2 A. Change the resistor to change the limit (product page).",
     "The VM pad is the motor supply, not the logic supply. You do not need a separate logic supply (guide)."],
    [S("Adafruit product 3190: Adafruit DRV8871 DC Motor Driver Breakout Board - 3.6A Max", PRODUCT + "3190",
       "product name, 6.5 to 45 V motor voltage, 5.5 V logic, 3.6 A peak, Rlim default 30 kOhm (about 2 A)"),
     S("Adafruit DRV8871 Brushed DC Motor Driver Breakout learn guide, pinouts", "https://learn.adafruit.com/adafruit-drv8871-brushed-dc-motor-driver-breakout",
       "motor power pins (VM, 6.5 to 45 V, the VIN danger note), IN1 and IN2 (5.5 V logic, PWM up to 200 kHz), OUT, and the basic sketch that drives IN1 and IN2"),
     S("Adafruit DRV8871 Eagle file (Adafruit-DRV8871-Breakout-PCB, Adafruit DRV8871.brd)", GH + "Adafruit-DRV8871-Breakout-PCB",
       "board outline, holes, 4-pin header and its labels (GND, VM, IN1, IN2), the R1 current-limit resistor and the bulk and decoupling capacitor positions")],
    {"VM": ("power", "Motor supply, 6.5 to 45 V (product page). It is not the logic supply: the guide says the chip does not need a separate logic supply.", dict(accepts=[6.5, 45.0])),
     "GND": ("gnd", "Ground (guide).", {}),
     "IN1": ("sig_in", "Input for OUT1. Logic level up to 5.5 V; PWM it for speed (product page, guide).", {}),
     "IN2": ("sig_in", "Input for OUT2. Logic level up to 5.5 V; PWM it for speed (product page, guide).", {})},
    [part("bulk_cap", "bulk capacitor (Eagle file C2, 22 uF)", "The 22 uF bulk capacitor on the motor supply (Eagle file C2)."),
     part("decoupling_cap", "decoupling capacitor (Eagle file C1, 0.1 uF)", "The 0.1 uF capacitor (Eagle file C1).")],
    {"bulk_cap": "C2", "decoupling_cap": "C1"},
    [dict(pin="IN1", to=f"{UNO}:D9"), dict(pin="IN2", to=f"{UNO}:D10"), dict(pin="GND", to=f"{UNO}:GND_1")],
    dict(title="Motor forward and back with PWM", fqbn="arduino:avr:uno", libraries=[]), "motor_pwm",
    DRV_SKETCH,
    "Adafruit DRV8871.brd", "Adafruit-DRV8871-Breakout-PCB",
    note="The DRV8871 chip itself is not a separate element in this Eagle file, so only the two capacitors are listed as parts. The screw terminals and the Rlim resistor are drawn as pads.")


# ================================================================= 13. VL53L4CD time of flight (STEMMA QT)
add_board(
    "vl53l4cd", CHIP_DIR / "brd" / "vl53l4cd.brd", ["JP2"], {},
    "VL53L4CD time-of-flight distance sensor (Adafruit, STEMMA QT)", "sensor",
    "A VL53L4CD time-of-flight distance sensor on a STEMMA QT breakout, with an XSHUT shutdown pin and a GPIO interrupt output.",
    ["I2C"],
    [["Sensor", "VL53L4CD time-of-flight distance sensor (product page)"],
     ["Range", "about 1 to 1300 mm (product page)"],
     ["Default I2C address", "0x29 (datasheet: 0x52 with the write bit)"],
     ["Supply", "3 V or 5 V on VIN, matched to your logic (guide)"],
     ["GPIO", "interrupt output at 2.8 V logic level (guide)"]],
    ["The guide says to remove the protective tape from the sensor window before you use it (guide, Removing the Protective Tape).",
     "The GPIO pin is 2.8 V logic. It can be read by 3.3 V and 5 V microcontrollers (guide).",
     "The I2C default address is 0x29 (datasheet: 0x52 with the write bit). The XSHUT pin is active low: pull it low to shut the sensor down (guide)."],
    [S("Adafruit product 5396: Adafruit VL53L4CD Time of Flight Distance Sensor - ~1 to 1300mm [STEMMA QT / Qwiic]", PRODUCT + "5396",
       "product name, distance range about 1 to 1300 mm, STEMMA QT form factor"),
     S("Adafruit VL53L4CD Time of Flight Distance Sensor learn guide, pinouts", "https://learn.adafruit.com/adafruit-vl53l4cd-time-of-flight-distance-sensor",
       "VIN (match the logic level), GND, SCL and SDA with 10K pull-ups, GPIO (2.8 V interrupt output), XSHUT (active low, level shifted), default address 0x29, protective tape"),
     S("Adafruit VL53L4CD Eagle file (Adafruit-VL53L4CD-PCB, Adafruit VL53L4CD.brd)", GH + "Adafruit-VL53L4CD-PCB",
       "board outline, holes, 6-pin header and its labels (VIN, GND, SCL, SDA, GPIO, XSHUT), the regulator positions"),
     S("VL53L4CD datasheet (STMicroelectronics)", "https://www.st.com/resource/en/datasheet/vl53l4cd.pdf",
       "default I2C device address 0x52 with the write bit (0x29 without it)")],
    {"VIN": ("power", "Power in. Use the same voltage as your microcontroller logic: 3 V for a 3 V board, 5 V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
     "GND": ("gnd", "Ground for power and logic (guide).", {}),
     "SCL": ("io", "I2C clock, with a 10K pull-up (guide).", {}),
     "SDA": ("io", "I2C data, with a 10K pull-up (guide).", {}),
     "GPIO": ("sig_out", "Interrupt output. The guide gives its logic level as 2.8 V; 3.3 V and 5 V microcontrollers can read it (guide).", dict(drives_v=2.8)),
     "XSHUT": ("sig_in", "Shutdown pin, active low. It is level shifted, so 3 V or 5 V logic works (guide).", {})},
    [part("chip", "VL53L4CD sensor (Eagle file U1)", "The distance sensor chip (Eagle file U1). The Eagle file labels this element VL53L0X: the board is a copy of the VL53L0X layout, so the chip box is generic."),
     part("regulator", "2.8 V regulator (Eagle file U3, LP5907-2.8)", "The LP5907-2.8 regulator (Eagle file U3) that makes the sensor's supply.")],
    {"chip": "U1", "regulator": "U3"}, SENSOR_WIRING,
    sensor_code("Find the VL53L4CD on the I2C bus"),
    "find_vl53l4cd", scan_sketch("Expect 0x29, the default address (guide).", "The guide gives 0x29 as the default."),
    "Adafruit VL53L4CD.brd", "Adafruit-VL53L4CD-PCB",
    note="The Eagle file's chip element is named VL53L0X, so the chip box is generic. The board outline, header and QT connectors are the VL53L4CD board's own.")


# ================================================================= 14. TCS34725 colour sensor
add_board(
    "tcs34725", CHIP_DIR / "brd" / "tcs34725.brd", ["JP1"], {},
    "TCS34725 RGB colour sensor (Adafruit)", "sensor",
    "A TCS34725 RGB and clear light sensor with IR filter and a white LED, on a breakout with a 3.3 V regulator and level-shifted I2C.",
    ["I2C"],
    [["Sensor", "TCS34725 RGB colour sensor with IR filter and white LED (product page)"],
     ["Supply", "3 to 5 V on VIN (guide)"],
     ["Interface", "I2C, level shifted for 3.3 V or 5 V logic (guide)"],
     ["LED", "onboard white LED on the LED pin; pull LED low to turn it off (guide)"]],
    ["The white LED is on by default. Pull the LED pin low to turn it off (guide). The guide says this pin is for the breakout version only.",
     "The LED pin can also be wired to the INT pin for interrupt-controlled LED switching (guide).",
     "3V3 is a 3.3 V pad from the regulator; do not feed power into it (guide)."],
    [S("Adafruit product 1334: RGB Color Sensor with IR filter and White LED - TCS34725", PRODUCT + "1334",
       "product name, the IR filter, the white LED on the breakout"),
     S("Adafruit Color Sensors learn guide, wiring and LED control", "https://learn.adafruit.com/adafruit-color-sensors",
       "I2C wiring, VIN from 3 to 5 V through the 3.3 V regulator, level-shifted I2C, the LED pin (pull low to turn off) and the three ways to control it"),
     S("Adafruit TCS34725 Eagle file (Adafruit-TCS34725-Color-Sensor-Breakout-PCB, Adafruit TCS34725.brd)", GH + "Adafruit-TCS34725-Color-Sensor-Breakout-PCB",
       "board outline, holes, 7-pin header and its labels (VIN, GND, 3V3, SCL, SDA, INT, LED), the chip, regulator and LED positions")],
    {"VIN": ("power", "Power in, 3 to 5 V. The guide says the on-board 3.3 V regulator lets you power the breakout from 3 to 5 V (guide).", dict(accepts=[3.0, 5.0])),
     "3V3": ("power", "3.3 V pad from the on-board regulator. The guide does not say whether it is an input or an output, so do not feed power into it.", dict(volts=3.3)),
     "GND": ("gnd", "Ground (guide).", {}),
     "SCL": ("io", "I2C clock, level shifted so you can use 3.3 V or 5 V logic (guide).", {}),
     "SDA": ("io", "I2C data, level shifted so you can use 3.3 V or 5 V logic (guide).", {}),
     "INT": ("sig_out", "Interrupt pin. The guide says it can be wired to the LED pin to control the LED with setInterrupt() (guide). The guide does not give its logic level.", {}),
     "LED": ("sig_in", "LED control, breakout version only. Pull it low to turn the white LED off (guide).", {})},
    [part("chip", "TCS34725 sensor (Eagle file U1)", "The TCS34725 colour sensor chip (Eagle file U1)."),
     part("regulator", "3.3 V regulator (Eagle file U2)", "The RT9193 regulator (Eagle file U2) that the guide describes as the 3.3 V regulator."),
     part("white_led", "white LED (Eagle file LED1)", "The 4150 K white LED on the breakout (Eagle file LED1, Everlight 45-21). The guide describes it as a neutral 4150 K LED.")],
    {"chip": "U1", "regulator": "U2", "white_led": "LED1"}, SENSOR_WIRING,
    sensor_code("Find the TCS34725 on the I2C bus"),
    "find_tcs34725", scan_sketch("Lists the devices on the bus. The guide's text used here does not give the address.", "Check the datasheet for the address; do not guess."),
    "Adafruit TCS34725.brd", "Adafruit-TCS34725-Color-Sensor-Breakout-PCB",
    note="The guide is from 2013 for the breakout; the product page describes the same sensor with its LED and IR filter. The Eagle file is the breakout board.")


# ================================================================= LED backpacks
LED_PINS_QT = {
    "SCL": ("sig_in", "I2C clock (the guide calls this C on the 0.56 in backpack).", {}),
    "SDA": ("io", "I2C data (the guide calls this D on the 0.56 in backpack).", {}),
    "GND": ("gnd", "Ground (the board labels this -).", {}),
    "VCC": ("power", "Power for the LEDs (the board labels this +). The guide says to use 5 V on a 5 V board, or 3 V on a 3 V board (guide).", dict(accepts=[3.0, 5.0])),
}

LED_SKETCH_7SEG = """
// Show 1234 on a 7-segment LED backpack with the Adafruit LED Backpack library.
// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL.
// The guide: "Don't forget to call writeDisplay() after drawing to 'save' the memory out."

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

Adafruit_7segment matrix = Adafruit_7segment();

void setup() {
  matrix.begin(0x70);       // the default address; the solder jumpers choose 0x70 to 0x77
  matrix.print(1234);
  matrix.writeDisplay();
}

void loop() {
}
"""

LED_SKETCH_BARGRAPH = """
// Light the 24-bar bargraph red from left to right, then turn the bars off.
// Wiring: VCC -> 5V, G -> GND, SDA -> SDA, SCL -> SCL.
// The guide: "bar.setBar(lednumber, ledcolor)" with lednumber 0 to 23 and LED_RED, LED_YELLOW, LED_GREEN or LED_OFF.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

Adafruit_24bargraph bar = Adafruit_24bargraph();

void setup() {
  bar.begin(0x70);          // any address from 0x70 to 0x77 with the matching solder jumpers
  bar.writeDisplay();
}

void loop() {
  for (uint8_t i = 0; i < 24; i++) {
    bar.setBar(i, LED_RED);
    bar.writeDisplay();
    delay(80);
  }
  for (uint8_t i = 0; i < 24; i++) {
    bar.setBar(i, LED_OFF);
    bar.writeDisplay();
    delay(80);
  }
}
"""

LED_SCAN_BICOLOR = scan_sketch("Expect 0x70, the default address; 0x70 to 0x77 with the solder jumpers (product page).",
                               "The product page says the address range is 0x70 to 0x77.")

LED_SOURCE_GUIDE = S("Adafruit LED Backpacks learn guide (all backpack types)", "https://learn.adafruit.com/adafruit-led-backpack",
                     "the sections for each backpack: pin meanings (guide), the 0x70 default address and address jumpers, the library names and the Arduino API used in the sketch")

# ---- 15. 1.2 in 7-segment backpack (product 1271)
add_board(
    "adafruit-7seg-backpack-1-2in", LED_DIR / "Adafruit 1.2in 7-segment.brd", ["JP1"], {"5V": "5V"},
    "1.2 in 7-segment LED backpack, HT16K33 (Adafruit)", "display",
    "An HT16K33 I2C driver backpack for a 1.2 inch tall 7-segment LED display. The display is soldered on separately.",
    ["I2C"],
    [["Driver", "HT16K33 I2C LED driver (product page)"],
     ["Addresses", "0x70 to 0x77 with the solder jumpers on the back, up to 8 backpacks (product page)"],
     ["Display", "1.2 in digit height, sold separately (product page)"],
     ["Power", "5 V boost converter in the 2023 revision, so 3.3 V power works for the display (product page)"],
     ["Dimensions", "120 x 50 x 4 mm (product page)"]],
    ["The display is a separate part. Place it over the silkscreen side, not upside down, with the decimal point dots matching the silkscreen (guide, assembly).",
     "The older guide says the display needs 5 V and will not run on 3.3 V. The 2023 revision (product page) has a boost converter for 3.3 V power. Check which board you have.",
     "The V_IO pad sets the I2C logic level. Connect it to 3.3 V on 3.3 V boards (guide)."],
    [S("Adafruit product 1271: Adafruit 7-Segment Backpack - 1.2 Tall Digits", PRODUCT + "1271",
       "product name, HT16K33 driver, 2023 revision with 5 V boost converter and STEMMA QT ports, dimensions, 1.2 in digit height"),
     LED_SOURCE_GUIDE,
     S("Adafruit LED Backpacks Eagle files (Adafruit-LED-Backpacks, Adafruit 1.2in 7-segment.brd)", GH + "Adafruit-LED-Backpacks",
       "board outline, holes, 5-pin header and its labels (SCL, SDA, GND, +5V, V_IO), the HT16K33 position")],
    {"SCL": ("sig_in", "I2C clock. The guide calls this C (clock).", {}),
     "SDA": ("io", "I2C data. The guide calls this D (data).", {}),
     "GND": ("gnd", "Ground. The guide calls this -.", {}),
     "5V": ("power", "Power for the display LEDs. The guide calls this + (5 V). The 2023 revision (product page) works with 3.3 V power through its boost converter.", dict(accepts=[3.3, 5.0])),
     "V_IO": ("power", "I2C bus voltage. The guide calls this IO: connect it to 3.3 V on 3.3 V processors, or 5 V or 3.3 V on 5 V processors (guide).", dict(accepts=[3.3, 5.0]))},
    [part("driver", "HT16K33 LED driver (Eagle file U2, SOP-28)", "The HT16K33 I2C constant-current LED driver (Eagle file U2). The product page names the HT16K33.")],
    {"driver": "U2"},
    [dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="5V", to=f"{UNO}:5V"), dict(pin="V_IO", to=f"{UNO}:5V")],
    dict(title="Show 1234 on the 1.2 in 7-segment backpack", fqbn="arduino:avr:uno",
         libraries=["Adafruit LED Backpack Library", "Adafruit GFX Library"]),
    "show_1234", LED_SKETCH_7SEG,
    "Adafruit 1.2in 7-segment.brd", "Adafruit-LED-Backpacks",
    note="The Eagle file is the board before the 2023 STEMMA QT ports were added. Its header is the same five pads the guide describes; the QT connectors are not modelled.")


# ---- 16. 0.56 in 7-segment backpack, STEMMA QT (product 878)
add_board(
    "adafruit-7seg-backpack-0-56-qt", LED_DIR / "Adafruit 0.56 7-Segment QT.brd", ["CN1"], {"-": "GND", "+": "VCC"},
    "0.56 in 4-digit 7-segment LED backpack, STEMMA QT (Adafruit)", "display",
    "A 4-digit 0.56 inch 7-segment LED display on an HT16K33 I2C backpack with two STEMMA QT connectors.",
    ["I2C"],
    [["Driver", "HT16K33 I2C LED driver (product page)"],
     ["Display", "4 digits, 0.56 in tall, red (product page)"],
     ["Addresses", "0x70 to 0x77 with the solder jumpers (product page)"],
     ["Connectors", "two STEMMA QT connectors, plus a 4-pin header (product page)"],
     ["Dimensions", "50 x 26.7 x 6 mm (product page)"]],
    ["The display is soldered on and must go the right way round: the decimal points line up with the silkscreen (guide, assembly).",
     "The address jumpers on the back set the I2C address from 0x70 to 0x77 (product page). Two backpacks on one bus need different addresses.",
     "For a breadboard, solder a 4-pin header with the long pins down into the breadboard (guide, assembly)."],
    [S("Adafruit product 878: Adafruit 0.56 4-Digit 7-Segment Display with I2C Backpack - Red [STEMMA QT / qwiic]", PRODUCT + "878",
       "product name, HT16K33, 4-digit 0.56 in red display, STEMMA QT connectors, address range 0x70 to 0x77, dimensions"),
     LED_SOURCE_GUIDE,
     S("Adafruit LED Backpacks Eagle files (Adafruit-LED-Backpacks, Adafruit 0.56 7-Segment QT.brd)", GH + "Adafruit-LED-Backpacks",
       "board outline, holes, 4-pin header (SCL, SDA, -, +), two JST SH4 connectors and the HT16K33 position")],
    LED_PINS_QT,
    [part("driver", "HT16K33 LED driver (Eagle file U2, SOP-28)", "The HT16K33 I2C constant-current LED driver (Eagle file U2). The product page names the HT16K33.")],
    {"driver": "U2"},
    [dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="VCC", to=f"{UNO}:5V")],
    dict(title="Show 1234 on the 0.56 in 7-segment backpack", fqbn="arduino:avr:uno",
         libraries=["Adafruit LED Backpack Library", "Adafruit GFX Library"]),
    "show_1234", LED_SKETCH_7SEG,
    "Adafruit 0.56 7-Segment QT.brd", "Adafruit-LED-Backpacks",
    note="The Eagle file is this product's board with its two STEMMA QT connectors, so the outline and connectors are exact for this revision.")


# ---- 17. Bi-color 24-bar bargraph backpack (product 1721)
add_board(
    "adafruit-bicolor-24-bargraph", LED_DIR / "Adafruit bicolor bargraph 24.brd", ["CN1"], {"G": "GND"},
    "Bi-color 24-bar bargraph LED backpack (Adafruit)", "display",
    "Two 12-bar red and green bargraph modules on an I2C backpack that drives all 24 bars.",
    ["I2C"],
    [["Bargraph", "two 12-bar bi-colour (red/green) modules, KWL-R1230CDUGB (product page)"],
     ["Bars", "24 bars, colours red, yellow, green or off (guide)"],
     ["Addresses", "0x70 to 0x77 with the address jumpers (guide)"],
     ["Board", "about 100 x 13 mm (product page)"]],
    ["Check the side of each bargraph module that has printing, and line it up with the outline marked 'Text on this side' on the PCB (guide, assembly).",
     "The guide says 5 V is best for the LED power, and 3 V also seems to work with 3 V microcontrollers (guide).",
     "The product page says the 2024 revision added STEMMA QT connectors. The Eagle file is the earlier board with only the 4-pin header."],
    [S("Adafruit product 1721: Bi-Color (Red/Green) 24-Bar Bargraph w/I2C Backpack Kit", PRODUCT + "1721",
       "product name, two 12-bar modules, KWL-R1230CDUGB, board size 13 x 101 mm, the Feb 2024 STEMMA QT revision"),
     LED_SOURCE_GUIDE,
     S("Adafruit LED Backpacks Eagle files (Adafruit-LED-Backpacks, Adafruit bicolor bargraph 24.brd)", GH + "Adafruit-LED-Backpacks",
       "board outline, holes, 4-pin header and its labels (SCL, SDA, G, VCC), the driver chip position")],
    {"SCL": ("sig_in", "I2C clock (guide: SCL on the bargraph wiring).", {}),
     "SDA": ("io", "I2C data (guide: SDA).", {}),
     "GND": ("gnd", "Ground. The board labels this G.", {}),
     "VCC": ("power", "Power for the LEDs. The guide says 5 V is best; 3 V also seems to work with 3 V microcontrollers (guide).", dict(accepts=[3.0, 5.0]))},
    [part("driver", "LED driver chip (Eagle file U2, 28-pin SOIC)", "The LED driver chip on the backpack (Eagle file U2). The guide describes it as an I2C constant-current matrix controller and does not name the part.")],
    {"driver": "U2"},
    [dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="VCC", to=f"{UNO}:5V")],
    dict(title="Light the bargraph from left to right", fqbn="arduino:avr:uno",
         libraries=["Adafruit LED Backpack Library", "Adafruit GFX Library"]),
    "bargraph_sweep", LED_SKETCH_BARGRAPH,
    "Adafruit bicolor bargraph 24.brd", "Adafruit-LED-Backpacks",
    note="The Eagle file is the earlier board without the STEMMA QT connectors that the product page now describes. The bargraph modules are drawn as pads, not as parts.")


# ---- 18. Bi-color 8x8 matrix backpack (product 902)
add_board(
    "adafruit-bicolor-8x8-backpack", LED_DIR / "Adafruit bicolor 8x8.brd", ["CN1"], {},
    "Bi-color 8x8 LED matrix backpack, 1.2 in (Adafruit)", "display",
    "A 1.2 inch bi-colour (red and green) 8x8 LED matrix on an HT16K33 I2C backpack.",
    ["I2C"],
    [["Matrix", "1.2 in bi-colour 8x8 square-pixel matrix (product page)"],
     ["Addresses", "0x70 to 0x77 with the address jumpers (product page)"],
     ["Board", "33 x 41 mm, 28 x 36 mm mounting holes (product page)"],
     ["Connectors", "STEMMA QT on the current board; a 4-pin header on the Eagle file (product page)"]],
    ["The matrix must be soldered on the right way round: the printed side, with the circle in the corner, lines up with the circle on the PCB (guide, assembly).",
     "Do not solder the matrix over the chip on the back of the backpack (guide).",
     "The guide says 5 V is best for the LED power, and 3 V also seems to work with 3 V microcontrollers (guide)."],
    [S("Adafruit product 902: Adafruit Bicolor LED Square Pixel Matrix with I2C Backpack [Qwiic / STEMMA QT]", PRODUCT + "902",
       "product name, 1.2 in bi-colour 8x8 matrix, 0x70 to 0x77 address range, board and mounting hole size"),
     LED_SOURCE_GUIDE,
     S("Adafruit LED Backpacks Eagle files (Adafruit-LED-Backpacks, Adafruit bicolor 8x8.brd)", GH + "Adafruit-LED-Backpacks",
       "board outline, holes, 4-pin header and its labels (SCL, SDA, GND, VCC), the driver chip position")],
    {"SCL": ("sig_in", "I2C clock. The guide calls this CLK.", {}),
     "SDA": ("io", "I2C data. The guide calls this DAT.", {}),
     "GND": ("gnd", "Ground (guide).", {}),
     "VCC": ("power", "Power for the LEDs. The guide says 5 V is best; 3 V also seems to work with 3 V microcontrollers (guide).", dict(accepts=[3.0, 5.0]))},
    [part("driver", "LED driver chip (Eagle file U2, 28-pin SOIC)", "The LED driver chip on the backpack (Eagle file U2). The guide does not name the part in the text used here.")],
    {"driver": "U2"},
    [dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="VCC", to=f"{UNO}:5V")],
    dict(title="Scan the bus for the bi-colour 8x8 backpack", fqbn="arduino:avr:uno", libraries=[]),
    "scan_bicolor", LED_SCAN_BICOLOR,
    "Adafruit bicolor 8x8.brd", "Adafruit-LED-Backpacks",
    note="The Eagle file is the earlier board with a 4-pin header and without the STEMMA QT connectors the product page describes. The matrix is drawn as a box, not as LEDs.")

print("adafruit batch 5 written")
