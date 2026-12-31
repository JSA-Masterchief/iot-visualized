"""Batch: Seeed Grove modules (part 10): I2C motion, pressure, light, humidity and position sensors.

Every pin name, supply voltage, address and spec number here is quoted from a Seeed wiki page (wiki.seeedstudio.com,
read with curl) or from the Grove System page for the socket order. Where the wiki gives no board size, the outline is
marked approximate in model_notes. Where the wiki gives no I2C address, the scan sketch has no expected value.

    python tools/gen/batch_seeed_10.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.seeedstudio.com/"
BT = 1.6
UNO = "arduino-uno-r3"
PCB = {"blue": (0.03, 0.14, 0.42), "green": (0.04, 0.32, 0.10), "black": (0.02, 0.02, 0.025)}
CAMERA = [16, 22, 34]
FQBN = "arduino:avr:uno"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def src(slug, used):
    return S("Seeed wiki: " + slug.replace("_", " ").replace("-", " "), WIKI + slug + "/", used)


def gsys():
    return S("Seeed wiki: Grove System", WIKI + "Grove_System/",
             "Grove socket order: pin 1 yellow, pin 2 white, pin 3 red VCC, pin 4 black GND; I2C modules: SCL yellow, SDA white")


def grove_build(doc, W, H, colour, pins4, body=()):
    """Board W x H with a 4-pin Grove socket on the bottom edge. pins4 is in socket order: GND, VCC, white, yellow."""
    y = -H / 2 + 3.0
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""',
         "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb_grove_{colour}", {PCB[colour]}, 0, .5), 0.0)',
         f'kit.box("grove_housing", 8.4, 4.4, 4.2, 0, {y}, BT, P["white"], 0.2)']
    for i, pid in enumerate(pins4):
        x = -3.0 + 2.0 * i
        L.append(f'kit.box("grove_pin", 0.5, 0.5, 4.0, {x}, {y}, BT + 0.2, P["gold"], 0.05)')
        L.append(f'kit.pin_anchor("{pid}", {x}, {y - 3.6}, BT + 1.0)')
    L += list(body)
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def scan_sketch(title, expect, note):
    """A library-free I2C scan. expect is the 7-bit address as text (e.g. '0x40') or None."""
    head = [f"// I2C scan for the {title}. {note}",
            "// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL (the Uno's I2C pins).", "#include <Wire.h>", ""]
    if expect:
        head.append(f"const uint8_t WIKI_ADDR = {expect};   // the address the wiki gives")
        head.append("")
    body = """void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found a device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.print(addr, HEX);
      if (ADDR_MATCH) Serial.print("  (the address the wiki gives)");
      Serial.println();
      found++;
    }
  }
  if (found == 0) Serial.println("no devices: check VCC, GND, SDA and SCL");
  Serial.println("---");
  delay(3000);
}
"""
    body = body.replace("ADDR_MATCH", "addr == WIKI_ADDR" if expect else "false")
    return "\n".join(head) + "\n" + body


def module_entry(cid, *, name, category, summary, interfaces, specs, pins, parts_, gotchas, notes, sources,
                 build, code_title, libraries, wiring, sketch_name, sketch):
    # keep the model and the data in step: the Grove socket always has 4 pins (an unused white lead is NC),
    # and every listed part needs an anchor (placed at the board centre when the body list did not place one)
    if 'pin_anchor("NC"' in build and not any(p["id"] == "NC" for p in pins):
        pins = list(pins) + [P_("NC", "NC", "nc", "Not connected (the white lead of the Grove socket).")]
    for p in parts_:
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, BT + 2.0)\nkit.export()')
    data = dict(name=name, category=category, summary=summary, interfaces=interfaces, camera=CAMERA,
                specs=specs, pins=pins, parts=parts_, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=FQBN, libraries=libraries), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch)


def i2c_pins(vmin, vmax, vtext):
    return [P_("GND", "GND", "gnd", "Ground (black lead)."),
            P_("VCC", "VCC", "power", vtext, accepts=[vmin, vmax]),
            P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's Grove socket order). Connect to the board's SDA pin."),
            P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's Grove socket order). Connect to the board's SCL pin.")]


I2C_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]


# ---------------------------------------------------------------- 1. MMA7660FC 3-axis accelerometer (+/-1.5 g)
module_entry(
    "seeed-grove-accelerometer-1-5g", name="Grove 3-axis digital accelerometer (±1.5 g, MMA7660FC)", category="sensor",
    summary="A small 3-axis accelerometer on a Grove board, for tilt and slow motion. It reads over I2C in the ±1.5 g range.",
    interfaces=["I2C"],
    specs=[["Working voltage", "3.0 to 5.5 V (wiki Specifications)"],
           ["Test range", "±1.5 g (wiki Specifications)"],
           ["Sensitivity", "21 LSB/g (wiki Specifications)"],
           ["Active mode current", "47 μA at 1 ODR (wiki Specifications)"],
           ["Standby mode current", "2 μA (wiki Specifications)"],
           ["I2C address", "0x4C (wiki GrovePi demo comment)"]],
    pins=i2c_pins(3.0, 5.5, "Working voltage 3.0 to 5.5 V (wiki Specifications)."),
    parts_=[part("mma7660", "MMA7660FC accelerometer", "MMA7660FC 3-axis accelerometer (chip name in the wiki demo).")],
    gotchas=["The wiki's GrovePi demo gives the I2C address as 0x4C. Check the scan before you write code.",
             "The range is ±1.5 g. For shocks or fast motion, use a wider-range accelerometer.",
             "The wiki says the INT pad on the board can be wired to an interrupt pin for interrupt use. That pad is not modelled here."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-3-Axis_Digital_Accelerometer-1.5g", "working voltage 3.0-5.5 V, ±1.5 g, 21 LSB/g, 47 μA active, 2 μA standby, I2C address 0x4c in the GrovePi demo comment"), gsys()],
    build=grove_build("Seeed Grove 3-axis accelerometer (MMA7660FC, +/-1.5 g).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("mma_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("mma7660", 0, 4, BT + 1.0)']),
    code_title="Scan the MMA7660FC on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_mma7660",
    sketch=scan_sketch("Grove 3-axis accelerometer (MMA7660FC)", "0x4C",
                       "The wiki's GrovePi demo gives 0x4C."))


# ---------------------------------------------------------------- 2. LIS3DHTR 3-axis accelerometer (I2C 0x19)
module_entry(
    "seeed-grove-lis3dhtr", name="Grove 3-axis digital accelerometer (LIS3DHTR)", category="sensor",
    summary="A 3-axis accelerometer on a Grove board with selectable ranges. It is set to I2C address 0x19, which moves to 0x18 when its SDO pin is tied to GND.",
    interfaces=["I2C"],
    specs=[["Power supply", "3/5 V (wiki specification table)"],
           ["Measurement range", "±2 g, ±4 g, ±8 g, ±16 g, selectable (wiki Features)"],
           ["Interfaces", "I2C, SPI, ADC (wiki specification table); this model uses I2C"],
           ["I2C address", "0x19 default; 0x18 when SDO is connected to GND (wiki specification table)"],
           ["Interrupt", "one interrupt pin reserved (wiki specification table)"]],
    pins=i2c_pins(3.0, 5.0, "Power supply 3/5 V (wiki specification table)."),
    parts_=[part("lis3dhtr", "LIS3DHTR accelerometer", "LIS3DHTR 3-axis digital accelerometer on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x19 as the default I2C address and 0x18 when SDO is tied to GND. Check the scan result first.",
             "The wiki's table lists SPI and ADC modes too. The SPI mode needs the CS pin tied to GND; this model only covers I2C.",
             "The wiki gives 3/5 V as the supply. Do not power it from a 3.3 V board's 5 V pin."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-3-Axis-Digital-Accelerometer-LIS3DHTR", "power supply 3/5 V, ±2/±4/±8/±16 g, I2C/SPI/ADC interfaces, I2C 0x19 default and 0x18 with SDO to GND, interrupt pin reserved"), gsys()],
    build=grove_build("Seeed Grove 3-axis accelerometer (LIS3DHTR).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("lis_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("lis3dhtr", 0, 4, BT + 1.0)']),
    code_title="Scan the LIS3DHTR on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_lis3dhtr",
    sketch=scan_sketch("Grove 3-axis accelerometer (LIS3DHTR)", "0x19",
                       "The wiki gives 0x19 default (0x18 when SDO is grounded)."))


# ---------------------------------------------------------------- 3. Grove 3-axis digital gyro (ITG-3200)
module_entry(
    "seeed-grove-digital-gyro", name="Grove 3-axis digital gyro (ITG-3200)", category="sensor",
    summary="A 3-axis gyroscope on a Grove board. It reports angular rate over I2C in a ±2000 degrees per second range.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V, 5 V (wiki Features)"],
           ["Operation current", "6.5 mA (wiki Features)"],
           ["Standby current", "5 μA (wiki Features)"],
           ["Full scale range", "±2000 °/s (wiki Features)"],
           ["Sensitivity", "14 LSB per °/s (wiki Features); 14.375 LSB per °/s (wiki Features list)"],
           ["Acceleration tolerance", "10,000 g for 0.3 ms (wiki Features)"],
           ["Bus", "Fast-Mode I2C (400 kHz) (wiki Features)"]],
    pins=i2c_pins(3.3, 5.0, "Supply voltage 3.3 V or 5 V (wiki Features)."),
    parts_=[part("itg3200", "ITG-3200 gyro", "ITG-3200 3-axis digital gyro on a Grove board (wiki: based on ITG 3200).")],
    gotchas=["The wiki gives two sensitivity numbers: 14 LSB per °/s and 14.375 LSB per °/s, both in its Features list. Check the chip datasheet before you convert raw data.",
             "A gyro reports rotation rate, not angle. Integrate over time and expect drift.",
             "The wiki gives 5 μA standby current and 6.5 mA operation current. Plan power budgets with the operating figure."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page. The wiki does not give an I2C address, so the scan has no expected value.",
    sources=[src("Grove-3-Axis_Digital_Gyro", "based on ITG 3200; supply 3.3 V / 5 V; operation current 6.5 mA; standby 5 μA; sensitivity 14 LSB per °/s; ±2000 °/s; 14.375 LSB per °/s; Fast-Mode I2C 400 kHz"), gsys()],
    build=grove_build("Seeed Grove 3-axis digital gyro (ITG-3200).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("gyro_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("itg3200", 0, 4, BT + 1.0)']),
    code_title="Scan the ITG-3200 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_itg3200",
    sketch=scan_sketch("Grove 3-axis digital gyro (ITG-3200)", None,
                       "The wiki gives no I2C address, so the scan lists whatever answers."))


# ---------------------------------------------------------------- 4. Grove barometer (BMP180)
module_entry(
    "seeed-grove-bmp180", name="Grove barometer (BMP180)", category="sensor",
    summary="A Grove barometer with a BMP180 that reads pressure and temperature over I2C. Its address is 0x77.",
    interfaces=["I2C"],
    specs=[["Voltage", "3 V to 5.5 V VDC (wiki specification table, typical 5 V)"],
           ["Pressure range", "300 hPa to 1100 hPa (wiki specification table)"],
           ["Operational temperature", "-40 °C to +85 °C, ±2 °C temperature accuracy (wiki Features)"],
           ["I2C address", "0x77 (wiki Features)"],
           ["Current", "1.1 to 20 μA (wiki specification table)"]],
    pins=i2c_pins(3.0, 5.5, "Voltage 3 to 5.5 VDC (wiki specification table)."),
    parts_=[part("bmp180", "BMP180 pressure sensor", "BMP180 pressure and temperature sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x77 as the I2C address. Check the scan first.",
             "Pressure is given in hPa. Altitude is not on the wiki's table; compute it from pressure yourself.",
             "The wiki's table gives 3 to 5.5 V. It is a 5 V-friendly module on a 5 V Uno."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Barometer_Sensor-BMP180", "digital two wire I2C; voltage 3 / 5 / 5.5 VDC; pressure range 300-1100 hPa; ±2 °C; -40 to +85 °C; I2C address 0x77"), gsys()],
    build=grove_build("Seeed Grove barometer (BMP180).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("bmp180_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("bmp180", 0, 4, BT + 1.0)']),
    code_title="Scan the BMP180 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_bmp180",
    sketch=scan_sketch("Grove barometer (BMP180)", "0x77", "The wiki gives 0x77."))


# ---------------------------------------------------------------- 5. Grove high-precision barometer (DPS310)
module_entry(
    "seeed-grove-dps310", name="Grove high-precision barometer (DPS310)", category="sensor",
    summary="A Grove barometer with a DPS310 for precise pressure readings. It works over I2C at 0x77, or at 0x76 when its address pad is shorted.",
    interfaces=["I2C", "SPI"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Operating air pressure", "300 to 1200 hPa (wiki specification table)"],
           ["Precision", "±0.002 hPa (wiki specification table)"],
           ["Accuracy (relative)", "±0.06 hPa (wiki Features)"],
           ["I2C address", "0x77 default; 0x76 when short-circuited (wiki specification table)"],
           ["Temperature range", "-40 to 85 °C (wiki Features)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki specification table)."),
    parts_=[part("dps310", "DPS310 pressure sensor", "DPS310 high-precision pressure sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x77 as the default I2C address and 0x76 when the address pad is shorted. Check the scan first.",
             "The wiki says SPI and I2C share pins, so an address of 0x76 blocks SPI. This model covers I2C only.",
             "The wiki's precision figure (±0.002 hPa) is not an absolute accuracy. Its absolute accuracy is ±1 hPa (wiki Features)."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-High-Precision-Barometric-Pressure-Sensor-DPS310", "operating voltage 3.3V / 5V; 300-1200 hPa; precision ±0.002 hPa; relative ±0.06 hPa; absolute ±1 hPa; I2C 0x77 default, 0x76 when short-circuited; I2C and SPI; -40 to 85 °C"), gsys()],
    build=grove_build("Seeed Grove high-precision barometer (DPS310).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("dps_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("dps310", 0, 4, BT + 1.0)']),
    code_title="Scan the DPS310 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_dps310",
    sketch=scan_sketch("Grove high-precision barometer (DPS310)", "0x77",
                       "The wiki gives 0x77 default (0x76 when short-circuited)."))


# ---------------------------------------------------------------- 6. Grove I2C colour sensor (2.0 x 4.0 cm board)
module_entry(
    "seeed-grove-i2c-color-sensor", name="Grove I2C colour sensor (16-bit)", category="sensor",
    summary="A colour sensor on a Grove board with 16-bit digital output over I2C. It has a SYNC input that locks its reading to a pulsed light source.",
    interfaces=["I2C"],
    specs=[["VCC", "3.3 to 6.0 V (wiki Specifications)"],
           ["I2C speed", "400 kHz (wiki Specifications)"],
           ["PCB size", "2.0 cm x 4.0 cm (wiki Specifications)"],
           ["Output", "16-bit digital over I2C (wiki Features)"],
           ["Operating temperature", "-40 °C to 85 °C (wiki Features)"],
           ["Interrupt", "programmable upper and lower thresholds (wiki Features)"]],
    pins=i2c_pins(3.3, 6.0, "VCC 3.3 to 6.0 V (wiki Specifications)."),
    parts_=[part("color_sensor", "colour sensor chip", "Colour sensor chip on the Grove board (the wiki does not name the chip).")],
    gotchas=["The wiki gives 3.3 to 6.0 V for VCC. A 5 V Uno is inside that range.",
             "The SYNC input is for locking readings to a modulated light source. Leave it unconnected for ordinary ambient readings.",
             "The wiki does not name the chip or give an I2C address. Check the scan result before writing code."],
    notes="The wiki gives PCB size 2.0 cm x 4.0 cm (outline 20 x 40 mm). Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-I2C_Color_Sensor", "PCB size 2.0 cm x 4.0 cm; VCC 3.3-6.0 V; I2C 400 kHz; 16-bit digital output with I2C; SYNC input; -40 to 85 °C"), gsys()],
    build=grove_build("Seeed Grove I2C colour sensor.", 20.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("color_chip", 5.0, 5.0, 1.2, 0, 6, BT, P["ic"], 0.1)',
                            'kit.box("color_window", 4.0, 4.0, 1.0, 0, 6, BT + 1.2, P["plastic"], 0.2)',
                            'kit.part_anchor("color_sensor", 0, 6, BT + 2.2)']),
    code_title="Scan the colour sensor on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_color_sensor",
    sketch=scan_sketch("Grove I2C colour sensor", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 7. Grove I2C UV sensor (VEML6070)
module_entry(
    "seeed-grove-uv-veml6070", name="Grove I2C UV sensor (VEML6070)", category="sensor",
    summary="A UV-A sensor on a Grove board that reads over I2C. It answers at 0x38 and 0x39, which the wiki calls its data LSB and MSB addresses.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Spectral range", "320 to 410 nm (wiki specification table)"],
           ["Peak sensitivity", "355 nm (wiki specification table)"],
           ["UVA sensitivity", "5 μW/cm2/step typical (wiki specification table)"],
           ["I2C addresses", "0x38 (data LSB) and 0x39 (data MSB) (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki specification table)."),
    parts_=[part("veml6070", "VEML6070 UV sensor", "VEML6070 UV-A sensor on a Grove board (wiki name).")],
    gotchas=["The wiki says the sensor uses two addresses, 0x38 for data LSB and 0x39 for data MSB. Scan first; both should answer.",
             "It measures UV-A (320 to 410 nm) only. It does not give a UV index.",
             "The wiki's caution note says the sensor has three I2C addresses. Read the chip datasheet for the full address map."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-I2C_UV_Sensor-VEML6070", "operating voltage 3.3V / 5V; spectral range 320-410 nm; peak 355 nm; UVA sensitivity 5 μW/cm2/step; I2C 0x38 (data LSB) / 0x39 (data MSB)"), gsys()],
    build=grove_build("Seeed Grove I2C UV sensor (VEML6070).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("uv_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.box("uv_window", 2.5, 2.5, 1.0, 0, 4, BT + 1.0, P["plastic"], 0.2)',
                            'kit.part_anchor("veml6070", 0, 4, BT + 2.0)']),
    code_title="Scan the VEML6070 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_veml6070",
    sketch=scan_sketch("Grove I2C UV sensor (VEML6070)", "0x38", "The wiki lists 0x38 and 0x39; the scan should show both."))


# ---------------------------------------------------------------- 8. Grove temperature and humidity sensor (HDC1000)
module_entry(
    "seeed-grove-hdc1000", name="Grove temperature and humidity sensor (HDC1000)", category="sensor",
    summary="A Grove board with an HDC1000 digital temperature and humidity sensor on I2C. It is accurate to ±3 %RH and ±0.2 °C per the wiki.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3 / 5 VDC (wiki specification table)"],
           ["Working current", "0.12 to 90 μA (wiki specification table)"],
           ["Relative humidity accuracy", "±3 %RH typical (wiki specification table)"],
           ["Relative humidity range", "0 to 100 %RH typical (wiki specification table)"],
           ["Temperature accuracy", "±0.2 °C (wiki specification table)"],
           ["Temperature range", "-40 to 125 °C (wiki specification table)"],
           ["Dimension", "40 x 20 mm (wiki specification table)"]],
    pins=i2c_pins(3.0, 5.0, "Supply voltage 3 / 5 VDC (wiki specification table)."),
    parts_=[part("hdc1000", "HDC1000 sensor", "HDC1000 digital temperature and humidity sensor (wiki: designed by Texas Instruments).")],
    gotchas=["The wiki says the I2C address is configurable but gives no default value. Run the scan before you write code.",
             "The wiki's operating range is -20 to 85 °C, narrower than the -40 to 125 °C sensor range in its table.",
             "Let the sensor settle after power-up before you trust its first reading."],
    notes="The wiki gives dimension 40 x 20 mm. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-TemperatureAndHumidity_Sensor-HDC1000", "HDC1000 sensor, IIC interface, supply 3 / 5 VDC, working current 0.12 / 90 uA, RH accuracy ±3 %RH, temperature accuracy ±0.2 °C, -40 to 125 °C, operating -20 to 85 °C, dimension 40*20 mm"), gsys()],
    build=grove_build("Seeed Grove temperature and humidity sensor (HDC1000).", 40.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("hdc_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.box("hdc_vent", 6.0, 6.0, 2.0, 0, 4, BT + 1.0, P["mesh"], 0.2)',
                            'kit.part_anchor("hdc1000", 0, 4, BT + 3.0)']),
    code_title="Scan the HDC1000 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_hdc1000",
    sketch=scan_sketch("Grove temperature and humidity sensor (HDC1000)", None,
                       "The wiki gives no default address (it says the address is configurable)."))


# ---------------------------------------------------------------- 9. Grove magnetic rotary position sensor (AS5600)
module_entry(
    "seeed-grove-as5600", name="Grove 12-bit magnetic rotary position sensor (AS5600)", category="sensor",
    summary="A magnetic angle sensor on a Grove board. It reads a magnet's angle at 12-bit resolution over I2C, or as an analog or PWM output.",
    interfaces=["I2C", "Analog", "PWM"],
    specs=[["Supply voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Operating ambient temperature", "-40 to 125 °C (wiki Specification table)"],
           ["Input current", "-100 to 100 mA (wiki Specification table)"],
           ["Angle range", "maximum angle programmable from 18° to 360° (wiki Specification table)"],
           ["Output resolution", "12-bit DAC (wiki Specification table)"],
           ["I2C address", "0x36 default, not changeable (wiki Specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply voltage 3.3 V / 5 V (wiki Specification table)."),
    parts_=[part("as5600", "AS5600 magnetic angle sensor", "AS5600 12-bit magnetic rotary position sensor on a Grove board (wiki name).")],
    gotchas=["The wiki says the I2C address is 0x36 and cannot be changed. Check the scan first.",
             "The sensor reads the direction of a magnet placed over it. Keep the magnet centred and at the distance the datasheet specifies.",
             "The wiki also lists an analog or PWM output. This model wires only the I2C pins."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-12-bit-Magnetic-Rotary-Position-Sensor-AS5600", "supply voltage 3.3V / 5V; -40 to 125 °C; input current -100 to 100 mA; angle 18° to 360°; I2C default address 0x36 non-changeable; analog/PWM output; 12-bit DAC"), gsys()],
    build=grove_build("Seeed Grove magnetic rotary position sensor (AS5600).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("as_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("as5600", 0, 4, BT + 1.0)']),
    code_title="Scan the AS5600 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_as5600",
    sketch=scan_sketch("Grove magnetic rotary position sensor (AS5600)", "0x36", "The wiki gives 0x36 (not changeable)."))


# ---------------------------------------------------------------- 10. Grove human presence sensor (AK9753)
module_entry(
    "seeed-grove-ak9753", name="Grove human presence sensor (AK9753)", category="sensor",
    summary="An infrared presence and motion sensor on a Grove board. It reports presence within about 3 m over I2C, at address 0x64 by default.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Operating temperature", "-30 °C to 85 °C (wiki specification table)"],
           ["Human presence detect range", "less than 3 m (wiki specification table)"],
           ["IR output resolution", "16 bit (wiki specification table)"],
           ["Temperature measurement range", "-10 °C to 60 °C (wiki specification table)"],
           ["I2C address", "0x64 default; 0x65 and 0x66 configurable (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki specification table)."),
    parts_=[part("ak9753", "AK9753 IR sensor", "AK9753 infrared human presence sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x64 as the default I2C address, with 0x65 and 0x66 as options. Check the scan first.",
             "The detect range is under 3 m, and the sensor is for human bodies, not fine motion tracking.",
             "The wiki's table gives -10 to 60 °C for its temperature measurement range. Readings outside that range are not covered."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Human_Presence_Sensor-AK9753", "operating voltage 3.3V / 5V; -30 to 85 °C; presence range < 3 m; 16-bit IR output; -10 to 60 °C; I2C 0x64 default, 0x65 / 0x66 configurable"), gsys()],
    build=grove_build("Seeed Grove human presence sensor (AK9753).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ak_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.box("ak_window", 3.0, 3.0, 1.5, 0, 4, BT + 1.0, P["crystal"], 0.2)',
                            'kit.part_anchor("ak9753", 0, 4, BT + 2.5)']),
    code_title="Scan the AK9753 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_ak9753",
    sketch=scan_sketch("Grove human presence sensor (AK9753)", "0x64", "The wiki gives 0x64 default (0x65 and 0x66 configurable)."))
