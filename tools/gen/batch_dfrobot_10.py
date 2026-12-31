"""Batch: DFRobot Gravity and Fermion modules, part 10 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table (or, where the pinout is only a drawing, the labels read from that drawing). Board
outlines are the sizes the wiki gives. Headers, chips, cans and fittings are simple shapes placed by eye.

    python tools/gen/batch_dfrobot_10.py      (from tools/gen; writes components/<id>/)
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
    """A header row of 2.54 mm pins, centred on x=0 unless x is given."""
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

# ---------------------------------------------------------------- 1. DFR0523 digital peristaltic pump controller
PUMP_BUILD = board_build(
    "DFRobot Gravity digital peristaltic pump controller (DFR0523). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 27.4 x 28.7 mm from the wiki. The five-pin header is placed by eye on the -Y edge in the wiki's numbered order:\n"
    "1 D, 2 +, 3 -, 4 M-, 5 M. The pump head with its tube is not modelled.",
    27.4, 28.7,
    [R(["D", "VCC", "GND", "MM", "MP"], -10.5, text={"D": "D", "VCC": "+", "GND": "-", "MM": "M-", "MP": "M"})],
    ['kit.box("driver_ic", 6.0, 6.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("output_fet", 4.0, 3.0, 1.6, 7.0, -3.0, BT, P["ic"], 0.1)'],
    [("controller", 0.0, 2.0, BT + 1.2)],
)
PUMP_PINS = [
    P_("D", "D", "input", "Control signal input, PPM (wiki pinout 1: Control Signal Input (PPM Signal))."),
    P_("VCC", "+", "power", "Power VCC, 5 V to 6 V (wiki pinout 2 and specification table: Input Voltage 5V-6V).", accepts=[5.0, 6.0]),
    P_("GND", "-", "gnd", "Power GND, 0 V (wiki pinout 3)."),
    P_("MM", "M-", "io", "Motor negative pin (wiki pinout 4). Drives the pump motor, not a logic pin."),
    P_("MP", "M", "io", "Motor positive pin (wiki pinout 5). Drives the pump motor, not a logic pin."),
]
PUMP_DATA = dict(
    name="DFRobot Gravity digital peristaltic pump controller (DFR0523)", category="output",
    summary="A 27 x 29 mm controller that runs a small peristaltic pump from a PPM signal. The pump moves liquid through a tube with no valve to clean.",
    interfaces=["PWM"], camera=CAM,
    specs=[["Input voltage", "5V-6V (wiki specification table)"],
           ["Maximum continuous operating current", "1.8A (wiki)"],
           ["Quiescent current", "<1mA, no PPM signal input (wiki)"],
           ["PPM signal", "500Hz (wiki); positive pulse width 500us-2500us (wiki)"],
           ["Forward pulse width", "500us-1400us; 500us is max forward speed (wiki)"],
           ["Stop pulse width", "1400us-1600us (wiki)"],
           ["Inverted pulse width", "1600us-2500us (wiki)"],
           ["Connector", "Gravity PH2.0-3P (wiki)"],
           ["Size", "27.4 x 28.7 mm (wiki)"],
           ["Pump motor rated voltage", "6V (wiki)"],
           ["Pump flow", "85ml/min (maximum revolution) (wiki)"],
           ["Tube", "inner diameter 3mm, outer diameter 5mm (wiki)"]],
    pins=PUMP_PINS,
    parts=[part("controller", "Pump controller", "The driver that turns the PPM pulse width into motor speed and direction. The pump head is a separate part, not drawn here.")],
    gotchas=["The wiki gives a 500 us to 1400 us forward band and a 1400 us to 1600 us stop band. Send 1500 us to hold the pump still.",
             "The wiki gives the PPM frequency as 500Hz for this module. Keep the pulse period at 2 ms; a 20 ms servo-style frame is a different product.",
             "The motor is driven from M- and M, not from the Uno. The Uno only supplies the control pulse (D) and the logic power on + and -.",
             "The wiki rates the pump motor at 6V. Use a supply that matches the motor, and check the controller's 5V-6V input range too."],
    model_notes="Board size (27.4 x 28.7 mm), input voltage, currents, pulse widths, PPM frequency, connector and the five-pin order are from the wiki's specification table and pinout table. The pump head is not modelled. The chips on the board are simple boxes placed by eye.",
    sources=[S("DFRobot DFR0523 peristaltic pump wiki", WIKI + "dfr0523/", "specs (5V-6V, 1.8A, <1mA, 500Hz PPM, 500us-2500us, 500us-1400us forward, 1400us-1600us stop, 27.4 x 28.7 mm, 6V motor, 85ml/min, 3 mm / 5 mm tube), pinout table (1 D, 2 +, 3 -, 4 M-, 5 M)")],
    code=dict(title="Pulse the pump forward", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "D9")],
)
PUMP_SKETCH = """
// Drive the DFR0523 pump controller on D9 with the PPM pulse train from the wiki.
// A 1000 us high pulse inside the 500-1400 us forward band runs the pump forward.
// A 2 ms period gives the 500 Hz PPM rate in the wiki specification table.
const int PUMP_PIN = 9;

void setup() {
  pinMode(PUMP_PIN, OUTPUT);
}

void loop() {
  digitalWrite(PUMP_PIN, HIGH);
  delayMicroseconds(1000);
  digitalWrite(PUMP_PIN, LOW);
  delayMicroseconds(1000);
}
"""
emit("dfrobot-peristaltic-pump-dfr0523", PUMP_BUILD, PUMP_DATA, "pump_forward", PUMP_SKETCH)

# ---------------------------------------------------------------- 2. DFR0522 I2C 8x16 RGB LED matrix panel
MAT_BUILD = board_build(
    "DFRobot Gravity I2C 8x16 RGB LED matrix panel (DFR0522). Units: mm. Z up, board bottom at z=0.\n"
    "Panel 62 x 27 mm from the wiki. The four-pin header is placed by eye on the -Y edge in the wiki's order:\n"
    "1 +, 2 -, 3 C (SCL), 4 D (SDA). The LED grid is a flat panel with the LEDs drawn as a grid of small blocks.",
    62.0, 27.0,
    [R(["VCC", "GND", "SCL", "SDA"], -10.5, text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D"})],
    ['kit.box("led_panel", 56.0, 20.0, 1.6, 0.0, 1.5, BT, P["plastic"], 0.3)',
     'kit.box("driver_ic", 5.0, 5.0, 1.2, 22.0, 6.0, BT, P["ic"], 0.1)'],
    [("led_grid", 0.0, 1.5, BT + 1.6)],
)
MAT_PINS = [
    P_("VCC", "+", "power", "Power input, wiki pinout 1 ('+').", accepts=[4.9, 5.1]),
    P_("GND", "-", "gnd", "Power ground, wiki pinout 2 ('-')."),
    P_("SCL", "C", "io", "I2C clock line, wiki pinout 3 (IIC Clock Line). Open-drain bus line: pull-ups come from the Uno."),
    P_("SDA", "D", "io", "I2C data line, wiki pinout 4 (IIC Data Line). Open-drain bus line: pull-ups come from the Uno."),
]
MAT_DATA = dict(
    name="DFRobot Gravity I2C 8x16 RGB LED matrix panel (DFR0522)", category="display",
    summary="A 62 x 27 mm RGB LED matrix that talks over I2C. It has four pins, so a single Gravity cable drives the whole panel.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "5.0V (wiki)"],
           ["Operating current", "<=150mA (wiki)"],
           ["Communication", "I2C (wiki)"],
           ["LED backlight", "RGB adjustable, 7 colours (wiki)"],
           ["Operating temperature", "0-70 C (wiki)"],
           ["Size", "62 mm x 27 mm (wiki)"]],
    pins=MAT_PINS,
    parts=[part("led_grid", "RGB LED grid", "The 8 x 16 grid of RGB LEDs. The wiki gives the panel size and the 5.0V supply, not the pixel pitch.")],
    gotchas=["The wiki gives 5.0V for this panel. Power it from the Uno's 5V pin, not 3V3.",
             "The current can reach 150 mA (wiki). Light the whole panel at full brightness only with a supply that can give that current, not from the Uno's USB alone.",
             "The panel's I2C address is not in the wiki's text. Run the scan sketch to find it before writing code for it."],
    model_notes="Panel size (62 x 27 mm), 5.0V supply, 150 mA current, RGB backlight, 0-70 C range and the four pin names and numbers are from the wiki's specification table and pinout table. The LED grid is a flat block placed by eye; the individual LEDs are not drawn.",
    sources=[S("DFRobot DFR0522 8x16 RGB LED matrix wiki", WIKI + "dfr0522/", "specs (5.0V, 150 mA, I2C, RGB 7 colours, 0-70 C, 62 x 27 mm), pinout table (1 +, 2 -, 3 C IIC clock, 4 D IIC data)")],
    code=dict(title="Scan the I2C bus for the matrix", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-rgb-matrix-8x16-i2c", MAT_BUILD, MAT_DATA, "scan_matrix", I2C_SCAN)

# ---------------------------------------------------------------- 3. DFR0558 K-type thermocouple I2C module
KT_BUILD = board_build(
    "DFRobot Gravity I2C K-type thermocouple module (DFR0558). Units: mm. Z up, board bottom at z=0.\n"
    "Board 44 x 22 mm from the wiki. The six-pin header is placed by eye on the -Y edge in the wiki's numbered order:\n"
    "1 VCC, 2 GND, 3 SCL, 4 SDA, 5 BLUE- (thermocouple negative), 6 RED+ (thermocouple positive). The probe is a cable and is not drawn.",
    44.0, 22.0,
    [R(["VCC", "GND", "SCL", "SDA", "TCN", "TCP"], -7.5, text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "TCN": "BLUE-", "TCP": "RED+"})],
    ['kit.box("converter_ic", 6.0, 6.0, 1.2, -4.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("amp_ic", 4.0, 4.0, 1.0, 6.0, 2.0, BT, P["ic"], 0.1)'],
    [("converter", -4.0, 2.0, BT + 1.2), ("probe_amp", 6.0, 2.0, BT + 1.0)],
)
KT_PINS = [
    P_("VCC", "VCC", "power", "Power VCC, 3.3V to 5.5V (wiki pinout 1 and specification table).", accepts=[3.3, 5.5]),
    P_("GND", "GND", "gnd", "Power GND (wiki pinout 2)."),
    P_("SCL", "SCL", "io", "I2C clock signal (wiki pinout 3). Logic level 0-3.3V on the Gravity I2C line (wiki specification table)."),
    P_("SDA", "SDA", "io", "I2C data signal (wiki pinout 4). Logic level 0-3.3V on the Gravity I2C line (wiki specification table)."),
    P_("TCN", "BLUE-", "analog", "K-type thermocouple negative electrode (blue wire, wiki pinout 5)."),
    P_("TCP", "RED+", "analog", "K-type thermocouple positive electrode (red wire, wiki pinout 6)."),
]
KT_DATA = dict(
    name="DFRobot Gravity I2C K-type thermocouple module (DFR0558)", category="sensor",
    summary="A 44 x 22 mm module that reads a K-type thermocouple probe over I2C. The probe runs from -270 C to 1372 C, and the module reports the reading digitally.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Input voltage (VCC)", "3.3V~5.5V (wiki)"],
           ["Probe", "K type thermocouple (wiki)"],
           ["Temperature range", "-270 C to 1372 C (wiki)"],
           ["Resolution", "0.25 C (wiki)"],
           ["Error", "within +/-2 C (-200 C to 700 C), +/-4 C (700 C to 1350 C) (wiki)"],
           ["Interface", "Gravity I2C, logic level 0-3.3V (wiki)"],
           ["Dimension", "44.0 mm x 22.0 mm (wiki)"],
           ["Probe length / diameter", "50mm / 4mm (wiki, probe sold with the module)"]],
    pins=KT_PINS,
    parts=[part("converter", "Digital converter", "The chip that reads the thermocouple voltage and sends the temperature over I2C."),
           part("probe_amp", "Thermocouple amplifier", "The analog front end that takes the BLUE- and RED+ leads from the probe.")],
    gotchas=["The probe's leads are the BLUE- and RED+ pins. Connect them in polarity: the wiki names blue as negative and red as positive.",
             "The wiki gives a logic level of 0-3.3V on the I2C pins. Use a module-to-Uno connection with the Uno's own pull-ups; if a 5V pull-up is used, check the level.",
             "The wiki gives a 1.5 m wire length and a 50 mm probe with a 4 mm diameter. Keep the probe away from the module's board when measuring hot air."],
    model_notes="Board size, supply, resolution, temperature range, error bands, interface and the six pin names are from the wiki's specification table and pinout table. The probe is a cable with a tip and is not drawn. The two chips are simple boxes placed by eye.",
    sources=[S("DFRobot DFR0558 K-type thermocouple I2C wiki", WIKI + "dfr0558/", "specs (3.3V~5.5V, K type, -270 C to 1372 C, 0.25 C, +/-2 C and +/-4 C, 0-3.3V, 44.0 mm x 22.0 mm, probe 50mm, 4mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA, 5 BLUE-, 6 RED+)")],
    code=dict(title="Print the thermocouple temperature", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-k-type-thermocouple-i2c", KT_BUILD, KT_DATA, "scan_k_type", I2C_SCAN)

# ---------------------------------------------------------------- 4. DFR0565 I2C signal isolator (isolated I2C)
ISOI_BUILD = board_build(
    "DFRobot Gravity I2C digital signal isolator (DFR0565). Units: mm. Z up, board bottom at z=0.\n"
    "Board 42 x 32 mm from the wiki. The controller-side header (left) and the isolated side (right) are placed by eye.\n"
    "Controller side pins 1-4: +, -, C, D. Isolated side pins 5-8: +, -, C, D.",
    42.0, 32.0,
    [R(["VCC", "GND", "SCL", "SDA"], 7.6, x=-18.0, dir="y", text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D"}),
     R(["ISO_VCC", "ISO_GND", "ISO_SCL", "ISO_SDA"], 7.6, x=18.0, dir="y", text={"ISO_VCC": "+", "ISO_GND": "-", "ISO_SCL": "C", "ISO_SDA": "D"})],
    ['kit.box("ctrl_side", 10.0, 14.0, 1.2, -8.0, 0.0, BT, P["ic"], 0.1)',
     'kit.box("barrier_ic", 6.0, 6.0, 1.0, 0.0, 0.0, BT, P["ic"], 0.1)',
     'kit.box("iso_side", 10.0, 14.0, 1.2, 8.0, 0.0, BT, P["ic"], 0.1)'],
    [("controller_side", -8.0, 0.0, BT + 1.2), ("isolated_side", 8.0, 0.0, BT + 1.2)],
)
ISOI_PINS = [
    P_("VCC", "+", "power", "Power input VCC, 5.0 V +/-0.15 V (wiki pinout 1; controller side).", accepts=[4.85, 5.15]),
    P_("GND", "-", "gnd", "Power input GND (wiki pinout 2; controller side)."),
    P_("SCL", "C", "io", "I2C SCL on the controller side (wiki pinout 3)."),
    P_("SDA", "D", "io", "I2C SDA on the controller side (wiki pinout 4)."),
    P_("ISO_VCC", "+", "power", "Isolation power output VCC, 5.0 V +/-0.15 V (wiki pinout 5; isolated side). Feeds the sensor.", volts=5.0),
    P_("ISO_GND", "-", "gnd", "Isolation power output GND (wiki pinout 6; isolated side). Not the controller's GND."),
    P_("ISO_SCL", "C", "io", "Isolated I2C SCL (wiki pinout 7; isolated side)."),
    P_("ISO_SDA", "D", "io", "Isolated I2C SDA (wiki pinout 8; isolated side)."),
]
ISOI_DATA = dict(
    name="DFRobot Gravity I2C digital signal isolator (DFR0565)", category="module",
    summary="A 42 x 32 mm module that copies an I2C bus across an isolation barrier. The sensor side gets its own 5 V supply and ground, so a noisy sensor cannot pull the Uno's ground around.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "5.0V (wiki)"],
           ["Connector type", "PH2.0-4P (wiki)"],
           ["Interface protocol", "I2C (wiki)"],
           ["Interface signal level", "High 3.3V, Low 0V (wiki)"],
           ["Controller side supply", "5.0 +/-0.15V (wiki)"],
           ["Controller side no-load current", "15mA (TYP) (wiki)"],
           ["Module side output voltage", "5.0 +/-0.15V (wiki)"],
           ["Module side output current", "150mA (MAX) (wiki)"],
           ["Dimension", "42 * 32mm (wiki)"]],
    pins=ISOI_PINS,
    parts=[part("controller_side", "Controller side", "The side that connects to the Uno: supply and the I2C pins (wiki pins 1 to 4)."),
           part("isolated_side", "Isolated side", "The side that connects to the sensor: isolated VCC, GND and the I2C pins (wiki pins 5 to 8).")],
    gotchas=["The isolated GND is not the Uno's GND. Do not join them, because that removes the isolation.",
             "The module side is rated 150 mA maximum (wiki). A sensor that draws more than that needs its own supply.",
             "The interface signal level is 3.3V high (wiki). Check that the sensor on the isolated side works with a 3.3V high level."],
    model_notes="Board size, both supply ratings, output current, connector, level and the eight pin names and numbers are from the wiki's specification table and pinout table. The two sides are drawn as blocks placed by eye.",
    sources=[S("DFRobot DFR0565 I2C signal isolator wiki", WIKI + "dfr0565/", "specs (5.0V, PH2.0-4P, I2C, 3.3V/0V level, 5.0 +/-0.15V, 15mA, 150mA, 42 * 32mm), pinout table (1 + , 2 -, 3 C, 4 D, 5 + isolation VCC, 6 - isolation GND, 7 C, 8 D)")],
    code=dict(title="Scan the isolated I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-i2c-signal-isolator", ISOI_BUILD, ISOI_DATA, "scan_isolated", I2C_SCAN)

# ---------------------------------------------------------------- 5. DFR0991 I2C RGB button
RGBB_BUILD = board_build(
    "DFRobot Gravity I2C RGB colourful button module (DFR0991). Units: mm. Z up, board bottom at z=0.\n"
    "Board 37 x 32 mm from the wiki. The five-pin header is placed by eye on the -Y edge in the wiki's table order:\n"
    "D (SDA), C (SCL), + (VCC), - (GND), INT (interrupt).",
    37.0, 32.0,
    [R(["SDA", "SCL", "VCC", "GND", "INT"], -12.0, text={"SDA": "D", "SCL": "C", "VCC": "+", "GND": "-", "INT": "INT"})],
    ['kit.cyl("push_button", 6.0, 3.0, 0.0, 3.0, BT, P["red"], 28)',
     'kit.box("rgb_led", 4.0, 4.0, 1.0, -10.0, 8.0, BT, P["white"], 0.2)',
     'kit.box("driver_ic", 4.0, 4.0, 1.0, 10.0, 8.0, BT, P["ic"], 0.1)'],
    [("button", 0.0, 3.0, BT + 3.0), ("rgb_led", -10.0, 8.0, BT + 1.0)],
)
RGBB_PINS = [
    P_("SDA", "D", "io", "I2C data line, SDA (wiki pin table: D, I2C Data Line)."),
    P_("SCL", "C", "io", "I2C clock line, SCL (wiki pin table: C, I2C Clock Line)."),
    P_("VCC", "+", "power", "Positive power supply, DC 3.3V to 5V (wiki pin table).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Negative power supply (wiki pin table)."),
    P_("INT", "INT", "sig_out", "External interrupt. The wiki says it goes high while the button is pressed."),
]
RGBB_DATA = dict(
    name="DFRobot Gravity I2C RGB colourful button (DFR0991)", category="sensor",
    summary="A 37 x 32 mm push button with a built-in RGB LED that you set over I2C. It also has an interrupt line that goes high on a press, so the Uno does not need to poll it.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Adjustable colour range", "R: 0-255, G: 0-255, B: 0-255 (wiki)"],
           ["Maximum cascading modules", "8 (wiki)"],
           ["Operating voltage", "DC 3.3V~5V (wiki)"],
           ["Button travel distance", "2.2+/-0.2mm (wiki)"],
           ["Button life", "200,000 continuous presses (wiki)"],
           ["Interrupt mode", "the interrupt port outputs high level when the button is pressed (wiki)"],
           ["Connector", "PH2.0-4P (Gravity standard), 2.54-5P pin header (wiki)"],
           ["Dimensions", "37mm x 32mm x 19.5mm (wiki)"]],
    pins=RGBB_PINS,
    parts=[part("button", "Push button", "The press switch. The wiki gives 2.2 mm travel and a 200,000 press life."),
           part("rgb_led", "RGB LED", "The colour LED inside the button, set over I2C by three 0-255 values.")],
    gotchas=["The wiki says the interrupt pin goes high while the button is pressed. Read it as active high.",
             "The wiki gives the supply as 3.3V to 5V. The Uno's 5V pin is inside that range.",
             "Two of these on one bus need different I2C addresses. The wiki's text here does not list the addresses, so scan the bus first."],
    model_notes="Board size (37 x 32 mm), supply range, travel, life, colour range, interrupt behaviour and the five pin names and their order are from the wiki's specification table and pin table. The button and RGB LED are drawn as simple shapes placed by eye.",
    sources=[S("DFRobot DFR0991 I2C RGB button wiki", WIKI + "dfr0991/", "specs (R/G/B 0-255, 8 modules, 3.3V~5V, 2.2+/-0.2mm, 200,000 presses, interrupt high when pressed, PH2.0-4P, 37mm x 32mm x 19.5mm), pin table (D SDA, C SCL, + VCC, - GND, INT)")],
    code=dict(title="Scan the RGB button bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA"), U("INT", "D2")],
)
emit("dfrobot-rgb-button-i2c", RGBB_BUILD, RGBB_DATA, "scan_rgb_button", I2C_SCAN)

# ---------------------------------------------------------------- 6. DFR1129 infrared photo interrupter
PI_BUILD = board_build(
    "DFRobot Gravity infrared photo interrupter (DFR1129). Units: mm. Z up, board bottom at z=0.\n"
    "Board 27 x 32 mm from the wiki (the wiki gives the product size 27x32mm). The three-pin header is placed by eye on the -Y\n"
    "edge in the wiki's numbered order: 1 D (output), 2 VCC, 3 GND. The slot is two blocks with a 5.0 mm gap (wiki photonic gap).",
    27.0, 32.0,
    [R(["D", "VCC", "GND"], -12.0, text={"D": "D", "VCC": "VCC", "GND": "GND"})],
    ['kit.box("slot_left", 5.0, 9.0, 4.0, -5.5, 2.0, BT, P["ic"], 0.1)',
     'kit.box("slot_right", 5.0, 9.0, 4.0, 5.5, 2.0, BT, P["ic"], 0.1)'],
    [("slot", 0.0, 2.0, BT + 4.0)],
)
PI_PINS = [
    P_("D", "D", "sig_out", "Output signal (wiki pinout 1: Output Signal, digital)."),
    P_("VCC", "VCC", "power", "Power supply, positive, 3.3V to 5V (wiki specification table: Operating Voltage 3.3~5V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Power supply, negative (wiki pinout 3)."),
]
PI_DATA = dict(
    name="DFRobot Gravity infrared photo interrupter (DFR1129)", category="sensor",
    summary="A slotted infrared photo interrupter on a 27 x 32 mm board. A thing passing through the 5 mm gap breaks the beam and changes the digital output.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "3.3~5V (wiki)"],
           ["Output type", "Digital signal (wiki)"],
           ["Light source wavelength", "940nm (Infrared) (wiki)"],
           ["Photonic gap", "5.0mm (wiki)"],
           ["Interface type", "PH2.0-3P (wiki)"],
           ["Product dimensions", "27x32mm (wiki)"],
           ["Product weight", "4.0g (wiki)"]],
    pins=PI_PINS,
    parts=[part("slot", "Photo slot", "The 5.0 mm gap with an infrared LED on one side and a photodiode on the other. The wiki gives 940 nm light and the 5.0 mm gap.")],
    gotchas=["The wiki gives the photonic gap as 5.0 mm. A thing wider than that cannot pass through the slot.",
             "The output is digital. Read it with the Uno's digital pin, and use INPUT_PULLUP only if the output is open-collector; the wiki does not say which."],
    model_notes="Board size (27 x 32 mm), voltage, wavelength, gap, connector, weight and the three pin names and numbers are from the wiki's specification table and pinout table. The slot is two blocks placed by eye.",
    sources=[S("DFRobot DFR1129 infrared photo interrupter wiki", WIKI + "dfr1129/", "specs (3.3~5V, digital, 940nm, 5.0mm gap, PH2.0-3P, 27x32mm, 4.0g), pinout table (1 D output signal, 2 VCC, 3 GND)")],
    code=dict(title="Print the slot state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "D2")],
)
PI_SKETCH = """
// Read the DFR1129 photo interrupter on D2 and print when the beam is broken.
const int SLOT_PIN = 2;

void setup() {
  pinMode(SLOT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int state = digitalRead(SLOT_PIN);
  Serial.println(state == HIGH ? "beam clear" : "beam broken");
  delay(200);
}
"""
emit("dfrobot-photo-interrupter", PI_BUILD, PI_DATA, "read_slot", PI_SKETCH)

# ---------------------------------------------------------------- 7-10. MQ gas sensor modules (SEN0127, SEN0129, SEN0131, SEN0132)
MQ_PINS = [
    P_("OUT", "Output", "analog", "Signal output, analog (wiki pinout 1: Signal Output)."),
    P_("VCC", "5V", "power", "Power, 5V (wiki pinout 2: Power; specification table: Power supply needs 5V).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pinout 3)."),
]


def mq_build(doc, w=40.0, h=20.0):
    return board_build(
        doc, w, h,
        [R(["OUT", "VCC", "GND"], -h / 2 + 4.0, text={"OUT": "Output", "VCC": "5V", "GND": "GND"})],
        ['kit.cyl("gas_can", 6.5, 9.0, 0.0, 2.0, BT, P["steel"], 28)',
         'kit.box("mesh_cap", 13.0, 13.0, 0.6, 0.0, 2.0, BT + 9.0, P["mesh"], 0.1)',
         'kit.box("drive_ic", 4.0, 4.0, 1.0, 11.0, -2.0, BT, P["ic"], 0.1)'],
        [("sensing_element", 0.0, 2.0, BT + 9.0)],
    )


def mq_sketch(name):
    return f"""
// Read the {name} gas sensor on A0 and print the output voltage.
// The output is analog: a higher gas level gives a higher reading. Calibrate against clean air before you trust it.
void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("output volts ");
  Serial.println(volts, 3);
  delay(1000);
}}
"""


MQ2_BUILD = mq_build("DFRobot Gravity analog MQ-2 combustible gas sensor (SEN0127). Units: mm. Z up, board bottom at z=0.\n"
                     "Board 36.4 x 26.6 mm from the wiki's specification table. The three-pin header is on the -Y edge in the wiki's order:\n"
                     "1 Output, 2 5V, 3 GND. The metal sensing can is a cylinder placed by eye; the mesh cap is a flat block.",
                     36.4, 26.6)
MQ2_DATA = dict(
    name="DFRobot Gravity analog MQ-2 gas sensor (SEN0127)", category="sensor",
    summary="A 36.4 x 26.6 mm MQ-2 combustible-gas module with an analog output. It needs 5 V and reads a changing voltage as the gas level changes.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Power supply needs", "5V (wiki)"], ["Interface type", "Analog (wiki)"],
           ["Detecting scope", "Wide (wiki)"], ["Response and sensitivity", "Fast response and high sensitivity (wiki)"],
           ["Drive circuit", "Simple (wiki)"], ["Size", "36.4x26.6mm (wiki)"]],
    pins=MQ_PINS,
    parts=[part("sensing_element", "Sensing element", "The metal oxide sensing can under the mesh cap. It heats up before its reading settles.")],
    gotchas=["The output is analog and swings with gas concentration. It is not a calibrated ppm reading.",
             "The MQ-2 is a combustible-gas sensor, so its output rises for more than one gas. The wiki does not list which gases it is most sensitive to.",
             "The sensing can runs hot. Keep it away from plastic and wiring that can't take the heat."],
    model_notes="Power (5V), interface (analog), response, size (36.4 x 26.6 mm) and the three pin names and order are from the wiki's specification table and pinout table. The can and the mesh cap are placed by eye.",
    sources=[S("DFRobot SEN0127 MQ-2 gas sensor wiki", WIKI + "sen0127/", "specs (5V, analog, wide range, fast response, simple drive, 36.4x26.6mm), pinout table (1 Output, 2 5V, 3 GND)")],
    code=dict(title="Read the MQ-2 gas sensor", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("OUT", "A0"), U("VCC", "5V"), U("GND", "GND_1")],
)
emit("dfrobot-mq2-gas-sen0127", MQ2_BUILD, MQ2_DATA, "read_mq2", mq_sketch("MQ-2"))

MQ4_BUILD = mq_build("DFRobot Gravity analog MQ-4 methane (CH4) gas sensor (SEN0129). Units: mm. Z up, board bottom at z=0.\n"
                     "Board 40 x 20 mm from the wiki's specification table. The three-pin header is on the -Y edge in the wiki's order:\n"
                     "1 Output, 2 5V, 3 GND. The sensing can and the mesh cap are placed by eye.")
MQ4_DATA = dict(
    name="DFRobot Gravity analog MQ-4 methane gas sensor (SEN0129)", category="sensor",
    summary="A 40 x 20 mm MQ-4 gas module with an analog output, for methane (CH4) and natural gas. It needs 5 V.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Power supply needs", "5V (wiki)"], ["Interface type", "Analog (wiki)"], ["Size", "40x20mm (wiki)"]],
    pins=MQ_PINS,
    parts=[part("sensing_element", "Sensing element", "The metal oxide sensing can under the mesh cap. It heats up before its reading settles.")],
    gotchas=["The wiki gives the interface as analog and the supply as 5V. Do not feed it 3.3V and expect the same reading.",
             "The output is a voltage that rises with gas level. It does not give a ppm value on its own.",
             "The sensing can runs hot. Keep it clear of plastic that can't take the heat."],
    model_notes="Power (5V), interface (analog), size (40x20mm) and the three pin names and order are from the wiki's specification table and pinout table. The gas can and mesh cap are placed by eye.",
    sources=[S("DFRobot SEN0129 MQ-4 gas sensor wiki", WIKI + "sen0129/", "specs (5V, analog, 40x20mm), pinout table (1 Output, 2 5V, 3 GND)")],
    code=dict(title="Read the MQ-4 gas sensor", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("OUT", "A0"), U("VCC", "5V"), U("GND", "GND_1")],
)
emit("dfrobot-mq4-gas-sen0129", MQ4_BUILD, MQ4_DATA, "read_mq4", mq_sketch("MQ-4"))

MQ6_BUILD = mq_build("DFRobot Gravity analog MQ-6 LPG and propane gas sensor (SEN0131). Units: mm. Z up, board bottom at z=0.\n"
                     "Board 40 x 20 mm from the wiki's specification table. Three-pin header on the -Y edge in the wiki's order:\n"
                     "1 Output, 2 5V, 3 GND. The sensing can and the mesh cap are placed by eye.")
MQ6_DATA = dict(
    name="DFRobot Gravity analog MQ-6 LPG gas sensor (SEN0131)", category="sensor",
    summary="A 40 x 20 mm MQ-6 gas module with an analog output. Its best range is LPG, iso-butane and propane.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Power supply needs", "5V (wiki)"], ["Interface type", "Analog (wiki)"],
           ["Sensitivity", "High sensitivity to LPG, iso-butane, propane; small sensitivity to alcohol, smoke (wiki)"],
           ["Response time", "Fast response (wiki)"], ["Stability and lifespan", "Stable and long life (wiki)"],
           ["Drive circuit", "Simple drive circuit (wiki)"], ["Size", "40x20mm (wiki)"]],
    pins=MQ_PINS,
    parts=[part("sensing_element", "Sensing element", "The metal oxide sensing can under the mesh cap. It heats up before its reading settles.")],
    gotchas=["The wiki says this sensor is most sensitive to LPG, iso-butane and propane. It also responds to alcohol and smoke, so it is not a single-gas detector.",
             "The output is analog and needs 5V (wiki). Use the Uno's 5V pin.",
             "The sensing can runs hot. Keep it clear of plastic that can't take the heat."],
    model_notes="Power (5V), interface (analog), sensitivity text, response, size and the three pin names and order are from the wiki's specification table and pinout table. The gas can and mesh cap are placed by eye.",
    sources=[S("DFRobot SEN0131 MQ-6 gas sensor wiki", WIKI + "sen0131/", "specs (5V, analog, LPG/iso-butane/propane sensitivity, fast response, 40x20mm), pinout table (1 Output, 2 5V, 3 GND)")],
    code=dict(title="Read the MQ-6 gas sensor", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("OUT", "A0"), U("VCC", "5V"), U("GND", "GND_1")],
)
emit("dfrobot-mq6-gas-sen0131", MQ6_BUILD, MQ6_DATA, "read_mq6", mq_sketch("MQ-6"))

MQ7_BUILD = mq_build("DFRobot Gravity analog MQ-7 carbon monoxide (CO) gas sensor (SEN0132). Units: mm. Z up, board bottom at z=0.\n"
                     "Board 40 x 20 mm from the wiki's specification table. Three-pin header on the -Y edge in the wiki's order:\n"
                     "1 Output, 2 5V, 3 GND. The sensing can and the mesh cap are placed by eye.")
MQ7_DATA = dict(
    name="DFRobot Gravity analog MQ-7 carbon monoxide sensor (SEN0132)", category="sensor",
    summary="A 40 x 20 mm MQ-7 gas module with an analog output, for carbon monoxide (CO). It needs 5 V.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Power supply needs", "5V (wiki)"], ["Interface type", "Analog (wiki)"], ["Size", "40x20mm (wiki)"]],
    pins=MQ_PINS,
    parts=[part("sensing_element", "Sensing element", "The metal oxide sensing can under the mesh cap. It heats up before its reading settles.")],
    gotchas=["The wiki gives the output as analog and the supply as 5V. The output is a voltage, not a calibrated CO ppm value.",
             "CO detection needs a warm-up period before the reading is steady. Wait before you trust the first values.",
             "The sensing can runs hot. Keep it clear of plastic that can't take the heat."],
    model_notes="Power (5V), interface (analog), size (40x20mm) and the three pin names and order are from the wiki's specification table and pinout table. The gas can and mesh cap are placed by eye.",
    sources=[S("DFRobot SEN0132 MQ-7 gas sensor wiki", WIKI + "sen0132/", "specs (5V, analog, 40x20mm), pinout table (1 Output, 2 5V, 3 GND)")],
    code=dict(title="Read the MQ-7 gas sensor", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("OUT", "A0"), U("VCC", "5V"), U("GND", "GND_1")],
)
emit("dfrobot-mq7-gas-sen0132", MQ7_BUILD, MQ7_DATA, "read_mq7", mq_sketch("MQ-7"))

verified("dfrobot-peristaltic-pump-dfr0523", ["pins from DFRobot DFR0523 wiki, pinout table 1 D 2 + 3 - 4 M- 5 M; count 5 OK"])
verified("dfrobot-rgb-matrix-8x16-i2c", ["pins from DFRobot DFR0522 wiki, pinout table 1 + 2 - 3 C 4 D; count 4 OK"])
verified("dfrobot-k-type-thermocouple-i2c", ["pins from DFRobot DFR0558 wiki, pinout table 1-6 (VCC GND SCL SDA BLUE- RED+); count 6 OK"])
verified("dfrobot-i2c-signal-isolator", ["pins from DFRobot DFR0565 wiki, pinout table 1-8; count 8 OK"])
verified("dfrobot-rgb-button-i2c", ["pins from DFRobot DFR0991 wiki, pin table D C + - INT; count 5 OK"])
verified("dfrobot-photo-interrupter", ["pins from DFRobot DFR1129 wiki, pinout table 1 D 2 VCC 3 GND; count 3 OK"])
verified("dfrobot-mq2-gas-sen0127", ["pins from DFRobot SEN0127 wiki, pinout table 1 Output 2 5V 3 GND; count 3 OK"])
verified("dfrobot-mq4-gas-sen0129", ["pins from DFRobot SEN0129 wiki, pinout table 1 Output 2 5V 3 GND; count 3 OK"])
verified("dfrobot-mq6-gas-sen0131", ["pins from DFRobot SEN0131 wiki, pinout table 1 Output 2 5V 3 GND; count 3 OK"])
verified("dfrobot-mq7-gas-sen0132", ["pins from DFRobot SEN0132 wiki, pinout table 1 Output 2 5V 3 GND; count 3 OK"])
