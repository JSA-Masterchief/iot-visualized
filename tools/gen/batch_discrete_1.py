"""Batch: discrete semiconductors, a bi-colour LED and an electret microphone.
Pin order comes from each datasheet's pin assignment text or drawing; ratings are quoted from the same documents."""
from common import S, pin, part, kicad, emit, UNO

ON = "https://www.onsemi.com/download/data-sheet/pdf/"
IFX = "https://www.infineon.com/dgdl/"
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def to92_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing (1.27 mm) and body from the KiCad TO-92 footprint."""
    import kit, fam
    kit.start()
    fam.to92({pins!r}, {label!r})
    kit.export()
    '''


def to220_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from the KiCad TO-220-3 footprint."""
    import kit, fam
    kit.start()
    fam.to220({pins!r}, {label!r})
    kit.export()
    '''


TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order follows the datasheet. Body marking is illustrative."
TO220_NOTE = "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet. Tab height and marking are approximate."

HIGH_SIDE_SKETCH = """
// Drive a PNP high-side switch from pin 7: LOW on the base turns the load on.
// Wiring: see this part's wiring list. The load sits between the collector and GND.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);   // start off
}

void loop() {
  digitalWrite(CTRL, LOW);  delay(1000);   // on
  digitalWrite(CTRL, HIGH); delay(1000);   // off
}
"""

SWITCH_SKETCH = """
// Switch a load from pin 7 through the transistor: on for a second, off for a second.
// Wiring: see this part's wiring list; the load sits between its supply and the drain/collector.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, HIGH); delay(1000);
  digitalWrite(CTRL, LOW);  delay(1000);
}
"""

# ------------------------------------------------------------------ BC557 (PNP, TO-92)
mk("bc557", "BC557 PNP transistor", "basic",
   "The small PNP partner of the BC547: switches a load on the high side, from a logic pin through a resistor.",
   to92_build("BC557 PNP transistor, TO-92.", ["C", "B", "E"], "BC557"),
   [pin("C", "Collector", "lead", "Connects to the low side of the load. The other end of the load goes to GND.", ["pin 1"]),
    pin("B", "Base", "lead", "Control input, always through a resistor (about 4.7 kOhm to the Arduino pin). LOW on the base turns it on.", ["pin 2"], warn=True),
    pin("E", "Emitter", "lead", "Connects to the supply (+5 V or +12 V). This is the high side of the switch.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (collector) is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage", "-45 V"], ["Collector current", "-100 mA"], ["Power", "625 mW"], ["Package", "TO-92"]],
   ["A PNP turns on when its base is pulled below its emitter. Its emitter goes to +V, not GND, which is the opposite of the BC547.",
    "BC557 and BC327 look almost the same. The number on the body is the only difference, and the BC327 carries eight times the current.",
    "100 mA and 625 mW are the limits: fine for an LED or a small relay coil, not a motor.",
    "Always keep a base resistor. Without one the Arduino pin can be overloaded."],
   [S("onsemi BC556B / BC557 datasheet (PDF)", ON + "bc556b-d.pdf", "pin order (style 17: collector, base, emitter), VCEO -45 V, IC -100 mA, 625 mW"), TO92],
   TO92_NOTE, "Switch a load on the high side", "highside_bc557", HIGH_SIDE_SKETCH,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="4.7 kOhm"), dict(pin="E", to=f"{UNO}:5V")])

# ------------------------------------------------------------------ BC327 (PNP, 800 mA)
mk("bc327", "BC327 PNP transistor (800 mA)", "basic",
   "A PNP with eight times the current of the BC557, for relays and small motors on the high side of a supply.",
   to92_build("BC327 PNP transistor, TO-92.", ["C", "B", "E"], "BC327"),
   [pin("C", "Collector", "lead", "Connects to the low side of the load.", ["pin 1"]),
    pin("B", "Base", "lead", "Control input through a resistor. LOW on the base turns it on.", ["pin 2"], warn=True),
    pin("E", "Emitter", "lead", "Connects to the supply: the high side of the switch.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (collector) is on the left.")],
   [["Type", "PNP, TO-92"], ["Collector-emitter voltage", "-45 V"], ["Collector current", "-800 mA"], ["Power", "625 mW (at 25 C ambient)"], ["Package", "TO-92"]],
   ["It looks like the BC557. Check the marking: at 800 mA a BC557 would be overloaded in seconds.",
    "The 625 mW rating is the limit for heat, so a load near 800 mA needs a MOSFET or a heatsink-rated part, not this one.",
    "Use a base resistor sized for the current you need: a small base current leaves the transistor only partly on, and it then gets hot."],
   [S("onsemi BC327 datasheet (PDF)", ON + "bc327-d.pdf", "pin order (collector, base, emitter), VCEO -45 V, IC -800 mA, 625 mW"), TO92],
   TO92_NOTE, "Switch a load on the high side", "highside_bc327", HIGH_SIDE_SKETCH)

# ------------------------------------------------------------------ BS170 (N-MOSFET, TO-92)
mk("bs170", "BS170 N-channel MOSFET", "basic",
   "A small N-channel MOSFET switch for up to 500 mA: the gate takes almost no current, so a logic pin can drive it.",
   to92_build("BS170 N-channel MOSFET, TO-92.", ["D", "G", "S"], "BS170"),
   [pin("D", "Drain", "lead", "Connects to the low side of the load.", ["pin 1"]),
    pin("G", "Gate", "lead", "Control input. It needs voltage, not current. Use a series resistor and a pull-down to GND so it stays off while the pin is floating.", ["pin 2"]),
    pin("S", "Source", "lead", "To GND in a low-side switch.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: D, G, S from left to right.")],
   [["Type", "N-channel, TO-92"], ["Drain-source voltage", "60 V"], ["Drain current", "500 mA"], ["On resistance", "5 Ohm (datasheet test condition)"], ["Package", "TO-92"]],
   ["The pin order is D-G-S. The 2N7000, which also comes in TO-92, is S-G-D: the same package, a different order.",
    "With about 5 Ohm on-resistance, 200 mA gives about 1 V across the device. Keep the load current modest.",
    "The gate is static-sensitive. Touch ground before handling the part.",
    "A relay or motor needs a flyback diode across it."],
   [S("onsemi BS170 datasheet (PDF)", ON + "bs170-d.pdf", "pin order (style 30: drain, gate, source), 60 V, 500 mA, RDS(on) 5 Ohm"), TO92],
   TO92_NOTE, "Switch a small load", "switch_bs170", SWITCH_SKETCH,
   wiring=[dict(pin="G", to=f"{UNO}:D7", via="220 Ohm"), dict(pin="S", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ TIP31C (NPN, TO-220)
mk("tip31c", "TIP31C NPN power transistor", "basic",
   "A 3 A, 100 V NPN in a TO-220 case: an older way to switch a motor or a solenoid from a small base current.",
   to220_build("TIP31C NPN power transistor, TO-220.", ["B", "C", "E"], "TIP31C"),
   [pin("B", "Base", "lead", "Control input through a resistor (about 1 kOhm from a 5 V pin). Too little base current leaves it partly on and hot.", ["pin 1"]),
    pin("C", "Collector", "lead", "To the low side of the load. The metal tab is also the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "To GND.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "A single NPN silicon die, with the collector on the back.")],
   [["Type", "NPN, TO-220"], ["Collector-emitter voltage", "100 V"], ["Collector current", "3 A continuous, 5 A peak"], ["Package", "TO-220"]],
   ["Pin order is B-C-E, with the collector on the tab. The TIP32C (PNP) uses the same order.",
    "A logic-level MOSFET such as the IRLZ44N is usually the better choice for switching from 5 V.",
    "Motors and relays need a flyback diode across them.",
    "Full saturation needs more base current than a single resistor from a logic pin gives; check the datasheet's saturation curves."],
   [S("onsemi TIP31A datasheet (PDF)", ON + "tip31a-d.pdf", "pin order (style 1: base, collector, emitter), VCEO 100 V for the C version, IC 3 A"), TO220],
   TO220_NOTE, "PWM a motor", "pwm_tip31c", """
// PWM a DC motor through the transistor on pin 9, ramping the speed up and down.
// Wiring: see this part's wiring list; the motor needs a flyback diode across it.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) { analogWrite(CTRL, d); delay(15); }
  for (int d = 255; d >= 0; d -= 3) { analogWrite(CTRL, d); delay(15); }
}
""",
   wiring=[dict(pin="B", to=f"{UNO}:D9", via="1 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")], camera=(30, 26, 44))

# ------------------------------------------------------------------ IRF540N (N-MOSFET, TO-220)
mk("irf540n", "IRF540N N-channel power MOSFET", "basic",
   "A 100 V, 33 A MOSFET for motors and lamps, with 10 V on the gate for its rated on-resistance.",
   to220_build("IRF540N N-channel power MOSFET, TO-220.", ["G", "D", "S"], "IRF540N"),
   [pin("G", "Gate", "lead", "Control input. The rated 44 mOhm needs 10 V on the gate. Add a 100-220 Ohm series resistor and a 10 kOhm pull-down to GND.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the low side of the load. The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To GND.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it from a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage", "100 V"], ["Drain current", "33 A (at 10 V gate)"], ["On resistance", "44 mOhm max at VGS = 10 V, 16 A"], ["Package", "TO-220"]],
   ["It is not a logic-level part. From a 5 V pin its on-resistance is well above 44 mOhm, so it runs hot. Use the IRLZ44N for 5 V logic.",
    "The IRF540 (without N) has different limits. Check the suffix on the part.",
    "Inductive loads need a flyback diode across them.",
    "Its 33 A rating needs a heatsink; a bare TO-220 is good for a few amps at most."],
   [S("Infineon IRF540NPbF datasheet (PDF)", IFX + "irf540npbf.pdf?fileId=5546d462533600a4015355e39f0d19a1", "pin order G-D-S, 100 V, 33 A, 44 mOhm at VGS 10 V"), TO220],
   TO220_NOTE, "PWM a motor", "pwm_irf540n", """
// PWM a DC motor from pin 9 with a 10 V gate supply, ramping up and down.
// Wiring: see this part's wiring list. This part needs about 10 V on the gate: a 5 V pin is not enough for full on.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) { analogWrite(CTRL, d); delay(15); }
  for (int d = 255; d >= 0; d -= 3) { analogWrite(CTRL, d); delay(15); }
}
""",
   wiring=[dict(pin="G", to=f"{UNO}:D9", via="220 Ohm"), dict(pin="S", to=f"{UNO}:GND_1")], camera=(30, 26, 44))

# ------------------------------------------------------------------ IRF9540N (P-MOSFET, TO-220)
mk("irf9540n", "IRF9540N P-channel power MOSFET", "basic",
   "A -100 V, -23 A P-channel MOSFET for a high-side switch: the source sits on the supply rail and the gate is pulled low to turn it on.",
   to220_build("IRF9540N P-channel power MOSFET, TO-220.", ["G", "D", "S"], "IRF9540N"),
   [pin("G", "Gate", "lead", "Control input. It turns on when pulled several volts below the source. Put a pull-up to the source so it stays off while the pin floats.", ["pin 1"], warn=True),
    pin("D", "Drain", "lead", "To the load. The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To the supply rail: the high side.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Electrically the drain. Insulate it from a grounded heatsink."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage", "-100 V"], ["Drain current", "-23 A (at -10 V gate)"], ["On resistance", "0.117 Ohm max at VGS = -10 V, -11 A"], ["Package", "TO-220"]],
   ["It turns on when the gate is pulled low relative to the source. For a +12 V supply that means the gate goes to GND, and the source must be on the supply side.",
    "Its on-resistance is about 0.117 Ohm at -10 V, so it is a poor choice for a small supply. Use a logic-level MOSFET for low-voltage loads.",
    "The Arduino GND must share a ground with the supply, or the gate drive will be wrong.",
    "Inductive loads need a flyback diode across them."],
   [S("Infineon IRF9540NPbF datasheet (PDF)", IFX + "irf9540npbf.pdf?fileId=5546d462533600a4015355e3e6c61a11", "pin order G-D-S, -100 V, -23 A, 0.117 Ohm at VGS -10 V, P-channel"), TO220],
   TO220_NOTE, "Switch a high-side load", "highside_irf9540n", HIGH_SIDE_SKETCH,
   wiring=[dict(pin="G", to=f"{UNO}:D7", via="220 Ohm"), dict(pin="S", to=f"{UNO}:5V")], camera=(30, 26, 44))

# ------------------------------------------------------------------ BTA16 (triac, TO-220AB)
mk("bta16", "BTA16 triac (16 A)", "power",
   "A 16 A bidirectional switch for AC loads: it conducts both halves of the mains cycle once its gate is triggered.",
   to220_build("BTA16 triac, TO-220AB (insulated tab).", ["A1", "A2", "G"], "BTA16"),
   [pin("A1", "Main terminal 1", "lead", "One side of the AC load. Mains live or neutral, depending on the circuit: treat it as mains.", ["pin 1"]),
    pin("A2", "Main terminal 2", "lead", "The other side of the AC load. On the BTA16 the metal tab is NOT A2: it is insulated.", ["pin 2"]),
    pin("G", "Gate", "ctl", "Trigger input. Drive it through an opto-isolator, never straight from the Arduino pins.", ["pin 3"], warn=True)],
   [part("tab", "Tab (insulated)", "Isolated from all three pins by an internal ceramic pad, rated 2500 V RMS, so a BTA16 can bolt straight onto a grounded heatsink. The look-alike BTB16 has a live tab (A2)."),
    part("die", "Die", "A bidirectional silicon switch; it conducts in either direction once triggered.")],
   [["Type", "Triac, TO-220AB"], ["RMS on-state current", "16 A"], ["Repetitive peak off-state voltage", "600 V or 800 V"], ["Tab insulation (BTA series)", "2500 V RMS"], ["Package", "TO-220AB"]],
   ["Mains is lethal. Keep the whole circuit in an enclosure with the mains side isolated from the Arduino side by an opto-isolator, and test with the mains unplugged first.",
    "A triac stays on until the current falls to zero, so it switches on mains zero-crossings. Phase control needs a zero-crossing detector.",
    "Read the prefix: the BTA16 tab is insulated, but the BTB16 looks identical and its tab is A2, at mains voltage. Never assume a triac tab is safe without checking the part number.",
    "Inductive loads (motors, transformers) can make a triac fail to turn off: check the commutation rating for your load."],
   [S("STMicroelectronics BTA16 datasheet (PDF)", "https://www.st.com/resource/en/datasheet/bta16.pdf", "pin order (A1, A2, G) from the TO-220AB drawing, 16 A, 600/800 V, insulated-tab note"), TO220],
   TO220_NOTE, "Hold the gate on (no mains connected)", "gate_bta16", """
// Hold the triac's trigger line on (through an opto-isolator, pin 7) for the mains.
// The triac switches on at the next mains zero crossing and stays on until the current stops.
// Never connect this to mains until the isolation and enclosure are checked.

const int GATE_DRIVE = 7;

void setup() {
  pinMode(GATE_DRIVE, OUTPUT);
  digitalWrite(GATE_DRIVE, LOW);
}

void loop() {
  digitalWrite(GATE_DRIVE, HIGH); delay(2000);
  digitalWrite(GATE_DRIVE, LOW);  delay(2000);
}
""", camera=(30, 26, 44))

# ------------------------------------------------------------------ 1N5408 (rectifier, DO-201AD)
DO201 = """
    \"\"\"1N5408 3 A rectifier, DO-201AD. Units: mm. Body 9.5 mm long and 5.3 mm across from the Vishay drawing.
    Lead spacing (15.24 mm) and lead diameter are approximate: the datasheet does not give them, and the leads are bent to fit.\"\"\"
    import kit
    kit.start()
    P = kit.palette()
    Z = 2.7
    kit.axial("body", 9.5, 2.65, 15.24, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.65)
    kit.band("band", 3.2, 2.67, 1.2, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
    kit.part_anchor("band", 3.2, 0, Z + 2.8)
    kit.part_anchor("junction", -0.8, 0, Z + 2.8)
    kit.pin_anchor("A", -7.62, 0, -9.5)
    kit.pin_anchor("K", 7.62, 0, -9.5)
    kit.export()
    """

mk("1n5408", "1N5408 rectifier diode (3 A, 1000 V)", "basic",
   "A large general-purpose rectifier for mains-frequency power supplies: 3 A, 1000 V, in a DO-201AD body.",
   DO201,
   [pin("A", "Anode", "anode", "Current flows in here.", ["no band"]),
    pin("K", "Cathode", "cathode", "Current flows out. The coloured band marks this end.", ["band"])],
   [part("band", "Cathode band", "The band marks the cathode end."),
    part("junction", "Silicon junction", "A single rectifying junction inside the glass-passivated body.")],
   [["Average forward current", "3.0 A"], ["Repetitive peak reverse voltage", "1000 V"], ["Package", "DO-201AD"]],
   ["It is a general-purpose rectifier, not a fast one. Fine for 50/60 Hz supplies and flyback duty on relays, but not for a switching power supply.",
    "The band marks the cathode. A reversed diode in a supply can short the mains or smoke.",
    "Leads are long and bent to fit, and the body is big: do not run it right next to a small plastic part.",
    "For a 1 A, 50 V flyback or a signal clamp, a 1N4148 or a 1N4007 is cheaper and smaller."],
   [S("Vishay 1N5400 - 1N5408 datasheet (PDF)", "https://www.vishay.com/docs/88516/1n5400.pdf", "3.0 A, 1000 V, DO-201AD body size (9.5 x 5.3 mm), cathode band")],
   "Body size from the datasheet drawing. Lead spacing and lead diameter are approximate (not in the datasheet).",
   "Flyback diode across a relay", "flyback_1n5408", """
// A relay coil switched by a transistor; the 1N5408 is the flyback diode across the coil.
// Wiring: diode cathode to the supply (+), anode to the relay's switching end. The coil's other end goes to the transistor.

const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH); delay(1000);
  digitalWrite(RELAY_PIN, LOW);  delay(1000);
}
""")

# ------------------------------------------------------------------ DRV5023 (Hall switch, TO-92)
mk("drv5023", "DRV5023 Hall-effect switch", "sensor",
   "A digital magnet sensor: its open-drain output goes low when a magnet's field passes a threshold. No moving parts, unlike a reed switch.",
   to92_build("TI DRV5023 digital Hall switch, TO-92 (LPG) package.", ["VCC", "GND", "OUT"], "DRV5023"),
   [pin("VCC", "Supply", "power", "Supply, 2.5 V to 38 V. Put a 0.01 uF (or bigger) ceramic capacitor from VCC to GND, close to the part.", ["pin 1"], accepts=[2.5, 38.0]),
    G("GND", "GND", "Ground.", ["pin 2"]),
    pin("OUT", "Output", "sig_out", "Open-drain output: it pulls low when the magnet is close and floats high otherwise. It needs a pull-up to VCC. The sketch turns on the board's internal pull-up (INPUT_PULLUP); an external resistor is only needed for long wires. The datasheet asks for an external pull-up, but its layout section also allows the microcontroller's internal pull-up.", ["pin 3"], drives_v=0.0)],
   [part("die", "Hall element", "The magnetic sensing element sits near the front face of the package, so the magnet should face the flat side.")],
   [["Supply voltage", "2.5 to 38 V"], ["Output", "Open drain, 30 mA sink"], ["Package", "TO-92 (LPG)"], ["Variants", "Several operate and release thresholds (BOP/BRP): pick one from the table"]],
   ["It needs a pull-up resistor on OUT. Without one the output never goes high, and the Arduino reads LOW all the time.",
    "The output goes low on a magnetic field above BOP, and only goes high again when the field falls below BRP. That gap is the hysteresis.",
    "Pick the variant from the datasheet's ordering table: operate and release thresholds differ between them.",
    "Magnet polarity matters for the unipolar variant: a magnet with the wrong pole facing the sensor does nothing."],
   [S("TI DRV5023 datasheet (PDF)", "https://www.ti.com/lit/ds/symlink/drv5023.pdf", "pin order (LPG: VCC 1, GND 2, OUT 3), 2.5 to 38 V, open drain 30 mA, BOP/BRP behaviour"), TO92],
   TO92_NOTE, "Count magnet passes", "hall_drv5023", """
// Count magnet passes on pin 2. The output is open drain and LOW when the magnet is close.
// Wiring: VCC -> 5 V, GND -> GND, OUT -> pin 2. The internal pull-up below is enough for a short wire; for a long wire add a 10 kOhm pull-up from OUT to 5 V.

const int HALL_OUT = 2;
int passes = 0;
bool wasLow = false;

void setup() {
  pinMode(HALL_OUT, INPUT_PULLUP);  // weak internal pull-up; use the external 10 kOhm for a long wire
  Serial.begin(9600);
}

void loop() {
  bool isLow = digitalRead(HALL_OUT) == LOW;
  if (isLow && !wasLow) {
    passes++;
    Serial.print("magnet passes: ");
    Serial.println(passes);
  }
  wasLow = isLow;
  delay(5);
}
""",
   wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="OUT", to=f"{UNO}:D2")], camera=(14, 22, 30))

# ------------------------------------------------------------------ Bi-colour 5 mm LED (red + green, common cathode)
mk("led-bicolour-5mm", "Bi-colour LED (red + green, 5 mm)", "output",
   "A 5 mm LED with a red and a green chip in one case and a shared cathode: three legs, two colours.",
   '''
   """Kingbright WP59EGW bi-colour 5 mm LED (red and green chips, common cathode). Units: mm.
   Dome diameter 5 mm, flange 5.9 mm, body and leads from the datasheet drawing. Leads 2.54 mm apart."""
   import kit
   kit.start()
   P = kit.palette()
   ep = kit.glass("epoxy_bicolour", (0.95, 0.9, 0.85), 0.5)
   kit.cyl("flange", 2.95, 1.0, 0, 0, 0, ep, 48)
   kit.cyl("body", 2.5, 5.0, 0, 0, 1.0, ep, 48)
   kit.dome("tip", 2.5, 0, 0, 6.0, ep)
   kit.box("die_red", 0.4, 0.4, 0.2, -0.6, 0, 3.4, kit.mat("die_red", (1, 0.25, 0.15), 0, .3))
   kit.box("die_green", 0.4, 0.4, 0.2, 0.6, 0, 3.4, kit.mat("die_green", (0.1, 0.85, 0.25), 0, .3))
   kit.part_anchor("die_red", -0.6, 0, 3.8)
   kit.part_anchor("die_green", 0.6, 0, 3.8)
   for nm, x in (("AR", -2.54), ("K", 0.0), ("AG", 2.54)):
       kit.box(f"lead_{nm}", 0.5, 0.5, 10.0, x, 0, -10.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -11.5)
   kit.export()
   ''',
   [pin("AR", "Anode (red)", "anode", "Red chip anode. Pin 1 on the datasheet drawing.", ["pin 1"]),
    pin("K", "Common cathode", "cathode", "Shared cathode for both chips. Pin 2 on the datasheet drawing.", ["pin 2"]),
    pin("AG", "Anode (green)", "anode", "Green chip anode. Pin 3 on the datasheet drawing.", ["pin 3"])],
   [part("die_red", "Red chip", "The red chip sits on one side of the cup."),
    part("die_green", "Green chip", "The green chip sits beside it, in the same cup.")],
   [["Red DC forward current", "30 mA max"], ["Green DC forward current", "25 mA max"], ["Peak forward current", "160 mA red, 140 mA green (pulsed)"], ["Lens", "T-1 3/4 (5 mm), white diffused"], ["Lead spacing", "2.54 mm"]],
   ["The middle lead is the common cathode and the outer two are the anodes. Do not assume a common anode.",
    "Each colour needs its own series resistor: a shared one lets one colour rob the other.",
    "The leads are the same length; bend them with the flat side in mind, and keep 3 mm clear of the lens.",
    "Both chips on at once gives a mixed colour, which can look orange or yellow depending on the current."],
   [S("Kingbright WP59EGW bi-colour LED datasheet (PDF)", "https://www.kingbrightusa.com/images/catalog/SPEC/WP59EGW.pdf", "pin assignment (1 anode red, 2 common cathode, 3 anode green), 2.54 mm spacing, 30/25 mA DC limits"),
    kicad("LED_THT.pretty/LED_D5.0mm-3.kicad_mod", "lead spacing for a three-lead 5 mm LED")],
   "Dome, flange and lead layout from the Kingbright package drawing. Chip positions are approximate; the lens height is from the drawing.",
   "Red, then green, then both", "bicolour_led", """
// Red, then green, then both on (one resistor each): a three-leg LED.
// Wiring: AR -> pin 9 via 220 Ohm; AG -> pin 10 via 220 Ohm; K -> GND.

const int RED = 9;
const int GREEN = 10;

void setup() {
  pinMode(RED, OUTPUT);
  pinMode(GREEN, OUTPUT);
}

void loop() {
  digitalWrite(RED, HIGH);  digitalWrite(GREEN, LOW);  delay(800);
  digitalWrite(RED, LOW);   digitalWrite(GREEN, HIGH); delay(800);
  digitalWrite(RED, HIGH);  digitalWrite(GREEN, HIGH); delay(800);
  digitalWrite(RED, LOW);   digitalWrite(GREEN, LOW);  delay(400);
}
""",
   wiring=[dict(pin="AR", to=f"{UNO}:D9", via="220 Ohm"), dict(pin="AG", to=f"{UNO}:D10", via="220 Ohm"), dict(pin="K", to=f"{UNO}:GND_1")],
   camera=(14, 22, 30))

# ------------------------------------------------------------------ CMA-4544PF-W electret microphone
mk("electret-mic-cma4544", "Electret microphone (CMA-4544PF-W)", "sensor",
   "A small electret microphone: two legs, an omnidirectional capsule, and a weak AC signal that needs a bias resistor and an amplifier.",
   '''
   """Electret condenser microphone CMA-4544PF-W. Units: mm.
   Body 9.7 mm across and 4.5 mm high, leads 2.54 mm apart, from the datasheet mechanical drawing."""
   import kit
   kit.start()
   P = kit.palette()
   can = kit.mat("mic_can", (0.1, 0.1, 0.11), 0.2, .5)
   kit.cyl("can", 4.85, 4.5, 0, 0, 0.0, can, 48)
   kit.cyl("mesh", 4.7, 0.2, 0, 0, 4.5, kit.mat("mic_mesh", (0.2, 0.2, 0.21), 0.5, .6), 48)
   kit.part_anchor("diaphragm", 0, 0, 4.9)
   kit.part_anchor("fet", 0, 0, 2.0)
   for nm, y in (("OUT", 1.27), ("GND", -1.27)):
       kit.box(f"lead_{nm}", 0.45, 0.45, 8.0, 0, y, -8.0, P["tin"])
       kit.pin_anchor(nm, 0, y, -9.5)
   kit.export()
   ''',
   [pin("OUT", "Output (Term.1)", "analog", "Signal output and supply end. Through a 2.2 kOhm resistor to the supply, and through 1 uF to the signal input.", ["Term.1"]),
    pin("GND", "Ground (Term.2)", "gnd", "Ground. The metal case is also connected to this lead.", ["Term.2", "case"])],
   [part("diaphragm", "Diaphragm", "The thin electret foil that moves with sound."),
    part("fet", "FET impedance converter", "A small FET inside the can buffers the capacitor's output.")],
   [["Directivity", "Omnidirectional"], ["Sensitivity", "-44 dB (+-2 dB) at 1 V/Pa"], ["Operating voltage", "3 to 10 V DC"], ["Load in the datasheet circuit", "2.2 kOhm to the supply, 1 uF coupling capacitor"], ["Body", "9.7 mm across, 4.5 mm high"]],
   ["The output is an AC signal on top of the supply, through the bias resistor and the coupling capacitor shown in the datasheet circuit. Without that bias, nothing useful comes out.",
    "-44 dB is a very weak signal: the Arduino ADC needs an amplifier in front of it, or the readings will be noise.",
    "The case is ground. Do not treat it as a separate node in your layout.",
    "The mic's own output is high impedance. Keep the leads short, or the signal picks up hum."],
   [S("Same Sky Devices CMA-4544PF-W datasheet (PDF)", "https://www.sameskydevices.com/product/resource/cma-4544pf-w.pdf", "Term.1/Term.2 and case connections from the measurement circuit, body 9.7 x 4.5 mm, 2.54 mm lead spacing, sensitivity, supply range")],
   "Body size, lead spacing and case connection from the datasheet drawing. The microphone's internal capsule and FET are drawn schematically, not to scale.",
   "Sound level on A0", "mic_cma4544", """
// Measure the swing on A0 over 50 ms: a rough sound level.
// Circuit (from the CMA-4544PF-W datasheet): OUT -> 2.2 kOhm -> 5 V; OUT -> 1 uF -> A0; GND -> GND.
// We added a 10 kOhm from A0 to GND (not in the datasheet) so the ADC input has a DC level.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023;
  int hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int v = analogRead(A0);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.print("swing: ");
  Serial.println(hi - lo);
  delay(200);
}
""")
