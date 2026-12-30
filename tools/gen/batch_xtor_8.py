"""Batch (transistors 8): a TO-92 N-channel MOSFET (BS107), two SOT-23 transistors (MMBTA05 NPN, MMBTA55 PNP) and a TO-92 PNP (MPS2907A).
Pin orders come from the datasheets' numbered pin lists. Model notes say which geometry is exact and which is approximate."""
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


NPN_SWITCH = """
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

# ------------------------------------------------------------------ BS107 (N-MOSFET, TO-92, D-G-S)
mk("bs107", "BS107 N-channel MOSFET (TO-92)", "basic",
   "A small N-channel MOSFET in a TO-92 case rated 200 V and 250 mA. Pin order is D-G-S, with the gate in the middle.",
   to92_build("onsemi BS107 N-channel MOSFET, TO-92 (BS107/D).", ["D", "G", "S"], "BS107"),
   [pin("D", "Drain", "lead", "Pin 1. The low side of the load goes here in a low-side switch.", ["pin 1"]),
    pin("G", "Gate", "lead", "Pin 2. Insulated gate. Put a series resistor (about 100 to 220 Ohm) in the gate lead.", ["pin 2"], warn=True),
    pin("S", "Source", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "N-channel MOSFET, TO-92"], ["Drain-source voltage (VDS)", "200 V (datasheet, maximum ratings)"],
    ["Drain current, continuous", "250 mA (datasheet, maximum ratings)"],
    ["Gate-source voltage, continuous", "+/-20 V (datasheet, maximum ratings)"]],
   ["Pin order is D, G, S (1, 2, 3) from the datasheet's pin list: the drain is pin 1 at the left, the gate is in the middle.",
    "At 250 mA it is for small loads and logic-level switching: an LED, a small relay coil, a buzzer.",
    "The gate is insulated: a series resistor limits the charge spikes from the Uno pin."],
   [S("onsemi BS107 datasheet (PDF, BS107/D)", ONS + "bs107-d.pdf", "pin list (1 DRAIN, 2 GATE, 3 SOURCE), VDS 200 V, ID 250 mA, VGS +/-20 V")],
   TO92_NOTE, "Switch an LED", "switch_bs107", """
// Pulse the gate from pin D7: on for one second, off for one second.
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

# ------------------------------------------------------------------ MMBTA05 (NPN, SOT-23, B-E-C)
mk("mmbta05", "MMBTA05 NPN transistor (SOT-23)", "basic",
   "A 60 V, 500 mA NPN general-purpose transistor in a SOT-23 package. Pin order is B-E-C.",
   sot23_build("onsemi MMBTA05LT1 / MMBTA06LT1 NPN transistor, SOT-23 (MMBTA05LT1/D).", ["B", "E", "C"], "A05"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN, SOT-23 (TO-236)"], ["Collector-emitter voltage (VCEO)", "60 V for MMBTA05 (datasheet, maximum ratings)"],
    ["Collector current, continuous", "500 mA (datasheet, maximum ratings)"]],
   ["Pin order is 1 Base, 2 Emitter, 3 Collector on the datasheet's pin list. The MMBTA06 is 80 V: check the suffix.",
    "The SOT-23 power limit is small: keep the load well below 500 mA.",
    "Use a base resistor; a bare base pin can overdrive the base."],
   [S("onsemi MMBTA05LT1 datasheet (PDF, MMBTA05LT1/D)", ONS + "mmbta05lt1-d.pdf", "pin list (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO 60 V (MMBTA05), IC 500 mA")],
   SOT23_NOTE, "Switch an LED", "switch_mmbta05", NPN_SWITCH,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ MMBTA55 (PNP, SOT-23, B-E-C)
mk("mmbta55", "MMBTA55 PNP transistor (SOT-23)", "basic",
   "A -60 V, -500 mA PNP general-purpose transistor in a SOT-23 package: the PNP partner of the MMBTA05. Pin order is B-E-C.",
   sot23_build("onsemi MMBTA55LT1 / MMBTA56LT1 PNP transistor, SOT-23 (MMBTA55LT1/D).", ["B", "E", "C"], "A55"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a resistor to switch on.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The PNP chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "PNP, SOT-23 (TO-236)"], ["Collector-emitter voltage (VCEO)", "-60 V for MMBTA55 (datasheet, maximum ratings)"],
    ["Collector current, continuous", "-500 mA (datasheet, maximum ratings)"]],
   ["Pin order is 1 Base, 2 Emitter, 3 Collector on the datasheet's pin list. The MMBTA56 is -80 V: check the suffix.",
    "A PNP is a high-side switch: pull the base toward ground to turn the load on.",
    "Keep the load well below 500 mA on the small SOT-23 package."],
   [S("onsemi MMBTA55LT1 datasheet (PDF, MMBTA55LT1/D)", ONS + "mmbta55lt1-d.pdf", "pin list (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO -60 V (MMBTA55), IC -500 mA")],
   SOT23_NOTE, "High-side switch", "highside_mmbta55", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ MPS2907A (PNP, TO-92, E-B-C)
mk("mps2907a", "MPS2907A PNP transistor (TO-92)", "basic",
   "A general-purpose PNP in a TO-92 case: -60 V and -600 mA, with 625 mW dissipation. Pin order is E-B-C.",
   to92_build("onsemi MPS2907A PNP general purpose transistor, TO-92 (MPS2907A/D).", ["E", "B", "C"], "MPS2907A"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. Pull it toward ground through a resistor to switch on.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "-60 V (datasheet, maximum ratings)"],
    ["Collector current, continuous", "-600 mA (datasheet, maximum ratings)"],
    ["Total device dissipation at TA = 25 C", "625 mW (datasheet, maximum ratings)"]],
   ["Pin order is E-B-C (1 Emitter, 2 Base, 3 Collector). It is not the C-B-E of the BC546.",
    "A PNP is a high-side switch: pull the base low to turn the load on.",
    "Always use a base resistor."],
   [S("onsemi MPS2907A datasheet (PDF, MPS2907A/D)", ONS + "mps2907a-d.pdf", "pin list (1 Emitter, 2 Base, 3 Collector), VCEO -60 V, IC -600 mA, PD 625 mW")],
   TO92_NOTE, "High-side switch", "highside_mps2907a", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])
