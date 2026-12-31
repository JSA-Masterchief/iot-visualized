"""Batch: DFRobot Gravity and Fermion modules, part 16 (round 15, group dfrobot5, third run).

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



# ================================================================ BATCH 16 (10 parts)

# ---- 11. SEN0562 IP68 waterproof ambient light sensor (I2C)
make(dict(
    cid="dfrobot-ambient-light-ip68-sen0562", sku="sen0562", name="DFRobot Gravity IP68 waterproof I2C ambient light sensor (SEN0562)",
    category="sensor",
    summary="A waterproof I2C ambient light sensor on four coloured wires. It reads 1 to 65535 lx from a 5 V supply.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "5V (wiki)"], ["Operating current", "1µA (wiki)"], ["Detection range", "1 - 65535lx (wiki)"],
           ["Accuracy", "1.2lx (wiki)"], ["Communication mode", "I2C (wiki)"], ["Operating temperature", "-40 to 85°C/-40 to 185℉ (wiki)"]],
    size=(30.0, 22.0),
    doc="DFRobot Gravity IP68 waterproof I2C ambient light sensor (SEN0562). Units: mm. Z up, board bottom at z=0.\nThe wiki gives the connections as four wire colours, not a board, so the 30 x 22 mm outline is a PLACEHOLDER. Pins on the -Y edge in the wiki's colour order: green SDA, yellow SCL, blue GND, red VCC. The sensor head is a shape placed by eye.",
    rows=[[Q("SDA", "SDA", "I2C data (green)", "io", "I2C Data Input (wiki pinout: green, SDA)."),
           Q("SCL", "SCL", "I2C clock (yellow)", "io", "I2C Clock Input (wiki pinout: yellow, SCL)."),
           Q("GND", "GND", "Power - (blue)", "gnd", "Power - (wiki pinout: blue, GND)."),
           Q("VCC", "VCC", "Power + (red)", "power", "Power + (wiki pinout: red, VCC). Supply voltage 5V (wiki).", [5.0, 5.0])]],
    count=4,
    body=['kit.cyl("sensor_head", 5.0, 8.0, 0.0, 8.0, BT, P["plastic"], 32)'],
    part_at={"sensor_head": (0.0, 8.0, BT + 0.5)},
    parts=[("sensor_head", "Waterproof sensor head", "The IP68 light sensor head on the end of the wire (wiki: waterproof digital ambient light sensor).")],
    gotchas=["The wiki gives a 5V supply, so use the Uno's 5V pin. Its I2C lines are at the same level.",
             "The wiki gives a detection range of 1 - 65535lx and an accuracy of 1.2lx. The wiki gives no board size, so the outline is a placeholder.",
             "The wire colours are the connection: green SDA, yellow SCL, blue GND and red VCC. Check the colours on your cable."],
    model_notes="Supply, current, range, accuracy, interface and temperature are from the wiki's specification table; the four wire colours and their functions are from its pinout table. The wiki gives no board size, so the outline is a placeholder. The sensor head is a shape placed by eye.",
    used="specs (5V, 1µA, 1 - 65535lx, 1.2lx, I2C, -40 to 85°C), pinout table (green SDA, yellow SCL, blue GND, red VCC)",
    pin_src="colour pinout table (SDA, SCL, GND, VCC)",
    wiring=[("SDA", "SDA"), ("SCL", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the light sensor",
    libs=[],
    sketch=("scan_ip68_light", I2C_SCAN),
))

# ---- 12. SEN0575 tipping bucket rain sensor
make(dict(
    cid="dfrobot-tipping-bucket-rain-sen0575", sku="sen0575", name="DFRobot Gravity tipping bucket rainfall sensor (SEN0575)",
    category="sensor",
    summary="A tipping-bucket rain gauge on a 32 x 37 mm Gravity board with I2C or UART output. Each tip of the bucket is one count of rain.",
    interfaces=["I2C", "UART"],
    specs=[["Working voltage", "3.3-5.5V DC (wiki)"], ["Working current", "<3mA (wiki)"], ["Output signal", "I2C/UART (wiki)"],
           ["Resolution", "0.28mm (wiki)"], ["Operating temperature", "-40 to 85°C (wiki)"], ["PCB size", "32mm x 37mm (wiki)"],
           ["Mounting hole size", "3.1mm (wiki)"], ["Weight", "119g (Tipping bucket), 5.3g (PCB) (wiki)"]],
    size=(32.0, 37.0),
    doc="DFRobot Gravity tipping bucket rainfall sensor (SEN0575). Units: mm. Z up, board bottom at z=0.\nPCB 32 x 37 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's numbered order: 1 D/T (SDA or TX), 2 C/R (SCL or RX), 3 - (GND), 4 + (3.3V/5V). The bucket is a shape placed by eye (the wiki gives its size as 118 x 59 x 80 mm).",
    rows=[[Q("D_T", "D/T", "SDA / TX", "io", "I2C data line SDA/UART data transmit-TX (wiki pin 1: D/T)."),
           Q("C_R", "C/R", "SCL / RX", "io", "I2C clock line SCL/UART data receive-RX (wiki pin 2: C/R)."),
           Q("GND", "-", "GND", "gnd", "GND (wiki pin 3: -)."),
           Q("VCC", "+", "Power +", "power", "3.3V/5V (wiki pin 4: +). Working voltage 3.3-5.5V DC.", [3.3, 5.5])]],
    count=4,
    body=['kit.cyl("bucket", 30.0, 14.0, 0.0, 6.0, BT + 2.0, P["plastic"], 48)'],
    part_at={"bucket": (0.0, 6.0, BT + 2.0)},
    parts=[("bucket", "Tipping bucket", "The two-chamber bucket that tips each time it fills, sending one pulse (wiki: tipping bucket rainfall sensor). Its size is 118 x 59 x 80 mm (wiki flipper size).")],
    gotchas=["The wiki gives I2C or UART output. The scan in this sketch finds the sensor only in I2C mode; check the board's mode before you wire it.",
             "The wiki gives a resolution of 0.28mm of rain per tip.",
             "The bucket is the large part of the kit (119g). The PCB is the part on the Uno; the bucket is a separate mechanical part."],
    model_notes="Voltage, current, output, resolution, temperature, PCB size and mounting hole are from the wiki's specification table; the four pins and order are from its numbered pinout table. The bucket is a shape placed by eye.",
    used="specs (3.3-5.5V DC, <3mA, I2C/UART, 0.28mm, -40 to 85°C, 32mm x 37mm, 3.1mm, 119g, 5.3g), pinout table (1 D/T, 2 C/R, 3 -, 4 +)",
    pin_src="pinout table (D/T, C/R, -, +)",
    wiring=[("D_T", "SDA"), ("C_R", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the rain sensor",
    libs=[],
    sketch=("scan_tipping_bucket", I2C_SCAN),
))

# ---- 13. SEN0514 ENS160 air quality sensor
make(dict(
    cid="dfrobot-ens160-air-quality-sen0514", sku="sen0514", name="DFRobot Gravity ENS160 air quality sensor (SEN0514)",
    category="sensor",
    summary="A 30 x 22 mm ENS160 air quality sensor on a Gravity I2C board. It reports eCO2 from 400 ppm and TVOC from 0 ppb at I2C addresses 0x52 or 0x53.",
    interfaces=["I2C"],
    specs=[["Power supply voltage", "3.3 V~5.5 V (wiki)"], ["Working current", "29 mA (wiki)"], ["Warm-up time", "<3 minutes (wiki)"],
           ["Interface mode", "I2C (wiki)"], ["I2C address", "0x52, 0x53 (wiki)"], ["Operating temperature range", "-40℃~85℃ (wiki)"],
           ["Working humidity range", "5 %RH~95 %RH (wiki)"], ["eCO2 measurement range", "400 ppm~65000 ppm (wiki)"],
           ["TVOC measuring range", "0 ppb~65000 ppb (wiki)"], ["Product size", "30×22 mm/1.18×0.87 inch (wiki)"]],
    size=(30.0, 22.0),
    doc="DFRobot Gravity ENS160 air quality sensor (SEN0514). Units: mm. Z up, board bottom at z=0.\nBoard 30 x 22 mm from the wiki's product size. Four pins on the -Y edge in the wiki's numbered order: 1 + (power), 2 - (GND), 3 C (SCL), 4 D (SDA). The ENS160 chip is a shape placed by eye.",
    rows=[[Q("VCC", "+", "Power +", "power", "Power + (wiki pin 1: Power +). Supply 3.3 V~5.5 V.", [3.3, 5.5]),
           Q("GND", "-", "GND", "gnd", "GND (wiki pin 2: GND)."),
           Q("SCL", "C", "I2C clock", "io", "I2C clock line (wiki pin 3: C, I2C clock line)."),
           Q("SDA", "D", "I2C data", "io", "I2C data line (wiki pin 4: D, I2C data line).")]],
    count=4,
    body=['kit.box("ens160_chip", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)'],
    part_at={"ens160_chip": (0.0, 4.0, BT + 1.0)},
    parts=[("ens160_chip", "ENS160 gas sensor chip", "The metal-oxide air quality chip at I2C address 0x52 or 0x53 (wiki).")],
    gotchas=["The wiki says the ENS160 needs at least 36 hours of continuous operation to leave its initial start-up phase, and it keeps the standard mode during that time.",
             "Powering the module off or changing its operating mode sends the sensor back to the start-up phase (wiki note).",
             "The wiki gives 29 mA working current and a warm-up time under 3 minutes."],
    model_notes="Voltage, current, warm-up, interface, addresses, ranges and product size are from the wiki's specification table; the pin order (+, -, C, D) is from its numbered pinout table, and the 36-hour note is from the wiki's note. The ENS160 chip is a shape placed by eye.",
    used="specs (3.3 V~5.5 V, 29 mA, <3 minutes, I2C, 0x52, 0x53, -40℃~85℃, 5 %RH~95 %RH, 400 ppm~65000 ppm, 0 ppb~65000 ppb, 30×22 mm), pinout table (1 +, 2 -, 3 C, 4 D), note (36 hours)",
    pin_src="pinout table (+, -, C, D)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the ENS160",
    libs=[],
    sketch=("scan_ens160", I2C_SCAN),
))

# ---- 14. SEN0617 BME688 AI environmental sensor
make(dict(
    cid="dfrobot-bme688-gravity-sen0617", sku="sen0617", name="DFRobot Gravity BME688 AI environmental sensor (SEN0617)",
    category="sensor",
    summary="A 30 x 22 mm BME688 environmental sensor on a Gravity I2C board. It measures temperature, humidity, barometric pressure and an air quality index (IAQ), and it has a reserved SPI interface.",
    interfaces=["I2C", "SPI"],
    specs=[["Working voltage", "3.3V-5.0V (wiki)"], ["Working current", "5mA（Operating current of 25mA with VOC measurement turned on） (wiki)"],
           ["Communications interface", "Gravity I2C (wiki)"], ["Reserved interface", "SPI (wiki)"],
           ["Temperature measurement range", "-40℃~+85℃ (wiki)"], ["Temperature measurement accuracy", "±0.5℃(0~65℃) (wiki)"],
           ["Humidity measurement range", "0-100%r.H. (wiki)"], ["Humidity measurement accuracy", "±3%r.H.(20-80% r.H.,25℃) (wiki)"],
           ["Barometric pressure measurement range", "300-1100hPa (wiki)"], ["IAQ range", "0-500 (wiki)"], ["Module size", "30 × 22(mm) (wiki)"]],
    size=(30.0, 22.0),
    doc="DFRobot Gravity BME688 AI environmental sensor (SEN0617). Units: mm. Z up, board bottom at z=0.\nBoard 30 x 22 mm from the wiki's module size. Four pins on the -Y edge in the wiki's pinout order: + (VCC 3.3~5V), - (GND), C (SCL), D (SDA). The BME688 chip is a shape placed by eye.",
    rows=[[Q("VCC", "+", "VCC", "power", "VCC 3.3~5V (wiki pinout: + VCC, 3.3~5V).", [3.3, 5.0]),
           Q("GND", "-", "GND", "gnd", "GND (wiki pinout: - GND)."),
           Q("SCL", "C", "I2C clock", "io", "I2C-SCL (wiki pinout: C SCL)."),
           Q("SDA", "D", "I2C data", "io", "I2C-SDA (wiki pinout: D SDA).")]],
    count=4,
    body=['kit.box("bme688_chip", 3.0, 3.0, 0.9, 0.0, 4.0, BT, P["ic"], 0.1)'],
    part_at={"bme688_chip": (0.0, 4.0, BT + 0.9)},
    parts=[("bme688_chip", "BME688 sensor chip", "The environmental sensor chip with a gas sensor for the IAQ index (wiki: AI environmental sensor).")],
    gotchas=["The wiki gives an IAQ range of 0-500, where a higher value means worse air quality.",
             "The wiki gives a 5mA working current and a 25mA operating current with VOC measurement turned on. Plan the supply for the higher figure.",
             "The wiki lists an SPI interface as reserved. Only the I2C pins are on this header."],
    model_notes="Voltage, current, interfaces, ranges, accuracies and module size are from the wiki's specification table; the four pins and their order are from its pinout table. The chip is a shape placed by eye.",
    used="specs (3.3V-5.0V, 5mA, 25mA with VOC, Gravity I2C, SPI reserved, -40℃~+85℃, ±0.5℃(0~65℃), 0-100%r.H., ±3%r.H.(20-80% r.H.,25℃), 300-1100hPa, 0-500, 30 × 22(mm)), pinout table (+ VCC, - GND, C SCL, D SDA)",
    pin_src="pinout table (+, -, C, D)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the BME688",
    libs=[],
    sketch=("scan_bme688", I2C_SCAN),
))

# ---- 15. SEN0619 BMM350 triple-axis magnetometer
make(dict(
    cid="dfrobot-bmm350-magnetometer-sen0619", sku="sen0619", name="DFRobot Gravity BMM350 triple-axis magnetometer (SEN0619)",
    category="sensor",
    summary="A BMM350 triple-axis magnetometer on a Gravity I2C board with an interrupt pin. It reads ±2000 µT with 0.1 µT resolution.",
    interfaces=["I2C", "Interrupt"],
    specs=[["Working voltage", "3.3V-5V (wiki)"], ["Working temperature", "-40~85°C (wiki)"], ["Protocol", "I2C (wiki)"],
           ["Resolution", "0.1uT (wiki)"], ["Zero drift", "±40uT (wiki)"], ["Detection range", "±2000μT (wiki)"],
           ["Working current", "200uA(Normal mode) (wiki)"], ["Noise", "190nT rms@xy axes 450nT rms@z axes (wiki)"], ["Startup time", "3ms (wiki)"]],
    size=(25.0, 20.0),
    doc="DFRobot Gravity BMM350 triple-axis magnetometer (SEN0619). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no board size, so the 25 x 20 mm outline is a PLACEHOLDER. Five pins on the -Y edge in the wiki's pin-table order: VCC, GND, SCL, SDA, INT. The BMM350 chip is a shape placed by eye.",
    rows=[[Q("VCC", "VCC", "Power", "power", "DC3.3V-5V (wiki pin table: VCC).", [3.3, 5.0]),
           Q("GND", "GND", "Ground", "gnd", "Ground (wiki pin table: GND)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C Clock (wiki pin table: SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C Data (wiki pin table: SDA)."),
           Q("INT", "INT", "Interrupt", "sig_out", "Interrupt (wiki pin table: INT).")]],
    count=5,
    body=['kit.box("bmm350_chip", 3.0, 3.0, 0.9, 0.0, 4.0, BT, P["ic"], 0.1)'],
    part_at={"bmm350_chip": (0.0, 4.0, BT + 0.9)},
    parts=[("bmm350_chip", "BMM350 magnetometer chip", "The three-axis magnetic sensing chip (wiki: triple-axis magnetometer for AR/VR).")],
    gotchas=["The wiki gives a detection range of ±2000μT and a resolution of 0.1uT, with a zero drift of ±40uT.",
             "The wiki lists an INT pin as an interrupt. Connect it only if you use the interrupt; the I2C reads work without it.",
             "The wiki gives no board size, so the outline is a placeholder."],
    model_notes="Voltage, temperature, protocol, resolution, range, current, noise and startup time are from the wiki's specification table; the five pins and their order are from its pin table. The wiki gives no board size, so the outline is a placeholder. The chip is a shape placed by eye.",
    used="specs (3.3V-5V, -40~85°C, I2C, 0.1uT, ±40uT, ±2000μT, 200uA, 190nT rms, 3ms), pin table (VCC, GND, SCL, SDA, INT)",
    pin_src="pin table (VCC, GND, SCL, SDA, INT)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the BMM350",
    libs=[],
    sketch=("scan_bmm350", I2C_SCAN),
))

# ---- 16. SEN0639 PAV3015 air velocity sensor
make(dict(
    cid="dfrobot-air-velocity-pav3015-sen0639", sku="sen0639", name="DFRobot Gravity PAV3015 air velocity sensor (SEN0639)",
    category="sensor",
    summary="A PAV3015 air velocity sensor on a Gravity I2C board, reading 0 to 15 m/s with 5 percent full-scale accuracy.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3-5V (wiki)"], ["Working temperature", "-25~+85℃ (wiki)"], ["Working humidity", "0~100%R.H(No condensation) (wiki)"],
           ["Working current", "10mA (wiki)"], ["Response time", "125ms (wiki)"], ["Range", "0~15m/s (wiki)"], ["Accuracy", "5% F.S (wiki)"]],
    size=(30.0, 30.0),
    doc="DFRobot Gravity PAV3015 air velocity sensor (SEN0639). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no board size, so the 30 x 30 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's pin-table order: VCC (DC 3.3V-5.5V input), GND, SCL, SDA. The sensor head is a shape placed by eye.",
    rows=[[Q("VCC", "VCC", "Power", "power", "DC 3.3V-5.5V Input (wiki pin table: VCC).", [3.3, 5.5]),
           Q("GND", "GND", "Ground", "gnd", "Ground (wiki pin table: GND)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C Clock (wiki pin table: SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C Data (wiki pin table: SDA).")]],
    count=4,
    body=['kit.cyl("air_head", 8.0, 6.0, 0.0, 4.0, BT, P["steel"], 32)'],
    part_at={"air_head": (0.0, 4.0, BT + 6.0)},
    parts=[("air_head", "Air velocity head", "The sensing head that picks up the air flow (wiki: air velocity sensor, 0 to 15 m/s).")],
    gotchas=["The wiki gives the response time as 125ms and the accuracy as 5% F.S. over 0 to 15 m/s.",
             "The wiki gives a working temperature of -25 to +85 degrees C and humidity of 0 to 100 percent R.H. with no condensation.",
             "The wiki gives no board size, so the outline is a placeholder."],
    model_notes="Supply, temperature, humidity, current, response time, range and accuracy are from the wiki's specification table; the four pins and their order are from its pin table. The wiki gives no board size, so the outline is a placeholder. The sensor head is a shape placed by eye.",
    used="specs (3.3-5V, -25~+85℃, 0~100%R.H(No condensation), 10mA, 125ms, 0~15m/s, 5% F.S), pin table (VCC, GND, SCL, SDA)",
    pin_src="pin table (VCC, GND, SCL, SDA)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the PAV3015",
    libs=[],
    sketch=("scan_pav3015", I2C_SCAN),
))

# ---- 17. SEN0456 MPX5700AP air pressure sensor
make(dict(
    cid="dfrobot-air-pressure-mpx5700-sen0456", sku="sen0456", name="DFRobot Gravity air pressure sensor MPX5700AP (SEN0456)",
    category="sensor",
    summary="An MPX5700AP air pressure sensor on a 32 x 43 mm Gravity I2C board. It measures 15 to 700 kPa.",
    interfaces=["I2C"],
    specs=[["Detection of physical quantities", "Air pressure (wiki)"], ["Working voltage", "3.3～5.5V DC (wiki)"],
           ["Power dissipation", "0.06W（5V） (wiki)"], ["Output signal", "I2C output（0~3V） (wiki)"], ["Measuring range", "15-700kPa (wiki)"],
           ["Resolution ratio", "≤1kPa (wiki)"], ["Working temperature", "0～85℃ (wiki)"], ["Circuit board size", "32mm*43mm (wiki)"]],
    size=(32.0, 43.0),
    doc="DFRobot Gravity air pressure sensor MPX5700AP (SEN0456). Units: mm. Z up, board bottom at z=0.\nBoard 32 x 43 mm from the wiki's circuit board size. Four pins on the -Y edge in the wiki's numbered order: 1 D (SDA), 2 C (SCL), 3 - (GND), 4 + (Vcc). The pressure port and chip are shapes placed by eye.",
    rows=[GRAVITY4("I2C data line SDA (wiki pin 1: D).", "I2C clock line SCL (wiki pin 2: C).", "GND (wiki pin 3: -).", "Vcc (wiki pin 4: +). Working voltage 3.3～5.5V DC.", [3.3, 5.5])],
    count=4,
    body=['kit.cyl("pressure_port", 3.5, 10.0, 0.0, -10.0, BT, P["steel"], 24)',
          'kit.box("mpx_chip", 6.0, 6.0, 2.0, 0.0, 8.0, BT, P["ic"], 0.2)'],
    part_at={"mpx_chip": (0.0, 8.0, BT + 2.0)},
    parts=[("mpx_chip", "Pressure sensor chip", "The MPX5700AP pressure element and its I2C output stage (wiki: air pressure, 15-700kPa)."),],
    gotchas=["The wiki gives a measuring range of 15-700kPa and a resolution of 1kPa or better. It gives no altitude formula.",
             "The wiki gives I2C output of 0 to 3 V. Use the I2C pins on the Uno's SDA and SCL.",
             "The wiki gives the operating temperature as 0 to 85 degrees C."],
    model_notes="Voltage, power, output, range, resolution, temperature and board size are from the wiki's specification table; the pin order (D, C, -, +) is from its numbered pinout table. The port and chip are shapes placed by eye.",
    used="specs (Air pressure, 3.3～5.5V DC, 0.06W（5V）, I2C output（0~3V）, 15-700kPa, ≤1kPa, 0～85℃, 32mm*43mm), pinout table (1 D, 2 C, 3 -, 4 +)",
    pin_src="pinout table (D, C, -, +)",
    wiring=[("D", "SDA"), ("C", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the pressure sensor",
    libs=[],
    sketch=("scan_mpx5700", I2C_SCAN),
))

# ---- 18. SEN0404 TCS3430 colour sensor (Gravity)
make(dict(
    cid="dfrobot-tcs3430-color-gravity-sen0404", sku="sen0404", name="DFRobot Gravity TCS3430 tristimulus colour sensor (SEN0404)",
    category="sensor",
    summary="A 22 x 27 mm TCS3430 tristimulus colour sensor on a Gravity I2C board, with an LED switch pin that lights the sensor's own LED. It answers at I2C address 0x39.",
    interfaces=["I2C"],
    specs=[["Power supply", "3.3V~5V (wiki)"], ["Operating current", "<5mA (wiki)"], ["LED operating current", "<15mA (wiki)"],
           ["I2C address", "0x39 (wiki)"], ["Operating temperature range", "-30℃~85℃ (wiki)"], ["Dimension", "22*27mm/0.87*1.06”  (wiki)"]],
    size=(22.0, 27.0),
    doc="DFRobot Gravity TCS3430 tristimulus colour sensor (SEN0404). Units: mm. Z up, board bottom at z=0.\nBoard 22 x 27 mm from the wiki's dimension. Five pins on the -Y edge in the wiki's numbered order: 1 + (power), 2 - (power -), 3 SCL, 4 SDA, 5 LED (switch). The TCS3430 chip is a shape placed by eye.",
    rows=[[Q("VCC", "+", "Power +", "power", "Power+ (wiki pin 1). Power supply 3.3V~5V.", [3.3, 5.0]),
           Q("GND", "-", "Power -", "gnd", "Power- (wiki pin 2)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C Clock line (wiki pin 3: SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C Data line (wiki pin 4: SDA)."),
           Q("LED", "LED", "LED switch", "io", "LED Switch (wiki pin 5: LED). Drives the sensor's LED; LED operating current <15mA.")]],
    count=5,
    body=['kit.box("tcs_chip", 4.0, 4.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)'],
    part_at={"tcs_chip": (0.0, 6.0, BT + 1.0)},
    parts=[("tcs_chip", "TCS3430 colour chip", "The tristimulus colour sensor chip at I2C address 0x39 (wiki).")],
    gotchas=["The wiki gives the I2C address as 0x39. The scan should list it.",
             "The LED pin switches the sensor's own LED. The wiki gives the LED current as under 15 mA.",
             "The wiki gives the module's operating current as under 5 mA."],
    model_notes="Voltage, current, LED current, address, temperature and dimension are from the wiki's specification table; the five pins and their order are from its numbered pinout table. The chip is a shape placed by eye.",
    used="specs (3.3V~5V, <5mA, <15mA, 0x39, -30℃~85℃, 22*27mm), pinout table (1 +, 2 -, 3 SCL, 4 SDA, 5 LED)",
    pin_src="pinout table (+, -, SCL, SDA, LED)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the TCS3430",
    libs=[],
    sketch=("scan_tcs3430", I2C_SCAN),
))

# ---- 19. SEN0486 2D QR code scanner
make(dict(
    cid="dfrobot-qr-code-scanner-sen0486", sku="sen0486", name="DFRobot Gravity 2D QR code scanner (SEN0486)",
    category="sensor",
    summary="A ring-type 2D QR code scanner with a 640 x 480 image sensor. It reads QR, Data Matrix and PDF417 codes and common 1D barcodes over I2C or UART.",
    interfaces=["I2C", "UART"],
    specs=[["Power supply", "DC3.3V/5V (wiki)"], ["Working current", "<70mA (wiki)"], ["Communication", "I2C, UART (wiki)"],
           ["Image pixel", "640*480 (wiki)"], ["Working temperature", "20°C ~60°C (wiki)"], ["Storage temperature", "-40°C ~80°C (wiki)"],
           ["Reading accuracy", "≥5mil (wiki)"], ["Environment light", "0~100000Lux (wiki)"]],
    size=(40.0, 40.0),
    doc="DFRobot Gravity 2D QR code scanner (SEN0486). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no board size, so the 40 x 40 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's numbered order: 1 SDA/TX, 2 SCL/RX, 3 GND, 4 VCC. The scanner lens and ring are shapes placed by eye.",
    rows=[[Q("SDA_TX", "SDA/TX", "SDA / TX", "io", "I2C communication data line / UART transmitting data line (wiki pin 1)."),
           Q("SCL_RX", "SCL/RX", "SCL / RX", "io", "I2C communication clock line / UART receiving data line (wiki pin 2)."),
           Q("GND", "GND", "Power -", "gnd", "Power - (wiki pin 3: GND)."),
           Q("VCC", "VCC", "Power +", "power", "Power + (3.3/5V) (wiki pin 4: VCC).", [3.3, 5.0])]],
    count=4,
    body=['kit.cyl("scan_ring", 18.0, 4.0, 0.0, 0.0, BT, P["plastic"], 40)',
          'kit.cyl("scan_lens", 4.0, 3.0, 0.0, 0.0, BT + 4.0, P["ic"], 24)'],
    part_at={"scan_lens": (0.0, 0.0, BT + 4.0)},
    parts=[("scan_lens", "Scanner lens", "The camera lens of the 640 x 480 image sensor (wiki: image pixel 640*480).")],
    gotchas=["The wiki gives I2C or UART. The I2C scan in this sketch finds the scanner only in I2C mode.",
             "The wiki gives a working temperature of 20 to 60 degrees C and a working current under 70 mA.",
             "The wiki gives the reading accuracy as 5 mil or better. The wiki gives no board size, so the outline is a placeholder."],
    model_notes="Voltage, current, interface, image size, temperature, reading accuracy and light range are from the wiki's specification table; the four pins and order are from its numbered pinout table. The wiki gives no board size, so the outline is a placeholder. The lens and ring are shapes placed by eye.",
    used="specs (DC3.3V/5V, <70mA, I2C, UART, 640*480, 20°C ~60°C, -40°C ~80°C, ≥5mil, 0~100000Lux), pinout table (1 SDA/TX, 2 SCL/RX, 3 GND, 4 VCC)",
    pin_src="pinout table (SDA/TX, SCL/RX, GND, VCC)",
    wiring=[("SDA_TX", "SDA"), ("SCL_RX", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the QR scanner",
    libs=[],
    sketch=("scan_qr_scanner", I2C_SCAN),
))

# ---- 20. SEN0434 STS35 temperature sensor
make(dict(
    cid="dfrobot-sts35-temperature-sen0434", sku="sen0434", name="DFRobot Fermion STS35 digital temperature sensor (SEN0434)",
    category="sensor",
    summary="A 20 x 17.5 mm STS35 digital temperature sensor on an I2C breakout. It reads -40 to 125 degrees C with ±0.1 degree accuracy.",
    interfaces=["I2C"],
    specs=[["Detection type", "temperature (wiki)"], ["Operating voltage", "3.3-5.5V DC (wiki)"], ["Power consumption", "0.05W (5V) //to be modified (wiki)"],
           ["Heating power consumption", "3.6-33mW (wiki)"], ["Output signal", "I2C (wiki)"], ["Measuring range", "-40-125℃ (wiki)"],
           ["Accuracy", "±0.1℃ (wiki)"], ["Resolution", "0.01℃ (wiki)"], ["Preheat", "≤1.5ms (Typical, 0.5ms) (wiki)"],
           ["Response time", ">2s (wiki)"], ["Operating temperature", "-40-125℃ (wiki)"], ["Size", "20×17.5×2mm/0.79×0.69×0.08\" (wiki)"]],
    size=(20.0, 17.5),
    doc="DFRobot Fermion STS35 digital temperature sensor (SEN0434). Units: mm. Z up, board bottom at z=0.\nBoard 20 x 17.5 mm from the wiki's size (20 x 17.5 x 2 mm). Six pins on the -Y edge in the wiki's numbered order: 1 RST, 2 ADDR, 3 SDA, 4 SCL, 5 GND, 6 VCC. The STS35 chip is a shape placed by eye.",
    rows=[[Q("RST", "RST", "Reset", "io", "Reset pin (pull down to reset) (wiki pin 1: RST)."),
           Q("ADDR", "ADDR", "I2C address select", "io", "I2C address pin (default to be 0x4B, pull-down address is 0x4A) (wiki pin 2: ADDR)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C data line (wiki pin 3: SDA)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C clock line (wiki pin 4: SCL)."),
           Q("GND", "GND", "GND", "gnd", "GND (wiki pin 5)."),
           Q("VCC", "VCC", "Power +", "power", "Power (wiki pin 6). Operating voltage 3.3-5.5V DC.", [3.3, 5.5])]],
    count=6,
    body=['kit.box("sts35_chip", 3.0, 3.0, 0.9, 0.0, 3.0, BT, P["ic"], 0.1)'],
    part_at={"sts35_chip": (0.0, 3.0, BT + 0.9)},
    parts=[("sts35_chip", "STS35 sensor chip", "The temperature sensing chip. Its default I2C address is 0x4B (wiki).")],
    gotchas=["The wiki gives the default I2C address as 0x4B. Pulling ADDR down selects 0x4A.",
             "The wiki gives a response time over 2 s and a heating power consumption of 3.6-33mW. Its readings are slow compared with a thermistor.",
             "The wiki's pin table labels pin 1 'Power Positive' for RST; its description says it is the reset pin, so follow the description."],
    model_notes="Voltage, power, output, ranges, accuracy, resolution, response and size are from the wiki's specification table; the six pins and their numbered order are from its pinout table. The chip is a shape placed by eye.",
    used="specs (temperature, 3.3-5.5V DC, 0.05W (5V), 3.6-33mW, I2C, -40-125℃, ±0.1℃, 0.01℃, ≤1.5ms, >2s, 20×17.5×2mm), pinout table (1 RST, 2 ADDR, 3 SDA, 4 SCL, 5 GND, 6 VCC)",
    pin_src="pinout table (RST, ADDR, SDA, SCL, GND, VCC)",
    wiring=[("SDA", "SDA"), ("SCL", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the STS35",
    libs=[],
    sketch=("scan_sts35", I2C_SCAN),
))
