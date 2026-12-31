"""Batch: DFRobot Gravity and Fermion modules, part 12 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table (or, where the wiki gives only a list, that list's order). Where the wiki gives no board
size the model uses a placeholder outline and says so in model_notes. Headers, chips and fittings are simple shapes
placed by eye.

    python tools/gen/batch_dfrobot_12.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit as _emit, COMP
from pathlib import Path

WIKI = "https://wiki.dfrobot.com/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BLACK = "(0.02, 0.02, 0.025)"
BT = 1.6
VERIFIED = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/scratchpad/agents/dfrobot5/verified.txt")


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor in the body lines gets one at the board centre."""
    assert not (COMP / cid).exists(), f"{cid} already exists"
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 4.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def U(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def R(pins, y, text=None, side=1, x=None, dir="x"):
    """A header row of 2.54 mm pins. dir 'x' centres on x=0 unless x is given; dir 'y' runs down from y."""
    if x is None:
        x = -(len(pins) - 1) * 1.27
    return dict(pins=pins, x=x, y=y, side=side, dir=dir, text=text or {})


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


def verified(cid, lines):
    with open(VERIFIED, "a", encoding="utf-8") as f:
        for ln in lines:
            f.write(f"{cid} | {ln}\n")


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

# ---------------------------------------------------------------- 21. SEN0101 TCS3200 colour sensor (Fermion)
TCS32_BUILD = board_build(
    "DFRobot Fermion TCS3200 colour sensor breakout (SEN0101). Units: mm. Z up, board bottom at z=0.\n"
    "Board 28.4 x 28.4 mm from the wiki. The eight pins sit on a 2.54 mm header on the -Y edge in the wiki's\n"
    "numbering: S0 (1), S1 (2), OE (3), GND (4), VDD (5), OUT (6), S2 (7), S3 (8). The sensor chip is a block placed by eye.",
    28.4, 28.4,
    [R(["S0", "S1", "OE", "GND", "VDD", "OUT", "S2", "S3"], -11.0,
       text={"S0": "S0", "S1": "S1", "OE": "OE", "GND": "GND", "VDD": "VDD", "OUT": "OUT", "S2": "S2", "S3": "S3"})],
    ['kit.box("colour_ic", 6.0, 6.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("lens", 8.0, 8.0, 0.8, 0.0, 2.0, BT + 1.2, P["crystal"], 0.2)'],
    [("colour_ic", 0.0, 2.0, BT + 1.2), ("lens", 0.0, 2.0, BT + 2.0)],
)
TCS32_PINS = [
    P_("S0", "S0", "input", "Output frequency scaling selection input (wiki table: S0, S1 pins 1 and 2)."),
    P_("S1", "S1", "input", "Output frequency scaling selection input (wiki table: S0, S1 pins 1 and 2)."),
    P_("OE", "OE", "sig_in", "Output enable, active low (wiki table: OE(3), enable for fo, active low). Tied to GND in the wiring example."),
    P_("GND", "GND", "gnd", "Power supply ground (wiki table: GND(4))."),
    P_("VDD", "VDD", "power", "Supply voltage (wiki table: VDD(5)). Single-supply operation 2.7V to 5.5V (wiki).", accepts=[2.7, 5.5]),
    P_("OUT", "OUT", "sig_out", "Output frequency (wiki table: OUT, output frequency). Pin number 6 is not printed in the wiki's row; it is the only one of the eight not numbered elsewhere on the table."),
    P_("S2", "S2", "input", "Photodiode type selection input (wiki table: S2, S3 pins 7 and 8)."),
    P_("S3", "S3", "input", "Photodiode type selection input (wiki table: S2, S3 pins 7 and 8)."),
]
TCS32_DATA = dict(
    name="DFRobot Fermion TCS3200 colour sensor breakout (SEN0101)", category="sensor",
    summary="A 28.4 x 28.4 mm TCS3200 colour sensor. It turns colour into a square-wave frequency that the Uno can count, with selectable scaling and photodiode filters.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Single-supply operation", "2.7V to 5.5V (wiki)"],
           ["High-resolution conversion", "light intensity to frequency (wiki)"],
           ["Programmable features", "colour and full-scale output frequency (wiki)"],
           ["Power management", "power down feature (wiki)"],
           ["Communication", "communicates directly to a microcontroller (wiki)"],
           ["Additional feature", "supports LED lamp light supplement control (wiki)"],
           ["Size", "28.4x28.4mm (wiki)"]],
    pins=TCS32_PINS,
    parts=[part("colour_ic", "Colour sensor chip", "The TCS3200 chip with its photodiode array under the window. The filter selection (S2, S3) sets which colour it reads."),
           part("lens", "Light window", "The window the photodiodes read through.")],
    gotchas=["The wiki says OE is active low. Tie OE to GND to keep the output always enabled, or drive it from a pin to power it down.",
             "The output is a frequency, not a voltage. Count the pulses in a fixed time or time one period; a plain analogRead will not work.",
             "The wiki gives 2.7V to 5.5V, so the Uno's 5V pin is in range."],
    model_notes="Board size (28.4 x 28.4 mm), supply, features and the eight pin names are from the wiki's specification table and pin table. The wiki numbers seven of the eight pins; OUT has no number on the wiki page, so its number (6) is the one left over. The chip and lens are blocks placed by eye.",
    sources=[S("DFRobot SEN0101 TCS3200 Fermion colour sensor wiki", WIKI + "sen0101/", "specs (2.7V to 5.5V, 28.4x28.4mm, light to frequency, power down, LED lamp control), pin table (GND(4), OE(3), OUT, S0 and S1 (1, 2), S2 and S3 (7, 8), VDD(5))")],
    code=dict(title="Count the colour frequency", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VDD", "5V"), U("GND", "GND_1"), U("OE", "GND_2", tie=True), U("OUT", "D8"), U("S0", "D4"), U("S1", "D5"), U("S2", "D6"), U("S3", "D7")],
)
TCS32_SKETCH = """
// Count the TCS3200 output frequency for each photodiode filter setting.
// S0 high and S1 low select the output scaling the wiki lists as a selection input; the filter codes are set on S2 and S3.
// pulseIn times one high pulse of OUT, so the period (not the frequency) is printed here.
const int S0 = 4, S1 = 5, S2 = 6, S3 = 7, OUT_PIN = 8;

void setup() {
  pinMode(S0, OUTPUT);
  pinMode(S1, OUTPUT);
  pinMode(S2, OUTPUT);
  pinMode(S3, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  digitalWrite(S0, HIGH);
  digitalWrite(S1, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int filter = 0; filter < 4; filter++) {
    digitalWrite(S2, (filter >> 1) & 1);
    digitalWrite(S3, filter & 1);
    delay(10);
    unsigned long period = pulseIn(OUT_PIN, HIGH, 100000);
    Serial.print("filter ");
    Serial.print(filter);
    Serial.print(" high pulse us ");
    Serial.println(period);
  }
  Serial.println("---");
  delay(1000);
}
"""
emit("dfrobot-tcs3200-fermion", TCS32_BUILD, TCS32_DATA, "read_tcs3200", TCS32_SKETCH)

# ---------------------------------------------------------------- 22. SEN0423 BMP390L pressure sensor (Fermion)
BMP_BUILD = board_build(
    "DFRobot Fermion BMP390L barometric pressure sensor (SEN0423). Units: mm. Z up, board bottom at z=0.\n"
    "Module 15 x 20 mm from the wiki. Ten pins in two rows of five, in the wiki's numbered order: row one (top edge)\n"
    "1 VCC, 2 3V3, 3 GND, 4 SCL, 5 SDA; row two (bottom edge) 6 SCK, 7 SDI, 8 SDO, 9 CS, 10 INT. The sensor is a block placed by eye.",
    15.0, 20.0,
    [R(["VCC", "V33", "GND", "SCL", "SDA"], 7.5, text={"VCC": "VCC", "V33": "3V3", "GND": "GND", "SCL": "SCL", "SDA": "SDA"}),
     R(["SCK", "SDI", "SDO", "CS", "INT"], -7.5, text={"SCK": "SCK", "SDI": "SDI", "SDO": "SDO", "CS": "CS", "INT": "INT"})],
    ['kit.box("bmp390_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT, P["ceramic"], 0.1)'],
    [("pressure_sensor", 0.0, 0.0, BT + 1.0)],
)
BMP_PINS = [
    P_("VCC", "VCC", "power", "Power input, 3.3V to 5.5V (wiki pin 1). The wiki's specification table says working voltage 3.3 V; see the gotcha.", accepts=[3.3, 5.5]),
    P_("V33", "3V3", "power", "3.3V power output or input (wiki pin 2). The wiki gives it as an output-or-input rail; it is not wired to the Uno in the example.", volts=3.3),
    P_("GND", "GND", "gnd", "Power negative (wiki pin 3)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 4). Logic output is 3.3 V (wiki note)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 5). Logic output is 3.3 V (wiki note)."),
    P_("SCK", "SCK", "io", "SPI clock, shares the pin with the I2C data line on the wiki's table (wiki pin 6)."),
    P_("SDI", "SDI", "io", "SPI data line, input (wiki pin 7)."),
    P_("SDO", "SDO", "io", "SPI data line, output (wiki pin 8). Pull it low to change the I2C address to 0x76 (wiki specification table)."),
    P_("CS", "CS", "ctl", "SPI chip-select line (wiki pin 9)."),
    P_("INT", "INT", "sig_out", "Interrupt pin (wiki pin 10)."),
]
BMP_DATA = dict(
    name="DFRobot Fermion BMP390L barometric pressure sensor (SEN0423)", category="sensor",
    summary="A 15 x 20 mm BMP390L pressure sensor over I2C or SPI. It reads 300 to 1250 hPa with a 0.03 hPa relative accuracy, which is fine enough for altitude changes.",
    interfaces=["I2C", "SPI", "Interrupt"], camera=CAM,
    specs=[["Working voltage", "3.3 V (wiki)"],
           ["Working current", "sleep mode (54 uA) / normal mode (357~650 uA) (wiki)"],
           ["Interface mode", "I2C/SPI (wiki)"],
           ["I2C address", "0x77 (default address) / 0x76 (optional: SDO pin connects to GND) (wiki)"],
           ["Pressure sensing range", "300~1250 hPa (wiki)"],
           ["Relative accuracy", "+/-0.03hPa (equivalent to 25cm) (@700~1100hPa, 25 to 40 C) (wiki)"],
           ["Absolute accuracy", "+/-0.50hPa (wiki)"],
           ["Long-term stability", "+/-0.16hPa/year (wiki)"],
           ["Start-up time", "2 ms (wiki)"],
           ["Operating temperature range", "-40 C ~ +85 C (wiki)"],
           ["Module size", "15x20 (mm) (wiki)"]],
    pins=BMP_PINS,
    parts=[part("pressure_sensor", "Pressure sensor", "The BMP390L chip. Its address (0x77, or 0x76 with SDO low) is set by the SDO pin.")],
    gotchas=["The wiki's specification table says the working voltage is 3.3 V, while its pin table says the VCC input takes 3.3 V to 5.5 V. Power it from 3V3 unless you have checked the regulator on your board.",
             "The wiki notes that all data outputs are 3.3 V. Do not connect SCL and SDA straight to a 5 V Uno; use a level shifter.",
             "The wiki gives 0x77 as the default address. Pulling SDO to GND gives 0x76."],
    model_notes="Module size (15x20 mm), working voltage, currents, interfaces, addresses, accuracies, start-up, temperature range and the ten pin names and numbers are from the wiki's specification table and pinout table. The two rows of pins are one header along each long edge. The sensor chip is a block placed by eye.",
    sources=[S("DFRobot SEN0423 BMP390L Fermion pressure sensor wiki", WIKI + "sen0423/", "specs (3.3 V, 54 uA, 357~650 uA, I2C/SPI, 0x77 / 0x76, 300~1250 hPa, +/-0.03hPa, +/-0.50hPa, +/-0.16hPa/year, 2 ms, -40 C ~ +85 C, 15x20 (mm)), pinout table (1 VCC 3.3v~5.5v, 2 3V3, 3 GND, 4 SCL, 5 SDA, 6 SCK, 7 SDI, 8 SDO, 9 CS, 10 INT)")],
    code=dict(title="Scan the I2C bus for the BMP390L", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "3V3"), U("GND", "GND_1")],
)
emit("dfrobot-bmp390l-fermion", BMP_BUILD, BMP_DATA, "power_bmp390l", "// The BMP390L board is a 3.3 V part with 3.3 V logic on its I2C and SPI lines.\n// This example powers it from the Uno's 3V3 pin only. Add a level shifter on SDA and SCL before you\n// scan the bus from a 5 V Uno; then use the I2C scan sketch to find the address (0x77 by default).\nvoid setup() {}\nvoid loop() {}\n")

# ---------------------------------------------------------------- 23. SEN0315 PAJ7620U2 gesture sensor (Gravity)
PAJ_BUILD = board_build(
    "DFRobot Gravity PAJ7620U2 gesture sensor (SEN0315). Units: mm. Z up, board bottom at z=0.\n"
    "Board 30 x 22 mm from the wiki. The four-pin Gravity header is on the -Y edge in the wiki's table order: D (SDA),\n"
    "C (SCL), - (negative), + (positive). The gesture sensor chip and its optics are blocks placed by eye.",
    30.0, 22.0,
    [R(["SDA", "SCL", "GND", "VCC"], -8.5, text={"SDA": "D", "SCL": "C", "GND": "-", "VCC": "+"})],
    ['kit.box("gesture_ic", 6.0, 6.0, 1.2, 0.0, 2.5, BT, P["ic"], 0.1)',
     'kit.box("ir_window", 8.0, 2.0, 0.6, 0.0, 8.0, BT, P["crystal"], 0.1)'],
    [("gesture_ic", 0.0, 2.5, BT + 1.2)],
)
PAJ_PINS = [
    P_("SDA", "D", "io", "IIC SDA (wiki table: D, IIC SDA)."),
    P_("SCL", "C", "io", "IIC SCL (wiki table: C, IIC SCL)."),
    P_("GND", "-", "gnd", "Negative (wiki table: -, Negative)."),
    P_("VCC", "+", "power", "Positive (wiki table: +, Positive). Operating voltage 3.3V-5V (wiki specification table).", accepts=[3.3, 5.0]),
]
PAJ_DATA = dict(
    name="DFRobot Gravity PAJ7620U2 gesture sensor (SEN0315)", category="sensor",
    summary="A 30 x 22 mm gesture sensor that reports hand movements over I2C. It detects gestures from 3 cm to 20 cm away, with a 120 Hz update rate.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3V-5V (wiki)"],
           ["Operating current", "3.5mA (wiki)"],
           ["Communication port", "Gravity-IIC 4Pin (wiki)"],
           ["IIC address", "0x73 (wiki)"],
           ["Dimension", "30x22mm (wiki)"],
           ["Mounting hole size", "15mm (wiki)"],
           ["Detection distance", "3cm-20cm (wiki)"],
           ["Update rate", "120Hz (wiki)"],
           ["Operating temperature", "-40 C~85 C (wiki)"],
           ["Ambient light immunity", "<100k Lux (wiki)"]],
    pins=PAJ_PINS,
    parts=[part("gesture_ic", "Gesture sensor chip", "The PAJ7620U2 chip. It reads the infrared reflections from a hand moving in front of the window.")],
    gotchas=["The wiki gives a detection distance of 3 cm to 20 cm. Hands outside that range are not reported.",
             "The wiki gives 0x73 as the I2C address. Run the scan sketch to confirm it on your bus.",
             "The wiki gives an ambient light immunity under 100k lux. Strong sunlight near the window can still reduce its accuracy."],
    model_notes="Board size (30 x 22 mm), supply, current, address, detection distance, update rate and the four pin names and order are from the wiki's specification table and silkscreen table. The gesture chip and optics are blocks placed by eye.",
    sources=[S("DFRobot SEN0315 PAJ7620U2 gesture sensor wiki", WIKI + "sen0315/", "specs (3.3V-5V, 3.5mA, Gravity-IIC 4Pin, 0x73, 30x22mm, 15mm, 3cm-20cm, 120Hz, -40 C~85 C, <100k Lux), silkscreen table (D IIC SDA, C IIC SCL, - Negative, + Positive)")],
    code=dict(title="Scan the I2C bus for the gesture sensor", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-paj7620-gesture-sen0315", PAJ_BUILD, PAJ_DATA, "scan_paj7620", I2C_SCAN)

# ---------------------------------------------------------------- 24. SEN0352 URM13 ultrasonic sensor
URM_BUILD = board_build(
    "DFRobot URM13 high-sensitivity ultrasonic distance sensor (SEN0352). Units: mm. Z up, board bottom at z=0.\n"
    "PLACEHOLDER OUTLINE: the wiki gives no board size on the page, so this 30 x 22 mm outline is a placeholder, not a measured size.\n"
    "The eight pins are on a header on the -Y edge in the wiki's table order: VCC, GND, C/T, D/R, EN, BUSY, TRIG, ECHO.\n"
    "The two transducers are drawn as cylinders placed by eye.",
    30.0, 22.0,
    [R(["VCC", "GND", "CT", "DR", "EN", "BUSY", "TRIG", "ECHO"], -8.5, text={"VCC": "+", "GND": "-", "CT": "C/T", "DR": "D/R", "EN": "EN", "BUSY": "BUSY", "TRIG": "TRIG", "ECHO": "ECHO"})],
    ['kit.cyl("transducer_tx", 5.5, 4.0, -6.0, 3.0, BT, P["steel"], 28)',
     'kit.cyl("transducer_rx", 5.5, 4.0, 6.0, 3.0, BT, P["steel"], 28)'],
    [("transducer", 0.0, 3.0, BT + 4.0)],
)
URM_PINS = [
    P_("VCC", "+", "power", "Power, 3.3~5.5V DC (wiki specification table; pin table: VCC, +).", accepts=[3.3, 5.5]),
    P_("GND", "-", "gnd", "Ground (wiki pin table: GND, -)."),
    P_("CT", "C/T", "uart", "Default UART-TX; in I2C mode it is the SCL line (wiki pin table, open-drain). Crossover rule: this goes to the Uno's RX side."),
    P_("DR", "D/R", "uart", "Default UART-RX; in I2C mode it is the SDA line (wiki pin table, open-drain). Crossover rule: this goes to the Uno's TX side."),
    P_("EN", "EN", "ctl", "Power enable with an internal pull-up. Pull it down to turn the sensor's power off (wiki pin table)."),
    P_("BUSY", "BUSY", "sig_out", "In UART mode, the RS485 receive/send control port. In I2C mode, an open-drain BUSY output (wiki pin table)."),
    P_("TRIG", "TRIG", "io", "Not used in UART mode. In I2C mode, the external ranging trigger, rising edge (wiki pin table)."),
    P_("ECHO", "ECHO", "sig_out", "Not used in UART mode. In I2C mode, goes high while the ranging echo is measured (wiki pin table)."),
]
URM_DATA = dict(
    name="DFRobot URM13 ultrasonic distance sensor (SEN0352)", category="sensor",
    summary="A URM13 ultrasonic distance sensor that measures 15 cm to 900 cm. It runs over UART by default, and can be switched to I2C by shorting two pins at power-on.",
    interfaces=["UART", "I2C"], camera=CAM,
    specs=[["Power supply", "3.3~5.5V DC (wiki)"],
           ["Max instantaneous work current", "350mA (wiki)"],
           ["Effective measuring range", "15cm~900cm (wiki)"],
           ["Distance resolution", "1cm (wiki)"],
           ["Distance error", "+/-1% (wiki)"],
           ["Temperature resolution", "0.1 C (wiki)"],
           ["Temperature error", "+/-1 C (wiki)"],
           ["Measuring frequency", "10Hz (wiki)"],
           ["Operating temperature", "-10 C~+70 C (wiki)"],
           ["Operating humidity", "RH<75% (wiki)"],
           ["Sensor acoustic frequency", "40+/-1KHz (wiki)"],
           ["Sensor direction angle", "60 deg (-6dB) (wiki)"],
           ["Communication interface", "I2C&TRIG/UART(Modbus-RTU) (wiki)"]],
    pins=URM_PINS,
    parts=[part("transducer", "Ultrasonic transducer pair", "The transmit and receive transducers. The wiki gives a 60 degree direction angle at -6 dB.")],
    gotchas=["The sensor is UART by default. To use I2C, short TRIG and ECHO before you power it on (wiki mode switch). Short TRIG and BUSY to go back to UART.",
             "The UART lines cross: the sensor's C/T (TX) goes to the Uno's RX side and its D/R (RX) to the Uno's TX side.",
             "The wiki gives 15 cm as the minimum range, so readings closer than that are not valid."],
    model_notes="Power range, current, range, resolution, errors, frequency, environment, communication options and the eight pin names and their table order are from the wiki's specification table and pin table. The board outline is a PLACEHOLDER: the wiki page gives no size. The two transducers are cylinders placed by eye.",
    sources=[S("DFRobot SEN0352 URM13 ultrasonic sensor wiki", WIKI + "sen0352/", "specs (3.3~5.5V DC, 350mA, 15cm~900cm, 1cm, +/-1%, 0.1 C, +/-1 C, 10Hz, -10 C~+70 C, RH<75%, 40+/-1KHz, 60 deg (-6dB), I2C&TRIG/UART(Modbus-RTU)), pin table (VCC +, GND -, C/T, D/R, EN, BUSY, TRIG, ECHO), mode switch text (TRIG and ECHO for I2C, TRIG and BUSY for UART)")],
    code=dict(title="Dump the URM13 UART bytes", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("CT", "D2"), U("DR", "D3")],
)
URM_SKETCH = """
// Dump the bytes the URM13 sends in its default UART mode, using a software serial port.
// C/T (sensor TX) is on D2, which is the software RX; D/R (sensor RX) is on D3, the software TX.
// The wiki's pin table says the UART is Modbus-RTU, but this page gives no baud rate or frame layout.
// 9600 is a starting guess: check the URM13 tutorial, then change it below.
#include <SoftwareSerial.h>

SoftwareSerial urm(2, 3);

void setup() {
  Serial.begin(9600);
  urm.begin(9600);
}

void loop() {
  while (urm.available()) {
    byte b = urm.read();
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  Serial.println();
  delay(500);
}
"""
emit("dfrobot-urm13-ultrasonic", URM_BUILD, URM_DATA, "dump_urm13", URM_SKETCH)

# ---------------------------------------------------------------- 25. DFR0151 DS1307 RTC (Gravity)
DS1307_BUILD = board_build(
    "DFRobot Gravity I2C DS1307 real-time clock module (DFR0151). Units: mm. Z up, board bottom at z=0.\n"
    "Board 22 x 27 mm from the wiki's specification table. The five-pin header is on the -Y edge in the wiki's numbered\n"
    "order: 1 VCC (5V), 2 GND, 3 SCL, 4 SDA, 5 SQ. The wiki's second connector (XH2.54, pins 6 to 9) repeats the same\n"
    "signals and is not drawn. The clock chip and the battery holder are blocks placed by eye.",
    22.0, 27.0,
    [R(["VCC", "GND", "SCL", "SDA", "SQ"], -10.5, text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "SQ": "SQ"})],
    ['kit.box("rtc_ic", 5.0, 5.0, 1.2, 0.0, 3.0, BT, P["ic"], 0.1)',
     'kit.box("coin_cell_holder", 9.0, 9.0, 3.0, 0.0, -3.0, BT, P["steel"], 0.4)'],
    [("rtc_chip", 0.0, 3.0, BT + 1.2), ("coin_cell_holder", 0.0, -3.0, BT + 3.0)],
)
DS1307_PINS = [
    P_("VCC", "VCC", "power", "Power, 5V (wiki pinout 1 and specification table: Operating voltage 5V).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pinout 2)."),
    P_("SCL", "SCL", "io", "I2C clock (wiki pinout 3: I2C-Clock)."),
    P_("SDA", "SDA", "io", "I2C data (wiki pinout 4: I2C-Data)."),
    P_("SQ", "SQ", "sig_out", "Square-wave output (wiki pinout 5). The wiki specification table lists a 1Hz output pin as available."),
]
DS1307_DATA = dict(
    name="DFRobot Gravity I2C DS1307 RTC module (DFR0151)", category="module",
    summary="A 22 x 27 mm DS1307 real-time clock on a Gravity board. It keeps the date and time on a coin cell, and has 56 bytes of user memory.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "5V (wiki)"],
           ["Interface", "IIC/I2C (Gravity PH2.0-4P Interface & XH2.54 Pins) (wiki)"],
           ["IC output data", "Hour, Minutes, Seconds, Week, Day, Month, Year (wiki)"],
           ["Leap-year compensation", "Included (wiki)"],
           ["Accurate calendar", "Up to year 2100 (wiki)"],
           ["1Hz output pin", "Available (wiki)"],
           ["Non-volatile memory", "56 Bytes available to user (wiki)"],
           ["ROM of EEPROM", "4KB (wiki)"],
           ["Size", "0.81inch x 1.06inch (22mm x 27mm) (wiki)"],
           ["Weight", "6g (wiki)"]],
    pins=DS1307_PINS,
    parts=[part("rtc_chip", "RTC chip", "The DS1307 clock chip. It counts seconds to years and keeps running from its battery when the Uno is off."),
           part("coin_cell_holder", "Battery holder", "The backup battery holder. The wiki does not give the battery type on this page.")],
    gotchas=["The wiki gives 5V as the operating voltage. Power it from the Uno's 5V pin.",
             "The wiki's pin table repeats the signals on a second XH2.54 connector (pins 6 to 9). Use one connector, not both, unless you check the wiring on your board.",
             "The clock keeps time only while the backup battery is in. Set the time once with your code, then read it on each boot."],
    model_notes="Board size (22 x 27 mm), supply, features, memory, size and weight are from the wiki's specification table. The five pins are from the wiki's pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA, 5 SQ); the second connector's repeat of the same signals is not drawn. The clock chip and battery holder are blocks placed by eye.",
    sources=[S("DFRobot DFR0151 DS1307 RTC module wiki", WIKI + "dfr0151/", "specs (5V, IIC/I2C PH2.0-4P and XH2.54, 2100, 1Hz output, 56 Bytes, 4KB, 22mm x 27mm, 6g), pinout table (1 VCC 5V, 2 GND, 3 SCL I2C-Clock, 4 SDA I2C-Data, 5 SQ)")],
    code=dict(title="Scan the I2C bus for the RTC", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-ds1307-rtc-gravity", DS1307_BUILD, DS1307_DATA, "scan_ds1307", I2C_SCAN)

# ---------------------------------------------------------------- 26. DFR0553 ADS1115 4-channel ADC (Gravity)
ADS_BUILD = board_build(
    "DFRobot Gravity I2C 16-bit ADC module with four analog channels (DFR0553). Units: mm. Z up, board bottom at z=0.\n"
    "Board 32 x 32 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 + (VCC),\n"
    "2 - (GND), 3 C (SCL), 4 D (SDA), 5 A (analog in), 6 ADDR (address switch). The ADC chip is a block placed by eye.",
    32.0, 32.0,
    [R(["VCC", "GND", "SCL", "SDA", "AIN", "ADDR"], -12.0, text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D", "AIN": "A", "ADDR": "ADDR"})],
    ['kit.box("adc_ic", 6.0, 6.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("addr_switch", 4.0, 3.0, 1.4, 9.0, -4.0, BT, P["ic"], 0.1)'],
    [("adc_chip", 0.0, 2.0, BT + 1.2), ("addr_switch", 9.0, -4.0, BT + 1.4)],
)
ADS_PINS = [
    P_("VCC", "+", "power", "Power VCC, 3.3~5.0V (wiki pin 1 and specification table).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Power GND, 0V (wiki pin 2)."),
    P_("SCL", "C", "io", "I2C bus clock line (wiki pin 3: I2C Bus Clock Line; label SCL)."),
    P_("SDA", "D", "io", "I2C bus data line (wiki pin 4: I2C Bus Data Line; label SDA)."),
    P_("AIN", "A", "analog", "Analog input. The wiki's row lists the four analog input channels A0, A1, A2 and A3 on this connection (wiki pin 5)."),
    P_("ADDR", "ADDR", "ctl", "I2C address selection switch. The wiki gives the addresses 0x48 and 0x49 (wiki pin 6)."),
]
ADS_DATA = dict(
    name="DFRobot Gravity I2C 16-bit ADC module (DFR0553)", category="module",
    summary="A 32 x 32 mm four-channel 16-bit ADC on a Gravity board, read over I2C. It has an address switch and reads 0 to VCC on each channel.",
    interfaces=["I2C", "Analog"], camera=CAM,
    specs=[["Supply voltage (VCC)", "3.3~5.0V (wiki)"],
           ["Analog signal detection range", "0~VCC (wiki)"],
           ["Number of analog channels", "4 (wiki)"],
           ["ADC bits", "16 Bit (wiki)"],
           ["Operating current", "2~3mA (not including the sensor module) (wiki)"],
           ["Interface type", "Gravity I2C (wiki)"],
           ["Interface level", "High 3.3V, Low 0V (wiki)"],
           ["Product size", "32mm * 32mm (wiki)"],
           ["I2C address", "0x48, 0x49 (wiki pinout table)"]],
    pins=ADS_PINS,
    parts=[part("adc_chip", "16-bit ADC chip", "The ADC chip with its four analog inputs. The address switch on the board sets the I2C address."),
           part("addr_switch", "Address switch", "The DIP switch that selects 0x48 or 0x49 (wiki pinout table: I2C address selection switch).")],
    gotchas=["The wiki lists the four analog channels A0 to A3 on the one A pin. Check which channel your board routes to the connector before you read it.",
             "The interface level is 3.3V high (wiki), but the module's supply can be 5.0V. Use the Gravity I2C cable's own pull-ups or the Uno's.",
             "The wiki gives 0x48 and 0x49 as the two addresses. Set the address switch before you scan."],
    model_notes="Board size (32 x 32 mm), supply, channels, resolution, current, interface, level and the six pin names and numbers are from the wiki's specification table and pinout table. The wiki's I2C addresses are from the same pinout table. The ADC chip and address switch are blocks placed by eye.",
    sources=[S("DFRobot DFR0553 ADS1115 Gravity ADC wiki", WIKI + "dfr0553/", "specs (3.3~5.0V, 0~VCC, 4 channels, 16 bit, 2~3mA, Gravity I2C, High 3.3V Low 0V, 32mm * 32mm), pinout table (1 +, 2 -, 3 C SCL, 4 D SDA, 5 A analog in A0-A3, 6 ADDR switch, 0x48 and 0x49)")],
    code=dict(title="Read channel A0 over I2C", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
ADS_SKETCH = """
// Scan the I2C bus to find the DFR0553 at 0x48 or 0x49, then print the bus addresses it answers on.
// Reading a channel needs the ADS1115 register map, which this wiki page does not give, so this sketch only scans.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  for (byte addr = 0x48; addr <= 0x49; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("ADC found at 0x");
      Serial.println(addr, HEX);
    } else {
      Serial.print("no ADC at 0x");
      Serial.println(addr, HEX);
    }
  }
  Serial.println("---");
  delay(3000);
}
"""
emit("dfrobot-ads1115-gravity-dfr0553", ADS_BUILD, ADS_DATA, "scan_ads", ADS_SKETCH)

# ---------------------------------------------------------------- 27. DFR0627 I2C to dual UART (Gravity)
UART2_BUILD = board_build(
    "DFRobot Gravity I2C to dual UART module (DFR0627). Units: mm. Z up, board bottom at z=0.\n"
    "Board 32.5 x 27 mm from the wiki. The six-pin header is on the -Y edge in the wiki's silkscreen order: D (SDA),\n"
    "C (SCL), + (positive), - (negative), T (transmit), R (receive). The UART bridge chip is a block placed by eye.",
    32.5, 27.0,
    [R(["SDA", "SCL", "VCC", "GND", "TX", "RX"], -10.5, text={"SDA": "D", "SCL": "C", "VCC": "+", "GND": "-", "TX": "T", "RX": "R"})],
    ['kit.box("bridge_ic", 7.0, 7.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("mount_hole_spacer", 1.2, 1.0, -11.0, -4.0, BT, P["tin"], 12)'],
    [("bridge_chip", 0.0, 2.0, BT + 1.2)],
)
UART2_PINS = [
    P_("SDA", "D", "io", "IIC SDA (wiki silkscreen table: D, IIC SDA)."),
    P_("SCL", "C", "io", "IIC SCL (wiki silkscreen table: C, IIC SCL)."),
    P_("VCC", "+", "power", "Positive supply, 3.3V-5V (wiki specification table: Operating Voltage 3.3V-5V).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Negative supply (wiki silkscreen table: -, Negative)."),
    P_("TX", "T", "uart", "UART transmit from the module (wiki silkscreen table: T, Transmit). Extended UART 1 of 2."),
    P_("RX", "R", "uart", "UART receive into the module (wiki silkscreen table: R, Receive). Extended UART 1 of 2."),
]
UART2_DATA = dict(
    name="DFRobot Gravity I2C to dual UART module (DFR0627)", category="module",
    summary="A 32.5 x 27 mm bridge that adds two serial ports to a board with only I2C. Each port is driven through the module's I2C connection.",
    interfaces=["I2C", "UART"], camera=CAM,
    specs=[["Operating voltage", "3.3V-5V (wiki)"],
           ["Operating current", "<3mA (wiki)"],
           ["Communication port", "Gravity-IIC 4Pin (wiki)"],
           ["IIC address", "regulated by transmission protocol, refer to tutorial (wiki)"],
           ["Extended UARTs", "2 (wiki)"],
           ["Dimension", "32.5x27mm (wiki)"],
           ["Mounting hole size", "20mm (wiki)"],
           ["Operating temperature", "-40 C~85 C (wiki)"]],
    pins=UART2_PINS,
    parts=[part("bridge_chip", "I2C to UART bridge chip", "The chip that turns I2C commands into two serial ports. The wiki says the I2C address follows the transmission protocol.")],
    gotchas=["The wiki gives only the Gravity-IIC 4-pin connector and the T and R pins. The T and R pins are the serial lines of the extended ports, not the Uno's own serial pins.",
             "The wiki gives 3.3V to 5V. This example uses the Uno's 5V pin.",
             "The address is set by the transmission protocol, not a switch. Read the wiki's tutorial before you choose one."],
    model_notes="Board size (32.5 x 27 mm), supply, current, connector, port count, mounting hole and temperature range are from the wiki's specification table. The pin order is the wiki's silkscreen table (D, C, +, -, T, R). The UART chip is a block placed by eye.",
    sources=[S("DFRobot DFR0627 I2C to dual UART wiki", WIKI + "dfr0627/", "specs (3.3V-5V, <3mA, Gravity-IIC 4Pin, 2 extended UARTs, 32.5x27mm, 20mm, -40 C~85 C), silkscreen table (D IIC SDA, C IIC SCL, + Positive, - Negative, T Transmit, R Receive)")],
    code=dict(title="Scan the I2C bus for the UART bridge", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-i2c-dual-uart-dfr0627", UART2_BUILD, UART2_DATA, "scan_dual_uart", I2C_SCAN)

# ---------------------------------------------------------------- 28. DFR0760 text to speech module V2 (Gravity)
TTS_BUILD = board_build(
    "DFRobot Gravity text-to-speech voice synthesizer module V2.0 (DFR0760). Units: mm. Z up, board bottom at z=0.\n"
    "Board 42 x 32 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 D/T (I2C data or\n"
    "TX), 2 C/T (I2C clock or RX), 3 GND, 4 VCC, 5 AOP, 6 AON. The speech chip is a block placed by eye.",
    42.0, 32.0,
    [R(["SDA", "SCL", "GND", "VCC", "AOP", "AON"], -10.5, text={"SDA": "D/T", "SCL": "C/T", "GND": "GND", "VCC": "VCC", "AOP": "AOP", "AON": "AON"})],
    ['kit.box("speech_ic", 8.0, 8.0, 1.2, -6.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("speaker_pad", 5.0, 0.6, 10.0, 2.0, BT, P["steel"], 24)'],
    [("speech_chip", -6.0, 2.0, BT + 1.2), ("speaker_pad", 10.0, 2.0, BT + 0.6)],
)
TTS_PINS = [
    P_("SDA", "D/T", "io", "I2C data line, or TX (wiki pin table: I2C data line/TX). The wiki's I2C address is 0x40."),
    P_("SCL", "C/T", "io", "I2C clock line, or RX (wiki pin table: I2C clock line/RX)."),
    P_("GND", "GND", "gnd", "Ground (wiki pin table: GND)."),
    P_("VCC", "VCC", "power", "Power, 3.3V~5V (wiki specification table: Power Supply 3.3V~5V).", accepts=[3.3, 5.0]),
    P_("AOP", "AOP", "analog", "Audio output positive (wiki pin table: Audio Output Positive)."),
    P_("AON", "AON", "analog", "Audio output negative (wiki pin table: Audio Output Negative)."),
]
TTS_DATA = dict(
    name="DFRobot Gravity text-to-speech module V2.0 (DFR0760)", category="module",
    summary="A 42 x 32 mm bilingual text-to-speech synthesizer on a Gravity board. It speaks text sent over I2C through a differential audio output, so a small speaker can be connected directly.",
    interfaces=["I2C", "Audio"], camera=CAM,
    specs=[["Power supply", "3.3V~5V (wiki)"],
           ["Operating current", "160mA (wiki)"],
           ["I2C address", "0x40 (wiki)"],
           ["Operating temperature range", "-40 C~85 C (wiki)"],
           ["Dimension", "42*32mm/1.65*1.26 in (wiki)"]],
    pins=TTS_PINS,
    parts=[part("speech_chip", "Speech synthesis chip", "The chip that turns text into audio. It sends the audio out on the AOP and AON pins."),
           part("speaker_pad", "Speaker pad", "The speaker connection area. The wiki says the module drives a speaker directly through AOP and AON.")],
    gotchas=["The wiki gives 160 mA as the operating current. A speaker that draws more than that from the same supply can reset the module.",
             "The wiki gives the I2C address as 0x40. The D/T and C/T pins are I2C or UART depending on how the module is set up, so check the tutorial before you wire it.",
             "The audio output is a differential pair (AOP and AON). Do not connect either pin to ground."],
    model_notes="Board size (42 x 32 mm), supply, current, I2C address, temperature range and the six pin names and order are from the wiki's specification table and pinout table. The speech chip and speaker pad are shapes placed by eye.",
    sources=[S("DFRobot DFR0760 text to speech module V2 wiki", WIKI + "dfr0760/", "specs (3.3V~5V, 160mA, 0x40, -40 C~85 C, 42*32mm), pinout table (1 D/T I2C data line/TX, 2 C/T I2C clock line/RX, 3 GND, 4 VCC, 5 AOP, 6 AON)")],
    code=dict(title="Scan the I2C bus for the speech module", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-tts-voice-v2-dfr0760", TTS_BUILD, TTS_DATA, "scan_tts", I2C_SCAN)

# ---------------------------------------------------------------- 29. DFR0819 DS3231 precise RTC (Fermion)
DS3231F_BUILD = board_build(
    "DFRobot Fermion DS3231 precision RTC breakout (DFR0819). Units: mm. Z up, board bottom at z=0.\n"
    "Board 22.5 x 21 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND,\n"
    "3 SCL, 4 SDA, 5 INT, 6 RST. The clock chip and the crystal are blocks placed by eye.",
    22.5, 21.0,
    [R(["VCC", "GND", "SCL", "SDA", "INT", "RST"], -8.0, text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "INT": "INT", "RST": "RST"})],
    ['kit.box("rtc_ic", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("crystal", 1.5, 0.8, 6.5, -4.0, BT, P["crystal"], 16)'],
    [("rtc_chip", 0.0, 2.0, BT + 1.2), ("crystal", 6.5, -4.0, BT + 0.8)],
)
DS3231F_PINS = [
    P_("VCC", "VCC", "power", "Power + (wiki pin 1). Power supply voltage 3.3V-5.5V (wiki specification table).", accepts=[3.3, 5.5]),
    P_("GND", "GND", "gnd", "Power - (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C data line in the wiki table, labelled SCL (wiki pin 3). The wiki's table names it 'I2C Data line'."),
    P_("SDA", "SDA", "io", "I2C clock line in the wiki table, labelled SDA (wiki pin 4). The wiki's table names it 'I2C Clock line'."),
    P_("INT", "INT", "sig_out", "Interrupt in low level, or 1Hz square wave output (wiki pin 5)."),
    P_("RST", "RST", "ctl", "Reset calibration pin (wiki pin 6)."),
]
DS3231F_DATA = dict(
    name="DFRobot Fermion DS3231 precision RTC breakout (DFR0819)", category="module",
    summary="A 22.5 x 21 mm DS3231 precision real-time clock with a 3.5 ppm timing accuracy, an interrupt pin and a reset calibration pin.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Power supply voltage", "3.3V-5.5V (wiki)"],
           ["I2C address", "0x68 (wiki)"],
           ["Timing range", "1970 ~ 2100 (wiki)"],
           ["Working temperature", "-20 C ~ +60 C (wiki)"],
           ["Timing accuracy", "+/-3.5ppm (+/-0.3024 seconds/day) (wiki)"],
           ["Product size", "22.5x21mm / 0.89x0.83 inch (wiki)"]],
    pins=DS3231F_PINS,
    parts=[part("rtc_chip", "RTC chip", "The DS3231 clock chip with its temperature-compensated crystal."),
           part("crystal", "Crystal", "The 32 kHz crystal inside the DS3231 package, drawn as a small cylinder placed by eye.")],
    gotchas=["The wiki's pin table labels the second pin SDA as the I2C clock line and the third pin SCL as the I2C data line. Check the silkscreen on your board before you wire it, because it is the reverse of the usual order.",
             "The wiki gives 0x68 as the I2C address. Scan the bus to confirm it.",
             "The wiki gives a timing accuracy of +/-3.5 ppm. The INT pin can be used as a 1 Hz square wave output instead of an alarm."],
    model_notes="Board size (22.5 x 21 mm), supply range, address, timing range, temperature, accuracy and the six pin names and numbers are from the wiki's specification table and pinout table. The pin names follow the silkscreen labels; the wiki's own descriptions swap SCL and SDA relative to the labels, and the gotcha says so. The clock chip and crystal are blocks placed by eye.",
    sources=[S("DFRobot DFR0819 DS3231 Fermion RTC wiki", WIKI + "dfr0819/", "specs (3.3V-5.5V, 0x68, 1970 ~ 2100, -20 C ~ +60 C, +/-3.5ppm (+/-0.3024 seconds/day), 22.5x21mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA, 5 INT, 6 RST)")],
    code=dict(title="Scan the I2C bus for the DS3231", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-ds3231-fermion", DS3231F_BUILD, DS3231F_DATA, "scan_ds3231", I2C_SCAN)

# ---------------------------------------------------------------- 30. DFR0821 DS3232 precise RTC breakout (Fermion)
DS3232_BUILD = board_build(
    "DFRobot Fermion DS3232 precision RTC breakout (DFR0821). Units: mm. Z up, board bottom at z=0.\n"
    "Board 22.5 x 21 mm from the wiki. The five-pin header is on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND,\n"
    "3 SCL, 4 SDA, 5 INT. The clock chip and the crystal are blocks placed by eye.",
    22.5, 21.0,
    [R(["VCC", "GND", "SCL", "SDA", "INT"], -8.0, text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "INT": "INT"})],
    ['kit.box("rtc_ic", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("crystal", 1.5, 0.8, 6.5, -4.0, BT, P["crystal"], 16)'],
    [("rtc_chip", 0.0, 2.0, BT + 1.2), ("crystal", 6.5, -4.0, BT + 0.8)],
)
DS3232_PINS = [
    P_("VCC", "VCC", "power", "Power + (wiki pin 1). Power supply voltage 3.3V-5.5V (wiki specification table).", accepts=[3.3, 5.5]),
    P_("GND", "GND", "gnd", "Power - (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C data line in the wiki table, labelled SCL (wiki pin 3). The wiki's table names it 'I2C Data line'."),
    P_("SDA", "SDA", "io", "I2C clock line in the wiki table, labelled SDA (wiki pin 4). The wiki's table names it 'I2C Clock line'."),
    P_("INT", "INT", "sig_out", "Interrupt in low level, or 1Hz square wave output (wiki pin 5)."),
]
DS3232_DATA = dict(
    name="DFRobot Fermion DS3232 precision RTC breakout (DFR0821)", category="module",
    summary="A 22.5 x 21 mm DS3232 precision real-time clock with 236 bytes of SRAM, a 3.5 ppm timing accuracy and an interrupt pin.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Power supply voltage", "3.3V-5.5V (wiki)"],
           ["I2C address", "0x68 (wiki)"],
           ["SRAM", "236 Byte (0x14~0x1F) (wiki)"],
           ["Timing range", "1970 ~ 2100 (wiki)"],
           ["Working temperature", "-20 C ~ +60 C (wiki)"],
           ["Timing accuracy", "+/-3.5ppm (+/-0.3024 seconds/day) (wiki)"],
           ["Product size", "22.5x21mm / 0.89x0.83 inch (wiki)"]],
    pins=DS3232_PINS,
    parts=[part("rtc_chip", "RTC chip", "The DS3232 clock chip with its temperature-compensated crystal and SRAM."),
           part("crystal", "Crystal", "The crystal inside the DS3232 package, drawn as a small cylinder placed by eye.")],
    gotchas=["The wiki's pin table labels the second pin SDA as the I2C clock line and the third pin SCL as the I2C data line. Check the silkscreen before you wire it.",
             "The wiki gives 0x68 as the I2C address, the same as the DS3231. Do not put both on one bus without checking.",
             "The wiki gives 236 bytes of SRAM at 0x14 to 0x1F. Do not write into the clock registers by mistake when you use it."],
    model_notes="Board size (22.5 x 21 mm), supply, address, SRAM, timing range, temperature, accuracy and the five pin names and numbers are from the wiki's specification table and pinout table. The pin names follow the silkscreen labels, and the gotcha says where the wiki's descriptions swap SCL and SDA. The chip and crystal are blocks placed by eye.",
    sources=[S("DFRobot DFR0821 DS3232 Fermion RTC wiki", WIKI + "dfr0821/", "specs (3.3V-5.5V, 0x68, 236 Byte (0x14~0x1F), 1970 ~ 2100, -20 C ~ +60 C, +/-3.5ppm (+/-0.3024 seconds/day), 22.5x21mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA, 5 INT)")],
    code=dict(title="Scan the I2C bus for the DS3232", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-ds3232-fermion", DS3232_BUILD, DS3232_DATA, "scan_ds3232", I2C_SCAN)

verified("dfrobot-tcs3200-fermion", ["pins from DFRobot SEN0101 wiki, pin table GND(4) OE(3) OUT S0 S1(1,2) S2 S3(7,8) VDD(5), OUT number 6 by elimination; count 8 OK"])
verified("dfrobot-bmp390l-fermion", ["pins from DFRobot SEN0423 wiki, pinout table 1 VCC 2 3V3 3 GND 4 SCL 5 SDA 6 SCK 7 SDI 8 SDO 9 CS 10 INT; count 10 OK"])
verified("dfrobot-paj7620-gesture-sen0315", ["pins from DFRobot SEN0315 wiki, silkscreen table D C - +; count 4 OK"])
verified("dfrobot-urm13-ultrasonic", ["pins from DFRobot SEN0352 wiki, pin table VCC GND C/T D/R EN BUSY TRIG ECHO; count 8 OK (board outline placeholder)"])
verified("dfrobot-ds1307-rtc-gravity", ["pins from DFRobot DFR0151 wiki, pinout table 1 VCC 2 GND 3 SCL 4 SDA 5 SQ; count 5 OK (XH2.54 repeat not drawn)"])
verified("dfrobot-ads1115-gravity-dfr0553", ["pins from DFRobot DFR0553 wiki, pinout table 1 + 2 - 3 C 4 D 5 A 6 ADDR; count 6 OK"])
verified("dfrobot-i2c-dual-uart-dfr0627", ["pins from DFRobot DFR0627 wiki, silkscreen table D C + - T R; count 6 OK"])
verified("dfrobot-tts-voice-v2-dfr0760", ["pins from DFRobot DFR0760 wiki, pinout table 1 D/T 2 C/T 3 GND 4 VCC 5 AOP 6 AON; count 6 OK"])
verified("dfrobot-ds3231-fermion", ["pins from DFRobot DFR0819 wiki, pinout table 1 VCC 2 GND 3 SCL 4 SDA 5 INT 6 RST; count 6 OK"])
verified("dfrobot-ds3232-fermion", ["pins from DFRobot DFR0821 wiki, pinout table 1 VCC 2 GND 3 SCL 4 SDA 5 INT; count 5 OK"])
