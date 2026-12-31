"""Batch: Pololu parts (part 7): sensor carriers. VL53L1X (3415), VL53L3CX (3416), VL53L0X (2490), VL6180X (2489),
VL53L5CX (3417), LIS3MDL (2737), LSM6DS33 (2736), LSM6DSO (2798), LPS22DF (2898), AltIMU-10 v6 (2863).

Facts come from the Pololu product pages; pin names and order from Pololu's labelled pictures (ids named per part).
Sizes come from the product or specs pages. Chips are placed by eye (approximate).

    python tools/gen/batch_pololu_7.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PRODUCT = "https://www.pololu.com/product/"
IMG = "https://a.pololu-files.com/picture/"
BT = 1.6
PCB_GREEN = (0.04, 0.32, 0.10)
UNO = "arduino-uno-r3"


def build(W, H, pads, chips=(), labels=(), parts_at=(), doc="", color=PCB_GREEN):
    """pads: (pid, x, y, ax, ay, male). chips: (name, w, h, d, x, y, label). labels: (text, size, x, y)."""
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb", {color}, 0, .5), 0.0)']
    for k, (pid, x, y, ax, ay, male) in enumerate(pads):
        L.append(f'kit.cyl("pad", 0.85, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        if male:
            L.append(f'kit.male_pin("h{k}", {x:.3f}, {y:.3f}, BT, P["gold"], P["plastic"])')
        L.append(f'kit.pin_anchor("{pid}", {ax:.3f}, {ay:.3f}, BT + 0.8)')
    for nm, w, h, d, x, y, label in chips:
        L.append(f'kit.box("{nm}", {w}, {h}, {d}, {x}, {y}, BT, P["ic"], 0.05)')
        if label:
            L.append(f'fam.chip_text("{label}", {min(w, h) * 0.2:.2f}, {x}, {y}, BT + {d} + 0.01)')
    for text, size, x, y in labels:
        L.append(f'kit.text("{text}", {size}, {x}, {y}, BT + 0.02, P["silk"])')
    for pid, x, y, z in parts_at:
        L.append(f'kit.part_anchor("{pid}", {x}, {y}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def cols(left, right, xl, xr, y0, pitch=2.54, d=3.0):
    """Two-column pads; names top to bottom (None skips a row)."""
    out = []
    for i, nm in enumerate(left):
        if nm:
            y = y0 - i * pitch
            out.append((nm, xl, y, xl - d, y, True))
    for i, nm in enumerate(right):
        if nm:
            y = y0 - i * pitch
            out.append((nm, xr, y, xr + d, y, True))
    return out


def pxpads(items, cx, cy, s, d=3.0, male=True):
    """items: (pid, px, py[, (dx, dy)]) in picture pixels; (cx, cy) = board centre pixel; s = pixels per mm."""
    out = []
    for it in items:
        pid, px, py = it[:3]
        x, y = (px - cx) / s, (cy - py) / s
        if len(it) > 3:
            ax, ay = x + it[3][0], y + it[3][1]
        else:
            ax, ay = x + (d if x > 0 else -d), y
        out.append((pid, round(x, 2), round(y, 2), round(ax, 2), round(ay, 2), male))
    return out


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def specs_src(n, label):
    return S(f"Pololu product {n}: specs page", PRODUCT + f"{n}/specs", "board size, weight, key specs table")


def run(cid, W, H, pads, chips, labels, parts_at, doc, data, pins, sketch_name, sketch, color=PCB_GREEN):
    assert sorted(p[0] for p in pads) == sorted(p["id"] for p in pins), cid
    b = build(W, H, pads, chips, labels, parts_at, doc, color)
    emit(cid, b, dict(data, pins=pins, parts=data["parts"]), sketch_name, sketch)
CAM = [16, 22, 34]

SCAN_SKETCH = """
// I2C scan: prints the address of every device that answers. __NOTE__
// Wiring: VIN -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL. The board level-shifts SDA and SCL to the VIN voltage.
// No library is needed: it uses the Wire library that ships with the Uno core.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("No I2C devices found");
  Serial.println("---");
  delay(2000);
}
"""


def scan(note):
    return SCAN_SKETCH.replace("__NOTE__", note)


I2C_WIRE = [UNO_W("VIN", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]


# ---------------------------------------------------------------- the four-wire-plus ToF carriers (0.5 x 0.7 in)
def tof(cid, num, name, chip, pic, summary, specs, vin, vdd_text, p6name, p6text, gotchas, extra_notes, vdd_v=2.8, vdd_range=(2.6, 3.5)):
    pins = [
        P_("VDD", "VDD", "power", vdd_text, volts=vdd_v),
        P_("VIN", "VIN", "power", f"Main power supply, {vin[0]} V to {vin[1]} V. The SCL and SDA level shifters pull the I2C lines up to this voltage (product page).", accepts=list(vin)),
        P_("GND", "GND", "gnd", "Ground (0 V). Your I2C controller must share it (product page)."),
        P_("SDA", "SDA", "io", "Level-shifted I2C data line: HIGH is VIN, LOW is 0 V (product page)."),
        P_("SCL", "SCL", "io", "Level-shifted I2C clock line: HIGH is VIN, LOW is 0 V (product page)."),
        P_(p6name[0], p6name[0], "sig_in", p6text[0]),
        P_(p6name[1], p6name[1], "io", p6text[1]),
    ]
    data = dict(
        name=f"{chip} time-of-flight distance sensor carrier (Pololu)", category="sensor", summary=summary,
        interfaces=["I2C"], camera=CAM, specs=specs,
        parts=[part("sensor", f"{chip} sensor module", f"ST's FlightSense time-of-flight sensor with an integrated infrared laser (product page). It is a tiny leadless module; the board adds a regulator and I2C level shifters.")],
        gotchas=gotchas,
        model_notes=f"Pin names and order come from Pololu's labelled pinout picture ({pic}): one column of seven holes on the left edge, 0.1 in apart. The carrier size 0.5 x 0.7 in is from the product page / specs page. The sensor module, regulator and mounting holes are placed by eye: approximate. {extra_notes}",
        sources=[S(f"Pololu product {num}: {chip} carrier", PRODUCT + str(num), "pin table, voltage ranges, specs"),
                 specs_src(num, ""),
                 S(f"Pololu {chip} carrier pinout picture ({pic})", IMG + pic + ".1200.jpg", "pin names and order")],
        code=dict(title="I2C bus scan", fqbn="arduino:avr:uno", libraries=[]),
        wiring=I2C_WIRE,
    )
    names = ["VDD", "VIN", "GND", "SDA", "SCL", p6name[0], p6name[1]]
    run(cid, 12.7, 17.78, cols(names, [], -5.08, 5.08, 7.62), [("sensor", 5.0, 2.6, 1.4, 1.6, 0.0, "")],
        [], [("sensor", 1.6, 0.0, BT + 2.2)], f"{chip} carrier (Pololu {num}). Pin order from Pololu's pinout picture ({pic}).",
        data, pins, "i2c_scan", scan(f"The {chip} carrier's default I2C address is given on the product page."))


TOF_GOTCHAS_COMMON = ["The sensor reports the distance to what it sees: keep covers, cables and fingers out of its field of view.",
                      "XSHUT/GPIO pins are pulled up to VDD, not VIN, and are not level-shifted or 5 V tolerant (product page). Many 5 V boards can still drive them by switching between output-low and input.",
                      "Never apply voltage to VDD while VIN is connected."]

tof("pololu-vl53l1x", 3415, "VL53L1X", "VL53L1X", "0J8679",
    "Long-range (up to 4 m) laser distance sensor on a 0.5 x 0.7 in board with a 2.8 V regulator and I2C level shifters.",
    [["Supply (VIN)", "2.8 V to 5.5 V (product page); VDD can be fed 2.6 V to 3.5 V with VIN disconnected"],
     ["Range", "up to 4 m in the dark (long mode), 1 mm resolution; minimum 4 cm (product page)"],
     ["Current", "about 20 mA while ranging, peaks up to 40 mA (product page)"],
     ["I2C address", "0101001b by default (product page)"],
     ["Board", "0.5 in x 0.7 in x 0.085 in (13 mm x 18 mm x 2 mm) (product page)"]],
    (2.8, 5.5), "Regulated 2.8 V output, up to around 100 mA for other parts. Can instead be a 2.6 V to 3.5 V input with VIN left disconnected (product page).",
    ("XSHUT", "GPIO1"),
    ("Active-low shutdown input; the board pulls it up to VDD to keep the sensor on. Driving it low puts the sensor in hardware standby. Not level-shifted, not 5 V-tolerant (product page).",
     "Programmable interrupt output at VDD logic level (open-drain, pulled up to VDD). Not level-shifted (product page)."),
    TOF_GOTCHAS_COMMON + ["Short mode reaches about 130 cm and is the most immune to ambient light; long mode reaches 4 m only in the dark (product page)."],
    "Pin order cross-checked with Pololu's dimension drawing 0J7225 (shared by the L0X/L1X/L3CX/L4CD carriers).")
tof("pololu-vl53l3cx", 3416, "VL53L3CX", "VL53L3CX", "0J10931",
    "Multi-target laser distance sensor reaching 5 m on a 0.5 x 0.7 in board with a regulator and I2C level shifters.",
    [["Supply (VIN)", "2.8 V to 5.5 V (product page); VDD can be fed 2.6 V to 3.5 V with VIN disconnected"],
     ["Range", "maximum 5 m with 1 mm resolution, minimum 10 mm (product page)"],
     ["Board", "0.5 in x 0.7 in x 0.085 in (13 mm x 18 mm x 2 mm) (product page)"]],
    (2.8, 5.5), "Regulated 2.8 V output, up to around 100 mA for other parts. Can instead be a 2.6 V to 3.5 V input with VIN left disconnected (product page).",
    ("XSHUT", "GPIO1"),
    ("Active-low shutdown input; the board pulls it up to VDD to keep the sensor on. Driving it low puts the sensor in hardware standby. Not level-shifted, not 5 V-tolerant (product page).",
     "Programmable interrupt output at VDD logic level. Not level-shifted (product page)."),
    TOF_GOTCHAS_COMMON + ["The VL53L3CX is the multi-target version: it can report more than one object in the beam, unlike the plain VL53L0X (product page title)."],
    "Pin order is the same as the VL53L1X carrier (picture 0J10931 shows the L3CX/L4CD version).")
tof("pololu-vl53l0x", 2490, "VL53L0X", "VL53L0X", "0J7226",
    "Laser distance sensor reaching about 2 m on a 0.5 x 0.7 in board with a regulator and I2C level shifters.",
    [["Supply (VIN)", "2.8 V to 5.5 V (product page); VDD can be fed 2.6 V to 3.5 V with VIN disconnected"],
     ["Range", "up to 2 m (product page)"],
     ["Board", "0.5 in x 0.7 in x 0.085 in (13 mm x 18 mm x 2 mm) (product page)"]],
    (2.8, 5.5), "Regulated 2.8 V output, up to around 100 mA for other parts. Can instead be a 2.6 V to 3.5 V input with VIN left disconnected (product page).",
    ("XSHUT", "GPIO1"),
    ("Active-low shutdown input; the board pulls it up to VDD to keep the sensor on. Driving it low puts the sensor in hardware standby. Not level-shifted, not 5 V-tolerant (product page).",
     "Programmable interrupt output at VDD logic level. Not level-shifted (product page)."),
    TOF_GOTCHAS_COMMON + ["To use several VL53L0X on one bus, hold all but one in reset with XSHUT and give each a new I2C address in turn (the product page links Pololu's application note)."],
    "Pin order from Pololu's pinout picture 0J7226 for the VL53L0X carrier.")
tof("pololu-vl6180x", 2489, "VL6180X", "VL6180X", "0J6786",
    "Short-range (about 10 cm specified) laser proximity and distance sensor on a 0.5 x 0.7 in board with a regulator and I2C level shifters.",
    [["Supply (VIN)", "2.8 V to 5.5 V (product page); VDD can be fed 2.6 V to 3.0 V with VIN disconnected"],
     ["Range", "up to 10 cm specified, up to 60 cm possible with reduced resolution (product page)"],
     ["Board", "0.5 in x 0.7 in x 0.085 in (13 mm x 18 mm x 2 mm) (product page)"]],
    (2.8, 5.5), "Regulated 2.8 V output, up to around 100 mA for other parts. Can instead be a 2.6 V to 3.0 V input with VIN left disconnected (product page).",
    ("GPIO0_CE", "GPIO1"),
    ("Chip-enable input on power-up (silkscreen GPIO0/CE); the board pulls it up to VDD. Driving it low puts the sensor in hardware standby. Can later be reconfigured as an interrupt output. Not level-shifted, not 5 V-tolerant (product page).",
     "Programmable interrupt output at VDD logic level; the VL6180X also drives it low in hardware standby. Not level-shifted (product page)."),
    ["The VL6180X is meant for close targets: only up to 10 cm is specified, and beyond that you trade resolution for range (product page).",
     "GPIO0/CE and GPIO1 are open-drain pulled up to VDD and are not level-shifted or 5 V tolerant.",
     "Never apply voltage to VDD while VIN is connected."],
    "Pin order from Pololu's pinout picture 0J6786.", vdd_range=(2.6, 3.0))

# ---------------------------------------------------------------- VL53L5CX (8 pins)
PINS_L5 = [
    P_("VDD", "VDD", "power", "Regulated 3.3 V output, up to around 100 mA. Can instead be a 2.5 V to 3.6 V input with VIN left disconnected (product page).", volts=3.3),
    P_("VIN", "VIN", "power", "Main power supply, 3.3 V to 5.5 V (product page).", accepts=[3.3, 5.5]),
    P_("GND", "GND", "gnd", "Ground (0 V). Share it with your I2C controller."),
    P_("SDA", "SDA", "io", "Level-shifted I2C data line: HIGH is VIN, LOW is 0 V."),
    P_("SCL", "SCL", "io", "Level-shifted I2C clock line: HIGH is VIN, LOW is 0 V."),
    P_("LPN", "LPn", "sig_in", "Active-low I2C disable input; the board pulls it up to VDD. Low disables I2C (used when changing addresses). Not level-shifted, not 5 V-tolerant (product page)."),
    P_("INT", "INT", "io", "Programmable interrupt output (open-drain, pulled up to VDD). Not level-shifted (product page)."),
    P_("I2C_RST", "I2C_RST", "sig_in", "Active-high I2C reset input, pulled down to GND by the board. High resets the I2C interface (not the whole sensor). Not 5 V-tolerant (product page)."),
]
D_L5 = dict(
    name="VL53L5CX 8x8-zone time-of-flight sensor carrier (Pololu)", category="sensor",
    summary="Multi-zone (4x4 or 8x8) laser distance sensor reaching 4 m on a 0.5 x 0.7 in board with a regulator and I2C level shifters.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Supply (VIN)", "3.3 V to 5.5 V (product page); VDD can be fed 2.5 V to 3.6 V with VIN disconnected"],
           ["Range", "up to 4 m with 1 mm resolution, minimum 20 mm (product page)"],
           ["Zones", "4x4 or 8x8 sensor zones (product page)"],
           ["I2C address", "0101001b by default (product page)"],
           ["Board", "0.5 in x 0.7 in x 0.1 in (13 mm x 18 mm x 3 mm) (product page)"]],
    parts=[part("sensor", "VL53L5CX sensor module", "ST's multi-zone FlightSense time-of-flight sensor with an integrated infrared laser (product page).")],
    gotchas=["Firmware must be uploaded to the sensor on every power-up through I2C, which takes a while at the default bus speed. Run the I2C bus fast (the VL53L8CX variant adds SPI to speed this up, product page).",
             "LPn and INT are pulled up to VDD, I2C_RST is pulled down; none are level-shifted or 5 V-tolerant.",
             "Never apply voltage to VDD while VIN is connected.",
             "I2C_RST sits in a second column of holes at the bottom edge, not in the main column."],
    model_notes="Pin names and order come from Pololu's labelled pinout picture (0J11643): a column of seven holes plus I2C_RST in a second column at the bottom. Size 0.5 x 0.7 in is from the product page. The sensor module is placed by eye: approximate.",
    sources=[S("Pololu product 3417: VL53L5CX carrier", PRODUCT + "3417", "pin table, voltage ranges, specs"), specs_src(3417, ""),
             S("Pololu VL53L5CX carrier pinout picture (0J11643)", IMG + "0J11643.1200.jpg", "pin names and order")],
    code=dict(title="I2C bus scan", fqbn="arduino:avr:uno", libraries=[]), wiring=I2C_WIRE,
)
run("pololu-vl53l5cx", 12.7, 17.78, cols(["VDD", "VIN", "GND", "SDA", "SCL", "LPN", "INT"], [], -5.08, 5.08, 7.62) + [("I2C_RST", -2.54, -7.62, -2.54, -10.6, True)],
    [("sensor", 6.0, 3.4, 1.8, 1.8, 0.0, "")], [], [("sensor", 1.8, 0.0, BT + 2.6)],
    "VL53L5CX carrier (Pololu 3417). Pin order from picture 0J11643.", D_L5, PINS_L5, "i2c_scan", scan("The VL53L5CX's default I2C address is 0101001b (0x29)."))


# ---------------------------------------------------------------- ST I2C/SPI carriers (0.4 x 0.9 in family)
def vdd_vin(vin_lo, vdd_in):
    return [P_("VDD", "VDD", "power", f"Regulated 3.3 V output, almost 150 mA for external parts. Can instead be a {vdd_in} input with VIN left disconnected (product page).", volts=3.3),
            P_("VIN", "VIN", "power", f"Main power supply, {vin_lo} V to 5.5 V. The SCL/SPC and SDA/SDI level shifters pull the I2C/SPI lines up to this level (product page).", accepts=[vin_lo, 5.5]),
            P_("GND", "GND", "gnd", "Ground (0 V). Your I2C or SPI controller must share it (product page).")]


COMMON_BUS = [
    P_("SDA", "SDA/SDI/SDO", "io", "Level-shifted I2C data line and SPI data-in line (SDO in 3-wire SPI mode): HIGH is VIN, LOW is 0 V (product page)."),
    P_("SCL", "SCL/SPC", "io", "Level-shifted I2C/SPI clock line: HIGH is VIN, LOW is 0 V (product page)."),
]


def sa_cs(sa, sa_text):
    return [P_(sa, sa.replace("_", "/"), "io", sa_text),
            P_("CS", "CS", "sig_in", "SPI chip select, pulled up to VDD so I2C mode is the default; drive it low to start SPI (product page). Not level-shifted.")]


def st_data(name, cat, summary, specs, chip_name, chip_text, gotchas, notes, num, pic, extra_src=()):
    return dict(name=name, category=cat, summary=summary, interfaces=["I2C", "SPI"], camera=CAM, specs=specs,
                parts=[part("sensor", chip_name, chip_text)], gotchas=gotchas, model_notes=notes,
                sources=[S(f"Pololu product {num}", PRODUCT + str(num), "pin table, voltage ranges, I2C address, specs"), specs_src(num, ""),
                         S(f"Pololu labelled picture ({pic})", IMG + pic + ".1200.jpg", "pin names and order")] + list(extra_src),
                code=dict(title="I2C bus scan", fqbn="arduino:avr:uno", libraries=[]), wiring=I2C_WIRE)


# LIS3MDL
PINS_MDL = vdd_vin(2.5, "3.3 V") + COMMON_BUS + sa_cs("SDO_SA1", "SPI data-out line in 4-wire mode (HIGH is VDD) and the I2C address select SA1, pulled up to VDD through 10 kOhm: address 0011110b by default, 0011100b if driven low. Not level-shifted (product page).") + [
    P_("DRDY", "DRDY", "sig_out", "Data-ready output, 3.3 V logic level, high when magnetic data can be read. Not level-shifted (product page).", drives_v=3.3),
    P_("INT", "INT", "sig_out", "Programmable interrupt, a 3.3 V logic output. Not level-shifted (product page).", drives_v=3.3)]
D_MDL = st_data("LIS3MDL magnetometer carrier (Pololu)", "sensor", "Three-axis magnetometer (compass) on a 0.4 x 0.9 in board with a 3.3 V regulator and I2C level shifters.",
    [["Supply (VIN)", "2.5 V to 5.5 V (product page)"], ["Supply current", "3 mA (product page)"],
     ["Range", "+-4, +-8, +-12 or +-16 gauss (configurable) (product page)"], ["I2C address", "0011110b by default, 0011100b with SA1 low (product page)"],
     ["Board", "0.4 in x 0.9 in x 0.1 in (10 x 23 mm x 3 mm) (product page)"]],
    "LIS3MDL magnetometer", "ST's three-axis digital magnetic sensor with I2C and SPI (product page).",
    ["Only SCL and SDA are level-shifted. SDO/SA1, CS, DRDY and INT run at 3.3 V logic and are not 5 V tolerant (product page).",
     "The pad marked SDO/SA1 sets the I2C address bit as well as being the SPI data-out line.",
     "Never feed VDD while VIN is connected."],
    "Pin order from Pololu's labelled top view (picture 0J7027): one column of nine holes at 0.1 in. Size 0.4 x 0.9 in is from the product page. The sensor and regulator are placed by eye: approximate.", 2737, "0J7027")
run("pololu-lis3mdl", 10.16, 22.86, cols(["VDD", "VIN", "GND", "SDA", "SCL", "SDO_SA1", "CS", "DRDY", "INT"], [], -3.56, 3.56, 10.16),
    [("sensor", 2.0, 2.0, 0.9, 2.2, -4.5, "")], [], [("sensor", 2.2, -4.5, BT + 1.5)], "LIS3MDL magnetometer carrier (Pololu 2737).", D_MDL, PINS_MDL, "i2c_scan",
    scan("The LIS3MDL answers at 0x1E (0011110b) by default, or 0x1C with SA1 low."))

# LSM6DS33 carrier
PINS_D33 = vdd_vin(2.5, "3.3 V") + COMMON_BUS + sa_cs("SDO_SA0", "SPI data-out line in 4-wire mode (HIGH is VDD) and the I2C address select SA0, pulled up to VDD through 10 kOhm: address 1101011b by default, 1101010b if driven low. Not level-shifted (product page).") + [
    P_("INT2", "INT2", "sig_out", "Programmable interrupt 2, a 3.3 V logic output. Not level-shifted (product page).", drives_v=3.3),
    P_("INT1", "INT1", "sig_out", "Programmable interrupt 1, a 3.3 V logic output. Not level-shifted (product page).", drives_v=3.3)]
D_D33 = st_data("LSM6DS33 accelerometer and gyro carrier (Pololu)", "sensor", "Three-axis accelerometer plus three-axis gyroscope on a 0.4 x 0.9 in board with a regulator and I2C level shifters.",
    [["Supply (VIN)", "2.5 V to 5.5 V (product page)"], ["Supply current", "2 mA (product page)"], ["I2C address", "1101011b by default, 1101010b with SA0 low (product page)"],
     ["Board", "0.4 in x 0.9 in x 0.1 in (10 x 23 mm x 3 mm) (product page)"]],
    "LSM6DS33 IMU", "ST's three-axis accelerometer and three-axis gyroscope with I2C and SPI (product page).",
    ["Only SCL and SDA are level-shifted; INT1, INT2, CS and SDO/SA0 are 3.3 V logic and not 5 V tolerant (product page).",
     "The LSM6DS33 is not the LSM6DSO: the v6 MinIMU and the LSM6DSO carrier use the newer chip with a different register map.",
     "Never feed VDD while VIN is connected."],
    "Pin order from Pololu's labelled top view (picture 0J7022): one column of nine holes at 0.1 in. Size 0.4 x 0.9 in is from the product page. The sensor and regulator are placed by eye: approximate.", 2736, "0J7022")
run("pololu-lsm6ds33", 10.16, 22.86, cols(["VDD", "VIN", "GND", "SDA", "SCL", "SDO_SA0", "CS", "INT2", "INT1"], [], -3.56, 3.56, 10.16),
    [("sensor", 3.0, 3.0, 0.9, 2.2, 3.0, "")], [], [("sensor", 2.2, 3.0, BT + 1.5)], "LSM6DS33 carrier (Pololu 2736).", D_D33, PINS_D33, "i2c_scan",
    scan("The LSM6DS33 answers at 0x6B (1101011b) by default, or 0x6A with SA0 low."))

# LSM6DSO carrier (second column with auxiliary pins)
PINS_D6 = vdd_vin(1.8, "1.8 V to 3.3 V") + COMMON_BUS + sa_cs("SDO_SA0", "SPI data-out line in 4-wire mode (HIGH is VDD) and the I2C address select SA0, pulled up to VDD through 10 kOhm: address 1101011b by default, 1101010b if driven low. Not level-shifted (product page).") + [
    P_("INT2_DEN", "INT2/DEN", "io", "Programmable interrupt 2 (3.3 V logic); can also be a data-enable trigger input or, in sensor-hub Mode 2, a data-ready input (MDRDY). Not level-shifted (product page)."),
    P_("INT1", "INT1", "sig_out", "Programmable interrupt 1, a 3.3 V logic output. Not level-shifted (product page).", drives_v=3.3),
    P_("GND_2", "GND", "gnd", "Ground, the second GND pad on the right-hand side (same net)."),
    P_("SDX", "SDx", "io", "Mode 2: I2C master data line (MSDA). Mode 3/4: auxiliary SPI data-in (SDI). Not level-shifted (product page)."),
    P_("SCX", "SCx", "io", "Mode 2: I2C master clock line (MSCL). Mode 3/4: auxiliary SPI clock (SCK). Not level-shifted (product page)."),
    P_("SDO_AUX", "SDO_Aux", "io", "Mode 3/4: auxiliary SPI data-out line in 4-wire mode. Not level-shifted (product page)."),
    P_("OCS_AUX", "OCS_Aux", "io", "Mode 3/4: auxiliary SPI chip select, pulled up by default. Not level-shifted (product page).")]
D_D6 = st_data("LSM6DSO accelerometer and gyro carrier (Pololu)", "sensor", "Three-axis accelerometer plus gyroscope with a sensor-hub auxiliary bus, on a 0.5 x 0.9 in board with a regulator and I2C level shifters.",
    [["Supply (VIN)", "1.8 V to 5.5 V (product page)"], ["Supply current", "1 mA (product page)"], ["I2C address", "1101011b by default, 1101010b with SA0 low (product page)"],
     ["Board", "0.5 in x 0.9 in x 0.1 in (13 x 23 mm x 3 mm) (product page)"]],
    "LSM6DSO IMU", "ST's three-axis accelerometer and gyroscope with I2C, I3C and SPI and a sensor-hub auxiliary interface (product page).",
    ["Only SCL and SDA are level-shifted; every other pin, including the auxiliary SDx/SCx/SDO_Aux/OCS_Aux pins, is 3.3 V logic and not 5 V tolerant (product page).",
     "The right-hand column holds a second ground and the auxiliary bus used for external sensors in sensor-hub modes.",
     "It uses the same I2C addresses as the LSM6DS33 carrier but has a different register map: check WHO_AM_I before reusing code."],
    "Pin names and positions come from Pololu's labelled top view (picture 0J11769): nine holes on the left and five on the right, 0.4 in apart. Size 0.5 x 0.9 in is from the product page. The IC and regulator are placed by eye: approximate.", 2798, "0J11769")
run("pololu-lsm6dso", 12.7, 22.86,
    cols(["VDD", "VIN", "GND", "SDA", "SCL", "SDO_SA0", "CS", "INT2_DEN", "INT1"], [None, None, "GND_2", "SDX", "SCX", "SDO_AUX", "OCS_AUX"], -5.08, 5.08, 10.16),
    [("sensor", 3.0, 3.0, 0.9, 1.0, 2.0, "")], [], [("sensor", 1.0, 2.0, BT + 1.5)], "LSM6DSO carrier (Pololu 2798).", D_D6, PINS_D6, "i2c_scan",
    scan("The LSM6DSO answers at 0x6B (1101011b) by default, or 0x6A with SA0 low."))

# LPS22DF carrier
PINS_PS = vdd_vin(1.8, "1.8 V to 3.3 V") + COMMON_BUS + sa_cs("SDO_SA0", "SPI data-out line in 4-wire mode (HIGH is VDD) and the I2C address select SA0, pulled up to VDD through 10 kOhm: address 1011101b by default, 1011100b if driven low. Not level-shifted (product page).") + [
    P_("INT_DRDY", "INT_DRDY", "sig_out", "Programmable interrupt / data-ready indicator, a 3.3 V logic output. Not level-shifted (product page).", drives_v=3.3)]
D_PS = st_data("LPS22DF pressure and altitude sensor carrier (Pololu)", "sensor", "Barometric pressure sensor (260 to 1260 mbar) on a 0.4 x 0.8 in board with a regulator and I2C level shifters.",
    [["Supply (VIN)", "1.8 V to 5.5 V (product page)"], ["Supply current", "1 mA (product page)"], ["Pressure range", "260 mbar to 1260 mbar (26 kPa to 126 kPa), 24-bit reading (product page)"],
     ["I2C address", "1011101b by default, 1011100b with SA0 low (product page)"], ["Board", "0.4 in x 0.8 in x 0.1 in (10 x 20 mm x 3 mm) (product page)"]],
    "LPS22DF pressure sensor", "ST's absolute digital barometer in a small LGA package (product page).",
    ["Only SCL and SDA are level-shifted; SDO/SA0, CS and INT_DRDY are 3.3 V logic and not 5 V tolerant (product page).",
     "It uses the same I2C address as earlier ST pressure sensors but some registers differ, so LPS25H code will not work unchanged (product page).",
     "Never feed VDD while VIN is connected."],
    "Pin order from Pololu's pinout picture (0J12150): one column of eight holes at 0.1 in. Size 0.4 x 0.8 in is from the product page. The sensor and regulator are placed by eye: approximate.", 2898, "0J12150")
run("pololu-lps22df", 10.16, 20.32, cols(["VDD", "VIN", "GND", "SDA", "SCL", "SDO_SA0", "CS", "INT_DRDY"], [], -3.56, 3.56, 8.89),
    [("sensor", 2.0, 2.0, 0.9, 2.2, -2.5, "")], [], [("sensor", 2.2, -2.5, BT + 1.5)], "LPS22DF carrier (Pololu 2898).", D_PS, PINS_PS, "i2c_scan",
    scan("The LPS22DF answers at 0x5D (1011101b) by default, or 0x5C with SA0 low."))

# AltIMU-10 v6
PINS_ALT = [
    P_("SCL", "SCL", "io", "Level-shifted I2C clock line: HIGH is VIN, LOW is 0 V (product page)."),
    P_("SDA", "SDA", "io", "Level-shifted I2C data line: HIGH is VIN, LOW is 0 V (product page)."),
    P_("GND", "GND", "gnd", "Ground (0 V). Your I2C controller must share it (product page)."),
    P_("VIN", "VIN", "power", "Main power supply, 2.5 V to 5.5 V (product page).", accepts=[2.5, 5.5]),
    P_("VDD", "VDD", "power", "Regulated 3.3 V output (about 150 mA) when VIN is above 3.3 V. With VIN left open it can instead be fed 2.5 V to 3.3 V directly. Never feed VDD while VIN is connected, never above 3.6 V (product page).", volts=3.3),
    P_("SA0", "SA0", "sig_in", "3.3 V-logic input that sets the I2C addresses of all three ICs; pulled high through 10 kOhm. Not level-shifted, not 5 V-tolerant (product page)."),
]
D_ALT = dict(
    name="AltIMU-10 v6 gyro, accelerometer, compass and altimeter (Pololu)", category="sensor",
    summary="Ten degrees of freedom on a 1.0 x 0.5 in board: LSM6DSO gyro and accelerometer, LIS3MDL compass and LPS22DF barometer on one I2C bus.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Supply (VIN)", "2.5 V to 5.5 V (product page)"], ["Supply current", "5 mA (product page)"],
           ["Barometer", "24-bit pressure reading, 260 mbar to 1260 mbar (26 kPa to 126 kPa) (product page)"],
           ["I2C addresses (default / SA0 low)", "LSM6DSO 1101011b / 1101010b; LIS3MDL 0011110b / 0011100b; LPS22DF 1011101b / 1011100b (product page)"],
           ["Board", "1.0 in x 0.5 in x 0.1 in (25 x 13 mm x 3 mm) (product page)"]],
    parts=[part("gyro_accel", "LSM6DSO gyro and accelerometer", "ST's three-axis accelerometer and gyro (product page)."),
           part("mag", "LIS3MDL magnetometer", "ST's three-axis compass sensor (product page)."),
           part("baro", "LPS22DF barometer", "ST's absolute pressure sensor for altitude estimates (product page).")],
    gotchas=["The CS, data-ready and interrupt pins of the three chips are not broken out, so there is no SPI on the AltIMU-10 v6 (product page).",
             "One SA0 pad switches all three addresses at once, so you can fit only two AltIMU boards on one bus (product page).",
             "Never supply voltage to VDD while VIN is connected, and never more than 3.6 V."],
    model_notes="Pin names and order come from Pololu's pinout picture (0J12185): five holes in a column (SCL, SDA, GND, VIN, VDD) and SA0 in a second column beside GND, same as the MinIMU-9 v6. Size 1.0 x 0.5 in is from the product page. The three sensors are placed by eye: approximate.",
    sources=[S("Pololu product 2863: AltIMU-10 v6", PRODUCT + "2863", "pin table, ranges, addresses, size"), specs_src(2863, ""),
             S("Pololu AltIMU-10 v6 pinout picture (0J12185)", IMG + "0J12185.1200.jpg", "pin names and order")],
    code=dict(title="I2C bus scan", fqbn="arduino:avr:uno", libraries=[]), wiring=I2C_WIRE,
)
run("pololu-altimu-10-v6", 25.4, 12.7,
    [("SCL", -11.6, 5.08, -14.6, 5.08, True), ("SDA", -11.6, 2.54, -14.6, 2.54, True), ("GND", -11.6, 0.0, -14.6, 0.0, True),
     ("VIN", -11.6, -2.54, -14.6, -2.54, True), ("VDD", -11.6, -5.08, -14.6, -5.08, True), ("SA0", -9.06, 0.0, -9.06, -3.0, True)],
    [("gyro_accel", 3.0, 3.0, 0.9, -2.0, 3.5, ""), ("mag", 2.0, 2.0, 0.9, 2.5, -2.0, ""), ("baro", 2.5, 2.5, 0.8, 10.0, 3.0, "")], [],
    [("gyro_accel", -2.0, 3.5, BT + 1.6), ("mag", 2.5, -2.0, BT + 1.4), ("baro", 10.0, 3.0, BT + 1.4)],
    "AltIMU-10 v6 (Pololu 2863). Pin order from Pololu's pinout picture (0J12185).", D_ALT, PINS_ALT, "i2c_scan",
    scan("The three chips answer at 0x6B, 0x1E and 0x5D by default (1101011b, 0011110b, 1011101b), or 0x6A, 0x1C and 0x5C with SA0 low."))
