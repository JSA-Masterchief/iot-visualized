"""Batch: Joy-IT modules, part 6 (round 15, group joyit).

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


# ---------------------------------------------------------------- 1-6. The MQ gas sensor modules (same pins, own datasheet each)
MQ_SKETCH = r"""
// Read the SEN-__M__ gas sensor module: analog output on A0, digital threshold output on pin 2.
// The sensor needs a warm-up phase before the readings mean anything (Joy-IT datasheet) and it gets hot in use.
const int DOUT_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(DOUT_PIN, INPUT);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 = ");
  Serial.print(raw);
  Serial.print(" (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.print(" V), D0 = ");
  Serial.println(digitalRead(DOUT_PIN));
  delay(500);
}
"""
MQ_MANUAL = "SEN-MQ_Manual_2024-12-20.pdf"


def mq(cid, code, gas, ds_file, W, H, hgt, specs, summary):
    _p = [P_("VCC", "VCC", "power", "Supply, 5 V (datasheet pin list: voltage supply 5 V).", accepts=[5.0, 5.0]),
          P_("GND", "GND", "gnd", "Ground (datasheet pin list)."),
          P_("AOUT", "AOUT", "analog", "Analog output (datasheet pin list). It rises with the gas concentration."),
          P_("DOUT", "DOUT", "sig_out", "Digital output (datasheet pin list); the threshold is set with the potentiometer (manual).", drives_v="vcc")]
    add(cid, f"read_{code.lower()}", MQ_SKETCH.replace("__M__", code),
        f"Joy-IT SEN-{code} {gas} gas sensor module. Units: mm. Z up, board bottom at z=0.\n"
        f"Outline {W} x {H} mm and height {hgt} mm are the datasheet dimensions (the datasheet does not say which of the three is which; width and length are\n"
        "placed by eye). Pin order is the datasheet pin list (VCC, GND, AOUT, DOUT). The sensor can and the potentiometer are simple shapes placed by eye.",
        float(W), float(H), [(["VCC", "GND", "AOUT", "DOUT"], -3.81, -H / 2 + 2.6, "x", 1, {"VCC": "VCC", "GND": "GND", "AOUT": "AOUT", "DOUT": "DOUT"})],
        ['kit.cyl("mq_can", 7.0, 11.0, 0.0, 6.0, BT, P["tin"], 32)', box("pot", 6.5, 6.5, 4.0, 0.0, -8.0, "pcb_blue", 0.2)],
        [("gas_sensor", 0.0, 6.0, BT + 11.0), ("pot_threshold", 0.0, -8.0, BT + 4.0)],
        dict(name=f"Joy-IT SEN-{code} {gas} gas sensor module", category="sensor", summary=summary,
             interfaces=["Analog", "Digital"], camera=CAM, specs=specs + [["Supply voltage", "5 V (datasheet)"]],
             pins=_p,
             parts=[part("gas_sensor", f"{code[:2]}-{code[2:]} sensor", "The metal-capped gas sensing element with a small heater inside."),
                    part("pot_threshold", "Sensitivity potentiometer", "The potentiometer that sets the trigger level of the digital output (manual).")],
             gotchas=["The sensor needs a warm-up phase before it gives accurate readings, and it gets hot while in use (datasheet caution).",
                      "The analog value is not a ppm number: convert it with the sensitivity curve in the datasheet and calibrate in clean air.",
                      "The pin assignment may differ between the individual MQ sensors: follow the labels printed on your board (manual).",
                      "On a Raspberry Pi you need an ADC and a 3 V to 5 V logic level converter (the manual uses COM-KY053 and COM-KY051)."],
             model_notes=f"Pin order (VCC, GND, AOUT, DOUT) is the datasheet's pin list; the manual's wiring picture shows no readable board labels. Specs and the dimensions are from the datasheet. The sensor can and potentiometer are placed by eye." + CAVEAT,
             sources=[src(f"{ds_file.split('_')[0]}/{ds_file}", f"Joy-IT SEN-{code} datasheet", "pin list (VCC, GND, AOUT, DOUT), range, specs, dimensions"),
                      src(f"SEN-MQ2/{MQ_MANUAL}", "Joy-IT SEN-MQ combination manual", "warm-up note, potentiometer, wiring of VCC, GND, D0, A0")],
             code=dict(title=f"Read the {code[:2]}-{code[2:]} analog and digital outputs", fqbn="arduino:avr:uno", libraries=[]),
             wiring=[W_("VCC", "5V"), W_("GND", "GND_1"), W_("AOUT", "A0"), W_("DOUT", "D2")]))


mq("joyit-mq3", "MQ3", "alcohol", "SEN-MQ3_Datasheet_2023-09-26.pdf", 32, 20, 22,
   [["Measurement range", "100 - 1000 ppm (datasheet)"], ["Measurable substances", "Ethan, alcohol over the concentration of hydrogen (datasheet)"],
    ["Response time", "< 1 s (datasheet)"], ["Heating current / voltage", "<= 150 mA, 5 +-0,2 / 1,5 +-0,1 V (datasheet)"],
    ["Heating energy power", "750mW (datasheet)"], ["Dimensions", "32 x 20 x 22 mm (datasheet)"]],
   "An analog alcohol (ethanol) sensor module with an adjustable digital alarm output, used for example in breath alcohol testers. The sensor heats itself.")
mq("joyit-mq4", "MQ4", "methane and CNG", "SEN-MQ4_Datasheet_2021-02-08.pdf", 52, 20, 18,
   [["Measurement range", "300 - 10'000 ppm (datasheet)"], ["Measurable substances", "Compressed natural gas (CNG) methane (CH4) (datasheet)"],
    ["Response time", "<= 10 s (datasheet)"], ["Recovery time", "<= 30 s (datasheet)"], ["Heating current", "<= 180 mA (datasheet)"],
    ["Heating resistance, power", "31 +- 3 Ohm; <= 900 mW (datasheet)"], ["Working temperature", "-20 - 55 C (datasheet)"], ["Dimensions", "52 x 20 x 18 mm (datasheet)"]],
   "An analog methane and compressed natural gas sensor module with an adjustable digital alarm output. The sensor heats itself.")
mq("joyit-mq5", "MQ5", "natural gas (LPG)", "SEN-MQ5_Datasheet_2023-09-26.pdf", 52, 20, 18,
   [["Measurement range", "50 - 10'000 ppm (datasheet)"], ["Measurable substances", "Liquefied petrol gas (LPG), propane, methane, butane and other natural gases (datasheet)"],
    ["Response time", "<= 10 s (datasheet)"], ["Recovery time", "<= 30 s (datasheet)"], ["Load resistance", "1,5 KOhm (datasheet)"],
    ["Resistance in clean air", "<=4000 kOhm (datasheet)"], ["Sensitivity", ">= 4 (in 1000ppm C4H10) (datasheet)"], ["Dimensions", "52 x 20 x 18 mm (datasheet)"]],
   "An analog natural gas (LPG, propane, methane, butane) sensor module with an adjustable digital alarm output. The sensor heats itself.")
mq("joyit-mq6", "MQ6", "liquefied petroleum gas", "SEN-MQ6_Datasheet_2023-09-26.pdf", 32, 20, 22,
   [["Measurement range", "300 - 10'000 ppm (datasheet)"], ["Measurable substances", "Liquefied petrol gas (LPG), propane, methane, butane and other combustible gas (datasheet)"],
    ["Heating voltage", "5.0 V +- 0.2 V (datasheet)"], ["Heating resistance", "31 Ohm +-3 Ohm (room temp.) (datasheet)"], ["Heating power", "<= 900 mW (datasheet)"],
    ["Surface resistance of sensitive material", "2 -20 KOhm in 2000ppm LPG (datasheet)"], ["Operation temperature", "-10 - 50 C (datasheet)"], ["Dimensions", "32 x 20 x 22 mm (datasheet)"]],
   "An analog liquefied petroleum gas (LPG) sensor module with an adjustable digital alarm output. The sensor heats itself.")
mq("joyit-mq8", "MQ8", "hydrogen", "SEN-MQ8_Datasheet-EN_2025-08-25.pdf", 52, 20, 18,
   [["Measurement range", "100 - 1000 ppm (datasheet)"], ["Measurable substances", "Hydrogen (H2), diverse hydrogenous gases (datasheet)"], ["Dimensions", "52 x 20 x 18 mm (datasheet)"]],
   "An analog hydrogen gas sensor module with an adjustable digital alarm output. The sensor heats itself.")
mq("joyit-mq135", "MQ135", "air quality", "SEN-MQ135_Datasheet_2023-09-26.pdf", 52, 20, 18,
   [["Measurement range", "10 - 1000 ppm (datasheet)"], ["Measurable substances", "Benzene, ammonia, sulfide, smoke, nitrogen oxides and other air pollution (datasheet)"],
    ["Detection range ammonia (NH3)", "10 - 300 ppm (datasheet)"], ["Detection range alcohol, benzene", "10 - 1000 ppm (datasheet)"],
    ["Heating voltage", "5.0 V +- 0.2 V (datasheet)"], ["Heating resistance", "31 Ohm +-3 Ohm (room temp.) (datasheet)"], ["Heating power", "<= 900 mW (datasheet)"],
    ["Operation temperature", "-10 - 45 C (datasheet)"], ["Dimensions", "52 x 20 x 18 mm (datasheet)"]],
   "An analog air quality sensor module (benzene, ammonia, alcohol, smoke) with an adjustable digital alarm output. The sensor heats itself.")

# ---------------------------------------------------------------- 7. SEN-MMA8452Q
MMA_SKETCH = r"""
// Read the X, Y, Z acceleration of the SEN-MMA8452Q over I2C (address 0x1D as in Joy-IT's example, range +-2 g, 12 bit).
// The chip runs at 1,95 - 3,6 V: use a 3.3 V board (or level shifting on SDA/SCL).
#include <Wire.h>

const int ADDR = 0x1D;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  Wire.beginTransmission(ADDR);
  Wire.write(0x2A);      // control register
  Wire.write(0x01);      // active mode
  Wire.endTransmission();
}

void loop() {
  Wire.beginTransmission(ADDR);
  Wire.write(0x00);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, 7);
  if (Wire.available() == 7) {
    Wire.read();         // status
    int v[3];
    for (int i = 0; i < 3; i++) {
      int hi = Wire.read();
      int lo = Wire.read();
      v[i] = ((hi << 8) | lo) >> 4;
      if (v[i] > 2047) v[i] -= 4096;
    }
    Serial.print(v[0]);
    Serial.print(' ');
    Serial.print(v[1]);
    Serial.print(' ');
    Serial.println(v[2]);
  }
  delay(300);
}
"""
_p = [P_("GND", "GND", "gnd", "Ground (manual wiring table)."),
      P_("VCC", "VCC", "power", "Supply: datasheet supply voltage 1,95 - 3,6 V; the manual uses 3v3.", accepts=[1.95, 3.6]),
      P_("SDA", "SDA", "io", "I2C data (manual wiring table)."),
      P_("SCL", "SCL", "sig_in", "I2C clock (manual wiring table)."),
      P_("INT2", "INT2", "sig_out", "Programmable interrupt output 2 (datasheet: two programmable interrupt pins).", drives_v=3.3),
      P_("INT1", "INT1", "sig_out", "Programmable interrupt output 1.", drives_v=3.3)]
add("joyit-mma8452q", "mma8452q_read", MMA_SKETCH,
    "Joy-IT SEN-MMA8452Q 3-axis digital acceleration sensor. Units: mm. Z up, board bottom at z=0.\n"
    "Board 35 x 20 mm and height 7 mm are from the datasheet. Six-pin header GND, VCC, SDA, SCL, INT2, INT1 as read from the board in the manual picture\n"
    "(page 2, rendered at 7x and rotated). The chip is a simple box placed by eye.",
    35.0, 20.0, bottom_row(["GND", "VCC", "SDA", "SCL", "INT2", "INT1"], 20.0, {k: k for k in ["GND", "VCC", "SDA", "SCL", "INT2", "INT1"]}),
    [box("mma8452q_chip", 3.0, 3.0, 1.0, 6.0, 2.0, "ic", 0.05)], [("mma8452q_chip", 6.0, 2.0, BT + 1.0)],
    dict(name="Joy-IT SEN-MMA8452Q 3-axis acceleration sensor", category="sensor",
         summary="A 3-axis digital accelerometer with +-2 g, +-4 g, +-8 g ranges, I2C and two interrupt pins, for 3.3 V systems.",
         interfaces=["I2C"], camera=CAM,
         specs=[["Dynamic measurement", "+- 2g, +- 4g, +- 8g (datasheet)"], ["Output data range (ODR)", "1,56 Hz - 800 Hz (datasheet)"],
                ["Supply voltage", "1,95 - 3,6 V (datasheet)"], ["Interface voltage", "1,6 - 3.6 V (datasheet)"], ["Digital output", "12 Bit and 8 Bit (datasheet)"],
                ["I2C interface frequency", "2,25 MHz with 4.7 kOhm Pullup (datasheet)"], ["Current", "80 uA - 165 uA (datasheet)"],
                ["Noise", "99 ug/sqrt(Hz) (datasheet)"], ["Dimensions", "35 x 20 x 07 mm (datasheet)"]],
         pins=_p, parts=[part("mma8452q_chip", "MMA8452Q", "The 3-axis MEMS accelerometer chip (datasheet).")],
         gotchas=["Supply is 1,95 - 3,6 V and the interface voltage 1,6 - 3.6 V (datasheet): do not connect it to an Uno's 5 V lines. No Uno wiring is given here.",
                  "The silkscreen in the manual's picture reads INT1 and INT2 (printed upside down); there are two programmable interrupt pins.",
                  "Joy-IT's example reads the chip at address 0x1D (manual code).",
                  "The datasheet names the part MMA8452Q, with typos MMA8352Q and MAA8452Q in the text: all the same sensor."],
         model_notes="Pin order (GND, VCC, SDA, SCL, INT2, INT1) is read from the board picture in the manual (page 2, rendered at 7x and rotated). Specs and the 35 x 20 x 7 mm size are from the datasheet. The chip is placed by eye." + CAVEAT,
         sources=[src("SEN-MMA8452Q/SEN-MMA8452Q_Manual_2024-04-16.pdf", "Joy-IT SEN-MMA8452Q manual", "board picture pin labels, Raspberry Pi wiring table, I2C address 0x1D in the example"),
                  src("SEN-MMA8452Q/SEN-MMA8452Q_Datasheet_2026-11-19.pdf", "Joy-IT SEN-MMA8452Q datasheet", "specs (ranges, ODR, supply, interface voltage, current, noise, dimensions)")],
         code=dict(title="Read X, Y, Z from the MMA8452Q", fqbn="arduino:avr:uno", libraries=[])))

# ---------------------------------------------------------------- 8. SEN-IR-TEMP
IRT_SKETCH = r"""
// Read ambient and object temperature from the SEN-IR-TEMP (MLX90614) with the Adafruit MLX90614 library.
#include <Wire.h>
#include <Adafruit_MLX90614.h>

Adafruit_MLX90614 mlx = Adafruit_MLX90614();

void setup() {
  Serial.begin(9600);
  if (!mlx.begin()) {
    Serial.println("MLX90614 not found");
    while (true) {
    }
  }
}

void loop() {
  Serial.print("Ambient = ");
  Serial.print(mlx.readAmbientTempC());
  Serial.print(" C, object = ");
  Serial.print(mlx.readObjectTempC());
  Serial.println(" C");
  delay(500);
}
"""
_p = [P_("VIN", "VIN", "power", "Supply (manual: 5 V on an Arduino, 3,3 V on a Raspberry Pi; datasheet operating voltage 3.3 - 5 V).", accepts=[3.3, 5.0]),
      P_("GND", "GND", "gnd", "Ground."),
      P_("SCL", "SCL", "sig_in", "I2C clock (manual: Arduino SCL, D19)."),
      P_("SDA", "SDA", "io", "I2C data (manual: Arduino SDA, D18).")]
add("joyit-ir-temp", "mlx90614_read", IRT_SKETCH,
    "Joy-IT SEN-IR-TEMP infrared thermometer module (MLX90614). Units: mm. Z up, board bottom at z=0.\n"
    "Board 24 x 12 mm and height 8 mm are from the datasheet. Pin order VIN, GND, SCL, SDA is the manual's Arduino wiring table. The sensor can\n"
    "is a simple cylinder placed by eye.",
    24.0, 12.0, bottom_row(["VIN", "GND", "SCL", "SDA"], 12.0, {"VIN": "VIN", "GND": "GND", "SCL": "SCL", "SDA": "SDA"}),
    ['kit.cyl("mlx_can", 4.2, 5.0, 4.0, 1.5, BT, P["tin"], 24)'], [("ir_sensor", 4.0, 1.5, BT + 5.0)],
    dict(name="Joy-IT SEN-IR-TEMP infrared thermometer module (MLX90614)", category="sensor",
         summary="A non-contact infrared thermometer: it reads the temperature of an object it points at, and the ambient temperature, over I2C.",
         interfaces=["I2C"], camera=CAM,
         specs=[["Sensor", "MLX90614 (datasheet)"], ["Operating voltage", "3.3 - 5 V (datasheet)"], ["Current consumption", "1.0 - 2.5 mA (datasheet)"],
                ["Measuring range (environment)", "-40 C to 125 C (datasheet)"], ["Measuring range (object)", "-70 C to 380 C (datasheet)"],
                ["Accuracy", "0.5 C (0 C to 50 C) (datasheet)"], ["Interface", "I2C (datasheet)"], ["Dimensions", "24 x 12 x 8 mm (datasheet)"], ["Weight", "2 g (datasheet)"]],
         pins=_p, parts=[part("ir_sensor", "MLX90614 sensor", "The infrared thermopile sensor in a metal can.")],
         gotchas=["It measures the average temperature of everything in its field of view, not a single point.",
                  "The manual wires the VIN pin to 5 V on an Arduino and 3,3 V on a Raspberry Pi: both are inside the 3.3 - 5 V datasheet range.",
                  "The accuracy of 0.5 C holds only between 0 C and 50 C (datasheet)."],
         model_notes="Pin order (VIN, GND, SCL, SDA) is the manual's Arduino wiring table (page 3). Specs and the 24 x 12 x 8 mm size are from the datasheet. The sensor can is placed by eye." + CAVEAT,
         sources=[src("SEN-IR-TEMP/SEN-IR-TEMP_Manual_2024-04-15.pdf", "Joy-IT SEN-IR-TEMP manual", "Arduino and Raspberry Pi wiring tables (VIN, GND, SCL, SDA), library"),
                  src("SEN-IR-TEMP/SEN-IR-TEMP_Datasheet_2022-07-15.pdf", "Joy-IT SEN-IR-TEMP datasheet", "specs (MLX90614, 3.3 - 5 V, 1.0 - 2.5 mA, ranges, accuracy, dimensions)")],
         code=dict(title="Read the MLX90614 temperatures", fqbn="arduino:avr:uno", libraries=["Adafruit MLX90614 Library"]),
         wiring=[W_("VIN", "5V"), W_("GND", "GND_1"), W_("SCL", "SCL"), W_("SDA", "SDA")]))

# ---------------------------------------------------------------- 9. SBC-OLED01
OLED1_SKETCH = r"""
// Show text on the SBC-OLED01 (0.96 inch, SSD1306, I2C address 0x3C) with the Adafruit SSD1306 library.
// The display has 3,3 V logic: with a 5 V Uno Joy-IT's manual puts a COM-KY051VT level shifter on SDA and SCL.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 display(128, 64, &Wire, -1);

void setup() {
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("Joy-IT SBC-OLED01");
  display.display();
}

void loop() {
}
"""
_p = [P_("GND", "GND", "gnd", "Ground (manual wiring table)."),
      P_("VCC", "VCC", "power", "Supply, 3,3 - 5 V (datasheet operating voltage).", accepts=[3.3, 5.0]),
      P_("SCL", "SCL", "sig_in", "I2C clock, 3,3 V logic (datasheet logic level 3,3 V)."),
      P_("SDA", "SDA", "io", "I2C data, 3,3 V logic.")]
add("joyit-oled01", "oled096_hello", OLED1_SKETCH,
    "Joy-IT SBC-OLED01 0.96 inch I2C OLED display (SSD1306). Units: mm. Z up, board bottom at z=0.\n"
    "Board 27.4 x 27.8 mm and height 11.2 mm are from the datasheet. Four-pin header GND, VCC, SCL, SDA is the order of the manual's wiring table.\n"
    "The glass panel is a simple box placed by eye.",
    27.4, 27.8, bottom_row(["GND", "VCC", "SCL", "SDA"], 27.8, {"GND": "GND", "VCC": "VCC", "SCL": "SCL", "SDA": "SDA"}),
    [box("oled_panel", 24.0, 14.0, 1.2, 0.0, 2.0, "ic", 0.1)], [("oled_panel", 0.0, 2.0, BT + 1.2)],
    dict(name="Joy-IT SBC-OLED01 0.96 inch I2C OLED display (SSD1306)", category="display",
         summary="A 0.96 inch 128 x 64 blue-on-black OLED with an SSD1306 controller and I2C, on a four-pin header.",
         interfaces=["I2C"], camera=CAM,
         specs=[["Display size", "0.96 inch (datasheet)"], ["Resolution", "128 x 64 pixel (datasheet)"], ["Chip", "SSD1306 (datasheet)"], ["Interface", "I2C (datasheet)"],
                ["Operating voltage", "3,3 - 5 V (datasheet)"], ["Logic level", "3,3 V (datasheet)"], ["I2C address", "0x3C as delivered, 0x3D by resoldering (datasheet)"],
                ["Display color", "Blue (datasheet)"], ["Connection", "4 pin 2.54 mm (datasheet)"], ["Dimensions", "27.4 x 27.8 x 11.2 mm (datasheet)"], ["Weight", "4 g (datasheet)"]],
         pins=_p, parts=[part("oled_panel", "OLED panel", "The 0.96 inch 128 x 64 OLED glass with the SSD1306 controller.")],
         gotchas=["The logic level is 3,3 V, so with an Arduino Uno a level shifter is required (datasheet and manual: COM-KY051VT). No direct Uno wiring is given here.",
                  "The I2C address is 0x3C as delivered; resolder the marked resistor on the back to move it to 0x3D (manual).",
                  "The controller is an SSD1306: use the Adafruit SSD1306 and Adafruit GFX libraries (manual)."],
         model_notes="Pin order (GND, VCC, SCL, SDA) is the manual's wiring tables (page 3 and 4). Specs and the 27.4 x 27.8 x 11.2 mm size are from the datasheet. The glass panel is placed by eye." + CAVEAT,
         sources=[src("SBC-OLED01/SBC-OLED01_Manual_2024-03-22.pdf", "Joy-IT SBC-OLED01 manual", "Arduino and Raspberry Pi wiring tables (GND, VCC, SCL, SDA), address change, libraries"),
                  src("SBC-OLED01/SBC-OLED01_Datasheet-EN_2026-12-30.pdf", "Joy-IT SBC-OLED01 datasheet", "specs (0.96 inch, 128 x 64, SSD1306, 3,3 - 5 V, 0x3C, dimensions)")],
         code=dict(title="Print text on the 0.96 inch OLED", fqbn="arduino:avr:uno", libraries=["Adafruit SSD1306", "Adafruit GFX Library"])))

# ---------------------------------------------------------------- 10. SEN-HM3301
HM_SKETCH = r"""
// Read PM1.0, PM2.5 and PM10 from the SEN-HM3301 over I2C (address 0x40).
// Library: "Grove - Laser PM2.5 Sensor HM3301" (Seeed Studio), as Joy-IT's manual suggests.
#include <Seeed_HM330X.h>

HM330X sensor;
uint8_t buf[30];

void setup() {
  Serial.begin(9600);
  if (sensor.init()) {
    Serial.println("HM3301 init failed");
    while (true) {
    }
  }
}

void loop() {
  if (sensor.read_sensor_value(buf, 29) == 0) {
    // bytes 4-5 PM1.0, 6-7 PM2.5, 8-9 PM10 (atmospheric environment values)
    Serial.print("PM1.0 ");
    Serial.print((buf[10] << 8) | buf[11]);
    Serial.print("  PM2.5 ");
    Serial.print((buf[12] << 8) | buf[13]);
    Serial.print("  PM10 ");
    Serial.println((buf[14] << 8) | buf[15]);
  }
  delay(2000);
}
"""
_p = [P_("GND", "GND", "gnd", "Ground (manual wiring table)."),
      P_("SCL", "SCL", "sig_in", "I2C clock (manual: Arduino D19 / SCL)."),
      P_("SDA", "SDA", "io", "I2C data (manual: Arduino D18 / SDA)."),
      P_("V5", "5V", "power", "Supply, 5 V in the manual's wiring (datasheet operating voltage 3.3 V / 5 V).", accepts=[3.3, 5.0])]
add("joyit-hm3301", "hm3301_read", HM_SKETCH,
    "Joy-IT SEN-HM3301 laser fine dust (PM) sensor. Units: mm. Z up, board bottom at z=0.\n"
    "Size 41 x 64,5 x 17 mm is from the datasheet. The four pins GND, SCL, SDA, 5V are the order of the manual's wiring table and picture. The sensor housing is a simple\n"
    "box placed by eye.",
    41.0, 64.5, bottom_row(["GND", "SCL", "SDA", "V5"], 64.5, {"GND": "GND", "SCL": "SCL", "SDA": "SDA", "V5": "5V"}),
    [box("pm_housing", 37.0, 40.0, 14.0, 0.0, 6.0, "ic", 0.3)], [("pm_sensor", 0.0, 6.0, BT + 14.0)],
    dict(name="Joy-IT SEN-HM3301 laser fine dust sensor", category="sensor",
         summary="A laser particle sensor that reports PM1.0, PM2.5 and PM10 mass concentrations in ug/m3 over I2C.",
         interfaces=["I2C"], camera=CAM,
         specs=[["Interface", "I2C (0x40) (datasheet)"], ["Operating voltage", "3.3 V / 5 V (datasheet)"], ["Weight", "37 g (datasheet)"],
                ["Dimensions", "41 x 64,5 x 17 mm (datasheet)"], ["Resolution", "Concentration: 1 ug/m3 (datasheet)"], ["Output", "PM1.0, PM2.5, PM10 mass concentrations (datasheet)"],
                ["PM2.5 measurement range", "1 - 500 ug/m3 effective, up to 1000 ug/m3 maximum (datasheet)"], ["Start-up time", "30 seconds after switching on (datasheet)"],
                ["Operating temperature", "-10 to 60 C (datasheet)"], ["Operating humidity", "10% to 90% relative humidity (non-condensing) (datasheet)"]],
         pins=_p, parts=[part("pm_sensor", "Laser PM sensor", "The optical backscatter particle sensor with its fan and air channel (datasheet).")],
         gotchas=["Wait 30 seconds after switching on before trusting the values (datasheet start-up time).",
                  "The I2C address is fixed at 0x40 (datasheet).",
                  "The manual's Arduino wiring uses 5 V and the Uno's SDA and SCL pins directly; the Seeed library from the manual provides the basic_demo example.",
                  "Do not use it in condensing humidity: the datasheet gives 10% to 90% relative humidity, non-condensing."],
         model_notes="Pin order (GND, SCL, SDA, 5V) is the manual's wiring table and picture (page 2). Specs and the 41 x 64,5 x 17 mm size are from the datasheet. The housing is placed by eye." + CAVEAT,
         sources=[src("SEN-HM3301/SEN-HM3301_Manual_2022-07-04.pdf", "Joy-IT SEN-HM3301 manual", "Arduino wiring table and picture (GND, SCL D19, SDA D18, 5V), library"),
                  src("SEN-HM3301/SEN-HM3301_Datasheet_2026-05-07.pdf", "Joy-IT SEN-HM3301 datasheet", "specs (I2C 0x40, 3.3 V / 5 V, ranges, start-up time, temperature, dimensions)")],
         code=dict(title="Read PM1.0, PM2.5 and PM10", fqbn="arduino:avr:uno", libraries=["Grove - Laser PM2.5 Sensor HM3301"]),
         wiring=[W_("GND", "GND_1"), W_("SCL", "SCL"), W_("SDA", "SDA"), W_("V5", "5V")]))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
