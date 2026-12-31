"""Batch: Joy-IT modules, part 5 (round 15, group joyit).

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


# ---------------------------------------------------------------- 1. SEN-KY039HS
KY039_SKETCH = r"""
// Read the KY-039 heartbeat sensor on A0 and print the raw reading (Joy-IT wiring: 5 V white, GND grey, A0 black).
// A finger between the infrared LED and the phototransistor makes the reading pulse with the blood flow.
void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(A0));
  delay(20);
}
"""
_p = [P_("VCC", "5V", "power", "Supply, 5 V (manual Arduino table: 5 V to the white lead; datasheet: operation with 5 V).", accepts=[5.0, 5.0]),
      P_("GND", "GND", "gnd", "Ground (manual Arduino table: GND to the grey lead)."),
      P_("SIG", "A0", "analog", "Analog signal (manual Arduino table: A0 to the black lead).")]
add("joyit-ky-039", "heartbeat_raw", KY039_SKETCH,
    "Joy-IT KY-039 heartbeat sensor (SEN-KY039HS). Units: mm. Z up, board bottom at z=0.\n"
    "Size 16 x 78 x 3 mm is from the datasheet. The module is a small board on a three-wire lead (white 5 V, grey GND, black A0\n"
    "in the manual); the header stands in for the three leads. The IR pair is a simple shape placed by eye.",
    16.0, 78.0, bottom_row(["VCC", "GND", "SIG"], 78.0, {"VCC": "5V", "GND": "GND", "SIG": "A0"}),
    [box("ir_pair", 8.0, 6.0, 3.0, 0.0, 30.0, "ic", 0.2)], [("ir_pair", 0.0, 30.0, BT + 3.0)],
    dict(name="Joy-IT KY-039 heartbeat sensor", category="sensor",
         summary="An infrared LED and phototransistor pair for pulse detection. A fingertip placed in front of it makes the analog signal pulse with the heartbeat.",
         interfaces=["Analog"], camera=[40, 40, 70],
         specs=[["Function", "Heartbeat detection via infrared reflection (datasheet)"], ["Operating voltage", "5 V (datasheet)"],
                ["Dimensions", "16 x 78 x 3 mm (datasheet)"], ["Weight", "4 g (datasheet)"]],
         pins=_p, parts=[part("ir_pair", "IR LED and phototransistor", "The infrared emitter and receiver pair; the finger goes between them or in front (datasheet).")],
         gotchas=["The manual's wiring uses three coloured leads: white to 5 V, grey to GND, black to A0 (Arduino table).",
                  "The signal is raw: you have to filter and threshold it in software to find beats. The manual's Raspberry Pi example does this in Python.",
                  "On a Raspberry Pi you need an ADC (the manual uses the COM-KY053ADC)."],
         model_notes="Pin order (5 V, GND, A0) is the manual's Arduino table (page 7); the sensor is a board on leads, so the header here only stands in for the leads. Specs and the 16 x 78 x 3 mm size are from the datasheet. The IR pair is placed by eye." + CAVEAT,
         sources=[src("SEN-KY039HS/SEN-KY039HS-Manual-21-05-19.pdf", "Joy-IT KY-039 manual (SEN-KY039HS)", "Arduino and Raspberry Pi wiring tables with lead colours"),
                  src("SEN-KY039HS/SEN-KY039HS_Datasheet-EN_2025-07-24.pdf", "Joy-IT KY-039 datasheet (SEN-KY039HS)", "specs (infrared pulse detection, 5 V, 16 x 78 x 3 mm, 4 g)")],
         code=dict(title="Print raw KY-039 readings from A0", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("VCC", "5V"), W_("GND", "GND_1"), W_("SIG", "A0")]))

# ---------------------------------------------------------------- 2. SEN-DHT22
DHT22_SKETCH = r"""
// Read the SEN-DHT22 on pin 2 with the DHT sensor library (Joy-IT wiring: Out to pin 2).
// Libraries: "DHT sensor library" and "Adafruit Unified Sensor".
#include <DHT.h>

DHT dht(2, DHT22);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  delay(2000);
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) {
    Serial.println("Read error");
    return;
  }
  Serial.print("Humidity ");
  Serial.print(h);
  Serial.print(" %, temperature ");
  Serial.print(t);
  Serial.println(" C");
}
"""
_p = [P_("VCC", "+", "power", "Supply: the manual says it works from a voltage range of 3.3 to 6 V.", accepts=[3.3, 6.0]),
      P_("OUT", "out", "io", "Digital data output (manual: the output signal is digital via the 1-Wire protocol; Arduino pin 2)."),
      P_("GND", "-", "gnd", "Ground.")]
add("joyit-dht22", "read_dht22", DHT22_SKETCH,
    "Joy-IT SEN-DHT22 temperature and humidity module. Units: mm. Z up, board bottom at z=0.\n"
    "The manual gives no dimensions, so the 20 x 30 mm board and the white sensor body are placed by eye. Pin order +, out, - is read from the\n"
    "board picture in the manual (page 2, rendered at 6x).",
    20.0, 30.0, bottom_row(["VCC", "OUT", "GND"], 30.0, {"VCC": "+", "OUT": "out", "GND": "-"}),
    [box("dht22_body", 15.0, 20.0, 7.0, 0.0, 4.0, "white", 0.4)], [("dht22_sensor", 0.0, 4.0, BT + 7.0)],
    dict(name="Joy-IT SEN-DHT22 temperature and humidity module", category="sensor",
         summary="A DHT22 sensor module with a three-pin header. It sends temperature and humidity digitally on one data line.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Supply voltage range", "3.3 to 6 V (manual)"], ["Output signal", "digital via the 1-Wire protocol (manual)"]],
         pins=_p, parts=[part("dht22_sensor", "DHT22 sensor", "The white DHT22 sensor body with its grille.")],
         gotchas=["The manual says the sensor is not tied to exactly 3.3 V: it can run from 3.3 to 6 V, so it works on both 3.3 V and 5 V boards.",
                  "Wiring in the manual: + to 3.3 V, out to Arduino pin 2 or GPIO4 on a Raspberry Pi, - to GND.",
                  "The Joy-IT manual gives no accuracy or timing figures: for those see the DHT22 datasheet. Read no faster than once every two seconds."],
         model_notes="Pin order (+, out, -) is read from the module picture in the manual (page 2, rendered at 6x) and its PIN table. The manual has no datasheet for this product and no dimensions: the board and sensor body are placed by eye." + CAVEAT,
         sources=[src("SEN-DHT22/SEN-DHT22_Manual_2024-04-11.pdf", "Joy-IT SEN-DHT22 manual", "board picture (+, out, -), supply range 3.3 to 6 V, wiring table (3.3 V, pin 2, GND), libraries")],
         code=dict(title="Read the DHT22 on pin 2", fqbn="arduino:avr:uno", libraries=["DHT sensor library", "Adafruit Unified Sensor"]),
         wiring=[W_("VCC", "5V"), W_("OUT", "D2"), W_("GND", "GND_1")]))

# ---------------------------------------------------------------- 3. SEN-CCS811V1
CCS_SKETCH = r"""
// Read eCO2 and TVOC from the SEN-CCS811V1 over I2C with the Adafruit CCS811 library.
// The manual asks for a 48 hour burn-in and a 20 minute run-in before the numbers are accurate.
// The board is wired to 3.3 V in the manual (Raspberry Pi); use a 3.3 V board or level shifting on SDA/SCL.
#include <Adafruit_CCS811.h>

Adafruit_CCS811 ccs;

void setup() {
  Serial.begin(9600);
  if (!ccs.begin()) {
    Serial.println("CCS811 not found");
    while (true) {
    }
  }
}

void loop() {
  if (ccs.available() && !ccs.readData()) {
    Serial.print("eCO2 ");
    Serial.print(ccs.geteCO2());
    Serial.print(" ppm, TVOC ");
    Serial.print(ccs.getTVOC());
    Serial.println(" ppb");
  }
  delay(1000);
}
"""
_p = [P_("VIN", "VIN", "power", "Supply input; the manual's picture takes the Raspberry Pi's 3,3 V here (table: 3v3 to VCC).", accepts=[3.3, 3.3]),
      P_("V3V3", "3v3", "power", "A pin labelled 3v3 next to VIN; the manual does not describe it and leaves it unconnected in the wiring.", accepts=[3.3, 3.3]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("SDA", "SDA", "io", "I2C data (manual table: SDA)."),
      P_("SCL", "SCL", "io", "I2C clock (manual table: SCL)."),
      P_("WAKE", "WAKE", "sig_in", "Wake input: the manual's table ties it to GND."),
      P_("RST", "RST", "sig_in", "Reset input (label only; the manual does not use it)."),
      P_("INT", "INT", "sig_out", "Interrupt output (label only; the manual does not use it).", drives_v=3.3)]
add("joyit-ccs811", "ccs811_read", CCS_SKETCH,
    "Joy-IT SEN-CCS811V1 air quality sensor (CCS811 board). Units: mm. Z up, board bottom at z=0.\n"
    "The manual gives no board size, so the 20 x 20 mm outline is placed by eye. Eight-pin header VIN, 3v3, GND, SDA, SCL, WAKE, RST, INT is read\n"
    "from the board picture in the manual (page 3, rendered at 6x).",
    20.0, 20.0, bottom_row(["VIN", "V3V3", "GND", "SDA", "SCL", "WAKE", "RST", "INT"], 20.0, {"VIN": "VIN", "V3V3": "3v3", "GND": "GND", "SDA": "SDA", "SCL": "SCL", "WAKE": "WAKE", "RST": "RST", "INT": "INT"}),
    [box("ccs811_chip", 4.0, 3.0, 1.0, 0.0, 2.0, "ic", 0.05)], [("ccs811_chip", 0.0, 2.0, BT + 1.0)],
    dict(name="Joy-IT SEN-CCS811V1 air quality sensor (CCS811)", category="sensor",
         summary="A CCS811 gas sensor board for equivalent CO2 (eCO2) and total volatile organic compounds (TVOC) over I2C.",
         interfaces=["I2C"], camera=CAM,
         specs=[["Burn-in", "first 48 hours of measurements (manual)"], ["Run-in", "20 minutes after long idle or a mode change (manual)"],
                ["Mode 1", "IAQ measurement every second (manual)"], ["Mode 2", "IAQ measurement every 10 seconds (manual)"],
                ["Mode 3", "IAQ measurement every 60 seconds (manual)"], ["Mode 4", "raw data, one measurement every 250 ms (manual)"]],
         pins=_p, parts=[part("ccs811_chip", "CCS811 chip", "The air quality sensor chip (manual: CCS811).")],
         gotchas=["Burn-in: take measurements for the first 48 hours before trusting the values. After a long idle or mode change give it a 20 minute run-in (manual).",
                  "Going to a slower mode: switch to mode 0 (idle) for at least 10 minutes first (manual).",
                  "The manual wires 3,3 V and ties WAKE to GND. This board is shown at 3,3 V only, so no Uno wiring is given.",
                  "The manual does not explain the 3v3 pin next to VIN; check the silkscreen on your board before powering it from both."],
         model_notes="Pin order (VIN, 3v3, GND, SDA, SCL, WAKE, RST, INT) is read from the board picture in the manual (page 3, rendered at 6x); the table beneath it uses VCC, GND, SCL, SDA, Wake. Joy-IT publishes no datasheet for this product, so the specs are the operating modes from the manual and the board outline is placed by eye." + CAVEAT,
         sources=[src("SEN-CCS811V1/SEN-CCS811V1_Manual_2024-04-16.pdf", "Joy-IT SEN-CCS811V1 manual", "board picture pin labels, Raspberry Pi wiring table, burn-in and mode description")],
         code=dict(title="Read eCO2 and TVOC", fqbn="arduino:avr:uno", libraries=["Adafruit CCS811 Library"])))

# ---------------------------------------------------------------- 4. SEN-HC-SR501
HCSR_SKETCH = r"""
// Read the HC-SR501 PIR on pin 2. HIGH means motion. The module needs about a minute to settle after power-up.
void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "motion" : "no motion");
  delay(500);
}
"""
_p = [P_("GND", "GND", "gnd", "Ground (board label)."),
      P_("DATA", "DATA", "sig_out", "Digital output, logic level 3 V (datasheet). HIGH on motion.", drives_v=3.0),
      P_("VCC", "VCC", "power", "Supply, 5 V DC (datasheet).", accepts=[5.0, 5.0])]
add("joyit-hc-sr501", "pir_sr501", HCSR_SKETCH,
    "Joy-IT SEN-HC-SR501 PIR motion sensor. Units: mm. Z up, board bottom at z=0.\n"
    "Board 32 x 24 mm and height 23 mm are from the datasheet. The three pins GND, DATA, VCC are the labels in the manual's adjusting pictures. The dome\n"
    "and the two potentiometers are simple shapes placed by eye.",
    32.0, 24.0, [(["GND", "DATA", "VCC"], -2.54, -24 / 2 + 2.6, "x", 1, {"GND": "GND", "DATA": "DATA", "VCC": "VCC"})],
    ['kit.dome("pir_dome", 11.0, 0.0, 3.0, BT, P["white"], 1.0)', box("pot_a", 5.0, 5.0, 4.0, -10.0, -8.0, "amber", 0.2), box("pot_b", 5.0, 5.0, 4.0, -4.0, -8.0, "amber", 0.2)],
    [("pir_lens", 0.0, 3.0, BT + 11.0), ("pot_sensitivity", -10.0, -8.0, BT + 4.0), ("pot_hold", -4.0, -8.0, BT + 4.0)],
    dict(name="Joy-IT SEN-HC-SR501 PIR motion sensor", category="sensor",
         summary="The common HC-SR501 PIR module: adjustable sensitivity and hold time, a digital motion output, 5 V supply.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Coverage", "Max. 7 m (datasheet)"], ["Angle of vision", "< 120 degrees (datasheet)"], ["Supply voltage", "5 V DC (datasheet)"],
                ["Logic level", "3 V (datasheet)"], ["Pulse rate", "Single or multiple (standard) (datasheet)"], ["Dimensions", "32 x 24 x 23 mm (datasheet)"]],
         pins=_p,
         parts=[part("pir_lens", "Fresnel lens", "The white dome that focuses infrared onto the sensor."),
                part("pot_sensitivity", "Sensitivity potentiometer", "Sets the detection sensitivity: lower if you turn it anticlockwise (manual)."),
                part("pot_hold", "Hold time potentiometer", "Sets how long the output stays active after motion; clockwise makes it longer (manual).")],
         gotchas=["The output is a 3 V logic level (datasheet) even though the module is powered from 5 V.",
                  "Two potentiometers: one for sensitivity, one for hold time. Turning clockwise raises sensitivity, and lengthens the hold time (manual).",
                  "There is also a jumper that sets single or multiple pulses (datasheet: pulse rate)."],
         model_notes="Pin order (GND, DATA, VCC) is read from the silkscreen labels in the manual's potentiometer pictures (page 2). Specs and the 32 x 24 x 23 mm size are from the datasheet. The dome and potentiometers are placed by eye." + CAVEAT,
         sources=[src("SEN-HC-SR501/SEN-HC-SR501_Manual_2024-04-16.pdf", "Joy-IT SEN-HC-SR501 manual", "board pictures with GND DATA VCC labels, sensitivity and hold-time potentiometers"),
                  src("SEN-HC-SR501/SEN-HC-SR501-Datasheet-23.09.2020.pdf", "Joy-IT SEN-HC-SR501 datasheet", "specs (7 m, 120 degrees, 5 V DC, 3 V logic, pulse rate, dimensions)")],
         code=dict(title="Read the HC-SR501 on pin 2", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("GND", "GND_1"), W_("DATA", "D2"), W_("VCC", "5V")]))

# ---------------------------------------------------------------- 5. SEN-HX711-01
HX_SKETCH = r"""
// Weigh with the SEN-HX711-01 load cell on pins 2 (DT) and 3 (SCK), as in Joy-IT's wiring table.
// Library: "HX711 Arduino Library" (Bogdan Necula, Andreas Motl). Put a known weight on the cell to find the scale factor.
#include "HX711.h"

const int LOADCELL_DOUT_PIN = 2;
const int LOADCELL_SCK_PIN = 3;
HX711 scale;

void setup() {
  Serial.begin(57600);
  scale.begin(LOADCELL_DOUT_PIN, LOADCELL_SCK_PIN);
  scale.set_scale();
  scale.tare();
}

void loop() {
  Serial.print("raw average: ");
  Serial.println(scale.get_units(10));
  delay(500);
}
"""
_p = [P_("VCC", "VCC", "power", "Supply (manual: 5 V; datasheet supply voltage 2.6 ~ 5.25 V).", accepts=[2.6, 5.25]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("SCK", "SCK", "sig_in", "Serial clock input (manual: Arduino pin 3)."),
      P_("DT", "DT", "sig_out", "Serial data output (manual: Arduino pin 2).", drives_v="vcc"),
      P_("E_POS", "E+", "lead", "Load cell excitation +, red wire (manual table)."),
      P_("E_NEG", "E-", "lead", "Load cell excitation -, black wire (manual table)."),
      P_("A_NEG", "A-", "lead", "Load cell signal -, green wire (manual table)."),
      P_("A_POS", "A+", "lead", "Load cell signal +, white wire (manual table).")]
add("joyit-hx711-01", "load_cell_read", HX_SKETCH,
    "Joy-IT SEN-HX711-01 load cell (1 kg) with HX711 amplifier board. Units: mm. Z up, board bottom at z=0.\n"
    "The amplifier PCB is 34.2 x 20 x 3 mm (datasheet); the four-pin header VCC, GND, SCK, DT is along one edge and the four load cell wires\n"
    "E+, E-, A-, A+ along the other (the cell itself, 80 x 15 x 14.2 mm, is on a 25 cm cable and not drawn). The HX711 chip is placed by eye.",
    34.2, 20.0, bottom_row(["VCC", "GND", "SCK", "DT"], 20.0, {"VCC": "VCC", "GND": "GND", "SCK": "SCK", "DT": "DT"}) +
    [(["E_POS", "E_NEG", "A_NEG", "A_POS"], -3.81, 20 / 2 - 3.0, "x", -1, {"E_POS": "E+", "E_NEG": "E-", "A_NEG": "A-", "A_POS": "A+"})],
    [box("hx711_chip", 5.0, 4.0, 1.5, 8.0, 0.0, "ic", 0.05)], [("hx711_chip", 8.0, 0.0, BT + 1.5)],
    dict(name="Joy-IT SEN-HX711-01 load cell with HX711 amplifier (1 kg)", category="module",
         summary="A 1 kg bar load cell with an HX711 24 bit amplifier board: build a scale with two data wires.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Model", "HX711-01 (datasheet)"], ["Special feature", "Integrated 24 bit A/D-converter (datasheet)"], ["Measuring range", "Up to 1 kg (datasheet)"],
                ["Load cell accuracy", "+-0,02% F.S (datasheet)"], ["Supply voltage", "2.6 ~ 5.25 V (datasheet)"], ["Current consumption", "< 1.5 mA (datasheet)"],
                ["Interface", "Serial; 2-wire (datasheet)"], ["Dimensions PCB", "34.2 x 20 x 3 mm (datasheet)"], ["Dimensions load cell", "80 x 15 x 14.2 mm (datasheet)"],
                ["Cable length", "25 cm (datasheet)"], ["Weight", "33.5 g (datasheet)"]],
         pins=_p, parts=[part("hx711_chip", "HX711", "The 24 bit A/D converter that reads the load cell bridge (datasheet).")],
         gotchas=["The load cell wires go to E+ (red), E- (black), A- (green) and A+ (white) as in the manual's table: swapped signal wires make the reading go negative.",
                  "Mount the cell bolted to a solid base plate on one side and the bearing surface on the other (manual).",
                  "Calibrate with a known weight, ideally half the maximum (manual example). The datasheet range is up to 1 kg.",
                  "The datasheet pin header has four pins; the data is not I2C or SPI but a 2-wire serial protocol."],
         model_notes="Pin order (VCC, GND, SCK, DT, then E+, E-, A-, A+) is the manual's wiring table (page 3). Specs and the sizes are from the datasheet. The chip is placed by eye; the load cell is not modelled." + CAVEAT,
         sources=[src("SEN-HX711-01/SEN-HX711_Manual_2025-02-05.pdf", "Joy-IT SEN-HX711 manual", "Arduino wiring table (VCC, GND, SCK pin 3, DT pin 2, load cell wire colours), calibration sketch"),
                  src("SEN-HX711-01/SEN-HX711-01_Datasheet_2022-12-14.pdf", "Joy-IT SEN-HX711-01 datasheet", "specs (1 kg, 24 bit, 2.6 ~ 5.25 V, 1.5 mA, dimensions, cable, weight)")],
         code=dict(title="Read the HX711 load cell on pins 2 and 3", fqbn="arduino:avr:uno", libraries=["HX711 Arduino Library"]),
         wiring=[W_("VCC", "5V"), W_("GND", "GND_1"), W_("SCK", "D3"), W_("DT", "D2")]))

# ---------------------------------------------------------------- 6. SEN-MAG25N
MAG_SKETCH = r"""
// Switch the SEN-MAG25N electromagnet on for 2.5 s and off for 2.5 s on pin 8 (Joy-IT Arduino example).
void setup() {
  pinMode(8, OUTPUT);
}

void loop() {
  digitalWrite(8, HIGH);
  delay(2500);
  digitalWrite(8, LOW);
  delay(2500);
}
"""
_p = [P_("GND", "GND", "gnd", "Ground."),
      P_("SIG", "SIG", "sig_in", "Control signal: HIGH switches the magnet on, LOW off (datasheet: high and low level signal on the signal pin; manual: Arduino pin 8)."),
      P_("VCC", "VCC", "power", "Supply, 3.3 - 5 V (datasheet voltage supply). Working current < 350 mA at 3.3 V, < 500 mA at 5 V (datasheet).", accepts=[3.3, 5.0])]
add("joyit-mag25n", "magnet_pulse", MAG_SKETCH,
    "Joy-IT SEN-MAG25N electromagnet module (25 N). Units: mm. Z up, board bottom at z=0.\n"
    "Size 46 x 27 x 21 mm is from the datasheet. Pin order GND, SIG, VCC is the board label order in the manual's wiring picture (page 3).\n"
    "The magnet is a cylinder placed by eye.",
    27.0, 46.0, [(["GND", "SIG", "VCC"], -2.54, -46 / 2 + 2.6, "x", 1, {"GND": "GND", "SIG": "SIG", "VCC": "VCC"})],
    ['kit.cyl("magnet_shell", 10.0, 18.0, 0.0, 8.0, BT, P["steel"], 32)'], [("electromagnet", 0.0, 8.0, BT + 18.0)],
    dict(name="Joy-IT SEN-MAG25N electromagnet module", category="output",
         summary="An electromagnet on a driver board: a HIGH level on SIG holds about 2.5 kg of iron at 5 V.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Electromagnet", "pure copper coil on iron core (datasheet)"], ["Adhesive force", "approx. 2.5 kg (with 5V and approx. 2mm iron); approx. 1.5 kg (with 5V and approx. 1mm iron) (datasheet)"],
                ["Voltage supply", "3.3 - 5 V (datasheet)"], ["Working current", "< 350 mA @ 3.3 V; < 500 mA @ 5 V (datasheet)"],
                ["Mounting screw of the magnet", "M4 (datasheet)"], ["Dimensions", "46 x 27 x 21 mm (datasheet)"]],
         pins=_p, parts=[part("electromagnet", "Electromagnet", "The copper coil on an iron core in an iron shell.")],
         gotchas=["The datasheet lists the pins as GND, VCC, SIG, but the manual's board picture and table show GND, SIG, VCC: follow the labels printed on your board.",
                  "It draws up to 500 mA at 5 V (datasheet), more than an Uno pin can supply: power VCC from the board's supply, not from a signal pin.",
                  "It has some rest magnetism even when switched off (datasheet special features).",
                  "The adhesive force depends on the iron: about 2.5 kg on 2 mm iron, about 1.5 kg on 1 mm iron at 5 V (datasheet)."],
         model_notes="Pin order (GND, SIG, VCC) is read from the board picture and wiring table in the manual (page 3); the datasheet text lists GND, VCC, SIG. Specs and the 46 x 27 x 21 mm size are from the datasheet. The magnet is placed by eye." + CAVEAT,
         sources=[src("SEN-MAG25N/SEN-MAG25N_Manual_2024-12-20.pdf", "Joy-IT SEN-MAG25N manual", "Arduino wiring picture and table (GND, SIG pin 8, VCC 5 V)"),
                  src("SEN-MAG25N/Datasheet%20SEN-MAG25N_2024-09-05.pdf", "Joy-IT SEN-MAG25N datasheet", "specs (adhesive force, 3.3 - 5 V, working current, M4, dimensions)")],
         code=dict(title="Pulse the electromagnet on pin 8", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("GND", "GND_1"), W_("SIG", "D8"), W_("VCC", "5V")]))

# ---------------------------------------------------------------- 7. SEN-MPU6050
MPU_SKETCH = r"""
// Read raw accelerometer, temperature and gyro registers from the SEN-MPU6050 over I2C (address 0x68, or 0x69 with AD0 to 3.3 V).
// Register map from the MPU-6050 chip: PWR_MGMT_1 = 0x6B, data starts at ACCEL_XOUT_H = 0x3B.
#include <Wire.h>

const int ADDR = 0x68;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  Wire.beginTransmission(ADDR);
  Wire.write(0x6B);
  Wire.write(0);                  // wake the chip up
  Wire.endTransmission(true);
}

void loop() {
  Wire.beginTransmission(ADDR);
  Wire.write(0x3B);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, 14, true);
  int16_t v[7];
  for (int i = 0; i < 7; i++) {
    v[i] = (Wire.read() << 8) | Wire.read();
  }
  Serial.print("accel ");
  Serial.print(v[0]);
  Serial.print(' ');
  Serial.print(v[1]);
  Serial.print(' ');
  Serial.print(v[2]);
  Serial.print("  temp ");
  Serial.print(v[3] / 340.0 + 36.53);
  Serial.print("  gyro ");
  Serial.print(v[4]);
  Serial.print(' ');
  Serial.print(v[5]);
  Serial.print(' ');
  Serial.println(v[6]);
  delay(300);
}
"""
_p = [P_("VCC", "VCC", "power", "Supply voltage (3,3 - 5 V DC) (manual pin overview).", accepts=[3.3, 5.0]),
      P_("GND", "GND", "gnd", "Supply voltage reference potential (manual pin overview)."),
      P_("SCL", "SCL", "io", "I2C clock line (3,3 V logic) (manual pin overview)."),
      P_("SDA", "SDA", "io", "I2C data line (3,3 V logic) (manual pin overview)."),
      P_("XDA", "XDA", "io", "External I2C data line (3,3 V logic) (manual pin overview)."),
      P_("XCL", "XCL", "io", "External I2C clock line (3,3 V logic) (manual pin overview)."),
      P_("AD0", "AD0", "sig_in", "I2C address pin: connect it to 3.3 V to change the address from 0x68 to 0x69 (manual pin overview)."),
      P_("INT", "INT", "sig_out", "Interrupt output pin (3,3 V logic) (manual pin overview).", drives_v=3.3)]
add("joyit-mpu6050", "mpu6050_raw", MPU_SKETCH,
    "Joy-IT SEN-MPU6050 gyroscope and accelerometer module. Units: mm. Z up, board bottom at z=0.\n"
    "Board 25 x 20 mm (height 7 mm) is from the datasheet. The eight pins VCC, GND, SCL, SDA, XDA, XCL, AD0, INT are the manual's pin overview\n"
    "(page 2) and its picture. The chip is a simple box placed by eye.",
    25.0, 20.0, bottom_row(["VCC", "GND", "SCL", "SDA", "XDA", "XCL", "AD0", "INT"], 20.0, {k: k for k in ["VCC", "GND", "SCL", "SDA", "XDA", "XCL", "AD0", "INT"]}),
    [box("mpu6050_chip", 4.0, 4.0, 1.0, 3.0, 2.0, "ic", 0.05)], [("mpu6050_chip", 3.0, 2.0, BT + 1.0)],
    dict(name="Joy-IT SEN-MPU6050 gyroscope and accelerometer module", category="sensor",
         summary="A 6-axis (3 acceleration, 3 gyroscope) motion sensor module on I2C with a regulator and an address pin.",
         interfaces=["I2C"], camera=CAM,
         specs=[["Module chip", "MPU6050 (datasheet)"], ["Axes", "3 acceleration and 3 gyroscope axes (datasheet)"], ["Degrees of Freedom", "6 DOF (simultaneous) (datasheet)"],
                ["Voltage Supply", "3,3 -5 V (DC) (datasheet)"], ["Logic level", "3,3 V (DC) (datasheet)"], ["Voltage regulation", "Low-Dropout Regulator (datasheet)"],
                ["Interface", "I2C (datasheet)"], ["Dimensions", "25 x 20 x 7 mm (datasheet)"], ["Number of pins", "8 (datasheet)"], ["Pin spacing", "2.54 mm (datasheet)"],
                ["Accelerometer range", "+-2, +-4, +-8, +-16 g (datasheet)"], ["Gyroscope range", "+-250, +-500, +-1000, +-2000 deg/s (datasheet)"],
                ["Temperature sensor measuring range", "-40 to 85 C (datasheet)"], ["I2C address", "0x68 or 0x69 with the AD0 pin (datasheet)"]],
         pins=_p, parts=[part("mpu6050_chip", "MPU6050", "The 6-axis motion sensor chip (datasheet).")],
         gotchas=["The logic level is 3,3 V (datasheet), even though VCC accepts 3,3 - 5 V through the regulator. A 5 V Uno's I2C lines are above that level: use a level shifter or a 3.3 V board. No Uno wiring is given here.",
                  "AD0 changes the address from 0x68 to 0x69 when connected to 3.3 V, so two sensors can share a bus (manual and datasheet).",
                  "XDA and XCL are for an external I2C device behind the chip; leave them open for normal use.",
                  "Sensitivity depends on the range you set: 16384 LSB/g at +-2 g down to 2048 LSB/g at +-16 g (datasheet)."],
         model_notes="Pin order (VCC, GND, SCL, SDA, XDA, XCL, AD0, INT) is the manual's pin overview table and picture (page 2). Specs and the 25 x 20 x 7 mm size are from the datasheet. The chip is placed by eye." + CAVEAT,
         sources=[src("SEN-MPU6050/SEN-MPU6050_Manual_2024-04-15.pdf", "Joy-IT SEN-MPU6050 manual", "pin overview table and picture, AD0 address note"),
                  src("SEN-MPU6050/SEN-MPU6050_Datasheet_2021-11-04.pdf", "Joy-IT SEN-MPU6050 datasheet", "specs (MPU6050, 3,3 -5 V, 3,3 V logic, ranges, sensitivity, dimensions)")],
         code=dict(title="Read raw MPU6050 values over I2C", fqbn="arduino:avr:uno", libraries=[])))

# ---------------------------------------------------------------- 8. SEN-Moisture
SOIL_SKETCH = r"""
// Read the SEN-Moisture soil probe on A0. A higher voltage means wetter soil (Joy-IT manual).
// The probes corrode if left in damp soil for a long time: power the module only while measuring.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 = ");
  Serial.print(raw);
  Serial.print("  (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.println(" V)");
  delay(1000);
}
"""
_p = [P_("GND", "GND", "gnd", "Ground (datasheet connector pin 1: GND)."),
      P_("VCC", "VCC", "power", "Supply, 3.3 / 5 Volts (datasheet connector pin 2: VCC).", accepts=[3.3, 5.0]),
      P_("NC", "NC", "nc", "Not connected (datasheet connector pin 3)."),
      P_("SIG", "SIG", "analog", "Signal: analog output of 0 - 4.2 volts, rising with soil moisture (datasheet connector pin 4).")]
add("joyit-moisture", "soil_moisture", SOIL_SKETCH,
    "Joy-IT SEN-Moisture soil moisture sensor. Units: mm. Z up, board bottom at z=0.\n"
    "Size 82 x 20 x 10 mm is from the datasheet. The four-pin JST connector pins GND, VCC, NC, SIG follow the datasheet numbering 1-4; the connector is shown\n"
    "as a header at the top. The two probe fingers are flat boxes placed by eye.",
    20.0, 82.0, [(["GND", "VCC", "NC", "SIG"], -3.81, 82 / 2 - 3.0, "x", -1, {"GND": "GND", "VCC": "VCC", "NC": "NC", "SIG": "SIG"})],
    [box("probe_a", 6.0, 55.0, 0.2, -5.0, -12.0, "gold", 0.0), box("probe_b", 6.0, 55.0, 0.2, 5.0, -12.0, "gold", 0.0)],
    [("probes", 0.0, -12.0, BT + 0.2)],
    dict(name="Joy-IT SEN-Moisture soil moisture sensor", category="sensor",
         summary="A resistive soil moisture probe with two long exposed pads. More water gives lower resistance and a higher output voltage.",
         interfaces=["Analog"], camera=[40, 40, 70],
         specs=[["Voltage supply", "3.3 / 5 Volts (datasheet)"], ["Voltage output signal", "0 -4.2 Volts (datasheet)"], ["Current", "0- 35 mA (datasheet)"],
                ["Dimensions", "82 x 20 x 10 mm (datasheet)"], ["Color of board", "Black (datasheet)"], ["Connector", "4-pin JST plug female (datasheet)"]],
         pins=_p, parts=[part("probes", "Probe pads", "The two long exposed pads that act as the probe (manual).")],
         gotchas=["If the probes sit in damp soil for a long time the contacts may corrode (manual): switch the supply on only for a measurement.",
                  "The signal is analog: use an analog input on an Arduino, or an ADC such as the KY-053 on a Raspberry Pi (manual).",
                  "The connector is a 4-pin JST with a not-connected pin 3: do not wire it as a 3-pin sensor."],
         model_notes="Pin order (GND, VCC, NC, SIG) is the datasheet's connector pin list (1 GND, 2 VCC, 3 NC, 4 SIG) and the manual's wiring table (page 2). Specs and the 82 x 20 x 10 mm size are from the datasheet. The probes are placed by eye." + CAVEAT,
         sources=[src("SEN-Moisture/SEN-Moisture-Manual.pdf", "Joy-IT SEN-Moisture manual", "wiring table (GND pin 1, VCC pin 2, NC pin 3, Signal pin 4), probe behaviour, corrosion note"),
                  src("SEN-Moisture/Datasheet%20SEN-Moisture.pdf", "Joy-IT SEN-Moisture datasheet", "specs (3.3 / 5 volts, 0 - 4.2 volts, 35 mA, 82 x 20 x 10 mm, 4-pin JST)")],
         code=dict(title="Read the soil probe on A0", fqbn="arduino:avr:uno", libraries=[]),
         wiring=[W_("GND", "GND_1"), W_("VCC", "5V"), W_("SIG", "A0")]))

# ---------------------------------------------------------------- 9. SEN-BME680
BME_SKETCH = r"""
// Read the SEN-BME680 over I2C (default address 0x77) with the Adafruit BME680 library (Joy-IT manual).
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include "Adafruit_BME680.h"

Adafruit_BME680 bme;

void setup() {
  Serial.begin(9600);
  if (!bme.begin(0x77)) {
    Serial.println("BME680 not found");
    while (true) {
    }
  }
}

void loop() {
  if (!bme.performReading()) {
    Serial.println("Reading failed");
    return;
  }
  Serial.print("T ");
  Serial.print(bme.temperature);
  Serial.print(" C, RH ");
  Serial.print(bme.humidity);
  Serial.print(" %, P ");
  Serial.print(bme.pressure / 100.0);
  Serial.print(" hPa, gas ");
  Serial.print(bme.gas_resistance / 1000.0);
  Serial.println(" kOhm");
  delay(2000);
}
"""
_p = [P_("VCC", "VCC", "power", "Supply (manual: 5 V from the Arduino in both wiring pictures).", accepts=[5.0, 5.0]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("SCL", "SCL", "io", "I2C clock (Uno A5); in SPI mode the clock (Uno D13) (manual tables)."),
      P_("SDA", "SDA", "io", "I2C data (Uno A4); in SPI mode MOSI (Uno D11) (manual tables)."),
      P_("SD0", "SD0", "io", "I2C address select: connected to GND it gives address 0x76, otherwise 0x77; in SPI mode the data out (Uno D12) (manual)."),
      P_("CS", "CS", "sig_in", "SPI chip select (Uno D10) (manual SPI table).")]
add("joyit-bme680", "bme680_read", BME_SKETCH,
    "Joy-IT SEN-BME680 4-in-1 air quality sensor board. Units: mm. Z up, board bottom at z=0.\n"
    "The manual gives no board size, so the 20 x 18 mm outline is placed by eye. The six-pin header VCC, GND, SCL, SDA, SD0, CS is the order of the\n"
    "labels in the manual's SPI table and picture.",
    20.0, 18.0, bottom_row(["VCC", "GND", "SCL", "SDA", "SD0", "CS"], 18.0, {k: k for k in ["VCC", "GND", "SCL", "SDA", "SD0", "CS"]}),
    [box("bme680_can", 3.0, 3.0, 1.0, 0.0, 2.0, "tin", 0.05)], [("bme680_chip", 0.0, 2.0, BT + 1.0)],
    dict(name="Joy-IT SEN-BME680 4-in-1 air quality sensor", category="sensor",
         summary="A Bosch BME680 board: temperature, humidity, pressure and a gas (VOC) reading, over I2C or SPI.",
         interfaces=["I2C", "SPI"], camera=CAM,
         specs=[["Sensor", "BME680 from Bosch (manual)"], ["Measures", "temperature, humidity, air pressure and VOCs (manual)"],
                ["Default I2C address", "0x77, 0x76 with SD0 to GND (manual)"], ["Interfaces", "I2C and SPI (manual)"]],
         pins=_p, parts=[part("bme680_chip", "BME680", "The Bosch environmental sensor can.")],
         gotchas=["The default I2C address is 0x77. Connect SD0 to GND to change it to 0x76 (manual).",
                  "The manual says the English manual was automatically translated: check the wiring tables against the picture on your board.",
                  "The manual wires 5 V to VCC on an Arduino. The gas reading is only a resistance: the Adafruit library gives the value, not an air quality index.",
                  "In SPI mode the SDA pin is MOSI, SCL is the clock and SD0 is the data out (manual SPI table)."],
         model_notes="Pin order (VCC, GND, SCL, SDA, SD0, CS) is the manual's SPI wiring table (page 4); the I2C table is the first four. Joy-IT publishes no datasheet for this product, so the specs are the manual's text, and the board outline is placed by eye." + CAVEAT,
         sources=[src("SEN-BME680/SEN-BME680_Manual-EN_2026-04-17.pdf", "Joy-IT SEN-BME680 manual (EN)", "I2C and SPI wiring tables, address change, sensor description")],
         code=dict(title="Read the BME680 at 0x77", fqbn="arduino:avr:uno", libraries=["Adafruit BME680 Library", "Adafruit Unified Sensor"]),
         wiring=[W_("VCC", "5V"), W_("GND", "GND_1"), W_("SCL", "SCL"), W_("SDA", "SDA")]))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
