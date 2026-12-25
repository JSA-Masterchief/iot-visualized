"""Batch: M5Stack Units (Grove HY2.0-4P modules), round 5, group m5stack.

Every pin name, pin colour, I2C address, specification and overall size below was copied from the unit's page on
docs.m5stack.com (its PinMap table, specifications table and Product Size line), downloaded and read.
Only the overall size is exact. The case is a plain box; the Grove housing and the parts on top are placed by eye.
Grove cable colours follow the docs PinMap: black GND, red 5V; yellow and white are the two signal lines.
Datasheets and schematics linked from those pages were not downloaded, so no fact here relies on them.
"""
from common import S, pin, part, emit

DOCS = "https://docs.m5stack.com/en/unit/"
UNO = "arduino-uno-r3"


# ------------------------------------------------------------------ pins
def gnd():
    return pin("GND", "GND", "gnd", "Ground. The black wire of the Grove cable. Connect it to your board's ground.", ["black wire"])


def v5():
    return pin("5V", "5V", "power", "5 V supply in (red wire). The docs give 5 V and no other range, so supply 5 V.",
               ["red wire"], accepts=[5.0, 5.0])


def sda():
    return pin("SDA", "SDA", "io", "I2C data (yellow wire). Other I2C devices on the same bus share this line. "
               "Connect it to your board's SDA.", ["yellow wire"], drives_v=0)


def scl():
    return pin("SCL", "SCL", "sig_in", "I2C clock (white wire). Connect it to your board's SCL.", ["white wire"])


def sig_out(pid, label, text, colour, drives_v=None):
    kw = {} if drives_v is None else {"drives_v": drives_v}
    return pin(pid, label, "sig_out", text, [colour], **kw)


def sig_in(pid, label, text, colour):
    return pin(pid, label, "sig_in", text, [colour])


def analog(pid, label, text, colour):
    return pin(pid, label, "analog", text, [colour])


def nc(colour, text="Not connected in the M5 pin map. Leave it unwired."):
    return pin("NC", "NC", "nc", text, [colour])


def wires(pairs):
    """pairs: (unit pin id, Uno pin id). Power and ground are wired the same way on every unit."""
    return [{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "5V", "to": f"{UNO}:5V"}] + \
           [{"pin": a, "to": f"{UNO}:{b}"} for a, b in pairs]


I2C_WIRES = [("SDA", "SDA"), ("SCL", "SCL")]


# ------------------------------------------------------------------ sketches (placeholders filled by sk())
SCAN = """// @TITLE@
// Scans the I2C bus and prints each address that answers.
// Expected on this unit: @ADDR@.
// Wiring: SDA -> SDA and SCL -> SCL on an Uno, plus 5V and GND.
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
  if (found == 0) {
    Serial.println("Nothing found. Check 5V, GND, SDA and SCL.");
  }
  Serial.println("---");
  delay(3000);
}
"""

DIN = """// @TITLE@
// Reads the unit's digital signal and prints HIGH or LOW.
// Wiring: @WIRE@
const int SIG = @PIN@;

void setup() {
  pinMode(SIG, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SIG) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
"""

AIN = """// @TITLE@
// Reads the unit's analog output and prints the raw value.
// On an Uno, analogRead() gives 0 to 1023 for 0 to 5 V.
// Wiring: @WIRE@
const int SIG = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(SIG));
  delay(200);
}
"""

LIGHT = """// @TITLE@
// Reads both outputs: the digital signal on D2 and the analog level on A0.
// Wiring: @WIRE@
const int DIG = 2;
const int ANA = A0;

void setup() {
  pinMode(DIG, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.print(digitalRead(DIG) == HIGH ? "digital HIGH" : "digital LOW");
  Serial.print("  analog ");
  Serial.println(analogRead(ANA));
  delay(300);
}
"""

DOUT = """// @TITLE@
// Drives the unit's input pin: one second on, one second off.
// Wiring: @WIRE@
const int SIG = @PIN@;

void setup() {
  pinMode(SIG, OUTPUT);
}

void loop() {
  digitalWrite(SIG, HIGH);
  delay(1000);
  digitalWrite(SIG, LOW);
  delay(1000);
}
"""

DUAL = """// @TITLE@
// Reads both buttons and prints each level.
// Wiring: @WIRE@
const int RED_BTN = 2;
const int BLUE_BTN = 3;

void setup() {
  pinMode(RED_BTN, INPUT);
  pinMode(BLUE_BTN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.print("red ");
  Serial.print(digitalRead(RED_BTN) == HIGH ? "HIGH" : "LOW");
  Serial.print("  blue ");
  Serial.println(digitalRead(BLUE_BTN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
"""

RGB = """// @TITLE@
// Lights the unit's three LEDs one at a time. Library: FastLED (Library Manager name "FastLED").
// The unit uses SK6812 LEDs. This sketch uses FastLED's WS2812B driver, which uses the same one-wire
// timing; if the colours come out in the wrong order, change GRB to RGB.
// Wiring: @WIRE@
#include <FastLED.h>

#define NUM_LEDS 3
#define DATA_PIN 2
CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812B, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(40);
}

void loop() {
  for (int i = 0; i < NUM_LEDS; i++) {
    fill_solid(leds, NUM_LEDS, CRGB::Black);
    leds[i] = CRGB::Red;
    FastLED.show();
    delay(400);
  }
}
"""


def sk(tpl, title, wire_text, pin_no=None, addr=None):
    s = tpl.replace("@TITLE@", title).replace("@WIRE@", wire_text)
    if pin_no is not None:
        s = s.replace("@PIN@", str(pin_no))
    if addr is not None:
        s = s.replace("@ADDR@", addr)
    return s


# ------------------------------------------------------------------ geometry
def build(title, W, D, H, pids, tops):
    """pids: the four Grove pin ids in M5 order (black, red, yellow, white). tops: (part id, w, d, h, x, y, material)."""
    lines = []
    for pid, w, d, h, x, y, m in tops:
        lines.append(f'kit.box("{pid}", {w}, {d}, {h}, {x}, {y}, H, P["{m}"], 0.1)')
        lines.append(f'kit.part_anchor("{pid}", {x}, {y}, H + {h})')
    top_text = "\n".join(lines)
    return f'''"""{title}. Units: mm, Z up.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove connector housing and the parts on top are placed by eye: approximate.
Pin order on the connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
{top_text}
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = {list(pids)!r}
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
'''


def camera(W, D):
    m = max(W, D)
    return [round(m * 0.8 + 8, 1), round(m * 1.5, 1), 34]


def unit(*, cid, name, category, summary, interfaces, specs, size, slug, pins, tops, parts, gotchas,
         code_title, sketch_name, sketch_text, wiring_pairs, notes_extra=""):
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "Unit_" + slug,
                 "pin map (PinMap table), specifications and Product Size, all read from this page")
    notes = ("Overall size is exact, from the docs Product Size. The case is a plain box; the Grove housing and the parts "
             "on top are placed by eye and are approximate. " + notes_extra).strip()
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins, parts=parts, gotchas=gotchas, model_notes=notes,
                sources=[docs_src],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]),
                wiring=wires(wiring_pairs))
    if "FastLED" in sketch_text:
        data["code"]["libraries"] = ["FastLED"]
    emit(cid, build(name, W, D, H, [p["id"] for p in pins], tops), data, sketch_name, sketch_text)


def i2c_unit(*, cid, name, category, summary, specs, addr, size, slug, tops, parts, gotchas, code_title, sketch_name,
             notes_extra=""):
    pins = [gnd(), v5(), sda(), scl()]
    sketch_text = sk(SCAN, code_title, "SDA -> SDA, SCL -> SCL", addr=addr)
    unit(cid=cid, name=name, category=category, summary=summary, interfaces=["I2C"], specs=specs, size=size,
         slug=slug, pins=pins, tops=tops, parts=parts, gotchas=gotchas, code_title=code_title,
         sketch_name=sketch_name, sketch_text=sketch_text, wiring_pairs=I2C_WIRES, notes_extra=notes_extra)


def port_unit(*, cid, name, category, summary, specs, size, slug, yellow, white, tops, parts, gotchas,
              code_title, sketch_name, template, wire_text, wiring_pairs, pin_no=None, interfaces=("digital",),
              notes_extra=""):
    pins = [gnd(), v5(), yellow, white]
    sketch_text = sk(template, code_title, wire_text, pin_no=pin_no)
    unit(cid=cid, name=name, category=category, summary=summary, interfaces=interfaces, specs=specs, size=size,
         slug=slug, pins=pins, tops=tops, parts=parts, gotchas=gotchas, code_title=code_title,
         sketch_name=sketch_name, sketch_text=sketch_text, wiring_pairs=wiring_pairs, notes_extra=notes_extra)


def part_conn(text="The 4-wire cable socket.", port="PORT.A"):
    return part("connector", "Grove connector (HY2.0-4P)", f"{text} On the {port} port.")


# ================================================================== I2C units (PORT.A)
i2c_unit(cid="m5-env-iii", name="M5Stack Unit ENV-III", category="sensor",
         summary="Temperature, humidity and absolute air pressure in one Grove unit: an SHT30 and a QMP6988 on one I2C port.",
         specs=[("Sensors", "SHT30 (temperature, humidity) and QMP6988 (pressure)"),
                ("I2C addresses", "SHT30 0x44, QMP6988 0x70"),
                ("Temperature accuracy", "+-0.2 C typical, 0 to 65 C"),
                ("Humidity", "0 to 100 %RH, +-2 %RH typical"),
                ("Pressure", "300 to 1100 hPa, absolute accuracy +-100 Pa"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 8 mm")],
         addr="0x44 and 0x70", size=(32, 24, 8), slug="ENV-III",
         tops=[("chip", 12, 10, 1.6, -4, 0, "ic")],
         parts=[part("chip", "SHT30 and QMP6988 sensors", "The SHT30 measures temperature and humidity; the QMP6988 measures air pressure. Both use the same I2C bus at different addresses."),
                part_conn("Plug it into a PORT.A Grove port on the host.")],
         gotchas=["The docs say the measurement ranges are sensor chip specifications, not the operating range of the assembled unit.",
                  "Both sensors share one I2C bus. A bus scan should list 0x44 and 0x70; if only one appears, check the cable.",
                  "Keep the unit away from the board's regulator and from your own warm hands, or the temperature reads high."],
         code_title="Unit ENV-III: I2C address check", sketch_name="env3_scan")

i2c_unit(cid="m5-env-iv", name="M5Stack Unit ENV-IV", category="sensor",
         summary="Temperature, humidity and air pressure in one Grove unit: an SHT40 and a BMP280 on one I2C port.",
         specs=[("Sensors", "SHT40 (temperature, humidity) and BMP280 (pressure)"),
                ("I2C addresses", "SHT40 0x44, BMP280 0x76"),
                ("Temperature accuracy", "+-0.2 C typical"),
                ("Humidity accuracy", "+-1.8 %RH typical"),
                ("Pressure", "300 to 1100 hPa, absolute accuracy +-1 hPa typical"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 8 mm")],
         addr="0x44 and 0x76", size=(32, 24, 8), slug="ENV-IV",
         tops=[("chip", 12, 10, 1.6, -4, 0, "ic")],
         parts=[part("chip", "SHT40 and BMP280 sensors", "The SHT40 measures temperature and humidity; the BMP280 measures air pressure. Both use the same I2C bus."),
                part_conn("Plug it into a PORT.A Grove port on the host.")],
         gotchas=["Its SHT40 is at 0x44, the same address as the SHT30 in ENV-III. Do not put both units on one bus.",
                  "A bus scan should list 0x44 and 0x76. If 0x76 is missing, the BMP280 is not answering.",
                  "Pressure is absolute, so it changes with weather and altitude. Compare it with a known value before you trust it."],
         code_title="Unit ENV-IV: I2C address check", sketch_name="env4_scan")

i2c_unit(cid="m5-tof", name="M5Stack Unit ToF", category="sensor",
         summary="A laser distance sensor (VL53L0X) on a Grove cable: measures the distance to the nearest object, from 3 cm to 200 cm.",
         specs=[("Sensor", "VL53L0X"), ("I2C address", "0x29"), ("Range", "3 cm to 200 cm"),
                ("Accuracy", "+-3 %"), ("Response time", "under 30 ms"), ("Laser wavelength", "940 nm"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 8 mm")],
         addr="0x29", size=(32, 24, 8), slug="ToF",
         tops=[("chip", 10, 8, 1.4, -5, 0, "ic")],
         parts=[part("chip", "VL53L0X laser ranging sensor", "Emits a 940 nm laser pulse and times the reflection."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["Under normal conditions the docs give 120 cm as the maximum. Reaching 200 cm needs Long Range mode in a dark place with no infrared interference.",
                  "Other infrared sources can add noise to the reading.",
                  "Address 0x29 is also used by Unit Color. Do not expect both on one bus."],
         code_title="Unit ToF: I2C address check", sketch_name="tof_scan")

i2c_unit(cid="m5-ultrasonic", name="M5Stack Unit Ultrasonic", category="sensor",
         summary="An ultrasonic distance sensor with its own ranging chip (RCWL-9600): it reports a distance over I2C.",
         specs=[("Ranging chip", "RCWL-9600"), ("I2C address", "0x57"), ("Measuring range", "30 to 150 cm"),
                ("Blind zone", "20 mm"), ("Accuracy", "1 mm"),
                ("Transducer", "40 kHz, TC40-10T/R (separate transmitter and receiver)"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "56 x 24 x 12 mm")],
         addr="0x57", size=(56, 24, 12), slug="Ultrasonic",
         tops=[("tx", 9, 9, 6, -15, 0, "steel"), ("rx", 9, 9, 6, 15, 0, "steel")],
         parts=[part("tx", "Ultrasonic transmitter", "The transducer that sends the 40 kHz burst."),
                part("rx", "Ultrasonic receiver", "The transducer that listens for the echo. It sits beside the transmitter."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The blind zone is 20 mm: objects closer than that are not measured.",
                  "The usable range in the docs is 30 to 150 cm.",
                  "Address 0x57 is also used by Unit Heart. Keep them on separate buses."],
         code_title="Unit Ultrasonic: I2C address check", sketch_name="ultrasonic_scan")

i2c_unit(cid="m5-heart", name="M5Stack Unit Heart", category="sensor",
         summary="A pulse oximeter and heart-rate sensor (MAX30100) on one I2C port.",
         specs=[("Sensor", "MAX30100"), ("I2C address", "0x57"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 8 mm")],
         addr="0x57", size=(32, 24, 8), slug="Heart",
         tops=[("sensor", 8, 8, 1.4, 0, 0, "ic")],
         parts=[part("sensor", "MAX30100 sensor", "Two LEDs and a photodetector. The docs describe the LEDs as infrared; the sensor measures how much light blood absorbs."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["Press a finger gently on the sensor and keep still. Movement or a loose press adds noise.",
                  "Address 0x57 is also used by Unit Ultrasonic."],
         code_title="Unit Heart: I2C address check", sketch_name="heart_scan")

i2c_unit(cid="m5-ncir", name="M5Stack Unit NCIR", category="sensor",
         summary="A non-contact infrared thermometer (MLX90614): reads the surface temperature of an object from a short distance away.",
         specs=[("Sensor", "MLX90614"), ("I2C address", "0x5A"), ("Object temperature", "-70 to 380 C"),
                ("Ambient temperature", "-40 to 125 C"), ("Accuracy", "+-0.5 C when object and ambient are 0 to 50 C"),
                ("Field of view", "90 degrees"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 8.6 mm")],
         addr="0x5A", size=(32, 24, 8.6), slug="NCIR",
         tops=[("sensor", 8, 8, 1.6, 0, 0, "ic")],
         parts=[part("sensor", "MLX90614 infrared sensor", "Reads infrared light from a surface, without touching it."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["It measures the surface it points at. Shiny, reflective surfaces read differently from their true temperature.",
                  "The 90 degree field of view means the reading averages a wide area, not one spot.",
                  "The object and ambient ranges are the sensor's specification, as listed in the docs."],
         code_title="Unit NCIR: I2C address check", sketch_name="ncir_scan")

i2c_unit(cid="m5-co2", name="M5Stack Unit CO2", category="sensor",
         summary="A CO2 sensor (SCD40) that also reads temperature and humidity, on one I2C port.",
         specs=[("Sensor", "SCD40"), ("I2C address", "0x62"), ("CO2 range", "400 to 2000 ppm"),
                ("CO2 accuracy", "+-(50 ppm + 5 % of reading)"), ("Temperature range", "-10 to 60 C"),
                ("Humidity range", "0 to 95 %RH"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "48 x 24 x 16 mm")],
         addr="0x62", size=(48, 24, 16), slug="CO2",
         tops=[("sensor", 14, 10, 6, -10, 0, "plastic")],
         parts=[part("sensor", "SCD40 CO2 sensor", "Measures CO2, temperature and humidity in one chip."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The range stops at 2000 ppm. Readings above that are outside the specification.",
                  "The accuracy is +-(50 ppm + 5 % of reading), so a small change near 400 ppm is not a reliable signal.",
                  "The temperature range is -10 to 60 C, narrower than the sensor's full range."],
         code_title="Unit CO2: I2C address check", sketch_name="co2_scan")

i2c_unit(cid="m5-color", name="M5Stack Unit Color", category="sensor",
         summary="A colour sensor (TCS3472) with its own white LED fill light, reading red, green, blue and clear light levels.",
         specs=[("Sensor", "TCS3472"), ("I2C address", "0x29"), ("Channels", "red, green, blue, clear (RGBC)"),
                ("ADC resolution", "16 bits per channel"), ("Gain", "1x, 4x, 16x, 60x"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 8 mm")],
         addr="0x29", size=(32, 24, 8), slug="Color",
         tops=[("sensor", 8, 8, 1.2, 0, 0, "ic"), ("led", 4, 4, 1.0, 9, 0, "white")],
         parts=[part("sensor", "TCS3472 colour sensor", "Four light channels, each with a 16-bit converter."),
                part("led", "Fill-light LED", "A white LED that lights the surface in front of the sensor."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The gain trades sensitivity for saturation: a bright surface at 60x gain reads at the maximum value.",
                  "The fill light sits beside the sensor, and glossy surfaces can reflect it straight back.",
                  "Address 0x29 is shared with Unit ToF."],
         code_title="Unit Color: I2C address check", sketch_name="color_scan")

i2c_unit(cid="m5-mini-tvoc", name="M5Stack Unit Mini TVOC/eCO2", category="sensor",
         summary="A small air-quality sensor (SGP30) that reports total volatile organic compounds (TVOC) and equivalent CO2 (eCO2) over I2C.",
         specs=[("Sensor", "SGP30"), ("I2C address", "0x58"), ("TVOC range", "0 to 60000 ppb"),
                ("eCO2 range", "400 to 60000 ppm"), ("Sampling rate", "1 Hz"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "24 x 24 x 8 mm")],
         addr="0x58", size=(24, 24, 8), slug="Mini_TVOC_eCO2",
         tops=[("sensor", 8, 8, 1.4, 0, 0, "ic")],
         parts=[part("sensor", "SGP30 gas sensor", "A metal-oxide sensor. TVOC and eCO2 are estimates the chip calculates from its gas response."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The values are an index of many gases, not a reading of one named pollutant.",
                  "It samples once per second, so readings move quickly when the air changes.",
                  "The docs also list ethanol and H2 ranges; the unit reports TVOC and eCO2."],
         code_title="Unit Mini TVOC/eCO2: I2C address check", sketch_name="tvoc_scan")

i2c_unit(cid="m5-mini-imu", name="M5Stack Unit Mini IMU", category="sensor",
         summary="A 6-axis motion sensor (MPU6886): an accelerometer and a gyroscope on one I2C port.",
         specs=[("Sensor", "MPU6886 (accelerometer and gyroscope)"), ("I2C address", "0x68"),
                ("Accelerometer range", "+-2, 4, 8 or 16 g (selectable)"),
                ("Gyroscope range", "+-250, 500, 1000 or 2000 deg/s (selectable)"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "24 x 24 x 8 mm")],
         addr="0x68", size=(24, 24, 8), slug="Mini_IMU",
         tops=[("chip", 6, 6, 1.0, 0, 0, "ic")],
         parts=[part("chip", "MPU6886 motion sensor", "Measures acceleration and rotation rate on three axes each."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The accelerometer and gyroscope ranges are chosen in software; a bigger range is less precise.",
                  "The gyroscope drifts over time, so an angle from integrating it alone goes wrong after a while.",
                  "The docs give accelerometer and gyroscope noise figures in the specification table."],
         code_title="Unit Mini IMU: I2C address check", sketch_name="imu_scan")

i2c_unit(cid="m5-pahub", name="M5Stack Unit PaHub", category="module",
         summary="An I2C splitter (TCA9548A) with six channels, so devices that share one address can sit on separate branches.",
         specs=[("Switch chip", "TCA9548A"), ("I2C address", "0x70 (changeable with resistors A0, A1, A2)"),
                ("Channels", "6"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "48 x 24 x 10.8 mm")],
         addr="0x70", size=(48, 24, 10.8), slug="PaHub",
         tops=[("chip", 8, 8, 1.4, 0, 0, "ic")],
         parts=[part("chip", "TCA9548A switch", "An I2C multiplexer: the host selects one or more branches before it talks to a device there."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The hub itself answers at 0x70. A device on a branch is not visible to a bus scan until its branch is selected.",
                  "The address can be moved with the A0 to A2 resistors. Two hubs at the same address will clash.",
                  "Select one branch at a time, or devices on the other branches may also answer."],
         code_title="Unit PaHub: hub address check", sketch_name="pahub_scan")

i2c_unit(cid="m5-pbhub", name="M5Stack Unit PbHub", category="module",
         summary="An I2C-to-GPIO expander with six PORT.B Grove ports, run by a MEGA328 (ATmega328) microcontroller.",
         specs=[("Controller", "MEGA328"), ("I2C address", "0x61 (changeable with resistors A0 to A2)"),
                ("Expansion ports", "6 x HY2.0-4P"),
                ("Functions", "digital in and out, PWM output, 10-bit ADC (IO0), RGB LED control"),
                ("Connector", "HY2.0-4P (Grove), PORT.A on the host side"), ("Product size", "48 x 24 x 10.8 mm")],
         addr="0x61", size=(48, 24, 10.8), slug="PbHub",
         tops=[("chip", 8, 8, 1.4, 0, 0, "ic")],
         parts=[part("chip", "MEGA328 controller", "An ATmega328 running the firmware that reads and drives the six expansion ports."),
                part_conn("Plug it into the host's PORT.A.")],
         gotchas=["The docs say the expansion ports do not support units that need their own communication timing, such as Unit Weight with the HX711.",
                  "The address is 0x61. Changing it means soldering the A0 to A2 resistors on the board.",
                  "The six expansion ports are not modelled as separate pins: the model shows only the PORT.A connector."],
         code_title="Unit PbHub: I2C address check", sketch_name="pbhub_scan")

i2c_unit(cid="m5-adc", name="M5Stack Unit ADC", category="module",
         summary="An analog-to-digital converter (ADS1100) on an I2C port: reads an analog voltage and sends the value over I2C.",
         specs=[("Converter", "ADS1100"), ("I2C address", "0x48"), ("Gain", "1, 2, 4, 8"),
                ("Sample rate", "8 to 128 samples per second"), ("Supply current", "90 uA"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 10.2 mm")],
         addr="0x48", size=(32, 24, 10.2), slug="ADC",
         tops=[("chip", 6, 6, 1.0, 0, 0, "ic")],
         parts=[part("chip", "ADS1100 converter", "Turns an analog input voltage into a digital number. The gain sets the input range."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The analog input terminal is not in the Grove pin map, so it is not modelled. Check the docs' pin diagram for it.",
                  "The gain sets the input range. Read the ADS1100 datasheet (linked from the docs) before you connect a voltage.",
                  "A faster sample rate is noisier."],
         code_title="Unit ADC: I2C address check", sketch_name="adc_scan")

i2c_unit(cid="m5-dac", name="M5Stack Unit DAC", category="module",
         summary="A 12-bit digital-to-analog converter (MCP4725) on an I2C port: sets an output voltage from 0 to 3.3 V.",
         specs=[("Converter", "MCP4725"), ("I2C address", "0x60"), ("Resolution", "12 bits"),
                ("Output range", "0 to 3.3 V"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 10.2 mm")],
         addr="0x60", size=(32, 24, 10.2), slug="DAC",
         tops=[("chip", 6, 6, 1.0, 0, 0, "ic")],
         parts=[part("chip", "MCP4725 converter", "Turns a 12-bit number into an output voltage."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The output is 0 to 3.3 V, not 5 V. Check the input you feed it into before connecting.",
                  "The analog output terminal is not in the Grove pin map, so it is not modelled.",
                  "Address 0x60 is listed in the docs' specification table."],
         code_title="Unit DAC: I2C address check", sketch_name="dac_scan")

i2c_unit(cid="m5-8servos", name="M5Stack Unit 8Servos", category="output",
         summary="An 8-channel servo driver (STM32F030 firmware) that takes commands over I2C and drives up to eight servos.",
         specs=[("Controller", "STM32F030F4P6"), ("I2C address", "0x25"), ("Servo channels", "8"),
                ("Load", "5 V at 3 A maximum for all channels together"), ("Current sense", "INA199A1 (total current)"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "55 x 24 x 11.5 mm")],
         addr="0x25", size=(55, 24, 11.5), slug="8Servos",
         tops=[("chip", 10, 10, 1.4, -12, 0, "ic")],
         parts=[part("chip", "STM32F030 servo controller", "Generates the PWM signals for the eight servo channels from I2C commands."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The 3 A rating is for all eight servos together. Stalled servos can exceed it.",
                  "The servo headers are not in the Grove pin map and are not modelled.",
                  "The docs also list a 9 to 24 V input in addition to 5 V; the model shows only the 5 V wire."],
         code_title="Unit 8Servos: I2C address check", sketch_name="servos8_scan")

i2c_unit(cid="m5-encoder", name="M5Stack Unit Encoder", category="module",
         summary="A rotary knob with 30 pulses per turn and a push button, plus two RGB LEDs, counted by its own STM32F030 and read over I2C.",
         specs=[("Controller", "STM32F030F4P6"), ("I2C address", "0x40"),
                ("Knob", "30 pulses per full turn, with button"), ("LEDs", "2 x SK6812"),
                ("Operating current", "5 V at 17 mA while the encoder operates"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 25.4 mm")],
         addr="0x40", size=(32, 24, 25.4), slug="Encoder",
         tops=[("knob", 12, 12, 8, 0, 0, "plastic")],
         parts=[part("knob", "Encoder knob", "A rotary knob with 30 pulses per full turn and a push button."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["Its pulse count is 30 per full turn: a count of 30 is one revolution, not a position in degrees.",
                  "The unit's firmware counts the pulses and the host reads the value over I2C.",
                  "The two SK6812 LEDs need their own driver; this scan sketch does not light them."],
         code_title="Unit Encoder: I2C address check", sketch_name="encoder_scan")

i2c_unit(cid="m5-mini-scales", name="M5Stack Unit Mini Scales", category="sensor",
         summary="A 5 kg weighing unit: an HX711 load-cell converter read by an STM32F030, which presents the weight over I2C.",
         specs=[("Load-cell converter", "HX711"), ("Controller", "STM32F030F4P6"), ("I2C address", "0x26"),
                ("Capacity", "5 kg"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "40 x 24 x 18 mm")],
         addr="0x26", size=(40, 24, 18), slug="Mini_Scales",
         tops=[("platform", 36, 20, 2.0, 0, 0, "steel")],
         parts=[part("platform", "Weighing platform", "The top plate that sits on the load cell. Its shape is simplified here."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The unit has a zero (tare) button. Tare it before the first measurement or the platform's weight is included.",
                  "The capacity is 5 kg per the docs. Do not drop loads onto it.",
                  "The spec table lists the HX711 as the ADC chip and the STM32F030 as the microcontroller that answers over I2C."],
         code_title="Unit Mini Scales: I2C address check", sketch_name="scales_scan")

i2c_unit(cid="m5-oled", name="M5Stack Unit OLED", category="display",
         summary="A small monochrome OLED display (SH1107) on an I2C port, for text and simple graphics.",
         specs=[("Controller", "SH1107"), ("I2C address", "0x3C"), ("Display", "14.7 x 29.42 mm"),
                ("Current", "58 mA"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "56 x 24 x 8 mm")],
         addr="0x3C", size=(56, 24, 8), slug="OLED",
         tops=[("panel", 30, 16, 0.6, 0, 0, "ic")],
         parts=[part("panel", "OLED panel with SH1107 driver", "The display and the chip that drives it. An OLED makes its own light, so it needs no backlight."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["The display area is about 15 by 29 mm. Small fonts are hard to read.",
                  "Its driver is an SH1107 (per the docs). A library written for a different driver may need changes.",
                  "The docs point to the M5GFX library for this unit, so use that for drawing."],
         code_title="Unit OLED: I2C address check", sketch_name="oled_scan")

i2c_unit(cid="m5-joystick2", name="M5Stack Unit Joystick2", category="module",
         summary="A Hall-effect joystick with a press button and an RGB LED, run by its own STM32G030 and read over I2C.",
         specs=[("Controller", "STM32G030F6P6"), ("I2C address", "0x63"),
                ("X and Y output", "16-bit, 0 to 65535"), ("Z button", "0 or 1"), ("LED", "1 x WS2812C"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "40 x 24 x 23.9 mm")],
         addr="0x63", size=(40, 24, 23.9), slug="Joystick2",
         tops=[("stick", 10, 10, 8, 0, 0, "plastic")],
         parts=[part("stick", "Hall-effect joystick", "A stick whose X and Y positions are measured by Hall sensors, not by contacts."),
                part_conn("Plug it into a PORT.A Grove port.")],
         gotchas=["X and Y are 16-bit values from 0 to 65535 per the docs. Scale them before you use them as an angle.",
                  "The Z button is read as a digital 0 or 1 over I2C, not on its own wire.",
                  "The RGB LED is a WS2812C; it needs its own driver."],
         code_title="Unit Joystick2: I2C address check", sketch_name="joystick2_scan")


# ================================================================== PORT.B units (signal wires named in the docs)
def nc_yellow():
    return nc("yellow wire")


def nc_white():
    return nc("white wire")


port_unit(cid="m5-button", name="M5Stack Unit Button", category="basic",
          summary="A single push button on a Grove cable: the simplest digital input unit.",
          specs=[("Connector", "HY2.0-4P (Grove), PORT.B"), ("Output", "digital, high or low level"),
                 ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="Button",
          yellow=nc_yellow(),
          white=sig_out("DOUT", "Digital Output", "The button's level (white wire). The docs do not state the active level or any pull-up.", "white wire"),
          tops=[("button", 8, 8, 4, 0, 0, "plastic")],
          parts=[part("button", "Push button", "A momentary switch on top of the unit."), part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The docs say the unit reports a change between high and low levels, but not which level means pressed. Check with the sketch first.",
                   "Pressing it gives a level change, not a count. Debounce in the sketch if you count presses.",
                   "The yellow wire is not connected on this unit."],
          code_title="Unit Button: level check", sketch_name="button_read", template=DIN, pin_no=2,
          wire_text="DOUT -> D2", wiring_pairs=[("DOUT", "D2")])

port_unit(cid="m5-limit", name="M5Stack Unit Limit", category="basic",
          summary="A mechanical limit switch with a 16 mm lever and a 3.3 V logic output on the Grove cable.",
          specs=[("Lever length", "16 mm"), ("Mechanical life", "400,000 cycles"), ("Supply", "5 V"),
                 ("Button output logic", "3.3 V"), ("Standby current", "5 V at 2 mA"),
                 ("Operating current", "5 V at 3 mA"), ("Product size", "32 x 24 x 9.5 mm")],
          size=(32, 24, 9.5), slug="Limit",
          yellow=nc_yellow(),
          white=sig_out("DOUT", "Digital Output", "The switch level, at 3.3 V logic (the docs' Button Output Logic Signal line).", "white wire", drives_v=3.3),
          tops=[("lever", 6, 4, 6, 0, 0, "steel")],
          parts=[part("lever", "Lever arm", "The 16 mm lever that the switch detects when pushed."), part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["Its output is 3.3 V logic per the docs. Check the input threshold of any board you wire it to.",
                   "400,000 mechanical cycles is the docs' life rating; a heavily used lever wears out.",
                   "The yellow wire is not connected on this unit."],
          code_title="Unit Limit: level check", sketch_name="limit_read", template=DIN, pin_no=2,
          wire_text="DOUT -> D2", wiring_pairs=[("DOUT", "D2")])

port_unit(cid="m5-hall", name="M5Stack Unit Hall", category="sensor",
          summary="Three Hall-effect switches (A3144E) with a 74HC08 gate and a red LED: senses a magnet and pulls its output low.",
          specs=[("Hall sensors", "3 x A3144E"), ("Logic", "74HC08D"), ("Output", "low-level active"),
                 ("Indicator", "red LED"), ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="Hall",
          yellow=nc_yellow(),
          white=sig_out("DOUT", "Digital Output", "Goes LOW when a magnet is near the front (S pole) or back (N pole) face, per the docs.", "white wire"),
          tops=[("sensor", 8, 8, 1.2, 0, 0, "ic")],
          parts=[part("sensor", "A3144E Hall switches", "Three switches that respond to a magnetic field, combined by a 74HC08 gate."), part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The output is low when a magnet is detected: LOW means a magnet is near, HIGH means none is.",
                   "The docs say the S pole works from the front and the N pole from the back. Test with the magnet before you rely on a side.",
                   "The yellow wire is not connected on this unit."],
          code_title="Unit Hall: level check", sketch_name="hall_read", template=DIN, pin_no=2,
          wire_text="DOUT -> D2", wiring_pairs=[("DOUT", "D2")])

port_unit(cid="m5-pir", name="M5Stack Unit PIR", category="sensor",
          summary="A passive infrared motion sensor on a Grove cable: its output goes high when a warm body moves in its view.",
          specs=[("Detection distance", "500 cm"), ("Sensing angle", "less than 100 degrees"), ("Delay time", "2 s"),
                 ("Trigger mode", "retriggerable"), ("Quiescent current", "less than 60 uA"), ("Product size", "32 x 24 x 12.5 mm")],
          size=(32, 24, 12.5), slug="PIR",
          yellow=nc_yellow(),
          white=sig_out("DOUT", "Digital Output", "Goes HIGH when motion is detected, then stays high for a 2 second delay (per the docs).", "white wire"),
          tops=[("sensor", 8, 8, 4, 0, 0, "plastic")],
          parts=[part("sensor", "Pyroelectric infrared sensor", "A passive detector: it reacts to changes in infrared from moving warm objects."), part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The output stays high for 2 seconds after the last movement, and longer while movement continues (retriggerable).",
                   "It reacts to change, not presence. A person sitting still may not be detected.",
                   "The yellow wire is not connected on this unit."],
          code_title="Unit PIR: motion check", sketch_name="pir_read", template=DIN, pin_no=2,
          wire_text="DOUT -> D2", wiring_pairs=[("DOUT", "D2")])

port_unit(cid="m5-vibrator", name="M5Stack Unit Vibrator", category="output",
          summary="A small vibration motor on a Grove cable, driven from its input wire.",
          specs=[("Drive", "PWM 10 kHz, 50 % duty (docs test condition)"),
                 ("Current", "5 V at 424.35 mA (docs test condition)"), ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="Vibrator",
          yellow=sig_in("DIN", "DIN", "Drives the motor. The docs test it with a 10 kHz PWM signal at 50 % duty.", "yellow wire"),
          white=nc_white(),
          tops=[("motor", 10, 10, 6, 0, 0, "steel")],
          parts=[part("motor", "Vibration motor", "A small motor that shakes the case when driven."), part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The docs quote 424 mA at 5 V. A laptop USB port may not be able to supply that much; use a supply sized for it.",
                   "The sketch only switches the motor on and off. The docs' test uses 10 kHz PWM to set the strength.",
                   "The white wire is not connected on this unit."],
          code_title="Unit Vibrator: on and off", sketch_name="vibrator_drive", template=DOUT, pin_no=5,
          wire_text="DIN -> D5", wiring_pairs=[("DIN", "D5")], interfaces=("digital",))

port_unit(cid="m5-relay", name="M5Stack Unit Relay", category="output",
          summary="A single SPDT relay (HK4100F-DC5V-SHG) on a Grove cable: the host's logic signal switches its 5 V coil.",
          specs=[("Relay", "HK4100F-DC5V-SHG, SPDT"), ("Contact rating", "AC 220 V at 3 A, DC 30 V"),
                 ("Coil", "5 V at 40 mA"), ("Coil action time", "6 ms"), ("Coil release time", "4 ms"),
                 ("Product size", "48 x 24 x 8 mm")],
          size=(48, 24, 8), slug="Relay",
          yellow=sig_in("DIN", "DIN", "Switches the relay coil on or off. The docs say one GPIO logic level drives it directly.", "yellow wire"),
          white=nc_white(),
          tops=[("relay", 14, 14, 10, -8, 0, "plastic")],
          parts=[part("relay", "HK4100F-DC5V-SHG relay", "A single-pole double-throw relay."), part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["Mains voltage (AC 220 V) is dangerous. The docs rate the contacts at AC 220 V and 3 A. Do not work on mains without training and an enclosure.",
                   "The high-voltage contact terminals are not in the Grove pin map and are not modelled.",
                   "The white wire is not connected on this unit."],
          code_title="Unit Relay: click test", sketch_name="relay_click", template=DOUT, pin_no=4,
          wire_text="DIN -> D4", wiring_pairs=[("DIN", "D4")],
          notes_extra="The high-voltage contact terminals are not in the Grove pin map and are not modelled.")

port_unit(cid="m5-buzzer", name="M5Stack Unit Buzzer", category="output",
          summary="A buzzer on a Grove cable, driven by a signal wire: sounds while the signal is high.",
          specs=[("Drive frequency", "4 kHz, 1/2 duty square wave (docs)"), ("Power", "5 V at 86 mA"),
                 ("Product size", "24 x 24 x 8 mm")],
          size=(24, 24, 8), slug="Buzzer",
          yellow=sig_in("SIG", "Signal", "Drives the buzzer. The docs give a 4 kHz, 50 % duty square wave as the drive.", "yellow wire"),
          white=pin("NC", "NC", "nc", "Blank in the M5 pin map. Leave it unwired.", ["white wire"]),
          tops=[("buzzer", 16, 16, 4, 0, 0, "plastic")],
          parts=[part("buzzer", "Buzzer element", "The sounder inside the unit."), part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The docs list the drive as a 4 kHz square wave. The sketch only switches the signal on and off, so the pitch depends on the unit.",
                   "At 86 mA it is a noticeable load for a small USB port.",
                   "The white wire in the docs pin map is blank, so it is marked as not connected."],
          code_title="Unit Buzzer: on and off", sketch_name="buzzer_beep", template=DOUT, pin_no=2,
          wire_text="SIG -> D2", wiring_pairs=[("SIG", "D2")])

port_unit(cid="m5-key", name="M5Stack Unit Key", category="basic",
          summary="A single key switch (blue mechanical switch) with an RGB LED behind it, on a Grove cable.",
          specs=[("Switch", "blue mechanical switch, replaceable keycap"), ("LED", "SK6812 RGB, 256 brightness levels"),
                 ("Supply", "5 V"), ("Button output logic", "3.3 V"), ("Standby current", "5 V at 2 mA"),
                 ("Operating current", "5 V at 13 mA"), ("Product size", "40 x 24 x 24.3 mm")],
          size=(40, 24, 24.3), slug="Key",
          yellow=sig_in("LED_DIN", "LED DIN", "Control line for the RGB LED behind the key (SK6812).", "yellow wire"),
          white=sig_out("KEY_OUT", "KEY_OUT", "The key state, at 3.3 V logic (the docs' Button Output Logic Signal line).", "white wire", drives_v=3.3),
          tops=[("key", 14, 14, 12, 0, 0, "plastic")],
          parts=[part("key", "Blue mechanical key", "A tactile switch with a replaceable keycap. An addressable SK6812 RGB LED sits behind it, driven from LED_DIN."),
                 part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The key output is 3.3 V logic per the docs, so it is a 3.3 V signal, not 5 V.",
                   "The LED needs an SK6812 driver, usually FastLED; the sketch here reads the key only.",
                   "The docs give the standby and operating current at 5 V."],
          code_title="Unit Key: key check", sketch_name="key_read", template=DIN, pin_no=2,
          wire_text="KEY_OUT -> D2", wiring_pairs=[("KEY_OUT", "D2")])

port_unit(cid="m5-dual-button", name="M5Stack Unit Dual Button", category="basic",
          summary="Two push buttons (red and blue) on one Grove cable: two digital inputs on one port.",
          specs=[("Buttons", "red and blue"), ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "48 x 24 x 15 mm")],
          size=(48, 24, 15), slug="Dual_Button",
          yellow=sig_out("RED", "Red Btn", "The red button's level (yellow wire). The docs give no active level, so check it with the sketch.", "yellow wire"),
          white=sig_out("BLUE", "Blue Btn", "The blue button's level (white wire). The docs give no active level, so check it with the sketch.", "white wire"),
          tops=[("red", 8, 8, 3, -10, 0, "plastic"), ("blue", 8, 8, 3, 10, 0, "plastic")],
          parts=[part("red", "Red button", "The red button; its level is on the yellow wire."),
                 part("blue", "Blue button", "The blue button; its level is on the white wire."),
                 part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The docs do not state the active level of either button. Check it with the sketch before you rely on it.",
                   "Both buttons share one port, so each needs its own input pin on the host.",
                   "Debounce in the sketch if you count presses."],
          code_title="Unit Dual Button: two-button check", sketch_name="dual_read", template=DUAL,
          wire_text="RED -> D2, BLUE -> D3", wiring_pairs=[("RED", "D2"), ("BLUE", "D3")])

port_unit(cid="m5-light", name="M5Stack Unit Light", category="sensor",
          summary="A light sensor with a photoresistor and an LM393 comparator: gives an analog level and a digital threshold output.",
          specs=[("Light sensing", "photoresistor with a 10 kOhm adjustable resistor"),
                 ("Digital output", "threshold set by the adjustable resistor"),
                 ("Analog output", "voltage from the photoresistor divider"), ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="Light",
          yellow=sig_out("DOUT", "Digital Output", "Digital light threshold: the level changes when the light crosses the threshold set by the trimmer.", "yellow wire"),
          white=analog("AOUT", "Analog Output", "The analog light level, from the photoresistor divider.", "white wire"),
          tops=[("sensor", 8, 8, 2.0, 0, 0, "ic")],
          parts=[part("sensor", "Photoresistor and LM393 comparator", "The photoresistor forms a divider; the comparator turns the level into an on or off signal."),
                 part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The adjustable resistor sets the digital threshold, not the analog reading. Set it with a light source you control.",
                   "The docs do not give the analog output's voltage range; compare readings under the light you expect.",
                   "The digital and analog outputs are on two different wires. Read the one your sketch needs."],
          code_title="Unit Light: analog and digital read", sketch_name="light_read", template=LIGHT, interfaces=("digital", "analog"),
          wire_text="DOUT -> D2, AOUT -> A0", wiring_pairs=[("DOUT", "D2"), ("AOUT", "A0")])

port_unit(cid="m5-earth", name="M5Stack Unit Earth", category="sensor",
          summary="A soil moisture sensor: two probes measure how well the soil conducts, with a digital threshold and an analog level.",
          specs=[("Output", "digital and analog"), ("Threshold", "10 kOhm adjustable resistor"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "64.3 x 24 x 8 mm")],
          size=(64.3, 24, 8), slug="Earth",
          yellow=sig_out("DOUT", "Digital Output", "The digital moisture threshold (yellow wire).", "yellow wire"),
          white=analog("AOUT", "Analog Output", "The analog moisture level (white wire).", "white wire"),
          tops=[("board", 22, 16, 1.0, 0, 0, "pcb_teal"), ("trimmer", 4, 4, 2.0, -18, 0, "ic")],
          parts=[part("board", "Sensing board", "The board that turns the probe's conductance into the two outputs."),
                 part("trimmer", "10 kOhm adjustable resistor", "Sets the digital threshold."),
                 part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The docs say the electrodes are not corrosion-resistant or waterproof and are for proof of concept only.",
                   "Do not leave the probes in a humid environment for a long time.",
                   "The docs say higher moisture gives better conductivity, but do not state which way the analog value moves. Check it with wet and dry soil."],
          code_title="Unit Earth: analog and digital read", sketch_name="earth_read", template=LIGHT, interfaces=("digital", "analog"),
          wire_text="DOUT -> D2, AOUT -> A0", wiring_pairs=[("DOUT", "D2"), ("AOUT", "A0")])

port_unit(cid="m5-angle", name="M5Stack Unit Angle", category="basic",
          summary="A knob with a built-in 10 kOhm potentiometer: its wiper voltage follows the knob's angle.",
          specs=[("Potentiometer", "10 kOhm"), ("Output voltage", "0 to 2500 mV"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "32 x 24 x 22 mm")],
          size=(32, 24, 22), slug="Angle",
          yellow=nc_yellow(),
          white=analog("AOUT", "Analog Output", "The potentiometer's wiper voltage, 0 to 2500 mV (per the docs).", "white wire"),
          tops=[("knob", 12, 12, 8, 0, 0, "plastic")],
          parts=[part("knob", "Knob and 10 kOhm potentiometer", "The knob turns a 10 kOhm potentiometer inside the unit."),
                 part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The output tops out at 2500 mV per the docs, so on a 5 V board the knob never reaches the top of the ADC range.",
                   "The knob is a potentiometer, so its position is absolute: no reset is needed after power-up.",
                   "The yellow wire is not connected on this unit."],
          code_title="Unit Angle: analog read", sketch_name="angle_read", template=AIN, interfaces=("analog",),
          wire_text="AOUT -> A0", wiring_pairs=[("AOUT", "A0")])

port_unit(cid="m5-fader", name="M5Stack Unit Fader", category="basic",
          summary="A 35 mm slide fader with a 10 kOhm track and 14 RGB LEDs under it, on one Grove cable.",
          specs=[("Travel", "35 mm"), ("Resistor", "single 10 kOhm"), ("Output voltage", "0 to 3.3 V (powered from 5 V)"),
                 ("LEDs", "14 x SK6812 RGB"), ("Current", "90.04 mA at 50 % LED brightness and maximum output"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "64 x 24 x 22.8 mm")],
          size=(64, 24, 22.8), slug="Fader",
          yellow=sig_in("RGB", "RGB", "Control line for the 14 SK6812 LEDs (yellow wire). Not read by the analog sketch.", "yellow wire"),
          white=analog("AIN", "Analog Input", "The fader's wiper voltage, 0 to 3.3 V (white wire). The docs label this pin 'Analog Input'.", "white wire"),
          tops=[("slider", 40, 6, 3, 0, 0, "steel")],
          parts=[part("slider", "35 mm slide fader", "The slider and its 10 kOhm track. The LEDs sit under the track."),
                 part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["The wiper is 0 to 3.3 V per the docs even on a 5 V supply, so it is safe on a 5 V board.",
                   "The docs give 90 mA at 50 % brightness with the fader at maximum output. The LEDs are the main load.",
                   "The LED line is not read by the analog sketch; it needs an SK6812 driver such as FastLED."],
          code_title="Unit Fader: analog read", sketch_name="fader_read", template=AIN, interfaces=("analog",),
          wire_text="AIN -> A0", wiring_pairs=[("AIN", "A0")])

port_unit(cid="m5-rgb", name="M5Stack Unit RGB", category="output",
          summary="A strip of three SK6812 RGB LEDs on a Grove cable, chainable with other units.",
          specs=[("LED", "SK6812 (3535), 3 LEDs"), ("Operating voltage", "5 V"), ("Brightness levels", "256 per LED"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="RGB",
          yellow=sig_in("LED", "LED Signal", "The data line for the three LEDs (yellow wire). The first LED reads it; the rest are chained.", "yellow wire"),
          white=nc_white(),
          tops=[("strip", 24, 6, 1.0, 0, 0, "pcb")],
          parts=[part("strip", "Three SK6812 LEDs", "Three addressable RGB LEDs in a row, each with its own driver."),
                 part_conn("Plug it into a PORT.B Grove port.", "PORT.B")],
          gotchas=["SK6812 LEDs are addressed one after another; the first one takes the data and passes the rest on.",
                   "The docs list 256 brightness levels per LED. Full white on all three draws a lot of current at 5 V.",
                   "The white wire is not connected on this unit."],
          code_title="Unit RGB: colour chase", sketch_name="rgb_chase", template=RGB,
          wire_text="LED Signal -> D2", wiring_pairs=[("LED", "D2")])
