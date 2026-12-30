"""Batch: DFRobot Gravity and Fermion sensors and modules, part 9 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table. Where the wiki gives pin numbers, those numbers are used; where it gives only a list or
wire colours, that order is used and the model_notes say so. Board outlines are the sizes the wiki gives; the two
modules the wiki gives no size for (SEN0019, SEN0221) use a placeholder board that is marked as such. Headers, chips,
housings and fittings are simple shapes placed by eye: no DFRobot drawing with their positions was used.

    python tools/gen/batch_dfrobot_9.py      (from tools/gen; writes components/<id>/)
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

# ---------------------------------------------------------------- 1. DFR0504 analog signal isolator (5 pins)
ISO_BUILD = board_build(
    "DFRobot Gravity analog signal isolation module (DFR0504). Units: mm. Z up, board bottom at z=0, chips up.\n"
    "Module 42 x 32 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered order: pins 1\n"
    "to 3 on the MCU side, pins 4 and 5 on the sensor side. The isolation barrier chip is a simple box placed by eye.",
    42.0, 32.0,
    [dict(pins=["AOUT", "VCC", "GND", "ISO_GND", "ISO_VCC"], x=-5.08, y=-13.0, side=1,
          text={"AOUT": "A", "VCC": "+", "GND": "-", "ISO_GND": "A", "ISO_VCC": "-"})],
    ['kit.box("isolator_ic", 6.0, 6.0, 1.0, -8.0, 4.0, BT, P["ic"], 0.1)',
     'kit.box("barrier_ic", 6.0, 6.0, 1.0, 8.0, 4.0, BT, P["ic"], 0.1)'],
    [("mcu_side", -8.0, 4.0, BT + 1.1), ("sensor_side", 8.0, 4.0, BT + 1.1)],
)
ISO_PINS = [
    P_("AOUT", "A", "analog", "Analog signal output, 0 to 5.0 V (wiki pin 1, MCU terminal, 'Analog Signal Output (0~5.0V)')."),
    P_("VCC", "+", "power", "Power input VCC, 5.0 V +/-0.1 V (wiki pin 2, MCU terminal, 'Power Input VCC (5.0+/-0.1V)').", accepts=[4.9, 5.1]),
    P_("GND", "-", "gnd", "Power input GND (wiki pin 3, MCU terminal)."),
    P_("ISO_GND", "A", "gnd", "Isolation power output GND (wiki pin 4, sensor terminal, 'Isolation Power Output GND')."),
    P_("ISO_VCC", "-", "power", "Isolation power output VCC, 5.0 V +/-0.2 V (wiki pin 5, sensor terminal, 'Isolation Power Output VCC (5.0+/-0.2V)').", volts=5.0),
]
ISO_DATA = dict(
    name="DFRobot Gravity analog signal isolation module (DFR0504)", category="module",
    summary="A 42 x 32 mm module that passes an analog signal across an isolation barrier. The sensor side gets its own 5 V supply, so a noisy sensor cannot disturb the Uno.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Operating voltage", "5.0 V (wiki)"],
           ["Supply voltage", "5.0 V +/-0.1 V (wiki)"],
           ["Isolation output voltage", "5.0 V +/-0.2 V (wiki)"],
           ["Analog output", "0 to 5.0 V (wiki)"],
           ["Analog error between two terminals", "less than +/-20 mV, typical (wiki)"],
           ["Response time", "4 s, typical (wiki)"],
           ["No-load current", "75 mA (wiki)"],
           ["Connector type", "PH2.0-3P (wiki)"],
           ["Dimension", "42 x 32 mm (wiki)"]],
    pins=ISO_PINS,
    parts=[part("mcu_side", "MCU-side terminal", "The side that connects to the Uno: the analog output, supply and ground (wiki pins 1 to 3)."),
           part("sensor_side", "Sensor-side terminal", "The isolated side that powers the sensor: isolation GND and VCC (wiki pins 4 and 5). Keep these separate from the MCU side.")],
    gotchas=["The wiki gives 4 seconds as the typical response time. A slow reading is normal, so wait before you trust the first values.",
             "The MCU-side and sensor-side grounds are separate. Do not join the sensor-side GND to the Uno's GND, because that defeats the isolation.",
             "The wiki gives 75 mA as the no-load current. The module's current draw adds to the Uno's 5 V budget.",
             "The wiring example takes only the MCU-side pins. Power the sensor from the isolated output (pins 4 and 5), not from the Uno."],
    model_notes="Module size (42 x 32 mm), supply and isolation output voltages, analog output range, analog error, response time, no-load current, connector type and the five pin names and numbers are from the wiki's specification table and pinout table. The wiki gives the two sides of the module; the sides are drawn as two blocks placed by eye.",
    sources=[S("DFRobot DFR0504 analog isolation module wiki", WIKI + "dfr0504/", "specs (5.0 V, supply 5.0 +/-0.1 V, isolation output 5.0 +/-0.2 V, analog output 0 to 5.0 V, error less than +/-20 mV, 4 s response, 75 mA no-load, PH2.0-3P, 42 x 32 mm), pinout table (1 A analog output, 2 + VCC, 3 - GND, 4 A isolation GND, 5 - isolation VCC)")],
    code=dict(title="Read the isolated analog signal on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("AOUT", "A0")],
)
ISO_SKETCH = """
// Read the DFR0504 isolated analog output on A0 and print the volts.
// The sensor side is powered from the module's isolation output, so it is not wired here.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("isolated volts ");
  Serial.println(volts, 3);
  delay(500);
}
"""
emit("dfrobot-analog-isolator", ISO_BUILD, ISO_DATA, "read_isolated", ISO_SKETCH)

# ---------------------------------------------------------------- 2. SEN0289 digital shake sensor (3 pins)
SHAKE_BUILD = board_build(
    "DFRobot Gravity digital shake sensor (SEN0289). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30 x 22 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's list order\n"
    "(VCC, GND, Digital). The shake switch and the two indicator LEDs are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["VCC", "GND", "DO"], x=-2.54, y=-9.5, side=1,
          text={"VCC": "+", "GND": "-", "DO": "D"})],
    ['kit.cyl("shake_switch", 2.5, 3.0, 0.0, 2.0, BT, P["steel"], 24)',
     'kit.cyl("power_led", 1.0, 0.8, -8.0, 6.0, BT, P["red"], 16)',
     'kit.cyl("shake_led", 1.0, 0.8, 8.0, 6.0, BT, P["plastic"], 16)'],
    [("switch", 0.0, 2.0, BT + 3.0)],
)
SHAKE_PINS = [
    P_("VCC", "+", "power", "Power VCC, 3.3 V to 5.5 V (wiki pinout list: Power VCC (3.3~5.5V); specification table: 3.3V~5.0V).", accepts=[3.3, 5.5]),
    P_("GND", "-", "gnd", "Power GND (wiki pinout list)."),
    P_("DO", "D", "sig_out", "Digital output. HIGH when the sensor is still, and a LOW pulse when it is shaken (wiki pinout list)."),
]
SHAKE_DATA = dict(
    name="DFRobot Gravity digital shake sensor (SEN0289)", category="sensor",
    summary="A 30 x 22 mm shake switch with a digital output. It gives a low pulse when the board is shaken, and it needs no accelerometer.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Input voltage (VCC)", "3.3 V to 5.0 V (wiki specification table); 3.3 V to 5.5 V (wiki pinout)"],
           ["Switch life span", "more than 200,000 times (wiki)"],
           ["Interface", "Gravity 3-pin digital (wiki)"],
           ["Dimension", "30.0 mm x 22.0 mm (wiki)"],
           ["Indicators", "Red power LED; blue shake LED (wiki)"]],
    pins=SHAKE_PINS,
    parts=[part("switch", "Shake switch", "The switch that closes with motion. The wiki gives a life span of more than 200,000 times."),
           part("power_led", "Power LED", "The red LED lit when the module has power (wiki: PWR)."),
           part("shake_led", "Shake LED", "The blue LED lit when a shake is detected (wiki: ON). Drawn as a simple LED.")],
    gotchas=["The wiki gives a high level when still and a low pulse when shaken. Watch for the falling edge, not a steady low.",
             "The wiki gives two supply ranges: 3.3 V to 5.0 V in the specification table and 3.3 V to 5.5 V in the pinout. Use 5 V from the Uno, which is inside both.",
             "The wiki gives a switch life of more than 200,000 times. A shake switch wears like any mechanical contact.",
             "The wiki's pinout is a list without pin numbers. The model follows the list order: VCC, GND, Digital."],
    model_notes="Board size (30.0 x 22.0 mm), supply ranges, switch life, interface and the three pin names are from the wiki's specification table and pinout list. The wiki gives the pinout as a list, so the header order follows that list. The switch and LEDs are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0289 digital shake sensor wiki", WIKI + "sen0289/", "specs (3.3 to 5.0 V, 3.3 to 5.5 V in pinout, more than 200,000 times, Gravity 3P digital, 30.0 x 22.0 mm), pinout list (+ VCC, - GND, D digital output)")],
    code=dict(title="Print the shake sensor state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("DO", "D2")],
)
SHAKE_SKETCH = """
// Read the SEN0289 digital shake sensor on D2. The wiki says HIGH when still and a LOW pulse when shaken.
const int SHAKE_PIN = 2;

void setup() {
  pinMode(SHAKE_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(SHAKE_PIN) == LOW) {
    Serial.println("shake");
    delay(50);
  }
}
"""
emit("dfrobot-shake-sensor", SHAKE_BUILD, SHAKE_DATA, "read_shake", SHAKE_SKETCH)

# ---------------------------------------------------------------- 3. SEN0175 ML8511 UV sensor (3 pins)
UV_BUILD = board_build(
    "DFRobot Gravity ML8511 analog UV sensor (SEN0175). Units: mm. Z up, board bottom at z=0, sensor up.\n"
    "Board 30 x 22 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's list order\n"
    "(VCC, GND, Signal). The UV photodiode window is a simple shape placed by eye.",
    30.0, 22.0,
    [dict(pins=["VCC", "GND", "SIG"], x=-2.54, y=-9.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "SIG": "S"})],
    ['kit.box("uv_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("uv_window", 4.0, 4.0, 0.3, 0.0, 4.5, BT, P["plastic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.2)],
)
UV_PINS = [
    P_("VCC", "VCC", "power", "Power, 3.3 V or 5 V (wiki pinout text: VCC (3.3V/5V); specification table: 3.3V - 5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pinout text)."),
    P_("SIG", "Signal", "sig_out", "Analog output, 1.0 to 2.8 V DC (wiki interface row: analog voltage output 1.0 - 2.8 VDC).", drives_v=2.8),
]
UV_DATA = dict(
    name="DFRobot Gravity ML8511 analog UV sensor (SEN0175)", category="sensor",
    summary="A 30 x 22 mm UV intensity sensor with an analog output. It covers UV-A and UV-B, and its output rises with UV intensity.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply voltage", "3.3 V to 5 V (wiki)"],
           ["Interface", "Gravity analog, PH2.0-3P, analog voltage output 1.0 to 2.8 V DC (wiki)"],
           ["Sensitivity wavelength", "UV-A 320 to 400 nm; UV-B 280 to 320 nm (wiki)"],
           ["Operating temperature", "-20 to 70 C (wiki)"],
           ["Dimension", "30 x 22 mm (wiki)"]],
    pins=UV_PINS,
    parts=[part("sensor", "ML8511 UV chip", "The UV photodiode amplifier named in the wiki's title. The wiki gives UV-A 320 to 400 nm and UV-B 280 to 320 nm."),
           part("uv_window", "UV window", "The window the UV light passes through. Drawn as a simple plate; the wiki gives no drawing of it.")],
    gotchas=["The wiki gives an output of 1.0 to 2.8 V. The output does not reach 0 V in darkness, so a reading near 1 V is the dark level, not an error.",
             "The wiki gives 280 to 400 nm as the sensitivity range. Visible light outside that band does not move the reading.",
             "The wiki gives no conversion from volts to UV index or mW/cm2. The sketch prints volts only.",
             "The wiki gives -20 C to 70 C as the operating range. Keep the sensor in that range."],
    model_notes="Board size (30 x 22 mm), supply range, analog output range, wavelength bands, operating temperature and the three pin names and order are from the wiki's specification table and pinout text. The UV window and chip are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0175 ML8511 UV sensor wiki", WIKI + "sen0175/", "specs (3.3 to 5 V, Gravity analog PH2.0-3P, 1.0 to 2.8 V DC, UV-A 320 to 400 nm, UV-B 280 to 320 nm, -20 to 70 C, 30 x 22 mm), pinout text (VCC 3.3V/5V, GND, Signal analog output)")],
    code=dict(title="Print the UV sensor voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
UV_SKETCH = """
// Read the SEN0175 ML8511 UV sensor on A0 and print the volts.
// The wiki gives a 1.0 V to 2.8 V output and no UV conversion, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("UV volts ");
  Serial.println(volts, 3);
  delay(500);
}
"""
emit("dfrobot-ml8511-uv", UV_BUILD, UV_DATA, "read_uv", UV_SKETCH)

# ---------------------------------------------------------------- 4. SEN0250 BMI160 6-axis IMU (7 pins)
BMI_BUILD = board_build(
    "DFRobot Gravity I2C BMI160 6-axis inertial motion sensor (SEN0250). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 22 x 27 mm from the wiki. The seven-pin row is placed by eye on the -Y edge in the wiki's list order (VCC, GND,\n"
    "SCL, SDA, INT1, INT2, SDO). The IMU chip is a simple box placed by eye.",
    22.0, 27.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA", "INT1", "INT2", "SDO"], x=-7.62, y=-11.5, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D", "INT1": "INT1", "INT2": "INT2", "SDO": "SDO"})],
    ['kit.box("imu_chip", 4.5, 4.5, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.2)],
)
BMI_PINS = [
    P_("VCC", "+", "power", "Power, 3.2 V to 6 V (wiki pinout list: VCC 3.2~6V).", accepts=[3.2, 6.0]),
    P_("GND", "-", "gnd", "Ground (wiki pinout list: GND)."),
    P_("SCL", "C", "io", "I2C clock (wiki pinout list: I2C-SCL)."),
    P_("SDA", "D", "io", "I2C data (wiki pinout list: I2C-SDA)."),
    P_("INT1", "INT1", "sig_out", "Configurable interrupt output 1 (wiki pinout list)."),
    P_("INT2", "INT2", "sig_out", "Configurable interrupt output 2 (wiki pinout list)."),
    P_("SDO", "SDO", "ctl", "Chooses the I2C address: GND gives 0x68, VCC gives 0x69 (the default) (wiki pinout list)."),
]
BMI_DATA = dict(
    name="DFRobot Gravity I2C BMI160 6-axis inertial motion sensor (SEN0250)", category="sensor",
    summary="A 22 x 27 mm BMI160 accelerometer and gyroscope on a Gravity I2C lead. It has a 1024-byte FIFO and two interrupt outputs.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.2 V to 6 V (wiki)"],
           ["Current consumption", "less than 1 mA (wiki)"],
           ["Interface", "Gravity-IIC (wiki)"],
           ["Acceleration range", "+/-2 g, +/-4 g, +/-8 g, +/-16 g (wiki)"],
           ["Gyroscope range", "+/-125, +/-250, +/-500, +/-1000, +/-2000 degrees/s (wiki)"],
           ["Acceleration zero-g offset", "+/-40 mg (wiki)"],
           ["Gyroscope zero-g offset", "+/-10 degrees/s (wiki)"],
           ["Programmable frequency", "25/32 Hz to 1600 Hz (wiki)"],
           ["Shock resistance", "1000 g x 200 us (wiki)"],
           ["In-built FIFO", "1024 bytes (wiki)"],
           ["Working temperature", "-40 C to 85 C (wiki)"],
           ["Dimension", "22 x 27 mm (wiki)"]],
    pins=BMI_PINS,
    parts=[part("sensor", "BMI160 IMU chip", "The Bosch 6-axis accelerometer and gyroscope named in the wiki title. The wiki gives a 1024-byte FIFO and two interrupt outputs.")],
    gotchas=["The wiki gives the I2C address as 0x68 when SDO is GND and 0x69 when SDO is VCC (the default). Check which one your board uses with the scan.",
             "The wiki gives 3.2 V to 6 V for the supply. The Uno's 5 V pin is inside that range.",
             "The wiki's pinout is a list without pin numbers. The model follows the list order: VCC, GND, SCL, SDA, INT1, INT2, SDO.",
             "INT1 and INT2 are configurable interrupt outputs (wiki). The example does not use them."],
    model_notes="Board size (22 x 27 mm), supply range, current, ranges and offsets, programmable frequency, shock resistance, FIFO, temperature range and the seven pin names are from the wiki's specification table and pinout list. The wiki gives the pinout as a list, so the header order follows that list. The IMU chip is a simple box placed by eye.",
    sources=[S("DFRobot SEN0250 BMI160 wiki", WIKI + "sen0250/", "specs (3.2 to 6 V, less than 1 mA, +/-2 to +/-16 g, +/-125 to +/-2000 degrees/s, +/-40 mg, +/-10 degrees/s, 25/32 Hz to 1600 Hz, 1000 g x 200 us, 1024 byte FIFO, -40 to 85 C, 22 x 27 mm), pinout list (+, -, C, D, INT1, INT2, SDO with 0x68 or 0x69)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-bmi160-i2c", BMI_BUILD, BMI_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 5. SEN0019 digital adjustable infrared proximity sensor (3 wires)
IRP_BUILD = board_build(
    "DFRobot Gravity digital adjustable infrared proximity sensor (SEN0019). Units: mm. Z up, board bottom at z=0.\n"
    "The wiki gives no board size, so the 30 x 22 mm board here is a PLACEHOLDER placed by eye, not a measured size. The\n"
    "three-wire lead is placed by eye on the -Y edge in the wiki's list order (5 V, GND, Signal). The emitter and receiver\n"
    "are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["VCC", "GND", "SIG"], x=-2.54, y=-9.5, side=1,
          text={"VCC": "5V", "GND": "GND", "SIG": "S"})],
    ['kit.cyl("ir_emitter", 1.4, 1.2, -4.0, 4.0, BT, P["white"], 16)',
     'kit.cyl("ir_receiver", 1.4, 1.2, 4.0, 4.0, BT, P["steel"], 16)',
     'kit.box("sensor_ic", 6.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("sensor", 0.0, 2.0, BT + 1.2)],
)
IRP_PINS = [
    P_("VCC", "5V", "power", "Power supply, 5 V (wiki: Brown - 5V; specification table: power supply 5V).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki: Blue - GND)."),
    P_("SIG", "Signal", "sig_out", "Signal output (wiki: Black - Signal). The wiki gives no output level; the sketch reads HIGH or LOW only."),
]
IRP_DATA = dict(
    name="DFRobot Gravity digital adjustable infrared proximity sensor (SEN0019)", category="sensor",
    summary="An infrared proximity switch with an adjustable distance. It has a transmitter and receiver in one unit, and a digital output that switches when a surface is in range.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Power supply", "5 V (wiki)"],
           ["Working current", "less than 100 mA (wiki)"],
           ["Recommended operating distance", "10 to 80 cm (wiki)"],
           ["Minimum operating distance", "3 cm, on a non-reflective black plane (wiki)"],
           ["Maximum operating distance", "90 cm, on a flat reflective white plane (wiki)"],
           ["Wire colours", "Brown 5 V, Blue GND, Black Signal (wiki)"]],
    pins=IRP_PINS,
    parts=[part("sensor", "Infrared sensor circuit", "The circuit that drives the infrared emitter and reads the receiver, with the adjustment that sets the distance. The wiki gives no circuit detail."),
           part("ir_emitter", "Infrared emitter", "The infrared LED that sends the light out. Drawn as a simple cylinder."),
           part("ir_receiver", "Infrared receiver", "The receiver that sees the reflected light. Drawn as a simple cylinder.")],
    gotchas=["The wiki gives 3 cm as the minimum distance on a black surface and 90 cm on a white one. The reading depends on the surface's reflectance.",
             "The wiki gives 10 to 80 cm as the recommended distance. Mount the sensor so the target sits in that range.",
             "The wiki gives no output level for the Signal wire, so the sketch prints HIGH or LOW only.",
             "The wiki gives no board size. The model's board is a placeholder: measure the module before you design a mount."],
    model_notes="Power (5 V), current, distance figures, and the wire colours and order are from the wiki's specification table and pinout text. The wiki gives no board size, so the 30 x 22 mm board is a placeholder placed by eye. The emitter, receiver and circuit are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0019 infrared proximity sensor wiki", WIKI + "sen0019/", "specs (5 V, less than 100 mA, 10 to 80 cm, 3 cm on black, 90 cm on white), pinout text (Brown 5V, Blue GND, Black Signal)")],
    code=dict(title="Print the proximity state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
)
IRP_SKETCH = """
// Read the SEN0019 infrared proximity sensor on D2 and print its state.
// The wiki gives no output level, so the sketch prints HIGH or LOW only.
const int PROX_PIN = 2;

void setup() {
  pinMode(PROX_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(PROX_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
"""
emit("dfrobot-ir-proximity-sen0019", IRP_BUILD, IRP_DATA, "read_prox", IRP_SKETCH)

# ---------------------------------------------------------------- 6. SEN0221 360-degree Hall angle sensor (3 pins)
HALL_BUILD = board_build(
    "DFRobot Gravity 360 degree Hall angle sensor (SEN0221). Units: mm. Z up, board bottom at z=0, shaft up.\n"
    "The wiki gives no body size, so the 30 x 22 mm board here is a PLACEHOLDER placed by eye, not a measured size. The\n"
    "three-pin Gravity row is placed by eye in the wiki's numbered order (1 Signal, 2 VCC, 3 GND). The shaft and magnet\n"
    "housing are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["SIG", "VCC", "GND"], x=-2.54, y=-9.5, side=1,
          text={"SIG": "Signal", "VCC": "VCC", "GND": "GND"})],
    ['kit.cyl("magnet_housing", 6.0, 6.0, 0.0, 0.0, BT, P["plastic"], 32)',
     'kit.cyl("shaft", 3.0, 8.0, 0.0, 0.0, BT + 6.0, P["steel"], 24)',
     'kit.box("hall_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("sensor", 0.0, 0.0, BT + 6.0)],
)
HALL_PINS = [
    P_("SIG", "Signal", "analog", "Analog signal output, 0 to 5 V DC ratiometric (wiki pin 1, Analog Signal; specification table: output signal 0-5V DC (ratio))."),
    P_("VCC", "VCC", "power", "Power +, 5 V +/-10 % (wiki pin 2; specification table: operating voltage 5V +/-10%).", accepts=[4.5, 5.5]),
    P_("GND", "GND", "gnd", "Power - (wiki pin 3)."),
]
HALL_DATA = dict(
    name="DFRobot Gravity 360 degree Hall angle sensor (SEN0221)", category="sensor",
    summary="A 360 degree magnetic angle sensor with a 6 mm D-shaft. It gives an analog output that follows the shaft angle, with no stop point.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Mechanical angle", "0 to 360 degrees, no stop (wiki)"],
           ["Operating voltage", "5 V +/-10 % (wiki)"],
           ["Operating current", "less than 13.5 mA (wiki)"],
           ["Output signal", "0 to 5 V DC, ratio (wiki)"],
           ["Resolution", "0.088 degrees, 12-bit ADC (wiki)"],
           ["Accuracy", "+/-0.3 % FS (wiki)"],
           ["Output shaft", "6 mm D-sharp (wiki)"],
           ["Rotational torque", "less than 5 mN.m (wiki)"],
           ["Refresh rate", "0.6 ms; 0.2 ms in high speed (wiki)"]],
    pins=HALL_PINS,
    parts=[part("sensor", "Hall angle sensor", "The Hall-effect chip that reads the magnet's angle. The wiki gives a 0.088 degree resolution from a 12-bit ADC."),
           part("magnet_housing", "Magnet housing", "The housing that carries the magnet on the shaft. Drawn as a simple cylinder."),
           part("shaft", "6 mm D-shaft", "The output shaft with a D-flat (wiki: 6 mm D-sharp). Drawn as a simple cylinder.")],
    gotchas=["The wiki gives 0 to 360 degrees with no stop. The output wraps around, so count turns in code if you need the total rotation.",
             "The wiki gives 5 V +/-10 % as the supply and a 0 to 5 V ratio output. Use a 5 V supply and read the output on an analog pin.",
             "The wiki gives 0.088 degrees per count at 12 bits. Do not expect more detail than that from the reading.",
             "The wiki gives no body size. The model's board is a placeholder: measure the module before you design a mount."],
    model_notes="Angle range, supply, current, output range, resolution, accuracy, shaft, torque and refresh figures and the three pin names and numbers are from the wiki's specification table and pinout table. The wiki gives no body size, so the 30 x 22 mm board is a placeholder placed by eye. The magnet housing and shaft are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0221 Hall angle sensor wiki", WIKI + "sen0221/", "specs (0 to 360 degrees no stop, 5 V +/-10 %, less than 13.5 mA, 0 to 5 V DC ratio, 0.088 degrees 12-bit, +/-0.3 % FS, 6 mm D-sharp, less than 5 mN.m, 0.6 ms and 0.2 ms), pinout table (1 Signal, 2 VCC, 3 GND)")],
    code=dict(title="Print the angle voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
HALL_SKETCH = """
// Read the SEN0221 Hall angle sensor on A0 and print the raw count and the voltage.
// The output is a 0 to 5 V ratio over 0 to 360 degrees and wraps around, so the sketch does not count turns.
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
  delay(200);
}
"""
emit("dfrobot-hall-angle-sen0221", HALL_BUILD, HALL_DATA, "read_angle", HALL_SKETCH)

# ---------------------------------------------------------------- 7. SEN0414 SHTC3 temperature and humidity, Fermion (4 pins)
SHTC3_BUILD = board_build(
    "DFRobot Fermion SHTC3 temperature and humidity sensor (SEN0414). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 14 x 17 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "sensor chip is a simple box placed by eye.",
    14.0, 17.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-5.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"})],
    ['kit.box("shtc3_chip", 3.0, 3.0, 1.0, 0.0, 1.5, BT, P["ic"], 0.1)'],
    [("sensor", 0.0, 1.5, BT + 1.1)],
)
SHTC3_PINS = [
    P_("VCC", "VCC", "power", "Positive pole, 3.3 V to 5 V (wiki pin 1; specification table: operating voltage 3.3V~5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Negative pole (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
]
SHTC3_DATA = dict(
    name="DFRobot Fermion SHTC3 temperature and humidity sensor (SEN0414)", category="sensor",
    summary="A 14 x 17 mm SHTC3 module on I2C. It reads humidity from 0 to 100 % RH and temperature from -40 to 125 C.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Operating current", "0.45 mA (wiki)"],
           ["Communication interface", "I2C (wiki)"],
           ["Humidity range", "0 to 100 % RH (wiki)"],
           ["Humidity accuracy", "+/-2 % (wiki)"],
           ["Temperature range", "-40 to +125 C (wiki)"],
           ["Temperature accuracy", "+/-0.2 C (wiki)"],
           ["Response time", "8 s, tau 63 % (wiki)"],
           ["Dimension", "14 x 17 mm (wiki)"]],
    pins=SHTC3_PINS,
    parts=[part("sensor", "SHTC3 sensor chip", "The Sensirion temperature and humidity chip named in the wiki title. The wiki gives an 8 s response time at tau 63 %.")],
    gotchas=["The wiki gives an 8 second response time at tau 63 %. Wait a few readings after a change before you trust the value.",
             "The wiki gives -40 C to +125 C and 0 to 100 % RH as the ranges. The accuracy figures apply within the typical range.",
             "The wiki gives I2C but no address. Run the scan in the sketch first and use the address it prints.",
             "The wiki gives 3.3 V to 5 V for the supply, so the Uno's 5 V pin is inside the range."],
    model_notes="Board size (14 x 17 mm), supply, current, interface, ranges, accuracies, response time and the four pin names and numbers are from the wiki's specification table and pinout table. The chip is a simple box placed by eye.",
    sources=[S("DFRobot SEN0414 SHTC3 Fermion wiki", WIKI + "sen0414/", "specs (3.3 to 5 V, 0.45 mA, I2C, 0 to 100 %RH, +/-2 %, -40 to +125 C, +/-0.2 C, 8 s tau 63 %, 14 x 17 mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-shtc3-fermion", SHTC3_BUILD, SHTC3_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 8. SEN0343 LWLP5000 differential pressure (4 pins)
LWLP_BUILD = board_build(
    "DFRobot Fermion LWLP5000 differential pressure sensor breakout (SEN0343). Units: mm. Z up, board bottom at z=0.\n"
    "Board 14.5 x 24 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "pressure port and the sensor package are simple shapes placed by eye.",
    14.5, 24.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-9.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"})],
    ['kit.box("pressure_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("port", 2.0, 5.0, 0.0, 8.0, BT, P["plastic"], 24)'],
    [("sensor", 0.0, 2.0, BT + 1.1)],
)
LWLP_PINS = [
    P_("VCC", "VCC", "power", "Positive, 3.3 V to 5 V (wiki pin 1; specification table: operating voltage 3.3V~5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Negative (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C data line, as the wiki names it (wiki pin 3: I2C data line; the wiki's table names it for the clock line)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
]
LWLP_DATA = dict(
    name="DFRobot Fermion LWLP5000 differential pressure sensor breakout (SEN0343)", category="sensor",
    summary="A 14.5 x 24 mm differential pressure breakout on I2C, for air pressure differences up to plus or minus 500 Pa.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Operating range", "+/-500 Pa (+/-1.5 % FS) (wiki)"],
           ["Operating current", "less than 5 mA (wiki)"],
           ["Communication", "I2C (wiki)"],
           ["I2C address", "0x00, as the wiki lists it (wiki)"],
           ["Operating temperature", "-40 C to 85 C (wiki)"],
           ["Temperature compensation range", "-5 C to 65 C (wiki)"],
           ["Dimension", "14.5 x 24 mm (wiki)"]],
    pins=LWLP_PINS,
    parts=[part("sensor", "Pressure sensing element", "The differential pressure element named in the wiki title. The wiki gives a range of plus or minus 500 Pa."),
           part("port", "Pressure port", "The port that connects the two air pressures. Drawn as a simple cylinder; the wiki gives no port size.")],
    gotchas=["The wiki gives plus or minus 500 Pa as the range. Do not expect readings for larger pressure differences.",
             "The wiki lists the I2C address as 0x00, which is not a normal 7-bit address. Run the scan and use the address it prints.",
             "The wiki's pin 3 is named SCL in the table but described as an I2C data line in its text. Check the silkscreen before you wire it, and use the scan to test the bus.",
             "The wiki gives -5 C to 65 C as the temperature compensation range. Outside that range the readings are less reliable."],
    model_notes="Board size (14.5 x 24 mm), supply, range, current, interface, temperature ranges and the four pin names and numbers are from the wiki's specification table and pinout table. The wiki's pin 3 description conflicts with its label, and both are shown. The pressure port and the sensor are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0343 LWLP5000 Fermion wiki", WIKI + "sen0343/", "specs (3.3 to 5 V, +/-500 Pa, +/-1.5 % FS, less than 5 mA, I2C, address 0x00, -40 to 85 C, compensation -5 to 65 C, 14.5 x 24 mm), pinout table (1 VCC, 2 GND, 3 SCL with text 'I2C data line', 4 SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-lwlp5000-i2c", LWLP_BUILD, LWLP_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 9. DFR0117 32 KB I2C EEPROM (4 pins)
EE_BUILD = board_build(
    "DFRobot Gravity 32 KB I2C EEPROM memory module (DFR0117). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30.00 x 21.05 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's list order (+, -,\n"
    "C, D). The memory chip is a simple box placed by eye.",
    30.0, 21.05,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-8.5, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D"})],
    ['kit.box("eeprom_chip", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)'],
    [("memory", 0.0, 2.0, BT + 1.1)],
    holes=[(-12.0, -8.0), (12.0, 8.0)],
)
EE_PINS = [
    P_("VCC", "+", "power", "Power, 2.5 V to 5.5 V (wiki pinout table: +, VCC, +2.5V to 5.5V).", accepts=[2.5, 5.5]),
    P_("GND", "-", "gnd", "Ground (wiki pinout table: GND, Ground)."),
    P_("SCL", "C", "io", "I2C serial clock (wiki pinout table: SCL, I2C Serial Clock)."),
    P_("SDA", "D", "io", "I2C serial data (wiki pinout table: SDA, I2C Serial Data)."),
]
EE_DATA = dict(
    name="DFRobot Gravity 32 KB I2C EEPROM memory module (DFR0117)", category="module",
    summary="A 30 x 21 mm module with a 32 KB (256 Kbit) I2C EEPROM. It keeps data when the power is off.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Power supply", "2.5 V to 5.5 V (wiki)"],
           ["Technology", "Low-power CMOS (wiki)"],
           ["Read current", "400 uA maximum at 5.5 V, 400 kHz (wiki)"],
           ["Standby current", "1 uA maximum at 3.6 V, industrial temperature (wiki)"],
           ["Interface", "I2C 2-wire serial (wiki)"],
           ["EEPROM", "32K x 8 (256 Kbit) (wiki)"],
           ["Size", "30.00 x 21.05 mm (wiki)"],
           ["Mounting hole diameter", "3.5 mm (wiki)"]],
    pins=EE_PINS,
    parts=[part("memory", "EEPROM chip", "The 256 Kbit I2C EEPROM the wiki describes as 32K x 8. It keeps its contents without power."),],
    gotchas=["The wiki gives 2.5 V to 5.5 V for the supply, so the Uno's 5 V pin is inside the range.",
             "The wiki gives 1 uA maximum standby at 3.6 V for the industrial temperature range. Standby current is not the same as the read current.",
             "The wiki gives a 3.5 mm mounting hole diameter. The model shows the holes, not the mounting screws.",
             "The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints."],
    model_notes="Board size (30.00 x 21.05 mm), supply range, currents, the 32K x 8 (256 Kbit) size, mounting hole and the four pin names and order are from the wiki's specification table and pinout table. The chip is a simple box placed by eye.",
    sources=[S("DFRobot DFR0117 I2C EEPROM module wiki", WIKI + "dfr0117/", "specs (2.5 to 5.5 V, low-power CMOS, 400 uA at 5.5 V 400 kHz, 1 uA standby at 3.6 V, I2C 2-wire, 32K x 8 (256 Kbit), 30.00 x 21.05 mm, 3.5 mm mounting hole), pinout table (+ VCC, - GND, C SCL, D SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-eeprom-32kb-i2c", EE_BUILD, EE_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 10. DFR1132 linear Hall sensor (3 pins)
LHALL_BUILD = board_build(
    "DFRobot Gravity linear Hall sensor (DFR1132). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 27 x 32 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's numbered order (1 A,\n"
    "2 VCC, 3 GND). The Hall chip, indicator LED and PH2.0 connector are simple shapes placed by eye.",
    27.0, 32.0,
    [dict(pins=["SIG", "VCC", "GND"], x=-2.54, y=-13.5, side=1,
          text={"SIG": "A", "VCC": "VCC", "GND": "GND"})],
    ['kit.box("hall_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)',
     'kit.cyl("indicator_led", 1.2, 0.8, 6.0, 10.0, BT, P["red"], 16)'],
    [("sensor", 0.0, 4.0, BT + 1.1)],
)
LHALL_PINS = [
    P_("SIG", "A", "analog", "Output signal, analog (wiki pin 1, Output Signal). The voltage follows the magnetic field strength."),
    P_("VCC", "VCC", "power", "Power supply (positive), 3.3 V to 5 V (wiki pin 2; specification table: operating voltage 3.3~5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Power supply (negative) (wiki pin 3)."),
]
LHALL_DATA = dict(
    name="DFRobot Gravity linear Hall sensor (DFR1132)", category="sensor",
    summary="A 27 x 32 mm linear Hall sensor with an analog output and an on-board LED. It reads magnetic field strength up to plus or minus 1200 gauss.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Power supply current", "4.2 to 8 mA (wiki)"],
           ["Magnetic field range", "+/-1200 GS (wiki)"],
           ["Onboard indicator", "LED (wiki)"],
           ["Detection distance", "less than 1 cm; depends on the field strength and direction (wiki)"],
           ["Data type", "Analog (wiki)"],
           ["Interface type", "PH2.0-3P (wiki)"],
           ["Dimensions", "27 x 32 mm (wiki)"]],
    pins=LHALL_PINS,
    parts=[part("sensor", "Linear Hall chip", "The Hall-effect chip that gives an analog voltage for the field strength. The wiki gives a range of plus or minus 1200 gauss."),
           part("indicator_led", "Indicator LED", "The on-board LED (wiki: LED). The wiki gives no rule for when it lights.")],
    gotchas=["The wiki gives less than 1 cm as the detection distance, and the figure depends on the field strength and direction. Test with your magnet first.",
             "The wiki gives plus or minus 1200 gauss as the range. A stronger magnet gives a reading at the end of the scale, not more detail.",
             "The wiki gives 3.3 V to 5 V for the supply, so the Uno's 5 V pin is inside the range.",
             "The wiki gives no volt-to-gauss formula. The sketch prints volts only."],
    model_notes="Board size (27 x 32 mm), supply range, current, field range, detection distance, the analog output, the connector and the three pin names and numbers are from the wiki's specification table and pinout table. The chip, LED and connector are simple shapes placed by eye.",
    sources=[S("DFRobot DFR1132 linear Hall sensor wiki", WIKI + "dfr1132/", "specs (3.3 to 5 V, 4.2 to 8 mA, +/-1200 GS, LED, less than 1 cm, analog, PH2.0-3P, 27 x 32 mm), pinout table (1 A output signal, 2 VCC, 3 GND)")],
    code=dict(title="Print the Hall sensor voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
LHALL_SKETCH = """
// Read the DFR1132 linear Hall sensor on A0 and print the volts.
// The wiki gives no volt-to-gauss formula, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("Hall volts ");
  Serial.println(volts, 3);
  delay(200);
}
"""
emit("dfrobot-linear-hall", LHALL_BUILD, LHALL_DATA, "read_hall", LHALL_SKETCH)
