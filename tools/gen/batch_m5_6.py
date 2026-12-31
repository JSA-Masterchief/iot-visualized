"""Batch: M5Stack Hats and Units, round 15, group m5more (file 1 of 4).

Every Hat-Bus pin name, Grove wire colour, I2C address, specification and Product Size below was copied from the product's
page on docs.m5stack.com (pages downloaded with curl into scratchpad/agents/m5more/dl/pages/ and read as text).
Where a page had no pin table, or a GPIO the text does not name, the part was left out.

Wiring: Hats are 3.3 V I2C or GPIO, so they wire to the 3.3 V ESP32 board (esp32-devkitc). Units use the HY2.0-4P (Grove)
port and wire to the 5 V Uno. A Hat with only a 5 V bus pin wires to the Uno's 5 V.
Hat-Bus positions along the bottom edge are placed by eye (the docs give the pin order, not the exact spacing).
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
ESP = "esp32-devkitc"
ESP_FQBN = "esp32:esp32:esp32"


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


# ------------------------------------------------------------------ Hat-Bus pins (names as the docs print them)
def _bus(name, text, accepts=None, **kw):
    tags = ["bus pin"]
    if accepts is not None:
        kw["accepts"] = accepts
    return pin(name, name, kw.pop("kind"), text, tags, **kw)


BUS_PINS = {
    "3V3": _bus("3V3", "3.3 V on the Hat-Bus (docs). The example takes it from the board's 3V3 pin.", [3.3, 3.3], kind="power"),
    "5V": _bus("5V", "5 V on the Hat-Bus (docs).", [5.0, 5.0], kind="power"),
    "GND": _bus("GND", "Ground on the Hat-Bus.", kind="gnd"),
    "I2C_SDA": _bus("I2C_SDA", "I2C data on the Hat-Bus (docs name it I2C_SDA).", kind="io", drives_v=0),
    "I2C_SCL": _bus("I2C_SCL", "I2C clock on the Hat-Bus (docs name it I2C_SCL).", kind="sig_in"),
    "BAT": _bus("BAT", "Battery pin on the Hat-Bus (docs name it BAT). The docs do not say which way it flows for this Hat, so the example does not wire it.",
                kind="io"),
    "VIN": _bus("VIN", "Power in on the Hat-Bus (docs name it Vin; the docs' PinMap connects it to the host's 3.3 V pin).", [3.3, 3.3], kind="power"),
    "INPUT": _bus("INPUT", "GPIO on the Hat-Bus (docs name it INPUT). The docs do not say what it is used for, so the example does not wire it.",
                  kind="gpio"),
    "NC": None,
}


# ------------------------------------------------------------------ sketches
SCAN_TPL = """// @TITLE@
// Scans the I2C bus on SDA = GPIO 21 and SCL = GPIO 22 and prints each address that answers.
// Expected on this Hat: @ADDR@.
// Board: any ESP32 with the esp32:esp32:esp32 core (3.3 V logic). Wiring: HAT 3V3, GND, SDA, SCL.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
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
  if (found == 0) Serial.println("Nothing found. Check 3V3, GND, SDA and SCL.");
  Serial.println("---");
  delay(3000);
}
"""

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


def scan(title, addr):
    return SCAN_TPL.replace("@TITLE@", title).replace("@ADDR@", addr)


def uno_scan(title, addr):
    return UNO_SCAN_TPL.replace("@TITLE@", title).replace("@ADDR@", addr)


ADC_RAW = """// Hat ADC (ADS1100 at I2C address 0x48): reads up to 3 raw bytes and prints them in hex.
// The docs give the address but not the data format, so this sketch does not turn the bytes into volts.
// Board: any ESP32 with the esp32:esp32:esp32 core (3.3 V logic). Wiring: HAT 3V3, GND, SDA = GPIO 21, SCL = GPIO 22.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  Serial.println("Reading the ADS1100 at 0x48");
}

void loop() {
  Wire.requestFrom(0x48, 3);
  Serial.print("raw:");
  while (Wire.available()) {
    byte b = Wire.read();
    Serial.print(b < 16 ? " 0" : " ");
    Serial.print(b, HEX);
  }
  Serial.println();
  delay(1000);
}
"""


# ------------------------------------------------------------------ geometry helpers
def camera(W, D):
    return [round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34]


def hat(*, cid, name, slug, category, summary, interfaces, specs, size, bus, tops, parts, gotchas, code_title,
        sketch_name, sketch_text, wiring, overrides=None, notes_extra="", fqbn=ESP_FQBN):
    """bus: the Hat-Bus names in the docs' front-view order (position 8 to 1, left to right); 'NC' takes a slot, no pin.
    tops: (part id, w, d, h, x, y, material). Each part id must match one top."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "hat/" + slug,
                 "Hat-Bus pin names (PinMap), I2C address, specifications and Product Size, read from this page")
    pins = []
    pad_lines = []
    n = len(bus)
    for k, bname in enumerate(bus):
        if bname == "NC":
            continue
        x = round((k - (n - 1) / 2) * 2.54, 2)
        y = round(-D / 2 + 2.5, 2)
        p = (overrides or {}).get(bname) or BUS_PINS[bname]
        pins.append(p)
        pad_lines.append(f'kit.cyl("pad_{bname}", 0.45, 0.05, {x}, {y}, PCB_T, P["gold"], 16)')
        pad_lines.append(f'kit.pin_anchor("{bname}", {x}, {y}, PCB_T + 0.6)')
    top_lines = []
    for tid, w, d, h, x, y, m in tops:
        top_lines.append(f'kit.box("{tid}", {w}, {d}, {h}, {x}, {y}, PCB_T, P["{m}"], 0.1)')
        top_lines.append(f'kit.part_anchor("{tid}", {x}, {y}, PCB_T + {h})')
    build_py = f'''"""{name}. Units: mm, Z up, board bottom at z=0.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
{chr(10).join(top_lines)}
{chr(10).join(pad_lines)}
kit.export()
'''
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas,
                model_notes=(f"Overall size {W} x {D} x {H} mm is exact, from the docs Product Size. "
                             "The Hat-Bus pin names and their front-view order are from the docs PinMap. "
                             "The bus pin positions along the bottom edge are placed by eye (about 0.5 mm). "
                             "The chips, the case and the parts on top are simple boxes, placed by eye. " + notes_extra).strip(),
                sources=[docs_src], code=dict(title=code_title, fqbn=fqbn, libraries=[]),
                wiring=wiring)
    emit(cid, build_py, data, sketch_name, sketch_text)


def esp_wires(power="3V3", i2c=True):
    """Hat power from the board's 3.3 V pin (J2_1), GND to GND (J3_1), SDA on IO21 (J3_6), SCL on IO22 (J3_3)."""
    w = [{"pin": power, "to": f"{ESP}:J2_1"}, {"pin": "GND", "to": f"{ESP}:J3_1"}]
    if i2c:
        w += [{"pin": "I2C_SDA", "to": f"{ESP}:J3_6"}, {"pin": "I2C_SCL", "to": f"{ESP}:J3_3"}]
    return w


def unit(*, cid, name, slug, summary, specs, size, pins, extras, gotchas, code_title, sketch_name, sketch_text,
         wiring, libs=(), notes_extra="", category="sensor", interfaces=("I2C",), fqbn=UNO_FQBN):
    """A Grove unit: a case with one HY2.0-4P port drawn as a 4-pin row, plus the extra parts listed in extras.
    pins: the port's pins in the docs' colour order (black, red, yellow, white). extras: (id, name, text, w, d, h, x, y, material)."""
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
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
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
    notes = (f"Overall size {W} x {D} x {H} mm is exact, from the docs Product Size. "
             "The port is HY2.0-4P (Grove); the wire colours are the docs' PinMap table. "
             "The case, the connector and the extra parts are placed by eye. " + notes_extra).strip()
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins, parts=parts, gotchas=gotchas, model_notes=notes,
                sources=[docs_src], code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch_text)


# ================================================================== Hats
hat(cid="m5-hat-dlight", name="M5Stack Hat DLight", slug="Hat_DLight", category="sensor",
    summary="A BH1750FVI ambient light Hat for StickC that reads 1 to 65535 lx over I2C at 0x23.",
    interfaces=["I2C"],
    specs=[("Sensor model", "BH1750FVI"), ("Illuminance detection range", "1 - 65535 lx"),
           ("Communication interface", "I2C @0x23"), ("AD conversion depth", "16bit"),
           ("Peak sensitivity wavelength (typical)", "560nm"), ("Product size", "24.0 x 24.9 x 13.7mm")],
    size=(24.0, 24.9, 13.7),
    bus=["NC", "3V3", "NC", "I2C_SDA", "NC", "I2C_SCL", "NC", "GND"],
    tops=[("sensor", 6.0, 6.0, 1.2, -4.0, 0.0, "ic")],
    parts=[("sensor", "BH1750FVI", "The digital light sensor with a 16-bit AD converter (docs). Its peak sensitivity is 560 nm (docs).")],
    gotchas=["The docs give the address 0x23. If the scan does not find it, check the 3V3 and GND wires first.",
             "The docs say the reading depends only a little on the light source: it detects incandescent, fluorescent, halogen, white LED and sunlight.",
             "The Hat runs on the 3.3 V bus (docs: Operating Current < 3.3V@0.3mA). Do not feed it 5 V."],
    code_title="Scan the Hat-Bus I2C address", sketch_name="hat_dlight_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the DLight Hat.", "0x23"),
    wiring=esp_wires(), notes_extra="The Hat's pins are the same as the Unit DLight's signals, but the Hat has no Grove port.")

hat(cid="m5-hat-bugc", name="M5Stack Hat BugC", slug="BugC", category="module",
    summary="A four-motor robot base for StickC with a 16340 battery holder, driven by an STM32F030F4 over I2C at 0x38.",
    interfaces=["I2C"],
    specs=[("MCU", "STM32F030F4P6"), ("Communication protocol", "I2C:0x38"),
           ("Motor rated voltage", "3.7V DC"), ("Motor rated speed", "15000 ~ 20000rpm"),
           ("Motor rated current", "50mA"), ("Motor stall current", "70mA"),
           ("LEDs", "2x RGB LED"), ("Product size", "55 x 40 x 25mm")],
    size=(55.0, 40.0, 25.0),
    bus=["I2C_SDA", "I2C_SCL", "3V3", "GND", "BAT"],
    tops=[("mcu", 6.0, 6.0, 1.5, -12.0, 0.0, "ic"), ("motor", 14.0, 9.0, 8.0, 8.0, 0.0, "steel")],
    parts=[("mcu", "STM32F030F4P6", "The controller that drives the four motors over I2C at 0x38 (docs)."),
           ("motor", "DC geared motors (4)", "Four DC geared motors. The docs give the rated voltage 3.7V DC and the rated speed 15000 ~ 20000rpm.")],
    gotchas=["The docs' PinMap lists the base's pins in one row (SDA, SCL, 3.3V, GND, BAT) but not their positions on the Hat-Bus, so the positions in this model are placed by eye.",
             "The docs say the base has its own 16340 battery (the Includes list: 1 x 16340 battery (750mAh)). The 3.3 V pin is not the motor supply.",
             "The docs give the address 0x38. Scan first, and do not drive the motors until the scan finds the base."],
    code_title="Scan the BugC I2C address", sketch_name="hat_bugc_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the BugC base.", "0x38"),
    wiring=esp_wires(), notes_extra="The motors and wheels are boxes placed by eye.")

hat(cid="m5-hat-env", name="M5Stack Hat ENV", slug="Hat_ENV", category="sensor",
    summary="A DHT12, BMP280 and BMM150 environment Hat for StickC: temperature, humidity, pressure and a 3-axis compass on I2C.",
    interfaces=["I2C"],
    specs=[("Protocol", "I2C: DHT12 (0x5C), BMM150 (0x10)"), ("Temperature range", "-20 ~ 60 ℃"),
           ("Humidity range", "20 ~ 95 %RH"), ("Atmospheric pressure range", "300 ~ 1100hPa"),
           ("Magnetic field range", "±1300μT (x,y axis), ±2500μT (z axis)"), ("Magnetic field resolution", "about 0.3μT"),
           ("Product size", "24.0 x 20.0 x 14.0mm")],
    size=(24.0, 20.0, 14.0),
    bus=["NC", "3V3", "NC", "I2C_SDA", "NC", "I2C_SCL", "NC", "GND"],
    tops=[("dht12", 5.0, 5.0, 1.2, -6.0, 0.0, "white"), ("bmp280", 4.0, 4.0, 1.0, 0.0, 0.0, "ic"),
          ("bmm150", 4.0, 4.0, 1.0, 6.0, 0.0, "ic")],
    parts=[("dht12", "DHT12", "The temperature and humidity sensor on the I2C bus at 0x5C (docs)."),
           ("bmp280", "BMP280", "The pressure sensor. The docs list it in the Datasheets but give no I2C address for it, so the scan is the check."),
           ("bmm150", "BMM150", "The 3-axis magnetometer (compass) at 0x10 (docs).")],
    gotchas=["The docs' Learn section says magnets near the host can disturb the BMM150 compass. Remove magnets from the host if the compass reads wrong.",
             "The docs give the addresses 0x5C (DHT12) and 0x10 (BMM150) but no address for the BMP280. The scan shows what answers.",
             "The Hat runs on the 3.3 V bus (PinMap: 3V3 on pin 7). Do not feed it 5 V."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_env_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the ENV Hat.", "0x10 and 0x5C (docs), plus the BMP280"),
    wiring=esp_wires(), notes_extra="The sensors are boxes placed by eye.")

hat(cid="m5-hat-adc", name="M5Stack Hat ADC", slug="Hat_ADC", category="sensor",
    summary="A 16-bit ADS1100 ADC Hat for StickC that measures a voltage from 0 to 12 V at gain 1 and reports it over I2C at 0x48.",
    interfaces=["I2C"],
    specs=[("ADC chip", "ADS1100, 16-bit"), ("Input voltage", "0 ~ 12V"), ("Gain", "1, 2, 4, 8"),
           ("Data rate", "8SPS to 128SPS"), ("Communication interface", "I2C Communication @0x48"),
           ("Product size", "24.9 x 24.0 x 13.7mm")],
    size=(24.9, 24.0, 13.7),
    bus=["NC", "3V3", "NC", "I2C_SDA", "NC", "I2C_SCL", "NC", "GND"],
    tops=[("adc", 5.0, 5.0, 1.0, -4.0, 0.0, "ic"), ("terminal", 8.0, 6.0, 6.0, 6.0, 0.0, "plastic")],
    parts=[("adc", "ADS1100", "The 16-bit delta-sigma converter with a programmable gain amplifier (docs). Self-calibrating (docs)."),
           ("terminal", "Input terminal (HT3.96-2P)", "The two-pole terminal for the voltage to measure (docs: 1 x HT3.96-2P Terminal). Its poles are not named on the page, so they are not modelled.")],
    gotchas=["The docs say the input is ground-referenced: the negative terminal is connected to GND. Measure voltages that share the Hat's ground.",
             "The 0 ~ 12 V range applies at gain 1 (docs). Higher gains reduce the measurement range, so do not expect 12 V at gain 8.",
             "The sketch prints the raw bytes only. The docs do not give the data format; read the ADS1100 datasheet before you turn the bytes into volts."],
    code_title="Print the raw ADS1100 bytes at 0x48", sketch_name="hat_adc_raw",
    sketch_text=ADC_RAW, wiring=esp_wires(),
    notes_extra="The input terminal is not modelled as pins: the docs do not name its poles.")

hat(cid="m5-hat-8servos", name="M5Stack Hat 8Servos", slug="Hat_8Servos", category="module",
    summary="An 8-channel servo control Hat for StickC with its own 16340 battery holder, controlled over I2C at 0x38.",
    interfaces=["I2C"],
    specs=[("MCU", "STM32F030F4P6"), ("Communication port", "I2C @0x38"), ("Battery", "1 x 16340 battery (700mAh)"),
           ("Servo channels", "8"), ("Product size", "54.0 x 24.0 x 20.0mm")],
    size=(54.0, 24.0, 20.0),
    bus=["I2C_SDA", "I2C_SCL", "VIN", "GND"],
    tops=[("mcu", 6.0, 6.0, 1.5, -14.0, 0.0, "ic"), ("battery", 14.0, 10.0, 12.0, 8.0, 0.0, "steel")],
    parts=[("mcu", "STM32F030F4P6", "The controller that makes the eight servo signals and talks I2C at 0x38 (docs)."),
           ("battery", "16340 battery", "The 700 mAh 16340 cell that the docs say powers the servos (docs: an independent 16340 battery holder).")],
    gotchas=["The docs' PinMap connects the host's 3.3 V pin to the Hat's Vin, and the control board has an independent 16340 battery holder for the servos (docs). The host's 3.3 V pin is not the servo supply.",
             "The docs give the address 0x38 and no register map on this page, so the example only scans the bus. Read the linked Arduino example before you move a servo.",
             "The servo connector pins are not named on the page, so they are not modelled."],
    code_title="Scan the Hat 8Servos I2C address", sketch_name="hat_8servos_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the 8Servos Hat.", "0x38"),
    wiring=esp_wires(power="VIN"), notes_extra="The servo connectors and the battery are boxes placed by eye.")

hat(cid="m5-hat-cback-driver", name="M5Stack Hat CBack Driver", slug="Hat_CBack_Driver", category="module",
    summary="A four-channel servo driver Hat for StickC (STM32F030F4P6) that drives SG90-class servos from the StickC's battery, over I2C at 0x38.",
    interfaces=["I2C", "GPIO"],
    specs=[("MCU", "STM32F030F4P6"), ("Communication interface", "I2C Communication @0x38"),
           ("Servo outputs", "4 sets of PWM servo driving interfaces"), ("Working current", "15mA"),
           ("Product size", "23.7 x 49.2 x 21.0mm")],
    size=(23.7, 49.2, 21.0),
    bus=["NC", "3V3", "BAT", "I2C_SDA", "INPUT", "I2C_SCL", "5V", "GND"],
    tops=[("mcu", 6.0, 6.0, 1.5, -6.0, 0.0, "ic"), ("servos", 12.0, 20.0, 12.0, 8.0, 0.0, "plastic")],
    parts=[("mcu", "STM32F030F4P6", "The controller that makes the PWM for the four servos and reads the I2C command (docs)."),
           ("servos", "Servo ports (4)", "The four servo outputs. The docs say the servo drive power is taken from the StickC's internal battery (docs).")],
    gotchas=["The docs say the servo drive power is connected directly to the StickC's internal battery, and that the board can drive general servos such as SG90. The Hat-Bus 3V3 pin is the Hat's logic supply, not the servo supply.",
             "The docs also give an extra GPIO and ADC input on the bus (named INPUT). The docs do not say what it is used for, so the example leaves it unwired.",
             "The docs give the address 0x38. Scan first."],
    code_title="Scan the CBack Driver I2C address", sketch_name="hat_cback_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the CBack Driver.", "0x38"),
    wiring=esp_wires(), notes_extra="The servo ports and the case are boxes placed by eye.")

hat(cid="m5-hat-env-ii-r", name="M5Stack Hat ENV-II.R", slug="Hat_ENV-II.R", category="sensor",
    summary="An SHT30 and BMP280 environment Hat for StickC: temperature, humidity and pressure on one I2C bus at 0x44 and 0x76.",
    interfaces=["I2C"],
    specs=[("Communication port", "I2C @ SHT30 (0x44), BMP280 (0x76)"), ("Maximum measurement accuracy", "0 ~ 60℃ / ±0.2℃"),
           ("Humidity range / error", "10 ~ 90% RH / ±2%"), ("Atmospheric pressure range / error", "300 ~ 1100hPa / ±1hPa"),
           ("Maximum temperature range", "-40 ~ 120℃"), ("Product size", "15.0 x 24.0 x 14.0mm")],
    size=(15.0, 24.0, 14.0),
    bus=["NC", "3V3", "NC", "I2C_SDA", "NC", "I2C_SCL", "NC", "GND"],
    tops=[("sht30", 6.0, 6.0, 1.5, -3.0, 0.0, "ic"), ("bmp280", 4.0, 4.0, 1.0, 4.0, 0.0, "ic")],
    parts=[("sht30", "SHT30", "The temperature and humidity sensor at 0x44 (docs)."),
           ("bmp280", "BMP280", "The pressure sensor at 0x76 (docs).")],
    gotchas=["The docs give two addresses: SHT30 at 0x44 and BMP280 at 0x76. The scan should find both.",
             "The docs' spec table gives the SHT30 accuracy as 0 ~ 60℃ / ±0.2℃, with humidity 10 ~ 90% RH / ±2%. Those are the docs' figures for this Hat.",
             "The Hat runs on the 3.3 V bus (PinMap: 3V3 on pin 7). Do not feed it 5 V."],
    code_title="Scan the ENV-II.R I2C addresses", sketch_name="hat_env_ii_r_scan",
    sketch_text=scan("Scans the Hat-Bus I2C bus for the ENV-II.R Hat.", "0x44 (SHT30) and 0x76 (BMP280)"),
    wiring=esp_wires(), notes_extra="The ENV-II.R has no compass; the docs list only the SHT30 and BMP280.")

hat(cid="m5-hat-dac", name="M5Stack Hat DAC", slug="Hat_DAC", category="output",
    summary="A 12-bit MCP4725 DAC Hat for StickC: one channel, 0 to 3.3 V output, set over I2C at 0x60.",
    interfaces=["I2C"],
    specs=[("DAC chip", "MCP4725"), ("Resolution", "12-bit"), ("Output voltage", "0-3.3V"),
           ("Settling time", "6μs (typical)"), ("Supply", "2.7V to 5.5V"), ("I2C address", "I2C @0x60"),
           ("Product size", "24.0 x 25.0 x 13.0mm")],
    size=(24.0, 25.0, 13.0),
    bus=["NC", "NC", "NC", "I2C_SDA", "NC", "I2C_SCL", "5V", "GND"],
    tops=[("dac", 6.0, 6.0, 1.2, -4.0, 0.0, "ic")],
    parts=[("dac", "MCP4725", "The 12-bit buffered DAC with an EEPROM (docs). Its output is 0-3.3V (docs)."),
           ],
    gotchas=["The docs' PinMap has a 5V pin and no 3V3 pin, so the Hat is powered from the Uno's 5 V in this example. The docs give the supply as 2.7V to 5.5V.",
             "The address is set by the A0 pin (docs: External A0 address pin). The docs give 0x60 as the communication port.",
             "The docs describe the output as 0-3.3V. Do not connect a load that expects more than 3.3 V."],
    code_title="Scan the Hat DAC I2C address", sketch_name="hat_dac_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Hat DAC (MCP4725).", "0x60"),
    wiring=uno_wires(sig=(("I2C_SDA", "SDA"), ("I2C_SCL", "SCL"))), fqbn=UNO_FQBN,
    overrides={"5V": pin("5V", "5V", "power", "5 V in on the Hat-Bus (docs: MCP4725 supply 2.7V to 5.5V). The example takes it from the Uno's 5V.",
                         ["bus pin"], accepts=[2.7, 5.5])},
    notes_extra="The Hat's output pin is not named on the docs page, so it is not modelled.")


# ================================================================== Units
unit(cid="m5-unit-ina226-1a", name="M5Stack Unit INA226-1A", slug="Unit_INA226-1A", category="sensor",
    summary="An isolated INA226 power monitor unit: reads DC 0 to 30 V and bidirectional current up to ±1 A, over I2C at 0x41.",
    specs=[("Power detection IC", "INA226"), ("Voltage detection range", "DC 0 ~ 30V"),
           ("Current detection range", "±1A (bidirectional current measurement)"),
           ("Communication interface", "I2C @0x41"), ("Operating current", "DC 5.01V@16.55mA"),
           ("Product size", "58.0 x 24.0 x 10.2mm")],
    size=(58.0, 24.0, 10.2),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("ina226", "INA226", "The power monitor IC: a 16-bit ADC that reads the voltage and the current of the line under test (docs).",
             5.0, 5.0, 1.2, 6.0, 0.0, "ic"),
            ("terminal", "Input terminal (HT3.96-4P)", "The 4-pole terminal for the measured line (docs: 1 x HT3.96-4P Terminal). The docs do not name its poles, so they are not modelled.",
             10.0, 8.0, 6.0, -16.0, 0.0, "plastic")],
    gotchas=["The docs say the unit is fully isolated between the power and the signal. The measured line goes to the terminal, not to the Grove pins, so the Grove wires carry only 5 V and I2C.",
             "The docs give the address 0x41. The -10A version uses the same address, so do not put both on one bus.",
             "This version measures ±1 A (docs). The -10A version measures ±10 A. Pick the one that matches your current."],
    code_title="Scan the INA226 I2C address", sketch_name="ina226_1a_scan",
    sketch_text=uno_scan("Scans the I2C bus for the INA226-1A unit.", "0x41"),
    wiring=uno_wires(), notes_extra="The terminal's poles are not modelled. The IC and the terminal are boxes placed by eye.")

unit(cid="m5-unit-ina226-10a", name="M5Stack Unit INA226-10A", slug="Unit_INA226-10A", category="sensor",
    summary="An isolated INA226 power monitor unit: reads DC 0 to 30 V and bidirectional current up to ±10 A, over I2C at 0x41.",
    specs=[("Power detection IC", "INA226"), ("Voltage detection range", "DC 0 ~ 30V"),
           ("Current detection range", "±10A (bidirectional current measurement)"),
           ("Communication interface", "I2C @0x41"), ("Operating current", "DC 5.01V@16.55mA"),
           ("Product size", "58.0 x 24.0 x 10.2mm")],
    size=(58.0, 24.0, 10.2),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("ina226", "INA226", "The power monitor IC: a 16-bit ADC that reads the voltage and the current of the line under test (docs).",
             5.0, 5.0, 1.2, 6.0, 0.0, "ic"),
            ("terminal", "Input terminal (HT3.96-4P)", "The 4-pole terminal for the measured line (docs: 1 x HT3.96-4P Terminal). The docs do not name its poles, so they are not modelled.",
             10.0, 8.0, 6.0, -16.0, 0.0, "plastic")],
    gotchas=["The docs say the unit is fully isolated between the power and the signal. The measured line goes to the terminal, not to the Grove pins, so the Grove wires carry only 5 V and I2C.",
             "The docs give the address 0x41. The -1A version uses the same address, so do not put both on one bus.",
             "This version measures ±10 A (docs). For a line that can carry more than 1 A, use this one instead of the -1A."],
    code_title="Scan the INA226 I2C address", sketch_name="ina226_10a_scan",
    sketch_text=uno_scan("Scans the I2C bus for the INA226-10A unit.", "0x41"),
    wiring=uno_wires(), notes_extra="The terminal's poles are not modelled. The IC and the terminal are boxes placed by eye.")
