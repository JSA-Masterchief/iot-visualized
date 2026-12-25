"""Batch (discrete6): TO-220 power transistors (ST datasheets), an SCR, a triac, a logic-level-unfriendly power MOSFET
and five 1.3 W zener diodes (Vishay 1N4728A-1N4764A sheet). Every pin order and rating comes from the datasheet text or
drawing named in the part's sources. Model notes say which geometry is exact and which is approximate."""
from common import S, pin, part, kicad, emit, UNO

ST = "https://www.st.com/resource/en/datasheet/"
VI = "https://www.vishay.com/docs/"
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
DO41 = kicad("Diode_THT.pretty/D_DO-41_SOD81_P10.16mm_Horizontal.kicad_mod", "body size, bend spacing")
TO220_NOTE = "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet. Tab height and the marking are approximate."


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


def to220_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
    import kit, fam
    kit.start()
    fam.to220({pins!r}, {label!r})
    kit.export()
    '''


def axial_build(doc, a, k, body_len, body_r, colour, band):
    return f'''
    """{doc} Units: mm. Body size and bend spacing from KiCad's DO-41 footprint."""
    import kit
    kit.start()
    P = kit.palette()
    Z = 1.8
    kit.axial("body", {body_len}, {body_r}, 10.16, Z, kit.mat("body", {colour}, 0, .45), P["tin"], 0.43)
    kit.band("band", 1.9, {body_r + 0.02}, 0.7, Z, kit.mat("band", {band}, 0.3, .45))
    kit.part_anchor("band", 1.9, 0, Z + 2.2)
    kit.part_anchor("junction", -0.6, 0, Z + 2.2)
    kit.pin_anchor({a!r}, -5.08, 0, -10.0)
    kit.pin_anchor({k!r}, 5.08, 0, -10.0)
    kit.export()
    '''


SW_NPN = """
// Switch a load on and off from pin D7: on for one second, off for one second.
// Wiring: base through the resistor listed in this part's wiring; emitter to GND.
// The load sits between its supply and the collector (not wired here).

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

SW_PNP = """
// High-side switch: the PNP's emitter goes to the supply, its collector to the load.
// Pin D7 LOW pulls the base low and turns it on; HIGH turns it off.
// Wiring is not listed: connect the base through a resistor (about 1 kOhm) to D7.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, LOW);
  delay(1000);
  digitalWrite(CTRL, HIGH);
  delay(1000);
}
"""

SCR_NOTE = """
// Trigger an SCR gate from pin D7: a short pulse once a second.
// NOTHING is connected to the anode or cathode in this sketch. Mains voltage must never reach the Uno.
// Gate: through a series resistor (100 Ohm) from D7 to the gate; cathode to GND (see the part's gotchas).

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

MOSFET_NOTE = """
// This MOSFET is NOT wired to the Uno.
// Its datasheet gives RDS(on) only at 10 V gate drive, so a 5 V pin does not fully turn it on.
// Use a logic-level MOSFET for direct drive from the Uno, or a gate driver stage that gives 10 V.

void setup() {
  Serial.begin(9600);
  Serial.println("STP60NF06 is not driven from the Uno. See the part's gotchas.");
}

void loop() {
  delay(5000);
}
"""

ZENER_SKETCH = """
// Zener voltage reader. The circuit: a battery's + through a 1 kOhm resistor to the node A0;
// the zener's cathode at that node, its anode to GND. The zener holds the node at its voltage.
// Only use this on a part whose zener voltage is below the Uno's 5 V analog input limit.

const int SENSE = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SENSE);
  float v = raw * 5.0 / 1023.0;
  Serial.print("node volts: ");
  Serial.println(v, 2);
  delay(500);
}
"""

ZENER_NOT_WIRED = """
// This zener is NOT wired to any Uno pin.
// Its breakdown voltage is above the 5 V limit of the Uno's analog inputs, so reading it from A0
// would damage the board. Use it with a supply above its voltage and measure it with a multimeter.
// This sketch only starts the serial port so the monitor stays quiet and the board stays safe.

void setup() {
  Serial.begin(9600);
  Serial.println("Zener not wired to the Uno. Measure it with a multimeter.");
}

void loop() {
  delay(5000);
}
"""

# ------------------------------------------------------------------ TIP29C / TIP30C (TO-220, B-C-E)
mk("tip29c", "TIP29C NPN power transistor", "basic",
   "An NPN transistor in a TO-220 case for 100 V and 1 A. It switches a small load such as a buzzer, a fan or a 12 V lamp from a small base current.",
   to220_build("STMicroelectronics TIP29A / TIP29C NPN, TO-220.", ["B", "C", "E"], "TIP29C"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor (1 kOhm from a 5 V pin). Too little base current leaves it partly on and hot.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's low side goes here. The tab is the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To GND.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A single NPN silicon die, collector on the back.")],
   [["Type", "NPN, TO-220"], ["Collector-emitter voltage (VCEO)", "100 V (TIP29C)"], ["Collector current", "1 A continuous, 3 A peak"],
    ["Power", "30 W at case 25 C"], ["Saturation voltage", "0.7 V max at 1 A with 125 mA of base current"],
    ["DC gain (hFE)", "40 min at 0.2 A; 15 min at 1 A (sheet, VCE 4 V)"], ["Package", "TO-220"]],
   ["The sheet's saturation test point is 1 A with 125 mA of base current. A 1 kOhm resistor from a 5 V pin gives only about 4 mA, so keep the load to about 100 mA here.",
    "The datasheet covers TIP29A, TIP29B and TIP29C. Only the TIP29C has the 100 V rating: check the suffix on your part.",
    "The tab is the collector. Mount it on a heatsink only with an insulating washer, or keep it off the chassis."],
   [S("STMicroelectronics TIP29A / TIP29C datasheet (PDF)", ST + "tip29c.pdf", "pin order from Figure 1 (B 1, C 2, E 3), VCEO 100 V, IC 1 A, 30 W, VCE(sat) and hFE table")],
   TO220_NOTE, "Switch a small load", "switch_tip29c", SW_NPN,
   wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")], camera=(30, 26, 44))

mk("tip30c", "TIP30C PNP power transistor", "basic",
   "The PNP partner of the TIP29C in a TO-220 case: 100 V and 1 A, used on the supply side of a load. ST marks this sheet as obsolete.",
   to220_build("STMicroelectronics TIP30C PNP, TO-220.", ["B", "C", "E"], "TIP30C"),
   [pin("B", "Base", "lead", "Pin 1. Pull it below the emitter to switch on. Use a resistor between the base and the control pin.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's high side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To the positive supply in a high-side switch.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A single PNP silicon die, collector on the back.")],
   [["Type", "PNP, TO-220"], ["Collector-emitter voltage (VCEO)", "-100 V"], ["Collector current", "-1 A continuous, -3 A peak"],
    ["Power", "30 W at case 25 C"], ["Saturation voltage", "-0.7 V max at -1 A with -125 mA of base current"], ["Package", "TO-220"]],
   ["The ST copy of this datasheet carries an 'Obsolete Product(s)' watermark. Check that the part is still available before you design it in.",
    "A PNP is a high-side switch: the base must be pulled toward ground, and a base at the emitter's voltage keeps it off.",
    "Its partner is the TIP29C (NPN). Do not swap them: the two have opposite polarity."],
   [S("STMicroelectronics TIP30C datasheet (PDF, marked obsolete)", ST + "tip30c.pdf", "pin order from Figure 1 (B 1, C 2, E 3), VCEO -100 V, IC -1 A, 30 W, saturation test point")],
   TO220_NOTE, "Switch a load from the supply side", "highside_tip30c", SW_PNP, camera=(30, 26, 44))

# ------------------------------------------------------------------ TIP41C / TIP42C (TO-220, B-C-E)
mk("tip41c", "TIP41C NPN power transistor", "basic",
   "A 6 A, 100 V NPN in a TO-220 case: a common choice for a small motor or an amplifier output stage.",
   to220_build("STMicroelectronics TIP41C / TIP42C, TO-220 (NPN half).", ["B", "C", "E"], "TIP41C"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor. A few milliamps of base current is not enough for 6 A.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's low side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To GND.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A single NPN silicon die, collector on the back.")],
   [["Type", "NPN, TO-220"], ["Collector-emitter voltage (VCEO)", "100 V"], ["Collector current", "6 A continuous, 10 A peak"],
    ["Base current", "3 A"], ["Power", "65 W at case 25 C"], ["Package", "TO-220"]],
   ["The power rating needs a heatsink: at case 25 C the sheet gives 65 W, but the thermal resistance junction to ambient is 62.5 C/W in free air.",
    "Use a base drive designed for the load current. The 6 A rating is not reached from a single resistor on a logic pin.",
    "Pin order is B-C-E with the collector on the tab, the same as the TIP29C family."],
   [S("STMicroelectronics TIP41C / TIP42C datasheet (PDF)", ST + "tip41c.pdf", "pin order from the schematic (B 1, C 2 with TAB, E 3), VCEO 100 V, IC 6 A, ICM 10 A, PTOT 65 W, thermal data")],
   TO220_NOTE, "Switch a load", "switch_tip41c", SW_NPN, camera=(30, 26, 44))

mk("tip42c", "TIP42C PNP power transistor", "basic",
   "The PNP partner of the TIP41C: 6 A, 100 V, in the same TO-220 case. Used on the supply side of a load.",
   to220_build("STMicroelectronics TIP41C / TIP42C, TO-220 (PNP half).", ["B", "C", "E"], "TIP42C"),
   [pin("B", "Base", "lead", "Pin 1. Pull it below the emitter to switch on. Use a resistor between the base and the control pin.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's high side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To the positive supply.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A single PNP silicon die, collector on the back.")],
   [["Type", "PNP, TO-220"], ["Collector-emitter voltage (VCEO)", "-100 V"], ["Collector current", "-6 A continuous, -10 A peak"],
    ["Power", "65 W at case 25 C"], ["Package", "TO-220"]],
   ["It is the PNP half of the TIP41C pair on the same datasheet. Keep the two apart: a PNP and an NPN are not interchangeable.",
    "The power rating needs a heatsink; free-air dissipation is far lower (62.5 C/W junction to ambient).",
    "Its tab is the collector and sits on the supply side of a high-side switch: insulate it from a grounded chassis."],
   [S("STMicroelectronics TIP41C / TIP42C datasheet (PDF)", ST + "tip41c.pdf", "PNP pin order from the schematic (B 1, C 2 with TAB, E 3), VCEO -100 V, IC -6 A, PTOT 65 W")],
   TO220_NOTE, "Switch a load from the supply side", "highside_tip42c", SW_PNP, camera=(30, 26, 44))

# ------------------------------------------------------------------ TIP127 (PNP Darlington)
mk("tip127", "TIP127 PNP Darlington transistor", "basic",
   "A PNP Darlington in a TO-220 case: 5 A and 100 V, switched from a small base current. The supply-side partner of the TIP122.",
   to220_build("STMicroelectronics TIP125 / TIP127 PNP Darlington, TO-220.", ["B", "C", "E"], "TIP127"),
   [pin("B", "Base", "lead", "Pin 1. Pull it below the emitter to switch on. Two base-emitter diodes need about 1.5 V of base drive before it starts.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's high side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To the positive supply.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Two PNP transistors in a Darlington pair, with built-in base resistors (R1 about 16 kOhm, R2 about 60 Ohm, per the datasheet schematic).")],
   [["Type", "PNP Darlington, TO-220"], ["Collector-emitter voltage (VCEO)", "-100 V"], ["Collector current", "-5 A continuous, -8 A peak"],
    ["Base current", "-120 mA"], ["Power", "65 W at case 25 C"], ["Package", "TO-220"]],
   ["A Darlington drops about 1 to 2 V when on, so it runs hotter than a MOSFET at the same current.",
    "The two base-emitter junctions need roughly 1.5 V of base drive before the pair turns on, so a 3.3 V or 5 V logic pin works but gives less margin.",
    "The built-in base resistors make it slow to switch off; use a flyback diode across any motor or solenoid."],
   [S("STMicroelectronics TIP120-TIP127 datasheet (PDF)", ST + "tip127.pdf", "pin order from the schematic (B 1, C 2 with TAB, E 3), PNP VCEO -100 V (TIP127 column), IC -5 A, peak -8 A, 65 W, built-in R1 and R2")],
   TO220_NOTE, "Switch a load from the supply side", "highside_tip127", SW_PNP, camera=(30, 26, 44))

# ------------------------------------------------------------------ BDX53C (NPN Darlington)
mk("bdx53c", "BDX53C NPN Darlington transistor", "basic",
   "An NPN Darlington in a TO-220 case: 8 A and 100 V, with a built-in diode across the collector and emitter for motor and relay loads.",
   to220_build("STMicroelectronics BDX53B / BDX53C NPN Darlington, TO-220.", ["B", "C", "E"], "BDX53C"),
   [pin("B", "Base", "lead", "Pin 1. The control input. A Darlington needs far less base current than a single transistor, but still needs a resistor.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's low side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To GND.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Two NPN transistors in a Darlington pair, with a built-in antiparallel diode from collector to emitter.")],
   [["Type", "NPN Darlington, TO-220"], ["Collector-emitter voltage (VCEO)", "100 V (BDX53C)"], ["Collector current", "8 A continuous, 12 A peak"],
    ["Power", "60 W at case 25 C"], ["Package", "TO-220"]],
   ["The built-in diode conducts from emitter to collector, so it protects the transistor from a motor or relay spike without an extra diode.",
    "The Darlington's saturation voltage is higher than a single transistor's: it dissipates more heat at the same current.",
    "The 8 A rating needs a heatsink. The datasheet's 60 W is for a case at 25 C."],
   [S("STMicroelectronics BDX53B / BDX53C datasheet (PDF)", ST + "bdx53c.pdf", "pin order from the schematic (B 1, C 2 with TAB, E 3), VCEO 100 V, IC 8 A, ICM 12 A, 60 W, built-in antiparallel diode")],
   TO220_NOTE, "Switch a motor", "switch_bdx53c", SW_NPN, camera=(30, 26, 44))

# ------------------------------------------------------------------ BDW93C (NPN Darlington, 12 A)
mk("bdw93c", "BDW93C NPN Darlington transistor", "basic",
   "A 12 A, 100 V NPN Darlington in a TO-220 case. Its PNP partner is the BDW94C. Built for linear and switching industrial loads.",
   to220_build("STMicroelectronics BDW93C NPN Darlington, TO-220 (BDW94B/BDW94C complement).", ["B", "C", "E"], "BDW93C"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a resistor. It has an internal base resistor (about 10 kOhm) on the first stage.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's low side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To GND.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Two NPN transistors in a Darlington pair, with a built-in antiparallel collector-emitter diode and base resistors (R1 about 10 kOhm, R2 about 150 Ohm).")],
   [["Type", "NPN Darlington, TO-220"], ["Collector-emitter voltage (VCEO)", "100 V"], ["Collector current", "12 A continuous, 15 A peak"],
    ["Base current", "0.2 A"], ["Power", "80 W at case 25 C"], ["Package", "TO-220"]],
   ["It has internal base resistors (R1, R2 on the sheet's schematic), so the drive it needs depends on the saturation curves in the datasheet. Read those before choosing a base resistor.",
    "The built-in diode protects against inductive spikes from the load.",
    "Heatsink needed for any current near the rating: the 80 W figure is at a case temperature of 25 C."],
   [S("STMicroelectronics BDW93C / BDW94B / BDW94C datasheet (PDF)", ST + "bdw93c.pdf", "pin order from the schematic (B 1, C 2, E 3), VCEO 100 V, IC 12 A, ICM 15 A, 80 W, R1 10 kOhm, R2 150 Ohm, antiparallel diode")],
   TO220_NOTE, "Switch a heavy load", "switch_bdw93c", SW_NPN, camera=(30, 26, 44))

# ------------------------------------------------------------------ BD911 / BD912 (TO-220, 15 A)
mk("bd911", "BD911 NPN power transistor", "basic",
   "A 15 A, 100 V NPN in a TO-220 case: a non-Darlington power transistor for linear and switching work. Its PNP partner is the BD912.",
   to220_build("STMicroelectronics BD909/911 and BD910/912 NPN, TO-220.", ["B", "C", "E"], "BD911"),
   [pin("B", "Base", "lead", "Pin 1. The control input. A single transistor needs much more base current than a Darlington: check the gain at the load current before wiring it.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's low side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To GND.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A single NPN silicon die, collector on the back.")],
   [["Type", "NPN, TO-220"], ["Collector-emitter voltage (VCEO)", "100 V (BD911)"], ["Collector current", "15 A"], ["Base current", "5 A"],
    ["Power", "90 W at case 25 C"], ["Transition frequency (fT)", "3 MHz (sheet value at 0.5 A, 4 V)"], ["Package", "TO-220"]],
   ["The complementary PNP is the BD912. Pin order B-C-E is the same for both.",
    "The 15 A rating needs a heatsink; the 90 W figure is at a case temperature of 25 C.",
    "The fT of 3 MHz is low: this is a power device for linear and switching duty, not a fast amplifier."],
   [S("STMicroelectronics BD909/911 and BD910/912 datasheet (PDF)", ST + "bd911.pdf", "pin order from the schematic (B 1, C 2, E 3), VCEO 100 V (BD911), IC 15 A, 90 W, fT 3 MHz")],
   TO220_NOTE, "Switch a heavy load", "switch_bd911", SW_NPN, camera=(30, 26, 44))

mk("bd912", "BD912 PNP power transistor", "basic",
   "The PNP partner of the BD911: 15 A, 100 V, in a TO-220 case. Used on the supply side of a load.",
   to220_build("STMicroelectronics BD909/911 and BD910/912 PNP, TO-220.", ["B", "C", "E"], "BD912"),
   [pin("B", "Base", "lead", "Pin 1. Pull it below the emitter to switch on, through a resistor.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's high side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To the positive supply.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A single PNP silicon die, collector on the back.")],
   [["Type", "PNP, TO-220"], ["Collector-emitter voltage (VCEO)", "-100 V (BD912)"], ["Collector current", "-15 A"], ["Base current", "-5 A"],
    ["Power", "90 W at case 25 C"], ["Package", "TO-220"]],
   ["It is the PNP half of the BD911 pair. Keep the two apart: the polarity is opposite.",
    "A PNP is a high-side switch. Its emitter goes to the supply and its base is pulled toward ground to turn it on.",
    "The 15 A rating needs a heatsink. Insulate the tab if it touches a grounded chassis."],
   [S("STMicroelectronics BD909/911 and BD910/912 datasheet (PDF)", ST + "bd911.pdf", "PNP pin order from the schematic (B 1, C 2, E 3), VCEO -100 V (BD912), IC -15 A, 90 W")],
   TO220_NOTE, "Switch a load from the supply side", "highside_bd912", SW_PNP, camera=(30, 26, 44))

# ------------------------------------------------------------------ STP60NF06 (N-channel MOSFET, TO-220)
mk("stp60nf06", "STP60NF06 N-channel MOSFET", "basic",
   "A 60 V, 60 A N-channel power MOSFET in a TO-220 case with a very low on-resistance (0.016 Ohm max at 10 V). For a motor, a heater or a DC-DC converter switch.",
   to220_build("STMicroelectronics STP60NF06 N-channel MOSFET, TO-220.", ["G", "D", "S"], "STP60NF06"),
   [pin("G", "Gate", "lead", "Pin 1. The control input. The sheet specifies on-resistance at 10 V gate drive, so drive it with 10 V for full performance.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "Pin 2, and also the metal tab. Connect the load's low side here. The tab is the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "Pin 3. To GND.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "An N-channel MOSFET die; the drain is on the back.")],
   [["Type", "N-channel MOSFET, TO-220"], ["Drain-source voltage (VDSS)", "60 V"], ["Drain current", "60 A"],
    ["On-resistance (RDS(on))", "0.014 Ohm typ, 0.016 Ohm max at VGS 10 V, ID 30 A"], ["Gate threshold (VGS(th))", "2 to 4 V"], ["Package", "TO-220"]],
   ["The gate threshold is 2 to 4 V, and the sheet gives on-resistance only at 10 V. A 5 V logic pin does not fully turn it on: use a logic-level part for direct drive.",
    "Put a gate resistor (about 100 Ohm) near the gate and a pull-down (about 10 kOhm) from gate to source so it stays off when the controller is reset.",
    "A motor or solenoid needs a flyback diode across it, even with a MOSFET."],
   [S("STMicroelectronics STP60NF06 datasheet (PDF)", ST + "stp60nf06.pdf", "pin order from the schematic (G 1, D 2, S 3), VDSS 60 V, ID 60 A, RDS(on) 0.014 / 0.016 Ohm at 10 V, VGS(th) 2 to 4 V")],
   TO220_NOTE, "Not driven by the Uno", "mosfet_stp60nf06", MOSFET_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ TYN612 (SCR, TO-220AB)
mk("tyn612", "TYN612 SCR (12 A thyristor)", "basic",
   "A 600 V, 12 A silicon-controlled rectifier in a TO-220AB case. A short gate pulse turns it on and it stays on until the current falls to zero, as in an AC motor or heater switch.",
   to220_build("STMicroelectronics TYN612 standard 12 A SCR, TO-220AB (pins K, A, G left to right).", ["K", "A", "G"], "TYN612"),
   [pin("K", "Cathode", "cathode", "Pin 1 (left). The return side of the load and the gate's reference.", ["pin 1"]),
    pin("A", "Anode", "anode", "Pin 2, and also the metal tab. The supply side of the load. The tab is the anode.", ["pin 2", "tab"]),
    pin("G", "Gate", "lead", "Pin 3 (right). The trigger: a short pulse through a resistor turns the SCR on.", ["pin 3"], warn=True)],
   [part("tab", "Tab (anode)", "Electrically the anode. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A four-layer thyristor die: it latches on once triggered.")],
   [["Type", "Standard SCR, TO-220AB"], ["Repetitive peak off-state voltage (VDRM)", "600 V (TYN612RG)"], ["RMS on-state current (IT(RMS))", "12 A"],
    ["Gate trigger current (IGT)", "15 mA (RG) or 5 mA (TRG)"], ["Package", "TO-220AB"]],
   ["Once triggered it stays on, even with the gate off, until the anode current falls to zero. A DC load cannot turn it off by itself: use an AC supply or a commutation circuit.",
    "The pin order is K-A-G, not G-A-K or G-K-A: check the drawing before wiring. Swapping the gate and cathode can damage the gate.",
    "It switches mains-level voltage in real designs. Do not connect mains to any Uno pin, and do not build one without isolation and the datasheet's protection."],
   [S("STMicroelectronics TN1215 / TYN612 / TYN812 / TYN1012 datasheet (PDF)", ST + "tyn612.pdf", "pin order from the TO-220AB drawing (K, A, G), VDRM 600 V for TYN612, IT(RMS) 12 A, IGT 15 mA / 5 mA")],
   TO220_NOTE, "Trigger the SCR gate", "scr_tyn612", SCR_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ BTA24 (triac, TO-220AB)
mk("bta24", "BTA24 triac (25 A)", "basic",
   "A 25 A triac in a TO-220AB case for AC switching: a gate pulse switches it on for either half of the AC cycle. Used in relays, heater controllers and motor starters.",
   to220_build("STMicroelectronics BTA24 / BTB24 / T25 triac, TO-220AB (A1, A2, G).", ["A1", "A2", "G"], "BTA24"),
   [pin("A1", "Main terminal 1 (MT1)", "lead", "Pin 1. The reference terminal for the gate. Connect one side of the AC load here.", ["pin 1"]),
    pin("A2", "Main terminal 2 (MT2)", "lead", "Pin 2. The other side of the AC load. On the BTA24 the metal tab is insulated, not A2.", ["pin 2"]),
    pin("G", "Gate", "lead", "Pin 3. The trigger. Pulse it through a resistor relative to A1.", ["pin 3"], warn=True)],
   [part("tab", "Tab (insulated)", "Insulated from all three pins: the datasheet lists the BTA24 as the TO-220AB insulated package. The look-alike BTB24 is the uninsulated version, with its tab at A2."),
    part("die", "Die", "A bidirectional thyristor die: it can conduct in either direction once triggered.")],
   [["Type", "Triac, TO-220AB"], ["RMS on-state current", "25 A"], ["Repetitive peak off-state voltage", "600 V and 800 V"],
    ["Gate current (IGT)", "35 mA to 50 mA depending on the grade"], ["Package", "TO-220AB"]],
   ["The gate trigger current is 35 to 50 mA: far more than a logic pin gives. Use an optotriac or a driver stage, not a bare GPIO pin.",
    "Mains voltage is lethal. Nothing in this part is wired to mains; any mains use needs isolation and the datasheet's snubber and fusing.",
    "The pin order is A1, A2, G across the front of the TO-220AB package. Read the prefix: the BTA24 tab is insulated, but the BTB24 looks identical and its tab is A2 at mains voltage."],
   [S("STMicroelectronics BTA24 / BTB24 / T25 datasheet (PDF)", ST + "bta24.pdf", "pin order from the TO-220AB drawing (A1, A2, G), 25 A RMS, 600 V and 800 V, IGT 35 mA to 50 mA")],
   TO220_NOTE, "Trigger the triac gate", "triac_bta24", TRIAC_NOTE, camera=(30, 26, 44))

# ------------------------------------------------------------------ Zeners (DO-41), Vishay 1N4728A-1N4761A sheet
ZENER_SRC = S("Vishay 1N4728A-1N4761A zener datasheet (PDF)", VI + "85816/1n4728a.pdf",
              "nominal VZ and IZT rows, Ptot 1300 mW, +-5 % tolerance, band = cathode")

mk("1n4732a", "1N4732A 4.7 V zener diode", "basic",
   "A 4.7 V zener in a DO-41 glass case: a simple voltage reference for a low-current circuit. It is the only zener here that a 9 V battery can hold in breakdown while the Uno reads it.",
   axial_build("Vishay 1N4728A-1N4761A zener series, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "The end without the band. Connect it to the lower voltage (ground side).", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. Connect it to the higher voltage. It conducts in reverse at 4.7 V.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Zener junction", "A reverse-breakdown junction: it holds the voltage near 4.7 V over a range of currents.")],
   [["Nominal zener voltage (VZ)", "4.7 V (standard tolerance 5 %)"], ["Test current (IZT)", "53 mA"], ["Power dissipation", "1.3 W (leads 4 mm from the case, 25 C)"],
    ["Maximum current", "about 276 mA (1.3 W / 4.7 V)"], ["Package", "DO-41"]],
   ["Always use a series resistor. Without it the zener draws whatever current the supply can give and overheats.",
    "The tolerance is 5 %, so the real voltage varies: measure it in your circuit.",
    "The Uno's 5 V rail cannot hold it in breakdown: its test current is 53 mA. Power the circuit from a 9 V battery through a resistor, and keep the Uno's A0 input below 5 V."],
   [ZENER_SRC, DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 1.3 W dissipation is the sheet's absolute maximum; the 4.7 V value and test current are from the 1N4732A row. The divider wiring is not listed because the Uno's 5 V pin cannot bias it.",
   "Read the zener voltage on A0", "zener_1n4732a", ZENER_SKETCH)

mk("1n4736a", "1N4736A 6.8 V zener diode", "basic",
   "A 6.8 V zener in a DO-41 glass case: a reference or clamp for a 9 V or 12 V circuit. Too high for the Uno's analog inputs.",
   axial_build("Vishay 1N4728A-1N4761A zener series, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "The end without the band. Connect it to the ground side.", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. Connect it to the higher voltage. It conducts in reverse at 6.8 V.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Zener junction", "A reverse-breakdown junction: it holds the voltage near 6.8 V over a range of currents.")],
   [["Nominal zener voltage (VZ)", "6.8 V (standard tolerance 5 %)"], ["Test current (IZT)", "37 mA"], ["Power dissipation", "1.3 W (leads 4 mm from the case, 25 C)"],
    ["Maximum current", "about 191 mA (1.3 W / 6.8 V)"], ["Package", "DO-41"]],
   ["The 6.8 V clamp is above the Uno's 5 V analog limit. Do not connect it to any Uno pin.",
    "Always use a series resistor sized for the lowest supply voltage and the highest current the zener needs.",
    "Reversed, it is forward biased and drops about 0.7 V instead."],
   [ZENER_SRC, DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 6.8 V value and test current are from the 1N4736A row.",
   "Not wired to the Uno", "zener_1n4736a", ZENER_NOT_WIRED)

mk("1n4740a", "1N4740A 10 V zener diode", "basic",
   "A 10 V zener in a DO-41 glass case: a reference for 12 V or 15 V circuits. Above the Uno's analog input limit, so it is not wired to the Uno.",
   axial_build("Vishay 1N4728A-1N4761A zener series, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "The end without the band. Connect it to the ground side.", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. Connect it to the higher voltage. It conducts in reverse at 10 V.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Zener junction", "A reverse-breakdown junction: it holds the voltage near 10 V over a range of currents.")],
   [["Nominal zener voltage (VZ)", "10 V (standard tolerance 5 %)"], ["Test current (IZT)", "25 mA"], ["Power dissipation", "1.3 W (leads 4 mm from the case, 25 C)"],
    ["Maximum current", "about 130 mA (1.3 W / 10 V)"], ["Package", "DO-41"]],
   ["At 10 V it cannot be held in breakdown by a 5 V supply: the supply must be above 10 V.",
    "Always use a series resistor sized for the lowest supply voltage and the highest current the zener needs.",
    "The band marks the cathode: reversed, it is forward biased and drops about 0.7 V."],
   [ZENER_SRC, DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 10 V value and test current are from the 1N4740A row.",
   "Not wired to the Uno", "zener_1n4740a", ZENER_NOT_WIRED)

mk("1n4746a", "1N4746A 18 V zener diode", "basic",
   "An 18 V zener in a DO-41 glass case, for a circuit above 18 V that needs a fixed reference. The Uno cannot read it directly.",
   axial_build("Vishay 1N4728A-1N4761A zener series, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "The end without the band. Connect it to the ground side.", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. Connect it to the higher voltage. It conducts in reverse at 18 V.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Zener junction", "A reverse-breakdown junction: it holds the voltage near 18 V over a range of currents.")],
   [["Nominal zener voltage (VZ)", "18 V (standard tolerance 5 %)"], ["Test current (IZT)", "14 mA"], ["Power dissipation", "1.3 W (leads 4 mm from the case, 25 C)"],
    ["Maximum current", "about 72 mA (1.3 W / 18 V)"], ["Package", "DO-41"]],
   ["Its value is 18 V, not 19 V: the Vishay sheet's 1N4746A row gives a nominal voltage of 18 V.",
    "A 5 V or 9 V supply cannot hold it in breakdown. Use a supply above 18 V.",
    "Always use a series resistor sized for the lowest supply voltage and the highest current the zener needs."],
   [ZENER_SRC, DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 18 V value and test current are from the 1N4746A row.",
   "Not wired to the Uno", "zener_1n4746a", ZENER_NOT_WIRED)

mk("1n4750a", "1N4750A 27 V zener diode", "basic",
   "A 27 V zener in a DO-41 glass case, for a rail above 27 V that needs a fixed reference or clamp. Not readable by the Uno.",
   axial_build("Vishay 1N4728A-1N4761A zener series, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "The end without the band. Connect it to the ground side.", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. Connect it to the higher voltage. It conducts in reverse at 27 V.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Zener junction", "A reverse-breakdown junction: it holds the voltage near 27 V over a range of currents.")],
   [["Nominal zener voltage (VZ)", "27 V (standard tolerance 5 %)"], ["Test current (IZT)", "9.5 mA"], ["Power dissipation", "1.3 W (leads 4 mm from the case, 25 C)"],
    ["Maximum current", "about 48 mA (1.3 W / 27 V)"], ["Package", "DO-41"]],
   ["A 27 V clamp needs a supply well above 27 V. Do not connect it to any Uno pin.",
    "Always use a series resistor sized for the lowest supply voltage and the highest current the zener needs.",
    "The band marks the cathode: reversed, it drops about 0.7 V instead of clamping."],
   [ZENER_SRC, DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 27 V value and test current are from the 1N4750A row.",
   "Not wired to the Uno", "zener_1n4750a", ZENER_NOT_WIRED)
