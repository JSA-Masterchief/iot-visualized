"""Batch (transistors 7): general-purpose TO-92 transistors (PN2222, SS8050, SS8550) and a SOT-23 digital-FET N-channel MOSFET (FDV301N).
Pin orders come from the datasheets' numbered pin lists (TO-92) and from the pin drawing (FDV301N, which has no printed pin numbers:
its layout is the usual SOT-23 one, numbered 1 G, 2 S, 3 D). Model notes say which geometry is exact and which is approximate."""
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

# ------------------------------------------------------------------ PN2222 (NPN, TO-92, E-B-C)
mk("pn2222", "PN2222 NPN transistor (TO-92)", "basic",
   "The general-purpose NPN of the 2N2222 family in a TO-92 case: 30 V and 600 mA. Pin order is E-B-C, the reverse of the BC546's C-B-E.",
   to92_build("onsemi PN2222 general purpose NPN transistor, TO-92 (PN2222/D).", ["E", "B", "C"], "PN2222"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "30 V (datasheet, maximum ratings)"],
    ["Collector current", "600 mA (datasheet, maximum ratings)"],
    ["Collector power dissipation (PC)", "625 mW (datasheet, maximum ratings)"], ["Package", "TO-92"]],
   ["Pin order is E-B-C (1 Emitter, 2 Base, 3 Collector). The BC546 and BC548 are C-B-E: check the pin order before you copy a wiring.",
    "The PN2222A is a separate part with its own datasheet and ratings: do not assume the 30 V figure applies to it.",
    "Always use a base resistor."],
   [S("onsemi PN2222 datasheet (PDF, PN2222/D)", ONS + "pn2222-d.pdf", "pin list (1 Emitter, 2 Base, 3 Collector), VCEO 30 V, IC 600 mA, PC 625 mW")],
   TO92_NOTE, "Switch an LED", "switch_pn2222", NPN_SWITCH,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ SS8050 (NPN, TO-92, E-B-C)
mk("ss8050", "SS8050 NPN transistor (TO-92)", "basic",
   "A general-purpose NPN in a TO-92 case, rated 25 V and 1.5 A: a common low-cost switch for lamps, small relays and buzzers. Pin order is E-B-C.",
   to92_build("onsemi SS8050 NPN general purpose transistor, TO-92 CASE 135AR (SS8050/D).", ["E", "B", "C"], "SS8050"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "25 V (datasheet, maximum ratings)"],
    ["Collector current", "1.5 A (datasheet, maximum ratings)"], ["Package", "TO-92 (case 135AR)"]],
   ["Pin order is E-B-C (1 Emitter, 2 Base, 3 Collector) from the datasheet's pin list. The SS8550 PNP has the same order.",
    "1.5 A is the collector rating; the base needs enough current to saturate it, so use a base resistor sized for the load.",
    "Check the total power dissipation for your load: the TO-92 case is small."],
   [S("onsemi SS8050 datasheet (PDF, SS8050/D)", ONS + "ss8050-d.pdf", "pin list (1 Emitter, 2 Base, 3 Collector), VCEO 25 V, IC 1.5 A")],
   TO92_NOTE, "Switch a relay or buzzer", "switch_ss8050", NPN_SWITCH,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ SS8550 (PNP, TO-92, E-B-C)
mk("ss8550", "SS8550 PNP transistor (TO-92)", "basic",
   "The PNP partner of the SS8050: -25 V and -1.5 A in a TO-92 case. Used as a high-side switch. Pin order is E-B-C.",
   to92_build("onsemi SS8550 PNP general purpose transistor, TO-92 CASE 135AR (SS8550/D).", ["E", "B", "C"], "SS8550"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. Pull it toward ground through a resistor to switch on.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "-25 V (datasheet, maximum ratings)"],
    ["Collector current", "-1.5 A (datasheet, maximum ratings)"], ["Package", "TO-92 (case 135AR)"]],
   ["Pin order is E-B-C (1 Emitter, 2 Base, 3 Collector): the same as the SS8050, but it is a PNP. Do not copy an NPN wiring onto it.",
    "A PNP is a high-side switch: pull the base low to turn the load on.",
    "Use a base resistor sized for the load current."],
   [S("onsemi SS8550 datasheet (PDF, SS8550/D)", ONS + "ss8550-d.pdf", "pin list (1 Emitter, 2 Base, 3 Collector), VCEO -25 V, IC -1.5 A")],
   TO92_NOTE, "High-side switch", "highside_ss8550", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ FDV301N (N-MOSFET, SOT-23, G-S-D)
mk("fdv301n", "FDV301N N-channel digital FET (SOT-23)", "basic",
   "A 25 V, 0.22 A logic-level N-channel FET in a SOT-23 package, made to replace a bias-resistor NPN in digital circuits. Gate drive down to 3 V.",
   sot23_build("onsemi FDV301N digital FET, N-channel, SOT-23 (FDV301N/D Rev 10).", ["G", "S", "D"], "301N"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated gate: drive it directly from a logic output. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The N-channel logic-level FET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "N-channel logic level, SOT-23"], ["Drain-source voltage", "25 V (datasheet, features)"],
    ["Continuous drain current", "0.22 A; 0.5 A peak (datasheet, features)"],
    ["RDS(on)", "4 Ohm at VGS = 4.5 V; 5 Ohm at VGS = 2.7 V (datasheet, features)"],
    ["Gate threshold", "VGS(th) below 1.06 V (datasheet, features)"]],
   ["Pin order is G, S, D: the datasheet's drawing has G at the lower left, S at the lower right and D at the top. The drawing shows no printed numbers: 1 G, 2 S, 3 D follows the usual SOT-23 layout.",
    "At 0.22 A it is for logic-level switching and small loads, not relays or motors.",
    "Its datasheet points out that it replaces several bias-resistor transistors: check the gate drive for your circuit against the RDS(on) numbers."],
   [S("onsemi FDV301N datasheet (PDF, FDV301N/D Rev 10)", ONS + "fdv301n-d.pdf", "package drawing (G lower left, S lower right, D top), 25 V, 0.22 A continuous, RDS(on) 4 Ohm at 4.5 V")],
   SOT23_NOTE, "Switch a small load", "switch_fdv301n", """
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
