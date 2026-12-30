"""Batch (transistors 6): TO-92 small-signal transistors (2N6517, KSA1015, KSC1815), SOT-23 switching transistors (MMBT4401, MMBT5401),
a TO-220 complementary power transistor (MJE2955T) and a SOT-23 N-channel MOSFET (NDS355AN).
Pin orders are read from the datasheets' pin figures or pin lists (rendered and checked). Model notes say which geometry is exact and which is approximate."""
from common import S, pin, part, emit, UNO

ONS = "https://www.onsemi.com/download/data-sheet/pdf/"
TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order and ratings follow the datasheet named in sources. Body size and marking are approximate."
SOT23_NOTE = "Body and lead layout is a simplified SOT-23 (3 leads: two on one side, one on the other), not a KiCad footprint. Pin order follows the datasheet named in sources; the body size is approximate."
TO220_NOTE = "Outline and lead spacing follow KiCad's TO-220-3 footprint; pin order follows the datasheet named in sources. Tab height and marking are approximate."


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

GATE_NDS = """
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
"""

# ------------------------------------------------------------------ 2N6517 (NPN high voltage, TO-92, E-B-C)
mk("2n6517", "2N6517 NPN high-voltage transistor (TO-92)", "basic",
   "A 350 V NPN transistor in a TO-92 case with a 500 mA collector current rating. Pin order is E-B-C (the 2N6517C variant has a center collector).",
   to92_build("onsemi 2N6517 NPN epitaxial silicon transistor, TO-92 (2N6517/D).", ["E", "B", "C"], "2N6517"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "350 V for 2N6517 (datasheet, maximum ratings)"],
    ["Collector current, continuous", "500 mA (datasheet, maximum ratings)"],
    ["Collector power dissipation (PC)", "625 mW (datasheet, maximum ratings)"], ["Package", "TO-92 (case 135AN)"]],
   ["Pin order is E-B-C (1 Emitter, 2 Base, 3 Collector) from the datasheet's marking diagram. The -C suffix on the part number means center collector: a different pin order.",
    "The 350 V rating is for the collector-emitter voltage, not for a logic-level input.",
    "Always use a base resistor."],
   [S("onsemi 2N6517 datasheet (PDF, 2N6517/D Rev 4)", ONS + "2n6517-d.pdf", "pin list (1 Emitter, 2 Base, 3 Collector), VCEO 350 V, IC 500 mA, PC 625 mW")],
   TO92_NOTE, "Switch an LED", "switch_2n6517", NPN_SWITCH,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ KSA1015 (PNP, TO-92, E-C-B)
mk("ksa1015", "KSA1015 PNP transistor (TO-92)", "basic",
   "A low-frequency PNP amplifier and switch in a TO-92 case, with -50 V and -150 mA ratings. Its complement is the KSC1815. Pin order is E-C-B.",
   to92_build("onsemi KSA1015 PNP epitaxial silicon transistor, TO-92 (KSA1015/D).", ["E", "C", "B"], "KSA1015"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The load's high side goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. Pull it toward ground through a resistor to switch on.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "-50 V (datasheet, maximum ratings)"],
    ["Collector current", "-150 mA (datasheet, maximum ratings)"],
    ["Total device dissipation", "400 mW (datasheet, thermal characteristics, FR-4 PCB)"], ["Package", "TO-92 3L (case 135AR, leadformed shown)"]],
   ["Pin order is E-C-B (1 Emitter, 2 Collector, 3 Base). It is not the C-B-E of the BC327.",
    "A PNP is a high-side switch: pull the base low to turn the load on.",
    "The 150 mA rating is small: keep LEDs and relays within it."],
   [S("onsemi KSA1015 datasheet (PDF, KSA1015/D Rev 2002)", ONS + "ksa1015-d.pdf", "pin list (1 Emitter, 2 Collector, 3 Base), VCEO -50 V, IC -150 mA, PD 400 mW")],
   TO92_NOTE, "High-side switch", "highside_ksa1015", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ KSC1815 (NPN, TO-92, E-C-B)
mk("ksc1815", "KSC1815 NPN transistor (TO-92)", "basic",
   "A low-frequency NPN amplifier and switch in a TO-92 case, with 50 V and 150 mA ratings. Its complement is the KSA1015. Pin order is E-C-B.",
   to92_build("onsemi KSC1815 NPN epitaxial silicon transistor, TO-92 (KSC1815/D).", ["E", "C", "B"], "KSC1815"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The low side of the load goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. The control input, through a resistor.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "50 V (datasheet, maximum ratings)"],
    ["Collector current", "150 mA (datasheet, maximum ratings)"],
    ["Total device dissipation", "400 mW (datasheet, thermal characteristics, FR-4 PCB)"], ["Package", "TO-92 3L (case 135AR, leadformed shown)"]],
   ["Pin order is E-C-B (1 Emitter, 2 Collector, 3 Base). It is not the C-B-E of the BC546.",
    "The 150 mA rating is small: keep LEDs and relays within it.",
    "Always use a base resistor."],
   [S("onsemi KSC1815 datasheet (PDF, KSC1815/D Rev 4)", ONS + "ksc1815-d.pdf", "pin list (1 Emitter, 2 Collector, 3 Base), VCEO 50 V, IC 150 mA, PD 400 mW")],
   TO92_NOTE, "Switch an LED", "switch_ksc1815", NPN_SWITCH,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ MMBT4401 (NPN, SOT-23, B-E-C)
mk("mmbt4401", "MMBT4401 NPN switching transistor (SOT-23)", "basic",
   "A 40 V, 600 mA NPN switching transistor in a SOT-23 package. Pin order is B-E-C, the SOT-23 layout of the 2N4401.",
   sot23_build("onsemi MMBT4401LT1 NPN switching transistor, SOT-23 (MMBT4401LT1/D).", ["B", "E", "C"], "4401"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN switching, SOT-23 (TO-236)"], ["Collector-emitter voltage (VCEO)", "40 V (datasheet, maximum ratings)"],
    ["Collector current, continuous", "600 mA (datasheet, maximum ratings)"],
    ["Peak collector current", "900 mA (datasheet, maximum ratings)"],
    ["Total device dissipation, FR-5 board", "225 mW at TA = 25 C (datasheet, thermal characteristics)"]],
   ["Pin order is B-E-C on the datasheet's drawing (1 BASE, 2 EMITTER, 3 COLLECTOR). The TO-92 2N4401 is E-B-C: do not copy a wiring between them.",
    "Keep the power within 225 mW on FR-5: a 600 mA load at full collector voltage exceeds it.",
    "Use a base resistor; a bare base pin can overdrive the base."],
   [S("onsemi MMBT4401LT1 datasheet (PDF, MMBT4401LT1/D Rev 13)", ONS + "mmbt4401lt1-d.pdf", "pin drawing (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO 40 V, IC 600 mA, PD 225 mW")],
   SOT23_NOTE, "Switch an LED", "switch_mmbt4401", NPN_SWITCH,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ MMBT5401 (PNP high voltage, SOT-23, B-E-C)
mk("mmbt5401", "MMBT5401 PNP high-voltage transistor (SOT-23)", "basic",
   "A -150 V, -500 mA PNP transistor in a SOT-23 package for high-voltage small-signal switching. Pin order is B-E-C.",
   sot23_build("onsemi MMBT5401LT1 PNP high-voltage transistor, SOT-23 (MMBT5401LT1/D).", ["B", "E", "C"], "5401"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a resistor to switch on.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The PNP chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "PNP high-voltage, SOT-23 (TO-236)"], ["Collector-emitter voltage (VCEO)", "-150 V (datasheet, maximum ratings)"],
    ["Collector current, continuous", "-500 mA (datasheet, maximum ratings)"],
    ["Total device dissipation, FR-5 board", "225 mW at TA = 25 C (datasheet, thermal characteristics)"]],
   ["Pin order is B-E-C on the datasheet's drawing (1 BASE, 2 EMITTER, 3 COLLECTOR).",
    "A PNP is a high-side switch: pull the base toward ground to turn the load on.",
    "The power limit is 225 mW on FR-5: keep the load small."],
   [S("onsemi MMBT5401LT1 datasheet (PDF, MMBT5401LT1/D Rev 16)", ONS + "mmbt5401lt1-d.pdf", "pin drawing (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO -150 V, IC -500 mA, PD 225 mW")],
   SOT23_NOTE, "High-side switch", "highside_mmbt5401", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ MJE2955T (PNP, TO-220, B-C-E)
mk("mje2955t", "MJE2955T PNP power transistor (TO-220)", "basic",
   "A 60 V, 10 A PNP power transistor in a TO-220 case: the complement of the MJE3055T. Pin order is B-C-E, with the collector also on the tab.",
   to220_build("onsemi MJE2955T / MJE3055T complementary power transistors, TO-220 (MJE2955T/D).", ["B", "C", "E"], "MJE2955T"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a base resistor to switch on.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab (the collector). The load's high side goes here in a high-side switch.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To the positive supply in a high-side switch.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "The PNP power transistor die. Collector on the back, connected to the tab.")],
   [["Type", "PNP, TO-220 (case 221A-09)"], ["Collector-emitter voltage (VCEO)", "60 V (datasheet, maximum ratings)"],
    ["Collector current", "10 A (datasheet, maximum ratings)"], ["Base current", "6 A (datasheet, maximum ratings)"],
    ["Total device dissipation at TC = 25 C", "75 W (datasheet, maximum ratings)"]],
   ["Pin order is B, C, E (1, 2, 3); pin 4 is the tab, also the collector. The datasheet's figure marks COLLECTOR 2, 4.",
    "A PNP is a high-side switch: a base held near the emitter keeps it off.",
    "The tab is the collector: insulate it from any grounded heatsink."],
   [S("onsemi MJE2955T datasheet (PDF, MJE2955T/D Rev 13)", ONS + "mje2955t-d.pdf", "pin figure (1 BASE, COLLECTOR 2 and 4, EMITTER 3), VCEO 60 V, IC 10 A, PD 75 W")],
   TO220_NOTE, "High-side switch", "highside_mje2955t", PNP_HIGH,
   wiring=[W("B", "D7", via="1 kOhm")], camera=(30, 26, 44))

# ------------------------------------------------------------------ NDS355AN (N-MOSFET, SOT-23, G-S-D)
mk("nds355an", "NDS355AN N-channel MOSFET (SOT-23)", "basic",
   "A 30 V, 1.7 A logic-level N-channel MOSFET in a SOT-23 (SuperSOT-3) package from onsemi, with RDS(on) of 0.085 Ohm at 10 V.",
   sot23_build("onsemi NDS355AN logic-level N-channel MOSFET, SOT-23 (SuperSOT-3) (NDS355AN/D).", ["G", "S", "D"], "355AN"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated gate. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("S", "Source", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("D", "Drain", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The N-channel MOSFET chip. Pin 1 is the gate, at the lower left.")],
   [["Type", "N-channel logic level, SOT-23 (SuperSOT-3)"], ["Drain-source voltage (VDSS)", "30 V (datasheet, absolute maximum ratings)"],
    ["Continuous drain current", "1.7 A (datasheet, absolute maximum ratings)"],
    ["Gate-source voltage", "+/-20 V (datasheet, absolute maximum ratings)"],
    ["RDS(on)", "0.125 Ohm at VGS = 4.5 V; 0.085 Ohm at VGS = 10 V (datasheet, features)"]],
   ["Pin order is G, S, D: the datasheet's drawing has G at the lower left, S at the lower right and D at the top.",
    "The drawing shows no printed pin numbers: the numbering 1 G, 2 S, 3 D follows the usual SOT-23 layout.",
    "At 1.7 A it is for small loads: LEDs, logic-level switches, small relays."],
   [S("onsemi NDS355AN datasheet (PDF, NDS355AN/D Rev 5)", ONS + "nds355an-d.pdf", "package drawing (G lower left, S lower right, D top), VDSS 30 V, ID 1.7 A, VGS +/-20 V, RDS(on) 0.085 Ohm at 10 V")],
   SOT23_NOTE, "Switch a small load", "switch_nds355an", GATE_NDS,
   wiring=[W("G", "D7", via="220 Ohm"), W("S", "GND_1")])
