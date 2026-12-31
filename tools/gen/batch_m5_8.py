"""Batch: M5Stack Units, round 15, group m5more (file 3 of 4).

Every spec, I2C address, Product Size and HY2.0-4P wire colour below was copied from the unit's page on
docs.m5stack.com (downloaded with curl and read as text). A unit whose page gives no register map is modelled with an
I2C scan sketch only; the sketch says so.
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


# ================================================================== Units
unit(cid="m5-unit-co2l", name="M5Stack Unit CO2L", slug="Unit_CO2L",
    summary="A CO2 sensor unit built around Sensirion's SCD41, with a low-power mode for single measurements, on I2C at 0x62.",
    specs=[("Sensor", "SCD41 (Sensirion)"), ("CO2 range", "400 ~ 5000 ppm"), ("Temperature range", "-10 ~ 60 °C"),
           ("Humidity range", "0 ~ 95 %RH"), ("Communication interface", "I2C @0x62"),
           ("Product size", "48.0 x 24.0 x 16.0mm")],
    size=(48.0, 24.0, 16.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("scd41", "SCD41", "Sensirion's CO2, temperature and humidity sensor (docs: equipped with Sensirion's SCD41 sensor).",
             6.0, 6.0, 1.5, -10.0, 0.0, "ic")],
    gotchas=["The docs give the CO2 range as 400 ~ 5000 ppm, the temperature range as -10 ~ 60 °C and the humidity range as 0 ~ 95 %RH. Readings outside those are not valid.",
             "The docs say the unit has a low-power mode for single measurements. The sketch does not use it; it only scans.",
             "The docs give the address 0x62. The register map is in the SCD41 datasheet, not on the docs page."],
    code_title="Scan the CO2L I2C address", sketch_name="unit_co2l_scan",
    sketch_text=uno_scan("Scans the I2C bus for the CO2L unit.", "0x62"),
    wiring=uno_wires(), notes_extra="The SCD41 is a box placed by eye.")

unit(cid="m5-unit-8servos2-i2c", name="M5Stack Unit 8Servos2-I2C", slug="Unit_8Servos2-I2C", category="module",
    summary="An 8-channel servo unit with two I2C ports for cascading and a rotary switch for its address. It takes DC 9 to 24 V for the servos.",
    specs=[("MCU", "STM32G031G8U6"), ("IO channel interface", "8 x 2.54-3P"),
           ("Communication interface", "I2C @ 0x25 ~ 0x34"), ("DC power input", "Input: DC 9–24V"),
           ("Step-down circuit", "5V@3A (SY8303AIC)"), ("Product size", "56.0 x 24.0 x 11.5mm")],
    size=(56.0, 24.0, 11.5),
    pins=[gnd(),
          pin("5V", "5V", "power", "5 V OUT on the port (docs: an integrated 5V@3A step-down circuit powers the controller and the HY2.0-4P output). Do not feed it from the Uno.",
              ["red wire"], volts=5.0),
          sda(), scl()],
    extras=[("servo_headers", "8 servo headers", "The eight 2.54 mm 3-pin servo headers (docs: 8 x 2.54-3P IO channel interface).",
             50.0, 12.0, 8.0, 0.0, 0.0, "plastic"),
            ("mcu", "STM32G031G8U6", "The controller that drives the eight servo channels from I2C commands (docs).",
             6.0, 6.0, 1.5, -18.0, 0.0, "ic"),
            ("stepdown", "SY8303AIC", "The step-down chip that makes the 5V from DC 9–24V (docs).",
             5.0, 5.0, 1.2, 6.0, 0.0, "ic")],
    gotchas=["The docs say the 5V wire is an output of the unit's own step-down circuit (5V@3A). Do not connect the Uno's 5 V to it, so the example leaves it unwired.",
             "The docs give the power input as DC 9–24V, through a DC5521 plug (center positive). The servos need that supply; the Grove wires carry only the I2C signals and the output 5V.",
             "The docs' rotary switch sets the address: position 0 is 0x25 and the top position is 0x34 (docs' I2C Address Table). Set the switch before you scan."],
    code_title="Scan the 8Servos2-I2C address", sketch_name="unit_8servos2_scan",
    sketch_text=uno_scan("Scans the I2C bus for the 8Servos2-I2C unit.", "0x25 to 0x34 (set by the rotary switch)"),
    wiring=[{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "SDA", "to": f"{UNO}:SDA"}, {"pin": "SCL", "to": f"{UNO}:SCL"}],
    notes_extra="The servo headers and the step-down chip are boxes placed by eye. The 5V pin is modelled as an output, so it is not wired.")

unit(cid="m5-unit-roller485", name="M5Stack Unit Roller485", slug="Unit_Roller485", category="module",
    summary="A 40 mm motor roller unit with a DRV8311 driver and an STM32G431 controller. Its I2C address is 0x64, and its motor supply is the PWR-485 port.",
    specs=[("MCU", "STM32G431CBU6@Cortex-M4, 128KB-Flash, 32KB-SRAM, 170MHz"), ("Driver chip", "DRV8311HRRWR"),
           ("Communication interfaces", "1x PWR-485 (HT3.96-4P interface), 2x I2C (0x64)"),
           ("Motor power supply", "PWR-485 (HT3.96-4P interface) @6-16V"), ("Product size", "40.0 x 40.0 x 40.0mm")],
    size=(40.0, 40.0, 40.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("pwr485", "PWR-485 port", "The HT3.96-4P port for the motor supply at 6 to 16 V (docs: PWR-485, HT3.96-4P). It is a separate port from the Grove port.",
             10.0, 8.0, 6.0, -12.0, 0.0, "plastic"),
            ("driver", "DRV8311HRRWR", "The motor driver chip (docs).", 6.0, 6.0, 1.2, 6.0, 4.0, "ic"),
            ("mcu", "STM32G431CBU6", "The controller that runs the motor and the I2C interface (docs).", 6.0, 6.0, 1.5, 6.0, -6.0, "ic")],
    gotchas=["The docs give the motor supply as the PWR-485 port at 6 to 16 V. That port is a separate HT3.96-4P connector, not the Grove port, so the motor is not powered from the Uno's 5 V.",
             "The docs give the address 0x64 and list '2x I2C (0x64)' in the spec table, but the PinMap shows the Grove port only. The docs give no register map, so the sketch only scans.",
             "The docs describe a 0.66-inch OLED, RGB lights and buttons on the unit. Their pins are not modelled."],
    code_title="Scan the Roller485 I2C address", sketch_name="unit_roller485_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Roller485 unit.", "0x64"),
    wiring=uno_wires(), notes_extra="The motor, the PWR-485 port and the OLED are boxes placed by eye.")

unit(cid="m5-unit-roller485-lite", name="M5Stack Unit Roller485-Lite", slug="Unit_Roller485-Lite", category="module",
    summary="A 40 mm motor roller unit, the Lite version: one I2C port at 0x64 and a PWR-485 motor supply port, with a DRV8311 driver.",
    specs=[("MCU", "STM32G431CBU6@Cortex-M4, 128KB-Flash, 32KB-SRAM, 170MHz"), ("Driver chip", "DRV8311HRRWR"),
           ("Communication interfaces", "1x PWR-485 (HT3.96-4P interface), 1x I2C (0x64)"),
           ("Motor power", "RS-485 (HT3.96-4P interface) power@6-16V"), ("Product size", "40.0 x 40.0 x 40.0mm")],
    size=(40.0, 40.0, 40.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("pwr485", "PWR-485 port", "The HT3.96-4P port for the motor power at 6 to 16 V (docs: PWR-485 (HT3.96-4P interface)). It is a separate port from the Grove port.",
             10.0, 8.0, 6.0, -12.0, 0.0, "plastic"),
            ("driver", "DRV8311HRRWR", "The motor driver chip (docs).", 6.0, 6.0, 1.2, 6.0, 4.0, "ic"),
            ("mcu", "STM32G431CBU6", "The controller that runs the motor and the I2C interface (docs).", 6.0, 6.0, 1.5, 6.0, -6.0, "ic")],
    gotchas=["The docs give the motor power as 6-16V on the PWR-485 port, a separate HT3.96-4P connector. The motor is not powered from the Grove port.",
             "The docs give the address 0x64 and one I2C interface in the spec table. The docs give no register map, so the sketch only scans.",
             "The docs describe the OLED, RGB lights and buttons on the unit. Their pins are not modelled."],
    code_title="Scan the Roller485-Lite I2C address", sketch_name="unit_roller485_lite_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Roller485-Lite unit.", "0x64"),
    wiring=uno_wires(), notes_extra="The Lite version has no second I2C port; the motor, the PWR-485 port and the OLED are boxes placed by eye.")

unit(cid="m5-unit-id", name="M5Stack Unit ID", slug="Unit_ID", category="ic",
    summary="A secure element unit built around an ATECC608B encryption chip with hardware key storage, on I2C at 0x35.",
    specs=[("Encryption chip", "ATECC608B-TNGTLSU-G"), ("Communication port", "I2C @0x35, maximum bus speed 1Mbps"),
           ("Power supply", "DC 5V"), ("Product size", "24.0 x 24.0 x 8.0mm")],
    size=(24.0, 24.0, 8.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("atecc608b", "ATECC608B", "The encryption coprocessor with hardware-based secure key storage (docs).",
             6.0, 6.0, 1.2, -4.0, 0.0, "ic")],
    gotchas=["The docs describe hardware-based secure key storage. The example only scans the bus: it does not read, write or print any key.",
             "The docs give a maximum bus speed of 1Mbps. Keep the I2C clock at or below that.",
             "The docs give the address 0x35. The command and register set is in the ATECC608B datasheet, not on the docs page."],
    code_title="Scan the ID unit's I2C address", sketch_name="unit_id_scan",
    sketch_text=uno_scan("Scans the I2C bus for the ID (ATECC608B) unit.", "0x35"),
    wiring=uno_wires(), notes_extra="The ATECC608B is a box placed by eye.")

unit(cid="m5-unit-ext-io", name="M5Stack Unit EXT.IO", slug="Unit_EXT.IO", category="ic",
    summary="An I/O expander unit with a PCA9554PW chip that adds 8 GPIOs over I2C. Its default address is 0x27.",
    specs=[("IO expansion chip", "PCA9554PW"), ("GPIO expansion", "8 GPIOs"), ("VCC", "2.3 ~ 5.5V"),
           ("Communication interface", "I2C @0x27"), ("Product size", "32.0 x 24.0 x 10.2mm")],
    size=(32.0, 24.0, 10.2),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("pca9554pw", "PCA9554PW", "The I/O expansion chip that gives the 8 GPIOs (docs).",
             6.0, 6.0, 1.2, -4.0, 0.0, "ic")],
    gotchas=["The docs give the default address as 0x27 and say it changes with the level combination on the A0 to A2 pins. Scan to see which address your unit has.",
             "The docs give VCC as 2.3 ~ 5.5V. A 5 V Grove supply is inside that range.",
             "The 8 GPIO pins are not named on the docs page's PinMap (which shows only the Grove port), so they are not modelled."],
    code_title="Scan the EXT.IO I2C address", sketch_name="unit_ext_io_scan",
    sketch_text=uno_scan("Scans the I2C bus for the EXT.IO unit.", "0x27 (default)"),
    wiring=uno_wires(), notes_extra="The GPIO header is not modelled. The chip is a box placed by eye.")

unit(cid="m5-unit-mini-imu-pro", name="M5Stack Unit Mini IMU-Pro", slug="Unit_Mini_IMU-Pro",
    summary="A 10-axis motion unit: a BMI270 accelerometer and gyroscope, a BMM150 compass and a BMP280 pressure sensor, on one I2C bus.",
    specs=[("Six-axis sensor", "BMI270"), ("Three-axis geomagnetic sensor", "BMM150"), ("Barometric pressure sensor", "BMP280"),
           ("I2C address", "@ 0x68 (default), @ 0x10, @ 0x76"), ("Product size", "24.0 x 24.0 x 8.0mm")],
    size=(24.0, 24.0, 8.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("bmi270", "BMI270", "The six-axis accelerometer and gyroscope (docs).", 6.0, 6.0, 1.2, -7.0, 0.0, "ic"),
            ("bmm150", "BMM150", "The three-axis geomagnetic sensor, the compass (docs).", 4.0, 4.0, 1.0, 1.0, 0.0, "ic"),
            ("bmp280", "BMP280", "The barometric pressure sensor (docs).", 4.0, 4.0, 1.0, 7.0, 0.0, "ic")],
    gotchas=["The docs say an onboard toggle switch changes the I2C address of the BMI270. Set the switch before the scan, so you know which address to expect.",
             "The docs list three addresses (0x68 default, 0x10, 0x76) without matching each one to a chip on the page. Scan to see which addresses answer.",
             "The sketch only scans. The register maps are in the BMI270, BMM150 and BMP280 datasheets."],
    code_title="Scan the Mini IMU-Pro I2C addresses", sketch_name="unit_mini_imu_pro_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Mini IMU-Pro unit.", "0x68 (default), 0x10 and 0x76"),
    wiring=uno_wires(), notes_extra="The three sensor chips are boxes placed by eye.")

unit(cid="m5-unit-bldc-driver", name="M5Stack Unit BLDC Driver", slug="Unit_BLDC_Driver", category="module",
    summary="A brushless DC motor driver unit with a DRV11873 driver, commanded over I2C at 0x65 and powered at 5V from the Grove port.",
    specs=[("MCU", "STM32G030F6P6"), ("Motor driver chip", "DRV11873PWPR"), ("Motor drive voltage", "5V (powered via Grove port)"),
           ("Communication port", "I2C Communication @0x65"), ("Standby current", "DC 5V@10.62mA"),
           ("Product size", "32.0 x 24.0 x 11.3mm")],
    size=(32.0, 24.0, 11.3),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("drv", "DRV11873PWPR", "The BLDC motor driver chip (docs).", 6.0, 6.0, 1.2, -6.0, 0.0, "ic"),
            ("mcu", "STM32G030F6P6", "The controller that receives the I2C commands (docs).", 6.0, 6.0, 1.5, 6.0, 0.0, "ic")],
    gotchas=["The docs say the motor is driven at 5V and powered via the Grove port. Check the motor's current rating before you wire it to the Uno's 5 V pin.",
             "The docs give the address 0x65. The docs page has no register map, so the sketch only scans. Read the unit's Arduino example before you spin the motor.",
             "The docs give the standby current as DC 5V@10.62mA (spec table), which is the unit's own draw with no motor."],
    code_title="Scan the BLDC Driver I2C address", sketch_name="unit_bldc_scan",
    sketch_text=uno_scan("Scans the I2C bus for the BLDC Driver unit.", "0x65"),
    wiring=uno_wires(), notes_extra="The driver and the controller are boxes placed by eye. The motor is not modelled.")

unit(cid="m5-unit-rfid", name="M5Stack Unit RFID", slug="Unit_RFID", category="sensor",
    summary="A 13.56 MHz RFID reader and writer built around an MFRC522 chip, on I2C at 0x28.",
    specs=[("RFID chip", "MFRC522"), ("Frequency", "13.56MHz"), ("Protocol", "I2C @0x28"),
           ("I2C data rate", "Fast mode: up to 400 Kbit/s; High-speed mode: up to 3400 Kbit/s"),
           ("Product size", "48.0 x 24.0 x 8.0mm")],
    size=(48.0, 24.0, 8.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("mfrc522", "MFRC522", "The 13.56 MHz reader chip (docs). It reads and writes RF cards (docs: card reading, card writing).",
             6.0, 6.0, 1.2, -10.0, 0.0, "ic"),
            ("antenna", "Antenna coil", "The coil that makes the 13.56 MHz field. Its exact shape is placed by eye.",
             30.0, 18.0, 0.5, 8.0, 0.0, "pcb_blue")],
    gotchas=["The docs give the address 0x28. The sketch only scans; the card commands are in the MFRC522 datasheet, which the docs name.",
             "The docs say the reader works at 13.56 MHz. Use cards that work at that frequency; the docs do not list card types.",
             "The docs give the I2C data rate as up to 400 Kbit/s in fast mode. The Uno's default I2C clock is within that."],
    code_title="Scan the RFID unit's I2C address", sketch_name="unit_rfid_scan",
    sketch_text=uno_scan("Scans the I2C bus for the RFID unit.", "0x28"),
    wiring=uno_wires(), notes_extra="The reader chip and the antenna coil are boxes placed by eye.")

unit(cid="m5-unit-thermal2", name="M5Stack Unit Thermal2", slug="Unit_Thermal2", category="sensor",
    summary="A thermal imaging unit with an MLX90640 sensor (32 x 24 pixels) and its own ESP32, reporting over I2C at 0x32.",
    specs=[("Sensor", "MLX90640 (32 x 24 pixels)"), ("MCU", "ESP32-PICO-D4"), ("Field of view", "110° x 75°"),
           ("Measuring range", "-40 ~ 300°C"), ("Refresh rate", "0.5Hz-64Hz"), ("Communication interface", "I2C @0x32"),
           ("Power supply", "5V@0.5A"), ("Product size", "48.0 x 24.0 x 8.0mm")],
    size=(48.0, 24.0, 8.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("mlx90640", "MLX90640", "The 32 x 24 pixel infrared sensor array (docs).", 8.0, 8.0, 2.0, -12.0, 0.0, "ic"),
            ("lens", "Infrared lens", "The lens over the array, which gives the docs' 110° x 75° field of view.", 9.0, 9.0, 3.0, 4.0, 0.0, "plastic"),
            ("esp32", "ESP32-PICO-D4", "The controller that processes the frames and runs the alarms (docs).", 7.0, 7.0, 1.5, 17.0, 0.0, "ic")],
    gotchas=["The docs give the power supply as 5V@0.5A (spec table). Use a 5 V source that can supply 0.5 A.",
             "The docs say the unit's ESP32 processes the data, and the docs give the functions it provides (alarms, average, maximum and minimum). The docs page has no register map, so the sketch only scans.",
             "The docs give the address 0x32. Scan first."],
    code_title="Scan the Thermal2 I2C address", sketch_name="unit_thermal2_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Thermal2 unit.", "0x32"),
    wiring=uno_wires(), notes_extra="The Unit Thermal in this library is the same MLX90640 sensor; this unit has its own ESP32 (docs).")
