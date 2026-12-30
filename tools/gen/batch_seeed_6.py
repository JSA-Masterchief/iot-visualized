"""Batch: Seeed Grove modules (part 6): analog sensors, a joystick, an RTC, a light sensor and an LED button.

Every pin name, voltage, current and address here comes from a Seeed wiki page (scratchpad/agents/seeed2, seeed3,
or the wiki page read with WebFetch, quoted verbatim). Where a page gives only a colour-to-pin table ("5V Red GND
Black A1 White A0 Yellow") the Grove pin names come from that table. Where a page gives no colour map, the Grove
socket order is the standard one (black GND, red VCC, white second signal or SDA, yellow SIG or SCL) and model_notes
say so. Board sizes come from the wiki's dimension rows; otherwise the outline is marked approximate.

    python tools/gen/batch_seeed_6.py      (from the repo root; writes components/<id>/)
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


def analog_pins(vmin, vmax, vtext, sig_text):
    return [P_("GND", "GND", "gnd", "Ground (black lead)."),
            P_("VCC", "VCC", "power", vtext, accepts=[vmin, vmax]),
            P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's wiring table)."),
            P_("SIG", "SIG", "analog", sig_text)]


ANALOG_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")]


# ---------------------------------------------------------------- 1. Grove voltage divider (external voltage input)
module_entry(
    "seeed-grove-voltage-divider", name="Grove voltage divider (0.3 V to 43 V input)", category="basic",
    summary="A divider board that scales a higher external voltage down to the Uno's analog input range. A dial switch picks the gain.",
    interfaces=["Analog"],
    specs=[["Working voltage", "4.7 V to 5.3 V, 5.0 V typical (wiki item table)"],
           ["External voltage range, gain 3", "0.3 V to 12.9 V (wiki item table)"],
           ["External voltage range, gain 10", "1.0 V to 43 V (wiki item table)"],
           ["Measurement accuracy", "1 % or better in range (wiki text)"],
           ["Dimension", "24 x 20 mm (wiki item table)"],
           ["Output", "analog voltage on the Grove SIG line, read on A0 (wiki)"]],
    pins=[P_("J1", "J1", "input", "External voltage input (wiki: 'connect the external voltage to J1'). Keep it within the range of the gain you select on the dial switch."),
          P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Grove supply, 4.7 V to 5.3 V (wiki item table). The on-board indicator lights when the output exceeds VCC (wiki).", accepts=[4.7, 5.3]),
          P_("SIG", "SIG", "analog", "Scaled output on the yellow lead, read by an analog input (A0 in the wiki).")],
    parts_=[part("divider", "Resistive divider and gain switch", "A resistor divider with a dial switch that selects gain 3 or gain 10.")],
    gotchas=["The gain is set by the dial switch: gain 3 reads 0.3 V to 12.9 V and gain 10 reads 1 V to 43 V (wiki item table). Do not exceed the range for the setting.",
             "The wiki's demo prints the reading for both gains (wiki sketch). Confirm the scale factor in the wiki sketch before you trust a volts reading.",
             "The on-board indicator lights when the output rises above VCC (wiki). That means the input is out of range."],
    notes="Outline is the wiki's dimension (24 x 20 mm). The Grove socket follows the standard order because the wiki gives no colour map. The J1 terminal is shown as an input pin; the wiki does not give polarity text for it.",
    sources=[src("Grove-Voltage_Divider", "working voltage 4.7-5.3 V, gain 3 range 0.3-12.9 V and gain 10 range 1-43 V, 24x20 mm, J1 external voltage input, output on A0, indicator above VCC")],
    build=grove_build("Seeed Grove voltage divider.", 24.0, 20.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("dial_switch", 4.0, 4.0, 2.0, 6, 5, BT, P["ic"], 0.1)',
                            'kit.box("j1_terminal", 6.0, 3.0, 3.0, -6, 5, BT, P["tin"], 0.05)',
                            'kit.pin_anchor("J1", -6, 5, BT + 3.0)',
                            'kit.part_anchor("divider", 0, 0, BT + 1.0)']),
    code_title="Read the divider output on A0", libraries=[],
    wiring=ANALOG_WIRING,
    sketch_name="read_divider_a0",
    sketch="""
// Read the Grove voltage divider output on A0 and print the A0 voltage and the raw count.
// The wiki: the gain is set by the dial switch (gain 3 or 10), and the input goes on J1.
// This sketch prints the A0 voltage only. Multiply by the gain's scale factor once you have confirmed it in the wiki's demo.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0. The external voltage goes to J1 (not to the Uno).

const int DIV_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(DIV_PIN);
  float a0_volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  A0 volts ");
  Serial.println(a0_volts, 3);
  delay(500);
}
""")


# ---------------------------------------------------------------- 2. Grove thumb joystick (two 10 kohm pots)
module_entry(
    "seeed-grove-thumb-joystick", name="Grove thumb joystick", category="basic",
    summary="A two-axis thumb joystick made of two 10 kohm potentiometers. Each axis gives an analog voltage that follows the stick.",
    interfaces=["Analog"],
    specs=[["Working voltage", "4.75 V to 5.25 V, 5.0 V typical (wiki item table)"],
           ["X axis output (ADC counts, min / typ / max)", "206 / 516 / 798 (wiki item table)"],
           ["Y axis output (ADC counts, min / typ / max)", "203 / 507 / 797 (wiki item table)"],
           ["Element", "two 10 kohm potentiometers (wiki)"],
           ["Output", "analog, 0 to 1023 (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 4.75 V to 5.25 V (wiki item table).", accepts=[4.75, 5.25]),
          P_("A1", "A1", "analog", "Analog output on the white lead (wiki: 'A1 White'). The wiki does not say which axis this lead carries."),
          P_("A0", "A0", "analog", "Analog output on the yellow lead (wiki: 'A0 Yellow'). The wiki does not say which axis this lead carries.")],
    parts_=[part("pot_x", "10 kohm potentiometer (axis 1)", "One of the two 10 kohm pots that the stick turns."),
            part("pot_y", "10 kohm potentiometer (axis 2)", "The second 10 kohm pot, for the other axis.")],
    gotchas=["The wiki's table wires the white lead to A1 and the yellow lead to A0 but does not say which one is X. Find out by moving the stick and watching the readings.",
             "The wiki's typical centre values are 516 (X) and 507 (Y) counts. Measure your own centre rather than assuming 512.",
             "The wiki gives 4.75 V to 5.25 V as the working range. Use the Uno's 5 V pin, not 3.3 V, for this module."],
    notes="The wiki gives no board size, so the 30 x 30 mm outline is approximate. The two pots are drawn as simple boxes placed by eye. The Grove socket order follows the wiki's colour map (5V red, GND black, A1 white, A0 yellow).",
    sources=[src("Grove-Thumb_Joystick", "two 10 kohm potentiometers, working voltage 4.75-5.25 V (5.0 V typical), X and Y ADC output min/typ/max table, wiring table 5V red, GND black, A1 white, A0 yellow")],
    build=grove_build("Seeed Grove thumb joystick.", 30.0, 30.0, "black", ["GND", "VCC", "A1", "A0"],
                      body=['kit.cyl("stick_base", 9.0, 5.0, 0, 0, BT, P["ic"], 32)',
                            'kit.cyl("stick", 2.5, 14.0, 0, 0, BT + 5.0, P["plastic"], 24)',
                            'kit.part_anchor("pot_x", 0, 0, BT + 3.0)',
                            'kit.part_anchor("pot_y", 0, 0, BT + 8.0)']),
    code_title="Read both joystick axes on A0 and A1", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("A1", "A1"), UNO_W("A0", "A0")],
    sketch_name="read_joystick",
    sketch="""
// Read the Grove thumb joystick on A0 and A1 and print both raw readings.
// The wiki does not say which lead is X and which is Y, so check the output while moving the stick.
// Wiring: VCC -> 5V, GND -> GND, A1 (white lead) -> A1, A0 (yellow lead) -> A0.

const int PIN_A = A0;
const int PIN_B = A1;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int a = analogRead(PIN_A);
  int b = analogRead(PIN_B);
  Serial.print("A0 ");
  Serial.print(a);
  Serial.print("  A1 ");
  Serial.println(b);
  delay(100);
}
""")


# ---------------------------------------------------------------- 3. Grove RTC (DS1307, I2C, CR1225 battery)
module_entry(
    "seeed-grove-ds1307-rtc", name="Grove RTC (DS1307)", category="module",
    summary="A real-time clock on a Grove board. It keeps the time and date over I2C while the board is off, with a CR1225 backup battery.",
    interfaces=["I2C"],
    specs=[["RTC chip", "DS1307 (wiki title and text)"],
           ["Supply voltage (VCC)", "3.3 V to 5.5 V (wiki)"],
           ["Backup battery", "CR1225 lithium cell, 2.0 V to 3.5 V (wiki)"],
           ["Logic high input", "2.2 V to VCC + 0.3 V (wiki)"],
           ["Interface", "I2C (wiki)"],
           ["Board size", "20 x 40 mm (wiki PCB size 2.0 cm x 4.0 cm)"]],
    pins=i2c_pins(3.3, 5.5, "Supply, 3.3 V to 5.5 V (wiki)."),
    parts_=[part("ds1307", "DS1307 RTC chip", "DS1307 real-time clock with an I2C interface (wiki). Keeps time while it has a battery."),
            part("cell", "CR1225 backup cell", "A lithium coin cell (CR1225, per the wiki) that keeps the clock running when VCC is off.")],
    gotchas=["The wiki gives the battery as CR1225, 2.0 V to 3.5 V. Use that cell type, or the clock may stop.",
             "The wiki's IO list is SCL, SDA, VCC, GND. Its colour map is not given, so the socket order here uses the standard Grove I2C layout (white SDA, yellow SCL). Check the wiring diagram if your board differs.",
             "The wiki's example uses its DS1307.h library. This sketch only scans the bus."],
    notes="Board size from the wiki (20 x 40 mm). The battery holder is drawn as a simple cylinder. The socket order is the standard Grove I2C layout (the wiki gives the four lines but not the colour map).",
    sources=[src("Grove-RTC", "DS1307 chip, IO structure SCL/SDA/VCC/GND, VCC 3.3-5.5 V, CR1225 battery 2.0-3.5 V, logic high 2.2 V to VCC+0.3 V, PCB 2.0 x 4.0 cm")],
    build=grove_build("Seeed Grove RTC (DS1307).", 20.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ds1307_chip", 4.0, 4.0, 1.0, 0, 6, BT, P["ic"], 0.1)',
                            'kit.cyl("cr1225", 6.25, 3.0, 0, -6, BT, P["tin"], 32)',
                            'kit.part_anchor("ds1307", 0, 6, BT + 1.0)',
                            'kit.part_anchor("cell", 0, -6, BT + 3.0)']),
    code_title="Scan the DS1307 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_ds1307",
    sketch=scan_sketch("Grove RTC (DS1307)", None,
                       "The wiki's text gives no 7-bit address. This sketch lists whatever it finds on the bus."))


# ---------------------------------------------------------------- 4. Grove FSR402 round force sensor
module_entry(
    "seeed-grove-fsr402", name="Grove round force sensor (FSR402)", category="sensor",
    summary="A force-sensing resistor that changes its resistance as you press it. The voltage it gives rises with the force, for about 0.2 N to 20 N.",
    interfaces=["Analog"],
    specs=[["Working voltage", "3.3 V / 5 V (wiki item table)"],
           ["Force sensitivity range", "0.2 N to 20 N (wiki item table)"],
           ["Analog output", "0 to 650 (wiki item table, ADC counts)"],
           ["Non-actuated resistance", "more than 10 Mohm (wiki item table)"],
           ["Minimum resistance", "1 kohm (wiki item table)"],
           ["Device rise time", "less than 3 us (wiki item table)"],
           ["Size", "75 x 20 x 11 mm (wiki item table)"]],
    pins=analog_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki item table).",
                     "Analog output on the yellow lead, read on A0 (wiki pin map: 'A0 Yellow'). The output rises with force (wiki: 0 to 650 counts)."),
    parts_=[part("fsr", "Force-sensing resistor", "A polymer force-sensing resistor whose resistance drops as force is applied.")],
    gotchas=["The output is 0 to 650 counts (wiki). Calibrate with known weights: the wiki gives no curve, so the counts-to-newton mapping is yours to measure.",
             "The wiki's pin map lists the white lead as 'Not Connected': do not wire it.",
             "The package is 75 x 20 x 11 mm (wiki item table). The wiki gives no drawing of the sensing area, so check the layout on your module before you mount it."],
    notes="Outline is the wiki's size (75 x 20 x 11 mm). The sensing pad is drawn as a flat box on the board; the Grove socket follows the wiki's colour map (5V red, GND black, NC white, A0 yellow).",
    sources=[src("Grove-Round_Force_Sensor_FSR402", "working voltage 3.3/5 V, force range 0.2-20 N, analog output 0-650, non-actuated resistance >10 Mohm, minimum resistance 1 kohm, rise time <3 us, 75x20x11 mm, pin map 5V red GND black NC white A0 yellow")],
    build=grove_build("Seeed Grove round force sensor (FSR402).", 75.0, 20.0, "black", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("fsr_pad", 40.0, 16.0, 1.0, 14, 0, BT, P["ic"], 0.2)',
                            'kit.part_anchor("fsr", 14, 0, BT + 1.0)']),
    code_title="Read the force sensor on A0", libraries=[],
    wiring=ANALOG_WIRING,
    sketch_name="read_fsr_a0",
    sketch="""
// Read the Grove round force sensor (FSR402) on A0 and print the raw count and the voltage.
// The wiki: the analog output is 0 to 650 counts. Calibrate with known weights to convert to newtons.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int FSR_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(FSR_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(100);
}
""")


# ---------------------------------------------------------------- 5. Grove TDS sensor (total dissolved solids)
module_entry(
    "seeed-grove-tds-sensor", name="Grove TDS sensor", category="sensor",
    summary="A total dissolved solids probe on a Grove board. It gives an analog voltage that rises with the salt and mineral content of the water.",
    interfaces=["Analog"],
    specs=[["Input voltage", "3.3 V / 5 V (wiki item table)"],
           ["Output voltage", "0 to 2.3 V (wiki item table)"],
           ["Working current", "3 to 6 mA (wiki item table)"],
           ["TDS measurement range", "0 to 1000 ppm (wiki item table)"],
           ["Interface", "analog (wiki item table)"],
           ["Connection", "Grove 4-pin and XHB 2.54 mm 2-pin (wiki item table)"],
           ["Cable length", "60 cm (wiki item table)"]],
    pins=analog_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki item table).",
                     "Analog output, 0 to 2.3 V, read on A0 (wiki: 'Plug Grove - TDS Sensor to A0 port'). Rises with dissolved solids."),
    parts_=[part("probe", "TDS probe", "A two-electrode conductivity probe. The wiki's table lists it as a 60 cm cable.")],
    gotchas=["The output runs 0 to 2.3 V for 0 to 1000 ppm (wiki item table). Calibrate with a known solution: the wiki gives no conversion formula in this table.",
             "The wiki gives a 0 to 1000 ppm range but no accuracy figure. Treat the reading as an estimate until you calibrate it.",
             "The wiki's item table gives the output range but not the reference voltage, so check the output with a multimeter before you trust the Uno's reading."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. The probe lead is drawn as a short cable. The Grove socket follows the wiki's colour map (5V red, GND black, NC white, A0 yellow).",
    sources=[src("Grove-TDS-Sensor", "input 3.3/5 V, output 0-2.3 V, working current 3-6 mA, 0-1000 ppm, analog interface, Grove 4-pin and XHB 2.54 mm 2P, 60 cm cable, plug to A0 port")],
    build=grove_build("Seeed Grove TDS sensor.", 20.0, 40.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("tds_board", 16.0, 12.0, 1.2, 0, 6, BT, P["ic"], 0.1)',
                            'kit.box("probe_1", 1.0, 10.0, 2.0, -5, -8, BT, P["steel"], 0.05)',
                            'kit.box("probe_2", 1.0, 10.0, 2.0, 5, -8, BT, P["steel"], 0.05)',
                            'kit.part_anchor("probe", 0, -8, BT + 2.0)']),
    code_title="Read the TDS sensor on A0", libraries=[],
    wiring=ANALOG_WIRING,
    sketch_name="read_tds_a0",
    sketch="""
// Read the Grove TDS sensor on A0 and print the averaged volts. The wiki: 0 to 2.3 V for 0 to 1000 ppm.
// Calibrate with a known solution: this sketch does not convert volts to ppm.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int TDS_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 20; i++) {
    sum += analogRead(TDS_PIN);
    delay(10);
  }
  float volts = (sum / 20.0) * 5.0 / 1023.0;
  Serial.print("average volts ");
  Serial.println(volts, 3);
  delay(500);
}
""")


# ---------------------------------------------------------------- 6. Grove turbidity sensor
module_entry(
    "seeed-grove-turbidity-sensor", name="Grove turbidity sensor", category="sensor",
    summary="A water clarity sensor on a Grove board. Its analog output falls as the water gets cloudier, and a knob sets a digital threshold.",
    interfaces=["Analog", "Digital"],
    specs=[["Operating voltage", "3.3 V / 5 V DC (wiki table)"],
           ["Output interface", "analog and digital (wiki table)"],
           ["Connector", "1 Grove and 1 power interface (wiki table)"],
           ["Size", "20 x 40 mm (wiki table)"],
           ["Analog output", "falls as turbidity rises (wiki text)"],
           ["Digital output", "threshold set by the on-board knob (wiki text)"]],
    pins=analog_pins(3.3, 5.0, "Supply, 3.3 V or 5 V DC (wiki table).",
                     "Analog output on the yellow lead, read on A0 (wiki: 'A is the analog output... decreases with the increase of liquid turbidity'). The same yellow lead is the digital output on D2."),
    parts_=[part("optics", "Turbidity optics", "An optical probe with a light path through the water. The output depends on how much light the water blocks.")],
    gotchas=["The analog output goes down as the water gets cloudier (wiki). Calibrate against clear and cloudy samples: the wiki gives no curve.",
             "The digital output uses the same yellow lead, but it is read on D2 instead of A0 (wiki). Do not wire both to the same pin.",
             "The wiki says the threshold of the digital output is set by an on-board knob. Set it before you use the digital reading."],
    notes="Outline is the wiki's size (20 x 40 mm). The probe window is drawn as a box at one end. The Grove socket follows the wiki's colour map (5V red, GND black, NC white, A0 or D2 yellow).",
    sources=[src("Grove-Turbidity-Sensor-Meter-for-Arduino-V1.0", "operating voltage 3.3/5 V DC, analog and digital output, 1 Grove and 1 power connector, 20x40 mm, wiring table 5V red, GND black, NC white, A0 yellow (D2 for digital)")],
    build=grove_build("Seeed Grove turbidity sensor.", 20.0, 40.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("optics_window", 10.0, 6.0, 4.0, 0, 8, BT, P["plastic"], 0.3)',
                            'kit.box("potentiometer_knob", 3.0, 3.0, 2.0, 5, 0, BT, P["gold"], 0.1)',
                            'kit.part_anchor("optics", 0, 8, BT + 4.0)']),
    code_title="Read turbidity on A0 and digital on D2", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")],
    sketch_name="read_turbidity_a0",
    sketch="""
// Read the Grove turbidity sensor analog output on A0 and print the volts.
// The wiki: the analog output goes down as the water gets cloudier. Calibrate with clear and cloudy water.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0. (The same yellow lead gives the digital output on D2, which this sketch does not use.)

const int TURB_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(TURB_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(500);
}
""")


# ---------------------------------------------------------------- 7. Grove GSR sensor (skin resistance)
module_entry(
    "seeed-grove-gsr-sensor", name="Grove GSR sensor", category="sensor",
    summary="A galvanic skin response sensor on a Grove board. Two nickel finger contacts measure skin resistance, read as an analog value on A0.",
    interfaces=["Analog"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Sensitivity", "adjustable with a potentiometer (wiki specification table)"],
           ["Input signal", "resistance, not conductivity (wiki specification table)"],
           ["Output signal", "voltage, analog reading (wiki specification table)"],
           ["Finger contact material", "nickel (wiki specification table)"],
           ["Output scale", "0 to 1023 ADC counts (wiki FAQ)"]],
    pins=analog_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki specification table).",
                     "Analog output on the yellow lead, read on A0 (wiki: 'Connect the Grove-GSR to A0 on Base Shield'). The output is read as 0 to 1023 counts (wiki FAQ)."),
    parts_=[part("contacts", "Nickel finger contacts", "Two metal electrodes the user holds. The circuit reads the resistance between them.")],
    gotchas=["The wiki says the input is resistance, not conductivity. A high reading means high skin resistance, which is the opposite of conductance.",
             "Sensitivity is set by the on-board potentiometer (wiki). Set it once, and keep the same setting between sessions.",
             "The wiki gives no current or dimension figures. Treat the readings as relative values only."],
    notes="The wiki gives no dimensions, so the 40 x 20 mm outline is approximate. The two finger contacts are drawn as pads at the board edge. The Grove socket follows the wiki's colour map (5V red, GND black, NC white, A0 yellow).",
    sources=[src("Grove-GSR_Sensor", "operating voltage 3.3/5 V, sensitivity adjustable by potentiometer, input is resistance not conductivity, voltage output, nickel contacts, 0-1023 output scale, wiring table 5V red GND black NC white A0 yellow")],
    build=grove_build("Seeed Grove GSR sensor.", 40.0, 20.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("contact_left", 6.0, 8.0, 1.0, -10, 4, BT, P["tin"], 0.1)',
                            'kit.box("contact_right", 6.0, 8.0, 1.0, 10, 4, BT, P["tin"], 0.1)',
                            'kit.box("pot_knob", 3.0, 3.0, 2.0, 0, 4, BT, P["gold"], 0.1)',
                            'kit.part_anchor("contacts", 0, 4, BT + 1.0)']),
    code_title="Read the GSR sensor on A0", libraries=[],
    wiring=ANALOG_WIRING,
    sketch_name="read_gsr_a0",
    sketch="""
// Read the Grove GSR sensor on A0 and print the raw count (0 to 1023).
// The wiki: the input is skin resistance, not conductivity. Set the sensitivity with the on-board potentiometer.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int GSR_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(GSR_PIN);
  Serial.print("GSR raw ");
  Serial.println(raw);
  delay(200);
}
""")


# ---------------------------------------------------------------- 8. Grove sunlight sensor (SI1151, I2C)
module_entry(
    "seeed-grove-sunlight-si1151", name="Grove sunlight sensor (SI1151)", category="sensor",
    summary="A visible and infrared light sensor on a Grove board. It reports ambient light over I2C at the default address 0x60.",
    interfaces=["I2C"],
    specs=[["Chip", "SI1151 (wiki version note: 'replace Si1145 with Si1151-AB00-GMR' in v2.0)"],
           ["Operating voltage", "3.0 V to 5.5 V (wiki specification table)"],
           ["Working current", "3.5 mA (wiki specification table)"],
           ["Wavelength range", "280 nm to 950 nm (wiki specification table)"],
           ["Default I2C address", "0x60 (wiki specification table)"],
           ["Operating temperature", "-45 °C to 85 °C (wiki specification table)"]],
    pins=i2c_pins(3.0, 5.5, "Supply, 3.0 V to 5.5 V (wiki specification table)."),
    parts_=[part("si1151", "SI1151 light sensor chip", "SI1151 ambient light sensor with an I2C interface (wiki: 280 nm to 950 nm).")],
    gotchas=["The wiki names the four Grove lines (VCC, GND, SDA, SCL) but gives no colour map. This model uses the standard Grove I2C layout (white SDA, yellow SCL): check the scan.",
             "Default address is 0x60 (wiki). The v2.0 board uses the SI1151 chip (wiki), so older Si1145-based boards are a different chip.",
             "The sensor reads raw light counts. The wiki gives no lux conversion, so do not treat the count as lux."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The socket order is the standard Grove I2C layout because the wiki gives no colour map.",
    sources=[src("Grove-Sunlight_Sensor", "operating voltage 3.0-5.5 V, working current 3.5 mA, 280-950 nm, default I2C address 0x60, v2.0 SI1151 chip, Grove 4-pin with VCC GND SDA SCL")],
    build=grove_build("Seeed Grove sunlight sensor (SI1151).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("si1151_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.box("lens_window", 4.0, 4.0, 1.0, 0, 4, BT + 1.0, P["plastic"], 0.3)',
                            'kit.part_anchor("si1151", 0, 4, BT + 2.0)']),
    code_title="Scan the SI1151 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_si1151",
    sketch=scan_sketch("Grove sunlight sensor (SI1151)", "0x60",
                       "The wiki gives the default I2C address 0x60."))


# ---------------------------------------------------------------- 9. Grove EMG detector
module_entry(
    "seeed-grove-emg-detector", name="Grove EMG detector", category="sensor",
    summary="An analog muscle-signal (EMG) module on a Grove board. It reads the small voltage from muscle activity through electrode leads.",
    interfaces=["Analog"],
    specs=[["Power supply voltage", "3.3 V to 5 V (wiki features)"],
           ["Standby output voltage", "1.5 V (wiki features)"],
           ["Maximum output voltage", "3.3 V (wiki features)"],
           ["Cable leads", "1000 mm (wiki features)"],
           ["Demo connection", "Grove EMG Sensor to A0 (wiki demonstration)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (electrode lead on the wiki's cable)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V to 5 V (wiki features).", accepts=[3.3, 5.0]),
          P_("SIG", "SIG", "analog", "Analog output, 1.5 V in standby and at most 3.3 V (wiki features). The wiki's demo connects this to A0.")],
    parts_=[part("amp", "EMG amplifier", "An analog amplifier that turns the small muscle voltage into a 0 to 3.3 V signal.")],
    gotchas=["The output sits at 1.5 V when the muscle is still (wiki standby level). Centre your readings on that level, not on zero.",
             "The wiki gives a 3.3 V maximum output (wiki features), so the output stays inside the Uno's 5 V ADC range.",
             "The wiki says two lead colour variants exist with identical functions. Check the lead colour on your module before you wire it."],
    notes="The wiki gives no board size or colour map, so the 40 x 20 mm outline is approximate and the Grove socket uses the standard order. Electrode leads are not modelled as pins.",
    sources=[src("Grove-EMG_Detector", "power supply 3.3-5 V, standby output 1.5 V, maximum output 3.3 V, 1000 mm cable leads, demonstration connects EMG to A0")],
    build=grove_build("Seeed Grove EMG detector.", 40.0, 20.0, "black", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("emg_amp", 10.0, 8.0, 1.2, 0, 3, BT, P["ic"], 0.1)',
                            'kit.part_anchor("amp", 0, 3, BT + 1.0)']),
    code_title="Read the EMG output on A0", libraries=[],
    wiring=ANALOG_WIRING,
    sketch_name="read_emg_a0",
    sketch="""
// Read the Grove EMG detector on A0 and print the raw count and the volts.
// The wiki: the standby output is about 1.5 V and the maximum is 3.3 V. Centre your readings on the standby level.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (the wiki's demo uses A0). Keep the 3.3 V maximum in mind.

const int EMG_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(EMG_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(20);
}
""")


# ---------------------------------------------------------------- 10. Grove LED button (switch plus LED)
module_entry(
    "seeed-grove-led-button", name="Grove LED button", category="basic",
    summary="A push button with an LED in its cap on one Grove board. The button goes to SIG2 and the LED is driven from SIG1.",
    interfaces=["Digital"],
    specs=[["Working voltage", "3.3 V / 5 V (wiki specification table)"],
           ["LED rated current", "50 mA (wiki specification table)"],
           ["Size", "40 x 20 x 13 mm (wiki specification table)"],
           ["Variants", "red, blue and yellow LED buttons (wiki product names)"],
           ["Wiring", "5V red, GND black, SIG2 white (button), SIG1 yellow (LED) (wiki wiring table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki specification table).", accepts=[3.3, 5.0]),
          P_("SIG2", "SIG2", "sig_out", "Button output on the white lead (wiki: 'SIG2 connect to the button pin'). Reads HIGH or LOW with the button state.", drives_v="vcc"),
          P_("SIG1", "SIG1", "sig_in", "LED control input on the yellow lead (wiki: 'SIG1 the LED control signal'). Driving it lights the LED.")],
    parts_=[part("button", "Momentary push button", "A momentary switch under the cap. The wiki gives no force rating for this module."),
            part("led", "LED in the cap", "A single LED in the button cap, rated for 50 mA (wiki).")],
    gotchas=["The LED is rated for 50 mA (wiki specification table). Drive it from SIG1 only as the wiki's demo does; do not wire it straight to a supply.",
             "The button is on SIG2 (white lead), and the LED is on SIG1 (yellow lead) (wiki). The two signals are separate, so do not swap them.",
             "The wiki gives 3.3 V / 5 V as the operating voltage. Use the Uno's 5 V pin, as the wiki's table does."],
    notes="Outline is the wiki's size (40 x 20 x 13 mm). The cap and the button body are simplified boxes. The socket order follows the wiki's colour map (5V red, GND black, SIG2 white, SIG1 yellow).",
    sources=[src("Grove-LED_Button", "working voltage 3.3/5 V, LED rated current 50 mA, 40x20x13 mm, wiring 5V red, GND black, SIG2 white (button), SIG1 yellow (LED control)")],
    build=grove_build("Seeed Grove LED button.", 40.0, 20.0, "green", ["GND", "VCC", "SIG2", "SIG1"],
                      body=['kit.cyl("button_cap", 8.0, 6.0, 0, 4, BT, P["red"], 32)',
                            'kit.part_anchor("led", 0, 4, BT + 6.0)',
                            'kit.part_anchor("button", 0, 4, BT + 2.0)']),
    code_title="Light the LED while the button is pressed", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG2", "D2"), UNO_W("SIG1", "D3")],
    sketch_name="led_follows_button",
    sketch="""
// Light the LED in the Grove LED button while the button is pressed.
// The wiki: SIG2 (white) reads the button, and SIG1 (yellow) drives the LED.
// Wiring: VCC -> 5V, GND -> GND, SIG2 -> D2 (button in), SIG1 -> D3 (LED out).

const int BUTTON_PIN = 2;
const int LED_PIN = 3;

void setup() {
  pinMode(BUTTON_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int pressed = digitalRead(BUTTON_PIN);
  digitalWrite(LED_PIN, pressed == HIGH ? HIGH : LOW);
  Serial.println(pressed == HIGH ? "pressed" : "released");
  delay(50);
}
""")
