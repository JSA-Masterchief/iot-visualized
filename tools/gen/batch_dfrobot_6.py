"""Batch: DFRobot Gravity modules, part 6 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table. Where the wiki gives pin numbers, those numbers are used; where it gives only a list, the
list order is used and the model_notes say so. Board outlines are the sizes the wiki gives. Headers, relays, chips,
terminal blocks and knobs are simple shapes placed by eye: no DFRobot drawing with their positions was used.

    python tools/gen/batch_dfrobot_6.py      (from tools/gen; writes components/<id>/)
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

# ---------------------------------------------------------------- 1. SEN0185 digital Hall sensor (3 pins)
HALL_BUILD = board_build(
    "DFRobot Gravity digital Hall sensor (SEN0185). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 22 x 30 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's list order (GND, VCC,\n"
    "Signal). The Hall chip and the on-board LED are simple shapes placed by eye.",
    22.0, 30.0,
    [dict(pins=["GND", "VCC", "SIG"], x=-2.54, y=-13.5, side=1,
          text={"GND": "GND", "VCC": "VCC", "SIG": "S"})],
    ['kit.box("hall_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)',
     'kit.cyl("indicator_led", 1.2, 0.8, 6.0, 9.0, BT, P["red"], 16)'],
    [("sensor", 0.0, 4.0, BT + 1.2)],
)
HALL_PINS = [
    P_("GND", "GND", "gnd", "Ground (wiki pinout list, first entry: GND)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki pinout list, second entry: VCC; specification table: 3.3 V to 5 V).", accepts=[3.3, 5.0]),
    P_("SIG", "Signal", "sig_out", "Digital output (wiki pinout list, third entry: Signal). The wiki gives no output level, so only the high or low state is read."),
]
HALL_DATA = dict(
    name="DFRobot Gravity digital Hall sensor (SEN0185)", category="sensor",
    summary="A 22 x 30 mm magnetic field sensor with a digital output and an on-board LED. It switches when a magnet comes close.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Supply voltage", "3.3 V to 5 V (wiki)"],
           ["Interface", "Digital (wiki)"],
           ["Indicator LED", "On board (wiki)"],
           ["Size", "22 x 30 mm (wiki)"],
           ["Pinout", "GND, VCC, Signal (wiki)"]],
    pins=HALL_PINS,
    parts=[part("sensor", "Hall sensor chip", "The magnetic field sensor on the board. The wiki gives no detail on its type or sensitivity."),
           part("indicator_led", "Indicator LED", "The LED on the board. The wiki says it is on the board but gives no lighting rule.")],
    gotchas=["The wiki gives no output level or sensitivity. Test with a magnet you have before you rely on the switching point.",
             "The wiki's pinout is a list without pin numbers. The model follows the list order: GND, VCC, Signal. Check the silkscreen on your board before you wire it.",
             "The wiki gives 3.3 V to 5 V for the supply, so the Uno's 5 V pin is inside the range.",
             "The wiki says the board has an on-board LED but gives no rule for when it lights."],
    model_notes="Board size (22 x 30 mm), supply range (3.3 V to 5 V), digital interface and the three pin names are from the wiki's specification and pinout list. The wiki gives the list without numbers, so the header order follows that list. The Hall chip and LED are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0185 digital Hall sensor wiki", WIKI + "sen0185/", "specs (3.3 V to 5 V, digital, on-board LED, 22 x 30 mm), pinout list (GND, VCC, Signal)")],
    code=dict(title="Print the Hall sensor state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("SIG", "D2")],
)
HALL_SKETCH = """
// Read the SEN0185 digital Hall sensor on D2 and print its level.
// The wiki gives no output level or switching rule, so the sketch prints HIGH or LOW only.
const int HALL_PIN = 2;

void setup() {
  pinMode(HALL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(HALL_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
"""
emit("dfrobot-digital-hall", HALL_BUILD, HALL_DATA, "read_hall", HALL_SKETCH)

# ---------------------------------------------------------------- 2. DFR0473 digital 10 A relay (3 pins)
R10_BUILD = board_build(
    "DFRobot Gravity digital 10 A relay module (DFR0473). Units: mm. Z up, board bottom at z=0, relay up.\n"
    "Module 38 x 33 x 20 mm from the wiki (the wiki gives the total size, not the PCB size; the board here uses 38 x 33 mm).\n"
    "The three-pin control row is placed by eye on the -Y edge. The relay and the screw terminal block are simple shapes\n"
    "placed by eye; the wiki gives no pin names for the load terminals, so they are drawn without pins.",
    38.0, 33.0,
    [dict(pins=["GND", "VCC", "CTL"], x=-2.54, y=-14.5, side=1,
          text={"GND": "-", "VCC": "+", "CTL": "D"})],
    ['kit.box("relay_body", 20.0, 15.0, 16.0, 0.0, 2.0, BT, P["ic"], 0.3)',
     'kit.box("terminal_block", 24.0, 8.0, 9.0, 0.0, 12.0, BT, P["plastic"], 0.3)'],
    [("relay", 0.0, 2.0, BT + 17.0), ("terminals", 0.0, 12.0, BT + 9.0)],
)
R10_PINS = [
    P_("GND", "-", "gnd", "Ground (wiki pin 1, '-', GND)."),
    P_("VCC", "+", "power", "Power, 2.8 V to 5.5 V (wiki pin 2, '+', VCC; specification table: 2.8 V to 5.5 V).", accepts=[2.8, 5.5]),
    P_("CTL", "D", "sig_in", "Control input (wiki pin 3, 'D', Control). High level 2.8 V or above turns the relay on; low level 0.5 V or below turns it off (specification table)."),
]
R10_DATA = dict(
    name="DFRobot Gravity digital 10 A relay module (DFR0473)", category="output",
    summary="A 38 x 33 x 20 mm relay module with a digital control input. It switches up to 10 A, which is enough for many lamps and small appliances.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "2.8 V to 5.5 V (wiki)"],
           ["Input signal", "High 2.8 V or above; low 0.5 V or below (wiki)"],
           ["Max switching current", "10 A (wiki)"],
           ["Max switching voltage", "35 VAC; 30 VDC (wiki)"],
           ["Rating load", "10 A at 35 VAC; 10 A at 28 VDC (wiki)"],
           ["Max switching power", "300 W (wiki)"],
           ["Operate time", "10 ms or less (wiki)"],
           ["Release time", "5 ms or less (wiki)"],
           ["Mechanical life", "1 million times (wiki)"],
           ["Electrical life", "50 thousand times (wiki)"],
           ["Dimension", "38 x 33 x 20 mm (wiki)"],
           ["Weight", "20 g (wiki)"]],
    pins=R10_PINS,
    parts=[part("relay", "Relay", "The switching relay. The wiki gives a rating of 10 A at 35 VAC or 28 VDC and 300 W."),
           part("terminals", "Screw terminal block", "The block the load wires connect to. The wiki gives no pin names for the load terminals, so none are listed on the control header.")],
    gotchas=["Mains voltage is dangerous. The wiki rates the load at 35 VAC or 30 VDC, so do not switch mains voltage with this module unless its enclosure and wiring are built for it.",
             "The wiki's rating is 10 A at 35 VAC and 10 A at 28 VDC. Check your load's current against that before you connect it.",
             "The wiki gives 2.8 V as the lower limit for a high input. An Uno pin at 5 V is above that, but a 3.3 V board needs a check.",
             "The wiki gives 1 million mechanical operations and 50 thousand electrical operations. Switching a load often wears the contacts faster than mechanical use."],
    model_notes="Dimensions (38 x 33 x 20 mm), supply range, input levels, ratings, operate and release times, life figures and the three control pin names and numbers are from the wiki's specification table and pinout table. The board outline is the wiki's size; the relay and terminal block are simple shapes placed by eye and are not to scale with the wiki's drawing.",
    sources=[S("DFRobot DFR0473 10 A relay wiki", WIKI + "dfr0473/", "specs (2.8 to 5.5 V, high 2.8 V, low 0.5 V, 10 A, 35 VAC / 30 VDC, 10 A at 35 VAC and 28 VDC, 300 W, 10 ms, 5 ms, 1 million, 50 thousand, 38 x 33 x 20 mm, 20 g), pinout table (1 -, 2 +, 3 D)")],
    code=dict(title="Toggle the relay every two seconds", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("CTL", "D7")],
)
R10_SKETCH = """
// Switch the DFR0473 relay on and off every two seconds through D7.
// The load is not wired in this example: only the control input is driven.
const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  Serial.println("relay on");
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  Serial.println("relay off");
  delay(2000);
}
"""
emit("dfrobot-relay-10a", R10_BUILD, R10_DATA, "toggle_relay", R10_SKETCH)

# ---------------------------------------------------------------- 3. DFR0251 digital 16 A relay (7 pins)
R16_BUILD = board_build(
    "DFRobot Gravity digital 16 A relay module (DFR0251). Units: mm. Z up, board bottom at z=0, relay up.\n"
    "Module 47 x 32 x 27 mm from the wiki (the wiki gives the size without the shell). The board here uses 47 x 32 mm.\n"
    "The seven-pin row is placed by eye on the -Y edge in the wiki's numbered order (1 to 7). The relay and the load\n"
    "terminals are simple shapes placed by eye.",
    47.0, 32.0,
    [dict(pins=["D", "VCC", "GND", "NC", "COM", "NO", "LED"], x=-7.62, y=-12.5, side=1,
          text={"D": "D", "VCC": "+", "GND": "-", "NC": "NC", "COM": "COM", "NO": "NO", "LED": "LED"})],
    ['kit.box("relay_body", 22.0, 15.0, 20.0, 0.0, 2.0, BT, P["ic"], 0.3)',
     'kit.box("load_terminals", 20.0, 8.0, 8.0, 0.0, 12.0, BT, P["plastic"], 0.3)'],
    [("relay", 0.0, 2.0, BT + 21.0), ("terminals", 0.0, 12.0, BT + 9.0)],
)
R16_PINS = [
    P_("D", "D", "sig_in", "Digital control input (wiki pin 1). High level 3.0 V or above turns the relay on (COM to NO); low level 0.9 V or below turns it off (COM to NC)."),
    P_("VCC", "+", "power", "Power positive, 3.3 V to 5.5 V (wiki pin 2, '+'; specification table: 3.3 V to 5.5 V).", accepts=[3.3, 5.5]),
    P_("GND", "-", "gnd", "Power negative (wiki pin 3, '-')."),
    P_("NC", "NC", "lead", "Normally closed contact (wiki pin 4). Connected to COM when the relay is off."),
    P_("COM", "COM", "lead", "Common contact (wiki pin 5). The load's one side connects here."),
    P_("NO", "NO", "lead", "Normally open contact (wiki pin 6). Connected to COM when the relay is on."),
    P_("LED", "LED", "lead", "Relay status indicator, red (wiki pin 7). Lit when COM connects to NO."),
]
R16_DATA = dict(
    name="DFRobot Gravity digital 16 A relay module (DFR0251)", category="output",
    summary="A 47 x 32 x 27 mm relay module with a digital control input and a status LED. It switches up to 16 A on its COM to NO contacts.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Input voltage (VCC)", "3.3 V to 5.5 V (wiki)"],
           ["Digital input high", "3.0 V or above (wiki)"],
           ["Digital input low", "0.9 V or below (wiki)"],
           ["Contact resistance", "100 mOhm (1 A 24 VDC) (wiki)"],
           ["Max current, resistive load", "16 A between COM and NO; 7 A between COM and NC (wiki)"],
           ["Max switching voltage", "400 VAC between COM and NO (wiki)"],
           ["Max switching power", "4700 VA (wiki)"],
           ["Mechanical endurance", "10 million or more (wiki)"],
           ["Electrical endurance", "50 thousand or more at 16 A resistive load (wiki)"],
           ["Operate time", "10 ms or less (wiki)"],
           ["Release time", "5 ms or less (wiki)"],
           ["Dimension", "47 x 32 x 27 mm, without shell (wiki)"]],
    pins=R16_PINS,
    parts=[part("relay", "Relay", "The switching relay. The wiki gives 16 A between COM and NO and 7 A between COM and NC."),
           part("terminals", "Load terminals", "The contacts for the load: COM, NO and NC. Drawn as a simple block; the wiki's pins for them are on the control header.")],
    gotchas=["Mains voltage is dangerous. The wiki rates the contacts at 400 VAC between COM and NO. Do not use this module on mains unless its enclosure and wiring are built for it.",
             "The wiki gives 16 A for COM to NO and only 7 A for COM to NC. Put a load that switches on the NC side within 7 A.",
             "The wiki gives 3.0 V as the minimum high level and 0.9 V as the maximum low level. A 3.3 V output is just above the high level, so check the margin.",
             "The wiki gives 50 thousand electrical operations at 16 A. Heavy switching wears the contacts before the mechanical life runs out."],
    model_notes="Dimensions, supply range, input levels, contact ratings, endurance figures, operate and release times and the seven pin names and numbers are from the wiki's specification table and pinout table. The board outline uses the wiki's 47 x 32 mm; the relay and the load terminals are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0251 16 A relay wiki", WIKI + "dfr0251/", "specs (3.3 to 5.5 V, high 3.0 V, low 0.9 V, 100 mOhm, 16 A and 7 A, 400 VAC, 4700 VA, 10 million, 50 thousand, 10 ms, 5 ms, 47 x 32 x 27 mm), pinout table (1 D, 2 +, 3 -, 4 NC, 5 COM, 6 NO, 7 LED)")],
    code=dict(title="Toggle the relay every two seconds", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "D7")],
)
R16_SKETCH = """
// Switch the DFR0251 relay on and off every two seconds through D7.
// The load is not wired in this example: only the control input is driven.
const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  Serial.println("COM to NO (relay on)");
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  Serial.println("COM to NC (relay off)");
  delay(2000);
}
"""
emit("dfrobot-relay-16a", R16_BUILD, R16_DATA, "toggle_relay", R16_SKETCH)

# ---------------------------------------------------------------- 4. DFR0605 WS2812 RGB LED module (4 pins)
WS_BUILD = board_build(
    "DFRobot Gravity digital WS2812 RGB LED module (DFR0605). Units: mm. Z up, board bottom at z=0, LED up.\n"
    "Module 30 x 22 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "RGB LED package is a simple shape placed by eye.",
    30.0, 22.0,
    [dict(pins=["GND", "VCC", "DI", "DO"], x=-3.81, y=-8.5, side=1,
          text={"GND": "-", "VCC": "+", "DI": "DI", "DO": "DO"})],
    ['kit.box("led_package", 5.0, 5.0, 1.6, 0.0, 2.0, BT, P["white"], 0.2)'],
    [("led", 0.0, 2.0, BT + 2.0)],
)
WS_PINS = [
    P_("GND", "-", "gnd", "Power supply ground (wiki pin 1, '-')."),
    P_("VCC", "+", "power", "Power supply, 3.3 V to 5.3 V (wiki pin 2, '+'; specification table: 3.3 V to 5.5 V).", accepts=[3.3, 5.5]),
    P_("DI", "DI", "sig_in", "Control data input (wiki pin 3, DI). Feed it the data from the host board."),
    P_("DO", "DO", "sig_out", "Control data output (wiki pin 4, DO). Connects to the DI of the next module in a chain."),
]
WS_DATA = dict(
    name="DFRobot Gravity digital WS2812 RGB LED module (DFR0605)", category="output",
    summary="A 30 x 22 mm cascadable single RGB LED module with a WS2812 driver. Several modules can be chained on one data line.",
    interfaces=["Digital"], camera=CAM,
    specs=[["LED type", "WS2812 RGB 5050 LED (wiki)"],
           ["Input voltage", "3.3 V to 5.5 V (wiki)"],
           ["Maximum current", "48 mA (wiki)"],
           ["Quiescent current", "0.7 mA (wiki)"],
           ["Interface", "Gravity 3P digital (wiki)"],
           ["Dimension", "30.0 mm x 22.0 mm (wiki)"]],
    pins=WS_PINS,
    parts=[part("led", "WS2812 RGB LED", "The RGB LED with its built-in driver. The wiki gives a 48 mA maximum current.")],
    gotchas=["The wiki gives 48 mA as the maximum current for the module. Plan the supply for the number of modules you chain.",
             "The data line works in one direction: DI in, DO out. Connect the DO of one module to the DI of the next.",
             "The wiki lists four pins, but its title says Gravity 3P. The model follows the wiki's four-pin table.",
             "The sketch uses the Adafruit NeoPixel library. Its timing needs a plain digital pin, so use D6 as in the wiring."],
    model_notes="Module size (30 x 22 mm), supply range (3.3 V to 5.5 V), current figures, interface name and the four pin names and numbers are from the wiki's specification table and pinout table. The LED package is a simple shape placed by eye.",
    sources=[S("DFRobot DFR0605 WS2812 RGB LED module wiki", WIKI + "dfr0605/", "specs (WS2812 RGB 5050, 3.3 to 5.5 V, 48 mA, 0.7 mA, Gravity 3P digital, 30.0 x 22.0 mm), pinout table (1 -, 2 +, 3 DI, 4 DO)")],
    code=dict(title="Blink one pixel red and blue", fqbn="arduino:avr:uno", libraries=["Adafruit NeoPixel"]),
    wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("DI", "D6")],
)
WS_SKETCH = """
// Drive one WS2812 pixel from the DFR0605 module on D6, alternating red and blue.
// The module's data input is DI (pin 3); DO is left unconnected in this example.
#include <Adafruit_NeoPixel.h>

const int DATA_PIN = 6;
Adafruit_NeoPixel pixel(1, DATA_PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  pixel.begin();
  pixel.setBrightness(40);
  pixel.show();
}

void loop() {
  pixel.setPixelColor(0, pixel.Color(255, 0, 0));
  pixel.show();
  delay(500);
  pixel.setPixelColor(0, pixel.Color(0, 0, 255));
  pixel.show();
  delay(500);
}
"""
emit("dfrobot-ws2812-rgb", WS_BUILD, WS_DATA, "blink_pixel", WS_SKETCH)

# ---------------------------------------------------------------- 5. DRI0040 HR8833 dual motor driver (12 pins)
HR_BUILD = board_build(
    "DFRobot Fermion HR8833 dual H-bridge DC motor driver (DRI0040). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Module 18 x 13 mm from the wiki. The twelve pins are in two rows of six, placed by eye in the wiki's numbered order\n"
    "(1 to 6 on the +Y row, 7 to 12 on the -Y row). The driver chip is a simple box.",
    18.0, 13.0,
    [dict(pins=["VCC", "GND_1", "IB2", "IB1", "IA2", "IA1"], x=-6.35, y=5.5, side=1,
          text={"VCC": "VCC", "GND_1": "GND", "IB2": "IB2", "IB1": "IB1", "IA2": "IA2", "IA1": "IA1"}),
     dict(pins=["VM", "GND_2", "MB1", "MB2", "MA2", "MA1"], x=-6.35, y=-5.5, side=-1,
          text={"VM": "VM", "GND_2": "GND", "MB1": "MB1", "MB2": "MB2", "MA2": "MA2", "MA1": "MA1"})],
    ['kit.box("driver_ic", 6.0, 6.0, 1.0, 0.0, 0.0, BT, P["ic"], 0.1)',
     'fam.chip_text("HR8833", 0.7, 0.0, 0.0, BT + 1.1)'],
    [("driver", 0.0, 0.0, BT + 1.5)],
)
HR_PINS = [
    P_("VCC", "VCC", "power", "Logic power, 3.3 V to 5 V, or an IO port output high (wiki pin 1). Specification table: logic input voltage 3.3-5V.", accepts=[3.3, 5.0]),
    P_("GND_1", "GND", "gnd", "Negative power supply (wiki pin 2)."),
    P_("IB2", "IB2", "sig_in", "B channel logic input 2 (wiki pin 3)."),
    P_("IB1", "IB1", "sig_in", "B channel logic input 1 (wiki pin 4)."),
    P_("IA2", "IA2", "sig_in", "A channel logic input 2 (wiki pin 5)."),
    P_("IA1", "IA1", "sig_in", "A channel logic input 1 (wiki pin 6)."),
    P_("VM", "VM", "power", "Motor drive power, 3.3 V to 10 V (wiki pin 7; specification table: load supply voltage 3.3-10V).", accepts=[3.3, 10.0]),
    P_("GND_2", "GND", "gnd", "Negative power supply (wiki pin 8)."),
    P_("MB1", "MB1", "lead", "B output 1 (wiki pin 9). Connects to one side of motor B."),
    P_("MB2", "MB2", "lead", "B output 2 (wiki pin 10). Connects to the other side of motor B."),
    P_("MA2", "MA2", "lead", "A output 2 (wiki pin 11). Connects to one side of motor A."),
    P_("MA1", "MA1", "lead", "A output 1 (wiki pin 12). Connects to the other side of motor A."),
]
HR_DATA = dict(
    name="DFRobot Fermion HR8833 dual H-bridge DC motor driver (DRI0040)", category="module",
    summary="An 18 x 13 mm dual H-bridge motor driver. It drives two brushed DC motors, or one stepper, at up to 1.5 A per channel.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Logic input voltage (VCC)", "3.3 V to 5 V (wiki)"],
           ["Load supply voltage (VM)", "3.3 V to 10 V (wiki)"],
           ["Max continuous current", "1500 mA, single channel (wiki)"],
           ["PWM speed control", "Not listed as supported in the wiki's specification table (wiki)"],
           ["Max power dissipation", "25 W at 75 C (wiki)"],
           ["Working temperature", "-20 C to 85 C (wiki)"],
           ["Module size", "18 x 13 mm (wiki)"]],
    pins=HR_PINS,
    parts=[part("driver", "HR8833 driver chip", "The dual H-bridge chip named in the wiki's product description. Its four outputs leave the module on the MA1, MA2, MB1 and MB2 pins."),],
    gotchas=["The wiki's specification table has a dash for PWM speed control. Drive the inputs with digital levels, as the example does, and do not rely on PWM.",
             "VM is the motor supply and is separate from VCC. The wiki gives 3.3 V to 10 V for VM.",
             "The wiki gives 1500 mA as the continuous current for a single channel and 25 W at 75 C. A stalled motor can draw more, so check its stall current.",
             "The example does not wire VM or the motors. Add a motor supply and motors before you expect the example to turn anything."],
    model_notes="Module size (18 x 13 mm), voltage ranges, current, power dissipation, temperature range and the twelve pin names and numbers are from the wiki's specification table and pinout table. The PWM line is a dash in the wiki's table. The pins are placed by eye in two rows of six, following the wiki's numbering; the wiki gives a list, not a drawing, of their positions.",
    sources=[S("DFRobot DRI0040 HR8833 motor driver wiki", WIKI + "dri0040/", "specs (VCC 3.3 to 5 V, VM 3.3 to 10 V, 1500 mA single, PWM dash, 25 W at 75 C, -20 to 85 C, 18 x 13 mm), pinout table (1 VCC, 2 GND, 3 IB2, 4 IB1, 5 IA2, 6 IA1, 7 VM, 8 GND, 9 MB1, 10 MB2, 11 MA2, 12 MA1)")],
    code=dict(title="Run motor A forward and back", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND_1", "GND_1"), U("IA1", "D5"), U("IA2", "D6")],
)
HR_SKETCH = """
// Run motor A forward and back through IA1 (D5) and IA2 (D6) on the DRI0040.
// The wiki's specification table gives no PWM support, so the inputs are plain digital levels.
// No motor or VM supply is wired in the example: the sketch only shows the logic sequence.
const int IA1 = 5;
const int IA2 = 6;

void setup() {
  pinMode(IA1, OUTPUT);
  pinMode(IA2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(IA1, HIGH);
  digitalWrite(IA2, LOW);
  Serial.println("A forward");
  delay(2000);
  digitalWrite(IA1, LOW);
  digitalWrite(IA2, HIGH);
  Serial.println("A reverse");
  delay(2000);
  digitalWrite(IA1, LOW);
  digitalWrite(IA2, LOW);
  Serial.println("A stop");
  delay(2000);
}
"""
emit("dfrobot-hr8833", HR_BUILD, HR_DATA, "run_motor_a", HR_SKETCH)

# ---------------------------------------------------------------- 6. DFR0588 analog SHT30 temperature and humidity (4 pins)
SHT_BUILD = board_build(
    "DFRobot Gravity analog SHT30 temperature and humidity sensor (DFR0588). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30 x 32 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "SHT30 chip is a simple box, with a vent shape placed by eye.",
    30.0, 32.0,
    [dict(pins=["GND", "VCC", "RH", "T"], x=-3.81, y=-13.5, side=1,
          text={"GND": "-", "VCC": "+", "RH": "RH", "T": "T"})],
    ['kit.box("sht30_chip", 3.0, 3.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)',
     'kit.box("vent", 6.0, 4.0, 1.0, 0.0, 10.0, BT, P["mesh"], 0.1)'],
    [("sensor", 0.0, 4.0, BT + 1.2)],
)
SHT_PINS = [
    P_("GND", "-", "gnd", "Power ground (wiki pin 1, '-')."),
    P_("VCC", "+", "power", "Power, 3.3 V to 5.5 V (wiki pin 2, '+', Power VCC (3.3~5.5V)).", accepts=[3.3, 5.5]),
    P_("RH", "RH", "analog", "Relative humidity analog output, 0.3 V to 2.7 V (wiki pin 3)."),
    P_("T", "T", "analog", "Temperature analog output, 0.3 V to 2.7 V (wiki pin 4)."),
]
SHT_DATA = dict(
    name="DFRobot Gravity analog SHT30 temperature and humidity sensor (DFR0588)", category="sensor",
    summary="A 30 x 32 mm module with a Sensirion SHT30 chip. It gives temperature and humidity as two analog voltages.",
    interfaces=["Analog"], camera=CAM,
    specs=[["IC", "Sensirion SHT30 (wiki)"],
           ["Input voltage (VCC)", "3.3 V to 5.5 V (wiki)"],
           ["Interface", "Gravity analog, analog voltage output 0.3 to 2.7 V (wiki)"],
           ["Quiescent current", "less than 0.5 mA (wiki)"],
           ["Temperature range", "-40 C to 125 C (wiki)"],
           ["Temperature resolution", "0.01 C, 14 bit (wiki)"],
           ["Dimension", "30 x 32 mm (wiki)"],
           ["Weight", "4 g (wiki)"]],
    pins=SHT_PINS,
    parts=[part("sensor", "SHT30 chip", "The Sensirion SHT30 temperature and humidity chip named in the wiki. The module turns its readings into two analog voltages."),
           part("vent", "Vent", "The opening over the chip that lets air in. Drawn as a simple shape; the wiki gives no drawing of it.")],
    gotchas=["The wiki gives the outputs as 0.3 V to 2.7 V. Scale the readings to temperature or humidity with the wiki's ranges, not the 0 V to VCC range of a plain analog pin.",
             "The wiki gives no conversion formula from voltage to humidity or temperature. The sketch prints volts only.",
             "The wiki's pinout lists a 2.54 mm 4-pin via, which is the same four pins. Use the header or the via, not both.",
             "Keep the vent clear. The wiki gives no detail on how it protects the chip."],
    model_notes="Board size (30 x 32 mm), supply range, analog output range, quiescent current, temperature range and resolution, and the four pin names and numbers are from the wiki's specification table and pinout table. The wiki gives no conversion from voltage to physical value, so none is written. The chip and vent are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0588 analog SHT30 wiki", WIKI + "dfr0588/", "specs (Sensirion SHT30, 3.3 to 5.5 V, 0.3 to 2.7 V analog, less than 0.5 mA, -40 to 125 C, 0.01 C 14 bit, 30 x 32 mm, 4 g), pinout table (1 -, 2 +, 3 RH, 4 T)")],
    code=dict(title="Print the SHT30 analog outputs", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("RH", "A0"), U("T", "A1")],
)
SHT_SKETCH = """
// Read the DFR0588 analog SHT30 module: RH on A0 and T on A1, printed as volts.
// The wiki gives 0.3 V to 2.7 V for both outputs and no conversion formula, so only volts are printed.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float rhVolts = analogRead(A0) * 5.0 / 1023.0;
  float tVolts = analogRead(A1) * 5.0 / 1023.0;
  Serial.print("RH volts ");
  Serial.print(rhVolts, 3);
  Serial.print("  T volts ");
  Serial.println(tVolts, 3);
  delay(1000);
}
"""
emit("dfrobot-sht30-analog", SHT_BUILD, SHT_DATA, "read_sht30", SHT_SKETCH)

# ---------------------------------------------------------------- 7. DFR0486 I2C OLED 128x64 (4 pins)
OLED_BUILD = board_build(
    "DFRobot Gravity I2C OLED 128 x 64 display (DFR0486). Units: mm. Z up, board bottom at z=0, glass up.\n"
    "Module 41.20 x 26.20 mm from the wiki; the display area is 21.744 x 10.864 mm. The four-pin row is placed by eye on\n"
    "the -Y edge in the wiki's numbered order. The display panel is a simple box placed by eye.",
    41.2, 26.2,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-11.0, side=1,
          text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"})],
    ['kit.box("oled_panel", 21.744, 10.864, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("controller_ic", 3.0, 3.0, 0.8, -12.0, 4.0, BT, P["ic"], 0.1)'],
    [("display", 0.0, 2.0, BT + 1.6), ("controller", -12.0, 4.0, BT + 1.0)],
)
OLED_PINS = [
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki pin 1; specification table: 3.3 V to 5 V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3: I2C clock)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4: I2C data)."),
]
OLED_DATA = dict(
    name="DFRobot Gravity I2C OLED 128 x 64 display (DFR0486)", category="display",
    summary="A 41.2 x 26.2 mm blue monochrome OLED with 128 by 64 pixels on an I2C bus. Its display area is 21.744 x 10.864 mm.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Background colour", "Blue (wiki)"],
           ["Pixels", "128 columns x 64 lines (wiki)"],
           ["Interface mode", "Gravity-I2C (wiki)"],
           ["Scan rate", "60 frames per second (wiki)"],
           ["Brightness", "60 (typ) cd/m2 (wiki)"],
           ["Full-screen power", "about 22.75 mA (wiki)"],
           ["Operating temperature", "-30 C to +70 C (wiki)"],
           ["Display area", "21.744 x 10.864 mm (wiki)"],
           ["Module size", "41.20 x 26.20 mm (wiki)"],
           ["Mounting hole size", "35 x 20 mm (wiki)"]],
    pins=OLED_PINS,
    parts=[part("display", "OLED panel", "The 128 by 64 pixel panel on the front of the module. The wiki gives a display area of 21.744 x 10.864 mm."),
           part("controller", "Display controller", "The chip that drives the panel over I2C. The wiki gives no name for it, so the model does not name it.")],
    gotchas=["The wiki gives 22.75 mA for a full-screen display. Power the module from a supply that covers that current, not just the Uno's pin current.",
             "The wiki gives a mounting hole size of 35 x 20 mm, so the module is not a fixed screw-on board on every mount.",
             "The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints.",
             "The wiki gives 60 frames per second as the scan rate, not a refresh speed for your code. The code sets how often it writes."],
    model_notes="Module size (41.20 x 26.20 mm), display area, pixel count, supply, brightness, current, temperature range, mounting hole size and the four pin names and numbers are from the wiki's specification table and pinout table. The panel and controller are simple boxes placed by eye.",
    sources=[S("DFRobot DFR0486 OLED 128x64 wiki", WIKI + "dfr0486/", "specs (3.3 to 5 V, blue, 128 x 64, Gravity-I2C, 60 fps, 60 cd/m2, 22.75 mA, -30 to +70 C, 21.744 x 10.864 mm display area, 41.20 x 26.20 mm module, 35 x 20 mm mounting), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-oled-128x64-i2c", OLED_BUILD, OLED_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 8. DFR0647 I2C OLED 128 x 32 (4 pins)
OLED2_BUILD = board_build(
    "DFRobot Fermion monochrome 0.91 inch 128 x 32 I2C OLED display (DFR0647). Units: mm. Z up, board bottom at z=0.\n"
    "Module 41 x 12 mm from the wiki; the display area is 22.38 x 5.58 mm. The four-pin row is placed by eye on the -Y edge\n"
    "in the wiki's numbered order. The panel is a simple box placed by eye.",
    41.0, 12.0,
    [dict(pins=["SDA", "SCL", "GND", "VCC"], x=-3.81, y=-4.0, side=1,
          text={"SDA": "SDA", "SCL": "SCL", "GND": "GND", "VCC": "VCC"})],
    ['kit.box("oled_panel", 22.38, 5.58, 1.2, 2.0, 1.5, BT, P["ic"], 0.1)'],
    [("display", 2.0, 1.5, BT + 1.6)],
)
OLED2_PINS = [
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 1: IIC System Data Line)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 2: IIC System Clock Line)."),
    P_("GND", "GND", "gnd", "Ground (wiki pin 3)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki pin 4: '+'; specification table: 3.3 V to 5 V).", accepts=[3.3, 5.0]),
]
OLED2_DATA = dict(
    name="DFRobot Fermion monochrome 0.91 inch 128 x 32 I2C OLED (DFR0647)", category="display",
    summary="A 41 x 12 mm white OLED with 128 by 32 pixels on an I2C bus. The SSD1306 drive chip is on the module.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Colour", "White pixels (wiki)"],
           ["Pixels", "128 columns x 32 rows (wiki)"],
           ["Interface", "I2C (wiki)"],
           ["Drive chip", "SSD1306 (wiki)"],
           ["Brightness", "180 (typ) cd/m2 (wiki)"],
           ["Full-screen lighting power", "about 25 mA at 3.3 V and 5 V (wiki)"],
           ["Full-screen off power", "about 2 mA at 3.3 V and 5 V (wiki)"],
           ["Operating temperature", "-30 C to 70 C (wiki)"],
           ["Display area", "22.38 x 5.58 mm (wiki)"],
           ["Mounting hole diameter", "2 mm (wiki)"],
           ["Size", "41 x 12 mm (wiki)"]],
    pins=OLED2_PINS,
    parts=[part("display", "OLED panel", "The 128 by 32 pixel panel. The wiki gives a display area of 22.38 x 5.58 mm and a drive chip of SSD1306.")],
    gotchas=["The wiki gives 25 mA for a full-screen display at 3.3 V and at 5 V. Power it from a supply that covers that current.",
             "The wiki gives the drive chip as SSD1306. Its I2C address is not given on this page, so run the scan in the sketch first.",
             "The wiki's pin 4 is the supply. The wiring example takes it from the Uno's 5 V pin, which is inside the wiki's 3.3 V to 5 V range.",
             "The wiki gives mounting holes of 2 mm diameter. The model shows no holes, because the wiki gives no hole positions."],
    model_notes="Module size (41 x 12 mm), display area, pixel count, drive chip, supply, power figures and the four pin names and numbers are from the wiki's specification table and pinout table. The panel is a simple box placed by eye.",
    sources=[S("DFRobot DFR0647 0.91 inch OLED wiki", WIKI + "dfr0647/", "specs (3.3 to 5 V, white, 128 x 32, I2C, SSD1306, 180 cd/m2, 25 mA, 2 mA, -30 to 70 C, 22.38 x 5.58 mm, 2 mm mounting hole, 41 x 12 mm), pinout table (1 SDA, 2 SCL, 3 GND, 4 VCC)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-oled-091-128x32", OLED2_BUILD, OLED2_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 9. DFR0641 Fermion DS3231M RTC (7 pins)
RTC_BUILD = board_build(
    "DFRobot Fermion DS3231M MEMS precise RTC module (DFR0641). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 22.5 x 21 mm from the wiki. The seven-pin row is placed by eye on the -Y edge in the wiki's numbered order.\n"
    "The RTC chip and the MEMS resonator are simple shapes placed by eye.",
    22.5, 21.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA", "INT", "RST", "K32"], x=-7.62, y=-8.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "INT": "INT", "RST": "RST", "K32": "32K"})],
    ['kit.box("rtc_chip", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("mems_resonator", 3.0, 2.0, 0.8, 5.0, 5.0, BT, P["steel"], 0.2)'],
    [("rtc", 0.0, 2.0, BT + 1.4)],
)
RTC_PINS = [
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5.5 V (wiki pin 1, '+'; specification table: 3.3 V to 5.5 V).", accepts=[3.3, 5.5]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2, '-')."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4)."),
    P_("INT", "INT", "sig_out", "Interrupt in low level, or a 1 Hz square wave output (wiki pin 5)."),
    P_("RST", "RST", "ctl", "Reset calibration pin (wiki pin 6). The wiki gives no further detail."),
    P_("K32", "32K", "sig_out", "32.768 KHz pulse output (wiki pin 7)."),
]
RTC_DATA = dict(
    name="DFRobot Fermion DS3231M MEMS precise RTC (DFR0641)", category="module",
    summary="A 22.5 x 21 mm real-time clock with a MEMS resonator on an I2C bus. It keeps time to a 1970 to 2100 range with a timing precision of plus or minus 5 ppm.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.5 V (wiki)"],
           ["Operating current", "130 uA (wiki)"],
           ["Low-power current", "2 uA (wiki)"],
           ["Timing range", "1970 to 2100 (wiki)"],
           ["Operating temperature", "-45 C to +85 C (wiki)"],
           ["Timing precision", "+/-5 ppm (+/-0.432 s/day) (wiki)"],
           ["Dimension", "22.5 x 21 mm (wiki)"]],
    pins=RTC_PINS,
    parts=[part("rtc", "DS3231M RTC chip", "The real-time clock chip named in the wiki's product title. The wiki gives a timing precision of plus or minus 5 ppm."),
           part("mems_resonator", "MEMS resonator", "The MEMS resonator the wiki's title describes. Drawn as a simple box; the wiki has no drawing of it.")],
    gotchas=["The wiki gives 1970 to 2100 as the timing range. Set the date once and check it with the scan sketch's output after a power cut.",
             "The wiki's INT pin does two things: an interrupt in low level, or a 1 Hz square wave. Set the mode in your code, not in the wiring.",
             "The wiki gives 32.768 KHz on the 32K pin. It is a clock output, so do not connect it to an input that expects a slow signal.",
             "The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints."],
    model_notes="Board size (22.5 x 21 mm), supply range, current figures, timing range, temperature range, precision and the seven pin names and numbers are from the wiki's specification table and pinout table. The chip and resonator are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0641 DS3231M RTC wiki", WIKI + "dfr0641/", "specs (3.3 to 5.5 V, 130 uA, 2 uA, 1970 to 2100, -45 to +85 C, +/-5 ppm, 22.5 x 21 mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA, 5 INT, 6 RST, 7 32K)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-ds3231m", RTC_BUILD, RTC_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 10. SEN0235 360-degree EC11 rotary encoder module (5 pins)
ENC_BUILD = board_build(
    "DFRobot Fermion EC11 360 degree rotary encoder module (SEN0235). Units: mm. Z up, board bottom at z=0, shaft up.\n"
    "Maximum outline 33.10 x 27.43 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered\n"
    "order. The shaft and body are simple shapes placed by eye.",
    33.1, 27.43,
    [dict(pins=["VCC", "GND", "A", "B", "C"], x=-5.08, y=-11.5, side=1,
          text={"VCC": "VCC", "GND": "GND", "A": "A", "B": "B", "C": "C"})],
    ['kit.cyl("shaft", 3.0, 8.0, 0.0, 0.0, BT + 1.0, P["plastic"], 32)',
     'kit.box("encoder_body", 12.0, 12.0, 4.0, 0.0, 0.0, BT, P["steel"], 0.3)'],
    [("encoder", 0.0, 0.0, BT + 5.0)],
)
ENC_PINS = [
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki pin 1; specification table: 3.3 V to 5 V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2)."),
    P_("A", "A", "lead", "Encoder phase A (wiki pin 3). Its edges with phase B give the direction."),
    P_("B", "B", "lead", "Encoder phase B (wiki pin 4)."),
    P_("C", "C", "lead", "Button (wiki pin 5). Pressing the shaft closes this contact."),
]
ENC_DATA = dict(
    name="DFRobot Fermion EC11 360 degree rotary encoder module (SEN0235)", category="module",
    summary="A 33.1 x 27.4 mm rotary encoder with a push button. It turns freely through 360 degrees with 20 pulses per turn.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Full rotation angle", "360 degrees, no stop point (wiki)"],
           ["Number of pulses", "20 (wiki)"],
           ["Rotation life", "30000 +/-200 cycles (wiki)"],
           ["Contact resistance", "100 mOhm or less (wiki)"],
           ["Insulation resistance", "100 MOhm or more (wiki)"],
           ["Oscillation", "less than 10 ms on press (wiki)"],
           ["Working temperature", "-30 C to 80 C (wiki)"],
           ["Max outline size", "33.10 x 27.43 mm (wiki)"]],
    pins=ENC_PINS,
    parts=[part("encoder", "EC11 encoder", "The rotary encoder with a push button. The wiki gives 20 pulses per turn and no stop point."),
           part("shaft", "Shaft", "The knob shaft the user turns. Drawn as a simple cylinder.")],
    gotchas=["The wiki gives 20 pulses per turn. Count edges of phase A, and use phase B for the direction.",
             "The wiki gives less than 10 ms of contact oscillation on press. Debounce the button in code, or the sketch will see extra presses.",
             "The wiki gives no pull-up or pull-down information for the A, B and C pins. Use INPUT_PULLUP or an external resistor, as your code requires.",
             "The wiki gives a rotation life of 30000 plus or minus 200 cycles. Mechanical wear grows with use."],
    model_notes="Outline (33.10 x 27.43 mm), supply range, pulse count, life, contact resistance, insulation, oscillation, temperature range and the five pin names and numbers are from the wiki's specification table and pinout table. The wiki says the module is based on an EC11 encoder. The shaft and body are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0235 EC11 encoder wiki", WIKI + "sen0235/", "specs (3.3 to 5 V, 360 degrees, 20 pulses, 30000 +/-200 cycles, 100 mOhm, 100 MOhm, less than 10 ms, -30 to 80 C, 33.10 x 27.43 mm), pinout table (1 VCC, 2 GND, 3 A, 4 B, 5 C button)")],
    code=dict(title="Print encoder A, B and button levels", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("A", "D2"), U("B", "D3"), U("C", "D4")],
)
ENC_SKETCH = """
// Read the SEN0235 EC11 encoder: phase A on D2, phase B on D3, button C on D4.
// Each change of phase A is printed with the phase B level, which gives the direction.
// The wiki gives no pull-up information, so the pins are set to INPUT_PULLUP here.
const int PIN_A = 2;
const int PIN_B = 3;
const int PIN_C = 4;

int lastA = HIGH;

void setup() {
  pinMode(PIN_A, INPUT_PULLUP);
  pinMode(PIN_B, INPUT_PULLUP);
  pinMode(PIN_C, INPUT_PULLUP);
  Serial.begin(9600);
  lastA = digitalRead(PIN_A);
}

void loop() {
  int a = digitalRead(PIN_A);
  if (a != lastA) {
    int b = digitalRead(PIN_B);
    Serial.println(b != a ? "clockwise step" : "counter-clockwise step");
    lastA = a;
  }
  if (digitalRead(PIN_C) == LOW) {
    Serial.println("button down");
    delay(200);
  }
}
"""
emit("dfrobot-ec11-encoder", ENC_BUILD, ENC_DATA, "read_encoder", ENC_SKETCH)
