"""Batch: LOLIN D1 mini shields (round 11, group lolin-shields, batch 1).

Shields: Relay, Buzzer, RGB LED, SHT30, HP303B, BH1750 (ambient light), PIR, IR controller, Battery,
DC Power, OLED 0.66, Micro SD.

Facts come from the LOLIN shield pages (pin tables, features, default jumper settings), the LOLIN shield
schematics (PDF, read as images: which D1 mini pad each header pin uses, the jumper pads, the parts and their
nets), the LOLIN dimension drawing of the PIR shield (25.6 x 28.2 mm and its header pad rows), the LOLIN
dimension drawing of the BH1750 shield (JPG), the LOLIN D1 mini dimension drawing (header columns and rows),
and the datasheets of the chips the shields carry (SHT30, BH1750FVI, HP303B: I2C addresses, commands,
registers, supply ranges).

Geometry: the PIR shield outline and pad rows come from its dimension drawing. The other shields have no
outline drawing in the sources, so they use the D1 mini outline and header rows (approximate, said so in each
model_notes). Parts (chips, connectors, jumpers, batteries) are boxes placed by eye.

Header pads use the D1 mini layout: left column x = -11.43 mm (RST, A0, D0, D5, D6, D7, D8, 3V3 from the top),
right column x = +11.43 mm (TX, RX, D1, D2, D3, D4, GND, 5V), 2.54 mm pitch, first row 7.7 mm from the top edge.

    python tools/gen/batch_lolin_shields_1.py      (from the repo root; writes components/<id>/)
"""
import math
from common import S, pin, part, emit

WEMOS = "https://www.wemos.cc/en/latest/"
SHIELD = WEMOS + "d1_mini_shield/"
FILES = WEMOS + "_static/files/"
D1_DIM = FILES + "dim_d1_mini_v4.0.0.pdf"
D1_PINOUT = WEMOS + "_static/boards/d1_mini_v4.0.0_5_16x9.png"

BT = 1.6
OUT = 11.43
PITCH = 2.54
MINI_ROWS = [round(9.45 - i * PITCH, 2) for i in range(8)]     # first row 7.7 mm below the top edge
PIR_ROWS = [round(12.6 - i * PITCH, 2) for i in range(8)]      # PIR dimension drawing: first row 1.5 mm below the top
MINI_HOLES = [(-10.2, 13.85), (10.2, 13.85)]
PIR_HOLES = [(-6.0, 11.9), (6.0, 11.9), (-6.0, -12.0), (6.0, -12.0)]
GOLD = 'P["gold"]'
STEEL = 'P["steel"]'
WHITE = 'P["white"]'
IC = 'P["ic"]'
PLASTIC = 'P["plastic"]'
RED = 'P["red"]'
GREEN = 'P["green"]'
ESP8266_FQBN = "esp8266:esp8266:d1_mini"


def arc(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def rrect(w, h, r_tr=1.5, r_tl=1.5, r_bl=1.5, r_br=1.5, notch=None):
    """Counter-clockwise outline. notch = (y_top, dx, y_end): a bottom-left chamfer cut."""
    hw, hh = w / 2, h / 2
    pts = arc(hw - r_br, -hh + r_br, r_br, -90, 0)
    pts += arc(hw - r_tr, hh - r_tr, r_tr, 0, 90)
    pts += arc(-hw + r_tl, hh - r_tl, r_tl, 90, 180)
    if notch:
        y_top, dx, y_end = notch
        pts += [(-hw, y_top), (-hw + dx, y_end)]
        pts += arc(-hw + dx + r_bl, -hh + r_bl, r_bl, 180, 270)
    else:
        pts += arc(-hw + r_bl, -hh + r_bl, r_bl, 180, 270)
    return [(round(x, 3), round(y, 3)) for x, y in pts]


# The D1 mini outline (same as lolin-d1-mini). Used for shields without an outline drawing: approximate.
MINI_OUTLINE = rrect(25.4, 34.3, 5.0, 5.0, 1.5, 1.5, notch=(-9.5, 1.9, -10.4))
# PIR shield outline from its dimension drawing (25.6 x 28.2 mm, bottom-left notch about 2.0 x 7.8 mm).
PIR_OUTLINE = rrect(25.6, 28.2, 1.5, 1.5, 1.5, 1.5, notch=(-6.2, 2.0, -7.3))


def mini_pad(side, idx):
    return (-OUT if side == "L" else OUT, MINI_ROWS[idx])


def pir_pad(side, idx):
    return (-OUT if side == "L" else OUT, PIR_ROWS[idx])


def all_mini_pads():
    return [mini_pad("L", i) for i in range(8)] + [mini_pad("R", i) for i in range(8)]


def all_pir_pads():
    return [pir_pad("L", i) for i in range(8)] + [pir_pad("R", i) for i in range(8)]


def build_text(doc, name, rgb, outline, holes, hole_r, pads, anchors, boxes, extra=()):
    """Outline, holes, drawn header pads, pin anchors and part boxes. Units: mm, Z up, board bottom at z=0.
    boxes: (name, w along X, d along Y, h height, x, y, material, bevel, chip label, part id)."""
    lines = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}"]
    pts = ", ".join(f"({x}, {y})" for x, y in outline)
    lines.append(f'pcb = kit.outline_board("pcb", [{pts}], BT, kit.mat("pcb_{name}", {rgb}, 0, .5))')
    for x, y in holes:
        lines.append(f"kit.drill(pcb, {hole_r}, {x}, {y})")
        lines.append(f'kit.torus("hole_ring", {hole_r + 0.35:.2f}, 0.16, {x}, {y}, BT, P["tin"])')
    for x, y in pads:
        lines.append(f'kit.cyl("pad", 0.6, 0.04, {x}, {y}, BT, {GOLD}, 20)')
    for pid, x, y in anchors:
        lines.append(f'kit.pin_anchor("{pid}", {x}, {y}, BT + 0.8)')
    for bname, w, d, h, x, y, m, bevel, label, part_id in boxes:
        lines.append(f'kit.box("{bname}", {w}, {d}, {h}, {x}, {y}, BT, {m}, {bevel})')
        if label:
            lines.append(f'fam.chip_text("{label}", 0.8, {x}, {y}, BT + {h} + 0.01)')
        if part_id:
            lines.append(f'kit.part_anchor("{part_id}", {x}, {y}, BT + {h} + 0.6)')
    lines.extend(extra)
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


def bx(bname, w, d, h, x, y, m=STEEL, bevel=0.1, label=None, part_id=None):
    return (bname, w, d, h, x, y, m, bevel, label, part_id)


def gnd(pid):
    return pin(pid, "GND", "gnd", "Ground (0 V). Share it with the D1 mini and every module you wire to this board.")


def src(page, used_page, sch, used_sch, extra=()):
    return ([S("LOLIN shield page", SHIELD + page, used_page),
             S("LOLIN shield schematic (PDF)", FILES + sch, used_sch)]
            + list(extra)
            + [S("LOLIN D1 mini dimension drawing (PDF)", D1_DIM,
                 "header column (+-11.43 mm) and row (7.7 mm to the first row, 2.54 mm pitch) positions"),
               S("LOLIN D1 mini pinout drawing", D1_PINOUT,
                 "which GPIO sits on each D1 mini header pad (D0 = 16, D5 = 14, D6 = 12, D7 = 13, D8 = 15, D1 = 5, D2 = 4, D3 = 0, D4 = 2)")])


def i2c_pins(sensor_addr_text):
    return [
        pin("SCL", "SCL (D1, GPIO5)", "io",
            "SCL: I2C clock. It reaches the D1 mini's D1 pad (GPIO5) and the sensor through the shield's pull-up resistors "
            "(4.7 kOhm to +3V3 on the schematic). " + sensor_addr_text),
        pin("SDA", "SDA (D2, GPIO4)", "io",
            "SDA: I2C data. It reaches the D1 mini's D2 pad (GPIO4) and the sensor through the shield's pull-up resistors "
            "(4.7 kOhm to +3V3 on the schematic)."),
    ]


# ------------------------------------------------------------------ sketches (plain C++ for the ESP8266 core)

RELAY_SKETCH = """
// Switch the relay on and off every two seconds through D1 (GPIO5).
// The coil is driven by a 2N7002 MOSFET, so a HIGH level on D1 closes the relay (schematic).
// COM is joined to NO while the relay is on, and to NC while it is off.

void setup() {
  pinMode(D1, OUTPUT);
  digitalWrite(D1, LOW);
}

void loop() {
  digitalWrite(D1, HIGH);   // relay on
  delay(2000);
  digitalWrite(D1, LOW);    // relay off
  delay(2000);
}
"""

BUZZER_SKETCH = """
// Beep the buzzer once a second through D5 (GPIO14), the shield's default pin (page).
// The buzzer is switched by an S8050 transistor, driven through a 470 Ohm resistor (schematic).
// tone() makes a 2 kHz square wave for 300 ms. The page gives 1 kHz to 3 kHz as the frequency range.

void setup() {
  pinMode(D5, OUTPUT);
}

void loop() {
  tone(D5, 2000, 300);
  delay(1000);
}
"""

RGB_SKETCH = """
// Run a rainbow across the seven WS2812B LEDs on the shield.
// The data line is D4 (GPIO2), the shield's default pin (page). The brightness is kept low on purpose.
#include <Adafruit_NeoPixel.h>

const int LED_PIN = 2;      // D4 (GPIO2)
const int NUM_LEDS = 7;

Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);
uint16_t hue = 0;

void setup() {
  strip.begin();
  strip.setBrightness(40);
  strip.show();
}

void loop() {
  for (int i = 0; i < NUM_LEDS; i++) {
    strip.setPixelColor(i, strip.ColorHSV((uint16_t)(hue + i * (65536L / NUM_LEDS))));
  }
  strip.show();
  hue += 256;
  delay(20);
}
"""

SHT30_SKETCH = """
// Read the SHT30 temperature and humidity every two seconds over I2C (no library).
// Address 0x44: the shield ties ADDR to GND when jumper SJ1 is closed (SHT30 datasheet, table 7).
// Command 0x2400: single shot, high repeatability, clock stretching disabled (SHT30 datasheet, table 8).
// The CRC bytes are read but not checked in this sketch.
#include <Wire.h>

const uint8_t SHT30_ADDR = 0x44;

void setup() {
  Serial.begin(115200);
  Wire.begin();                       // ESP8266 default: SDA = D2 (GPIO4), SCL = D1 (GPIO5)
}

void loop() {
  Wire.beginTransmission(SHT30_ADDR);
  Wire.write(0x24);
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) {
    Serial.println("No SHT30 found. Check jumper SJ1 and the wiring.");
    delay(2000);
    return;
  }
  delay(20);                          // the datasheet gives 12.5 ms typical for high repeatability
  if (Wire.requestFrom(SHT30_ADDR, (uint8_t)6) != 6) {
    Serial.println("Short read from SHT30.");
    delay(2000);
    return;
  }
  uint8_t b[6];
  for (int i = 0; i < 6; i++) {
    b[i] = Wire.read();
  }
  uint16_t rawT = ((uint16_t)b[0] << 8) | b[1];
  uint16_t rawRH = ((uint16_t)b[3] << 8) | b[4];
  float tempC = -45.0 + 175.0 * rawT / 65535.0;     // datasheet conversion
  float rh = 100.0 * rawRH / 65535.0;
  Serial.print("Temperature: ");
  Serial.print(tempC, 1);
  Serial.print(" C   Humidity: ");
  Serial.print(rh, 1);
  Serial.println(" %RH");
  delay(2000);
}
"""

HP303B_SKETCH = """
// Find the HP303B and read its product and revision ID register (0x0D) over I2C (no library).
// Address 0x77 by default, 0x76 when SDO is tied to GND (HP303B datasheet and shield schematic).
// The reset value of register 0x0D is 0x10 (HP303B datasheet, register table).
#include <Wire.h>

const uint8_t ADDRS[2] = {0x77, 0x76};
const uint8_t ID_REG = 0x0D;

bool readReg(uint8_t addr, uint8_t reg, uint8_t &value) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) {
    return false;
  }
  if (Wire.requestFrom(addr, (uint8_t)1) != 1) {
    return false;
  }
  value = Wire.read();
  return true;
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
  bool found = false;
  for (int i = 0; i < 2; i++) {
    uint8_t id = 0;
    if (readReg(ADDRS[i], ID_REG, id)) {
      Serial.print("HP303B answers at 0x");
      Serial.print(ADDRS[i], HEX);
      Serial.print(", ID register = 0x");
      Serial.println(id, HEX);
      found = true;
    }
  }
  if (!found) {
    Serial.println("No HP303B found. Check the wiring and jumper SJ1.");
  }
  delay(3000);
}
"""

BH1750_SKETCH = """
// Read the ambient light level from the BH1750FVI once a second (no library).
// Address 0x23 when ADR is low (jumper J2 open); 0x5C when J2 ties ADR to 3V3 (BH1750FVI datasheet).
// Opcodes: 0x01 power on, 0x10 continuous high-resolution mode (datasheet instruction set).
// Light in lux = raw count / 1.2 (datasheet, default measurement time register).
#include <Wire.h>

const uint8_t BH1750_ADDR = 0x23;

void sendOpcode(uint8_t op) {
  Wire.beginTransmission(BH1750_ADDR);
  Wire.write(op);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  sendOpcode(0x01);                   // power on
  sendOpcode(0x10);                   // continuous high-resolution mode
}

void loop() {
  delay(180);                         // the typical measurement time is 120 ms; 180 ms is a safe wait
  if (Wire.requestFrom(BH1750_ADDR, (uint8_t)2) != 2) {
    Serial.println("No reply from BH1750. Check J2 and the wiring.");
    delay(1000);
    return;
  }
  uint8_t hi = Wire.read();
  uint8_t lo = Wire.read();
  uint16_t raw = ((uint16_t)hi << 8) | lo;
  float lux = raw / 1.2;
  Serial.print("Light: ");
  Serial.print(lux, 1);
  Serial.println(" lx");
  delay(1000);
}
"""

PIR_SKETCH = """
// Print a message when the PIR output changes. The shield's default output pin is D3 (GPIO0) (page).
// The output is HIGH while motion is detected. The page gives no timing for it.

bool lastState = false;

void setup() {
  Serial.begin(115200);
  pinMode(D3, INPUT);
}

void loop() {
  bool motion = digitalRead(D3) == HIGH;
  if (motion != lastState) {
    lastState = motion;
    Serial.println(motion ? "Motion" : "Quiet");
  }
  delay(50);
}
"""

IR_SKETCH = """
// Send an NEC code every two seconds from the IR LEDs, and print any code the receiver sees.
// Send driver: D3 (GPIO0). Receiver: D4 (GPIO2). These are the shield's default pins (page and schematic).
// Needs the IRremoteESP8266 library from the Arduino Library Manager.
#include <IRremoteESP8266.h>
#include <IRsend.h>
#include <IRrecv.h>
#include <IRutils.h>

const uint16_t kIrSendPin = 0;      // D3 (GPIO0)
const uint16_t kIrRecvPin = 2;      // D4 (GPIO2)

IRsend irsend(kIrSendPin);
IRrecv irrecv(kIrRecvPin);
decode_results results;
unsigned long lastSend = 0;

void setup() {
  Serial.begin(115200);
  irsend.begin();
  irrecv.enableIRIn();
}

void loop() {
  if (irrecv.decode(&results)) {
    Serial.println(resultToHumanReadableBasic(&results));
    irrecv.resume();
  }
  if (millis() - lastSend > 2000) {
    lastSend = millis();
    irsend.sendNEC(0x20DF10EF, 32);
  }
}
"""

BATTERY_SKETCH = """
// Print the raw A0 reading once a second. The shield sends the battery voltage to A0 through a 130 kOhm
// resistor (schematic R6, with jumper J2 closed). The sources do not give the divider ratio with the D1 mini's
// own A0 circuit, so this sketch prints the raw value and does not convert it to volts.

void setup() {
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 raw: ");
  Serial.println(raw);
  delay(1000);
}
"""

DC_SKETCH = """
// The DC Power shield has no sensor and no signal lines to the D1 mini except its 5 V output.
// This sketch blinks the D1 mini's own LED (GPIO2, labelled LED on the pinout drawing), so you can see
// the board runs from the DC input.

void setup() {
  pinMode(2, OUTPUT);
}

void loop() {
  digitalWrite(2, HIGH);
  delay(500);
  digitalWrite(2, LOW);
  delay(500);
}
"""

OLED_SKETCH = """
// Scan the I2C bus and report the OLED address. The SSD1306 is at 0x3C when the DC# jumper is closed
// and at 0x3D when it is open (schematic table). No library is needed for the scan.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin();                     // SDA = D2 (GPIO4), SCL = D1 (GPIO5)
}

void loop() {
  bool any = false;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      Serial.println(addr, HEX);
      any = true;
    }
  }
  if (!any) {
    Serial.println("No I2C devices found.");
  }
  delay(3000);
}
"""

SD_SKETCH = """
// Mount the microSD card on the shield and write one line to /hello.txt.
// CS is GPIO0 (D3) by default. The SPI pins are the D1 mini's own: SCK D5 (GPIO14), MISO D6 (GPIO12),
// MOSI D7 (GPIO13). The SD library ships with the ESP8266 core, so nothing else needs installing.
#include <SD.h>

const int CS_PIN = D3;

void setup() {
  Serial.begin(115200);
  if (!SD.begin(CS_PIN)) {
    Serial.println("SD card init failed. Check the card and the CS jumper.");
    while (true) {
      delay(1000);
    }
  }
  Serial.println("SD card ready.");
  File f = SD.open("/hello.txt", FILE_WRITE);
  if (f) {
    f.println("hello from the D1 mini");
    f.close();
    Serial.println("Wrote /hello.txt");
  } else {
    Serial.println("Could not open /hello.txt for writing.");
  }
}

void loop() {
}
"""

# ================================================================== 1. Relay
RELAY_BUILD = build_text(
    "LOLIN D1 mini Relay shield. Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The relay, the MOSFET\n"
    "and the 3-pin screw terminal are boxes placed by eye.",
    "relay", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("D1", *mini_pad("R", 2)), ("5V", *mini_pad("R", 7)), ("GND", *mini_pad("R", 6)),
     ("NO", -2.54, -11.6), ("COM", 0.0, -11.6), ("NC", 2.54, -11.6)],
    [bx("relay_body", 15.0, 10.0, 12.0, 0.0, 3.0, PLASTIC, 0.3, None, "relay"),
     bx("mosfet", 3.0, 3.0, 1.2, -6.0, -2.0, IC, 0.05, None, "mosfet"),
     bx("terminal_block", 7.6, 4.0, 7.0, 0.0, -13.0, GREEN, 0.2, None, "terminals")])
RELAY_DATA = dict(
    name="LOLIN Relay shield (D1 mini)", category="module",
    summary="A D1 mini shield with one relay (5 A at 250 VAC or 30 VDC), a 2N7002 switch and a screw terminal. The relay is switched from D1 (GPIO5).",
    interfaces=["GPIO", "Relay"],
    specs=[["Relay", "1 relay: NO 5 A 250 VAC / 30 VDC, 10 A 125 VAC; NC 3 A 250 VAC / 30 VDC (page)"],
           ["Load limit", "NO: 1250 VA / 150 W; NC: 750 VA / 90 W (page)"],
           ["Control pin", "D1 (GPIO5) by default (page)"],
           ["Coil supply", "+5V from the D1 mini (schematic)"]],
    pins=[
        pin("D1", "D1 (GPIO5)", "sig_in",
            "D1 (GPIO5): relay control. Jumper SJ1 joins this pad to the gate of the 2N7002 MOSFET (schematic). "
            "The page gives D1 as the default. A HIGH level turns the MOSFET on, which energises the coil."),
        pin("5V", "5V", "power",
            "+5V from the D1 mini (header pin 9 on the schematic). It feeds the relay coil and its flyback diode. "
            "The page gives no supply range; this model uses 5 V only.", accepts=[5.0, 5.0]),
        gnd("GND"),
        pin("COM", "COM", "lead",
            "COM: the relay's common contact on the 3-pin screw terminal (P2 pin 2 on the schematic). The load goes between COM and NO or NC."),
        pin("NO", "NO", "lead",
            "NO: normally open contact (P2 pin 1). It is joined to COM while the relay is on. Rated 5 A at 250 VAC or 30 VDC, 10 A at 125 VAC (page)."),
        pin("NC", "NC", "lead",
            "NC: normally closed contact (P2 pin 3). It is joined to COM while the relay is off. Rated 3 A at 250 VAC or 30 VDC (page)."),
    ],
    parts=[part("relay", "Relay K1A", "The relay. Its coil sits on the +5V rail and is switched to ground by the MOSFET (schematic)."),
           part("mosfet", "MOSFET Q1 (2N7002)", "The low-side switch that energises the coil from the D1 pin (schematic)."),
           part("terminals", "Screw terminal P2", "The three contacts COM, NO and NC (schematic: P2 pins 1 to 3).")],
    gotchas=["Mains loads need mains-rated wiring and an enclosure. The schematic drives the coil straight from the MOSFET with no opto-isolator, so keep mains wiring away from the D1 mini.",
             "The default control pin is D1 (GPIO5). Jumpers SJ1 and SJ2 can move the control to other header pads (schematic); bridge only one pad at a time.",
             "A 1N4148W diode (D1 on the schematic) is across the coil to clamp the voltage spike when the coil switches off.",
             "Check the load against the contact ratings on the page before you switch it."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (D1, 5V, GND) sit on the D1 mini pads of the right column. The relay, the MOSFET and the screw terminal are boxes placed by eye. "
                "COM, NO and NC are at approximate terminal positions; their order follows the schematic (P2 pin 1 = NO, pin 2 = COM, pin 3 = NC).",
    sources=src("relay.html", "pin table (D1 = GPIO5 default), contact ratings, features",
                "sch_relay_v2.0.0.pdf", "header pins (D1, 5V, GND), the MOSFET, the flyback diode, the terminal pin order, SJ1 and SJ2"),
    code=dict(title="Switch the relay on and off", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="D1", to="lolin-d1-mini:5"), dict(pin="5V", to="lolin-d1-mini:VBUS"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 2. Buzzer
BUZZER_BUILD = build_text(
    "LOLIN D1 mini Buzzer shield. Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The buzzer, transistor and jumpers are boxes placed by eye.",
    "buzzer", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("D5", *mini_pad("L", 3)), ("5V", *mini_pad("R", 7)), ("GND", *mini_pad("R", 6))],
    [bx("buzzer_body", 10.0, 10.0, 6.0, 0.0, 4.0, PLASTIC, 0.4, None, "buzzer"),
     bx("transistor", 3.0, 3.0, 1.5, -4.0, -3.0, IC, 0.05, None, "transistor"),
     bx("jumpers", 8.0, 3.0, 2.0, 4.0, -9.0, STEEL, 0.1, None, "jumpers")])
BUZZER_DATA = dict(
    name="LOLIN Buzzer shield (D1 mini)", category="module",
    summary="A D1 mini shield with a 5 V piezo buzzer (MLT-8540), switched by an S8050 transistor. It is driven from D5 (GPIO14) by default.",
    interfaces=["GPIO", "Sound"],
    specs=[["Frequency", "1 kHz to 3 kHz (page)"],
           ["Control pins", "D5/D6/D7/D8 (GPIO14/12/13/15), default D5 (page)"],
           ["Buzzer", "MLT-8540, fed from +5V (schematic B1)"]],
    pins=[
        pin("D5", "D5 (GPIO14)", "sig_in",
            "D5 (GPIO14): drives the buzzer switch through a 470 Ohm resistor (schematic R1). Jumpers SJ3 to SJ6 select D5, D6, D7 or D8; the default is D5 (page). "
            "A HIGH level switches the buzzer on.", ),
        pin("5V", "5V", "power",
            "+5V from the D1 mini (header pin 9 on the schematic). The buzzer's + terminal is on this rail (schematic). The page gives no supply range; this model uses 5 V only.",
            accepts=[5.0, 5.0]),
        gnd("GND"),
    ],
    parts=[part("buzzer", "Buzzer MLT-8540", "The piezo buzzer, fed from +5V (schematic B1)."),
           part("transistor", "Switch transistor Q1 (S8050)", "Switches the buzzer's negative lead to ground when the pin is HIGH (schematic)."),
           part("jumpers", "Pad jumpers SJ3 to SJ6", "Solder jumpers that choose which header pad drives the transistor.")],
    gotchas=["Select one jumper at a time. Two bridged pads would connect two D1 mini pins to the same base resistor.",
             "The page gives 1 kHz to 3 kHz. Other frequencies are outside its range, so do not assume the sound level at other frequencies.",
             "The sketch uses tone(), which the ESP8266 core supports on any pin.",
             "The buzzer is on the +5V rail, so the D1 mini's 5 V pad has to supply it."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (D5, 5V, GND) sit on the D1 mini pads. The buzzer, transistor and jumpers are boxes placed by eye.",
    sources=src("buzzer.html", "features (1 kHz to 3 kHz, default D5 = GPIO14), pin table (D5/D6/D7/D8 = 14/12/13/15)",
                "sch_buzzer_v1.0.0.pdf", "header pins, the 470 Ohm base resistor, the S8050 transistor, the buzzer on +5V, the SJ3 to SJ6 jumpers"),
    code=dict(title="Beep the buzzer", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="D5", to="lolin-d1-mini:14", via="470 Ohm"), dict(pin="5V", to="lolin-d1-mini:VBUS"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 3. RGB LED
RGB_BUILD = build_text(
    "LOLIN D1 mini RGB LED shield (seven WS2812B LEDs in a chain). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The LED chain, the capacitors and the jumpers are boxes placed by eye.",
    "rgb", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("D4", *mini_pad("R", 5)), ("5V", *mini_pad("R", 7)), ("GND", *mini_pad("R", 6))],
    [bx("led_chain", 18.0, 3.0, 2.0, 0.0, 8.0, GREEN, 0.2, None, "leds"),
     bx("caps", 8.0, 2.0, 1.5, 0.0, -2.0, STEEL, 0.1, None, "caps"),
     bx("jumpers", 8.0, 3.0, 2.0, 0.0, -9.0, STEEL, 0.1, None, "jumpers")])
RGB_DATA = dict(
    name="LOLIN RGB LED shield (D1 mini)", category="module",
    summary="A D1 mini shield with seven WS2812B RGB LEDs in a chain. The data line comes from D4 (GPIO2) by default.",
    interfaces=["GPIO", "RGB"],
    specs=[["LEDs", "7 x WS2812B-mini, 24-bit colour each (page)"],
           ["Data pin", "D4 (GPIO2) by default; the page lists nine optional control pins"],
           ["Supply", "+5V from the D1 mini (schematic)"]],
    pins=[
        pin("D4", "D4 (GPIO2)", "sig_in",
            "D4 (GPIO2): data input of the first LED (schematic: DATA, jumper SJ3, default D4 on the page). The LEDs run from +5V. "
            "Their data-input level is set by the LED datasheet, which is not in the sources, so this model does not wire the pin to the D1 mini."),
        pin("5V", "5V", "power",
            "+5V from the D1 mini (header pin 9 on the schematic). It powers all seven LEDs. The page gives no supply range; this model uses 5 V only.",
            accepts=[5.0, 5.0]),
        gnd("GND"),
    ],
    parts=[part("leds", "WS2812B chain (U1 to U7)", "Seven RGB LEDs, each with a driver. The data goes from one to the next (schematic)."),
           part("caps", "Decoupling capacitors C1 to C5", "Five 100 nF capacitors across the +5V and GND rails (schematic)."),
           part("jumpers", "Pad jumpers SJ1 to SJ3", "Solder jumpers that choose the header pad for the data line.")],
    gotchas=["The data pin is not wired in this model because the LED data-input level is not in the sources. Check the level before you connect a 3.3 V pin.",
             "The sources give no current figure for the seven LEDs. The sketch keeps the brightness at 40 of 255 for that reason.",
             "The default data pad is D4. SJ1 offers D6, D5, D8 and D7; SJ2 offers D0, D1, D2 and D3 (schematic). Bridge only one.",
             "The sketch needs the Adafruit NeoPixel library from the Arduino Library Manager."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (D4, 5V, GND) sit on the D1 mini pads of the right column. The LED chain, capacitors and jumpers are boxes placed by eye.",
    sources=src("rgb_led.html", "features (7 WS2812B-mini LEDs, 9 optional control pins, default D4 = GPIO2)",
                "sch_rgb_led_v1.0.0.pdf", "the seven-LED data chain, the +5V and GND rails, the 100 nF capacitors, the SJ1 to SJ3 jumper pads"),
    code=dict(title="Rainbow on the RGB LED shield", fqbn=ESP8266_FQBN, libraries=["Adafruit NeoPixel"]),
    wiring=[dict(pin="5V", to="lolin-d1-mini:VBUS"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 4. SHT30
SHT30_BUILD = build_text(
    "LOLIN D1 mini SHT30 shield (temperature and humidity, I2C). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The SHT30-DIS, the pull-ups,\n"
    "the address jumper and the 4-pin I2C connector are boxes placed by eye.",
    "sht30", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("SCL", *mini_pad("R", 2)), ("SDA", *mini_pad("R", 3)), ("3V3", *mini_pad("L", 7)), ("GND", *mini_pad("R", 6))],
    [bx("sht30", 4.5, 4.5, 1.5, 0.0, -1.0, IC, 0.1, "SHT30", "sensor"),
     bx("pullups", 3.0, 6.0, 0.6, -5.0, 3.0, STEEL, 0.1, None, "pullups"),
     bx("addr_jumper", 2.0, 2.0, 1.0, 5.0, 3.0, STEEL, 0.1, None, "addr_jumper"),
     bx("i2c_port", 6.0, 4.0, 3.0, 0.0, 11.0, WHITE, 0.2, None, "i2c_port")])
SHT30_DATA = dict(
    name="LOLIN SHT30 shield (D1 mini)", category="module",
    summary="A D1 mini shield with an SHT30 temperature and humidity sensor on I2C (D1 = SCL, D2 = SDA). It has a 4-pin I2C connector for other LOLIN modules.",
    interfaces=["I2C"],
    specs=[["Sensor", "SHT30-DIS, I2C (page: typical accuracy +-3 %RH and +-0.3 C)"],
           ["I2C address", "0x44 with ADDR tied to GND (SJ1 closed); 0x45 with ADDR tied to VDD (SHT30 datasheet, table 7)"],
           ["Supply", "+3V3 from the D1 mini; SHT30 VDD 2.4 V to 5.5 V (SHT30 datasheet)"],
           ["Pins", "SCL = D1 (GPIO5), SDA = D2 (GPIO4) (page)"]],
    pins=i2c_pins("The SHT30 needs SJ1 closed for the 0x44 address used by the sketch.") + [
        pin("3V3", "3V3", "power",
            "+3V3 from the D1 mini (header pin 8 on the schematic). The SHT30 datasheet gives VDD as 2.4 V to 5.5 V; the shield is fed 3.3 V.",
            accepts=[2.4, 5.5]),
        gnd("GND"),
    ],
    parts=[part("sensor", "SHT30-DIS sensor (U1)", "The temperature and humidity sensor, on I2C. Its ADDR pin sets the address (SHT30 datasheet)."),
           part("pullups", "Pull-up resistors R1 to R4", "4.7 kOhm pull-ups on SCL and SDA to +3V3, and on the ADDR and NRST lines (schematic)."),
           part("addr_jumper", "Address jumper SJ1", "Closed: ADDR to GND, address 0x44. Open: ADDR pulled high through R3, address 0x45 (schematic and datasheet)."),
           part("i2c_port", "I2C connector P2", "A 4-pin SH1.0 connector (GND, SDA, SCL, +3V3) for other I2C modules (schematic).")],
    gotchas=["Close jumper SJ1 for the 0x44 address the sketch uses. With SJ1 open, change the sketch to 0x45.",
             "The sketch does not check the CRC bytes. Add the CRC check from the datasheet before you trust a single reading.",
             "The sketch waits 20 ms after the measurement command. The datasheet gives 12.5 ms typical for high repeatability (table 4).",
             "JP1 exposes NRST and ALERT on a 2-pin header (schematic). This model does not wire them."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (SCL on D1, SDA on D2, 3V3, GND) sit on the D1 mini pads. The sensor, pull-ups, jumper and connector are boxes placed by eye. "
                "Pin functions and the I2C address are from the schematic and the SHT30 datasheet, not from a dimension drawing.",
    sources=src("sht30.html", "features (I2C, two addresses, +-3 %RH, +-0.3 C), pin table (D1 = SCL, D2 = SDA)",
                "sch_sht30_v2.1.0.pdf", "header pins, the 4.7 kOhm pull-ups, the ADDR jumper and its connection to GND, the 4-pin connector",
                extra=[S("SHT30-DIS datasheet (Sensirion, PDF)", FILES + "sht30-dis_datasheet.pdf",
                         "I2C addresses 0x44 and 0x45 (table 7), the single shot command 0x2400 (table 8), the conversion formulas, the VDD range 2.4 V to 5.5 V, the 12.5 ms high repeatability time")]),
    code=dict(title="Read temperature and humidity", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="SCL", to="lolin-d1-mini:5"), dict(pin="SDA", to="lolin-d1-mini:4"),
            dict(pin="3V3", to="lolin-d1-mini:3V3"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 5. HP303B
HP303B_BUILD = build_text(
    "LOLIN D1 mini HP303B shield (barometric pressure and temperature, I2C). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The HP303B, the pull-ups,\n"
    "the SDO jumper and the 4-pin I2C connector are boxes placed by eye.",
    "hp303b", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("SCL", *mini_pad("R", 2)), ("SDA", *mini_pad("R", 3)), ("3V3", *mini_pad("L", 7)), ("GND", *mini_pad("R", 6))],
    [bx("hp303b", 3.6, 3.8, 1.2, 0.0, -1.0, IC, 0.1, "HP303B", "sensor"),
     bx("pullups", 3.0, 6.0, 0.6, -5.0, 3.0, STEEL, 0.1, None, "pullups"),
     bx("sdo_jumper", 2.0, 2.0, 1.0, 5.0, 3.0, STEEL, 0.1, None, "sdo_jumper"),
     bx("i2c_port", 6.0, 4.0, 3.0, 0.0, 11.0, WHITE, 0.2, None, "i2c_port")])
HP303B_DATA = dict(
    name="LOLIN HP303B shield (D1 mini)", category="module",
    summary="A D1 mini shield with an HP303B barometric pressure and temperature sensor on I2C. It has a 4-pin I2C connector for other LOLIN modules.",
    interfaces=["I2C"],
    specs=[["Sensor", "HP303B (page: pressure 300 to 1200 hPa, temperature -40 to 85 C)"],
           ["I2C address", "0x77 by default; 0x76 when SDO is tied to GND (page, schematic and HP303B datasheet)"],
           ["Supply", "HP303B datasheet: VDD 1.7 V to 3.6 V; the shield is fed +3V3"],
           ["Pins", "SCL = D1 (GPIO5), SDA = D2 (GPIO4) (page)"]],
    pins=i2c_pins("The HP303B is at 0x77 with SJ1 open and at 0x76 with SJ1 closed (schematic).") + [
        pin("3V3", "3V3", "power",
            "+3V3 from the D1 mini (header pin 8 on the schematic). The HP303B datasheet gives VDD as 1.7 V to 3.6 V; the shield is fed 3.3 V.",
            accepts=[1.7, 3.6]),
        gnd("GND"),
    ],
    parts=[part("sensor", "HP303B sensor (U1)", "The pressure and temperature sensor, on I2C. Its SDO pin sets the address (HP303B datasheet)."),
           part("pullups", "Pull-up resistors R1 and R2", "4.7 kOhm pull-ups on SDA and SCL to +3V3 (schematic)."),
           part("sdo_jumper", "SDO jumper SJ1", "Open: SDO high, address 0x77. Closed: SDO to GND, address 0x76 (schematic)."),
           part("i2c_port", "I2C connector P2", "A 4-pin SH1.0 connector (GND, SDA, SCL, +3V3) for other I2C modules (schematic).")],
    gotchas=["The sketch reads only the ID register (0x0D). Pressure and temperature need the calibration coefficients in registers 0x10 to 0x21 (HP303B datasheet), which this sketch does not read.",
             "The reset value of the ID register is 0x10 (datasheet). Any other value means a different chip or a bad read.",
             "Close SJ1 for 0x76. The sketch tries both addresses, so you do not need to change it.",
             "The page gives 300 to 1200 hPa for pressure and -40 to 85 C for temperature."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (SCL on D1, SDA on D2, 3V3, GND) sit on the D1 mini pads. The sensor, pull-ups, jumper and connector are boxes placed by eye.",
    sources=src("barometric_pressure.html", "features (I2C, addresses 0x77 and 0x76, pressure and temperature ranges), pin table (D1 = SCL, D2 = SDA)",
                "sch_hp303b_v1.0.0.pdf", "header pins, the 4.7 kOhm pull-ups, the SDO jumper with its default and GND addresses, the 4-pin connector",
                extra=[S("HP303B datasheet (PDF)", FILES + "hp303b_datasheet.pdf",
                         "VDD 1.7 V to 3.6 V, the SDO address rule (0x77 or 0x76), the product ID register 0x0D with reset value 0x10")]),
    code=dict(title="Find the HP303B and read its ID", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="SCL", to="lolin-d1-mini:5"), dict(pin="SDA", to="lolin-d1-mini:4"),
            dict(pin="3V3", to="lolin-d1-mini:3V3"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 6. BH1750
BH1750_BUILD = build_text(
    "LOLIN D1 mini BH1750 shield (ambient light, I2C). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield; the LOLIN drawing is a JPG and\n"
    "was not used for the outline). The BH1750FVI, pull-ups, ADR jumper and 4-pin connector are boxes placed by eye.",
    "bh1750", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("SCL", *mini_pad("R", 2)), ("SDA", *mini_pad("R", 3)), ("3V3", *mini_pad("L", 7)), ("GND", *mini_pad("R", 6))],
    [bx("bh1750", 3.0, 3.0, 1.0, 0.0, -1.0, IC, 0.1, "BH1750", "sensor"),
     bx("pullups", 3.0, 6.0, 0.6, -5.0, 3.0, STEEL, 0.1, None, "pullups"),
     bx("adr_jumper", 2.0, 2.0, 1.0, 5.0, 3.0, STEEL, 0.1, None, "adr_jumper"),
     bx("i2c_port", 6.0, 4.0, 3.0, 0.0, 11.0, WHITE, 0.2, None, "i2c_port")])
BH1750_DATA = dict(
    name="LOLIN BH1750 shield (D1 mini)", category="module",
    summary="A D1 mini shield with a BH1750FVI ambient light sensor on I2C (1 to 65535 lx). It has a 4-pin I2C connector for other LOLIN modules.",
    interfaces=["I2C"],
    specs=[["Sensor", "BH1750FVI, 1 to 65535 lx, 16-bit output (page)"],
           ["I2C address", "0x23 with ADR low (J2 open); 0x5C with ADR tied to 3V3 (J2 closed) (BH1750FVI datasheet)"],
           ["Supply", "VCC 2.4 V to 3.6 V (BH1750FVI datasheet); the shield is fed +3V3"],
           ["Pins", "SCL = D1 (GPIO5), SDA = D2 (GPIO4) (page)"]],
    pins=i2c_pins("The BH1750 uses the 0x23 address the sketch sets (ADR low, jumper J2 open).") + [
        pin("3V3", "3V3", "power",
            "+3V3 from the D1 mini (header pin 8 on the schematic). The BH1750FVI datasheet gives VCC as 2.4 V to 3.6 V.",
            accepts=[2.4, 3.6]),
        gnd("GND"),
    ],
    parts=[part("sensor", "BH1750FVI sensor (U1)", "The ambient light sensor, on I2C (BH1750FVI datasheet)."),
           part("pullups", "Pull-up resistors R2 and R3", "4.7 kOhm pull-ups on SDA and SCL to +3V3 (schematic)."),
           part("adr_jumper", "ADR jumper J2", "Open: ADR pulled low through R4, address 0x23. Closed: ADR to +3V3, address 0x5C (schematic and datasheet)."),
           part("i2c_port", "I2C connector P2", "A 4-pin SH1.0 connector (GND, SDA, SCL, +3V3) for other I2C modules (schematic).")],
    gotchas=["Measurement time: the datasheet gives 120 ms typical for continuous high-resolution mode. The sketch waits 180 ms per reading.",
             "The sketch divides the raw count by 1.2 to get lux, the datasheet's conversion for the default measurement time register.",
             "Close J2 for the 0x5C address. Then change BH1750_ADDR in the sketch.",
             "The datasheet lists an adjustment for an optical window (its feature 11). A cover over the sensor changes the reading."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (the LOLIN outline drawing is a JPG and was not measured). "
                "The header pins used (SCL on D1, SDA on D2, 3V3, GND) sit on the D1 mini pads. The sensor, pull-ups, jumper and connector are boxes placed by eye.",
    sources=src("ambient_light.html", "features (I2C, two addresses, 1 to 65535 lx), pin table (D1 = SCL, D2 = SDA), documents list (dimension JPG)",
                "sch_bh1750_v1.0.0.pdf", "header pins, the ADR jumper J2 to +3V3 and the 4.7 kOhm pull-up resistors, the 4-pin connector",
                extra=[S("BH1750FVI datasheet (ROHM, PDF)", FILES + "bh1750fvi-tr.pdf",
                         "VCC 2.4 V to 3.6 V, opcodes 0x01 (power on) and 0x10 (continuous high resolution), addresses 0x23 and 0x5C, the 1/1.2 lx per count conversion, the 120 ms typical measurement time"),
                       S("LOLIN BH1750 shield dimension drawing (JPG)", FILES + "dim_bh1750_v1.0.0.jpg",
                         "listed for the shield; not used for the outline in this model")]),
    code=dict(title="Read the ambient light level", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="SCL", to="lolin-d1-mini:5"), dict(pin="SDA", to="lolin-d1-mini:4"),
            dict(pin="3V3", to="lolin-d1-mini:3V3"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 7. PIR
PIR_BUILD = build_text(
    "LOLIN D1 mini PIR shield (AS312 passive infrared sensor). Units: mm. Z up, board bottom at z=0.\n"
    "Outline (25.6 x 28.2 mm, bottom-left notch), the four mounting holes and the header pad rows come from the LOLIN\n"
    "dimension drawing. The AS312 is a box under the round window, which the drawing marks as a 13.8 mm circle. The\n"
    "jumpers are boxes placed by eye.",
    "pir", (0.55, 0.42, 0.25), PIR_OUTLINE, PIR_HOLES, 1.0, all_pir_pads(),
    [("D3", *pir_pad("R", 4)), ("3V3", *pir_pad("L", 7)), ("GND", *pir_pad("R", 6))],
    [bx("as312", 3.0, 3.0, 1.5, 0.0, 0.0, IC, 0.05, "AS312", "sensor"),
     bx("jumpers", 2.4, 6.0, 2.0, -9.0, -3.0, STEEL, 0.1, None, "jumpers"),
     bx("p2_connector", 6.0, 4.0, 3.0, 6.0, -8.0, WHITE, 0.2, None, "i2c_port")],
    extra=['kit.cyl("window", 6.9, 1.2, 0, 0, BT + 1.5, P["plastic"], 40)'])
PIR_DATA = dict(
    name="LOLIN PIR shield (D1 mini)", category="module",
    summary="A D1 mini shield with an AS312 passive infrared motion sensor. Its output goes to D3 (GPIO0) by default.",
    interfaces=["GPIO"],
    specs=[["Sensor", "AS312 passive infrared (schematic U1)"],
           ["Output pin", "D3 (GPIO0) by default; SJ1 and SJ2 offer D5, D6, D7, D8 and D0, D1, D2, D4 (schematic)"],
           ["Supply", "+3V3 from the D1 mini (schematic)"],
           ["Size", "25.6 x 28.2 mm (LOLIN dimension drawing)"]],
    pins=[
        pin("D3", "D3 (GPIO0): PIR_OUT by default", "sig_out",
            "D3 (GPIO0): the motion output of the AS312 (schematic PIR_OUT). Jumper SJ2 joins the output to this pad, and the page gives D3 as the default. "
            "Read it with digitalRead. The sources give no output high level, so this model does not state one."),
        pin("3V3", "3V3", "power",
            "+3V3 from the D1 mini (header pin 8 on the schematic). The page and schematic give 3.3 V; the sensor's own supply range is not in the sources.",
            accepts=[3.3, 3.3]),
        gnd("GND"),
    ],
    parts=[part("sensor", "AS312 sensor (U1)", "The passive infrared sensor. Its output is PIR_OUT on the schematic."),
           part("jumpers", "Output jumpers SJ1 and SJ2", "Solder jumpers that route PIR_OUT to one header pad. Default: D3 (page, schematic)."),
           part("i2c_port", "Connector P2 (SH1.0-4)", "A 4-pin connector (GND, PIR_OUT, 3, +3V3) for the sensor's own lead (schematic).")],
    gotchas=["Bridge only one pad on each of SJ1 and SJ2. Two bridged pads connect two D1 mini pins to the same output.",
             "The page gives no timing for the output. The sketch reports every change, so it may flicker; add a hold time if you need one.",
             "The shield is fed from +3V3. Do not feed it 5 V from the D1 mini's 5 V pad.",
             "D3 is GPIO0 on the D1 mini pinout drawing. The shield's default output is on that pin."],
    model_notes="Outline (25.6 x 28.2 mm with the bottom-left notch), the four 2 mm mounting holes and the header pad rows come from the LOLIN dimension drawing (JPG). "
                "The header pads drawn are the D1 mini positions shown on that drawing. The AS312 is a box under the 13.8 mm round window; the window is a cylinder "
                "placed from the drawing. Jumpers and the connector are boxes placed by eye.",
    sources=src("pir.html", "features (default D3 = GPIO0), pin table (D3 = PIR)",
                "sch_pir_v1.0.0.pdf", "the AS312 output net PIR_OUT, the jumper pads SJ1 and SJ2, the 3V3 and GND header pins, the 4-pin connector",
                extra=[S("LOLIN PIR shield dimension drawing (JPG)", FILES + "dim_pir_v1.0.0.jpg",
                         "25.6 x 28.2 mm outline, notch, 12.0 mm and 24.0 mm hole spacing, 2 mm holes, header pad rows and columns, 13.8 mm window")]),
    code=dict(title="Report PIR motion", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="D3", to="lolin-d1-mini:0"), dict(pin="3V3", to="lolin-d1-mini:3V3"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 8. IR controller
IR_BUILD = build_text(
    "LOLIN D1 mini IR controller shield (four 940 nm IR LEDs, one 38 kHz receiver). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The IR LEDs, the BSS138 driver,\n"
    "the IRM-H638T receiver and the jumpers are boxes placed by eye.",
    "ir", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("D3", *mini_pad("R", 4)), ("D4", *mini_pad("R", 5)), ("3V3", *mini_pad("L", 7)), ("GND", *mini_pad("R", 6))],
    [bx("ir_leds", 12.0, 3.0, 2.5, 0.0, 9.0, PLASTIC, 0.3, None, "leds"),
     bx("bss138", 3.0, 3.0, 1.0, 0.0, -1.0, IC, 0.05, None, "driver"),
     bx("irm_h638t", 5.0, 5.0, 2.5, -5.0, -7.5, IC, 0.1, "IRM", "receiver"),
     bx("jumpers", 4.0, 12.0, 2.0, 6.0, -8.0, STEEL, 0.1, None, "jumpers")])
IR_DATA = dict(
    name="LOLIN IR controller shield (D1 mini)", category="module",
    summary="A D1 mini shield with four 940 nm IR LEDs for sending and a 38 kHz IR receiver. Send is on D3 (GPIO0), receive on D4 (GPIO2) by default.",
    interfaces=["GPIO", "Infrared"],
    specs=[["IR LEDs", "4 x IR12-21C, 940 nm, through 51 Ohm resistors (page and schematic)"],
           ["Receiver", "IRM-H638T, 38 kHz (page: IR receiver 38 kHz)"],
           ["Default pins", "Send D3 (GPIO0), receive D4 (GPIO2) (page)"],
           ["Supply", "+3V3 from the D1 mini (schematic)"]],
    pins=[
        pin("D3", "D3 (GPIO0): IR send by default", "sig_in",
            "D3 (GPIO0): IR send. It drives the gate of the BSS138 switch (schematic IR_SEND), which lights the four IR LEDs on +3V3 through 51 Ohm resistors. "
            "The page gives D3 as the default send pin; jumpers SJ1 to SJ6 select other pads."),
        pin("D4", "D4 (GPIO2): IR receive by default", "sig_out",
            "D4 (GPIO2): IR receive. It takes the data output of the IRM-H638T receiver (schematic IR_RECV). The page gives D4 as the default receive pin; jumpers SJ7 and SJ8 select other pads. "
            "The sources give no output high level for the receiver, so this model does not state one."),
        pin("3V3", "3V3", "power",
            "+3V3 from the D1 mini (header pin 8 on the schematic). It powers the IR LEDs and the receiver. The sources give no supply range for the receiver; the shield is designed for 3.3 V.",
            accepts=[3.3, 3.3]),
        gnd("GND"),
    ],
    parts=[part("leds", "IR LEDs IR1 to IR4", "Four IR12-21C 940 nm emitters, each with a 51 Ohm resistor (schematic)."),
           part("driver", "Driver Q1 (BSS138)", "The switch that lets current flow through the IR LEDs when IR_SEND is HIGH (schematic)."),
           part("receiver", "IR receiver U1 (IRM-H638T)", "Demodulating 38 kHz receiver with a DATA output (schematic)."),
           part("jumpers", "Pad jumpers SJ1 to SJ8", "Solder jumpers that choose the header pads for IR_SEND and IR_RECV (schematic).")],
    gotchas=["The sketch needs the IRremoteESP8266 library from the Arduino Library Manager.",
             "Do not use the 5 V pad here: the IR LEDs and receiver are on +3V3 (schematic).",
             "The send and receive pads move with the jumpers. If you change SJ1 to SJ8, change the pin numbers in the sketch too.",
             "The sketch sends and receives in the same loop. The sources do not say how the receiver behaves with the LEDs next to it, so test it."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (D3, D4, 3V3, GND) sit on the D1 mini pads. The LEDs, driver, receiver and jumpers are boxes placed by eye.",
    sources=src("ir.html", "features (four 940 nm LEDs, 38 kHz receiver, default D3 send and D4 receive), pin table, documents (IR12-21C and IRM-H638T datasheets)",
                "sch_ir_v1.0.0.pdf", "header pins D3, D4, 3V3, GND; the BSS138 gate on IR_SEND; the four 51 Ohm LED branches; the IRM-H638T DATA on IR_RECV; the default jumper pads"),
    code=dict(title="Send and receive IR codes", fqbn=ESP8266_FQBN, libraries=["IRremoteESP8266"]),
    wiring=[dict(pin="D3", to="lolin-d1-mini:0"), dict(pin="D4", to="lolin-d1-mini:2"),
            dict(pin="3V3", to="lolin-d1-mini:3V3"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 9. Battery
BATTERY_BUILD = build_text(
    "LOLIN D1 mini Battery shield (LiPo charger and 5 V boost). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The TP5400, the inductor,\n"
    "the battery connector, the micro-USB port, the LEDs and the A0 jumper are boxes placed by eye.",
    "battery", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("BAT", -5.0, -14.0), ("5V", *mini_pad("R", 7)), ("GND", *mini_pad("R", 6)), ("A0", *mini_pad("L", 1))],
    [bx("tp5400", 5.5, 5.5, 1.2, 0.0, 2.0, IC, 0.1, "TP5400", "charger"),
     bx("inductor", 4.0, 4.0, 3.0, 6.0, 5.0, STEEL, 0.2, None, "inductor"),
     bx("battery_port", 5.0, 4.0, 3.0, -5.0, -14.0, WHITE, 0.2, None, "battery_port"),
     bx("usb_micro", 7.5, 6.0, 3.0, 0.0, 13.0, STEEL, 0.5, None, "usb"),
     bx("leds", 5.0, 2.0, 1.5, -6.0, 9.0, RED, 0.1, None, "leds"),
     bx("a0_jumper", 2.0, 2.0, 1.0, -6.0, -1.0, STEEL, 0.1, None, "a0_jumper")])
BATTERY_DATA = dict(
    name="LOLIN Battery shield (D1 mini)", category="module",
    summary="A D1 mini shield that charges one LiPo cell over micro-USB (TP5400) and boosts it to 5 V for the board. The cell voltage can be read on A0 through a divider.",
    interfaces=["USB", "Power", "ADC"],
    specs=[["Battery", "Lithium cell, 3.3 V to 4.2 V (page); PH-2.0 mm connector"],
           ["Charging", "Charger input max 10 V, recommended 5 V; charge current max 1 A, set by J1 to 0.5 A or 1 A (page)"],
           ["Boost output", "5 V, max 1 A (page)"],
           ["Battery to A0", "Through 130 kOhm (schematic R6) when J2 is closed; page says J2 connects the battery to A0"]],
    pins=[
        pin("BAT", "BAT (PH-2.0 connector)", "power",
            "BAT: the lithium cell on the PH-2.0 mm connector (page: Port 1). The page gives 3.3 V to 4.2 V for the cell. The cell feeds the TP5400 charger and boost.",
            accepts=[3.3, 4.2]),
        pin("5V", "5V", "power",
            "+5V output of the boost converter (page: max 1 A). It reaches the D1 mini's 5 V pad on the header (schematic, header pin 9). "
            "Not wired in this model, because the D1 mini's own 5 V pad is also a supply.", volts=5.0),
        gnd("GND"),
        pin("A0", "A0", "analog",
            "A0: the battery voltage through a 130 kOhm resistor when jumper J2 is closed (schematic R6, J2). The divider ratio with the D1 mini's own A0 circuit is not in the sources.",
            ),
    ],
    parts=[part("charger", "TP5400 charger and boost (U1)", "Charges the cell from micro-USB and boosts it to 5 V (schematic)."),
           part("inductor", "Inductor L1 (10 uH)", "The boost converter's inductor (schematic)."),
           part("battery_port", "Battery connector (PH-2.0)", "Two-pin connector for the LiPo cell (schematic P2, page: Port 1)."),
           part("usb", "Micro-USB port (P3)", "Charging input, normally 5 V (page, schematic USB-MICRO_5P)."),
           part("leds", "Charge LEDs", "Red lights while charging; green lights when charging is complete (page)."),
           part("a0_jumper", "A0 jumper J2", "Closed: the battery voltage reaches A0 through R6 (schematic).")],
    gotchas=["Charging needs the micro-USB input. The page recommends 5 V and gives 10 V as the maximum.",
             "The charge current is 0.5 A or 1 A, set by J1 (page). Check the cell's rating before you choose 1 A.",
             "Close J2 to read the battery on A0. With J2 open, A0 sees no battery voltage.",
             "The D1 mini's A0 takes at most 3.2 V (product page, see lolin-d1-mini), and the battery can reach 4.2 V on this path. The ratio with the D1 mini's own A0 circuit is not in the sources, so check it before you read volts."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (A0, 5V, GND) sit on the D1 mini pads. The charger, inductor, connectors, LEDs and jumper are boxes placed by eye. "
                "The battery connector pad and the micro-USB connector are at approximate positions.",
    sources=src("battery.html", "features (charge voltage and current, cell voltage 3.3 to 4.2 V, 5 V boost at 1 A), pin table, port list",
                "sch_battery_v1.3.0.pdf", "the TP5400 charger and boost, the inductor and diode, the 130 kOhm A0 path and the J2 jumper, the 5V header pin"),
    code=dict(title="Print the battery voltage on A0 (raw)", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="A0", to="lolin-d1-mini:A0", via="130 kOhm"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 10. DC Power
DC_BUILD = build_text(
    "LOLIN D1 mini DC Power shield (7 V to 24 V input, MP2359 buck to 5 V). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The MP2359, the inductor,\n"
    "the input terminal and the diode are boxes placed by eye.",
    "dc", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("VIN", -2.5, -15.8), ("GND_J3", 2.5, -15.8), ("5V", *mini_pad("R", 7)), ("GND", *mini_pad("R", 6))],
    [bx("mp2359", 5.0, 5.0, 1.2, 0.0, 0.0, IC, 0.1, "MP2359", "regulator"),
     bx("inductor", 5.5, 5.5, 3.0, 6.0, 5.0, STEEL, 0.2, None, "inductor"),
     bx("input_terminal", 8.0, 4.0, 6.0, 0.0, -13.5, GREEN, 0.2, None, "input_terminal"),
     bx("schottky", 2.0, 2.0, 1.0, -6.0, 6.0, STEEL, 0.05, None, "diode")])
DC_DATA = dict(
    name="LOLIN DC Power shield (D1 mini)", category="module",
    summary="A D1 mini shield that takes 7 V to 24 V DC and makes 5 V with an MP2359 buck converter for the D1 mini. It has no signal lines apart from power.",
    interfaces=["Power"],
    specs=[["Input", "7 V to 24 V DC, max 1 A (page)"],
           ["Output", "+5V to the header (schematic, MP2359 buck converter)"],
           ["Connectors", "J3 input terminal (VIN, GND); P2 2-pin KF350 (schematic)"]],
    pins=[
        pin("VIN", "VIN (terminal J3)", "power",
            "VIN: DC input from the terminal J3 (schematic). The page gives 7 V to 24 V, 1 A max.", accepts=[7.0, 24.0]),
        pin("GND_J3", "GND (terminal J3)", "gnd",
            "Ground of the input terminal J3 (schematic). It is the same ground as the header GND."),
        pin("5V", "5V", "power",
            "+5V output of the MP2359 (schematic: header pin 9). It is the D1 mini's 5 V pad. Not wired in this model, because the D1 mini's own 5 V pad is also a supply.", volts=5.0),
        gnd("GND"),
    ],
    parts=[part("regulator", "MP2359 buck converter (U2)", "Steps the DC input down to 5 V (schematic)."),
           part("inductor", "Inductor L1 (4.7 uH)", "The buck converter's inductor (schematic)."),
           part("input_terminal", "Input terminal J3", "The DC input terminal: GND and VIN (schematic)."),
           part("diode", "Schottky diode D2 (SS24)", "The catch diode of the buck converter (schematic)."),
           ],
    gotchas=["Do not connect USB and this shield's 5 V at the same time. Both would feed the same 5 V pad on the header (schematic, header pin 9).",
             "Keep the input within 7 V to 24 V (page). The page gives no behaviour outside that range.",
             "The shield has no regulator for 3.3 V. The D1 mini's own regulator still makes 3.3 V from the 5 V pad.",
             "The sketch blinks the D1 mini's own LED (GPIO2). It only proves the board is running."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (5V, GND) sit on the D1 mini pads; the input terminal pins sit at approximate positions. The regulator, inductor, terminal and diode are boxes placed by eye.",
    sources=src("dc_power.html", "features (input 7 V to 24 V, max 1 A)",
                "sch_dc_v1.1.0.pdf", "the MP2359 buck converter, the input terminal J3, the diode and inductor, the 5V and GND header pins"),
    code=dict(title="Blink the LED to show DC power", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 11. OLED 0.66
OLED_BUILD = build_text(
    "LOLIN D1 mini OLED 0.66 shield (64 x 48 SSD1306 OLED with two I2C buttons). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The OLED panel, the button\n"
    "controller, the buttons, the address jumper and the I2C connector are boxes placed by eye.",
    "oled", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("RST", *mini_pad("L", 0)), ("SCL", *mini_pad("R", 2)), ("SDA", *mini_pad("R", 3)),
     ("3V3", *mini_pad("L", 7)), ("GND", *mini_pad("R", 6))],
    [bx("oled_panel", 14.0, 8.0, 2.0, 0.0, 3.0, PLASTIC, 0.3, None, "display"),
     bx("button_mcu", 5.0, 5.0, 1.2, 0.0, -6.0, IC, 0.1, "U2", "controller"),
     bx("key_1", 3.0, 3.0, 2.0, -5.5, -13.0, STEEL, 0.2, None, "key_1"),
     bx("key_2", 3.0, 3.0, 2.0, 5.5, -13.0, STEEL, 0.2, None, "key_2"),
     bx("addr_jumper", 2.0, 2.0, 1.0, 6.0, 0.0, STEEL, 0.1, None, "address_jumper"),
     bx("i2c_port", 6.0, 4.0, 3.0, -6.0, -1.0, WHITE, 0.2, None, "i2c_port")])
OLED_DATA = dict(
    name="LOLIN OLED 0.66 shield (D1 mini)", category="module",
    summary="A D1 mini shield with a 0.66 inch 64 x 48 SSD1306 OLED and two buttons that a small controller reads over I2C.",
    interfaces=["I2C", "Display"],
    specs=[["Display", "0.66 inch, 64 x 48 pixels, SSD1306 (page)"],
           ["Display address", "0x3C with DC# closed (short); 0x3D when open (schematic table)"],
           ["Buttons", "2 x I2C button, default address 0x31 (page)"],
           ["Supply", "3.3 V (page: operating voltage 3.3 V)"]],
    pins=i2c_pins("The display answers at 0x3C with the DC# jumper closed, and at 0x3D with it open (schematic).") + [
        pin("RST", "RST", "ctl",
            "RST: the D1 mini's reset line. Jumper SJ0 joins it to the OLED reset (schematic RES#). Not wired in this model; SJ0 decides whether the D1 mini resets the display."),
        pin("3V3", "3V3", "power",
            "+3V3 from the D1 mini (header pin 8 on the schematic). The page gives 3.3 V as the operating voltage.", accepts=[3.3, 3.3]),
        gnd("GND"),
    ],
    parts=[part("display", "OLED panel 64 x 48", "The SSD1306 display on I2C (page, schematic)."),
           part("controller", "Button controller (U2)", "A small microcontroller that reads KEY1 and KEY2 and answers on I2C. The chip name is not printed on the schematic."),
           part("key_1", "Button KEY1", "A push button read by the controller, not by a D1 mini pin (schematic)."),
           part("key_2", "Button KEY2", "A push button read by the controller, not by a D1 mini pin (schematic)."),
           part("address_jumper", "Address jumper DC#", "Closed: display at 0x3C. Open: display at 0x3D (schematic table)."),
           part("i2c_port", "I2C connector P2", "A 4-pin SH1.0 connector (GND, SDA, SCL, +3V3) for other I2C modules (schematic).")],
    gotchas=["KEY1 and KEY2 are not on the D1 mini header. The controller reads them and reports over I2C at the page's default address 0x31.",
             "Close the DC# jumper for 0x3C. The sketch scans the bus, so it shows whichever address is in use.",
             "The shield's SJ0 jumper decides whether the D1 mini's RST pin resets the display too. Leave it open unless you need that.",
             "The UART and JTAG headers (JP1 and JP5 on the schematic) are not modelled."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (RST, SCL on D1, SDA on D2, 3V3, GND) sit on the D1 mini pads. The panel, controller, buttons and jumpers are boxes placed by eye.",
    sources=src("oled_0_66.html", "features (64 x 48 SSD1306, 3.3 V, 2 x I2C button, default button address 0x31), pin table (D1 = SCL, D2 = SDA)",
                "sch_oled_v2.1.0.pdf", "the SSD1306 panel connections, the DC# address table, the RES# jumper SJ0, the button controller and its key nets, the 4-pin connector"),
    code=dict(title="Scan the I2C bus for the OLED", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="SCL", to="lolin-d1-mini:5"), dict(pin="SDA", to="lolin-d1-mini:4"),
            dict(pin="3V3", to="lolin-d1-mini:3V3"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ================================================================== 12. Micro SD
SD_BUILD = build_text(
    "LOLIN D1 mini Micro SD shield (microSD card slot, SPI mode). Units: mm. Z up, board bottom at z=0.\n"
    "Outline, holes and header pads are the D1 mini layout (approximate for this shield). The card slot, the decoupling\n"
    "capacitor and the chip-select jumpers are boxes placed by eye.",
    "sd", (0.55, 0.42, 0.25), MINI_OUTLINE, MINI_HOLES, 1.0, all_mini_pads(),
    [("D5", *mini_pad("L", 3)), ("D6", *mini_pad("L", 4)), ("D7", *mini_pad("L", 5)), ("D3", *mini_pad("R", 4)),
     ("3V3", *mini_pad("L", 7)), ("GND", *mini_pad("R", 6))],
    [bx("card_slot", 13.0, 12.0, 2.0, 0.0, 3.0, STEEL, 0.3, None, "card_slot"),
     bx("cs_jumper", 6.0, 6.0, 1.0, 5.0, -9.0, STEEL, 0.1, None, "cs_jumper")])
SD_DATA = dict(
    name="LOLIN Micro SD shield (D1 mini)", category="module",
    summary="A D1 mini shield with a microSD card slot wired for SPI: SCK D5, MISO D6, MOSI D7, and chip select on D3 (GPIO0) by default.",
    interfaces=["SPI", "Storage"],
    specs=[["Interface", "SPI mode: SCK D5 (GPIO14), MISO D6 (GPIO12), MOSI D7 (GPIO13) (page and schematic)"],
           ["Chip select", "GPIO0 (D3) by default; jumpers SJ1 and SJ2 offer IO2, IO5, IO4, IO0, IO16 and IO15 (schematic)"],
           ["Supply", "+3V3 from the D1 mini (schematic)"]],
    pins=[
        pin("D5", "D5 (GPIO14): SCK", "sig_in",
            "D5 (GPIO14): SPI clock to the card (schematic TF_SCK net, header label IO14/SCK). Fixed on this shield."),
        pin("D6", "D6 (GPIO12): MISO", "sig_out",
            "D6 (GPIO12): SPI data from the card to the D1 mini (schematic IO12/MISO). Fixed on this shield."),
        pin("D7", "D7 (GPIO13): MOSI", "sig_in",
            "D7 (GPIO13): SPI data from the D1 mini to the card (schematic IO13/MOSI). Fixed on this shield."),
        pin("D3", "D3 (GPIO0): CS by default", "sig_in",
            "D3 (GPIO0): the card's chip select (/CS) by default. Jumpers SJ1 and SJ2 can move it to another pad (schematic). "
            "The page names this pin D4 (GPIO0); the D1 mini pinout and this schematic both put GPIO0 on D3."),
        pin("3V3", "3V3", "power",
            "+3V3 from the D1 mini (header pin 8 on the schematic). The shield is fed 3.3 V.", accepts=[3.3, 3.3]),
        gnd("GND"),
    ],
    parts=[part("card_slot", "microSD card slot (P1)", "Takes a microSD card. The card is used in SPI mode (schematic: MICROSD_SPI_MODE)."),
           part("cs_jumper", "Chip-select jumpers SJ1 and SJ2", "Solder jumpers that choose which header pad drives the card's /CS (schematic).")],
    gotchas=["The page says the default CS pin is D4 (GPIO0). The D1 mini pinout and the shield schematic both put GPIO0 on D3, so this model uses D3.",
             "The SPI pins are fixed. Only the chip select can be moved, by its jumpers.",
             "The sketch uses the SD library in the ESP8266 core, so no library is needed. It writes /hello.txt on the card at each reset.",
             "The sources give no card formats or sizes; use a card you have checked in another device first."],
    model_notes="Outline, holes and header pads use the D1 mini layout, which is approximate for this shield (no outline drawing in the sources). "
                "The header pins used (D5, D6, D7, D3, 3V3, GND) sit on the D1 mini pads. The card slot, jumpers and capacitor are boxes placed by eye.",
    sources=src("micro_sd.html", "features (CS default), pin table (D5 = CLK, D6 = MISO, D7 = MOSI, D4 = CS as the page names it)",
                "sch_microsd_v1.2.0.pdf", "the SPI nets IO14, IO12, IO13 on header pads D5, D6, D7, the TF_CS net and the SJ1 and SJ2 jumper pads, the 3V3 and GND header pins"),
    code=dict(title="Write a file to the microSD card", fqbn=ESP8266_FQBN, libraries=[]),
    wiring=[dict(pin="D5", to="lolin-d1-mini:14"), dict(pin="D6", to="lolin-d1-mini:12"),
            dict(pin="D7", to="lolin-d1-mini:13"), dict(pin="D3", to="lolin-d1-mini:0"),
            dict(pin="3V3", to="lolin-d1-mini:3V3"), dict(pin="GND", to="lolin-d1-mini:GND")],
)

# ------------------------------------------------------------------ emit
SHIELDS = [
    ("lolin-shield-relay", RELAY_BUILD, RELAY_DATA, "relay_switch", RELAY_SKETCH),
    ("lolin-shield-buzzer", BUZZER_BUILD, BUZZER_DATA, "buzzer_beep", BUZZER_SKETCH),
    ("lolin-shield-rgb-led", RGB_BUILD, RGB_DATA, "rgb_rainbow", RGB_SKETCH),
    ("lolin-shield-sht30", SHT30_BUILD, SHT30_DATA, "sht30_read", SHT30_SKETCH),
    ("lolin-shield-hp303b", HP303B_BUILD, HP303B_DATA, "hp303b_id", HP303B_SKETCH),
    ("lolin-shield-bh1750", BH1750_BUILD, BH1750_DATA, "bh1750_read", BH1750_SKETCH),
    ("lolin-shield-pir", PIR_BUILD, PIR_DATA, "pir_motion", PIR_SKETCH),
    ("lolin-shield-ir", IR_BUILD, IR_DATA, "ir_send_recv", IR_SKETCH),
    ("lolin-shield-battery", BATTERY_BUILD, BATTERY_DATA, "battery_adc", BATTERY_SKETCH),
    ("lolin-shield-dc-power", DC_BUILD, DC_DATA, "dc_blink", DC_SKETCH),
    ("lolin-shield-oled-066", OLED_BUILD, OLED_DATA, "oled_scan", OLED_SKETCH),
    ("lolin-shield-micro-sd", SD_BUILD, SD_DATA, "sd_write", SD_SKETCH),
]

for cid, build, data, sketch_name, sketch in SHIELDS:
    emit(cid, build, data, sketch_name, sketch)
