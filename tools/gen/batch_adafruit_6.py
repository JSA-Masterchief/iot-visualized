"""Batch: Adafruit STEMMA QT sensors, part 1 (adafruit5 group, round 15, batch 6). Also the helper library the
later batch_adafruit_7..9 files import (importing this module writes nothing).

Geometry: Adafruit's own Eagle .brd files (github.com/adafruit/<repo>), read with tools/eagle.py. The .brd files
are pinned in tools/gen/eagle_sources.json; the first argument is a folder that holds them as <repo>/<file>.brd.
Header pad labels: the boards' silkscreen where it is text, and the Eagle net names where the newer "Pinguin"
silkscreen is drawn as polygons. Pin texts come from the adafruit.com product page and the learn.adafruit.com
guide named in each part's sources. Pads the sources do not describe are drawn but not listed as pins.

    python batch_adafruit_6.py <folder with <repo>/<file>.brd>
"""
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402
import eaglebig  # noqa: E402

emit = eaglebig.wrap_emit(emit)

EAGLE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
GH = "https://github.com/adafruit/"
PRODUCT = "https://www.adafruit.com/product/"
LEARN = "https://learn.adafruit.com/"


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


# ----------------------------------------------------------------- geometry
def read_board(path, labels, rename):
    """labels: {header element name: [label for pad 1, pad 2, ...]}; None = pad the sources do not describe."""
    d = eagle.read(str(path))
    _big = eaglebig.extract(str(path), d)
    els = {e["name"]: e for e in d["elements"]}
    rows, seen = [], set()
    for nm, labs in labels.items():
        e = els[nm]
        th = sorted([q for q in e["pads"] if q["drill"] > 0], key=lambda q: int(q["name"]))
        assert len(th) == len(labs), f"{path.name} {nm}: {len(th)} pads, {len(labs)} labels"
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q, lab in zip(th, labs):
            if lab is None:
                lab = f"{nm}-{q['name']}"
                i = pid_of(lab)
            else:
                i = rename.get(lab, pid_of(lab))
            while i in seen:
                i += "_2"
            seen.add(i)
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=lab))
        rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e["name"] in labels:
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
    return dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd, big=_big)


HELPER = eaglebig.HELPER


def build_text(doc, g, colour, parts_at, anchored):
    return f'''"""{doc}"""
{HELPER}

kit.start()
g = {g!r}
eagle_multi(g, colour={colour!r}, parts_at={parts_at!r}, anchored={sorted(anchored)!r})
kit.export()
'''


def add_board(cid, repo, brd_file, labels, rename, name, category, summary, interfaces, specs, gotchas, sources,
              pin_spec, parts, parts_at, wiring, code, sketch_name, sketch, note="", colour=(0.02, 0.02, 0.025)):
    path = EAGLE / repo / brd_file
    g = read_board(path, labels, rename)
    pins_by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in pin_spec if k not in pins_by_id]
    assert not missing, f"{cid}: pin ids not on the board: {missing} (have {sorted(pins_by_id)})"
    unlisted = [k for k in pins_by_id if k not in pin_spec]
    pins = []
    for pid, (kind, text, ex) in pin_spec.items():
        pins.append(pin(pid, pins_by_id[pid]["label"], kind, text, [], **ex))
    names = {e["name"] for e in g["smd"]}
    for pid, ename in parts_at.items():
        assert ename in names, f"{cid}: part {pid} element {ename} not found ({sorted(names)})"
    assert set(parts_at) == {p["id"] for p in parts}, f"{cid}: parts and anchors differ"
    file_note = f"{repo}/{brd_file}"
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their labels and the surface-mount "
                       f"positions come from Adafruit's Eagle file {file_note}. Components are simplified boxes. " + note,
                       g, colour, parts_at, set(pin_spec))
    model = (f"Outline, holes, header pads and surface-mount positions are exact, from {GH}{repo} ({brd_file}). "
             f"Header pad labels are the board's silkscreen text, or the Eagle net names where the silkscreen is drawn "
             f"as shapes. Component bodies are simplified boxes sized to their pads. Pins are only those the product "
             f"page or guide describes; header pads without a described function are drawn but not listed "
             f"({', '.join(unlisted) if unlisted else 'none'}). " + note)
    d = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
             parts=parts, gotchas=gotchas, model_notes=model, sources=sources,
             code=dict(title=code["title"], fqbn=code["fqbn"], libraries=list(code.get("libraries", []))),
             camera=[18, 36, 34])
    if wiring:
        d["wiring"] = wiring
    emit(cid, build, d, sketch_name, sketch)


# ----------------------------------------------------------------- shared text
def scan_sketch(what, expect, wiring="VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA"):
    return f"""
// Scan the I2C bus and print each address that answers. Library-free: only Wire.
// {what}
// {expect}
// Wiring: {wiring}.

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


def sensor_code(title):
    return dict(title=title, fqbn="arduino:avr:uno", libraries=[])


def p_vin(text, lo=3.0, hi=5.0):
    return ("power", text, dict(accepts=[lo, hi]))


def p_3vo(label="3Vo"):
    return ("power", f"3.3 V output of the onboard regulator, up to 100mA (guide). Do not feed power into it.", dict(volts=3.3))


GND = ("gnd", "Ground for power and logic (guide).", {})
SCL_QT = ("io", "I2C clock. Level shifted, so 3-5V logic works, with a 10K pullup (guide).", {})
SDA_QT = ("io", "I2C data. Level shifted, so 3-5V logic works, with a 10K pullup (guide).", {})
VIN_STD = p_vin("Power in, 3-5V. The regulator makes 3.3V for the chip, so give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).")


def srcs(prod_id, prod_title, prod_used, guide_slug, guide_page, guide_title, guide_used, repo, brd_file, brd_used, extra=()):
    out = [S(f"Adafruit product {prod_id}: {prod_title}", PRODUCT + prod_id, prod_used),
           S(f"Adafruit learn guide, {guide_title}", f"{LEARN}{guide_slug}/{guide_page}", guide_used),
           S(f"Adafruit Eagle file ({repo}, {brd_file})", GH + repo, brd_used)]
    out.extend(extra)
    return out


QT_REG = lambda el, what="regulator": part("regulator", f"3.3V regulator (Eagle file {el})",
                                           f"The 3.3V regulator (Eagle file {el}) that makes 3Vo from VIN (guide).")


if __name__ == "__main__":
    # ============================================================= 1. LSM6DSOX
    add_board(
        "adafruit-lsm6dsox", "Adafruit-LSM6DSOX-PCB", "Adafruit_LSM6DSOX.brd",
        {"JP1": ["VIN", "3Vo", "GND", "SCL", "SDA", "DO", "CS", "I1", "I2"],
         "JP2": ["GND", "DO", "CS", "SDX", "SCX"]},
        {"I1": "INT1", "I2": "INT2"},
        "LSM6DSOX 6-DoF accelerometer and gyroscope (Adafruit, STEMMA QT)", "sensor",
        "An ST LSM6DSOX accelerometer plus gyroscope on a breakout with a 3.3V regulator, level-shifted pins and STEMMA QT connectors.",
        ["I2C", "SPI"],
        [["Sensor", "ST LSM6DSOX, 3-axis accelerometer plus 3-axis gyroscope (product page)"],
         ["Accelerometer", "+-2/+-4/+-8/+-16 g at 1.6 Hz to 6.7KHz update rate (product page)"],
         ["Gyroscope", "+-125/+-250/+-500/+-1000/+-2000 dps at 12.5 Hz to 6.7 KHz (product page)"],
         ["Default I2C address", "0x6A; 0x6B when D0 is pulled high or the solder jumper is bridged (guide)"],
         ["Supply", "3-5VDC in on VIN, 3.3V out on 3Vo up to 100mA (guide)"]],
        ["The default I2C address is 0x6A. Pull the D0 pin high or bridge the solder jumper on the back for 0x6B (guide).",
         "The silkscreen has two pins named DO and two named CS. The bottom row (VIN side) is the main SPI data-out and chip select; the top row's DO and CS belong to the extra SCX/SDX/Aux CS port for a second sensor (guide).",
         "The guide says all pins going into the breakout are level shifted, so use whatever logic level is on VIN (guide).",
         "INT1 and INT2 can be set to pull low on events such as new data (guide). Check the datasheet for how."],
        srcs("4438", "Adafruit LSM6DSOX 6 DoF Accelerometer and Gyroscope - STEMMA QT / Qwiic",
             "ranges and update rates, I2C or SPI, two configurable interrupt pins, regulator and level shifting, STEMMA QT connectors",
             "lsm6dsox-and-ism330dhc-6-dof-imu", "pinouts", "LSM6DSOX, LSM6DSOW, ISM330DHC, & LSM6DSO32 6 DoF IMUs: pinouts",
             "VIN, 3Vo (100mA), GND, SCL, SDA, SCK, DO, CS, INT1, INT2, D0 address pin (0x6A or 0x6B), SCX/SDX/Aux CS/DO extra port",
             "Adafruit-LSM6DSOX-PCB", "Adafruit_LSM6DSOX.brd",
             "board outline, holes, the 9-pin and 5-pin headers and their labels, the IC and regulator positions"),
        {"VIN": ("power", "Power in, 3-5VDC. The regulator makes 3.3V for the chip; give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "3Vo": p_3vo(), "GND": GND,
         "SCL": ("io", "I2C clock. Also the SPI clock (SCK). Level shifted, with a 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data. Also the SPI data in (SDI). Level shifted, with a 10K pullup (guide).", {}),
         "DO": ("sig_out", "SPI data out from the sensor. The guide says the D0 pin pulled high (or the jumper) changes the I2C address from 0x6A to 0x6B.", dict(drives_v=3.3)),
         "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction (guide).", {}),
         "INT1": ("sig_out", "Interrupt 1. You can set the chip to pull it low on events such as new data (guide).", {}),
         "INT2": ("sig_out", "Interrupt 2. You can set the chip to pull it low on events such as new data (guide).", {}),
         "SCX": ("io", "Extra-port clock, for advanced users who attach a second sensor to this IMU (guide).", {}),
         "SDX": ("io", "Extra-port data, for the same optional second sensor (guide).", {})},
        [part("chip", "LSM6DSOX sensor (Eagle file U$2, LGA-14)", "The LSM6DSOX IMU chip (Eagle file U$2, 14-pin LGA). The package is drawn as a box."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2) that makes 3Vo from VIN. The product page says it may be a different part than the AP2112K and gives at least 250mA.")],
        {"chip": "U$2", "regulator": "U2"}, SENSOR_WIRING,
        sensor_code("Find the LSM6DSOX on the I2C bus"),
        "find_lsm6dsox", scan_sketch("LSM6DSOX breakout.", "Expect 0x6A (0x6B when D0 is high or the jumper is bridged)."),
        note="The Eagle file is the board layout the product page describes as of 2019; the product page says the silkscreen was redrawn in 2023 with the same layout.")

    # ============================================================= 2. LSM6DS3TR-C
    add_board(
        "adafruit-lsm6ds3trc", "Adafruit-LSM6DS3TR-C-PCB", "Adafruit_LSM6DS3.brd",
        {"JP1": ["VIN", "3Vo", "GND", "SCL", "SDA", "DO", "CS", "I1", "I2"],
         "JP2": ["GND", None, None, "SDX", "SCX"]},
        {"I1": "INT1", "I2": "INT2"},
        "LSM6DS3TR-C 6-DoF accelerometer and gyroscope (Adafruit, STEMMA QT)", "sensor",
        "An ST LSM6DS3TR-C accelerometer plus gyroscope on a breakout with a 3.3V regulator, level shifting and STEMMA QT connectors.",
        ["I2C", "SPI"],
        [["Sensor", "ST LSM6DS3TR-C, 3-axis accelerometer plus 3-axis gyroscope (product page)"],
         ["Ranges", "+-2/+-4/+-8/+-16 g and +-125/+-250/+-500/+-1000/+-2000 dps (product page)"],
         ["Data rate", "up to 1.6 KHz ODR (product page)"],
         ["I2C address", "0x6A default; 0x6B with the AD0 jumper closed (guide)"],
         ["Supply", "3-5VDC in on VIN, 3.3V out on 3Vo up to 100mA (guide)"]],
        ["The default address is 0x6A. Bridging the AD0 jumper on the back, or pulling D0 high, makes it 0x6B (guide).",
         "The product page says the chip is not firmware-compatible with the discontinued LSM6DS33: libraries support the whole family but you must say which chip you have.",
         "There is no magnetometer on this board (product page); the LSM6DS3TR-C + LIS3MDL board is a different product.",
         "All pins into the breakout are level shifted, so use whatever logic level is on VIN (guide)."],
        srcs("4503", "Adafruit LSM6DS3TR-C 6-DoF Accel + Gyro IMU - STEMMA QT / Qwiic",
             "chip name, ranges, 1.6 KHz ODR, I2C or SPI, addresses 0x6A or 0x6B, no magnetometer, regulator and level shifting",
             "adafruit-lsm6ds3tr-c-6-dof-accel-gyro-imu", "pinouts", "Adafruit LSM6DS3TR-C 6-DoF Accel + Gyro IMU: pinouts",
             "VIN, 3Vo (100mA), GND, SCL, SDA, DO, CS, INT1, INT2, D0/AD0 address (0x6A, 0x6B), SCX/SDX extra pins",
             "Adafruit-LSM6DS3TR-C-PCB", "Adafruit_LSM6DS3.brd",
             "board outline, holes, the 9-pin and 5-pin headers and their labels, the IC and regulator positions"),
        {"VIN": ("power", "Power in, 3-5VDC. Give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "3Vo": p_3vo(), "GND": GND,
         "SCL": ("io", "I2C clock. Also the SPI clock. Level shifted, with a 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data. Also the SPI data in. Level shifted, with a 10K pullup (guide).", {}),
         "DO": ("sig_out", "SPI data out from the sensor to your processor (guide). The guide's D0 pin: pulled high, it changes the I2C address from 0x6A to 0x6B.", dict(drives_v=3.3)),
         "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction (guide).", {}),
         "INT1": ("sig_out", "Interrupt 1. You can set the chip to pull it low when new data is ready or another condition is met (guide).", {}),
         "INT2": ("sig_out", "Interrupt 2. You can set the chip to pull it low when a condition is met (guide).", {}),
         "SCX": ("io", "Aux I2C clock, for advanced users who connect another sensor to this IMU (guide).", {}),
         "SDX": ("io", "Aux I2C data, for the same optional second sensor (guide).", {})},
        [part("chip", "LSM6DS3TR-C sensor (Eagle file U1, LGA-14)", "The LSM6DS3TR-C IMU chip (Eagle file U1, 14-pin LGA). Drawn as a box."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2) that makes 3Vo from VIN.")],
        {"chip": "U1", "regulator": "U2"}, SENSOR_WIRING,
        sensor_code("Find the LSM6DS3TR-C on the I2C bus"),
        "find_lsm6ds3trc", scan_sketch("LSM6DS3TR-C breakout.", "Expect 0x6A (0x6B with the AD0 jumper closed)."),
        note="The Eagle file's first pad of the 5-pin header is labelled GND on the silkscreen; the two pads next to it carry no label in the file and are drawn but not listed.")

    # ============================================================= 3. LIS331
    add_board(
        "adafruit-lis331", "Adafruit-LIS331-PCB", "Adafruit_LIS331.brd",
        {"JP3": ["VIN", "3Vo", "GND", "SCL", "SDA", "INT"],
         "JP2": ["CS", "SDO", None, None, None, "I2"]},
        {},
        "LIS331 wide-range +-24g accelerometer (Adafruit, STEMMA QT)", "sensor",
        "An ST LIS331HH accelerometer measuring up to +-24 g, on a STEMMA QT breakout with a 3.3V regulator and level shifting.",
        ["I2C", "SPI"],
        [["Sensor", "ST LIS331HH, 3-axis, +-6g/+-12g/+-24g (product page)"],
         ["Output", "16 bit data, I2C or SPI (product page)"],
         ["Default I2C address", "0x18; 0x19 with the SDO pin tied to 3.3V (guide, product page)"],
         ["Supply", "3-5V power and logic, 3.3V out on 3Vo up to 100mA (product page, guide)"]],
        ["Keep CS disconnected or tied high for I2C; pulling it low puts the chip in SPI mode (guide).",
         "In I2C mode the SDO pin picks the address: ground or open is 0x18, 3.3V is 0x19 (guide).",
         "The product page's own spec list says +-2g/+-4g/+-8g, which is copied from the LIS3DH. The description says the LIS331HH measures +-6g/+-12g/+-24g; this part follows the description.",
         "The SDO output is 3.3V logic (guide). INT and I2 are interrupt outputs; the guide says to see the datasheet."],
        srcs("4626", "Adafruit LIS331 Triple-Axis Wide-Range +-24g Accelerometer - STEMMA QT / Qwiic",
             "LIS331HH +-6g/12g/24g, 16 bit output, STEMMA QT, default address 0x18 or 0x19, 3-5V power and logic",
             "adafruit-h3lis331-and-lis331hh-high-g-3-axis-accelerometers", "pinouts", "H3LIS331 and LIS331HH high-g accelerometers: pinouts",
             "Vin, 3Vo (100mA), GND, SCL, SDA, SDO address select (0x18, 0x19), CS, INT, I2 interrupt pins, NC pins",
             "Adafruit-LIS331-PCB", "Adafruit_LIS331.brd",
             "board outline, holes, both 6-pin headers and their silkscreen labels, the IC and regulator positions"),
        {"VIN": ("power", "Power in, 3-5V. The regulator makes the chip's 3.3V; give it the same voltage as your microcontroller's logic (guide).", dict(accepts=[3.0, 5.0])),
         "3Vo": p_3vo(), "GND": GND,
         "SCL": ("io", "I2C clock, with a 10K pullup already on it (guide). Also the SPI clock.", {}),
         "SDA": ("io", "I2C data, with a 10K pullup already on it (guide). Also the SPI data in.", {}),
         "INT": ("sig_out", "Interrupt output: you can set it to fire on events such as data available (guide).", {}),
         "I2": ("sig_out", "Second interrupt output (guide).", {}),
         "SDO": ("sig_out", "SPI data out, 3.3V logic (guide). In I2C mode it sets the address: low or open 0x18, 3.3V 0x19.", dict(drives_v=3.3)),
         "CS": ("sig_in", "SPI chip select. Leave it disconnected or high for I2C (guide).", {})},
        [part("chip", "LIS331 sensor (Eagle file U1)", "The accelerometer chip (Eagle file U1). The Eagle file reuses the LIS3DH 16-pin LGA footprint and names the element LIS3DHTR; the box is generic."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2) that makes 3Vo from VIN.")],
        {"chip": "U1", "regulator": "U2"}, SENSOR_WIRING,
        sensor_code("Find the LIS331 on the I2C bus"),
        "find_lis331", scan_sketch("LIS331 breakout.", "Expect 0x18 (0x19 with SDO tied to 3.3V)."),
        note="The second header's labels are CS (pad 1), SDO (pad 2) and I2 (pad 6); the pads between carry no label and are drawn but not listed.")

    # ============================================================= 4. BNO085
    add_board(
        "adafruit-bno085", "Adafruit-BNO08x-PCB", "Adafruit_BNO08x.brd",
        {"JP1": ["VIN", "3Vo", "GND", "SCL", "SDA", "INT"],
         "JP2": ["BT", "P0", "P1", "RST", "DI", "CS"]},
        {},
        "BNO085 9-DoF orientation IMU (Adafruit, STEMMA QT)", "sensor",
        "A CEVA BNO085 motion processor that fuses its accelerometer, gyroscope and magnetometer and outputs orientation, on a STEMMA QT breakout.",
        ["I2C", "SPI", "UART"],
        [["Sensor", "BNO085 (back-compatible with the BNO080), Arm Cortex M0 running CEVA SH-2 firmware (product page)"],
         ["Interfaces", "I2C, SPI, UART, chosen with the P0/P1 pins (guide)"],
         ["Default I2C address", "0x4A; 0x4B when DI is pulled high (guide)"],
         ["Supply", "3-5VDC in on VIN, 3.3V out on 3Vo up to 100mA (guide)"],
         ["Board", "25.6mm x 22.7mm x 4.6mm (product page)"]],
        ["The P0 and P1 pins (and PS0/PS1 solder jumpers) pick the protocol and both are low by default, which is I2C (guide). Do not tie them high for I2C.",
         "RST and INT are active low; the guide says they are required for stable SPI operation. In I2C the Adafruit library works without them.",
         "The product page says the BNO085 replaces the BNO080 and fixes an SPI timeout bug; existing BNO080 code works.",
         "The BT pin is the bootloader pin. The guide says to leave it alone unless you are an expert."],
        srcs("4754", "Adafruit 9-DOF Orientation IMU Fusion Breakout - BNO085 (BNO080) - STEMMA QT / Qwiic",
             "BNO085 description, CEVA SH-2 firmware, back-compatible with BNO080, board dimensions",
             "adafruit-9-dof-orientation-imu-fusion-breakout-bno085", "pinouts", "Adafruit BNO085 breakout: pinouts",
             "VIN, 3Vo (100mA), GND, SCL, SDA, DI (address 0x4A or 0x4B), CS, INT, RST, BT, P0/P1 mode table (I2C, UART-RVC, UART, SPI)",
             "Adafruit-BNO08x-PCB", "Adafruit_BNO08x.brd",
             "board outline, holes, both 6-pin headers and their silkscreen labels, the IC and regulator positions"),
        {"VIN": ("power", "Power in, 3-5VDC. Give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "3Vo": p_3vo(), "GND": GND,
         "SCL": ("io", "I2C clock; also SPI clock, and in UART mode the data in to the sensor (connect to your TX). Level shifted, 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data; also SPI data out (MISO), and in UART mode the data out from the sensor (connect to your RX). Level shifted, 10K pullup (guide).", {}),
         "INT": ("sig_out", "Interrupt / data ready, active low: tells the host the BNO085 needs attention. Required for stable SPI (guide).", {}),
         "BT": ("strap", "Bootloader pin. The guide says expert users only; leave it unconnected (guide).", {}),
         "P0": ("strap", "Protocol select PS0. With P1 it picks the interface; both low (the default) is I2C (guide).", {}),
         "P1": ("strap", "Protocol select PS1. Both P0 and P1 low is I2C; both high is SPI (guide).", {}),
         "RST": ("sig_in", "Reset, active low: pull it to GND to reset the sensor (guide).", {}),
         "DI": ("sig_in", "In I2C mode this is the address pin: high changes 0x4A to 0x4B. In SPI it is the data in (MOSI) (guide).", {}),
         "CS": ("sig_in", "SPI chip select: pull it low to start a transaction (guide).", {})},
        [part("chip", "BNO085 sensor (Eagle file U1, labelled BNO080)", "The CEVA motion sensor (Eagle file U1; the file calls it BNO080, the board is the BNO085 per the product page)."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2) that makes 3Vo from VIN.")],
        {"chip": "U1", "regulator": "U2"}, SENSOR_WIRING,
        sensor_code("Find the BNO085 on the I2C bus"),
        "find_bno085", scan_sketch("BNO085 breakout.", "Expect 0x4A (0x4B when DI is high)."),
        note="The Eagle file names the chip BNO080; the product page says the BNO085 is the same board with the fixed chip.")

    # ============================================================= 5. MLX90393
    add_board(
        "adafruit-mlx90393", "Adafruit-MLX90393-PCB", "Adafruit MLX90393 QT.brd",
        {"JP1": ["VIN", "3Vo", "GND", "SCL", "SDA", "INT"],
         "JP4": ["A0", "A1", "CS", "TR", "MIS", "G"]},
        {"G": "GND_2"},
        "MLX90393 wide-range magnetometer (Adafruit, STEMMA QT)", "sensor",
        "An MLX90393 three-axis magnetometer with ranges from +-5mT to +-50mT, on a STEMMA QT breakout with a 3.3V regulator.",
        ["I2C"],
        [["Sensor", "MLX90393 wide-range magnetic field sensor (product page)"],
         ["Range", "16 bits, +-5mT up to +-50mT on all 3 axes (product page)"],
         ["Default I2C address", "0x18 since May 1, 2023 (was 0x0C); A0 and A1 select up to 4 sensors (product page, guide)"],
         ["Supply", "3.3V or 5V systems on VIN; only SCL and SDA are 5V safe (guide)"]],
        ["Only SCL and SDA are 5V safe. The INT pin and the row of rare pins need your own level shifting on a 5V system (guide).",
         "The default address changed on May 1, 2023 from 0x0C to 0x18 (product page): old code may scan for the old one.",
         "Leave the top row (A0, A1, CS, TR, MIS) unconnected unless you need a different address: A0 and A1 are low by default (guide).",
         "SPI is not supported on this breakout: CS and MIS are only there for testing (guide)."],
        srcs("4022", "Adafruit Wide-Range Triple-axis Magnetometer - MLX90393 - STEMMA QT",
             "+-5mT to +-50mT 16-bit range, 3.3V regulator and level shifter, 0x18 default address note, up to 4 sensors",
             "mlx90393-wide-range-3-axis-magnetometer", "pinout", "MLX90393 Wide-Range 3-Axis Magnetometer: pinout",
             "VIN, 3VO (<100mA), GND, SCL, SDA, INT, A0 and A1 address pins, CS (SENB), TR (INT/TRG), MIS, G",
             "Adafruit-MLX90393-PCB", "Adafruit MLX90393 QT.brd",
             "board outline, holes, both 6-pin headers and their labels, the IC and regulator positions"),
        {"VIN": ("power", "Input to the 3.3V regulator; also sets the logic level of SCL and SDA. Use 3.3V on 3.3V boards or 5V on a 5V Arduino (guide).", dict(accepts=[3.3, 5.0])),
         "3Vo": ("power", "Output of the 3.3V regulator, under 100mA (guide). Do not feed power into it.", dict(volts=3.3)),
         "GND": GND,
         "SCL": ("io", "I2C clock, with a pullup on the board. 5V safe (guide).", {}),
         "SDA": ("io", "I2C data, with a pullup on the board. 5V safe (guide).", {}),
         "INT": ("sig_out", "Interrupt: can fire when a new sample is ready in single-measurement mode (guide). Not 5V safe.", dict(drives_v=3.3)),
         "A0": ("strap", "I2C address bit 0. Low by default; leave it disconnected unless you need another address (guide).", {}),
         "A1": ("strap", "I2C address bit 1. Low by default (guide).", {}),
         "CS": ("sig_in", "Also called SENB. Selects I2C or SPI; only for testing on this breakout since it supports I2C only (guide).", {}),
         "TR": ("sig_out", "Also called INT/TRG: can fire an interrupt and mirrors INT when set up that way (guide).", {}),
         "MIS": ("sig_out", "MISO on the SPI bus, which this breakout does not support; testing only (guide).", {}),
         "GND_2": ("gnd", "An additional GND pin, can be left unconnected (guide).", {})},
        [part("chip", "MLX90393 sensor (Eagle file U1, QFN-16)", "The MLX90393 magnetometer chip (Eagle file U1, 16-pin QFN 3 mm). Drawn as a box."),
         part("regulator", "3.3V regulator (Eagle file U3)", "The 3.3V regulator (Eagle file U3) that makes 3Vo from VIN.")],
        {"chip": "U1", "regulator": "U3"}, SENSOR_WIRING,
        sensor_code("Find the MLX90393 on the I2C bus"),
        "find_mlx90393", scan_sketch("MLX90393 breakout.", "Expect 0x18 (0x0C on boards made before May 2023)."),
        note="The product page says the layout was re-silkscreened in 2024 with the same board.")

    # ============================================================= 6. LSM303AGR
    add_board(
        "adafruit-lsm303agr", "Adafruit-LSM303AGR-PCB", "Adafruit_LSM303AGR.brd",
        {"JP1": ["VIN", "3V", "GND", "SCL", "SDA", "INTM"],
         "JP3": ["CSM", "CSA", "IA1", "IA2"]},
        {},
        "LSM303AGR accelerometer and magnetometer (Adafruit, STEMMA QT)", "sensor",
        "An ST LSM303AGR with a 3-axis accelerometer and a 3-axis magnetometer (compass) on a STEMMA QT breakout.",
        ["I2C"],
        [["Sensor", "LSM303AGR accelerometer plus magnetometer (product page)"],
         ["Magnetometer", "+-50 gauss dynamic range, 1.5 mGauss sensitivity (product page)"],
         ["Accelerometer", "+-2/+-4/+-8/+-16 g (product page)"],
         ["I2C addresses", "0x19 (accelerometer) and 0x1E (magnetometer) (product page)"],
         ["Supply", "3-5VDC in on VIN, 3.3V regulator output on the 3V pad (guide)"]],
        ["The chip answers on two I2C addresses, 0x19 for the accelerometer and 0x1E for the magnetometer (product page).",
         "The interrupt and chip-select pins are 3V logic only (guide); they are not level shifted.",
         "The guide says the CS pins exist, but only 3-wire SPI is supported and the author could not get it working: use I2C.",
         "A compass needs calibration; the guide has a calibration page."],
        srcs("4413", "Adafruit LSM303AGR Accelerometer Magnetometer - STEMMA QT Qwiic",
             "two sensors in one chip, I2C addresses 0x19 and 0x1E, +-50 gauss, accelerometer ranges",
             "lsm303-accelerometer-slash-compass-breakout", "pinouts", "LSM303 Accelerometer + Compass Breakout: pinouts",
             "Vin, 3Vo (100mA), GND, SCL, SDA, IA1, IA2, INTM, CSA, CSM (3V logic only, 3-wire SPI note)",
             "Adafruit-LSM303AGR-PCB", "Adafruit_LSM303AGR.brd",
             "board outline, holes, both headers and their silkscreen labels, the IC and regulator positions"),
        {"VIN": ("power", "Power in, 3-5VDC. Give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "3V": ("power", "3.3V output from the regulator, up to 100mA (guide; the guide calls it 3Vo). Do not feed power into it.", dict(volts=3.3)),
         "GND": GND,
         "SCL": ("io", "I2C clock. Level shifted, 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data. Level shifted, 10K pullup (guide).", {}),
         "INTM": ("sig_out", "Magnetometer interrupt pin. 3V logic only (guide).", dict(drives_v=3.3)),
         "CSM": ("sig_in", "Magnetometer chip select. 3V logic only; only 3-wire SPI is supported and the guide could not get it working (guide).", {}),
         "CSA": ("sig_in", "Accelerometer chip select. 3V logic only; same SPI note (guide).", {}),
         "IA1": ("sig_out", "The accelerometer's first interrupt pin. 3V logic only (guide).", dict(drives_v=3.3)),
         "IA2": ("sig_out", "The accelerometer's second interrupt pin. 3V logic only (guide).", dict(drives_v=3.3))},
        [part("chip", "LSM303AGR sensor (Eagle file U$2, LGA-12)", "The LSM303AGR chip (Eagle file U$2, 12-pin 2x2mm LGA). Drawn as a box."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2) that makes the 3V pad from VIN. The product page says it may be a different part than the AP2112K, at least 150mA.")],
        {"chip": "U$2", "regulator": "U2"}, SENSOR_WIRING,
        sensor_code("Find the LSM303AGR on the I2C bus"),
        "find_lsm303agr", scan_sketch("LSM303AGR breakout.", "Expect 0x19 (accelerometer) and 0x1E (magnetometer)."),
        note="The 4-pin header carries CSM, CSA, IA1 and IA2 (silkscreen).")

    # ============================================================= 7. SHT41
    sht_pins = {"VIN": ("power", "Power in, 3.3 to 5V. Give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide, product page).", dict(accepts=[3.3, 5.0])),
                "3V": ("power", "3.3V output from the regulator, up to 100mA (guide). Do not feed power into it.", dict(volts=3.3)),
                "GND": GND,
                "SCL": ("io", "I2C clock. Level shifted, 10K pullup (guide).", {}),
                "SDA": ("io", "I2C data. Level shifted, 10K pullup (guide).", {})}
    for cid, chip, prod, ptitle, brd, el, specs_more, gotcha_more in [
        ("adafruit-sht41", "SHT41", "5776", "Adafruit Sensirion SHT41 Temperature & Humidity Sensor - STEMMA QT / Qwiic",
         "Adafruit SHT41.brd", "X1",
         [["Accuracy", "up to +-1.8 %RH and +-0.2 C (product page)"],
          ["Range", "0...100 %RH, -40...125 C (product page)"]],
         "The product page compares it with the SHT40: the SHT41 has the same +-1.8% typical accuracy at 25-75% RH but a better accuracy over the full humidity range."),
        ("adafruit-sht45", "SHT45", "5665", "Adafruit Sensirion SHT45 Precision Temperature & Humidity Sensor - STEMMA QT / Qwiic",
         "Adafruit SHT45.brd", "X1",
         [["Accuracy", "+-1.0 %RH and +-0.1 C (product page)"],
          ["Range", "0 ... 100 %RH, -40...125 C (product page)"]],
         "The SHT41 product page calls the SHT45 the best of the SHT4x series; a PTFE-cover SHT45 is a separate Adafruit product (guide lists it)."),
    ]:
        add_board(
            cid, "Adafruit-SHT40-PCB", brd,
            {"JP2": ["VIN", "3V", "GND", "SCL", "SDA"]}, {},
            f"{chip} temperature and humidity sensor (Adafruit, STEMMA QT)", "sensor",
            f"A Sensirion {chip} I2C temperature and humidity sensor on a STEMMA QT breakout with a 3.3V regulator and level shifting.",
            ["I2C"],
            [["Sensor", f"Sensirion {chip} (product page)"]] + specs_more +
            [["I2C address", "0x44, fixed: it cannot be changed (guide)"],
             ["Supply", "3.3 to 5V on VIN, regulator out on 3V up to 100mA (product page, guide)"]],
            [f"The I2C address is 0x44 and cannot be changed (a manufacturer limitation). To use two, put them behind a PCA9546 or TCA9548A multiplexer (guide).",
             gotcha_more,
             "The SHT40, SHT41 and SHT45 boards have identical pinouts (guide).",
             "The chip has a variable power heater for condensing environments (product page); it warms the sensor, so readings taken just after turning it on will be high."],
            srcs(prod, ptitle,
                 f"{chip} accuracy and range, regulator and level shifting, STEMMA QT, I2C address 0x44, 3.3 to 5V",
                 "adafruit-sht40-temperature-humidity-sensor", "pinouts", "Adafruit SHT40, SHT41 and SHT45: pinouts",
                 "the SHT40/41/45 pinouts are identical: VIN, 3V (100mA), GND, SCL, SDA, address 0x44",
                 "Adafruit-SHT40-PCB", brd, "board outline, holes, the 5-pin header, the IC and regulator positions"),
            sht_pins,
            [part("chip", f"{chip} sensor (Eagle file {el})", f"The Sensirion {chip} sensor chip (Eagle file {el}). Drawn as a box."),
             part("regulator", "3.3V regulator (Eagle file U2)", "The 3.3V regulator (Eagle file U2) that makes 3V from VIN.")],
            {"chip": el, "regulator": "U2"}, SENSOR_WIRING,
            sensor_code(f"Find the {chip} on the I2C bus"),
            f"find_{chip.lower()}", scan_sketch(f"{chip} breakout.", "Expect 0x44."),
            note="The silkscreen on this board is drawn as shapes, so the five header pads are named from the Eagle net names (VCC=VIN, 3.3V, GND, SCL, SDA).")

    # ============================================================= 9. HDC3022
    add_board(
        "adafruit-hdc3022", "Adafruit-HDC3021-Precision-Temperature-Humidity-Sensor-PCB",
        "Adafruit HDC3021 Precision Temperature Humidity Sensor.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA", "RST", "ALERT"]}, {},
        "HDC3022 precision temperature and humidity sensor (Adafruit, STEMMA QT)", "sensor",
        "A TI HDC302x temperature and humidity sensor (the HDC3022 with a PTFE cover) on a STEMMA QT breakout, with four selectable I2C addresses.",
        ["I2C"],
        [["Sensor", "TI HDC302x series chip; product is the HDC3022 since Sept 23, 2024, previously the HDC3021 (product page)"],
         ["Humidity", "0% to 100% range, +-0.5% typical accuracy, 0.19%RH/yr long-term drift (product page)"],
         ["Temperature", "-40C to 125C, +-0.1C typical accuracy (product page)"],
         ["I2C address", "0x44 default; A0 and A1 jumpers give 0x45, 0x46 and 0x47 (guide)"],
         ["Supply", "1.8V to 5V power and logic, no regulator or level shifter (product page)"]],
        ["The board has no voltage regulator and no 3Vo output (there is no 3.3V pin). The product page says it works from 1.8V to 5V power and logic.",
         "Remove the protective polyamide sticker on top before use (product page). The white PTFE cover on the HDC3022 should not be removed.",
         "Address jumpers A0 (+1) and A1 (+2) on the back change 0x44 to 0x45, 0x46 or 0x47: up to 4 sensors on one bus (guide).",
         "ALERT is a push-pull output for interrupts you configure over I2C. RST resets the sensor when pulled low (guide)."],
        srcs("5989", "Adafruit HDC3022 Precision Temperature & Humidity Sensor - STEMMA QT / Qwiic",
             "HDC302x specs, HDC3021 to HDC3022 change on Sept 23, 2024, 1.8V to 5V, four selectable I2C addresses",
             "adafruit-hdc3021-precision-temperature-humidity-sensor", "pinouts", "Adafruit HDC3021/HDC3022: pinouts",
             "VIN, GND, SCL, SDA, RST, ALERT, A0/A1 address jumpers 0x44 to 0x47, power LED",
             "Adafruit-HDC3021-Precision-Temperature-Humidity-Sensor-PCB", "Adafruit HDC3021 Precision Temperature Humidity Sensor.brd",
             "board outline, holes, the 6-pin header and its net names, the sensor position"),
        {"VIN": ("power", "Power in. The product page says 1.8V to 5V power and logic work; give it the same voltage as your microcontroller's logic (guide).", dict(accepts=[1.8, 5.0])),
         "GND": GND,
         "SCL": ("io", "I2C clock. Can use 3-5V logic, 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data. Can use 3-5V logic, 10K pullup (guide).", {}),
         "RST": ("sig_in", "Reset: pulling it low resets the sensor (guide).", {}),
         "ALERT": ("sig_out", "Interrupt output, push-pull, configured over I2C (guide).", dict(drives_v="vcc"))},
        [part("chip", "HDC3022 sensor (Eagle file X1, WSON-8)", "The HDC302x sensor chip (Eagle file X1, 8-pin WSON). Drawn as a box.")],
        {"chip": "X1"}, SENSOR_WIRING,
        sensor_code("Find the HDC3022 on the I2C bus"),
        "find_hdc3022", scan_sketch("HDC3021/HDC3022 breakout.", "Expect 0x44 (0x45-0x47 with the A0/A1 jumpers closed)."),
        note="The Eagle file is the HDC3021 board; the product page says the HDC3022 is the same board with a PTFE filter cover. Header pads are named from the Eagle net names.")

    # ============================================================= 10. SGP41
    add_board(
        "adafruit-sgp41", "Adafruit-SGP41-Gas-Sensor-Breakout-PCB", "Adafruit SGP41 Gas Sensor Breakout rev A.brd",
        {"JP3": ["VIN", "3V", "GND", "SCL", "SDA"]}, {},
        "SGP41 VOC and NOx gas sensor (Adafruit, STEMMA QT)", "sensor",
        "A Sensirion SGP41 multi-pixel MOX gas sensor with VOC and NOx outputs on a STEMMA QT breakout with a 3.3V regulator.",
        ["I2C"],
        [["Sensor", "Sensirion SGP41 MOX gas sensor, one VOC pixel and one NOx pixel (product page)"],
         ["Output", "two raw signals, turned into VOC and NOx Index values on a scale from 1 to 500 by Sensirion's algorithm (product page)"],
         ["I2C address", "0x59 (guide)"],
         ["Supply", "VIN 3.3V or 5V, 3.3V out up to 100mA (guide)"]],
        ["The chip gives raw signals; the 1-500 VOC and NOx Index comes from Sensirion's Gas Index Algorithm in the library. An index of 100 means a typical indoor environment (product page).",
         "Humidity and temperature compensation needs an external sensor: write the RH and temperature to the SGP41 over I2C for better readings (product page).",
         "Like all VOC sensors it varies from unit to unit; calibrate against known sources for precise numbers (product page).",
         "Unlike the CCS811, it does not need I2C clock stretching (product page)."],
        srcs("6455", "Adafruit SGP41 Multi-Pixel Gas Sensor Breakout - VOC & NOx - STEMMA QT / Qwiic",
             "VOC and NOx pixels, Index 1 to 500, humidity compensation note, STEMMA QT",
             "adafruit-sgp41-multi-pixel-gas-sensor-breakout", "pinouts", "Adafruit SGP41 Multi-Pixel Gas Sensor Breakout: pinouts",
             "default address 0x59; VIN, 3.3V (100mA), GND, SCL, SDA, power LED",
             "Adafruit-SGP41-Gas-Sensor-Breakout-PCB", "Adafruit SGP41 Gas Sensor Breakout rev A.brd",
             "board outline, holes, the 5-pin header and its net names, the IC and regulator positions"),
        {"VIN": ("power", "Power in. Give it the same voltage as your microcontroller's logic: 5V for an Arduino, 3.3V for a 3.3V board (guide).", dict(accepts=[3.3, 5.0])),
         "3V": ("power", "3.3V output of the regulator, up to 100mA (guide). Do not feed power into it.", dict(volts=3.3)),
         "GND": GND, "SCL": SCL_QT, "SDA": SDA_QT},
        [part("chip", "SGP41 sensor (Eagle file X1)", "The SGP41 gas sensor chip (Eagle file X1). Drawn as a box."),
         part("regulator", "3.3V regulator (Eagle file U1)", "The 3.3V regulator (Eagle file U1) that makes 3V from VIN.")],
        {"chip": "X1", "regulator": "U1"}, SENSOR_WIRING,
        sensor_code("Find the SGP41 on the I2C bus"),
        "find_sgp41", scan_sketch("SGP41 breakout.", "Expect 0x59."),
        note="Header pads are named from the Eagle net names because the silkscreen is drawn as shapes.")

    print("adafruit batch 6 written")
