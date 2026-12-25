"""Batch (discrete5): medium-power and small-signal transistors, high-voltage TO-92 parts, an SCR, power MOSFETs in TO-220,
a Schottky rectifier and two 1.3 W zener diodes. Every pin order and rating comes from the manufacturer's datasheet text or
drawing (the sheet is named in each part's sources). Model notes say which geometry is exact and which is approximate."""
from common import S, pin, part, kicad, emit, UNO

ON = "https://www.onsemi.com/download/data-sheet/pdf/"
ST = "https://www.st.com/resource/en/datasheet/"
IF = "https://www.infineon.com/dgdl/"
VI = "https://www.vishay.com/docs/"
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
DO41 = kicad("Diode_THT.pretty/D_DO-41_SOD81_P10.16mm_Horizontal.kicad_mod", "body size, bend spacing")
UNO_NAME = UNO


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=list(wiring or []))
    emit(cid, build, data, sketch_name, sketch)


def W(pin_id, board_pin, via=None):
    d = dict(pin=pin_id, to=f"{UNO_NAME}:{board_pin}")
    if via:
        d["via"] = via
    return d


def to92_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right with the flat face toward you."""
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


def sot32_build(doc, lr):
    return f'''
    """{doc} Units: mm. Approximate TO-126 (SOT-32) outline, the same custom model as BD139. Lead positions left to right
    follow the datasheet pin numbers, flat face toward you. Body, tab and lead sizes are approximate."""
    import kit
    kit.start()
    P = kit.palette()
    kit.box("body", 7.6, 2.7, 11.0, 0, 0, 3.0, P["plastic"], 0.3)
    kit.box("tab", 7.6, 0.6, 8.0, 0, -1.65, 5.0, P["steel"], 0.1)
    kit.part_anchor("die", 0, 0, 9.5)
    kit.part_anchor("tab", 0, -2.0, 9.0)
    for x, nm in {lr!r}:
        kit.box(f"lead_{{nm}}", 0.8, 0.5, 14.0, x, 0, -11.0, P["tin"])
        kit.pin_anchor(nm, x, 0, -12.5)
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


SWITCH_NPN = """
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

SWITCH_PNP = """
// High-side switch: the PNP's emitter goes to the supply, its collector to the load.
// Pin D7 LOW pulls the base low and turns it on; HIGH turns it off.
// Wiring is not listed: connect the base through a 1 kOhm resistor to D7.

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

PWM_LOGIC = """
// PWM a load through a logic-level MOSFET on pin D9.
// Wiring: gate through 220 Ohm to D9 (see this part's wiring list); source to GND.
// Put a flyback diode across any motor or solenoid.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) {
    analogWrite(CTRL, d);
    delay(15);
  }
  for (int d = 255; d >= 0; d -= 3) {
    analogWrite(CTRL, d);
    delay(15);
  }
}
"""

SWITCH_MOSFET = """
// Switch a load on and off from pin D7 through a MOSFET. Use the gate, not the drain, for the Uno.
// Only use this sketch with a part that has been checked for 5 V gate drive (see the gotchas).
// Gate: through a 220 Ohm resistor from D7; source to GND; load between the drain and its supply.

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

PSWITCH_SKETCH = """
// Gate drive for a P-channel high-side switch: the source sits on the supply (not on GND).
// Pin D7 LOW pulls the gate toward ground, HIGH lets it rise to the supply and turn the MOSFET off.
// Put a 10 kOhm resistor from the gate to the source so the gate is not left floating.
// With a 5 V supply, LOW gives only -5 V gate-source: not enough for the datasheet's -10 V rating.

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

SCR_SKETCH = """
// Pulse the gate of a thyristor (SCR) on pin D7: a 10 ms pulse every 3 seconds.
// Wiring: gate through 1 kOhm to D7; cathode to GND; anode to the load's + side.
// Once it fires, it stays on until the anode current drops to almost zero. The gate pulse cannot turn it off.

const int GATE = 7;

void setup() {
  pinMode(GATE, OUTPUT);
  digitalWrite(GATE, LOW);
}

void loop() {
  digitalWrite(GATE, HIGH);
  delay(10);
  digitalWrite(GATE, LOW);
  delay(3000);
}
"""

DROP_SKETCH = """
// Measure the forward drop of a Schottky diode at a few milliamps.
// Wiring: 5 V -> 220 Ohm -> A1 -> diode anode; diode cathode -> A0 -> 1 kOhm -> GND.
// The drop is the anode voltage minus the cathode voltage.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float va = analogRead(A1) * 5.0 / 1023.0;
  float vc = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("forward drop: ");
  Serial.print(va - vc, 3);
  Serial.println(" V");
  delay(500);
}
"""

ZENER_56_SKETCH = """
// Read a 5.6 V zener through a divider on A0. The divider keeps A0 below 5 V.
// Wiring: 9 V supply (not the Uno) -> 330 Ohm -> zener cathode (band end); zener anode -> GND.
// Divider: zener cathode -> 10 kOhm -> A0 -> 10 kOhm -> GND. A0 sees half the zener voltage.

const float DIVIDER = 2.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * DIVIDER;
  Serial.print("zener: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
"""

ZENER_15_SKETCH = """
// Read a 15 V zener through a divider on A0. The divider keeps A0 below 5 V.
// Wiring: 24 V supply (not the Uno) -> 1 kOhm -> zener cathode (band end); zener anode -> GND.
// Divider: zener cathode -> 10 kOhm -> A0 -> 30 kOhm -> GND. A0 sees one quarter of the zener voltage.

const float DIVIDER = 4.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * DIVIDER;
  Serial.print("zener: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
"""

# ------------------------------------------------------------------ BD135 / BD136 (SOT-32 / TO-126)
mk("bd135", "BD135 NPN power transistor", "basic",
   "A medium-power NPN transistor in a plastic SOT-32 case with a metal tab. It switches up to 1.5 A, enough for a small motor, a lamp or a relay.",
   sot32_build("ON Semiconductor BD135 NPN, SOT-32 / TO-126 style.", [(-2.28, "E"), (0.0, "C"), (2.28, "B")]),
   [pin("E", "Emitter", "lead", "Pin 1. To ground in a low-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. Connect the load's low side here. The tab is the collector, so insulate it from a grounded heatsink.", ["pin 2", "tab"]),
    pin("B", "Base", "lead", "Pin 3. The control input. Always put a resistor in series (about 1 kOhm from a 5 V pin) to limit the base current.", ["pin 3"], warn=True)],
   [part("die", "Silicon die", "The NPN chip, bonded to the metal tab."),
    part("tab", "Metal tab (collector)", "Carries the collector current and is the heatsink mounting point.")],
   [["Type", "NPN, medium power"], ["Collector-emitter voltage (VCEO)", "45 V"], ["Collector current", "1.5 A continuous"],
    ["Power", "12.5 W at case 25 C; 1.25 W at ambient 25 C"], ["Package", "SOT-32 (TO-126 style)"]],
   ["BD135 is NPN and its partner BD136 is PNP. They are not interchangeable: an NPN is switched from the ground side, a PNP from the supply side.",
    "The 12.5 W rating needs the tab on a heatsink. In free air the sheet gives only 1.25 W, so keep the current well below 1.5 A without one.",
    "The tab is the collector: insulate it if it touches a grounded chassis."],
   [S("onsemi BD135 datasheet (PDF)", ON + "bd135-d.pdf", "pin order (1 emitter, 2 collector and tab, 3 base), 45 V, 1.5 A, 12.5 W and 1.25 W ratings"),
    S("onsemi BD136 datasheet, same case family (PDF)", ON + "bd136-d.pdf", "complementary pair check")],
   "Approximate TO-126 (SOT-32) outline, the same custom model as BD139. Pin order and ratings come from the ON Semiconductor datasheet text (the sheet calls the case TO-225, CASE 77-09).",
   "Switch a motor or lamp", "switch_bd135", SWITCH_NPN, wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

mk("bd136", "BD136 PNP power transistor", "basic",
   "The PNP partner of the BD135 in the same SOT-32 case. Used on the supply side of a load, or as the other half of a push-pull pair.",
   sot32_build("ON Semiconductor BD136 PNP, SOT-32 / TO-126 style.", [(-2.28, "E"), (0.0, "C"), (2.28, "B")]),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's high side goes here. The tab is the collector.", ["pin 2", "tab"]),
    pin("B", "Base", "lead", "Pin 3. Pull it below the emitter to switch on. Use a resistor between the base and the control pin.", ["pin 3"], warn=True)],
   [part("die", "Silicon die", "The PNP chip, bonded to the metal tab."),
    part("tab", "Metal tab (collector)", "Carries the collector current and is the heatsink mounting point.")],
   [["Type", "PNP, medium power"], ["Collector-emitter voltage (VCEO)", "-45 V"], ["Collector current", "-1.5 A continuous, -3 A peak"],
    ["Power", "12.5 W at case 25 C; 1.25 W at ambient 25 C"], ["Package", "SOT-32 (TO-126 style)"]],
   ["BD136 is PNP. Use it on the supply side of a load. For a load on the ground side, use the BD135 instead.",
    "The base has to go below the emitter to turn it on; a base at the emitter's voltage keeps it off.",
    "The tab is the collector and is at the load's supply side: insulate it from a chassis if you mount it on a heatsink."],
   [S("onsemi BD136 datasheet (PDF)", ON + "bd136-d.pdf", "pin order (1 emitter, 2 collector, 3 base), -45 V, -1.5 A, -3 A peak, 12.5 W and 1.25 W ratings")],
   "Approximate TO-126 (SOT-32) outline, the same custom model as BD139. Pin order and ratings come from the ON Semiconductor datasheet text.",
   "Switch a load from the supply side", "highside_bd136", SWITCH_PNP)

# ------------------------------------------------------------------ BD679 / BD680 (Darlington, SOT-32)
mk("bd679", "BD679 NPN Darlington", "basic",
   "Two transistors in one SOT-32 case for very high gain: a small base current switches up to 4 A. Built-in base resistors keep it from needing much drive.",
   sot32_build("STMicroelectronics BD679 NPN Darlington (BD6xxx datasheet), SOT-32.", [(-2.28, "B"), (0.0, "C"), (2.28, "E")]),
   [pin("B", "Base", "lead", "Pin 1. The control input. Use a resistor from the control pin; the internal base resistors (15 kOhm and 100 Ohm in the sheet's schematic) limit the rest.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's low side goes here. The tab is the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To ground in a low-side switch.", ["pin 3"])],
   [part("die", "Darlington die", "Two NPN transistors in one chip, with the built-in resistors shown in the datasheet's Figure 1."),
    part("tab", "Metal tab (collector)", "Carries the collector current and is the heatsink mounting point.")],
   [["Type", "NPN Darlington, with antiparallel collector-emitter diode"], ["Collector-emitter voltage (VCEO)", "80 V"],
    ["Collector current", "4 A continuous, 6 A peak"], ["Power", "40 W at case 25 C"], ["Package", "SOT-32"]],
   ["The built-in diode runs from emitter to collector. It conducts only when the collector is pulled below the emitter, so it does not clamp the kick from a load on the collector. Keep an external flyback diode across inductive loads.",
    "A Darlington drops more voltage when fully on than a single transistor, so it runs warmer at the same current. Heatsink it for a few amps.",
    "BD680 is the PNP partner; the BD679 pinout is B-C-E, not the BD135's E-C-B."],
   [S("STMicroelectronics BD6xxx datasheet, Rev 5 (PDF)", ST + "bd679.pdf", "pin order (figure 1: B 1, C 2, E 3), 80 V, 4 A, 6 A peak, 40 W, internal R1 15 kOhm and R2 100 Ohm, antiparallel diode")],
   "Approximate SOT-32 outline, the same custom model as BD139. Pin order from the datasheet's schematic (B 1, C 2, E 3). The PNP BD680 shares this datasheet and this pin order.",
   "Drive a DC motor", "switch_bd679", SWITCH_NPN, wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

mk("bd680", "BD680 PNP Darlington", "basic",
   "The PNP partner of the BD679 Darlington, in the same SOT-32 case. Used on the supply side of a load.",
   sot32_build("STMicroelectronics BD680 PNP Darlington (BD6xxx datasheet), SOT-32.", [(-2.28, "B"), (0.0, "C"), (2.28, "E")]),
   [pin("B", "Base", "lead", "Pin 1. Pull it below the emitter to switch on. Use a resistor from the control pin.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "Pin 2, and also the metal tab. The load's high side goes here.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "Pin 3. To the positive supply in a high-side switch.", ["pin 3"])],
   [part("die", "Darlington die", "Two PNP transistors in one chip with the built-in base resistors."),
    part("tab", "Metal tab (collector)", "Carries the collector current and is the heatsink mounting point.")],
   [["Type", "PNP Darlington, with antiparallel diode"], ["Collector-emitter voltage (VCEO)", "-80 V"],
    ["Collector current", "-4 A continuous, -6 A peak"], ["Power", "40 W at case 25 C"], ["Package", "SOT-32"]],
   ["On the PNP the voltage and current ratings are negative, as the sheet notes. The 80 V is a magnitude.",
    "The built-in diode runs from collector to emitter in the reverse direction; add a flyback diode across inductive loads.",
    "A Darlington's saturation voltage is higher than a single transistor's, so it runs warmer at a few amps."],
   [S("STMicroelectronics BD6xxx datasheet, Rev 5 (PDF)", ST + "bd680.pdf", "PNP pin order (B 1, C 2, E 3), -80 V, -4 A, -6 A, 40 W; the sheet's note that PNP voltages and currents are negative")],
   "Approximate SOT-32 outline, the same custom model as BD139. The NPN BD679 shares this datasheet.",
   "Switch a load from the supply side", "highside_bd680", SWITCH_PNP)

# ------------------------------------------------------------------ 2N4401 / 2N4403 / 2N5401 (TO-92, E-B-C)
mk("2n4401", "2N4401 NPN transistor", "basic",
   "A general-purpose NPN in a TO-92 case. It switches up to 600 mA from a logic pin and is the usual next step up from the BC547.",
   to92_build("ON Semiconductor 2N4401 NPN, TO-92 (CASE 29, STYLE 1).", ["E", "B", "C"], "2N4401"),
   [pin("E", "Emitter", "lead", "Pin 1 (left, flat face toward you). To ground in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, always through a resistor (4.7 kOhm from a 5 V pin is a starting value for small loads).", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's low side goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (E) is on the left.")],
   [["Type", "NPN, TO-92"], ["Collector-emitter voltage (VCEO)", "40 V"], ["Collector-base voltage (VCBO)", "60 V"],
    ["Emitter-base voltage", "6 V"], ["Collector current", "600 mA continuous"], ["Power", "625 mW at ambient 25 C"]],
   ["Its pin order is E-B-C. The BC547 is C-B-E, so the two are wired differently even though both are NPN TO-92 parts.",
    "600 mA and 40 V are the limits. A relay coil or small motor needs a flyback diode across it.",
    "Always use a base resistor: a bare base pin from 5 V will overload the Uno pin."],
   [S("ON Semiconductor 2N4401 datasheet (PDF)", ON + "2n4401-d.pdf", "pin order from the package drawing (1 emitter, 2 base, 3 collector), 40 V, 60 V, 6 V, 600 mA, 625 mW"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; the pin order follows the datasheet's drawing. The body marking is illustrative.",
   "Switch an LED or relay", "switch_2n4401", SWITCH_NPN, wiring=[W("B", "D7", via="4.7 kOhm"), W("E", "GND_1")])

mk("2n4403", "2N4403 PNP transistor", "basic",
   "The PNP partner of the 2N4401 in a TO-92 case, with the same E-B-C pin order. Used on the supply side of a load.",
   to92_build("ON Semiconductor 2N4403 PNP, TO-92 (CASE 29, STYLE 1).", ["E", "B", "C"], "2N4403"),
   [pin("E", "Emitter", "lead", "Pin 1 (left). To the positive supply in a high-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. Pull it below the emitter to switch on, through a resistor.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (E) is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage (VCEO)", "40 V (negative on a PNP)"], ["Collector-base voltage (VCBO)", "40 V"],
    ["Emitter-base voltage", "5 V"], ["Collector current", "600 mA continuous"], ["Power", "625 mW at ambient 25 C"]],
   ["A PNP is a high-side switch: the emitter goes to the supply and the base is pulled toward ground to turn it on.",
    "It is not a drop-in for the 2N4401: the PNP needs the supply and ground swapped in the circuit, even though the pin order (E-B-C) is the same.",
    "A base at the emitter's voltage keeps it off; a floating base can leave it partly on."],
   [S("ON Semiconductor 2N4403 datasheet (PDF)", ON + "2n4403-d.pdf", "pin order from the package drawing (1 emitter, 2 base, 3 collector), 40 V, 40 V, 5 V, 600 mA, 625 mW"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; the pin order follows the datasheet's drawing.",
   "Switch a load from the supply side", "highside_2n4403", SWITCH_PNP)

mk("2n5401", "2N5401 PNP high-voltage transistor", "basic",
   "A PNP in a TO-92 case for 150 V collector-emitter. Use it for amplifiers and drivers that work above the 40 V of the 2N4403.",
   to92_build("ON Semiconductor 2N5401 PNP high-voltage, TO-92 (CASE 29, STYLE 1).", ["E", "B", "C"], "2N5401"),
   [pin("E", "Emitter", "lead", "Pin 1 (left). The supply side.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The output side.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (E) is on the left.")],
   [["Type", "PNP, high voltage, TO-92"], ["Collector-emitter voltage (VCEO)", "-150 V"], ["Collector-base voltage (VCBO)", "-160 V"],
    ["Emitter-base voltage", "-5 V"], ["Collector current", "-600 mA continuous"], ["Power", "625 mW at ambient 25 C"]],
   ["150 V is the limit between collector and emitter. It is a small transistor: 600 mA and 625 mW are the real limits.",
    "The pin order is E-B-C, the same as the 2N4403. The BC557 is C-B-E, so do not swap the two by eye.",
    "For high voltage, keep the base resistor large enough to limit the drive current."],
   [S("ON Semiconductor 2N5401 datasheet (PDF)", ON + "2n5401-d.pdf", "pin order from the package drawing (1 emitter, 2 base, 3 collector), 150 V, 160 V, 5 V, 600 mA, 625 mW"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; the pin order follows the datasheet's drawing.",
   "Drive a high-voltage load", "highside_2n5401", SWITCH_PNP)

# ------------------------------------------------------------------ MPSA42 / MPSA92 / MPSA13
mk("mpsa42", "MPSA42 high-voltage NPN", "basic",
   "A 300 V NPN in a TO-92 case for switching up to 500 mA where the voltage across the switch is high.",
   to92_build("ON Semiconductor MPSA42 NPN, TO-92 (CASE 29-11, STYLE 1).", ["E", "B", "C"], "MPSA42"),
   [pin("E", "Emitter", "lead", "Pin 1 (left). To ground in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The high-voltage side goes here. Keep the voltage across it below 300 V.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (E) is on the left.")],
   [["Type", "NPN high voltage, TO-92"], ["Collector-emitter voltage (VCEO)", "300 V"], ["Collector-base voltage (VCBO)", "300 V"],
    ["Emitter-base voltage", "6 V"], ["Collector current", "500 mA continuous"], ["Power", "625 mW at ambient 25 C"]],
   ["The 300 V rating is across the collector and emitter. The MPSA43 in the same sheet is the 200 V version.",
    "500 mA and 625 mW are the real limits: a high voltage with a few milliamps is the normal use.",
    "The pin order is E-B-C, not the C-B-E of the BC547."],
   [S("ON Semiconductor MPSA42 datasheet (PDF)", ON + "mpsa42-d.pdf", "pin order from the symbol (1 emitter, 2 base, 3 collector), VCEO 300 V, VCBO 300 V, VEBO 6 V, 500 mA, 625 mW"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; the pin order follows the datasheet's symbol drawing.",
   "Switch a high-voltage load", "switch_mpsa42", SWITCH_NPN, wiring=[W("B", "D7", via="10 kOhm"), W("E", "GND_1")])

mk("mpsa92", "MPSA92 high-voltage PNP", "basic",
   "The 300 V PNP partner of the MPSA42, in TO-92. Used on the supply side of a high-voltage load.",
   to92_build("ON Semiconductor MPSA92 PNP, TO-92 (CASE 29-11, STYLE 1).", ["E", "B", "C"], "MPSA92"),
   [pin("E", "Emitter", "lead", "Pin 1 (left). The supply side.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor. Pull it below the emitter to switch on.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's high side.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (E) is on the left.")],
   [["Type", "PNP high voltage, TO-92"], ["Collector-emitter voltage (VCEO)", "-300 V"], ["Collector-base voltage (VCBO)", "-300 V"],
    ["Emitter-base voltage", "-5 V"], ["Collector current", "-500 mA continuous"], ["Power", "625 mW at ambient 25 C"]],
   ["The sheet's negative signs are for the PNP. The MPSA93 in the same sheet is the 200 V version.",
    "500 mA and 625 mW are the real limits.",
    "Its pin order is E-B-C, like the MPSA42 and the 2N4403, not the C-B-E of the BC557."],
   [S("ON Semiconductor MPSA92/MPSA93 datasheet (PDF)", ON + "mpsa92-d.pdf", "pin order from the symbol (1 emitter, 2 base, 3 collector), VCEO -300 V, VCBO -300 V, VEBO -5 V, -500 mA, 625 mW"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; the pin order follows the datasheet's symbol drawing.",
   "Drive a high-voltage load from the supply", "highside_mpsa92", SWITCH_PNP)

mk("mpsa13", "MPSA13 Darlington NPN", "basic",
   "A Darlington pair in TO-92 with very high gain: a few microamps on the base switch 500 mA. Good for sensors and high-gain amplifiers.",
   to92_build("ON Semiconductor MPSA13 Darlington NPN, TO-92 (CASE 29, STYLE 1).", ["E", "B", "C"], "MPSA13"),
   [pin("E", "Emitter", "lead", "Pin 1 (left). To ground.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. Input with a very small base current; a resistor from the control pin is still required.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's low side.", ["pin 3"])],
   [part("die", "Darlington die", "Two NPN transistors in one TO-92 package.")],
   [["Type", "NPN Darlington, TO-92"], ["Collector-emitter voltage (VCES)", "30 V"], ["Collector-base voltage (VCBO)", "30 V"],
    ["Emitter-base voltage", "10 V"], ["Collector current", "500 mA continuous"], ["Power", "625 mW at ambient 25 C"]],
   ["A Darlington drops more voltage than a single transistor when it is on, so it runs warmer at the same current.",
    "Its limit is 30 V between collector and emitter; the sheet labels it VCES.",
    "Its pin order is E-B-C, the same as the MPSA42."],
   [S("ON Semiconductor MPSA13 datasheet (PDF)", ON + "mpsa13-d.pdf", "pin order from the symbol (1 emitter, 2 base, 3 collector), VCES 30 V, VCBO 30 V, VEBO 10 V, 500 mA, 625 mW"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; the pin order follows the datasheet's symbol drawing.",
   "Switch a sensor-driven relay", "switch_mpsa13", SWITCH_NPN, wiring=[W("B", "D7", via="10 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ 2N5060 (SCR, TO-92)
mk("2n5060", "2N5060 sensitive-gate SCR", "basic",
   "A thyristor (silicon-controlled rectifier) in a TO-92 case. A short gate pulse switches it on, and it stays on until its anode current drops away.",
   to92_build("ON Semiconductor 2N5060 sensitive-gate SCR, TO-92 (CASE 29, STYLE 10).", ["K", "G", "A"], "2N5060"),
   [pin("K", "Cathode", "cathode", "Pin 1 (left). To ground for a low-side load.", ["pin 1"]),
    pin("G", "Gate", "ctl", "Pin 2. The trigger input. A 200 microamp pulse is enough (sheet maximum). Use a series resistor from the Uno pin.", ["pin 2"], warn=True),
    pin("A", "Anode", "anode", "Pin 3. The load's supply side. Current flows from here to the cathode when it is on.", ["pin 3"])],
   [part("die", "Thyristor chip", "Four layers of silicon: a small pulse on the sensitive gate turns it on, but only the anode current falling away turns it off.")],
   [["Type", "Sensitive-gate SCR, TO-92"], ["Repetitive off-state voltage (VDRM)", "30 V for the 2N5060 (60, 100 and 200 V for the 2N5061, 2N5062 and 2N5064)"],
    ["On-state current (RMS)", "0.8 A"], ["Surge current (60 Hz, one cycle)", "10 A"], ["Gate trigger current", "200 microamp max (sensitive gate)"]],
   ["It latches: once fired, it stays on after the gate pulse ends. The only way to switch it off is to drop the anode current to almost zero.",
    "The 2N5060 is rated 30 V. The 2N5061/62/64 in the same sheet are the higher-voltage versions.",
    "Mains use needs isolation, a fuse and a proper design. Keep this part to low-voltage DC demonstrations."],
   [S("ON Semiconductor 2N5060 series datasheet (PDF)", ON + "2n5060-d.pdf", "pin order from the table (1 cathode, 2 gate, 3 anode), VDRM 30 V for the 2N5060, 0.8 A RMS, 10 A surge, 200 uA gate trigger"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; the pin order follows the datasheet's pin assignment table.",
   "Pulse the gate of a thyristor", "scr_2n5060", SCR_SKETCH,
   wiring=[])

# ------------------------------------------------------------------ MOSFETs in TO-220
mk("fqp30n06l", "FQP30N06L logic-level MOSFET", "basic",
   "A 60 V, 32 A N-channel MOSFET for switching motors, lamps and LED strips. The L means it is designed for logic-level gate drive.",
   to220_build("Fairchild/onsemi FQP30N06L N-channel logic-level MOSFET, TO-220.", ["G", "D", "S"], "FQP30N06L"),
   [pin("G", "Gate", "lead", "Control input. Put 220 Ohm in series with it from the Uno pin, and a 10 kOhm pull-down to ground so the gate is not floating.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load. The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage (VDSS)", "60 V"], ["Drain current", "32 A at case 25 C; 22.6 A at 100 C"],
    ["On resistance (RDS(on))", "35 mOhm max at 10 V gate, 16 A"], ["Gate-source voltage", "+-20 V max"], ["Package", "TO-220"]],
   ["The 35 mOhm figure is quoted for a 10 V gate. Check the sheet's curves before you rely on a 5 V gate drive.",
    "The gate voltage limit is +-20 V. Do not connect the gate to a supply above that.",
    "A motor or solenoid needs a flyback diode across it."],
   [S("Fairchild/onsemi FQP30N06L datasheet (PDF)", ON + "fqp30n06l-d.pdf", "pin order (G, D, S) from the package drawing, 60 V, 32 A, 35 mOhm at 10 V, +-20 V gate"), TO220],
   "Outline and lead spacing follow KiCad's TO-220 footprint; the pin order follows the datasheet's package drawing.",
   "PWM a motor or LED strip", "pwm_fqp30n06l", PWM_LOGIC, camera=(30, 26, 44),
   wiring=[W("G", "D9", via="220 Ohm"), W("S", "GND_1")])

mk("fqp27p06", "FQP27P06 P-channel MOSFET", "basic",
   "A 60 V, 27 A P-channel MOSFET for switching the positive supply to a load. It is the high-side partner of the FQP30N06L.",
   to220_build("Fairchild/onsemi FQP27P06 P-channel MOSFET, TO-220.", ["G", "D", "S"], "FQP27P06"),
   [pin("G", "Gate", "lead", "Control input. Pull it toward ground to turn on (the source is at the supply). Keep it within +-25 V of the source.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the load's low side. The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To the positive supply.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage (VDSS)", "-60 V"], ["Drain current", "-27 A at case 25 C; -19.1 A at 100 C"],
    ["On resistance (RDS(on))", "70 mOhm max at -10 V gate, -13.5 A"], ["Gate-source voltage", "+-25 V max"], ["Package", "TO-220"]],
   ["From a 5 V supply, a 0 V gate gives only -5 V gate-source. The sheet's 70 mOhm figure is at -10 V, so use a 12 V supply or a gate driver.",
    "A P-channel is a high-side switch: the source goes to the supply, the drain to the load.",
    "The gate needs a pull-up to the source (for example 10 kOhm) so it turns off when the control pin is released."],
   [S("Fairchild/onsemi FQP27P06 datasheet (PDF)", ON + "fqp27p06-d.pdf", "pin order (G, D, S) from the package drawing, -60 V, -27 A, 70 mOhm at -10 V, +-25 V gate"), TO220],
   "Outline and lead spacing follow KiCad's TO-220 footprint; the pin order follows the datasheet's package drawing.",
   "Switch the supply to a load (P-channel)", "gate_fqp27p06", PSWITCH_SKETCH, camera=(30, 26, 44))

mk("stp55nf06", "STP55NF06 N-channel MOSFET", "basic",
   "A 60 V, 50 A N-channel MOSFET for high-current DC switching, in the TO-220 package. Standard gate drive, not logic-level.",
   to220_build("STMicroelectronics STP55NF06 N-channel MOSFET, TO-220.", ["G", "D", "S"], "STP55NF06"),
   [pin("G", "Gate", "lead", "Control input (pin 1). Not a logic-level gate: use a 10 V gate drive, not a 5 V Uno pin.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load (pin 2). The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground (pin 3).", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage (VDSS)", "60 V"], ["On resistance (RDS(on))", "less than 0.018 Ohm"], ["Drain current", "50 A"], ["Package", "TO-220"]],
   ["The 18 mOhm figure is at a 10 V gate (test at 27.5 A). The gate threshold is 2 V to 4 V, so a 5 V pin gives little margin: use a 10 V gate supply.",
    "The sheet lists a separate FP (fully insulated) version with a lower current rating. This model is the TO-220 tab version only.",
    "A motor or solenoid needs a flyback diode across it."],
   [S("STMicroelectronics STP55NF06 datasheet (PDF)", ST + "stp55nf06.pdf", "pin order (figure 1: G(1), D(2 or TAB), S(3)), 60 V, RDS(on) < 0.018 Ohm, 50 A"), TO220],
   "Outline and lead spacing follow KiCad's TO-220 footprint; the pin order follows the datasheet's figure 1.",
   "Switch a 50 A-class load", "switch_stp55nf06", SWITCH_MOSFET, camera=(30, 26, 44))

mk("irf630", "IRF630 N-channel MOSFET (ST)", "basic",
   "A 200 V, 9 A N-channel MOSFET in TO-220 for mains-free switching and DC-DC converters. Not a logic-level part.",
   to220_build("STMicroelectronics IRF630 N-channel MOSFET, TO-220.", ["G", "D", "S"], "IRF630"),
   [pin("G", "Gate", "lead", "Control input (pin 1). Not logic-level; a 10 V drive gives the rated resistance.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load (pin 2). The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground (pin 3).", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage (VDS)", "200 V"], ["On resistance (RDS(on))", "0.40 Ohm max"], ["Drain current", "9 A"], ["Package", "TO-220"]],
   ["At 4 A, 0.40 Ohm dissipates about 6.4 W (I squared times R), so it needs a heatsink.",
    "Not a logic-level part: the sheet gives its resistance at a 10 V gate.",
    "The tab is the drain. A chassis or heatsink at ground needs insulation."],
   [S("STMicroelectronics IRF630 datasheet (PDF)", ST + "irf630.pdf", "pin order (D(2, TAB), G(1), S(3)), 200 V, 0.40 Ohm, 9 A"), TO220],
   "Outline and lead spacing follow KiCad's TO-220 footprint; the pin order follows the datasheet's pin marks.",
   "Switch a 200 V-class load", "switch_irf630", SWITCH_MOSFET, camera=(30, 26, 44))

mk("irfz44n", "IRFZ44N N-channel MOSFET", "basic",
   "A 55 V, 49 A N-channel power MOSFET in TO-220 for motors and high-current switching. The standard-gate version, not logic-level.",
   to220_build("Infineon IRFZ44N N-channel MOSFET, TO-220AB.", ["G", "D", "S"], "IRFZ44N"),
   [pin("G", "Gate", "lead", "Control input (pin 1). Needs about 10 V to reach the rated resistance. The IRLZ44N is the logic-level version.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load (pin 2). The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground (pin 3).", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage (V(BR)DSS)", "55 V"], ["Drain current", "49 A"], ["On resistance (RDS(on))", "17.5 mOhm max at 10 V gate"], ["Package", "TO-220AB"]],
   ["The 17.5 mOhm figure needs a 10 V gate. From a 5 V pin it will run hot.",
    "Heatsink it for more than a few amps.",
    "The tab is the drain. Insulate it from a grounded chassis."],
   [S("Infineon IRFZ44N datasheet (PDF)", IF + "irfz44npbf.pdf", "pin order (G, D, S) from the package legend, 55 V, 49 A, 17.5 mOhm at 10 V"), TO220],
   "Outline and lead spacing follow KiCad's TO-220 footprint; the pin order follows the datasheet's package legend.",
   "Switch a motor", "switch_irfz44n", SWITCH_MOSFET, camera=(30, 26, 44))

mk("irl540n", "IRL540N logic-level MOSFET", "basic",
   "A 100 V, 36 A logic-level N-channel MOSFET in TO-220. It has a rated resistance at 5 V gate drive, which the IRFZ44N does not.",
   to220_build("Infineon IRL540N logic-level N-channel MOSFET, TO-220AB.", ["G", "D", "S"], "IRL540N"),
   [pin("G", "Gate", "lead", "Control input (pin 1). The sheet rates it at 5 V gate as well as 10 V. Use a 220 Ohm series resistor from the Uno.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load (pin 2). The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground (pin 3).", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage (V(BR)DSS)", "100 V"], ["Drain current", "36 A"],
    ["On resistance (RDS(on))", "44 mOhm max at 10 V; 63 mOhm max at 5 V (18 A)"], ["Package", "TO-220AB"]],
   ["The 63 mOhm figure at 5 V is the sheet's number for 18 A. Expect more heat at 5 V than at 10 V.",
    "Logic-level does not mean it fully switches at 3.3 V: check the sheet before driving it from a 3.3 V board.",
    "A motor or solenoid needs a flyback diode across it."],
   [S("Infineon IRL540N datasheet (PDF)", IF + "irl540npbf.pdf", "pin order (G, D, S) from the package legend, 100 V, 36 A, 44 mOhm at 10 V, 63 mOhm at 5 V"), TO220],
   "Outline and lead spacing follow KiCad's TO-220 footprint; the pin order follows the datasheet's package legend.",
   "PWM an LED strip or motor at 5 V", "pwm_irl540n", PWM_LOGIC, camera=(30, 26, 44),
   wiring=[W("G", "D9", via="220 Ohm"), W("S", "GND_1")])

# ------------------------------------------------------------------ 1N5817 (Schottky, DO-41)
mk("1n5817", "1N5817 Schottky diode", "basic",
   "The lowest-voltage member of the 1N5817-1N5819 Schottky family: 1 A, 20 V reverse, with a forward drop of 0.45 V at 1 A, lower than a silicon diode's.",
   axial_build("Vishay 1N5817 Schottky barrier rectifier, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "Current flows in here. No band on this end.", ["no band"]),
    pin("K", "Cathode", "cathode", "Current flows out. Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Metal-semiconductor junction", "A Schottky junction: lower forward drop and faster than a silicon PN junction, but more reverse leakage.")],
   [["Repetitive peak reverse voltage (VRRM)", "20 V"], ["Average forward current", "1.0 A at lead 9.5 mm, TL 90 C"],
    ["Surge current (8.3 ms)", "25 A"], ["Forward voltage at 1 A", "0.45 V (1N5817 value in the sheet's 1 A column)"], ["Package", "DO-41"]],
   ["Only 20 V reverse. The 1N5818 is 30 V and the 1N5819 is 40 V in the same sheet.",
    "It leaks more reverse current than a silicon diode, especially when hot.",
    "A forward drop of 0.45 V is still a real loss at 1 A: plan for it in a low-voltage supply."],
   [S("Vishay 1N5817-1N5819 datasheet (PDF)", VI + "88525/1n5817.pdf", "VRRM 20 V, IF(AV) 1.0 A, IFSM 25 A, VF 0.45 V at 1 A (1N5817 column), band = cathode"), DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 0.45 V forward drop is the first value of the sheet's 1 A column, the one for the 1N5817.",
   "Measure the forward drop", "drop_1n5817", DROP_SKETCH)

# ------------------------------------------------------------------ 1N4734A / 1N4744A (zener, DO-41)
mk("1n4734a", "1N4734A 5.6 V zener diode", "basic",
   "A 5.6 V zener in a DO-41 glass case. Reverse-biased, it holds the voltage at 5.6 V, the reference for simple regulators and clamps.",
   axial_build("Vishay 1N4728A-1N4764A zener series, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "The end without the band. Connect it to the lower voltage (ground side).", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. Connect it to the higher voltage. It conducts in reverse at 5.6 V.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Zener junction", "A reverse-breakdown junction: it holds the voltage near 5.6 V over a range of currents.")],
   [["Nominal zener voltage (VZ)", "5.6 V (standard tolerance 5 %)"], ["Power dissipation", "1.3 W (leads 4 mm from the case, 25 C)"],
    ["Maximum current", "about 230 mA (1.3 W / 5.6 V)"], ["Package", "DO-41"]],
   ["Always use a series resistor. Without it the zener draws whatever current the supply can give and overheats.",
    "The tolerance is 5 %, so the real voltage varies: measure it in your circuit.",
    "The band marks the cathode: reversing it leaves the zener forward biased, where it drops about 0.7 V instead."],
   [S("Vishay 1N4728A-1N4764A zener datasheet (PDF)", VI + "85816/1n4728a.pdf", "VZ nominal 5.6 V (1N4734A row), Ptot 1300 mW, +-5 % tolerance, band = cathode"), DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 1.3 W dissipation is the sheet's absolute maximum.",
   "Read the zener voltage through a divider", "zener_1n4734a", ZENER_56_SKETCH)

mk("1n4744a", "1N4744A 15 V zener diode", "basic",
   "A 15 V zener in a DO-41 glass case: the higher-voltage member of the 1N47xxA family, for a 12 V or 15 V reference.",
   axial_build("Vishay 1N4728A-1N4764A zener series, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "anode", "The end without the band. Connect it to the lower voltage (ground side).", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. Connect it to the higher voltage. It conducts in reverse at 15 V.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."),
    part("junction", "Zener junction", "A reverse-breakdown junction: it holds the voltage near 15 V over a range of currents.")],
   [["Nominal zener voltage (VZ)", "15 V (standard tolerance 5 %)"], ["Power dissipation", "1.3 W (leads 4 mm from the case, 25 C)"],
    ["Maximum current", "about 87 mA (1.3 W / 15 V)"], ["Package", "DO-41"]],
   ["Always use a series resistor, sized for the lowest supply voltage and the highest current the zener needs.",
    "At 15 V it can be used only from a supply above 15 V. A 5 V Uno pin cannot reach the breakdown.",
    "The band marks the cathode: reversed, it is forward biased and drops about 0.7 V."],
   [S("Vishay 1N4728A-1N4764A zener datasheet (PDF)", VI + "85816/1n4728a.pdf", "VZ nominal 15 V (1N4744A row), Ptot 1300 mW, +-5 % tolerance, band = cathode"), DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint. The 1.3 W dissipation is the sheet's absolute maximum.",
   "Read the zener voltage through a divider", "zener_1n4744a", ZENER_15_SKETCH)
