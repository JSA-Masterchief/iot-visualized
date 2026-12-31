"""Batch: Joy-IT modules, part 2 (round 15, group joyit).

Pin orders come from Joy-IT's own manuals (Equipment Overview picture or pin table); numbers from Joy-IT's PDFs.
Outlines are placed by eye where the PDF gives no board size (marked in model_notes).

    python tools/gen/batch_joyit_2.py      (from tools/gen; writes components/<id>/)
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


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def U(pid, to):
    return dict(pin=pid, to=f"{UNO}:{to}")


def src(path, label, used):
    return S(label, JOY + path, used)


def header_module(doc, W, H, pins, labels, body, anchors):
    x0 = -(len(pins) - 1) * 1.27
    y = -H / 2 + 2.6
    L = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f"fam.board({W}, {H}, BT, {BLACK}, holes=[], hole_r=1.6)",
         f"fam.header_row({list(pins)!r}, {x0:.2f}, {y:.2f}, BT, direction='x', label_side=1, label_text={labels!r})"]
    L += body
    for pid, x, yy, z in anchors:
        L.append(f'kit.part_anchor("{pid}", {x}, {yy}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


PARTS = []

HALL_SKETCH = r"""
// Read the KY-035 analog Hall sensor on A0 (Joy-IT manual wiring: S to analog pin A0).
// The output voltage rises with a north pole at the front (side marked ID) and falls with a south pole.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("Hall output ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(300);
}
"""
PARTS.append(dict(
    cid="joyit-ky-035", sketch="read_hall", sk=HALL_SKETCH,
    build=header_module(
        "Joy-IT KY-035 analog magnetic sensor (Bihor magnet sensor, AH49E Hall element). Units: mm. Z up, board bottom at z=0.\n"
        "The PDF gives no board size, so the 30 x 20 mm outline is placed by eye. The three-pin header order is the\n"
        "pin list in the manual (1 Ground, 2 +, 3 S). The Hall element is a simple shape.",
        30.0, 20.0, ["GND", "VCC", "SIG"], {"GND": "-", "VCC": "+", "SIG": "S"},
        ['kit.box("ah49e_hall", 4.0, 3.0, 4.0, 0.0, 3.0, BT, P["ic"], 0.1)'],
        [("hall_element", 0.0, 3.0, BT + 4.0)]),
    data=dict(
        name="Joy-IT KY-035 analog magnetic sensor (AH49E)", category="sensor",
        summary="An analog Hall-effect sensor based on the AH49E chip. Its output voltage follows the strength of the magnetic field, so it reads how strong a magnet is, not only whether it is there.",
        interfaces=["Analog"], camera=CAM,
        specs=[["Sensing chip", "AH49E Hall effect sensor (datasheet)"],
               ["Output", "analog, proportional to the magnetic field strength (datasheet)"],
               ["Operation", "with 5 V (datasheet)"]],
        pins=[P_("GND", "-", "gnd", "Ground pin (manual pin table: 1 - Ground Pin)."),
              P_("VCC", "+", "power", "Supply pin (manual pin table: 2 + power supply). Operation with 5 V (datasheet).", accepts=[5.0, 5.0]),
              P_("SIG", "S", "analog", "Sensor signal output (manual pin table: 3 S Sensor signal output). The output is proportional to the field strength.")],
        parts=[part("hall_element", "AH49E Hall element", "The Hall-effect chip that senses the field (datasheet: integrated AH49E Hall effect sensor).")],
        gotchas=["With no field the output rests at about half the supply voltage. A field towards the marked side pushes it up; the other pole pulls it down.",
                 "The output is analog, so read it with analogRead and convert with the supply voltage. Calibrate with a known magnet.",
                 "The datasheet gives no output-voltage figures in the text used here, so the sketch does not claim any calibration values."],
        model_notes="Pin order (-, +, S) is the numbered pin table in Joy-IT's manual (1 Ground, 2 +, 3 S). The AH49E chip and the 5 V operation are from the datasheet. The 30 x 20 mm outline and the Hall element are placed by eye.",
        sources=[src("SEN-KY035BM/SEN-KY035BM_Manual_2024-04-26.pdf", "Joy-IT KY-035 manual (SEN-KY035BM)", "pin table (1 Ground, 2 +, 3 S), Arduino wiring"),
                 src("SEN-KY035BM/SEN-KY035BM_Datasheet-EN_2025-07-28.pdf", "Joy-IT KY-035 datasheet (SEN-KY035BM)", "AH49E Hall effect sensor, analog output, operation with 5 V")],
        code=dict(title="Read the KY-035 Hall output on A0", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[U("GND", "GND_1"), U("VCC", "5V"), U("SIG", "A0")],
    )))

DHT_SKETCH = r"""
// Read the KY-015 DHT11 temperature and humidity module on digital pin 2 (single-wire data).
// The DHT11 gives a new reading only every two seconds (datasheet), so the loop waits 2 seconds.
#include <DHT11.h>

DHT11 dht11(2);

void setup() {
  Serial.begin(9600);
}

void loop() {
  int temperature = 0;
  int humidity = 0;
  int result = dht11.readTemperatureHumidity(temperature, humidity);
  if (result == 0) {
    Serial.print("Temperature ");
    Serial.print(temperature);
    Serial.print(" C, humidity ");
    Serial.print(humidity);
    Serial.println(" %");
  } else {
    Serial.println(DHT11::getErrorString(result));
  }
  delay(2000);
}
"""
PARTS.append(dict(
    cid="joyit-ky-015", sketch="read_dht11", sk=DHT_SKETCH,
    build=header_module(
        "Joy-IT KY-015 DHT11 temperature and humidity module (SEN-KY015TF). Units: mm. Z up, board bottom at z=0.\n"
        "Board size 16 x 27 x 9 mm is from the datasheet (WxLxH). The three-pin header order is the manual's pin table\n"
        "(1 Ground, 2 +, 3 S). The DHT11 chip and the blue housing are simple shapes placed by eye.",
        16.0, 27.0, ["GND", "VCC", "SIG"], {"GND": "-", "VCC": "+", "SIG": "S"},
        ['kit.box("dht11_housing", 12.0, 12.0, 5.5, 0.0, 4.0, BT, P["white"], 0.4)'],
        [("dht11_chip", 0.0, 4.0, BT + 5.5)]),
    data=dict(
        name="Joy-IT KY-015 DHT11 temperature and humidity module", category="sensor",
        summary="A DHT11 temperature and humidity sensor on a small board, with a single data line. It is slow and low precision but simple to read.",
        interfaces=["Digital"], camera=CAM,
        specs=[["Chipset", "DHT11 (datasheet)"],
               ["Operating voltage", "3,0 - 5,5 V (datasheet)"],
               ["Dimensions (WxLxH)", "16 x 27 x 9 mm (datasheet)"],
               ["Weight", "4 g (datasheet)"],
               ["Temperature measuring range", "0 C to 50 C (manual)"],
               ["Humidity measuring range", "20-90 %RH (manual)"],
               ["Sampling", "one new reading every two seconds (datasheet)"]],
        pins=[P_("GND", "-", "gnd", "Ground (manual pin table: 1 - Ground Pin)."),
              P_("VCC", "+", "power", "Supply (manual pin table: 2 + power supply). Operating voltage 3,0 - 5,5 V (datasheet).", accepts=[3.0, 5.5]),
              P_("SIG", "S", "io", "Single-wire data (manual pin table: 3 S Sensor signal output). The manual's wiring uses a pull-up of about 10 kOhm to the supply.")],
        parts=[part("dht11_chip", "DHT11 sensor", "The DHT11 chip with its humidity and temperature sensing elements (datasheet: DHT11 chipset).")],
        gotchas=["A new reading is available only every two seconds (datasheet). Reading faster gives errors or the old value.",
                 "The manual's wiring uses a pull-up resistor of about 10 kOhm between the data line and the supply.",
                 "Accuracy is about plus or minus 2 C on temperature and plus or minus 5 %RH on humidity (manual). Do not treat it as a precision sensor."],
        model_notes="Pin order (-, +, S) is the manual's numbered pin table. The DHT11 chipset, the 3,0 - 5,5 V range, 16 x 27 x 9 mm size and the sampling rate are from the datasheet. The temperature and humidity ranges are from the manual. The chip and housing are placed by eye. This is Joy-IT's version of the DHT11 breakout; other sellers may use a different pin order.",
        sources=[src("SEN-KY015TF/SEN-KY015TF_Manual_2024-03-22.pdf", "Joy-IT KY-015 manual (SEN-KY015TF)", "pin table (1 Ground, 2 +, 3 S), temperature and humidity ranges, pull-up wiring"),
                 src("SEN-KY015TF/SEN-KY015TF_Datasheet_2023-08-24.pdf", "Joy-IT KY-015 datasheet (SEN-KY015TF)", "specs (DHT11, 3,0 - 5,5 V, 16x27x9 mm, 4 g, sampling every two seconds)")],
        code=dict(title="Read the KY-015 DHT11 on pin 2", fqbn="arduino:avr:uno", libraries=["DHT11"]),
        wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
    )))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
