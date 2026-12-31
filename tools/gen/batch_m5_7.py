"""Batch: M5Stack Units, round 15, group m5more (file 2 of 4).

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
unit(cid="m5-unit-8encoder", name="M5Stack Unit 8Encoder", slug="Unit_8Encoder",
    summary="An input unit with eight rotary encoders, each with an RGB LED and a press function, read over I2C at 0x41.",
    specs=[("MCU", "STM32F030C8T6"), ("RGB LED", "WS2812C-2020"), ("Input voltage", "5v"),
           ("Communication interface", "I2C Communication @0x41"), ("Press life", ">50000 times"),
           ("Product size", "128.0 x 24.0 x 25.0mm")],
    size=(128.0, 24.0, 25.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("encoders", "8 rotary encoders", "The eight rotary encoders on the top, each with a radial press and an RGB LED (docs).",
             100.0, 18.0, 8.0, 0.0, 0.0, "plastic"),
            ("mcu", "STM32F030C8T6", "The controller that reads the encoders and talks I2C at 0x41 (docs).",
             6.0, 6.0, 1.5, -50.0, 0.0, "ic")],
    gotchas=["The docs give the address 0x41. The INA226 units in this library use the same address, so keep them on separate buses.",
             "The docs' spec table gives the press life as >50000 times. That is the docs' figure for the switches.",
             "The docs give no register map on this page, so the sketch only scans the bus. Read the unit's Arduino example before you read the encoders."],
    code_title="Scan the 8Encoder I2C address", sketch_name="unit_8encoder_scan",
    sketch_text=uno_scan("Scans the I2C bus for the 8Encoder unit.", "0x41"),
    wiring=uno_wires(), notes_extra="The encoder knobs and the MCU are boxes placed by eye.")

unit(cid="m5-unit-8angle", name="M5Stack Unit 8Angle", slug="Unit_8Angle",
    summary="An input unit with eight potentiometers and eight RGB LEDs, read over I2C at 0x43.",
    specs=[("MCU", "STM32F030F4P6"), ("LDO", "ME6210A33M3G"), ("RGB", "SK6812-3535"), ("Input voltage", "5V"),
           ("Interface", "I2C @0x43"), ("Product size", "128.0 x 24.0 x 23.0mm")],
    size=(128.0, 24.0, 23.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("pots", "8 potentiometers", "The eight adjustable potentiometers, each with an RGB LED beside it (docs: 8 corresponding adjustable RGB lights).",
             100.0, 16.0, 7.0, 0.0, 0.0, "plastic"),
            ("mcu", "STM32F030F4P6", "The controller that reads the potentiometers and talks I2C at 0x43 (docs).",
             6.0, 6.0, 1.5, -50.0, 0.0, "ic")],
    gotchas=["The docs give the address 0x43. Check it against the other units on the same bus before you add one.",
             "The docs give the input voltage as 5V (spec table). Feed the red wire from a 5 V source, not from a 3.3 V pin.",
             "The docs give no register map on this page, so the sketch only scans the bus. Read the unit's Arduino example before you read the potentiometers."],
    code_title="Scan the 8Angle I2C address", sketch_name="unit_8angle_scan",
    sketch_text=uno_scan("Scans the I2C bus for the 8Angle unit.", "0x43"),
    wiring=uno_wires(), notes_extra="The potentiometer knobs and the MCU are boxes placed by eye.")

unit(cid="m5-unit-ain4-20ma", name="M5Stack Unit AIN4-20mA", slug="Unit_AIN4-20mA",
    summary="A single-channel 4 to 20 mA current input unit with an isolation amplifier, read over I2C at 0x55.",
    specs=[("MCU", "STM32G030F6P6"), ("Signal isolation chip", "HCNR200"), ("Op-amp chip", "SGM321YC5/TR"),
           ("Communication interface", "I2C @0x55"), ("IN+ and IN- input impedance (typical)", "200Ω"),
           ("Product size", "56.0 x 24.0 x 11.3mm")],
    size=(56.0, 24.0, 11.3),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("isolator", "HCNR200 isolation amplifier", "The isolation amplifier that separates the sensor input from the I2C side (docs: Signal Isolation Chip HCNR200).",
             6.0, 6.0, 1.2, 4.0, 0.0, "ic"),
            ("terminal", "Input terminal (HT3.96-4P)", "The 4-pole terminal for the sensor signal (IN+, IN-) and the 24 V supply for a passive sensor (docs). Its poles are not all named on the page, so they are not modelled.",
             10.0, 8.0, 6.0, -18.0, 0.0, "plastic")],
    gotchas=["The docs' Learn section says a passive current sensor needs a DC 24V power supply on the input, and an active sensor does not. Set the jumper cap as the docs' figure shows.",
             "The docs say the unit supports 2-wire and 4-wire sensors, switched by three jumper caps (the Includes list gives 3 x Jumper Cap).",
             "The docs give the address 0x55. The sketch only scans, because the docs page has no register map."],
    code_title="Scan the AIN4-20mA I2C address", sketch_name="ain4_20ma_scan",
    sketch_text=uno_scan("Scans the I2C bus for the AIN4-20mA unit.", "0x55"),
    wiring=uno_wires(), notes_extra="The terminal's poles are not modelled. The isolator and the terminal are boxes placed by eye.")

unit(cid="m5-unit-dds", name="M5Stack Unit DDS", slug="Unit_DDS",
    summary="A signal source unit built around an AD9833 waveform generator, configured over I2C at 0x31.",
    specs=[("MCU", "STM32F031G4U6"), ("Waveform chip", "AD9833"), ("Communication interface", "I2C @0x31"),
           ("Product size", "71.4 x 24.0 x 8.0mm")],
    size=(71.4, 24.0, 8.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("ad9833", "AD9833", "The programmable waveform generator chip (docs: AD9833). Its output frequency is set by a register value, not by a pin.",
             6.0, 6.0, 1.2, -18.0, 0.0, "ic"),
            ("mcu", "STM32F031G4U6", "The controller that writes the AD9833 registers when it receives an I2C command (docs: configured by registers).",
             6.0, 6.0, 1.5, 12.0, 0.0, "ic")],
    gotchas=["The docs give the address 0x31 and say the unit works by configuring registers. The register map is not on the docs page, so the sketch only scans. Use the AD9833 datasheet for the register map.",
             "The AD9833 is a direct digital synthesis (DDS) chip (docs name it a programmable waveform generator): the frequency is a number you write, not a pin you set.",
             "The docs' PinMap shows only the Grove port. The output connector is not named on the page, so it is not modelled."],
    code_title="Scan the DDS I2C address", sketch_name="unit_dds_scan",
    sketch_text=uno_scan("Scans the I2C bus for the DDS unit.", "0x31"),
    wiring=uno_wires(), notes_extra="The output connector is not modelled as pins: the docs do not name it.")

unit(cid="m5-unit-digiclock", name="M5Stack Unit DigiClock", slug="Unit_DigiClock", category="output",
    summary="A 2.1 inch four-digit 7-segment clock display with a colon and decimal points, driven over I2C at 0x30.",
    specs=[("MCU", "STM32F030F4P6"), ("Communication port", "I2C @0x30 (programmable)"), ("Power supply", "DC 5V"),
           ("Display", "2.1-inch 4-digit 7-segment, with decimal point and colon"),
           ("Power consumption test, SG1", "6.6mA"), ("Power consumption test, SG7", "49.2mA"),
           ("Product size", "50.0 x 31.0 x 14.0mm")],
    size=(50.0, 31.0, 14.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("display", "2.1-inch display", "The four 7-segment digits with a colon and decimal points (docs: 2.1-inch 4-digit 7-segment display module).",
             46.0, 26.0, 4.0, 0.0, 0.0, "plastic"),
            ("mcu", "STM32F030F4P6", "The controller that drives the display over I2C (docs). The docs name a TM1637 driver scheme.",
             6.0, 6.0, 1.5, -14.0, -6.0, "ic")],
    gotchas=["The docs say the I2C address is programmable. The default they list is 0x30: scan first to see which address the unit has.",
             "The docs give the current per segment group from 6.6mA (SG1) to 49.2mA (SG7). A display with more segments lit draws more current.",
             "The docs name a TM1637 driver scheme inside. The sketch only scans; the Arduino library the docs link to does the digits."],
    code_title="Scan the DigiClock I2C address", sketch_name="unit_digiclock_scan",
    sketch_text=uno_scan("Scans the I2C bus for the DigiClock unit.", "0x30 (default)"),
    wiring=uno_wires(), notes_extra="The display and the controller are boxes placed by eye.")

unit(cid="m5-unit-rtc", name="M5Stack Unit RTC", slug="Unit_RTC",
    summary="A real-time clock unit built around an HYM8563 chip, on I2C at 0x51.",
    specs=[("RTC chip", "HYM8563 (low-power CMOS real-time clock/calendar)"),
           ("Communication interface", "I2C @0x51, maximum bus speed 400Kbps"), ("Power supply", "DC 5V"),
           ("Product size", "48.0 x 24.0 x 8.0mm")],
    size=(48.0, 24.0, 8.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("hym8563", "HYM8563", "The low-power CMOS real-time clock and calendar chip (docs).",
             6.0, 6.0, 1.2, -6.0, 0.0, "ic")],
    gotchas=["The docs give the maximum bus speed as 400 Kbps. Keep the I2C clock at or below that.",
             "The docs list 'power-off time synchronization' as a feature but do not say how it is kept powered. Check the unit's own page before you rely on the time after power loss.",
             "The docs give the address 0x51. The register map is in the HYM8563 datasheet; the sketch only scans."],
    code_title="Scan the RTC unit's I2C address", sketch_name="unit_rtc_scan",
    sketch_text=uno_scan("Scans the I2C bus for the RTC unit.", "0x51"),
    wiring=uno_wires(), notes_extra="The HYM8563 is a box placed by eye.")

unit(cid="m5-unit-tmos-pir", name="M5Stack Unit TMOS PIR", slug="Unit_TMOS_PIR",
    summary="A high-sensitivity infrared presence and motion sensor unit built around an STHS34PF80 chip, on I2C at 0x5A.",
    specs=[("Sensor chip", "STHS34PF80"), ("Communication interface", "I2C Communication @0x5A"),
           ("Product size", "32.0 x 24.0 x 8.0mm")],
    size=(32.0, 24.0, 8.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("sths34pf80", "STHS34PF80", "The infrared presence and motion sensor chip (docs).",
             6.0, 6.0, 1.2, -4.0, 0.0, "ic")],
    gotchas=["The docs give the address 0x5A. The Unit Trace in this library also uses 0x5A, so keep them on separate buses.",
             "The docs say the calibration register reverts to its default each time the device starts. If the application needs the wide operating mode, set it again at each start-up.",
             "The sketch only scans. The register map for the presence and motion bits is in the STHS34PF80 datasheet."],
    code_title="Scan the TMOS PIR I2C address", sketch_name="unit_tmos_pir_scan",
    sketch_text=uno_scan("Scans the I2C bus for the TMOS PIR unit.", "0x5A"),
    wiring=uno_wires(), notes_extra="The sensor chip is a box placed by eye.")

unit(cid="m5-unit-ultrasonic-i2c", name="M5Stack Unit Ultrasonic-I2C", slug="Unit_Ultrasonic-I2C",
    summary="An ultrasonic distance unit built around an RCWL-9620 chip, reporting the distance over I2C at 0x57. Range 2 to 450 cm.",
    specs=[("Ranging chip", "RCWL-9620"), ("Range", "2cm ~ 450cm"), ("Communication interface", "I2C @0x57"),
           ("Working current", "3mA"), ("Product size", "56.0 x 24.0 x 15.2mm")],
    size=(56.0, 24.0, 15.2),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("rcwl9620", "RCWL-9620", "The ultrasonic ranging chip (docs).",
             6.0, 6.0, 1.5, -14.0, 0.0, "ic"),
            ("transducer", "Ultrasonic transducer", "The transducer on the front of the unit. Its exact position is placed by eye.",
             10.0, 10.0, 8.0, 10.0, 0.0, "steel")],
    gotchas=["The docs give the range as 2cm ~ 450cm. A reading outside that range is not valid.",
             "The docs give the address 0x57. The docs page has no register map, so the sketch only scans. Read the unit's Arduino example before you read a distance.",
             "The docs give a working current of 3mA (spec table). Check the address with the scan before you read a distance."],
    code_title="Scan the Ultrasonic-I2C address", sketch_name="unit_ultrasonic_i2c_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Ultrasonic-I2C unit.", "0x57"),
    wiring=uno_wires(), notes_extra="The Unit Ultrasonic-IO in this library is a different, GPIO-based unit.")

unit(cid="m5-unit-vmeter", name="M5Stack Unit VMeter", slug="Unit_VMeter", category="sensor",
    summary="A voltage meter unit with an ADS1115 16-bit ADC and an isolated I2C side, measuring up to ±36 V over I2C at 0x49.",
    specs=[("ADC chip", "ADS1115 (16-bit)"), ("Measurement range", "±36V"), ("Accuracy", "1% of full scale, ±1 digit"),
           ("Communication interface", "I2C Communication @0x49"), ("Factory calibration EEPROM", "0x53"),
           ("Product size", "56.0 x 24.0 x 10.2mm")],
    size=(56.0, 24.0, 10.2),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("ads1115", "ADS1115", "The 16-bit ADC that reads the voltage (docs).",
             6.0, 6.0, 1.2, -8.0, 0.0, "ic"),
            ("terminal", "Voltage input terminal", "The input terminal for the voltage to measure. The docs' text does not name its poles, so they are not modelled.",
             10.0, 8.0, 6.0, -18.0, 0.0, "plastic")],
    gotchas=["The docs say the EEPROM at 0x53 holds the factory calibration. Do not write to it, or the readings will be wrong (docs).",
             "The docs give the address 0x49. A scan also shows 0x53 (the EEPROM), so expect two addresses.",
             "The measured voltage goes to the input terminal, not to the Grove pins. The docs give the maximum as ±36V. The docs say the I2C side is isolated from the input (isolator CA-IS3020S)."],
    code_title="Scan the VMeter I2C addresses", sketch_name="unit_vmeter_scan",
    sketch_text=uno_scan("Scans the I2C bus for the VMeter unit.", "0x49 and the EEPROM at 0x53"),
    wiring=uno_wires(), notes_extra="The terminal's poles are not modelled. The ADC and the terminal are boxes placed by eye.")

unit(cid="m5-unit-scales", name="M5Stack Unit Scales", slug="Unit_Scales", category="sensor",
    summary="A 20 kg weighing unit with a load cell and an STM32F030 converter, reporting the weight over I2C at 0x26.",
    specs=[("MCU", "STM32F030F4P6"), ("Weighing capacity", "20 kg"), ("Communication interface", "I2C @0x26"),
           ("Product size", "56.0 x 40.0 x 41.0mm")],
    size=(56.0, 40.0, 41.0),
    pins=[gnd(), v5(), sda(), scl()],
    extras=[("loadcell", "20 kg load cell", "The weighing sensor inside the unit (docs: a 20 kg weighing sensor).",
             40.0, 24.0, 14.0, 0.0, 0.0, "steel"),
            ("mcu", "STM32F030F4P6", "The controller that reads the load cell and sends the weight over I2C at 0x26 (docs).",
             6.0, 6.0, 1.5, -16.0, 0.0, "ic")],
    gotchas=["The docs give the weighing capacity as 20 kg. Do not load the unit past it.",
             "The docs give the address 0x26. The docs page has no register map, so the sketch only scans. Read the unit's Arduino example to get the weight.",
             "The load cell and the controller are placed by eye in this model; the docs give only the Product Size."],
    code_title="Scan the Scales I2C address", sketch_name="unit_scales_scan",
    sketch_text=uno_scan("Scans the I2C bus for the Scales unit.", "0x26"),
    wiring=uno_wires(), notes_extra="The load cell is a box placed by eye.")
