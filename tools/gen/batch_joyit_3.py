"""Batch: Joy-IT modules, part 3 (round 15, group joyit).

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


# ---------------------------------------------------------------- 1. KY-052 BMP280
KY052_SKETCH = r"""
// Look for the BMP280 on the I2C bus at 0x76 or 0x77 and read its chip-ID register (0xD0).
// Joy-IT's I2C wiring ties CSB and SDO to 3.3 V; the module is a 3.3 V part, so power it from 3V3 and use a level shifter on SDA/SCL.
#include <Wire.h>

byte readReg(byte addr, byte reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom((int)addr, 1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  const byte addrs[2] = {0x76, 0x77};
  for (byte i = 0; i < 2; i++) {
    Wire.beginTransmission(addrs[i]);
    if (Wire.endTransmission() == 0) {
      Serial.print("BMP280 answers at 0x");
      Serial.print(addrs[i], HEX);
      Serial.print(", chip ID register = 0x");
      Serial.println(readReg(addrs[i], 0xD0), HEX);
    }
  }
}

void loop() {
}
"""
_p = [P_("VCC", "VCC", "power", "Supply (manual I2C wiring: 3.3 V). Datasheet supply voltage 3.3 V.", accepts=[3.3, 3.3]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("SCL", "SCL", "io", "I2C clock; in SPI mode the same pin is SCLK (manual SPI wiring table: SCLK to SCL)."),
      P_("SDA", "SDA", "io", "I2C data; in SPI mode the same pin is MOSI (manual SPI wiring table: MOSI to SDA)."),
      P_("CSB", "CSB", "sig_in", "Chip select. The manual ties it to 3.3 V for I2C and drives it from a GPIO (Pin 29) for SPI."),
      P_("SDO", "SDO", "io", "SPI data out (MISO). In I2C mode the manual ties it to 3.3 V; the datasheet lists I2C addresses 0x76 and 0x77.")]
add("joyit-ky-052", "bmp280_scan", KY052_SKETCH,
    "Joy-IT KY-052 BMP280 pressure and temperature module (SEN-KY052). Units: mm. Z up, board bottom at z=0.\n"
    "Board size 15.5 x 12 mm is from the datasheet. The six-pin header order VCC, GND, SCL, SDA, CSB, SDO is the order of the\n"
    "labels in the manual's wiring pictures. The sensor can is a simple shape placed by eye.",
    15.5, 12.0, bottom_row([p["id"] for p in _p], 12.0, labels_of(_p)),
    [box("bmp280_can", 2.5, 2.0, 0.9, 0.0, 1.5, "ic", 0.05)], [("bmp280_chip", 0.0, 1.5, BT + 0.9)],
    dict(name="Joy-IT KY-052 BMP280 pressure and temperature module (SEN-KY052)", category="sensor",
         summary="A BMP280 air pressure and temperature sensor board for 3.3 V systems, with both I2C and SPI pins. Pressure also gives you altitude.",
         interfaces=["I2C", "SPI"], camera=CAM,
         specs=[["Model", "BMP280 (datasheet)"], ["Supply voltage", "3.3 V (datasheet)"], ["Logic level", "3.3 V (datasheet)"],
                ["Interface", "I2C (0x76, 0x77), SPI (datasheet)"], ["Supply current", "2.7 uA @ 1 Hz sampling rate (datasheet)"],
                ["Air pressure range", "300 - 1100 hPa (datasheet)"], ["Relative accuracy", "+-0.12 hPa (datasheet)"],
                ["Absolute accuracy", "+-1 hPa (datasheet)"], ["Temperature range", "-40 to 85 C (datasheet)"],
                ["Temperature accuracy", "+-1 C (datasheet)"], ["Dimensions", "15.5 x 12 x 2.7 mm (datasheet)"]],
         pins=_p, parts=[part("bmp280_chip", "BMP280 sensor", "The pressure and temperature sensor can (datasheet: BMP280).")],
         gotchas=["This is a 3.3 V module: the datasheet gives a 3.3 V supply and 3.3 V logic. An Uno's 5 V I2C lines are too high, so use a 3.3 V board or a level shifter. No Uno wiring is given for that reason.",
                  "For I2C the manual connects VCC, SDO and CSB to 3.3 V together. Leaving CSB floating can put the chip in SPI mode.",
                  "The altitude in Joy-IT's example is only right if you enter the sea-level pressure (QNH) of your location in the code (manual).",
                  "The manual's examples are for the Raspberry Pi with an Adafruit CircuitPython library."],
         model_notes="Pin order (VCC, GND, SCL, SDA, CSB, SDO) is the label order in the manual's two wiring pictures (page 3). Specs and the 15.5 x 12 mm size are from the datasheet; the 2.7 mm height is from the same list. The sensor can is placed by eye." + CAVEAT,
         sources=[src("SEN-KY052/SEN-KY052_Manual_2024-04-10.pdf", "Joy-IT KY-052 manual (SEN-KY052)", "pin labels in the I2C and SPI wiring pictures and tables"),
                  src("SEN-KY052/SEN-KY052_Datasheet_2021-10-21.pdf", "Joy-IT KY-052 datasheet (SEN-KY052)", "specs (BMP280, 3.3 V, I2C 0x76/0x77, SPI, ranges, accuracy, dimensions)")],
         code=dict(title="Find the BMP280 at 0x76 or 0x77 and read its ID", fqbn="arduino:avr:uno", libraries=[])))

# ---------------------------------------------------------------- 2. SEN-MQ2
MQ2_SKETCH = r"""
// Read the SEN-MQ2 gas sensor: analog output on A0, digital threshold output on pin 2.
// The sensor needs a warm-up time before the numbers mean anything (Joy-IT manual) and it gets hot in use.
const int DOUT_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(DOUT_PIN, INPUT);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("A0 = ");
  Serial.print(raw);
  Serial.print(" (");
  Serial.print(volts, 2);
  Serial.print(" V), D0 = ");
  Serial.println(digitalRead(DOUT_PIN));
  delay(500);
}
"""
_p = [P_("VCC", "VCC", "power", "Supply, 5 V (datasheet pin list: VCC voltage supply 5 V).", accepts=[5.0, 5.0]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("AOUT", "AOUT", "analog", "Analog output, 0 V - 5 V (datasheet). Rises with gas concentration; the load resistor on the board is 1,5k (datasheet)."),
      P_("DOUT", "DOUT", "sig_out", "Digital output, 0 V / 5 V (datasheet); the threshold is set with the blue potentiometer (manual).", drives_v="vcc")]
add("joyit-mq2", "read_mq2", MQ2_SKETCH,
    "Joy-IT SEN-MQ2 gas sensor module. Units: mm. Z up, board bottom at z=0.\n"
    "Outline 51.5 x 20 mm is the datasheet size (width x length x height 17 mm). Pin order is the datasheet pin list (VCC, GND,\n"
    "AOUT, DOUT). The sensor can and the blue potentiometer are simple shapes placed by eye.",
    20.0, 51.5, [(["VCC", "GND", "AOUT", "DOUT"], -3.81, -51.5 / 2 + 2.6, "x", 1, {"VCC": "VCC", "GND": "GND", "AOUT": "AOUT", "DOUT": "DOUT"})],
    ['kit.cyl("mq_can", 7.0, 11.0, 0.0, 6.0, BT, P["tin"], 32)', box("pot", 6.5, 6.5, 4.0, 0.0, -10.0, "pcb_blue", 0.2)],
    [("gas_sensor", 0.0, 6.0, BT + 11.0), ("pot_threshold", 0.0, -10.0, BT + 4.0)],
    dict(name="Joy-IT SEN-MQ2 gas and smoke sensor module", category="sensor",
         summary="A combustible gas and smoke sensor module with an analog output and an adjustable digital alarm output. The sensor heats itself and needs warm-up.",
         interfaces=["Analog", "Digital"], camera=CAM,
         specs=[["Measurement range", "100 - 10'000 ppm (datasheet)"], ["Measurable substances", "LPG, i-butane (C4H10), propane (C3H8), methane (CH4), hydrogen, alcohol, smoke (datasheet)"],
                ["Supply voltage", "5 V (datasheet)"], ["Analog output", "0 V - 5 V (datasheet)"], ["Digital output", "0 V / 5 V (datasheet)"],
                ["Load resistance", "1,5k (datasheet)"], ["Dimensions", "51,5 x 20 x 17 mm (datasheet)"]],
         pins=_p,
         parts=[part("gas_sensor", "MQ-2 sensor", "The metal-capped gas sensing element with a small heater inside."),
                part("pot_threshold", "Sensitivity potentiometer", "The blue potentiometer that sets the trigger level of the digital output (manual).")],
         gotchas=["The sensor needs a warm-up phase before it gives accurate readings, and it gets hot while in use (datasheet caution, manual note).",
                  "The analog value is not a ppm number. Convert it with the sensitivity curve in the datasheet and calibrate in clean air.",
                  "Pin assignment may differ between the MQ sensors: follow the labels printed on your board (manual).",
                  "On a Raspberry Pi you need an ADC and a 3 V to 5 V level converter (manual uses COM-KY053 and COM-KY051)."],
         model_notes="Pin order (VCC, GND, AOUT, DOUT) is the datasheet's pin list; the manual's wiring picture does not show readable board labels. Specs and the 51,5 x 20 x 17 mm size are from the datasheet. The sensor can and potentiometer are placed by eye." + CAVEAT,
         sources=[src("SEN-MQ2/SEN-MQ2_Datasheet_2023-09-26.pdf", "Joy-IT SEN-MQ2 datasheet", "pin list (VCC, GND, AOUT, DOUT), range, outputs, load resistance, dimensions"),
                  src("SEN-MQ2/SEN-MQ_Manual_2024-12-20.pdf", "Joy-IT SEN-MQ combination manual", "warm-up note, potentiometer, wiring of VCC, GND, D0, A0")],
         code=dict(title="Read the MQ-2 analog and digital outputs", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("VCC", "5V"), W_("GND", "GND_1"), W_("AOUT", "A0"), W_("DOUT", "D2")]))

# ---------------------------------------------------------------- 3. SEN-US01
US_SKETCH = r"""
// Measure distance with the SEN-US01 in its GPIO mode (Trig and Echo, as an HC-SR04).
// The module is delivered for GPIO use; UART and I2C need resistors soldered on R4/R5 (manual).
const int TRIG = 9;
const int ECHO = 10;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
}

void loop() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000UL);
  if (us == 0) {
    Serial.println("no echo");
  } else {
    Serial.print(us * 0.0343 / 2.0, 1);   // speed of sound ~343 m/s
    Serial.println(" cm");
  }
  delay(200);
}
"""
_p = [P_("VCC", "VCC", "power", "Supply (datasheet operating voltage 3 - 5,5 V).", accepts=[3.0, 5.5]),
      P_("TRIG", "Trig", "sig_in", "GPIO mode: trigger input. The same pad is Rx in UART mode and SCL in I2C mode (manual tables)."),
      P_("ECHO", "Echo", "sig_out", "GPIO mode: echo output. The same pad is Tx in UART mode and SDA in I2C mode (manual tables). Logic level 3,3 V / 5 V (datasheet).", drives_v="vcc"),
      P_("GND", "GND", "gnd", "Ground.")]
add("joyit-us01", "us01_distance", US_SKETCH,
    "Joy-IT SEN-US01 ultrasonic distance sensor (HC-SR04 style). Units: mm. Z up, board bottom at z=0.\n"
    "Outline 45.5 x 20.3 mm is from the datasheet. Pin order VCC, Trig, Echo, GND is the datasheet/manual table order. The two\n"
    "transducer cans are simple cylinders placed by eye.",
    45.5, 20.3, bottom_row(["VCC", "TRIG", "ECHO", "GND"], 20.3, {"VCC": "VCC", "TRIG": "Trig", "ECHO": "Echo", "GND": "GND"}),
    ['kit.cyl("transducer_a", 8.0, 12.0, -11.0, 2.0, BT, P["tin"], 32)', 'kit.cyl("transducer_b", 8.0, 12.0, 11.0, 2.0, BT, P["tin"], 32)'],
    [("transducer_tx", -11.0, 2.0, BT + 12.0), ("transducer_rx", 11.0, 2.0, BT + 12.0)],
    dict(name="Joy-IT SEN-US01 ultrasonic distance sensor", category="sensor",
         summary="An HC-SR04 style ultrasonic range finder that works over GPIO, UART or I2C, selected by solder resistors. Delivered for GPIO.",
         interfaces=["Digital", "UART", "I2C"], camera=CAM,
         specs=[["Range", "2 - 450 cm (datasheet)"], ["Frequency", "40 kHz (datasheet)"], ["Accuracy", "+-2% (datasheet)"],
                ["Operating voltage", "3 - 5,5 V (datasheet)"], ["Operating current", "3 mA (datasheet)"], ["Logic level", "3,3 V / 5 V (datasheet)"],
                ["Measuring cycle", "200 ms (datasheet)"], ["Operating temperature", "-10 to 60 C (datasheet)"],
                ["Chip", "HC-SR04 (datasheet)"], ["Dimensions", "45.5 x 20.3 x 15.5 mm (datasheet)"], ["Weight", "7 g (datasheet)"]],
         pins=_p,
         parts=[part("transducer_tx", "Transmitter", "One ultrasonic transducer can, drawn as a simple cylinder."),
                part("transducer_rx", "Receiver", "The other ultrasonic transducer can, drawn as a simple cylinder.")],
         gotchas=["The interface is chosen by which 10 k resistors are fitted at R4 and R5 (manual): GPIO is both empty, UART R5 only, I2C R4 only. A newer version also has R2/R3 for 1-Wire.",
                  "In GPIO mode the pins are Trig and Echo exactly as on an HC-SR04. In UART mode they become Rx and Tx.",
                  "The range is 2 - 450 cm; closer than 2 cm gives no valid reading.",
                  "The manual wires the module to a 3,3 V Raspberry Pi; the datasheet allows 3 - 5,5 V, so an Uno's 5 V works too."],
         model_notes="Pin order (VCC, Trig, Echo, GND) is the manual's connection table and the datasheet pin order for HC-SR04-type modules shown in the manual's wiring pictures. Specs and the 45.5 x 20.3 x 15.5 mm size are from the datasheet. The transducer cans are placed by eye." + CAVEAT,
         sources=[src("SEN-US01/SEN-US01_Manual_2024-04-15.pdf", "Joy-IT SEN-US01 manual", "interface selection (R4/R5), pin names in the GPIO/UART/I2C tables"),
                  src("SEN-US01/SEN-US01_Datasheet_2023-08-25.pdf", "Joy-IT SEN-US01 datasheet", "specs (2 - 450 cm, 40 kHz, 3 - 5,5 V, 3 mA, HC-SR04, dimensions)")],
         code=dict(title="Measure distance in GPIO mode", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("VCC", "5V"), W_("TRIG", "D9"), W_("ECHO", "D10"), W_("GND", "GND_1")]))

# ---------------------------------------------------------------- 4. SEN-UV01
UV_SKETCH = r"""
// Read the SEN-UV01 (GUVA-S12SD) analog UV sensor on A0, as in Joy-IT's Arduino example.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw / 1024.0 * 5.0;
  Serial.print("sensor reading = ");
  Serial.print(raw);
  Serial.print(", sensor voltage = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(1000);
}
"""
_p = [P_("VCC", "VCC", "power", "Supply (manual: connect to 5 V on an Arduino, 3,3 V on a Raspberry Pi; datasheet operating voltage 3.3 - 5 V).", accepts=[3.3, 5.0]),
      P_("OUT", "OUT", "analog", "Analog output of the photodiode amplifier (manual: Analog Output to A0)."),
      P_("GND", "GND", "gnd", "Ground.")]
add("joyit-uv01", "read_uv", UV_SKETCH,
    "Joy-IT SEN-UV01 analog UV sensor (GUVA-S12SD). Units: mm. Z up, board bottom at z=0.\n"
    "Board 28 x 12 mm is from the datasheet. The three pins VCC, OUT, GND are the order of the labels in the manual picture\n"
    "(top to bottom). The photodiode window is a simple shape placed by eye.",
    28.0, 12.0, [(["VCC", "OUT", "GND"], -12.0, 2.54, "y", 1, {"VCC": "VCC", "OUT": "OUT", "GND": "GND"})],
    [box("guva_window", 4.0, 4.0, 1.5, 4.0, 0.0, "white", 0.1)], [("uv_photodiode", 4.0, 0.0, BT + 1.5)],
    dict(name="Joy-IT SEN-UV01 analog UV sensor (GUVA-S12SD)", category="sensor",
         summary="A UV photodiode board that outputs an analog voltage that follows UV-A and UV-B intensity.",
         interfaces=["Analog"], camera=CAM,
         specs=[["Interface", "Analog (datasheet)"], ["Operating voltage", "3.3 - 5 V (datasheet)"], ["UV spectrum", "UV-B & UV-A (datasheet)"],
                ["Detection range", "240 - 370 nm (datasheet)"], ["Coverage angle", "130 degrees (datasheet)"], ["Sensor", "GUVA-S12SD (datasheet)"],
                ["Dimensions", "28 x 12 x 8 mm (datasheet)"], ["Weight", "2 g (datasheet)"]],
         pins=_p, parts=[part("uv_photodiode", "GUVA-S12SD photodiode", "The UV-sensitive photodiode (datasheet: GUVA-S12SD).")],
         gotchas=["The output is an analog voltage: use an analog input on an Arduino, or an ADC (the manual uses the KY-053) on a Raspberry Pi.",
                  "The datasheet and manual give no formula from voltage to UV index, so treat the reading as a relative intensity.",
                  "Use the same supply voltage as the reference voltage of your ADC when you convert the reading to volts (the manual's sketch assumes 5 V)."],
         model_notes="Pin order (VCC, OUT, GND) is read from the labels in the manual's Basics and Connection picture. Specs and the 28 x 12 x 8 mm size are from the datasheet. The photodiode window is placed by eye." + CAVEAT,
         sources=[src("SEN-UV01/SEN-UV01_Manual_2024-04-22.pdf", "Joy-IT SEN-UV01 manual", "pin labels (VCC, Analog Output, Ground) and Arduino wiring to A0 and 5 V"),
                  src("SEN-UV01/SEN-UV01_Datasheet_2022-05-30.pdf", "Joy-IT SEN-UV01 datasheet", "specs (3.3 - 5 V, 240 - 370 nm, 130, GUVA-S12SD, dimensions)")],
         code=dict(title="Read the UV sensor on A0", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("VCC", "5V"), W_("OUT", "A0"), W_("GND", "GND_1")]))

# ---------------------------------------------------------------- 5. SEN-VIB01
VIB_SKETCH = r"""
// Read the SEN-VIB01 piezo vibration sensor on A0 (Joy-IT manual example, 5 V reference).
// The sensor has no supply pin: the vibration itself generates the voltage on S.
void setup() {
  Serial.begin(115200);
}

void loop() {
  int sensorValue = analogRead(A0);
  float voltage = sensorValue * (5.0 / 1023.0);
  Serial.println(voltage);
}
"""
_p = [P_("G", "G", "gnd", "Ground (manual: GND to G)."),
      P_("NC", "NC", "nc", "Not connected (manual wiring table: NC). The sensor needs no supply."),
      P_("S", "S", "analog", "Signal: the voltage generated by the piezo element, to an analog input (manual: A0 to S).")]
add("joyit-vib01", "read_vibration", VIB_SKETCH,
    "Joy-IT SEN-VIB01 analog piezoelectric vibration sensor. Units: mm. Z up, board bottom at z=0.\n"
    "Overall size 36 x 20 mm is from the datasheet. Pin order G, NC, S is the label order in the manual picture. The piezo disc\n"
    "(15 mm ceramic on a 20 mm metal plate, datasheet) is a simple disc placed by eye.",
    36.0, 20.0, [(["G", "NC", "S"], -12.0, 2.54, "y", 1, {"G": "G", "NC": "NC", "S": "S"})],
    ['kit.cyl("piezo_plate", 10.0, 0.4, 5.0, 0.0, BT, P["tin"], 32)', 'kit.cyl("piezo_ceramic", 7.5, 0.4, 5.0, 0.0, BT + 0.4, P["gold"], 32)'],
    [("piezo_disc", 5.0, 0.0, BT + 0.8)],
    dict(name="Joy-IT SEN-VIB01 analog piezoelectric vibration sensor", category="sensor",
         summary="A piezo ceramic disc on a small board. Vibration makes it produce a voltage on the S pin, with no supply needed.",
         interfaces=["Analog"], camera=CAM,
         specs=[["Chip", "Piezoelectric ceramic chip (datasheet)"], ["Interface", "Analog (datasheet)"], ["Resonant frequency", "6.8 +-0.7 kHz (datasheet)"],
                ["Resonance", "<= 300 Ohm (datasheet)"], ["Static capacity", "15000 +-30% PF (datasheet)"], ["Metal plate diameter", "20 +-0.1 mm (datasheet)"],
                ["Diameter of the ceramic disk", "15 +-0.2 mm (datasheet)"], ["Total thickness", "0.30 +-0.05 mm (datasheet)"],
                ["Dimensions", "36 x 20 x 14 mm (datasheet)"], ["Weight", "6 g (datasheet)"], ["Operating temperature", "-10 to +70 C (datasheet)"]],
         pins=_p, parts=[part("piezo_disc", "Piezo disc", "The ceramic element on its metal plate; it generates the signal when it vibrates (datasheet).")],
         gotchas=["No supply voltage is needed (manual): only G and S are connected. The NC pin stays unconnected.",
                  "The voltage on S is only present while the disc is moving, so sample fast and look for peaks rather than a steady level.",
                  "On a Raspberry Pi you need an ADC (the manual uses the COM-KY053ADC)."],
         model_notes="Pin order (G, NC, S) is the label order in the manual's wiring picture and table (page 2). Specs and the 36 x 20 x 14 mm size are from the datasheet. The disc is placed by eye." + CAVEAT,
         sources=[src("SEN-VIB01/SEN-VIB01_Manual_2024-05-07.pdf", "Joy-IT SEN-VIB01 manual", "pin labels G, NC, S and Arduino wiring (A0 to S)"),
                  src("SEN-VIB01/SEN-VIB01_Datasheet-EN_2025-09-08.pdf", "Joy-IT SEN-VIB01 datasheet", "specs (resonant frequency, static capacity, plate and disc sizes, dimensions, temperature)")],
         code=dict(title="Read the piezo sensor on A0", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("G", "GND_1"), W_("S", "A0")]))

# ---------------------------------------------------------------- 6. SEN-Pressure10
PR_SKETCH = r"""
// Read the SEN-Pressure10 thin-film pressure sensor on A0.
// The strip changes resistance with force; the board's 510 kOhm resistor turns that into a voltage on S.
// The datasheet says to test actual values after installation, so this sketch only prints the raw voltage.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("S = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(100);
}
"""
_p = [P_("G", "G", "gnd", "Ground (manual: GND to G)."),
      P_("V", "V", "power", "Supply (manual: 3V3 to V on a Raspberry Pi; datasheet power supply 3.3 - 5V).", accepts=[3.3, 5.0]),
      P_("S", "S", "analog", "Analog output: a voltage that rises with the pressure on the strip (datasheet).")]
add("joyit-pressure10", "read_pressure", PR_SKETCH,
    "Joy-IT SEN-Pressure10 thin-film pressure sensor (0 - 10 kg). Units: mm. Z up, board bottom at z=0.\n"
    "Overall size 75 x 20 mm is from the datasheet; the board is placed at one end of the strip. Pin order G, V, S is the label order on\n"
    "the board picture. The strip is a thin box placed by eye.",
    20.0, 28.0, [(["G", "V", "S"], -2.54, -28 / 2 + 2.6, "x", 1, {"G": "G", "V": "V", "S": "S"})],
    [box("pressure_strip", 4.0, 47.0, 0.25, 0.0, 37.5, "white", 0.0)], [("pressure_strip", 0.0, 37.5, BT + 0.25)],
    dict(name="Joy-IT SEN-Pressure10 thin-film pressure sensor", category="sensor",
         summary="A flexible, waterproof force strip that changes resistance when pressed. The board turns that into an analog voltage.",
         interfaces=["Analog"], camera=[40, 40, 70],
         specs=[["Measurement range", "0 - 10 kilograms (datasheet)"], ["Thickness of thin-film strip", "< 0.25 mm (datasheet)"],
                ["Response point of weight", "200 g - 250 g (datasheet)"], ["Accuracy", "+- 2,5% (datasheet)"],
                ["Response time", "< 1 ms (datasheet)"], ["Recovery time", "< 15 ms (datasheet)"],
                ["Power supply", "3.3 - 5V (datasheet)"], ["Resistor on the PCB", "510 kOhm (datasheet)"],
                ["Dimensions", "75 x 20 x 9 mm (datasheet)"], ["Contact area size", "7.5 mm (datasheet)"],
                ["Operation temperature", "-20 to 60 C (datasheet)"]],
         pins=_p, parts=[part("pressure_strip", "Pressure strip", "The thin flexible film whose resistance falls as force is applied; only the 7.5 mm round contact area measures (manual).")],
         gotchas=["Only the 7.5 mm round spot at the end of the strip senses force (manual). Pressing elsewhere gives nothing.",
                  "It does not respond below a response point of about 200 g - 250 g (datasheet).",
                  "The datasheet says all data is without guarantee and real values must be tested after installation.",
                  "The manual shows only a Raspberry Pi with the KY-053 ADC; the datasheet lists Arduino as compatible, so the Uno wiring here follows the V, G, S pins."],
         model_notes="Pin order (G, V, S) is read from the labels on the board picture in the manual (page 4). Specs and the 75 x 20 x 9 mm size are from the datasheet. The strip is drawn as a flat box placed by eye." + CAVEAT,
         sources=[src("SEN-Pressure02/SEN-Pressure_Manual_2024-11-18.pdf", "Joy-IT SEN-Pressure manual", "pin labels G, V, S and Raspberry Pi wiring, contact area, 510 kOhm"),
                  src("SEN-Pressure10/SEN-Pressure10_Datasheet_2022-11-02.pdf", "Joy-IT SEN-Pressure10 datasheet", "specs (0 - 10 kilograms, response, accuracy, supply, temperature, dimensions)")],
         code=dict(title="Read the pressure strip on A0", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("G", "GND_1"), W_("V", "5V"), W_("S", "A0")]))

# ---------------------------------------------------------------- 7. SEN-BUMP01
BUMP_SKETCH = r"""
// Read the SEN-BUMP01 bump (crash) switch on pin 2, as in Joy-IT's Arduino example.
// HIGH = switch not pressed, LOW = pressed (and the red LED on the board lights).
const int SWITCH_PIN = 2;

void setup() {
  pinMode(SWITCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(SWITCH_PIN) == LOW) {
    Serial.println("Switch is pressed!");
  } else {
    Serial.println("Switch is not pressed!");
  }
  delay(1000);
}
"""
_p = [P_("GND", "GND", "gnd", "Power supply - (manual Device Overview: PowerSupply -)."),
      P_("VCC", "VCC", "power", "Power supply + (manual: 5 V on an Arduino, 3V3 on a Raspberry Pi).", accepts=[3.3, 5.0]),
      P_("OUT", "OUT", "sig_out", "Signal. HIGH when the switch is not activated, LOW when it is (manual Device Overview).", drives_v="vcc")]
add("joyit-bump01", "read_bump", BUMP_SKETCH,
    "Joy-IT SEN-BUMP01 bump sensor (micro switch with a lever). Units: mm. Z up, board bottom at z=0.\n"
    "The datasheet size '2 x 6 x 25 mm' does not match the photo, so the 22 x 16 mm board is placed by eye. Pin order GND, VCC, OUT is\n"
    "the label order printed on the board in the manual picture.",
    16.0, 22.0, [(["GND", "VCC", "OUT"], -2.54, -22 / 2 + 2.6, "x", 1, {"GND": "GND", "VCC": "VCC", "OUT": "OUT"})],
    [box("switch_body", 10.0, 6.0, 6.0, 0.0, 4.0, "ic", 0.2), box("switch_lever", 1.0, 10.0, 0.5, 0.0, 10.0, "tin", 0.0)],
    [("micro_switch", 0.0, 4.0, BT + 6.0), ("status_led", 4.5, -2.0, BT + 0.6)],
    dict(name="Joy-IT SEN-BUMP01 bump sensor", category="sensor",
         summary="A mechanical micro switch with a lever on a small board. It gives a digital level when something bumps into it, and a red LED shows the press.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Type", "Touch sensor (datasheet)"], ["Output signal", "Digital (datasheet)"], ["Function", "Detects the bump (datasheet)"],
                ["Idle level", "HIGH at the signal pin when the switch is not activated (manual)"],
                ["Active level", "LOW at the signal pin when activated, LED lights red (manual)"], ["Datasheet dimensions", "2 x 6 x 25 mm (datasheet)"]],
         pins=_p,
         parts=[part("micro_switch", "Micro switch", "The lever switch that closes when something bumps into it."),
                part("status_led", "Status LED", "Red LED that lights when the switch is activated (manual).")],
         gotchas=["The output is active LOW: LOW means pressed, HIGH means free (manual).",
                  "The manual wires VCC to 5 V on an Arduino and 3V3 on a Raspberry Pi, so use the supply that matches your board's logic level.",
                  "The dimensions in the datasheet (2 x 6 x 25 mm) look like a typo for the board; do not rely on them for mounting."],
         model_notes="Pin order (GND, VCC, OUT) is the label order printed on the board in the manual's Device Overview picture (page 3), confirmed by the Arduino wiring table. Specs are from the datasheet and manual. The board outline, switch and lever are placed by eye." + CAVEAT,
         sources=[src("SEN-BUMP01/SEN-Bump01_Manual_2024-05-07.pdf", "Joy-IT SEN-BUMP01 manual", "Device Overview pin labels, HIGH/LOW behaviour, Arduino and Raspberry Pi wiring"),
                  src("SEN-BUMP01/SEN-BUMP01_Datasheet_2023-02-24.pdf", "Joy-IT SEN-BUMP01 datasheet", "type, output signal, dimensions")],
         code=dict(title="Read the bump switch on pin 2", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("GND", "GND_1"), W_("VCC", "5V"), W_("OUT", "D2")]))

# ---------------------------------------------------------------- 8. SEN-GP2Y1014AU
DUST_SKETCH = r"""
// Read the GP2Y1014AU dust sensor: pulse ILED on pin 2, sample OUT on A0 during the pulse.
// Timing (0.28 ms sample point, 0.32 ms pulse, 9.68 ms off time) follows the Sharp sensor's usual cycle.
const int ILED = 2;

void setup() {
  Serial.begin(9600);
  pinMode(ILED, OUTPUT);
  digitalWrite(ILED, HIGH);    // LED off (the sensor's LED input is active low)
}

void loop() {
  digitalWrite(ILED, LOW);     // LED on
  delayMicroseconds(280);
  int raw = analogRead(A0);
  delayMicroseconds(40);
  digitalWrite(ILED, HIGH);    // LED off
  float volts = raw * 5.0 / 1023.0;
  Serial.print("OUT = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delayMicroseconds(9680);
  delay(500);
}
"""
_p = [P_("OUT", "OUT", "analog", "Analog output voltage, 0 - 3.7 V (datasheet). Manual: A0 to OUT."),
      P_("ILED", "ILED", "sig_in", "Controls the infrared LED inside the sensor (manual: Arduino pin 2 to ILED). Pulse it to take a reading."),
      P_("GND", "GND", "gnd", "Ground."),
      P_("VCC", "VCC", "power", "Supply, 5 V (datasheet operating voltage).", accepts=[5.0, 5.0])]
add("joyit-gp2y1014au", "read_dust", DUST_SKETCH,
    "Joy-IT SEN-GP2Y1014AU optical dust sensor. Units: mm. Z up, board bottom at z=0.\n"
    "Overall size 46 x 33 mm is from the datasheet. The four pins OUT, ILED, GND, VCC are the label order in the manual's wiring\n"
    "picture (top to bottom). The sensor housing is a simple box placed by eye.",
    33.0, 46.0, [(["OUT", "ILED", "GND", "VCC"], 13.5, 10.0, "y", -1, {"OUT": "OUT", "ILED": "ILED", "GND": "GND", "VCC": "VCC"})],
    [box("dust_housing", 22.0, 30.0, 12.0, -3.0, 0.0, "ic", 0.3)], [("dust_sensor", -3.0, 0.0, BT + 12.0)],
    dict(name="Joy-IT SEN-GP2Y1014AU optical dust sensor", category="sensor",
         summary="An optical dust and particle sensor: an infrared LED and a phototransistor measure the light reflected by dust in the air and give an analog voltage.",
         interfaces=["Analog"], camera=CAM,
         specs=[["Interface", "Analog (datasheet)"], ["Analog output voltage", "0 - 3.7 V (datasheet)"], ["Min. particle detection", "0.8 um (datasheet)"],
                ["Operating voltage", "5 V (datasheet)"], ["Current consumption", "11 mA (datasheet)"], ["Max. current consumption", "20 mA (datasheet)"],
                ["Sensitivity", "0.5 V / (0.1 mg/m3) (datasheet)"], ["Working temperature", "-10 to 65 C (datasheet)"],
                ["Dimensions", "46 x 33 x 18 mm (datasheet)"], ["Weight", "15 g (datasheet)"]],
         pins=_p, parts=[part("dust_sensor", "Dust sensor", "The optical sensor with infrared LED and phototransistor (datasheet: GP2Y1014AU).")],
         gotchas=["ILED is a control pin: the reading is only valid while the LED is pulsed, so pulse ILED and sample OUT during the pulse.",
                  "The datasheet lists a 6-pin cable as delivered, while the manual wires four labels (VCC, GND, ILED, OUT): follow the manual's labels on the board in your kit.",
                  "Analog output is 0 - 3.7 V (datasheet), so keep the analog reference in mind when you convert."],
         model_notes="Pin order (OUT, ILED, GND, VCC) is the top-to-bottom label order in the manual's connection picture (page 2); the Arduino table lists VCC, GND, ILED, OUT. Specs and the 46 x 33 x 18 mm size are from the datasheet. The housing is placed by eye." + CAVEAT,
         sources=[src("SEN-GP2Y1014AU/SEN-GP2Y1014AU_Manual_2022-02-24.pdf", "Joy-IT SEN-GP2Y1014AU manual", "pin labels and Arduino wiring (5 V, GND, pin 2 to ILED, A0 to OUT)"),
                  src("SEN-GP2Y1014AU/SEN-GP2Y1014AU_Datasheet.pdf", "Joy-IT SEN-GP2Y1014AU datasheet", "specs (0 - 3.7 V, 0.8 um, 5 V, 11 mA, 20 mA, sensitivity, dimensions)")],
         code=dict(title="Pulse the dust sensor LED and read OUT", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("OUT", "A0"), W_("ILED", "D2"), W_("GND", "GND_1"), W_("VCC", "5V")]))

# ---------------------------------------------------------------- 9. COM-KY051VT
LS_SKETCH = r"""
// Drive the four B-side channels of the KY-051 level shifter from an Uno (5 V on VCCb).
// Joy-IT's example wiring is Uno pins 3, 4, 5, 6 to B1..B4; the A side (3.3 V) shows the same pattern.
const int PINS[4] = {3, 4, 5, 6};

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(PINS[i], OUTPUT);
  }
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(PINS[i], HIGH);
    delay(250);
    digitalWrite(PINS[i], LOW);
  }
}
"""
_left = ["VCCB", "B1", "B2", "B3", "B4", "OE"]
_right = ["VCCA", "A1", "A2", "A3", "A4", "GND"]
_p = [P_("VCCB", "VCCb", "power", "Supply and voltage reference for the B side, 1.7 V - 5.5 V (datasheet). Must be greater than or equal to VCCa (manual).", accepts=[1.7, 5.5]),
      P_("B1", "B1", "io", "B-side channel 1, at the VCCb level (manual: Arduino pin 3)."),
      P_("B2", "B2", "io", "B-side channel 2 (manual: Arduino pin 4)."),
      P_("B3", "B3", "io", "B-side channel 3 (manual: Arduino pin 5)."),
      P_("B4", "B4", "io", "B-side channel 4 (manual: Arduino pin 6)."),
      P_("OE", "OE", "sig_in", "Output enable. LOW puts all outputs in high impedance; unconnected means enabled (manual)."),
      P_("VCCA", "VCCa", "power", "Supply and voltage reference for the A side, 1.2 V - 3.6 V (datasheet).", accepts=[1.2, 3.6]),
      P_("A1", "A1", "io", "A-side channel 1, at the VCCa level (manual: Raspberry Pi GPIO 18)."),
      P_("A2", "A2", "io", "A-side channel 2."),
      P_("A3", "A3", "io", "A-side channel 3."),
      P_("A4", "A4", "io", "A-side channel 4."),
      P_("GND", "GND", "gnd", "Ground. Both systems must share it (manual).")]
add("joyit-ky-051", "levelshift_test", LS_SKETCH,
    "Joy-IT KY-051 voltage translator (TXS0104E, 4 channels). Units: mm. Z up, board bottom at z=0.\n"
    "Board 24 x 17 mm is from the datasheet (height 11 mm with pins). Two header columns, left VCCb/B1-B4/OE and right VCCa/A1-A4/GND, as printed\n"
    "on the board in the manual's Pinout picture. The chip is a simple SOIC-like box placed by eye.",
    24.0, 17.0, [(_left, -9.5, 17 / 2 - 2.6, "y", 1, {"VCCB": "VCCb", "B1": "B1", "B2": "B2", "B3": "B3", "B4": "B4", "OE": "OE"}),
                 (_right, 9.5, 17 / 2 - 2.6, "y", -1, {"VCCA": "VCCa", "A1": "A1", "A2": "A2", "A3": "A3", "A4": "A4", "GND": "GND"})],
    [box("txs0104e", 5.0, 4.5, 1.2, 0.0, 0.0, "ic", 0.1)], [("txs0104e_chip", 0.0, 0.0, BT + 1.2)],
    dict(name="Joy-IT KY-051 voltage translator (TXS0104E level shifter)", category="module",
         summary="A 4-channel bidirectional level shifter: 5 V on one side and 3.3 V on the other, with no code needed.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Chipset", "TXS0104E (datasheet)"], ["Available channels", "4 (datasheet)"], ["Voltage range VCCa", "1.2 V - 3.6 V (datasheet)"],
                ["Voltage range VCCb", "1.7 V - 5.5 V (datasheet)"], ["Dimensions", "24 x 17 x 11 mm (datasheet)"]],
         pins=_p, parts=[part("txs0104e_chip", "TXS0104E", "The 4-channel level translator chip (datasheet).")],
         gotchas=["VCCb must be greater than or equal to VCCa (manual): put the 5 V system on the B side and the 3.3 V system on the A side.",
                  "Both systems need a common GND (manual).",
                  "A LOW on OE makes all outputs high impedance. If OE is unconnected the outputs are enabled (manual).",
                  "On the Uno wiring below VCCa is fed from the Uno's 3.3 V pin; the A side then follows 3.3 V."],
         model_notes="Pin order is read from the board in the manual's Pinout picture (page 2): left column VCCb, B1, B2, B3, B4, OE; right column VCCa, A1, A2, A3, A4, GND. Voltage ranges, chipset and 24 x 17 x 11 mm size are from the datasheet. The chip is placed by eye." + CAVEAT,
         sources=[src("COM-KY051VT/COM-KY051VT_Manual_2025-07-08.pdf", "Joy-IT KY-051 manual (COM-KY051VT)", "Pinout picture, OE behaviour, VCCb >= VCCa, example wiring"),
                  src("COM-KY051VT/COM-KY051VT_Datasheet_2023-08-03.pdf", "Joy-IT KY-051 datasheet (COM-KY051VT)", "specs (TXS0104E, 4 channels, 1.2 V - 3.6 V, 1.7 V - 5.5 V, dimensions)")],
         code=dict(title="Step through the four B-side channels", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("VCCB", "5V"), W_("VCCA", "3V3"), W_("GND", "GND_1"), W_("B1", "D3"), W_("B2", "D4"), W_("B3", "D5"), W_("B4", "D6")]))

# ---------------------------------------------------------------- 10. COM-KY053ADC
ADC_SKETCH = r"""
// Read the four channels of the KY-053 ADC (ADS1115-type, I2C address 0x48 with ADDR to GND).
// Library: "Adafruit ADS1X15" from the Library Manager.
#include <Wire.h>
#include <Adafruit_ADS1X15.h>

Adafruit_ADS1115 ads;

void setup() {
  Serial.begin(9600);
  if (!ads.begin(0x48)) {
    Serial.println("No ADC found at 0x48");
    while (true) {
    }
  }
}

void loop() {
  for (int ch = 0; ch < 4; ch++) {
    int16_t raw = ads.readADC_SingleEnded(ch);
    Serial.print("A");
    Serial.print(ch);
    Serial.print(" = ");
    Serial.print(raw);
    Serial.print("  ");
  }
  Serial.println();
  delay(500);
}
"""
_p = [P_("VDD", "VDD", "power", "Supply, 3 V - 5,5 V (datasheet). Manual: 3,3 V on a Raspberry Pi.", accepts=[3.0, 5.5]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("SCL", "SCL", "sig_in", "I2C clock (manual)."),
      P_("SDA", "SDA", "io", "I2C data (manual)."),
      P_("ADDR", "ADDR", "sig_in", "Selects the I2C slave address: GND 0x48, VDD 0x49, SDA 0x4A, SCL 0x4B (manual table)."),
      P_("ALRT", "ALRT", "sig_out", "Signals when a conversion is ready or the comparator output is ready (manual).", drives_v="vcc"),
      P_("A0", "A0", "analog", "Analog input 0, from 0 V to the operating voltage (datasheet)."),
      P_("A1", "A1", "analog", "Analog input 1."),
      P_("A2", "A2", "analog", "Analog input 2."),
      P_("A3", "A3", "analog", "Analog input 3.")]
add("joyit-ky-053", "read_adc", ADC_SKETCH,
    "Joy-IT KY-053 4-channel 16 bit ADC (COM-KY053ADC). Units: mm. Z up, board bottom at z=0.\n"
    "Board 18 x 28 mm is from the datasheet. One 10-pin header column VDD, GND, SCL, SDA, ADDR, ALRT, A0-A3, in the order of the\n"
    "labels in the manual's Raspberry Pi wiring picture and table. The chip is a simple box placed by eye.",
    18.0, 28.0, [(["VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0", "A1", "A2", "A3"], 6.5, 28 / 2 - 2.0, "y", 1,
                  {"VDD": "VDD", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "ADDR": "ADDR", "ALRT": "ALRT", "A0": "A0", "A1": "A1", "A2": "A2", "A3": "A3"})],
    [box("adc_chip", 3.0, 4.0, 1.0, -3.0, 4.0, "ic", 0.05)], [("adc_chip", -3.0, 4.0, BT + 1.0)],
    dict(name="Joy-IT KY-053 analog-digital converter (4 channel 16 bit)", category="module",
         summary="A four-channel 16 bit ADC on I2C. It gives a Raspberry Pi analog inputs, or adds precision to a microcontroller.",
         interfaces=["I2C"], camera=CAM,
         specs=[["ADC channels", "4 (datasheet)"], ["Resolution per channel", "16 bit (datasheet)"], ["Operating voltage", "3 V - 5,5 V (datasheet)"],
                ["Analog input voltage", "0 V - operating voltage (datasheet)"], ["I2C logic voltage", "3 V - 5,5 V (datasheet)"],
                ["Programmable sampling rate", "8 - 860 SPS (datasheet)"], ["I2C address", "0x48 - 0x4B (datasheet)"],
                ["Typical operating current", "150 uA (datasheet)"], ["Dimensions", "18 x 28 mm (datasheet)"]],
         pins=_p, parts=[part("adc_chip", "ADC chip", "The 16 bit converter chip (Joy-IT's pin names ADDR and ALRT match an ADS1115-type part).")],
         gotchas=["The address is set by wiring ADDR to GND, VDD, SDA or SCL (manual); ADDR is continuously sampled, so do not leave it floating.",
                  "Analog inputs must stay between 0 V and the operating voltage (datasheet): do not feed 5 V into a module powered from 3.3 V.",
                  "The manual's page 2 mentions A0 to A4 in the pin text, but the board and table have four inputs A0 to A3.",
                  "A new reading rate of 8 - 860 SPS is programmable (datasheet); a higher rate has more noise."],
         model_notes="Pin order (VDD, GND, SCL, SDA, ADDR, ALRT, A0, A1, A2, A3) is the order in the manual's wiring table (page 3). Specs and the 18 x 28 mm size are from the datasheet. The chip is placed by eye." + CAVEAT,
         sources=[src("COM-KY053ADC/COM-KY053ADC_Manual_2024-04-09.pdf", "Joy-IT KY-053 manual (COM-KY053ADC)", "pin assignment, I2C address table, Raspberry Pi wiring"),
                  src("COM-KY053ADC/COM-KY053ADC_Datasheet_2024-06-07.pdf", "Joy-IT KY-053 datasheet (COM-KY053ADC)", "specs (4 channels, 16 bit, 3 V - 5,5 V, 8 - 860 SPS, 0x48 - 0x4B, 150 uA, dimensions)")],
         code=dict(title="Read A0..A3 of the KY-053", fqbn="arduino:avr:uno", libraries=["Adafruit ADS1X15"]),
         wiring=[W_("VDD", "5V"), W_("GND", "GND_1"), W_("SCL", "SCL"), W_("SDA", "SDA"), W_("ADDR", "GND_2", tie=True)]))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
