"""Batch: Joy-IT modules, part 1 (round 15, group joyit).

Every part is read from Joy-IT's own PDF (manual or datasheet, joy-it.net). Pin labels come from the module photo in
that PDF (rendered and read), or from its pin list. Numbers are quoted from the PDF text. Joy-IT gives no board outline
for most modules, so outlines are placed by eye where the PDF has no dimensions (marked in model_notes).

    python tools/gen/batch_joyit_1.py      (from tools/gen; writes components/<id>/)
"""
from common import S, pin, part, emit as _emit


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor gets one at the board centre."""
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 4.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)

JOY = "https://joy-it.net/files/files/Produkte/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BT = 1.6
BLACK = "(0.02, 0.02, 0.025)"


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def U(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def src(path, label, used):
    return S(label, JOY + path, used)


def header_module(doc, W, H, pins, labels, body, anchors, holes=()):
    """A PCB W x H centred on the origin with one 2.54 mm header row along the -Y edge (pins in the order given),
    body shapes, then the part anchors."""
    x0 = -(len(pins) - 1) * 1.27
    y = -H / 2 + 2.6
    L = [
        '"""' + doc + '"""',
        "import kit, fam",
        "kit.start()",
        "P = kit.palette()",
        f"BT = {BT}",
        f"fam.board({W}, {H}, BT, {BLACK}, holes={list(holes)!r}, hole_r=1.6)",
        f"fam.header_row({list(pins)!r}, {x0:.2f}, {y:.2f}, BT, direction='x', label_side=1, label_text={labels!r})",
    ]
    L += body
    for pid, x, yy, z in anchors:
        L.append(f'kit.part_anchor("{pid}", {x}, {yy}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


PARTS = []

# ---------------------------------------------------------------- 1. KY-004 button module
BUTTON_SKETCH = r"""
// Read the KY-004 button on pin 10. The module pulls the line HIGH with its own resistor and
// shorts it to GND when pressed, so LOW means pressed (Joy-IT manual, Arduino example uses pin 10).
const int BUTTON_PIN = 10;

void setup() {
  pinMode(BUTTON_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    Serial.println("Button pressed!");
    delay(200);
  }
}
"""
PARTS.append(dict(
    cid="joyit-ky-004", sketch="read_button", sk=BUTTON_SKETCH,
    build=header_module(
        "Joy-IT KY-004 button module (COM-KY004TM). Units: mm. Z up, board bottom at z=0.\n"
        "Board size 15 x 26 mm is from the datasheet's overall dimensions. The header order is the photo's order\n"
        "(Signal, +V, GND). The tact switch is a simple box.",
        15.0, 26.0, ["SIG", "VCC", "GND"], {"SIG": "S", "VCC": "+", "GND": "-"},
        ['kit.box("tact_switch", 6.0, 6.0, 3.5, 0.0, 2.0, BT, P["ic"], 0.2)',
         'kit.cyl("switch_cap", 2.2, 1.5, 0.0, 2.0, BT + 3.5, P["plastic"], 24)'],
        [("tact_switch", 0.0, 2.0, BT + 3.5)],
        holes=[(0.0, -9.0)] if False else ()),
    data=dict(
        name="Joy-IT KY-004 button module (COM-KY004TM)", category="sensor",
        summary="A push-button module with a pull-up resistor on the signal line. Pressing the button connects the signal pin to GND, so the Uno reads LOW while the button is held.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Function", "connects the signal line to ground when pressed (datasheet)"],
               ["Special feature", "pull-up resistor on the signal line (datasheet)"],
               ["Operating voltage", "max. 12 V DC (datasheet)"],
               ["Current carrying capacity", "50 mA (datasheet)"],
               ["Overall dimensions", "15 x 26 x 10 mm (datasheet)"]],
        pins=[P_("SIG", "S", "input", "Signal. The pull-up on the module holds it HIGH; pressing the button pulls it LOW (manual: 'connects the signal pin to GND when activated')."),
              P_("VCC", "+", "power", "Supply, + (manual wiring: 5 V). Datasheet operating voltage: max. 12 V DC.", accepts=[5.0, 12.0]),
              P_("GND", "-", "gnd", "Ground (manual wiring: GND).")],
        parts=[part("tact_switch", "Tact switch", "The push button. Pressing it joins the signal line to the GND pin."),
               ],
        gotchas=["The signal idles HIGH and goes LOW when pressed. Test with a sketch before you assume the logic is the other way round.",
                 "The datasheet gives a 50 mA current limit. Do not use the module to switch a load through its signal line.",
                 "The module has a pull-up resistor, so the Uno's internal pull-up is not needed. Using both is harmless but pointless."],
        model_notes="Pin order (S, +, -) is the photo order on Joy-IT's Equipment Overview (Signal, +V, GND). The 15 x 26 x 10 mm board size is from the datasheet. The tact switch is a simple box placed by eye. This is Joy-IT's version; clones from other sellers may differ.",
        sources=[src("COM-KY004TM/COM-KY004TM_Manual_2024-05-06.pdf", "Joy-IT KY-004 manual (COM-KY004TM)", "pin order (Signal, +V, GND), Arduino wiring (GND, 5 V, S to pin 10)"),
                 src("COM-KY004TM/COM-KY004TM_Datasheet-EN_2026-12-03.pdf", "Joy-IT KY-004 datasheet (COM-KY004TM)", "specs (12 V DC, 50 mA, 15 x 26 x 10 mm, pull-up on signal line)")],
        code=dict(title="Read the KY-004 button on pin 10", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D10")],
    )))

# ---------------------------------------------------------------- 2. KY-016 RGB LED module
RGB_SKETCH = r"""
// Show a colour on the KY-016 common-cathode RGB LED with PWM on D9 (red), D10 (green) and D11 (blue).
// Common cathode: the GND pin is the shared cathode, so a HIGH (full PWM) pin lights that colour.
const int RED_PIN = 9;
const int GREEN_PIN = 10;
const int BLUE_PIN = 11;

void setColour(int r, int g, int b) {
  analogWrite(RED_PIN, r);
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
}

void loop() {
  setColour(255, 0, 0);
  delay(1000);
  setColour(0, 255, 0);
  delay(1000);
  setColour(0, 0, 255);
  delay(1000);
  setColour(255, 255, 255);
  delay(1000);
}
"""
PARTS.append(dict(
    cid="joyit-ky-016", sketch="rgb_cycle", sk=RGB_SKETCH,
    build=header_module(
        "Joy-IT KY-016 RGB LED module (COM-KY016RGBLED). Units: mm. Z up, board bottom at z=0.\n"
        "Board size 10 x 10 mm is from the datasheet. Pin order is the datasheet pin list: Pin 1 GND, Pin 2 red,\n"
        "Pin 3 green, Pin 4 blue. The 5 mm LED is a simple dome.",
        10.0, 10.0, ["GND", "R", "G", "B"], {"GND": "GND", "R": "R", "G": "G", "B": "B"},
        ['kit.cyl("rgb_led_dome", 2.5, 5.0, 0.0, 0.5, BT, P["white"], 24)'],
        [("rgb_led", 0.0, 0.5, BT + 5.0)]),
    data=dict(
        name="Joy-IT KY-016 RGB LED module (COM-KY016RGBLED)", category="output",
        summary="A 5 mm common-cathode RGB LED on a small board, with a pin for each colour. PWM on the three colour pins mixes the colours, up to 16.7 million shades.",
        interfaces=["Digital", "PWM"], camera=CAM,
        specs=[["Colours", "can display up to 16.7 million colours (datasheet)"],
               ["LED colours", "red, green, blue (datasheet)"],
               ["Common", "common cathode (datasheet)"],
               ["LED size", "5 mm (datasheet)"],
               ["Overall dimensions", "10 x 10 x 5 mm (datasheet)"],
               ["Weight", "2 g (datasheet)"]],
        pins=[P_("GND", "GND", "cathode", "Common cathode, the shared ground for all three colours. Pin 1 in the datasheet."),
              P_("R", "R", "anode", "Red LED anode. Pin 2 in the datasheet. Put a series resistor between it and the Uno pin."),
              P_("G", "G", "anode", "Green LED anode. Pin 3 in the datasheet. Put a series resistor between it and the Uno pin."),
              P_("B", "B", "anode", "Blue LED anode. Pin 4 in the datasheet. Put a series resistor between it and the Uno pin.")],
        parts=[part("rgb_led", "5 mm RGB LED", "A 5 mm RGB LED with a common cathode (datasheet: common cathode, 5 mm).")],
        gotchas=["The module is common cathode. Connect GND to the Uno's GND, and drive each colour pin HIGH to light it.",
                 "Each colour needs its own series resistor. The 220 ohm value here is an example; the datasheet gives no resistor value.",
                 "The datasheet pin list (GND, red, green, blue) is the order used here. Check the silkscreen on your board before you wire it."],
        model_notes="Pin order follows Joy-IT's datasheet pin list (Pin 1 GND, Pin 2 red, Pin 3 green, Pin 4 blue). The 10 x 10 x 5 mm size and the common-cathode type are from the datasheet. The LED dome is a simple cylinder placed by eye. Joy-IT's Raspberry Pi wiring table shows the same colour mapping.",
        sources=[src("COM-KY016-RGBLED/COM-KY016-RGBLED_Datasheet-EN_2026-12-03.pdf", "Joy-IT KY-016 datasheet (COM-KY016RGBLED)", "specs (16.7 million colours, common cathode, 5 mm, 10 x 10 x 5 mm, 2 g), pin list (GND, red, green, blue)")],
        code=dict(title="Cycle colours on the KY-016 RGB LED", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("GND", "GND_1"), U("R", "D9", via="220 Ohm"), U("G", "D10", via="220 Ohm"), U("B", "D11", via="220 Ohm")],
    )))

# ---------------------------------------------------------------- 3. KY-023 joystick module
JOY_SKETCH = r"""
// Read the KY-023 joystick: VRx on A0, VRy on A1 (analog, 0 to 1023) and the push switch SW on pin 2.
// The datasheet says SW goes from LOW to HIGH when the stick is pressed.
const int VRX_PIN = A0;
const int VRY_PIN = A1;
const int SW_PIN = 2;

void setup() {
  pinMode(SW_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int x = analogRead(VRX_PIN);
  int y = analogRead(VRY_PIN);
  int pressed = digitalRead(SW_PIN);
  Serial.print("X ");
  Serial.print(x);
  Serial.print("  Y ");
  Serial.print(y);
  Serial.print("  button ");
  Serial.println(pressed == HIGH ? "pressed" : "released");
  delay(200);
}
"""
PARTS.append(dict(
    cid="joyit-ky-023", sketch="read_joystick", sk=JOY_SKETCH,
    build=header_module(
        "Joy-IT KY-023 joystick module (COM-KY023JM). Units: mm. Z up, board bottom at z=0.\n"
        "Overall size 34 x 39 x 26 mm is from the datasheet. The five-pin header order is the Equipment Overview picture\n"
        "(GND, +5V, VRx, VRy, SW, top to bottom). The stick, the knob and the board are simple shapes placed by eye.",
        34.0, 39.0, ["GND", "VCC", "VRX", "VRY", "SW"], {"GND": "GND", "VCC": "+5V", "VRX": "VRx", "VRY": "VRy", "SW": "SW"},
        ['kit.cyl("stick_base", 12.0, 6.0, 0.0, 2.0, BT, P["plastic"], 32)',
         'kit.cyl("stick_top", 4.0, 14.0, 0.0, 2.0, BT + 6.0, P["steel"], 24)'],
        [("joystick_stick", 0.0, 2.0, BT + 20.0), ("pot_x", -6.0, -4.0, BT + 2.0), ("pot_y", 6.0, -4.0, BT + 2.0)]),
    data=dict(
        name="Joy-IT KY-023 joystick module (COM-KY023JM)", category="sensor",
        summary="A two-axis analog joystick with a push button in the stick. It outputs the X and Y position as an analog voltage, and SW goes HIGH when the stick is pressed.",
        interfaces=["Analog", "Digital"], camera=CAM,
        specs=[["Function", "outputs the X and Y position as an analog voltage (datasheet)"],
               ["Special feature", "push button activated by pressing the stick (datasheet)"],
               ["Operating voltage", "3.3 - 5 V (datasheet)"],
               ["Logic voltage", "0 V - operating voltage (datasheet)"],
               ["Overall dimensions", "34 x 39 x 26 mm (datasheet)"]],
        pins=[P_("GND", "GND", "gnd", "Ground (Equipment Overview picture: GND, top pin)."),
              P_("VCC", "+5V", "power", "Supply (Equipment Overview picture: +5V). Datasheet operating voltage 3.3 - 5 V.", accepts=[3.3, 5.0]),
              P_("VRX", "VRx", "analog", "X axis analog output. Its voltage follows the stick position (manual: 'outputs the current positions of the X and Y axes as an analog signal via the VRx and VRy pins')."),
              P_("VRY", "VRy", "analog", "Y axis analog output. Its voltage follows the stick position (manual: 'outputs the current positions of the X and Y axes as an analog signal via the VRx and VRy pins')."),
              P_("SW", "SW", "input", "Push button in the stick. The manual says the status at SW changes from LOW to HIGH when the stick is pressed.")],
        parts=[part("joystick_stick", "Stick", "The thumb stick. Pressing it closes the push switch."),
               part("pot_x", "X axis potentiometer", "The potentiometer that makes the X voltage. Drawn as a simple block."),
               part("pot_y", "Y axis potentiometer", "The potentiometer that makes the Y voltage. Drawn as a simple block.")],
        gotchas=["The datasheet's pin list names the pins in a different order from the board's silkscreen. Wire by the board labels (GND, +5V, VRx, VRy, SW).",
                 "The analog outputs follow the supply, so do not feed them into a 3.3 V board from a 5 V supply without a check.",
                 "The centre of the stick is not exactly the middle of the range. Read the values at rest and use them as the zero point."],
        model_notes="Pin names and order are the labels on the Equipment Overview picture (GND, +5V, VRx, VRy, SW), read from Joy-IT's manual. The datasheet pin list (Pin 1 button, Pin 2 Y, Pin 3 X, Pin 4 +V, Pin 5 GND) uses different names for the same pins. Overall size from the datasheet. Stick and potentiometers are simple shapes placed by eye.",
        sources=[src("COM-KY023JM/COM-KY023JM_Manual_2024-05-07.pdf", "Joy-IT KY-023 manual (COM-KY023JM)", "pin labels (GND, +5V, VRx, VRy, SW) on the Equipment Overview picture; SW LOW to HIGH on press"),
                 src("COM-KY023JM/COM-KY023JM_Datasheet-EN_2026-12-03.pdf", "Joy-IT KY-023 datasheet (COM-KY023JM)", "specs (3.3 - 5 V, logic voltage, 34 x 39 x 26 mm)")],
        code=dict(title="Read the KY-023 joystick", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("VRX", "A0"), U("VRY", "A1"), U("SW", "D2")],
    )))

# ---------------------------------------------------------------- 4. KY-040 rotary encoder
ENC_SKETCH = r"""
// Read the KY-040 rotary encoder: CLK on D3, DT on D4, push switch SW on D5.
// On each CLK edge, the level of DT tells the direction (Joy-IT manual, same pins).
const int PIN_CLK = 3;
const int PIN_DT = 4;
const int PIN_SW = 5;
int lastClk;
int counter = 0;

void setup() {
  pinMode(PIN_CLK, INPUT_PULLUP);
  pinMode(PIN_DT, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  lastClk = digitalRead(PIN_CLK);
  Serial.begin(9600);
}

void loop() {
  int clk = digitalRead(PIN_CLK);
  if (clk != lastClk) {
    if (digitalRead(PIN_DT) != clk) {
      counter++;
    } else {
      counter--;
    }
    Serial.println(counter);
  }
  lastClk = clk;
  if (digitalRead(PIN_SW) == LOW) {
    Serial.println("button");
    delay(200);
  }
}
"""
PARTS.append(dict(
    cid="joyit-ky-040", sketch="read_encoder", sk=ENC_SKETCH,
    build=header_module(
        "Joy-IT KY-040 rotary encoder module (COM-KY040RE). Units: mm. Z up, board bottom at z=0.\n"
        "The PDF gives no board size, so the 30 x 20 mm outline is placed by eye. The header order is the Equipment\n"
        "Overview picture (CLK, DT, SW, +, GND). The knob is a simple cylinder.",
        30.0, 20.0, ["CLK", "DT", "SW", "VCC", "GND"], {"CLK": "CLK", "DT": "DT", "SW": "SW", "VCC": "+", "GND": "GND"},
        ['kit.cyl("encoder_body", 7.0, 6.0, 0.0, 2.0, BT, P["steel"], 32)',
         'kit.cyl("encoder_knob", 4.0, 3.0, 0.0, 2.0, BT + 6.0, P["plastic"], 24)'],
        [("encoder_knob", 0.0, 2.0, BT + 9.0)]),
    data=dict(
        name="Joy-IT KY-040 rotary encoder module (COM-KY040RE)", category="sensor",
        summary="A rotary encoder with a push switch on a small board. Turning it gives two signals whose order tells the direction; pressing the knob closes the switch.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Pins", "CLK, DT, SW, +, GND (Equipment Overview picture)"],
               ["Button", "pressing the knob changes SW from LOW to HIGH (manual)"],
               ["Arduino wiring", "CLK on pin 3, DT on pin 4, SW on pin 5, supply 5 V (manual sketch)"]],
        pins=[P_("CLK", "CLK", "input", "Encoder clock output. It changes each time the knob moves one step."),
              P_("DT", "DT", "input", "Encoder data output. Its level at each CLK edge gives the direction."),
              P_("SW", "SW", "input", "Push switch of the knob. The manual sketch reads it with a pull-up."),
              P_("VCC", "+", "power", "Supply (manual wiring: 5 V).", accepts=[5.0, 5.0]),
              P_("GND", "GND", "gnd", "Ground.")],
        parts=[part("encoder_body", "Encoder body", "The rotary encoder with two contacts (CLK and DT) and the push switch under the knob."),
               part("encoder_knob", "Knob", "The knob that turns and presses.")],
        gotchas=["Clockwise and anticlockwise depend on the wiring. Swap DT with CLK, or flip the sign of the counter, if the direction is reversed.",
                 "Mechanical contacts bounce. The sketch reads one CLK edge per step; add debounce if you see double counts.",
                 "The PDF gives no board size or switch current rating. Do not assume a rating beyond what the module states."],
        model_notes="Pin labels and order (CLK, DT, SW, +, GND) are from the Equipment Overview picture in Joy-IT's manual. The sketch pins (3, 4, 5) and the 5 V wiring come from the manual's sketch. Board size and the knob are placed by eye because the PDF gives no dimensions.",
        sources=[src("COM-KY040RE/COM-KY040RE_Manual_2024-05-07.pdf", "Joy-IT KY-040 manual (COM-KY040RE)", "pin labels (CLK, DT, SW, +, GND), sketch pins 3, 4, 5, 5 V wiring, SW LOW to HIGH on press")],
        code=dict(title="Count the KY-040 rotary steps on pins 3 and 4", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("CLK", "D3"), U("DT", "D4"), U("SW", "D5"), U("VCC", "5V"), U("GND", "GND_1")],
    )))

# ---------------------------------------------------------------- 5. KY-024 linear Hall sensor
HALL_SKETCH = r"""
// Read the KY-024 linear Hall sensor. The analog value is on A0 and the digital output on pin 7
// (Joy-IT manual uses the same two pins).
const int ANALOG_PIN = A0;
const int DIGITAL_PIN = 7;

void setup() {
  pinMode(DIGITAL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(ANALOG_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("Analog ");
  Serial.print(volts, 3);
  Serial.print(" V  digital ");
  Serial.println(digitalRead(DIGITAL_PIN));
  delay(300);
}
"""
PARTS.append(dict(
    cid="joyit-ky-024", sketch="read_hall", sk=HALL_SKETCH,
    build=header_module(
        "Joy-IT KY-024 linear magnetic Hall sensor module (SEN-KY024LM). Units: mm. Z up, board bottom at z=0.\n"
        "Overall size 45 x 15 x 14 mm is from the datasheet. The four-pin header order is the Equipment Overview picture\n"
        "(A0, G, +, D0). The Hall element and the potentiometer are simple shapes placed by eye.",
        45.0, 15.0, ["A0", "GND", "VCC", "D0"], {"A0": "A0", "GND": "G", "VCC": "+", "D0": "D0"},
        ['kit.box("hall_ic", 4.0, 4.0, 1.5, 0.0, 1.0, BT, P["ic"], 0.1)',
         'kit.box("pot_body", 4.0, 4.0, 3.0, 11.0, 1.0, BT, P["steel"], 0.2)'],
        [("hall_sensor", 0.0, 1.0, BT + 1.5), ("pot_threshold", 11.0, 1.0, BT + 3.0)]),
    data=dict(
        name="Joy-IT KY-024 linear Hall sensor module (SEN-KY024LM)", category="sensor",
        summary="A linear magnetic Hall sensor with an analog output that follows the magnetic field, and a digital output. Good for detecting a magnet's presence or its strength.",
        interfaces=["Analog", "Digital"], camera=CAM,
        specs=[["Operating voltage", "3 V - 5 V (datasheet)"],
               ["Voltage levels", "3,3 V / 5 V (datasheet)"],
               ["Colour", "red (datasheet)"],
               ["Dimensions", "45 x 15 x 14 mm (datasheet)"],
               ["Sensing element", "49E Hall sensor (datasheet)"]],
        pins=[P_("A0", "A0", "analog", "Analog output. Its voltage follows the magnetic field (manual: pin A0 to analog input)."),
              P_("GND", "G", "gnd", "Ground (manual: GND)."),
              P_("VCC", "+", "power", "Supply (manual: 5 V). Datasheet operating voltage 3 V - 5 V.", accepts=[3.0, 5.0]),
              P_("D0", "D0", "sig_out", "Digital output. Manual wiring: pin 7. Its logic level follows the supply (datasheet: 3,3 V / 5 V voltage levels).", drives_v="vcc")],
        parts=[part("hall_sensor", "Hall sensor element", "The 49E-type linear Hall sensor. Drawn as a simple chip (datasheet: based on a 49E Hall sensor)."),
               part("pot_threshold", "Sensitivity potentiometer", "The blue potentiometer on the board, drawn as a simple block. The manual does not describe what it sets; check the board.")],
        gotchas=["The digital output's trigger point is set on the board. Turn the potentiometer and watch the D0 LED.",
                 "The analog output needs a 5 V reference to read volts; the sketch assumes 5 V and a 10-bit ADC.",
                 "The sensor reacts to a magnet's field, so keep steel parts away when you test it."],
        model_notes="Pin order (A0, G, +, D0) is the order of the labels on the module, as printed in the manual's Arduino wiring table (A0, GND, 5 V, Pin 7). Specs (3 V - 5 V, 3,3 V / 5 V levels, 45 x 15 x 14 mm, 49E Hall sensor) are from the datasheet. The Hall element and potentiometer are placed by eye.",
        sources=[src("SEN-KY024LM/SEN-KY024LM_Manual_2024-04-24.pdf", "Joy-IT KY-024 manual (SEN-KY024LM)", "pin list (A0, GND, 5 V, Pin 7 to D0) and sketch pins A0 and 7"),
                 src("SEN-KY024LM/SEN-KY024LM_Datasheet_2021-02-23.pdf", "Joy-IT KY-024 datasheet (SEN-KY024LM)", "specs (3 V - 5 V, 3,3 V / 5 V, red, 45 x 15 x 14 mm, 49E Hall sensor)")],
        code=dict(title="Read the KY-024 Hall sensor on A0 and D7", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("A0", "A0"), U("GND", "GND_1"), U("VCC", "5V"), U("D0", "D7")],
    )))

# ---------------------------------------------------------------- 6. KY-032 obstacle sensor
OBST_SKETCH = r"""
// Read the KY-032 IR obstacle sensor on D2. The datasheet does not give the output polarity,
// so this sketch prints the raw level and you decide which level means "obstacle" by testing.
const int OUT_PIN = 2;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(OUT_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
"""
PARTS.append(dict(
    cid="joyit-ky-032", sketch="read_obstacle", sk=OBST_SKETCH,
    build=header_module(
        "Joy-IT KY-032 IR obstacle sensor module (SEN-KY032IR). Units: mm. Z up, board bottom at z=0.\n"
        "Overall size 41 x 17 x 11 mm is from the datasheet. The four-pin header order is the Device Overview numbering\n"
        "(1 GND, 2 +, 3 Out, 4 EN). The IR transmitter, IR receiver, potentiometers and LEDs are simple shapes placed by eye.",
        41.0, 17.0, ["GND", "VCC", "OUT", "EN"], {"GND": "GND", "VCC": "+", "OUT": "OUT", "EN": "EN"},
        ['kit.cyl("ir_transmitter", 2.5, 4.0, 15.0, 3.0, BT, P["plastic"], 24)',
         'kit.cyl("ir_receiver", 2.5, 4.0, -15.0, 3.0, BT, P["plastic"], 24)',
         'kit.box("pot_sensitivity", 4.0, 4.0, 3.0, 0.0, 3.0, BT, P["steel"], 0.2)'],
        [("ir_transmitter", 15.0, 3.0, BT + 4.0), ("ir_receiver", -15.0, 3.0, BT + 4.0), ("pot_sensitivity", 0.0, 3.0, BT + 3.0)]),
    data=dict(
        name="Joy-IT KY-032 IR obstacle sensor module (SEN-KY032IR)", category="sensor",
        summary="An infrared obstacle sensor with an IR transmitter and receiver. The output goes to a digital pin, and an EN pin lets a controller switch the IR signal on and off.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Supply voltage", "3 - 5 V (datasheet)"],
               ["Current consumption", "@ 3 V ca. 10 mA; @ 5 V ca. 6 mA (datasheet)"],
               ["Detection angle", "35 degrees (datasheet)"],
               ["Operating temperature", "-10 to 50 C (datasheet)"],
               ["Overall dimensions", "41 x 17 x 11 mm (datasheet)"],
               ["Special feature", "can be switched on and off via a separate EN pin (datasheet)"]],
        pins=[P_("GND", "GND", "gnd", "Ground (Device Overview pin 1: GND-Pin)."),
              P_("VCC", "+", "power", "Supply (Device Overview pin 2: +Pin, power supply 3 - 5 V DC).", accepts=[3.0, 5.0]),
              P_("OUT", "OUT", "sig_out", "Signal output (Device Overview pin 3: Out Pin, signal output). The datasheet gives no logic level, so drives_v is the supply.", drives_v="vcc"),
              P_("EN", "EN", "ctl", "Enable pin, active high (Device Overview pin 4). The EN jumper must be removed for manual control; with the jumper in, the IR signal is always on (datasheet).")],
        parts=[part("ir_transmitter", "IR transmitter LED", "The infrared LED that sends the beam. Drawn as a simple cylinder."),
               part("ir_receiver", "IR receiver", "The infrared receiver that sees the reflected beam. Drawn as a simple cylinder."),
               part("pot_sensitivity", "Sensitivity potentiometer", "The blue potentiometer that sets the detection distance (datasheet: 'potentiometer for adjusting the IR transmitter / receiver sensitivity').")],
        gotchas=["The datasheet does not say whether OUT goes LOW or HIGH when an obstacle is seen. Test it and check the status LED.",
                 "The EN pin is only used for manual control. Leave it unwired if you do not need to switch the IR on and off.",
                 "The detection distance depends on the surface colour and the sensitivity potentiometer. Test with the real object."],
        model_notes="Pin order (GND, +, OUT, EN) is from the Device Overview numbering 1-4 in Joy-IT's manual. The supply range, current, angle, temperature, dimensions and EN function are from the datasheet. The IR parts and potentiometers are placed by eye.",
        sources=[src("SEN-KY032/SEN-KY032IR_Manual_2024-04-25.pdf", "Joy-IT KY-032 manual (SEN-KY032IR)", "device overview pins 1-4 (GND, +, Out, EN), EN jumper behaviour"),
                 src("SEN-KY032/SEN-KY032IR-Datasheet-20201015.pdf", "Joy-IT KY-032 datasheet (SEN-KY032IR)", "specs (3 - 5 V, 10 mA at 3 V, 6 mA at 5 V, 35 degrees, -10 to 50 C, 41 x 17 x 11 mm)")],
        code=dict(title="Read the KY-032 obstacle output on D2", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("OUT", "D2")],
    )))

# ---------------------------------------------------------------- 7. KY-033 line-tracking sensor
LINE_SKETCH = r"""
// Read the KY-033 line-tracking sensor on pin 10 (Joy-IT manual uses pin 10).
// The manual says the sensor reports whether it is over a line; check the polarity on your track.
const int SENSOR_PIN = 10;

void setup() {
  pinMode(SENSOR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SENSOR_PIN) == HIGH ? "over a line" : "off the line");
  delay(200);
}
"""
PARTS.append(dict(
    cid="joyit-ky-033", sketch="read_line", sk=LINE_SKETCH,
    build=header_module(
        "Joy-IT KY-033 infrared line-tracking sensor module (SEN-KY033LT). Units: mm. Z up, board bottom at z=0.\n"
        "Overall size 42 x 11 x 8 mm is from the datasheet. The three-pin header order is the Device Overview numbering\n"
        "(GND, V+, S). The infrared emitter and receiver are simple shapes placed by eye.",
        42.0, 11.0, ["GND", "VCC", "SIG"], {"GND": "GND", "VCC": "V+", "SIG": "S"},
        ['kit.cyl("ir_emitter", 2.0, 3.0, -8.0, 2.0, BT, P["plastic"], 24)',
         'kit.cyl("ir_receiver", 2.0, 3.0, 8.0, 2.0, BT, P["plastic"], 24)'],
        [("ir_emitter", -8.0, 2.0, BT + 3.0), ("ir_receiver", 8.0, 2.0, BT + 3.0)]),
    data=dict(
        name="Joy-IT KY-033 infrared line-tracking sensor (SEN-KY033LT)", category="sensor",
        summary="A reflective infrared sensor that tells you whether it is above a dark or light line. Three of them side by side let a robot follow a line.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Detects", "a line using infrared (datasheet)"],
               ["Detection range", "1 - 25 mm (datasheet)"],
               ["Supply voltage", "3 V - 5 V (datasheet)"],
               ["Current consumption", "@ 3 V ca. 7 mA; @ 5 V ca. 13 mA (datasheet)"],
               ["Operating temperature", "0 C to 50 C (datasheet)"],
               ["Overall dimensions", "42 x 11 x 8 mm (datasheet)"]],
        pins=[P_("GND", "GND", "gnd", "Ground (Device Overview: GND-Pin, sensor power supply ground)."),
              P_("VCC", "V+", "power", "Supply, V+ (Device Overview: V+-Pin, 3 - 5 V DC).", accepts=[3.0, 5.0]),
              P_("SIG", "S", "sig_out", "Signal output (Device Overview: S-Pin, sensor signal output). The datasheet gives no logic level, so drives_v is the supply.", drives_v="vcc")],
        parts=[part("ir_emitter", "IR emitter", "The infrared LED that lights the surface below the sensor. Drawn as a simple cylinder."),
               part("ir_receiver", "IR receiver", "The phototransistor that sees the reflected light. Drawn as a simple cylinder.")],
        gotchas=["The signal is the output for 'over a line' versus 'off the line', and the polarity is not stated in the datasheet. Test it on your track first.",
                 "The sensor only works for a surface that reflects IR differently, such as a black line on white paper.",
                 "The detection range is 1 - 25 mm, so mount it close to the floor."],
        model_notes="Pin order (GND, V+, S) is the Device Overview numbering in Joy-IT's manual (pin 1 GND, 2 V+, 3 S). Supply, current, range, temperature and size are from the datasheet. The IR parts are placed by eye.",
        sources=[src("SEN-KY033LT/SEN-KY033LT_Manual_2024-04-25.pdf", "Joy-IT KY-033 manual (SEN-KY033LT)", "pin list (GND, V+, S), sketch pin 10 and the 5 V wiring"),
                 src("SEN-KY033LT/SEN-KY033LT-Datasheet-20201015.pdf", "Joy-IT KY-033 datasheet (SEN-KY033LT)", "specs (1 - 25 mm, 3 - 5 V, 7 mA / 13 mA, 0 C to 50 C, 42 x 11 x 8 mm)")],
        code=dict(title="Read the KY-033 line sensor on pin 10", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("SIG", "D10")],
    )))

# ---------------------------------------------------------------- 8. SBC-RFID-RC522 reader
RC522_SKETCH = r"""
// Read the UID of an RFID card with the MFRC522 chip on the SBC-RFID-RC522 board.
// The board is 3.3 V logic. This sketch wires only power to the Uno's 3V3 and GND; the SPI signals
// are not connected, so this version does not read cards until you add a level shifter on the signal lines.
#include <SPI.h>
#include <MFRC522.h>

const int SS_PIN = 10;
const int RST_PIN = 9;
MFRC522 rfid(SS_PIN, RST_PIN);

void setup() {
  Serial.begin(9600);
  SPI.begin();
  rfid.PCD_Init();
  Serial.println("MFRC522 ready");
}

void loop() {
  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) {
    return;
  }
  Serial.print("UID:");
  for (byte i = 0; i < rfid.uid.size; i++) {
    Serial.print(rfid.uid.uidByte[i] < 0x10 ? " 0" : " ");
    Serial.print(rfid.uid.uidByte[i], HEX);
  }
  Serial.println();
  rfid.PICC_HaltA();
}
"""
PARTS.append(dict(
    cid="joyit-rc522", sketch="read_uid", sk=RC522_SKETCH,
    build=header_module(
        "Joy-IT SBC-RFID-RC522 RFID reader module (MFRC522 chip). Units: mm. Z up, board bottom at z=0.\n"
        "The PDF gives no board size, so the 40 x 60 mm outline is placed by eye. The eight-pin header order is the\n"
        "Pin Assignment picture (1 VCC, 2 RST, 3 GND, 4 MISO, 5 MOSI, 6 SCK, 7 NSS, 8 IRQ). The antenna and chip are simple shapes.",
        40.0, 60.0, ["VCC", "RST", "GND", "MISO", "MOSI", "SCK", "NSS", "IRQ"],
        {"VCC": "VCC", "RST": "RST", "GND": "GND", "MISO": "MISO", "MOSI": "MOSI", "SCK": "SCK", "NSS": "NSS", "IRQ": "IRQ"},
        ['kit.box("antenna_coil", 30.0, 30.0, 0.8, 0.0, 8.0, BT, P["plastic"], 0.2)',
         'kit.box("mfrc522_chip", 7.0, 7.0, 1.0, 0.0, -10.0, BT, P["ic"], 0.1)'],
        [("antenna", 0.0, 8.0, BT + 0.8), ("mfrc522", 0.0, -10.0, BT + 1.0)]),
    data=dict(
        name="Joy-IT SBC-RFID-RC522 RFID reader (MFRC522)", category="module",
        summary="An MFRC522 RFID reader for Mifare cards and tags at 13.56 MHz, talking SPI. It is a 3.3 V board, so it needs a level shifter on its signal lines when used with a 5 V Uno.",
        interfaces=["SPI"], camera=CAM,
        specs=[["Supply voltage", "DC 3,3 V (datasheet; overview table)"],
               ["Logic level", "3,3 V (datasheet)"],
               ["Frequency", "13.56 MHz (manual)"],
               ["Communication", "SPI (manual)"],
               ["RFID protocol", "Mifare (manual)"],
               ["Operating temperature", "-25 bis 85 C (datasheet)"]],
        pins=[P_("VCC", "VCC", "power", "Supply, 3,3 V (manual pin 1, datasheet supply voltage 3,3 V).", accepts=[3.3, 3.3]),
              P_("RST", "RST", "input", "Reset input (manual pin 2). It is a 3.3 V input, so do not drive it from a 5 V pin."),
              P_("GND", "GND", "gnd", "Ground (manual pin 3)."),
              P_("MISO", "MISO", "sig_out", "SPI data out from the reader to the Uno (manual pin 4). Its level is 3.3 V.", drives_v=3.3),
              P_("MOSI", "MOSI", "sig_in", "SPI data in to the reader (manual pin 5). Its input is 3.3 V logic."),
              P_("SCK", "SCK", "sig_in", "SPI clock in (manual pin 6). Its input is 3.3 V logic."),
              P_("NSS", "NSS", "sig_in", "SPI chip select, active low (manual pin 7). Its input is 3.3 V logic."),
              P_("IRQ", "IRQ", "sig_out", "Interrupt output (manual pin 8). The datasheet gives no level for it; drives_v is the 3.3 V logic level.", drives_v=3.3)],
        parts=[part("antenna", "Antenna coil", "The printed coil on the board that makes the 13.56 MHz field. Drawn as a flat board."),
               part("mfrc522", "MFRC522 chip", "The RFID reader chip (manual: MFRC522). Drawn as a simple chip.")],
        gotchas=["The board is a 3,3 V part. Do not connect its SPI or RST pins to the Uno's 5 V output without a level shifter.",
                 "The wiring here connects only power and ground. The SPI wires are left open on purpose; add a level shifter before connecting them.",
                 "The manual gives the pin order (1 VCC to 8 IRQ). Check the pins on your board before you connect the header."],
        model_notes="Pin order (VCC, RST, GND, MISO, MOSI, SCK, NSS, IRQ) is from the Pin Assignment picture in Joy-IT's manual. The 3,3 V supply and logic level, 13.56 MHz, SPI and Mifare are from the datasheet and manual. The board size and the antenna are placed by eye (the PDF has no dimensions). The sketch uses the MFRC522 library from Arduino Library Manager.",
        sources=[src("SBC-RFID-RC522/SBC-RFID-RC522_Manual_2024-04-23.pdf", "Joy-IT SBC-RFID-RC522 manual", "pin assignment (1 VCC ... 8 IRQ), 13.56 MHz, SPI, Mifare"),
                 src("SBC-RFID-RC522/SBC-RFID-RC522_Datasheet_2023-09-11.pdf", "Joy-IT SBC-RFID-RC522 datasheet", "specs (supply voltage 3,3 V, logic level 3,3 V, operating temperature -25 bis 85 C)")],
        code=dict(title="Read an RFID card UID with the MFRC522 library", fqbn="arduino:avr:uno", libraries=["MFRC522"]),
        wiring=[U("VCC", "3V3"), U("GND", "GND_1")],
    )))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
