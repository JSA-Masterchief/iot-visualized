"""Batch: DFRobot Gravity and Fermion modules, part 15 (round 15, group dfrobot5, third run).

Every spec, pin name and pin order comes from the DFRobot wiki page (wiki.dfrobot.com/<sku>/): its specification
table and its pinout table. Where the wiki gives no board size the model uses a PLACEHOLDER outline and says so in
model_notes. Headers, chips and fittings are simple shapes placed by eye.

    python tools/gen/batch_dfrobot_15.py      (from the repo root; writes components/<id>/)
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


def Q(pid, label, name, kind, text, accepts=None):
    """One header pin: id, silk-screen label, name, kind, text from the wiki, and the operating range if a supply."""
    d = pin(pid, name, kind, text, [])
    d["label"] = label
    if accepts:
        d["accepts"] = accepts
    return d


def U(pid, to):
    return dict(pin=pid, to=f"{UNO}:{to}")


def make(e):
    """Build one module from its data: a PCB of w x h mm, header rows on the -Y edge, body shapes, part anchors, JSON, sketch."""
    cid, sku = e["cid"], e["sku"]
    w, h = e["size"]
    rows = e["rows"]
    lines = [
        '"""' + e["doc"] + '"""',
        "import kit, fam",
        "kit.start()",
        "P = kit.palette()",
        "BT = 1.6",
        "fam.board(%s, %s, BT, %s, holes=[], hole_r=1.6)" % (w, h, BLACK),
    ]
    pins, labels_all = [], []
    for i, row in enumerate(rows):
        ids = [q["id"] for q in row]
        text = {q["id"]: q.pop("label") for q in row}
        x = e.get("row_x", [None] * len(rows))[i]
        if x is None:
            x = -(len(ids) - 1) * 1.27
        y = e.get("row_y", [None] * len(rows))[i]
        if y is None:
            y = -h / 2 + 2.5
        lines.append("fam.header_row(%r, %s, %s, BT, direction='x', label_side=1, label_text=%r)" % (ids, x, y, text))
        pins += row
    lines += e.get("body", [])
    for pid, (x, y, z) in e.get("part_at", {}).items():
        lines.append('kit.part_anchor("%s", %s, %s, %s)' % (pid, x, y, z))
    for pid_, _nm, _tx in e["parts"]:
        if pid_ not in e.get("part_at", {}):
            lines.append('kit.part_anchor("%s", 0.0, 0.0, %s)' % (pid_, BT + 1.0))
    lines.append("kit.export()")
    build = "\n".join(lines) + "\n"

    pins += e.get("extra_pins", [])
    n = len(pins)
    assert n == e["count"], f"{cid}: {n} pins, wiki table has {e['count']}"
    data = dict(
        name=e["name"], category=e["category"], summary=e["summary"],
        interfaces=e["interfaces"], camera=CAM,
        specs=e["specs"],
        pins=pins,
        parts=[part(pid, nm, tx) for pid, nm, tx in e["parts"]],
        gotchas=e["gotchas"],
        model_notes=e["model_notes"],
        sources=[S(f"DFRobot {sku.upper()} wiki", WIKI + sku + "/", e["used"])],
        code=dict(title=e["code_title"], fqbn="arduino:avr:uno", libraries=e.get("libs", [])),
        wiring=[U(p, t) for p, t in e["wiring"]],
    )
    sketch_name, sketch = e["sketch"]
    emit(cid, build, data, sketch_name, sketch)
    with open(VERIFIED, "a", encoding="utf-8") as f:
        f.write(f"{cid} | pins from DFRobot {sku.upper()} wiki, {e['pin_src']}; count {n} OK\n")


# ---------------------------------------------------------------- sketches (core libraries only unless noted)
I2C_SCAN = """
// Scan the I2C bus and print the address of every device that answers.
// The wiki gives the sensor's I2C address in its specification table; the scan shows it on your board.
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

ANALOG_READ = """
// Read the analog output on A0 and print the voltage (5 V reference on the Uno).
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.println(volts, 3);
  delay(200);
}
"""

PULSE_COUNT = """
// Count the pulses from the flow sensor's NPN output on D2 and print the count once a second.
// The wiki gives the output as an NPN pulse signal but no pulses-per-litre figure, so this prints the raw count.
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  pinMode(2, INPUT);
  attachInterrupt(digitalPinToInterrupt(2), countPulse, FALLING);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  unsigned long count = pulses;
  pulses = 0;
  interrupts();
  Serial.print("pulses in 1 s: ");
  Serial.println(count);
  delay(1000);
}
"""

ECHO_RANGE = """
// Trigger the URM09 on D7 and time the echo on the same pin (the wiki says D is TRIG/ECHO multiplexed).
const int SIG_PIN = 7;

void setup() {
  Serial.begin(9600);
}

void loop() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(SIG_PIN, LOW);
  pinMode(SIG_PIN, INPUT);
  unsigned long us = pulseIn(SIG_PIN, HIGH, 30000UL);
  if (us == 0) {
    Serial.println("no echo");
  } else {
    // Round trip at about 343 m/s is about 58 us per cm.
    Serial.print("distance cm: ");
    Serial.println(us / 58.0);
  }
  delay(200);
}
"""

GAS_V0 = """
// Read the raw probe voltage V0 on A0 (the wiki's additional pinout gives V0 as the raw output of the probe).
// The wiki recommends the calibrated UART or I2C data; this sketch shows the raw voltage only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.println(volts, 3);
  delay(500);
}
"""

PUMP_SERVO = """
// Drive the Gravity peristaltic pump on D9 with a servo-style pulse (the wiki gives 500 to 2500 us, 20 ms period).
// The wiki gives no direction for each pulse width; 1500 us is the stop point in the wiki's control table.
#include <Servo.h>

Servo pump;

void setup() {
  pump.attach(9);
  pump.writeMicroseconds(1500);
}

void loop() {
}
"""

NEOPIXEL = """
// Light the Gravity flexible RGB matrix on D6 with a red chase (SK6812 or WS2812 LEDs, 5 V).
#include <Adafruit_NeoPixel.h>

const int NUM_LEDS = 64;   // 8 x 8 for DFR0461; change to 256 for the 8 x 32 or 16 x 16 matrices.
Adafruit_NeoPixel strip(NUM_LEDS, 6, NEO_GRB + NEO_KHZ800);

void setup() {
  strip.begin();
  strip.setBrightness(40);
  strip.show();
}

void loop() {
  for (int i = 0; i < NUM_LEDS; i++) {
    strip.clear();
    strip.setPixelColor(i, strip.Color(255, 0, 0));
    strip.show();
    delay(30);
  }
}
"""

ST7789_SKETCH = """
// Draw on a Gravity 240 x 240 or 240 x 320 SPI TFT with an ST7789 driver. CS on D10, DC on D8, RES on D9.
#include <Adafruit_ST7789.h>
#include <SPI.h>

Adafruit_ST7789 tft(10, 8, 9);

void setup() {
  tft.init(240, 240);          // use tft.init(240, 320) for the 240 x 320 module (DFR0664)
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextColor(ST77XX_GREEN);
  tft.setTextSize(2);
  tft.setCursor(10, 10);
  tft.print("Hello");
}

void loop() {
}
"""

ST7735_SKETCH = """
// Draw on the Gravity 128 x 160 SPI TFT with an ST7735S driver (DFR0928). CS on D10, DC on D8, RES on D9.
#include <Adafruit_ST7735.h>
#include <SPI.h>

Adafruit_ST7735 tft(10, 8, 9);

void setup() {
  tft.initR(INITR_BLACKTAB);
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextColor(ST77XX_YELLOW);
  tft.setTextSize(2);
  tft.setCursor(10, 10);
  tft.print("Hello");
}

void loop() {
}
"""

ILI9341_SKETCH = """
// Fill the Gravity 320 x 240 SPI TFT with an ILI9341 driver (DFR0665). CS on D10, DC on D8, RES on D9.
// The touch chip (XPT2046) and SD card are not used by this sketch.
#include <Adafruit_ILI9341.h>
#include <SPI.h>

Adafruit_ILI9341 tft(10, 8, 9);

void setup() {
  tft.begin();
  tft.setRotation(1);
  tft.fillScreen(ILI9341_BLUE);
}

void loop() {
}
"""

OLED_SPI = """
// Draw text on the DFR0934 transparent OLED (SSD1309, 4-wire SPI). CS on D10, DC on D9, RES on D8.
// Use a 3.3 V supply for this module; the wiki gives its working voltage as 3.3V.
#include <Arduino.h>
#include <U8g2lib.h>
#include <SPI.h>

U8G2_SSD1309_128X64_NONAME2_F_4W_HW_SPI u8g2(U8G2_R0, 10, 9, 8);

void setup() {
  u8g2.begin();
}

void loop() {
  u8g2.clearBuffer();
  u8g2.setFont(u8g2_font_ncenB10_tr);
  u8g2.drawStr(0, 20, "Hello");
  u8g2.sendBuffer();
  delay(500);
}
"""

# ---------------------------------------------------------------- common header-pin groups
def GRAVITY4(d_text, c_text, gnd_text, pw_text, pw_accepts, prefix=""):
    """Four-pin Gravity sensor header: D (SDA), C (SCL), - (GND), + (power), in the wiki's table order."""
    return [
        Q(prefix + "D", "D", "Data", "io", d_text),
        Q(prefix + "C", "C", "Clock", "io", c_text),
        Q(prefix + "GND", "-", "GND", "gnd", gnd_text),
        Q(prefix + "VCC", "+", "Power +", "power", pw_text, pw_accepts),
    ]


# ================================================================ BATCH 15 (10 parts)

# ---- 1. DFR0830 360-degree tilt switch
TILT_BUILD_DOC = "DFRobot Gravity digital 360-degree tilt sensor (DFR0830). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no board size, so the 22 x 30 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: D (digital output), + (power), - (ground). The steel ball switch is a cylinder placed by eye."

make(dict(
    cid="dfrobot-tilt-360-dfr0830", sku="dfr0830", name="DFRobot Gravity digital 360 degree tilt sensor (DFR0830)",
    category="sensor",
    summary="A steel-ball tilt switch on a three-pin Gravity connector. Its digital output changes state when the board tilts past about 45 degrees.",
    interfaces=["Digital"],
    specs=[["Working voltage", "3.3/5V DC (wiki)"], ["Interface type", "Digital (wiki)"], ["Steel ball switch closed tilt switch angle", "45° (wiki)"]],
    size=(22.0, 30.0), doc=TILT_BUILD_DOC,
    rows=[[Q("D", "D", "Digital output", "sig_out", "Digital output (wiki pinout: D: Digital output)."),
           Q("VCC", "+", "Power", "power", "Power (wiki pinout: + : Power).", [3.3, 5.0]),
           Q("GND", "-", "Ground", "gnd", "Ground (wiki pinout: - : Ground).")]],
    count=3,
    body=['kit.cyl("ball_switch", 6.0, 8.0, 0.0, 0.0, BT, P["steel"], 32)',
          'kit.box("ball_cap", 10.0, 10.0, 2.0, 0.0, 0.0, BT + 8.0, P["plastic"], 0.5)'],
    part_at={"ball_switch": (0.0, 0.0, BT + 0.5)},
    parts=[("ball_switch", "Steel ball switch", "A metal ball that rolls to close the contact when the sensor tilts past 45 degrees (wiki)."),
           ("ball_cap", "Switch housing", "The plastic cover over the ball switch.")],
    gotchas=["The wiki gives the working voltage as 3.3/5V DC, so either logic level works. Read the pin with digitalRead.",
             "The wiki gives the switch angle as 45 degrees. It is a simple switch, not a measuring sensor: it tells you only whether the tilt is past that angle.",
             "The wiki gives no board size. The 22 x 30 mm outline is a placeholder."],
    model_notes="Working voltage, interface and the 45 degree switch angle are from the wiki's specification table. The three pins and their order (D, +, -) are from the wiki's pinout text. Board outline is a placeholder; the ball switch and housing are shapes placed by eye.",
    used="specs (3.3/5V DC, Digital, 45°), pinout text (D: Digital output ; + : Power - : Ground)",
    pin_src="pinout text (D, +, -)",
    wiring=[("D", "D2"), ("VCC", "5V"), ("GND", "GND_1")],
    code_title="Read the tilt switch on D2",
    libs=[],
    sketch=("read_tilt_switch", """
// Read the DFR0830 tilt switch on D2 and print the state. The wiki does not say which level means tilted,
// so check it on your board and change the comparison below if needed.
void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) == HIGH ? "high" : "low");
  delay(200);
}
"""),
))

# ---- 2-4. Gravity flexible RGB matrices DFR0461 (8x8), DFR0462 (8x32), DFR0463 (16x16)
def matrix_pins():
    return [
    Q("PWR5V", "5V", "Power +", "power", "Power + (wiki pinout: 5V, Power +).", [5.0, 5.0]),
    Q("GND", "GND", "Power -", "gnd", "Power - (wiki pinout: GND, Power -)."),
    Q("DIN", "DIN", "Data in", "io", "Data IN (wiki pinout: DIN, Data IN)."),
    Q("DOUT", "DOUT", "Data out", "sig_out", "Data OUT (wiki pinout: DOUT, Data OUT)."),
    ]
MATRIX_GOTCHAS = [
    "The wiki gives the LEDs as SK6812/WS2812, so use a NeoPixel-style library and a 5 V supply.",
    "DIN and DOUT are a daisy chain: DOUT feeds the next matrix's DIN, so a chain of matrices needs no extra wires.",
    "The wiki gives the operating temperature as -25 ~ 80 degrees C. The matrix is flexible, so the outline is a flat placeholder of the wiki's size.",
]
MATRIX_LIBS = ["Adafruit NeoPixel"]

make(dict(
    cid="dfrobot-flex-rgb-matrix-8x8-dfr0461", sku="dfr0461", name="DFRobot Gravity flexible 8x8 RGB LED matrix (DFR0461)",
    category="output",
    summary="A flexible 8 x 8 RGB LED matrix of SK6812/WS2812 LEDs on a Gravity 3-pin connector. Power and data run through the four pads listed on the wiki.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "5V (wiki)"], ["LED type", "SK6812/WS2812 (wiki)"],
           ["Communication interface", "Gravity 3Pin interface (wiki)"], ["Operating temperature", "-25 ~ 80 ℃ (wiki)"]],
    size=(40.0, 40.0),
    doc="DFRobot Gravity flexible 8x8 RGB LED matrix (DFR0461). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no dimension, so the 40 x 40 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's order: 5V, GND, DIN, DOUT. The LEDs are shapes placed by eye.",
    rows=[matrix_pins()], count=4,
    body=['kit.box("led_grid", 32.0, 32.0, 0.6, 0.0, 2.0, BT, P["plastic"], 0.1)',
          'kit.box("driver_a", 3.0, 2.0, 1.0, -14.0, -12.0, BT, P["ic"], 0.1)'],
    part_at={"led_grid": (0.0, 2.0, BT + 0.6)},
    parts=[("led_grid", "8 x 8 RGB LED grid", "64 RGB LEDs in an 8 x 8 grid, each an SK6812 or WS2812 (wiki)."),
           ("driver_a", "Input chip", "The first LED in the chain. Its DIN takes the data and DOUT passes it on.")],
    gotchas=MATRIX_GOTCHAS,
    model_notes="Pin labels, order (5V, GND, DIN, DOUT), LED type, operating voltage, interface and temperature are from the wiki's specification and pinout tables. The wiki gives no dimension, so the outline is a placeholder. The LED grid is a shape placed by eye.",
    used="specs (5V, SK6812/WS2812, Gravity 3Pin interface, -25 ~ 80 ℃), pinout table (1 5V Power +, 2 GND Power -, 3 DIN Data IN, 4 DOUT Data OUT)",
    pin_src="pinout table (5V, GND, DIN, DOUT)",
    wiring=[("PWR5V", "5V"), ("GND", "GND_1"), ("DIN", "D6")],
    code_title="Chase a red dot across the 8x8 matrix",
    libs=MATRIX_LIBS,
    sketch=("chase_matrix_8x8", NEOPIXEL),
))

make(dict(
    cid="dfrobot-flex-rgb-matrix-8x32-dfr0462", sku="dfr0462", name="DFRobot Gravity flexible 8x32 RGB LED matrix (DFR0462)",
    category="output",
    summary="A flexible 8 x 32 RGB LED matrix of SK6812/WS2812 LEDs, 80 x 320 mm, on a Gravity 3-pin connector. It is the long version of the 8 x 8 flexible matrix.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "5V (wiki)"], ["LED type", "SK6812/WS2812 (wiki)"],
           ["Communication interface", "Gravity 3Pin interface (wiki)"], ["Operating temperature", "-25 ~  80 ℃ (wiki)"],
           ["Dimension", "80*320 mm/3.15*12.60 inches (wiki)"], ["Weight", "188g (wiki)"]],
    size=(80.0, 320.0),
    doc="DFRobot Gravity flexible 8x32 RGB LED matrix (DFR0462). Units: mm. Z up, board bottom at z=0.\nBoard 80 x 320 mm from the wiki's dimension line. Four pins on the -Y edge in the wiki's order: 5V, GND, DIN, DOUT. The LED panel is a shape placed by eye.",
    rows=[matrix_pins()], count=4,
    body=['kit.box("led_panel", 74.0, 314.0, 0.6, 0.0, 0.0, BT, P["plastic"], 0.1)'],
    part_at={"led_panel": (0.0, 0.0, BT + 0.6)},
    parts=[("led_panel", "8 x 32 RGB LED panel", "256 RGB LEDs in an 8 x 32 panel, each an SK6812 or WS2812 (wiki LED type; 8 x 32 is the product name).")],
    gotchas=MATRIX_GOTCHAS + ["The wiki gives 188g and an 80 x 320 mm size. Power a long chain from a supply that can carry the current; the wiki does not give a current figure."],
    model_notes="Pin labels, order, LED type, operating voltage, interface, temperature, dimension and weight are from the wiki's specification and pinout tables. The LED panel is a shape placed by eye.",
    used="specs (5V, SK6812/WS2812, Gravity 3Pin interface, -25 ~ 80 ℃, 80*320 mm, 188g), pinout table (5V, GND, DIN, DOUT)",
    pin_src="pinout table (5V, GND, DIN, DOUT)",
    wiring=[("PWR5V", "5V"), ("GND", "GND_1"), ("DIN", "D6")],
    code_title="Chase a red dot across the 8x32 matrix",
    libs=MATRIX_LIBS,
    sketch=("chase_matrix_8x32", NEOPIXEL.replace("const int NUM_LEDS = 64;", "const int NUM_LEDS = 256;")),
))

make(dict(
    cid="dfrobot-flex-rgb-matrix-16x16-dfr0463", sku="dfr0463", name="DFRobot Gravity flexible 16x16 RGB LED matrix (DFR0463)",
    category="output",
    summary="A flexible 16 x 16 RGB LED matrix of SK6812/WS2812 LEDs, 160 x 160 mm, on a Gravity 3-pin connector.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "5V (wiki)"], ["LED type", "SK6812/WS2812 (wiki)"],
           ["Communication interface", "Gravity 3Pin interface (wiki)"], ["Operating temperature", "-25 ~ 80 ℃ (wiki)"],
           ["Dimension", "160*160 mm/6.3*6.3 inches (wiki)"], ["Weight", "172g (wiki)"]],
    size=(160.0, 160.0),
    doc="DFRobot Gravity flexible 16x16 RGB LED matrix (DFR0463). Units: mm. Z up, board bottom at z=0.\nBoard 160 x 160 mm from the wiki's dimension line. Four pins on the -Y edge in the wiki's order: 5V, GND, DIN, DOUT. The LED panel is a shape placed by eye.",
    rows=[matrix_pins()], count=4,
    body=['kit.box("led_panel", 150.0, 150.0, 0.6, 0.0, 6.0, BT, P["plastic"], 0.1)'],
    part_at={"led_panel": (0.0, 6.0, BT + 0.6)},
    parts=[("led_panel", "16 x 16 RGB LED panel", "256 RGB LEDs in a 16 x 16 panel, each an SK6812 or WS2812 (wiki LED type; 16 x 16 is the product name).")],
    gotchas=MATRIX_GOTCHAS,
    model_notes="Pin labels, order, LED type, operating voltage, interface, temperature, dimension and weight are from the wiki's specification and pinout tables. The LED panel is a shape placed by eye.",
    used="specs (5V, SK6812/WS2812, Gravity 3Pin interface, -25 ~ 80 ℃, 160*160 mm, 172g), pinout table (5V, GND, DIN, DOUT)",
    pin_src="pinout table (5V, GND, DIN, DOUT)",
    wiring=[("PWR5V", "5V"), ("GND", "GND_1"), ("DIN", "D6")],
    code_title="Chase a red dot across the 16x16 matrix",
    libs=MATRIX_LIBS,
    sketch=("chase_matrix_16x16", NEOPIXEL.replace("const int NUM_LEDS = 64;", "const int NUM_LEDS = 256;")),
))

# ---- 5. DFR1261 Gravity peristaltic pump V2
make(dict(
    cid="dfrobot-peristaltic-pump-v2-dfr1261", sku="dfr1261", name="DFRobot Gravity peristaltic pump V2 (DFR1261)",
    category="output",
    summary="A 12 V peristaltic pump driven by a servo-style PPM signal on a Gravity 3-pin connector. Its logic side runs from 3.3 V to 5 V and its motor from a 12 V barrel jack.",
    interfaces=["PWM"],
    specs=[["Power supply", "DC 12V (wiki)"], ["Power interface", "DC2.1 (Outer Diameter: 5.5mm / Inner Diameter: 2.1mm) (wiki)"],
           ["Control signal", "PPM (Servo signal, 20ms period, high-level pulse: 0.5~2.5ms) (wiki)"],
           ["Control interface", "Gravity 3Pin (Compatible servo pinout: Signal / VCC / GND) (wiki)"],
           ["Pump tube material", "BPT (resistant to acid, alkali, oil and aging) (wiki)"]],
    size=(60.0, 60.0),
    doc="DFRobot Gravity peristaltic pump V2 (DFR1261). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no board size, so the 60 x 60 mm footprint is a PLACEHOLDER. Three control pins on the -Y edge in the wiki's table order: D (signal), - (ground), + (3.3 to 5 V logic). The 12 V DC2.1 jack is a pin on the +Y edge. The pump head and tube are shapes placed by eye.",
    rows=[[Q("D", "D", "Signal", "io", "Digital signal (servo signal) input (wiki pin table: D)."),
           Q("GND", "-", "Ground", "gnd", "Ground (wiki pin table: -)."),
           Q("VCC", "+", "Logic power", "power", "DC 3.3~5V logic power supply (wiki pin table: +).", [3.3, 5.0])]],
    count=4,
    extra_pins=[Q("DC12V", "DC2.1", "12V DC supply", "power", "12V DC Power supply on the DC2.1 jack (wiki pinout: DC2.1 jack, 12V DC Power supply).", [12.0, 12.0])],
    body=['kit.cyl("pump_head", 14.0, 10.0, 0.0, 12.0, BT, P["steel"], 40)',
          'kit.box("jack_frame", 9.0, 9.0, 9.0, 22.0, 14.0, BT, P["plastic"], 0.3)',
          'kit.pin_anchor("DC12V", 22.0, 24.0, BT + 4.0)'],
    part_at={"pump_head": (0.0, 12.0, BT + 10.0)},
    parts=[("pump_head", "Pump head", "The gear-driven pump head that squeezes the BPT tube. The wiki says the gears prevent slippage under high loads.")],
    gotchas=["The pump needs a 12 V supply on its DC2.1 jack (wiki). The Uno's 5 V pin is for the logic side only.",
             "The control pulse is 0.5 to 2.5 ms in a 20 ms period (wiki). The wiki gives no direction for each pulse width, so check the direction with your tube before you run it.",
             "The 12 V jack is listed as a pin in the wiki's table. Its polarity is on the jack; the wiki gives only 'DC2.1 jack: 12V DC Power supply'."],
    model_notes="Power, control signal, interface, tube material and the four pin rows (D, -, +, DC2.1 jack) are from the wiki's specification and pinout tables. The wiki gives no board size, so the footprint is a placeholder. The pump head and jack are shapes placed by eye.",
    used="specs (DC 12V, DC2.1, PPM 20ms 0.5~2.5ms, Gravity 3Pin, BPT), pinout table (D, -, +, DC2.1 jack 12V DC)",
    pin_src="pinout table (D, -, +, DC2.1 jack)",
    wiring=[("D", "D9"), ("VCC", "5V"), ("GND", "GND_1")],
    code_title="Stop the pump at the wiki's neutral pulse",
    libs=[],
    sketch=("run_pump", PUMP_SERVO),
))

# ---- 6. SEN0043 TEMT6000 ambient light sensor
make(dict(
    cid="dfrobot-ambient-light-temt6000-sen0043", sku="sen0043", name="DFRobot Gravity analog ambient light sensor TEMT6000 (SEN0043)",
    category="sensor",
    summary="An analog ambient light sensor with a TEMT6000 detector, 30 x 22 mm. It gives a 0 to 5 V output that rises with the light, for 1 to 1000 lux.",
    interfaces=["Analog"],
    specs=[["Supply voltage", "DC 3.3~5.5V (wiki)"], ["Operating temperature", "-40~85°C (wiki)"],
           ["Illumination range", "1 – 1000 Lux (wiki)"], ["Output", "analog voltage, 0 – 5V @VCC=5V (wiki)"],
           ["Module size", "30 x 22mm (wiki)"]],
    size=(30.0, 22.0),
    doc="DFRobot Gravity analog ambient light sensor TEMT6000 (SEN0043). Units: mm. Z up, board bottom at z=0.\nBoard 30 x 22 mm from the wiki's specification table. Three pins on the -Y edge in the wiki's cable-colour order: black GND, red VCC, other (output). The TEMT6000 detector is a shape placed by eye.",
    rows=[[Q("GND", "GND", "GND", "gnd", "GND (wiki pinout: black, GND)."),
           Q("VCC", "VCC", "VCC", "power", "Supply, DC 3.3~5.5V (wiki specification table: Supply Voltage).", [3.3, 5.5]),
           Q("OUT", "OUT", "Analog output", "analog", "Output: analog voltage, 0 – 5V @VCC=5V (wiki pinout: other, output).")]],
    count=3,
    body=['kit.box("temt_body", 6.0, 5.0, 4.0, -9.0, 2.0, BT, P["ic"], 0.3)'],
    part_at={"temt_body": (-9.0, 2.0, BT + 4.0)},
    parts=[("temt_body", "TEMT6000 detector", "The ambient light detector. Its spectral response is close to the human eye, per the wiki.")],
    gotchas=["The wiki gives the output as 0 – 5V at VCC = 5V, so the Uno's A0 reads the full range at 5 V supply.",
             "The wiki gives 1 – 1000 Lux. Above that the output saturates; the wiki gives no lux formula, so read the voltage and calibrate against a reference meter.",
             "The wiki lists the cable colours as black GND, red VCC and blue output. Its pinout table shows the output as 'other'; check the colour on your cable."],
    model_notes="Supply voltage, temperature, illumination range, output and size are from the wiki's specification table. The three pins (GND, VCC, output) are from the wiki's cable-colour pinout table. The detector is a shape placed by eye.",
    used="specs (DC 3.3~5.5V, -40~85°C, 1 – 1000 Lux, 0 – 5V @VCC=5V, 30 x 22mm), pinout table (black GND, red VCC, other output)",
    pin_src="cable-colour pinout table (GND, VCC, output)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("OUT", "A0")],
    code_title="Read the ambient light voltage on A0",
    libs=[],
    sketch=("read_ambient_light", ANALOG_READ),
))

# ---- 7. SEN0497 DHT20 temperature and humidity sensor
make(dict(
    cid="dfrobot-dht20-sen0497", sku="sen0497", name="DFRobot Gravity DHT20 temperature and humidity sensor (SEN0497)",
    category="sensor",
    summary="A 22 x 33 mm temperature and humidity sensor on a Gravity 4-pin I2C connector. It reads -40 to +80 degrees C and 0 to 100 percent RH at I2C address 0x38.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3V ~ 5.5V DC (wiki)"], ["Operating current", "<1mA (wiki)"],
           ["Output signal", "I2C (0×38) (wiki)"], ["Temperature range", "-40 ~ +80°C ± 0.5°C (wiki)"],
           ["Humidity range", "0 ~ 100%RH ± 3%RH (25°C) (wiki)"], ["Resolution", "0.01 ℃, 0.024%RH (wiki)"],
           ["Circuit board dimension", "22×33mm/0.87×1.30\" (wiki)"]],
    size=(22.0, 33.0),
    doc="DFRobot Gravity DHT20 temperature and humidity sensor (SEN0497). Units: mm. Z up, board bottom at z=0.\nBoard 22 x 33 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's numbered order: 1 D (SDA), 2 C (SCL), 3 - (GND), 4 + (power). The sensor chip is a shape placed by eye.",
    rows=[GRAVITY4("I2C data line SDA (wiki pin 1: D).", "I2C clock line SCL (wiki pin 2: C).", "GND power negative (wiki pin 3: -).", "Power positive (wiki pin 4: +). Operating voltage 3.3V ~ 5.5V DC.", [3.3, 5.5])],
    count=4,
    body=['kit.box("dht20_chip", 3.0, 3.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)'],
    part_at={"dht20_chip": (0.0, 6.0, BT + 1.0)},
    parts=[("dht20_chip", "DHT20 sensor chip", "The temperature and humidity sensing chip. It answers at I2C address 0x38 (wiki).")],
    gotchas=["The wiki gives the I2C address as 0x38. The I2C scan in this sketch should list it.",
             "The wiki gives an operating voltage of 3.3V ~ 5.5V. Use the Uno's 5V pin.",
             "The wiki gives a 0.01 ℃ resolution and ± 0.5 ℃ accuracy at -40 ~ +80 °C; check your readings against a reference before you rely on them."],
    model_notes="Voltage, current, output, ranges, resolution and board size are from the wiki's specification table; the pin order (D, C, -, +) is from its numbered pinout table. The sensor chip is a shape placed by eye.",
    used="specs (3.3V ~ 5.5V DC, <1mA, I2C (0×38), -40 ~ +80°C ± 0.5°C, 0 ~ 100%RH ± 3%RH, 22×33mm), pinout table (1 D, 2 C, 3 -, 4 +)",
    pin_src="pinout table (D, C, -, +)",
    wiring=[("D", "SDA"), ("C", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the DHT20",
    libs=[],
    sketch=("scan_dht20", I2C_SCAN),
))

# ---- 8. SEN0528 AHT20 temperature and humidity sensor
make(dict(
    cid="dfrobot-aht20-gravity-sen0528", sku="sen0528", name="DFRobot Gravity AHT20 temperature and humidity sensor (SEN0528)",
    category="sensor",
    summary="A 30 x 20.5 mm AHT20 temperature and humidity sensor on a Gravity I2C board at address 0x38. It runs from 2 V to 5 V and draws 0.27 mA at 3.3 V.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "DC2V~5V (wiki)"], ["Operating current", "0.27mA (at 3.3V) (wiki)"],
           ["Communication protocol", "I2C (wiki)"], ["I2C address", "0x38 (wiki)"],
           ["Dimension", "30mm×20.5mm/1.18×0.81\" (wiki)"], ["Humidity accuracy", "±2 %RH (wiki)"],
           ["Temperature resolution", "0.01℃ (wiki)"], ["Temperature accuracy error", "±0.3℃ (wiki)"]],
    size=(30.0, 20.5),
    doc="DFRobot Gravity AHT20 temperature and humidity sensor (SEN0528). Units: mm. Z up, board bottom at z=0.\nBoard 30 x 20.5 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's pinout order: + (power), - (negative), SCL, SDA. The AHT20 chip is a shape placed by eye.",
    rows=[[Q("VCC", "+", "Power +", "power", "Positive power supply, DC 2V~5V (wiki pinout: + Positive Power Supply).", [2.0, 5.0]),
           Q("GND", "-", "Power -", "gnd", "Negative power supply (wiki pinout: - Negative Power Supply)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C clock line (wiki pinout: SCL I2C Clock Line)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C data line (wiki pinout: SDA I2C Data Line).")]],
    count=4,
    body=['kit.box("aht20_chip", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)'],
    part_at={"aht20_chip": (0.0, 4.0, BT + 1.0)},
    parts=[("aht20_chip", "AHT20 sensor chip", "The temperature and humidity sensing chip, at I2C address 0x38 (wiki).")],
    gotchas=["The wiki gives the I2C address as 0x38 and the operating voltage as DC2V~5V, so the Uno's 5V pin is in range.",
             "The wiki gives the operating current as 0.27mA at 3.3V. The 5 V supply draws slightly more; the wiki gives no 5 V figure.",
             "The pin labels are + and -, not VCC and GND. Check the silk-screen on the board before you wire it."],
    model_notes="Voltage, current, address, dimension, humidity and temperature figures are from the wiki's specification table; the pin order (+, -, SCL, SDA) is from its pinout table. The sensor chip is a shape placed by eye.",
    used="specs (DC2V~5V, 0.27mA (at 3.3V), I2C, 0x38, 30mm×20.5mm, ±2 %RH, 0.01℃, ±0.3℃), pinout table (+, -, SCL, SDA)",
    pin_src="pinout table (+, -, SCL, SDA)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the AHT20",
    libs=[],
    sketch=("scan_aht20", I2C_SCAN),
))

# ---- 9. SEN0536 SCD41 CO2 sensor
make(dict(
    cid="dfrobot-scd41-co2-gravity-sen0536", sku="sen0536", name="DFRobot Gravity SCD41 infrared CO2 sensor (SEN0536)",
    category="sensor",
    summary="A 32 x 27 x 8 mm SCD41 infrared CO2 sensor on a Gravity I2C board at address 0x62. It measures 400 to 5000 ppm CO2, with temperature and humidity on the same chip.",
    interfaces=["I2C"],
    specs=[["Power supply", "3.3V to 5V (wiki)"], ["Average operating current", "<4 mA (wiki)"],
           ["I2C address", "0x62 (wiki)"], ["Product size", "32 × 27 × 8 mm (wiki)"],
           ["CO2 accuracy", "±(40 ppm + 5% MV) (wiki)"], ["CO2 measuring range", "400 – 5000 ppm (wiki)"],
           ["CO2 response time", "60 s (wiki)"], ["Humidity measuring range", "0 – 95% RH (wiki)"],
           ["Temperature accuracy", "±0.8 ℃ (wiki)"], ["Temperature measuring range", "-10 – 60 ℃ (wiki)"]],
    size=(32.0, 27.0),
    doc="DFRobot Gravity SCD41 infrared CO2 sensor (SEN0536). Units: mm. Z up, board bottom at z=0.\nBoard 32 x 27 mm from the wiki's product size (32 x 27 x 8 mm). Four pins on the -Y edge in the wiki's numbered order: 1 VCC (+), 2 GND (-), 3 SCL, 4 SDA. The SCD41 module is a shape placed by eye.",
    rows=[[Q("VCC", "+", "Power +", "power", "Power supply 3.3V to 5V (wiki specification table; pin 1 VCC +).", [3.3, 5.0]),
           Q("GND", "-", "Power -", "gnd", "Ground (wiki pin 2 GND -)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C clock line (wiki pin 3 SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C data line (wiki pin 4 SDA).")]],
    count=4,
    body=['kit.box("scd41_module", 24.0, 20.0, 6.0, 0.0, 2.0, BT, P["steel"], 0.5)'],
    part_at={"scd41_module": (0.0, 2.0, BT + 6.0)},
    parts=[("scd41_module", "SCD41 sensor module", "The infrared CO2 sensor module at I2C address 0x62 (wiki).")],
    gotchas=["The wiki gives the I2C address as 0x62, so the scan should list it. The sensor needs a warm-up before its readings settle; the wiki gives a 60 s CO2 response time.",
             "The wiki gives an average operating current below 4 mA. That is well within the Uno's 5 V supply.",
             "The wiki gives a measuring range of 400 – 5000 ppm. Readings outside that range are not in the spec."],
    model_notes="Power, current, address, product size, CO2 and temperature and humidity figures are from the wiki's specification tables; the pin order (VCC, GND, SCL, SDA) is from its numbered pinout table. The module is a shape placed by eye.",
    used="specs (3.3V to 5V, <4 mA, 0x62, 32 × 27 × 8 mm, ±(40 ppm + 5% MV), 400 – 5000 ppm, 60 s, 0 – 95% RH, ±0.8 ℃, -10 – 60 ℃), pinout table (1 VCC +, 2 GND -, 3 SCL, 4 SDA)",
    pin_src="pinout table (VCC, GND, SCL, SDA)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the SCD41",
    libs=[],
    sketch=("scan_scd41", I2C_SCAN),
))

# ---- 10. SEN0540 LTR390 UV and ambient light sensor
make(dict(
    cid="dfrobot-ltr390-uv-gravity-sen0540", sku="sen0540", name="DFRobot Gravity LTR390 UV light sensor (SEN0540)",
    category="sensor",
    summary="A 32 x 27 mm LTR390 UV light sensor with a DIP switch that selects I2C or UART. It measures 280 to 430 nm UV and 450 to 700 nm ambient light, at I2C address 0x1C.",
    interfaces=["I2C", "UART"],
    specs=[["MCU", "LTR390-UV-01 (wiki)"], ["Operating voltage", "DC 3.3V to 5V (wiki)"],
           ["Operating current", "about 2.73mA (18-bit data acquisition with a time of 100ms) (wiki)"],
           ["Communication interface", "I2C/UART (wiki)"], ["I2C address", "0x1C (wiki)"],
           ["UV response wavelength", "280nm to 430nm (wiki)"], ["ALS spectral response wavelength", "450nm to 700nm (wiki)"],
           ["Output type", "digital output (wiki)"], ["Dimension", "32mm×27mm/1.26×1.06\" (wiki)"]],
    size=(32.0, 27.0),
    doc="DFRobot Gravity LTR390 UV light sensor (SEN0540). Units: mm. Z up, board bottom at z=0.\nBoard 32 x 27 mm from the wiki's dimension. Four pins on the -Y edge in the wiki's pinout order: D/T (SDA or TXD), C/R (SCL or RXD), - (power negative), + (power positive). The LTR390 chip and the DIP switch are shapes placed by eye.",
    rows=[[Q("SDA_TXD", "D/T", "SDA / TXD", "io", "I2C data line SDA/UART transmit data (wiki pinout: D/T SDA/TXD)."),
           Q("SCL_RXD", "C/R", "SCL / RXD", "io", "I2C clock line SCL/UART receive data (wiki pinout: C/R SCL/RXD)."),
           Q("GND", "-", "Power -", "gnd", "Power negative (wiki pinout: - Power -)."),
           Q("VCC", "+", "Power +", "power", "Power positive, DC 3.3V to 5V (wiki pinout: + Power +).", [3.3, 5.0])]],
    count=4,
    body=['kit.box("ltr390_chip", 4.0, 4.0, 1.0, -6.0, 4.0, BT, P["ic"], 0.1)',
          'kit.box("dip_switch", 6.0, 3.0, 2.5, 6.0, 6.0, BT, P["plastic"], 0.2)'],
    part_at={"ltr390_chip": (-6.0, 4.0, BT + 1.0), "dip_switch": (6.0, 6.0, BT + 2.5)},
    parts=[("ltr390_chip", "LTR390 sensor chip", "The UV and ambient light sensor chip, at I2C address 0x1C (wiki)."),
           ("dip_switch", "Interface DIP switch", "Selects I2C or UART mode (wiki note: select I2C or UART mode by DIP switch).")],
    gotchas=["The wiki says to select I2C or UART with the DIP switch. The I2C scan finds the sensor only when the switch is on I2C.",
             "The wiki gives the I2C address as 0x1C.",
             "The wiki gives a 3.3V to 5V supply and about 2.73mA at an 18-bit, 100 ms acquisition."],
    model_notes="Supply, current, interface, address, wavelength ranges, output and dimension are from the wiki's specification table; the four pin labels and order are from its pinout table. The chip and DIP switch are shapes placed by eye.",
    used="specs (LTR390-UV-01, DC 3.3V to 5V, about 2.73mA (18-bit ... 100ms), I2C/UART, 0x1C, 280nm to 430nm, 450nm to 700nm, digital output, 32mm×27mm), pinout table (D/T SDA/TXD, C/R SCL/RXD, - Power -, + Power +)",
    pin_src="pinout table (D/T, C/R, -, +)",
    wiring=[("SDA_TXD", "SDA"), ("SCL_RXD", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the LTR390",
    libs=[],
    sketch=("scan_ltr390", I2C_SCAN),
))
