"""Batch: Seeed Grove modules (part 9): thermal array, DHT sensors, pressure, current, relay, dust, display and gas.

Every pin name, voltage, current and address here comes from a Seeed wiki page, read with WebFetch and quoted
verbatim. Where a page gives only a colour-to-pin table, the Grove pin names come from that table. Where a page gives
no colour map, the Grove socket order is the standard one and model_notes say so. Where the wiki gives no board size,
the outline is marked approximate.

    python tools/gen/batch_seeed_9.py      (from the repo root; writes components/<id>/)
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
            P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's wiring table). Connect to the board's SDA pin."),
            P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's wiring table). Connect to the board's SCL pin.")]


I2C_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]


# ---------------------------------------------------------------- 1. Grove infrared temperature array (AMG8833, 8 x 8)
module_entry(
    "seeed-grove-amg8833", name="Grove infrared thermal array (AMG8833, 8 x 8)", category="sensor",
    summary="A 64-pixel infrared temperature array on a Grove board. It gives a coarse heat map over I2C, with an address of 0x68 by default.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Array size", "64 pixels, 8 x 8 (wiki specification table)"],
           ["I2C address", "0x68 default, 0x69 optional (wiki specification table)"],
           ["Interface", "I2C (wiki)"],
           ["Wiring (wiki table)", "GND black, VCC red (5 V or 3.3 V), SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("amg8833", "AMG8833 thermal array", "AMG8833 8 x 8 infrared temperature sensor array on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x68 as the default address and 0x69 as optional. Check the scan result before writing code.",
             "The array has 64 pixels in 8 rows and 8 columns (wiki). It is a coarse heat map, not a camera: do not expect fine detail.",
             "The wiki gives no current or dimensions. The outline is approximate."],
    notes="The wiki gives no board size, so the 30 x 30 mm outline is approximate. The socket order follows the wiki's colour map.",
    sources=[src("Grove-Infrared_Temperature_Sensor_Array-AMG8833", "operating voltage 3.3/5 V, 64 pixels (8 x 8), I2C 0x68 default / 0x69 optional, wiring table GND black, VCC red, SDA white, SCL yellow")],
    build=grove_build("Seeed Grove infrared thermal array (AMG8833).", 30.0, 30.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("amg_sensor", 12.0, 12.0, 5.0, 0, 4, BT, P["ic"], 0.2)',
                            'kit.box("amg_window", 8.0, 8.0, 1.0, 0, 4, BT + 5.0, P["plastic"], 0.2)',
                            'kit.part_anchor("amg8833", 0, 4, BT + 6.0)']),
    code_title="Scan the AMG8833 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_amg8833",
    sketch=scan_sketch("Grove infrared thermal array (AMG8833)", "0x68",
                       "The wiki gives 0x68 default (0x69 optional)."))


# ---------------------------------------------------------------- 2. Grove temperature and humidity sensor (DHT11, one-wire)
module_entry(
    "seeed-grove-dht11", name="Grove temperature and humidity sensor (DHT11)", category="sensor",
    summary="A Grove board with a DHT11 that reads temperature and humidity on one digital line, D2 in the wiki.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki electrical table)"],
           ["Measuring current", "1.3 mA at 3.3 V, 2.1 mA at 5 V (wiki electrical table)"],
           ["Average current", "0.5 mA at 3.3 V, 1.1 mA at 5 V (wiki electrical table)"],
           ["Temperature range", "0 °C to 50 °C (wiki electrical table)"],
           ["Temperature accuracy", "±2 °C (wiki electrical table)"],
           ["Humidity range", "20 % to 90 % RH (wiki electrical table)"],
           ["Humidity accuracy", "±5 % RH (wiki electrical table)"],
           ["Signal collecting period", "2 s (wiki electrical table)"],
           ["PCB size", "2.0 cm x 4.0 cm (wiki key specifications)"],
           ["IO structure", "SIG, VCC, GND, NC (wiki key specifications)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki electrical table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's wiring table)."),
          P_("SIG", "SIG", "io", "One-wire data on the yellow lead, wired to D2 in the wiki (DHT one-wire protocol).")],
    parts_=[part("dht11", "DHT11 sensor", "DHT11 temperature and humidity sensor on a Grove board. Uses one data line.")],
    gotchas=["The wiki gives one reading every 2 seconds (signal collecting period 2 s). Do not poll faster.",
             "The wiki's table gives 0 to 50 °C and 20 to 90 % RH. Readings outside those ranges are not covered by the wiki.",
             "The wiki's wiring table has the Uno's 5V on the red lead and D2 on the yellow lead. Keep the 2 s spacing between reads."],
    notes="The wiki gives PCB size 2.0 cm x 4.0 cm (outline 20 x 40 mm). The socket order follows the wiki's wiring table (5V red, GND black, NC white, D2 yellow). The sketch uses the common DHT sensor library.",
    sources=[src("Grove-TemperatureAndHumidity_Sensor", "PCB 2.0 x 4.0 cm, IO structure SIG VCC GND NC, supply 3.3/5 V, currents 1.3/2.1 mA and 0.5/1.1 mA, 0-50 C ±2 C, 20-90 %RH ±5 %RH, 2 s period, wiring table 5V red GND black NC white D2 yellow")],
    build=grove_build("Seeed Grove temperature and humidity sensor (DHT11).", 20.0, 40.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("dht11_body", 12.0, 12.0, 6.0, 0, 8, BT, P["white"], 0.4)',
                            'kit.part_anchor("dht11", 0, 8, BT + 6.0)']),
    code_title="Read the DHT11 on D2", libraries=["DHT sensor library"],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="read_dht11_d2",
    sketch="""
// Read the Grove temperature and humidity sensor (DHT11) on D2 and print the values every 2 seconds.
// The wiki: one reading every 2 seconds. Ranges: 0 to 50 C and 20 to 90 % RH.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
#include <DHT.h>

const int DHT_PIN = 2;
DHT dht(DHT_PIN, DHT11);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) {
    Serial.println("read failed");
  } else {
    Serial.print("temp C ");
    Serial.print(t, 1);
    Serial.print("  RH ");
    Serial.println(h, 1);
  }
  delay(2000);
}
""")


# ---------------------------------------------------------------- 3. Grove barometer (BMP280, I2C 0x77)
module_entry(
    "seeed-grove-bmp280", name="Grove barometer (BMP280)", category="sensor",
    summary="A Grove board with a BMP280 that reads pressure and temperature over I2C. The default address is 0x77.",
    interfaces=["I2C"],
    specs=[["Input voltage", "3.3 V or 5 V (wiki specification table)"],
           ["I/O voltage", "3.3 V or 5 V (wiki specification table)"],
           ["Operating current", "0.6 mA (wiki specification table)"],
           ["Pressure range", "300 hPa to 1100 hPa (wiki specification table)"],
           ["Pressure accuracy", "±1.0 hPa (wiki specification table)"],
           ["I2C address", "0x77 default, 0x76 optional (wiki specification table)"],
           ["Size", "40 x 20 mm (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Input voltage 3.3 V or 5 V (wiki specification table). The wiki's table maps 5V to VCC."),
    parts_=[part("bmp280", "BMP280 pressure sensor", "BMP280 pressure and temperature sensor on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x77 as the default I2C address and 0x76 as optional. Check the scan result before writing code.",
             "The wiki's table gives 300 to 1100 hPa with ±1.0 hPa accuracy. Altitude is not in the table: compute it yourself from the pressure.",
             "The wiki's table gives no colour map. This model uses the standard Grove I2C layout for the socket."],
    notes="Size from the wiki (40 x 20 mm). The socket order is the standard Grove I2C layout: the wiki's table maps VCC to 5V, GND, SDA and SCL but gives no colour map.",
    sources=[src("Grove-Barometer_Sensor-BMP280", "input voltage 3.3/5 V, I/O 3.3/5 V, 0.6 mA, 300-1100 hPa with ±1.0 hPa accuracy, I2C 0x77 default / 0x76 optional, 40x20 mm, wiring table 5V VCC, GND, SDA, SCL")],
    build=grove_build("Seeed Grove barometer (BMP280).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("bmp280_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("bmp280", 0, 4, BT + 1.0)']),
    code_title="Scan the BMP280 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_bmp280",
    sketch=scan_sketch("Grove barometer (BMP280)", "0x77",
                       "The wiki gives 0x77 default (0x76 optional)."))


# ---------------------------------------------------------------- 4. Grove ±5 A DC/AC current sensor (ACS70331)
module_entry(
    "seeed-grove-current-sensor-acs70331", name="Grove ±5 A DC/AC current sensor (ACS70331)", category="sensor",
    summary="A current sensor on a Grove board. It measures up to 5 A DC or AC through screw terminals and gives an analog voltage that follows the current.",
    interfaces=["Analog"],
    specs=[["Supply voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Current sensing range", "0 to 5 A (wiki specification table)"],
           ["Sensitivity", "200 mV/A typical (wiki specification table). The wiki's FAQ says '200mA/V': the two conflict."],
           ["Working voltage", "less than 100 V (wiki specification table)"],
           ["Operating ambient temperature", "-40 °C to 85 °C (wiki specification table)"],
           ["Output interface", "Grove analog (wiki specification table)"],
           ["Input interface", "screw terminal (wiki specification table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki specification table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (standard Grove socket; the wiki gives no colour map)."),
          P_("SIG", "SIG", "analog", "Analog output read on A0 (wiki: 'Connect the Grove - ±5A DC/AC Current Sensor (ACS70331) to the A0 port of the Base Shield').")],
    parts_=[part("acs70331", "ACS70331 current sensor", "ACS70331 current sensor on a Grove board (wiki name).")],
    gotchas=["The wiki's table gives 200 mV/A typical, but its FAQ says '200 mA/V'. The two are different scales (200 mV/A is 0.2 V per A; 200 mA/V is 0.2 A per V). Calibrate with a known current before you trust the scale.",
             "The current goes through the screw terminals, not the Grove socket (wiki: connect the circuit to the screw terminal poles).",
             "The working voltage is less than 100 V (wiki). Do not connect the screw terminals to mains voltage."],
    notes="The wiki gives no board size, so the 30 x 30 mm outline is approximate. The screw-terminal pins are not modelled (the wiki's pinout is an image). The socket order is the standard Grove order: the NC lead is an assumption.",
    sources=[src("Grove-5A_DC_AC_Current_Sensor-ACS70331", "supply 3.3/5 V, 0-5 A, sensitivity 200 mV/A typical (table) vs '200mA/V' (FAQ), working voltage <100 V, -40 to 85 C, Grove analog output on A0, screw terminal input")],
    build=grove_build("Seeed Grove ±5 A DC/AC current sensor (ACS70331).", 30.0, 30.0, "black", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("acs70331_chip", 6.0, 6.0, 1.2, 0, 6, BT, P["ic"], 0.1)',
                            'kit.box("screw_terminal_c", 8.0, 6.0, 5.0, -8, 6, BT, P["tin"], 0.1)',
                            'kit.box("screw_terminal_d", 8.0, 6.0, 5.0, 8, 6, BT, P["tin"], 0.1)',
                            'kit.part_anchor("acs70331", 0, 6, BT + 1.2)']),
    code_title="Read the ACS70331 output on A0", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")],
    sketch_name="read_acs70331_a0",
    sketch="""
// Read the Grove ±5 A DC/AC current sensor (ACS70331) on A0 and print the volts.
// The wiki's table says 200 mV/A typical; its FAQ says 200 mA/V. Calibrate with a known current first.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0. The measured circuit goes through the screw terminals.

const int CURRENT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(CURRENT_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(500);
}
""")


# ---------------------------------------------------------------- 5. Grove 4-channel SPDT relay (I2C)
module_entry(
    "seeed-grove-4-channel-spdt-relay", name="Grove 4-channel SPDT relay", category="output",
    summary="Four SPDT relays on one Grove board, controlled over I2C. Each relay has its own NO, NC and COM screw terminals.",
    interfaces=["I2C"],
    specs=[["Working voltage", "5 V (wiki specification table)"],
           ["Nominal coil current", "89.3 mA (wiki specification table)"],
           ["TUV certification load", "10 A 250 VAC / 10 A 30 VDC (wiki specification table)"],
           ["UL certification load", "10 A 125 VAC / 28 VDC (wiki specification table)"],
           ["Max allowable voltage", "250 VAC / 110 VDC (wiki specification table)"],
           ["Power consumption", "about 0.45 W (wiki specification table)"],
           ["Interface", "I2C, on the Base Shield's I2C port (wiki)"]],
    pins=i2c_pins(5.0, 5.0, "Working voltage 5 V (wiki specification table)."),
    parts_=[part("relay1", "SPDT relay 1", "Single-pole double-throw relay, channel 1 (wiki: the switches 1 to 4 share one pin function)."),
            part("relay2", "SPDT relay 2", "Single-pole double-throw relay, channel 2."),
            part("relay3", "SPDT relay 3", "Single-pole double-throw relay, channel 3."),
            part("relay4", "SPDT relay 4", "Single-pole double-throw relay, channel 4.")],
    gotchas=["The contacts are rated 10 A at 250 VAC (wiki TUV). Mains switching needs an enclosed, insulated build: this model does not cover mains wiring.",
             "The wiki's text says the four switches have the same pin function, named NC, COM and NO on each channel (wiki).",
             "The wiki gives 5 V as the working voltage and 89.3 mA coil current per channel. Count the coil current before powering all four."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. The screw terminals (NO, COM, NC per channel) are not modelled as pins; the I2C Grove socket is. The socket order follows the wiki's colour map.",
    sources=[src("Grove-4-Channel_SPDT_Relay", "working voltage 5 V, coil current 89.3 mA, TUV 10 A 250 VAC / 10 A 30 VDC, UL 10 A 125 VAC / 28 VDC, max 250 VAC / 110 VDC, about 0.45 W, I2C port, wiring table 5V red GND black SDA white SCL yellow, switches 1-4 share pin function NC/COM/NO")],
    build=grove_build("Seeed Grove 4-channel SPDT relay.", 40.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("relay_a", 10.0, 10.0, 8.0, -10, 6, BT, P["plastic"], 0.1)',
                            'kit.box("relay_b", 10.0, 10.0, 8.0, 0, 6, BT, P["plastic"], 0.1)',
                            'kit.box("relay_c", 10.0, 10.0, 8.0, 10, 6, BT, P["plastic"], 0.1)',
                            'kit.part_anchor("relay1", -10, 6, BT + 8.0)',
                            'kit.part_anchor("relay2", 0, 6, BT + 8.0)']),
    code_title="Scan the 4-channel relay on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_relay4",
    sketch=scan_sketch("Grove 4-channel SPDT relay", None,
                       "The wiki's text gives no address. This sketch lists whatever it finds before you write relay code."))


# ---------------------------------------------------------------- 6. Grove laser PM2.5 sensor (HM3301, I2C 0x40)
module_entry(
    "seeed-grove-hm3301", name="Grove laser PM2.5 sensor (HM3301)", category="sensor",
    summary="A laser particle sensor on a Grove board that counts airborne dust over I2C. Its address is 0x40.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki)"],
           ["Interface", "I2C (wiki specification table)"],
           ["I2C address", "0x40 (wiki specification table)"],
           ["Wiring (wiki table)", "GND black, 5V or 3.3V red, SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("hm3301", "HM3301 laser particle sensor", "HM3301 laser dust sensor on a Grove board (wiki name: Laser PM2.5 Sensor).")],
    gotchas=["The wiki gives 0x40 as the I2C address. Check the scan result against it.",
             "The wiki gives no current figure and no dimensions. Check the supply budget of your board.",
             "This sensor reads particles, not gases: the wiki's title is 'Laser PM2.5 Sensor'."],
    notes="The wiki gives no board size, so the 40 x 20 mm outline is approximate. The socket order follows the wiki's colour map (VCC on the red lead, GND black, SDA white, SCL yellow).",
    sources=[src("Grove-Laser_PM2.5_Sensor-HM3301", "operating voltage 3.3/5 V, I2C, I2C address 0x40, wiring table GND black, 5V or 3.3V red, SDA white, SCL yellow")],
    build=grove_build("Seeed Grove laser PM2.5 sensor (HM3301).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("hm_housing", 30.0, 12.0, 8.0, 0, 6, BT, P["ic"], 0.2)',
                            'kit.box("hm_inlet", 6.0, 6.0, 4.0, 0, 6, BT + 8.0, P["plastic"], 0.2)',
                            'kit.part_anchor("hm3301", 0, 6, BT + 8.0)']),
    code_title="Scan the HM3301 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_hm3301",
    sketch=scan_sketch("Grove laser PM2.5 sensor (HM3301)", "0x40",
                       "The wiki gives I2C address 0x40."))


# ---------------------------------------------------------------- 7. Grove 0.54 in red dual alphanumeric display (I2C, 0x70)
module_entry(
    "seeed-grove-dual-alphanumeric-054", name="Grove 0.54 in red dual alphanumeric display", category="display",
    summary="A two-digit red alphanumeric display on a Grove board, driven over I2C at the default address 0x70. Several can share one bus.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Digits", "2 (wiki: 'a 2 digit alphanumeric display')"],
           ["Digit height", "0.54 in (wiki specification table)"],
           ["Interface", "I2C (wiki specification table)"],
           ["Default I2C address", "0x70, selectable (wiki specification table)"],
           ["Size", "40 x 40 mm (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V or 5 V (wiki specification table). The wiki's table wires 5V to the red lead."),
    parts_=[part("display", "Two-digit red alphanumeric display", "Two-digit red alphanumeric display with a 0.54 in digit height (wiki).")],
    gotchas=["The wiki gives 0x70 as the default address, which is selectable. Two of these need different addresses on one bus.",
             "The wiki says to give each display its own external VCC and GND when you use several, and to connect only SDA, SCL and GND to the Uno (wiki note).",
             "The wiki gives no current figure. Check the supply budget before lighting both digits at full brightness."],
    notes="Size from the wiki (40 x 40 mm). The socket order follows the wiki's colour map (5V red, GND black, SDA white, SCL yellow).",
    sources=[src("Grove-0.54_inch_Red_Dual_Alphanumeric_Display", "operating voltage 3.3/5 V, I2C, default address 0x70 selectable, 40x40 mm, 0.54 in digit height, 2-digit red display, wiring table 5V red GND black SDA white SCL yellow")],
    build=grove_build("Seeed Grove 0.54 in red dual alphanumeric display.", 40.0, 40.0, "black", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("digit_a", 14.0, 10.0, 2.0, -8, 6, BT, P["ic"], 0.1)',
                            'kit.box("digit_b", 14.0, 10.0, 2.0, 8, 6, BT, P["ic"], 0.1)',
                            'kit.box("segments_a", 10.0, 6.0, 0.6, -8, 6, BT + 2.0, P["red"], 0.05)',
                            'kit.box("segments_b", 10.0, 6.0, 0.6, 8, 6, BT + 2.0, P["red"], 0.05)',
                            'kit.part_anchor("display", 0, 6, BT + 2.6)']),
    code_title="Scan the 0.54 in display on I2C", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_dual_054",
    sketch=scan_sketch("Grove 0.54 in red dual alphanumeric display", "0x70",
                       "The wiki gives 0x70 as the default address."))


# ---------------------------------------------------------------- 8. Grove multichannel gas sensor V2 (I2C 0x08)
module_entry(
    "seeed-grove-multichannel-gas-v2", name="Grove multichannel gas sensor V2", category="sensor",
    summary="A gas sensor board with four metal-oxide sensing elements, read through an STM32F030 controller over I2C at address 0x08.",
    interfaces=["I2C"],
    specs=[["Output voltage", "3.3 V to 5 V (wiki specification table)"],
           ["Interface", "Grove I2C (wiki specification table)"],
           ["I2C address", "0x08 (wiki specification table)"],
           ["MCU", "STM32F030 (wiki specification table)"],
           ["Sensing elements", "GM-102B, GM-302B, GM-502B, GM-702B (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V to 5 V (wiki specification table: 'Output voltage 3.3V~5V')."),
    parts_=[part("mcu", "STM32F030 controller", "STM32F030 microcontroller that runs the gas board's firmware (wiki name)."),
            part("elements", "Four metal-oxide gas elements", "GM-102B, GM-302B, GM-502B and GM-702B sensing elements (wiki names).")],
    gotchas=["The wiki gives 0x08 as the I2C address. Check the scan result against it.",
             "The wiki's page does not say which gas each element senses beyond its part number. Calibrate against a known source before reading gas levels.",
             "The wiki gives no supply current figure. The heater draw of the elements is the bigger load: check your supply."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. The socket order is the standard Grove I2C layout: the wiki says only 'the outlined area' of the Grove connector.",
    sources=[src("Grove-Multichannel-Gas-Sensor-V2", "output voltage 3.3-5 V, Grove I2C, I2C address 0x08, STM32F030 MCU, sensing elements GM-102B, GM-302B, GM-502B, GM-702B")],
    build=grove_build("Seeed Grove multichannel gas sensor V2.", 40.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("stm32_board", 12.0, 12.0, 1.5, 0, 6, BT, P["ic"], 0.1)',
                            'kit.cyl("gas_gm102b", 4.0, 6.0, -8, 10, BT, P["steel"], 24)',
                            'kit.cyl("gas_gm302b", 4.0, 6.0, 8, 10, BT, P["steel"], 24)',
                            'kit.part_anchor("mcu", 0, 6, BT + 1.5)']),
    code_title="Scan the multichannel gas board on I2C", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_gas_v2",
    sketch=scan_sketch("Grove multichannel gas sensor V2", "0x08",
                       "The wiki gives I2C address 0x08."))


# ---------------------------------------------------------------- 9. Grove SGP41 (VOC and NOx, I2C)
module_entry(
    "seeed-grove-sgp41", name="Grove smart air quality sensor (SGP41)", category="sensor",
    summary="A Grove board with an SGP41 that reads VOC and NOx over I2C.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V and 5 V (wiki: 'supports both 3.3V and 5V power supply')"],
           ["Current", "3.0 mA at 3.3 V (wiki)"],
           ["Interface", "I2C (wiki)"],
           ["Operating temperature", "-40 °C to +85 °C (wiki)"],
           ["Humidity range", "0 % to 100 % RH, non-condensing (wiki)"],
           ["Accuracy", "±15 % for VOC, ±50 ppb for NOx (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki: 'supports both 3.3V and 5V power supply')."),
    parts_=[part("sgp41", "SGP41 air quality chip", "SGP41 VOC and NOx sensor chip on a Grove board (wiki name).")],
    gotchas=["The wiki gives ±15 % accuracy for VOC and ±50 ppb for NOx (wiki). These are the spec figures, not your readings.",
             "The wiki gives no I2C address. Use the scan result.",
             "The wiki gives no dimensions. The outline is approximate."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. The socket order follows the wiki's colour map (5V red, GND black, SDA white, SCL yellow).",
    sources=[src("grove-smart-air-quality-sensor-sgp41", "supports 3.3 V and 5 V, 3.0 mA at 3.3 V, I2C, -40 to 85 C, humidity 0-100 %RH non-condensing, VOC ±15 %, NOx ±50 ppb, Grove I2C port, wiring table 5V red GND black SDA white SCL yellow")],
    build=grove_build("Seeed Grove smart air quality sensor (SGP41).", 20.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("sgp41_chip", 3.0, 3.0, 1.0, 0, 6, BT, P["ic"], 0.1)',
                            'kit.part_anchor("sgp41", 0, 6, BT + 1.0)']),
    code_title="Scan the SGP41 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_sgp41",
    sketch=scan_sketch("Grove smart air quality sensor (SGP41)", None,
                       "The wiki gives no address. This sketch lists whatever it finds on the bus."))


# ---------------------------------------------------------------- 10. Grove temperature and humidity sensor Pro (DHT22)
module_entry(
    "seeed-grove-dht22-pro", name="Grove temperature and humidity sensor Pro (DHT22)", category="sensor",
    summary="A Grove board with a DHT22 that reads temperature and humidity on one digital line, D2 in the wiki. It reads a wider range than the DHT11.",
    interfaces=["Digital"],
    specs=[["Input voltage", "3.3 V to 6 V (wiki electrical table)"],
           ["Measuring current", "1 mA to 1.5 mA (wiki electrical table)"],
           ["Standby current", "40 µA to 50 µA (wiki electrical table)"],
           ["Humidity measuring range", "5 % to 99 % RH (wiki electrical table)"],
           ["Temperature measuring range", "-40 °C to 80 °C (wiki electrical table)"],
           ["Humidity accuracy", "±2 % RH (wiki electrical table)"],
           ["Temperature accuracy", "±0.5 °C (wiki electrical table)"],
           ["Signal collecting period", "2 s (wiki electrical table)"],
           ["Interface", "digital (wiki electrical table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V to 6 V (wiki electrical table).", accepts=[3.3, 6.0]),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's wiring table)."),
          P_("SIG", "SIG", "io", "One-wire data on the yellow lead, wired to D2 in the wiki (DHT one-wire protocol).")],
    parts_=[part("dht22", "DHT22 sensor", "DHT22 temperature and humidity sensor on a Grove board. Uses one data line.")],
    gotchas=["The wiki gives one reading every 2 seconds (signal collecting period 2 s). Do not poll faster.",
             "The wiki gives 3.3 V to 6 V as the input range. Use the Uno's 5 V pin, as its wiring table does.",
             "The wiki's measuring ranges are wider than the DHT11's: -40 to 80 °C and 5 to 99 % RH. The sketch's DHT22 type is needed for them."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. The socket order follows the wiki's wiring table (5V red, GND black, NC white, D2 yellow). The sketch uses the common DHT sensor library with the DHT22 type.",
    sources=[src("Grove-Temperature_and_Humidity_Sensor_Pro", "input 3.3-6 V, measuring 1-1.5 mA, standby 40-50 uA, RH 5-99 %, temperature -40 to 80 C, RH ±2 %, temperature ±0.5 C, 2 s period, digital signal, wiring table 5V red GND black NC white D2 yellow")],
    build=grove_build("Seeed Grove temperature and humidity sensor Pro (DHT22).", 20.0, 40.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("dht22_body", 12.0, 12.0, 6.0, 0, 8, BT, P["white"], 0.4)',
                            'kit.part_anchor("dht22", 0, 8, BT + 6.0)']),
    code_title="Read the DHT22 on D2", libraries=["DHT sensor library"],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="read_dht22_d2",
    sketch="""
// Read the Grove temperature and humidity sensor Pro (DHT22) on D2 and print the values every 2 seconds.
// The wiki: one reading every 2 seconds. Ranges: -40 to 80 C and 5 to 99 % RH.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
#include <DHT.h>

const int DHT_PIN = 2;
DHT dht(DHT_PIN, DHT22);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) {
    Serial.println("read failed");
  } else {
    Serial.print("temp C ");
    Serial.print(t, 1);
    Serial.print("  RH ");
    Serial.println(h, 1);
  }
  delay(2000);
}
""")
