"""Batch (transistors 2): BJTs in TO-92 (BC638, BC639, BC640, BC548), MOSFETs in SOT-23 (BSS138, AO3400A) and TO-220 (IRLB3034),
a 6-pin optocoupler (4N26) and a 6-pin triac driver (MOC3021).
Pin orders come from the datasheet text or drawings named in each part's sources (read from the datasheet's own figure or table).
Model notes say which geometry is exact (KiCad footprint or package family) and which is approximate."""
from common import S, pin, part, emit, UNO

ONS = "https://www.onsemi.com/pdf/datasheet/"
ONS2 = "https://www.onsemi.com/download/data-sheet/pdf/"
IFX = "https://www.infineon.com/dgdl/"
TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order and ratings follow the datasheet named in sources. Body size and marking are approximate."
SOT23_NOTE = "Body and lead layout is a simplified SOT-23 (3 leads: two on one side, one on the other), not a KiCad footprint. Pin order follows the datasheet named in sources; the body size is approximate."
TO220_NOTE = "Outline and lead spacing follow KiCad's TO-220-3 footprint; pin order follows the datasheet named in sources. Tab height and marking are approximate."
DIP6_NOTE = "Package geometry: KiCad Package_DIP DIP-6_W7.62mm (2.54 mm pitch, rows 7.62 mm apart). Pins 1 to 3 on the left (top to bottom), 4 to 6 on the right (bottom to top), as in the datasheet's pin numbering. Body size approximate."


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


def to92_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
    import kit, fam
    kit.start()
    fam.to92({pins!r}, {label!r})
    kit.export()
    '''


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


# ------------------------------------------------------------------ BC638 (PNP, TO-92, E-C-B)
mk("bc638", "BC638 PNP transistor", "basic",
   "A 1 A PNP in a TO-92 case, for switching the supply side of a load. Its pin order is E-C-B, the same as the BC639 NPN.",
   to92_build("onsemi BC638 PNP high-current transistor, TO-92 (BC638/D).", ["E", "C", "B"], "BC638"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The load's high side goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. Pull it toward ground through a resistor to switch on.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "-60 V (datasheet, maximum ratings table)"],
    ["Collector current, continuous", "-1 A; peak -1.5 A (datasheet, maximum ratings table)"],
    ["Package", "TO-92"]],
   ["Pin order is E-C-B. The NPN BC546 is C-B-E: do not copy a wiring between them.",
    "A PNP is a high-side switch: pull the base low to turn the load on, and keep it at the emitter voltage to turn it off.",
    "Always use a base resistor; the base is a diode junction."],
   [S("onsemi BC638 datasheet (PDF, BC638/D)", ONS + "bc638-d.pdf", "pin order (figure list: 1 Emitter, 2 Collector, 3 Base), VCEO -60 V, IC -1 A, ICP -1.5 A")],
   TO92_NOTE, "High-side switch", "highside_bc638", """
// High-side switch: the PNP's emitter goes to the supply, its collector to the load.
// Pin D7 LOW pulls the base low through the resistor and turns it on; HIGH turns it off.
// Wiring: base through a 1 kOhm resistor to D7.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);
}

void loop() {
  digitalWrite(CTRL, LOW);
  delay(1000);
  digitalWrite(CTRL, HIGH);
  delay(1000);
}
""", wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ BC639 (NPN, TO-92, E-C-B)
mk("bc639", "BC639 NPN transistor", "basic",
   "A high-current NPN in a TO-92 case: 1 A and 80 V collector-emitter voltage. Its pin order is E-C-B, like the BC637.",
   to92_build("onsemi BC639 high-current NPN transistor, TO-92 (BC637/BC639 datasheet).", ["E", "C", "B"], "BC639"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The low side of the load goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. The control input, through a resistor.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "80 V for BC639 (datasheet, maximum ratings table)"],
    ["Collector current, continuous", "1 A; peak 1.5 A (datasheet, maximum ratings table)"],
    ["Package", "TO-92"]],
   ["Pin order is E-C-B. Do not copy the C-B-E wiring of the BC546 onto this part.",
    "The datasheet covers BC635, BC637 and BC639 in one document, with different voltages: check the suffix on your part.",
    "A 1 A rating is for the collector current; the base still needs a resistor to limit its current."],
   [S("onsemi BC639 datasheet (PDF, BC639/D)", ONS2 + "bc639-d.pdf", "pin order (figure list: 1 Emitter, 2 Collector, 3 Base), VCEO 80 V for BC639, IC 1 A")],
   TO92_NOTE, "Switch an LED or relay", "switch_bc639", """
// Switch a load from pin D7: on for one second, off for one second.
// Wiring: base through a 1 kOhm resistor to D7; emitter to GND.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, HIGH);
  delay(1000);
  digitalWrite(CTRL, LOW);
  delay(1000);
}
""", wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ BC640 (PNP, TO-92, E-C-B)
mk("bc640", "BC640 PNP transistor", "basic",
   "A PNP high-current transistor in a TO-92 case: -0.5 A and -80 V. The pin order is E-C-B, the reverse of the BC546's C-B-E.",
   to92_build("onsemi BC640-016G PNP high-current transistor, TO-92 (BC640/D).", ["E", "C", "B"], "BC640"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The load's high side goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. Pull it toward ground through a resistor to switch on.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "-80 V (datasheet, maximum ratings table)"],
    ["Collector current, continuous", "-0.5 A (datasheet, maximum ratings table)"],
    ["Total device dissipation at 25 C (TA)", "625 mW (datasheet, maximum ratings table)"], ["Package", "TO-92, case 29"]],
   ["Pin order is E-C-B. The figure in the datasheet shows COLLECTOR on pin 2, BASE on pin 3 and EMITTER on pin 1.",
    "A PNP is a high-side switch: the base must be pulled toward ground to turn it on.",
    "Use a base resistor; the 0.5 A rating is for the collector current only."],
   [S("onsemi BC640 datasheet (PDF, BC640/D, part BC640-016G)", ONS2 + "bc640-d.pdf", "pin order (figure: EMITTER 1, COLLECTOR 2, BASE 3), VCEO -80 V, IC -0.5 A, PD 625 mW")],
   TO92_NOTE, "High-side switch", "highside_bc640", """
// High-side switch: emitter to the supply, collector to the load.
// Pin D7 LOW pulls the base low through the resistor and turns it on.
// Wiring: base through a 1 kOhm resistor to D7.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);
}

void loop() {
  digitalWrite(CTRL, LOW);
  delay(1000);
  digitalWrite(CTRL, HIGH);
  delay(1000);
}
""", wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ BC548 (NPN, TO-92, C-B-E)
mk("bc548", "BC548 NPN transistor", "basic",
   "A small NPN for switching or amplifying up to 100 mA, with a 30 V collector-emitter voltage. Same pin order as the BC546 (C-B-E) and the BC547.",
   to92_build("onsemi BC546 / BC547 / BC548 amplifier transistor, TO-92 (BC546/D).", ["C", "B", "E"], "BC548"),
   [pin("C", "Collector", "lead", "Pin 1. The low side of the load goes here.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor (4.7 kOhm from a 5 V pin is typical for 10 to 20 mA loads).", ["pin 2"], warn=True),
    pin("E", "Emitter", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "30 V for BC548 (datasheet, maximum ratings table)"],
    ["Collector current, continuous", "100 mA (datasheet, maximum ratings table)"],
    ["Total device dissipation at 25 C", "625 mW (datasheet, maximum ratings table)"], ["Package", "TO-92"]],
   ["Pin order is C-B-E. The KSP2222A and the PN2222A are E-B-C: swapping them is the classic mistake.",
    "The BC546 datasheet covers BC546, BC547 and BC548; the 30 V value is the BC548 column.",
    "Always use a base resistor. 100 mA is the limit: fine for a LED or a small relay."],
   [S("onsemi BC546 / BC547 / BC548 datasheet (PDF, BC546/D)", ONS2 + "bc546-d.pdf", "pin order (figure: COLLECTOR, BASE, EMITTER on pins 1 to 3), VCEO 30 V (BC548 column), IC 100 mA, PD 625 mW")],
   TO92_NOTE, "Switch an LED or relay", "switch_bc548", """
// Switch a load from pin D7: on for one second, off for one second.
// Wiring: base through a 4.7 kOhm resistor to D7; emitter to GND.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, HIGH);
  delay(1000);
  digitalWrite(CTRL, LOW);
  delay(1000);
}
""", wiring=[W("B", "D7", via="4.7 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ BSS138 (N-MOSFET, SOT-23, G-S-D)
mk("bss138", "BSS138 N-channel MOSFET (SOT-23)", "basic",
   "A small N-channel MOSFET in a SOT-23 package, rated 50 V and 0.22 A. A common choice for switching a low-current load or shifting logic levels.",
   sot23_build("onsemi BSS138 N-channel enhancement MOSFET, SOT-23 (BSS138/D).", ["G", "S", "D"], "BSS138"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated: it needs almost no current, but its input capacitance must be charged. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The N-channel MOSFET chip in the SOT-23 body. Pin 1 is the gate, at the lower left.")],
   [["Type", "N-channel enhancement MOSFET, SOT-23"], ["Drain-source voltage (VDSS)", "50 V (datasheet, maximum ratings table)"],
    ["Drain current, continuous", "0.22 A (datasheet, maximum ratings table)"],
    ["Power dissipation", "0.36 W (datasheet, note 1: FR-4 PCB; derate 2.8 mW/C above 25 C)"], ["Package", "SOT-23, 3 leads"]],
   ["The pin order on the datasheet drawing is 1 Gate, 2 Source, 3 Drain: not the drain-first order of many TO-220 parts.",
    "The drain current is 0.22 A: keep loads small (an LED or a small relay coil is fine, a motor is not).",
    "Put a series resistor (about 100 to 220 Ohm) in the gate lead to limit the current from the Uno pin."],
   [S("onsemi BSS138 datasheet (PDF, BSS138/D)", ONS + "bss138-d.pdf", "pin order (package drawing: 1 Gate, 2 Source, 3 Drain), VDSS 50 V, ID 0.22 A, PD 0.36 W")],
   SOT23_NOTE, "Switch a small load", "switch_bss138", """
// Switch a small load from pin D7: on for one second, off for one second.
// Wiring: gate through a 220 Ohm resistor to D7; source to GND; drain to the low side of the load.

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
""", wiring=[W("G", "D7", via="220 Ohm"), W("S", "GND_1")])

# ------------------------------------------------------------------ AO3400A (N-MOSFET, SOT-23, G-S-D)
mk("ao3400a", "AO3400A N-channel MOSFET (SOT-23)", "basic",
   "A 30 V, 5.7 A N-channel MOSFET in a SOT-23 package, from Alpha and Omega Semiconductor. Made for load switches and PWM use with a 2.5 V to 10 V gate drive.",
   sot23_build("Alpha and Omega AO3400A 30 V N-channel MOSFET, SOT-23 (AO3400A datasheet).", ["G", "S", "D"], "3400A"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated gate. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The N-channel trench MOSFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "N-channel MOSFET, SOT-23"], ["Drain-source voltage (VDS)", "30 V (datasheet, absolute maximum ratings)"],
    ["Continuous drain current at TA = 25 C", "5.7 A (datasheet, absolute maximum ratings)"],
    ["Gate-source voltage", "+/-12 V (datasheet, absolute maximum ratings)"],
    ["RDS(on) at VGS = 10 V", "less than 26.5 mOhm (datasheet, product summary)"], ["Package", "SOT-23"]],
   ["The gate is rated for +/-12 V (datasheet, absolute maximum ratings): never drive it above 12 V.",
    "Pin order: 1 Gate, 2 Source, 3 Drain, the same as the BSS138 SOT-23 package.",
    "Keep the drain current within the thermal limit: the 5.7 A rating is the datasheet's TA = 25 C figure on the specified board."],
   [S("AO3400A datasheet (PDF, Alpha and Omega, AO3400A Rev 3.1)", "http://www.aosmd.com/res/data_sheets/AO3400A.pdf", "package drawing and product summary: VDS 30 V, ID 5.7 A, VGS +/-12 V, RDS(on) < 26.5 mOhm at 10 V")],
   SOT23_NOTE, "Switch a small load", "switch_ao3400a", """
// Switch a load from pin D7: on for one second, off for one second.
// Wiring: gate through a 100 Ohm resistor to D7; source to GND; drain to the low side of the load.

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
""", wiring=[W("G", "D7", via="100 Ohm"), W("S", "GND_1")])

# ------------------------------------------------------------------ IRLB3034 (N-MOSFET, TO-220AB, G-D-S)
mk("irlb3034", "IRLB3034 N-channel MOSFET (logic level, TO-220)", "basic",
   "A 40 V logic-level N-channel power MOSFET in a TO-220AB case, with very low on-resistance (1.7 mOhm max). Built for high-current switching and motor drive.",
   to220_build("Infineon IRLB3034PbF logic-level HEXFET, TO-220AB (PD-97363).", ["G", "D", "S"], "IRLB3034"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated; needs a series resistor from the control pin. Logic-level: its RDS(on) is specified at a 4.5 V gate drive (datasheet, front page).", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "Pin 2, and also the metal tab. The load's low side goes here for a low-side switch.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "The N-channel HEXFET die. Drain on the back, connected to the tab.")],
   [["Type", "N-channel HEXFET, logic level, TO-220AB"], ["Drain-source voltage (VDSS)", "40 V (datasheet, front page)"],
    ["RDS(on)", "typ 1.4 mOhm, max 1.7 mOhm (datasheet, front page summary)"],
    ["Continuous drain current", "343 A silicon-limited, 195 A package-limited, at TC = 25 C (datasheet, ratings table)"],
    ["Package", "TO-220AB"]],
   ["Pin order is G-D-S on the TO-220AB package, as printed in the datasheet's pin table. The tab is the drain.",
    "Its current rating is far above what a pin can supply to the gate: a series resistor keeps the gate charge spikes small.",
    "The tab is electrically the drain: insulate it from any grounded heatsink, and check the current with a heatsink and wiring that can carry it."],
   [S("Infineon IRLB3034PbF datasheet (PDF, PD-97363)", IFX + "irlb3034pbf.pdf", "pin table (G, D, S), VDSS 40 V, RDS(on) typ 1.4 mOhm and max 1.7 mOhm, ID 343 A (silicon) and 195 A (package)")],
   TO220_NOTE, "Switch a motor", "switch_irlb3034", """
// This MOSFET is NOT wired to the Uno here.
// Connect the gate to the Uno only through a resistor, and use a suitable load and supply.

void setup() {
  Serial.begin(9600);
  Serial.println("Gate drive example: see the part's gotchas.");
}

void loop() {
  delay(5000);
}
""", camera=(30, 26, 44))

# ------------------------------------------------------------------ 4N26 (optocoupler, DIP-6)
mk("4n26", "4N26 phototransistor optocoupler (DIP-6)", "basic",
   "A 6-pin optocoupler: a gallium arsenide LED on the input side and a phototransistor on the output side, with a base connection. The input side is isolated from the output.",
   dip6_build("Vishay 4N25 / 4N26 / 4N27 / 4N28 optocoupler with phototransistor output, DIP-6 (Rev A4, 1999).", ["A", "K", "NC", "E", "CL", "B"], "4N26"),
   [pin("A", "LED anode", "anode", "Pin 1. Input side. Through a series resistor from the control pin.", ["pin 1"]),
    pin("K", "LED cathode", "cathode", "Pin 2. Input side. To GND.", ["pin 2"]),
    pin("NC", "Not connected", "nc", "Pin 3. Leave it open.", ["pin 3"]),
    pin("E", "Phototransistor emitter", "lead", "Pin 4. Output side. To the output circuit's ground.", ["pin 4"]),
    pin("CL", "Phototransistor collector", "lead", "Pin 5. Output side. Pull up to the output supply through a resistor to read the output.", ["pin 5"]),
    pin("B", "Phototransistor base", "lead", "Pin 6. Base connection of the output phototransistor. Leave it open unless you need to adjust its speed or gain.", ["pin 6"])],
   [part("die", "LED and phototransistor", "A gallium arsenide LED and a silicon phototransistor face each other across the isolation gap.")],
   [["Package", "DIP-6"], ["Isolation test voltage (RMS)", "3.75 kV (datasheet, page 1 features)"],
    ["Current transfer ratio (CTR)", "more than 20 % for 4N26 (datasheet, order information)"]],
   ["The input and output sides share no electrical connection: the output needs its own supply and ground.",
    "Pin 3 is not connected inside the part: do not use it as a ground or supply pin.",
    "CTR is a percentage of the input current: the output current is small. Design with the low end of the CTR range."],
   [S("Vishay 4N25 / 4N26 / 4N27 / 4N28 datasheet (PDF, Rev A4 1999; CERN mirror)",
      "https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/4N26_Optocoupler_Vishay%20Semiconductors.pdf",
      "pin figure on page 1: 1 A(+), 2 C(-), 3 n.c., 4 E, 5 C, 6 B; isolation 3.75 kV RMS; CTR > 20 % (4N25/4N26)")],
   DIP6_NOTE, "Drive the LED", "drive_4n26", """
// Drive the 4N26's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a series resistor to the anode (pin 1); cathode (pin 2) to GND.
// The output side is not wired here: it needs its own supply and a pull-up resistor on pin 5.
// Pick the series resistor from the LED current you want (the calculation is in the datasheet's IF rating).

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

# ------------------------------------------------------------------ MOC3021 (triac driver optocoupler, DIP-6)
mk("moc3021", "MOC3021 triac driver optocoupler (DIP-6)", "basic",
   "A 6-pin optically isolated triac driver: an infrared LED drives a silicon bilateral switch that triggers a larger triac. The input side is isolated from the mains-side triac.",
   dip6_build("Fairchild / onsemi MOC3020 series triac driver optocoupler, 6-pin DIP (MOC3020 series datasheet).", ["A", "K", "NC", "MT4", "DNC", "MT6"], "MOC3021"),
   [pin("A", "LED anode", "anode", "Pin 1. Input side. Through a series resistor from the control pin.", ["pin 1"]),
    pin("K", "LED cathode", "cathode", "Pin 2. Input side. To GND.", ["pin 2"]),
    pin("NC", "Not connected", "nc", "Pin 3. Leave it open.", ["pin 3"]),
    pin("MT4", "Main terminal (pin 4)", "lead", "Pin 4. One main terminal of the output bilateral switch. It is a mains-side connection in a real circuit.", ["pin 4"]),
    pin("DNC", "Do not connect", "nc", "Pin 5. The datasheet says do not connect.", ["pin 5"]),
    pin("MT6", "Main terminal (pin 6)", "lead", "Pin 6. The other main terminal of the output bilateral switch. In a real circuit the triac is wired between pins 4 and 6.", ["pin 6"])],
   [part("die", "LED and bilateral switch", "An infrared LED and a silicon bilateral switch face each other inside the clear body. The output is isolated from the input.")],
   [["Package", "DIP-6"], ["Repetitive peak off-state voltage (VDRM)", "400 V (datasheet, page 1 description)"]],
   ["This part is for isolating a triac's gate from a microcontroller. A mains load needs a snubber and proper safety design; the Uno must never touch the mains side.",
    "The datasheet says pin 5 is do not connect: leave it open.",
    "The 'M' and 'V' suffixes on the part number change the VDE and isolation options: read the suffix on your part."],
   [S("Fairchild / onsemi MOC3021 / MOC3020 series datasheet (PDF, farnell copy)", "https://www.farnell.com/datasheets/97984.pdf",
      "pin list: 1 ANODE, 2 CATHODE, 3 NC, 4 MAIN TERMINAL, 5 DO NOT CONNECT, 6 MAIN TERMINAL; VDRM 400 V")],
   DIP6_NOTE, "Drive the LED", "drive_moc3021", """
// Drive the MOC3021's LED input from pin D7: on for one second, off for one second.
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
