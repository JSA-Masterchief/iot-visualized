"""Batch: Seeed Grove modules (part 13): analog gas, light, current and vibration sensors, heart-rate, thermocouple and buttons.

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




# ---------------------------------------------------------------- 1. Grove alcohol gas sensor (MQ3, analog)
module_entry(
    "seeed-grove-gas-mq3", name="Grove gas sensor (MQ3, alcohol)", category="sensor",
    summary="An analog alcohol gas sensor on a Grove board, built around an MQ-3 element. Its output is a voltage on the analog socket A0 that rises with alcohol in the air.",
    interfaces=["Analog"],
    specs=[["VCC working voltage", "4.9 V min, 5 V typical, 5.1 V max (wiki specification table)"],
           ["Heating consumption", "0.5 to 750 mW (wiki specification table)"],
           ["Heater resistance", "33 Ω typical (wiki specification table)"],
           ["Sensing resistance", "1 to 8 MΩ (wiki specification table)"],
           ["Detecting concentration", "0.05 to 10 mg/L (wiki specification table)"],
           ["Output", "analog (wiki Hardware overview)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "VCC working voltage 4.9 to 5.1 V, 5 V typical (wiki specification table).", accepts=[4.9, 5.1]),
          P_("NC", "NC", "nc", "Not connected (white lead; the wiki names only the analog socket)."),
          P_("SIG", "SIG", "analog", "Analog output (yellow lead). The wiki says connect it to an analog socket and reads it on A0.")],
    parts_=[part("mq3", "MQ-3 gas element", "MQ-3 alcohol gas sensing element on a Grove board (wiki name).")],
    gotchas=["The sensor needs a 5 V supply (4.9 to 5.1 V in the wiki's table). Power it from the Uno's 5V pin.",
             "The wiki says the element needs a preheat before readings are useful. Let it warm up for several minutes.",
             "The output is a rough trend, not a calibrated alcohol concentration. Calibrate it against a known sample."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The sensing element is drawn as an approximate block. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Gas_Sensor-MQ3", "VCC working voltage 4.9 / 5 / 5.1 V; heating consumption 0.5 - 750 mW; heater resistance 33 Ω; sensing resistance 1 - 8 MΩ; detecting concentration 0.05 - 10 mg/L; analog output sensor connected to an analog socket, A0"), gsys()],
    build=grove_build("Seeed Grove gas sensor (MQ-3).", 20.0, 20.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("mq3_can", 9.0, 9.0, 9.0, 0, 5, BT, P["steel"], 0.6)',
                            'kit.box("mq3_mesh", 7.0, 7.0, 0.8, 0, 5, BT + 9.0, P["mesh"], 0.2)',
                            'kit.part_anchor("mq3", 0, 5, BT + 10.0)']),
    code_title="Read the MQ-3 on A0", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")],
    sketch_name="read_mq3_a0",
    sketch="""
// Read the Grove gas sensor (MQ-3) on A0 every second and print the raw value and the voltage.
// The wiki: analog output connected to an analog socket, read on A0. Supply 4.9 to 5.1 V (5 V).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).
// Let the element warm up for several minutes before trusting the readings.
const int MQ3_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(MQ3_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(1000);
}
""")


# ---------------------------------------------------------------- 2. Grove luminance sensor (analog, A0)
module_entry(
    "seeed-grove-luminance-sensor", name="Grove luminance sensor (analog, 0 to 1000 lux)", category="sensor",
    summary="An analog light sensor on a Grove board. Its output voltage rises with brightness across 0 to 1000 lux, read on A0.",
    interfaces=["Analog"],
    specs=[["Vcc", "2.4 V to 5.5 V (wiki Specifications table)"],
           ["Linear output range", "0.0 to 2.3 V (wiki Specifications table)"],
           ["Luminance measurement range", "0 to 1000 lux (wiki Specifications table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Vcc 2.4 V to 5.5 V (wiki Specifications table).", accepts=[2.4, 5.5]),
          P_("NC", "NC", "nc", "Not connected (white lead; the wiki uses one analog signal)."),
          P_("SIG", "SIG", "analog", "Analog output 0.0 to 2.3 V (yellow lead). The wiki plugs it into A0.")],
    parts_=[part("luminance", "Luminance sensor", "Analog luminance sensor on a Grove board, 0 to 1000 lux (wiki name).")],
    gotchas=["The wiki gives a linear output of 0.0 to 2.3 V for 0 to 1000 lux. The lux conversion is a straight-line assumption; calibrate it with a light meter.",
             "The output tops out at 2.3 V on a 5 V board. Full brightness will read well below 1023 on A0.",
             "The wiki gives 2.4 to 5.5 V for Vcc. Keep the supply inside that range."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Luminance_Sensor", "Vcc 2.4V ~ 5.5V; linear output range 0.0 ~ 2.3V; luminance measurement range 0 ~ 1000 Lux; plug the Grove-Luminance sensor to the A0 port"), gsys()],
    build=grove_build("Seeed Grove luminance sensor (analog).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("lum_cell", 6.0, 6.0, 2.0, 0, 5, BT, P["ceramic"], 0.3)',
                            'kit.box("lum_window", 4.0, 4.0, 0.8, 0, 5, BT + 2.0, P["crystal"], 0.2)',
                            'kit.part_anchor("luminance", 0, 5, BT + 3.0)']),
    code_title="Read the luminance sensor on A0", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")],
    sketch_name="read_luminance_a0",
    sketch="""
// Read the Grove luminance sensor on A0 and print the voltage every second.
// The wiki: linear output 0.0 to 2.3 V for 0 to 1000 lux. The lux value is not computed here.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).
const int LUM_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(LUM_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(1000);
}
""")


# ---------------------------------------------------------------- 3. Grove electricity sensor (AC current transformer, 5 A)
module_entry(
    "seeed-grove-electricity-sensor", name="Grove electricity sensor (AC current, 5 A)", category="sensor",
    summary="An AC current transformer on a Grove board. It reads up to 5 A of alternating current and gives an analog signal on A0. It needs no supply pin.",
    interfaces=["Analog"],
    specs=[["Transformation ratio", "2000:1 (wiki Electronic Characteristics)"],
           ["Input current", "0 to 5 A (wiki Electronic Characteristics)"],
           ["PCB size", "2.0 cm x 4.0 cm (wiki Key Specification)"],
           ["Interface", "2.0 mm pitch pin header (wiki Key Specification)"],
           ["IO structure", "SIG, NC, NC, GND (wiki Key Specification)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead). The wiki's IO structure is SIG, NC, NC, GND."),
          P_("NC_R", "NC (red)", "nc", "Not connected (red lead). The wiki's IO structure lists NC here; there is no VCC pin."),
          P_("NC_W", "NC (white)", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "analog", "Analog signal (yellow lead) from the current transformer. Read on A0.")],
    parts_=[part("ct_sensor", "AC current transformer", "AC current transformer on a Grove board, 5 A input (wiki name).")],
    gotchas=["The wiki gives an IO structure of SIG, NC, NC, GND, with no VCC. It is a passive transformer, so no supply is needed.",
             "The current must go through the transformer's own input, not the Grove socket. Never put mains voltage on this board.",
             "The wiki gives a 2000:1 transformation ratio and a 0 to 5 A input. Calibrate the output against a known load before you trust the reading."],
    notes="The wiki gives PCB size 2.0 cm x 4.0 cm, so the outline is 20 x 40 mm. The current input is not modelled as pins. Pin order follows the Grove socket order on the Grove System page, with the wiki's IO structure.",
    sources=[src("Grove-Electricity_Sensor", "PCB size 2.0cm*4.0cm; interface 2.0mm pitch pin header; IO structure SIG,NC,NC,GND; transformation ratio 2000:1; input current 0 - 5 A; maximum 5A input"), gsys()],
    build=grove_build("Seeed Grove electricity sensor (AC current transformer).", 20.0, 40.0, "green", ["GND", "NC_R", "NC_W", "SIG"],
                      body=['kit.box("ct_core", 10.0, 10.0, 6.0, 0, 8, BT, P["steel"], 0.4)',
                            'kit.box("ct_hole", 4.0, 4.0, 6.5, 0, 8, BT, P["pcb"], 0.1)',
                            'kit.part_anchor("ct_sensor", 0, 8, BT + 6.0)']),
    code_title="Read the electricity sensor on A0", libraries=[],
    wiring=[UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")],
    sketch_name="read_electricity_a0",
    sketch="""
// Read the Grove electricity sensor (AC current transformer) on A0 and print the raw value.
// The wiki: transformation ratio 2000:1, input 0 to 5 A. This sketch prints the raw value only; calibrate it
// against a known load before you convert it to amps.
// Wiring: SIG -> A0, GND -> GND. The module has no VCC pin.
const int CT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(CT_PIN);
  Serial.print("raw ");
  Serial.println(raw);
  delay(500);
}
""")


# ---------------------------------------------------------------- 4. Grove vibration sensor (SW-420, digital)
module_entry(
    "seeed-grove-vibration-sw420", name="Grove vibration sensor (SW-420)", category="sensor",
    summary="A digital vibration switch on a Grove board, built on an SW-420. It goes to its active level when it is shaken or tilted.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Interface", "Digital (wiki Specification table)"],
           ["Size", "L 40 mm x W 20 mm x H 10 mm (wiki Specification table)"],
           ["Weight", "4.3 g (wiki Specification table)"],
           ["Response", "vibration and tilt, non-directional (wiki Features)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Operating voltage 3.3 V / 5 V (wiki Specification table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "sig_out", "Digital output (yellow lead). The wiki's pin map is an image; the signal is the Grove pin 1 lead.", drives_v="vcc")],
    parts_=[part("sw420", "SW-420 vibration switch", "SW-420 vibration switch on a Grove board (wiki: SW-420).")],
    gotchas=["The wiki's pin map is an image. The signal on the yellow Grove lead is the standard digital line, wired here to D2.",
             "It responds to vibration and tilt together, and it is not directional (wiki Features). It cannot tell the two apart.",
             "The wiki gives 3.3 V / 5 V as the operating voltage. It is a switch, so debounce the reading in code."],
    notes="The wiki gives size 40 x 20 x 10 mm, so the board outline is 40 x 20 mm. drives_v vcc is an assumption that the output swings to the supply; the wiki gives no output swing. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Vibration_Sensor_SW-420", "features non-directional, high sensitivity, respond to vibration and tilt; operating voltage 3.3V / 5V; interface digital; size L40mm W20mm H10mm; weight 4.3 g; the SW1 is the vibration module SW-420"), gsys()],
    build=grove_build("Seeed Grove vibration sensor (SW-420).", 40.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("sw_cell", 8.0, 8.0, 8.0, 0, 4, BT, P["steel"], 0.4)',
                            'kit.box("sw_cap", 6.0, 6.0, 2.0, 0, 4, BT + 8.0, P["red"], 0.3)',
                            'kit.part_anchor("sw420", 0, 4, BT + 10.0)']),
    code_title="Read the SW-420 on D2", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="read_sw420_d2",
    sketch="""
// Read the Grove vibration sensor (SW-420) on D2 and print a message when it is shaken or tilted.
// The wiki: digital output, responds to vibration and tilt. It is a switch, so the loop waits between reads.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
const int SW_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(SW_PIN, INPUT);
}

void loop() {
  if (digitalRead(SW_PIN) == HIGH) {
    Serial.println("vibration or tilt");
    delay(500);
  }
  delay(20);
}
""")


# ---------------------------------------------------------------- 5. Grove ear-clip heart rate sensor (digital, D2)
module_entry(
    "seeed-grove-ear-clip-heart-rate", name="Grove ear-clip heart rate sensor", category="sensor",
    summary="An ear-clip heart rate kit on a Grove module. The receiver puts a digital pulse on D2 for each heartbeat, and a sketch can count those pulses into beats per minute.",
    interfaces=["Digital"],
    specs=[["Voltage", "3.0 V min, 5.0 V typical, 5.25 V max (wiki Specifications table)"],
           ["Work current", "6.5 mA (wiki Specifications table)"],
           ["Length of ear clip wire", "120 cm (wiki Specifications table)"],
           ["Measures range", "30 per minute or more (wiki Specifications table)"],
           ["Digital port", "D2 on the Grove base shield (wiki Usage)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Voltage 3.0 V to 5.25 V, 5.0 V typical (wiki Specifications table).", accepts=[3.0, 5.25]),
          P_("NC", "NC", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "io", "Digital pulse output (yellow lead), read on D2 in the wiki.")],
    parts_=[part("ear_clip", "Ear-clip heart rate receiver", "Ear-clip heart rate receiver module with its clip (wiki name).")],
    gotchas=["The wiki connects the module to digital port D2. Use D2 in the sketch and do not share it with another module.",
             "The wiki says it can take about a minute to get a valid heart rate after the clip is on. Wait before you trust the number.",
             "The wiki gives a measuring range of 30 per minute or more. Treat the output as a rough counter, not a clinical reading."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The ear clip is not modelled. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Ear-clip_Heart_Rate_Sensor", "voltage 3.0 / 5.0 / 5.25 V; work current 6.5 mA; length of ear clip wire 120 cm; measures range ≥30/min; connect this module to the digital port D2; about a minute to get valid heart rate"), gsys()],
    build=grove_build("Seeed Grove ear-clip heart rate receiver.", 20.0, 20.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("ear_housing", 12.0, 10.0, 5.0, 0, 5, BT, P["plastic"], 0.5)',
                            'kit.box("ear_clip", 4.0, 4.0, 2.0, 6, 9, BT, P["red"], 0.3)',
                            'kit.part_anchor("ear_clip", 0, 5, BT + 5.0)']),
    code_title="Count heartbeats on D2", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="count_heartbeats_d2",
    sketch="""
// Count the pulses from the Grove ear-clip heart rate sensor on D2 and print beats per minute every 10 seconds.
// The wiki: connect to digital port D2; about a minute to get a valid heart rate.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
// The count assumes one rising edge per heartbeat; check it against a reference before you trust it.
const int HR_PIN = 2;
volatile unsigned long pulses = 0;

void onPulse() {
  pulses++;
}

void setup() {
  Serial.begin(9600);
  pinMode(HR_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(HR_PIN), onPulse, RISING);
}

void loop() {
  delay(10000);
  noInterrupts();
  unsigned long n = pulses;
  pulses = 0;
  interrupts();
  Serial.print("beats per minute ~ ");
  Serial.println(n * 6);
}
""")


# ---------------------------------------------------------------- 6. Grove chest strap heart rate sensor (digital, D2)
module_entry(
    "seeed-grove-chest-strap-heart-rate", name="Grove chest strap heart rate sensor", category="sensor",
    summary="A heart rate receiver on a Grove module for a chest strap. Each heartbeat makes a digital pulse on D2, and a sketch can count them with an interrupt.",
    interfaces=["Digital"],
    specs=[["Voltage", "3.0 V min, 5.0 V typical, 5.5 V max (wiki Specifications table)"],
           ["Digital port", "D2 on the base shield (wiki Usage)"],
           ["Interrupt", "attachInterrupt(0, ..., RISING) on digital port 2 (wiki example)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Voltage 3.0 V to 5.5 V, 5.0 V typical (wiki Specifications table).", accepts=[3.0, 5.5]),
          P_("NC", "NC", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "io", "Digital pulse output (yellow lead), on D2 in the wiki's example.")],
    parts_=[part("chest_strap", "Chest strap heart rate receiver", "Heart rate receiver for a chest strap, Grove module (wiki name).")],
    gotchas=["The wiki's example uses interrupt 0, which is digital pin 2 on the Uno. Do not use D2 for another job in that sketch.",
             "The wiki's table gives 3.0 to 5.5 V. Use the 5V pin on the Uno.",
             "The strap is worn against the skin; the module only counts pulses it receives. Check the count against a pulse reference."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The strap is not modelled. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Chest_Strap_Heart_Rate_Sensor", "voltage 3.0 / 5.0 / 5.5 V; connect this module to the digital port D2 on your base shield; attachInterrupt(0, interrupt, RISING) on digital port 2"), gsys()],
    build=grove_build("Seeed Grove chest strap heart rate receiver.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("strap_housing", 12.0, 10.0, 5.0, 0, 5, BT, P["plastic"], 0.5)',
                            'kit.part_anchor("chest_strap", 0, 5, BT + 5.0)']),
    code_title="Count chest strap pulses on D2", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="count_chest_strap_d2",
    sketch="""
// Count pulses from the Grove chest strap heart rate sensor on D2 with an interrupt.
// The wiki: connect to digital port D2; the example uses attachInterrupt(0, ..., RISING) on digital port 2.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
const int CS_PIN = 2;
volatile unsigned long beats = 0;

void onBeat() {
  beats++;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, INPUT);
  attachInterrupt(0, onBeat, RISING);
}

void loop() {
  delay(10000);
  noInterrupts();
  unsigned long n = beats;
  beats = 0;
  interrupts();
  Serial.print("pulses in 10 s: ");
  Serial.println(n);
}
""")


# ---------------------------------------------------------------- 7. Grove 1-wire thermocouple amplifier (MAX31850K)
module_entry(
    "seeed-grove-thermocouple-max31850k", name="Grove 1-wire thermocouple amplifier (MAX31850K)", category="sensor",
    summary="A K-type thermocouple amplifier on a Grove board. It reports the probe temperature over a 1-wire line on the yellow Grove lead, wired to D2 here.",
    interfaces=["1-Wire"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Temperature resolution", "14 bits, 0.25 °C (wiki Features and Specification table)"],
           ["Temperature accuracy", "±2 °C (wiki Specification table)"],
           ["Conversion range", "-270 °C to +1768 °C (wiki Features); the probe limits the real range"],
           ["Thermocouple type", "K type only (wiki Features)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Operating voltage 3.3 V / 5 V (wiki Specification table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "io", "1-wire data (yellow lead), wired to D2 in this model.")],
    parts_=[part("max31850k", "MAX31850K amplifier", "MAX31850K K-type thermocouple amplifier on a Grove board (wiki name).")],
    gotchas=["The wiki says it works only with K-type thermocouples. Other types will read wrong.",
             "The wiki gives 0.25 °C resolution and ±2 °C accuracy. Expect that error from the amplifier alone, before the probe's own error.",
             "The wiki's conversion range runs to 1768 °C, but the probe's limits set the usable range. Check the probe's rating."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. The probe is not modelled. Pin order follows the Grove socket order on the Grove System page. The sketch uses the OneWire library to find the device; it does not decode the temperature.",
    sources=[src("Grove-1-Wire_Thermocouple_Amplifier-MAX31850K", "operating voltage 3.3V/5V; temperature resolution 14 bits 0.25 °C; accuracy ± 2 °C; conversion range -270 °C to +1768 °C; K type thermocouple only; detects shorts and open thermocouples"), gsys()],
    build=grove_build("Seeed Grove 1-wire thermocouple amplifier (MAX31850K).", 20.0, 40.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("max_chip", 4.0, 4.0, 1.0, 0, 8, BT, P["ic"], 0.1)',
                            'kit.box("max_probe_socket", 6.0, 6.0, 5.0, 0, 16, BT, P["tin"], 0.3)',
                            'kit.part_anchor("max31850k", 0, 8, BT + 1.0)']),
    code_title="Find 1-wire devices on D2", libraries=["OneWire"],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="find_max31850k_d2",
    sketch="""
// Find the 1-wire device on D2 (the Grove thermocouple amplifier, MAX31850K) and print its 64-bit ROM code.
// The wiki: 1-wire thermocouple amplifier, K type only, 3.3 V / 5 V. This sketch does not decode the temperature;
// read the MAX31850K datasheet for the register format.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
#include <OneWire.h>

OneWire ow(2);

void setup() {
  Serial.begin(9600);
}

void loop() {
  byte addr[8];
  if (!ow.search(addr)) {
    Serial.println("no 1-wire device found");
    ow.reset_search();
    delay(2000);
    return;
  }
  Serial.print("ROM ");
  for (byte i = 0; i < 8; i++) {
    if (addr[i] < 16) Serial.print('0');
    Serial.print(addr[i], HEX);
    Serial.print(' ');
  }
  Serial.println();
  delay(2000);
}
""")


# ---------------------------------------------------------------- 8. Grove high temperature sensor (thermocouple, A0 and A1)
module_entry(
    "seeed-grove-high-temperature-sensor", name="Grove high temperature sensor (glass-fibre thermocouple)", category="sensor",
    summary="A high-temperature thermocouple probe on a Grove board with two analog outputs: the probe temperature on A0 and the board's room temperature on A1.",
    interfaces=["Analog"],
    specs=[["Operating voltage", "3.3 V to 5 V (wiki Specifications table)"],
           ["Max power rating at 25 °C", "300 mW (wiki Specifications table)"],
           ["Operating temperature range", "-40 °C to +125 °C (wiki Specifications table)"],
           ["Temperature measurement range", "-50 °C to +600 °C (wiki Specifications table)"],
           ["Amplifier output voltage range", "0 to 3.3 V (wiki Specifications table)"],
           ["Thermocouple material", "glass fibre (wiki Specifications table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Operating voltage 3.3 V to 5 V (wiki Specifications table; the wiki's wiring table uses 5 V).", accepts=[3.3, 5.0]),
          P_("ROOM", "A1 (room)", "analog", "Room (cold-junction) temperature output on the white lead, read on A1 (wiki example)."),
          P_("PROBE", "A0 (probe)", "analog", "Probe temperature output on the yellow lead, read on A0 (wiki example).")],
    parts_=[part("hi_temp_probe", "Glass-fibre thermocouple probe", "Glass-fibre thermocouple probe with amplifier on a Grove board (wiki name).")],
    gotchas=["The wiki's wiring table gives 5 V on red, A1 on white and A0 on yellow. Follow that colour map, not the generic Grove order.",
             "The amplifier output is 0 to 3.3 V, so a 5 V Uno reads it in a lower part of the 0 to 1023 range. Scale in code.",
             "The wiki's example reads both channels. The room channel is needed to correct the probe reading for the board's own temperature."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. The probe is not modelled. The two analog pins follow the wiki's colour table (yellow A0, white A1), which differs from the usual Grove order on two leads.",
    sources=[src("Grove-High_Temperature_Sensor", "operating voltage 3.3-5V; max power 300 mW; operating -40 to 125 °C; temperature measurement -50 to +600 °C; amplifier output 0 to 3.3 V; glass fibre; wiring table 5V red, A1 white, A0 yellow, GND black; probe on A0 and room on A1"), gsys()],
    build=grove_build("Seeed Grove high temperature sensor (glass-fibre thermocouple).", 20.0, 40.0, "blue", ["GND", "VCC", "ROOM", "PROBE"],
                      body=['kit.box("hi_amp", 4.0, 4.0, 1.0, 0, 8, BT, P["ic"], 0.1)',
                            'kit.box("hi_glass", 2.0, 2.0, 14.0, 0, 18, BT, P["white"], 0.2)',
                            'kit.part_anchor("hi_temp_probe", 0, 8, BT + 1.0)']),
    code_title="Read the probe on A0 and the room on A1", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("PROBE", "A0"), UNO_W("ROOM", "A1")],
    sketch_name="read_high_temp_a0_a1",
    sketch="""
// Read the Grove high temperature sensor: probe on A0 (yellow), room (cold junction) on A1 (white).
// The wiki: amplifier output 0 to 3.3 V; the temperature range is -50 to +600 C. This sketch prints the
// volts only; convert them with the calibration in your own test, not a formula from the wiki.
// Wiring: VCC -> 5V (red), GND -> GND (black), PROBE -> A0 (yellow), ROOM -> A1 (white).
const int PROBE_PIN = A0;
const int ROOM_PIN = A1;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float probe = analogRead(PROBE_PIN) * 5.0 / 1023.0;
  float room = analogRead(ROOM_PIN) * 5.0 / 1023.0;
  Serial.print("probe volts ");
  Serial.print(probe, 3);
  Serial.print("  room volts ");
  Serial.println(room, 3);
  delay(1000);
}
""")


# ---------------------------------------------------------------- 9. Grove dual button (two digital lines)
module_entry(
    "seeed-grove-dual-button", name="Grove dual button", category="module",
    summary="Two push buttons on one Grove module. Each button drives its own digital line, so one socket gives two inputs.",
    interfaces=["Digital"],
    specs=[["Voltage range", "3 V to 5 V (wiki Specification table)"],
           ["Interface", "Grove (wiki Specification table)"],
           ["Dimensions", "20 mm x 40 mm (wiki Specification table)"],
           ["Keycaps", "four colours provided (wiki Features)"],
           ["Logic", "LOW when pressed, HIGH when released (wiki overview)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Voltage 3 V to 5 V (wiki Specification table).", accepts=[3.0, 5.0]),
          P_("BTN2", "BTN2 (white)", "io", "Digital line of the second button, on the white lead. The wiki does not map the buttons to the leads."),
          P_("BTN1", "BTN1 (yellow)", "io", "Digital line of the first button, on the yellow lead. The wiki does not map the buttons to the leads.")],
    parts_=[part("dual_button", "Dual push button", "Two push buttons on one Grove module (wiki name).")],
    gotchas=["The wiki says the pins read LOW when a button is pressed and HIGH when it is released. Read the buttons as active-low.",
             "The wiki does not say which keycap is on which lead. Test each button and note the mapping.",
             "Both lines go to the Uno's digital pins, so the socket uses two of the board's pins, not one."],
    notes="The wiki gives dimensions 20 mm x 40 mm, so the outline is 20 x 40 mm. The button-to-lead map is not given on the wiki, so BTN1 and BTN2 are named by Grove colour only. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Dual-Button", "two buttons in one Grove module; voltage range 3V-5V; interface Grove; dimensions 20mm * 40mm; driven by the GPIO digital pins; LOW when pressed, HIGH when released"), gsys()],
    build=grove_build("Seeed Grove dual button.", 20.0, 40.0, "green", ["GND", "VCC", "BTN2", "BTN1"],
                      body=['kit.box("btn_a_cap", 7.0, 7.0, 4.0, -4, 12, BT, P["red"], 0.5)',
                            'kit.box("btn_b_cap", 7.0, 7.0, 4.0, 4, 12, BT, P["amber"], 0.5)',
                            'kit.part_anchor("dual_button", 0, 12, BT + 4.0)']),
    code_title="Read the two buttons on D2 and D3", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("BTN1", "D2"), UNO_W("BTN2", "D3")],
    sketch_name="read_dual_button",
    sketch="""
// Read the Grove dual button: BTN1 on D2 (yellow lead) and BTN2 on D3 (white lead).
// The wiki: LOW when pressed, HIGH when released. The wiki does not say which cap is which lead: test them.
// Wiring: VCC -> 5V, GND -> GND, BTN1 -> D2, BTN2 -> D3.
const int BTN1_PIN = 2;
const int BTN2_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(BTN1_PIN, INPUT);
  pinMode(BTN2_PIN, INPUT);
}

void loop() {
  if (digitalRead(BTN1_PIN) == LOW) Serial.println("line on D2 pressed");
  if (digitalRead(BTN2_PIN) == LOW) Serial.println("line on D3 pressed");
  delay(100);
}
""")


# ---------------------------------------------------------------- 10. Grove red LED (3.3 V, digital D2)
module_entry(
    "seeed-grove-red-led", name="Grove red LED module", category="output",
    summary="A red LED on a Grove module, driven by a digital line on D2 in the wiki. It has an on-board potentiometer for brightness.",
    interfaces=["Digital"],
    specs=[["Supply", "3.3 V (wiki pin table)"],
           ["Signal", "digital line on D2 (wiki pin table and example)"],
           ["Brightness", "on-board potentiometer (wiki Features)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply 3.3 V (wiki pin table).", accepts=[3.3, 3.3]),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's pin table)."),
          P_("SIG", "SIG", "io", "Digital input (yellow lead), on D2 in the wiki. HIGH turns the LED on.")],
    parts_=[part("red_led", "Red LED", "Red LED on a Grove module with a holder and potentiometer (wiki name).")],
    gotchas=["The wiki's pin table gives 3.3 V on the red lead. Power it from the Uno's 3V3 pin, not 5V.",
             "The wiki says the LED sits in a holder rather than being soldered on, so it can be swapped for another colour.",
             "The potentiometer sets brightness; HIGH and LOW on D2 only turn it on and off."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the wiki's pin table (3.3 V red, GND black, NC white, D2 yellow).",
    sources=[src("Grove-Red_LED", "Seeeduino Grove-Red Led: 3.3V red, GND black, not connected white, D2 yellow; digitalWrite(2, HIGH) turns the LED on; support different color LEDs in a holder; on-board potentiometer"), gsys()],
    build=grove_build("Seeed Grove red LED module.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("led_pot", 4.0, 4.0, 3.0, 0, 5, BT, P["ic"], 0.1)',
                            'kit.box("led_dome", 5.0, 5.0, 4.0, 0, 5, BT + 3.0, P["red"], 0.8)',
                            'kit.part_anchor("red_led", 0, 5, BT + 7.0)']),
    code_title="Blink the Grove red LED on D2", libraries=[],
    wiring=[UNO_W("VCC", "3V3"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="blink_red_led_d2",
    sketch="""
// Blink the Grove red LED on D2 (yellow lead). The wiki: digitalWrite(2, HIGH) turns the LED on.
// The module's pin table gives 3.3 V on the red lead, so it is wired to the Uno's 3V3 pin here.
// Wiring: VCC -> 3V3, GND -> GND, SIG -> D2 (NC not used).
const int LED_PIN = 2;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}
""")
