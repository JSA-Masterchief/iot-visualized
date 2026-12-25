"""Batch: DFRobot Gravity-style sensor and output modules (round 8, group dfrobot-waveshare2).

Facts come from the DFRobot wiki pages (wiki.dfrobot.com/<sku>): the specification tables, the pinout tables and
the pin colours, read before each entry. Module outlines are the sizes the wiki gives. Header positions, transducers,
lenses, LEDs and motor bodies are simplified shapes placed by eye, so the geometry is approximate for every part here.
No DFRobot dimension drawing was used. Parts without a sourced pinout or supply voltage are not in this file.

    python tools/gen/batch_dfrobot_2.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.dfrobot.com/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BLACK = "(0.02, 0.02, 0.025)"
BT = 1.6


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def U(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def module_build(doc, w, h, header, hx, hy, body, parts_at, holes=(), direction="x", label_side=-1, label_text=None):
    """A PCB w x h mm, a header row of pins starting at (hx, hy), the body lines, then the part anchors."""
    lt = repr(dict(label_text or {}))
    lines = [
        '"""' + doc + '"""',
        "import kit, fam",
        "kit.start()",
        "P = kit.palette()",
        "BT = 1.6",
        "fam.board(%s, %s, BT, %s, holes=%r, hole_r=1.6)" % (w, h, BLACK, list(holes)),
        "fam.header_row(%r, %s, %s, BT, direction=%r, label_side=%s, label_text=%s)"
        % (list(header), hx, hy, direction, label_side, lt),
    ]
    lines += body
    for pid, x, y, z in parts_at:
        lines.append('kit.part_anchor("%s", %s, %s, %s)' % (pid, x, y, z))
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


I2C_SCAN = """
// Scan the I2C bus and print the address of every device that answers.
// The wiki for this module does not give its I2C address, so run this first and read the address it prints.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
  while (!Serial) {
  }
  Serial.println("I2C scan");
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

# ================================================================ 1. URM09 analog ultrasonic (SEN0307)
URM_BUILD = module_build(
    "DFRobot Gravity URM09 analog ultrasonic sensor (SEN0307). Units: mm. Z up, board bottom at z=0, transducers up.\n"
    "Board 47 x 22 mm from the wiki (1.85 x 0.87 in). The three-pin header is placed by eye on the front edge.\n"
    "The two transducers are simplified cylinders placed by eye; the wiki gives no transducer size.",
    47.0, 22.0, ["GND", "VCC", "A"], -2.54, -8.0,
    [
        'kit.cyl("transducer_a", 6.5, 8.0, -11.0, 2.0, BT, P["steel"], 32)',
        'kit.cyl("transducer_b", 6.5, 8.0, 11.0, 2.0, BT, P["steel"], 32)',
        'kit.cyl("transducer_ring_a", 7.0, 0.8, -11.0, 2.0, BT, P["plastic"], 32)',
        'kit.cyl("transducer_ring_b", 7.0, 0.8, 11.0, 2.0, BT, P["plastic"], 32)',
        'fam.chip_text("URM09", 1.4, 0, 6.0, BT + 0.01)',
    ],
    [("transducers", 0.0, 2.0, BT + 8.0), ("connector", 0.0, -8.0, BT + 3.0)],
    label_text={"GND": "-", "VCC": "+", "A": "A"},
)
URM_PINS = [
    P_("GND", "-", "gnd", "Ground (wiki pinout table: 'Ground')."),
    P_("VCC", "+", "power", "Power input, 3.3 V to 5.5 V DC (wiki). The analog output is proportional to this supply, so the sketch must use the same supply value.", accepts=[3.3, 5.5]),
    P_("A", "A", "sig_out", "Analog output (wiki: 'Analog Output'). The voltage is proportional to the distance and never exceeds the supply. The wiki's tutorial connects it to A1 on an Uno. The output can reach 5 V here, so it is marked for 5 V.", drives_v=5.0),
]
URM_DATA = dict(
    name="DFRobot Gravity URM09 analog ultrasonic sensor (SEN0307)", category="sensor",
    summary="A 47 x 22 mm ultrasonic distance sensor with a three-pin analog output: the voltage on the A pin tells the distance.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Power supply", "3.3 V to 5.5 V DC (wiki)"],
           ["Operating current", "20 mA (wiki)"],
           ["Measuring range", "2 cm to 500 cm (wiki)"],
           ["Resolution and accuracy", "1 cm, 1 % (wiki)"],
           ["Acoustic frequency", "38 to 42 kHz (wiki)"],
           ["Maximum rate", "30 Hz (wiki)"],
           ["Operating temperature", "-10 C to +70 C (wiki)"],
           ["Distance formula", "Distance = Vout (mV) x 520 / Vin (mV) (wiki)"],
           ["Board", "47 x 22 mm (wiki)"]],
    pins=URM_PINS,
    parts=[part("transducers", "Ultrasonic transducers", "The transmitter and receiver pair. A pulse goes out and the echo comes back, and the module turns the echo time into a voltage (wiki)."),
           part("connector", "Gravity 3-pin connector", "The three-pin connector (- , +, A) that goes to the controller.")],
    gotchas=["The output is a ratio of the supply. Vout / Vin times 520 gives the distance in cm (wiki formula), so read the ADC against the same 5 V the sensor runs on.",
             "The useful range is 2 cm to 500 cm (wiki). Readings outside it are not valid.",
             "The module is rated for 30 readings a second at most (wiki). The sketch waits 200 ms between readings."],
    model_notes="Board size (47 x 22 mm) and the 3.3 to 5.5 V supply, 2 to 500 cm range and distance formula are from the wiki. The header position, the transducer cylinders and their size are placed by eye (the wiki gives no transducer size or drawing). Pin names and order are from the wiki's pinout table.",
    sources=[S("DFRobot SEN0307 URM09 wiki", WIKI + "sen0307/", "pinout table (-, +, A), specs (3.3 to 5.5 V, 2 to 500 cm, 520 formula, 47 x 22 mm), analog output wired to A1 in the wiki tutorial")],
    code=dict(title="Print the distance on A1", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("A", "A1")],
)
URM_SKETCH = """
// Read the URM09 analog output on A1 and print the distance in cm.
// DFRobot's formula is distance (cm) = Vout (mV) * 520 / Vin (mV). The sensor runs from the Uno's 5 V pin here.
const float VIN_MV = 5000.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A1);
  float vout_mv = raw * VIN_MV / 1023.0;
  float distance_cm = vout_mv * 520.0 / VIN_MV;
  Serial.print("distance cm: ");
  Serial.println(distance_cm, 1);
  delay(200);
}
"""
emit("dfrobot-urm09-ultrasonic", URM_BUILD, URM_DATA, "read_distance", URM_SKETCH)


# ================================================================ 2. I2C LCD1602 (DFR0464)
LCD_BUILD = module_build(
    "DFRobot Gravity I2C LCD1602 with RGB backlight (DFR0464). Units: mm. Z up, board bottom at z=0, display facing up.\n"
    "Overall size 87 x 32 x 13 mm from the wiki. The PCB outline is that size; the display window and the body are placed by eye.\n"
    "The four-pin header position is placed by eye on the bottom edge.",
    87.0, 32.0, ["VCC", "GND", "SCL", "SDA"], -3.81, -13.0,
    [
        'kit.box("lcd_body", 80.0, 26.0, 8.0, 0.0, 1.5, BT, kit.mat("lcd_glass", (0.10, 0.28, 0.62), 0, .25), 0.4)',
        'kit.box("lcd_window", 72.0, 16.0, 0.4, 0.0, 1.5, BT + 8.0, kit.mat("lcd_panel", (0.12, 0.42, 0.85), 0, .2), 0.1)',
        'kit.box("i2c_chip", 3.0, 3.0, 1.0, 36.0, -8.0, BT, P["ic"], 0.05)',
        'fam.chip_text("LCD1602", 1.2, 0.0, 11.0, BT + 8.5)',
    ],
    [("display", 0.0, 1.5, BT + 8.0), ("i2c_board", 36.0, -8.0, BT + 2.0), ("connector", -3.81, -13.0, BT + 3.0)],
)
LCD_PINS = [
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5.0 V (wiki). Works from either of those supplies.", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pinout table: GND)."),
    P_("SCL", "SCL", "sig_in", "I2C clock (wiki: 'I2C-SCl'). On an Uno, wire it to SCL."),
    P_("SDA", "SDA", "io", "I2C data (wiki: 'I2C- SDA'). On an Uno, wire it to SDA."),
]
LCD_DATA = dict(
    name="DFRobot Gravity I2C LCD1602 with RGB backlight (DFR0464)", category="display",
    summary="A 16 by 2 character LCD with an RGB backlight on a four-wire I2C backpack: it takes power, ground, clock and data, and nothing else.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.0 V (wiki)"],
           ["Operating current", "60 mA or less (wiki)"],
           ["Display", "16 x 2 characters (wiki)"],
           ["Communication", "I2C (wiki)"],
           ["Backlight", "RGB, adjustable (wiki: 16 million colours)"],
           ["Operating temperature", "-20 C to 70 C (wiki)"],
           ["Storage temperature", "-30 C to 80 C (wiki)"],
           ["Dimension", "87.0 x 32.0 x 13.0 mm (wiki)"]],
    pins=LCD_PINS,
    parts=[part("display", "16 x 2 character LCD", "The character display. It shows two rows of 16 characters, and its backlight is RGB (wiki)."),
           part("i2c_board", "I2C backpack chip", "The chip that turns the two I2C wires into the display's control signals. The wiki does not name it, so the model shows only its place."),
           part("connector", "Four-pin connector", "The four pins (VCC, GND, SCL, SDA) in the order the wiki's pinout table lists them.")],
    gotchas=["Pin order is VCC, GND, SCL, SDA (wiki). SCL and SDA are easy to swap, so check the pin names against the table.",
             "The wiki gives no I2C address. Run an I2C scan before writing display code, and use the address it prints.",
             "The module draws up to 60 mA (wiki) with the backlight on. Power it from a supply that can give that much."],
    model_notes="Overall size (87 x 32 x 13 mm), supply range, I2C interface and RGB backlight are from the wiki's specification table. The pin names and order are from the wiki's pinout table. The display window, the body, the backpack chip and the four-pin header are placed by eye: the wiki has no drawing with those positions.",
    sources=[S("DFRobot DFR0464 I2C LCD1602 wiki", WIKI + "dfr0464/", "specs (3.3 to 5.0 V, 60 mA, 16 x 2, I2C, RGB backlight, 87 x 32 x 13 mm), pinout table (VCC, GND, SCL, SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-lcd1602-i2c", LCD_BUILD, LCD_DATA, "i2c_scan", I2C_SCAN)


# ================================================================ 3. BME280 I2C module (SEN0236)
BME_BUILD = module_build(
    "DFRobot Gravity BME280 temperature, humidity and pressure sensor (SEN0236). Units: mm. Z up, board bottom at z=0.\n"
    "Board 22 x 25 mm from the wiki. The four-pin header is placed by eye on the bottom edge. The sensor chip is a box\n"
    "with a metal lid placed by eye; the wiki gives no drawing with its position.",
    22.0, 25.0, ["VCC", "GND", "SCL", "SDA"], -3.81, -9.5,
    [
        'kit.box("bme_chip", 3.0, 3.0, 1.0, 0.0, 3.0, BT, P["steel"], 0.1)',
        'kit.box("bme_cap", 2.0, 2.0, 0.6, 0.0, 6.0, BT, P["ic"], 0.05)',
        'kit.box("pullup_r", 2.0, 1.0, 0.6, -5.0, -3.0, BT, P["ceramic"], 0.05)',
        'fam.chip_text("BME280", 0.9, 0.0, 0.5, BT + 0.02)',
    ],
    [("sensor", 0.0, 3.0, BT + 2.0), ("connector", -3.81, -9.5, BT + 3.0)],
)
BME_PINS = [
    P_("VCC", "+", "power", "Power input, 3.3 V to 5.0 V (wiki pinout table: '3.3~5V'). Works from either supply.", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Ground (wiki: GND)."),
    P_("SCL", "C", "sig_in", "I2C clock (wiki pinout table: 'C', label SCL). On an Uno, wire it to SCL."),
    P_("SDA", "D", "io", "I2C data (wiki pinout table: 'D', label SDA). On an Uno, wire it to SDA."),
]
BME_DATA = dict(
    name="DFRobot Gravity BME280 temperature, humidity and pressure sensor (SEN0236)", category="sensor",
    summary="A 22 x 25 mm BME280 breakout with a four-pin I2C connector. It measures temperature, humidity and air pressure.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Working voltage", "3.3 V to 5.0 V (wiki)"],
           ["Working current", "2 mA (wiki)"],
           ["Temperature range", "-40 C to 85 C; resolution 0.1 C, deviation plus or minus 0.5 C (wiki)"],
           ["Humidity range", "0 to 100 % RH; resolution 0.1 % RH, deviation plus or minus 2 % RH (wiki)"],
           ["Pressure range", "300 to 1100 hPa (wiki)"],
           ["Humidity sampling time", "1 s (wiki)"],
           ["Operating temperature", "-40 C to 85 C (wiki)"],
           ["Dimension", "22 x 25 mm, 12 g (wiki)"]],
    pins=BME_PINS,
    parts=[part("sensor", "BME280 sensor chip", "The Bosch BME280 chip that measures temperature, humidity and pressure. The wiki does not give its maker's name on the page, so the model shows only the sensor's place."),
           part("connector", "Four-pin I2C connector", "The four pins (+, -, C, D) in the order the wiki's pinout table lists them.")],
    gotchas=["The pins are labelled + - C D on the board (wiki). C is the I2C clock and D is the I2C data, not SCL and SDA on the silk.",
             "The wiki gives no I2C address. Run an I2C scan before reading values, and use the address it prints.",
             "Keep the sensor away from heat sources such as the regulator on the board you power it from. The sensor's temperature reading will be high if it sits in warm air."],
    model_notes="Board size (22 x 25 mm), the 3.3 to 5.0 V range, the measurement specs and the pin names and order (+, -, C, D) are from the wiki's specification and pinout tables. The four-pin header, the sensor chip and its lid, and the small resistor are placed by eye: the wiki gives no drawing with their positions.",
    sources=[S("DFRobot SEN0236 BME280 wiki", WIKI + "sen0236/", "specs (3.3 to 5.0 V, 2 mA, temperature, humidity and pressure ranges, 22 x 25 mm), pinout table (+, -, C, D)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "3V3"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-bme280-i2c", BME_BUILD, BME_DATA, "i2c_scan", I2C_SCAN)


# ================================================================ 4. Analog ambient light (DFR0026)
LIGHT_BUILD = module_build(
    "DFRobot Gravity analog ambient light sensor (DFR0026). Units: mm. Z up, board bottom at z=0, light sensor facing up.\n"
    "Board 22 x 30 mm from the wiki. The three-pin header is placed by eye on the bottom edge. The light sensor is a\n"
    "cylinder placed by eye; the wiki gives no size for it.",
    22.0, 30.0, ["S", "VCC", "GND"], -2.54, -12.0,
    [
        'kit.cyl("light_sensor", 2.5, 1.5, 0.0, 4.0, BT, kit.mat("ldr_cell", (0.55, 0.42, 0.30), 0, .4), 24)',
        'kit.cyl("light_lens", 2.2, 0.4, 0.0, 4.0, BT + 1.5, P["crystal"], 24)',
        'fam.chip_text("LIGHT", 1.1, 0.0, -2.0, BT + 0.02)',
    ],
    [("light_sensor", 0.0, 4.0, BT + 2.0), ("connector", -2.54, -12.0, BT + 3.0)],
    label_text={"S": "S", "VCC": "VCC", "GND": "GND"},
)
LIGHT_PINS = [
    P_("S", "S", "sig_out", "Analog signal output (wiki: green wire, 'S'). The output runs from 0 V to about 5 V over the light range (wiki FAQ). The wiki does not give a lux conversion, so the sketch prints volts only.", drives_v=5.0),
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5 V (wiki: red wire, 'VCC').", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki: black wire, 'GND')."),
]
LIGHT_DATA = dict(
    name="DFRobot Gravity analog ambient light sensor (DFR0026)", category="sensor",
    summary="A small analog light sensor: the voltage on its S pin goes up and down with the light. It takes 3.3 V to 5 V.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply voltage", "3.3 V to 5 V (wiki)"],
           ["Illumination range", "1 lux to 6000 lux (wiki)"],
           ["Response time", "15 us (wiki)"],
           ["Interface", "Analog (wiki)"],
           ["Size", "22 x 30 mm (wiki)"]],
    pins=LIGHT_PINS,
    parts=[part("light_sensor", "Light sensor", "A light-dependent resistor (LDR). Its resistance falls as the light rises, and the module turns that into a voltage on S (wiki: a simple analog sensor)."),
           part("connector", "Three-pin connector", "The three pins (S, VCC, GND) in the order the wiki's colour table gives them: green S, red VCC, black GND.")],
    gotchas=["The output is a voltage, not lux. The wiki says a lux figure needs a reference light meter to match the readings (wiki FAQ), so calibrate against one.",
             "Pin colours from the wiki: green S, red VCC, black GND. Check them against the header before you power it.",
             "The sensor reads over its range only. Outside 1 to 6000 lux (wiki) the reading stops changing."],
    model_notes="Board size (22 x 30 mm), supply range, illumination range and the pin names and colours are from the wiki. The light sensor is a simplified cylinder placed by eye; the wiki gives no size for it. The header position is placed by eye on the bottom edge.",
    sources=[S("DFRobot DFR0026 ambient light sensor wiki", WIKI + "dfr0026/", "specs (3.3 to 5 V, 1 to 6000 lux, 22 x 30 mm, analog), pinout colour table (green S, red VCC, black GND), FAQ (0 to 5 V output, no lux conversion)")],
    code=dict(title="Print the light voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("S", "A0"), U("VCC", "5V"), U("GND", "GND_1")],
)
LIGHT_SKETCH = """
// Read the ambient light sensor's analog output on A0 and print it in volts once a second.
// The wiki gives no lux conversion, so the sketch prints volts only.
const float VREF = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * VREF / 1023.0;
  Serial.print("light volts: ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
emit("dfrobot-ambient-light", LIGHT_BUILD, LIGHT_DATA, "read_volts", LIGHT_SKETCH)


# ================================================================ 5. IR obstacle sensor (SEN0019)
IR_BUILD = module_build(
    "DFRobot Gravity IR obstacle avoidance sensor (SEN0019). Units: mm. Z up, board bottom at z=0, lenses facing up.\n"
    "Board 45 x 18 mm from the wiki. The three-pin header is placed by eye at one end. The IR emitter and receiver lenses\n"
    "are cylinders placed by eye; the wiki gives no drawing with their positions.",
    45.0, 18.0, ["VCC", "GND", "OUT"], -2.54, -6.0,
    [
        'kit.cyl("ir_emitter", 2.5, 3.0, -9.0, 2.0, BT, kit.mat("ir_lens", (0.18, 0.12, 0.16), 0, .2), 24)',
        'kit.cyl("ir_receiver", 2.5, 3.0, 9.0, 2.0, BT, kit.mat("ir_lens2", (0.18, 0.12, 0.16), 0, .2), 24)',
        'fam.chip_text("IR", 1.2, 0.0, 6.0, BT + 0.02)',
    ],
    [("emitter", -9.0, 2.0, BT + 3.0), ("receiver", 9.0, 2.0, BT + 3.0), ("connector", -2.54, -6.0, BT + 3.0)],
    label_text={"VCC": "5V", "GND": "GND", "OUT": "OUT"},
)
IR_PINS = [
    P_("VCC", "5V", "power", "Power, 5 V (wiki: brown wire, 5V). The module draws under 100 mA (wiki).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki: blue wire, GND)."),
    P_("OUT", "Signal", "sig_out", "Digital output (wiki: black wire, Signal). LOW (about 0 V) means something is in front of the sensor; HIGH (about 4 V) means nothing is. The wiki's FAQ gives about 10 kOhm for a pull-up; the example wiring adds one from OUT to 5V.", drives_v=4.0),
]
IR_DATA = dict(
    name="DFRobot Gravity IR obstacle avoidance sensor (SEN0019)", category="sensor",
    summary="A 45 x 18 mm infrared obstacle sensor with a digital output. The output goes LOW when something is close in front of it.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Power supply", "5 V (wiki)"],
           ["Working current", "under 100 mA (wiki)"],
           ["Recommended distance", "10 to 80 cm (wiki)"],
           ["Minimum distance", "3 cm on a black, non-reflective surface (wiki)"],
           ["Maximum distance", "90 cm on a flat, white, reflective surface (wiki)"],
           ["Output", "LOW (about 0 V) with an obstacle, HIGH (about 4 V) without (wiki)"],
           ["Dimension", "45 x 18 mm (wiki)"]],
    pins=IR_PINS,
    parts=[part("emitter", "IR emitter", "The infrared LED that sends the light out."),
           part("receiver", "IR receiver", "The infrared receiver that picks up the light reflected back from an obstacle."),
           part("connector", "Three-pin connector", "The three pins (5V, GND, OUT) in the order of the wiki's pinout: brown 5V, blue GND, black Signal.")],
    gotchas=["The output is LOW when something is in front of the sensor. The wiki says LOW is about 0 V and HIGH about 4 V, so a LOW means a barrier, not a HIGH.",
             "The wiki's FAQ says a pull-up on the signal line should be about 10 kOhm. The wiki does not say whether this module always needs one, so the example wiring adds 10 kOhm from OUT to 5V.",
             "The distances depend on the surface. A black surface cuts the minimum to 3 cm and a white reflective one raises the maximum to 90 cm (wiki)."],
    model_notes="Board size (45 x 18 mm), supply (5 V), output levels (about 0 V and about 4 V), the distance figures and the pin colours and names are from the wiki. The emitter and receiver lenses are cylinders placed by eye; the wiki gives no drawing with their positions. The header is placed by eye at one end.",
    sources=[S("DFRobot SEN0019 IR obstacle sensor wiki", WIKI + "sen0019/", "specs (5 V, under 100 mA, 3 to 90 cm, 45 x 18 mm), pin colours (brown 5V, blue GND, black Signal), output levels (0 V barrier, 4 V clear), FAQ (about 10 k pull-up)")],
    code=dict(title="Print barrier or clear on D2", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("OUT", "D2"), U("OUT", "5V", via="10 kOhm")],
)
IR_SKETCH = """
// Read the IR obstacle sensor on D2. The sensor's output is LOW when something is in front of it.
const int SENSOR_PIN = 2;

void setup() {
  pinMode(SENSOR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  bool blocked = digitalRead(SENSOR_PIN) == LOW;
  Serial.println(blocked ? "barrier" : "clear");
  delay(200);
}
"""
emit("dfrobot-ir-obstacle", IR_BUILD, IR_DATA, "read_barrier", IR_SKETCH)


# ================================================================ 6. Analog sound sensor (SEN0232)
SND_BUILD = module_build(
    "DFRobot Gravity analog sound level sensor (SEN0232). Units: mm. Z up, board bottom at z=0, microphone facing up.\n"
    "Module size 60 x 43 mm from the wiki. The three-pin header is placed by eye on the bottom edge. The microphone is a\n"
    "cylinder placed by eye; the wiki gives no size or drawing for it.",
    60.0, 43.0, ["A", "VCC", "GND"], -2.54, -18.5,
    [
        'kit.cyl("microphone", 5.0, 4.0, 0.0, 6.0, BT, kit.mat("mic_cap", (0.55, 0.55, 0.58), 1, .35), 32)',
        'kit.cyl("mic_mesh", 4.2, 0.2, 0.0, 6.0, BT + 4.0, P["mesh"], 32)',
        'kit.box("amp_chip", 4.0, 4.0, 1.0, -15.0, -4.0, BT, P["ic"], 0.05)',
        'fam.chip_text("SOUND", 1.3, 0.0, -10.0, BT + 0.02)',
    ],
    [("microphone", 0.0, 6.0, BT + 4.0), ("connector", -2.54, -18.5, BT + 3.0)],
    label_text={"A": "A", "VCC": "+", "GND": "-"},
)
SND_PINS = [
    P_("A", "A", "sig_out", "Analog signal output, 0.6 V to 2.6 V (wiki). The level tells how loud the sound is; the wiki gives no dB conversion for the output.", drives_v=2.6),
    P_("VCC", "+", "power", "Power input, 3.3 V to 5.0 V (wiki). The wiki lists 22 mA at 3.3 V and 14 mA at 5.0 V.", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Ground (wiki: Power GND, 0 V)."),
]
SND_DATA = dict(
    name="DFRobot Gravity analog sound level sensor (SEN0232)", category="sensor",
    summary="A 60 x 43 mm sound level module with an analog output that moves between about 0.6 V and 2.6 V with the loudness.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Measuring range", "30 dBA to 130 dBA (wiki)"],
           ["Measurement error", "plus or minus 1.5 dB (wiki)"],
           ["Frequency weighting", "A-weighted (wiki)"],
           ["Frequency response", "31.5 Hz to 8.5 kHz (wiki)"],
           ["Time characteristic", "125 ms (wiki)"],
           ["Input voltage", "3.3 V to 5.0 V (wiki)"],
           ["Input current", "22 mA at 3.3 V, 14 mA at 5.0 V (wiki)"],
           ["Output voltage", "0.6 V to 2.6 V (wiki)"],
           ["Module size", "60 x 43 mm (wiki)"]],
    pins=SND_PINS,
    parts=[part("microphone", "Microphone", "The sound pickup. The module's amplifier and filters turn it into the 0.6 to 2.6 V output (wiki)."),
           part("connector", "Three-pin connector", "The three pins (A, +, -) in the order the wiki's pinout table lists them.")],
    gotchas=["The output sits between about 0.6 V and 2.6 V (wiki). A 10-bit ADC on a 5 V Uno reads that range as roughly 120 to 530 counts, so the usable range is narrow.",
             "The wiki says the reading does not go below about 30 dBA, even in a quiet room (FAQ). The lower end of the scale is not silence.",
             "The output is A-weighted (wiki). It is not a calibrated dB meter until you compare it with a reference meter."],
    model_notes="Board size (60 x 43 mm), supply range, currents, output range (0.6 to 2.6 V), measuring range and the pin names and order are from the wiki. The microphone, the amplifier chip and the header are placed by eye: the wiki gives no drawing with their positions.",
    sources=[S("DFRobot SEN0232 sound level sensor wiki", WIKI + "sen0232/", "specs (30 to 130 dBA, A-weighted, 0.6 to 2.6 V output, 3.3 to 5.0 V, 22 mA at 3.3 V and 14 mA at 5.0 V, 60 x 43 mm), pinout table (A, +, -), FAQ (about 30 dBA floor)")],
    code=dict(title="Print the sound voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("A", "A0"), U("VCC", "5V"), U("GND", "GND_1")],
)
SND_SKETCH = """
// Read the sound level sensor's analog output on A0 and print it in volts. The output is about 0.6 V to 2.6 V.
// The wiki gives no dB conversion, so the sketch prints volts only.
const float VREF = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * VREF / 1023.0;
  Serial.print("sound volts: ");
  Serial.println(volts, 3);
  delay(200);
}
"""
emit("dfrobot-sound-sensor", SND_BUILD, SND_DATA, "read_volts", SND_SKETCH)


# ================================================================ 7. Vibration motor module (DFR0440)
VIB_BUILD = module_build(
    "DFRobot Gravity vibration motor module (DFR0440). Units: mm. Z up, board bottom at z=0, motor on top.\n"
    "Board 30 x 22 mm from the wiki. The three-pin header is placed by eye on the bottom edge. The motor body is a\n"
    "cylinder placed by eye; the wiki gives no size for it.",
    30.0, 22.0, ["SIG", "VCC", "GND"], -2.54, -8.0,
    [
        'kit.cyl("motor_body", 5.0, 6.0, 4.0, 2.0, BT, kit.mat("motor_can", (0.72, 0.73, 0.75), 1, .35), 32)',
        'kit.cyl("motor_cap", 5.2, 0.6, 4.0, 2.0, BT + 6.0, P["steel"], 32)',
        'kit.box("driver_chip", 3.0, 3.0, 1.0, -7.0, 2.0, BT, P["ic"], 0.05)',
        'fam.chip_text("VIB", 1.2, -7.0, 6.0, BT + 0.02)',
    ],
    [("motor", 4.0, 2.0, BT + 6.0), ("connector", -2.54, -8.0, BT + 3.0)],
    label_text={"SIG": "S", "VCC": "VCC", "GND": "GND"},
)
VIB_PINS = [
    P_("SIG", "Signal", "sig_in", "Control signal input (wiki: pin 1, 'Signal', control signal input). The module takes high-low or PWM (wiki). Wire it to a digital pin, not the motor's power."),
    P_("VCC", "VCC", "power", "Power input, 5 V (wiki: operating voltage 5 V).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki: pin 3, GND)."),
]
VIB_DATA = dict(
    name="DFRobot Gravity vibration motor module (DFR0440)", category="output",
    summary="A 30 x 22 mm vibration motor module with a signal input. Drive the signal pin high to make it buzz.",
    interfaces=["Digital", "PWM"], camera=CAM,
    specs=[["Operating voltage", "5 V (wiki)"],
           ["Control mode", "High-low level or PWM signal (wiki)"],
           ["Dimension", "30 x 22 mm (wiki)"],
           ["Pinout", "1 Signal, 2 VCC, 3 GND (wiki)"]],
    pins=VIB_PINS,
    parts=[part("motor", "Vibration motor", "A small motor with an off-centre weight on its shaft. It buzzes when it turns."),
           part("connector", "Three-pin connector", "The three pins (Signal, VCC, GND) in the order the wiki's pinout table lists them.")],
    gotchas=["Wire only the Signal pin to the Uno. The wiki gives no current figure for the motor, so do not add loads to the signal pin.",
             "The wiki's control mode is high-low or PWM. Use digitalWrite for simple on and off, or analogWrite for a softer buzz.",
             "The module runs from 5 V (wiki). Feed it from the Uno's 5 V pin, not 3.3 V."],
    model_notes="Board size (30 x 22 mm), the 5 V operating voltage, the control modes and the pin names and order are from the wiki. The motor body and driver chip are simplified shapes placed by eye, and the header position is placed by eye; the wiki gives no drawing for them.",
    sources=[S("DFRobot DFR0440 vibration motor wiki", WIKI + "dfr0440/", "specs (5 V, high-low or PWM control, 30 x 22 mm), pinout table (1 Signal, 2 VCC, 3 GND)")],
    code=dict(title="Pulse the motor on D9", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("SIG", "D9"), U("VCC", "5V"), U("GND", "GND_1")],
)
VIB_SKETCH = """
// Buzz the vibration motor module on D9: 0.5 s on, 1.5 s off.
const int MOTOR_PIN = 9;

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
}

void loop() {
  digitalWrite(MOTOR_PIN, HIGH);
  delay(500);
  digitalWrite(MOTOR_PIN, LOW);
  delay(1500);
}
"""
emit("dfrobot-vibration-motor", VIB_BUILD, VIB_DATA, "pulse_motor", VIB_SKETCH)


# ================================================================ 8. Analog capacitive-style soil sensor (SEN0114)
SOIL_BUILD = module_build(
    "DFRobot Gravity analog soil moisture sensor (SEN0114). Units: mm. Z up, board bottom at z=0, the probe blade toward -X.\n"
    "Overall size 60 x 20 x 5 mm from the wiki. The probe blade is a flat board 60 x 20 mm, with a 1.6 mm board and a\n"
    "5 mm housing at the head. The three-pin header is placed by eye at the head end. The wiki gives no drawing.",
    60.0, 20.0, ["AOUT", "GND", "VCC"], 26.0, 2.54,
    [
        'kit.box("housing", 9.0, 16.0, 3.4, 20.5, 0.0, BT, P["white"], 0.4)',
        'kit.box("probe_chip", 3.0, 3.0, 1.0, 10.0, 0.0, BT, P["ic"], 0.05)',
        'fam.chip_text("SOIL", 1.2, 0.0, -4.0, BT + 0.02)',
    ],
    [("probe", -10.0, 0.0, BT + 2.0), ("housing", 20.5, 0.0, BT + 3.0), ("connector", 26.0, 2.54, BT + 3.0)],
    direction="y", label_side=1,
    label_text={"AOUT": "A", "GND": "-", "VCC": "+"},
)
SOIL_PINS = [
    P_("AOUT", "Analog output", "sig_out", "Analog output (wiki: blue wire, 'Analog output'). The output is 0 to about 4.2 V (wiki), and the reading goes down as the soil gets wetter.", drives_v=4.2),
    P_("GND", "GND", "gnd", "Ground (wiki: black wire, GND)."),
    P_("VCC", "Power", "power", "Power input, 3.3 V or 5 V (wiki: red wire, 'Power'). Use the supply the controller runs from.", accepts=[3.3, 5.0]),
]
SOIL_DATA = dict(
    name="DFRobot Gravity analog soil moisture sensor (SEN0114)", category="sensor",
    summary="A 60 x 20 x 5 mm soil moisture probe with an analog output. The voltage falls as the soil gets wetter.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply", "3.3 V or 5 V (wiki)"],
           ["Output voltage", "0 to 4.2 V (wiki)"],
           ["Current", "35 mA (wiki)"],
           ["Size", "60 x 20 x 5 mm (wiki)"],
           ["Reading bands (wiki)", "0 to 300 dry soil; 300 to 700 humid soil; 700 to 950 in water"]],
    pins=SOIL_PINS,
    parts=[part("probe", "Probe blade", "The part that goes into the soil. The wiki gives the reading as a voltage that falls as the soil gets wetter, and does not say how the blade senses moisture."),
           part("housing", "Electronics housing", "The small module at the top of the probe, with the chip that makes the analog voltage."),
           part("connector", "Three-pin connector", "The three wires (blue analog output, black GND, red power) in the order of the wiki's colour table.")],
    gotchas=["The wiki's bands (0 to 300 dry, 300 to 700 humid, 700 to 950 in water) are for its own probe. Calibrate with your soil and your water before you trust the numbers.",
             "The wire colours are blue for analog output, black for GND and red for power (wiki). Check them against the header before powering it.",
             "The wiki gives no waterproof rating for the electronics housing. Keep the housing out of the soil and water, and only the blade in it."],
    model_notes="Overall size (60 x 20 x 5 mm), supply, output range (0 to 4.2 V), current and the reading bands are from the wiki. The probe blade is a simplified board, the housing and chip are simplified boxes, and the three-pin header is placed by eye; the wiki gives no drawing for them.",
    sources=[S("DFRobot SEN0114 analog soil moisture wiki", WIKI + "sen0114/", "specs (3.3 V or 5 V, 0 to 4.2 V output, 35 mA, 60 x 20 x 5 mm), pin colours (blue analog output, black GND, red power), reading bands (0 to 300 dry, 300 to 700 humid, 700 to 950 water)")],
    code=dict(title="Print the soil reading on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("AOUT", "A0"), U("GND", "GND_1"), U("VCC", "5V")],
)
SOIL_SKETCH = """
// Read the soil moisture probe on A0 and print the raw value with the wiki's band.
// The bands are DFRobot's own (0 to 300 dry, 300 to 700 humid, 700 to 950 water). Calibrate for your probe.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("raw: ");
  Serial.print(raw);
  Serial.print("  ");
  if (raw < 300) {
    Serial.println("dry soil");
  } else if (raw < 700) {
    Serial.println("humid soil");
  } else {
    Serial.println("in water");
  }
  delay(1000);
}
"""
emit("dfrobot-soil-moisture-analog", SOIL_BUILD, SOIL_DATA, "read_moisture", SOIL_SKETCH)
