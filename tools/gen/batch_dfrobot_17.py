"""Batch: DFRobot Gravity and Fermion modules, part 17 (round 15, group dfrobot5, third run).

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


def Q(pid, label, name, kind, text, accepts=None, volts=None):
    """One header pin: id, silk-screen label, name, kind, text from the wiki, and the operating range if a supply."""
    d = pin(pid, name, kind, text, [])
    d["label"] = label
    if accepts:
        d["accepts"] = accepts
    if volts:
        d["volts"] = volts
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


# ================================================================ BATCH 17 (10 parts)

# ---- 21. SEN0443 ICG-20660L 6-axis IMU (Fermion)
make(dict(
    cid="dfrobot-imu-icg20660l-sen0443", sku="sen0443", name="DFRobot Fermion ICG-20660L 6-axis IMU breakout (SEN0443)",
    category="sensor",
    summary="A 22 x 15 mm ICG-20660L 6-axis IMU breakout with a 3-axis accelerometer and a 3-axis gyroscope. It has I2C and SPI on one header and runs from 3.3 V.",
    interfaces=["I2C", "SPI", "Interrupt"],
    specs=[["Operating voltage", "3.3 V (wiki)"], ["Current consumption", "0.14 mA (sleep) / 0.52 mA (accelerometer only) / 4.27 mA (gyro only) / 4.9 mA (accelerometer + gyro) (wiki)"],
           ["Integrated ADC", "16-bit (wiki)"], ["Dimensions", "22 × 15 mm / 0.87 × 0.59 in (wiki)"]],
    size=(22.0, 15.0),
    doc="DFRobot Fermion ICG-20660L 6-axis IMU breakout (SEN0443). Units: mm. Z up, board bottom at z=0.\nBoard 22 x 15 mm from the wiki's dimensions. Eleven pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 3V3, 3 GND, 4 SCL, 5 SDA, 6 SCK, 7 SDI, 8 SDO, 9 CS, 10 INT, 11 FSY. The IMU chip is a shape placed by eye.",
    rows=[[Q("VCC", "VCC", "Power input", "power", "3.3v~5.5v power input (wiki pin 1: VCC). Only 3.3V mainboard is supported.", [3.3, 5.5]),
           Q("V33", "3V3", "3.3 V output", "power", "3.3v power output/input (wiki pin 2: 3V3).", volts=3.3),
           Q("GND", "GND", "GND", "gnd", "GND (wiki pin 3)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C Clock Line (wiki pin 4: SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C Data Line (wiki pin 5: SDA)."),
           Q("SCK", "SCK", "SPI clock", "io", "SPI Clock Control Line (wiki pin 6: SCK)."),
           Q("SDI", "SDI", "SPI data in", "io", "SPI Data Line (Input) (wiki pin 7: SDI)."),
           Q("SDO", "SDO", "I2C address / SPI out", "io", "I2C Address Select Pin / SPI Data Line (Output) (wiki pin 8: SDO)."),
           Q("CS", "CS", "SPI chip select", "io", "SPI chip-select line (wiki pin 9: CS)."),
           Q("INT", "INT", "Interrupt", "sig_out", "Interrupt Pin (wiki pin 10: INT)."),
           Q("FSY", "FSY", "Frame sync input", "io", "Synchronization digital input, optional (wiki pin 11: FSY).")]],
    count=11,
    body=['kit.box("icg_chip", 4.0, 4.0, 1.0, 0.0, 3.0, BT, P["ic"], 0.1)'],
    part_at={"icg_chip": (0.0, 3.0, BT + 1.0)},
    parts=[("icg_chip", "ICG-20660L IMU chip", "The 6-axis IMU chip: a 3-axis accelerometer, a 3-axis gyroscope and a 16-bit ADC (wiki).")],
    gotchas=["The wiki says the board supports only a 3.3V mainboard and that all data outputs are 3.3V. The Uno is a 5V board, so use a 3.3V board or a level shifter with this IMU.",
             "The wiki warns that connecting 5V onto I2C affects the sensor's service life. Keep the I2C lines at 3.3 V.",
             "The wiki gives the I2C address select on the SDO pin. Pull SDO to change the address."],
    model_notes="Operating voltage, current, ADC resolution, dimensions and the eleven numbered pins are from the wiki's specification and pinout tables. The IMU chip is a shape placed by eye.",
    used="specs (3.3 V, 0.14 mA (sleep) / 0.52 mA (accelerometer only) / 4.27 mA (gyro only) / 4.9 mA (accelerometer + gyro), 16-bit, 22 × 15 mm), pinout table (1 VCC 3.3v~5.5v, 2 3V3, 3 GND, 4 SCL, 5 SDA, 6 SCK, 7 SDI, 8 SDO, 9 CS, 10 INT, 11 FSY)",
    pin_src="pinout table (11 pins)",
    wiring=[("VCC", "3V3"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the IMU",
    libs=[],
    sketch=("scan_icg20660l", I2C_SCAN),
))

# ---- 22. SEN0429 TMF8701 time-of-flight distance sensor
make(dict(
    cid="dfrobot-tof-tmf8701-sen0429", sku="sen0429", name="DFRobot Fermion TMF8701 ToF distance sensor (SEN0429)",
    category="sensor",
    summary="A 21 x 14.5 mm TMF8701 time-of-flight sensor on an 8-pin I2C breakout. It senses proximity from 1 to 10 cm and ranging from 10 to 60 cm, and runs from 2.7 V to 3.3 V.",
    interfaces=["I2C", "Interrupt"],
    specs=[["Operating voltage", "2.7~3.3V (wiki)"], ["Operating current", "<1.5mA (wiki)"], ["Proximity detection range", "1-10cm (wiki)"],
           ["Distance sensing range", "10-60cm (wiki)"], ["Operating temperature", "-30 ~70℃ (wiki)"],
           ["Communication interface", "Breakout 2.54mm-8Pin I2C (wiki)"], ["Dimension", "21×14.5mm/0.83×0.57inch (wiki)"], ["Mounting hole pitch", "17mm (wiki)"]],
    size=(21.0, 14.5),
    doc="DFRobot Fermion TMF8701 ToF distance sensor (SEN0429). Units: mm. Z up, board bottom at z=0.\nBoard 21 x 14.5 mm from the wiki's dimension. Eight pins on the -Y edge in the wiki's pin-table order: VCC (+), GND (-), SCL, SDA, INT, EN, PIN0, PIN1. The TMF8701 chip and its window are shapes placed by eye.",
    rows=[[Q("VCC", "VCC", "Power +", "power", "+ (wiki pin table: VCC). Operating voltage 2.7~3.3V.", [2.7, 3.3]),
           Q("GND", "GND", "Power -", "gnd", "- (wiki pin table: GND)."),
           Q("SCL", "SCL", "I2C clock", "io", "Clock line (wiki pin table: SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "Data line (wiki pin table: SDA)."),
           Q("INT", "INT", "Interrupt", "sig_out", "Alert Interrupt (wiki pin table: INT)."),
           Q("EN", "EN", "Reset / enable", "io", "Reset (wiki pin table: EN)."),
           Q("PIN0", "PIN0", "Interrupt output 0", "sig_out", "Interrupt output pin0 (wiki pin table: PIN0)."),
           Q("PIN1", "PIN1", "Interrupt output 1", "sig_out", "Interrupt output pin1 (wiki pin table: PIN1).")]],
    count=8,
    body=['kit.box("tmf_chip", 4.0, 4.0, 1.0, -3.0, 3.0, BT, P["ic"], 0.1)',
          'kit.box("tmf_window", 4.0, 3.0, 1.0, 5.0, 3.0, BT, P["plastic"], 0.2)'],
    part_at={"tmf_chip": (-3.0, 3.0, BT + 1.0), "tmf_window": (5.0, 3.0, BT + 1.0)},
    parts=[("tmf_chip", "TMF8701 ToF chip", "The time-of-flight sensor chip. It works from 2.7 V to 3.3 V (wiki)."),
           ("tmf_window", "Optical window", "The window the emitter and receiver look through.")],
    gotchas=["The wiki gives an operating voltage of 2.7~3.3V. Power it from the Uno's 3V3 pin, not 5V.",
             "The wiki gives a proximity range of 1-10cm and a distance range of 10-60cm.",
             "The wiki lists INT, PIN0 and PIN1 as interrupt outputs. The I2C scan finds the sensor on its address."],
    model_notes="Voltage, current, ranges, temperature, interface and dimension are from the wiki's specification table; the eight pins and their order are from its pin table. The chip and window are shapes placed by eye.",
    used="specs (2.7~3.3V, <1.5mA, 1-10cm, 10-60cm, -30 ~70℃, Breakout 2.54mm-8Pin I2C, 21×14.5mm, 17mm), pin table (VCC, GND, SCL, SDA, INT, EN, PIN0, PIN1)",
    pin_src="pin table (8 pins)",
    wiring=[("VCC", "3V3"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the TMF8701",
    libs=[],
    sketch=("scan_tmf8701", I2C_SCAN),
))

# ---- 23. SEN0692 BMI323 6-DOF IMU (Gravity)
make(dict(
    cid="dfrobot-imu-bmi323-gravity-sen0692", sku="sen0692", name="DFRobot Gravity BMI323 6-DOF IMU (SEN0692)",
    category="sensor",
    summary="A 32 x 27 mm BMI323 6-axis IMU on a Gravity board with I2C or UART. It runs from 3.3 V to 5 V and answers at I2C addresses 0x4A to 0x4D.",
    interfaces=["I2C", "UART", "Interrupt"],
    specs=[["Operating voltage", "DC 3.3–5 V (wiki)"], ["Operating current", "3.1 mA (wiki)"], ["Communication interface", "I2C / UART (wiki)"],
           ["I2C address", "0x4A (default) / 0x4B / 0x4C / 0x4D (wiki)"], ["Programmable interrupt pins", "BMI323: 2 channels (wiki)"],
           ["Measurement range", "±2 g, ±4 g, ±8 g, ±16 g (wiki)"], ["ADC resolution", "16-bit (wiki)"],
           ["Angular velocity range", "±125, ±250, ±500, ±1000, ±2000 °/s (wiki)"], ["PCB size", "32 mm × 27 mm (wiki)"]],
    size=(32.0, 27.0),
    doc="DFRobot Gravity BMI323 6-DOF IMU (SEN0692). Units: mm. Z up, board bottom at z=0.\nPCB 32 x 27 mm from the wiki's table. Six pins on the -Y edge in the wiki's pin-table order: + (3.3-5 V), - (GND), C/R (SCL or RXD), D/T (SDA or TXD), INT1, INT2. The BMI323 chip is a shape placed by eye.",
    rows=[[Q("VCC", "+", "Power +", "power", "Positive power supply (Input: 3.3–5 V) (wiki pin table: +).", [3.3, 5.0]),
           Q("GND", "-", "Power -", "gnd", "Negative power supply (GND) (wiki pin table: -)."),
           Q("C_R", "C/R", "SCL / RXD", "io", "Multifunction pin: SCL in I2C mode, RXD in UART mode (wiki pin table: C/R)."),
           Q("D_T", "D/T", "SDA / TXD", "io", "Multifunction pin: SDA in I2C mode, TXD in UART mode (wiki pin table: D/T)."),
           Q("INT1", "INT1", "Interrupt 1", "sig_out", "BMI323 Interrupt Output Pin 1 (wiki pin table: INT1)."),
           Q("INT2", "INT2", "Interrupt 2", "sig_out", "BMI323 Interrupt Output Pin 2 (wiki pin table: INT2).")]],
    count=6,
    body=['kit.box("bmi323_chip", 3.0, 3.0, 0.9, 0.0, 4.0, BT, P["ic"], 0.1)'],
    part_at={"bmi323_chip": (0.0, 4.0, BT + 0.9)},
    parts=[("bmi323_chip", "BMI323 IMU chip", "The 6-axis IMU chip, with a 16-bit ADC and two interrupt channels (wiki).")],
    gotchas=["The wiki gives the I2C address as 0x4A by default, with 0x4B, 0x4C and 0x4D set by the address switch.",
             "The wiki says the I2C/UART switch is saved when powered off, and the new mode takes effect after a restart.",
             "The wiki gives a ±2 g to ±16 g measurement range and a 16-bit ADC."],
    model_notes="Voltage, current, interface, addresses, ranges, ADC, angular range and PCB size are from the wiki's specification tables; the six pins and their order are from its pin table. The chip is a shape placed by eye.",
    used="specs (DC 3.3–5 V, 3.1 mA, I2C / UART, 0x4A (default) / 0x4B / 0x4C / 0x4D, BMI323: 2 channels, ±2 g, ±4 g, ±8 g, ±16 g, 16-bit, ±125, ±250, ±500, ±1000, ±2000 °/s, 32 mm × 27 mm), pin table (+, -, C/R, D/T, INT1, INT2)",
    pin_src="pin table (+, -, C/R, D/T, INT1, INT2)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("C_R", "SCL"), ("D_T", "SDA")],
    code_title="Scan the I2C bus for the BMI323",
    libs=[],
    sketch=("scan_bmi323", I2C_SCAN),
))

# ---- 24. DFR0554 I2C 16x2 RGB backlight LCD
make(dict(
    cid="dfrobot-lcd1602-rgb-i2c-dfr0554", sku="dfr0554", name="DFRobot Gravity I2C 16x2 LCD with RGB backlight V2.0 (DFR0554)",
    category="display",
    summary="A 16 x 2 character LCD with an RGB backlight on an I2C board, 87 x 32 mm. It runs from 3.3 V to 5 V and draws up to 60 mA.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3V~5.0V (wiki)"], ["Operating current", "≤60mA (wiki)"], ["Display description", "16*2 (wiki)"],
           ["Communication mode", "IIC/I2C (wiki)"], ["Backlight", "RGB can adjust backlight (wiki)"],
           ["Operating temperature", "-20 to 70℃ (wiki)"], ["Dimension", "87.0*32.0*13.0mm/3.43*1.26*0.51in (wiki)"]],
    size=(87.0, 32.0),
    doc="DFRobot Gravity I2C 16x2 LCD with RGB backlight V2.0 (DFR0554). Units: mm. Z up, board bottom at z=0.\nBoard 87 x 32 mm from the wiki's dimension. Four pins on the -Y edge in the wiki's numbered order: 1 VCC (positive), 2 GND (negative), 3 SCL, 4 SDA. The LCD glass and backlight are shapes placed by eye.",
    rows=[[Q("VCC", "VCC", "Power +", "power", "Positive Pole (wiki pin 1: VCC). Operating voltage 3.3V~5.0V.", [3.3, 5.0]),
           Q("GND", "GND", "Power -", "gnd", "Negative Pole (wiki pin 2: GND)."),
           Q("SCL", "SCL", "I2C clock", "io", "IIC Clock Line (wiki pin 3: SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "IIC Data Line (wiki pin 4: SDA).")]],
    count=4,
    body=['kit.box("lcd_panel", 80.0, 26.0, 1.2, 0.0, 0.0, BT, P["plastic"], 0.2)',
          'kit.box("lcd_driver", 6.0, 6.0, 1.0, 30.0, -6.0, BT, P["ic"], 0.1)'],
    part_at={"lcd_panel": (0.0, 0.0, BT + 1.2), "lcd_driver": (30.0, -6.0, BT + 1.0)},
    parts=[("lcd_panel", "16x2 LCD panel", "The character display with the RGB backlight (wiki: 16*2, RGB can adjust backlight)."),
           ("lcd_driver", "I2C driver chip", "The chip that turns the I2C bytes into characters and drives the backlight.")],
    gotchas=["The wiki gives a current of up to 60 mA. That is within the Uno's 5 V supply.",
             "The wiki gives an operating temperature of -20 to 70 degrees C and a storage temperature of -30 to 80 degrees C.",
             "The wiki gives no I2C address in its table, so the scan in this sketch is the way to find it."],
    model_notes="Voltage, current, display, interface, backlight, temperature and dimension are from the wiki's specification table; the four pins and their numbered order are from its pinout table. The LCD and driver are shapes placed by eye.",
    used="specs (3.3V~5.0V, ≤60mA, 16*2, IIC/I2C, RGB, -20 to 70℃, 87.0*32.0*13.0mm), pinout table (1 VCC, 2 GND, 3 SCL, 4 SDA)",
    pin_src="pinout table (VCC, GND, SCL, SDA)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the LCD",
    libs=[],
    sketch=("scan_lcd_rgb", I2C_SCAN),
))

# ---- 25-27. SPI TFT panels (ST7789 x2, ST7735S) and 28-29 (SSD1309 OLED, ILI9341 touch)
TFT_GOTCHAS = ["The wiki's pin 9 is the backlight: it stays on at its default value if you leave the pin unconnected.",
               "The wiki gives the colour depth as 16-bit RGB565 for this driver.",
               "The wiki gives 3.3V~5V as the operating voltage, so the Uno's 5V pin is in range."]
TFT_WIRING = [("VCC", "5V"), ("GND", "GND_1"), ("SCLK", "D13"), ("MOSI", "D11"), ("MISO", "D12"), ("CS", "D10"), ("RES", "D9"), ("DC", "D8")]
TFT_PARTS = [("tft_panel", "IPS glass panel", "The IPS colour panel that the ST7789 driver draws on (wiki: IPS TFT LCD)."),
             ("tft_driver", "ST7789 driver chip", "The driver chip the SPI bytes go to (wiki: driver chip ST7789).")]
TFT_BODY = ['kit.box("tft_panel", 30.0, 30.0, 1.5, 0.0, 4.0, BT, P["plastic"], 0.2)',
            'kit.box("tft_driver", 5.0, 5.0, 1.0, -10.0, -10.0, BT, P["ic"], 0.1)']
TFT_PART_AT = {"tft_panel": (0.0, 4.0, BT + 1.5), "tft_driver": (-10.0, -10.0, BT + 1.0)}


def TFT_ROWS():
    return [[Q("VCC", "VCC", "Power +", "power", "Positive (wiki pin 1: VCC). Operating voltage 3.3V~5V.", [3.3, 5.0]),
             Q("GND", "GND", "Power -", "gnd", "Negative (wiki pin 2: GND)."),
             Q("SCLK", "SCLK", "SPI clock", "io", "Clock (wiki pin 3: SCLK)."),
             Q("MOSI", "MOSI", "SPI data in", "io", "Data (master send; slave receive) (wiki pin 4: MOSI)."),
             Q("MISO", "MISO", "SPI data out", "io", "Data (master receive; slave send) (wiki pin 5: MISO)."),
             Q("CS", "CS", "Chip select", "io", "Screen Chip Select (wiki pin 6: CS)."),
             Q("RES", "RES", "Reset", "io", "Reset (wiki pin 7: RES)."),
             Q("DC", "DC", "Data/command", "io", "Data/Command (wiki pin 8: DC)."),
             Q("BL", "BL", "Backlight", "io", "Backlight: default on without the pin; high level brightens it (wiki pin 9: BL).")]]


make(dict(
    cid="dfrobot-tft-1-54-240x240-dfr0649", sku="dfr0649", name="DFRobot Fermion 1.54-inch 240x240 IPS SPI TFT (DFR0649)",
    category="display",
    summary="A 44 x 39 mm 1.54-inch IPS colour TFT at 240 x 240 pixels on an ST7789 SPI driver. It takes 3.3 V to 5 V.",
    interfaces=["SPI"],
    specs=[["Operating voltage", "3.3V~5V (wiki)"], ["IPS angle of view", "80/80/80/80 (wiki)"], ["Color depth", "16-bit (RGB565) (wiki)"],
           ["Pixels", "240 × 240 (wiki)"], ["Connection port", "SPI (wiki)"], ["Driver chip", "ST7789 (wiki)"],
           ["Full-screen power consumption", "about 17mA (3.3V) 17mA (5V) (Typ) (wiki)"], ["Operating temperature", "-30℃~+70℃ (wiki)"],
           ["Display area", "27.72×27.72mm (wiki)"], ["Dimension", "44.00x39.00mm (wiki)"]],
    size=(44.0, 39.0),
    doc="DFRobot Fermion 1.54-inch 240x240 IPS SPI TFT (DFR0649). Units: mm. Z up, board bottom at z=0.\nBoard 44 x 39 mm from the wiki's dimension. Nine pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 MISO, 6 CS, 7 RES, 8 DC, 9 BL. The glass and driver are shapes placed by eye.",
    rows=TFT_ROWS(), count=9,
    body=TFT_BODY, part_at=TFT_PART_AT,
    parts=TFT_PARTS,
    gotchas=TFT_GOTCHAS,
    model_notes="Voltage, IPS angle, colour depth, pixels, interface, driver, power, temperature, display area and dimension are from the wiki's specification table; the nine pins and their numbers are from its pinout table. The glass and driver are shapes placed by eye.",
    used="specs (3.3V~5V, 80/80/80/80, 16-bit (RGB565), 240 × 240, SPI, ST7789, about 17mA (3.3V) 17mA (5V), -30℃~+70℃, 27.72×27.72mm, 44.00x39.00mm), pinout table (1 VCC ... 9 BL)",
    pin_src="pinout table (9 pins)",
    wiring=TFT_WIRING,
    code_title="Draw text on the 1.54-inch TFT",
    libs=["Adafruit ST7735 and ST7789 Library"],
    sketch=("draw_tft_154", ST7789_SKETCH),
))

make(dict(
    cid="dfrobot-tft-2-0-240x320-dfr0664", sku="dfr0664", name="DFRobot Fermion 2.0-inch 240x320 IPS SPI TFT (DFR0664)",
    category="display",
    summary="A 60 x 35.7 mm 2.0-inch IPS colour TFT at 240 x 320 pixels on an ST7789 SPI driver. It takes 3.3 V to 5 V.",
    interfaces=["SPI"],
    specs=[["Operating voltage", "3.3V~5V (wiki)"], ["IPS angle of view", "80/80/80/80 (wiki)"], ["Color depth", "16-bit (RGB565) (wiki)"],
           ["Pixels", "240 × 320 (wiki)"], ["Connection port", "SPI (wiki)"], ["Driver chip", "ST7789 (wiki)"],
           ["Full-screen power consumption", "about 29mA（3.3V）/29mA（5V）（Typ） (wiki)"], ["Operating temperature", "-30℃~+70℃ (wiki)"],
           ["Display area", "40.8×30.6 mm (wiki)"], ["Dimension", "60.00x35.70 mm (wiki)"], ["Weight", "22g (wiki)"]],
    size=(60.0, 35.7),
    doc="DFRobot Fermion 2.0-inch 240x320 IPS SPI TFT (DFR0664). Units: mm. Z up, board bottom at z=0.\nBoard 60 x 35.7 mm from the wiki's dimension. Nine pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 MISO, 6 CS, 7 RES, 8 DC, 9 BL. The glass and driver are shapes placed by eye.",
    rows=TFT_ROWS(), count=9,
    body=TFT_BODY, part_at=TFT_PART_AT,
    parts=TFT_PARTS,
    gotchas=TFT_GOTCHAS,
    model_notes="Voltage, IPS angle, colour depth, pixels, interface, driver, power, temperature, display area, dimension and weight are from the wiki's specification table; the nine pins are from its pinout table. The glass and driver are shapes placed by eye.",
    used="specs (3.3V~5V, 80/80/80/80, 16-bit (RGB565), 240 × 320, SPI, ST7789, about 29mA（3.3V）/29mA（5V）, -30℃~+70℃, 40.8×30.6 mm, 60.00x35.70 mm, 22g), pinout table (1 VCC ... 9 BL)",
    pin_src="pinout table (9 pins)",
    wiring=TFT_WIRING,
    code_title="Draw text on the 2.0-inch TFT",
    libs=["Adafruit ST7735 and ST7789 Library"],
    sketch=("draw_tft_20", ST7789_SKETCH.replace("tft.init(240, 240);", "tft.init(240, 320);")),
))

make(dict(
    cid="dfrobot-tft-1-8-128x160-dfr0928", sku="dfr0928", name="DFRobot Fermion 1.8-inch 128x160 TFT with microSD slot (DFR0928)",
    category="display",
    summary="A 34 x 55 mm 1.8-inch colour TFT at 128 x 160 pixels on an ST7735S SPI driver, with a microSD card slot on the same SPI bus.",
    interfaces=["SPI"],
    specs=[["Working voltage", "3.3V~5V (wiki)"], ["TFT viewing angle", "120 degrees (wiki)"], ["Number of pixels", "128 columns × 160 rows (wiki)"],
           ["Interface mode", "SPI, GDI (wiki)"], ["Driver chip", "ST7735S (wiki)"], ["Total power consumption", "0.11W (wiki)"],
           ["Working temperature", "-10℃~+60℃ (wiki)"], ["Display area", "26mm×35mm (wiki)"], ["Module size", "34mm×55mm (wiki)"]],
    size=(34.0, 55.0),
    doc="DFRobot Fermion 1.8-inch 128x160 TFT with microSD slot (DFR0928). Units: mm. Z up, board bottom at z=0.\nBoard 34 x 55 mm from the wiki's module size. Ten pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 MISO, 6 CS, 7 RES, 8 DC, 9 BLK, 10 SDCS. The glass, driver and card slot are shapes placed by eye.",
    rows=[[Q("VCC", "VCC", "Power", "power", "Power (wiki pin 1: VCC). Working voltage 3.3V~5V.", [3.3, 5.0]),
           Q("GND", "GND", "Ground", "gnd", "Ground (wiki pin 2: GND)."),
           Q("SCLK", "SCLK", "SPI clock", "io", "Clock signal (wiki pin 3: SCLK)."),
           Q("MOSI", "MOSI", "SPI data in", "io", "Receiving data (wiki pin 4: MOSI)."),
           Q("MISO", "MISO", "SPI data out", "io", "Transmitting data (wiki pin 5: MISO)."),
           Q("CS", "CS", "Chip select", "io", "Screen Chip-select (wiki pin 6: CS)."),
           Q("RES", "RES", "Reset", "io", "Reset (wiki pin 7: RES)."),
           Q("DC", "DC", "Data/command", "io", "Data/Command (wiki pin 8: DC)."),
           Q("BLK", "BLK", "Backlight", "io", "Backlight (wiki pin 9: BLK)."),
           Q("SDCS", "SDCS", "SD card select", "io", "SD card chip-select (wiki pin 10: SDCS).")]],
    count=10,
    body=['kit.box("tft_panel", 26.0, 35.0, 1.5, 0.0, 12.0, BT, P["plastic"], 0.2)',
          'kit.box("sd_slot", 12.0, 12.0, 2.0, 0.0, -20.0, BT, P["steel"], 0.2)'],
    part_at={"tft_panel": (0.0, 12.0, BT + 1.5), "sd_slot": (0.0, -20.0, BT + 2.0)},
    parts=[("tft_panel", "1.8-inch TFT panel", "The 128 x 160 colour panel on an ST7735S driver (wiki: driver chip ST7735S)."),
           ("sd_slot", "microSD card slot", "The card holder on the same SPI bus; its chip select is SDCS (wiki pin 10).")],
    gotchas=["The wiki's pin 10 is the SD card chip select, which shares the SPI bus with the screen. The screen's own CS is pin 6.",
             "The wiki gives a total power consumption of 0.11W and a working temperature of -10℃~+60℃.",
             "The wiki gives 128 columns by 160 rows and a 120 degree viewing angle."],
    model_notes="Voltage, viewing angle, pixels, interface, driver, power, temperature, display area and module size are from the wiki's specification table; the ten pins and their numbers are from its pinout table. The glass, driver and card slot are shapes placed by eye.",
    used="specs (3.3V~5V, 120 degrees, 128 columns × 160 rows, SPI, GDI, ST7735S, 0.11W, -10℃~+60℃, 26mm×35mm, 34mm×55mm), pinout table (1 VCC ... 10 SDCS)",
    pin_src="pinout table (10 pins)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCLK", "D13"), ("MOSI", "D11"), ("MISO", "D12"), ("CS", "D10"), ("RES", "D9"), ("DC", "D8")],
    code_title="Draw text on the 1.8-inch TFT",
    libs=["Adafruit ST7735 and ST7789 Library"],
    sketch=("draw_tft_18", ST7735_SKETCH),
))

make(dict(
    cid="dfrobot-transparent-oled-dfr0934", sku="dfr0934", name="DFRobot Fermion 1.51-inch transparent OLED display (DFR0934)",
    category="display",
    summary="A 41.9 x 27.1 mm transparent blue OLED on an SSD1309 driver, with a 128 x 56 transparent region. It is driven over 4-wire SPI from a 3.3 V supply.",
    interfaces=["SPI", "I2C"],
    specs=[["Screen interface", "8-bit 68xx/80xx Parallel, 3-/4-wire SPI, I2C (wiki)"], ["Adapter interface", "SPI, GDI (wiki)"],
           ["Adapter size", "18 x 28mm/0.71 x 1.10inch (wiki)"], ["Working voltage", "3.3V (wiki)"], ["View angle", "full view (wiki)"],
           ["Driver chip", "SSD1309 (wiki)"], ["Display color", "blue (wiki)"], ["Display area", "35.05 x 15.32 (mm)/1.40 x 0.60inch (wiki)"],
           ["Screen size", "41.92x27.08mm/1.65 x 1.07inch (wiki)"], ["Fully transparent region resolution", "128*56 (wiki)"],
           ["Working temperature", "-40~70 ℃ (wiki)"]],
    size=(18.0, 28.0),
    doc="DFRobot Fermion 1.51-inch transparent OLED display (DFR0934). Units: mm. Z up, board bottom at z=0.\nAdapter 18 x 28 mm from the wiki's adapter size. Seven pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 CS, 6 RES, 7 DC. The glass panel is a shape placed by eye.",
    rows=[[Q("VCC", "VCC", "Power", "power", "Power（3.3V-5V） (wiki pin 1: VCC). Working voltage 3.3V (wiki specification).", [3.3, 5.0]),
           Q("GND", "GND", "Negative pole", "gnd", "Negative pole (wiki pin 2: GND)."),
           Q("SCLK", "SCLK", "SPI clock", "io", "Clock (wiki pin 3: SCLK)."),
           Q("MOSI", "MOSI", "SPI data in", "io", "Data (sent by host and received by slave) (wiki pin 4: MOSI)."),
           Q("CS", "CS", "Chip select", "io", "Screen piece selected (wiki pin 5: CS)."),
           Q("RES", "RES", "Reset", "io", "Reset (wiki pin 6: RES)."),
           Q("DC", "DC", "Data/command", "io", "Data/Command (wiki pin 7: DC).")]],
    count=7,
    body=['kit.box("oled_glass", 42.0, 27.0, 0.8, 0.0, 0.0, BT + 1.0, P["plastic"], 0.1)'],
    part_at={"oled_glass": (0.0, 0.0, BT + 1.8)},
    parts=[("oled_glass", "Transparent OLED glass", "The transparent panel with a 128 x 56 see-through region (wiki: fully transparent region resolution 128*56).")],
    gotchas=["The wiki gives 3.3V as the working voltage. The Uno is a 5V board, so use a 3.3V board or a level shifter for this panel.",
             "The wiki gives a working temperature of -40 to 70 degrees C and a display area of 35.05 x 15.32 mm.",
             "The sketch uses 4-wire SPI, as the pin table shows. The wiki also lists I2C, but this header has no I2C pins."],
    model_notes="Interface, adapter size, working voltage, driver, colour, display area, screen size, transparent region and temperature are from the wiki's specification table; the seven pins and their numbers are from its pinout table. The glass is a shape placed by eye.",
    used="specs (8-bit 68xx/80xx Parallel, 3-/4-wire SPI, I2C, 18 x 28mm, 3.3V, SSD1309, 35.05 x 15.32 (mm), 41.92x27.08mm, 128*56, -40~70 ℃), pinout table (1 VCC ... 7 DC)",
    pin_src="pinout table (7 pins)",
    wiring=[("VCC", "3V3"), ("GND", "GND_1"), ("SCLK", "D13"), ("MOSI", "D11"), ("CS", "D10"), ("RES", "D8"), ("DC", "D9")],
    code_title="Draw text on the transparent OLED",
    libs=["U8g2"],
    sketch=("draw_transparent_oled", OLED_SPI),
))

make(dict(
    cid="dfrobot-tft-2-8-touch-dfr0665", sku="dfr0665", name="DFRobot Fermion 2.8-inch 320x240 TFT touchscreen with microSD (DFR0665)",
    category="display",
    summary="An 80 x 50 mm 2.8-inch colour TFT at 320 x 240 pixels on an ILI9341 driver, with an XPT2046 resistive touch chip and a microSD slot on the same SPI bus.",
    interfaces=["SPI"],
    specs=[["Operating voltage", "3.3V-5.5V (wiki)"], ["TFT view angle", "120 degrees (wiki)"], ["Display color", "16-bit Color Depth (RGB565) (wiki)"],
           ["Driver chip", "ILI9341 (wiki)"], ["Touch chip", "XPT2046 (wiki)"], ["Pixel", "320x240 (wiki)"], ["Communication mode", "SPI (wiki)"],
           ["Brightness", "300（TYP） cd/m2 (wiki)"], ["Full-screen consumption", "43.5mA *5V/3.3V (wiki)"], ["Operating temperature", "-10℃~+60℃ (wiki)"],
           ["Display dimension", "57.60x43.20mm/2.27x1.70” (wiki)"], ["Module dimension", "80.00x50.00mm/3.15x1.97” (wiki)"]],
    size=(80.0, 50.0),
    doc="DFRobot Fermion 2.8-inch 320x240 TFT touchscreen with microSD (DFR0665). Units: mm. Z up, board bottom at z=0.\nModule 80 x 50 mm from the wiki's module dimension. Twelve pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 MISO, 6 CS, 7 RES, 8 DC, 9 BL, 10 TOUCH_CS, 11 INT, 12 SDCS. The glass and driver are shapes placed by eye.",
    rows=[[Q("VCC", "VCC", "Power +", "power", "Positive Pole (wiki pin 1: VCC). Operating voltage 3.3V-5.5V.", [3.3, 5.5]),
           Q("GND", "GND", "Power -", "gnd", "Negative Pole (wiki pin 2: GND)."),
           Q("SCLK", "SCLK", "SPI clock", "io", "Clock (wiki pin 3: SCLK)."),
           Q("MOSI", "MOSI", "SPI data in", "io", "Data (from host to slave) (wiki pin 4: MOSI)."),
           Q("MISO", "MISO", "SPI data out", "io", "Data (from slave to host) (wiki pin 5: MISO)."),
           Q("CS", "CS", "Chip select", "io", "Chip Selection (wiki pin 6: CS)."),
           Q("RES", "RES", "Reset", "io", "Restoration (wiki pin 7: RES)."),
           Q("DC", "DC", "Data/command", "io", "Data/Command (wiki pin 8: DC)."),
           Q("BL", "BL", "Backlight", "io", "Backlight (wiki pin 9: BL). Default on; high level brightens it."),
           Q("TOUCH_CS", "TOUCH_CS", "Touch chip select", "io", "Touch Chip Selection (wiki pin 10: TOUCH_CS)."),
           Q("INT", "INT", "Touch interrupt", "sig_out", "Interrupt (wiki pin 11: INT)."),
           Q("SDCS", "SDCS", "SD card select", "io", "SD Card Chip Selection (wiki pin 12: SDCS).")]],
    count=12,
    body=['kit.box("tft_panel", 57.6, 43.2, 1.5, 0.0, 0.0, BT, P["plastic"], 0.2)',
          'kit.box("touch_pad", 60.0, 45.0, 0.4, 0.0, 0.0, BT + 1.5, P["mesh"], 0.05)',
          'kit.box("sd_slot", 10.0, 8.0, 2.0, 30.0, -20.0, BT, P["steel"], 0.2)'],
    part_at={"tft_panel": (0.0, 0.0, BT + 1.5), "touch_pad": (0.0, 0.0, BT + 1.9), "sd_slot": (30.0, -20.0, BT + 2.0)},
    parts=[("tft_panel", "TFT glass panel", "The 320 x 240 colour panel on an ILI9341 driver (wiki: driver chip ILI9341)."),
           ("touch_pad", "Resistive touch layer", "The XPT2046 resistive touch layer over the panel (wiki: touch chip XPT2046)."),
           ("sd_slot", "microSD card slot", "The card holder on the same SPI bus; its chip select is SDCS (wiki pin 12).")],
    gotchas=["The wiki gives the driver as ILI9341 and the touch chip as XPT2046. Both share the SPI bus with the SD slot, so each has its own chip select.",
             "The wiki gives 43.5mA at 5V/3.3V for a full screen and 300 cd/m2 brightness.",
             "The sketch only draws to the screen; the touch and SD pins are listed in the pin table and are not wired."],
    model_notes="Voltage, view angle, colour depth, driver, touch chip, pixels, interface, brightness, current, temperature and dimensions are from the wiki's specification table; the twelve pins and their numbers are from its pinout table. The glass, touch layer and card slot are shapes placed by eye.",
    used="specs (3.3V-5.5V, 120 degrees, 16-bit Color Depth (RGB565), ILI9341, XPT2046, 320x240, SPI, 300（TYP） cd/m2, 43.5mA *5V/3.3V, -10℃~+60℃, 57.60x43.20mm, 80.00x50.00mm), pinout table (1 VCC ... 12 SDCS)",
    pin_src="pinout table (12 pins)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCLK", "D13"), ("MOSI", "D11"), ("MISO", "D12"), ("CS", "D10"), ("RES", "D9"), ("DC", "D8")],
    code_title="Fill the 2.8-inch TFT",
    libs=["Adafruit ILI9341"],
    sketch=("draw_tft_28_touch", ILI9341_SKETCH),
))

# ---- 30. SEN0469 NH3 gas sensor
make(gas("dfrobot-nh3-gas-sen0469", "sen0469", "NH3", "(0-100)ppm", "1ppm", "(0.6-3)V", "1.4V@50ppm", "≤150S",
         "It reads ammonia from 0 to 100 ppm."))
