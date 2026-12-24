"""Batch: power transistors, MOSFETs, a TO-3 power transistor and small signal diodes.
Pin order is taken from each datasheet's pin assignment text (or the case drawing's pin list);
ratings are the headline values printed in the same document."""
from common import S, pin, part, kicad, emit, UNO

ON = "https://www.onsemi.com/download/data-sheet/pdf/"
IFX = "https://www.infineon.com/dgdl/"
VI = "https://www.vishay.com/docs/"
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
DO41 = kicad("Diode_THT.pretty/D_DO-41_SOD81_P10.16mm_Horizontal.kicad_mod", "body size, bend spacing")
G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def to220_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins follow the datasheet."""
    import kit, fam
    kit.start()
    fam.to220({pins!r}, {label!r})
    kit.export()
    '''


def axial_build(doc, a, k, body_len, body_r, colour, band, lead_r=0.28, pitch=10.16):
    return f'''
    """{doc} Units: mm. Body size and bend spacing approximate unless noted in model_notes."""
    import kit
    kit.start()
    P = kit.palette()
    Z = 1.8
    kit.axial("body", {body_len}, {body_r}, {pitch}, Z, kit.mat("body", {colour}, 0, .45), P["tin"], {lead_r})
    kit.band("band", 1.9, {body_r + 0.02}, 0.7, Z, kit.mat("band", {band}, 0.3, .45))
    kit.part_anchor("band", 1.9, 0, Z + 2.2)
    kit.part_anchor("junction", -0.6, 0, Z + 2.2)
    kit.pin_anchor({a!r}, -{pitch / 2}, 0, -10.0)
    kit.pin_anchor({k!r}, {pitch / 2}, 0, -10.0)
    kit.export()
    '''


SWITCH_SKETCH = """
// Switch a load from pin 7 through the transistor: on for a second, off for a second.
// Wiring: see this part's wiring list; the load sits between its supply and the collector/drain.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, HIGH); delay(1000);
  digitalWrite(CTRL, LOW);  delay(1000);
}
"""

PWM_SKETCH = """
// PWM a load (LED strip, motor) through a power transistor on pin 9.
// Wiring: see this part's wiring list; motors also need a flyback diode across them.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) { analogWrite(CTRL, d); delay(15); }
  for (int d = 255; d >= 0; d -= 3) { analogWrite(CTRL, d); delay(15); }
}
"""

DIODE_SKETCH = """
// Read the voltage across a series diode: the supply minus the diode drop.
// Wiring: 5V -> 220 Ohm -> diode anode; diode cathode -> A0 -> 1 kOhm -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("voltage at the cathode: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
"""

ZENER_SKETCH = """
// Read a zener regulator's output on A0 and compare it with the zener voltage.
// Wiring: 5V -> 470 Ohm -> zener cathode (band) -> A0; zener anode -> GND

const float ZENER_V = {v};

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print(v, 2);
  Serial.print(" V (zener is ");
  Serial.print(ZENER_V, 1);
  Serial.println(" V)");
  delay(500);
}}
"""

# ------------------------------------------------------------------ BD139 (TO-225 / TO-126 outline)
mk("bd139", "BD139 NPN power transistor", "basic",
   "A medium-power NPN in a plastic tab package: switches up to 1.5 A from a small base current, and is a classic audio driver.",
   '''
   """ON Semiconductor BD139 NPN, TO-225 (TO-126) outline. Units: mm. Pin order from the datasheet's case drawing
   (CASE 77-09). Body and tab size are approximate; the tab is the collector."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 7.6, 2.7, 11.0, 0, 0, 3.0, P["plastic"], 0.3)
   kit.box("tab", 7.6, 0.6, 8.0, 0, -1.65, 5.0, P["steel"], 0.1)
   kit.part_anchor("die", 0, 0, 9.5)
   kit.part_anchor("tab", 0, -2.0, 9.0)
   for x, nm in ((-2.28, "E"), (0.0, "C"), (2.28, "B")):
       kit.box(f"lead_{nm}", 0.8, 0.5, 14.0, x, 0, -11.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -12.5)
   kit.export()
   ''',
   [pin("E", "Emitter", "lead", "To ground in a low-side switch.", ["pin 1"]),
    pin("C", "Collector", "lead", "To the low side of the load. The metal tab is also the collector.", ["pin 2", "tab"]),
    pin("B", "Base", "lead", "Control input, through a resistor (1 kOhm from a 5 V pin is a common start).", ["pin 3"], warn=True)],
   [part("tab", "Tab (collector)", "The tab is electrically the collector: insulate it from a grounded heatsink."),
    part("die", "NPN die", "A medium-power NPN chip. It needs a few milliamps of base current to turn fully on.")],
   [["Type", "NPN, plastic TO-225"], ["Collector-emitter voltage", "80 V (BD139)"], ["Collector current", "1.5 A"], ["Power", "12.5 W (with heatsink)"]],
   ["Its pin order (E, C, B) is not the same as the BC547's (C, B, E). Check before you wire.",
    "The BD140 is its PNP partner with the same pin order. Do not mix them up in a push-pull stage.",
    "1.5 A is the limit; use a TIP120 or a MOSFET for more current."],
   [S("ON Semiconductor BD135 / BD137 / BD139 datasheet (PDF)", ON + "bd135-d.pdf",
      "pin order E-C-B (case drawing), 1.5 A, 12.5 W, complementary to BD140")],
   "Outline approximate: the datasheet gives the TO-225 case drawing; this model uses a rounded-top plastic body and a rear tab.",
   "Switch a small load", "switch_bd139", SWITCH_SKETCH,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="1 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")], camera=(30, 26, 44))

# ------------------------------------------------------------------ BD140 (PNP)
mk("bd140", "BD140 PNP power transistor", "basic",
   "The PNP partner of the BD139: a medium-power switch for the high side of a load, with the emitter toward the supply.",
   '''
   """ON Semiconductor BD140 PNP, TO-225 (TO-126) outline. Units: mm. Pin order from the datasheet's case drawing
   (CASE 77-09). Body and tab size are approximate; the tab is the collector."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 7.6, 2.7, 11.0, 0, 0, 3.0, P["plastic"], 0.3)
   kit.box("tab", 7.6, 0.6, 8.0, 0, -1.65, 5.0, P["steel"], 0.1)
   kit.part_anchor("die", 0, 0, 9.5)
   kit.part_anchor("tab", 0, -2.0, 9.0)
   for x, nm in ((-2.28, "E"), (0.0, "C"), (2.28, "B")):
       kit.box(f"lead_{nm}", 0.8, 0.5, 14.0, x, 0, -11.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -12.5)
   kit.export()
   ''',
   [pin("E", "Emitter", "lead", "To the positive supply (high-side switch).", ["pin 1"]),
    pin("C", "Collector", "lead", "To the load. The metal tab is also the collector.", ["pin 2", "tab"]),
    pin("B", "Base", "lead", "Pulled low to turn on. A 1 kOhm resistor to the control pin is typical.", ["pin 3"], warn=True)],
   [part("tab", "Tab (collector)", "Electrically the collector: insulate it from a grounded heatsink."),
    part("die", "PNP die", "A medium-power PNP chip. The base must sit a diode drop below the emitter to turn it on.")],
   [["Type", "PNP, plastic TO-225"], ["Collector-emitter voltage", "80 V (BD140)"], ["Collector current", "1.5 A"], ["Power", "12.5 W (with heatsink)"]],
   ["It turns on when the base is pulled LOW, the opposite of an NPN.",
    "Its pin order (E, C, B) matches the BD139; the body looks the same, so check the part number.",
    "1.5 A is the limit."],
   [S("ON Semiconductor BD136 / BD138 / BD140 datasheet (PDF)", ON + "bd136-d.pdf",
      "pin order E-C-B (case drawing), 1.5 A, 12.5 W, complementary to BD139")],
   "Outline approximate: the datasheet gives the TO-225 case drawing; this model uses a rounded-top plastic body and a rear tab.",
   "High-side switch", "switch_bd140", """
   // High-side switch: LOW on pin 7 turns the PNP on, feeding the load from the supply.
   // Wiring: see this part's wiring list. The load's other end goes to GND.

   const int CTRL = 7;

   void setup() {
     pinMode(CTRL, OUTPUT);
     digitalWrite(CTRL, HIGH);   // start off
   }

   void loop() {
     digitalWrite(CTRL, LOW);  delay(1000);   // on
     digitalWrite(CTRL, HIGH); delay(1000);   // off
   }
   """,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="1 kOhm"), dict(pin="E", to=f"{UNO}:5V")], camera=(30, 26, 44))

# ------------------------------------------------------------------ TIP32C
mk("tip32c", "TIP32C PNP power transistor", "basic",
   "A 3 A PNP power transistor in a TO-220 case: the high-side partner of the TIP31C for small motors and solenoids.",
   to220_build("TIP32C PNP, TO-220. Pin order from the TIP31/TIP32 datasheet (1 Base, 2 Collector, 3 Emitter).", ["B", "C", "E"], "TIP32C"),
   [pin("B", "Base", "lead", "Pulled low to turn on, through a resistor.", ["pin 1"]),
    pin("C", "Collector", "lead", "To the load. The tab is also the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "To the positive supply in a high-side switch.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector: insulate it from a grounded heatsink."),
    part("die", "PNP die", "A power PNP chip. Its base must go below the emitter to conduct.")],
   [["Type", "PNP, TO-220"], ["Collector current", "3 A"], ["Collector-emitter voltage", "100 V (TIP32C)"], ["Power", "40 W (with heatsink)"]],
   ["A PNP needs its base pulled LOW to turn on: the opposite of the TIP31C.",
    "3 A continuous is the limit: without a heatsink it runs out of power well before that.",
    "Motors and relays need a flyback diode across them."],
   [S("ON Semiconductor TIP31 / TIP32 datasheet (PDF)", ON + "tip31a-d.pdf", "pin order (TO-220), 3 A, 40 W, 100 V suffix C")],
   "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet.",
   "High-side switch", "switch_tip32c", """
   // High-side PNP switch: LOW on pin 7 turns it on.
   // Wiring: see this part's wiring list.

   const int CTRL = 7;

   void setup() {
     pinMode(CTRL, OUTPUT);
     digitalWrite(CTRL, HIGH);
   }

   void loop() {
     digitalWrite(CTRL, LOW);  delay(1000);
     digitalWrite(CTRL, HIGH); delay(1000);
   }
   """,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="1 kOhm"), dict(pin="E", to=f"{UNO}:5V")], camera=(30, 26, 44))

# ------------------------------------------------------------------ TIP122
mk("tip122", "TIP122 Darlington transistor (5 A, 100 V)", "basic",
   "The 100 V member of the TIP120 family: a Darlington NPN that switches up to 5 A from a small base current.",
   to220_build("TIP122 NPN Darlington, TO-220 (style 1: 1 Base, 2 Collector, 3 Emitter). Source: TIP120/121/122 datasheet.", ["B", "C", "E"], "TIP122"),
   [pin("B", "Base", "lead", "Control input through a resistor (1 kOhm from a 5 V pin).", ["pin 1"]),
    pin("C", "Collector", "lead", "To the low side of the load. The tab is also the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Darlington pair", "Two NPN transistors in one package, with built-in base-emitter resistors.")],
   [["Type", "NPN Darlington, TO-220"], ["Collector current", "5 A"], ["Collector-emitter voltage", "100 V (TIP122)"], ["Package", "TO-220"]],
   ["A Darlington's on-state drop is well above a MOSFET's at the same current, so it heats up more (see VCE(sat) in the datasheet).",
    "The TIP120 is the 60 V member: they are not interchangeable at higher voltages.",
    "Motors and solenoids need a flyback diode."],
   [S("ON Semiconductor TIP120 / TIP121 / TIP122 datasheet (PDF)", ON + "tip120-d.pdf", "pin order (style 1), 100 V and 5 A for TIP122")],
   "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet.",
   "PWM a motor", "pwm_tip122", PWM_SKETCH, camera=(30, 26, 44),
   wiring=[dict(pin="B", to=f"{UNO}:D9", via="1 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ TIP125
mk("tip125", "TIP125 PNP Darlington transistor", "basic",
   "The PNP Darlington partner of the TIP120: switches a 5 A load on the high side from a small base current.",
   to220_build("TIP125 PNP Darlington, TO-220 (pin order from the TIP120 family datasheet, style 1).", ["B", "C", "E"], "TIP125"),
   [pin("B", "Base", "lead", "Pulled low to turn on, through a resistor.", ["pin 1"]),
    pin("C", "Collector", "lead", "To the load. The tab is also the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "To the positive supply in a high-side switch.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it from a grounded heatsink."),
    part("die", "PNP Darlington pair", "Two PNP transistors in one package, with built-in base-emitter resistors.")],
   [["Type", "PNP Darlington, TO-220"], ["Collector current", "5 A"], ["Collector-emitter voltage", "60 V (TIP125)"], ["Package", "TO-220"]],
   ["It turns on when the base is pulled LOW.",
    "Like the TIP120 family it is a Darlington: it runs hot at high current, so heatsink it for amps.",
    "Motors and solenoids need a flyback diode."],
   [S("ON Semiconductor TIP120 / TIP121 / TIP122 datasheet (PDF)", ON + "tip120-d.pdf", "same family sheet covers TIP125-127 (PNP): pin order, 60 V for TIP125")],
   "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet.",
   "High-side switch", "switch_tip125", """
   // High-side PNP Darlington switch: LOW on pin 7 turns it on.
   // Wiring: see this part's wiring list.

   const int CTRL = 7;

   void setup() {
     pinMode(CTRL, OUTPUT);
     digitalWrite(CTRL, HIGH);
   }

   void loop() {
     digitalWrite(CTRL, LOW);  delay(1000);
     digitalWrite(CTRL, HIGH); delay(1000);
   }
   """,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="1 kOhm"), dict(pin="E", to=f"{UNO}:5V")], camera=(30, 26, 44))

# ------------------------------------------------------------------ MJE3055
mk("mje3055", "MJE3055 NPN power transistor (10 A)", "basic",
   "A 10 A, 75 W NPN in a TO-220 case: a rugged switch and amplifier for motors and heaters that a small transistor cannot drive.",
   to220_build("MJE3055T NPN, TO-220. Pin order from the ON Semiconductor datasheet (1 Base, 2 Collector, 3 Emitter).", ["B", "C", "E"], "MJE3055"),
   [pin("B", "Base", "lead", "Control input through a resistor. Needs a few hundred milliamps of base drive at full load.", ["pin 1"], warn=True),
    pin("C", "Collector", "lead", "To the low side of the load. The tab is also the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it from a grounded heatsink."),
    part("die", "NPN die", "A power NPN chip with a large emitter area.")],
   [["Type", "NPN, TO-220"], ["Collector current", "10 A"], ["Collector-emitter voltage", "60 V"], ["Power", "75 W (case at 25 C)"]],
   ["A bipolar needs real base current at high load, not a few milliamps: check the hFE curves. A MOSFET is easier from a logic pin.",
    "Its pin order (B, C, E) is not the same as the IRF's (G, D, S).",
    "Inductive loads need a flyback diode across them."],
   [S("ON Semiconductor MJE3055T datasheet (PDF)", "https://www.onsemi.com/download/data-sheet/pdf/mje3055t-d.pdf", "pin order (1 Base, 2 Collector, 3 Emitter), 60 V, 10 A, 75 W")],
   "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet.",
   "PWM a motor", "pwm_mje3055", PWM_SKETCH, camera=(30, 26, 44),
   wiring=[dict(pin="B", to=f"{UNO}:D9", via="1 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 2N3055 (TO-3)
mk("2n3055", "2N3055 power transistor (TO-3)", "basic",
   "The old workhorse: a 15 A NPN in a big steel TO-3 can, bolted to a heatsink. Found in linear power supplies and audio amplifiers.",
   '''
   """ON Semiconductor 2N3055 NPN, TO-3 (TO-204AA) case. Units: mm. Pin order from the datasheet's case drawing (CASE 1-07,
   style 1: pin 1 base, pin 2 emitter, case collector). Overall flange 39.37 mm long (datasheet reference) and 26.67 mm wide;
   the height and pin circle are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("flange", 39.4, 26.7, 6.5, 0, 0, 0, P["steel"], 0.6)
   kit.box("cap", 30.0, 20.0, 2.0, 0, 0, 6.5, P["steel"], 0.4)
   kit.part_anchor("die", 0, 0, 9.0)
   kit.part_anchor("cap", 0, 0, 7.5)
   for x, nm in ((-10.9, "B"), (10.9, "E")):
       kit.cyl(f"pin_{nm}", 0.5, 12.0, x, 0, -12.0, P["tin"], 12)
       kit.pin_anchor(nm, x, 0, -13.5)
   kit.pin_anchor("C", 0.0, 10.0, -1.0)
   kit.export()
   ''',
   [pin("B", "Base", "lead", "Control input (pin 1). Through a resistor from the driver.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "To ground in a low-side switch (pin 2).", ["pin 2"]),
    pin("C", "Collector (case)", "lead", "The metal case is the collector. Bolt it to a heatsink, and insulate it from any grounded chassis.", ["case"])],
   [part("die", "NPN die", "A large NPN chip with many emitter fingers to share the current."),
    part("cap", "Metal can", "The case is the collector, so it is live at the load's voltage, not at ground.")],
   [["Type", "NPN, TO-3"], ["Collector current", "15 A"], ["Collector-emitter voltage", "60 V"], ["Power", "115 W (case at 25 C)"]],
   ["The collector is the case, not a pin: mounting it to a grounded heatsink without an insulating washer shorts the collector to ground.",
    "Pin 1 is the base here and the emitter is pin 2; a TO-220 part puts the base on pin 1 too, but the case is different.",
    "Use a heatsink and a thermal compound; 115 W needs the case kept cool."],
   [S("ON Semiconductor 2N3055 datasheet (PDF)", ON + "2n3055-d.pdf", "pin order (style 1, case = collector), 15 A, 60 V, 115 W")],
   "Pin order and case are from the datasheet; the flange and pin positions are approximate, not measured from the drawing.",
   "Switch a small load", "switch_2n3055", SWITCH_SKETCH,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="1 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")], camera=(30, 26, 44))

# ------------------------------------------------------------------ IRF3205 (TO-220)
mk("irf3205", "IRF3205 N-channel power MOSFET", "basic",
   "A 110 A MOSFET in a TO-220 case with 8 milliohm on-resistance: very low loss at high current. It needs 10 V on the gate, not 5 V.",
   to220_build("IRF3205 N-channel HEXFET, TO-220AB. Pin order from the Infineon datasheet (Gate, Drain, Source).", ["G", "D", "S"], "IRF3205"),
   [pin("G", "Gate", "lead", "Control input. Needs 10 V for the 8 mOhm rating; 5 V only partly turns it on. Add a 220 Ohm series resistor and a 10 kOhm pull-down.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load. The tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it from a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage", "55 V"], ["Continuous drain current", "110 A (case at 25 C)"], ["On-resistance", "8.0 mOhm max at 10 V gate"], ["Package", "TO-220AB"]],
   ["It is a 10 V part: from a 5 V pin use the IRLZ44N instead (logic level).",
    "110 A is the case rating; a bare TO-220 on a breadboard will get hot long before that.",
    "A gate with no resistor and no pull-down can oscillate or float on."],
   [S("Infineon IRF3205 datasheet (PDF)", IFX + "irf3205pbf.pdf", "pin order G-D-S, 55 V, 110 A, 8.0 mOhm")],
   "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet.",
   "PWM a motor", "pwm_irf3205", PWM_SKETCH, camera=(30, 26, 44),
   wiring=[dict(pin="G", to=f"{UNO}:D9", via="220 Ohm"), dict(pin="S", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ IRLB8721 (logic level, TO-220AB)
mk("irlb8721", "IRLB8721 logic-level MOSFET", "basic",
   "A 30 V logic-level MOSFET in TO-220 with 8.7 milliohm on-resistance at 10 V: a good switch from a 5 V pin for low-voltage motors and LED loads.",
   to220_build("IRLB8721 HEXFET, TO-220AB. Pin order from the Infineon datasheet (Gate, Drain, Source).", ["G", "D", "S"], "IRLB8721"),
   [pin("G", "Gate", "lead", "Control input. Logic-level: 4.5 V gives the low on-resistance. Add a 100 to 220 Ohm series resistor and a 10 kOhm pull-down.", ["pin 1"]),
    pin("D", "Drain", "lead", "To the low side of the load. The tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it from a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage", "30 V"], ["On-resistance", "8.7 mOhm max at 10 V gate"], ["Total gate charge", "7.6 nC typical"], ["Package", "TO-220AB"]],
   ["30 V is the limit: do not switch a 12 V battery with a spike above it.",
    "The 8.7 mOhm figure is at 10 V on the gate; the datasheet gives a separate, higher on-resistance at 4.5 V: use that one for a 5 V pin.",
    "Inductive loads need a flyback diode."],
   [S("Infineon IRLB8721PbF datasheet (PDF)", IFX + "irlb8721pbf.pdf", "pin order G-D-S, 30 V, 8.7 mOhm, 7.6 nC")],
   "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet.",
   "PWM an LED strip", "pwm_irlb8721", PWM_SKETCH, camera=(30, 26, 44),
   wiring=[dict(pin="G", to=f"{UNO}:D9", via="220 Ohm"), dict(pin="S", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ IRF520 (TO-220AB)
mk("irf520", "IRF520 N-channel power MOSFET (100 V)", "basic",
   "A 100 V, 9 A MOSFET in TO-220: a classic Arduino power switch for motors and lamps. Needs about 10 V on the gate.",
   to220_build("IRF520 N-channel, TO-220AB. Pin order from the Vishay datasheet (Gate, Drain, Source).", ["G", "D", "S"], "IRF520"),
   [pin("G", "Gate", "lead", "Control input. 5 V gives only partial conduction on this part: use a logic-level MOSFET for a 5 V pin.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load. The tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it from a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage", "100 V"], ["On-resistance", "0.27 Ohm (datasheet value)"], ["Package", "TO-220AB"]],
   ["From a 5 V pin it stays warm: on-resistance is much higher than the datasheet's 10 V figure.",
    "Its pin order (G, D, S) matches the IRF3205's; the voltage and current limits do not.",
    "Use a flyback diode across any motor or solenoid."],
   [S("Vishay IRF520 datasheet (PDF)", VI + "91017/irf520.pdf", "pin order G-D-S, 100 V, on-resistance")],
   "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet.",
   "PWM a motor", "pwm_irf520", PWM_SKETCH, camera=(30, 26, 44),
   wiring=[dict(pin="G", to=f"{UNO}:D9", via="220 Ohm"), dict(pin="S", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 1N4001 (DO-41)
mk("1n4001", "1N4001 rectifier diode (1 A, 50 V)", "basic",
   "The smallest common 1 A rectifier: a general-purpose diode for power supplies, flyback protection and reverse polarity.",
   axial_build("1N4001 rectifier, DO-41. Body 5.2 mm long, 2.7 mm across from the DO-41 outline in KiCad's footprint.",
               "A", "K", 5.2, 1.35, (0.03, 0.03, 0.03), (0.9, 0.9, 0.9), 0.4, 10.16),
   [pin("A", "Anode", "lead", "Current flows in here.", ["no band"]), pin("K", "Cathode", "lead", "Current flows out. Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode."), part("junction", "PN junction", "A silicon PN junction: about 0.7 V drop when it conducts.")],
   [["Peak reverse voltage", "50 V"], ["Forward current", "1.0 A"], ["Package", "DO-41"]],
   ["The 1N4007 is the same case with a 1000 V rating: the 1N4001 is for low-voltage use only.",
    "Installed backwards it blocks the current completely, so the circuit does nothing: check the band.",
    "It switches slowly: fine for 50 Hz mains, too slow for fast switching converters."],
   [S("Vishay 1N4001 - 1N4007 datasheet (PDF)", VI + "88503/1n4001.pdf", "50 V, 1 A, DO-41 package")],
   "Body size and bend spacing approximate; the datasheet has no drawing dimensions for the leads in this model.",
   "Flyback protection", "flyback", """
   // Measure the drop across a 1N4001 in forward conduction.
   // Wiring: 5V -> 1N4001 anode; cathode -> A0 -> 1 kOhm -> GND

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.print(v, 2);
     Serial.println(" V at the cathode (about 0.7 V less than 5 V when it conducts)");
     delay(500);
   }
   """)

# ------------------------------------------------------------------ 1N4742A (12 V zener, DO-41)
mk("1n4742a", "1N4742A zener diode (12 V)", "basic",
   "A 12 V zener: used to clamp a 12 V rail or set a 12 V reference, with a series resistor.",
   axial_build("1N4742A 12 V Zener, DO-41.", "A", "K", 5.2, 1.35, (0.1, 0.1, 0.12), (0.9, 0.9, 0.9), 0.4, 10.16),
   [pin("A", "Anode", "lead", "To ground.", ["no band"]), pin("K", "Cathode", "lead", "To the voltage being regulated, through a resistor. Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode."), part("junction", "Zener junction", "Heavily doped, so it breaks down sharply at 12 V.")],
   [["Zener voltage", "12 V nominal"], ["Test current", "21 mA"], ["Tolerance", "+/- 5 %"], ["Package", "DO-41"]],
   ["Without a series resistor it shorts the supply: always add one.",
    "The band is the cathode, and the diode works reverse-biased.",
    "Its voltage moves a little with current and temperature; it is a crude reference, not a precision one."],
   [S("Vishay 1N4728A - 1N4761A datasheet (PDF)", VI + "85816/1n4728a.pdf", "12 V nominal, 21 mA test current, +/-5 % tolerance")],
   "Body size and bend spacing approximate; the zener is shown with its band on the cathode.",
   "Zener regulator", "zener_12v", ZENER_SKETCH.replace("{v}", "12.0").replace("{{", "{").replace("}}", "}"),
   camera=(16, 22, 34))

# ------------------------------------------------------------------ 1N4728A (3.3 V zener)
mk("1n4728a", "1N4728A zener diode (3.3 V)", "basic",
   "A 3.3 V zener for clamping a 3.3 V logic rail or making a 3.3 V reference from a resistor.",
   axial_build("1N4728A 3.3 V Zener, DO-41.", "A", "K", 5.2, 1.35, (0.1, 0.1, 0.12), (0.9, 0.9, 0.9), 0.4, 10.16),
   [pin("A", "Anode", "lead", "To ground.", ["no band"]), pin("K", "Cathode", "lead", "To the voltage being regulated, through a resistor. Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode."), part("junction", "Zener junction", "Heavily doped, so it breaks down sharply at 3.3 V.")],
   [["Zener voltage", "3.3 V nominal"], ["Tolerance", "+/- 5 %"], ["Package", "DO-41"]],
   ["Always in series with a resistor (for example 470 Ohm from 5 V).",
    "Its breakdown is not perfectly sharp, so the clamp voltage shifts a little with current.",
    "Band is the cathode."],
   [S("Vishay 1N4728A - 1N4761A datasheet (PDF)", VI + "85816/1n4728a.pdf", "3.3 V nominal, +/-5 % tolerance")],
   "Body size and bend spacing approximate; the zener is shown with its band on the cathode.",
   "Zener regulator", "zener_3v3", ZENER_SKETCH.replace("{v}", "3.3").replace("{{", "{").replace("}}", "}"),
   camera=(16, 22, 34))

# ------------------------------------------------------------------ 1N5822 (DO-201AD Schottky, 3 A)
mk("1n5822", "1N5822 Schottky rectifier (3 A, 40 V)", "basic",
   "A big 3 A Schottky diode in the DO-201 case: low forward drop for battery-powered supplies and freewheeling.",
   '''
   """Vishay 1N5822 3 A Schottky, DO-201AD. Units: mm. Body 9.5 mm long and 5.3 mm across (maximum) from the Vishay
   package drawing; lead diameter 1.32 mm. Lead spacing (15.24 mm) and bend are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   Z = 2.7
   kit.axial("body", 9.5, 2.65, 15.24, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.66)
   kit.band("band", 3.2, 2.67, 1.2, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
   kit.part_anchor("band", 3.2, 0, Z + 2.8)
   kit.part_anchor("junction", -0.8, 0, Z + 2.8)
   kit.pin_anchor("A", -7.62, 0, -9.5)
   kit.pin_anchor("K", 7.62, 0, -9.5)
   kit.export()
   ''',
   [pin("A", "Anode", "lead", "Current flows in here.", ["no band"]), pin("K", "Cathode", "lead", "Current flows out. Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode."), part("junction", "Metal-semiconductor junction", "Schottky junction: lower forward drop than a silicon diode, with more leakage when hot.")],
   [["Reverse voltage", "40 V (1N5822)"], ["Forward current", "3.0 A"], ["Forward drop", "0.525 V max (40 V part)"], ["Surge", "80 A"], ["Package", "DO-201AD"]],
   ["Forward drop is lower than a 1N400x, which saves power, but the reverse leakage is higher and rises with heat.",
    "40 V is the limit: do not use it on a 48 V supply.",
    "Keep the leads a few millimetres from the body when bending them."],
   [S("Vishay 1N5820 - 1N5822 datasheet (PDF)", VI + "88526/1n5820.pdf", "40 V, 3 A, 0.525 V forward drop, 80 A surge, DO-201AD")],
   "Body size and lead diameter from the Vishay package drawing; lead spacing and the bend are approximate.",
   "Check the drop", "drop_1n5822", DIODE_SKETCH,
   camera=(16, 22, 34))

# ------------------------------------------------------------------ BAT43 (DO-35 Schottky)
mk("bat43", "BAT43 Schottky diode (200 mA, 30 V)", "basic",
   "A small glass Schottky diode: low forward drop for signal rectification and fast switching at low currents.",
   axial_build("Vishay BAT43 Schottky, DO-35 (DO-204AH). Body 3.9 mm long from the Vishay drawing; body diameter approximate.",
               "A", "K", 3.9, 0.85, (0.92, 0.92, 0.9), (0.1, 0.1, 0.1), 0.3, 10.16),
   [pin("A", "Anode", "lead", "Current flows in here.", ["no band"]), pin("K", "Cathode", "lead", "Current flows out. Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode."), part("junction", "Metal-semiconductor junction", "Schottky junction: a lower forward drop than a silicon diode, at the cost of more leakage.")],
   [["Repetitive peak reverse voltage", "30 V"], ["Forward continuous current", "200 mA"], ["Package", "DO-35"]],
   ["Only 200 mA: fine for signals and small detectors, not for supplies.",
    "Its glass body is fragile; bend the leads a few millimetres from the glass.",
    "Band is the cathode."],
   [S("Vishay BAT42 / BAT43 datasheet (PDF)", VI + "85660/bat42.pdf", "30 V, 200 mA, DO-35 package dimensions")],
   "Body length from the Vishay DO-35 drawing; body diameter, bend and lead spacing are approximate.",
   "Check the drop", "drop_bat43", DIODE_SKETCH,
   camera=(16, 22, 34))

print("discrete_2 batch written")
