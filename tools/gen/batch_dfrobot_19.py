"""Batch: DFRobot Gravity and Fermion modules, part 19 (round 15, group dfrobot5, third run).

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



# ================================================================ BATCH 19 (10 parts)

# ---- 41-46. Gas family: SEN0467 H2S, SEN0473 H2, SEN0472 O3, SEN0474 HCl, SEN0475 HF, SEN0465 O2
make(gas("dfrobot-h2s-gas-sen0467", "sen0467", "H2S", "(0-100)ppm", "1ppm", "(0.6-3)V", "1.5V@50ppm", "≤30S",
         "It reads hydrogen sulphide from 0 to 100 ppm."))
make(gas("dfrobot-h2-gas-sen0473", "sen0473", "H2", "(0-1000)ppm", "1ppm", "(0.6-3)V", "1.3V@500ppm", "≤120S",
         "It reads hydrogen from 0 to 1000 ppm."))
make(gas("dfrobot-o3-gas-sen0472", "sen0472", "O3", "(0-10)ppm", "0.1ppm", "(2-0.7)V", "1.3V@5ppm", "≤120S",
         "It reads ozone from 0 to 10 ppm."))
make(gas("dfrobot-hcl-gas-sen0474", "sen0474", "HCl", "(0-10)ppm", "0.1ppm", "(2-0.7)V", "1.4V@5ppm", "≤60S",
         "It reads hydrogen chloride from 0 to 10 ppm."))
make(gas("dfrobot-hf-gas-sen0475", "sen0475", "HF", "(0-10)ppm", "0.1ppm", "(2-0.5)V", "1.3V@5ppm", "≤60S",
         "It reads hydrogen fluoride from 0 to 10 ppm."))
make(gas("dfrobot-o2-gas-sen0465", "sen0465", "O2", "(0-25)%Vol", "0.1%Vol", "(1.5-0)V", "1.0V@10%vol", "≤15S",
         "It reads oxygen from 0 to 25 %Vol."))

# ---- 47. SEN0661 SFA40 formaldehyde sensor (I2C)
make(dict(
    cid="dfrobot-formaldehyde-sfa40-sen0661", sku="sen0661", name="DFRobot Gravity SFA40 formaldehyde sensor (SEN0661)",
    category="sensor",
    summary="A 32 x 22 mm SFA40 formaldehyde sensor on a four-pin I2C board. It runs from 3.3 V to 5.5 V and draws about 2 mA at peak.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3V-5.5V (wiki)"], ["Working temperature", "0~50℃ (wiki)"], ["Operating humidity", "10–90% R.H. (wiki)"],
           ["Operating current", "80μA(Average@2Hz), 2mA(peak) (wiki)"], ["PCB size", "32 * 22mm (wiki)"], ["Mounting hole size", "φ3.0mm (wiki)"]],
    size=(32.0, 22.0),
    doc="DFRobot Gravity SFA40 formaldehyde sensor (SEN0661). Units: mm. Z up, board bottom at z=0.\nPCB 32 x 22 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's pin-table order: VCC (DC 3.3V-5.5V input), GND, SCL, SDA. The SFA40 sensing element is a shape placed by eye.",
    rows=[[Q("VCC", "VCC", "Power", "power", "DC 3.3V-5.5V Input (wiki pin table: VCC).", [3.3, 5.5]),
           Q("GND", "GND", "Ground", "gnd", "Ground (wiki pin table: GND)."),
           Q("SCL", "SCL", "I2C clock", "io", "I2C Clock (wiki pin table: SCL)."),
           Q("SDA", "SDA", "I2C data", "io", "I2C Data (wiki pin table: SDA).")]],
    count=4,
    body=['kit.box("sfa_chip", 6.0, 6.0, 2.0, 0.0, 2.0, BT, P["mesh"], 0.2)'],
    part_at={"sfa_chip": (0.0, 2.0, BT + 2.0)},
    parts=[("sfa_chip", "SFA40 sensing element", "The formaldehyde sensing element. The wiki gives an operating current of 80μA on average and 2mA at peak.")],
    gotchas=["The wiki gives a working temperature of 0 to 50 degrees C and an operating humidity of 10 to 90 percent R.H.",
             "The wiki gives 80 µA on average at 2 Hz and 2 mA at peak, so the supply must allow for the peak.",
             "The wiki gives a 3.3V to 5.5V supply, so the Uno's 5V pin is in range."],
    model_notes="Supply, temperature, humidity, current, PCB size and mounting hole are from the wiki's specification table; the four pins and their order are from its pin table. The sensing element is a shape placed by eye.",
    used="specs (3.3V-5.5V, 0~50℃, 10–90% R.H., 80μA(Average@2Hz), 2mA(peak), 32 * 22mm, φ3.0mm), pin table (VCC, GND, SCL, SDA)",
    pin_src="pin table (VCC, GND, SCL, SDA)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("SCL", "SCL"), ("SDA", "SDA")],
    code_title="Scan the I2C bus for the SFA40",
    libs=[],
    sketch=("scan_sfa40", I2C_SCAN),
))

# ---- 48. SEN0376 alcohol gas sensor (I2C / UART)
make(dict(
    cid="dfrobot-alcohol-gas-sen0376", sku="sen0376", name="DFRobot Gravity factory calibrated electrochemical alcohol sensor (SEN0376)",
    category="sensor",
    summary="A factory-calibrated electrochemical alcohol sensor with I2C or UART output. It reads 0 to 5 ppm and has a 10 ppb resolution.",
    interfaces=["I2C", "UART"],
    specs=[["Detected gas", "alcohol (wiki)"], ["Operating voltage", "3.3～5.5V DC (wiki)"], ["Power", "0.05W（5V） (wiki)"],
           ["Signal output", "I2C, UART(0~3V) (wiki)"], ["Measuring range", "0~5ppm (wiki)"], ["Resolution", "≤0.01ppm（10ppb） (wiki)"],
           ["Preheat time", "≤3min (wiki)"], ["Response time", "≤60s (wiki)"], ["Recover time", "≤60s (wiki)"],
           ["Operating temperature", "-20～50℃ (wiki)"], ["Operating humidity", "15～90%RH (No condense) (wiki)"]],
    size=(37.0, 32.0),
    doc="DFRobot Gravity factory calibrated electrochemical alcohol sensor (SEN0376). Units: mm. Z up, board bottom at z=0.\nThe wiki gives no board size, so the 37 x 32 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's numbered order: 1 D/T (SDA or TX), 2 C/R (SCL or RX), 3 - (GND), 4 + (positive). The electrochemical cell is a shape placed by eye.",
    rows=[[Q("D_T", "D/T", "SDA / TX", "io", "I2C data line SDA/UART data transmit-TX (wiki pin 1: D/T)."),
           Q("C_R", "C/R", "SCL / RX", "io", "I2C clock line SCL/UART data transmit-RX (wiki pin 2: C/R)."),
           Q("GND", "-", "GND", "gnd", "GND (wiki pin 3: -)."),
           Q("VCC", "+", "Power +", "power", "Positive (wiki pin 4: +). Operating voltage 3.3～5.5V DC.", [3.3, 5.5])]],
    count=4,
    body=['kit.cyl("cell", 9.0, 6.0, 0.0, 6.0, BT, P["steel"], 32)'],
    part_at={"cell": (0.0, 6.0, BT + 6.0)},
    parts=[("cell", "Electrochemical cell", "The alcohol-sensing cell. The wiki says it is factory calibrated and lists benzene, toluene and other gases as interferents.")],
    gotchas=["The wiki gives a measuring range of 0 to 5 ppm, so it is for low alcohol levels only.",
             "The wiki gives a preheat time of up to 3 minutes before readings settle.",
             "The wiki gives no board size, so the outline is a placeholder."],
    model_notes="Gas, voltage, power, output, range, resolution, times, temperature, humidity and pin order are from the wiki's specification and pinout tables. The wiki gives no board size, so the outline is a placeholder. The cell is a shape placed by eye.",
    used="specs (alcohol, 3.3～5.5V DC, 0.05W（5V）, I2C, UART(0~3V), 0~5ppm, ≤0.01ppm（10ppb）, ≤3min, ≤60s, -20～50℃, 15～90%RH), pinout table (1 D/T, 2 C/R, 3 -, 4 +)",
    pin_src="pinout table (D/T, C/R, -, +)",
    wiring=[("D_T", "SDA"), ("C_R", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the alcohol sensor",
    libs=[],
    sketch=("scan_alcohol_gas", I2C_SCAN),
))

# ---- 49. SEN0636 UV index sensor (I2C / UART)
make(dict(
    cid="dfrobot-uv-index-sen0636", sku="sen0636", name="DFRobot Gravity UV index sensor (SEN0636)",
    category="sensor",
    summary="A 30 x 22 mm UV index sensor for UVA, UVB and UVC from 240 to 370 nm. It talks over I2C at address 0x23 or over UART, chosen by a mode switch.",
    interfaces=["I2C", "UART"],
    specs=[["Operating voltage", "3.3-5V DC (wiki)"], ["Communication methods", "I2C, UART (wiki)"], ["I2C address", "0x23 (wiki)"],
           ["UV wavelength range", "240-370nm (wiki)"], ["Operating temperature", "-30~80°C (wiki)"], ["Dimensions", "30mm×22mm (wiki)"]],
    size=(30.0, 22.0),
    doc="DFRobot Gravity UV index sensor (SEN0636). Units: mm. Z up, board bottom at z=0.\nBoard 30 x 22 mm from the wiki's dimensions. Four pins on the -Y edge in the wiki's numbered order: 1 D/R (SDA or UART RXD), 2 C/T (SCL or UART TXD), 3 GND, 4 VCC (3.3~5V). The wiki's fifth row is the communication mode switch, which is on the board, not a header pin. The UV sensor chip is a shape placed by eye.",
    rows=[[Q("D_R", "D/R", "SDA / UART RXD", "io", "I2C data line SDA or UART RXD (wiki pin 1: D/R)."),
           Q("C_T", "C/T", "SCL / UART TXD", "io", "I2C clock line SCL or UART TXD (wiki pin 2: C/T)."),
           Q("GND", "GND", "Power negative", "gnd", "Power negative (wiki pin 3: GND)."),
           Q("VCC", "VCC", "Power positive", "power", "Power positive (3.3~5V) (wiki pin 4: VCC).", [3.3, 5.0])]],
    count=4,
    body=['kit.box("uv_chip", 4.0, 4.0, 1.0, -6.0, 5.0, BT, P["ic"], 0.1)',
          'kit.box("uv_window", 6.0, 6.0, 0.6, -6.0, 5.0, BT + 1.0, P["plastic"], 0.1)',
          'kit.box("mode_switch", 4.0, 3.0, 2.0, 7.0, 5.0, BT, P["plastic"], 0.2)'],
    part_at={"uv_chip": (-6.0, 5.0, BT + 1.0), "uv_window": (-6.0, 5.0, BT + 1.6), "mode_switch": (7.0, 5.0, BT + 2.0)},
    parts=[("uv_chip", "UV sensor chip", "The UV sensing chip for 240-370 nm (wiki: UV wavelength range 240-370nm)."),
           ("uv_window", "UV window", "The window the UV light passes through."),
           ("mode_switch", "Communication mode switch", "The board switch that selects I2C or UART (wiki pin 5: Communication Mode Switch).")],
    gotchas=["The wiki says the communication mode switch chooses I2C or UART. The I2C scan finds the sensor only in I2C mode.",
             "The wiki gives the I2C address as 0x23.",
             "The wiki gives an operating temperature of -30 to 80 degrees C and a 240 to 370 nm UV range."],
    model_notes="Voltage, communication, address, wavelength, temperature and dimensions are from the wiki's specification table; the four header pins and their order are from its numbered pinout table, with the mode switch from the same table's fifth row. The chip, window and switch are shapes placed by eye.",
    used="specs (3.3-5V DC, I2C, UART, 0x23, 240-370nm, -30~80°C, 30mm×22mm), pinout table (1 D/R, 2 C/T, 3 GND, 4 VCC, 5 Communication Mode Switch)",
    pin_src="pinout table (D/R, C/T, GND, VCC)",
    wiring=[("D_R", "SDA"), ("C_T", "SCL"), ("GND", "GND_1"), ("VCC", "5V")],
    code_title="Scan the I2C bus for the UV sensor",
    libs=[],
    sketch=("scan_uv_index", I2C_SCAN),
))

# ---- 50. SEN0656 CT1780 one-wire K-type thermocouple amplifier
make(dict(
    cid="dfrobot-thermocouple-k-ct1780-sen0656", sku="sen0656", name="DFRobot Gravity CT1780 1-Wire K-type thermocouple amplifier (SEN0656)",
    category="sensor",
    summary="A CT1780 K-type thermocouple amplifier on a 44 x 22 mm one-wire board. It reads -270 to 1372 degrees C over one data pin, with a probe on the BLUE- and RED+ leads.",
    interfaces=["1-Wire"],
    specs=[["Input voltage (VCC)", "3.3V~5.5V (wiki)"], ["Temperature measurement range", "-270℃~1372℃ (wiki)"],
           ["Operating temperature range of the adapter board", "-40~+125℃ (wiki)"], ["Measurement resolution", "14bit/0.25℃ (wiki)"],
           ["Measurement error", "≤±2℃（-200℃~700℃）~ ±4℃（700℃~1350℃） (wiki)"], ["Communication interface", "Gravity one wire (wiki)"],
           ["PCB size", "44.0mm*22.0mm (wiki)"], ["Probe temperature range", "0℃~800℃ (wiki)"], ["Probe length", "50 mm (wiki)"],
           ["Probe diameter", "Φ4 mm (wiki)"], ["Line length", "1.5m (Metal-shielded cable) (wiki)"]],
    size=(44.0, 22.0),
    doc="DFRobot Gravity CT1780 1-Wire K-type thermocouple amplifier (SEN0656). Units: mm. Z up, board bottom at z=0.\nPCB 44 x 22 mm from the wiki's PCB size. Five pins on the -Y edge in the wiki's numbered order: 1 + (VCC 3.3V~5.5V), 2 - (GND), 3 D (one-wire data), 4 BLUE- (thermocouple negative), 5 +RED (thermocouple positive). The amplifier chip is a shape placed by eye.",
    rows=[[Q("VCC", "+", "Power +", "power", "VCC（3.3V~5.5V） (wiki pin 1: +).", [3.3, 5.5]),
           Q("GND", "-", "GND", "gnd", "GND (wiki pin 2: -)."),
           Q("D", "D", "One-wire data", "sig_out", "One-wire data (wiki pin 3: D)."),
           Q("PROBE_NEG", "BLUE-", "Probe negative", "analog", "K-type thermocouple negative electrode (wiki pin 4: BLUE-)."),
           Q("PROBE_POS", "+RED", "Probe positive", "analog", "K-type thermocouple positive electrode (wiki pin 5: +RED).")]],
    count=5,
    body=['kit.box("ct_chip", 5.0, 5.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)'],
    part_at={"ct_chip": (0.0, 6.0, BT + 1.0)},
    parts=[("ct_chip", "Thermocouple amplifier chip", "The amplifier that reads the K-type probe and answers on the one-wire line (wiki: Gravity one wire).")],
    gotchas=["The wiki gives no one-wire timing or command set. The sketch below only shows the line level on D3; use the wiki's library or protocol notes to read a temperature.",
             "The wiki gives a K-type thermocouple range of -270℃~1372℃ for the amplifier and 0℃~800℃ for the probe. Check the probe's rating before you heat it.",
             "The probe leads are BLUE- and RED+. Their polarity matters for a thermocouple: keep them on the labelled pins."],
    model_notes="Voltage, ranges, resolution, error, interface, PCB size, probe figures and the five pins in their numbered order are from the wiki's specification tables and pinout table. The amplifier chip is a shape placed by eye.",
    used="specs (3.3V~5.5V, -270℃~1372℃, -40~+125℃, 14bit/0.25℃, ≤±2℃（-200℃~700℃）~ ±4℃（700℃~1350℃）, Gravity one wire, 44.0mm*22.0mm, 0℃~800℃, 50 mm, Φ4 mm, 1.5m), pinout table (1 +, 2 -, 3 D, 4 BLUE-, 5 +RED)",
    pin_src="pinout table (+, -, D, BLUE-, +RED)",
    wiring=[("VCC", "5V"), ("GND", "GND_1"), ("D", "D3")],
    code_title="Show the one-wire line level on D3",
    libs=[],
    sketch=("read_ct1780_line", """
// Show the level on the CT1780 one-wire data pin (D3). The wiki gives no one-wire timing or command set,
// so this sketch only reports high or low. It is a starting point for the protocol, not a temperature reading.
void setup() {
  pinMode(3, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(3) == HIGH ? "high" : "low");
  delay(500);
}
"""),
))
