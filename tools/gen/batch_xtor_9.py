"""Batch (transistors 9): Fairchild-era KSC/KSP (TO-92) and KST (SOT-23) small-signal transistors, plus NDS356AP (SOT-23 P-channel MOSFET).
Pin orders come from the datasheets' numbered pin lists (KSC945, KSP2907A, KSP92, KST2222A, KST2907A, KST4401, KST5401, KST5551).
NDS356AP's drawing has no printed pin numbers: 1 G, 2 S, 3 D follows the usual SOT-23 layout (drawing: G lower left, S lower right, D top)."""
from common import S, pin, part, emit, UNO

ONS = "https://www.onsemi.com/download/data-sheet/pdf/"
TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order and ratings follow the datasheet named in sources. Body size and marking are approximate."
SOT23_NOTE = "Body and lead layout is a simplified SOT-23 (3 leads: two on one side, one on the other), not a KiCad footprint. Pin order follows the datasheet named in sources; the body size is approximate."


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


def npn_sketch(name):
    return f"""
// Switch a load from pin D7: on for one second, off for one second.
// Wiring: base through a 1 kOhm resistor to D7; emitter to GND. The load sits between its supply and the collector.

const int CTRL = 7;

void setup() {{
  pinMode(CTRL, OUTPUT);
}}

void loop() {{
  digitalWrite(CTRL, HIGH);
  delay(1000);
  digitalWrite(CTRL, LOW);
  delay(1000);
}}
"""


PNP_HIGH = """
// High-side switch: the emitter goes to the supply, the collector to the load.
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

# ------------------------------------------------------------------ KSC945 (NPN, TO-92, E-C-B)
mk("ksc945", "KSC945 NPN transistor (TO-92)", "basic",
   "A small-signal NPN in a TO-92 case: 50 V and 150 mA. Pin order is E-C-B, the reverse of the BC546's C-B-E.",
   to92_build("onsemi / Fairchild KSC945 NPN transistor, TO-92 (KSC945/D).", ["E", "C", "B"], "KSC945"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The low side of the load goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. The control input, through a resistor.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage", "50 V (datasheet, maximum ratings)"],
    ["Collector current", "150 mA (datasheet, maximum ratings)"]],
   ["Pin order is E-C-B (1 Emitter, 2 Collector, 3 Base). Do not copy a C-B-E wiring onto it.",
    "The 150 mA rating is small: keep LEDs and relays within it.",
    "Always use a base resistor."],
   [S("onsemi KSC945 datasheet (PDF, KSC945/D)", ONS + "ksc945-d.pdf", "pin list (1 Emitter, 2 Collector, 3 Base), VCEO 50 V, IC 150 mA")],
   TO92_NOTE, "Switch an LED", "switch_ksc945", npn_sketch("switch_ksc945"),
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ KSP2907A (PNP, TO-92, E-C-B)
mk("ksp2907a", "KSP2907A PNP transistor (TO-92)", "basic",
   "A general-purpose PNP in a TO-92 case: -60 V and -600 mA. Pin order is E-C-B. The -C suffix on the part number means center collector, which has a different pin order.",
   to92_build("onsemi KSP2907A PNP general purpose transistor, TO-92 (KSP2907A/D).", ["E", "C", "B"], "KSP2907A"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The load's high side goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. Pull it toward ground through a resistor to switch on.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "-60 V (datasheet)"],
    ["Collector current", "-600 mA (datasheet, maximum ratings)"]],
   ["Pin order is E-C-B (1 Emitter, 2 Collector, 3 Base). The MPS2907A is E-B-C: check the package before you wire it.",
    "A PNP is a high-side switch: pull the base low to turn the load on.",
    "Always use a base resistor."],
   [S("onsemi KSP2907A datasheet (PDF, KSP2907A/D)", ONS + "ksp2907a-d.pdf", "pin list (1 Emitter, 2 Collector, 3 Base), VCEO -60 V, IC -600 mA")],
   TO92_NOTE, "High-side switch", "highside_ksp2907a", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ KSP92 (PNP high voltage, TO-92, E-B-C)
mk("ksp92", "KSP92 PNP high-voltage transistor (TO-92)", "basic",
   "A PNP high-voltage transistor in a TO-92 case: -300 V and -500 mA, for high-voltage small-signal stages. Pin order is E-B-C.",
   to92_build("onsemi KSP92 PNP high voltage transistor, TO-92 (KSP92/D).", ["E", "B", "C"], "KSP92"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. Pull it toward ground through a resistor to switch on.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP high-voltage, TO-92"], ["Collector-emitter voltage", "-300 V (datasheet, maximum ratings)"],
    ["Collector current", "-500 mA (datasheet, maximum ratings)"]],
   ["Pin order is E-B-C (1 Emitter, 2 Base, 3 Collector).",
    "The 300 V rating is for the collector-emitter voltage: the base-emitter drive is still a small-signal input.",
    "Keep the collector current well under 500 mA and use a base resistor."],
   [S("onsemi KSP92 datasheet (PDF, KSP92/D)", ONS + "ksp92-d.pdf", "pin list (1 Emitter, 2 Base, 3 Collector), VCEO -300 V, IC -500 mA")],
   TO92_NOTE, "High-side switch", "highside_ksp92", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ KST2222A (NPN, SOT-23, B-E-C)
mk("kst2222a", "KST2222A NPN transistor (SOT-23)", "basic",
   "A 40 V, 600 mA NPN in a SOT-23 package: the surface-mount 2N2222A-type switch. Pin order is B-E-C.",
   sot23_build("Fairchild / onsemi KST2222A NPN transistor, SOT-23 (KST2222A/D).", ["B", "E", "C"], "KST2222A"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN, SOT-23"], ["Collector-emitter voltage", "40 V (datasheet, maximum ratings)"],
    ["Collector current", "600 mA (datasheet, maximum ratings)"]],
   ["Pin order is B-E-C on the SOT-23. The TO-92 2N2222A is E-B-C: do not copy a wiring between the two packages.",
    "Keep the load within the power limit of the small SOT-23 package."],
   [S("onsemi KST2222A datasheet (PDF, KST2222A/D)", ONS + "kst2222a-d.pdf", "pin list (1 Base, 2 Emitter, 3 Collector), VCEO 40 V, IC 600 mA")],
   SOT23_NOTE, "Switch an LED", "switch_kst2222a", npn_sketch("switch_kst2222a"),
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ KST2907A (PNP, SOT-23, B-E-C)
mk("kst2907a", "KST2907A PNP transistor (SOT-23)", "basic",
   "A -60 V, -600 mA PNP in a SOT-23 package: the surface-mount partner of the KST2222A. Pin order is B-E-C.",
   sot23_build("Fairchild / onsemi KST2907A PNP transistor, SOT-23 (KST2907A/D).", ["B", "E", "C"], "KST2907A"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a resistor to switch on.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The PNP chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "PNP, SOT-23"], ["Collector-emitter voltage", "-60 V (datasheet, maximum ratings)"],
    ["Collector current", "-600 mA (datasheet, maximum ratings)"]],
   ["Pin order is B-E-C on the SOT-23, the same as the MMBT2907A.",
    "A PNP is a high-side switch: pull the base toward ground to turn the load on.",
    "Keep the load within the power limit of the small SOT-23 package."],
   [S("onsemi KST2907A datasheet (PDF, KST2907A/D)", ONS + "kst2907a-d.pdf", "pin list (1 Base, 2 Emitter, 3 Collector), VCEO -60 V, IC -600 mA")],
   SOT23_NOTE, "High-side switch", "highside_kst2907a", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ KST4401 (NPN, SOT-23, B-E-C)
mk("kst4401", "KST4401 NPN transistor (SOT-23)", "basic",
   "A 40 V, 600 mA NPN switching transistor in a SOT-23 package. Pin order is B-E-C.",
   sot23_build("Fairchild / onsemi KST4401 NPN transistor, SOT-23 (KST4401/D).", ["B", "E", "C"], "KST4401"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN, SOT-23"], ["Collector-emitter voltage", "40 V (datasheet, maximum ratings)"],
    ["Collector current", "600 mA (datasheet, maximum ratings)"]],
   ["Pin order is B-E-C on the SOT-23. The TO-92 2N4401 is E-B-C.",
    "Keep the load within the power limit of the small SOT-23 package."],
   [S("onsemi KST4401 datasheet (PDF, KST4401/D)", ONS + "kst4401-d.pdf", "pin list (1 Base, 2 Emitter, 3 Collector), VCEO 40 V, IC 600 mA")],
   SOT23_NOTE, "Switch an LED", "switch_kst4401", npn_sketch("switch_kst4401"),
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ KST5401 (PNP high voltage, SOT-23, B-E-C)
mk("kst5401", "KST5401 PNP high-voltage transistor (SOT-23)", "basic",
   "A -150 V, -500 mA PNP in a SOT-23 package for high-voltage small-signal use. Pin order is B-E-C.",
   sot23_build("Fairchild / onsemi KST5401 PNP high voltage transistor, SOT-23 (KST5401/D).", ["B", "E", "C"], "KST5401"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a resistor to switch on.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The PNP chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "PNP high-voltage, SOT-23"], ["Collector-emitter voltage", "-150 V (datasheet, maximum ratings)"],
    ["Collector current", "-500 mA (datasheet, maximum ratings)"]],
   ["Pin order is B-E-C on the SOT-23. The MMBT5401 (same type, onsemi naming) is also B-E-C on its drawing.",
    "A PNP is a high-side switch: pull the base toward ground to turn the load on.",
    "Keep the load within the power limit of the small SOT-23 package."],
   [S("onsemi KST5401 datasheet (PDF, KST5401/D)", ONS + "kst5401-d.pdf", "pin list (1 Base, 2 Emitter, 3 Collector), VCEO -150 V, IC -500 mA")],
   SOT23_NOTE, "High-side switch", "highside_kst5401", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ KST5551 (NPN high voltage, SOT-23, B-E-C)
mk("kst5551", "KST5551 NPN high-voltage transistor (SOT-23)", "basic",
   "A 160 V, 600 mA NPN in a SOT-23 package for high-voltage small-signal switching. Pin order is B-E-C.",
   sot23_build("Fairchild / onsemi KST5551 NPN high voltage transistor, SOT-23 (KST5551/D).", ["B", "E", "C"], "KST5551"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN high-voltage, SOT-23"], ["Collector-emitter voltage", "160 V (datasheet, maximum ratings)"],
    ["Collector current", "600 mA (datasheet, maximum ratings)"]],
   ["Pin order is B-E-C on the SOT-23. The TO-92 2N5551 is E-B-C.",
    "The 160 V rating is the collector-emitter voltage; the power limit of the SOT-23 package is still small."],
   [S("onsemi KST5551 datasheet (PDF, KST5551/D)", ONS + "kst5551-d.pdf", "pin list (1 Base, 2 Emitter, 3 Collector), VCEO 160 V, IC 600 mA")],
   SOT23_NOTE, "Switch an LED", "switch_kst5551", npn_sketch("switch_kst5551"),
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ NDS356AP (P-MOSFET, SOT-23, G-S-D)
mk("nds356ap", "NDS356AP P-channel MOSFET (SOT-23)", "basic",
   "A -30 V, -1.1 A logic-level P-channel MOSFET in a SOT-23 (SuperSOT-3) package from onsemi, for high-side switching.",
   sot23_build("onsemi NDS356AP P-channel logic level MOSFET, SuperSOT-3 (NDS356AP/D Rev 3).", ["G", "S", "D"], "356AP"),
   [pin("G", "Gate", "lead", "Pin 1. Pull it toward ground through a resistor to turn the high-side switch on.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The P-channel MOSFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "P-channel logic level, SOT-23 (SuperSOT-3)"], ["Drain-source voltage (VDSS)", "-30 V (datasheet, absolute maximum ratings)"],
    ["Continuous drain current", "-1.1 A (datasheet, absolute maximum ratings)"],
    ["Gate-source voltage", "+/-20 V (datasheet, absolute maximum ratings)"],
    ["RDS(on)", "0.3 Ohm at VGS = -4.5 V; 0.2 Ohm at VGS = -10 V (datasheet, features)"]],
   ["The drawing shows G at the lower left, S at the lower right and D at the top, with no printed pin numbers: 1 G, 2 S, 3 D follows the usual SOT-23 layout.",
    "Pull the gate toward ground to turn it on. RDS(on) is specified at VGS = -4.5 V and -10 V (datasheet): check that your gate drive reaches -4.5 V relative to the source.",
    "At 1.1 A it is for small loads only."],
   [S("onsemi NDS356AP datasheet (PDF, NDS356AP/D Rev 3)", ONS + "nds356ap-d.pdf", "package drawing (G lower left, S lower right, D top), VDSS -30 V, ID -1.1 A, RDS(on) 0.3 Ohm at -4.5 V")],
   SOT23_NOTE, "High-side switch", "highside_nds356ap", """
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
