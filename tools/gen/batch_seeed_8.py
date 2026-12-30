"""Batch: Seeed Grove modules (part 8): I2C environment, light, magnetic, distance and motion sensors, and a motor driver.

Every pin name, voltage, current and address here comes from a Seeed wiki page, read with WebFetch and quoted verbatim.
Where a page gives only a colour-to-pin table, the Grove pin names come from that table. Where a page gives no colour
map, the Grove socket order is the standard I2C one (black GND, red VCC, white SDA, yellow SCL) and model_notes say so.
Where the wiki gives no board size, the outline is marked approximate.

    python tools/gen/batch_seeed_8.py      (from the repo root; writes components/<id>/)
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
    """A library-free I2C scan. expect is the 7-bit address as text (e.g. '0x44') or None."""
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
            P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's wiring table). Connect to the board's SDA pin."),
            P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's wiring table). Connect to the board's SCL pin.")]


I2C_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]


# ---------------------------------------------------------------- 1. Grove SHT35 (temperature and humidity, high accuracy)
module_entry(
    "seeed-grove-sht35", name="Grove temperature and humidity sensor (SHT35)", category="sensor",
    summary="A Grove board with an SHT35 that reads temperature and humidity to high accuracy over I2C.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Temperature accuracy", "±0.1 °C (wiki specification table)"],
           ["Humidity accuracy", "±1.5 % RH (wiki specification table)"],
           ["I2C address", "0x45 default, 0x44 optional (wiki specification table)"],
           ["Chip input voltage", "2.15 V to 5.5 V (wiki power section)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("sht35", "SHT35 sensor", "SHT35 temperature and humidity sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x45 as the default I2C address and 0x44 as optional (wiki table). Check the scan before writing code.",
             "The wiki's table gives 3.3 V / 5 V. The chip itself takes 2.15 V to 5.5 V (wiki power section), so 5 V is within range.",
             "The wiki gives no supply current or dimensions. The outline is approximate."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The socket order follows the wiki's wiring table (5V or 3.3V red, GND black, SDA white, SCL yellow).",
    sources=[src("Grove-I2C_High_Accuracy_Temp-Humi_Sensor-SHT35", "operating voltage 3.3/5 V, temperature accuracy ±0.1 C, humidity accuracy ±1.5 %RH, I2C 0x45 default / 0x44 optional, chip input 2.15-5.5 V, wiring table GND black, 5V red, SDA white, SCL yellow")],
    build=grove_build("Seeed Grove temperature and humidity sensor (SHT35).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("sht35_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("sht35", 0, 4, BT + 1.0)']),
    code_title="Scan the SHT35 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_sht35",
    sketch=scan_sketch("Grove temperature and humidity sensor (SHT35)", "0x45",
                       "The wiki gives 0x45 as the default address (0x44 optional)."))


# ---------------------------------------------------------------- 2. Grove SGP40 (VOC gas, I2C)
module_entry(
    "seeed-grove-sgp40", name="Grove VOC gas sensor (SGP40)", category="sensor",
    summary="A Grove board with an SGP40 that senses volatile organic compounds (VOC) over I2C.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Interface", "I2C (wiki specification table)"],
           ["Size", "20 x 40 mm (wiki specification table)"],
           ["Wiring (wiki table)", "5V red, GND black, SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("sgp40", "SGP40 VOC sensor", "SGP40 VOC gas sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives no I2C address and no current figure. Use the scan to find the address.",
             "The wiki's text says 'Grove - VOC Gas Sensor (SGP40)': this is a VOC sensor, not a CO2 or PM sensor.",
             "The wiki gives no operating range. Treat readings as relative until you calibrate them."],
    notes="Size from the wiki (20 x 40 mm). The socket order follows the wiki's wiring table.",
    sources=[src("grove_voc_gas_sensor_sgp40", "operating voltage 3.3/5 V, I2C interface, 20x40 mm, wiring table 5V red GND black SDA white SCL yellow, Grove I2C port")],
    build=grove_build("Seeed Grove VOC gas sensor (SGP40).", 20.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("sgp40_chip", 3.0, 3.0, 1.0, 0, 6, BT, P["ic"], 0.1)',
                            'kit.part_anchor("sgp40", 0, 6, BT + 1.0)']),
    code_title="Scan the SGP40 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_sgp40",
    sketch=scan_sketch("Grove VOC gas sensor (SGP40)", None,
                       "The wiki gives no address. This sketch lists whatever it finds."))


# ---------------------------------------------------------------- 3. Grove 3-axis digital compass v2.0 (I2C, 0x13)
module_entry(
    "seeed-grove-compass-v2", name="Grove 3-axis digital compass v2.0", category="sensor",
    summary="A three-axis magnetic compass on a Grove board. It gives a heading from 0 to 360 degrees over I2C at address 0x13.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Magnetic field range (typical)", "±1300 µT on X and Y, ±2500 µT on Z (wiki specification table)"],
           ["Magnetic field resolution", "0.3 µT (wiki specification table)"],
           ["Output", "0° to 360° heading (wiki specification table)"],
           ["Working temperature", "-40 °C to +85 °C (wiki specification table)"],
           ["I2C address", "0x13 (wiki specification table)"],
           ["Dimension", "20 x 20 x 15 mm (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table). The wiki wires VCC to the Uno's 5 V pin."),
    parts_=[part("compass", "3-axis magnetometer", "A three-axis magnetic sensor on a Grove board. The heading is computed from X and Y.")],
    gotchas=["The wiki gives the I2C address as 0x13. Check the scan result against it.",
             "The field range is ±1300 µT on X and Y (wiki). The wiki gives no calibration procedure, so test the heading before you rely on it.",
             "The wiki's table names no chip, so this model does not name one."],
    notes="Size from the wiki (20 x 20 x 15 mm). The socket order is the standard Grove I2C layout: the wiki's table maps VCC to 5V, GND, SDA and SCL but gives no colour map.",
    sources=[src("Grove-3-Axis_Digitial_Compass_v2.0", "operating voltage 3.3/5 V, field range ±1300 µT X/Y and ±2500 µT Z, resolution 0.3 µT, 0-360 degrees, I2C 0x13, -40 to 85 C, 20x20x15 mm, wiring VCC 5V GND SDA SCL")],
    build=grove_build("Seeed Grove 3-axis digital compass v2.0.", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("compass_chip", 6.0, 6.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("compass", 0, 4, BT + 1.0)']),
    code_title="Scan the compass on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_compass",
    sketch=scan_sketch("Grove 3-axis digital compass v2.0", "0x13",
                       "The wiki gives I2C address 0x13."))


# ---------------------------------------------------------------- 4. Grove step counter (BMA456, I2C)
module_entry(
    "seeed-grove-step-counter-bma456", name="Grove step counter (BMA456)", category="sensor",
    summary="A Grove accelerometer board with a BMA456 that counts steps and senses motion over I2C.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["I2C address", "0x19 default, 0x18 optional (wiki specification table)"],
           ["Size", "40 x 20 x 10 mm (wiki specification table)"],
           ["Wiring (wiki table)", "black GND, red 5V or 3.3V, white SDA, yellow SCL"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("bma456", "BMA456 accelerometer", "BMA456 accelerometer with step counting on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x19 as default and 0x18 as optional. Check the scan result before writing code.",
             "The wiki gives no current figure. Check the supply budget of your board.",
             "The wiki gives no step-counting accuracy figure. Test the counts yourself before you rely on them."],
    notes="Size from the wiki (40 x 20 x 10 mm). The socket order follows the wiki's colour map.",
    sources=[src("Grove-Step_Counter-BMA456", "operating voltage 3.3/5 V, I2C 0x19 default / 0x18 optional, 40x20x10 mm, wiring table black GND, red 5V/3.3V, white SDA, yellow SCL")],
    build=grove_build("Seeed Grove step counter (BMA456).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("bma456_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("bma456", 0, 4, BT + 1.0)']),
    code_title="Scan the BMA456 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_bma456",
    sketch=scan_sketch("Grove step counter (BMA456)", "0x19",
                       "The wiki gives 0x19 default (0x18 optional)."))


# ---------------------------------------------------------------- 5. Grove AHT20 industrial temperature and humidity (I2C 0x38)
module_entry(
    "seeed-grove-aht20-industrial", name="Grove AHT20 industrial temperature and humidity sensor", category="sensor",
    summary="A Grove board with an AHT20 that reads temperature and humidity over I2C at address 0x38. It accepts 2.0 V to 5.5 V.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "2.0 V to 5.5 V DC (wiki specification table)"],
           ["Humidity accuracy", "±2 % RH at 25 °C (wiki specification table)"],
           ["Temperature accuracy", "±0.3 °C (wiki specification table)"],
           ["I2C address", "0x38 (wiki specification table)"],
           ["Interface", "I2C (wiki specification table)"]],
    pins=i2c_pins(2.0, 5.5, "Operating voltage 2.0 V to 5.5 V DC (wiki specification table)."),
    parts_=[part("aht20", "AHT20 sensor", "AHT20 temperature and humidity sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives I2C address 0x38. Check the scan result against it.",
             "The wiki gives no current draw and no dimensions. The outline is approximate.",
             "The wiki's wiring text says 'Seeeduino Lotus V1.1' and gives no colour map. This model uses the standard Grove I2C layout."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The socket order is the standard Grove I2C layout (the wiki gives no colour map).",
    sources=[src("Grove-AHT20-I2C-Industrial-Grade-Temperature%26Humidity-Sensor", "operating voltage 2.0-5.5 V DC, humidity accuracy ±2 %RH at 25 C, temperature accuracy ±0.3 C, I2C address 0x38, Grove I2C port")],
    build=grove_build("Seeed Grove AHT20 industrial temperature and humidity sensor.", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("aht20_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("aht20", 0, 4, BT + 1.0)']),
    code_title="Scan the AHT20 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_aht20_grove",
    sketch=scan_sketch("Grove AHT20 industrial temperature and humidity sensor", "0x38",
                       "The wiki gives I2C address 0x38."))


# ---------------------------------------------------------------- 6. Grove VL53L0X time-of-flight distance (I2C 0x29)
module_entry(
    "seeed-grove-vl53l0x", name="Grove time-of-flight distance sensor (VL53L0X)", category="sensor",
    summary="A Grove board with a VL53L0X laser time-of-flight sensor. It measures distance from about 30 mm to 1000 mm over I2C.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Recommended measuring distance", "30 mm to 1000 mm (wiki specification table)"],
           ["Resolution", "1 mm (wiki specification table)"],
           ["Infrared emitter", "940 nm (wiki specification table)"],
           ["Bus rate", "up to 400 kHz (fast mode) (wiki specification table)"],
           ["I2C address", "0x29 (wiki specification table)"],
           ["Operating temperature", "-20 °C to 70 °C (wiki specification table)"],
           ["Absolute range", "up to 2 m (wiki features)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table). The wiki's table wires the red lead to the Uno's 5 V pin."),
    parts_=[part("vl53l0x", "VL53L0X time-of-flight sensor", "VL53L0X laser ranging sensor with a 940 nm emitter (wiki).")],
    gotchas=["The wiki gives 30 mm to 1000 mm as the recommended range and up to 2 m as the absolute range. Accuracy outside 30 to 1000 mm is not in the wiki.",
             "The wiki gives 0x29 as the I2C address. Check the scan result against it.",
             "The wiki's text has a leftover reference to a 'Temperature and Humidity Sensor Pro' near its wiring step. The wiring table itself is for this sensor."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The sensor window is drawn as a box at one edge. The socket order follows the wiki's colour map.",
    sources=[src("Grove-Time_of_Flight_Distance_Sensor-VL53L0X", "operating voltage 3.3/5 V, recommended range 30-1000 mm, 1 mm resolution, 940 nm emitter, up to 400 kHz, I2C 0x29, -20 to 70 C, absolute range 2 m, wiring table 5V red, GND black, SDA white, SCL yellow")],
    build=grove_build("Seeed Grove time-of-flight distance sensor (VL53L0X).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("vl53_window", 8.0, 3.0, 2.0, 0, 6, BT, P["plastic"], 0.2)',
                            'kit.part_anchor("vl53l0x", 0, 6, BT + 2.0)']),
    code_title="Scan the VL53L0X on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_vl53l0x",
    sketch=scan_sketch("Grove time-of-flight distance sensor (VL53L0X)", "0x29",
                       "The wiki gives I2C address 0x29."))


# ---------------------------------------------------------------- 7. Grove I2C motor driver V1.3 (L298, I2C 0x0F)
module_entry(
    "seeed-grove-i2c-motor-driver-v1-3", name="Grove I2C motor driver V1.3", category="output",
    summary="A two-channel DC motor driver on a Grove board, controlled over I2C. It drives two brushed motors or one stepper.",
    interfaces=["I2C"],
    specs=[["Motor supply", "6 V to 15 V (wiki spec table and text)"],
           ["Max output current per channel", "0.5 A (wiki specification table); the wiki's overview says 2 A per channel. The two conflict: this model uses the table value."],
           ["Max total current", "1.0 A (wiki specification table)"],
           ["Logic and I2C", "5 V red lead, I2C black GND, white SDA, yellow SCL (wiki wiring table)"],
           ["I2C address", "0x0F in the wiki's sample code (changeable by a dial switch, wiki text)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Logic supply, 5 V (red lead, wiki wiring table).", accepts=[5.0, 5.0]),
          P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's wiring table)."),
          P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's wiring table)."),
          P_("MOTOR_PWR", "MOTOR_PWR", "power", "Motor supply, 6 V to 15 V (wiki spec table and text). Separate from the Grove 5 V line.", accepts=[6.0, 15.0])],
    parts_=[part("l298", "L298 dual H-bridge motor driver", "An L298-class dual H-bridge driver (wiki: 'dual channel H-bridge driver chip (L298N)').")],
    gotchas=["The wiki's table gives 0.5 A per channel, but its overview says 2 A per channel. Do not run a motor above 0.5 A per channel without checking the datasheet.",
             "The motor supply is 6 V to 15 V (wiki). Feeding the motor from the Grove 5 V line is not in the wiki's text.",
             "The wiki's sample code uses address 0x0F. The dial switch can change it: check the scan before wiring two boards together."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. The motor terminals are not named in the wiki's text, so they are not modelled as pins.",
    sources=[src("Grove-I2C_Motor_Driver_V1.3", "motor supply 6-15 V, table max output 0.5 A per channel and total 1.0 A (overview says 2 A per channel: conflict noted), dual H-bridge, I2C address 0x0F in sample code, wiring table 5V red GND black SDA white SCL yellow")],
    build=grove_build("Seeed Grove I2C motor driver V1.3.", 40.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("l298_chip", 10.0, 8.0, 3.0, 0, 6, BT, P["ic"], 0.2)',
                            'kit.box("motor_terminal_a", 8.0, 6.0, 5.0, -12, -8, BT, P["tin"], 0.1)',
                            'kit.box("motor_terminal_b", 8.0, 6.0, 5.0, 12, -8, BT, P["tin"], 0.1)',
                            'kit.pin_anchor("MOTOR_PWR", -12, 6, BT + 2.0)',
                            'kit.part_anchor("l298", 0, 6, BT + 3.0)']),
    code_title="Scan the I2C motor driver on the bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_motor_v13",
    sketch=scan_sketch("Grove I2C motor driver V1.3", "0x0F",
                       "The wiki's sample code uses address 0x0F. The motor supply (6 to 15 V) is not wired in this sketch."))


# ---------------------------------------------------------------- 8. Grove IMU 9DOF (LCM20600 + AK09918)
module_entry(
    "seeed-grove-imu-9dof", name="Grove IMU 9DOF (LCM20600 + AK09918)", category="sensor",
    summary="A nine-axis motion board with an LCM20600 (accelerometer and gyroscope) and an AK09918 (magnetometer). Both chips sit on one I2C bus.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Accel and gyro chip", "LCM20600, I2C address 0x69 default, 0x68 optional (wiki specification table)"],
           ["Magnetometer chip", "AK09918, I2C address 0x0C (wiki specification table)"],
           ["Wiring (wiki table)", "5V red, GND black, SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("lcm20600", "LCM20600 accelerometer and gyroscope", "LCM20600 six-axis accelerometer and gyroscope (wiki name), on a Grove board."),
            part("ak09918", "AK09918 magnetometer", "AK09918 three-axis magnetometer (wiki name), on the same board.")],
    gotchas=["Two chips share the bus: the scan should show 0x69 (or 0x68) and 0x0C. If only one appears, check the connections before blaming the chip.",
             "The wiki gives no current figure and no dimensions. The outline is approximate.",
             "The wiki's wiring table is for the Seeeduino 5V pin. Use 5 V or 3.3 V as the table allows."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Both chips are drawn as small boxes at the centre. The socket order follows the wiki's colour map.",
    sources=[src("Grove-IMU_9DOF-lcm20600+AK09918", "operating voltage 3.3/5 V, LCM20600 I2C 0x69 default / 0x68 optional, AK09918 I2C 0x0C, wiring table 5V red GND black SDA white SCL yellow")],
    build=grove_build("Seeed Grove IMU 9DOF (LCM20600 + AK09918).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("lcm20600_chip", 4.0, 4.0, 1.0, -3, 4, BT, P["ic"], 0.1)',
                            'kit.box("ak09918_chip", 3.0, 3.0, 1.0, 4, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("lcm20600", -3, 4, BT + 1.0)',
                            'kit.part_anchor("ak09918", 4, 4, BT + 1.0)']),
    code_title="Scan the IMU 9DOF on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_imu9dof",
    sketch=scan_sketch("Grove IMU 9DOF (LCM20600 + AK09918)", "0x69",
                       "The wiki gives 0x69 for the LCM20600 (0x68 optional) and 0x0C for the AK09918. Both should appear."))


# ---------------------------------------------------------------- 9. Grove formaldehyde (HCHO) sensor (I2C or UART)
module_entry(
    "seeed-grove-hcho-sensor", name="Grove formaldehyde sensor (HCHO)", category="sensor",
    summary="A Grove board that measures formaldehyde (HCHO) from 0 to 1000 ppb. It talks over I2C or UART.",
    interfaces=["I2C", "UART"],
    specs=[["Supply voltage", "3.3 V or 5 V (wiki specification table)"],
           ["Measurement range", "0 to 1000 ppb (wiki specification table)"],
           ["Interface", "I2C or UART (wiki specification table)"],
           ["Wiring (wiki table)", "5V red, GND black, SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("hcho", "Formaldehyde sensor element", "A formaldehyde gas sensing element on a Grove board (wiki name: HCHO Sensor).")],
    gotchas=["The wiki's wiring table is headed 'Grove-Loudness Sensor' (a copy-paste error on the wiki). The rows are for this sensor: red 5V, black GND, white SDA, yellow SCL.",
             "The wiki says the sensor works over I2C or UART. This model uses the I2C lines on the Grove socket.",
             "The wiki gives no current and no dimensions. The outline is approximate."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. The socket order follows the wiki's wiring table.",
    sources=[src("Grove-Formaldehyde-Sensor", "supply 3.3 V or 5 V, measurement range 0-1000 ppb, I2C or UART interface, wiring table 5V red, GND black, SDA white, SCL yellow (table headed 'Grove-Loudness Sensor' on the wiki)")],
    build=grove_build("Seeed Grove formaldehyde sensor (HCHO).", 40.0, 40.0, "black", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("hcho_element", 12.0, 12.0, 6.0, 0, 6, BT, P["steel"], 0.2)',
                            'kit.part_anchor("hcho", 0, 6, BT + 6.0)']),
    code_title="Scan the HCHO sensor on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_hcho",
    sketch=scan_sketch("Grove formaldehyde sensor (HCHO)", None,
                       "The wiki gives no address. This sketch lists whatever it finds on the bus."))


# ---------------------------------------------------------------- 10. Grove temperature and humidity sensor (high accuracy & mini v1.0)
module_entry(
    "seeed-grove-temp-humi-high-accuracy-mini", name="Grove temperature and humidity sensor (high accuracy and mini v1.0)", category="sensor",
    summary="A small Grove board that reads temperature and humidity over I2C. The wiki gives a 3.3 V to 5 V supply and about 0.5 °C temperature accuracy.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V to 5 V (wiki specification table)"],
           ["Current", "350 µA during RH conversion (wiki specification table)"],
           ["Humidity measuring range", "0 % to 80 % RH (wiki specification table); operating range 0 % to 100 % RH"],
           ["Temperature range", "0 °C to 70 °C (wiki specification table)"],
           ["Humidity accuracy", "±4.5 % RH (wiki specification table)"],
           ["Temperature accuracy", "±0.5 °C (wiki specification table)"],
           ["Interface", "I2C host interface (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V to 5 V (wiki specification table). The wiki's table labels the red lead 5V."),
    parts_=[part("thsensor", "Temperature and humidity sensor element", "Temperature and humidity sensing element on a Grove board (wiki name: High-Accuracy & Mini v1.0).")],
    gotchas=["The wiki gives 0 to 80 % RH as the measuring range, although the operating range is 0 to 100 % RH. Do not expect readings above 80 %.",
             "The wiki gives no I2C address. Use the scan to find it.",
             "The wiki gives no dimensions. The outline is approximate."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The sensor element is drawn as a small box. The socket order follows the wiki's wiring table.",
    sources=[src("Grove-TemptureAndHumidity_Sensor-High-Accuracy_AndMini-v1.0", "supply 3.3-5 V, 350 uA during RH conversion, RH measuring 0-80 % (operating 0-100 %), temperature 0-70 C, RH accuracy ±4.5 %, temperature accuracy ±0.5 C, I2C host interface, wiring table 5V red GND black SDA white SCL yellow")],
    build=grove_build("Seeed Grove temperature and humidity sensor (high accuracy and mini v1.0).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("th_element", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("thsensor", 0, 4, BT + 1.0)']),
    code_title="Scan the temperature and humidity sensor on I2C", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_th_mini",
    sketch=scan_sketch("Grove temperature and humidity sensor (high accuracy and mini v1.0)", None,
                       "The wiki gives no address. This sketch lists whatever it finds on the bus."))
