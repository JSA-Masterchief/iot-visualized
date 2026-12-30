"""Batch (transistors 4): small-signal transistors in TO-92 and SOT-23 (BS170, MMBT2222A, MMBT2907A), SMD MOSFETs in SOT-23
(BSS123, BSS84, Si2301HDS), TO-220 power transistors (TIP31C, TIP32C, TIP41C, TIP42C, TIP122) and a DIP-6 phototransistor optocoupler (4N35).
Pin orders are read from the datasheet's pin drawings or numbered pin lists (rendered and checked). Model notes say which geometry is exact and which is approximate."""
from common import S, pin, part, emit, UNO

ONS = "https://www.onsemi.com/download/data-sheet/pdf/"
VI = "https://www.vishay.com/docs/"
TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order and ratings follow the datasheet named in sources. Body size and marking are approximate."
SOT23_NOTE = "Body and lead layout is a simplified SOT-23 (3 leads: two on one side, one on the other), not a KiCad footprint. Pin order follows the datasheet named in sources; the body size is approximate."
TO220_NOTE = "Outline and lead spacing follow KiCad's TO-220-3 footprint; pin order follows the datasheet named in sources. Tab height and marking are approximate."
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


def W(pin_id, board_pin, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if via:
        d["via"] = via
    return d


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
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


NPN_LOAD_SKETCH = """
// Switch a load from pin D7: on for one second, off for one second.
// Wiring: base through a 1 kOhm resistor to D7; emitter to GND. The load sits between its supply and the collector.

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
"""

PNP_HIGH_SKETCH = """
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
"""

# ------------------------------------------------------------------ MMBT2222A (NPN, SOT-23, B-E-C)
mk("mmbt2222a", "MMBT2222A NPN transistor (SOT-23)", "basic",
   "The surface-mount NPN for small-signal switching: 40 V and 600 mA in a SOT-23 package. Its pin order is B-E-C, the SOT-23 layout of the 2N2222A.",
   sot23_build("onsemi MMBT2222L / MMBT2222AL general-purpose NPN, SOT-23 (MMBT2222LT1/D).", ["B", "E", "C"], "2222A"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN, SOT-23 (TO-236AB)"], ["Collector-emitter voltage (VCEO)", "40 V for the AL version (datasheet, maximum ratings)"],
    ["Collector current, continuous", "600 mA (datasheet, maximum ratings)"],
    ["Total device dissipation, FR-5 board", "225 mW at TA = 25 C (datasheet, thermal characteristics)"], ["Package", "SOT-23, 3 leads"]],
   ["The SOT-23 pin order is B-E-C. The TO-92 2N2222A and KSP2222A are E-B-C: do not copy a wiring between the two packages.",
    "The datasheet covers the MMBT2222L (30 V) and MMBT2222AL (40 V) in one document: the 40 V figure is the AL version.",
    "Use a base resistor. Keep the load current within the 600 mA rating and the 225 mW power limit."],
   [S("onsemi MMBT2222L / MMBT2222AL datasheet (PDF, MMBT2222LT1/D)", ONS + "mmbt2222lt1-d.pdf", "pin order (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO 40 V (AL), IC 600 mA, PD 225 mW")],
   SOT23_NOTE, "Switch an LED", "switch_mmbt2222a", NPN_LOAD_SKETCH,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ MMBT2907A (PNP, SOT-23, B-E-C)
mk("mmbt2907a", "MMBT2907A PNP transistor (SOT-23)", "basic",
   "The surface-mount PNP partner of the MMBT2222A: -60 V and -600 mA in a SOT-23 package. Pin order is B-E-C.",
   sot23_build("onsemi MMBT2907AL PNP general-purpose transistor, SOT-23 (MMBT2907ALT1/D).", ["B", "E", "C"], "2907A"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a resistor to switch on.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The PNP chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "PNP, SOT-23 (TO-236AB)"], ["Collector-emitter voltage (VCEO)", "-60 V (datasheet, maximum ratings)"],
    ["Collector current, continuous", "-600 mA (datasheet, maximum ratings)"],
    ["Total device dissipation, FR-5 board", "225 mW at TA = 25 C (datasheet, thermal characteristics)"], ["Package", "SOT-23"]],
   ["Pin order is B-E-C on the SOT-23. The TO-92 2907A has a different order: check the package before wiring.",
    "A PNP is a high-side switch: pull the base toward ground to turn the load on.",
    "Use a base resistor. The 600 mA rating is for the collector current; the power limit is 225 mW on FR-5."],
   [S("onsemi MMBT2907AL datasheet (PDF, MMBT2907ALT1/D)", ONS + "mmbt2907alt1-d.pdf", "pin order (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO -60 V, IC -600 mA, PD 225 mW")],
   SOT23_NOTE, "High-side switch", "highside_mmbt2907a", PNP_HIGH_SKETCH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ BSS123 (N-MOSFET, SOT-23, G-S-D)
mk("bss123", "BSS123 N-channel MOSFET (SOT-23)", "basic",
   "A 100 V, 170 mA N-channel MOSFET in a SOT-23 package from onsemi. A small switch for low-current loads and logic signals.",
   sot23_build("onsemi BSS123LT1G N-channel small-signal MOSFET, SOT-23 (BSS123LT1/D).", ["G", "S", "D"], "BSS123"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated gate. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The N-channel MOSFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "N-channel MOSFET, SOT-23"], ["Drain-source voltage (VDSS)", "100 V (datasheet, maximum ratings)"],
    ["Drain current, continuous", "0.17 A (datasheet, maximum ratings)"],
    ["Gate-source voltage, continuous", "+/-20 V (datasheet, maximum ratings)"],
    ["RDS(on)", "6 Ohm (datasheet, front page)"], ["Package", "SOT-23 (case 318, style 21)"]],
   ["Pin order is G, S, D (1, 2, 3) from the datasheet's pin assignment drawing: drain is pin 3 at the top of the drawing.",
    "At 170 mA and 6 Ohm RDS(on) it is for small loads only: LEDs, logic levels, small relays.",
    "The datasheet has no gate overvoltage rating beyond +/-20 V VGS and the ESD note (note 4): handle the gate pin carefully."],
   [S("onsemi BSS123LT1G datasheet (PDF, BSS123LT1/D Rev 13)", ONS + "bss123lt1-d.pdf", "pin assignment (1 Gate, 2 Source, 3 Drain), VDSS 100 V, ID 0.17 A, VGS +/-20 V, RDS(on) 6 Ohm")],
   SOT23_NOTE, "Switch a small load", "switch_bss123", GATE_SKETCH,
   wiring=[W("G", "D7", via="220 Ohm"), W("S", "GND_1")])

# ------------------------------------------------------------------ BSS84 (P-MOSFET, SOT-23, G-S-D)
mk("bss84", "BSS84 P-channel MOSFET (SOT-23)", "basic",
   "A small P-channel MOSFET in a SOT-23 package: -50 V and -0.13 A. Used as a high-side switch for low-current loads.",
   sot23_build("onsemi BSS84 P-channel enhancement MOSFET, SOT-23 (BSS84/D).", ["G", "S", "D"], "BSS84"),
   [pin("G", "Gate", "lead", "Pin 1. Pull it toward ground through a resistor to turn the high-side switch on.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The P-channel MOSFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "P-channel enhancement MOSFET, SOT-23"], ["Drain-source voltage", "-50 V (datasheet, features)"],
    ["Drain current", "-0.13 A (datasheet, features)"],
    ["RDS(on)", "10 Ohm at VGS = -5 V (datasheet, features)"], ["Package", "SOT-23-3 (case 318-08)"]],
   ["Pin order is G (1), S (2), D (3), from the datasheet's pin assignment: the drain is the pin at the top of the drawing.",
    "A P-channel switches high: pull the gate toward ground to turn it on. RDS(on) is specified at VGS = -5 V (datasheet, features): check that your drive reaches it.",
    "At 0.13 A it is for small loads only."],
   [S("onsemi BSS84 datasheet (PDF, BSS84/D Rev 5)", ONS + "bss84-d.pdf", "pin assignment (1 Gate, 2 Source, 3 Drain), VDS -50 V, ID -0.13 A, RDS(on) 10 Ohm at -5 V")],
   SOT23_NOTE, "High-side switch", "highside_bss84", """
// High-side switch: source to the supply, drain to the load.
// Pin D7 LOW pulls the gate low and turns the P-channel on; HIGH turns it off.
// Wiring: gate through a 220 Ohm resistor to D7. A 5 V gate drive is not enough for full on: check the datasheet's RDS(on) table.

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
""", wiring=[W("G", "D7", via="220 Ohm")])

# ------------------------------------------------------------------ Si2301HDS (P-MOSFET, SOT-23, G-S-D)
mk("si2301hds", "Si2301HDS P-channel MOSFET (SOT-23)", "basic",
   "A -20 V, -3.1 A P-channel MOSFET in a SOT-23 (TO-236) package from Vishay, sold as a load switch.",
   sot23_build("Vishay Si2301HDS P-channel 20 V MOSFET, SOT-23 (TO-236) (Document 61626, Rev A).", ["G", "S", "D"], "2301"),
   [pin("G", "Gate", "lead", "Pin 1. Pull it toward ground through a resistor to turn the high-side switch on.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The P-channel TrenchFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "P-channel TrenchFET, SOT-23 (TO-236)"], ["Drain-source voltage (VDS)", "-20 V (datasheet, absolute maximum ratings)"],
    ["Drain current, TC = 25 C", "-3.1 A (datasheet, absolute maximum ratings)"],
    ["Gate-source voltage", "+/-8 V (datasheet, absolute maximum ratings)"],
    ["RDS(on) max at VGS = -4.5 V", "0.112 Ohm (datasheet, product summary)"], ["Package", "SOT-23 (TO-236)"]],
   ["Pin order is G (1), S (2), D (3) on the top view in the datasheet. Gate is at the lower left.",
    "The gate is rated for only +/-8 V: never drive it above 8 V. A 5 V logic output is within the rating.",
    "The current figures depend on the board and temperature: the 3.1 A is at case temperature 25 C; at 70 C ambient it is lower."],
   [S("Vishay Si2301HDS datasheet (PDF, Document 61626 Rev A, 14-Oct-2024)", VI + "61626/si2301hds.pdf", "top view (1 G, 2 S, 3 D), VDS -20 V, VGS +/-8 V, ID -3.1 A (TC 25 C), RDS(on) max 0.112 Ohm at -4.5 V")],
   SOT23_NOTE, "High-side switch", "highside_si2301hds", """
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

