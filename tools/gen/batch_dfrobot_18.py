"""Batch: DFRobot Gravity and Fermion modules, part 18 (round 15, group dfrobot5, third run).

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



# ---- gas family builder: the wiki's Smart Gas Sensor page (one template, one SKU row per probe)
def gas(cid, sku, gas_name, rng, res, v0, vout1, t90, blurb):
    return dict(
        cid=cid, sku=sku, name=f"DFRobot Gravity smart {gas_name} gas sensor ({sku.upper()})", category="sensor",
        summary=f"A smart {gas_name} gas sensor on a 37 x 32 mm adapter. {blurb} It gives calibrated I2C or UART data, and the raw probe voltage V0 on a second header.",
        interfaces=["I2C", "UART", "Analog"],
        specs=[["Detection gas", f"{gas_name} (wiki SKU table, {sku.upper()})"],
               ["Detection range", f"{rng} (wiki)"], ["Resolution", f"{res} (wiki)"],
               ["V0 voltage output range", f"{v0} (wiki)"], ["Vout1", f"{vout1} (wiki)"],
               ["Response time (T90)", f"{t90} (wiki)"],
               ["Working voltage", "3.3 - 5.5 V DC (wiki)"], ["Working current", "< 5 mA (wiki)"],
               ["Detection error", "±10% of output value or ±5% of full scale (wiki)"],
               ["Working temperature", "−20 °C to 50 °C (wiki)"], ["Working humidity", "15–90% RH (non-condensing) (wiki)"],
               ["Adapter plate size", "37 × 32 mm (wiki)"]],
        size=(37.0, 32.0),
        doc=f"DFRobot Gravity smart {gas_name} gas sensor ({sku.upper()}). Units: mm. Z up, board bottom at z=0.\nAdapter plate 37 x 32 mm from the wiki's specification table. Two headers on the -Y edge in the wiki's order. The Gravity header: 1 D/T (I2C SDA or UART TX), 2 C/R (I2C SCL or UART RX), 3 - (GND), 4 + (3.3-5V). The additional header: 1 VCC, 2 GND, 3 V0 (raw probe output), 4 ALA (threshold alarm), 5 NA (reserved). The gas probe is a shape placed by eye.",
        rows=[[Q("D_T", "D/T", "I2C SDA / UART TX", "io", "I2C data line SDA / UART data transmitting-TX (wiki Gravity pin 1)."),
               Q("C_R", "C/R", "I2C SCL / UART RX", "io", "I2C clock line SCL / UART data receiving-RX (wiki Gravity pin 2)."),
               Q("GND", "-", "GND", "gnd", "GND (wiki Gravity pin 3)."),
               Q("VCC", "+", "Power +", "power", "Power supply + (3.3-5V compatible) (wiki Gravity pin 4).", [3.3, 5.5])],
              [Q("AD_VCC", "VCC", "Power +", "power", "Positive power supply (3.3-5V compatible) (wiki additional pin 1: VCC).", [3.3, 5.5]),
               Q("AD_GND", "GND", "GND", "gnd", "GND negative power supply (wiki additional pin 2: GND)."),
               Q("V0", "V0", "Raw probe voltage", "analog", "The raw voltage output of the gas probe (wiki additional pin 3: V0). Develop your own conversion from the original output."),
               Q("ALA", "ALA", "Threshold alarm", "sig_out", "Threshold alarm: the threshold is set through the API, and the pin goes high when the value exceeds it (wiki additional pin 4: ALA)."),
               Q("NA", "NA", "Reserved", "io", "Reserve custom pins (wiki additional pin 5: NA). Contact the maker for custom functions.")]],
        row_x=[-10.0, 2.0],
        count=9,
        body=['kit.cyl("probe", 8.0, 10.0, 0.0, 3.0, BT, P["mesh"], 32)',
              'kit.box("gas_chip", 4.0, 4.0, 1.0, -12.0, 6.0, BT, P["ic"], 0.1)'],
        part_at={"probe": (0.0, 3.0, BT + 10.0), "gas_chip": (-12.0, 6.0, BT + 1.0)},
        parts=[("probe", "Gas probe", f"The gas sensing element for {gas_name}. The wiki says different probes are needed for different gases."),
               ("gas_chip", "Signal chip", "The circuit that turns the probe signal into calibrated I2C or UART data and the raw V0 output.")],
        gotchas=["The wiki says the analog V0 is the original uncalibrated probe voltage. The UART and I2C data is factory calibrated, and the wiki recommends it unless you need the raw voltage.",
                 f"The wiki gives the detection range of this probe as {rng} with a resolution of {res}. Check the probe's SKU before you read it as a different gas.",
                 "The wiki gives a working temperature of −20 °C to 50 °C and a working humidity of 15–90% RH, non-condensing."],
        model_notes="Voltage, current, output, error, temperature, humidity and adapter size are from the wiki's shared specification table. The detection range, resolution, V0 range, Vout1 and response time are from the wiki's per-SKU table for this probe. The nine pins are the two headers in the wiki's pinout tables. The probe and chip are shapes placed by eye.",
        used=f"specs (3.3 - 5.5 V DC, < 5 mA, I2C, UART, 0-3 V, −20 °C to 50 °C, 15–90% RH, 37 × 32 mm; {gas_name} row {rng}, {res}, {v0}, {vout1}, {t90}), Gravity pinout table (D/T, C/R, -, +) and additional pinout table (VCC, GND, V0, ALA, NA)",
        pin_src="Gravity pinout table (4 pins) and additional pinout table (5 pins)",
        wiring=[("AD_VCC", "5V"), ("AD_GND", "GND_1"), ("V0", "A0")],
        code_title="Read the raw probe voltage V0 on A0",
        libs=[],
        sketch=("read_gas_v0", GAS_V0),
    )



# ================================================================ BATCH 18 (10 parts)

# ---- 31. DFR0979 CH423 I2C 24-IO expansion
make(dict(
    cid="dfrobot-ch423-io-expander-dfr0979", sku="dfr0979", name="DFRobot Gravity CH423 I2C 24-channel IO expansion (DFR0979)",
    category="module",
    summary="A 45 x 37 mm CH423 I2C I/O expander with 24 channels, for LEDs and switches. It occupies the I2C addresses 0x20 to 0x3F.",
    interfaces=["I2C", "GPIO"],
    specs=[["Power supply", "3.3V-5.5V (wiki)"], ["Static current", "1mA (wiki)"], ["IO continuous drive current", "15mA (wiki)"],
           ["Communication mode", "I2C (wiki)"], ["I2C address", "0x20-0x3F (This module will occupy the I2C addresses of 0x20-0x3F and can't be used with other I2C devices in the address range.) (wiki)"],
           ["Operating temperature", "-20℃-60℃ (wiki)"], ["Dimension", "45x37mm/1.77x1.46\" (wiki)"]],
    size=(45.0, 37.0),
    doc="DFRobot Gravity CH423 I2C 24-channel IO expansion (DFR0979). Units: mm. Z up, board bottom at z=0.\nBoard 45 x 37 mm from the wiki's dimension. Six pins on the -Y edge in the wiki's numbered order: 1 + (power), 2 - (power -), 3 C (I2C clock), 4 D (I2C data), 5 GPIO, 6 GPO. The CH423 chip is a shape placed by eye.",
    rows=[[Q("VCC", "+", "Power +", "power", "Power + (wiki pin 1: Power +). Power supply 3.3V-5.5V.", [3.3, 5.5]),
           Q("GND", "-", "Power -", "gnd", "Power - (wiki pin 2: Power -)."),
           Q("SCL", "C", "I2C clock", "io", "I2C Clock Line (wiki pin 3: C)."),
           Q("SDA", "D", "I2C data", "io", "I2C Data Line (wiki pin 4: D)."),
           Q("GPIO", "GPIO", "GPIO", "io", "Input and output pin (wiki pin 5: GPIO). Pull-up input in the pin mode table."),
           Q("GPO", "GPO", "GPO output", "sig_out", "Output pin (wiki pin 6: GPO). Default mode is open-drain or push-pull output.")]],
    count=6,
    body=['kit.box("ch423_chip", 6.0, 6.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)',
          'kit.box("led_strip", 18.0, 4.0, 1.0, 0.0, -4.0, BT, P["red"], 0.1)'],
    part_at={"ch423_chip": (0.0, 6.0, BT + 1.0), "led_strip": (0.0, -4.0, BT + 1.0)},
    parts=[("ch423_chip", "CH423 IO expander chip", "The I2C expander chip that adds 24 channels (wiki: CH423 I2C 24 Digital IO Expansion Module)."),
           ("led_strip", "Output LED row", "Shown as a row of LEDs at the outputs. The wiki says the outputs drive LEDs at up to 15mA each.")],
    gotchas=["The wiki says the module takes the whole I2C address range 0x20 to 0x3F, so no other I2C device can share it.",
             "The wiki gives 15mA as the continuous drive current on each IO. Keep the load within that figure.",
             "The wiki gives a pin mode table: the pins in one group must use the same mode at the same time, and different groups may differ."],
    model_notes="Supply, static current, drive current, interface, address range, temperature and dimension are from the wiki's specification table; the six pins and their numbered order are from its pinout table. The chip and LED row are shapes placed by eye.",
    used="specs (3.3V-5.5V, 1mA, 15mA, I2C, 0x20-0x3F, -20℃-60℃, 45x37mm), pinout table (1 +, 2 -, 3 C, 4 D, 5 GPIO, 6 GPO)",
    pin_src="pinout table (6 pins)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the CH423",
    libs=[],
    sketch=("scan_ch423", I2C_SCAN),
))

# ---- 32. SEN0502 360-degree rotary encoder (I2C)
make(dict(
    cid="dfrobot-rotary-encoder-360-sen0502", sku="sen0502", name="DFRobot Gravity 360-degree rotary encoder module (SEN0502)",
    category="sensor",
    summary="A 360-degree rotary encoder with 20 pulses per turn, on a Gravity I2C board. Up to four can share one bus through two Gravity connectors.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3V~5V (wiki)"], ["Total rotating angle", "360° (wiki)"], ["Pulses per revolution", "20 (wiki)"],
           ["Interface", "two Gravity connectors; I2C (wiki)"], ["Cascadable device number", "4 (wiki)"],
           ["Rotation lifespan", "30000±200 Cycles (wiki)"], ["Contact resistance", "≤100mΩ (wiki)"], ["Operating temperature", "-30℃~+80℃ (wiki)"]],
    size=(30.0, 30.0),
    doc="DFRobot Gravity 360-degree rotary encoder module (SEN0502). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no board size, so the 30 x 30 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's numbered order: 1 VCC/+, 2 GND/-, 3 SCL/C, 4 SDA/D. The knob is a cylinder placed by eye.",
    rows=[[Q("VCC", "VCC/+", "Power +", "power", "Power+ (wiki pin 1: VCC/+). Operating voltage 3.3V~5V.", [3.3, 5.0]),
           Q("GND", "GND/-", "Power -", "gnd", "Power- (wiki pin 2: GND/-)."),
           Q("SCL", "SCL/C", "I2C clock", "io", "I2C Clock line (wiki pin 3: SCL/C)."),
           Q("SDA", "SDA/D", "I2C data", "io", "I2C Data line (wiki pin 4: SDA/D).")]],
    count=4,
    body=['kit.cyl("knob", 12.0, 10.0, 0.0, 0.0, BT, P["plastic"], 48)',
          'kit.box("enc_chip", 4.0, 4.0, 1.0, -9.0, 9.0, BT, P["ic"], 0.1)'],
    part_at={"knob": (0.0, 0.0, BT + 10.0), "enc_chip": (-9.0, 9.0, BT + 1.0)},
    parts=[("knob", "Rotary knob", "The 360-degree knob with 20 pulses per turn (wiki)."),
           ("enc_chip", "Encoder chip", "The chip that counts the pulses and answers on I2C.")],
    gotchas=["The wiki says up to four of these can share one I2C bus, and it gives each a Gravity connector in and out.",
             "The wiki gives 20 pulses per revolution and a rotation life of 30000 cycles.",
             "The wiki gives no board size, so the outline is a placeholder."],
    model_notes="Voltage, angle, pulses, interface, cascade count, lifespan, contact resistance and temperature are from the wiki's specification table; the four pins and their order are from its pinout table. The wiki gives no board size, so the outline is a placeholder. The knob and chip are shapes placed by eye.",
    used="specs (3.3V~5V, 360°, 20, two Gravity connectors; I2C, 4, 30000±200 Cycles, ≤100mΩ, -30℃~+80℃), pinout table (1 VCC/+, 2 GND/-, 3 SCL/C, 4 SDA/D)",
    pin_src="pinout table (VCC, GND, SCL, SDA)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the encoder",
    libs=[],
    sketch=("scan_rotary_360", I2C_SCAN),
))

# ---- 33. SEN0485 capacitive non-contact liquid level sensor (IP67)
make(dict(
    cid="dfrobot-liquid-level-capacitive-sen0485", sku="sen0485", name="DFRobot Gravity capacitive non-contact liquid level sensor (SEN0485)",
    category="sensor",
    summary="An IP67 capacitive liquid level sensor that clips to the outside of a non-metallic container. It switches low when liquid is within 3 mm.",
    interfaces=["Digital"],
    specs=[["Supply voltage", "5V (wiki)"], ["Sensing distance", "3mm (wiki)"],
           ["Applicable medium", "0-100°C conductive liquid (can only detect non-metallic containers) (wiki)"],
           ["Output mode", "high/low(low level output) (wiki)"], ["Working current", "<5mA (wiki)"],
           ["Working temperature", "-5~80°C (wiki)"], ["Storage temperature", "-20~85°C (wiki)"], ["Protection level", "IP67 (wiki)"]],
    size=(30.0, 20.0),
    doc="DFRobot Gravity capacitive non-contact liquid level sensor (SEN0485). Units: mm. Z up, board bottom at z=0.\nThe wiki gives the connections as three wire colours and no board size, so the 30 x 20 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: green OUT, red VCC, black GND. The sensor pad is a shape placed by eye.",
    rows=[[Q("OUT", "OUT", "Signal output (green)", "sig_out", "Sensor signal output (wiki pinout: Green, OUT). Low level output when liquid is sensed."),
           Q("VCC", "VCC", "Power + (red)", "power", "Power supply + (wiki pinout: Red, VCC). Supply 5V.", [5.0, 5.0]),
           Q("GND", "GND", "Power - (black)", "gnd", "Power supply - (wiki pinout: Black, GND).")]],
    count=3,
    body=['kit.box("sense_pad", 20.0, 10.0, 0.6, 0.0, 0.0, BT, P["steel"], 0.1)'],
    part_at={"sense_pad": (0.0, 0.0, BT + 0.6)},
    parts=[("sense_pad", "Capacitive sensing pad", "The pad that senses the liquid through the wall of a non-metallic container (wiki: capacitive non-contact liquid level sensor).")],
    gotchas=["The wiki says it works only on non-metallic containers, and it senses liquid through the container wall.",
             "The wiki gives a 3mm sensing distance and a low-level output when liquid is sensed.",
             "The wiki gives IP67 protection and a working temperature of -5 to 80 degrees C."],
    model_notes="Supply, sensing distance, medium, output, current, temperature and protection are from the wiki's specification table; the three wire colours and their functions are from its pinout table. The wiki gives no board size, so the outline is a placeholder. The sensing pad is a shape placed by eye.",
    used="specs (5V, 3mm, 0-100°C conductive liquid (can only detect non-metallic containers), high/low(low level output), <5mA, -5~80°C, -20~85°C, IP67), pinout table (Green OUT, Red VCC, Black GND)",
    pin_src="colour pinout table (OUT, VCC, GND)",
    wiring=[("OUT", "D2"), ("VCC", "5V"), ("GND", "GND_1")],
    code_title="Read the liquid level output on D2",
    libs=[],
    sketch=("read_liquid_level", """
// Read the SEN0485 output on D2. The wiki says the output is low when liquid is sensed.
void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) == LOW ? "liquid" : "no liquid");
  delay(300);
}
"""),
))

# ---- 34-36. SEN0549 / SEN0550 / SEN0551 liquid flow sensors (NPN pulse output)
FLOW_PINS = lambda: [Q("OUT", "OUT", "Signal output (green)", "sig_out", "Signal Output (wiki pinout: Green Wire, OUT). NPN pulse output."),
                     Q("VCC", "VCC", "Power + (red)", "power", "Positive Power Supply 3.5V-24V (wiki pinout: Red Wire, VCC).", [3.5, 24.0]),
                     Q("GND", "GND", "Power - (black)", "gnd", "Negative Power Supply (wiki pinout: Black Wire, GND).")]
FLOW_WIRING = [("OUT", "D2"), ("VCC", "5V"), ("GND", "GND_1")]
FLOW_BODY = ['kit.cyl("pipe_fitting", 8.0, 20.0, 0.0, 0.0, BT, P["steel"], 32)',
             'kit.box("flow_pcb", 14.0, 10.0, 1.0, 0.0, -14.0, BT, P["ic"], 0.1)']
FLOW_PART_AT = {"pipe_fitting": (0.0, 0.0, BT + 10.0), "flow_pcb": (0.0, -14.0, BT + 1.0)}
FLOW_PARTS = [("pipe_fitting", "Threaded pipe fitting", "The threaded body that the water passes through, sized by the wiki's thread."),
              ("flow_pcb", "Pulse output board", "The board that makes the NPN pulse output as the impeller turns.")]
FLOW_GOTCHAS = ["The wiki gives the output as an NPN pulse signal. Count the pulses with an interrupt; the wiki gives no litres-per-pulse figure.",
                "The wiki gives a supply of 3.5V-24V. The Uno's 5V pin is in range, and the wiki gives 5V as the test voltage.",
                "The wiki gives no board size and the flow body is not a PCB, so the outline and body are placeholders."]

make(dict(
    cid="dfrobot-liquid-flow-g14-sen0549", sku="sen0549", name="DFRobot Gravity liquid flow sensor G1/4 (SEN0549)",
    category="sensor",
    summary="A G1/4 threaded liquid flow sensor with an NPN pulse output. It runs from 3.5 V to 24 V and reads 0.3 to 5 litres per minute.",
    interfaces=["Pulse"],
    specs=[["Operating voltage", "DC3.5-24V (wiki)"], ["Operating current", "≤10mA（DC5V） (wiki)"], ["Output", "NPN Pulse signal (wiki)"],
           ["Pipe diameter", "G1/4” (wiki)"], ["Thread outer diameter", "13mm (wiki)"], ["Thread length", "10mm (wiki)"],
           ["Water pressure resistance", "≤1.0MPA (wiki)"], ["Error", "±1%(0.3-5L/min) (wiki)"]],
    size=(30.0, 20.0),
    doc="DFRobot Gravity liquid flow sensor G1/4 (SEN0549). Units: mm. Z up, board bottom at z=0.\nThe wiki gives three wire colours and no board size, so the 30 x 20 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: green OUT, red VCC, black GND. The G1/4 pipe fitting is a cylinder of 13 mm outer diameter (wiki), shown by eye.",
    rows=[FLOW_PINS()], count=3,
    body=FLOW_BODY, part_at=FLOW_PART_AT, parts=FLOW_PARTS,
    gotchas=FLOW_GOTCHAS + ["The wiki gives a G1/4 thread of 13mm outer diameter and 10mm thread length, with a water pressure resistance of 1.0 MPa."],
    model_notes="Voltage, current, output, thread, pressure, error and the three wire colours are from the wiki's specification and pinout tables. The wiki gives no board size, so the outline is a placeholder. The pipe fitting and pulse board are shapes placed by eye.",
    used="specs (DC3.5-24V, ≤10mA（DC5V）, NPN Pulse signal, G1/4”, 13mm, 10mm, ≤1.0MPA, ±1%(0.3-5L/min)), pinout table (Green Wire OUT, Red Wire VCC 3.5V-24V, Black Wire GND)",
    pin_src="colour pinout table (OUT, VCC, GND)",
    wiring=FLOW_WIRING,
    code_title="Count the flow sensor pulses on D2",
    libs=[],
    sketch=("count_flow_g14", PULSE_COUNT),
))

make(dict(
    cid="dfrobot-liquid-flow-g12-sen0550", sku="sen0550", name="DFRobot Gravity liquid flow sensor G1/2 (SEN0550)",
    category="sensor",
    summary="A G1/2 threaded liquid flow sensor with an NPN pulse output. It runs from 3.5 V to 24 V and reads 30 to 1200 litres per hour.",
    interfaces=["Pulse"],
    specs=[["Operating voltage", "DC3.5~24V (wiki)"], ["Operating current", "≤10mA (DC5V) (wiki)"], ["Output mode", "NPN pulse signal (wiki)"],
           ["Pipe diameter", "G1/2 (wiki)"], ["Thread I.D.", "10mm/0.39\" (wiki)"], ["Thread O.D.", "20.5mm/0.81\" (wiki)"],
           ["Thread length", "29mm/1.14\" (wiki)"], ["Water pressure resistance", "≤1.2MPA (wiki)"], ["Flow range", "30-1200L/H (wiki)"],
           ["Error range", "±1% (5-600L/H) (wiki)"]],
    size=(30.0, 20.0),
    doc="DFRobot Gravity liquid flow sensor G1/2 (SEN0550). Units: mm. Z up, board bottom at z=0.\nThe wiki gives three wire colours and no board size, so the 30 x 20 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: green OUT, red VCC, black GND. The G1/2 pipe fitting (20.5 mm outer diameter, 29 mm long per the wiki) is shown by eye.",
    rows=[FLOW_PINS()], count=3,
    body=FLOW_BODY, part_at=FLOW_PART_AT, parts=FLOW_PARTS,
    gotchas=FLOW_GOTCHAS + ["The wiki gives a flow range of 30-1200 L/H, with an error of ±1% between 5 and 600 L/H."],
    model_notes="Voltage, current, output, thread, pressure, flow range, error and the three wire colours are from the wiki's specification and pinout tables. The wiki gives no board size, so the outline is a placeholder. The pipe fitting and pulse board are shapes placed by eye.",
    used="specs (DC3.5~24V, ≤10mA (DC5V), NPN pulse signal, G1/2, 10mm/0.39\", 20.5mm/0.81\", 29mm/1.14\", ≤1.2MPA, 30-1200L/H, ±1% (5-600L/H)), pinout table (Green Wire OUT, Red Wire VCC 3.5V-24V, Black Wire GND)",
    pin_src="colour pinout table (OUT, VCC, GND)",
    wiring=FLOW_WIRING,
    code_title="Count the flow sensor pulses on D2",
    libs=[],
    sketch=("count_flow_g12", PULSE_COUNT),
))

make(dict(
    cid="dfrobot-liquid-flow-g34-sen0551", sku="sen0551", name="DFRobot Gravity liquid flow sensor G3/4 (SEN0551)",
    category="sensor",
    summary="A G3/4 threaded liquid flow sensor with an NPN pulse output. It runs from 3.5 V to 24 V and reads 30 to 3000 litres per hour.",
    interfaces=["Pulse"],
    specs=[["Operating voltage", "DC3.5~24V (wiki)"], ["Operating current", "≤10mA (DC5V) (wiki)"], ["Output mode", "NPN pulse signal (wiki)"],
           ["Pipe diameter", "G3/4 (wiki)"], ["Thread I.D.", "16mm/0.63\" (wiki)"], ["Thread O.D.", "26mm/1.02\" (wiki)"],
           ["Thread length", "18.7mm/0.74\" (wiki)"], ["Water pressure resistance", "≤1.2MPA (wiki)"], ["Flow range", "30-3000L/H (wiki)"],
           ["Error", "±1% (20-3000L/H) (wiki)"]],
    size=(30.0, 20.0),
    doc="DFRobot Gravity liquid flow sensor G3/4 (SEN0551). Units: mm. Z up, board bottom at z=0.\nThe wiki gives three wire colours and no board size, so the 30 x 20 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: green OUT, red VCC, black GND. The G3/4 pipe fitting (26 mm outer diameter, 18.7 mm long per the wiki) is shown by eye.",
    rows=[FLOW_PINS()], count=3,
    body=FLOW_BODY, part_at=FLOW_PART_AT, parts=FLOW_PARTS,
    gotchas=FLOW_GOTCHAS + ["The wiki gives a flow range of 30-3000 L/H, with an error of ±1% between 20 and 3000 L/H."],
    model_notes="Voltage, current, output, thread, pressure, flow range, error and the three wire colours are from the wiki's specification and pinout tables. The wiki gives no board size, so the outline is a placeholder. The pipe fitting and pulse board are shapes placed by eye.",
    used="specs (DC3.5~24V, ≤10mA (DC5V), NPN pulse signal, G3/4, 16mm/0.63\", 26mm/1.02\", 18.7mm/0.74\", ≤1.2MPA, 30-3000L/H, ±1% (20-3000L/H)), pinout table (Green Wire OUT, Red Wire VCC 3.5V-24V, Black Wire GND)",
    pin_src="colour pinout table (OUT, VCC, GND)",
    wiring=FLOW_WIRING,
    code_title="Count the flow sensor pulses on D2",
    libs=[],
    sketch=("count_flow_g34", PULSE_COUNT),
))

# ---- 37. SEN0304 URM09 I2C ultrasonic distance sensor
make(dict(
    cid="dfrobot-ultrasonic-urm09-i2c-sen0304", sku="sen0304", name="DFRobot Gravity URM09 ultrasonic distance sensor, I2C (SEN0304)",
    category="sensor",
    summary="A 47 x 22 mm URM09 ultrasonic distance sensor on an I2C board. It measures 2 to 500 cm at 1 cm resolution over a 60 degree beam.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3V～5.5V DC (wiki)"], ["Operating current", "20mA (wiki)"], ["Operating temperature range", "-10℃～＋70℃ (wiki)"],
           ["Measurement ranges", "2cm～500cm (can be set) (wiki)"], ["Resolution", "1cm (wiki)"], ["Precision", "1% (wiki)"],
           ["Direction angle", "60° (wiki)"], ["Frequency", "50Hz (wiki)"], ["Max dimension", "47mm × 22 mm/1.85”× 0.87” (wiki)"]],
    size=(47.0, 22.0),
    doc="DFRobot Gravity URM09 ultrasonic distance sensor, I2C (SEN0304). Units: mm. Z up, board bottom at z=0.\nBoard 47 x 22 mm from the wiki's max dimension. Four pins on the -Y edge in the wiki's pin-table order: VCC (power 3.3V-5.5V), GND, C (I2C SCL), D (I2C SDA). The two transducers are cylinders placed by eye.",
    rows=[[Q("VCC", "VCC", "Power", "power", "Power Supply (3.3V-5.5V) (wiki pin table: VCC).", [3.3, 5.5]),
           Q("GND", "GND", "Ground", "gnd", "Ground (wiki pin table: GND)."),
           Q("SCL", "C", "I2C clock", "io", "I2C SLC (wiki pin table: C)."),
           Q("SDA", "D", "I2C data", "io", "I2C SDA (wiki pin table: D).")]],
    count=4,
    body=['kit.cyl("transducer_a", 8.0, 6.0, -10.0, 0.0, BT, P["steel"], 32)',
          'kit.cyl("transducer_b", 8.0, 6.0, 10.0, 0.0, BT, P["steel"], 32)'],
    part_at={"transducer_a": (-10.0, 0.0, BT + 6.0), "transducer_b": (10.0, 0.0, BT + 6.0)},
    parts=[("transducer_a", "Transmitter", "The ultrasonic transmitter (wiki: 40 kHz acoustic frequency on the URM09 range)."),
           ("transducer_b", "Receiver", "The ultrasonic receiver for the echo.")],
    gotchas=["The wiki gives a 60 degree direction angle, so objects off the beam centre may not be seen.",
             "The wiki gives 2cm to 500cm as the measurement range, and the range can be set.",
             "The wiki gives a 50Hz frequency. The I2C scan finds the sensor on its address."],
    model_notes="Voltage, current, temperature, ranges, resolution, precision, angle, frequency and size are from the wiki's specification table; the four pins and their order are from its pin table. The transducers are shapes placed by eye.",
    used="specs (3.3V～5.5V DC, 20mA, -10℃～＋70℃, 2cm～500cm (can be set), 1cm, 1%, 60°, 50Hz, 47mm × 22 mm), pin table (VCC, GND, C I2C SLC, D I2C SDA)",
    pin_src="pin table (VCC, GND, C, D)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the URM09",
    libs=[],
    sketch=("scan_urm09_i2c", I2C_SCAN),
))

# ---- 38. SEN0388 URM09 trigger-echo ultrasonic distance sensor
make(dict(
    cid="dfrobot-ultrasonic-urm09-trig-sen0388", sku="sen0388", name="DFRobot Gravity URM09 ultrasonic distance sensor, trigger/echo (SEN0388)",
    category="sensor",
    summary="A 47 x 22 mm URM09 ultrasonic distance sensor on a single digital pin, shared for trigger and echo. It measures 2 to 500 cm at 1 cm resolution.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3~5.5V DC (wiki)"], ["Max instantaneous working current", "<20mA (wiki)"],
           ["Operating temperature range", "-10℃～＋70℃ (wiki)"], ["Effective ranging range", "2cm～500cm (wiki)"], ["Resolution", "1cm (wiki)"],
           ["Accuracy", "1% (wiki)"], ["Acoustic frequency", "40±2KHz (wiki)"], ["Ranging frequency", "25Hz (wiki)"],
           ["Max dimension", "47×22mm/1.85×0.87” (wiki)"]],
    size=(47.0, 22.0),
    doc="DFRobot Gravity URM09 ultrasonic distance sensor, trigger/echo (SEN0388). Units: mm. Z up, board bottom at z=0.\nBoard 47 x 22 mm from the wiki's max dimension. Three pins on the -Y edge in the wiki's numbered order: 1 - (ground), 2 + (power input 3.3V-5.5V), 3 D (digital IO, TRIG/ECHO multiplexed). The two transducers are cylinders placed by eye.",
    rows=[[Q("GND", "-", "Ground", "gnd", "Ground (wiki pin 1: -)."),
           Q("VCC", "+", "Power input", "power", "Power Input (3.3V-5.5V) (wiki pin 2: +).", [3.3, 5.5]),
           Q("D", "D", "Trigger / echo", "io", "Digital IO (TRIG/ECHO multiplexing, internally pulled-down) (wiki pin 3: D).")]],
    count=3,
    body=['kit.cyl("transducer_a", 8.0, 6.0, -10.0, 0.0, BT, P["steel"], 32)',
          'kit.cyl("transducer_b", 8.0, 6.0, 10.0, 0.0, BT, P["steel"], 32)'],
    part_at={"transducer_a": (-10.0, 0.0, BT + 6.0), "transducer_b": (10.0, 0.0, BT + 6.0)},
    parts=[("transducer_a", "Transmitter", "The 40 kHz ultrasonic transmitter (wiki: acoustic frequency 40±2KHz)."),
           ("transducer_b", "Receiver", "The ultrasonic receiver for the echo.")],
    gotchas=["The wiki says D is both the trigger and the echo pin, so the sketch sends a trigger and then reads the same pin.",
             "The wiki gives a ranging frequency of 25Hz, so wait at least about 40 ms between readings.",
             "The wiki gives an effective range of 2cm to 500cm at 1cm resolution."],
    model_notes="Voltage, current, temperature, range, resolution, accuracy, frequency and size are from the wiki's specification table; the three numbered pins are from its pinout table. The transducers are shapes placed by eye.",
    used="specs (3.3~5.5V DC, <20mA, -10℃～＋70℃, 2cm～500cm, 1cm, 1%, 40±2KHz, 25Hz, 47×22mm), pinout table (1 -, 2 +, 3 D TRIG/ECHO multiplexing)",
    pin_src="pinout table (-, +, D)",
    wiring=[("GND", "GND_1"), ("VCC", "5V"), ("D", "D7")],
    code_title="Range with the URM09 on D7",
    libs=[],
    sketch=("range_urm09_trig", ECHO_RANGE),
))

# ---- 39-40. SEN0468 Cl2 and SEN0470 SO2 gas sensors (gas family template)
make(gas("dfrobot-cl2-gas-sen0468", "sen0468", "Cl2", "(0-20)ppm", "0.1ppm", "(2-0)V", "1.3V@10ppm", "≤60S",
         "It reads chlorine from 0 to 20 ppm."))
make(gas("dfrobot-so2-gas-sen0470", "sen0470", "SO2", "(0-20)ppm", "0.1ppm", "(0.6-2.4)V", "1.5V@10ppm", "≤30S",
         "It reads sulphur dioxide from 0 to 20 ppm."))
