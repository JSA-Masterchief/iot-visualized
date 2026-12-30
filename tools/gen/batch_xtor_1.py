"""Batch (transistors 1): BJTs in TO-92 and SOT-23, MOSFETs in TO-220, a 4-pin optocoupler and a TO-220 triac.
Pin orders come from the datasheet text named in each part's sources (figure labels or pinning tables).
Model notes say which geometry is exact (KiCad footprint or package family) and which is approximate."""
from common import S, pin, part, kicad, emit, UNO
import textwrap

ONS = "https://www.onsemi.com/download/data-sheet/pdf/"
VI = "https://www.vishay.com/docs/"
IFX = "https://www.infineon.com/dgdl/"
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


def dip4_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. Package geometry: KiCad Package_DIP DIP-4_W7.62mm (2.54 mm pitch, rows 7.62 mm apart).
    Pins 1 and 2 on the left (top to bottom), 3 and 4 on the right (bottom to top)."""
    import kit, fam
    kit.start()
    fam.dip({pins!r}, {label!r}, "", wide=False)
    kit.export()
    '''


# ------------------------------------------------------------------ BC546 (NPN, TO-92, C-B-E)
mk("bc546", "BC546 NPN transistor", "basic",
   "A small NPN for switching or amplifying up to 100 mA. Same family as the BC547 and BC548; the BC546 has the highest collector-emitter voltage of the three at 65 V.",
   to92_build("onsemi BC546 / BC547 / BC548 amplifier transistor, TO-92 (BC546/D).", ["C", "B", "E"], "BC546"),
   [pin("C", "Collector", "lead", "Pin 1. The low side of the load goes here.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor (4.7 kOhm from a 5 V pin is typical for 10 to 20 mA loads).", ["pin 2"], warn=True),
    pin("E", "Emitter", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "65 V for BC546 (datasheet, maximum ratings table)"],
    ["Collector current, continuous", "100 mA (datasheet, maximum ratings table)"],
    ["Total device dissipation at 25 C", "625 mW (datasheet, maximum ratings table)"], ["Package", "TO-92"]],
   ["Pin order is C-B-E. The PN2222A and KSP2222A are E-B-C: swapping them is the classic mistake.",
    "Always use a base resistor. The base is a diode junction and a bare pin can overdrive it.",
    "100 mA is the limit: fine for an LED or a small relay, not a motor."],
   [S("onsemi BC546 / BC547 / BC548 datasheet (PDF, BC546/D)", ONS + "bc546-d.pdf", "pin order (figure: COLLECTOR 1, BASE 2, EMITTER 3), VCEO 65 V, IC 100 mA, PD 625 mW")],
   TO92_NOTE, "Switch an LED or relay", "switch_bc546", """
// Switch a load from pin D7: on for one second, off for one second.
// Wiring: base through a 4.7 kOhm resistor to D7; emitter to GND. The load sits between its supply and the collector.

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

# ------------------------------------------------------------------ BC636 (PNP, TO-92, E-C-B)
mk("bc636", "BC636 PNP transistor", "basic",
   "A PNP for switching the supply side of a load up to 1 A. Its pin order is different from the NPN BC546: E-C-B.",
   to92_build("onsemi BC636 PNP epitaxial silicon transistor, TO-92 (BC636/D).", ["E", "C", "B"], "BC636"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The load's high side goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. Pull it toward ground through a resistor to switch on.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "-45 V (datasheet, absolute maximum ratings)"],
    ["Collector current", "-1 A (datasheet, absolute maximum ratings); -1.5 A peak"],
    ["Power", "1 W (datasheet, thermal characteristics, with the stated PCB)"], ["Package", "TO-92-3"]],
   ["Pin order is E-C-B, not the C-B-E of the BC546. Check the pin order before you copy a wiring from another part.",
    "A PNP is a high-side switch: a base held near the emitter keeps it off, so pull the base low to turn the load on.",
    "Always use a base resistor."],
   [S("onsemi BC636 datasheet (PDF, BC636/D)", ONS + "bc636-d.pdf", "pin order (figure: 1 Emitter, 2 Collector, 3 Base), VCEO -45 V, IC -1 A, IC peak -1.5 A, PD 1 W")],
   TO92_NOTE, "High-side switch", "highside_bc636", """
// High-side switch: the PNP's emitter goes to the supply, its collector to the load.
// Pin D7 LOW pulls the base low and turns it on; HIGH turns it off.
// Wiring: base through a 4.7 kOhm resistor to D7. Emitter and collector are not wired to the Uno here.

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
""", wiring=[W("B", "D7", via="4.7 kOhm")], camera=(16, 22, 34))

# ------------------------------------------------------------------ BC637 (NPN, TO-92, E-C-B)
mk("bc637", "BC637 NPN transistor", "basic",
   "A 1 A NPN in a TO-92 case, with 60 V collector-emitter voltage. Its pin order is E-C-B, the reverse of the BC546's C-B-E.",
   to92_build("onsemi BC637 / BC639 high-current NPN transistor, TO-92.", ["E", "C", "B"], "BC637"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2. The low side of the load goes here.", ["pin 2"]),
    pin("B", "Base", "lead", "Pin 3. The control input, through a resistor.", ["pin 3"], warn=True)],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "60 V for BC637 (datasheet, maximum ratings)"],
    ["Collector current, continuous", "1 A (datasheet, maximum ratings)"],
    ["Total device dissipation at 25 C", "625 mW (datasheet, maximum ratings)"], ["Package", "TO-92"]],
   ["Pin order is E-C-B. Do not swap it with the C-B-E of the BC546 when you copy a wiring.",
    "The datasheet covers BC637 (60 V) and BC639 (80 V) in one document: check the suffix on your part.",
    "1 A from a logic pin is far above what the base drive supplies; use a resistor sized for the load current."],
   [S("onsemi BC637 / BC639 datasheet (PDF, BC637/D)", ONS + "bc637-d.pdf", "pin order (figure: EMITTER 1, COLLECTOR 2, BASE 3), VCEO 60 V (BC637), IC 1 A, PD 625 mW")],
   TO92_NOTE, "Switch an LED or relay", "switch_bc637", """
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

# ------------------------------------------------------------------ KSP2222A (NPN, TO-92, E-B-C)
mk("ksp2222a", "KSP2222A NPN transistor", "basic",
   "A general-purpose NPN in a TO-92 case: 40 V and 600 mA. It is the same die as the PN2222A, with the E-B-C pin order of that part.",
   to92_build("onsemi KSP2222A NPN general-purpose amplifier, TO-92 (KS910/D).", ["E", "B", "C"], "KSP2222A"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "40 V (datasheet, maximum ratings)"],
    ["Collector current", "600 mA (datasheet, maximum ratings)"],
    ["Power dissipation by RJA", "625 mW (datasheet, thermal characteristics)"], ["Package", "TO-92"]],
   ["Pin order is E-B-C, the reverse of the BC546's C-B-E. Read the pin order from the part you have.",
    "Use a base resistor. The 600 mA rating is for the collector, not for a bare base pin.",
    "Its collector current is much higher than a BC546's, but the power dissipation limit is the same 625 mW."],
   [S("onsemi KSP2222A datasheet (PDF, KS910/D)", ONS + "ksp2222a-d.pdf", "pin order (1 Emitter, 2 Base, 3 Collector), VCEO 40 V, IC 600 mA, PD 625 mW")],
   TO92_NOTE, "Switch an LED or relay", "switch_ksp2222a", """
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

# ------------------------------------------------------------------ MMBT3904 (NPN, SOT-23)
mk("mmbt3904", "MMBT3904 NPN transistor (SOT-23)", "basic",
   "The surface-mount version of the 2N3904 in a SOT-23 package: a general-purpose NPN for small signal switching. Its pin order is B-E-C.",
   sot23_build("onsemi MMBT3904LT1 general-purpose NPN, SOT-23 (MMBT3904LT1/D).", ["B", "E", "C"], "3904"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin is typical).", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN, SOT-23 (TO-236)"], ["Collector-emitter voltage (VCEO)", "40 V (datasheet, maximum ratings)"],
    ["Package", "SOT-23 (TO-236), 3 leads"]],
   ["The SOT-23 pin order is B-E-C, which is different from the TO-92 2N3904 (E-B-C). Check the pin order on the package.",
    "It is a small-signal part: keep the load current low and check the datasheet's collector current rating before you design a load.",
    "Use a base resistor: a bare pin can overdrive the base."],
   [S("onsemi MMBT3904LT1 datasheet (PDF, MMBT3904LT1/D)", ONS + "mmbt3904lt1-d.pdf", "pin order (figure: 1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO 40 V")],
   SOT23_NOTE, "Switch an LED", "switch_mmbt3904", """
// Switch an LED-sized load from pin D7: on for one second, off for one second.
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

# ------------------------------------------------------------------ MMBT3906 (PNP, SOT-23)
mk("mmbt3906", "MMBT3906 PNP transistor (SOT-23)", "basic",
   "The surface-mount PNP partner of the MMBT3904 in SOT-23: a general-purpose part for small high-side switches. Its pin order is B-E-C.",
   sot23_build("onsemi MMBT3906LT1 general-purpose PNP, SOT-23 (MMBT3906LT1/D).", ["B", "E", "C"], "3906"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a resistor to switch on.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The PNP chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "PNP, SOT-23 (TO-236)"], ["Collector-emitter voltage (VCEO)", "-40 V (datasheet, maximum ratings)"],
    ["Package", "SOT-23 (TO-236), 3 leads"]],
   ["Pin order is B-E-C on the SOT-23, the same as the MMBT3904 and different from the TO-92 2N3906.",
    "A PNP is a high-side switch: the base must be pulled toward ground to turn it on.",
    "Use a base resistor; keep the load current small, as for any small-signal part."],
   [S("onsemi MMBT3906LT1 datasheet (PDF, MMBT3906LT1/D)", ONS + "mmbt3906lt1-d.pdf", "pin order (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO -40 V")],
   SOT23_NOTE, "High-side switch", "highside_mmbt3906", """
// High-side switch: emitter to the supply, collector to the load.
// Pin D7 LOW pulls the base low through the resistor and turns it on; HIGH turns it off.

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

# ------------------------------------------------------------------ IRLZ34N (N-MOSFET, TO-220, G-D-S)
MOS_NOTE = """
// This MOSFET is NOT wired to the Uno here.
// Connect the gate to the Uno only through a resistor, and use a logic-level MOSFET or a gate driver for a load.

void setup() {
  Serial.begin(9600);
  Serial.println("Gate drive example: see the part's gotchas.");
}

void loop() {
  delay(5000);
}
"""

mk("irlz34n", "IRLZ34N N-channel MOSFET (logic level)", "basic",
   "A logic-level N-channel power MOSFET in a TO-220 case. Its gate is designed to switch fully on from a logic-level gate voltage.",
   to220_build("Infineon IRLZ34NPbf logic-level N-channel MOSFET, TO-220AB.", ["G", "D", "S"], "IRLZ34N"),
   [pin("G", "Gate", "lead", "Pin 1. The gate is insulated: it draws almost no current, but its capacitance must be charged. Put a resistor in series with the gate.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "Pin 2, and also the metal tab. The load's low side goes here for a low-side switch.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "The N-channel MOSFET die. Drain on the back, connected to the tab.")],
   [["Type", "N-channel MOSFET, logic level, TO-220AB"], ["Package", "TO-220AB"]],
   ["Pin order is G-D-S on the TO-220AB. The tab is the drain.",
    "The gate needs a series resistor (about 100 to 220 Ohm) to limit the charge current spikes from the Uno pin.",
    "Check the datasheet's drain-source and on-resistance values at your gate voltage before choosing a load: the rating depends on the gate drive."],
   [S("Infineon IRLZ34NPbf datasheet (PDF)", IFX + "irlz34npbf.pdf", "pin order from the package drawing (G, D, S) and the TO-220AB outline")],
   TO220_NOTE, "Switch a motor", "switch_irlz34n", MOS_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ IRF640 (N-MOSFET, TO-220, G-D-S)
mk("irf640", "IRF640 N-channel power MOSFET", "basic",
   "A 200 V N-channel power MOSFET in a TO-220 case. Standard-gate: it needs about 10 V on the gate to switch fully on, so a 5 V pin does not drive it.",
   to220_build("Vishay IRF640 N-channel power MOSFET, TO-220AB (document 91061).", ["G", "D", "S"], "IRF640"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated: it draws almost no current, but needs about 10 V to turn fully on. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "Pin 2, and also the metal tab. The load's low side goes here for a low-side switch.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "The N-channel MOSFET die. Drain on the back, connected to the tab.")],
   [["Type", "N-channel MOSFET, standard gate, TO-220AB"], ["Package", "TO-220AB"]],
   ["Standard gate: a 5 V pin does not fully turn it on. Use a logic-level part such as the IRLZ34N for direct drive from an Uno pin.",
    "Pin order is G-D-S on the TO-220AB. The tab is the drain.",
    "The gate is insulated, so static charge can damage it: keep the gate lead short and use a series resistor."],
   [S("Vishay IRF640 datasheet (PDF, document 91061)", VI + "91061/91061.pdf", "pin order (figure: G, D, S, TO-220AB)")],
   TO220_NOTE, "Switch a motor", "switch_irf640", MOS_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ IRF740 (N-MOSFET, TO-220, G-D-S)
mk("irf740", "IRF740 N-channel power MOSFET", "basic",
   "A 400 V N-channel power MOSFET in a TO-220 case, for high-voltage switching. Standard gate: it needs about 10 V to switch fully on.",
   to220_build("Vishay IRF740 N-channel power MOSFET, TO-220AB (document 91054).", ["G", "D", "S"], "IRF740"),
   [pin("G", "Gate", "lead", "Pin 1. Insulated, needs about 10 V to turn fully on. Put a series resistor in the gate lead.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "Pin 2, and also the metal tab. The load's low side goes here for a low-side switch.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "The N-channel MOSFET die. Drain on the back, connected to the tab.")],
   [["Type", "N-channel MOSFET, standard gate, TO-220AB"], ["Package", "TO-220AB"]],
   ["Standard gate: a 5 V pin does not fully turn it on, so it is not driven directly from the Uno.",
    "Pin order is G-D-S on the TO-220AB. The tab is the drain.",
    "Do not connect mains voltage to the Uno; a mains load needs isolation and safety design beyond this part."],
   [S("Vishay IRF740 datasheet (PDF, document 91054)", VI + "91054/91054.pdf", "pin order (figure: G, D, S, TO-220AB)")],
   TO220_NOTE, "Switch a motor", "switch_irf740", MOS_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ PC817 (phototransistor optocoupler, DIP-4)
mk("pc817", "PC817 phototransistor optocoupler", "basic",
   "A 4-pin optocoupler: an infrared LED on the input side and a phototransistor on the output side, . The input is driven from the Uno, the output switches a second circuit with its own ground.",
   dip4_build("Sharp PC817 (DIP 4-pin) phototransistor optocoupler.", ["A", "K", "E", "C"], "PC817"),
   [pin("A", "LED anode", "anode", "Pin 1. Input side. Through a 330 Ohm resistor from a digital pin when driving the LED.", ["pin 1"]),
    pin("K", "LED cathode", "cathode", "Pin 2. Input side. To the Uno's GND.", ["pin 2"]),
    pin("E", "Phototransistor emitter", "lead", "Pin 3. Output side. To the output circuit's ground.", ["pin 3"]),
    pin("C", "Phototransistor collector", "lead", "Pin 4. Output side. Pull up to the output supply through a resistor (about 10 kOhm) to read the output.", ["pin 4"])],
   [part("die", "LED and phototransistor", "An infrared LED and a phototransistor face each other inside the clear body. The output is isolated from the input.")],
   [["Package", "DIP-4 (4-pin)"], ["Collector-emitter voltage (VCEO)", "80 V (datasheet, absolute maximum)"],
    ["Current transfer ratio (CTR)", "50 % min at IF 5 mA, VCE 5 V (datasheet)"], ],
   ["The input and output sides share no electrical connection: the output needs its own supply and ground.",
    "Pin order is anode, cathode, emitter, collector (1 to 4), as listed in the datasheet's pin table.",
    "CTR varies a lot between units (50 % to 600 %). Design for the low end of the range."],
   [S("Sharp PC817 datasheet (PDF)", "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8886/PC817X.pdf",
      "pin order (1 Anode, 2 Cathode, 3 Emitter, 4 Collector), VCEO 80 V, CTR 50 % min at 5 mA")],
   "DIP-4 outline and 2.54 mm pin pitch from KiCad's DIP-4 footprint geometry; the body is a simple box, approximate.",
   "Drive the LED", "drive_pc817", """
// Drive the PC817's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a 330 Ohm resistor to the anode; cathode to GND.
// The output side is not wired here: it needs its own supply and a pull-up resistor.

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

# ------------------------------------------------------------------ BT136 (triac, TO-220, T1-T2-G, tab T2)
TRIAC_NOTE = """
// Gate pulse for a triac on pin D7: a 10 ms pulse once a second.
// NOTHING is connected to the mains terminals in this sketch. Mains voltage must never reach the Uno.
// Gate: through a series resistor from D7 to the gate; MT1 is the reference terminal (see the part's gotchas).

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
"""

mk("bt136", "BT136 triac (sensitive gate, TO-220)", "basic",
   "A 4-quadrant sensitive-gate triac in a TO-220 case for bidirectional AC switching. Its gate can be driven from a microcontroller pin through a resistor, with a mains load on the main terminals.",
   to220_build("NXP / WeEn BT136-600E 4Q triac, SOT78 (TO-220AB), pins T1, T2, G.", ["T1", "T2", "G"], "BT136"),
   [pin("T1", "Main terminal 1 (MT1)", "lead", "Pin 1. The reference terminal for the gate. In a mains circuit this is one side of the load.", ["pin 1", "MT1"]),
    pin("T2", "Main terminal 2 (MT2)", "lead", "Pin 2, and also the metal tab (mounting base). The other side of the load. The tab is live: insulate it.", ["pin 2", "MT2", "tab"]),
    pin("G", "Gate", "lead", "Pin 3. The trigger input, through a series resistor from the control pin.", ["pin 3"], warn=True)],
   [part("tab", "Tab (MT2)", "Electrically MT2. It is not insulated on the BT136: mount it on an insulated pad or an insulating washer."),
    part("die", "Die", "A planar, passivated sensitive-gate triac die.")],
   [["Type", "Triac, 4 quadrant, sensitive gate, SOT78 (TO-220AB)"], ["Package", "SOT78 / TO-220AB"],
    ["Gate trigger current", "see the datasheet's IGT table (VD = 12 V, IT = 0.1 A)"]],
   ["This is a mains-rated device when used with a mains load. The Uno must never be connected to the mains side: use an optocoupler and a snubber in a real design.",
    "The tab is MT2, not insulated: a grounded heatsink connected to it is at mains potential.",
    "Pin order is T1, T2, G. Do not confuse the BTA insulated-tab series with the BT136's live tab."],
   [S("NXP BT136-600E 4Q triac datasheet (PDF, mirror at components101.com)",
      "https://components101.com/sites/default/files/component_datasheet/BT136-600E%20Datasheet_0.pdf",
      "pin order from the pinning table (1 T1 main terminal 1, 2 T2 main terminal 2, 3 G gate, mb T2)")],
   TO220_NOTE, "Gate pulse", "gate_bt136", TRIAC_NOTE, camera=(30, 26, 44))
