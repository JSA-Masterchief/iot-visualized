"""Batch: Seeed Grove modules (part 5): PWM and motor drivers, I2C sensors, analog and digital sensors, relay, slide pot.

Every pin name, voltage, current and address here comes from a Seeed wiki page that was downloaded and read
(scratchpad/agents/seeed2 and seeed3, re-checked with curl -L: all 200). Where a page gives no board size, the
outline is marked approximate in model_notes. Grove socket order used: black GND, red VCC, white (NC, SDA or the
second signal), yellow (SIG, SCL).

    python tools/gen/batch_seeed_5.py      (from the repo root; writes components/<id>/)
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
    """A library-free I2C scan. expect is the 7-bit address as text (e.g. '0x76') or None."""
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


# ---------------------------------------------------------------- 1. Grove 16-channel PWM driver (PCA9685)
module_entry(
    "seeed-grove-16-channel-pwm-driver", name="Grove 16-channel PWM driver (PCA9685)", category="module",
    summary="A 16-channel, 12-bit PWM driver on an I2C Grove board. It drives up to 16 servos or LEDs from two I2C wires.",
    interfaces=["I2C", "PWM"],
    specs=[["PWM chip", "NXP PCA9685, 16 channels, 12-bit (wiki)"],
           ["MCU operating voltage", "3.3 V / 5 V (wiki item table)"],
           ["PWM supply voltage", "2.3 V to 5.5 V (wiki item table)"],
           ["Tolerant inputs", "5.5 V (wiki item table)"],
           ["Output current per LEDn", "25 mA (wiki item table)"],
           ["Ground supply current", "400 mA (wiki item table)"],
           ["I2C address range", "0x40 to 0x7F, default 0x7F (wiki address section)"],
           ["Bus speed", "1 MHz Fast-mode Plus (wiki features)"],
           ["Size", "60 x 40 x 18 mm (wiki item table)"]],
    pins=i2c_pins(3.3, 5.0, "Logic supply, 3.3 V or 5 V (wiki pin out: 'you can use 5V or 3.3V'). Item table: MCU operating voltage 3.3 V / 5 V.")
    + [P_("V_PWM", "V_PWM", "power", "PWM power input: 2.3 to 5.5 V (wiki item table). The wiki says to offer external power on the Power In port when a servo is used.", accepts=[2.3, 5.5])],
    parts_=[part("pca9685", "PCA9685 PWM driver", "NXP PCA9685 16-channel 12-bit I2C PWM driver. The 16 output groups (P1 to P16) are on the board's header rows.")],
    gotchas=["The 16 output groups each carry a PWM pin, a 5 V pin and a ground pin (wiki). Only the I2C and power pins are modelled here.",
             "The wiki says the address pads are all high by default (0x7F). Pulling a pad to GND changes the address; it does not take effect until power-up.",
             "Servos draw more than the Uno's 5 V pin can supply. Power the servos from V_PWM with an external supply, as the wiki says."],
    notes="Outline is the wiki's dimension figure (60 x 40 x 18 mm). The 16 output headers are drawn as the board's edge without individual pads: their names are in the text only. The I2C Grove socket follows the wiki's Grove socket order.",
    sources=[src("Grove-16-Channel_PWM_Driver-PCA9685", "chip, I2C address 0x40-0x7F, default 0x7F, item table (3.3/5 V, 2.3-5.5 V PWM supply, 25 mA per LEDn, 60x40x18 mm), 16 output groups, power-in note")],
    build=grove_build("Seeed Grove 16-channel PWM driver (PCA9685).", 60.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("pca9685_chip", 8.0, 8.0, 1.2, 12, 0, BT, P["ic"], 0.1)',
                            'kit.part_anchor("pca9685", 12, 0, BT + 1.2)',
                            'kit.box("power_in", 6.0, 3.0, 4.0, -22, 0, BT, P["gold"], 0.05)',
                            'kit.pin_anchor("V_PWM", -22, 0, BT + 4.0)']),
    code_title="Scan the PCA9685 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_pca9685",
    sketch=scan_sketch("Grove 16-channel PWM driver (PCA9685)", "0x7F",
                       "The wiki gives the default address 0x7F (all address pads high). Connect a servo to channel P1 only after the scan works."))


# ---------------------------------------------------------------- 2. Grove mini I2C motor driver (DRV8830 x2)
module_entry(
    "seeed-grove-mini-i2c-motor-driver", name="Grove mini I2C motor driver (DRV8830)", category="module",
    summary="A two-channel DC motor driver with an I2C interface, built from two TI DRV8830 chips.",
    interfaces=["I2C"],
    specs=[["Motor driver chip", "two TI DRV8830, each with two H-bridges (wiki)"],
           ["Working voltage", "2.75 V to 6.8 V, 5 V typical (wiki item table)"],
           ["Max output current per channel", "0.2 A default, 1 A absolute limit (wiki item table and resistor text)"],
           ["I2C bus voltage", "3.3 V or 5 V (wiki item table)"],
           ["Default I2C address", "0xC0 and 0xC4 as 8-bit values, which is 0x60 and 0x62 as 7-bit (wiki default address; 7-bit conversion is ours)"],
           ["Current limit change", "one 1 ohm sense resistor per channel (R5, R12, wiki text): 0.2 A default"]],
    pins=i2c_pins(2.75, 6.8, "Supply for the DRV8830 motor drivers: 2.75 V to 6.8 V, 5 V typical (wiki item table). The wiki wires it to the Uno's 5 V pin."),
    parts_=[part("drv8830", "DRV8830 motor driver (x2)", "TI DRV8830 dual-H-bridge DC motor driver. The module carries two of them, one per channel.")],
    gotchas=["The default current is 0.2 A per channel (wiki). Do not run a motor above 1 A per channel, the wiki's absolute limit.",
             "The wiki gives its default address as 0xC0 and 0xC4, which are 8-bit write values. The 7-bit address the scan prints is 0x60 and 0x62.",
             "The motor terminals are not named in the wiki's text, so they are not modelled as pins. Read the board's silkscreen before wiring a motor."],
    notes="The wiki gives no board size, so the 25 x 30 mm outline is approximate. The Grove socket follows the wiki's Grove socket order. The motor outputs are left out because the wiki text does not name them.",
    sources=[src("Grove-Mini_I2C_Motor_Driver_v1.0", "two DRV8830, working voltage 2.75-6.8 V (5 V typical), 200 mA default and 1 A limit per channel, I2C default addresses 0xC0/0xC4, sense resistors R5/R12 = 1 ohm, Seeeduino wiring table (VCC 5V, GND, SDA, SCL)")],
    build=grove_build("Seeed Grove mini I2C motor driver (DRV8830).", 25.0, 30.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("drv8830_a", 4.0, 4.0, 1.0, -5, 4, BT, P["ic"], 0.1)',
                            'kit.box("drv8830_b", 4.0, 4.0, 1.0, 5, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("drv8830", 0, 4, BT + 1.0)']),
    code_title="Scan the mini motor driver on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_motor_driver",
    sketch=scan_sketch("Grove mini I2C motor driver (DRV8830)", "0x60",
                       "The wiki lists 0xC0 and 0xC4 (8-bit). The 7-bit scan shows 0x60 (channel 1) and 0x62 (channel 2)."))


# ---------------------------------------------------------------- 3. Grove temperature & humidity sensor (SHT40)
module_entry(
    "seeed-grove-sht40", name="Grove temperature and humidity sensor (SHT40)", category="sensor",
    summary="A Grove board with a Sensirion SHT40 that reads temperature and relative humidity over I2C.",
    interfaces=["I2C"],
    specs=[["Temperature accuracy", "±0.2 °C (wiki table)"],
           ["Humidity accuracy", "±1.8 % RH (wiki table)"],
           ["Temperature range", "-40 °C to 125 °C (wiki table)"],
           ["Humidity range", "0 % to 100 % RH (wiki table)"],
           ["Grove power supply", "5 V or 3.3 V (wiki table)"],
           ["Serial protocol", "I2C (wiki table)"],
           ["Average current", "32 µA (wiki table)"]],
    pins=i2c_pins(3.3, 5.0, "Grove supply, 3.3 V or 5 V (wiki table: 'Grove power supply 5/3.3 v')."),
    parts_=[part("sht40", "SHT40 sensor", "Sensirion SHT40 digital temperature and humidity sensor on a Grove board.")],
    gotchas=["The wiki's example uses Sensirion's SHT4x library (SensirionI2CSht4x.h). This sketch only scans the bus, so install that library before using the wiki's code.",
             "The average current is 32 µA (wiki). Use the sensor's own measure command for each reading, as the library does.",
             "Keep the sensor away from the board's own heat for accurate readings. Sensor self-heating is an issue with fast sampling."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The Grove socket follows the wiki's Grove socket order. The SHT40 chip is the same part as the standalone sht40 on the site, but this is Seeed's own board with its own Grove socket.",
    sources=[src("Grove-SHT4x", "SHT40 accuracy ±0.2 °C and ±1.8 % RH, ranges, 5/3.3 V Grove supply, I2C, 32 µA average, library name and wiring")],
    build=grove_build("Seeed Grove temperature and humidity sensor (SHT40).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("sht40_chip", 3.0, 3.0, 1.0, 0, 3, BT, P["ic"], 0.1)',
                            'kit.part_anchor("sht40", 0, 3, BT + 1.0)']),
    code_title="Scan the SHT40 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_sht40",
    sketch=scan_sketch("Grove temperature and humidity sensor (SHT40)", None,
                       "The wiki gives no address in its text. Expected address is taken from the SHT4x datasheet if you use the library; this sketch only lists what it finds."))


# ---------------------------------------------------------------- 4. Grove temperature & humidity sensor (DHT20)
module_entry(
    "seeed-grove-dht20", name="Grove temperature and humidity sensor (DHT20)", category="sensor",
    summary="A Grove board with a DHT20 temperature and humidity sensor. It talks I2C, unlike the one-wire DHT11.",
    interfaces=["I2C"],
    specs=[["Input voltage", "2.0 V to 5.5 V (wiki parameter table)"],
           ["Temperature range", "-40 °C to +80 °C (wiki parameter table)"],
           ["Humidity range", "0 % to 100 % RH (wiki parameter table)"],
           ["Temperature accuracy", "±0.5 °C (wiki)"],
           ["Humidity accuracy", "±3 % RH at 25 °C (wiki)"],
           ["Output", "I2C (wiki parameter table)"]],
    pins=i2c_pins(2.0, 5.5, "Input voltage 2.0 V to 5.5 V (wiki parameter table)."),
    parts_=[part("dht20", "DHT20 sensor", "DHT20 digital temperature and humidity sensor with an I2C interface, on a Grove board.")],
    gotchas=["This is not the DHT11 or DHT22 one-wire sensor. Use I2C, and do not connect it to a one-wire DHT pin.",
             "The wiki says the DHT20 is a slow sensor: readings can be up to 2 seconds old (wiki sketch comment).",
             "The wiki points to a third-party DHT library for this Grove board. This sketch only scans the bus."],
    notes="The wiki gives no board size, so the 20 x 30 mm outline is approximate. The Grove socket follows the wiki's Grove socket order.",
    sources=[src("Grove-Temperature-Humidity-Sensor-DH20", "DHT20 chip, input voltage 2.0-5.5 V, ranges, ±0.5 °C and ±3 % RH accuracy, I2C output, 2 s reading note")],
    build=grove_build("Seeed Grove temperature and humidity sensor (DHT20).", 20.0, 30.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("dht20_chip", 3.0, 3.0, 1.0, 0, 3, BT, P["ic"], 0.1)',
                            'kit.part_anchor("dht20", 0, 3, BT + 1.0)']),
    code_title="Scan the DHT20 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_dht20",
    sketch=scan_sketch("Grove temperature and humidity sensor (DHT20)", None,
                       "The wiki's text gives no 7-bit address. This sketch lists what it finds on the bus."))


# ---------------------------------------------------------------- 5. Grove barometer (High-Accuracy, HP206F)
module_entry(
    "seeed-grove-barometer-hp206f", name="Grove barometer, high accuracy (HP206F)", category="sensor",
    summary="A Grove barometer with an HP206F chip. It measures pressure, altitude and temperature over I2C at address 0x76.",
    interfaces=["I2C"],
    specs=[["Pressure range", "300 mbar to 1200 mbar (wiki parameter table)"],
           ["Pressure resolution", "0.02 mbar (wiki parameter table)"],
           ["Altitude resolution", "0.2 m (wiki parameter table)"],
           ["Chip supply", "1.8 V to 3.6 V (wiki parameter table; the module adds outer circuitry for 3.3 V and 5 V)"],
           ["Operating temperature", "-40 °C to 85 °C (wiki parameter table)"],
           ["I2C address", "0x76 (wiki)"],
           ["Dimension", "20.4 x 41.8 x 9.7 mm (wiki parameter table)"]],
    pins=i2c_pins(3.3, 5.0, "Module supply: the chip takes 1.8 V to 3.6 V; the wiki says the module is compatible with 3.3 V and 5 V through its outer circuit."),
    parts_=[part("hp206f", "HP206F barometer chip", "HopeRF HP206F high-accuracy pressure and altitude sensor on a Grove board.")],
    gotchas=["The chip takes 1.8 V to 3.6 V (wiki). The wiki says the module works on 3.3 V and 5 V through its outer circuit: use the Grove 5 V or 3.3 V pin, not a raw chip supply.",
             "The I2C address is 0x76 (wiki). Two devices on the same bus can clash, so check the scan first.",
             "The wiki's sketch uses the HP206F library from HopeRF. This sketch only scans the bus."],
    notes="Outline is the wiki's dimension (20.4 x 41.8 x 9.7 mm). The Grove socket follows the wiki's Grove socket order.",
    sources=[src("Grove-Barometer-High-Accuracy", "HP206F chip, 300-1200 mbar, 0.02 mbar and 0.2 m resolution, 1.8-3.6 V chip supply with 3.3/5 V compatibility, I2C address 0x76, 20.4 x 41.8 x 9.7 mm, Seeeduino wiring table (5V VCC, GND, SDA, SCL)")],
    build=grove_build("Seeed Grove barometer, high accuracy (HP206F).", 20.4, 41.8, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("hp206f_chip", 4.0, 4.0, 1.0, 0, 6, BT, P["ic"], 0.1)',
                            'kit.part_anchor("hp206f", 0, 6, BT + 1.0)']),
    code_title="Scan the HP206F on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_hp206f",
    sketch=scan_sketch("Grove barometer, high accuracy (HP206F)", "0x76",
                       "The wiki gives I2C address 0x76."))


# ---------------------------------------------------------------- 6. Grove 80 cm infrared proximity sensor (GP2Y0A21YK)
module_entry(
    "seeed-grove-80cm-ir-proximity", name="Grove 80 cm infrared proximity sensor", category="sensor",
    summary="A Sharp GP2Y0A21YK reflective distance sensor. It gives an analog voltage that falls as the object moves away, for 10 cm to 80 cm.",
    interfaces=["Analog"],
    specs=[["Working voltage", "2.5 V to 7 V, 5 V typical (wiki table)"],
           ["Analog output at 80 cm", "0.25 V min, 0.4 V typ, 0.5 V max (wiki table)"],
           ["Measuring range", "10 cm (4 in) to 80 cm (30 in) (wiki)"],
           ["Sensor chip", "Sharp GP2Y0A21YK (wiki)"],
           ["Connector", "3-pin JST on the sensor, 4-pin Grove on the board end (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (JST ground wire)."),
          P_("VCC", "VCC", "power", "Supply, 2.5 V to 7 V, 5 V typical (wiki table).", accepts=[2.5, 7.0]),
          P_("SIG", "SIG", "analog", "Analog output: voltage falls as the object moves away (wiki, 0.25 to 0.5 V at 80 cm). Connect to an analog input.")],
    parts_=[part("ir", "Infrared emitter and receiver", "Sharp GP2Y0A21YK reflective distance sensor. An IR LED and a position-sensitive receiver sit side by side.")],
    gotchas=["The output is not linear with distance (wiki). Convert the voltage with the wiki's curve, not a straight line.",
             "The sensor fires continuously and needs no clock, but the output has a short settling time after power-up.",
             "The wiki's sketch assumes a 5 V reference on the Uno (ADC_REF = 5)."],
    notes="The wiki gives no body size, so the box is approximate (about 40 x 14 x 14 mm). The 3-wire JST lead and the Grove end are modelled as one 3-pin group, following the wiki's text.",
    sources=[src("Grove-80cm_Infrared_Proximity_Sensor", "GP2Y0A21YK, 2.5-7 V working voltage (5 V typical), 0.25-0.5 V output at 80 cm, 10-80 cm range, JST connector, A1 wiring and 5 V ADC reference")],
    build='''\
"""Seeed Grove 80 cm infrared proximity sensor (GP2Y0A21YK). Units: mm. Z up. Body size approximate (wiki gives none)."""
import kit, fam
kit.start()
P = kit.palette()
kit.box("body", 40.0, 14.0, 14.0, 0, 0, 7.0, P["ic"], 0.2)
kit.box("lens_emit", 6.0, 6.0, 1.0, -8, 0, 14.5, P["white"], 0.2)
kit.box("lens_recv", 6.0, 6.0, 1.0, 8, 0, 14.5, P["white"], 0.2)
kit.box("jst_housing", 5.0, 4.0, 3.0, 0, -12, 3.0, P["white"], 0.2)
for i, pid in enumerate(["GND", "VCC", "SIG"]):
    x = -2.0 + 2.0 * i
    kit.box("jst_pin", 0.5, 0.5, 3.0, x, -12, 3.0, P["gold"], 0.05)
    kit.pin_anchor(pid, x, -15.0, 1.5)
kit.part_anchor("ir", 0, 0, 15.5)
kit.export()
''',
    code_title="Read the 80 cm IR sensor on A1", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A1")],
    sketch_name="read_ir_a1",
    sketch="""
// Read the Grove 80 cm infrared proximity sensor on A1 and print its voltage.
// The wiki: the output is about 0.25 V to 0.5 V at 80 cm, and the curve is not linear. Convert with the wiki's graph.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A1.

const int IR_PIN = A1;
const float ADC_REF = 5.0;   // the wiki's sketch assumes a 5 V reference on the Uno

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(IR_PIN);
  float volts = raw * ADC_REF / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(200);
}
""")


# ---------------------------------------------------------------- 7. Grove digital PIR sensor
module_entry(
    "seeed-grove-digital-pir", name="Grove digital PIR motion sensor", category="sensor",
    summary="A low-cost PIR motion sensor on a Grove board. Its output goes HIGH when it sees a person move and LOW when the area is still.",
    interfaces=["Digital"],
    specs=[["Voltage range", "3 V to 5 V (wiki table)"],
           ["Detecting angle", "100 degrees (wiki table)"],
           ["Detecting distance", "3.2 m to 12 m (wiki table)"],
           ["Response time", "less than 1 s (wiki table)"],
           ["Working temperature", "-20 °C to 85 °C (wiki table)"],
           ["Dimensions", "20 x 20 x 11.5 mm (wiki table)"],
           ["Interface", "Grove, digital HIGH/LOW output (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3 V to 5 V (wiki table).", accepts=[3.0, 5.0]),
          P_("SIG", "SIG", "sig_out", "Digital output: HIGH when motion is seen, LOW otherwise (wiki: 'a high signal from the sig pin').", drives_v="vcc")],
    parts_=[part("pir", "Pyroelectric PIR element", "A passive infrared sensor element with a Fresnel-style lens, on a small Grove board.")],
    gotchas=["The wiki calls this the cheapest PIR in the family. It is a basic motion trigger, not a counter: it does not tell you how many people are there.",
             "The output stays HIGH for a while after motion (wiki: response under 1 s). Treat it as an event, not a level.",
             "Mount it still, away from heaters and sunlight: both trigger false alarms."],
    notes="Outline is the wiki's dimension table (20 x 20 x 11.5 mm). The dome is a simple cylinder placed by eye. The Grove socket follows the wiki's Grove socket order.",
    sources=[src("Grove-Digital-PIR-Sensor", "3-5 V, 100 degrees, 3.2-12 m, <1 s response, -20 to 85 C, 20x20x11.5 mm, Grove interface, digital HIGH on motion")],
    build=grove_build("Seeed Grove digital PIR motion sensor.", 20.0, 20.0, "black", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("pir_dome", 7.0, 6.0, 0, 0, BT, P["white"], 32)',
                            'kit.part_anchor("pir", 0, 0, BT + 6.0)']),
    code_title="Print PIR motion on D5", libraries=[],
    wiring=[UNO_W("SIG", "D5"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="pir_d5",
    sketch="""
// Read the Grove digital PIR sensor on D5 and print motion when it goes HIGH.
// The wiki: HIGH on the sig pin means motion was seen. The output holds HIGH for a short time after motion.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5.

const int PIR_PIN = 5;
int last = -1;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(PIR_PIN);
  if (now != last) {
    Serial.println(now == HIGH ? "motion" : "still");
    last = now;
  }
  delay(50);
}
""")


# ---------------------------------------------------------------- 8. Grove oxygen sensor (ME2-O2)
module_entry(
    "seeed-grove-oxygen-sensor-me2o2", name="Grove oxygen sensor (ME2-O2)", category="sensor",
    summary="An electrochemical oxygen cell (ME2-O2) on a Grove board. It gives an analog voltage that rises with the oxygen level in air.",
    interfaces=["Analog"],
    specs=[["Measurement range", "0 % to 25 % O2 (wiki table)"],
           ["Sensitivity", "0.05 mA to 0.15 mA in air (wiki table)"],
           ["Detect life", "two years (wiki table)"],
           ["Temperature range", "-20 °C to 50 °C (wiki table)"],
           ["Preheat time", "20 minutes (wiki table)"],
           ["Input voltage", "3.3 V or 5 V (wiki table)"],
           ["Amplifier gain", "121 (wiki text)"],
           ["Sensor cell", "ME2-O2, 20 mm diameter (wiki: 'ME2-O2-Ф20')"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki table).", accepts=[3.3, 5.0]),
          P_("SIG", "SIG", "analog", "Analog output (SIGA, yellow lead). The wiki says connect it to an ADC input. Output = 121 x the cell current x R7 (wiki).")],
    parts_=[part("cell", "ME2-O2 electrochemical cell", "A current-source oxygen cell (ME2-O2), 20 mm, feeding an amplifier on the Grove board.")],
    gotchas=["Preheat for 20 minutes (wiki table) before trusting a reading.",
             "The cell current is 80 uA to 160 uA between units (wiki). Calibrate the reading against fresh air at start-up, as the wiki says.",
             "Do not read the cell as a precise O2 meter: the wiki gives 0 to 25 % as the range, with no accuracy figure."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. The cell is a 20 mm cylinder (wiki: Ф20). The Grove socket follows the wiki's Grove socket order.",
    sources=[src("Grove-Gas_Sensor-O2", "ME2-O2, 0-25 % range, 0.05-0.15 mA sensitivity, two-year life, -20 to 50 C, 20 min preheat, 3.3/5 V input, gain 121, SIGA on the yellow lead, ADC connection note")],
    build=grove_build("Seeed Grove oxygen sensor (ME2-O2).", 40.0, 40.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("me2_cell", 10.0, 14.0, 0, 6, BT, P["steel"], 32)',
                            'kit.part_anchor("cell", 0, 6, BT + 14.0)']),
    code_title="Read the oxygen sensor on A0", libraries=[],
    wiring=[UNO_W("SIG", "A0"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_o2_a0",
    sketch="""
// Read the Grove oxygen sensor (ME2-O2) on A0 and print the averaged voltage.
// The wiki: allow a 20 minute preheat, and calibrate against fresh air at start-up.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0.
// This prints volts only. Converting volts to a percent needs your own calibration in fresh air.

const int O2_PIN = A0;
const float ADC_REF = 5.0;   // Uno 5 V reference. Use 3.3 if the module runs from 3.3 V.

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) {
    sum += analogRead(O2_PIN);
    delay(10);
  }
  float volts = (sum / 16.0) * ADC_REF / 1023.0;
  Serial.print("average volts ");
  Serial.println(volts, 3);
  delay(500);
}
""")


# ---------------------------------------------------------------- 9. Grove relay (SRD-05VDC, single channel)
module_entry(
    "seeed-grove-relay", name="Grove relay (single channel)", category="output",
    summary="A single-channel relay on a Grove board. A HIGH on SIG closes the relay, so a low-voltage pin can switch a higher-voltage circuit.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "V1.1: 5 V; V1.2: 3.3 V to 5 V (wiki table)"],
           ["Operating current", "V1.1: 60 mA; V1.2: 100 mA (wiki table)"],
           ["Max switching voltage", "250 VAC / 30 VDC (wiki table)"],
           ["Max switching current", "5 A (wiki table)"],
           ["Relay life", "100,000 cycles (wiki table)"],
           ["Indicator", "LED lights when the contacts close (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V to 5 V for V1.2 (wiki table: V1.1 is 5 V only).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not used (white lead, per the standard Grove socket)."),
          P_("SIG", "SIG", "sig_in", "Control input. HIGH closes the relay (wiki demo: digitalWrite(4, HIGH) turns the relay on).")],
    parts_=[part("relay", "Relay coil and contacts", "A small coil-operated relay on a Grove board. The coil is driven by SIG through a transistor on the board.")],
    gotchas=["Switching mains loads is dangerous. The wiki rates it for 250 VAC / 30 VDC at 5 A. Keep mains wiring enclosed and isolated.",
             "Use V1.2 for 3.3 V logic: V1.1 needs 5 V (wiki table). Check the version printed on the board.",
             "The wiki's demo drives SIG HIGH to close the relay and LOW to open it. Do not expect the relay to hold state on reset."],
    notes="The wiki gives no board size, so the 40 x 30 mm outline is approximate. The screw terminals are not named in the wiki's text, so they are not modelled. The Grove socket follows the wiki's Grove socket order.",
    sources=[src("Grove-Relay", "V1.1 5 V 60 mA and V1.2 3.3-5 V 100 mA, 250 VAC/30 VDC and 5 A, 100,000 cycles, LED indicator, D4 wiring, HIGH=on demo sketch")],
    build=grove_build("Seeed Grove relay (single channel).", 40.0, 30.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("relay_body", 18.0, 14.0, 14.0, 0, 3, BT, P["plastic"], 0.1)',
                            'kit.box("relay_led", 2.0, 2.0, 1.0, 10, 8, BT, P["red"], 0.05)',
                            'kit.part_anchor("relay", 0, 3, BT + 14.0)']),
    code_title="Toggle the relay on D4", libraries=[],
    wiring=[UNO_W("SIG", "D4"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="toggle_relay_d4",
    sketch="""
// Toggle the Grove relay on D4: 2 s on, 2 s off. The wiki's demo: HIGH on D4 closes the relay.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D4 (NC not used).
// Do not switch mains loads with this sketch until the wiring is enclosed and checked.

const int RELAY_PIN = 4;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  delay(2000);
}
""")


# ---------------------------------------------------------------- 10. Grove slide potentiometer (10 kOhm)
module_entry(
    "seeed-grove-slide-potentiometer", name="Grove slide potentiometer (10 kohm)", category="basic",
    summary="A linear slide pot on a Grove board. Its wiper voltage runs from 0 V to Vcc as the slider moves end to end.",
    interfaces=["Analog"],
    specs=[["Total resistance", "10 kohm, tolerance ±20 % (wiki table)"],
           ["Stroke length", "30 mm (wiki table)"],
           ["Voltage (DC)", "3.3 V, 5.0 V; 30 V listed as the rating (wiki table)"],
           ["Current", "30 mA (wiki table)"],
           ["Dimension", "24 x 60 mm (wiki table)"],
           ["Rotational (slide) life", "more than 15,000 cycles (wiki table)"],
           ["Taper", "linear (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki table: Voltage 3.3 V, 5.0 V).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not used (white lead)."),
          P_("SIG", "SIG", "analog", "Wiper output, 0 V at GND to Vcc at the other end (wiki).")],
    parts_=[part("pot", "Linear slide potentiometer", "A 10 kohm linear slide pot with a 30 mm stroke.")],
    gotchas=["The output runs from 0 V to Vcc (wiki), so it tracks the supply: read it with the same reference as the Uno.",
             "The wiki gives 10 kohm with ±20 % tolerance, so two pots can read differently at the same position. Calibrate end to end.",
             "The wiki lists 30 V as the rating (wiki table), but the Grove board is meant for 3.3 V or 5 V logic."],
    notes="Outline is the wiki's dimension (24 x 60 mm). The slider and track are simplified boxes placed by eye. The Grove socket follows the wiki's Grove socket order.",
    sources=[src("Grove-Slide_Potentiometer", "10 kohm linear, 30 mm stroke, 3.3/5 V, 30 mA, 24x60 mm, 15,000 cycles, output 0 V to Vcc, voltage-divider use with A0")],
    build=grove_build("Seeed Grove slide potentiometer (10 kohm).", 24.0, 60.0, "black", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("slide_track", 8.0, 30.0, 2.0, 0, 6, BT, P["steel"], 0.1)',
                            'kit.box("slider", 4.0, 6.0, 3.0, 0, 6, BT + 2.0, P["ic"], 0.1)',
                            'kit.part_anchor("pot", 0, 6, BT + 3.0)']),
    code_title="Read the slide pot on A0", libraries=[],
    wiring=[UNO_W("SIG", "A0"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_slide_a0",
    sketch="""
// Read the Grove slide potentiometer on A0 and print the position and voltage.
// The wiki: the output runs from 0 V at GND to Vcc at the far end, so the reading tracks the supply.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int SLIDE_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SLIDE_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(200);
}
""")
