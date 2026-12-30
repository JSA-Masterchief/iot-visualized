"""Batch (transistors 3): SMD MOSFETs in SOT-23 (IRLML2502, IRLML6402, AO3401A, 2N7002E), TO-220 MOSFETs (IRF4905, FQP47P06),
optocouplers in DIP-6 (4N25, 4N28, MOC3023) and a TO-220AB triac (BTA08).
Pin orders are read from the datasheet's pin drawings or pin tables (rendered and checked). Model notes say which geometry is exact and which is approximate."""
from common import S, pin, part, emit, UNO

IFX = "https://www.infineon.com/dgdl/"
AOS = "http://www.aosmd.com/res/data_sheets/"
ONS2 = "https://www.onsemi.com/download/data-sheet/pdf/"
ONS = "https://www.onsemi.com/pdf/datasheet/"
TO220_NOTE = "Outline and lead spacing follow KiCad's TO-220-3 footprint; pin order follows the datasheet named in sources. Tab height and marking are approximate."
SOT23_NOTE = "Body and lead layout is a simplified SOT-23 (3 leads: two on one side, one on the other), not a KiCad footprint. Pin order follows the datasheet named in sources; the body size is approximate."
DIP6_NOTE = "Package geometry: KiCad Package_DIP DIP-6_W7.62mm (2.54 mm pitch, rows 7.62 mm apart). Pins 1 to 3 on the left (top to bottom), 4 to 6 on the right (bottom to top), as in the datasheet's pin numbering. Body size approximate."
MOS_NOTE = """
// This MOSFET is NOT wired to the Uno here.
// Connect the gate to the Uno only through a resistor, and use a suitable load and supply.

void setup() {
  Serial.begin(9600);
  Serial.println("Gate drive example: see the part's gotchas.");
}

void loop() {
  delay(5000);
}
"""


def W(pin_id, board_pin, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if via:
        d["via"] = via
    return d


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    if "fam.dip(" in build and not any(p["id"] == "notch" for p in parts):   # auto-notch: fam.dip anchors C__notch
        parts = list(parts) + [part("notch", "Pin 1 mark", "The dot or notch on the body marks pin 1; count the other pins from it.")]
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=list(wiring or []))
    emit(cid, build, data, sketch_name, sketch)


def to220_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
    import kit, fam
    kit.start()
    fam.to220({pins!r}, {label!r})
    kit.export()
    '''


def sot23_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. Simplified SOT-23: pins 1 and 2 on the -Y side (left, right), pin 3 on the +Y side (centre).
    Body 2.9 x 1.3 x 1.0 mm; lead pitch 1.9 mm between pins 1 and 2 and to pin 3 offset by 0.95 mm, approximate."""
    import kit
    kit.start()
    P = kit.palette()
    kit.box("body", 2.9, 1.3, 1.0, 0, 0, 0.1, P["ic"], 0.1)
    kit.text({label!r}, 0.45, 0, 0, 1.12, P["silk"], 0)
    kit.part_anchor("die", 0, 0, 1.9)
    xs = [(-0.95, -1.5), (0.95, -1.5), (0.0, 1.5)]
    for i, (x, y) in enumerate(xs):
        kit.box("lead", 0.45, 0.9, 0.12, x, y, 0.0, P["tin"])
        kit.pin_anchor({pins!r}[i], x, y * 1.6, 0.4)
    kit.export()
    '''


def dip6_build(doc, pins, label):
    return f'''
    """{doc} {DIP6_NOTE}"""
    import kit, fam
    kit.start()
    fam.dip({pins!r}, {label!r}, "", wide=False)
    kit.export()
    '''


GATE_SKETCH = """
// Pulse the gate from pin D7: on for one second, off for one second.
// Wiring: gate through a series resistor to D7; source to GND; drain to the low side of the load.

const int GATE_PIN = 7;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
}

void loop() {
  digitalWrite(GATE_PIN, HIGH);
  delay(1000);
  digitalWrite(GATE_PIN, LOW);
  delay(1000);
}
"""

# ------------------------------------------------------------------ IRLML2502 (N-MOSFET, SOT-23 / Micro3)
mk("irlml2502", "IRLML2502 N-channel MOSFET (SOT-23)", "basic",
   "A 20 V, 4.2 A logic-level N-channel MOSFET in a SOT-23 (Micro3) package. Low on-resistance for battery and load switching.",
   sot23_build("Infineon / International Rectifier IRLML2502PbF HEXFET, Micro3 (SOT-23).", ["G", "S", "D"], "2502"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated gate. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The N-channel HEXFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "N-channel HEXFET, SOT-23 (Micro3)"], ["Drain-source voltage (VDSS)", "20 V (datasheet, absolute maximum ratings)"],
    ["Continuous drain current at TA = 25 C, VGS = 4.5 V", "4.2 A (datasheet, absolute maximum ratings)"],
    ["Gate-source voltage", "+/-12 V (datasheet, absolute maximum ratings)"],
    ["RDS(on)", "0.045 Ohm (datasheet, front page)"], ["Package", "SOT-23 (Micro3)"]],
   ["Pin order is G-S-D (1, 2, 3), as printed in the datasheet's pin drawing. This is not the drain-first order of the BSS138.",
    "The gate is rated for +/-12 V: never drive it above 12 V.",
    "The datasheet's 4.2 A is at 25 C on the specified board; the 70 C figure is lower (3.4 A)."],
   [S("Infineon IRLML2502PbF datasheet (PDF)", IFX + "irlml2502pbf.pdf", "pin drawing (1 G, 2 S, 3 D), VDSS 20 V, ID 4.2 A at TA 25 C, VGS +/-12 V, RDS(on) 0.045 Ohm")],
   SOT23_NOTE, "Switch a small load", "switch_irlml2502", GATE_SKETCH,
   wiring=[W("G", "D7", via="100 Ohm"), W("S", "GND_1")])

# ------------------------------------------------------------------ IRLML6402 (P-MOSFET, SOT-23 / Micro3)
mk("irlml6402", "IRLML6402 P-channel MOSFET (SOT-23)", "basic",
   "A -20 V, -3.7 A P-channel MOSFET in a SOT-23 (Micro3) package. Used as a high-side switch: its source goes to the supply.",
   sot23_build("Infineon / International Rectifier IRLML6402PbF HEXFET, P-channel, Micro3 (SOT-23).", ["G", "S", "D"], "6402"),
   [pin("G", "Gate", "lead", "Pin 1. Pull it toward ground through a resistor to turn the high-side switch on.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The P-channel HEXFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "P-channel HEXFET, SOT-23 (Micro3)"], ["Drain-source voltage (VDSS)", "-20 V (datasheet, absolute maximum ratings)"],
    ["Continuous drain current at TA = 25 C, VGS = -4.5 V", "-3.7 A (datasheet, absolute maximum ratings)"],
    ["Gate-source voltage", "+/-12 V (datasheet, absolute maximum ratings)"],
    ["RDS(on)", "0.065 Ohm (datasheet, front page)"], ["Package", "SOT-23 (Micro3)"]],
   ["Pin order is G-S-D (1, 2, 3), from the datasheet drawing. The source is the pin to the supply.",
    "A P-channel switches high: the gate must be pulled below the source (about the supply voltage) to turn it on.",
    "The gate is rated for +/-12 V: do not apply the full supply voltage to the gate."],
   [S("Infineon IRLML6402PbF datasheet (PDF)", IFX + "irlml6402pbf.pdf", "pin drawing (1 G, 2 S, 3 D), VDSS -20 V, ID -3.7 A at TA 25 C, RDS(on) 0.065 Ohm")],
   SOT23_NOTE, "High-side switch", "highside_irlml6402", """
// High-side switch: source to the supply, drain to the load.
// Pin D7 LOW pulls the gate low and turns the P-channel on; HIGH turns it off.
// Wiring: gate through a 100 Ohm resistor to D7. With a 5 V supply and a 5 V Uno, this part
// switches fully on only if the gate is pulled below the source by enough; check the datasheet's RDS(on) table.

const int GATE_PIN = 7;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
  digitalWrite(GATE_PIN, HIGH);
}

void loop() {
  digitalWrite(GATE_PIN, LOW);
  delay(1000);
  digitalWrite(GATE_PIN, HIGH);
  delay(1000);
}
""", wiring=[W("G", "D7", via="100 Ohm")])

# ------------------------------------------------------------------ AO3401A (P-MOSFET, SOT-23, G-S-D)
mk("ao3401a", "AO3401A P-channel MOSFET (SOT-23)", "basic",
   "A -30 V, -4 A P-channel MOSFET in a SOT-23 package from Alpha and Omega Semiconductor, for load switches and general use with gate drive as low as 2.5 V.",
   sot23_build("Alpha and Omega AO3401A 30 V P-channel MOSFET, SOT-23 (AO3401A datasheet, Rev 3.1).", ["G", "S", "D"], "3401A"),
   [pin("G", "Gate", "lead", "Pin 1. Pull it toward ground through a resistor to turn the high-side switch on.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The P-channel trench MOSFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "P-channel MOSFET, SOT-23"], ["Drain-source voltage (VDS)", "-30 V (datasheet, absolute maximum ratings)"],
    ["Continuous drain current at TA = 25 C", "-4 A (datasheet, absolute maximum ratings)"],
    ["Gate-source voltage", "+/-12 V (datasheet, absolute maximum ratings)"],
    ["RDS(on) at VGS = -10 V", "less than 50 mOhm; less than 85 mOhm at VGS = -2.5 V (datasheet, product summary)"], ["Package", "SOT-23"]],
   ["Pin order is G, S, D on the SOT-23 layout drawn in the datasheet (gate at the lower left). Its partner AO3400A is an N-channel with the same layout.",
    "A P-channel switches high: pull the gate toward ground to turn it on.",
    "The gate is rated for +/-12 V: never drive it above 12 V."],
   [S("AO3401A datasheet (PDF, Alpha and Omega, Rev 3.1)", AOS + "AO3401A.pdf", "package drawing (gate lower left, source lower right, drain top), VDS -30 V, ID -4 A, VGS +/-12 V, RDS(on) < 50 mOhm at -10 V")],
   SOT23_NOTE, "High-side switch", "highside_ao3401a", """
// High-side switch: source to the supply, drain to the load.
// Pin D7 LOW pulls the gate low and turns the P-channel on; HIGH turns it off.
// Wiring: gate through a 100 Ohm resistor to D7.

const int GATE_PIN = 7;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
  digitalWrite(GATE_PIN, HIGH);
}

void loop() {
  digitalWrite(GATE_PIN, LOW);
  delay(1000);
  digitalWrite(GATE_PIN, HIGH);
  delay(1000);
}
""", wiring=[W("G", "D7", via="100 Ohm")])

# ------------------------------------------------------------------ 2N7002E (N-MOSFET, SOT-23)
mk("2n7002e", "2N7002E N-channel MOSFET (SOT-23)", "basic",
   "A 60 V, 300 mA N-channel MOSFET in a SOT-23 package from Diodes Incorporated. A small switch for logic-level signals and low-current loads.",
   sot23_build("Diodes Inc. 2N7002E N-channel enhancement MOSFET, SOT23 (DS30376 Rev 17).", ["G", "S", "D"], "7002E"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated gate. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The N-channel MOSFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "N-channel enhancement MOSFET, SOT23"], ["Drain-source voltage (BVDSS)", "60 V (datasheet, product summary)"],
    ["RDS(on) at VGS = 10 V", "3 Ohm max (datasheet, product summary)"],
    ["Drain current at TA = 25 C", "300 mA (datasheet, product summary)"], ["Package", "SOT23"]],
   ["Pin order is G, S, D: the datasheet's 'Pinout Configuration' drawing has the drain at the top, the gate at the lower left, the source at the lower right.",
    "At 300 mA and 3 Ohm RDS(on) it is for small loads and logic-level switching, not motors or lamps.",
    "Do not confuse it with the 2N7002 in other packages: the E suffix is the Diodes part shown here."],
   [S("Diodes Inc. 2N7002E datasheet (PDF, DS30376 Rev 17)", "https://www.diodes.com/assets/Datasheets/ds30376.pdf", "pinout drawing (D top, G lower left, S lower right), BVDSS 60 V, RDS(on) 3 Ohm at 10 V, ID 300 mA")],
   SOT23_NOTE, "Switch a small load", "switch_2n7002e", GATE_SKETCH,
   wiring=[W("G", "D7", via="220 Ohm"), W("S", "GND_1")])

# ------------------------------------------------------------------ IRF4905 (P-MOSFET, TO-220AB, G-D-S)
mk("irf4905", "IRF4905 P-channel power MOSFET", "basic",
   "A -55 V, -74 A P-channel power MOSFET in a TO-220 case. Used as a high-side switch for high-current loads.",
   to220_build("Infineon IRF4905PbF P-channel HEXFET, TO-220AB (rev 2.2).", ["G", "D", "S"], "IRF4905"),
   [pin("G", "Gate", "lead", "Pin 1. Pull it toward ground through a resistor to turn the high-side switch on.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "Pin 2, and also the metal tab (the drain is the tab). The load's high side goes here.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "Pin 3. To the positive supply in a high-side switch.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "The P-channel HEXFET die. Drain on the back, connected to the tab.")],
   [["Type", "P-channel HEXFET, TO-220"], ["Drain-source breakdown voltage (V(BR)DSS)", "-55 V (datasheet, front page)"],
    ["RDS(on) max", "0.02 Ohm (datasheet, front page)"], ["Continuous drain current at TC = 25 C, VGS = -10 V", "-74 A (datasheet, ratings table)"],
    ["Gate-source voltage", "+/-20 V (datasheet, ratings table)"], ["Package", "TO-220"]],
   ["Pin order is G, D, S (pins 1, 2, 3) from the datasheet's pin drawing; the tab is the drain (pin 2).",
    "A P-channel high-side switch: pull the gate toward ground to turn it on. A 5 V pin needs a level shifter to pull the gate low enough to switch it fully on.",
    "The tab is the drain: insulate it from a grounded heatsink."],
   [S("Infineon IRF4905PbF datasheet (PDF, rev 2.2)", IFX + "irf4905.pdf", "pin drawing (Gate pin 1, Drain pin 2 and tab, Source pin 3), V(BR)DSS -55 V, RDS(on) max 0.02 Ohm, ID -74 A")],
   TO220_NOTE, "Switch a motor", "switch_irf4905", MOS_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ FQP47P06 (P-MOSFET, TO-220, G-D-S)
mk("fqp47p06", "FQP47P06 P-channel power MOSFET", "basic",
   "A -60 V, -47 A P-channel QFET power MOSFET in a TO-220-3 case from onsemi. Built for power supplies, audio amplifiers and DC motor control.",
   to220_build("onsemi FQP47P06 P-channel QFET MOSFET, TO-220-3LD (FQP47P06/D).", ["G", "D", "S"], "FQP47P06"),
   [pin("G", "Gate", "lead", "Pin 1. Pull it toward ground through a resistor to turn the high-side switch on.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "Pin 2, and also the metal tab. The load's high side goes here in a high-side switch.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "Pin 3. To the positive supply in a high-side switch.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "The P-channel planar-stripe DMOS die. Drain on the back, connected to the tab.")],
   [["Type", "P-channel QFET, TO-220-3LD (case 340AT)"], ["Drain-source voltage (VDSS)", "-60 V (datasheet, front page)"],
    ["RDS(on) max at VGS = -10 V", "26 mOhm (datasheet, front page)"], ["Continuous drain current", "-47 A (datasheet, front page)"],
    ["Package", "TO-220-3LD"]],
   ["Pin order is G, D, S (1, 2, 3) on the TO-220-3LD: the datasheet's package drawing labels the leads G, D, S from left to right.",
    "A P-channel high-side switch: pull the gate toward ground to turn it on, the same as the IRF4905 but with a lower on-resistance spec at -10 V.",
    "The tab is the drain: insulate it from a grounded heatsink."],
   [S("onsemi FQP47P06 datasheet (PDF, FQP47P06/D Rev 3)", ONS2 + "fqp47p06-d.pdf", "package drawing (G, D, S leads, TO-220-3LD), VDSS -60 V, RDS(on) max 26 mOhm at -10 V, ID -47 A")],
   TO220_NOTE, "Switch a motor", "switch_fqp47p06", MOS_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ 4N25 (optocoupler, DIP-6, same figure as 4N26)
mk("4n25", "4N25 phototransistor optocoupler (DIP-6)", "basic",
   "A 6-pin optocoupler with a phototransistor output and a base connection: a gallium arsenide LED on the input and a silicon phototransistor on the output. Same pin order as the 4N26.",
   dip6_build("Vishay 4N25 / 4N26 / 4N27 / 4N28 optocoupler with phototransistor output, DIP-6 (Rev A4, 1999).", ["A", "K", "NC", "E", "CL", "B"], "4N25"),
   [pin("A", "LED anode", "anode", "Pin 1. Input side. Through a series resistor from the control pin.", ["pin 1"]),
    pin("K", "LED cathode", "cathode", "Pin 2. Input side. To GND.", ["pin 2"]),
    pin("NC", "Not connected", "nc", "Pin 3. Leave it open.", ["pin 3"]),
    pin("E", "Phototransistor emitter", "lead", "Pin 4. Output side. To the output circuit's ground.", ["pin 4"]),
    pin("CL", "Phototransistor collector", "lead", "Pin 5. Output side. Pull up to the output supply through a resistor to read the output.", ["pin 5"]),
    pin("B", "Phototransistor base", "lead", "Pin 6. Base connection of the output phototransistor. Leave it open unless you need to adjust its speed or gain.", ["pin 6"])],
   [part("die", "LED and phototransistor", "A gallium arsenide LED and a silicon phototransistor face each other across the isolation gap.")],
   [["Package", "DIP-6"], ["Isolation test voltage (RMS)", "3.75 kV (datasheet, page 1 features)"],
    ["Current transfer ratio (CTR)", "more than 20 % for 4N25 (datasheet, order information)"]],
   ["The input and output sides share no electrical connection: the output needs its own supply and ground.",
    "Pin 3 is not connected inside the part: do not use it as a ground or supply pin.",
    "CTR is a percentage of the input current, so the output current is small. Design with the low end of the CTR range."],
   [S("Vishay 4N25 / 4N26 / 4N27 / 4N28 datasheet (PDF, Rev A4 1999; CERN mirror)",
      "https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/4N26_Optocoupler_Vishay%20Semiconductors.pdf",
      "pin figure on page 1 shared by the family: 1 A(+), 2 C(-), 3 n.c., 4 E, 5 C, 6 B; isolation 3.75 kV RMS; CTR > 20 % (4N25/4N26)")],
   DIP6_NOTE, "Drive the LED", "drive_4n25", """
// Drive the 4N25's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a series resistor to the anode (pin 1); cathode (pin 2) to GND.
// The output side is not wired here: it needs its own supply and a pull-up resistor on pin 5.

const int LED_PIN = 7;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
""", wiring=[W("A", "D7", via="330 Ohm"), W("K", "GND_1")], camera=(30, 26, 44))

# ------------------------------------------------------------------ 4N28 (optocoupler, DIP-6, same figure as 4N26)
mk("4n28", "4N28 phototransistor optocoupler (DIP-6)", "basic",
   "A 6-pin optocoupler with a phototransistor output and a base connection, from the 4N25 to 4N28 family. The 4N28 has the lowest CTR of the family (more than 10 %). Same pin order as the 4N26.",
   dip6_build("Vishay 4N25 / 4N26 / 4N27 / 4N28 optocoupler with phototransistor output, DIP-6 (Rev A4, 1999).", ["A", "K", "NC", "E", "CL", "B"], "4N28"),
   [pin("A", "LED anode", "anode", "Pin 1. Input side. Through a series resistor from the control pin.", ["pin 1"]),
    pin("K", "LED cathode", "cathode", "Pin 2. Input side. To GND.", ["pin 2"]),
    pin("NC", "Not connected", "nc", "Pin 3. Leave it open.", ["pin 3"]),
    pin("E", "Phototransistor emitter", "lead", "Pin 4. Output side. To the output circuit's ground.", ["pin 4"]),
    pin("CL", "Phototransistor collector", "lead", "Pin 5. Output side. Pull up to the output supply through a resistor to read the output.", ["pin 5"]),
    pin("B", "Phototransistor base", "lead", "Pin 6. Base connection of the output phototransistor. Leave it open unless you need to adjust its speed or gain.", ["pin 6"])],
   [part("die", "LED and phototransistor", "A gallium arsenide LED and a silicon phototransistor face each other across the isolation gap.")],
   [["Package", "DIP-6"], ["Isolation test voltage (RMS)", "3.75 kV (datasheet, page 1 features, family)"],
    ["Current transfer ratio (CTR)", "more than 10 % for 4N28 (datasheet, order information)"]],
   ["The input and output sides share no electrical connection: the output needs its own supply and ground.",
    "Pin 3 is not connected inside the part: do not use it as a ground or supply pin.",
    "The output is a phototransistor with a small current rating: use it to drive a logic input, not a load. The CTR is the minimum of 10 %, so the output current is small."],
   [S("Vishay 4N25 / 4N26 / 4N27 / 4N28 datasheet (PDF, Rev A4 1999; CERN mirror)",
      "https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/4N26_Optocoupler_Vishay%20Semiconductors.pdf",
      "pin figure on page 1 shared by the family: 1 A(+), 2 C(-), 3 n.c., 4 E, 5 C, 6 B; CTR > 10 % for 4N27/4N28")],
   DIP6_NOTE, "Drive the LED", "drive_4n28", """
// Drive the 4N28's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a series resistor to the anode (pin 1); cathode (pin 2) to GND.
// The output side is not wired here: it needs its own supply and a pull-up resistor on pin 5.

const int LED_PIN = 7;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
""", wiring=[W("A", "D7", via="330 Ohm"), W("K", "GND_1")], camera=(30, 26, 44))

# ------------------------------------------------------------------ MOC3023 (triac driver optocoupler, DIP-6)
mk("moc3023", "MOC3023 triac driver optocoupler (DIP-6)", "basic",
   "A 6-pin optically isolated triac driver with 400 V peak blocking voltage: an infrared LED drives a silicon bilateral switch that triggers a larger triac on the mains side.",
   dip6_build("onsemi MOC3023M triac driver optocoupler, 6-pin DIP, 400 V peak (MOC3023M/D Rev 3).", ["A", "K", "NC", "MT4", "DNC", "MT6"], "MOC3023"),
   [pin("A", "LED anode", "anode", "Pin 1. Input side. Through a series resistor from the control pin.", ["pin 1"]),
    pin("K", "LED cathode", "cathode", "Pin 2. Input side. To GND.", ["pin 2"]),
    pin("NC", "Not connected", "nc", "Pin 3. Leave it open.", ["pin 3"]),
    pin("MT4", "Main terminal (pin 4)", "lead", "Pin 4. One main terminal of the output bilateral switch. A mains-side connection in a real circuit.", ["pin 4"]),
    pin("DNC", "Do not connect (triac substrate)", "nc", "Pin 5. The datasheet marks it do not connect (triac substrate).", ["pin 5"]),
    pin("MT6", "Main terminal (pin 6)", "lead", "Pin 6. The other main terminal of the output bilateral switch. In a real circuit the triac is wired between pins 4 and 6.", ["pin 6"])],
   [part("die", "LED and bilateral switch", "An infrared LED and a silicon bilateral switch face each other inside the clear body. The output is isolated from the input.")],
   [["Package", "DIP-6"], ["Peak blocking voltage", "400 V (datasheet, title: 250/400 V peak; MOC302XM is the 400 V series)"]],
   ["This part isolates a triac's gate from a microcontroller. A mains load needs a snubber and proper safety design; the Uno must never touch the mains side.",
    "Pin 5 is marked do not connect (triac substrate): leave it open.",
    "The 250 V and 400 V versions are different parts (MOC301XM and MOC302XM): check the part number before you choose a mains voltage."],
   [S("onsemi MOC3023M triac driver optocoupler datasheet (PDF, MOC3023M/D Rev 3)", ONS + "moc3023m-d.pdf",
      "Figure 1 schematic: 1 ANODE, 2 CATHODE, 3 N/C, 4 MAIN TERM., 5 NC (triac substrate), 6 MAIN TERM.; 400 V peak for MOC302XM")],
   DIP6_NOTE, "Drive the LED", "drive_moc3023", """
// Drive the MOC3023's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a series resistor to the anode (pin 1); cathode (pin 2) to GND.
// Pins 4 and 6 are the mains-side main terminals: they are not wired to the Uno.
// Mains voltage must never reach the Uno.

const int LED_PIN = 7;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
""", wiring=[W("A", "D7", via="330 Ohm"), W("K", "GND_1")], camera=(30, 26, 44))

# ------------------------------------------------------------------ BTA08 (triac, TO-220AB insulated, A1-A2-G)
mk("bta08", "BTA08 triac (insulated tab, TO-220AB)", "basic",
   "An 8 A standard triac in an insulated-tab TO-220AB case, for AC switching with a 600 V repetitive peak voltage. The insulated tab can sit on a heatsink without a washer.",
   to220_build("STMicroelectronics BTA08 / BTB08 / T810 / T835 8 A triac, TO-220AB insulated (DocID7472 Rev 10).", ["A1", "A2", "G"], "BTA08"),
   [pin("A1", "Main terminal 1 (A1)", "lead", "Pin 1. The reference terminal for the gate. In a mains circuit this is one side of the load.", ["pin 1"]),
    pin("A2", "Main terminal 2 (A2)", "lead", "Pin 2. The other side of the load. The BTA tab is insulated from A2 in this package.", ["pin 2", "tab"]),
    pin("G", "Gate", "lead", "Pin 3. The trigger input, through a series resistor from the control pin.", ["pin 3"], warn=True)],
   [part("tab", "Tab (insulated)", "Insulated from the chip by a ceramic pad, rated 2500 VRMS: it can touch a heatsink."),
    part("die", "Die", "A planar triac die with a snubberless or standard gate, depending on the variant.")],
   [["Type", "Triac, standard, TO-220AB insulated"], ["On-state RMS current (IT(RMS))", "8 A (datasheet, front page)"],
    ["Repetitive peak off-state voltage (VDRM)", "600 V (datasheet, front page: 600 V to 800 V)"],
    ["Triggering gate current (IGT Q1)", "5 to 50 mA (datasheet, front page)"],
    ["Insulation voltage (tab)", "2500 VRMS (datasheet, description)"]],
   ["Pin order is A1, A2, G (pins 1, 2, 3) from the datasheet's package drawing. The insulated tab is not A2 on the BTA: a BTB part has its tab at A2.",
    "The triac is for mains switching. The Uno must never touch the mains side: an optocoupler (MOC3023) isolates the gate.",
    "Use a snubber for inductive loads (the datasheet's snubberless versions are a different part)."],
   [S("STMicroelectronics BTA08 / BTB08 / T810 / T835 datasheet (PDF, DocID7472 Rev 10)", "https://www.st.com/resource/en/datasheet/bta08.pdf",
      "package drawing (A2 tab not on BTA insulated; pins A1, A2, G), IT(RMS) 8 A, VDRM 600 V, IGT 5 to 50 mA, insulation 2500 VRMS")],
   TO220_NOTE, "Gate pulse", "gate_bta08", """
// Gate pulse for a triac on pin D7: a 10 ms pulse once a second.
// NOTHING is connected to the mains terminals in this sketch. Mains voltage must never reach the Uno.
// Gate: through a series resistor from D7 to the gate; A1 is the reference terminal.

const int GATE = 7;

void setup() {
  pinMode(GATE, OUTPUT);
  digitalWrite(GATE, LOW);
}

void loop() {
  digitalWrite(GATE, HIGH);
  delay(10);
  digitalWrite(GATE, LOW);
  delay(990);
}
""", camera=(30, 26, 44))
