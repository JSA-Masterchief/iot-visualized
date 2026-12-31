"""Batch: DFRobot Gravity and Fermion modules, part 14 (round 15, group dfrobot5).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table, or the labels read from the wiki's pinout image where the table has none. Where the wiki
gives no board size the model uses a PLACEHOLDER outline and says so in model_notes. Headers, chips and fittings are
simple shapes placed by eye.

    python tools/gen/batch_dfrobot_14.py      (from the repo root; writes components/<id>/)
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

# ---------------------------------------------------------------- 41. SEN0213 analog heart-rate monitor (Gravity)
HR_BUILD = board_build(
    "DFRobot Gravity analog heart rate monitor sensor (SEN0213). Units: mm. Z up, board bottom at z=0.\n"
    "Board 35 x 22 mm from the wiki's specification table. The three-pin Gravity header is on the -Y edge in the wiki's\n"
    "pinout-image order: GND, VCC, Analog out. The 3.5 mm biomedical jack is a fitting on the left edge, placed by eye.",
    35.0, 22.0,
    [R(["GND", "VCC", "AOUT"], -8.5, text={"GND": "GND", "VCC": "VCC", "AOUT": "A"})],
    ['kit.box("ppg_ic", 5.0, 5.0, 1.2, 0.0, 1.0, BT, P["ic"], 0.1)',
     'kit.box("jack_3p5", 6.0, 6.0, 5.0, -13.0, 0.0, BT, P["steel"], 0.3)'],
    [("ppg_chip", 0.0, 1.0, BT + 1.2), ("jack_3p5", -13.0, 0.0, BT + 5.0)],
)
HR_PINS = [
    P_("GND", "GND", "gnd", "Ground (wiki pinout image label: GND)."),
    P_("VCC", "VCC", "power", "Input voltage 3.3 - 6V, 5V recommended (wiki specification table).", accepts=[3.3, 6.0]),
    P_("AOUT", "Analog Out", "analog", "Analog output, 0 - 3.3V (wiki specification table: Output Voltage 0 - 3.3V)."),
]
HR_DATA = dict(
    name="DFRobot Gravity analog heart rate monitor sensor (SEN0213)", category="sensor",
    summary="A 35 x 22 mm analog heart-rate front end on a Gravity board. It takes a biomedical pad through a 3.5 mm jack and gives a 0 to 3.3 V analog signal for the Uno to read.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Input voltage", "3.3 - 6V (5V recommended) (wiki)"],
           ["Output voltage", "0 - 3.3V (wiki)"],
           ["Operating current", "<10mA (wiki)"],
           ["Dimension", "35 x 22(mm), 1.378 x 0.866(in) (wiki)"]],
    pins=HR_PINS,
    parts=[part("ppg_chip", "Amplifier chip", "The analog front end that amplifies the pad signal and sets the 0 to 3.3 V output."),
           part("jack_3p5", "3.5 mm jack", "The jack the biomedical pad plugs into (wiki pinout: 3.5mm Jack for Biomedical Pad Connection).")],
    gotchas=["The wiki gives a 0 to 3.3 V output on a supply of 3.3 V to 6 V. The Uno's 5 V pin is in range, and the output stays below the Uno's 5 V reading range.",
             "The sensor reads a pad's voltage, not a pulse rate. Count the peaks in the analog signal over time; the wiki's text does not give a BPM formula.",
             "The wiki gives the output as analog only. Do not connect the jack's pad to mains or to any other source."],
    model_notes="Board size (35 x 22 mm), supply, output, current and the three pin names and order (GND, VCC, Analog Out) are from the wiki's specification table and pinout image. The amplifier chip and 3.5 mm jack are shapes placed by eye.",
    sources=[S("DFRobot SEN0213 analog heart rate monitor wiki", WIKI + "sen0213/", "specs (3.3 - 6V (5V recommended), 0 - 3.3V, <10mA, 35 x 22(mm)), pinout image (GND, VCC, Anglog Out, 3.5mm jack)")],
    code=dict(title="Read the heart-rate output on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("AOUT", "A0")],
)
HR_SKETCH = """
// Read the SEN0213 analog output on A0 and print the voltage. The wiki gives 0 to 3.3 V on this output.
// Counting the peaks over time gives a rate; the wiki gives no formula, so this sketch prints the raw voltage.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.println(volts, 3);
  delay(20);
}
"""
emit("dfrobot-heart-rate-sen0213", HR_BUILD, HR_DATA, "read_heart_rate", HR_SKETCH)

# ---------------------------------------------------------------- 42. DFR0061 analog joystick module (three Gravity connectors)
JOY_BUILD = board_build(
    "DFRobot Gravity analog joystick module (DFR0061). Units: mm. Z up, board bottom at z=0.\n"
    "Module 39 x 35 mm from the wiki's specification table (its height is 30 mm). Three three-pin connectors, left to right\n"
    "on the -Y edge in the wiki's pinout-image order: X (S, GND, VCC), Y (S, GND, VCC), Z (DATA, VCC, GND). The stick is a\n"
    "cylinder placed by eye.",
    39.0, 35.0,
    [R(["X_S", "X_GND", "X_VCC"], -15.0, x=-14.54, text={"X_S": "S", "X_GND": "GND", "X_VCC": "VCC"}),
     R(["Y_S", "Y_GND", "Y_VCC"], -15.0, x=-2.54, text={"Y_S": "S", "Y_GND": "GND", "Y_VCC": "VCC"}),
     R(["Z_DATA", "Z_VCC", "Z_GND"], -15.0, x=9.46, text={"Z_DATA": "DATA", "Z_VCC": "VCC", "Z_GND": "GND"})],
    ['kit.cyl("stick_base", 9.0, 2.0, 0.0, 0.0, BT, P["plastic"], 36)',
     'kit.cyl("stick", 3.0, 14.0, 0.0, 0.0, BT + 2.0, P["plastic"], 24)'],
    [("stick", 0.0, 0.0, BT + 16.0), ("stick_base", 0.0, 0.0, BT + 2.0)],
)
JOY_PINS = [
    P_("X_S", "S (X)", "analog", "X axis analog output (wiki pin table: S - Analog OUT on Pin X; pinout image: S)."),
    P_("X_GND", "GND (X)", "gnd", "Ground for the X connector (wiki pinout image)."),
    P_("X_VCC", "VCC (X)", "power", "Supply for the X connector, 3.3V to 5V (wiki specification table: Supply Voltage 3.3V to 5V).", accepts=[3.3, 5.0]),
    P_("Y_S", "S (Y)", "analog", "Y axis analog output (wiki pin table: S - Analog OUT on Pin Y; pinout image: S)."),
    P_("Y_GND", "GND (Y)", "gnd", "Ground for the Y connector (wiki pinout image)."),
    P_("Y_VCC", "VCC (Y)", "power", "Supply for the Y connector, 3.3V to 5V (wiki specification table).", accepts=[3.3, 5.0]),
    P_("Z_DATA", "DATA (Z)", "sig_out", "Digital output of the press switch (wiki pin table: D - Digital OUT on Pin Z; the pinout image labels it DATA)."),
    P_("Z_VCC", "VCC (Z)", "power", "Supply for the Z connector, 3.3V to 5V (wiki specification table).", accepts=[3.3, 5.0]),
    P_("Z_GND", "GND (Z)", "gnd", "Ground for the Z connector (wiki pinout image)."),
]
JOY_DATA = dict(
    name="DFRobot Gravity analog joystick module (DFR0061)", category="sensor",
    summary="A 39 x 35 mm joystick with two analog axes (X and Y) and a press switch (Z). It runs from 3.3 V to 5 V and has three Gravity connectors, one per axis plus the switch.",
    interfaces=["Analog", "Digital"], camera=CAM,
    specs=[["Supply voltage", "3.3V to 5V (wiki)"],
           ["Interface", "Analog x2, Digital x1 (wiki)"],
           ["Size", "39 x 35 x 30mm (wiki)"],
           ["Weight", "15g (wiki)"]],
    pins=JOY_PINS,
    parts=[part("stick", "Joystick stick", "The thumb stick. Moving it changes the X and Y analog voltages; pressing it closes the Z switch."),
           part("stick_base", "Joystick base", "The round base the stick pivots in.")],
    gotchas=["The wiki labels the press switch Z as a digital output. Read it with digitalRead, and expect the pin to change only on a press.",
             "X and Y are analog outputs. Read them with analogRead on the Uno's A0 and A1 pins, not digitalRead.",
             "The wiki's pin table lists only the S (signal) pins. The GND and VCC pins for each connector come from the pinout image, so check them against your board's labels."],
    model_notes="Supply, interface, size (39 x 35 x 30 mm) and weight are from the wiki's specification table. The nine pins are the three connectors in the wiki's pinout image (X: S, GND, VCC; Y: S, GND, VCC; Z: DATA, VCC, GND). The stick and base are shapes placed by eye, and the outline is the module's 39 x 35 mm footprint.",
    sources=[S("DFRobot DFR0061 analog joystick module wiki", WIKI + "dfr0061/", "specs (3.3V to 5V, Analog x2, Digital x1, 39 x 35 x 30mm, 15g), pin table (Pin X S - Analog OUT, Pin Y S - Analog OUT, Pin Z D - Digital OUT), pinout image (X: S, GND, VCC; Y: S, GND, VCC; Z: DATA, VCC, GND)")],
    code=dict(title="Print joystick X, Y and press", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("X_VCC", "5V"), U("X_GND", "GND_1"), U("X_S", "A0"), U("Y_VCC", "5V"), U("Y_GND", "GND_2"), U("Y_S", "A1"), U("Z_VCC", "5V"), U("Z_GND", "GND_3"), U("Z_DATA", "D2")],
)
JOY_SKETCH = """
// Print the DFR0061 joystick: X on A0, Y on A1 (analog) and the press switch on D2 (digital).
const int X_PIN = A0;
const int Y_PIN = A1;
const int Z_PIN = 2;

void setup() {
  pinMode(Z_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int x = analogRead(X_PIN);
  int y = analogRead(Y_PIN);
  int pressed = digitalRead(Z_PIN);
  Serial.print("x ");
  Serial.print(x);
  Serial.print(" y ");
  Serial.print(y);
  Serial.print(" z ");
  Serial.println(pressed);
  delay(100);
}
"""
emit("dfrobot-joystick-dfr0061", JOY_BUILD, JOY_DATA, "read_joystick", JOY_SKETCH)

# ---------------------------------------------------------------- 43-44. DFR0785 and DFR0789 Gravity LED button and switch
def led_board(doc):
    return board_build(
        doc, 27.0, 26.5,
        [R(["D", "VCC", "GND"], -10.5, text={"D": "D", "VCC": "+", "GND": "-"})],
        ['kit.cyl("cap", 9.0, 2.0, 0.0, 3.0, BT, P["red"], 32)',
         'kit.box("driver_ic", 4.0, 4.0, 1.0, 0.0, -6.0, BT, P["ic"], 0.1)'],
        [("cap_button", 0.0, 3.0, BT + 2.0), ("driver_ic", 0.0, -6.0, BT + 1.0)],
    )


LED_PINS = [
    P_("D", "D", "io", "Control port (wiki silkscreen table: D, Control port). The wiki gives the output as digital."),
    P_("VCC", "+", "power", "VCC, 3.3V to 5V (wiki specification table: Operating Voltage +3.3-5V; 3.3V recommended).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "GND (wiki silkscreen table: -, GND)."),
]
LED_SKETCH = """
// Read the Gravity digital output on D2. The wiki says the output is digital; it does not say which level
// is pressed or switched on, so check it on your board before you trust the reading.
const int DO_PIN = 2;

void setup() {
  pinMode(DO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(DO_PIN) == HIGH ? "high" : "low");
  delay(200);
}
"""

BTN_BUILD = led_board("DFRobot Gravity LED button, five-pack unit (DFR0785). Units: mm. Z up, board bottom at z=0.\n"
                      "Board 27 x 26.5 mm from the wiki. Three pins on the -Y edge in the wiki's silk-screen order: D (control port),\n"
                      "+ (VCC), - (GND). The LED button cap and driver chip are shapes placed by eye.")
BTN_DATA = dict(
    name="DFRobot Gravity LED button (DFR0785)", category="sensor",
    summary="A 27 x 26.5 mm push button with an LED in its cap, on a three-pin Gravity connector. The wiki sells it in packs of five, and the colour is chosen per pack.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "+3.3-5V (3.3V is recommended) (wiki)"],
           ["Output", "digital (wiki)"],
           ["Connector", "PH2.0-3P (wiki)"],
           ["Dimension", "27x26.5mm (wiki)"],
           ["LED colours available", "red, yellow, green, blue, white (wiki)"]],
    pins=LED_PINS,
    parts=[part("cap_button", "LED button cap", "The push cap with its LED. The wiki gives five colours: red, yellow, green, blue and white."),
           part("driver_ic", "Driver chip", "The chip that drives the cap LED and reads the switch.")],
    gotchas=["The wiki recommends 3.3 V for this button. Use the 3V3 pin on the Uno, or check the module's current draw on 5 V.",
             "The wiki says the output is digital but does not say which level is the pressed state. Test it once before you rely on it.",
             "The wiki sells this button in packs of five in one colour per pack. Check the colour you received."],
    model_notes="Board size (27 x 26.5 mm), supply, output, connector, colours and the three pin names are from the wiki's specification table and silkscreen table. The button cap and driver chip are shapes placed by eye.",
    sources=[S("DFRobot DFR0785 Gravity LED button wiki", WIKI + "dfr0785/", "specs (+3.3-5V (3.3V is recommended), digital, PH2.0-3P, 27x26.5mm, red, yellow, green, blue, white), silkscreen table (D Control port, + VCC, - GND)")],
    code=dict(title="Read the LED button output", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "D2")],
)
emit("dfrobot-led-button-dfr0785", BTN_BUILD, BTN_DATA, "read_led_button", LED_SKETCH)

SW_BUILD = led_board("DFRobot Gravity LED switch, five-pack unit (DFR0789). Units: mm. Z up, board bottom at z=0.\n"
                     "Board 27 x 26.5 mm from the wiki. Three pins on the -Y edge in the wiki's silk-screen order: D (control port),\n"
                     "+ (VCC), - (GND). The LED switch cap and driver chip are shapes placed by eye.")
SW_DATA = dict(
    name="DFRobot Gravity LED switch (DFR0789)", category="sensor",
    summary="A 27 x 26.5 mm latching switch with an LED in its cap, on a three-pin Gravity connector. It shares the LED button's board, and the wiki sells it in packs of five.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Operating voltage", "+3.3-5V (3.3V is recommended) (wiki)"],
           ["Output", "digital (wiki)"],
           ["Connector", "PH2.0-3P (wiki)"],
           ["Dimension", "27x26.5mm (wiki)"],
           ["Colours available", "red, yellow, green, blue, white (wiki)"]],
    pins=LED_PINS,
    parts=[part("cap_button", "LED switch cap", "The latching cap with its LED. The wiki gives five colours: red, yellow, green, blue and white."),
           part("driver_ic", "Driver chip", "The chip that drives the cap LED and holds the switch state.")],
    gotchas=["The wiki recommends 3.3 V for this switch. Use the 3V3 pin on the Uno, or check the module's current draw on 5 V.",
             "The wiki says the output is digital but does not say which level means switched on. Test it once before you rely on it.",
             "The wiki sells this switch in packs of five in one colour per pack. Check the colour you received."],
    model_notes="Board size (27 x 26.5 mm), supply, output, connector, colours and the three pin names are from the wiki's specification table and silkscreen table. The switch cap and driver chip are shapes placed by eye.",
    sources=[S("DFRobot DFR0789 Gravity LED switch wiki", WIKI + "dfr0789/", "specs (+3.3-5V (3.3V is recommended), digital, PH2.0-3P, 27x26.5mm, red, yellow, green, blue, white), silkscreen table (D Control port, + VCC, - GND)")],
    code=dict(title="Read the LED switch output", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("D", "D2")],
)
emit("dfrobot-led-switch-dfr0789", SW_BUILD, SW_DATA, "read_led_switch", LED_SKETCH)

# ---------------------------------------------------------------- 45. DFR0745 Fermion voice recorder (UART)
VR_BUILD = board_build(
    "DFRobot Fermion voice recorder module (DFR0745). Units: mm. Z up, board bottom at z=0.\n"
    "Board 26 x 30 mm from the wiki. The eight-pin header is on the -Y edge in the wiki's numbered order: 1 VIN (+), 2 GND (-),\n"
    "3 RX, 4 TX, 5 SPK+, 6 SPK-, 7 PLAY, 8 REC. The microphone, speaker and buttons are shapes placed by eye.",
    26.0, 30.0,
    [R(["VIN", "GND", "RX", "TX", "SPKP", "SPKN", "PLAY", "REC"], -11.0,
       text={"VIN": "+", "GND": "-", "RX": "RX", "TX": "TX", "SPKP": "SPK+", "SPKN": "SPK-", "PLAY": "PLAY", "REC": "REC"})],
    ['kit.cyl("microphone", 2.5, 2.0, -5.0, 3.0, BT, P["steel"], 20)',
     'kit.box("flash_ic", 5.0, 5.0, 1.2, 4.0, 3.0, BT, P["ic"], 0.1)',
     'kit.cyl("speaker_pad", 2.5, 0.8, 0.0, -6.0, BT, P["steel"], 20)'],
    [("microphone", -5.0, 3.0, BT + 2.0), ("flash_ic", 4.0, 3.0, BT + 1.2), ("speaker_pad", 0.0, -6.0, BT + 0.8)],
)
VR_PINS = [
    P_("VIN", "+", "power", "Positive supply (wiki table: VIN, +). Operating voltage 3.3~5V (wiki specification table).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Negative supply (wiki table: GND, -)."),
    P_("RX", "RX", "uart", "UART receive into the module (wiki table: RX, UART Receive). Connect to the Uno's TX side."),
    P_("TX", "TX", "uart", "UART transmit out of the module (wiki table: TX, UART Transmit). Connect to the Uno's RX side."),
    P_("SPKP", "SPK+", "analog", "Speaker output + (wiki table: SPK+, Speaker Output +)."),
    P_("SPKN", "SPK-", "analog", "Speaker output - (wiki table: SPK-, Speaker Output -)."),
    P_("PLAY", "PLAY", "io", "Function button PLAY (wiki table: PLAY, Function Button)."),
    P_("REC", "REC", "io", "Function button REC (wiki table: REC, Function Button)."),
]
VR_DATA = dict(
    name="DFRobot Fermion voice recorder module (DFR0745)", category="module",
    summary="A 26 x 30 mm UART voice recorder with 16 MB of storage. It records and plays clips from its own buttons, and it can be driven from a serial command over UART.",
    interfaces=["UART", "Audio"], camera=CAM,
    specs=[["Operating voltage", "3.3~5V (wiki)"],
           ["Operating current", ">10mA (wiki)"],
           ["Storage", "16MB (wiki)"],
           ["Sampling rate", "48kbs (wiki)"],
           ["Communication", "UART (wiki)"],
           ["Dimension", "26x30mm/1.02x1.18 in (wiki)"]],
    pins=VR_PINS,
    parts=[part("microphone", "Microphone", "The microphone for recording. The wiki says to aim it at the mouth when speaking."),
           part("flash_ic", "Flash storage and codec chip", "The chip that stores the clips in 16 MB of flash and encodes or decodes them."),
           part("speaker_pad", "Speaker pad", "The pads the speaker connects to through SPK+ and SPK-.")],
    gotchas=["The wiki's table lists RX and TX as the module's own pins. Connect the module's RX to the Uno's TX side and its TX to the Uno's RX side.",
             "The wiki gives a sampling rate of 48kbs. Check the unit in the wiki's tutorial before you set a baud rate or a recording format.",
             "The speaker pins are a direct output. Use a small speaker only, and check the module's current with the speaker in place."],
    model_notes="Board size (26 x 30 mm), voltage, current, storage, sampling rate, interface and the eight pin names and numbers are from the wiki's specification table and pinout table. The sketch relays bytes between the Serial Monitor and the module, because the wiki's page gives no command set or baud rate. The microphone, chip and pads are shapes placed by eye.",
    sources=[S("DFRobot DFR0745 Fermion voice recorder wiki", WIKI + "dfr0745/", "specs (3.3~5V, >10mA, 16MB, 48kbs, UART, 26x30mm), pinout table (1 VIN +, 2 GND -, 3 RX, 4 TX, 5 SPK+, 6 SPK-, 7 PLAY, 8 REC)")],
    code=dict(title="Relay bytes to the recorder", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VIN", "5V"), U("GND", "GND_1"), U("RX", "D3"), U("TX", "D2")],
)
VR_SKETCH = """
// Relay bytes between the Serial Monitor and the DFR0745 recorder on a software serial port.
// The module's TX goes to D2 (software RX) and its RX comes from D3 (software TX).
// The wiki's page gives no command set or baud rate, so 9600 is a starting guess: check the tutorial and change it below.
#include <SoftwareSerial.h>

SoftwareSerial recorder(2, 3);   // RX on D2 (module TX), TX on D3 (module RX)

void setup() {
  Serial.begin(9600);
  recorder.begin(9600);
}

void loop() {
  while (Serial.available()) {
    recorder.write(Serial.read());
  }
  while (recorder.available()) {
    Serial.write(recorder.read());
  }
}
"""
emit("dfrobot-voice-recorder-dfr0745", VR_BUILD, VR_DATA, "relay_recorder", VR_SKETCH)

# ---------------------------------------------------------------- 46. SEN0359 capacitive fingerprint sensor (adapter board)
FP_BUILD = board_build(
    "DFRobot Gravity capacitive fingerprint sensor (SEN0359). Units: mm. Z up, board bottom at z=0.\n"
    "Adapter board 22.5 x 32 mm from the wiki's specification table. Six pins on the -Y edge in the wiki's numbered order:\n"
    "1 VCC (+), 2 GND, 3 SCL, 4 SDA, 5 IRQ, 6 LED. The round sensor is a cylinder of 21 mm diameter and 5 mm high (wiki).",
    22.5, 32.0,
    [R(["VCC", "GND", "SCL", "SDA", "IRQ", "LED"], -13.0, text={"VCC": "+", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "IRQ": "IRQ", "LED": "LED"})],
    ['kit.cyl("fp_sensor", 10.5, 5.0, 0.0, 2.0, BT, P["steel"], 40)',
     'kit.box("fp_ic", 4.0, 4.0, 1.2, -7.0, 2.0, BT, P["ic"], 0.1)'],
    [("fp_sensor", 0.0, 2.0, BT + 5.0), ("fp_ic", -7.0, 2.0, BT + 1.2)],
)
FP_PINS = [
    P_("VCC", "+", "power", "Power, 3.3V-5V (wiki specification table: Operating Voltage 3.3V-5V; pin table: VCC, +).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin table: GND, Ground)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin table: SCL, I2C Clock line)."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin table: SDA, I2C Data line)."),
    P_("IRQ", "IRQ", "sig_out", "Finger sensing output, active high (wiki pin table: IRQ, finger sensing output: active High)."),
    P_("LED", "LED", "sig_out", "On-board LED output. The wiki says the on-board LED only lights up when the sensor is touched."),
]
FP_DATA = dict(
    name="DFRobot Gravity capacitive fingerprint sensor (SEN0359)", category="sensor",
    summary="A 21 mm capacitive fingerprint sensor with 160 x 160 pixel resolution, storing up to 80 fingerprints. It talks over I2C and raises an IRQ line when a finger is on it.",
    interfaces=["I2C", "Interrupt"], camera=CAM,
    specs=[["Operating voltage", "3.3V-5V (wiki)"],
           ["Operating current", "<60mA (wiki)"],
           ["Communication", "I2C (wiki)"],
           ["Storage capacity", "80 fingerprints (wiki)"],
           ["1:1 verification time", "300~400ms (wiki)"],
           ["Pixel resolution", "508dpi (wiki)"],
           ["Number of pixels", "160x160 (wiki)"],
           ["Fingerprint detection area", "8.0mm x 8.0mm (wiki)"],
           ["Dimension", "diameter 21mm/height 5mm (wiki)"],
           ["Adapter dimension", "22.5x32mm/0.89x1.26 in (wiki)"]],
    pins=FP_PINS,
    parts=[part("fp_sensor", "Fingerprint sensor", "The round capacitive sensor, 21 mm across and 5 mm high (wiki). The detection area is 8 mm square."),
           part("fp_ic", "Sensor chip", "The chip on the adapter board that reads the sensor and talks I2C.")],
    gotchas=["The wiki gives 3.3V to 5V with a current under 60 mA. Check the supply can give that current when the sensor is active.",
             "The IRQ pin goes high when a finger is sensed (wiki). Use it to wake your code, instead of polling the bus.",
             "The wiki says the LED pin lights its on-board LED on touch. The wiki's text does not give a current limit for it, so do not drive it from an I/O pin directly."],
    model_notes="Adapter board size (22.5 x 32 mm), supply, current, interface, capacity, timing, resolution, detection area, sensor size and the six pin names and numbers are from the wiki's specification table and pinout table. The round sensor and chip are shapes placed by eye.",
    sources=[S("DFRobot SEN0359 capacitive fingerprint sensor wiki", WIKI + "sen0359/", "specs (3.3V-5V, <60mA, I2C, 80 fingerprints, 300~400ms, 508dpi, 160x160, 8.0mm x 8.0mm, diameter 21mm/height 5mm, 22.5x32mm), pin table (1 VCC +, 2 GND, 3 SCL, 4 SDA, 5 IRQ active High, 6 LED)")],
    code=dict(title="Scan the I2C bus for the fingerprint sensor", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-fingerprint-sen0359", FP_BUILD, FP_DATA, "scan_fingerprint", I2C_SCAN)

# ---------------------------------------------------------------- 47. SEN0158 IR positioning camera (wire leads)
CAM_BUILD = board_build(
    "DFRobot IR positioning camera (SEN0158). Units: mm. Z up, board bottom at z=0.\n"
    "PLACEHOLDER OUTLINE: the wiki gives the size as '32 x 16 (cylinder shape)', which is not a flat outline, so this flat\n"
    "32 x 16 mm block stands in for the body. The four wire leads come out of one edge in the wiki's list order:\n"
    "VCC+ (red), SDA (yellow), SCL (green), GND (black). The lens and the image chip are shapes placed by eye.",
    32.0, 16.0,
    [R(["VCC", "SDA", "SCL", "GND"], -6.0, text={"VCC": "VCC+", "SDA": "SDA", "SCL": "SCL", "GND": "GND"})],
    ['kit.cyl("lens", 6.0, 6.0, 0.0, 2.0, BT, P["crystal"], 28)',
     'kit.box("image_ic", 4.0, 4.0, 1.0, -9.0, 1.0, BT, P["ic"], 0.1)'],
    [("camera_chip", -9.0, 1.0, BT + 1.0), ("lens", 0.0, 2.0, BT + 3.0)],
)
CAM_PINS = [
    P_("VCC", "VCC+", "power", "Power, red lead (wiki pinout list: Red - VCC+). Power 3.3V/44mA or 5V/48mA (wiki specification table).", accepts=[3.3, 5.0]),
    P_("SDA", "SDA", "io", "I2C data, yellow lead (wiki pinout list: Yellow - SDA)."),
    P_("SCL", "SCL", "io", "I2C clock, green lead (wiki pinout list: Green - SCL)."),
    P_("GND", "GND", "gnd", "Ground, black lead (wiki pinout list: Black - GND)."),
]
CAM_DATA = dict(
    name="DFRobot IR positioning camera (SEN0158)", category="sensor",
    summary="A small IR positioning camera that tracks up to four IR-emitting objects at 128 x 96 pixels and reports their positions over I2C. Its field is 33 degrees wide and 23 degrees high.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Power consumption", "3.3V/44mA, 5V/48mA (wiki)"],
           ["Detecting distance", "0~3m (wiki)"],
           ["Communication protocol", "I2C (wiki)"],
           ["Horizontal detecting angle", "33 degrees (wiki)"],
           ["Vertical detecting angle", "23 degrees (wiki)"],
           ["Resolution", "128x96 pixel (wiki)"],
           ["Dimensions", "32 x 16 (cylinder shape) (wiki)"]],
    pins=CAM_PINS,
    parts=[part("camera_chip", "Image chip", "The chip that processes the image and tracks up to four IR objects (wiki)."),
           part("lens", "Lens", "The camera lens that looks at the IR sources.")],
    gotchas=["The wiki gives 3.3V/44mA and 5V/48mA. The lead colours are the wiring: red is power, black is ground, yellow is SDA and green is SCL.",
             "The camera tracks IR-emitting objects only (wiki). It does not see ordinary light sources.",
             "The wiki gives 0 to 3 m detecting distance. Objects beyond that are not reported."],
    model_notes="Power, detecting distance, protocol, angles, resolution and the four lead names and colours are from the wiki's specification table and pinout list. The wiki calls the body a 32 x 16 mm cylinder; the flat outline here is a PLACEHOLDER. The lens and image chip are shapes placed by eye.",
    sources=[S("DFRobot SEN0158 IR positioning camera wiki", WIKI + "sen0158/", "specs (3.3V/44mA, 5V/48mA, 0~3m, I2C, 33 degrees, 23 degrees, 128x96 pixel, 32 x 16 (cylinder shape)), pinout list (Red - VCC+, Yellow - SDA, Green - SCL, Black - GND)")],
    code=dict(title="Scan the I2C bus for the camera", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-ir-positioning-camera-sen0158", CAM_BUILD, CAM_DATA, "scan_ir_camera", I2C_SCAN)

# ---------------------------------------------------------------- 48. DFR1271 Gravity to Qwiic I2C adapter
QW_BUILD = board_build(
    "DFRobot Gravity to Qwiic I2C adapter (DFR1271). Units: mm. Z up, board bottom at z=0.\n"
    "PLACEHOLDER OUTLINE: the wiki page gives no board size, so this 30 x 20 mm outline is a placeholder.\n"
    "The four-pin Gravity header is on the -Y edge in the wiki's table order: VCC, GND, SCL, SDA. The two Qwiic\n"
    "connectors are drawn as blocks placed by eye.",
    30.0, 20.0,
    [R(["VCC", "GND", "SCL", "SDA"], -8.0, text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"})],
    ['kit.box("qwiic_a", 6.0, 4.0, 3.0, -6.0, -4.0, BT, P["plastic"], 0.2)',
     'kit.box("qwiic_b", 6.0, 4.0, 3.0, 6.0, -4.0, BT, P["plastic"], 0.2)'],
    [("qwiic_a", -6.0, -4.0, BT + 3.0), ("qwiic_b", 6.0, -4.0, BT + 3.0)],
)
QW_PINS = [
    P_("VCC", "VCC", "power", "3.3~5V DC input (wiki pin table: VCC, 3.3~5V DC Input). Supply voltage 3.3 V to 5 V (wiki specification table).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin table: GND)."),
    P_("SCL", "SCL", "io", "I2C clock (wiki pin table: SCL, I2C Clock)."),
    P_("SDA", "SDA", "io", "I2C data (wiki pin table: SDA, I2C Data)."),
]
QW_DATA = dict(
    name="DFRobot Gravity to Qwiic I2C adapter (DFR1271)", category="module",
    summary="A small adapter that takes a Gravity I2C sensor on one side and gives two Qwiic (STEMMA QT) connectors on the other, so Gravity and Qwiic parts can share one bus.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Connector type", "Qwiic: 2 x JST SH 4-pin female connectors (wiki)"],
           ["Gravity interface", "2.54 mm, 4-pin header (VCC / GND / SDA / SCL) (wiki)"],
           ["Operating temperature", "40 C to +85 C, depending on the connected sensor (wiki)"],
           ["Supply voltage", "3.3 V to 5 V (wiki)"]],
    pins=QW_PINS,
    parts=[part("qwiic_a", "Qwiic connector A", "The first JST SH 4-pin Qwiic connector. Its four pins are shared with the Gravity header."),
           part("qwiic_b", "Qwiic connector B", "The second JST SH 4-pin Qwiic connector, wired in parallel with the first.")],
    gotchas=["The wiki gives a 4-pin 2.54 mm Gravity header. The Qwiic connectors are JST SH, not the Gravity PH2.0 connector, so do not plug one into the other.",
             "The wiki gives 3.3 V to 5 V. Keep the whole bus at one logic level; a 5 V Uno on the bus with 3.3 V Qwiic sensors needs a level shifter.",
             "The board outline here is a placeholder; the wiki page gives no size."],
    model_notes="Connector types, Gravity pin order (VCC, GND, SCL, SDA), supply and temperature range are from the wiki's specification table and pin table. The board outline is a PLACEHOLDER. The two Qwiic connectors are blocks placed by eye.",
    sources=[S("DFRobot DFR1271 Gravity to Qwiic adapter wiki", WIKI + "dfr1271/", "specs (2 x JST SH 4-pin, 2.54 mm 4-pin header VCC / GND / SDA / SCL, 40 C to +85 C, 3.3 V to 5 V), pin table (VCC 3.3~5V DC Input, GND, SCL, SDA)")],
    code=dict(title="Scan the bus behind the adapter", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
emit("dfrobot-gravity-to-qwiic-dfr1271", QW_BUILD, QW_DATA, "scan_qwiic_adapter", I2C_SCAN)

# ---------------------------------------------------------------- 49. SEN0205 FS-IR02 photoelectric liquid level sensor
LL_BUILD = board_build(
    "DFRobot Gravity photoelectric liquid level sensor FS-IR02 (SEN0205). Units: mm. Z up, board bottom at z=0.\n"
    "PLACEHOLDER OUTLINE: the wiki gives no board size on the page, so this 30 x 20 mm outline is a placeholder.\n"
    "Left connector (probe side): GND, GND, VCC, IN. Right connector (output side): OUT, VCC, GND. The probe cable is not drawn.\n"
    "The two connector blocks are placed by eye.",
    30.0, 20.0,
    [R(["LGND1", "LGND2", "LVCC", "LIN"], 7.0, x=-16.0, dir="y", text={"LGND1": "GND", "LGND2": "GND", "LVCC": "VCC", "LIN": "IN"}),
     R(["ROUT", "RVCC", "RGND"], 7.0, x=10.0, dir="y", text={"ROUT": "OUT", "RVCC": "VCC", "RGND": "GND"})],
    ['kit.box("level_ic", 5.0, 5.0, 1.2, 0.0, 0.0, BT, P["ic"], 0.1)'],
    [("level_chip", 0.0, 0.0, BT + 1.2)],
)
LL_PINS = [
    P_("LGND1", "GND", "gnd", "Probe ground, left connector pin 1 (wiki pin mapping: Left_1 GND, Probe_GND)."),
    P_("LGND2", "GND", "gnd", "Probe ground, left connector pin 2 (wiki pin mapping: Left_2 GND, Probe_GND)."),
    P_("LVCC", "VCC", "power", "Probe supply, left connector pin 3 (wiki pin mapping: Left_3 VCC, Probe_VCC). The wiki gives 5V DC for the operating voltage.", accepts=[5.0, 5.0]),
    P_("LIN", "IN", "sig_in", "Signal input from the probe, left connector pin 4 (wiki pin mapping: Left_4 IN, Signal Input)."),
    P_("ROUT", "OUT", "sig_out", "Signal output, right connector pin 1 (wiki pin mapping: Right_1 OUT, Signal Output). Low below 0.1 V and high above 4.6 V (wiki).", drives_v=4.6),
    P_("RVCC", "VCC", "power", "Output-side VCC, right connector pin 2 (wiki pin mapping: Right_2 VCC).", accepts=[5.0, 5.0]),
    P_("RGND", "GND", "gnd", "Output-side GND, right connector pin 3 (wiki pin mapping: Right_3 GND)."),
]
LL_DATA = dict(
    name="DFRobot Gravity photoelectric liquid level sensor FS-IR02 (SEN0205)", category="sensor",
    summary="A photoelectric liquid level sensor with a probe on a cable. An infrared beam in the probe tip reflects differently in air and in liquid, so the output tells the two apart without touching the liquid.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Model", "FS-IR02 (wiki)"],
           ["Type", "Photoelectric Liquid Level Sensor (wiki)"],
           ["Operating voltage", "5V DC (wiki)"],
           ["Output current", "12mA (wiki)"],
           ["Operating temperature", "- 25 ~ 105 C (wiki)"],
           ["Low level output", "< 0.1 V (wiki)"],
           ["High level output", "> 4.6 V (wiki)"],
           ["Liquid level detection accuracy", "+/-0.5 mm (wiki)"],
           ["Material", "Polycarbonate (wiki)"],
           ["Life", "50,000 hours (wiki)"]],
    pins=LL_PINS,
    parts=[part("level_chip", "Signal chip", "The chip that reads the probe's infrared return and sets the output level. The probe and cable are not drawn.")],
    gotchas=["The wiki's spec gives the output as below 0.1 V low and above 4.6 V high. Read it as a digital level.",
             "The wiki's page does not say which output level means liquid is present. Test it in air and in water once before you rely on it.",
             "The probe connects to the left connector on the board. The cable's four wires (red GND, yellow GND, blue VCC, white OUT) are not drawn as pins here."],
    model_notes="Model, type, supply, output current, temperature range, output levels, accuracy, material and life are from the wiki's specification table. The seven pins are from the wiki's pin mapping table (Left_1 to Left_4, Right_1 to Right_3). The board outline is a PLACEHOLDER. The chip is a block placed by eye.",
    sources=[S("DFRobot SEN0205 FS-IR02 liquid level sensor wiki", WIKI + "sen0205/", "specs (FS-IR02, 5V DC, 12mA, - 25 ~ 105 C, < 0.1 V, > 4.6 V, +/-0.5 mm, Polycarbonate, 50,000 hours), pin mapping (Left_1 GND, Left_2 GND, Left_3 VCC, Left_4 IN, Right_1 OUT, Right_2 VCC, Right_3 GND)")],
    code=dict(title="Read the liquid level output", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("RVCC", "5V"), U("RGND", "GND_1"), U("ROUT", "D2")],
)
LL_SKETCH = """
// Read the FS-IR02 output on D2. The wiki gives a low below 0.1 V and a high above 4.6 V, so it is a digital level.
// The wiki's page does not say which level means liquid, so the sketch prints the level as it is.
const int LEVEL_PIN = 2;

void setup() {
  pinMode(LEVEL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(LEVEL_PIN) == HIGH ? "output high" : "output low");
  delay(500);
}
"""
emit("dfrobot-liquid-level-fs-ir02-sen0205", LL_BUILD, LL_DATA, "read_level", LL_SKETCH)

# ---------------------------------------------------------------- 50. SEN0419 BMM150 magnetometer (Fermion, 3.3 V)
BMM_BUILD = board_build(
    "DFRobot Fermion BMM150 triaxial magnetometer (SEN0419). Units: mm. Z up, board bottom at z=0.\n"
    "PLACEHOLDER OUTLINE: the wiki's specification table gives no board size on this page, so this 20 x 20 mm outline is a\n"
    "placeholder. The eight pins are in two rows on the -Y and +Y edges in the wiki's numbered order: row one (-Y edge) 1 VCC,\n"
    "2 SCK, 3 SDI, 4 SDO; row two (+Y edge) 5 CS, 6 PS, 7 DRDY, 8 INT. The magnetometer chip is a block placed by eye.",
    20.0, 20.0,
    [R(["VCC", "SCK", "SDI", "SDO"], -8.5, text={"VCC": "VCC", "SCK": "SCK", "SDI": "SDI", "SDO": "SDO"}),
     R(["CS", "PS", "DRDY", "INT"], 8.5, text={"CS": "CS", "PS": "PS", "DRDY": "DRDY", "INT": "INT"})],
    ['kit.box("bmm150_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT, P["ceramic"], 0.1)'],
    [("mag_chip", 0.0, 0.0, BT + 1.0)],
)
BMM_PINS = [
    P_("VCC", "VCC", "power", "3.3V power input (wiki pin 1: 3.3V Power Input). Only 3.3 V input is allowed (wiki note).", accepts=[3.3, 3.3]),
    P_("SCK", "SCK", "io", "Clock line (wiki pin 2). Outputs are 3.3 V (wiki note)."),
    P_("SDI", "SDI", "io", "SPI/I2C data line, input (wiki pin 3)."),
    P_("SDO", "SDO", "io", "SPI/I2C data line, output (wiki pin 4). Outputs are 3.3 V (wiki note)."),
    P_("CS", "CS", "ctl", "SPI chip select; in I2C mode the wiki's table lists it as I2C ground (wiki pin 5)."),
    P_("PS", "PS", "ctl", "Selects the communication protocol (wiki pin 6)."),
    P_("DRDY", "DRDY", "sig_out", "Data receiving/transmitting ready status (wiki pin 7)."),
    P_("INT", "INT", "sig_out", "Interrupt pin (wiki pin 8)."),
]
BMM_DATA = dict(
    name="DFRobot Fermion BMM150 triaxial magnetometer (SEN0419)", category="sensor",
    summary="A BMM150 three-axis magnetometer for compass headings. It reads magnetic fields of +/-1300 uT in x and y and +/-2047 uT in z, over I2C or SPI, on a 3.3 V supply.",
    interfaces=["I2C", "SPI", "Interrupt"], camera=CAM,
    specs=[["Power supply", "3.3V (wiki)"],
           ["Temperature range", "-40~85 C (wiki)"],
           ["Digital interface", "I2C/SPI (wiki)"],
           ["Resolution", "0.3uT (wiki)"],
           ["Zero-B offset", "+/-40uT/+/-2uT (software optimized) (wiki)"],
           ["Non-linearity", "<1%FS (wiki)"],
           ["Magnetic range", "+/-1300uT (x,y-axis), +/-2047uT (z-axis) (wiki)"],
           ["Average current consumption", "170 uA (low power preset); 500 uA (normal mode) (wiki)"],
           ["Low noise", "0.3-1.4uT (wiki)"],
           ["Magnetometer heading accuracy", "30uT horizontal geomagnetic field component, +/-2.5 deg (wiki)"],
           ["Start-up time", "3ms (wiki)"]],
    pins=BMM_PINS,
    parts=[part("mag_chip", "Magnetometer chip", "The BMM150 three-axis magnetic sensor. Its field range is +/-1300 uT in x and y.")],
    gotchas=["The wiki's note says only 3.3 V input is allowed, and all data outputs are 3.3 V. Do not connect it to a 5 V supply or wire its I2C or SPI lines straight to a 5 V Uno.",
             "The wiki's pin table lists eight pins and no GND pin. Find the ground pad on your board before you wire it; the example wires only the supply.",
             "The board outline here is a placeholder; the wiki page gives no size."],
    model_notes="Supply, temperature range, interfaces, resolution, offsets, non-linearity, magnetic range, current, noise, heading accuracy, start-up and the eight pin names and numbers are from the wiki's specification table and pinout table. The wiki's pin table lists no GND, so the model draws no ground pin. The board outline is a PLACEHOLDER. The chip is a block placed by eye.",
    sources=[S("DFRobot SEN0419 BMM150 Fermion magnetometer wiki", WIKI + "sen0419/", "specs (3.3V, -40~85 C, I2C/SPI, 0.3uT, +/-40uT/+/-2uT, <1%FS, +/-1300uT (x,y-axis), +/-2047uT (z-axis), 170 uA, 500 uA, 0.3-1.4uT, 30uT, +/-2.5 deg, 3ms), pinout table (1 VCC 3.3V Power Input, 2 SCK, 3 SDI, 4 SDO, 5 CS, 6 PS, 7 DRDY, 8 INT), note (only 3.3V input allowed)")],
    code=dict(title="Power the BMM150 from 3V3", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "3V3")],
)
emit("dfrobot-bmm150-fermion", BMM_BUILD, BMM_DATA, "power_bmm150", "// The BMM150 board is 3.3 V only. Power it from the Uno's 3V3 pin.\n// Its SPI and I2C lines are 3.3 V, so use a level shifter before you connect them to a 5 V Uno.\n// The wiki's pin table lists no ground pin; find the ground pad on your board and connect it to GND.\nvoid setup() {}\nvoid loop() {}\n")

verified("dfrobot-heart-rate-sen0213", ["pins from DFRobot SEN0213 wiki, pinout image GND VCC Anglog Out (read as Analog Out); count 3 OK"])
verified("dfrobot-joystick-dfr0061", ["pins from DFRobot DFR0061 wiki, pin table S/S/D and pinout image X (S GND VCC), Y (S GND VCC), Z (DATA VCC GND); count 9 OK"])
verified("dfrobot-led-button-dfr0785", ["pins from DFRobot DFR0785 wiki, silkscreen table D + - ; count 3 OK"])
verified("dfrobot-led-switch-dfr0789", ["pins from DFRobot DFR0789 wiki, silkscreen table D + - ; count 3 OK"])
verified("dfrobot-voice-recorder-dfr0745", ["pins from DFRobot DFR0745 wiki, pinout table 1 VIN 2 GND 3 RX 4 TX 5 SPK+ 6 SPK- 7 PLAY 8 REC; count 8 OK"])
verified("dfrobot-fingerprint-sen0359", ["pins from DFRobot SEN0359 wiki, pin table 1 VCC 2 GND 3 SCL 4 SDA 5 IRQ 6 LED; count 6 OK"])
verified("dfrobot-ir-positioning-camera-sen0158", ["pins from DFRobot SEN0158 wiki, pinout list Red VCC+, Yellow SDA, Green SCL, Black GND; count 4 OK (placeholder outline)"])
verified("dfrobot-gravity-to-qwiic-dfr1271", ["pins from DFRobot DFR1271 wiki, pin table VCC GND SCL SDA; count 4 OK (placeholder board)"])
verified("dfrobot-liquid-level-fs-ir02-sen0205", ["pins from DFRobot SEN0205 wiki, pin mapping Left_1-4 and Right_1-3; count 7 OK (placeholder board)"])
verified("dfrobot-bmm150-fermion", ["pins from DFRobot SEN0419 wiki, pinout table 1 VCC 2 SCK 3 SDI 4 SDO 5 CS 6 PS 7 DRDY 8 INT; count 8 OK (no GND in table; placeholder board)"])
