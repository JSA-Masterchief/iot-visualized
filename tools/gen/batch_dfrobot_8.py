"""Batch: DFRobot Gravity and Fermion sensors and modules, part 8 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table. Where the wiki gives pin numbers, those numbers are used; where it gives only a list,
that order is used and the model_notes say so. Board outlines are the sizes the wiki gives. Headers, chips, housings
and probes are simple shapes placed by eye: no DFRobot drawing with their positions was used.

    python tools/gen/batch_dfrobot_8.py      (from tools/gen; writes components/<id>/)
"""
from common import S, pin, part, emit as _emit


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor in the body lines gets one at the board centre."""
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 4.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)

WIKI = "https://wiki.dfrobot.com/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BLACK = "(0.02, 0.02, 0.025)"
BT = 1.6


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def U(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def board_build(doc, w, h, rows, body, parts_at, holes=(), colour=BLACK):
    """A PCB w x h mm (centred on the origin), header rows, body lines, then the part anchors."""
    lines = [
        '"""' + doc + '"""',
        "import kit, fam",
        "kit.start()",
        "P = kit.palette()",
        "BT = 1.6",
        "fam.board(%s, %s, BT, %s, holes=%r, hole_r=1.6)" % (w, h, colour, list(holes)),
    ]
    for r in rows:
        lines.append("fam.header_row(%r, %s, %s, BT, direction=%r, label_side=%s, label_text=%r)"
                     % (r["pins"], r["x"], r["y"], r.get("dir", "x"), r["side"], r.get("text", {})))
    lines += body
    for pid, x, y, z in parts_at:
        lines.append('kit.part_anchor("%s", %s, %s, %s)' % (pid, x, y, z))
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


I2C_SCAN = """
// Scan the I2C bus and print the address of every device that answers.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found 0x");
      if (addr < 16) {
        Serial.print("0");
      }
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("no devices found");
  }
  Serial.println("---");
  delay(3000);
}
"""

# ---------------------------------------------------------------- 1. SEN0392 SGP40 VOC sensor, Fermion breakout (4 pins)
SGP_BUILD = board_build(
    "DFRobot Fermion SGP40 VOC air quality sensor breakout (SEN0392). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 18 x 11.5 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order.\n"
    "The sensor package is a simple box placed by eye.",
    18.0, 11.5,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-4.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"})],
    ['kit.box("voc_chip", 3.0, 3.0, 1.0, 0.0, 1.5, BT, P["ic"], 0.1)',
     'kit.box("vent_lid", 2.5, 2.5, 0.6, 0.0, 1.5, BT + 1.0, P["mesh"], 0.0)'],
    [("sensor", 0.0, 1.5, BT + 1.6)],
)
SGP_PINS = [
    P_("VCC", "VCC", "power", "Power supply, 3.3 V to 5 V (wiki pin 1, '+'; specification table: Power Supply 3.3V~5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2, '-')."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
]
SGP_DATA = dict(
    name="DFRobot Fermion SGP40 VOC air quality sensor breakout (SEN0392)", category="sensor",
    summary="An 18 x 11.5 mm SGP40 breakout on I2C. It gives a VOC index from 0 to 500 for the air around it.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Power supply", "3.3 V to 5 V (wiki)"],
           ["Operating current", "2.6 mA (wiki)"],
           ["Preheat time", "10 s (wiki)"],
           ["Response time", "2 to 3 s (wiki)"],
           ["Communication", "I2C, address 0x59 (wiki)"],
           ["Operating temperature", "-10 C to 50 C (wiki)"],
           ["Storage temperature", "5 C to 30 C (wiki)"],
           ["Operating humidity", "0 to 90 % RH (wiki)"],
           ["VOC index", "0 to 500 (wiki)"],
           ["Measuring range", "0 to 1000 ppm ethanol equivalent (wiki)"],
           ["Dimension", "18 x 11.5 mm (wiki)"]],
    pins=SGP_PINS,
    parts=[part("sensor", "SGP40 VOC sensor", "The volatile organic compound sensor named in the wiki title. The wiki gives a 10 s preheat before readings settle."),
           part("vent_lid", "Sensor cover", "The cover over the sensing element with its vent. Drawn as a simple shape; the wiki gives no drawing of it.")],
    gotchas=["The wiki gives a preheat time of 10 s and a response time of 2 to 3 s. Wait for the preheat before you trust the first readings.",
             "The wiki gives a storage temperature of 5 C to 30 C, which is narrower than the operating range of -10 C to 50 C. Keep the module in that storage range.",
             "The wiki gives the I2C address as 0x59. The scan in the sketch should show it.",
             "The output is a VOC index from 0 to 500, not a concentration. The wiki gives the measuring range in ppm of ethanol equivalent."],
    model_notes="Board size (18 x 11.5 mm), supply range, current, preheat and response times, I2C address, temperature, storage and humidity ranges, VOC index range, measuring range and the four pin names and numbers are from the wiki's specification table and pinout table. The sensor and cover are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0392 SGP40 Fermion wiki", WIKI + "sen0392/", "specs (3.3 to 5 V, 2.6 mA, 10 s preheat, 2 to 3 s response, I2C 0x59, -10 to 50 C, storage 5 to 30 C, 0 to 90 %RH, VOC index 0 to 500, 0 to 1000 ppm ethanol equivalent, 18 x 11.5 mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-sgp40-voc-fermion", SGP_BUILD, SGP_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 2. SEN0331 SHT31 temperature and humidity, Fermion (4 pins)
SHT31_BUILD = board_build(
    "DFRobot Fermion SHT31 digital temperature and humidity sensor (SEN0331). Units: mm. Z up, board bottom at z=0.\n"
    "Outline 19 x 16 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's list order (SDA, SCL,\n"
    "GND, VCC). The sensor chip is a simple box.",
    19.0, 16.0,
    [dict(pins=["SDA", "SCL", "GND", "VCC"], x=-3.81, y=-6.0, side=1,
          text={"SDA": "SDA", "SCL": "SCL", "GND": "GND", "VCC": "VCC"})],
    ['kit.box("sht_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.1)],
)
SHT31_PINS = [
    P_("SDA", "SDA", "io", "I2C data line (wiki pinout table: SDA, Data line)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pinout table: SCL, Clock Line)."),
    P_("GND", "GND", "gnd", "Ground (wiki pinout table: GND, Negative)."),
    P_("VCC", "VCC", "power", "Power, 2.15 V to 5.5 V (wiki pinout table: VCC, Positive; specification table: 2.15~5.5V).", accepts=[2.15, 5.5]),
]
SHT31_DATA = dict(
    name="DFRobot Fermion SHT31 digital temperature and humidity sensor (SEN0331)", category="sensor",
    summary="A 19 x 16 mm SHT31 module on I2C. It reads humidity from 0 to 100 % RH and temperature from -40 to 125 C.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "2.15 V to 5.5 V (wiki)"],
           ["Operating current", "less than 1.5 mA (wiki)"],
           ["Humidity accuracy", "+/-2 % RH (wiki)"],
           ["Humidity range", "0 to 100 % RH (wiki)"],
           ["Temperature accuracy", "+/-0.2 C (wiki)"],
           ["Temperature range", "-40 C to 125 C (wiki)"],
           ["Communication", "I2C (wiki)"],
           ["Outline dimension", "19 x 16 mm (wiki)"]],
    pins=SHT31_PINS,
    parts=[part("sensor", "SHT31 sensor chip", "The Sensirion temperature and humidity chip named in the wiki title. The wiki gives +/-0.2 C and +/-2 % RH accuracy.")],
    gotchas=["The wiki gives 2.15 V to 5.5 V for the supply. The Uno's 5 V pin is inside that range.",
             "The wiki gives 0 to 100 % RH and -40 C to 125 C. Readings outside those ranges are not covered by the accuracy figures.",
             "The wiki gives I2C as the interface but no address. Run the scan in the sketch first and use the address it prints.",
             "The wiki's pinout is a list without pin numbers. The model follows the list order: SDA, SCL, GND, VCC."],
    model_notes="Outline (19 x 16 mm), supply range, current, accuracies and ranges, interface and the four pin names are from the wiki's specification table and pinout table. The wiki gives the pinout as a list, so the header order follows that list. The chip is a simple box placed by eye.",
    sources=[S("DFRobot SEN0331 SHT31 Fermion wiki", WIKI + "sen0331/", "specs (2.15 to 5.5 V, less than 1.5 mA, +/-2 % RH, 0 to 100 % RH, +/-0.2 C, -40 to 125 C, I2C, 19 x 16 mm), pinout table (SDA, SCL, GND, VCC)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-sht31-fermion", SHT31_BUILD, SHT31_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 3. SEN0321 electrochemical ozone sensor, I2C (4 pins)
O3_BUILD = board_build(
    "DFRobot Gravity I2C electrochemical ozone sensor, 0 to 10 ppm (SEN0321). Units: mm. Z up, board bottom at z=0.\n"
    "Board 27 x 37 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "sensing cell and the interface board are simple shapes placed by eye.",
    27.0, 37.0,
    [dict(pins=["SDA", "SCL", "GND", "VCC"], x=-3.81, y=-15.5, side=1,
          text={"SDA": "SDA", "SCL": "SCL", "GND": "GND", "VCC": "VCC"})],
    ['kit.cyl("ozone_cell", 7.0, 9.0, 0.0, 6.0, BT, P["steel"], 32)',
     'kit.box("interface_board", 22.0, 14.0, 1.0, 0.0, 2.0, BT, P["pcb"], 0.2)'],
    [("cell", 0.0, 6.0, BT + 9.0), ("board", 0.0, 2.0, BT + 1.2)],
)
O3_PINS = [
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 1: IIC System Data Line)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 2: IIC System Clock Line)."),
    P_("GND", "GND", "gnd", "Ground (wiki pin 3)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5.5 V DC (wiki pin 4; specification table: Operating Voltage 3.3 to 5.5V DC).", accepts=[3.3, 5.5]),
]
O3_DATA = dict(
    name="DFRobot Gravity I2C electrochemical ozone sensor, 0 to 10 ppm (SEN0321)", category="sensor",
    summary="A 27 x 37 mm electrochemical ozone sensor with an I2C output. It measures 0 to 10 ppm with a resolution of 0.01 ppm.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Gas detected", "Ozone (wiki)"],
           ["Operating voltage", "3.3 to 5.5 V DC (wiki)"],
           ["Output signal", "I2C (wiki)"],
           ["Measurement range", "0 to 10 ppm (wiki)"],
           ["Resolution", "0.01 ppm (10 ppb) (wiki)"],
           ["Preheat time", "3 minutes (wiki)"],
           ["Response time", "90 seconds or less (wiki)"],
           ["Recovery time", "90 seconds or less (wiki)"],
           ["Operating temperature", "-20 C to 50 C (wiki)"],
           ["Operating humidity", "15 to 95 % RH, no condensation (wiki)"],
           ["Lifetime", "more than 2 years in air (wiki)"],
           ["Board dimension", "27 mm x 37 mm (wiki)"]],
    pins=O3_PINS,
    parts=[part("cell", "Electrochemical ozone cell", "The sensing cell that reacts with ozone. The wiki says it is electrochemical and gives a lifetime of more than 2 years in air."),
           part("board", "Interface board", "The board that turns the cell signal into I2C. The wiki gives no detail of its circuit.")],
    gotchas=["The wiki gives a 3 minute preheat. Wait for it before you use the first readings.",
             "The wiki gives a lifetime of more than 2 years in air. Plan a replacement on that schedule.",
             "The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints.",
             "The wiki gives a range of 0 to 10 ppm. Readings above that are outside the stated range."],
    model_notes="Board size (27 x 37 mm), supply, output, range, resolution, preheat, response and recovery times, temperature, humidity, lifetime and the four pin names and numbers are from the wiki's specification table and pinout table. The cell and interface board are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0321 ozone sensor wiki", WIKI + "sen0321/", "specs (ozone, 3.3 to 5.5 V DC, I2C, 0 to 10 ppm, 0.01 ppm, 3 min preheat, 90 s response and recovery, -20 to 50 C, 15 to 95 % RH, more than 2 years, 27 mm x 37 mm), pinout table (1 SDA, 2 SCL, 3 GND, 4 VCC)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-ozone-o3-i2c", O3_BUILD, O3_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 4. SEN0378 VL53L3CX time-of-flight, Fermion (6 pins)
TOF3_BUILD = board_build(
    "DFRobot Fermion VL53L3CX time-of-flight distance sensor breakout (SEN0378). Units: mm. Z up, board bottom at z=0.\n"
    "Board 18 x 15 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "emitter and receiver window is a simple box placed by eye.",
    18.0, 15.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA", "XSHUT", "GPIO1"], x=-6.35, y=-6.0, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "SCL", "SDA": "SDA", "XSHUT": "XSHUT", "GPIO1": "GPIO1"})],
    ['kit.box("tof_chip", 4.0, 4.0, 1.2, 0.0, 1.0, BT, P["ic"], 0.1)',
     'kit.box("window", 9.0, 2.0, 0.4, 0.0, 4.5, BT, P["plastic"], 0.1)'],
    [("sensor", 0.0, 1.0, BT + 1.6)],
)
TOF3_PINS = [
    P_("VCC", "+", "power", "Power+ (wiki pin 1). Specification table: power supply 3.3V~5V.", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Power- (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
    P_("XSHUT", "XSHUT", "ctl", "Reset (wiki pin 5). The wiki gives no further detail for this breakout."),
    P_("GPIO1", "GPIO1", "sig_out", "Interrupt output (wiki pin 6)."),
]
TOF3_DATA = dict(
    name="DFRobot Fermion VL53L3CX time-of-flight distance sensor (SEN0378)", category="sensor",
    summary="An 18 x 15 mm laser ranging breakout on I2C. It measures from 25 to 3000 mm with a 940 nm invisible laser.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Power supply", "3.3 V to 5 V (wiki)"],
           ["Operating current", "5 mA (wiki)"],
           ["Detection range", "25 to 3000 mm (wiki)"],
           ["Emitter", "940 nm invisible laser (VCSEL) (wiki)"],
           ["Field of view", "25 degrees (wiki)"],
           ["I2C address", "0x29 (wiki)"],
           ["Operating temperature", "-20 C to 85 C (wiki)"],
           ["Dimension", "18 x 15 mm (wiki)"]],
    pins=TOF3_PINS,
    parts=[part("sensor", "VL53L3CX ranging chip", "The time-of-flight chip named in the wiki title. It sends a 940 nm invisible laser pulse and times its return."),
           part("window", "Emitter and receiver window", "The window the laser leaves through and the receiver looks through. Drawn as a simple box.")],
    gotchas=["The wiki gives an I2C address of 0x29. Use that address in your code, and check it with the scan.",
             "The wiki gives 25 to 3000 mm and a 25 degree field of view. Objects outside the cone are not seen.",
             "The wiki's pins XSHUT and GPIO1 are not used in the example. XSHUT is a reset line; GPIO1 is an interrupt output.",
             "The wiki gives the 940 nm laser as invisible. Do not look into the window at close range."],
    model_notes="Board size (18 x 15 mm), supply range, current, detection range, wavelength, field of view, I2C address, temperature range and the six pin names and numbers are from the wiki's specification table and pinout table. The chip and window are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0378 VL53L3CX Fermion wiki", WIKI + "sen0378/", "specs (3.3 to 5 V, 5 mA, 25 to 3000 mm, 940 nm VCSEL, 25 degrees, I2C 0x29, -20 to 85 C, 18 x 15 mm), pinout table (1 +, 2 -, 3 SCL, 4 SDA, 5 XSHUT, 6 GPIO1)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-vl53l3cx-tof", TOF3_BUILD, TOF3_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 5. SEN0364 AS7341 visible light sensor, Gravity (4 pins)
AS_BUILD = board_build(
    "DFRobot Gravity AS7341 11-channel visible light sensor (SEN0364). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 22 x 20 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "sensor window and chip are simple shapes placed by eye.",
    22.0, 20.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-7.5, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "SCL", "SDA": "SDA"})],
    ['kit.box("spectral_chip", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("window", 6.0, 3.0, 0.4, 0.0, 4.5, BT, P["plastic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.2)],
)
AS_PINS = [
    P_("VCC", "+", "power", "Positive, 3.3 V to 5 V (wiki pin 1; specification table: power supply 3.3V~5V).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Negative (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
]
AS_DATA = dict(
    name="DFRobot Gravity AS7341 11-channel visible light sensor (SEN0364)", category="sensor",
    summary="A 22 x 20 mm eight-band spectral light sensor on I2C. It reads eight visible colour channels from 405 to 690 nm.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Power supply", "3.3 V to 5 V (wiki)"],
           ["Visible light channels", "F1 405-425 nm, F2 435-455 nm, F3 470-490 nm, F4 505-525 nm, F5 545-565 nm, F6 580-600 nm, F7 620-640 nm, F8 670-690 nm (wiki)"],
           ["Operating current (LED off)", "less than 5 mA (wiki)"],
           ["LED driving current", "class 1 to 20 (4 to 42 mA) (wiki)"],
           ["I2C address", "0x39 (wiki)"],
           ["Operating temperature", "-30 C to 85 C (wiki)"],
           ["Operating humidity", "5 % to 85 % RH (wiki)"],
           ["Dimension", "22 x 20 mm (wiki)"]],
    pins=AS_PINS,
    parts=[part("sensor", "AS7341 spectral chip", "The eight-channel spectral sensor named in the wiki title. The wiki lists the eight channel bands F1 to F8."),
           part("window", "Sensor window", "The window the light enters through. Drawn as a simple box; the wiki gives no drawing of it.")],
    gotchas=["The wiki gives the I2C address as 0x39. Check it with the scan before you write code to it.",
             "The wiki gives the LED driving current as class 1 to 20, which is 4 to 42 mA. Use the lowest current that gives a reading.",
             "The wiki gives the channels as bands, not as calibrated colours. Calibrate with known light sources before you name a colour.",
             "The wiki gives -30 C to 85 C as the operating range and 5 % to 85 % RH as the humidity range."],
    model_notes="Board size (22 x 20 mm), supply, channel bands, current, LED current class, I2C address, temperature and humidity ranges and the four pin names and numbers are from the wiki's specification table and pinout table. The chip and window are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0364 AS7341 Gravity wiki", WIKI + "sen0364/", "specs (3.3 to 5 V, F1 to F8 bands, less than 5 mA, class 1 to 20 (4 to 42 mA), I2C 0x39, -30 to 85 C, 5 to 85 %RH, 22 x 20 mm), pinout table (1 +, 2 -, 3 SCL, 4 SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-as7341-i2c", AS_BUILD, AS_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 6. SEN0374 BNO055 9-axis sensor, Fermion (5 pins)
BNO_BUILD = board_build(
    "DFRobot Fermion BNO055 intelligent 9-axis sensor breakout (SEN0374). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 19 x 21 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's list order (VCC, GND,\n"
    "SCL, SDA, INT). The sensor chip is a simple box.",
    19.0, 21.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA", "INT"], x=-5.08, y=-8.5, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "SCL", "SDA": "SDA", "INT": "INT"})],
    ['kit.box("imu_chip", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.3)],
)
BNO_PINS = [
    P_("VCC", "+", "power", "Power, 3.3 V to 5.5 V (wiki pinout list; specification table: operating voltage 3.3V-5.5V).", accepts=[3.3, 5.5]),
    P_("GND", "-", "gnd", "Ground (wiki pinout list)."),
    P_("SCL", "SCL", "io", "I2C clock (wiki pinout list). The wiki says I2C works at 5 V; SPI is on the non-I2C ports at 3.3 V only."),
    P_("SDA", "SDA", "io", "I2C data (wiki pinout list)."),
    P_("INT", "INT", "sig_out", "Interrupt pin (wiki pinout list)."),
]
BNO_DATA = dict(
    name="DFRobot Fermion BNO055 9-axis sensor breakout (SEN0374)", category="sensor",
    summary="A 19 x 21 mm BNO055 breakout on I2C with an accelerometer, gyroscope and magnetometer. It fuses them into orientation output.",
    interfaces=["I2C", "SPI"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.5 V (wiki)"],
           ["Communication interface", "I2C (supports 5 V) or SPI (non-I2C ports support 3.3 V only) (wiki)"],
           ["Default I2C address", "0x28 (wiki)"],
           ["Accelerometer ranges", "+/-2 g, +/-4 g, +/-8 g, +/-16 g (wiki)"],
           ["Gyroscope ranges", "+/-125 to +/-2000 degrees/s (wiki)"],
           ["Dimension", "19 x 21 mm (wiki)"],
           ["Mounting hole", "inner diameter 2 mm, outer diameter 3.7 mm (wiki)"]],
    pins=BNO_PINS,
    parts=[part("sensor", "BNO055 chip", "The 9-axis intelligent sensor named in the wiki title. It has accelerometer, gyroscope and magnetometer parts, and it runs its own fusion."),],
    gotchas=["The wiki gives 0x28 as the default I2C address. Check it with the scan before you rely on it.",
             "The wiki says SPI on the non-I2C ports works only at 3.3 V. Do not connect those lines to a 5 V board.",
             "The wiki's pinout is a list without pin numbers. The model follows the list order: VCC, GND, SCL, SDA, INT.",
             "The wiki gives the accelerometer, gyroscope and magnetometer ranges. Check the ranges you need before you read calibrated values."],
    model_notes="Board size (19 x 21 mm), supply range, interfaces, the default I2C address, sensor ranges, mounting hole and the five pin names are from the wiki's specification table and pinout list. The wiki gives the pinout as a list, so the header order follows that list. The chip is a simple box placed by eye.",
    sources=[S("DFRobot SEN0374 BNO055 Fermion wiki", WIKI + "sen0374/", "specs (3.3 to 5.5 V, I2C with 5 V support or SPI on 3.3 V only, I2C 0x28, accelerometer +/-2 to +/-16 g, gyroscope +/-125 to +/-2000 degrees/s, 19 x 21 mm, 2 mm and 3.7 mm mounting hole), pinout list (VCC, GND, SCL, SDA, INT)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-bno055-i2c", BNO_BUILD, BNO_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 7. DFR0095 digital infrared transmitter (3 pins)
IRTX_BUILD = board_build(
    "DFRobot Gravity digital infrared transmitter module (DFR0095). Units: mm. Z up, board bottom at z=0, LED up.\n"
    "Module 30 x 22 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's list order (GND, VCC,\n"
    "D). The infrared emitter is a simple shape placed by eye. The wiki gives a JST PH2.0 socket.",
    30.0, 22.0,
    [dict(pins=["GND", "VCC", "D"], x=-2.54, y=-9.5, side=1,
          text={"GND": "GND", "VCC": "VCC", "D": "D"})],
    ['kit.cyl("ir_emitter", 2.0, 2.5, 0.0, 5.0, BT, P["plastic"], 24)',
     'kit.box("driver_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT, P["ic"], 0.1)'],
    [("emitter", 0.0, 5.0, BT + 2.5)],
)
IRTX_PINS = [
    P_("GND", "GND", "gnd", "Ground (wiki pinout list: GND)."),
    P_("VCC", "VCC", "power", "Power, 3 V to 5 V (wiki specification table: power supply 3-5V).", accepts=[3.0, 5.0]),
    P_("D", "D", "sig_in", "Digital input: HIGH opens the emission, LOW closes it (wiki pinout table: HIGH=open emission, LOW=close emission)."),
]
IRTX_DATA = dict(
    name="DFRobot Gravity digital infrared transmitter module (DFR0095)", category="output",
    summary="A 30 x 22 mm infrared emitter module. A digital line switches the emission on and off, and a receiver module picks it up.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Power supply", "3 to 5 V (wiki)"],
           ["Infrared centre frequency", "850 nm to 940 nm (wiki)"],
           ["Emission angle", "about 20 degrees (wiki)"],
           ["Emission distance", "about 1.3 m at 5 V, 38 kHz (wiki)"],
           ["Interface socket", "JST PH2.0 (wiki)"],
           ["Size", "30 x 22 mm (wiki)"],
           ["Mounting hole", "inner diameter 3.2 mm, spacing 15 mm (wiki)"]],
    pins=IRTX_PINS,
    parts=[part("emitter", "Infrared emitter", "The infrared LED that sends the signal. The wiki gives 850 to 940 nm and a 20 degree emission angle."),
           part("driver_ic", "Driver circuit", "The circuit that switches the emitter from the D pin. The wiki gives no detail of it.")],
    gotchas=["The wiki says a HIGH on D opens the emission and a LOW closes it. The emitter is off when the pin is LOW, so set the pin LOW before you start the program.",
             "The wiki gives about 1.3 m at 5 V with a 38 kHz carrier. Distance drops with a weaker supply.",
             "The wiki gives 850 to 940 nm, which is invisible infrared. The module emits no visible light.",
             "The wiki gives a JST PH2.0 socket for the module. Use a PH2.0 cable, not a header, with the socket."],
    model_notes="Module size (30 x 22 mm), supply range, wavelength, emission angle and distance, socket type, mounting hole and the three pin names and their list order are from the wiki's specification table and pinout table. The emitter and driver are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0095 IR transmitter wiki", WIKI + "dfr0095/", "specs (3 to 5 V, 850 to 940 nm, about 20 degrees, about 1.3 m at 5 V 38 kHz, JST PH2.0, 30 x 22 mm, 3.2 mm hole at 15 mm spacing), pinout (GND, VCC, D: HIGH = open emission, LOW = close emission)")],
    code=dict(title="Pulse the infrared emitter", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("D", "D3")],
)
IRTX_SKETCH = """
// Switch the DFR0095 infrared emitter on and off through D3.
// The wiki says HIGH opens the emission and LOW closes it. This sketch does not carry a 38 kHz code.
const int IR_PIN = 3;

void setup() {
  pinMode(IR_PIN, OUTPUT);
  digitalWrite(IR_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(IR_PIN, HIGH);
  Serial.println("emission open");
  delay(500);
  digitalWrite(IR_PIN, LOW);
  Serial.println("emission closed");
  delay(500);
}
"""
emit("dfrobot-ir-transmitter", IRTX_BUILD, IRTX_DATA, "pulse_ir", IRTX_SKETCH)

# ---------------------------------------------------------------- 8. SEN0204 Y25 non-contact liquid level sensor (3 wires)
LEVEL_BUILD = board_build(
    "DFRobot Gravity non-contact digital liquid level sensor, Y25-T12V (SEN0204). Units: mm. Z up, board bottom at z=0.\n"
    "Module 28 x 28 mm from the wiki (ABS housing). The three-wire lead is placed by eye on the -Y edge in the wiki's numbered\n"
    "order (1 brown VCC, 2 yellow OUT, 3 blue GND). The sensing face is a simple shape placed by eye.",
    28.0, 28.0,
    [dict(pins=["VCC", "OUT", "GND"], x=-3.81, y=-12.5, side=1,
          text={"VCC": "VCC", "OUT": "OUT", "GND": "GND"})],
    ['kit.box("sensing_face", 20.0, 20.0, 1.0, 0.0, 0.0, BT, P["plastic"], 0.3)',
     'kit.box("level_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT + 1.0, P["ic"], 0.1)'],
    [("sensor", 0.0, 0.0, BT + 2.0)],
)
LEVEL_PINS = [
    P_("VCC", "VCC", "power", "Positive power supply terminal, +5 V to +24 V (wiki Y25-T12V table: 1 brown, VCC).", accepts=[5.0, 24.0]),
    P_("OUT", "OUT", "sig_out", "Liquid level signal output (wiki Y25-T12V table: 2 yellow). High is the supply level and low is 0 V (wiki specification table)."),
    P_("GND", "GND", "gnd", "Negative power supply terminal (wiki Y25-T12V table: 3 blue, GND)."),
]
LEVEL_DATA = dict(
    name="DFRobot Gravity non-contact digital liquid level sensor, Y25-T12V (SEN0204)", category="sensor",
    summary="A 28 x 28 mm ABS sensor that clips to the outside of a tube and gives a digital output when liquid is inside it. It needs no contact with the liquid.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "DC 5 V to 24 V (wiki)"],
           ["Current consumption", "5 mA (wiki)"],
           ["Output high level", "equal to the input VCC (wiki)"],
           ["Output low level", "0 V (wiki)"],
           ["Output current", "1 to 50 mA (wiki)"],
           ["Response time", "500 ms (wiki)"],
           ["Operating temperature", "0 to 105 C (wiki)"],
           ["Sensing thickness", "0 to 13 mm (wiki)"],
           ["Humidity", "5 % to 100 % (wiki)"],
           ["Material", "ABS (wiki)"],
           ["Waterproof", "IP67 (wiki)"],
           ["Dimension", "28 x 28 mm (wiki)"]],
    pins=LEVEL_PINS,
    parts=[part("sensor", "Sensing circuit", "The circuit that reads the tube wall and gives the OUT level. The wiki gives the sensing thickness as 0 to 13 mm."),
           part("sensing_face", "Sensing face", "The flat face that presses on the tube. Drawn as a simple plate placed by eye.")],
    gotchas=["The wiki gives 5 V to 24 V for the supply, so a 5 V Uno works. The OUT high level then equals the supply, which is the Uno's 5 V.",
             "The wiki gives 1 to 50 mA for the output current. Do not drive a relay or LED directly from OUT beyond that.",
             "The wiki's sensing thickness is 0 to 13 mm. Use a tube wall within that range.",
             "The wiki gives IP67 for the housing. The lead end is not covered by that rating."],
    model_notes="Module size (28 x 28 mm), supply range, current, output levels and current, response time, temperature, sensing thickness, humidity, material, rating and the three wire names and numbers are from the wiki's specification table and the Y25-T12V pin table. The wiki also has a Y25-V variant table; it is not modelled. The sensing face and circuit are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0204 liquid level sensor wiki", WIKI + "sen0204/", "specs (DC 5 to 24 V, 5 mA, output high InVCC, low 0 V, 1 to 50 mA, 500 ms, 0 to 105 C, 0 to 13 mm, 5 to 100 %, ABS, IP67, 28 x 28 mm), Y25-T12V pin table (1 brown VCC, 2 yellow OUT, 3 blue GND)")],
    code=dict(title="Print the liquid level state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("OUT", "D2")],
)
LEVEL_SKETCH = """
// Read the SEN0204 non-contact liquid level sensor (Y25-T12V) on D2 and print its level.
// The wiki gives OUT as high at the supply level and low at 0 V; which level means "liquid" is not stated.
const int LEVEL_PIN = 2;

void setup() {
  pinMode(LEVEL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(LEVEL_PIN) == HIGH ? "OUT HIGH" : "OUT LOW");
  delay(500);
}
"""
emit("dfrobot-liquid-level-noncontact", LEVEL_BUILD, LEVEL_DATA, "read_level", LEVEL_SKETCH)

# ---------------------------------------------------------------- 9. SEN0169 industrial pH meter kit (3 pins)
PH_BUILD = board_build(
    "DFRobot Gravity industrial pH meter kit, signal board (SEN0169). Units: mm. Z up, board bottom at z=0, chips up.\n"
    "Signal board 43 x 32 mm from the wiki. The three-pin header is placed by eye on the -Y edge in the wiki's numbered order.\n"
    "The BNC socket for the probe, the gain potentiometer and the power LED are simple shapes placed by eye.",
    43.0, 32.0,
    [dict(pins=["GND", "VCC", "ANA"], x=-2.54, y=-13.0, side=1,
          text={"GND": "-", "VCC": "+", "ANA": "A"})],
    ['kit.cyl("bnc_socket", 4.0, 6.0, 14.0, 8.0, BT, P["steel"], 24)',
     'kit.cyl("gain_pot", 2.5, 2.0, -8.0, 4.0, BT, P["steel"], 24)',
     'kit.cyl("power_led", 1.2, 0.8, -12.0, 9.0, BT, P["green"], 16)',
     'kit.box("signal_ic", 7.0, 7.0, 1.0, -2.0, 4.0, BT, P["ic"], 0.1)'],
    [("signal", -2.0, 4.0, BT + 1.1), ("probe_socket", 14.0, 8.0, BT + 6.0)],
)
PH_PINS = [
    P_("GND", "-", "gnd", "Power GND (wiki pin 1, '-')."),
    P_("VCC", "+", "power", "Power VCC, 5.00 V module power (wiki pin 2, '+'; specification table: Module Power 5.00V).", accepts=[5.0, 5.0]),
    P_("ANA", "A", "analog", "Analog signal output (wiki pin 3, 'A'). The reading is a voltage that tracks the pH."),
]
PH_DATA = dict(
    name="DFRobot Gravity industrial pH meter kit, signal board (SEN0169)", category="sensor",
    summary="A 43 x 32 mm pH signal board with a BNC probe socket. It gives an analog voltage for a pH probe and covers 0 to 14 pH.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Module power", "5.00 V (wiki)"],
           ["Module size", "43 x 32 mm (wiki)"],
           ["Measuring range", "0 to 14 pH (wiki)"],
           ["Measuring temperature", "0 to 60 C (wiki)"],
           ["Accuracy", "+/-0.1 pH at 25 C (wiki)"],
           ["Response time", "1 min or less (wiki)"],
           ["pH probe connector", "BNC (wiki)"],
           ["Signal conditioner interface", "PH2.0 (3-pin) (wiki)"],
           ["Other", "Gain potentiometer and power LED (wiki)"]],
    pins=PH_PINS,
    parts=[part("signal", "Signal conditioner circuit", "The circuit that amplifies the probe's signal to the analog output. The wiki gives the gain potentiometer as an adjustment."),
           part("probe_socket", "BNC probe socket", "The socket the pH probe plugs into. The probe itself is not modelled; the wiki gives the connector type only."),
           part("gain_pot", "Gain potentiometer", "The gain adjustment (wiki: gain potentiometer). Drawn as a simple cylinder."),
           part("power_led", "Power LED", "The power indicator (wiki: power LED). Drawn as a simple LED.")],
    gotchas=["The wiki gives 0 to 14 pH and an accuracy of +/-0.1 pH at 25 C. Calibrate with two buffer solutions before you trust the readings.",
             "The wiki gives 0 to 60 C as the measuring temperature. Keep the probe in that range.",
             "The wiki gives a response time of 1 min or less. Wait for the reading to settle after you change the solution.",
             "The wiki gives no pH-to-voltage formula. The sketch prints volts only, so scale the reading with your own calibration."],
    model_notes="Module size (43 x 32 mm), module power (5.00 V), measuring range, temperature, accuracy, response time, connectors and the three pin names and numbers are from the wiki's specification table and pinout table. The BNC socket, gain pot and LED are simple shapes placed by eye. The probe itself is not modelled.",
    sources=[S("DFRobot SEN0169 industrial pH meter kit wiki", WIKI + "sen0169/", "specs (5.00 V, 43 x 32 mm, 0 to 14 pH, 0 to 60 C, +/-0.1 pH at 25 C, 1 min response, BNC, PH2.0 3-pin, gain potentiometer, power LED), pinout table (1 -, 2 +, 3 A analog output)")],
    code=dict(title="Print the pH signal voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("ANA", "A0")],
)
PH_SKETCH = """
// Read the SEN0169 industrial pH signal board on A0 and print the volts.
// The wiki gives no pH-to-voltage formula, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("pH signal volts ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
emit("dfrobot-ph-meter-industrial", PH_BUILD, PH_DATA, "read_ph", PH_SKETCH)

# ---------------------------------------------------------------- 10. DRI0056 TM6605 haptic motor driver (4 pins)
HAP_BUILD = board_build(
    "DFRobot Gravity TM6605 haptic motor driver for LRA motors (DRI0056). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30 x 20 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's list order (VCC, GND, C,\n"
    "D). The driver chip is a simple box. Mounting holes are 3.0 mm diameter from the wiki.",
    30.0, 20.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-7.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "SCL": "C", "SDA": "D"})],
    ['kit.box("driver_ic", 5.0, 5.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("driver", 0.0, 2.0, BT + 1.1)],
    holes=[(-12.0, 7.0), (12.0, -7.0)],
)
HAP_PINS = [
    P_("VCC", "VCC", "power", "DC input, 3.3 V to 5.5 V (wiki pinout table: VCC, DC 3.3V-5.5V Input; specification table: voltage 2.7V-5.2V DC).", accepts=[3.3, 5.2]),
    P_("GND", "GND", "gnd", "Ground (wiki pinout table: GND)."),
    P_("SCL", "C", "io", "I2C clock (wiki pinout table: C, I2C Clock)."),
    P_("SDA", "D", "io", "I2C data (wiki pinout table: D, I2C Data)."),
]
HAP_DATA = dict(
    name="DFRobot Gravity TM6605 haptic motor driver for LRA motors (DRI0056)", category="module",
    summary="A 30 x 20 mm driver for linear resonant actuator (LRA) vibration motors, controlled over I2C. It is built for motors in the 140 to 220 Hz range.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Voltage", "2.7 V to 5.2 V DC (wiki specification table)"],
           ["Pinout supply", "3.3 V to 5.5 V input (wiki pinout table)"],
           ["Working temperature", "-40 C to 85 C (wiki)"],
           ["Supported LRA frequencies", "140 to 220 Hz (wiki)"],
           ["Working current", "9.5 uA in sleep mode; motor vibration current depends on the motor (wiki)"],
           ["Size", "30 x 20 mm (wiki)"],
           ["Mounting hole", "diameter 3.0 mm (wiki)"]],
    pins=HAP_PINS,
    parts=[part("driver", "TM6605 driver chip", "The haptic driver chip named in the wiki's product description. It drives the LRA motor, which is not part of the module.")],
    gotchas=["The wiki gives two supply ranges. The specification table says 2.7 V to 5.2 V, and the pinout table says 3.3 V to 5.5 V. Keep VCC within 3.3 V to 5.2 V to satisfy both.",
             "The wiki gives 140 to 220 Hz for the LRA motor. Use an LRA that is rated in that range.",
             "The wiki gives a 9.5 uA sleep current. The motor's own current is set by the motor.",
             "The wiki gives I2C on the C and D pins, not a plain digital output. Use the Uno's SDA and SCL pins."],
    model_notes="Board size (30 x 20 mm), the two supply ranges, temperature range, LRA frequency range, sleep current, mounting hole and the four pin names are from the wiki's specification table and pinout table. The wiki gives the pinout as a list, so the header order follows that list. The driver chip is a simple box placed by eye. The LRA motor is not part of the module and is not modelled.",
    sources=[S("DFRobot DRI0056 TM6605 haptic driver wiki", WIKI + "dri0056/", "specs (2.7 to 5.2 V DC, -40 to 85 C, 140 to 220 Hz, 9.5 uA sleep, 30 x 20 mm, mounting hole 3.0 mm), pinout table (VCC 3.3 to 5.5 V input, GND, C I2C clock, D I2C data)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-haptic-tm6605", HAP_BUILD, HAP_DATA, "scan_i2c", I2C_SCAN)
