"""Batch: M5Stack Units, round 15, group m5more (file 4 of 4).

Every spec, I2C address, Product Size and HY2.0-4P wire colour below was copied from the unit's page on
docs.m5stack.com (downloaded with curl and read as text). Where a page gives no register map the sketch only scans.
Unit RGB LED: the docs give the Product Size as 10.0 x 100.0 mm (and longer lengths) but no height; the 3 mm height
in the model is a placed-by-eye value and is said so in model_notes.
"""
from common import S, pin, part, emit as _emit


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor in the body lines gets one on top of the case."""
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 6.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)

DOCS = "https://docs.m5stack.com/en/"
UNO = "arduino-uno-r3"
UNO_FQBN = "arduino:avr:uno"


# ------------------------------------------------------------------ shared pins (Grove / HY2.0-4P)
def gnd():
    return pin("GND", "GND", "gnd", "Ground. The black wire of the Grove cable. Connect it to your board's ground.", ["black wire"])


def v5():
    return pin("5V", "5V", "power", "5 V supply in (red wire). The docs give the port's 5V.", ["red wire"], accepts=[5.0, 5.0])


def sda():
    return pin("SDA", "SDA", "io", "I2C data (yellow wire). Connect it to your board's SDA.", ["yellow wire"], drives_v=0)


def scl():
    return pin("SCL", "SCL", "sig_in", "I2C clock (white wire). Connect it to your board's SCL.", ["white wire"])


def uno_wires(sig=(("SDA", "SDA"), ("SCL", "SCL"))):
    return [{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "5V", "to": f"{UNO}:5V"}] + \
           [{"pin": a, "to": f"{UNO}:{b}"} for a, b in sig]


UNO_SCAN_TPL = """// @TITLE@
// Scans the I2C bus and prints each address that answers. Expected on this unit: @ADDR@.
// The docs page gives the address but no register map, so this sketch only scans; read the unit's
// own documentation before you write registers.
// Wiring: Grove GND to GND, red to 5V, yellow to SDA, white to SCL (Uno A4 and A5 are SDA and SCL).
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check the cable and the wires.");
  Serial.println("---");
  delay(3000);
}
"""


def uno_scan(title, addr):
    return UNO_SCAN_TPL.replace("@TITLE@", title).replace("@ADDR@", addr)


# ------------------------------------------------------------------ geometry helpers
def camera(W, D):
    return [round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34]


def unit(*, cid, name, slug, summary, specs, size, pins, extras, gotchas, code_title, sketch_name, sketch_text,
         wiring, libs=(), notes_extra="", category="sensor", interfaces=("I2C",), fqbn=UNO_FQBN):
    """A Grove unit: a case with one HY2.0-4P port drawn as a 4-pin row, plus the extra parts listed in extras.
    pins: the port's pins in the docs' colour order (black, red, yellow, white).
    extras: (id, name, text, w, d, h, x, y, material), each one a box on top of the case."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "unit/" + slug,
                 "Specifications, Product Size and the HY2.0-4P PinMap (wire colours) read from this page")
    pids = [p["id"] for p in pins]
    ext_lines = []
    ext_anchor = []
    parts = [dict(id="connector", name="Grove connector (HY2.0-4P)", text="The 4-wire cable socket for the port.")]
    for eid, ename, etext, w, d, h, x, y, m in extras:
        ext_lines.append(f'kit.box("{eid}", {w}, {d}, {h}, {x}, {y}, H, P["{m}"], 0.1)')
        ext_anchor.append(f'kit.part_anchor("{eid}", {x}, {y}, H + {h})')
        parts.append(dict(id=eid, name=ename, text=etext))
    build = f'''"""{name}. Units: mm, Z up.
Overall size {W} x {D} x {H} mm: width and length are exact from the Product Size line on the M5Stack docs page;
the height is not given there and is a placed-by-eye value.
The case is a plain box. The Grove housing, the pins and the extra parts are placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
{chr(10).join(ext_lines)}
{chr(10).join(ext_anchor)}
PINS = {pids!r}
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
'''
    notes = (f"Overall size {W} x {D} x {H} mm: the width and length are exact from the docs Product Size; "
             "the height is not on the docs page and is placed by eye. "
             "The port is HY2.0-4P (Grove); the wire colours are the docs' PinMap table. "
             "The case, the connector and the extra parts are placed by eye. " + notes_extra).strip()
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins, parts=parts, gotchas=gotchas, model_notes=notes,
                sources=[docs_src], code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch_text)


# ------------------------------------------------------------------ sketches for the non-I2C units
RGB_SKETCH = """// Unit RGB LED: a strip of SK6812 LEDs on the Grove port's yellow wire (LED Signal).
// Library: FastLED (Arduino Library Manager name "FastLED"; the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6. The white wire is not connected.
// NUM_LEDS: the docs give the strip's length but not the LED count, so set it to the LEDs on your piece.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 30

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(40);
}

void loop() {
  static uint8_t hue = 0;
  fill_rainbow(leds, NUM_LEDS, hue, 7);
  FastLED.show();
  hue++;
  delay(20);
}
"""

TUBE_SKETCH = """// Unit Tube Pressure (MCP-H10-B200KPPN): reads the analog output on A0 and converts it to kPa.
// The docs give the output as 0.1 to 3.1V and the formula P = K x Vout + B, with K = 100 and B = -110.
// Wiring: Grove black to GND, red to 5V, white (Analog Output) to A0. The yellow wire is not connected.
const float K = 100.0;
const float B = -110.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float vout = raw * 5.0 / 1023.0;      // Uno: 5 V reference
  float kpa = K * vout + B;
  Serial.print("Vout ");
  Serial.print(vout, 3);
  Serial.print(" V   pressure ");
  Serial.print(kpa, 1);
  Serial.println(" kPa");
  delay(500);
}
"""

WATER_SKETCH = """// Unit Watering: reads the capacitive soil moisture plate on A0 and prints the value.
// The docs do not say whether a higher or lower reading means wetter soil: measure dry and wet soil first.
// The pump is not switched in this sketch. The docs name the pump input PUMP_EN but not its polarity.
// Wiring: Grove black to GND, red to 5V, yellow (PUMP_EN) to D7, white (Analog Output) to A0.
const int PUMP_EN = 7;

void setup() {
  Serial.begin(9600);
  pinMode(PUMP_EN, OUTPUT);
  digitalWrite(PUMP_EN, LOW);   // pump off
}

void loop() {
  int moisture = analogRead(A0);
  Serial.print("soil reading ");
  Serial.println(moisture);
  delay(1000);
}
"""

VIB_SKETCH = """// Unit Vibrator: drives the N20 motor from the Grove yellow wire (DIN) with PWM on D9.
// The docs recommend a PWM frequency of 10KHz; analogWrite on the Uno does not give that frequency,
// so this demo uses analogWrite only to show the duty cycle at 50 %.
// Wiring: Grove black to GND, red to 5V, yellow (DIN) to D9. The white wire is not connected.
const int DIN_PIN = 9;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
}

void loop() {
  analogWrite(DIN_PIN, 128);   // about 50 % duty cycle (docs: 50%)
  delay(1000);
  analogWrite(DIN_PIN, 0);     // motor off
  delay(1000);
}
"""

NECO_SKETCH = """// Unit Neco: 35 WS2812C-2020 LEDs in a cat-ear shape, data on the Grove yellow wire (DATA), button on white (BTN).
// Library: FastLED (Arduino Library Manager name "FastLED").
// The docs recommend a brightness around 20 and say not to keep the LEDs fully lit for long periods.
// Wiring: Grove black to GND, red to 5V, yellow (DATA) to D6. The BTN wire is not read in this sketch: the docs do
// not give its logic level.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 35

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(20);
}

void loop() {
  static uint8_t hue = 0;
  fill_solid(leds, NUM_LEDS, CHSV(hue, 255, 255));
  FastLED.show();
  hue++;
  delay(40);
}
"""

WEIGHT_SKETCH = """// Unit Weight (HX711): reads 24-bit raw counts from channel A, bit by bit, with no library.
// The docs say all control signals are driven by pins, with no registers. The docs name the pins CLK and DAT:
// CLK is the clock this board drives, DAT is the data the chip sends back (the HX711's SCK and DOUT).
// The 25th clock pulse selects channel A at gain 128 (HX711 datasheet; the docs page does not list the pulse count).
// Wiring: Grove black to GND, red to 5V, yellow (CLK) to D3, white (DAT) to D4.
const int CLK_PIN = 3;
const int DAT_PIN = 4;

long readRaw() {
  while (digitalRead(DAT_PIN) == HIGH) {}      // wait until the chip has a new reading
  long value = 0;
  for (int i = 0; i < 24; i++) {
    digitalWrite(CLK_PIN, HIGH);
    delayMicroseconds(2);
    value = (value << 1) | digitalRead(DAT_PIN);
    digitalWrite(CLK_PIN, LOW);
    delayMicroseconds(2);
  }
  digitalWrite(CLK_PIN, HIGH);                 // 25th pulse: channel A, gain 128
  delayMicroseconds(2);
  digitalWrite(CLK_PIN, LOW);
  delayMicroseconds(2);
  if (value & 0x800000L) value -= 0x1000000L;  // 24-bit two's complement
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(DAT_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  Serial.print("raw ");
  Serial.println(readRaw());
  delay(500);
}
"""


# ================================================================== Units
unit(cid="m5-unit-rgb-led", name="M5Stack Unit RGB LED", slug="Unit_RGB_LED", category="output",
    summary="A programmable SK6812 RGB light strip on a Grove port: one data wire sets the colour of every LED on the strip.",
    specs=[("LED", "SK6812"), ("Power", "18W/m"),
           ("Product size", "10.0 x 100.0/10.0 x 200.0/10.0 x 500.0/10.0 x 1000.0/10.0 x 2000.0mm")],
    size=(100.0, 10.0, 3.0),
    pins=[gnd(), v5(),
          pin("LED_SIGNAL", "LED Signal", "sig_in", "The data line for the SK6812 LEDs (yellow wire, docs: LED Signal). Connect it to a digital pin.",
              ["yellow wire"]),
          pin("NC", "NC", "nc", "Not connected (white wire, docs: NC). Leave it open.", ["white wire"])],
    extras=[("strip", "SK6812 strip", "The LED strip that the docs describe as programmable, with each LED set by the data line.",
             96.0, 8.0, 1.0, 0.0, 0.0, "pcb_blue")],
    gotchas=["The docs give the power as 18W/m. A strip at full white needs a supply rated for that power; the Uno's 5 V pin is only for a short test.",
             "The docs' PinMap marks the white wire NC. Leave it open.",
             "The docs list the strip in 100, 200, 500, 1000 and 2000 mm lengths. The model is drawn as a 100 mm piece, with the height placed by eye."],
    code_title="Light the strip with FastLED", sketch_name="unit_rgb_led_fastled",
    sketch_text=RGB_SKETCH, wiring=uno_wires(sig=(("LED_SIGNAL", "D6"),)), libs=["FastLED"],
    notes_extra="The strip is a flat box; the LED positions along it are not modelled.")

unit(cid="m5-unit-tube-pressure", name="M5Stack Unit Tube Pressure", slug="Unit_Tube_Pressure", interfaces=("Analog",),
    summary="A gas pressure unit with an MCP-H10-B200KPPN sensor: reads -100 to 200 kPa as a 0.1 to 3.1 V analog output.",
    specs=[("Sensor model", "MCP-H10-B200KPPN"), ("Measurement medium", "Gas"), ("Positive & negative range", "-100 ~ 200Kpa"),
           ("Proportional output", "0.1 ~ 3.1V"), ("Accuracy", "±1.5Kpa (0 ~ 85°C)"), ("Supply voltage", "5V"),
           ("Product size", "32.0 x 24.0 x 12.5mm")],
    size=(32.0, 24.0, 12.5),
    pins=[gnd(), v5(),
          pin("NC", "NC", "nc", "Not connected (yellow wire, docs: NC).", ["yellow wire"]),
          pin("ANALOG_OUT", "Analog Output", "analog", "The sensor's output, 0.1 to 3.1V for -100 to 200 kPa (white wire, docs: Analog Output). Connect it to an analog pin.",
              ["white wire"])],
    extras=[("sensor", "MCP-H10-B200KPPN", "The pressure sensor in its protective housing. The tube joins it to the gas being measured (docs).",
             12.0, 12.0, 7.0, -6.0, 0.0, "steel")],
    gotchas=["The docs' formula is P = K x Vout + B with K = 100 and B = -110. The docs' code sample writes B as 110 with the minus sign in the formula; the text gives B = -110, which the sketch uses.",
             "The docs give the output as 0.1 to 3.1V. The top of the range is below the Uno's 5 V reference, which is why the sketch scales by 5.0.",
             "The docs' Measurement Medium is Gas. Do not use it with liquid."],
    code_title="Convert the analog output to kPa", sketch_name="unit_tube_pressure",
    sketch_text=TUBE_SKETCH, wiring=uno_wires(sig=(("ANALOG_OUT", "A0"),)),
    notes_extra="The sensor is a box placed by eye.")

unit(cid="m5-unit-watering", name="M5Stack Unit Watering", slug="Unit_Watering", category="module", interfaces=("Analog", "GPIO"),
    summary="A soil moisture unit: a capacitive measurement plate reads the soil on an analog output, and a 5 W pump is switched by PUMP_EN.",
    specs=[("Pump power", "5W"), ("Measurement plate", "capacitive design (docs)"),
           ("Product size", "192.8 x 26.5 x 33.0mm")],
    size=(192.8, 26.5, 33.0),
    pins=[gnd(), v5(),
          pin("PUMP_EN", "PUMP_EN", "sig_in", "Pump enable from the host (yellow wire, docs: PUMP_EN). The docs do not say whether HIGH switches the pump on.",
              ["yellow wire"]),
          pin("ANALOG_OUT", "Analog Output", "analog", "The moisture reading as an analog voltage (white wire, docs: Analog Output).",
              ["white wire"])],
    extras=[("pump", "5W water pump", "The water pump (docs: Pump Power 5W).", 44.0, 22.0, 20.0, -64.0, 0.0, "plastic"),
            ("plate", "Measurement plate", "The capacitive soil measurement plate (docs: capacitive design).", 30.0, 20.0, 2.0, 58.0, 0.0, "pcb_teal")],
    gotchas=["The docs name the pump input PUMP_EN but do not say whether HIGH turns the pump on. Test it with the pump out of water first.",
             "The docs do not say which way the reading moves when the soil gets wetter. Measure dry and wet soil and note both values.",
             "The pump is rated 5W (docs). Power the pump from a supply that can give that power; do not run it from the Uno's 5 V pin."],
    code_title="Read the soil moisture on A0", sketch_name="unit_watering_read",
    sketch_text=WATER_SKETCH, wiring=uno_wires(sig=(("PUMP_EN", "D7"), ("ANALOG_OUT", "A0"))),
    notes_extra="The pump and the plate are boxes placed by eye.")

unit(cid="m5-unit-vibrator", name="M5Stack Unit Vibrator", slug="Unit_Vibrator", category="output", interfaces=("GPIO", "PWM"),
    summary="A vibration feedback unit with an N20 motor and a metal eccentric wheel, driven from a GPIO or PWM pin on the DIN wire.",
    specs=[("Motor", "N20 motor with a metal eccentric wheel"), ("Motor speed", "8800 RPM"),
           ("Recommended PWM frequency", "10KHz"), ("Power", "PWM Freq: 10KHz, Duty: 50%, 5V@424.35mA"),
           ("Product size", "32.0 x 24.0 x 8.0mm")],
    size=(32.0, 24.0, 8.0),
    pins=[gnd(), v5(),
          pin("DIN", "DIN", "sig_in", "Drive input from the host (yellow wire, docs: DIN). GPIO on/off, or PWM for the strength.",
              ["yellow wire"]),
          pin("NC", "NC", "nc", "Not connected (white wire, docs: NC).", ["white wire"])],
    extras=[("motor", "N20 motor", "The N20 motor with a metal eccentric wheel. The eccentric wheel makes the vibration (docs).",
             12.0, 12.0, 10.0, -4.0, 0.0, "steel"),
            ("mosfet", "N-channel MOSFET", "The low-side switch that drives the motor (docs: N-Channel MOSFET low-side switch driving circuit).",
             4.0, 4.0, 1.0, 10.0, 0.0, "ic")],
    gotchas=["The docs give the draw as 5V@424.35mA at 50 % duty. Do not take that from the Uno's 5 V pin for long; use a supply that can give it.",
             "The docs recommend a PWM frequency of 10KHz. The Uno's analogWrite does not run at that frequency, so the sketch is only a duty-cycle demo.",
             "The docs' Unit has a MOSFET driver stage on the unit: the DIN wire is a logic input, not a motor supply."],
    code_title="Pulse the motor on D9", sketch_name="unit_vibrator_pwm",
    sketch_text=VIB_SKETCH, wiring=uno_wires(sig=(("DIN", "D9"),)),
    notes_extra="The motor and the MOSFET are boxes placed by eye.")

unit(cid="m5-unit-dac2", name="M5Stack Unit DAC2", slug="Unit_DAC2", category="output",
    summary="A two-channel 15-bit GP8413 DAC unit on I2C: each channel outputs 0 to 5 V or 0 to 10 V, set over the bus at 0x59 by default.",
    specs=[("DAC chip", "GP8413, 15-bit"), ("Output range", "DC 0 ~ 5V or DC 0 ~ 10V per channel"),
           ("Maximum output voltage", "10V"), ("Output voltage error", "<0.2%"),
           ("Communication interface", "I2C Communication @0x58 ~ 0x5F, default @0x59"),
           ("Product size", "32.0 x 24.0 x 10.2mm")],
    size=(32.0, 24.0, 10.2),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("gp8413", "GP8413 DAC", "The 15-bit DAC with two outputs (docs: dual-channel DAC built around the GP8413).",
             6.0, 6.0, 1.2, 6.0, 0.0, "ic"),
            ("terminal", "Output terminal", "The output terminal for the two channels. The docs do not name its poles, so they are not modelled.",
             8.0, 7.0, 6.0, -9.0, 0.0, "plastic")],
    gotchas=["The docs give the default address as 0x59 within the range 0x58 ~ 0x5F. Scan first, since the address is set on the unit.",
             "The docs give each channel as 0 ~ 5V or 0 ~ 10V. Check the range the device you drive needs before you connect it.",
             "The docs give the output error as <0.2% (spec table). The docs give no register map, so the sketch only scans."],
    code_title="Scan the DAC2 I2C address", sketch_name="unit_dac2_scan",
    sketch_text=uno_scan("Scans the I2C bus for the DAC2 unit.", "0x59 (default)"),
    wiring=uno_wires(), notes_extra="The output terminal is not modelled as pins: the docs do not name its poles.")

unit(cid="m5-unit-neco", name="M5Stack Unit Neco", slug="Unit_Neco", category="output",
    summary="A cat-ear shaped RGB panel with 35 WS2812C-2020 LEDs, a tactile button and two Grove ports for chaining.",
    specs=[("LED model", "WS2812C-2020"), ("LED count", "35"), ("Current per LED", "5mA"),
           ("Brightness levels", "256 levels"), ("Connection type", "Serial cascading interface"),
           ("Product size", "47.1 x 44.6 x 10.1mm")],
    size=(47.1, 44.6, 10.1),
    pins=[gnd(), v5(),
          pin("DATA", "DATA", "sig_in", "LED data (yellow wire, docs: DATA). Connect it to a digital pin.", ["yellow wire"]),
          pin("BTN", "BTN", "input", "The tactile button (white wire, docs: BTN). The docs do not give its logic level.", ["white wire"])],
    extras=[("panel", "Cat-ear LED panel", "The panel with 35 WS2812C-2020 LEDs (docs).", 40.0, 36.0, 3.0, 0.0, 0.0, "white"),
            ("button", "Tactile button", "The button that switches the lighting effects (docs).", 5.0, 5.0, 2.0, -10.0, -10.0, "plastic")],
    gotchas=["The docs recommend a brightness around 20 and say not to keep the LEDs fully lit for long periods.",
             "The docs give 5mA per LED (spec table). With many LEDs lit at once, the panel's current adds up; a high brightness draws more.",
             "The docs do not give the button's logic level, so the example does not read it."],
    code_title="Animate the 35 LEDs with FastLED", sketch_name="unit_neco_fastled",
    sketch_text=NECO_SKETCH, wiring=uno_wires(sig=(("DATA", "D6"),)), libs=["FastLED"],
    notes_extra="The LED positions are not modelled; the panel is a flat box.")

unit(cid="m5-unit-trace", name="M5Stack Unit Trace", slug="Unit_Trace", category="sensor", interfaces=("I2C", "IR"),
    summary="An infrared line-following unit with four infrared LED and phototransistor pairs, reporting the ground colour over I2C at 0x5A.",
    specs=[("Sensing", "4 sets of infrared LEDs and phototransistors"),
           ("Working range", "less than 11mm from the reflective surface"),
           ("I2C address", "0x5A"), ("Product size", "70 x 16 x 18mm")],
    size=(70.0, 16.0, 18.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("ir_pairs", "4 IR pairs", "Four infrared LED and phototransistor pairs on the front (docs: 4 sets). They detect the ground under the unit.",
             50.0, 8.0, 3.0, 0.0, -4.0, "plastic"),
            ("mega328", "Mega328", "The controller that reads the sensors and talks I2C (docs: MEGA328 internal firmware).",
             8.0, 8.0, 1.5, -24.0, 0.0, "ic")],
    gotchas=["The docs give the working range as less than 11mm from the reflective surface. Keep the sensors closer than that.",
             "The docs give the address 0x5A. The Unit TMOS PIR in this library also uses 0x5A, so keep them on separate buses.",
             "The docs' PinMap shows the I2C pins on PORT A. The register map is not on the docs page, so the sketch only scans."],
    code_title="Scan the Trace I2C address", sketch_name="unit_trace_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Trace unit.", "0x5A"),
    wiring=uno_wires(), notes_extra="The IR pairs and the Mega328 are boxes placed by eye.")

unit(cid="m5-unit-timerpwr", name="M5Stack Unit TimerPWR", slug="Unit_TimerPWR", category="power", interfaces=("I2C", "Battery"),
    summary="A timed power unit: a lithium battery charger, a 5 V boost output on the Grove port, an OLED and an INA3221 monitor, on I2C at 0x56.",
    specs=[("MCU", "STM32G031G8U6"), ("I2C communication address", "0x56"), ("Battery power", "3.7V lithium polymer battery"),
           ("Charging current", "DC 5V@330mA"), ("Current sensor", "INA3221"),
           ("Display", "0.66-inch OLED display, 64x48 resolution, SPI communication"),
           ("Product size", "40.0 x 24.0 x 11.0mm")],
    size=(40.0, 24.0, 11.0),
    pins=[gnd(),
          pin("5V", "5V", "power", "5 V OUT on the Grove port: the boost output for external devices (docs). Do not feed it from the Uno.",
              ["red wire"], volts=5.0),
          sda(), scl()],
    extras=[("oled", "0.66-inch OLED", "The status display, 64x48 pixels, on SPI (docs).", 14.0, 10.0, 2.0, -6.0, 0.0, "plastic"),
            ("stm32", "STM32G031G8U6", "The controller that runs the real-time clock and the timed switching (docs).",
             6.0, 6.0, 1.5, 10.0, -6.0, "ic")],
    gotchas=["The docs say the Type-C port only charges the battery and cannot power the Grove port. The unit needs its lithium battery to run.",
             "The docs say the Grove 5V is a boost output (5V output for external devices). Do not connect the Uno's 5 V to it, so the example leaves it unwired.",
             "The docs give the output by battery: 1400mAh@1C 3.7V gives DC4.96V@800mA. The output depends on the battery, so check it for yours."],
    code_title="Scan the TimerPWR I2C address", sketch_name="unit_timerpwr_scan",
    sketch_text=uno_scan("Scans the I2C bus for the TimerPWR unit.", "0x56"),
    wiring=[{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "SDA", "to": f"{UNO}:SDA"}, {"pin": "SCL", "to": f"{UNO}:SCL"}],
    notes_extra="The 5V pin is modelled as the boost output, so it is not wired. The OLED and the chips are boxes placed by eye.")

unit(cid="m5-unit-weight", name="M5Stack Unit Weight", slug="Unit_Weight", category="sensor", interfaces=("GPIO",),
    summary="A weighing unit with an HX711 24-bit ADC on two wires: a load cell's signal is read with clock pulses, with no I2C.",
    specs=[("ADC chip", "HX711, 24-bit"), ("Channel and gain", "Channel A, gain 128 or 64"),
           ("Full-scale input", "±20mV (gain 128) or ±40mV (gain 64)"), ("Product size", "32.0 x 24.0 x 10.2mm")],
    size=(32.0, 24.0, 10.2),
    pins=[gnd(), v5(),
          pin("CLK", "CLK", "sig_in", "Clock from the host (yellow wire, docs: CLK). Pulse it to read the chip.", ["yellow wire"]),
          pin("DAT", "DAT", "io", "Data from the chip (white wire, docs: DAT). The chip drives it while the reading is sent.", ["white wire"])],
    extras=[("hx711", "HX711", "The 24-bit ADC that reads the load cell (docs). The docs say all its control signals are pins, not registers.",
             6.0, 6.0, 1.2, -6.0, 0.0, "ic")],
    gotchas=["The docs give channel A at gain 128 (±20mV) or gain 64 (±40mV). The sketch uses gain 128.",
             "The docs name the pins CLK and DAT and do not spell out which the host drives. CLK is the clock the host sends; DAT is the data the chip sends back (the HX711's SCK and DOUT).",
             "The 25th clock pulse that selects gain 128 comes from the HX711 datasheet, not from the docs page."],
    code_title="Read the HX711 raw counts", sketch_name="unit_weight_hx711",
    sketch_text=WEIGHT_SKETCH, wiring=uno_wires(sig=(("CLK", "D3"), ("DAT", "D4"))),
    notes_extra="The HX711 is a box placed by eye.")

# m5-unit-joystick is already on the site (batch_m5_4.py); not regenerated here.
