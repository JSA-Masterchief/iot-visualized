"""Batch: Joy-IT modules, part 4 (round 15, group joyit).

Pin orders come from Joy-IT's own PDFs (the Equipment/Device Overview picture, the board photo or the pin table);
numbers are quoted from Joy-IT's datasheet/manual text. Outlines are placed by eye where the PDF has no board size.

    python tools/gen/batch_joyit_3.py      (from tools/gen; writes components/<id>/)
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
CAVEAT = " This is Joy-IT's version of the module; clones from other sellers may use a different pin order."


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def W_(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def src(path, label, used):
    return S(label, JOY + path, used)


def module(doc, W, H, rows, body, anchors, holes=()):
    """PCB W x H centred on the origin. rows = [(pin ids, x0, y, direction, label_side, label_text)]."""
    L = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f"fam.board({W}, {H}, BT, {BLACK}, holes={list(holes)!r}, hole_r=1.6)"]
    for pins, x0, y, d, side, lab in rows:
        L.append(f"fam.header_row({list(pins)!r}, {x0:.2f}, {y:.2f}, BT, direction={d!r}, label_side={side}, label_text={lab!r})")
    L += body
    for pid, x, yy, z in anchors:
        L.append(f'kit.part_anchor("{pid}", {x}, {yy}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def bottom_row(pins, H, labels):
    """One header row along the -Y edge, pins in the order given."""
    return [(pins, -(len(pins) - 1) * 1.27, -H / 2 + 2.6, "x", 1, labels)]


def box(name, w, h, d, x, y, mat, bevel=0.1):
    return f'kit.box("{name}", {w}, {h}, {d}, {x}, {y}, BT, P["{mat}"], {bevel})'


PARTS = []


def add(cid, sketch, sk, doc, W, H, rows, body, anchors, data, holes=()):
    PARTS.append(dict(cid=cid, sketch=sketch, sk=sk, build=module(doc, W, H, rows, body, anchors, holes), data=data))


def labels_of(pins):
    return {p["id"]: p["name"] for p in pins}


# ---------------------------------------------------------------- 1. SBC-LCD16x2
LCD_SKETCH = r"""
// Show text on the SBC-LCD16x2 (I2C backpack, HD44780). Joy-IT's example uses the LiquidCrystal_I2C library.
// The backpack answers at 0x27 or 0x3F depending on its jumpers (Joy-IT manual): change the address if nothing shows.
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

void setup() {
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("joy-IT");
  lcd.setCursor(0, 1);
  lcd.print("I2C Serial LCD");
}

void loop() {
}
"""
_p = [P_("GND", "GND", "gnd", "Ground (manual: GND to GND)."),
      P_("VCC", "VCC", "power", "Supply, 5 V (manual: 5 V to VCC; datasheet: logic 3.3 V and 5 V with a 5 V supply).", accepts=[5.0, 5.0]),
      P_("SDA", "SDA", "io", "I2C data (manual: Uno A4)."),
      P_("SCL", "SCL", "sig_in", "I2C clock (manual: Uno A5).")]
add("joyit-lcd16x2", "lcd16x2_hello", LCD_SKETCH,
    "Joy-IT SBC-LCD16x2 I2C 16x2 character LCD. Units: mm. Z up, board bottom at z=0.\n"
    "Overall size 80 x 36 mm is from the datasheet (height 17 mm with the backpack). The four-pin header GND, VCC, SDA, SCL is the order\n"
    "of the manual's connection table. The glass window and the backpack are simple boxes placed by eye.",
    80.0, 36.0, [(["GND", "VCC", "SDA", "SCL"], -36.5, -36 / 2 + 2.6, "x", 1, {"GND": "GND", "VCC": "VCC", "SDA": "SDA", "SCL": "SCL"})],
    [box("lcd_glass", 64.0, 14.0, 6.0, 0.0, 4.0, "ic", 0.2), box("i2c_backpack", 38.0, 6.0, 1.5, 0.0, -9.0, "silk", 0.0)],
    [("lcd_glass", 0.0, 4.0, BT + 6.0), ("pcf8574at_backpack", 0.0, -9.0, BT + 1.5)],
    dict(name="Joy-IT SBC-LCD16x2 I2C serial 16x2 LCD", category="display",
         summary="A 16 x 2 character blue-backlight LCD with an I2C backpack, so it needs only four wires.",
         interfaces=["I2C"], camera=CAM,
         specs=[["Display size", "2,6 inch (datasheet)"], ["Characters", "16x2 characters (datasheet)"], ["Backlight", "Blue (datasheet)"],
                ["Adapter chip", "PCF8574AT (datasheet)"], ["Industry standard", "HD44780 (datasheet)"],
                ["Logic level", "3.3 V & 5 V (with a voltage supply of 5 V) (datasheet)"], ["Dimensions", "80 x 36 x 17 mm (datasheet)"], ["Weight", "36 g (datasheet)"]],
         pins=_p,
         parts=[part("lcd_glass", "LCD glass", "The 16 x 2 character display (HD44780 compatible)."),
                part("pcf8574at_backpack", "I2C backpack", "The soldered adapter board with the PCF8574AT chip; it also carries the contrast potentiometer and the backlight jumper (manual).")],
         gotchas=["Joy-IT's sketch tries address 0x27 and notes 0x3F as the alternative: if the screen stays blank, change the address (manual).",
                  "The contrast potentiometer on the back sets the contrast: if you see only blocks or nothing, turn it (manual).",
                  "Removing the jumper on the back switches the backlight off permanently (manual).",
                  "Power it from 5 V; the datasheet's 3.3 V and 5 V logic levels apply with a 5 V supply."],
         model_notes="Pin order (GND, VCC, SDA, SCL) is the manual's connection table (page 2). Specs and the 80 x 36 x 17 mm size are from the datasheet. The glass and backpack are placed by eye." + CAVEAT,
         sources=[src("SBC-LCD16x2/SBC-LCD16x2_Manual_2024-03-13.pdf", "Joy-IT SBC-LCD16x2 manual", "Arduino wiring table (GND, VCC, SDA A4, SCL A5), addresses 0x27/0x3F, potentiometer and jumper"),
                  src("SBC-LCD16x2/SBC-LCD16x2_Datasheet-EN_2026-11-05.pdf", "Joy-IT SBC-LCD16x2 datasheet", "specs (2,6 inch, 16x2, blue, PCF8574AT, HD44780, logic level, dimensions, weight)")],
         code=dict(title="Print two lines on the 16x2 LCD", fqbn="arduino:avr:uno", libraries=["LiquidCrystal I2C"]),
         wiring=[W_("GND", "GND_1"), W_("VCC", "5V"), W_("SDA", "SDA"), W_("SCL", "SCL")]))

# ---------------------------------------------------------------- 2. SBC-PIR
PIR_SKETCH = r"""
// Read the SBC-PIR motion sensor on pin 2 (Joy-IT Arduino example: Sig to pin 2).
void setup() {
  pinMode(2, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int motion = digitalRead(2);
  digitalWrite(LED_BUILTIN, motion);
  Serial.println(motion == HIGH ? "Movement detected" : "No movement detected");
  delay(1000);
}
"""
_p = [P_("SIG", "Sig", "sig_out", "Signal pin (manual Device Overview: 1 Signal pin). HIGH when movement is detected (manual example).", drives_v="vcc"),
      P_("NC", "NC", "nc", "Not connected (manual Device Overview: 2 NC)."),
      P_("VCC", "VCC", "power", "Supply, 3 - 5 V (manual: 3 - 5 V; datasheet supply voltage 3 - 5 V).", accepts=[3.0, 5.0]),
      P_("GND", "GND", "gnd", "Ground (manual: 4 GND pin).")]
add("joyit-pir", "read_pir", PIR_SKETCH,
    "Joy-IT SBC-PIR infrared motion sensor. Units: mm. Z up, board bottom at z=0.\n"
    "Board 21 x 40 mm is from the datasheet. Pin order Sig, NC, VCC, GND is the numbering 1-4 in the manual's Device Overview. The\n"
    "dome lens and the potentiometer are simple shapes placed by eye.",
    21.0, 40.0, bottom_row(["SIG", "NC", "VCC", "GND"], 40.0, {"SIG": "Sig", "NC": "NC", "VCC": "VCC", "GND": "GND"}),
    ['kit.dome("fresnel", 9.0, 0.0, 7.0, BT, P["white"], 1.0)', box("pot", 5.0, 5.0, 4.0, 5.0, -4.0, "pcb_blue", 0.2)],
    [("pir_lens", 0.0, 7.0, BT + 9.0), ("pot_range", 5.0, -4.0, BT + 4.0)],
    dict(name="Joy-IT SBC-PIR infrared motion sensor", category="sensor",
         summary="A PIR motion detector with a Fresnel lens: 120 degree detection angle, a digital output and a range potentiometer.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Sensor type", "PIR motion sensor (datasheet)"], ["Functional principle", "Pyroelectric infrared rays (datasheet)"], ["Supply voltage", "3 - 5 V (datasheet)"],
                ["Detector chip on module", "BIS0001 (datasheet)"], ["Detection angle", "120 degrees (datasheet)"], ["Detection range", "max. 6 m (3 m typical) (datasheet)"],
                ["Operating temperature", "-10 - 70 C (datasheet)"], ["Dimensions", "21 x 40 x 19 mm (datasheet)"], ["Weight", "6 g (datasheet)"]],
         pins=_p,
         parts=[part("pir_lens", "Fresnel lens", "The white dome that focuses infrared onto the pyroelectric sensor."),
                part("pot_range", "Range potentiometer", "Sets the detection range steplessly (datasheet); turn clockwise to increase sensitivity (manual).")],
         gotchas=["The manual's pin 2 is NC: leave it unconnected and do not count pins from the wrong end.",
                  "Turn the potentiometer clockwise for more sensitivity, anticlockwise for less (manual).",
                  "The datasheet range is up to 6 m, 3 m typical; the sensor needs a moment after power-up before readings settle.",
                  "The manual's Raspberry Pi wiring uses 3,3 V on VCC; the Arduino example uses +5 V."],
         model_notes="Pin order (Sig, NC, VCC, GND) is the numbering 1-4 in the manual's Device Overview (page 2). Specs and the 21 x 40 x 19 mm size are from the datasheet. The output level is assumed to follow the supply (the PDFs do not state it). The lens and potentiometer are placed by eye." + CAVEAT,
         sources=[src("SBC-PIR/SBC-PIR_Manual_2024-04-16.pdf", "Joy-IT SBC-PIR manual", "Device Overview pin table (Signal, NC, VCC, GND), Arduino and Raspberry Pi wiring"),
                  src("SBC-PIR/SBC-PIR_Datasheet-EN_2026-12-30.pdf", "Joy-IT SBC-PIR datasheet", "specs (3 - 5 V, BIS0001, 120 degrees, range, temperature, dimensions)")],
         code=dict(title="Read the PIR sensor on pin 2", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("SIG", "D2"), W_("VCC", "5V"), W_("GND", "GND_1")]))

# ---------------------------------------------------------------- 3. COM-KY012APB
BUZ_SKETCH = r"""
// Sound the KY-012 active buzzer on pin 13 for 4 s, then stay silent for 2 s (Joy-IT Arduino example).
int Buzzer = 13;

void setup() {
  pinMode(Buzzer, OUTPUT);
}

void loop() {
  digitalWrite(Buzzer, HIGH);
  delay(4000);
  digitalWrite(Buzzer, LOW);
  delay(2000);
}
"""
_p = [P_("SIG", "S", "sig_in", "Signal. Apply 3 - 5 V between S and the ground pin and the buzzer sounds (manual)."),
      P_("MID", "(middle)", "nc", "Unlabelled middle pin. The manual and datasheet connect only S and the ground pin."),
      P_("GND", "-", "gnd", "Ground (manual: GND to the - pin).")]
add("joyit-ky-012", "buzzer_beep", BUZ_SKETCH,
    "Joy-IT KY-012 active piezo buzzer module (COM-KY012APB). Units: mm. Z up, board bottom at z=0.\n"
    "Board 15 x 25 mm is from the datasheet (height 12 mm). Three-pin header S, middle, - as printed on the board in the manual picture.\n"
    "The buzzer can is a simple cylinder.",
    15.0, 25.0, bottom_row(["SIG", "MID", "GND"], 25.0, {"SIG": "S", "MID": "", "GND": "-"}),
    ['kit.cyl("buzzer_can", 5.5, 10.4, 0.0, 3.0, BT, P["ic"], 32)'],
    [("piezo_buzzer", 0.0, 3.0, BT + 10.4)],
    dict(name="Joy-IT KY-012 active piezo buzzer module", category="output",
         summary="An active piezo buzzer on a three-pin module. It has its own oscillator, so a HIGH level on S makes a fixed tone.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Function", "Generates a tone when voltage is applied (datasheet)"], ["Operating voltage", "3 - 5.5 V DC (datasheet)"],
                ["Minimum sound output", "85 dB (datasheet)"], ["Resonance frequency", "2500 Hz +- 300 Hz (datasheet)"],
                ["Overall dimensions", "15 x 25 x 12 mm (datasheet)"]],
         pins=_p, parts=[part("piezo_buzzer", "Active piezo buzzer", "The round buzzer with a built-in oscillator (manual: active piezo buzzer).")],
         gotchas=["It is an active buzzer: it plays one fixed tone (resonance 2500 Hz +- 300 Hz) whenever S is HIGH. Changing the pulse frequency does not change the pitch.",
                  "Only S and the - pin are used (manual). The middle pin is unlabelled and not part of Joy-IT's wiring.",
                  "The sound output is at least 85 dB: expect it to be loud at close range."],
         model_notes="Pin order (S, middle, -) is read from the board picture in the manual (page 2). Specs and the 15 x 25 x 12 mm size are from the datasheet. The buzzer can is placed by eye." + CAVEAT,
         sources=[src("COM-KY012APB/COM-KY012APB_Manual_2024-05-06.pdf", "Joy-IT KY-012 manual (COM-KY012APB)", "Equipment Overview picture (S, -), Arduino wiring (S to pin 13)"),
                  src("COM-KY012APB/COM-KY012APB_Datasheet-EN_2026-12-03.pdf", "Joy-IT KY-012 datasheet (COM-KY012APB)", "specs (3 - 5.5 V DC, 85 dB, 2500 Hz, dimensions)")],
         code=dict(title="Beep the KY-012 on pin 13", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("SIG", "D13"), W_("GND", "GND_1")]))

# ---------------------------------------------------------------- 4. COM-KY019RM
RLY_SKETCH = r"""
// Switch the KY-019 relay on pin 10 every second (Joy-IT Arduino example).
// HIGH closes COM to NO. Keep the load side wired only by someone qualified: mains is dangerous.
int relay = 10;
int delayTime = 1;

void setup() {
  pinMode(relay, OUTPUT);
}

void loop() {
  digitalWrite(relay, HIGH);
  delay(delayTime * 1000);
  digitalWrite(relay, LOW);
  delay(delayTime * 1000);
}
"""
_p = [P_("SIG", "S", "sig_in", "Control input. HIGH switches the relay: COM is joined to NO (manual example, pin 10)."),
      P_("VCC", "+", "power", "Supply, 5 V (datasheet operating voltage 5 V).", accepts=[5.0, 5.0]),
      P_("GND", "-", "gnd", "Ground."),
      P_("NC", "NC", "lead", "Normally closed contact: joined to COM when the relay is off (manual).", warn=True),
      P_("COM", "COM", "lead", "Common contact, the shared point of the switched current (manual).", warn=True),
      P_("NO", "NO", "lead", "Normally open contact: joined to COM when the relay is on (manual).", warn=True)]
add("joyit-ky-019", "relay_toggle", RLY_SKETCH,
    "Joy-IT KY-019 5 V relay module (COM-KY019RM). Units: mm. Z up, board bottom at z=0.\n"
    "Board 26 x 38 mm is from the datasheet (height 18 mm). Header S, +, - along one edge; the NC, COM, NO screw terminal along the\n"
    "opposite edge (board silk). The relay is a blue box placed by eye.",
    26.0, 38.0, bottom_row(["SIG", "VCC", "GND"], 38.0, {"SIG": "S", "VCC": "+", "GND": "-"}) +
    [(["NC", "COM", "NO"], -2.54, 38 / 2 - 4.0, "x", -1, {"NC": "NC", "COM": "COM", "NO": "NO"})],
    [box("relay_body", 15.5, 19.0, 15.0, 0.0, 0.0, "pcb_blue", 0.3)], [("relay", 0.0, 0.0, BT + 15.0)],
    dict(name="Joy-IT KY-019 5 V relay module", category="module",
         summary="A single 5 V relay on a small board. A HIGH level on S switches a load of up to 5 A at 30 V DC or 50 V AC.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Function", "Switching higher voltages via a 5 V output (datasheet)"], ["Operating voltage", "5 V (datasheet)"],
                ["Max. switching load", "5 A / 50 V AC; 5 A / 30 V DC (datasheet)"], ["Overall dimensions", "26 x 38 x 18 mm (datasheet)"]],
         pins=_p, parts=[part("relay", "Relay", "The relay itself. The rating printed on it applies to the component only, not to the whole board (datasheet).")],
         gotchas=["Joy-IT limits the module to 5 A at 50 V AC or 30 V DC, even though the number printed on the relay is higher (datasheet and manual).",
                  "The rating printed on the relay applies only to the component, not to the whole board: follow the limits in Joy-IT's datasheet.",
                  "NO and NC describe the state without power: with S LOW, COM is joined to NC; with S HIGH, to NO (manual).",
                  "The NC, COM, NO contacts are electrically isolated from the logic side of the module only through the relay: never connect mains unless you are qualified."],
         model_notes="Pin order (S, +, -) and the NC, COM, NO terminal are read from the board picture in the manual (page 2). Specs and the 26 x 38 x 18 mm size are from the datasheet. The relay body is placed by eye. The manual's picture labels the left and right terminal both NO; the board silk reads NC, COM, NO, which is also how the manual describes the contacts." + CAVEAT,
         sources=[src("COM-KY019RM/COM-KY019RM_Manual_2024-05-13.pdf", "Joy-IT KY-019 manual (COM-KY019RM)", "Equipment Overview picture (S, +, -, NO, COM, NC), Arduino wiring to pin 10"),
                  src("COM-KY019RM/COM-KY019RM_Datasheet-EN_2026-12-03.pdf", "Joy-IT KY-019 datasheet (COM-KY019RM)", "specs (5 V, 5 A / 50 V AC, 5 A / 30 V DC, dimensions)")],
         code=dict(title="Click the KY-019 relay on pin 10", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("SIG", "D10"), W_("VCC", "5V"), W_("GND", "GND_1")]))

# ---------------------------------------------------------------- 5. SEN-IR01
IR_SKETCH = r"""
// Read the SEN-IR01 infrared distance sensor on A0 (Joy-IT example, same conversion formula).
float getDistance() {
  int value = analogRead(A0);
  float voltage = map(value, 0, 1024, 0, 5000) / 1000.0;
  return 28.153 * pow(voltage, -1.175);
}

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.print("Distance: ");
  Serial.print(getDistance());
  Serial.println(" cm");
  delay(1000);
}
"""
_p = [P_("VCC", "Vcc", "power", "Supply (manual: 5 V; datasheet supply voltage 4,5 V - 5,5 V).", accepts=[4.5, 5.5]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("DATA", "Data", "analog", "Analog output: the voltage falls as the distance rises (manual: A0 to Data).")]
add("joyit-ir01", "read_ir_distance", IR_SKETCH,
    "Joy-IT SEN-IR01 infrared distance sensor. Units: mm. Z up, board bottom at z=0.\n"
    "The module is a sensor body on a three-wire lead: size 29,5 x 13 x 13,5 mm is from the datasheet and the wire order Vcc, GND, Data is the\n"
    "manual's table. The model shows the body with a three-pin header at the end in place of the lead.",
    29.5, 13.0, [(["VCC", "GND", "DATA"], -2.54, -13 / 2 + 2.6, "x", 1, {"VCC": "Vcc", "GND": "GND", "DATA": "Data"})],
    [box("ir_window_a", 8.0, 3.0, 8.0, -8.0, 1.5, "ic", 0.2), box("ir_window_b", 8.0, 3.0, 8.0, 8.0, 1.5, "ic", 0.2)],
    [("ir_sensor", 0.0, 1.5, BT + 8.0)],
    dict(name="Joy-IT SEN-IR01 infrared distance sensor", category="sensor",
         summary="An analog infrared distance sensor for 10 - 80 cm. The output voltage falls as an object gets farther away.",
         interfaces=["Analog"], camera=CAM,
         specs=[["Measuring range", "10 cm - 80 cm (datasheet)"], ["Reaction time", "39 ms (datasheet)"], ["Supply voltage", "4,5 V - 5,5 V (datasheet)"],
                ["Current consumption", "Typ. 30 mA (datasheet)"], ["Operating temperature", "-10 to 60 C (datasheet)"], ["Dimensions", "29,5 x 13 x 13,5 mm (datasheet)"]],
         pins=_p, parts=[part("ir_sensor", "IR sensor body", "The infrared emitter and receiver housing.")],
         gotchas=["For the full range you need a reflective object such as white paper (manual).",
                  "The output is not linear: Joy-IT's sketch uses distance = 28.153 x voltage^-1.175. Calibrate it for your target.",
                  "The datasheet does not give a minimum distance below 10 cm: readings closer than that are not valid.",
                  "On a Raspberry Pi, use an ADC (the manual uses the KY-053) and a voltage translator."],
         model_notes="Pin order (Vcc, GND, Data) is the manual's connection table (page 2); the part is a sensor with a cable, so the header here only stands in for the three leads. Specs and the 29,5 x 13 x 13,5 mm size are from the datasheet. The body is placed by eye." + CAVEAT,
         sources=[src("SEN-IR01/SEN-IR01_Manual_2024-04-19.pdf", "Joy-IT SEN-IR01 manual", "Arduino wiring table (5 V to Vcc, GND, A0 to Data), distance formula, reflective object note"),
                  src("SEN-IR01/SEN-IR01_Datasheet_2021-01-21.pdf", "Joy-IT SEN-IR01 datasheet", "specs (10 cm - 80 cm, 39 ms, 4,5 V - 5,5 V, 30 mA, temperature, dimensions)")],
         code=dict(title="Read the IR distance sensor on A0", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("VCC", "5V"), W_("GND", "GND_1"), W_("DATA", "A0")]))

# ---------------------------------------------------------------- 6. SBC-SSR01
SSR_SKETCH = r"""
// Switch the four SBC-SSR01 solid state relay channels from Arduino pins 4-7, one after the other.
// A HIGH level (3.3 - 5 V) switches a channel on, LOW (0 - 2.5 V) off (Joy-IT datasheet).
// The load side is mains: only a qualified electrician may wire it.
const int CH[4] = {4, 5, 6, 7};

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(CH[i], OUTPUT);
    digitalWrite(CH[i], LOW);
  }
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(CH[i], HIGH);
    delay(5000);
    digitalWrite(CH[i], LOW);
  }
}
"""
_ctrl = ["DC_POS", "DC_NEG", "CH1", "CH2", "CH3", "CH4"]
_p = [P_("DC_POS", "DC+", "power", "Supply, 5 V DC (datasheet).", accepts=[5.0, 5.0]),
      P_("DC_NEG", "DC-", "gnd", "Ground (manual: GND to DC-)."),
      P_("CH1", "CH1", "sig_in", "Channel 1 control. HIGH (3.3 - 5 V) switches it on, 0 - 2.5 V off (datasheet)."),
      P_("CH2", "CH2", "sig_in", "Channel 2 control."), P_("CH3", "CH3", "sig_in", "Channel 3 control."), P_("CH4", "CH4", "sig_in", "Channel 4 control.")]
_loads = []
for n in range(1, 5):
    _p.append(P_(f"SW{n}_LOAD", f"SW{n} load", "lead", f"Load terminal of channel {n}: in the manual's picture the load sits between this terminal and N.", warn=True))
    _p.append(P_(f"SW{n}_P", f"SW{n} P", "lead", f"Second terminal of channel {n}: in the manual's picture it is wired to P (live).", warn=True))
    _loads += [f"SW{n}_LOAD", f"SW{n}_P"]
add("joyit-ssr01", "ssr_channels", SSR_SKETCH,
    "Joy-IT SBC-SSR01 4-channel solid state relay board. Units: mm. Z up, board bottom at z=0.\n"
    "Board 57 x 55 mm is from the datasheet (height 23 mm). The six control terminals DC+, DC-, CH1-CH4 along one edge and the eight\n"
    "load terminals SW1-SW4 along the other are placed by eye in the order of the manual's wiring picture.",
    57.0, 55.0,
    [(_ctrl, -6.35, -55 / 2 + 3.0, "x", 1, {"DC_POS": "DC+", "DC_NEG": "DC-", "CH1": "CH1", "CH2": "CH2", "CH3": "CH3", "CH4": "CH4"}),
     (_loads, -8.89, 55 / 2 - 3.0, "x", -1, {k: k.replace("_", " ") for k in _loads})],
    [box("ssr_body_" + str(i), 9.0, 18.0, 10.0, -18.0 + 12.0 * i, 0.0, "ic", 0.3) for i in range(4)],
    [("ssr_relays", 0.0, 0.0, BT + 10.0), ("ssr_fuses", 0.0, 8.0, BT + 5.0)],
    dict(name="Joy-IT SBC-SSR01 4-channel solid state relay", category="module",
         summary="Four optocoupler-isolated solid state relays on one board, each switching a mains load of up to 2 A without clicking contacts.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Type", "OMRON SSR (datasheet)"], ["Supply voltage", "5 V DC (datasheet)"], ["Max. voltage load", "240 V AC (datasheet)"],
                ["Max. current load", "2 A per relay (datasheet)"], ["Logic level", "0 - 2.5 Volt: Relay OFF; 3.3 - 5 Volt: Relay ON (datasheet)"],
                ["Operating current", "12,5 mA (datasheet)"], ["Trigger current", "2 mA (datasheet)"], ["Resistive fuse", "240 V, 2 A (datasheet)"],
                ["Dimensions", "57 x 55 x 23 mm (datasheet)"]],
         pins=_p, parts=[part("ssr_relays", "Solid state relays", "The four SSRs with optocoupler isolation."),
                         part("ssr_fuses", "Resistive fuses", "The resistive fuse on each channel (datasheet: 240 V, 2 A).")],
         gotchas=["Mains voltage: the manual says the board may only be installed by a qualified electrician. Do not wire a load yourself.",
                  "It switches alternating current only (the datasheet says 4 channel solid state relay for alternating current).",
                  "Manual limit: 100 V to 240 V AC and 2 A per channel; the manual's Raspberry Pi example drives the channels from GPIO with a 3.3 V HIGH.",
                  "Signal HIGH turns the output on (manual example). With CH LOW (0 - 2.5 V) the relay is off."],
         model_notes="Pin order: control terminals DC+, DC-, CH1, CH2, CH3, CH4 are read from the board labels in the manual's wiring picture (page 2, picture rotated by 180 degrees: labels read CH4 CH3 CH2 CH1 DC- DC+). The eight load terminals (two per channel SW1-SW4) follow the same picture with the load wired between one terminal and N and P on the other. Specs and the 57 x 55 x 23 mm size are from the datasheet. The relay bodies are placed by eye." + CAVEAT,
         sources=[src("SBC-SSR01/SBC-SSR01_Manual_2021-08-03.pdf", "Joy-IT SBC-SSR01 manual", "wiring picture and table (DC+, DC-, CH1-CH4, LOAD N/P), safety notes"),
                  src("SBC-SSR01/SBC-SSR01_Datasheet_20201208.pdf", "Joy-IT SBC-SSR01 datasheet", "specs (5 V DC, 240 V AC, 2 A, logic levels, currents, fuse, dimensions)")],
         code=dict(title="Switch the four SSR channels in turn", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("DC_POS", "5V"), W_("DC_NEG", "GND_1"), W_("CH1", "D4"), W_("CH2", "D5"), W_("CH3", "D6"), W_("CH4", "D7")]))

# ---------------------------------------------------------------- 7. SBC-OLED01.3
OLED_SKETCH = r"""
// Draw text on the SBC-OLED01.3 (SH1106, 128x64, SPI) with the Adafruit SH110X library, as Joy-IT's manual suggests.
// The display is a 3.3 V part: the manual puts COM-KY051VT level shifters between the Arduino pins and the display.
// The pin numbers below are an example; change them to match your wiring.
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SH110X.h>

#define OLED_DC 9
#define OLED_CS 10
#define OLED_RST 8

Adafruit_SH1106G display(128, 64, &SPI, OLED_DC, OLED_RST, OLED_CS);

void setup() {
  display.begin(0, true);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SH110X_WHITE);
  display.setCursor(0, 0);
  display.println("Joy-IT SBC-OLED01.3");
  display.display();
}

void loop() {
}
"""
_p = [P_("CS", "CS", "sig_in", "SPI chip select (manual wiring table)."),
      P_("DC", "DC", "sig_in", "Data/command select (manual wiring table)."),
      P_("RES", "RES", "sig_in", "Reset (manual wiring table)."),
      P_("MOSI", "MOSI", "sig_in", "SPI data in (manual wiring table)."),
      P_("CLK", "CLK", "sig_in", "SPI clock (manual wiring table)."),
      P_("VCC", "VCC", "power", "Supply, 3,3 V (datasheet operating voltage 3,3 V).", accepts=[3.3, 3.3]),
      P_("GND", "GND", "gnd", "Ground.")]
add("joyit-oled-13", "oled13_hello", OLED_SKETCH,
    "Joy-IT SBC-OLED01.3 1.3 inch OLED display (SH1106, SPI). Units: mm. Z up, board bottom at z=0.\n"
    "Board 36 x 34 mm is from the datasheet (height 12 mm). Seven-pin header CS, DC, RES, MOSI, CLK, VCC, GND is read from the board in the\n"
    "manual's wiring picture. The glass panel is a simple box placed by eye.",
    36.0, 34.0, [(["CS", "DC", "RES", "MOSI", "CLK", "VCC", "GND"], -7.62, 34 / 2 - 2.6, "x", -1, {k: k for k in ["CS", "DC", "RES", "MOSI", "CLK", "VCC", "GND"]})],
    [box("oled_panel", 30.0, 15.0, 1.2, 0.0, -2.0, "ic", 0.1)], [("oled_panel", 0.0, -2.0, BT + 1.2)],
    dict(name="Joy-IT SBC-OLED01.3 1.3 inch OLED display (SH1106, SPI)", category="display",
         summary="A 128 x 64 white OLED on a 3.3 V board with an SH1106 controller. It speaks SPI as delivered and can be re-soldered to I2C.",
         interfaces=["SPI", "I2C"], camera=CAM,
         specs=[["Interface", "SPI, solderable to I2C (datasheet)"], ["Display size", "1.3 inch (datasheet)"], ["Resolution", "128 x 64 pixels (datasheet)"],
                ["Display driver", "SH1106 (datasheet)"], ["Display type", "OLED (datasheet)"], ["Operating voltage", "3,3 V (datasheet)"],
                ["Logic level", "3,3 V (datasheet)"], ["Brightness", "100 cd/m2 (datasheet)"], ["Pixel color", "White (datasheet)"],
                ["Operating temperature", "-40 - 85 C (datasheet)"], ["Dimensions", "36 x 34 x 12 mm (datasheet)"], ["Weight", "7 g (datasheet)"]],
         pins=_p, parts=[part("oled_panel", "OLED panel", "The 1.3 inch 128 x 64 OLED glass with the SH1106 controller.")],
         gotchas=["It is a 3.3 V part with 3,3 V logic. A 5 V Arduino Uno needs level shifters (the manual uses COM-KY051VT), so no direct Uno wiring is given here.",
                  "It is delivered in SPI mode. Using I2C means moving the marked resistors on the back (manual).",
                  "The controller is an SH1106, not an SSD1306: use the Adafruit SH110X library (datasheet and manual).",
                  "In the manual's picture the OLED header is mirrored against the Arduino; follow the printed pin names."],
         model_notes="Pin order (CS, DC, RES, MOSI, CLK, VCC, GND) is read from the board labels in the manual's SPI wiring picture (page 3, rendered at 8x and rotated). Specs and the 36 x 34 x 12 mm size are from the datasheet. The glass panel is placed by eye." + CAVEAT,
         sources=[src("SBC-OLED01.3/SBC-OLED01.3_Manual_2025-10-13.pdf", "Joy-IT SBC-OLED01.3 manual", "board labels in the SPI wiring picture and table, SPI/I2C resistor note, level shifter note"),
                  src("SBC-OLED01.3/SBC-OLED01.3_Datasheet-EN_2026-12-30.pdf", "Joy-IT SBC-OLED01.3 datasheet", "specs (SH1106, 128 x 64, 3,3 V, 100 cd/m2, temperature, dimensions)")],
         code=dict(title="Print text on the 1.3 inch OLED", fqbn="arduino:avr:uno", libraries=["Adafruit SH110X", "Adafruit GFX Library"])))

# ---------------------------------------------------------------- 8. SEN-KY001TS
KY001_SKETCH = r"""
// Read the KY-001 DS18B20 temperature sensor on pin 4 (Joy-IT wiring: Signal to pin 4).
// Libraries: OneWire and DallasTemperature.
#include <OneWire.h>
#include <DallasTemperature.h>

OneWire oneWire(4);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(9600);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();
  Serial.print("Temperature: ");
  Serial.print(sensors.getTempCByIndex(0));
  Serial.println(" C");
  delay(1000);
}
"""
_p = [P_("GND", "-", "gnd", "Ground (manual table: GND)."),
      P_("VCC", "+", "power", "Supply (manual wiring: 5 V; datasheet operating voltage 3,3 V).", accepts=[3.3, 5.0]),
      P_("SIG", "S", "io", "1-Wire data line (manual table: Signal to pin 4).")]
add("joyit-ky-001", "ds18b20_read", KY001_SKETCH,
    "Joy-IT KY-001 DS18B20 temperature module (SEN-KY001TS). Units: mm. Z up, board bottom at z=0.\n"
    "Board 15 x 25 mm is from the datasheet (height 8 mm). Three-pin header -, +, S as printed on the board in the manual picture. The\n"
    "DS18B20 is a TO-92 shape placed by eye.",
    15.0, 25.0, bottom_row(["GND", "VCC", "SIG"], 25.0, {"GND": "-", "VCC": "+", "SIG": "S"}),
    ['kit.cyl("ds18b20", 2.5, 4.5, 0.0, 3.0, BT, P["ic"], 24)'], [("ds18b20_chip", 0.0, 3.0, BT + 4.5)],
    dict(name="Joy-IT KY-001 DS18B20 temperature sensor module", category="sensor",
         summary="A DS18B20 digital thermometer on a three-pin board. It talks over one data wire (1-Wire) and every chip has a unique 64-bit ID.",
         interfaces=["1-Wire"], camera=CAM,
         specs=[["Chipset", "DS18B20 (datasheet)"], ["Accuracy", "9 - 12 Bit (datasheet)"], ["Communication protocol", "1-Wire (datasheet)"],
                ["Measuring area", "-55 C - +125 C (datasheet)"], ["Measuring accuracy", "+-0.5 C from -10 C to +85 C (datasheet)"],
                ["Operating voltage", "3,3 V (datasheet)"], ["Dimensions", "15 x 25 x 8 mm (datasheet)"], ["Unique serial code", "64-bit (datasheet)"]],
         pins=_p, parts=[part("ds18b20_chip", "DS18B20", "The digital thermometer chip in a small three-lead package.")],
         gotchas=["The datasheet gives a 3,3 V operating voltage, while Joy-IT's Arduino wiring uses 5 V: both are in the sources, so check your board's supply.",
                  "Many sensors can share one data line, each with its own 64-bit serial code (datasheet).",
                  "The sketch needs the OneWire and DallasTemperature libraries (manual)."],
         model_notes="Pin order (-, +, S) is read from the board picture in the manual (page 2) and its Signal, +V, GND table. Specs and the 15 x 25 x 8 mm size are from the datasheet. The chip is placed by eye." + CAVEAT,
         sources=[src("SEN-KY001TS/SEN-KY001TS_Manual_2024-04-23.pdf", "Joy-IT KY-001 manual (SEN-KY001TS)", "board picture (-, +, S), wiring table (Signal pin 4, +V 5V, GND), libraries"),
                  src("SEN-KY001TS/SEN-KY001TS_Datasheet_2023-09-05.pdf", "Joy-IT KY-001 datasheet (SEN-KY001TS)", "specs (DS18B20, 1-Wire, range, accuracy, 3,3 V, 64-bit code, dimensions)")],
         code=dict(title="Read the DS18B20 on pin 4", fqbn="arduino:avr:uno", libraries=["OneWire", "DallasTemperature"]),
         wiring=[W_("GND", "GND_1"), W_("VCC", "5V"), W_("SIG", "D4")]))

# ---------------------------------------------------------------- 9. SEN-KY003HMS
KY003_SKETCH = r"""
// Read the KY-003 Hall sensor (A3144) on pin 7 (Joy-IT Arduino example). LOW means a magnetic field is detected.
int Digital_Input = 7;

void setup() {
  pinMode(Digital_Input, INPUT);
  Serial.begin(9600);
}

void loop() {
  int Digital = digitalRead(Digital_Input);
  Serial.print("Magnetic field");
  Serial.println(Digital == 1 ? " not detected" : " detected");
  delay(1000);
}
"""
_p = [P_("GND", "-", "gnd", "Ground (manual: GND -)."),
      P_("VCC", "+", "power", "Supply (manual: VCC + to 5 V; datasheet supply voltage 4,5 - 24 V).", accepts=[4.5, 24.0]),
      P_("SIG", "S", "sig_out", "Signal, active low: switches to LOW in a magnetic field (datasheet). The manual adds a pull-up of about 10 kOhm to 5 V.", drives_v="vcc")]
add("joyit-ky-003", "hall_read", KY003_SKETCH,
    "Joy-IT KY-003 Hall magnetic field sensor (SEN-KY003HMS, A3144). Units: mm. Z up, board bottom at z=0.\n"
    "Board 30 x 15 mm is from the datasheet (height 7 mm). Three-pin header -, +, S as printed on the board in the manual picture. The\n"
    "A3144 is a TO-92 shape placed by eye.",
    30.0, 15.0, bottom_row(["GND", "VCC", "SIG"], 15.0, {"GND": "-", "VCC": "+", "SIG": "S"}),
    ['kit.cyl("a3144", 2.5, 4.5, 0.0, 1.5, BT, P["ic"], 24)', box("status_led", 3.0, 1.5, 0.8, 8.0, 1.5, "red", 0.0)],
    [("hall_sensor", 0.0, 1.5, BT + 4.5), ("status_led", 8.0, 1.5, BT + 0.8)],
    dict(name="Joy-IT KY-003 Hall magnetic field sensor (A3144)", category="sensor",
         summary="A digital Hall switch: the output goes LOW and a status LED lights when a magnet is near.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Supply voltage", "4,5 - 24 V (datasheet)"], ["Chip set", "A3144 (datasheet)"], ["Logic", "Active-low (datasheet)"],
                ["Special features", "Integrated status led (datasheet)"], ["Colour", "Black (datasheet)"], ["Dimensions", "30 x 15 x 7 mm (datasheet)"]],
         pins=_p,
         parts=[part("hall_sensor", "A3144 Hall sensor", "The Hall switch chip (datasheet: A3144)."),
                part("status_led", "Status LED", "Lights when a magnetic field is detected (datasheet).")],
         gotchas=["The output is active low: 1 means no magnet, 0 means a field is detected (manual sketch).",
                  "The manual recommends a pull-up resistor of about 10 kOhm between the signal line and 5 V.",
                  "Only one pole polarity switches a Hall switch: try turning the magnet around if nothing happens."],
         model_notes="Pin order (-, +, S) is read from the board picture in the manual (page 2) and its Arduino table. Specs and the 30 x 15 x 7 mm size are from the datasheet. The chip and LED are placed by eye." + CAVEAT,
         sources=[src("SEN-KY003HMS/SEN-KY003HMS_Manual_2024-04-24.pdf", "Joy-IT KY-003 manual (SEN-KY003HMS)", "board picture, Arduino table (GND, 5 V, pin 7), pull-up advice, example sketch"),
                  src("SEN-KY003HMS/SEN-KY003HMS_Datasheet_2023-08-25.pdf", "Joy-IT KY-003 datasheet (SEN-KY003HMS)", "specs (4,5 - 24 V, A3144, active-low, status LED, dimensions)")],
         code=dict(title="Detect a magnet on pin 7", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("GND", "GND_1"), W_("VCC", "5V"), W_("SIG", "D7")]))

# ---------------------------------------------------------------- 10. SEN-KY054
KY054_SKETCH = r"""
// Read the KY-054 phototransistor module on A5 (Joy-IT Arduino wiring: Signal to A5).
// More light gives a different output voltage; the module has a fixed 10 kOhm resistor in the circuit.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A5);
  Serial.print("brightness reading: ");
  Serial.print(raw);
  Serial.print("  (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.println(" V)");
  delay(500);
}
"""
_p = [P_("SIG", "S", "analog", "Analog output voltage, not above the supply voltage (datasheet). Manual: Signal to A5."),
      P_("VCC", "+", "power", "Supply (manual: +V to 5 V; datasheet supply voltage 1.8 - 5 V).", accepts=[1.8, 5.0]),
      P_("GND", "-", "gnd", "Ground (manual: GND).")]
add("joyit-ky-054", "phototransistor_read", KY054_SKETCH,
    "Joy-IT KY-054 phototransistor module (SEN-KY054, HLPT550B5H5). Units: mm. Z up, board bottom at z=0.\n"
    "Board 28 x 15 mm is from the datasheet (height 7 mm). Three-pin header S, +, - as drawn on the board in the manual picture. The\n"
    "phototransistor is a simple cylinder placed by eye.",
    28.0, 15.0, bottom_row(["SIG", "VCC", "GND"], 15.0, {"SIG": "S", "VCC": "+", "GND": "-"}),
    ['kit.cyl("phototransistor", 2.5, 5.0, 0.0, 2.0, BT, P["white"], 24)'], [("phototransistor", 0.0, 2.0, BT + 5.0)],
    dict(name="Joy-IT KY-054 phototransistor module (HLPT550B5H5)", category="sensor",
         summary="An NPN phototransistor with a fixed resistor that gives an analog output voltage that follows the light level.",
         interfaces=["Analog"], camera=CAM,
         specs=[["Model", "Phototransistor (datasheet)"], ["Chipset", "HLPT550B5H5 (datasheet)"], ["Sensor type", "analog brightness output (datasheet)"],
                ["Supply voltage", "1.8 - 5 V (datasheet)"], ["Fixed known resistance", "10 kOhm (datasheet)"], ["Output voltage", "<= Supply voltage (datasheet)"],
                ["Operating temperature", "-25 to 70 C (datasheet)"], ["Dimensions", "28 x 15 x 7 mm (datasheet)"], ["Weight", "2 g (datasheet)"]],
         pins=_p, parts=[part("phototransistor", "Phototransistor", "The NPN phototransistor HLPT550B5H5 (datasheet).")],
         gotchas=["The output is an analog voltage, so use an analog input (A5 in Joy-IT's example). On a Raspberry Pi you need the KY-053 ADC (manual).",
                  "Supply and ADC reference should match: the output never exceeds the supply voltage (datasheet).",
                  "The pin order here is S, +, - (signal on the left): do not wire it as -, +, S like the KY-001."],
         model_notes="Pin order (S, +, -) is read from the board picture in the manual (page 2): S on the left, - on the right. Specs and the 28 x 15 x 7 mm size are from the datasheet. The phototransistor is placed by eye." + CAVEAT,
         sources=[src("SEN-KY054/SEN-KY054_Manual_2024-11-04.pdf", "Joy-IT KY-054 manual", "board picture (S, +V, GND), Arduino table (GND, 5 V, A5 to Signal)"),
                  src("SEN-KY054/SEN-KY054_Datasheet_2024-10-28.pdf", "Joy-IT KY-054 datasheet", "specs (HLPT550B5H5, 1.8 - 5 V, 10 kOhm, temperature, dimensions)")],
         code=dict(title="Read the phototransistor on A5", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("SIG", "A5"), W_("VCC", "5V"), W_("GND", "GND_1")]))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
