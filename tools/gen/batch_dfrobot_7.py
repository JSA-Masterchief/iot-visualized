"""Batch: DFRobot Gravity sensors and modules, part 7 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table. Where the wiki gives pin numbers, those numbers are used; where it gives only a list or
wire colours, that order is used and the model_notes say so. Board outlines are the sizes the wiki gives. Headers,
housings, probes and terminals are simple shapes placed by eye: no DFRobot drawing with their positions was used.

    python tools/gen/batch_dfrobot_7.py      (from tools/gen; writes components/<id>/)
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


def case_build(doc, body, pins_at, parts_at):
    """A housing with no PCB: body lines, short pin posts (pins_at = [(pin id, x, y)] at z=0) and anchors."""
    lines = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", "BT = 1.6"]
    lines += body
    for pid, x, y in pins_at:
        lines.append('kit.cyl("post_%s", 0.32, 5.0, %s, %s, 0.0, P["tin"], 10)' % (pid, x, y))
        lines.append('kit.pin_anchor("%s", %s, %s, 5.5)' % (pid, x, y))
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

# ---------------------------------------------------------------- 1. SEN0223 conductivity sensor switch (5 pins)
COND_BUILD = board_build(
    "DFRobot Gravity conductivity sensor switch (SEN0223). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 30 x 22 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "two external-resistor pins and the alligator-clip leads are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["SIG", "VCC", "GND", "RP", "RM"], x=-5.08, y=-8.5, side=1,
          text={"SIG": "Signal", "VCC": "VCC", "GND": "GND", "RP": "R+", "RM": "R-"})],
    ['kit.box("switch_ic", 4.0, 4.0, 1.0, -4.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("clip_lead", 1.0, 6.0, 8.0, 4.0, BT, P["steel"], 16)'],
    [("switch", -4.0, 2.0, BT + 1.1), ("probe_leads", 8.0, 4.0, BT + 1.5)],
)
COND_PINS = [
    P_("SIG", "Signal", "sig_out", "Digital signal output (wiki pin 1, Signal Output). The wiki says the output is a digital signal; no output level is given."),
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5 V (wiki pin 2, Power In; specification table: 3.3 ~ 5 V).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 3, GND)."),
    P_("RP", "R+", "lead", "External resistance terminal + (wiki pin 4). Used with the external resistor for the measurement."),
    P_("RM", "R-", "lead", "External resistance terminal - (wiki pin 5). The other end of the external resistor."),
]
COND_DATA = dict(
    name="DFRobot Gravity conductivity sensor switch (SEN0223)", category="sensor",
    summary="A 30 x 22 mm switch that goes high when the two alligator clips touch something that conducts electricity. It can sense resistances up to 10 Mohm.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Output type", "Digital signal (wiki)"],
           ["Interface mode", "PH 2.0-3P (wiki)"],
           ["Maximum resistance it can identify", "10 MOhm (wiki)"],
           ["Board size", "30 x 22 mm (wiki)"],
           ["Alligator clip length", "45 cm (wiki)"],
           ["Weight", "22 g (wiki)"]],
    pins=COND_PINS,
    parts=[part("switch", "Conductivity switch circuit", "The circuit that compares the clipped object's resistance with the external resistor and drives the Signal pin. The wiki gives no circuit detail."),
           part("probe_leads", "Alligator clip leads", "The two clip leads that touch the material under test. The wiki gives a clip length of 45 cm.")],
    gotchas=["The wiki says the sensor identifies a resistance up to 10 MOhm. Anything with a higher resistance reads as non-conductive.",
             "The wiki's pins R+ and R- are for an external resistor. Its value is not given on the page, so pick it for the resistance you want to detect.",
             "The wiki gives the Signal pin as a digital output, with no level. Read it with digitalRead and test with known materials first.",
             "The wiki gives 3.3 V to 5 V for the supply, so the Uno's 5 V pin is inside the range."],
    model_notes="Board size (30 x 22 mm), supply range, digital output, connector type, the 10 MOhm limit, clip length, weight and the five pin names and numbers are from the wiki's specification table and pinout table. The circuit, clips and external-resistor pins are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0223 conductivity switch wiki", WIKI + "sen0223/", "specs (3.3 to 5 V, digital, PH 2.0-3P, 10 MOhm, 30 x 22 mm, 45 cm clip, 22 g), pinout table (1 Signal, 2 VCC, 3 GND, 4 R+, 5 R-)")],
    code=dict(title="Print the conductivity switch state", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
)
COND_SKETCH = """
// Read the SEN0223 conductivity switch on D2. The wiki gives a digital output with no level,
// so the sketch prints HIGH or LOW. Touch the clips to a conductive and a non-conductive object to test it.
const int SWITCH_PIN = 2;

void setup() {
  pinMode(SWITCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SWITCH_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
"""
emit("dfrobot-conductivity-switch-sen0223", COND_BUILD, COND_DATA, "read_switch", COND_SKETCH)

# ---------------------------------------------------------------- 2. SEN0217 water flow 1/2 inch (3 wires)
FLOW2_BUILD = case_build(
    "DFRobot Gravity digital water flow sensor, 1/2 inch (SEN0217). Units: mm. Z up, housing bottom at z=0, pipe along X.\n"
    "Housing 62 x 36 x 35 mm from the wiki (the wiki gives the total dimension). The fittings are cylinders and the three\n"
    "wire posts are placed by eye on the front face.",
    [
        'kit.box("housing", 62.0, 36.0, 35.0, 0.0, 0.0, 0.0, P["white"], 1.0)',
        'kit.cyl("fitting_left", 10.0, 12.0, -36.0, 0.0, 17.5, P["plastic"], 32, axis="X")',
        'kit.cyl("fitting_right", 10.0, 12.0, 36.0, 0.0, 17.5, P["plastic"], 32, axis="X")',
        'kit.box("lead_block", 9.0, 4.0, 4.0, 0.0, 18.0, 6.0, P["plastic"], 0.3)',
    ],
    [("SIG", -2.54, 19.0), ("VCC", 0.0, 19.0), ("GND", 2.54, 19.0)],
    [("body", 0.0, 0.0, 35.0), ("flow_element", 0.0, 0.0, 16.0), ("connector", 0.0, 18.0, 8.0)],
)
FLOW2_PINS = [
    P_("SIG", "Signal", "sig_out", "Pulse signal (wiki pin 1, green). Counting its rising edges gives the flow."),
    P_("VCC", "VCC", "power", "Power, 5 V to 12 V (wiki pin 2, red, 5~12 V). The specification table gives a voltage range of 7.5 V; use the pinout range.", accepts=[5.0, 12.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 3, black, GND)."),
]
FLOW2_DATA = dict(
    name="DFRobot Gravity digital water flow sensor, 1/2 inch (SEN0217)", category="sensor",
    summary="A 62 x 36 x 35 mm in-line water flow sensor with a pulse output. It covers 1 to 30 L/min and sends 450 pulses per litre.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Inner diameter", "11 mm (wiki)"],
           ["Outside diameter", "20 mm (wiki)"],
           ["Proof water pressure", "less than 1.75 MPa (wiki)"],
           ["Water flow range", "1 to 30 L/min (wiki)"],
           ["Voltage range", "7.5 V (wiki specification table); 5 to 12 V (wiki pinout table)"],
           ["Operating current", "15 mA at DC 5 V (wiki)"],
           ["Output pulse high level", "more than 4.7 V at 5 V input (wiki)"],
           ["Output pulse low level", "less than 0.5 V at 5 V input (wiki)"],
           ["Output pulse duty ratio", "50 % +/- 10 % (wiki)"],
           ["Flow formula", "1 L = 450 square waves (wiki)"],
           ["Accuracy", "+/-5 % (2 to 30 L/min) (wiki)"],
           ["Working humidity", "25 % to 95 % RH, no frost (wiki)"],
           ["Dimension", "62 x 36 x 35 mm (wiki)"],
           ["Weight", "52 g (wiki)"]],
    pins=FLOW2_PINS,
    parts=[part("body", "Plastic housing", "The body with a fitting at each end. The wiki gives an outside diameter of 20 mm and an inner diameter of 11 mm for the pipe."),
           part("flow_element", "Flow rotor", "The rotor inside the housing that turns with the water and makes the pulses (wiki: flow rotor, hall effect sensor). The wiki gives no detail."),
           part("connector", "Three-wire lead", "Green signal, red VCC and black GND wires (wiki pins 1 to 3).")],
    gotchas=["The wiki gives 450 square waves per litre. Flow in L/min is pulses per second times 60 divided by 450.",
             "The wiki's specification table gives a voltage range of 7.5 V, and its pinout table gives 5 to 12 V. Use a supply inside 5 to 12 V.",
             "The wiki gives the pulse high level only for a 5 V input (more than 4.7 V). Check your counter's input rating before connecting it to a 12 V supply.",
             "The proof water pressure is less than 1.75 MPa (wiki). Do not run the line above that pressure."],
    model_notes="The housing (62 x 36 x 35 mm), the fitting sizes, the flow range, accuracy, pulse levels, pulses per litre, humidity and the three wire colours and names are from the wiki's specification table and pinout table. The wiki's voltage range differs between its two tables, and both are shown. The fittings and wire posts are simple shapes placed by eye; the flow rotor is not drawn to a wiki outline.",
    sources=[S("DFRobot SEN0217 water flow sensor wiki", WIKI + "sen0217/", "specs (11 mm inner, 20 mm outside, less than 1.75 MPa, 1 to 30 L/min, 7.5 V, 15 mA at 5 V, more than 4.7 V and less than 0.5 V, 50 % +/- 10 %, 1 L = 450 square waves, +/-5 % (2 to 30 L/min), 25 to 95 % RH, 62 x 36 x 35 mm, 52 g), pinout table (1 green Signal, 2 red VCC 5 to 12 V, 3 black GND)")],
    code=dict(title="Count pulses and print L/min", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
)
FLOW2_SKETCH = """
// Count pulses from the SEN0217 flow sensor on D2 and print litres per minute once a second.
// The wiki says 1 litre is 450 square waves (pulses).
const int FLOW_PIN = 2;
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  pinMode(FLOW_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN), countPulse, RISING);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  unsigned long count = pulses;
  pulses = 0;
  interrupts();
  // pulses in the last second -> pulses per minute -> litres per minute
  float litresPerMinute = (count * 60.0) / 450.0;
  Serial.print("L/min: ");
  Serial.println(litresPerMinute, 2);
  delay(1000);
}
"""
emit("dfrobot-water-flow-half-inch-sen0217", FLOW2_BUILD, FLOW2_DATA, "count_flow", FLOW2_SKETCH)

# ---------------------------------------------------------------- 3. SEN0257 analog water pressure sensor (3 wires)
PRESS_BUILD = case_build(
    "DFRobot Gravity analog water pressure sensor (SEN0257). Units: mm. Z up, body bottom at z=0, thread on -X.\n"
    "The wiki gives no body size, so the cylinder below is a placeholder placed by eye, not a measured size. The G1/4 thread\n"
    "and the three wire posts are simple shapes placed by eye.",
    [
        'kit.cyl("body", 12.0, 30.0, 0.0, 0.0, 0.0, P["steel"], 40)',
        'kit.cyl("thread", 7.0, 10.0, -20.0, 0.0, 10.0, P["steel"], 32, axis="X")',
        'kit.box("lead_block", 9.0, 4.0, 4.0, 0.0, 0.0, 26.0, P["plastic"], 0.3)',
    ],
    [("SIG", -2.54, 0.0), ("VCC", 0.0, 0.0), ("GND", 2.54, 0.0)],
    [("sensor", 0.0, 0.0, 30.0), ("connector", 0.0, 0.0, 26.0)],
)
PRESS_PINS = [
    P_("SIG", "Signal", "sig_out", "Analog signal output (wiki wire: yellow, Signal, output 0.5 V to 4.5 V)."),
    P_("VCC", "VCC", "power", "Power, 5 V DC (wiki wire: red, VCC (5VDC); specification table: input voltage +5 VDC).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki wire: black, GND)."),
]
PRESS_DATA = dict(
    name="DFRobot Gravity analog water pressure sensor (SEN0257)", category="sensor",
    summary="A G1/4 threaded analog pressure sensor for liquid or gas that does not corrode. It covers 0 to 1.6 MPa with a 0.5 to 4.5 V output.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Medium", "Liquid or gas without corrosion (wiki)"],
           ["Wiring", "Gravity 3-pin (Signal, VCC, GND) (wiki)"],
           ["Pressure measurement range", "0 to 1.6 MPa (wiki)"],
           ["Input voltage", "+5 VDC (wiki)"],
           ["Output voltage", "0.5 to 4.5 V (wiki)"],
           ["Measurement accuracy", "0.5 % to 1 % FS (0.5 % at 0 to 55 C) (wiki)"],
           ["Thread", "G1/4 (wiki); adapter G1/2 to G1/4 (wiki)"],
           ["Waterproof level", "IP68 (wiki)"],
           ["Operating temperature", "-20 to 85 C (wiki)"],
           ["Response time", "less than 2.0 ms (wiki)"],
           ["Quiescent current", "2.8 mA (wiki)"],
           ["Normal operating pressure", "2.0 MPa or less (wiki)"],
           ["Damaged pressure", "3.0 MPa or more (wiki)"],
           ["Service life", "10 million times or more (wiki)"]],
    pins=PRESS_PINS,
    parts=[part("sensor", "Pressure sensing element", "The sensing element behind the threaded port. The wiki gives a 0 to 1.6 MPa range and a 0.5 to 4.5 V output."),
           part("thread", "G1/4 thread", "The threaded port that fits the pipe, with a G1/2 to G1/4 adapter (wiki). Drawn as a simple cylinder."),
           part("connector", "Three-wire lead", "Yellow signal, red VCC and black GND wires (wiki pinout).")],
    gotchas=["The wiki's normal operating pressure is 2.0 MPa or less, and the damaged pressure is 3.0 MPa or more. Keep the line below 2.0 MPa.",
             "The wiki gives the supply as +5 VDC, so connect VCC to the Uno's 5 V pin and not to a 3.3 V pin.",
             "The wiki gives a 0.5 to 4.5 V output for 0 to 1.6 MPa. It does not give the formula, so the sketch prints volts and leaves the conversion to you.",
             "The wiki gives IP68 for the housing. The connector end is not described for water exposure."],
    model_notes="Medium, wiring, pressure range, supply, output range, accuracy, thread, rating and temperature figures are from the wiki's specification table and pinout table. The wiki gives no body size, so the body is a placeholder cylinder placed by eye, not to scale. The pins follow the wiki's wire order (Signal, VCC, GND).",
    sources=[S("DFRobot SEN0257 water pressure sensor wiki", WIKI + "sen0257/", "specs (liquid or gas without corrosion, Gravity 3-pin Signal-VCC-GND, 0 to 1.6 MPa, +5 VDC, 0.5 to 4.5 V, 0.5 % to 1 % FS, G1/4, G1/2 to G1/4 adapter, IP68, -20 to 85 C, 2 ms, 2.8 mA, 2.0 MPa, 3.0 MPa, 10 million), pinout (yellow Signal, red VCC, black GND)")],
    code=dict(title="Print the pressure sensor voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
PRESS_SKETCH = """
// Read the SEN0257 analog pressure sensor on A0 and print the volts.
// The wiki gives 0.5 V to 4.5 V for 0 to 1.6 MPa but no formula, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("volts ");
  Serial.println(volts, 3);
  delay(500);
}
"""
emit("dfrobot-water-pressure-sen0257", PRESS_BUILD, PRESS_DATA, "read_pressure", PRESS_SKETCH)

# ---------------------------------------------------------------- 4. SEN0262 4-20 mA to voltage converter (5 pins)
MA_BUILD = board_build(
    "DFRobot Gravity analog current-to-voltage converter, 4-20 mA (SEN0262). Units: mm. Z up, board bottom at z=0.\n"
    "Board 30 x 22 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered order. The\n"
    "120 ohm termination resistor and the converter chip are simple shapes placed by eye.",
    30.0, 22.0,
    [dict(pins=["GND", "VCC", "SIG", "IP", "IM"], x=-5.08, y=-8.5, side=1,
          text={"GND": "GND", "VCC": "VCC", "SIG": "SIG", "IP": "I+", "IM": "I-"})],
    ['kit.box("converter_ic", 5.0, 5.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("termination_res", 4.0, 2.0, 1.0, 6.0, 6.0, BT, P["ceramic"], 0.1)'],
    [("converter", 0.0, 2.0, BT + 1.2), ("loop_terminals", 6.0, 6.0, BT + 1.5)],
)
MA_PINS = [
    P_("GND", "GND", "gnd", "Power ground, 0 V (wiki pin 1)."),
    P_("VCC", "VCC", "power", "Power, 3.3 V to 5.5 V (wiki pin 2; specification table: supply voltage 3.3 to 5.5 V).", accepts=[3.3, 5.5]),
    P_("SIG", "SIGNAL", "sig_out", "Voltage signal output (wiki pin 3). The wiki says it converts 0 to 25 mA linearly to 0 to 3 V."),
    P_("IP", "I+", "lead", "Current input (wiki pin 4). The positive side of the 4-20 mA loop."),
    P_("IM", "I-", "lead", "Current output (wiki pin 5). The return side of the 4-20 mA loop."),
]
MA_DATA = dict(
    name="DFRobot Gravity analog current-to-voltage converter, 4-20 mA (SEN0262)", category="module",
    summary="A 30 x 22 mm converter that turns a 0 to 25 mA current loop into a 0 to 3 V voltage. It lets a 4-20 mA industrial sensor work with an analog input.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply voltage", "3.3 to 5.5 V (wiki)"],
           ["Detection range", "0 to 25 mA DC (wiki)"],
           ["Measurement accuracy", "+/-0.5 % F.S. at 16-bit ADC; +/-2 % F.S. at 10-bit ADC (wiki)"],
           ["Termination resistance", "120 ohm (wiki)"],
           ["Connector type", "PH2.0-3P (wiki)"],
           ["Product size", "30 x 22 mm (wiki)"],
           ["Output", "Linear 0 to 3 V for 0 to 25 mA (wiki)"]],
    pins=MA_PINS,
    parts=[part("converter", "Converter circuit", "The circuit that turns the loop current into a voltage on the SIGNAL pin. The wiki gives a 0 to 25 mA input and a 0 to 3 V output."),
           part("termination_res", "Termination resistor", "The 120 ohm resistor the wiki lists as the termination resistance. Drawn as a simple box."),
           part("loop_terminals", "Loop terminals", "The I+ and I- pins as screw-free terminals. Drawn as a simple block.")],
    gotchas=["The wiki gives 0 to 25 mA as the input range. A 4-20 mA sensor fits inside it, but check the sensor's own rating before you connect it.",
             "The wiki gives a termination resistance of 120 ohm. Check your loop's wiring against the wiki's diagram before you connect a sensor.",
             "The wiki says the output is linear from 0 to 3 V for 0 to 25 mA. The sketch prints volts only, so scale the readings yourself.",
             "The wiki gives a supply of 3.3 to 5.5 V. Power it from a supply that matches the sensor loop's requirements."],
    model_notes="Board size (30 x 22 mm), supply range, input range, accuracy figures, termination resistance, connector and the five pin names and numbers are from the wiki's specification table and pinout table. The output range is from the wiki's page text. The converter, resistor and loop terminals are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0262 4-20 mA converter wiki", WIKI + "sen0262/", "specs (3.3 to 5.5 V, 0 to 25 mA DC, +/-0.5 % F.S. at 16-bit, +/-2 % at 10-bit, 120 ohm, PH2.0-3P, 30 x 22 mm), pinout table (1 GND, 2 VCC, 3 SIGNAL, 4 I+, 5 I-), page text (0 to 25 mA linearly to 0 to 3 V)")],
    code=dict(title="Print the converter voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
MA_SKETCH = """
// Read the SEN0262 4-20 mA converter on A0 and print the volts.
// The wiki says 0 to 25 mA becomes 0 to 3 V, linearly. The sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("volts ");
  Serial.println(volts, 3);
  delay(500);
}
"""
emit("dfrobot-current-to-voltage-4-20ma", MA_BUILD, MA_DATA, "read_converter", MA_SKETCH)

# ---------------------------------------------------------------- 5. SEN0209 piezo film vibration sensor (3 pins)
PIEZO_BUILD = board_build(
    "DFRobot Gravity flexible piezo film vibration sensor (SEN0209). Units: mm. Z up, board bottom at z=0.\n"
    "Converter board 27 x 22 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's numbered\n"
    "order. The piezo film strip is a simple shape placed by eye.",
    27.0, 22.0,
    [dict(pins=["GND", "VCC", "SIG"], x=-2.54, y=-9.5, side=1,
          text={"GND": "GND", "VCC": "VCC", "SIG": "S"})],
    ['kit.box("converter_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("piezo_film", 16.0, 6.0, 0.2, 0.0, 7.0, BT, P["plastic"], 0.0)'],
    [("converter", 0.0, 2.0, BT + 1.2), ("film", 0.0, 7.0, BT + 0.4)],
)
PIEZO_PINS = [
    P_("GND", "GND", "gnd", "Ground (wiki pin 1)."),
    P_("VCC", "VCC", "power", "Power, 5 V (wiki pin 2; specification table: operating voltage 5V).", accepts=[5.0, 5.0]),
    P_("SIG", "Signal", "sig_out", "Signal output (wiki pin 3). Vibration on the film makes this pin change."),
]
PIEZO_DATA = dict(
    name="DFRobot Gravity flexible piezo film vibration sensor (SEN0209)", category="sensor",
    summary="A flexible piezo film strip with a 27 x 22 mm converter board. It detects vibration and gives a signal on a three-pin Gravity lead.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Operating voltage", "5 V (wiki)"],
           ["Interface type", "Gravity PH2.0 3-pin (wiki)"],
           ["Operating temperature", "0 C to 85 C (wiki)"],
           ["Storage temperature", "-40 C to 85 C (wiki)"],
           ["Dimension", "27 x 22 mm (wiki)"],
           ["Weight", "10 g (wiki)"]],
    pins=PIEZO_PINS,
    parts=[part("converter", "Converter board", "The small board that reads the film and gives the signal pin. The wiki gives 27 x 22 mm for the board."),
           part("film", "Flexible piezo film", "The flexible film that bends with vibration and makes a voltage. Drawn as a simple strip; the wiki gives no length.")],
    gotchas=["The wiki gives 5 V as the operating voltage. Use the Uno's 5 V pin.",
             "The wiki gives 0 C to 85 C as the operating range and -40 C to 85 C for storage.",
             "The wiki gives no output level or threshold for the Signal pin, so the sketch prints the raw reading and you choose a trigger level.",
             "The film is flexible, so the wiki's specification does not cover how the film is mounted. Check the mounting before relying on the readings."],
    model_notes="Board size (27 x 22 mm), supply (5 V), interface, temperature ranges, weight and the three pin names and numbers are from the wiki's specification table and pinout table. The converter board and film strip are simple shapes placed by eye; the film has no length on the wiki.",
    sources=[S("DFRobot SEN0209 piezo film vibration sensor wiki", WIKI + "sen0209/", "specs (5 V, Gravity PH2.0 3Pin, 0 to 85 C, -40 to 85 C, 27 x 22 mm, 10 g), pinout table (1 GND, 2 VCC, 3 Signal)")],
    code=dict(title="Print the piezo signal on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
PIEZO_SKETCH = """
// Read the SEN0209 piezo film vibration sensor on A0 and print the raw count.
// The wiki gives no output level or threshold, so the sketch prints the raw value only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(A0));
  delay(50);
}
"""
emit("dfrobot-piezo-film-sen0209", PIEZO_BUILD, PIEZO_DATA, "read_piezo", PIEZO_SKETCH)

# ---------------------------------------------------------------- 6. SEN0137 DHT22 temperature and humidity (3 pins)
DHT_BUILD = board_build(
    "DFRobot Gravity DHT22 temperature and humidity sensor module (SEN0137). Units: mm. Z up, board bottom at z=0.\n"
    "Module 38 x 20 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's numbered order.\n"
    "The sensor body with its grille is a simple shape placed by eye.",
    38.0, 20.0,
    [dict(pins=["SIG", "VCC", "GND"], x=-2.54, y=-8.5, side=1,
          text={"SIG": "S", "VCC": "VCC", "GND": "GND"})],
    ['kit.box("dht_body", 12.0, 12.0, 5.0, 0.0, 2.0, BT, P["white"], 0.4)',
     'kit.box("grille", 10.0, 10.0, 0.4, 0.0, 2.0, BT + 5.0, P["mesh"], 0.0)'],
    [("sensor", 0.0, 2.0, BT + 5.5)],
)
DHT_PINS = [
    P_("SIG", "S", "sig_out", "Signal output (wiki pin 1, 'Output', Signal Output). The wiki gives an output voltage of 0 to 3.3 V."),
    P_("VCC", "VCC", "power", "Power, 5 V (wiki pin 2, Power; specification table: supply voltage 5V).", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 3)."),
]
DHT_DATA = dict(
    name="DFRobot Gravity DHT22 temperature and humidity sensor (SEN0137)", category="sensor",
    summary="A 38 x 20 mm module with a DHT22 sensor. It reads temperature from -40 to 80 C and humidity from 0 to 100 % RH on one signal pin.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Supply voltage", "5 V (wiki)"],
           ["Output voltage", "0 to 3.3 V (wiki)"],
           ["Temperature range", "-40 to 80 C; resolution 0.1 C; error less than +/-0.5 C (wiki)"],
           ["Humidity range", "0 to 100 % RH; resolution 0.1 % RH; error +/-2 % RH (wiki)"],
           ["Size", "38 x 20 mm (wiki)"]],
    pins=DHT_PINS,
    parts=[part("sensor", "DHT22 sensor", "The capacitive humidity and temperature sensor named in the wiki's title. The wiki gives a 0.1 C and 0.1 % RH resolution."),
           part("grille", "Sensor grille", "The open front of the sensor that lets air reach it. Drawn as a simple shape; the wiki gives no drawing of it.")],
    gotchas=["The wiki gives 5 V as the supply and 0 to 3.3 V as the output voltage. The signal is at most 3.3 V, so check the input rating of the pin it goes to.",
             "The wiki gives an error of less than +/-0.5 C for temperature and +/-2 % RH for humidity. These are the wiki's figures, not a calibration.",
             "The sensor needs a pause between readings. The example library enforces that, so do not poll it faster than the library allows.",
             "The wiki's pinout is numbered 1 to 3 as Output, VCC and GND. Check the silkscreen on your module before wiring."],
    model_notes="Module size (38 x 20 mm), supply (5 V), output voltage, temperature and humidity ranges, resolutions and errors, and the three pin names and numbers are from the wiki's specification table and pinout table. The wiki does not name the protocol beyond the DHT22 name; the example uses the DHT sensor library. The body and grille are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0137 DHT22 module wiki", WIKI + "sen0137/", "specs (5 V, 0 to 3.3 V output, -40 to 80 C, 0.1 C, less than +/-0.5 C, 0 to 100 % RH, 0.1 % RH, +/-2 % RH, 38 x 20 mm), pinout table (S Output, VCC, GND)")],
    code=dict(title="Print temperature and humidity", fqbn="arduino:avr:uno", libraries=["DHT sensor library"]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
)
DHT_SKETCH = """
// Read temperature and humidity from the SEN0137 (DHT22) module on D2.
// The DHT sensor library handles the timing of the single-wire signal.
#include <DHT.h>

const int DHT_PIN = 2;
DHT dht(DHT_PIN, DHT22);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  float humidity = dht.readHumidity();
  float tempC = dht.readTemperature();
  if (isnan(humidity) || isnan(tempC)) {
    Serial.println("read failed");
  } else {
    Serial.print("T ");
    Serial.print(tempC, 1);
    Serial.print(" C  RH ");
    Serial.print(humidity, 1);
    Serial.println(" %");
  }
  delay(2000);
}
"""
emit("dfrobot-dht22-sen0137", DHT_BUILD, DHT_DATA, "read_dht22", DHT_SKETCH)

# ---------------------------------------------------------------- 7. DFR0552 I2C 12-bit DAC (6 pins)
DAC_BUILD = board_build(
    "DFRobot Gravity I2C 12-bit DAC module (DFR0552). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 27 x 22 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's list order. The DAC\n"
    "chip and the address switch are simple shapes placed by eye.",
    27.0, 22.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA", "ADDR", "VOUT"], x=-6.35, y=-8.5, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D", "ADDR": "ADDR", "VOUT": "VOUT"})],
    ['kit.box("dac_chip", 4.0, 4.0, 1.0, -3.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("addr_switch", 3.0, 2.0, 1.0, 5.0, 4.0, BT, P["plastic"], 0.1)'],
    [("dac", -3.0, 2.0, BT + 1.1), ("addr", 5.0, 4.0, BT + 1.3)],
)
DAC_PINS = [
    P_("VCC", "+", "power", "Power VCC, 3.3 V to 5.0 V (wiki pinout table: Power VCC(3.3~5.0V)).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Power ground, 0 V (wiki pinout table: Power GND)."),
    P_("SCL", "C", "io", "I2C clock signal (wiki pinout table: I2C Clock Signal). The wiki says the logic level is 0 to 3.3 V on the Gravity I2C interface."),
    P_("SDA", "D", "io", "I2C data signal (wiki pinout table: I2C Data Signal)."),
    P_("ADDR", "ADDR", "ctl", "I2C address selection switch. The wiki gives the two addresses as 0x60 and 0x61."),
    P_("VOUT", "VOUT", "analog", "DAC analog voltage output, from 0 to VCC (wiki pinout table: DAC analog voltage output (0~VCC))."),
]
DAC_DATA = dict(
    name="DFRobot Gravity I2C 12-bit DAC module (DFR0552)", category="module",
    summary="A 27 x 22 mm 12-bit DAC on an I2C bus. It sets an analog output voltage from 0 to VCC from a number the Uno sends.",
    interfaces=["I2C", "Analog"], camera=CAM,
    specs=[["Input voltage (VCC)", "3.3 V to 5.0 V (wiki)"],
           ["Output voltage", "0 to VCC (wiki)"],
           ["Resolution", "12-bit (wiki)"],
           ["Working current", "less than 0.2 mA (wiki)"],
           ["Interface", "Gravity I2C, logic level 0 to 3.3 V (wiki)"],
           ["Dimension", "27.0 mm x 22.0 mm (wiki)"],
           ["I2C address", "0x60 or 0x61, set by the switch (wiki)"]],
    pins=DAC_PINS,
    parts=[part("dac", "12-bit DAC chip", "The digital-to-analog converter that drives VOUT. The wiki gives 12-bit resolution and an output from 0 to VCC."),
           part("addr", "Address switch", "The switch that chooses 0x60 or 0x61 for the I2C address (wiki).")],
    gotchas=["The wiki gives 0x60 or 0x61 as the two addresses, set by the ADDR switch. Check the switch setting before you scan.",
             "The wiki gives the I2C logic level as 0 to 3.3 V. Use a level shifter if your board runs its I2C lines at 5 V.",
             "The wiki gives 0 to VCC for VOUT, so the output moves with the supply. A 5 V supply gives up to 5 V.",
             "The wiki gives no sketch for writing values. The example only scans the bus to confirm the module answers."],
    model_notes="Board size (27 x 22 mm), supply, output range, resolution, current, logic level, the two addresses and the six pin names and order are from the wiki's specification table and pinout table. The wiki's I2C logic level is 0 to 3.3 V, and it is shown as written. The DAC chip and the address switch are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0552 I2C DAC module wiki", WIKI + "dfr0552/", "specs (3.3 to 5.0 V, 0 to VCC, 12-bit, less than 0.2 mA, Gravity I2C 0 to 3.3 V, 27.0 x 22.0 mm), pinout table (+ VCC, - GND, C SCL, D SDA, ADDR, VOUT), addresses 0x60 and 0x61 (wiki)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-dac-i2c-dfr0552", DAC_BUILD, DAC_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 8. DFR0563 I2C battery fuel gauge (6 pins)
FUEL_BUILD = board_build(
    "DFRobot Gravity I2C 3.7 V lithium battery fuel gauge (DFR0563). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 22 x 30 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's list order. The fuel\n"
    "gauge chip and the battery connector are simple shapes placed by eye.",
    22.0, 30.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA", "ALR", "BATIN"], x=-6.35, y=-13.5, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "C", "SDA": "D", "ALR": "ALR", "BATIN": "BAT IN"})],
    ['kit.box("gauge_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)',
     'kit.box("battery_pad", 8.0, 4.0, 1.0, 0.0, 10.0, BT, P["tin"], 0.1)'],
    [("gauge", 0.0, 4.0, BT + 1.1), ("battery", 0.0, 10.0, BT + 1.1)],
)
FUEL_PINS = [
    P_("VCC", "+", "power", "Power VCC, 3.3 V to 6.0 V (wiki pinout table: Power VCC(3.3~6.0V)).", accepts=[3.3, 6.0]),
    P_("GND", "-", "gnd", "Power ground (wiki pinout table: Power GND)."),
    P_("SCL", "C", "io", "I2C clock signal (wiki pinout table: I2C Clock Signal)."),
    P_("SDA", "D", "io", "I2C data signal (wiki pinout table: I2C Data Signal)."),
    P_("ALR", "ALR", "sig_out", "Low battery power alert interrupt, active low (wiki pinout table: ALRT*)."),
    P_("BATIN", "BAT IN", "power", "Battery input, 2.5 V to 4.2 V for a 3.7 V lithium battery (wiki: battery input voltage 2.5V~4.2V).", accepts=[2.5, 4.2]),
]
FUEL_DATA = dict(
    name="DFRobot Gravity I2C 3.7 V lithium battery fuel gauge (DFR0563)", category="module",
    summary="A 22 x 30 mm fuel gauge for a 3.7 V lithium battery on an I2C bus. It reports the battery's charge and raises a low-battery alert.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Input voltage (VCC)", "3.3 V to 6.0 V (wiki)"],
           ["Battery input voltage (BAT IN)", "2.5 V to 4.2 V (wiki)"],
           ["Battery type", "3.7 V lithium-polymer or lithium-ion (wiki)"],
           ["Operating current", "50 uA (wiki)"],
           ["Interface", "Gravity I2C, logic level 0 to 3.3 V (wiki)"],
           ["Dimension", "22.0 mm x 30.0 mm (wiki)"]],
    pins=FUEL_PINS,
    parts=[part("gauge", "Fuel gauge chip", "The chip that measures the battery's charge over I2C. The wiki names no chip on this page; the module title names the fuel gauge."),
           part("battery", "Battery connection pad", "The pad the 3.7 V battery connects to. Drawn as a simple pad; the wiki gives no pad layout.")],
    gotchas=["The wiki gives 2.5 V to 4.2 V for the battery input. Keep the battery within that range, and do not connect a 5 V supply to BAT IN.",
             "The wiki says the REV BAT light shows a reversed battery. Check the polarity before you connect the battery.",
             "The wiki's logic level for I2C is 0 to 3.3 V. Use a level shifter on a 5 V I2C bus if the module does not accept 5 V on its data lines.",
             "The wiki gives 50 uA for the operating current, so the gauge itself draws little from the battery."],
    model_notes="Board size (22.0 x 30.0 mm), supply and battery ranges, operating current, interface logic level and the six pin names and order are from the wiki's specification table and pinout table. The ALR pin is named ALRT* in the wiki and is active low. The gauge chip and battery pad are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0563 battery fuel gauge wiki", WIKI + "dfr0563/", "specs (3.3 to 6.0 V, BAT IN 2.5 to 4.2 V, 3.7 V Li-polymer/Li-ion, 50 uA, Gravity I2C 0 to 3.3 V, 22.0 x 30.0 mm), pinout table (+ VCC, - GND, C SCL, D SDA, ALR ALRT* active low, BAT IN)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-fuel-gauge-i2c", FUEL_BUILD, FUEL_DATA, "scan_i2c", I2C_SCAN)

# ---------------------------------------------------------------- 9. DFR0075 analog ADKeyboard (3 pins)
KEY_BUILD = board_build(
    "DFRobot Gravity analog ADKeyboard module V2 (DFR0075). Units: mm. Z up, board bottom at z=0, keys up.\n"
    "Module 40 x 33 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's order (S, VCC, GND).\n"
    "The key switches and their resistor network are simple shapes placed by eye.",
    40.0, 33.0,
    [dict(pins=["SIG", "VCC", "GND"], x=-2.54, y=-14.5, side=1,
          text={"SIG": "S", "VCC": "VCC", "GND": "GND"})],
    ['kit.box("key_ic", 6.0, 6.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.box("key_pad", 30.0, 14.0, 1.0, 0.0, 9.0, BT, P["plastic"], 0.2)'],
    [("keys", 0.0, 9.0, BT + 1.2)],
)
KEY_PINS = [
    P_("SIG", "S", "analog", "Signal output (wiki pin table: S, Signal Output). The voltage depends on which key is pressed."),
    P_("VCC", "VCC", "power", "Power (wiki pin table: VCC, Power). Specification table: supply voltage 5V.", accepts=[5.0, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin table: GND)."),
]
KEY_DATA = dict(
    name="DFRobot Gravity analog ADKeyboard module V2 (DFR0075)", category="module",
    summary="A 40 x 33 mm analog keypad. Each key gives its own voltage on one signal pin, so one analog input reads several keys.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply voltage", "5 V (wiki)"],
           ["Interface", "Analog (wiki)"],
           ["Size", "40 x 33 mm (wiki)"],
           ["Pinout", "S (signal output), VCC (power), GND (wiki)"]],
    pins=KEY_PINS,
    parts=[part("keys", "Key switches", "The keys on the pad. Each one switches in its own resistor value so that the signal voltage tells them apart. The wiki gives no key table, so the sketch prints raw counts."),],
    gotchas=["The wiki gives no key-to-voltage table. Press each key and record the raw count before you write the key test.",
             "The wiki gives 5 V as the supply. The signal pin is analog, so read it with analogRead on an A pin.",
             "Two keys pressed together give an unpredictable reading in most resistor-ladder keypads. The wiki does not say how this module handles that.",
             "The wiki's pinout lists S, VCC and GND. The silkscreen on your module may name them differently."],
    model_notes="Module size (40 x 33 mm), supply (5 V), interface, and the three pin names and order are from the wiki's specification table and pinout table. The wiki gives no key table or resistor values, so the sketch reports raw counts only. The keys and pad are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0075 ADKeyboard wiki", WIKI + "dfr0075/", "specs (5 V, analog, 40 x 33 mm), pinout table (S Signal Output, VCC Power, GND)")],
    code=dict(title="Print the raw key count on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
KEY_SKETCH = """
// Read the DFR0075 analog keypad on A0 and print the raw count when it changes.
// The wiki gives no key table, so press each key and note its count for your own table.
int lastRaw = -1;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  if (abs(raw - lastRaw) > 5) {
    Serial.print("raw ");
    Serial.println(raw);
    lastRaw = raw;
  }
  delay(50);
}
"""
emit("dfrobot-adkeyboard-dfr0075", KEY_BUILD, KEY_DATA, "read_keys", KEY_SKETCH)

# ---------------------------------------------------------------- 10. SEN0287 analog AC current sensor (3 pins + plug)
AC_BUILD = board_build(
    "DFRobot Gravity analog AC current signal converter (SEN0287). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 32 x 27 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's numbered order.\n"
    "The 3.5 mm input jack that takes the transformer probe is a simple shape placed by eye.",
    32.0, 27.0,
    [dict(pins=["GND", "VCC", "SIG"], x=-2.54, y=-11.5, side=1,
          text={"GND": "-", "VCC": "+", "SIG": "A"})],
    ['kit.box("convert_ic", 5.0, 5.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)',
     'kit.cyl("probe_jack", 2.0, 5.0, 9.0, 6.0, BT, P["steel"], 24)'],
    [("converter", 0.0, 2.0, BT + 1.2), ("probe_jack", 9.0, 6.0, BT + 2.5)],
)
AC_PINS = [
    P_("GND", "-", "gnd", "Ground (wiki pin 1, '-', GND)."),
    P_("VCC", "+", "power", "Power input, 3.3 V to 5.5 V (wiki pin 2, '+', Power Input (3.3V-5.5V)).", accepts=[3.3, 5.5]),
    P_("SIG", "A", "analog", "Analog signal output, 0.2 V to 2.8 V DC (wiki pin 3, 'A', Signal Output (0.2-2.8VDC))."),
]
AC_DATA = dict(
    name="DFRobot Gravity analog AC current signal converter, 5 A (SEN0287)", category="sensor",
    summary="A 32 x 27 mm converter that reads the output of an open-type AC current transformer probe. It gives a 0.2 to 2.8 V analog signal.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Input voltage (VCC)", "3.3 V to 5.5 V (wiki)"],
           ["Interface", "Gravity analog, output 0.2 to 2.8 V DC (wiki)"],
           ["AC voltage input range", "0 to 1 V AC RMS (wiki)"],
           ["Relative error", "+/-4 % (wiki)"],
           ["Dimension", "32 x 27 mm (wiki)"],
           ["Weight", "5 g (wiki)"],
           ["Probe", "Open-type AC transformer probe; 0 to 5 A for SEN0287 (wiki)"]],
    pins=AC_PINS,
    parts=[part("converter", "Signal conversion circuit", "The circuit that turns the probe's 0 to 1 V AC RMS input into the analog output. The wiki gives the input range and the relative error."),
           part("probe_jack", "3.5 mm probe jack", "The 3.5 mm three-pole jack the transformer probe plugs into (wiki: the 4th entry in the pinout table). It is not a header pin, so it is drawn but not listed as one.")],
    gotchas=["The wiki's AC input range is 0 to 1 V AC RMS. The probe sets the current range; this board does not, so pair it with the probe the wiki describes.",
             "The wiki gives 0.2 to 2.8 V for the analog output. Scale the reading with the probe's range, not the full 0 to VCC range.",
             "The wiki's pinout has a 3.5 mm jack as its fourth entry, which is not a header pin. Do not wire it to the Uno's header.",
             "The wiki gives the converter's relative error as +/-4 %. Do not trust it for billing or safety decisions."],
    model_notes="Board size (32 x 27 mm), supply range, analog output range, AC input range, relative error, weight and the three pin names and order are from the wiki's specification table and pinout table. The 3.5 mm jack is the fourth item in the wiki's table and is drawn as a jack, not a pin. The converter and jack are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0287 AC current converter wiki", WIKI + "sen0287/", "specs (3.3 to 5.5 V, 0.2 to 2.8 V DC, 0 to 1 V AC RMS, +/-4 %, 32 x 27 mm, 5 g, 0 to 5 A probe), pinout table (1 -, 2 +, 3 A, 4 3.5 mm plug)")],
    code=dict(title="Print the AC converter voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "A0")],
)
AC_SKETCH = """
// Read the SEN0287 AC current converter on A0 and print the volts.
// The wiki gives 0.2 V to 2.8 V for the output and no formula to amps, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("volts ");
  Serial.println(volts, 3);
  delay(500);
}
"""
emit("dfrobot-ac-current-sen0287", AC_BUILD, AC_DATA, "read_ac", AC_SKETCH)
