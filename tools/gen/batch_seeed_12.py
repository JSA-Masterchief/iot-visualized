"""Batch: Seeed Grove modules (part 12): I2C accelerometers, gesture and thermal sensors, NFC, BlinkM and hubs.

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




# ---------------------------------------------------------------- 1. Grove BlinkM smart LED adapter (I2C)
module_entry(
    "seeed-grove-blinkm", name="Grove BlinkM smart LED adapter", category="output",
    summary="An adapter board that lets a BlinkM (or MinM) smart RGB LED plug into a Grove socket. The LED is controlled over I2C.",
    interfaces=["I2C"],
    specs=[["Voltage", "3.6 V to 5.2 V VDC, typical 5.0 V (wiki specification table)"],
           ["Current", "60 mA (wiki specification table)"],
           ["Communication protocol", "I2C (wiki specification table)"],
           ["Model", "LED42149P (wiki page)"]],
    pins=i2c_pins(3.6, 5.2, "Voltage 3.6 to 5.2 VDC, typical 5.0 V (wiki specification table)."),
    parts_=[part("blinkm", "BlinkM smart RGB LED", "BlinkM smart RGB LED that plugs into the adapter's press-fit holes (wiki: BlinkM or MinM).")],
    gotchas=["The wiki says the BlinkM plugs into the adapter's press-fit holes. The LED itself is not part of the Grove board.",
             "The wiki gives 60 mA current. Several BlinkMs on one 5V pin can exceed the Uno's budget.",
             "The wiki gives no I2C address for the BlinkM. Run a scan before you send commands."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The BlinkM itself is drawn as an approximate block. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-BlinkM", "Grove-BlinkM is made for ThingM I2C smart LED; press-fit header holes; voltage 3.6 / 5.0 / 5.2 VDC; current 60 mA; communication protocol I2C; model LED42149P"), gsys()],
    build=grove_build("Seeed Grove adapter for a BlinkM smart LED.", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("blinkm_led", 10.0, 10.0, 6.0, 0, 6, BT, P["white"], 0.4)',
                            'kit.part_anchor("blinkm", 0, 6, BT + 6.0)']),
    code_title="Scan the BlinkM on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_blinkm",
    sketch=scan_sketch("Grove BlinkM smart LED adapter", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 2. Grove Qwiic (STEMMA QT) hub
module_entry(
    "seeed-grove-qwiic-hub", name="Grove Qwiic hub", category="module",
    summary="A small board that joins a Grove socket to two Qwiic (STEMMA QT) connectors on one I2C bus. It lets Qwiic and Grove modules share the bus.",
    interfaces=["I2C"],
    specs=[["Interfaces", "2 JST SH I2C connectors and a Grove interface (wiki specification table)"],
           ["Power supply", "3.3 V, 5 V (wiki specification table)"],
           ["Appearance size", "25.4 mm x 17.8 mm (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Power supply 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("qwiic_hub", "Qwiic hub board", "Grove-to-Qwiic I2C hub board (wiki name). The two JST SH connectors are not modelled.")],
    gotchas=["The two Qwiic (JST SH) connectors are not part of this model. Use the Grove socket to reach the Uno's I2C bus.",
             "The wiki says it works with 3.3 V and 5 V. Keep the Qwiic devices on the same supply as the bus they share.",
             "Each device on the bus needs its own I2C address. Scan after you join devices."],
    notes="The wiki gives the appearance size 25.4 mm x 17.8 mm, so the board outline is that size. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Qwiic-Hub", "interaction connector of Grove and Qwiic (STEMMA QT); 2 JST SH I2C interfaces plus Grove interface; power supply 3.3 V / 5 V; appearance size 25.4x17.8 mm"), gsys()],
    build=grove_build("Seeed Grove Qwiic hub.", 25.4, 17.8, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("hub_chip", 3.0, 3.0, 1.0, -6, 3, BT, P["ic"], 0.1)',
                            'kit.box("qwiic_a", 4.0, 3.0, 3.0, 6, 3, BT, P["white"], 0.2)',
                            'kit.part_anchor("qwiic_hub", 0, 3, BT + 1.0)']),
    code_title="Scan the I2C bus through the Qwiic hub", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_qwiic_hub",
    sketch=scan_sketch("Grove Qwiic hub", None, "Any device on the joined Qwiic or Grove bus should answer."))


# ---------------------------------------------------------------- 3. Grove lightning sensor (AS3935)
module_entry(
    "seeed-grove-lightning-as3935", name="Grove lightning sensor (AS3935)", category="sensor",
    summary="A lightning detector on a Grove board. It reports the distance and count of storms within about 40 km over I2C, or SPI through its output.",
    interfaces=["I2C", "SPI"],
    specs=[["Input voltage", "5 V or 3.3 V, chosen with solder pads (wiki parameter table)"],
           ["Communication", "I2C standard; SPI using the provided output (wiki parameter table)"],
           ["Maximum detection range", "40 km (wiki parameter table)"],
           ["Programmable", "yes, through registers (wiki parameter table)"],
           ["Chip", "AS3935 (wiki page name)"]],
    pins=i2c_pins(3.3, 5.0, "Input voltage 5 V or 3.3 V, chosen with solder pads (wiki parameter table)."),
    parts_=[part("as3935", "AS3935 lightning sensor", "AS3935 lightning detector on a Grove board (wiki name).")],
    gotchas=["The wiki says the supply is 5 V or 3.3 V, chosen with solder pads. Check the pad setting for your board before you connect it.",
             "The wiki's maximum detection range is 40 km. It is a storm-distance alert, not a precise strike locator.",
             "The wiki gives no I2C address. Run a scan before you write code."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("grove-lightning-sensor-as3935", "parameter table: input voltage 5 Volt or 3.3 Volt (select solder pads); communication I2C standard, SPI using the provided output; maximum detection range 40 km; programmable registers"), gsys()],
    build=grove_build("Seeed Grove lightning sensor (AS3935).", 20.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("as_chip", 6.0, 6.0, 1.0, 0, 8, BT, P["ic"], 0.1)',
                            'kit.box("as_antenna", 10.0, 10.0, 0.6, 0, 16, BT, P["gold"], 0.1)',
                            'kit.part_anchor("as3935", 0, 8, BT + 1.0)']),
    code_title="Scan the AS3935 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_as3935",
    sketch=scan_sketch("Grove lightning sensor (AS3935)", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 4. Grove vibration sensor (D7S, I2C)
module_entry(
    "seeed-grove-d7s-vibration", name="Grove vibration sensor (D7S)", category="sensor",
    summary="A vibration and earthquake sensor on a Grove board. It measures acceleration up to ±6 g over I2C.",
    interfaces=["I2C"],
    specs=[["Chip", "D7S (wiki specification)"],
           ["Measurement range", "±6 g (wiki specification)"],
           ["Communication interface", "I2C (wiki specification)"],
           ["Grove connector", "4-pin HY2.0 (wiki specification)"],
           ["Operating voltage", "3.3 / 5 V (wiki specification)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 / 5 V (wiki specification)."),
    parts_=[part("d7s", "D7S vibration sensor", "D7S vibration sensor on a Grove board, I2C output, ±6 g (wiki name).")],
    gotchas=["The wiki gives I2C as the communication interface. Scan first; the wiki gives no address.",
             "The range is ±6 g. Use it for vibration and earthquake detection, not for steady tilt readings.",
             "The wiki's pin map is an image. The Grove socket order here comes from the Grove System page."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("grove-d7s-vibration-sensor", "chip D7S; measurement range ±6g; communication interface I2C; Grove connector 4-pin HY2.0; operating voltage 3.3/5V"), gsys()],
    build=grove_build("Seeed Grove vibration sensor (D7S).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("d7s_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("d7s", 0, 4, BT + 1.0)']),
    code_title="Scan the D7S on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_d7s",
    sketch=scan_sketch("Grove vibration sensor (D7S)", None, "The wiki gives no address."))


# ---------------------------------------------------------------- 5. Grove NFC tag reader (ST25DV64K, I2C)
module_entry(
    "seeed-grove-nfc-st25dv64", name="Grove NFC reader (ST25DV64K)", category="module",
    summary="An NFC tag board on a Grove connector, built on an ST25DV64K. It talks to NFC Type 5 tags at 13.56 MHz over I2C.",
    interfaces=["I2C"],
    specs=[["Chip", "ST25DV64K (wiki specification)"],
           ["Operating frequency", "13.56 MHz (wiki specification)"],
           ["Tag standards", "ISO/IEC 15693 and NFC Forum Type 5 (wiki overview)"],
           ["Communication interface", "I2C (wiki specification)"],
           ["Grove connector", "HY2.0 4-pin (wiki overview)"],
           ["Supply", "3.3 V and 5 V systems (wiki overview)"]],
    pins=i2c_pins(3.3, 5.0, "Works with 3.3 V and 5 V systems (wiki overview)."),
    parts_=[part("st25dv64", "ST25DV64K NFC chip", "ST25DV64K NFC tag chip on a Grove board, I2C side (wiki name).")],
    gotchas=["The wiki says the board works with 3.3 V and 5 V. It does not say which tags are supported beyond ISO/IEC 15693 and NFC Type 5.",
             "The NFC antenna is on the board. Keep metal objects away from it while reading.",
             "The wiki gives no I2C address, so run a scan before you write code."],
    notes="The wiki gives no board size, so the 20 x 30 mm outline is approximate; the antenna is drawn as an approximate block. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("grove-nfc-st25dv64", "ST25DV64K chip; standard Grove connector HY2.0 4-pin; works with 3.3V and 5V; ISO/IEC 15693 and NFC Forum Type 5; operating frequency 13.56 MHz; I2C communication interface"), gsys()],
    build=grove_build("Seeed Grove NFC reader (ST25DV64K).", 20.0, 30.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("nfc_antenna", 16.0, 16.0, 0.4, 0, 9, BT, P["gold"], 0.1)',
                            'kit.box("nfc_chip", 4.0, 4.0, 1.0, 0, 3, BT, P["ic"], 0.1)',
                            'kit.part_anchor("st25dv64", 0, 3, BT + 1.0)']),
    code_title="Scan the ST25DV64K on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_st25dv64",
    sketch=scan_sketch("Grove NFC reader (ST25DV64K)", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 6. Grove 3-axis accelerometer (ADXL372, +/-200 g)
module_entry(
    "seeed-grove-adxl372", name="Grove 3-axis digital accelerometer (±200 g, ADXL372)", category="sensor",
    summary="A high-g 3-axis accelerometer on a Grove board, rated to ±200 g. It runs at 3.3 V or 5 V and is wired to the I2C port.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Measurement range", "±200 g (wiki Features)"],
           ["Power", "22 μA at 3200 Hz ODR (wiki Features)"],
           ["Operating ambient temperature", "-40 °C to 125 °C (wiki specification table)"],
           ["Offset", "0 g offset ±1 g typical (wiki specification table)"],
           ["Output interface", "digital (wiki specification table)"],
           ["ADC", "12-bit built-in ADC (wiki Features)"]],
    pins=i2c_pins(3.3, 5.0, "Supply voltage 3.3 V / 5 V (wiki specification table)."),
    parts_=[part("adxl372", "ADXL372 accelerometer", "ADXL372 ±200 g 3-axis accelerometer on a Grove board (wiki name).")],
    gotchas=["The wiki says connect it to the I2C port of the base shield, and gives 3.3 V / 5 V as the supply.",
             "At ±200 g the sensor is for shock and impact. Its 0 g offset is ±1 g typical, so calibrate for tilt work.",
             "The wiki's offset figure is typical, not a limit. Check the chip datasheet for the limits."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-3-Axis_Digital_Accelerometer_200g-ADXL372", "large measuring range ±200g; 22 μA at 3200 Hz ODR; 12-bit ADC; supply voltage 3.3V / 5V; operating -40 to 125 °C; 0g offset ±1g (Typ.); output interface digital; connect to the I2c port of the Base Shield"), gsys()],
    build=grove_build("Seeed Grove 3-axis digital accelerometer (ADXL372, ±200 g).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("adxl_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("adxl372", 0, 4, BT + 1.0)']),
    code_title="Scan the ADXL372 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_adxl372",
    sketch=scan_sketch("Grove 3-axis digital accelerometer (ADXL372)", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 7. Grove 6-axis accelerometer and gyro (BMI088)
module_entry(
    "seeed-grove-bmi088", name="Grove 6-axis accelerometer and gyroscope (BMI088)", category="sensor",
    summary="A 6-axis IMU on a Grove board with a BMI088 accelerometer and gyro. It runs at 3.3 V or 5 V over I2C, through a level shifter on 5 V buses.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Accelerometer range", "±3 g, ±6 g, ±12 g, ±24 g (wiki specification table)"],
           ["Accelerometer sensitivity", "10920 LSB/g at ±3 g (wiki specification table)"],
           ["Gyroscope range", "±125 °/s, ±250 °/s, ±500 °/s (wiki specification table)"],
           ["Chip operating voltage", "2.4 to 3.6 V (wiki schematic note)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki specification table)."),
    parts_=[part("bmi088", "BMI088 IMU", "BMI088 6-axis accelerometer and gyroscope on a Grove board (wiki name).")],
    gotchas=["The wiki says the chip needs 2.4 to 3.6 V. Its regulator (XC6206P30) gives 3.0 V from a 1.8 to 6.0 V input, so 3.3 V or 5 V both work.",
             "The wiki says the sensor's I2C bus runs at 3.3 V and shows a level-shifter circuit for a 5 V Arduino bus. Use that setup on a 5 V Uno.",
             "The wiki gives the accelerometer sensitivity at ±3 g only. The other ranges use the scale values from the wiki's table."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-6-Axis_Accelerometer%26Gyroscope_BMI088", "operating voltage 3.3V / 5V; accelerometer ±3g @10920 LSB/g, ±6g, ±12g, ±24g; gyroscope ±125/±250/±500 °/s; BMI088 operating voltage 2.4-3.6V; I2C bus at 3.3 V with a bi-directional level shifter for a 5 V bus"), gsys()],
    build=grove_build("Seeed Grove 6-axis accelerometer and gyroscope (BMI088).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("bmi_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("bmi088", 0, 4, BT + 1.0)']),
    code_title="Scan the BMI088 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_bmi088",
    sketch=scan_sketch("Grove 6-axis accelerometer and gyroscope (BMI088)", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 8. Grove colour sensor V3.0 (I2C)
module_entry(
    "seeed-grove-color-sensor-v3", name="Grove colour sensor V3.0 (I2C)", category="sensor",
    summary="A colour sensor on a Grove board, version 3.0. It reads red, green, blue and clear channels over I2C and runs at 3.3 V or 5 V.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V to 5 V (wiki specification table)"],
           ["Current consumption", "200 μA (wiki specification table)"],
           ["Color channels", "red, green, blue and clear (wiki specification table)"],
           ["Resolution", "16-bit colour data (wiki specification table)"],
           ["Operating temperature range", "-40 °C to +85 °C (wiki specification table)"],
           ["Interface", "I2C (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply voltage 3.3 V to 5 V (wiki specification table)."),
    parts_=[part("color_v3", "Colour sensor V3.0", "Colour sensor V3.0 on a Grove board: red, green, blue and clear channels (wiki name).")],
    gotchas=["The wiki has a synchronization input for a pulsed light source. Its pin is not on the Grove socket, so it is not modelled.",
             "The wiki gives 200 μA current, which is small. It can run from a battery-powered Uno for long periods.",
             "The wiki gives no I2C address. Scan before you write code."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("grove_color_sensor_v3_0_iic", "red, green, blue and clear channels; I2C interface; supply 3.3V to 5V; synchronization input; 16-bit colour data; current consumption 200μA; -40 to +85°C"), gsys()],
    build=grove_build("Seeed Grove colour sensor V3.0 (I2C).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("cv3_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("color_v3", 0, 4, BT + 1.0)']),
    code_title="Scan the colour sensor V3.0 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_color_v3",
    sketch=scan_sketch("Grove colour sensor V3.0", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 9. Grove thermal imaging camera (MLX90641 / MLX90640)
module_entry(
    "seeed-grove-thermal-camera", name="Grove thermal imaging camera IR array (MLX90641)", category="sensor",
    summary="A low-resolution thermal camera on a Grove board, with a 16 by 12 thermal pixel array (MLX90641). The wiki also covers a 32 by 24 version (MLX90640). It reads over I2C at 0x33.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V - 5 V (wiki specification table)"],
           ["Array size", "16 x 12 pixels for MLX90641 (wiki Features); 32 x 24 for MLX90640"],
           ["Temperature range", "-40 °C to 300 °C (wiki Features)"],
           ["Accuracy", "±1 °C centre area; ±1.5 °C average (wiki overview)"],
           ["I2C address", "0x33 default, 7-bit unshifted (wiki Arduino demo)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V - 5 V (wiki specification table)."),
    parts_=[part("mlx90641", "MLX90641 thermal array", "MLX90641 16 x 12 infrared thermal array on a Grove board (wiki name). The wiki also covers the MLX90640 version.")],
    gotchas=["The wiki gives 0x33 as the default 7-bit address for both the MLX90641 and MLX90640 demo code.",
             "The array is 16 x 12 pixels on the MLX90641. Expect a coarse heat map, not a camera image.",
             "The wiki's accuracy is ±1 °C at the centre and ±1.5 °C on average. Measure a known target before you use it for alarms."],
    notes="The wiki gives no board size, so the 40 x 20 mm outline is approximate. The sensor window is drawn as an approximate block. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Thermal-Imaging-Camera-IR-Array", "MLX90641 16x12 array; MLX90640 32x24 array; I2C Grove interface; operating voltage 3.3V - 5V; temperature -40 to 300 ℃; ±1 ℃ centre and ±1.5 ℃ average accuracy; default 7-bit address 0x33"), gsys()],
    build=grove_build("Seeed Grove thermal imaging camera (MLX90641).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("mlx_window", 9.0, 7.0, 1.2, 0, 4, BT, P["crystal"], 0.2)',
                            'kit.box("mlx_chip", 4.0, 4.0, 1.0, -8, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("mlx90641", 0, 4, BT + 2.0)']),
    code_title="Scan the MLX90641 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_mlx90641",
    sketch=scan_sketch("Grove thermal imaging camera (MLX90641)", "0x33", "The wiki's demo gives 0x33 (7-bit, unshifted)."))


# ---------------------------------------------------------------- 10. Grove smart IR gesture sensor (PAJ7660)
module_entry(
    "seeed-grove-paj7660", name="Grove smart IR gesture sensor (PAJ7660)", category="sensor",
    summary="An infrared camera gesture sensor on a Grove board, with an on-board AI algorithm. It recognises over 15 hand gestures at 5 to 40 cm, over I2C or SPI.",
    interfaces=["I2C", "SPI"],
    specs=[["Grove voltage", "3.3 V and 5 V systems (wiki Features)"],
           ["Board size", "4.3 cm x 2.1 cm (wiki Features)"],
           ["Gestures", "over 15 (wiki Features)"],
           ["Detection range", "5 to 40 cm (wiki Features)"],
           ["Communication", "IIC and SPI (wiki overview)"]],
    pins=i2c_pins(3.3, 5.0, "Grove interface compatible with 3.3 V and 5 V systems (wiki Features)."),
    parts_=[part("paj7660", "PAJ7660 gesture sensor", "PAJ7660 infrared gesture sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives 5 to 40 cm as the detection range. Gestures outside that band are not reliable.",
             "The wiki says it supports IIC and SPI. This model covers the I2C socket only, which is the Grove default.",
             "The wiki says a high-reflectance background behind the hand reduces accuracy. Keep the background dark."],
    notes="The wiki gives board size 4.3 cm x 2.1 cm, so the outline is 43 x 21 mm. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("grove_gesture_paj7660", "compact board of 4.3cm x 2.1cm; over 15 gestures; detection range 5-40cm; supports IIC and SPI; Grove interface compatible with 3.3V and 5V systems; infrared camera sensor with AI algorithm"), gsys()],
    build=grove_build("Seeed Grove smart IR gesture sensor (PAJ7660).", 43.0, 21.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("paj_camera", 6.0, 6.0, 3.0, 0, 4, BT, P["ic"], 0.2)',
                            'kit.box("paj_lens", 3.0, 3.0, 1.0, 0, 4, BT + 3.0, P["crystal"], 0.2)',
                            'kit.part_anchor("paj7660", 0, 4, BT + 4.0)']),
    code_title="Scan the PAJ7660 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_paj7660",
    sketch=scan_sketch("Grove smart IR gesture sensor (PAJ7660)", None, "The wiki gives no I2C address in its overview."))
