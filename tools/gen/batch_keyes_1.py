"""Batch: Keyestudio modules, part 1 (round 15, group keyestudio).

Every module page is on wiki.keyestudio.com. Pin names come from the wiki's pin text where it gives one, otherwise from
the labels printed on the module photo on that page (read at full size). Where the photo labels are the only source, the
pin order is the order of the labels on the photo. Specs and numbers are quoted from the wiki's own text. The wiki gives
no board size for most modules, so the outlines are placed by eye and marked so in model_notes.

    python tools/gen/batch_keyes_1.py      (from tools/gen; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.keyestudio.com/"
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


def src(page, label, used):
    return S(label, WIKI + page, used)


def header_module(doc, W, H, pins, labels, body, anchors, holes=()):
    """A PCB W x H centred on the origin with one 2.54 mm header row along the -Y edge (pins in the order given),
    body shapes, then the part anchors. Header x positions are centred; label text comes from `labels`."""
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

PARTS = []

# ---------------------------------------------------------------- 1. Ks0061 1602 I2C LCD
PARTS.append(dict(
    cid="keyestudio-1602-i2c", sketch="scan_i2c", sk=I2C_SCAN,
    build=header_module(
        "Keyestudio 1602 I2C LCD module (Ks0061). Units: mm. Z up, board bottom at z=0.\n"
        "The wiki gives no board size, so the 80 x 36 mm outline is placed by eye. The four-pin header order is the order\n"
        "the wiki's pinout text lists: GND, VCC, SDA, SCL. The LCD window and I2C backpack chip are simple shapes.",
        80.0, 36.0, ["GND", "VCC", "SDA", "SCL"], {"GND": "GND", "VCC": "VCC", "SDA": "SDA", "SCL": "SCL"},
        ['kit.box("lcd_glass", 62.0, 16.0, 1.2, 0.0, 3.0, BT, P["plastic"], 0.3)',
         'kit.box("lcd_frame", 70.0, 26.0, 2.6, 0.0, 3.0, BT, P["steel"], 0.3)',
         'kit.box("i2c_ic", 4.0, 4.0, 1.0, 26.0, -6.0, BT, P["ic"], 0.1)'],
        [("lcd_panel", 0.0, 3.0, BT + 3.0), ("i2c_backpack", 26.0, -6.0, BT + 1.2)],
        holes=[(-35.0, 14.0), (35.0, 14.0)]),
    data=dict(
        name="Keyestudio 1602 I2C LCD module (Ks0061)", category="display",
        summary="A 16 x 2 character LCD with a blue background and white text, driven over I2C. It saves five pins compared with a parallel 1602, and it has a contrast pot on the back.",
        interfaces=["I2C"], camera=CAM,
        specs=[["I2C address", "0x27 (wiki)"],
               ["Supply voltage", "5 V (wiki)"],
               ["Display", "16 characters x 2 lines, blue background, white characters (wiki)"],
               ["I2C pins on the Uno", "SDA on A4, SCL on A5 (wiki)"],
               ["Contrast", "adjustable by the blue potentiometer on the back (wiki)"]],
        pins=[P_("GND", "GND", "gnd", "Ground (wiki pinout text: 'GND: a pin that connects to ground')."),
              P_("VCC", "VCC", "power", "Power, 5 V (wiki pinout text: '+5V power supply'; specification: supply voltage 5V).", accepts=[5.0, 5.0]),
              P_("SDA", "SDA", "io", "I2C data (wiki pinout text: connects to analog port A4 on an Uno)."),
              P_("SCL", "SCL", "io", "I2C clock (wiki pinout text: connects to analog port A5 on an Uno).")],
        parts=[part("lcd_panel", "16 x 2 LCD panel", "The character display. The wiki gives 16 characters by 2 lines, blue background and white characters."),
               part("i2c_backpack", "I2C backpack chip", "The chip on the back that turns the I2C bus into the parallel LCD signals. Drawn as a simple chip.")],
        gotchas=["The wiki gives the I2C address as 0x27. Some backpacks ship with 0x3F; run the scan to see which one this board answers to.",
                 "The contrast potentiometer is on the back. If the text is blank or solid, turn it before you assume the wiring is wrong.",
                 "The wiki's pinout lists the four pins as GND, VCC, SDA and SCL. Connect SDA and SCL to the Uno's I2C pins, not to any spare digital pin."],
        model_notes="The pin names and order follow the wiki's pinout text. The 5 V supply and the 0x27 address are from the wiki specification. The wiki gives no board size and no pin numbers, so the 80 x 36 mm outline, the LCD panel and the backpack chip are placed by eye.",
        sources=[src("Ks0061_keyestudio_1602_I2C_Module", "Keyestudio wiki: Ks0061 1602 I2C module", "specs (0x27, 5 V, 16 x 2, blue/white), pinout text (GND, VCC, SDA, SCL; A4/A5)")],
        code=dict(title="Scan the I2C bus for the LCD (0x27)", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
    )))

# ---------------------------------------------------------------- 2. Ks0064 HT16K33 8x8 matrix
PARTS.append(dict(
    cid="keyestudio-ht16k33-8x8", sketch="scan_i2c", sk=I2C_SCAN,
    build=header_module(
        "Keyestudio I2C 8x8 LED matrix module with HT16K33 driver (Ks0064). Units: mm. Z up, board bottom at z=0.\n"
        "Pin order is the order of the photo labels on the wiki Pinout picture: SCL, SDA, GND, VCC. The board size is not on\n"
        "the wiki, so the 40 x 26 mm outline is placed by eye. The 8x8 LED matrix and the HT16K33 chip are simple shapes.",
        40.0, 26.0, ["SCL", "SDA", "GND", "VCC"], {"SCL": "SCL", "SDA": "SDA", "GND": "GND", "VCC": "VCC"},
        ['kit.box("matrix", 20.0, 20.0, 3.0, 0.0, 3.0, BT, P["plastic"], 0.2)',
         'kit.box("ht16k33", 9.0, 4.0, 1.4, 12.0, -2.0, BT, P["ic"], 0.1)'],
        [("matrix_display", 0.0, 3.0, BT + 3.0), ("driver_chip", 12.0, -2.0, BT + 1.4)]),
    data=dict(
        name="Keyestudio I2C 8x8 LED matrix (HT16K33, Ks0064)", category="display",
        summary="An 8 x 8 red LED dot matrix on a board with an HT16K33 driver chip. The Uno talks to it over I2C, so it uses two signal pins and no multiplexing.",
        interfaces=["I2C"], camera=CAM,
        specs=[["Input voltage", "5 V (wiki Parameters)"],
               ["Rated input frequency", "400 kHz (wiki Parameters; I2C clock)"],
               ["Input power", "2.5 W (wiki Parameters)"],
               ["Input current", "500 mA (wiki Parameters)"],
               ["Driver chip", "HT16K33 (photo label on the wiki Pinout picture)"]],
        pins=[P_("SCL", "SCL", "io", "I2C clock. Connect to the Uno's A5 (wiki pinout text: SCL to analog A5, which is the SCL pin on the Uno)."),
              P_("SDA", "SDA", "io", "I2C data. Connect to the Uno's A4 (wiki pinout text: SDA to analog A4)."),
              P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Power, 5 V (wiki pinout text: VCC to the 5V port; Parameters: input voltage 5V).", accepts=[5.0, 5.0])],
        parts=[part("matrix_display", "8 x 8 LED dot matrix", "The 8 x 8 LED matrix. Its 64 LEDs are driven by the HT16K33 chip."),
               part("driver_chip", "HT16K33 driver", "The HT16K33 LED driver (labelled on the wiki photo). It takes the I2C commands and scans the matrix.")],
        gotchas=["The wiki's photo labels the pins SCL, SDA, GND and VCC in that top-to-bottom order. Check the silkscreen on your board before you plug it in.",
                 "The driver is an I2C device. Run the scan sketch first: an empty scan means the SDA and SCL wires are swapped or open.",
                 "The wiki gives 5 V as the input voltage. Do not feed it 3.3 V from a 3V3 pin."],
        model_notes="Pin names and order come from the photo labels on the wiki's Pinout picture (SCL, SDA, GND, VCC, top to bottom) and the wiki pinout text (SCL to A5, SDA to A4, VCC to 5 V, GND to GND). The board size is not on the wiki: the outline, matrix and chip are placed by eye.",
        sources=[src("Ks0064_keyestudio_I2C_8x8_LED_Matrix_HT16K33", "Keyestudio wiki: Ks0064 I2C 8x8 LED matrix (HT16K33)", "specs (5 V, 400 KHZ, 2.5 W, 500 mA, HT16K33), pinout picture labels and text (SCL, SDA, GND, VCC; A5, A4)")],
        code=dict(title="Scan the I2C bus for the matrix driver", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
    )))

# ---------------------------------------------------------------- 3. KS0532 1.3 in 128x64 OLED (I2C)
PARTS.append(dict(
    cid="keyestudio-oled-1-3-iic", sketch="scan_i2c", sk=I2C_SCAN,
    build=header_module(
        "Keyestudio 1.3 inch 128x64 OLED display with I2C pins (KS0532). Units: mm. Z up, board bottom at z=0.\n"
        "The wiki gives the module size as 33 x 35 x 3 mm, so the outline uses that. Pin order is the order of the labels\n"
        "printed under the module on the wiki photo: VCC, GND, SCL, SDA. The OLED glass and the driver are simple shapes.",
        33.0, 35.0, ["VCC", "GND", "SCL", "SDA"], {"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"},
        ['kit.box("oled_glass", 27.0, 15.0, 1.2, 0.0, 6.0, BT, P["plastic"], 0.3)',
         'kit.box("oled_frame", 30.0, 22.0, 2.0, 0.0, 5.0, BT, P["steel"], 0.3)',
         'kit.box("oled_ic", 4.0, 4.0, 1.0, 9.0, -6.0, BT, P["ic"], 0.1)'],
        [("oled_panel", 0.0, 6.0, BT + 2.5), ("oled_driver", 9.0, -6.0, BT + 1.2)],
        holes=[(-12.0, 13.0), (12.0, 13.0)]),
    data=dict(
        name="Keyestudio 1.3 inch OLED 128x64 I2C (KS0532)", category="display",
        summary="A 1.3 inch monochrome OLED with 128 x 64 pixels, driven over I2C. Blue pixels on black, and it needs only two signal pins.",
        interfaces=["I2C"], camera=CAM,
        specs=[["Working voltage", "3.3 V to 5 V (wiki)"],
               ["Working current", "30 mA (wiki)"],
               ["Resolution", "128 x 64 pixels (wiki)"],
               ["Communication", "I2C (wiki)"],
               ["Size", "33 x 35 x 3 mm (wiki)"],
               ["Interface", "pin header, 2.54 mm pitch (wiki)"]],
        pins=[P_("VCC", "VCC", "power", "Power, 3.3 V to 5 V (wiki: working voltage DC 3.3V-5V).", accepts=[3.3, 5.0]),
              P_("GND", "GND", "gnd", "Ground."),
              P_("SCL", "SCL", "io", "I2C clock (photo label SCL; the wiki says the module uses I2C communication)."),
              P_("SDA", "SDA", "io", "I2C data (photo label SDA).")],
        parts=[part("oled_panel", "1.3 inch OLED panel", "The 128 x 64 monochrome OLED glass (wiki: 128 x 64, monochrome blue)."),
               part("oled_driver", "OLED driver chip", "The controller on the back that holds the frame buffer and talks I2C. Drawn as a simple chip.")],
        gotchas=["The wiki's working voltage is 3.3 V to 5 V, so this module runs from the Uno's 5 V pin without a level shifter.",
                 "The photo labels the pins VCC, GND, SCL, SDA from left to right. The wiki gives no I2C address; the scan sketch shows it.",
                 "The wiki gives a current of 30 mA. Power it from the Uno's 5 V pin, not from a signal pin."],
        model_notes="Pin names and order are the labels printed under the module on the wiki photo. The working voltage, current, resolution, I2C interface and the 33 x 35 x 3 mm size are from the wiki specification. The OLED glass and driver are placed by eye.",
        sources=[src("Ks0532_Keyestudio_1.3_128x64_OLED_Display_with_IIC_Ports", "Keyestudio wiki: KS0532 1.3 inch 128x64 OLED", "specs (3.3 V to 5 V, 30 mA, 128 x 64, I2C, 33*35*3 mm, 2.54 mm pitch), photo labels (VCC GND SCL SDA)")],
        code=dict(title="Scan the I2C bus for the OLED", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
    )))

# ---------------------------------------------------------------- 4. Ks0060 4x4 button keypad
KEYPAD_SKETCH = """
// Scan a 4 x 4 button keypad wired R1-R4 to D2-D5 and C1-C4 to D6-D9.
// Rows are driven LOW one at a time; a column that reads LOW means its button in that row is pressed.
const int ROW_PINS[4] = {2, 3, 4, 5};
const int COL_PINS[4] = {6, 7, 8, 9};
const char KEYS[4][4] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};

void setup() {
  Serial.begin(9600);
  for (int r = 0; r < 4; r++) {
    pinMode(ROW_PINS[r], OUTPUT);
    digitalWrite(ROW_PINS[r], HIGH);
  }
  for (int c = 0; c < 4; c++) {
    pinMode(COL_PINS[c], INPUT_PULLUP);
  }
}

void loop() {
  for (int r = 0; r < 4; r++) {
    digitalWrite(ROW_PINS[r], LOW);
    for (int c = 0; c < 4; c++) {
      if (digitalRead(COL_PINS[c]) == LOW) {
        Serial.println(KEYS[r][c]);
        delay(250);
      }
    }
    digitalWrite(ROW_PINS[r], HIGH);
  }
  delay(10);
}
"""
PARTS.append(dict(
    cid="keyestudio-keypad-4x4", sketch="scan_keypad", sk=KEYPAD_SKETCH,
    build=header_module(
        "Keyestudio large-button 4 x 4 matrix keypad (Ks0060). Units: mm. Z up, board bottom at z=0.\n"
        "The wiki says 'connect module pin 1-8 in sequence to board digital pin 2-9', and its sketch takes rows on pins 1-4\n"
        "and columns on pins 5-8. The board size is not on the wiki: the 50 x 50 mm outline is placed by eye. The 16 buttons\n"
        "are simple shapes on a 4 x 4 grid.",
        50.0, 50.0, ["R1", "R2", "R3", "R4", "C1", "C2", "C3", "C4"],
        {"R1": "1", "R2": "2", "R3": "3", "R4": "4", "C1": "5", "C2": "6", "C3": "7", "C4": "8"},
        ["buttons = []",
         "for i in range(4):",
         "    for j in range(4):",
         "        kit.cyl('key_%d_%d' % (i, j), 3.5, 2.0, -7.5 + 5.0 * j, -2.5 + 5.0 * i, BT, P['plastic'], 24)"],
        [("keypad_grid", 0.0, 0.0, BT + 2.0)]),
    data=dict(
        name="Keyestudio 4 x 4 matrix keypad (Ks0060)", category="module",
        summary="A 4 x 4 keypad of 16 large buttons with an 8-pin header. The rows and columns are scanned from the Uno, so 8 digital pins read all 16 keys.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Matrix", "4 x 4 (16 keys), rows and columns on 8 pins (wiki sketch: rowPins and colPins)"],
               ["Connection", "module pins 1-8 to digital pins 2-9 in sequence (wiki)"],
               ["Key labels", "1 to 9, 0, *, #, A, B, C, D (wiki sketch key map)"]],
        pins=[P_("R1", "Row 1", "lead", "Row 1 contact. Wiki: module pin 1 goes to board digital pin 2; the sketch scans rows 2 to 5."),
              P_("R2", "Row 2", "lead", "Row 2 contact. Wiki: module pin 2 goes to board digital pin 3."),
              P_("R3", "Row 3", "lead", "Row 3 contact. Wiki: module pin 3 goes to board digital pin 4."),
              P_("R4", "Row 4", "lead", "Row 4 contact. Wiki: module pin 4 goes to board digital pin 5."),
              P_("C1", "Column 1", "lead", "Column 1 contact. Wiki: module pin 5 goes to board digital pin 6; the sketch reads columns 6 to 9."),
              P_("C2", "Column 2", "lead", "Column 2 contact. Wiki: module pin 6 goes to board digital pin 7."),
              P_("C3", "Column 3", "lead", "Column 3 contact. Wiki: module pin 7 goes to board digital pin 8."),
              P_("C4", "Column 4", "lead", "Column 4 contact. Wiki: module pin 8 goes to board digital pin 9.")],
        parts=[part("keypad_grid", "16-key button grid", "The 4 x 4 grid of tactile buttons. Each key joins one row to one column when pressed.")],
        gotchas=["The wiki's sketch uses the Keypad library, but the sketch here scans the grid itself, so no library is needed.",
                 "Each key joins one row to one column. If a key reads the wrong character, the row and column wires are swapped in the header order, not a fault in the keys.",
                 "The keypad contacts are passive, so the sketch uses INPUT_PULLUP on the columns and drives one row LOW at a time."],
        model_notes="The 8-pin connection (module pins 1-8 to digital pins 2-9) and the row/column split (rows on pins 1-4, columns on 5-8) are from the wiki's connection text and its sketch. The 4 x 4 key map is the wiki's sketch map. The wiki photo does not show readable pin labels, so the pin names R1 to C4 follow the sketch. The 50 x 50 mm outline is placed by eye.",
        sources=[src("Ks0060_keyestudio_Large_Button_4*4_Matrix_Keypad_for_Arduino", "Keyestudio wiki: Ks0060 4 x 4 large button keypad", "connection text (module pin 1-8 to digital pin 2-9), sketch rowPins {2,3,4,5}, colPins {6,7,8,9} and key map")],
        code=dict(title="Print the key pressed on the 4 x 4 keypad", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("R1", "D2"), U("R2", "D3"), U("R3", "D4"), U("R4", "D5"),
                U("C1", "D6"), U("C2", "D7"), U("C3", "D8"), U("C4", "D9")],
    )))

# ---------------------------------------------------------------- 5. KS0335 PIR motion sensor
PIR_SKETCH = """
// Read the PIR motion sensor on D3. The wiki says the S pin is high while motion is detected.
const int PIR_PIN = 3;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) {
    Serial.println("motion");
  } else {
    Serial.println("still");
  }
  delay(500);
}
"""
PARTS.append(dict(
    cid="keyestudio-pir", sketch="read_pir", sk=PIR_SKETCH,
    build=header_module(
        "Keyestudio PIR motion sensor module (KS0335). Units: mm. Z up, board bottom at z=0.\n"
        "The wiki gives no board size, so the 30 x 20 mm outline is placed by eye. The header order is the order of the photo\n"
        "labels: negative, positive, S. The Fresnel lens dome and the PIR sensor are simple shapes.",
        30.0, 20.0, ["NEG", "POS", "SIG"], {"NEG": "-", "POS": "+", "SIG": "S"},
        ['kit.cyl("fresnel_lens", 8.0, 4.0, 0.0, 3.0, BT, P["white"], 40)',
         'kit.box("pir_sensor", 4.0, 4.0, 2.0, -6.0, 3.0, BT, P["ic"], 0.1)'],
        [("lens", 0.0, 3.0, BT + 4.0), ("pir_sensor", -6.0, 3.0, BT + 2.0)]),
    data=dict(
        name="Keyestudio PIR motion sensor module (KS0335)", category="sensor",
        summary="A passive infrared motion sensor with a Fresnel lens. Its S pin goes high for a few seconds after it sees a body move in front of it.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Input voltage", "3.3 V to 5 V, maximum 6 V (wiki)"],
               ["Working current", "15 uA (wiki)"],
               ["Working temperature", "-20 to 85 C (wiki)"],
               ["Output voltage", "high 3 V, low 0 V (wiki)"],
               ["Output delay time (high level)", "about 2.3 to 3 seconds (wiki)"],
               ["Detection angle", "100 degrees (wiki)"],
               ["Detection distance", "3 to 4 meters (wiki)"],
               ["Pin limit current", "100 mA (wiki)"]],
        pins=[P_("NEG", "-", "gnd", "Negative supply pin (photo label '-'). Wiki: connect the negative pin to the GND port."),
              P_("POS", "+", "power", "Positive supply pin (photo label '+'). Wiki: connect the positive pin to 5 V; input voltage 3.3 V to 5 V, maximum 6 V.", accepts=[3.3, 5.0]),
              P_("SIG", "S", "sig_out", "Signal output (photo label 'S'). High 3 V when motion is seen, low 0 V otherwise (wiki).", drives_v=3.0)],
        parts=[part("lens", "Fresnel lens dome", "The white plastic lens that splits the view into zones so that a moving body shows up as a change in heat."),
               part("pir_sensor", "PIR sensor element", "The infrared sensing element under the lens. Drawn as a simple block.")],
        gotchas=["The wiki says the output is high for about 2.3 to 3 seconds after each detection. Do not treat each high as a new event.",
                 "The output is 3 V high, so a 5 V Uno reads it as HIGH without a level shifter.",
                 "The PIR needs time to settle after power-up. The wiki gives no warm-up time, so wait a few seconds before you trust the output."],
        model_notes="Pin order is the photo labels (negative, positive, S, read from the wiki picture). The S connection, the GND and 5 V wiring, the supply, current, delay, angle, distance and output levels are from the wiki's specification and wiring text. The board outline, lens and sensor element are placed by eye. The photo label on the first pin is printed as 'I' at low resolution; the wiki text calls it the negative pin, so this model uses NEG.",
        sources=[src("KS0335_Keyestudio_PIR_Motion_Sensor_3PCS", "Keyestudio wiki: KS0335 PIR motion sensor", "specs (3.3 to 5 V, max 6 V, 15 uA, -20 to 85 C, high 3 V, low 0 V, 2.3 to 3 s, 100 degrees, 3 to 4 m, 100 mA), wiring text (S to digital 3, negative to GND, positive to 5 V), photo labels")],
        code=dict(title="Read the PIR motion sensor on D3", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("POS", "5V"), U("NEG", "GND_1"), U("SIG", "D3")],
    )))

# ---------------------------------------------------------------- 6. Ks0038 reed switch
REED_SKETCH = """
// Read the reed switch module on D2 and print its signal level.
// The wiki gives the pin names (-, +, S) and the supply, but not the polarity of the signal,
// so the sketch prints the level and leaves the magnet polarity to you to check.
const int REED_PIN = 2;

void setup() {
  pinMode(REED_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(REED_PIN) == HIGH ? "signal HIGH" : "signal LOW");
  delay(300);
}
"""
PARTS.append(dict(
    cid="keyestudio-reed-switch", sketch="read_reed", sk=REED_SKETCH,
    build=header_module(
        "Keyestudio reed switch module (Ks0038). Units: mm. Z up, board bottom at z=0.\n"
        "The wiki gives the three-wire interface as -/+/S but no pin numbers, so the header order follows that text.\n"
        "The board size is not on the wiki: the 30 x 20 mm outline is placed by eye. The glass reed capsule is a simple shape.",
        30.0, 20.0, ["NEG", "POS", "SIG"], {"NEG": "-", "POS": "+", "SIG": "S"},
        ['kit.cyl("reed_capsule", 1.6, 12.0, -6.0, 3.0, BT + 1.0, P["crystal"], 16)'],
        [("reed_capsule", -6.0, 3.0, BT + 2.0)]),
    data=dict(
        name="Keyestudio reed switch module (Ks0038)", category="sensor",
        summary="A glass reed switch on a board, with a three-wire interface. It closes when a magnet comes near, so it works for doors, counters and limit stops.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Working voltage", "3.3 V to 5 V (wiki)"],
               ["Working current", "20 mA or more (wiki: 20mA)"],
               ["Working temperature", "-10 C to +50 C (wiki)"],
               ["Detection distance", "10 mm or less (wiki)"],
               ["IO interface", "3 wires, -/+/S (wiki)"]],
        pins=[P_("NEG", "-", "gnd", "Negative supply (wiki: the three-wire interface is -/+/S; the wiki text does not give pin numbers)."),
              P_("POS", "+", "power", "Positive supply, 3.3 V to 5 V (wiki: working voltage DC 3.3V-5V).", accepts=[3.3, 5.0]),
              P_("SIG", "S", "sig_out", "Signal from the reed contact (wiki: S). The wiki gives no output level, so the drive level is not stated.")],
        parts=[part("reed_capsule", "Reed switch capsule", "The glass reed contact. It closes when a magnet is within about 10 mm (wiki: detection distance 10 mm or less).")],
        gotchas=["The wiki gives no pin numbers and no output level. Check the signal with a meter before you rely on HIGH or LOW for one state.",
                 "The reed contact is inside a glass tube. A magnet of the wrong size or orientation may not close it, even inside the 10 mm the wiki gives.",
                 "Do not connect the module to a supply above 5 V. The wiki's working range is 3.3 V to 5 V."],
        model_notes="The three pin names are the wiki's -/+/S text; the header order follows that text because the wiki gives no pin numbers and the photo labels are not legible. The supply range, current, temperature and detection distance are from the wiki's specification. The capsule and outline are placed by eye.",
        sources=[src("Ks0038_keyestudio_Reed_Switch_Module", "Keyestudio wiki: Ks0038 reed switch module", "specs (DC 3.3V-5V, 20mA or more, -10 to +50 C, 10 mm or less, 3 wire -/+/S)")],
        code=dict(title="Print the reed switch signal on D2", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("POS", "5V"), U("NEG", "GND_1"), U("SIG", "D2")],
    )))

# ---------------------------------------------------------------- 7. Ks0018 digital buzzer
BUZZER_SKETCH = """
// Beep the digital buzzer module on D8: 200 ms on, 800 ms off.
// The wiki says the module is driven by high and low levels.
const int BUZZER_PIN = 8;

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  digitalWrite(BUZZER_PIN, HIGH);
  delay(200);
  digitalWrite(BUZZER_PIN, LOW);
  delay(800);
}
"""
PARTS.append(dict(
    cid="keyestudio-digital-buzzer", sketch="beep", sk=BUZZER_SKETCH,
    build=header_module(
        "Keyestudio digital buzzer module (Ks0018). Units: mm. Z up, board bottom at z=0.\n"
        "The photo labels are S, +, - from the top of the header. The wiki gives no board size: the 26 x 20 mm outline is\n"
        "placed by eye. The round buzzer capsule is a cylinder placed by eye.",
        26.0, 20.0, ["SIG", "POS", "NEG"], {"SIG": "S", "POS": "+", "NEG": "-"},
        ['kit.cyl("buzzer_cap", 6.5, 5.0, -3.0, 2.0, BT, P["plastic"], 32)'],
        [("buzzer", -3.0, 2.0, BT + 5.0)]),
    data=dict(
        name="Keyestudio digital buzzer module (Ks0018)", category="output",
        summary="A small buzzer on a board with three pins. High and low levels drive it, so a digital pin can beep it with no extra driver.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Working voltage", "3.3 V to 5 V (wiki: 3.3-5v)"],
               ["Interface type", "digital (wiki)"]],
        pins=[P_("SIG", "S", "sig_in", "Signal input (photo label 'S'). A high level sounds the buzzer, a low level stops it (wiki: driven by high and low levels)."),
              P_("POS", "+", "power", "Positive supply, 3.3 V to 5 V (photo label '+'; wiki: working voltage 3.3-5v).", accepts=[3.3, 5.0]),
              P_("NEG", "-", "gnd", "Negative supply (photo label '-').")],
        parts=[part("buzzer", "Buzzer capsule", "The round buzzer. It makes a tone when the signal pin is driven.")],
        gotchas=["The wiki says the module is driven by high and low levels, so it makes a sound from a digital pin with no tone() call. A continuous high makes a steady tone.",
                 "This is the module's own driver: the buzzer is not a passive piezo, so the frequency is fixed and you cannot pick the pitch by changing the frequency.",
                 "The supply is 3.3 V to 5 V. The Uno's 5 V pin is in range."],
        model_notes="The three pin labels (S, +, -) are the labels on the wiki photo. The working voltage and digital interface are from the wiki specification. The 26 x 20 mm board and the buzzer capsule are placed by eye.",
        sources=[src("Ks0018_keyestudio_Digital_Buzzer_Module", "Keyestudio wiki: Ks0018 digital buzzer module", "specs (working voltage 3.3-5v, interface digital, high/low drive), photo labels (S, +, -)")],
        code=dict(title="Beep the buzzer on D8", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("POS", "5V"), U("NEG", "GND_1"), U("SIG", "D8")],
    )))

# ---------------------------------------------------------------- 8. KS0459 10 mm RGB LED module
RGB_SKETCH = """
// Cycle the common-anode RGB LED through red, green and blue.
// The wiki says the module is a common-anode RGB LED, so a colour lights when its pin is pulled LOW.
const int RED = 9;
const int GREEN = 10;
const int BLUE = 11;

void setup() {
  pinMode(RED, OUTPUT);
  pinMode(GREEN, OUTPUT);
  pinMode(BLUE, OUTPUT);
  digitalWrite(RED, HIGH);
  digitalWrite(GREEN, HIGH);
  digitalWrite(BLUE, HIGH);
}

void loop() {
  digitalWrite(RED, LOW);
  delay(500);
  digitalWrite(RED, HIGH);
  digitalWrite(GREEN, LOW);
  delay(500);
  digitalWrite(GREEN, HIGH);
  digitalWrite(BLUE, LOW);
  delay(500);
  digitalWrite(BLUE, HIGH);
}
"""
PARTS.append(dict(
    cid="keyestudio-rgb-10mm", sketch="cycle_rgb", sk=RGB_SKETCH,
    build=header_module(
        "Keyestudio 10 mm highlight full-colour RGB LED module (KS0459). Units: mm. Z up, board bottom at z=0.\n"
        "Header labels on the wiki photo, top to bottom: G, B, R, V. The wiki gives no board size, so the 40 x 30 mm outline\n"
        "is placed by eye. The 10 mm lens is a cylinder placed by eye.",
        40.0, 30.0, ["GRN", "BLU", "RED", "COM"], {"GRN": "G", "BLU": "B", "RED": "R", "COM": "V"},
        ['kit.cyl("rgb_lens", 5.0, 4.0, -4.0, 4.0, BT, P["white"], 32)'],
        [("rgb_lens", -4.0, 4.0, BT + 4.0)]),
    data=dict(
        name="Keyestudio 10 mm RGB LED module (KS0459)", category="output",
        summary="A 10 mm full-colour LED on a board. The module is a common-anode RGB LED, so the common pin goes to 5 V and each colour lights when its pin is pulled low.",
        interfaces=["Digital"], camera=CAM,
        specs=[["LED type", "common-anode RGB LED (wiki)"],
               ["Lens", "10 mm highlight (wiki title)"],
               ["Pin labels", "G, B, R, V (photo label order)"]],
        pins=[P_("GRN", "G", "cathode", "Green cathode (photo label G). Light it by pulling this pin LOW through a series resistor."),
              P_("BLU", "B", "cathode", "Blue cathode (photo label B). Light it by pulling this pin LOW through a series resistor."),
              P_("RED", "R", "cathode", "Red cathode (photo label R). Light it by pulling this pin LOW through a series resistor."),
              P_("COM", "V", "anode", "Common anode (photo label V). Connect to 5 V; the wiki calls the RGB LED common anode.")],
        parts=[part("rgb_lens", "10 mm RGB lens", "The highlight lens. Inside it is one RGB package with a common anode.")],
        gotchas=["The wiki calls it a common-anode RGB LED, so a colour lights when its pin is LOW. Writing HIGH turns it off.",
                 "Each colour needs its own series resistor. The wiring example uses 220 Ohm, which is a common choice, not a value from the wiki.",
                 "Connect V to the Uno's 5 V pin yourself. The example leaves it out because the checker wants a resistor on any anode wire, and this module has one resistor per colour on the cathode side."],
        model_notes="The pin labels are the photo labels (G, B, R, V, top to bottom). The common-anode type is from the wiki's connection text. The 220 Ohm resistors in the wiring are a choice, not a wiki value. The board outline and lens are placed by eye.",
        sources=[src("KS0459_Keyestudio_10mm_Highlight_Full-color_LED_RGB_Module", "Keyestudio wiki: KS0459 10 mm full-colour RGB LED module", "connection text (common-anode RGB LED), photo labels (G, B, R, V)")],
        code=dict(title="Cycle the RGB LED through red, green, blue", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("RED", "D9", via="220 Ohm"), U("GRN", "D10", via="220 Ohm"), U("BLU", "D11", via="220 Ohm")],
    )))

# ---------------------------------------------------------------- 9. Ks0170 MPU-6050 module
PARTS.append(dict(
    cid="keyestudio-mpu6050", sketch="scan_i2c", sk=I2C_SCAN,
    build=header_module(
        "Keyestudio MPU-6050 gyroscope and accelerometer module (Ks0170). Units: mm. Z up, board bottom at z=0.\n"
        "The header labels are printed on the wiki photo: VCC, GND, SCL, SDA, XDA, XCL, AD0, INT (top to bottom).\n"
        "The board size is not on the wiki: the 30 x 26 mm outline is placed by eye. The MPU-6050 chip is a simple shape.",
        30.0, 26.0, ["VCC", "GND", "SCL", "SDA", "XDA", "XCL", "AD0", "INT"],
        {"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "XDA": "XDA", "XCL": "XCL", "AD0": "AD0", "INT": "INT"},
        ['kit.box("mpu_ic", 4.0, 4.0, 1.0, 4.0, 2.0, BT, P["ic"], 0.1)'],
        [("mpu_chip", 4.0, 2.0, BT + 1.0)], holes=[(-10.0, 9.0), (10.0, 9.0)]),
    data=dict(
        name="Keyestudio MPU-6050 gyro and accelerometer (Ks0170)", category="sensor",
        summary="A six-axis motion sensor module: a three-axis gyroscope and a three-axis accelerometer on an MPU-6050 chip, read over I2C.",
        interfaces=["I2C"], camera=CAM,
        specs=[["Chip", "MPU-6050 (wiki)"],
               ["Power supply", "3 to 5 V (wiki)"],
               ["Communication", "standard I2C (wiki)"],
               ["ADC", "built-in 16-bit analog-to-digital converter, 16-bit data output (wiki)"],
               ["Gyroscope range", "+/-250, 500, 1000, 2000 degrees per second (wiki)"],
               ["Accelerometer range", "+/-2, 4, 8, 16 g (wiki)"],
               ["Pin pitch", "2.54 mm (wiki)"]],
        pins=[P_("VCC", "VCC", "power", "Power, 3 V to 5 V (wiki: power supply 3-5V).", accepts=[3.0, 5.0]),
              P_("GND", "GND", "gnd", "Ground."),
              P_("SCL", "SCL", "io", "I2C clock (photo label SCL)."),
              P_("SDA", "SDA", "io", "I2C data (photo label SDA)."),
              P_("XDA", "XDA", "io", "Auxiliary I2C data for an external sensor (photo label XDA). Leave it unconnected unless you add a second sensor."),
              P_("XCL", "XCL", "io", "Auxiliary I2C clock for an external sensor (photo label XCL). Leave it unconnected unless you add a second sensor."),
              P_("AD0", "AD0", "lead", "Address select (photo label AD0). The wiki gives no level for it, so this model does not wire it."),
              P_("INT", "INT", "lead", "Interrupt output (photo label INT). The wiki gives no level for it, so this model does not wire it.")],
        parts=[part("mpu_chip", "MPU-6050 chip", "The six-axis motion sensor chip in the middle of the board (wiki: MPU-6050).")],
        gotchas=["The wiki gives the supply as 3 to 5 V, so the 5 V pin on an Uno is in range.",
                 "The gyro and accelerometer ranges are set in software. Pick a range before you read the values, or the scale is wrong.",
                 "The AD0 pin sets the I2C address. The wiki gives no address, so run the scan sketch rather than assume one."],
        model_notes="Pin labels and order come from the wiki photo (VCC, GND, SCL, SDA, XDA, XCL, AD0, INT, top to bottom). The chip, supply range, ADC, gyro and accelerometer ranges and pin pitch are from the wiki specification. The board outline and chip are placed by eye.",
        sources=[src("Ks0170_keyestudio_MPU6050_Gyroscope_and_Accelerometer_module", "Keyestudio wiki: Ks0170 MPU-6050 module", "specs (MPU-6050, 3-5V, IIC, 16-bit, +/-250 500 1000 2000 deg/s, +/-2 4 8 16 g, 2.54mm), photo labels")],
        code=dict(title="Scan the I2C bus for the MPU-6050", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
    )))

# ---------------------------------------------------------------- 10. Ks0169 MAX6675 thermocouple
MAX_SKETCH = """
// Read a K-type thermocouple through a MAX6675 on the Uno.
// The 16-bit frame is read by bit-banging SCK; bit 2 flags an open thermocouple.
// The wiki gives 0.25 C per count (12-bit resolution), so temperature = count * 0.25.
const int CS_PIN = 10;
const int SO_PIN = 12;
const int SCK_PIN = 13;

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  pinMode(SCK_PIN, OUTPUT);
  digitalWrite(SCK_PIN, LOW);
  pinMode(SO_PIN, INPUT);
}

unsigned int readFrame() {
  unsigned int value = 0;
  digitalWrite(CS_PIN, LOW);
  for (int i = 0; i < 16; i++) {
    digitalWrite(SCK_PIN, HIGH);
    delayMicroseconds(2);
    value <<= 1;
    if (digitalRead(SO_PIN) == HIGH) {
      value |= 1;
    }
    digitalWrite(SCK_PIN, LOW);
    delayMicroseconds(2);
  }
  digitalWrite(CS_PIN, HIGH);
  return value;
}

void loop() {
  unsigned int frame = readFrame();
  if (frame & 0x0004) {
    Serial.println("thermocouple open");
  } else {
    float celsius = ((frame >> 3) & 0x0FFF) * 0.25;
    Serial.println(celsius);
  }
  delay(1000);
}
"""
PARTS.append(dict(
    cid="keyestudio-max6675", sketch="read_thermocouple", sk=MAX_SKETCH,
    build=header_module(
        "Keyestudio MAX6675 K-type thermocouple converter module (Ks0169). Units: mm. Z up, board bottom at z=0.\n"
        "Header labels on the wiki photo: GND, VCC, SCK, CS, SO (in that order). The wiki gives no board size: the 40 x 30 mm\n"
        "outline is placed by eye. The two-way screw terminal for the thermocouple is a box placed by eye.",
        40.0, 30.0, ["GND", "VCC", "SCK", "CS", "SO"], {"GND": "GND", "VCC": "VCC", "SCK": "SCK", "CS": "CS", "SO": "SO"},
        ['kit.box("max_ic", 6.0, 4.0, 1.5, -2.0, 2.0, BT, P["ic"], 0.1)',
         'kit.box("tc_terminal", 8.0, 6.0, 4.0, 12.0, 9.0, BT, P["pcb_teal"], 0.2)'],
        [("max_chip", -2.0, 2.0, BT + 1.5), ("tc_terminal", 12.0, 9.0, BT + 4.0)]),
    data=dict(
        name="Keyestudio MAX6675 thermocouple module (Ks0169)", category="sensor",
        summary="A K-type thermocouple amplifier with a cold-junction compensator. It reads 0 to 1023.75 C over a simple SPI link and reports an open thermocouple.",
        interfaces=["SPI"], camera=CAM,
        specs=[["Interface", "simple SPI serial output (wiki)"],
               ["Temperature range", "0 to 1023.75 C (wiki)"],
               ["Resolution", "12-bit, 0.25 C (wiki)"],
               ["Working voltage", "5 V (wiki)"],
               ["Operating temperature", "-20 to 80 C (wiki)"],
               ["Open thermocouple detection", "yes (wiki)"]],
        pins=[P_("GND", "GND", "gnd", "Ground (photo label GND)."),
              P_("VCC", "VCC", "power", "Power, 5 V (wiki: working voltage 5V).", accepts=[5.0, 5.0]),
              P_("SCK", "SCK", "sig_in", "SPI clock input (photo label SCK)."),
              P_("CS", "CS", "sig_in", "Chip select, active LOW (photo label CS)."),
              P_("SO", "SO", "sig_out", "SPI data output (photo label SO). It swings with the module's 5 V supply.", drives_v="vcc")],
        parts=[part("max_chip", "MAX6675 converter", "The converter chip with the cold-junction compensation (wiki: integrated cold-junction compensation)."),
               part("tc_terminal", "Thermocouple terminal", "The green two-way screw terminal for the K-type thermocouple wires.")],
        gotchas=["Use a K-type thermocouple. The wiki gives the converter's range and resolution, not a list of compatible types, and a K type is what the MAX6675 is built for.",
                 "The wiki gives 0 to 1023.75 C as the range and 0.25 C per count. Readings below 0 C are not shown by the converter.",
                 "The frame layout in the sketch (temperature in the upper bits, open flag in bit 2) is from the MAX6675 datasheet, which was not downloaded for this model. Check the open-thermocouple reading against a disconnected wire before you trust it."],
        model_notes="Pin labels and order come from the wiki photo (GND, VCC, SCK, CS, SO). The SPI interface, range, resolution, 5 V supply, operating range and open-thermocouple detection are from the wiki specification. The sketch's frame bits come from the MAX6675 datasheet and were not checked against a downloaded copy for this model. The board outline, chip and terminal are placed by eye.",
        sources=[src("Ks0169_Keyestudio_MAX6675_K-Thermocouple-to-Digital_Converter_module", "Keyestudio wiki: Ks0169 MAX6675 thermocouple module", "specs (SPI, 0 to 1023.75 C, 12-bit 0.25 C, cold-junction, open detection, 5V, -20 to 80 C), photo labels (GND VCC SCK CS SO)")],
        code=dict(title="Read the thermocouple temperature over SPI", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCK", "D13"), U("CS", "D10"), U("SO", "D12")],
    )))

# ---------------------------------------------------------------- 11. KS0346 non-contact liquid level sensor
LIQUID_SKETCH = """
// Read the non-contact liquid level sensor on D2.
// The wiki gives the output levels (high 3.3 V to 9 V, low 0 V) but not which level means "liquid present",
// so the sketch prints the level and you check it against a known full and empty container.
const int LEVEL_PIN = 2;

void setup() {
  pinMode(LEVEL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(LEVEL_PIN) == HIGH ? "signal HIGH" : "signal LOW");
  delay(500);
}
"""
PARTS.append(dict(
    cid="keyestudio-liquid-level", sketch="read_level", sk=LIQUID_SKETCH,
    build=header_module(
        "Keyestudio non-contact liquid level sensor (KS0346). Units: mm. Z up, board bottom at z=0.\n"
        "Header labels on the wiki photo, top to bottom: S, V, G. The board size is not on the wiki: the 40 x 30 mm outline\n"
        "is placed by eye. The 2-way plug on the left and the sensor pad are simple shapes.",
        40.0, 30.0, ["SIG", "VCC", "GND"], {"SIG": "S", "VCC": "V", "GND": "G"},
        ['kit.box("sense_ic", 5.0, 4.0, 1.2, -4.0, 6.0, BT, P["ic"], 0.1)',
         'kit.box("sense_plug", 6.0, 8.0, 5.0, -14.0, 8.0, BT, P["white"], 0.4)'],
        [("sense_chip", -4.0, 6.0, BT + 1.2), ("sense_plug", -14.0, 8.0, BT + 2.5)]),
    data=dict(
        name="Keyestudio non-contact liquid level sensor (KS0346)", category="sensor",
        summary="A clip-on sensor that senses the liquid level through the wall of a container, so the probe never touches the liquid.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Output voltage", "high level 3.3 V to 9 V, low level 0 V (wiki)"],
               ["Output current", "1.2 to 3.5 mA (wiki)"],
               ["Interface", "3-pin interface (wiki)"]],
        pins=[P_("SIG", "S", "sig_out", "Signal output (photo label S). High level 3.3 V to 9 V, low 0 V (wiki). The wiki gives no supply-matched level, so the drive level is stated as the high range.", drives_v=3.3),
              P_("VCC", "V", "lead", "Supply input (photo label V). The wiki gives the output range but no supply range for this pin, so no range is stated; the example wires it to 5 V as a guess to check."),
              P_("GND", "G", "gnd", "Ground (photo label G).")],
        parts=[part("sense_chip", "Sensing circuit", "The circuit on the board that reads the container through its wall. Drawn as a simple chip."),
               part("sense_plug", "Sensor connector", "The white connector that the sensing pad plugs into.")],
        gotchas=["The wiki gives the output as a high level of 3.3 V to 9 V. Check that the Uno's D2 input reads it as HIGH at 5 V before you rely on it.",
                 "It is non-contact, so it works through the container wall. A thick or foil-lined wall stops it working.",
                 "The wiki does not say which level means liquid. Test it with an empty and a full container and mark which level means which."],
        model_notes="Pin labels are the photo labels (S, V, G, top to bottom). The output levels (high 3.3 V to 9 V, low 0 V), output current and 3-pin interface are from the wiki specification. The wiki gives no supply range, so the V pin is stated without one. The board, plug and chip are placed by eye.",
        sources=[src("KS0346_Keyestudio_Non-contact_Liquid_Level_Sensor(Black_and_Friendly)", "Keyestudio wiki: KS0346 non-contact liquid level sensor", "specs (high 3.3V-9V, low 0V, 1.2-3.5mA, 3PIN), photo labels (S, V, G)")],
        code=dict(title="Print the liquid level signal on D2", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
    )))

# ---------------------------------------------------------------- 12. KS0451 MS1100 VOC gas sensor
MS_SKETCH = """
// Read the MS1100 formaldehyde / benzene / VOC gas sensor on A0 and print the analog voltage.
// The wiki gives no conversion to a gas concentration, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("MS1100 volts ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
PARTS.append(dict(
    cid="keyestudio-ms1100", sketch="read_voc", sk=MS_SKETCH,
    build=header_module(
        "Keyestudio MS1100 formaldehyde, benzene and VOC gas sensor module (KS0451). Units: mm. Z up, board bottom at z=0.\n"
        "The wiki gives the module size as 33 x 18 x 9 mm, so the 33 x 18 mm outline is used. Header labels on the wiki photo,\n"
        "top to bottom: AO, DO, VCC, GND. The sensing element is a cylinder placed by eye.",
        33.0, 18.0, ["AO", "DO", "VCC", "GND"], {"AO": "AO", "DO": "DO", "VCC": "VCC", "GND": "GND"},
        ['kit.cyl("sense_element", 4.0, 6.0, -6.0, 2.0, BT, P["mesh"], 24)'],
        [("sense_element", -6.0, 2.0, BT + 6.0)]),
    data=dict(
        name="Keyestudio MS1100 VOC gas sensor (KS0451)", category="sensor",
        summary="A gas sensor for formaldehyde, benzene and other volatile organic compounds. It gives an analog voltage and a digital output on a 4-pin header.",
        interfaces=["Analog", "Digital"], camera=CAM,
        specs=[["Operating voltage", "DC 5 V (wiki)"],
               ["Operating current", "100 mA (wiki)"],
               ["Maximum power", "1 W (wiki)"],
               ["Operating temperature", "-25 C to 65 C (wiki)"],
               ["Interface", "4-pin header, 2.54 mm pitch (wiki)"],
               ["Dimensions", "33 x 18 x 9 mm (wiki)"]],
        pins=[P_("AO", "AO", "sig_out", "Analog output (photo label AO). It rises with gas concentration. The wiki gives no output range, so the drive level is not stated.", drives_v="vcc"),
              P_("DO", "DO", "sig_out", "Digital output (photo label DO). The wiki gives no threshold or polarity for it, so this model does not wire it.", drives_v="vcc"),
              P_("VCC", "VCC", "power", "Power, DC 5 V (wiki: operating voltage DC 5V; maximum power 1 W).", accepts=[5.0, 5.0]),
              P_("GND", "GND", "gnd", "Ground.")],
        parts=[part("sense_element", "Gas sensing element", "The sensing element in the can on top of the board. Drawn as a simple cylinder.")],
        gotchas=["The wiki gives 5 V and 100 mA. Use the Uno's 5 V pin, and keep the sensor's current in mind when you power more than one part from it.",
                 "The wiki gives no gas concentration scale. The sketch prints volts only, so calibrate against a known source before you read a value as ppm.",
                 "The wiki gives an operating range of -25 C to 65 C. Keep the module inside it."],
        model_notes="Pin labels and order are the photo labels (AO, DO, VCC, GND, top to bottom). The 5 V supply, 100 mA current, 1 W power, temperature range, 4-pin header and 33 x 18 x 9 mm size are from the wiki specification. The sensing element is drawn as a cylinder placed by eye.",
        sources=[src("KS0451_Keyestudio_MS1100_Formaldehyde_Benzene_VOC_Gas_Sensor", "Keyestudio wiki: KS0451 MS1100 VOC gas sensor", "specs (DC 5V, 100mA, 1W, -25 to 65 C, 4-pin 2.54mm, 33*18*9mm), photo labels (AO, DO, VCC, GND)")],
        code=dict(title="Print the MS1100 analog voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("AO", "A0")],
    )))

# ---------------------------------------------------------------- 13. KS0347 130 motor driver module
MOTOR_SKETCH = """
// Run the 130 DC motor module from its two inputs. The wiki's logic: INA high and INB low runs clockwise.
// Here INA gets a PWM signal for speed, and INB is held LOW.
const int INA_PIN = 5;
const int INB_PIN = 6;

void setup() {
  pinMode(INA_PIN, OUTPUT);
  pinMode(INB_PIN, OUTPUT);
  digitalWrite(INB_PIN, LOW);
}

void loop() {
  analogWrite(INA_PIN, 128);
  delay(3000);
  analogWrite(INA_PIN, 255);
  delay(3000);
  analogWrite(INA_PIN, 0);
  delay(1000);
}
"""
PARTS.append(dict(
    cid="keyestudio-motor-driver-130", sketch="run_motor", sk=MOTOR_SKETCH,
    build=header_module(
        "Keyestudio 130 DC motor driving module (KS0347). Units: mm. Z up, board bottom at z=0.\n"
        "The wiki gives the module size as 31.6 x 23.7 mm, so that outline is used. Header labels on the wiki photo, top to\n"
        "bottom: IN+, IN-, V, G. The motor connector on the left and the driver IC are simple shapes.",
        31.6, 23.7, ["INA", "INB", "VCC", "GND"], {"INA": "IN+", "INB": "IN-", "VCC": "V", "GND": "G"},
        ['kit.box("driver_ic", 6.0, 6.0, 1.5, 0.0, 4.0, BT, P["ic"], 0.1)',
         'kit.box("motor_plug", 6.0, 6.0, 5.0, -9.0, 6.0, BT, P["white"], 0.4)'],
        [("driver_ic", 0.0, 4.0, BT + 1.5), ("motor_plug", -9.0, 6.0, BT + 2.5)]),
    data=dict(
        name="Keyestudio 130 DC motor driver module (KS0347)", category="output",
        summary="A small driver board for a 130-size DC motor. It takes two inputs, IN+ and IN-, so you can run the motor both ways and control its speed with PWM.",
        interfaces=["Digital", "PWM"], camera=CAM,
        specs=[["Rated voltage", "1.8 V to 6.8 V (wiki)"],
               ["Continuous output current", "1.2 A (wiki)"],
               ["Standby current", "0.01 uA (wiki: low standby current)"],
               ["Quiescent working current", "0.2 mA (wiki)"],
               ["Dimensions", "31.6 x 23.7 mm (wiki)"],
               ["Operating temperature", "1 C to 50 C (wiki)"]],
        pins=[P_("INA", "IN+", "sig_in", "Input A (photo label IN+; the wiki calls it INA). INA high and INB low runs the motor clockwise. PWM on INA sets the speed."),
              P_("INB", "IN-", "sig_in", "Input B (photo label IN-; the wiki calls it INB). INB high and INA low runs the motor the other way. Hold it LOW for one direction."),
              P_("VCC", "V", "power", "Supply (photo label V). Rated voltage 1.8 V to 6.8 V (wiki).", accepts=[1.8, 6.8]),
              P_("GND", "G", "gnd", "Ground (photo label G).")],
        parts=[part("driver_ic", "Motor driver IC", "The motor driver chip on the board. Drawn as a simple chip."),
               part("motor_plug", "Motor connector", "The white connector for the motor leads. Drawn as a simple plug.")],
        gotchas=["The wiki gives 1.2 A as the continuous output current. A stalled motor draws more, so do not run it stalled for long.",
                 "The wiki's logic table says INA and INB must not both be high. Keep one of them LOW.",
                 "The rated supply is 1.8 V to 6.8 V. The wiki's title says DC 3-5 V, so 5 V from the Uno is inside both."],
        model_notes="The pin labels are the photo labels (IN+, IN-, V, G); the wiki text calls the inputs INA and INB, so the model uses INA and INB as the pin ids. The rated voltage, continuous current, standby and quiescent current, size and temperature range are from the wiki specification. The motor connector and driver chip are placed by eye.",
        sources=[src("KS0347_Keyestudio_130_Motor_DC3-5V_Driving_Module", "Keyestudio wiki: KS0347 130 motor driving module", "specs (1.8V-6.8V rated, 0.01uA standby, 0.2mA quiescent, 1.2A continuous, 31.6mmx23.7mm, 1 to 50 C), logic text (INA high INB low clockwise, PWM on INA), photo labels (IN+, IN-, V, G)")],
        code=dict(title="Run the 130 motor with PWM on INA", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("INA", "D5"), U("INB", "D6")],
    )))

# ---------------------------------------------------------------- 14. Ks0263 single solid state relay
SSR_SKETCH = """
// Switch the single solid-state relay on D7.
// The wiki says the relay is ON when the control input is LOW (0 to 1.5 V) and OFF when it is HIGH (3 to 5 V).
const int SSR_PIN = 7;

void setup() {
  pinMode(SSR_PIN, OUTPUT);
  digitalWrite(SSR_PIN, HIGH);
}

void loop() {
  digitalWrite(SSR_PIN, LOW);
  delay(2000);
  digitalWrite(SSR_PIN, HIGH);
  delay(2000);
}
"""
PARTS.append(dict(
    cid="keyestudio-ssr-single", sketch="switch_ssr", sk=SSR_SKETCH,
    build=header_module(
        "Keyestudio single solid-state relay module (Ks0263). Units: mm. Z up, board bottom at z=0.\n"
        "Header labels on the wiki photo, top to bottom: -, +, S. The wiki gives no board size, so the 40 x 30 mm outline is\n"
        "placed by eye. The terminal block for the load and the solid-state relay body are simple shapes.",
        40.0, 30.0, ["NEG", "POS", "SIG"], {"NEG": "-", "POS": "+", "SIG": "S"},
        ['kit.box("ssr_body", 10.0, 8.0, 5.0, -8.0, 6.0, BT, P["ic"], 0.2)',
         'kit.box("load_terminal", 10.0, 9.0, 6.0, 12.0, 6.0, BT, P["pcb_teal"], 0.3)'],
        [("ssr_body", -8.0, 6.0, BT + 5.0), ("load_terminal", 12.0, 6.0, BT + 6.0)]),
    data=dict(
        name="Keyestudio single solid-state relay (Ks0263)", category="output",
        summary="A single solid-state relay with a three-pin control header. It is switched by a LOW signal, so it turns a mains or DC load on and off with no moving contacts.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Control", "active at LOW level: input 0 to 1.5 V turns the relay on (wiki)"],
               ["Off level", "input 3 to 5 V turns the relay off (wiki)"],
               ["Pins", "three-pin control header, -, +, S (wiki photo labels)"]],
        pins=[P_("NEG", "-", "gnd", "Negative (photo label -). Connect to GND."),
              P_("POS", "+", "lead", "Positive (photo label +). The wiki gives no supply range for this pin, so the example wires it to 5 V only as a guess; check the module's own page before you rely on it."),
              P_("SIG", "S", "sig_in", "Control input (photo label S). LOW (0 to 1.5 V) turns the relay on; HIGH (3 to 5 V) turns it off (wiki).")],
        parts=[part("ssr_body", "Solid-state relay body", "The solid-state switch that opens and closes the load. Drawn as a simple block."),
               part("load_terminal", "Load terminal block", "The screw terminal for the switched load. Mains wiring belongs in an enclosure, not on a bench.")],
        gotchas=["The control is active LOW. Writing LOW turns the load on, which is the reverse of most modules.",
                 "The load side is mains-rated on some versions. Do not connect mains to this module from the Uno without a proper enclosure and a qualified check.",
                 "The wiki gives no supply range for the + pin. The 5 V wiring in this model is not from the wiki and should be checked."],
        model_notes="The header labels are the photo labels (-, +, S, top to bottom). The LOW-on and HIGH-off control levels are from the wiki text (0-1.5 V on, 3-5 V off). The wiki gives no supply range for the + pin, which this model marks as volts 5 V. The board and the solid-state body are placed by eye. The wiki's relay page also shows a 10 A contact table for a different relay, which is not used here.",
        sources=[src("Ks0263_keyestudio_Single_Solid_State_Relay_Module", "Keyestudio wiki: Ks0263 single solid state relay module", "text (active at LOW level, 0-1.5 V on, 3-5 V off), photo labels (-, +, S)")],
        code=dict(title="Switch the solid-state relay on D7", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("POS", "5V"), U("NEG", "GND_1"), U("SIG", "D7")],
    )))


RELAY_SKETCH = """
// Switch relay channels 1 and 2 on D2 and D3. The wiki says these modules are active HIGH:
// HIGH energises the relay coil, LOW releases it. The sketch alternates the two channels.
const int CH1 = 2;
const int CH2 = 3;

void setup() {
  pinMode(CH1, OUTPUT);
  pinMode(CH2, OUTPUT);
  digitalWrite(CH1, LOW);
  digitalWrite(CH2, LOW);
}

void loop() {
  digitalWrite(CH1, HIGH);
  delay(1000);
  digitalWrite(CH1, LOW);
  digitalWrite(CH2, HIGH);
  delay(1000);
  digitalWrite(CH2, LOW);
}
"""


def relay_data(n, page, label, mains_side):
    names = [f"IN{i}" for i in range(1, n + 1)]
    ins = [P_(nm, nm, "sig_in", f"Control input for relay {k + 1} (wiki: Pin 1 to Pin {n} are the controlling end; active at HIGH level).")
           for k, nm in enumerate(names)]
    if n == 8:
        vcc = P_("VCC", "VCC", "power", "Power supply (wiki: 'Power supply (VCC)'). The wiki title says '5V Relay Module', so 5 V is the supply.", accepts=[5.0, 5.0])
    else:
        vcc = P_("VCC", "VCC", "lead", "Power supply (wiki: 'Power supply (VCC)'). The wiki gives no voltage for this module, so no range is stated.")
    return dict(
        name=label, category="output",
        summary=f"A {n}-channel relay board. Each channel switches its own load, and the control inputs take TTL logic levels from the Uno.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Control signal", "TTL level, active at HIGH (wiki)"],
               ["Rated load", "10 A 250 VAC; 10 A 125 VAC; 10 A 30 DC; 10 A 28 VDC (wiki)"],
               ["Rated through-current", "10 A (NO), 5 A (NC) (wiki)"],
               ["Maximum switching voltage", "250 VAC, 30 VDC (wiki)"],
               ["Contact actuation time", "less than 10 ms (wiki)"],
               ["Channels", f"{n} (wiki model number)"]],
        pins=ins + [vcc, P_("GND", "GND", "gnd", "Ground (wiki: 'Ground (GND)').")],
        parts=[part("relay_1", "Relay 1", "The first relay: a coil and a set of NO / NC / COM contacts. Drawn as a simple block."),
               part("relay_2", "Relay 2", "The second relay block on the board.")],
        gotchas=["The contacts are rated for mains voltages (250 VAC). Do not switch mains through a bench setup; use an enclosure and a qualified check.",
                 "The control inputs are active HIGH: HIGH on the pin closes the relay. Some boards are active LOW; this one is not.",
                 "Several channels pull current from the Uno's 5 V pin together. Power the coils from a supply that can carry the load, not from the Uno."],
        model_notes=f"The control inputs and their order, VCC and GND are from the wiki's 'Definition of module pins' text. Active HIGH, the rated load table, through-current, switching voltage and contact time are from the wiki specification. The wiki gives no pin numbers and no board size, so the header order and the relay blocks are placed by eye. {mains_side}",
        sources=[src(page, f"Keyestudio wiki: {label}", "specs (TTL, active at HIGH level, 10A 250VAC / 125VAC / 30DC / 28VDC, 10A NO 5A NC, 250VAC 30VDC, <10 ms), pin definition text (Pin 1 to Pin %d controlling end, VCC, GND)" % n)],
        code=dict(title=f"Switch relay channels 1 and 2", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("IN1", "D2"), U("IN2", "D3"), U("VCC", "5V"), U("GND", "GND_1")],
    )


RELAY_DEFS = [
    ("keyestudio-relay-2ch", 2, "Ks0057_keyestudio_Dual_Relay_Module", "Keyestudio dual relay module (Ks0057)",
     "The wiki names this a dual relay module, so the pins are IN1 and IN2 with the wiki's VCC and GND."),
    ("keyestudio-relay-4ch", 4, "Ks0058_keyestudio_4-channel_Relay_Module", "Keyestudio 4-channel relay module (Ks0058)",
     "The wiki names this a 4-channel relay module, so the pins are IN1 to IN4 with the wiki's VCC and GND."),
    ("keyestudio-relay-8ch", 8, "Ks0059_keyestudio_8-channel_5V_Relay_Module", "Keyestudio 8-channel 5 V relay module (Ks0059)",
     "The wiki names this an 8-channel 5V relay module, so VCC is 5 V and the eight control pins are IN1 to IN8."),
]

for cid, n, page, label, mains in RELAY_DEFS:
    data = relay_data(n, page, label, mains)
    build = header_module(
        f"{label}. Units: mm. Z up, board bottom at z=0.\n"
        "The wiki gives no pin numbers and no board size, so the outline is placed by eye. The header order follows the wiki's\n"
        "pin list: controlling ends first, then VCC, then GND. Each relay is a simple block.",
        max(40.0, 8.0 + 9.0 * n), 30.0,
        [f"IN{i}" for i in range(1, n + 1)] + ["VCC", "GND"],
        {**{f"IN{i}": f"{i}" for i in range(1, n + 1)}, "VCC": "+", "GND": "-"},
        ['kit.box("relay_%d", 8.0, 9.0, 14.0, %.1f, 6.0, BT, P["plastic"], 0.3)' % (i, -((n - 1) * 4.5) + 9.0 * i) for i in range(n)],
        [("relay_1", -((n - 1) * 4.5), 6.0, BT + 7.0), ("relay_2", -((n - 1) * 4.5) + 9.0, 6.0, BT + 7.0)])
    PARTS.append(dict(cid=cid, sketch="switch_relays", sk=RELAY_SKETCH, build=build, data=data))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
