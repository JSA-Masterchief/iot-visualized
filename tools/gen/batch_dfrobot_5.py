"""Batch: DFRobot Gravity sensors, part 5 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table. Where the wiki gives no pin number, the order of the wiki's pinout table is used.
Board outlines are the sizes the wiki gives (inches converted where the wiki gives only inches). Headers, chips and
connectors are simple shapes placed by eye: no DFRobot drawing with their positions was used.

    python tools/gen/batch_dfrobot_5.py      (from tools/gen; writes components/<id>/)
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

# ---------------------------------------------------------------- 1. SEN0226 BMP280 barometer (Gravity I2C)
BMP_BUILD = board_build(
    "DFRobot Gravity I2C BMP280 barometer sensor (SEN0226). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30 x 22 mm from the wiki. The four-pin Gravity row is placed by eye on the -Y edge in the wiki's pin order.\n"
    "The sensor chip is a simple box.",
    30.0, 22.0,
    [dict(pins=["SDA", "SCL", "GND", "VCC"], x=-3.81, y=-7.5, side=1,
          text={"SDA": "SDA", "SCL": "SCL", "GND": "GND", "VCC": "VCC"})],
    ['kit.box("sensor_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'fam.chip_text("BMP280", 0.8, 0.0, 2.0, BT + 1.1)'],
    [("sensor", 0.0, 2.0, BT + 1.6)],
)
BMP_PINS = [
    P_("SDA", "SDA", "io", "I2C data (wiki pinout table: SDA, I2C Data)."),
    P_("SCL", "SCL", "io", "I2C clock (wiki pinout table: SCL, I2C Clock)."),
    P_("GND", "GND", "gnd", "Ground (wiki pinout table: GND)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V or 5 V (wiki pinout table: VCC 3.3/5V).", accepts=[3.3, 5.0]),
]
BMP_DATA = dict(
    name="DFRobot Gravity I2C BMP280 barometer sensor (SEN0226)", category="sensor",
    summary="A 30 x 22 mm pressure and temperature sensor on a Gravity I2C lead. It reads air pressure from 300 to 1100 hPa.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V/5 V (wiki)"],
           ["Operating current", "2.7 uA at 1 Hz sampling (wiki)"],
           ["Pressure range", "300 to 1100 hPa (wiki)"],
           ["Relative accuracy", "+/-0.12 hPa, equal to +/-1 m (wiki, 25 C)"],
           ["Temperature range", "0 to 65 C (wiki)"],
           ["Temperature accuracy", "0.01 C (wiki)"],
           ["Operating temperature", "-40 C to 85 C (wiki)"],
           ["Interface", "Gravity-I2C 4 pin (wiki)"],
           ["Dimension", "30 mm x 22 mm (wiki)"],
           ["Weight", "12 g (wiki)"]],
    pins=BMP_PINS,
    parts=[part("sensor", "BMP280 sensor chip", "The Bosch pressure and temperature chip named in the wiki title. The wiki says it is piezo-resistive.")],
    gotchas=["The wiki gives a pressure range of 300 to 1100 hPa. Readings outside that range are not covered by the wiki's accuracy figures.",
             "The wiki gives 3.3 V/5 V for VCC, so this board runs from either supply. Do not connect a 5 V signal to the SDA or SCL lines of a 3.3 V-only host.",
             "The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints.",
             "Pressure changes with weather as well as altitude. The wiki's +/-1 m figure is a relative accuracy at 25 C, not an absolute height."],
    model_notes="Board size (30 x 22 mm), supply (3.3 V/5 V), current, pressure and temperature ranges and accuracies, the Gravity 4-pin interface and the pin names and order are from the wiki's specification and pinout tables. The pins follow the wiki's pinout table order. The chip and connector are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0226 BMP280 wiki", WIKI + "sen0226/", "specs (3.3 V/5 V, 2.7 uA, 300 to 1100 hPa, +/-0.12 hPa, 0 to 65 C, 0.01 C, -40 to 85 C, Gravity-I2C 4 pin, 30 x 22 mm, 12 g), pinout table (SDA, SCL, GND, VCC)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-bmp280-i2c", BMP_BUILD, BMP_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 2. SEN0228 VEML7700 ambient light (Gravity I2C)
VEML_BUILD = board_build(
    "DFRobot Gravity I2C VEML7700 ambient light sensor (SEN0228). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30 x 22 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's pin order. The light\n"
    "sensor window and chip are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["SDA", "SCL", "GND", "VCC"], x=-3.81, y=-7.5, side=1,
          text={"SDA": "SDA", "SCL": "SCL", "GND": "GND", "VCC": "VCC"})],
    ['kit.box("light_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("window", 3.0, 2.0, 0.4, 0.0, 5.0, BT, P["plastic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.2)],
)
VEML_PINS = [
    P_("SDA", "SDA", "io", "I2C data (wiki pinout table, pin 1: SDA, IIC-Data)."),
    P_("SCL", "SCL", "io", "I2C clock (wiki pinout table, pin 2: SCL, IIC-Clock)."),
    P_("GND", "GND", "gnd", "Ground (wiki pinout table, pin 3: GND)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki pinout table, pin 4: VCC; specification table: supply voltage 3.3-5V).", accepts=[3.3, 5.0]),
]
VEML_DATA = dict(
    name="DFRobot Gravity I2C VEML7700 ambient light sensor (SEN0228)", category="sensor",
    summary="A 30 x 22 mm digital light sensor on a Gravity I2C lead. It measures light from 0 to 120 klx.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Supply voltage", "3.3 V to 5 V (wiki)"],
           ["Working current", "45 uA (wiki)"],
           ["Shutdown mode current", "0.5 uA (wiki)"],
           ["Measuring range", "0 to 120 klx (wiki)"],
           ["Accuracy", "0.0036 lx per count (wiki)"],
           ["Working temperature", "-25 C to +85 C (wiki)"],
           ["Dimension", "30 x 22 mm, 1.81 x 0.866 in (wiki)"],
           ["Weight", "12 g (wiki)"]],
    pins=VEML_PINS,
    parts=[part("sensor", "VEML7700 light sensor chip", "The ambient light chip named in the wiki title. It sits under the window on the front of the board."),
           part("window", "Light window", "The clear window in front of the chip. The wiki gives no detail on its material.")],
    gotchas=["The wiki gives 0.0036 lx per count as the accuracy, which is a resolution figure rather than an absolute accuracy. Check readings against a known light source.",
             "The measuring range is 0 to 120 klx (wiki). Direct sunlight can be above that, so expect a clipped reading outdoors.",
             "The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints.",
             "The sensor reads the light that reaches the window. Keep the window clear of dust and tape."],
    model_notes="Board size (30 x 22 mm), supply (3.3 to 5 V), current, range, resolution, temperature range and the four pin names and order are from the wiki's specification and pinout tables. The chip and window are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0228 VEML7700 wiki", WIKI + "sen0228/", "specs (3.3 to 5 V, 45 uA, 0.5 uA shutdown, 0 to 120 klx, 0.0036 lx per count, -25 to +85 C, 30 x 22 mm, 12 g), pinout table (SDA, SCL, GND, VCC)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-veml7700-i2c", VEML_BUILD, VEML_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 3. SEN0248 BME680 gas and environment (Gravity I2C)
BME_BUILD = board_build(
    "DFRobot Gravity I2C BME680 environmental sensor (SEN0248). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30 x 22 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's pin order. The sensor\n"
    "chip and its metal lid are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-7.5, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D"})],
    ['kit.box("sensor_chip", 3.5, 3.5, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("lid", 3.0, 3.0, 1.0, 0.0, 2.0, BT + 1.2, P["steel"], 0.2)'],
    [("sensor", 0.0, 2.0, BT + 2.4)],
)
BME_PINS = [
    P_("VCC", "+", "power", "Power input, 3.3 V to 5.0 V (wiki pinout table, '+', VCC: Power Input).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Power ground, 0 V (wiki pinout table, '-', GND)."),
    P_("SCL", "C", "io", "I2C clock (wiki pinout table, 'C', SCL: I2C Clock Signal)."),
    P_("SDA", "D", "io", "I2C data (wiki pinout table, 'D', SDA: I2C Data Signal)."),
]
BME_DATA = dict(
    name="DFRobot Gravity I2C BME680 environmental sensor (SEN0248)", category="sensor",
    summary="A 30 x 22 mm module with a BME680 sensor that reads temperature, humidity, pressure and an air quality index (IAQ) on a Gravity I2C lead.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Input voltage", "3.3 V to 5.0 V (wiki)"],
           ["Operating current", "5 mA (25 mA in VOC mode) (wiki)"],
           ["Temperature range", "-40 C to 85 C (wiki)"],
           ["Temperature precision", "+/-1.0 C (0 to 65 C) (wiki)"],
           ["Humidity range", "0 to 100 % RH (wiki)"],
           ["Humidity precision", "+/-3 % RH (20 to 80 % RH, 25 C) (wiki)"],
           ["Pressure range", "300 to 1100 hPa (wiki)"],
           ["Pressure precision", "+/-0.6 hPa (300 to 1100 hPa, 0 to 65 C) (wiki)"],
           ["IAQ range", "0 to 500, the larger the worse (wiki)"],
           ["Wire connector", "Gravity I2C (wiki); SPI listed as connector in reserve (wiki)"],
           ["Module size", "30 x 22 mm (wiki)"]],
    pins=BME_PINS,
    parts=[part("sensor", "BME680 sensor chip", "The 4-in-1 MEMS chip named in the wiki: VOC (gas), temperature, humidity and barometer. The wiki gives its IAQ range as 0 to 500."),
           part("lid", "Metal lid", "The shield on top of the chip. Drawn as a simple box; the wiki has no drawing of it.")],
    gotchas=["The wiki gives 5 mA for the module and 25 mA in VOC mode. Power it from a supply that covers 25 mA, not just the 5 mA normal figure.",
             "The IAQ value runs from 0 to 500 and the wiki says the larger the worse. It is an index, not a concentration.",
             "The wiki's humidity precision of +/-3 % RH applies at 20 to 80 % RH and 25 C only.",
             "The wiki lists SPI as a connector in reserve. This example uses the I2C lines only."],
    model_notes="Board size, supply range, current, temperature, humidity, pressure and IAQ ranges and precisions, and the four pin names and order (+, -, C, D) are from the wiki's specification and pinout tables. The chip and lid are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0248 BME680 wiki", WIKI + "sen0248/", "specs (3.3 to 5.0 V, 5 mA and 25 mA VOC, -40 to 85 C, +/-1.0 C, 0 to 100 %RH, +/-3 %RH, 300 to 1100 hPa, +/-0.6 hPa, IAQ 0 to 500, 30 x 22 mm), pinout table (+ VCC, - GND, C SCL, D SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-bme680-i2c", BME_BUILD, BME_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 4. SEN0224 LIS2DH accelerometer (Gravity I2C)
LIS_BUILD = board_build(
    "DFRobot Gravity I2C triple axis accelerometer, LIS2DH (SEN0224). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 26.2 x 26.2 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's pin order. The\n"
    "accelerometer chip is a simple box.",
    26.2, 26.2,
    [dict(pins=["VCC", "GND", "SDA", "SCL"], x=-3.81, y=-10.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "SDA": "SDA", "SCL": "SCL"})],
    ['kit.box("accel_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'fam.chip_text("LIS2DH", 0.7, 0.0, 2.0, BT + 1.1)'],
    [("sensor", 0.0, 2.0, BT + 1.6)],
)
LIS_PINS = [
    P_("VCC", "VCC", "power", "Power supply, 3.3 V to 5 V (wiki pin table: Power Supply (3.3V ~ 5V)).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin table: Ground)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin table: I2C Data Line)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin table: I2C Clock Line)."),
]
LIS_DATA = dict(
    name="DFRobot Gravity I2C triple axis accelerometer, LIS2DH (SEN0224)", category="sensor",
    summary="A 26.2 x 26.2 mm three-axis accelerometer on a Gravity I2C lead. Its range is set to plus or minus 2, 4, 8 or 16 g.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Operating current", "2 uA (low-power mode, 50 Hz ODR); 11 uA (normal mode, 50 Hz ODR) (wiki)"],
           ["Range", "+/-2 g, +/-4 g, +/-8 g, +/-16 g (wiki)"],
           ["Frequency", "1 Hz to 5.3 KHz (wiki)"],
           ["Data output", "16-bit (wiki)"],
           ["Interrupts", "2 independent programmable interrupt generators for free-fall and motion (wiki)"],
           ["Orientation", "6D/4D (wiki)"],
           ["Embedded functions", "Temperature sensor, FIFO (wiki)"],
           ["Operating temperature", "-40 C to +85 C (wiki)"],
           ["Module size", "26.2 x 26.2 mm (wiki)"],
           ["Weight", "12 g (wiki)"]],
    pins=LIS_PINS,
    parts=[part("sensor", "LIS2DH accelerometer chip", "The three-axis accelerometer named in the wiki title. It also has a temperature sensor and a FIFO buffer (wiki).")],
    gotchas=["The range is one of +/-2, +/-4, +/-8 or +/-16 g. Pick the range that covers your motion; a larger range gives a coarser reading.",
             "The wiki gives 2 uA in low-power mode and 11 uA in normal mode at 50 Hz output rate. Low-power mode gives a lower resolution.",
             "The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints.",
             "The wiki gives 3.3 V to 5 V for the supply, so it works on the Uno's 5 V pin. The interrupt pins are not wired in this example."],
    model_notes="Board size (26.2 x 26.2 mm), supply, current figures, range choices, frequency, output resolution, interrupts and the four pin names and order are from the wiki's specification and pinout tables. The chip is a simple box placed by eye.",
    sources=[S("DFRobot SEN0224 LIS2DH wiki", WIKI + "sen0224/", "specs (3.3 to 5 V, 2 uA and 11 uA, +/-2 to +/-16 g, 1 Hz to 5.3 KHz, 16-bit, 2 interrupt generators, 6D/4D, FIFO, -40 to +85 C, 26.2 x 26.2 mm, 12 g), pinout table (VCC, GND, SDA, SCL)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-lis2dh-i2c", LIS_BUILD, LIS_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 5. SEN0245 VL53L0X time-of-flight (Gravity I2C, 4 wire colours)
TOF_BUILD = board_build(
    "DFRobot Gravity VL53L0X time-of-flight distance sensor (SEN0245). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "The wiki gives the board only in inches (0.79 x 0.87 in); the model uses 20.1 x 22.1 mm converted from those figures.\n"
    "The four-wire lead is placed by eye on the -Y edge. The optical window and chip are simple shapes placed by eye.",
    20.1, 22.1,
    [dict(pins=["D", "C", "GND", "VCC"], x=-3.81, y=-9.5, side=1,
          text={"D": "D", "C": "C", "GND": "-", "VCC": "+"})],
    ['kit.box("tof_chip", 4.0, 4.0, 1.2, 0.0, 1.0, BT, P["ic"], 0.1)',
     'kit.box("window", 6.0, 2.0, 0.4, 0.0, 5.5, BT, P["plastic"], 0.1)',
     'kit.cyl("emitter", 1.2, 0.8, -4.0, 4.0, BT, P["steel"], 16)'],
    [("sensor", 0.0, 1.0, BT + 1.6)],
)
TOF_PINS = [
    P_("D", "D", "io", "I2C data (wiki pin 1, green wire, 'D' = DATA)."),
    P_("C", "C", "io", "I2C clock (wiki pin 2, blue wire, 'C' = CLK)."),
    P_("GND", "-", "gnd", "Ground (wiki pin 3, black wire, '-' = GND)."),
    P_("VCC", "+", "power", "Power, 3.3 V to 5 V DC (wiki pin 4, red wire, '+' = VCC; specification table: 3.3-5V DC).", accepts=[3.3, 5.0]),
]
TOF_DATA = dict(
    name="DFRobot Gravity VL53L0X time-of-flight distance sensor (SEN0245)", category="sensor",
    summary="A small laser time-of-flight distance sensor on a Gravity I2C lead. It measures from 30 to 2000 mm with a 940 nm infrared emitter.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Power supply", "3.3 V to 5 V DC (wiki)"],
           ["Operating voltage", "2.8 V (wiki)"],
           ["Infrared emitter", "940 nm (wiki)"],
           ["Range", "30 to 2000 mm (wiki)"],
           ["Field of view", "25 degrees (wiki)"],
           ["Ranging accuracy", "+/-3 % (wiki)"],
           ["Sampling time", "30 ms or less (wiki)"],
           ["Operating temperature", "-20 to 70 C (wiki)"],
           ["Interface", "Gravity-I2C (wiki)"],
           ["Product size", "0.79 x 0.87 in (wiki)"]],
    pins=TOF_PINS,
    parts=[part("sensor", "VL53L0X ranging chip", "The time-of-flight chip named in the wiki title. It sends a 940 nm pulse and times the return; the wiki gives a 25 degree field of view."),
           part("window", "Optical window", "The clear window the emitter and detector look through. Drawn as a simple box; the wiki gives no drawing of it.")],
    gotchas=["The wiki gives a range of 30 to 2000 mm and a field of view of 25 degrees. Objects outside the cone are not seen.",
             "The wiki gives 2.8 V as the operating voltage and 3.3 to 5 V as the supply. Use the supply range for the board's power.",
             "The wiki lists GPIO1 as an interrupt output pin and XSHUT as a shutdown pin. Neither is on the four-wire lead, so this example does not use them.",
             "The wiki gives the wire colours green for D, blue for C, black for GND and red for VCC. Check the colours against your cable before you wire it."],
    model_notes="The supply range, operating voltage, emitter wavelength, range, field of view, accuracy, sampling time, temperature range and the four wire names and order are from the wiki's specification and pinout tables. The board size is converted from the wiki's inches. The chip, window and emitter are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0245 VL53L0X wiki", WIKI + "sen0245/", "specs (3.3 to 5 V DC, 2.8 V, 940 nm, 30 to 2000 mm, 25 degree FOV, +/-3 %, 30 ms, -20 to 70 C, Gravity-I2C, 0.79 x 0.87 in), pinout table (1 green D, 2 blue C, 3 black GND, 4 red VCC)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "SDA"), U("C", "SCL")],
)
emit("dfrobot-vl53l0x-tof", TOF_BUILD, TOF_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 6. SEN0212 TCS34725 colour sensor (6 pins)
TCS_BUILD = board_build(
    "DFRobot Gravity TCS34725 RGB colour sensor (SEN0212). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 18.5 x 23 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "colour chip and the white LED are simple shapes placed by eye.",
    18.5, 23.0,
    [dict(pins=["SDA", "SCL", "VCC", "GND", "LED", "INT"], x=-6.35, y=-9.5, side=1,
          text={"SDA": "SDA", "SCL": "SCL", "VCC": "VCC", "GND": "GND", "LED": "LED", "INT": "INT"})],
    ['kit.box("colour_chip", 4.0, 4.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("white_led", 1.6, 1.6, 5.5, 5.0, BT, P["white"], 24)',
     'kit.box("filter_strip", 12.0, 1.0, 0.3, 0.0, 6.0, BT, P["plastic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.2)],
)
TCS_PINS = [
    P_("SDA", "SDA", "io", "I2C data (wiki pin 1: SDA, I2C-SDA)."),
    P_("SCL", "SCL", "io", "I2C clock (wiki pin 2: SCL, I2C-SCL)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki pin 3: VCC, 3.3~5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 4: GND)."),
    P_("LED", "LED", "ctl", "Drives the white LED: active high (wiki pin 5: LED, Active-High/Vacant On). The LED lights when this pin is high."),
    P_("INT", "INT", "sig_out", "Interrupt output, active low (wiki pin 6: INT, Active Low). Pulled low when a threshold is crossed."),
]
TCS_DATA = dict(
    name="DFRobot Gravity TCS34725 RGB colour sensor (SEN0212)", category="sensor",
    summary="An 18.5 x 23 mm colour sensor with a built-in white LED and an I2C interface. It reads red, green, blue and clear light values.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Operating current", "65 uA (wiki)"],
           ["Detection range", "3 to 10 mm (wiki)"],
           ["Clock frequency", "0 to 400 kHz (wiki)"],
           ["Interface", "I2C (wiki)"],
           ["I2C address", "0x29 (wiki)"],
           ["Temperature range", "-30 C to +70 C (wiki)"],
           ["Size", "18.5 x 23 mm (wiki)"],
           ["Weight", "12 g (wiki)"]],
    pins=TCS_PINS,
    parts=[part("sensor", "TCS34725 colour chip", "The RGB colour sensor named in the wiki title. The wiki gives a detection range of 3 to 10 mm, so hold the target close."),
           part("led", "White LED", "The light that shines on the target. The wiki says it is driven by the LED pin, active high."),
           part("filter_strip", "Blocking filter strip", "The paper strip the wiki says can be torn out. Drawn as a simple strip.")],
    gotchas=["The wiki gives a detection range of 3 to 10 mm. Hold the target inside that range, or the colour reading will be weak.",
             "The wiki gives the I2C address as 0x29. Use that address in your code.",
             "The wiki says the XH2.54 interface needs soldering, and the pins are 2.54 mm pitch for breadboards.",
             "The LED pin is active high (wiki). The wiring example leaves it unconnected, so the LED stays off."],
    model_notes="Board size (18.5 x 23 mm), supply, current, detection range, clock, I2C address, temperature range and the six pin names and numbered order are from the wiki's specification and pinout tables. The LED, chip and filter strip are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0212 TCS34725 wiki", WIKI + "sen0212/", "specs (3.3 to 5 V, 65 uA, 3 to 10 mm, 0 to 400 kHz, I2C, address 0x29, -30 to +70 C, 18.5 x 23 mm, 12 g), pinout table (1 SDA, 2 SCL, 3 VCC, 4 GND, 5 LED, 6 INT)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-tcs34725-color", TCS_BUILD, TCS_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 7. DFR0022 analog grayscale sensor (3 wires)
GRAY_BUILD = board_build(
    "DFRobot Gravity analog grayscale sensor (DFR0022). Units: mm. Z up, board bottom at z=0, sensor up.\n"
    "Board 22 x 30 mm from the wiki. The three-wire lead is placed by eye on the -Y edge in the wiki's wire order. The\n"
    "photodiode is a simple shape placed by eye.",
    22.0, 30.0,
    [dict(pins=["SIG", "VCC", "GND"], x=-2.54, y=-13.5, side=1,
          text={"SIG": "A", "VCC": "VCC", "GND": "GND"})],
    ['kit.box("photo_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)',
     'kit.cyl("photodiode", 2.0, 0.8, 0.0, 9.0, BT, P["plastic"], 24)'],
    [("sensor", 0.0, 4.0, BT + 1.2)],
)
GRAY_PINS = [
    P_("SIG", "A", "sig_out", "Analog output (wiki pinout table: Blue, Analog). The voltage tracks the light the sensor sees."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki pinout table: Red, VCC; specification table: 3.3V to 5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pinout table: Black, GND)."),
]
GRAY_DATA = dict(
    name="DFRobot Gravity analog grayscale sensor (DFR0022)", category="sensor",
    summary="A 22 x 30 mm reflective light sensor with an analog output. It reads how light or dark a surface is, which suits line following and marks on paper.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply voltage", "3.3 V to 5 V (wiki)"],
           ["Interface", "Analog (wiki)"],
           ["Size", "22 x 30 mm (wiki)"],
           ["Operating temperature", "0 to 70 C (wiki)"],
           ["Protection", "Not waterproof and not dustproof (wiki)"]],
    pins=GRAY_PINS,
    parts=[part("sensor", "Photodiode and amplifier", "The light-sensing part on the front of the board. The wiki says the reading depends on the ambient light and on the reflectance of the surface.")],
    gotchas=["The wiki says the reading depends on the room's light and on how much light the surface reflects. Calibrate on your own light and surface.",
             "The wiki says the sensor is not waterproof or dustproof.",
             "The wiki gives the wires as Blue (analog), Red (VCC) and Black (GND). The wiki gives no output voltage range, so read the raw count and scale it yourself.",
             "The example wires VCC to the Uno's 5 V pin. The wiki gives 3.3 V to 5 V as the supply, so 5 V is inside that range."],
    model_notes="Board size (22 x 30 mm), supply range (3.3 V to 5 V), analog interface, operating temperature and the three wire colours and names are from the wiki's specification and pinout tables. The output is shown as analog. The photodiode and amplifier are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0022 grayscale sensor wiki", WIKI + "dfr0022/", "specs (3.3V to 5V, analog, 22 x 30 mm, 0 to 70 C, not waterproof), pinout table (Blue Analog, Red VCC, Black GND)")],
    code=dict(title="Print the grayscale reading on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
GRAY_SKETCH = """
// Read the DFR0022 grayscale sensor on A0 and print the raw count and the voltage.
// The wiki gives no output voltage range, so the sketch shows the raw count as well.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(500);
}
"""
emit("dfrobot-grayscale-analog", GRAY_BUILD, GRAY_DATA, "read_gray", GRAY_SKETCH)

# ---------------------------------------------------------------- 8. DFR0054 analog rotation potentiometer, 300 degree
POT_BUILD = board_build(
    "DFRobot Gravity analog rotation potentiometer, 300 degree (DFR0054). Units: mm. Z up, board bottom at z=0.\n"
    "The wiki gives no board size, so the 30 x 22 mm board here is a placeholder placed by eye, not a measured size. The\n"
    "dial, the three-pin row and the potentiometer body are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["SIG", "GND", "PWR"], x=-2.54, y=-8.5, side=1,
          text={"SIG": "S", "GND": "GND", "PWR": "VCC"})],
    ['kit.cyl("pot_body", 4.5, 4.0, 0.0, 2.0, BT, P["steel"], 32)',
     'kit.cyl("dial", 3.0, 1.0, 0.0, 2.0, BT + 4.0, P["plastic"], 32)'],
    [("pot", 0.0, 2.0, BT + 5.0)],
)
POT_PINS = [
    P_("SIG", "Signal", "sig_out", "Analog signal output (wiki pin 1, Signal Output). The voltage changes with the dial position."),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2, GND)."),
    P_("PWR", "Power", "lead", "Power (wiki pin 3, 'Power'). The wiki gives no voltage range for this part, so no range is stated here."),
]
POT_DATA = dict(
    name="DFRobot Gravity analog rotation potentiometer, 300 degree (DFR0054)", category="sensor",
    summary="A 300 degree analog rotation sensor with a three-pin Gravity lead. Turning the dial changes the analog voltage on the signal pin.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Interface type", "Analog (wiki)"],
           ["Rotation range", "300 degrees (wiki)"],
           ["Pinout", "1 Signal Output, 2 GND, 3 Power (wiki)"]],
    pins=POT_PINS,
    parts=[part("pot", "Rotary potentiometer", "The potentiometer that turns with the dial. Its wiper goes to the signal pin. The wiki gives a 300 degree range."),
           part("dial", "Dial", "The knob on top of the potentiometer. Drawn as a simple cylinder.")],
    gotchas=["The wiki gives a 300 degree rotation range. The reading is not a full turn, so it does not wrap around.",
             "The wiki gives no supply voltage for this part. The example uses the Uno's 5 V pin. Check the part you have before you connect it.",
             "The wiki's pinout names the pins Signal Output, GND and Power. The signal pin is the analog output, so it goes to an analog input, not a digital pin.",
             "The wiki gives no board size. The model's board is a placeholder."],
    model_notes="The interface, 300 degree rotation range and the three pin names and order are from the wiki's specification and pinout tables. The wiki gives no size, supply range or output range, so none is stated. The board, potentiometer body and dial are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0054 rotation potentiometer wiki", WIKI + "dfr0054/", "specs (analog, 300 degrees), pinout table (1 Signal Output, 2 GND, 3 Power)")],
    code=dict(title="Print the dial reading on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("PWR", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
POT_SKETCH = """
// Read the DFR0054 analog rotation sensor on A0 and print the raw count and the voltage.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(300);
}
"""
emit("dfrobot-rotation-pot-300", POT_BUILD, POT_DATA, "read_pot", POT_SKETCH)

# ---------------------------------------------------------------- 9. DFR0058 analog rotation sensor, 3600 degree
ROT_BUILD = board_build(
    "DFRobot Gravity analog rotation sensor, 3600 degree (DFR0058). Units: mm. Z up, board bottom at z=0.\n"
    "Board 50 x 22 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's wire order.\n"
    "The multi-turn sensor body is a simple shape placed by eye.",
    50.0, 22.0,
    [dict(pins=["GND", "VCC", "SIG"], x=-2.54, y=-8.5, side=1,
          text={"GND": "GND", "VCC": "VCC", "SIG": "A"})],
    ['kit.cyl("multi_turn_body", 9.0, 5.0, 0.0, 2.0, BT, P["plastic"], 40)',
     'kit.cyl("dial", 6.0, 1.2, 0.0, 2.0, BT + 5.0, P["plastic"], 40)'],
    [("sensor", 0.0, 2.0, BT + 6.0)],
)
ROT_PINS = [
    P_("GND", "GND", "gnd", "Ground (wiki pinout table: BLACK, GND)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V DC (wiki pinout table: RED, VCC; specification table: +3.3-5V DC).", accepts=[3.3, 5.0]),
    P_("SIG", "Signal", "sig_out", "Analog signal output (wiki pinout table: BLUE, Analog Signal Output). The voltage follows the angle over 3600 degrees."),
]
ROT_DATA = dict(
    name="DFRobot Gravity analog rotation sensor, 3600 degree (DFR0058)", category="sensor",
    summary="A 50 x 22 mm multi-turn analog rotation sensor. It turns through 3600 degrees, which is ten full turns, and gives an analog voltage.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Arduino compatible", "Yes (wiki)"],
           ["Operating voltage", "+3.3 to 5 V DC (wiki)"],
           ["Signal type", "Analog (wiki)"],
           ["Size", "50 x 22 mm (wiki)"],
           ["Interface", "Gravity interface, PH2.0-3 (wiki)"],
           ["Rotation angle", "3600 degrees (wiki)"],
           ["Weight", "20 g (wiki)"]],
    pins=ROT_PINS,
    parts=[part("sensor", "Multi-turn potentiometer", "The multi-turn sensor that gives the 3600 degree range. The wiki describes it as a multi-ring rotation analog sensor."),
           part("dial", "Dial", "The knob that turns the sensor. Drawn as a simple cylinder.")],
    gotchas=["The reading covers 3600 degrees, not one turn. Count turns in code if you need the total angle, because the analog voltage alone does not say which turn you are on.",
             "The wiki gives 3.3 to 5 V for the supply, so the Uno's 5 V pin is inside the range.",
             "The wiki gives the wire colours black (GND), red (VCC) and blue (analog signal). Check them against your cable before you wire it.",
             "The wiki says the sensor uses the Gravity PH2.0-3 connector."],
    model_notes="Board size (50 x 22 mm), supply range, signal type, rotation range, connector type, weight and the three wire colours and their order are from the wiki's specification and pinout tables. The body and dial are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0058 rotation sensor wiki", WIKI + "dfr0058/", "specs (3.3 to 5 V DC, analog, 50 x 22 mm, PH2.0-3, 3600 degrees, 20 g), pinout table (black GND, red VCC, blue Analog Signal Output)")],
    code=dict(title="Print the 3600 degree sensor on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
ROT_SKETCH = """
// Read the DFR0058 multi-turn analog sensor on A0 and print the raw count and the voltage.
// The analog voltage covers 3600 degrees, so turn counting is left to the reader.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(300);
}
"""
emit("dfrobot-rotation-3600", ROT_BUILD, ROT_DATA, "read_rotation", ROT_SKETCH)

# ---------------------------------------------------------------- 10. SEN0017 digital line tracking (3 wires)
LINE_BUILD = board_build(
    "DFRobot Gravity digital line tracking sensor (SEN0017). Units: mm. Z up, board bottom at z=0, sensor down.\n"
    "Module 10 x 28 mm from the wiki (the page gives 10 mm x 28 mm). The three-wire lead is placed by eye on the -Y edge\n"
    "in the wiki's wire order. The infrared emitter and receiver are simple shapes placed by eye.",
    10.0, 28.0,
    [dict(pins=["SIG", "VCC", "GND"], x=-2.54, y=-11.5, side=1,
          text={"SIG": "S", "VCC": "VCC", "GND": "GND"})],
    ['kit.box("ir_pair", 6.0, 6.0, 1.0, 0.0, 3.0, BT, P["ic"], 0.1)',
     'kit.cyl("emitter", 1.2, 1.0, -1.5, 3.0, BT, P["white"], 16)',
     'kit.cyl("receiver", 1.2, 1.0, 1.5, 3.0, BT, P["steel"], 16)'],
    [("sensor", 0.0, 3.0, BT + 1.2)],
)
LINE_PINS = [
    P_("SIG", "S", "sig_out", "Digital output (wiki: 1 - signal). TTL: black lead for LOW output, white lead for HIGH output."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki: 2 - power; specification table: 3.3~5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Power ground (wiki: 3 - power supply negative)."),
]
LINE_DATA = dict(
    name="DFRobot Gravity digital line tracking sensor (SEN0017)", category="sensor",
    summary="A 10 x 28 mm infrared line sensor with a digital TTL output. It reports black or white below it at a distance of 1 to 2 cm.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Power supply", "3.3 to 5 V (wiki)"],
           ["Detecting range", "1 to 2 cm (wiki)"],
           ["Operating current", "less than 10 mA (wiki)"],
           ["Operating temperature", "0 C to +50 C (wiki)"],
           ["Output interface", "3-wire: 1 signal, 2 power, 3 power ground (wiki)"],
           ["Output", "TTL (wiki)"],
           ["Module size", "10 mm x 28 mm (wiki)"],
           ["Module weight", "about 10 g (wiki)"]],
    pins=LINE_PINS,
    parts=[part("sensor", "Infrared pair", "The infrared emitter and receiver that look down at the surface. The wiki gives a detecting range of 1 to 2 cm."),
           part("emitter", "Infrared emitter", "The light that shines down. Drawn as a simple cylinder."),
           part("receiver", "Infrared receiver", "The light receiver next to the emitter. Drawn as a simple cylinder.")],
    gotchas=["The detecting range is 1 to 2 cm (wiki). Mount the sensor within that distance of the line.",
             "The wiki gives TTL output. The signal is a digital level, so read it with digitalRead and not analogRead.",
             "The wiki gives the wire order as 1 signal, 2 power, 3 power ground. Check the lead colours against your board before you wire it.",
             "The wiki gives 0 C to +50 C as the operating range."],
    model_notes="Module size (10 x 28 mm), supply range, detecting range, current, temperature range, output type and the three wire roles in the wiki's numbered order are from the wiki's specification table and page text. The emitter, receiver and body are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0017 line tracking wiki", WIKI + "sen0017/", "specs (3.3 to 5 V, 1 to 2 cm, under 10 mA, 0 to +50 C, 3-wire interface with 1 signal 2 power 3 power negative, TTL, 10 mm x 28 mm, about 10 g)")],
    code=dict(title="Print the line sensor state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
)
LINE_SKETCH = """
// Read the SEN0017 digital line tracking sensor on D2 and print the level.
// The wiki says the output is TTL: HIGH over a white surface, LOW over a black one.
const int SENSOR_PIN = 2;

void setup() {
  pinMode(SENSOR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level = digitalRead(SENSOR_PIN);
  Serial.println(level == HIGH ? "HIGH (white)" : "LOW (black)");
  delay(200);
}
"""
emit("dfrobot-line-tracking", LINE_BUILD, LINE_DATA, "read_line", LINE_SKETCH)
