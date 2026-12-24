"""Batch: transistors, regulators, sensors and optoelectronics in TO-92 / TO-220 / DO-41 / 5 mm packages.
Pinouts and limits checked against each manufacturer datasheet (text, or the drawing where the pinout is only drawn)."""
from common import S, pin, part, kicad, emit, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
ON = "https://www.onsemi.com/download/data-sheet/pdf/"
VI = "https://www.vishay.com/docs/"
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
DO41 = kicad("Diode_THT.pretty/D_DO-41_SOD81_P10.16mm_Horizontal.kicad_mod", "body size, bend spacing")
G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def to92_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92({pins!r}, {label!r})
    kit.export()
    '''


def to220_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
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


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order follows the datasheet. Body marking is illustrative."
TO220_NOTE = "Outline and lead spacing follow KiCad's TO-220 footprint; pin order follows the datasheet. Tab height and the marking are approximate."
FLAT = part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")

SWITCH_SKETCH = """
// Switch a load from pin 7 through a transistor: on for a second, off for a second.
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

RAIL_SKETCH = """
// Measure a regulator's output on A0 (keep it at or below 5 V).
// Wiring: regulator OUT -> A0; regulator GND -> Arduino GND

const float EXPECTED = {v};

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("output ");
  Serial.print(v, 2);
  Serial.print(" V (expected ");
  Serial.print(EXPECTED, 2);
  Serial.println(" V)");
  delay(500);
}}
"""

# ------------------------------------------------------------------ BC547
mk("bc547", "BC547 NPN transistor", "basic",
   "The small-signal NPN most European kits use: switches up to 100 mA from a logic pin, or amplifies.",
   to92_build("BC547 NPN transistor, TO-92.", ["C", "B", "E"], "BC547"),
   [pin("C", "Collector", "lead", "Connects to the low side of the load.", ["pin 1"]),
    pin("B", "Base", "lead", "Control input, always through a resistor (about 4.7 kOhm from 5 V for 10-20 mA loads).", ["pin 2"], warn=True),
    pin("E", "Emitter", "lead", "To ground in a low-side switch.", ["pin 3"])],
   [FLAT],
   [["Type", "NPN, TO-92"], ["Collector current", "100 mA continuous"], ["Collector-emitter voltage", "45 V"], ["Package", "TO-92"]],
   ["Its pin order is C-B-E, the reverse of the PN2222A's E-B-C. Swapping them is the classic mistake.",
    "100 mA is the limit: fine for an LED or a small relay, not a motor.",
    "Always use a base resistor."],
   [S("onsemi BC546/BC547/BC548 datasheet (PDF)", ON + "bc546-d.pdf", "pin order C-B-E, voltage and current ratings"), TO92],
   TO92_NOTE, "Switch an LED or relay", "switch_bc547", SWITCH_SKETCH,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="4.7 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 2N7000
mk("2n7000", "2N7000 N-channel MOSFET", "basic",
   "A small MOSFET switch: the gate draws almost no current, so a logic pin can switch a 200 mA load. Also the standard trick for I2C level shifting.",
   to92_build("2N7000 N-channel MOSFET, TO-92.", ["S", "G", "D"], "2N7000"),
   [pin("S", "Source", "lead", "To ground in a low-side switch.", ["pin 1"]),
    pin("G", "Gate", "lead", "Control input. It needs voltage, not current; 5 V turns it fully on. A 10 kOhm pull-down keeps it off while the pin is floating.", ["pin 2"]),
    pin("D", "Drain", "lead", "Connects to the low side of the load.", ["pin 3"])],
   [FLAT],
   [["Drain-source voltage", "60 V"], ["Drain current", "200 mA continuous, 500 mA pulsed"], ["Gate threshold", "0.8 to 3 V"], ["On resistance", "about 5 Ohm"], ["Package", "TO-92"]],
   ["At 3.3 V on the gate it may only be partly on; check the threshold of your part.",
    "5 Ohm on-resistance means it gets warm above about 100 mA.",
    "The gate is static-sensitive. Touch ground before handling it."],
   [S("onsemi 2N7000 datasheet (PDF)", ON + "2n7000-d.pdf", "pin order S-G-D, ratings, threshold, on resistance"), TO92],
   TO92_NOTE, "Switch a small load", "switch_2n7000", SWITCH_SKETCH,
   wiring=[dict(pin="G", to=f"{UNO}:D7"), dict(pin="S", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ IRLZ44N
mk("irlz44n", "IRLZ44N logic-level MOSFET", "basic",
   "A power MOSFET that turns fully on from a 5 V logic pin: the go-to for LED strips, motors and solenoids up to many amps.",
   to220_build("IRLZ44N logic-level N-channel MOSFET, TO-220.", ["G", "D", "S"], "IRLZ44N"),
   [pin("G", "Gate", "lead", "Control input. 5 V turns it fully on. Add a 100-220 Ohm series resistor and a 10 kOhm pull-down to ground.", ["pin 1"]),
    pin("D", "Drain", "lead", "To the low side of the load. The metal tab is also the drain.", ["pin 2", "tab"]),
    pin("S", "Source", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (drain)", "Bolts to a heatsink, but it is the drain, so insulate it from a grounded chassis."),
    part("die", "Die", "Flat face toward you, legs down: G, D, S from left to right.")],
   [["Drain-source voltage", "55 V"], ["Drain current", "47 A (with heatsink)"], ["On resistance", "0.022 Ohm max at 10 V gate"], ["Gate voltage", "+-16 V max"], ["Package", "TO-220"]],
   ["The IRFZ44N (no L) looks the same but needs 10 V on the gate. From a 5 V pin it only half-switches and overheats.",
    "47 A needs a serious heatsink; without one, a few amps is the practical limit.",
    "Inductive loads need a flyback diode across them.",
    "Do not drive it from 3.3 V without checking the on-resistance at that gate voltage."],
   [S("Infineon IRLZ44NPbF datasheet (PDF)", "https://www.infineon.com/dgdl/irlz44npbf.pdf?fileId=5546d462533600a40153567217c32725", "pin order G-D-S, 55 V, 47 A, on resistance, gate limits"), TO220],
   TO220_NOTE, "PWM an LED strip or motor", "pwm_irlz44n", PWM_SKETCH, camera=(30, 26, 44),
   wiring=[dict(pin="G", to=f"{UNO}:D9", via="220 Ohm"), dict(pin="S", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ TIP120
mk("tip120", "TIP120 Darlington transistor", "basic",
   "Two transistors in one package for very high gain: a small base current switches up to 5 A. Common in older motor and solenoid tutorials.",
   to220_build("TIP120 NPN Darlington, TO-220.", ["B", "C", "E"], "TIP120"),
   [pin("B", "Base", "lead", "Control input through a resistor (1 kOhm from a 5 V pin).", ["pin 1"]),
    pin("C", "Collector", "lead", "To the low side of the load. The tab is also the collector.", ["pin 2", "tab"]),
    pin("E", "Emitter", "lead", "To ground.", ["pin 3"])],
   [part("tab", "Tab (collector)", "Electrically the collector. Insulate it if it touches a grounded heatsink."),
    part("die", "Die", "Two NPN transistors in a Darlington pair, with built-in resistors.")],
   [["Collector current", "5 A"], ["Collector-emitter voltage", "60 V"], ["Gain (hFE)", "1000 min at 3 A"], ["Power", "65 W with heatsink"], ["Package", "TO-220"]],
   ["A Darlington drops about 1 to 2 V when on, so it heats up much more than a MOSFET at the same current.",
    "A logic-level MOSFET (like the IRLZ44N) is usually the better modern choice.",
    "Motors and solenoids need a flyback diode."],
   [S("onsemi TIP120 datasheet (PDF)", "https://www.onsemi.com/pdf/datasheet/tip120-d.pdf", "pin order (style 1), current, voltage, gain"), TO220],
   TO220_NOTE, "PWM a motor", "pwm_tip120", PWM_SKETCH, camera=(30, 26, 44),
   wiring=[dict(pin="B", to=f"{UNO}:D9", via="1 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ LM317
mk("lm317", "LM317 adjustable regulator", "power",
   "A regulator you set with two resistors: any output from 1.25 V to 37 V, up to 1.5 A.",
   to220_build("LM317 adjustable linear regulator, TO-220.", ["ADJ", "OUT", "IN"], "LM317"),
   [pin("ADJ", "Adjust", "lead", "Connects to the junction of the two setting resistors. Vout = 1.25 V x (1 + R2 / R1).", ["pin 1"]),
    pin("OUT", "Output", "power", "Regulated output. The tab is connected to it.", ["pin 2", "tab"], volts=5.0),
    pin("IN", "Input", "power", "Raw input, at least 3 V above the output, at most 40 V above it.", ["pin 3"], accepts=[4.25, 40.0])],
   [part("tab", "Tab (output)", "The tab is the output. Insulate it from a grounded heatsink."),
    part("die", "Die", "Keeps exactly 1.25 V between OUT and ADJ; the resistors turn that into the output voltage.")],
   [["Output", "1.25 to 37 V"], ["Current", "1.5 A"], ["Reference", "1.25 V"], ["Input - output", "3 to 40 V"], ["Package", "TO-220"]],
   ["Its pinout (ADJ, OUT, IN) differs from the 7805 (IN, GND, OUT). Swapping one for the other destroys things.",
    "Use R1 = 240 Ohm next to the output; the datasheet's minimum-load current depends on it.",
    "It wastes (Vin - Vout) x current as heat, like any linear regulator."],
   [S("TI LM317 datasheet (PDF)", TI + "lm317.pdf", "pinout, output range, current, reference, dropout"), TO220],
   TO220_NOTE, "Check the output", "rail_lm317", RAIL_SKETCH.replace("{v}", "5.0").replace("{{", "{").replace("}}", "}"), camera=(30, 26, 44))

# ------------------------------------------------------------------ MCP1700
mk("mcp1700", "MCP1700 3.3 V LDO regulator", "power",
   "A tiny 3.3 V regulator that uses only 1.6 uA itself, so battery projects last for months.",
   to92_build("MCP1700 low-dropout regulator, TO-92.", ["GND", "VIN", "VOUT"], "1700"),
   [G("GND", "GND", "Ground.", ["pin 1"]),
    pin("VIN", "VIN", "power", "Input, 2.3 to 6 V.", ["pin 2"], accepts=[2.3, 6.0]),
    pin("VOUT", "VOUT", "power", "Regulated output (3.3 V for the MCP1700-3302).", ["pin 3"], volts=3.3)],
   [part("die", "Die", "Flat face toward you: GND, VIN, VOUT, a different order from most regulators.")],
   [["Input", "2.3 to 6 V"], ["Output current", "250 mA"], ["Quiescent current", "1.6 uA typical"], ["Dropout", "178 mV typical at 250 mA"]],
   ["250 mA is not enough for an ESP32's Wi-Fi bursts. It suits low-power sensors and microcontrollers.",
    "It needs a 1 uF capacitor on both input and output.",
    "6 V maximum in: never feed it from 9 V or 12 V."],
   [S("Microchip MCP1700 datasheet (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/MCP1700-Low-Quiescent-Current-LDO-20001826E.pdf", "TO-92 pinout, input range, current, quiescent current, dropout"), TO92],
   TO92_NOTE, "Check the 3.3 V rail", "rail_mcp1700", RAIL_SKETCH.replace("{v}", "3.3").replace("{{", "{").replace("}}", "}"))

# ------------------------------------------------------------------ LM35
mk("lm35", "LM35 temperature sensor", "sensor",
   "An analog thermometer calibrated in Celsius: the output is 10 mV per degree, starting at 0 V for 0 C.",
   to92_build("LM35 precision temperature sensor, TO-92.", ["VS", "VOUT", "GND"], "LM35"),
   [pin("VS", "+VS", "power", "Supply, 4 to 30 V.", ["pin 1"], accepts=[4.0, 30.0]),
    pin("VOUT", "VOUT", "sig_out", "10 mV per C: 250 mV at 25 C. Read it with an analog pin.", ["pin 2"], drives_v=1.5),
    G("GND", "GND", "Ground.", ["pin 3"])],
   [part("die", "Sensor chip", "Already calibrated in Celsius; no conversion offset needed (unlike the TMP36's 500 mV).")],
   [["Supply", "4 to 30 V"], ["Scale", "10 mV per C"], ["Accuracy", "0.5 C at 25 C"], ["Range", "-55 to 150 C (negative needs a special circuit)"]],
   ["It cannot output below 0 V on a single supply, so it reads 0 C for anything colder.",
    "It needs at least 4 V; on a 3.3 V board use the TMP36 or a digital sensor.",
    "At 10 mV per C, the Uno's 5 V ADC resolves about 0.5 C. Use the 1.1 V internal reference for finer steps."],
   [S("TI LM35 datasheet (PDF)", TI + "lm35.pdf", "pinout, supply range, scale factor, accuracy"), TO92],
   TO92_NOTE, "Degrees C on the serial monitor", "lm35", """
   // LM35 on A0: 10 mV per degree C.
   // Wiring: +VS -> 5V, VOUT -> A0, GND -> GND

   void setup() {
     Serial.begin(9600);
     analogReference(INTERNAL);         // 1.1 V full scale: about 0.1 C per step
   }

   void loop() {
     long sum = 0;
     for (int i = 0; i < 16; i++) sum += analogRead(A0);
     float mv = (sum / 16.0) * 1100.0 / 1023.0;
     Serial.print(mv / 10.0, 1);
     Serial.println(" C");
     delay(1000);
   }
   """, interfaces=["Analog"],
   wiring=[dict(pin="VS", to=f"{UNO}:5V"), dict(pin="VOUT", to=f"{UNO}:A0"), dict(pin="GND", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ A1324
mk("a1324", "A1324 linear Hall sensor", "sensor",
   "Measures magnetic field strength: its output sits at half the supply with no magnet and moves up or down with a magnet's north or south pole.",
   to92_build("Allegro A1324 linear Hall-effect sensor, UA (TO-92 style) package.", ["VCC", "GND", "VOUT"], "1324"),
   [pin("VCC", "VCC", "power", "Supply, 4.5 to 5.5 V. Add a 100 nF capacitor to GND.", ["pin 1"], accepts=[4.5, 5.5]),
    G("GND", "GND", "Ground.", ["pin 2"]),
    pin("VOUT", "VOUT", "sig_out", "About 2.5 V with no field, changing 5 mV per gauss.", ["pin 3"], drives_v="vcc")],
   [part("die", "Hall element", "A thin plate of semiconductor: a magnetic field pushes the current sideways, creating a tiny voltage that is amplified.")],
   [["Supply", "4.5 to 5.5 V"], ["Sensitivity", "5.0 mV per gauss"], ["Zero-field output", "half the supply"], ["Package", "UA (3-lead, TO-92 style)"]],
   ["Only 5 V parts: it does not run from 3.3 V.",
    "Pin order is VCC, GND, VOUT, which is not the same as many other 3-pin sensors.",
    "A switch-type Hall sensor (like the A3144) is different: it only says magnet or no magnet."],
   [S("Allegro A1324/25/26 datasheet (PDF)", "https://www.allegromicro.com/-/media/files/datasheets/a1324-5-6-datasheet.pdf", "UA pinout, supply, sensitivity"), TO92],
   TO92_NOTE, "Read a magnet", "hall", """
   // A1324 on A0: field strength in gauss.
   // Wiring: VCC -> 5V, GND -> GND, VOUT -> A0

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     float gauss = (v - 2.5) / 0.005;        // 5 mV per gauss around mid-supply
     Serial.print(gauss, 0);
     Serial.println(" G");
     delay(200);
   }
   """, interfaces=["Analog"],
   wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VOUT", to=f"{UNO}:A0"), dict(pin="GND", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 1N5819
mk("1n5819", "1N5819 Schottky diode", "basic",
   "A diode that drops only about half as much voltage as an ordinary one, and switches fast: for reverse-polarity protection and switching regulators.",
   axial_build("1N5819 Schottky barrier rectifier, DO-41.", "A", "K", 5.2, 1.35, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
   [pin("A", "Anode", "lead", "Current flows in here.", ["no band"]), pin("K", "Cathode", "lead", "Current flows out. Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode."), part("junction", "Metal-semiconductor junction", "A Schottky junction: lower forward drop and faster than a silicon PN junction, but more leakage.")],
   [["Reverse voltage", "40 V"], ["Forward current", "1 A"], ["Forward drop", "0.60 V max at 1 A"], ["Surge", "25 A"], ["Package", "DO-41"]],
   ["Only 40 V reverse, much less than a 1N4007's 1000 V. Fine for low-voltage circuits only.",
    "It leaks more than a normal diode, especially when hot.",
    "In series with a battery it wastes less voltage than a 1N4007: about 0.4 V vs 0.8 V."],
   [S("Vishay 1N5817-1N5819 datasheet (PDF)", VI + "88525/1n5817.pdf", "voltage, current, forward drop, surge"), DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint.", "Measure the drop", "drop", """
   // Measure the voltage after a series Schottky (reverse-polarity protection).
   // Wiring: supply + -> 1N5819 anode; cathode -> load and -> A0 (keep it at 5 V or less)

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.print("after the diode: ");
     Serial.print(v, 2);
     Serial.println(" V");
     delay(500);
   }
   """)

# ------------------------------------------------------------------ 1N4733A
mk("zener-1n4733a", "1N4733A Zener diode (5.1 V)", "basic",
   "A diode built to conduct backwards at an exact voltage. With a resistor it clamps or sets a reference voltage.",
   axial_build("1N4733A 5.1 V Zener diode, DO-41.", "A", "K", 5.2, 1.35, (0.85, 0.25, 0.15), (0.05, 0.05, 0.05)),
   [pin("A", "Anode", "lead", "To ground in a clamp circuit.", ["no band"]), pin("K", "Cathode", "lead", "To the voltage being clamped (through a resistor). Marked by the band.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode."), part("junction", "Zener junction", "Heavily doped so it breaks down sharply at 5.1 V without damage, as long as the current is limited.")],
   [["Zener voltage", "5.1 V"], ["Power", "1.3 W max (leads kept at ambient 4 mm from body)"], ["Package", "DO-41"]],
   ["Always in series with a resistor: on its own it shorts anything above 5.1 V.",
    "It starts conducting a little before 5.1 V, so it is a crude regulator, not a precise one.",
    "It is used backwards: band toward the positive side."],
   [S("Vishay 1N4728A-1N4764A datasheet (PDF)", VI + "85816/1n4728a.pdf", "5.1 V rating, power"), DO41],
   "Body size and bend spacing follow KiCad's DO-41 footprint; the body colour is illustrative.", "Clamp an input", "clamp", """
   // Protect A0 from an over-voltage signal with a 5.1 V Zener.
   // Wiring: signal -> 1 kOhm -> A0; 1N4733A cathode (band) -> A0, anode -> GND

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.print(v, 2);
     Serial.println(" V (clamped near 5.1 V)");
     delay(300);
   }
   """)

# ------------------------------------------------------------------ NTC thermistor
mk("ntc-thermistor", "NTC thermistor (10 kOhm)", "sensor",
   "A resistor whose value drops as it warms: 10 kOhm at 25 C. Cheap, small and accurate enough for most temperature jobs.",
   '''
   """Vishay NTCLE100E3103 10 kOhm NTC thermistor. Units: mm. Bead size and lead spacing approximate."""
   import kit
   kit.start()
   P = kit.palette()
   bead = kit.mat("epoxy_bead", (0.05, 0.05, 0.06), 0, .3)
   kit.dome("bead_top", 1.7, 0, 0, 1.0, bead, 1.3)
   kit.cyl("bead", 1.7, 1.0, 0, 0, 0.0, bead, 32)
   kit.dome("bead_bottom", 1.7, 0, 0, 0.0, bead, 0.6).rotation_euler[0] = 3.1416
   kit.box("ring", 3.6, 0.3, 0.2, 0, 0, 0.7, kit.mat("band_red", (0.7, 0.1, 0.05), 0, .5))
   kit.part_anchor("bead", 0, 0, 4.0)
   for x, nm in ((-1.25, "L1"), (1.25, "L2")):
       kit.box(f"lead_{nm}", 0.5, 0.5, 22.0, x, 0, -22.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -23.5)
   kit.export()
   ''',
   [pin("L1", "Lead 1", "lead", "No polarity. Usually to 5 V.", []), pin("L2", "Lead 2", "lead", "No polarity. To the analog pin, with a fixed 10 kOhm resistor from there to ground.", [])],
   [part("bead", "Sensing bead", "A ceramic semiconductor that conducts better as it warms. The small bead reacts within seconds.")],
   [["Resistance at 25 C", "10 kOhm"], ["B value (25/85)", "3977 K"], ["Tolerance", "2 %, 3 % or 5 % (by part)"], ["Example part", "Vishay NTCLE100E3103"]],
   ["It is not linear: use the B-value (or Steinhart-Hart) formula, not a straight scale.",
    "Current through it heats it (self-heating). Use 10 kOhm or more in the divider.",
    "Know your B value; a wrong one gives errors of several degrees away from 25 C."],
   [S("Vishay NTCLE100E3 datasheet (PDF)", VI + "29049/ntcle100.pdf", "R25, B value, tolerances")],
   "Bead size, the coloured ring and lead spacing are approximate.", "Temperature with the B formula", "ntc", """
   // 10 kOhm NTC on A0 using the B-parameter equation.
   // Wiring: 5V -> NTC -> A0 -> 10 kOhm -> GND

   const float R_FIXED = 10000.0, R25 = 10000.0, B = 3977.0, T25 = 298.15;

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float raw = analogRead(A0);
     float r = R_FIXED * (1023.0 / raw - 1.0);            // NTC resistance
     float k = 1.0 / (1.0 / T25 + log(r / R25) / B);      // kelvin
     Serial.print(k - 273.15, 1);
     Serial.println(" C");
     delay(1000);
   }
   """, interfaces=["Analog"], camera=(10, 16, 34))

# ------------------------------------------------------------------ crystal
mk("crystal-hc49", "Quartz crystal (16 MHz, HC-49/U)", "basic",
   "A sliver of quartz that vibrates at an exact frequency. It is the heartbeat that keeps a microcontroller's timing accurate.",
   '''
   """Abracon AB series quartz crystal, HC-49/U. Units: mm. Body 11.5 x 5.0 x 13.46 mm from the Abracon datasheet; lead spacing 4.88 mm (HC-49 standard) approximate."""
   import kit
   kit.start()
   P = kit.palette()
   can = kit.box("can", 11.5, 5.0, 13.46 - 1.0, 0, 0, 1.0, P["crystal"], 2.2)
   kit.box("base", 11.5, 5.0, 1.0, 0, 0, 0, P["ic"], 0.3)
   t = kit.text("16.000", 1.6, 0, -2.52, 8.0, P["ic"]); t.rotation_euler[0] = 1.5708
   kit.part_anchor("can", 0, 0, 14.8)
   kit.part_anchor("quartz", 0, -2.6, 5.0)
   for x, nm in ((-2.44, "X1"), (2.44, "X2")):
       kit.cyl(f"lead_{nm}", 0.25, 12.0, x, 0, -12.0, P["tin"], 12)
       kit.pin_anchor(nm, x, 0, -13.5)
   kit.export()
   ''',
   [pin("X1", "Lead 1", "lead", "To XTAL1 of the microcontroller, with a 22 pF capacitor to ground.", []),
    pin("X2", "Lead 2", "lead", "To XTAL2, with a 22 pF capacitor to ground. No polarity.", [])],
   [part("can", "Metal can", "Sealed and grounded-able; it keeps dust and moisture off the quartz."),
    part("quartz", "Quartz blank", "Cut and polished to resonate at its marked frequency when the chip drives it.")],
   [["Package", "HC-49/U, 11.5 x 5.0 x 13.46 mm"], ["Typical use", "16 MHz for an ATmega328P"], ["Load capacitors", "two small ones (often 18-22 pF, per the crystal's load spec)"]],
   ["Keep it and its capacitors right next to the chip; long traces stop it oscillating.",
    "The capacitor value depends on the crystal's load capacitance, not on the frequency.",
    "A ceramic resonator is cheaper but less accurate; the Uno uses one for the ATmega328P."],
   [S("Abracon AB HC-49/U crystal datasheet (PDF)", "https://abracon.com/Resonators/AB.pdf", "package dimensions, construction")],
   "Body size follows the Abracon datasheet; lead spacing and the marking are approximate.", "Check your clock against millis()", "clock_check", """
   // A crystal-clocked board keeps time to a few seconds per day. Print how far
   // micros() drifts from millis() as a quick sanity check of the clock source.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     unsigned long m0 = millis(), u0 = micros();
     delay(10000);
     long dm = millis() - m0, du = (micros() - u0) / 1000;
     Serial.print("millis "); Serial.print(dm);
     Serial.print("  micros/1000 "); Serial.println(du);
   }
   """, camera=(14, 26, 40))

# ------------------------------------------------------------------ TSAL6200
mk("ir-led-tsal6200", "IR LED (TSAL6200, 940 nm)", "output",
   "An LED that shines invisible infrared at 940 nm: the transmitter side of every TV remote.",
   '''
   """Vishay TSAL6200 940 nm IR emitter, 5 mm (T-1 3/4). Units: mm. Lead spacing 2.54 mm from KiCad LED_D5.0mm; body height approximate."""
   import kit
   kit.start()
   P = kit.palette()
   ep = kit.glass("epoxy_blue", (0.35, 0.4, 0.95), 0.45)
   kit.cyl("flange", 2.9, 1.0, 0, 0, 0, ep, 48)
   kit.cyl("body", 2.5, 5.6, 0, 0, 1.0, ep, 48)
   kit.dome("tip", 2.5, 0, 0, 6.6, ep)
   kit.box("anvil", 1.4, 0.5, 4.4, -0.9, 0, 0.4, P["steel"])
   kit.box("die", 0.4, 0.4, 0.2, -0.9, 0, 4.8, kit.mat("die_ir", (0.3, 0.05, 0.1), 0, .3))
   kit.box("post", 0.8, 0.5, 4.2, 0.95, 0, 0.4, P["steel"])
   kit.part_anchor("die", -0.9, 0, 6.6)
   kit.part_anchor("lens", 0, 0, 9.3)
   for x, nm, ln in ((-1.27, "K", 17.0), (1.27, "A", 19.0)):
       kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln + 0.6, P["tin"])
       kit.pin_anchor(nm, x, 0, -ln - 1.5)
   kit.export()
   ''',
   [pin("A", "Anode (+)", "anode", "Longer leg. Through a resistor; 50 Ohm from 5 V gives about 70 mA.", ["long leg"]),
    pin("K", "Cathode (-)", "cathode", "Shorter leg, flat side.", ["short leg"])],
   [part("die", "GaAlAs chip", "Emits at 940 nm, just beyond what eyes can see. A phone camera shows it as a faint purple glow."),
    part("lens", "Lens", "Narrow beam (about +-10 degrees), for range.")],
   [["Wavelength", "940 nm"], ["Forward current", "100 mA continuous"], ["Forward voltage", "1.35 V typical, 1.6 V max at 100 mA"], ["Reverse voltage", "5 V max"]],
   ["100 mA is more than an Arduino pin can give. Drive it with a transistor for full range.",
    "You cannot see if it works. Check with a phone camera.",
    "Remotes pulse it at 38 kHz; a steady light is ignored by receivers."],
   [S("Vishay TSAL6200 datasheet (PDF)", VI + "81010/tsal6200.pdf", "wavelength, current, forward voltage"),
    kicad("LED_THT.pretty/LED_D5.0mm.kicad_mod", "lead spacing")],
   "Lead spacing follows KiCad's 5 mm LED footprint; body height and the anvil/post are approximate.", "Send a remote code", "ir_send", """
   // Send an NEC remote-control code with an IR LED.
   // Wiring: D3 -> 1 kOhm -> PN2222A base; emitter -> GND; collector -> IR LED cathode;
   //         IR LED anode -> 47 Ohm -> 5V
   // Library: IRremote (version 4 or newer)

   #include <IRremote.hpp>

   void setup() {
     IrSender.begin(3);
   }

   void loop() {
     IrSender.sendNEC(0x00, 0x45, 0);      // address 0, command 0x45 (a common 'power' code)
     delay(2000);
   }
   """, libs=["IRremote"], camera=(28, 22, 34))

# ------------------------------------------------------------------ BPW34
mk("photodiode-bpw34", "BPW34 photodiode", "sensor",
   "A flat silicon photodiode with a large window: turns light into a tiny, very linear current, fast enough for light-based data.",
   '''
   """Vishay BPW34 PIN photodiode. Units: mm. Body size and lead spacing approximate (flat 2-lead package)."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 5.4, 4.3, 3.2, 0, 0, 0, kit.glass("clear_epoxy", (0.85, 0.85, 0.8), 0.55), 0.2)
   kit.box("chip", 2.75, 2.75, 0.3, 0, 0.2, 2.0, kit.mat("silicon", (0.12, 0.14, 0.25), 0.3, .25))
   kit.box("frame", 5.0, 0.6, 0.3, 0, -1.6, 1.6, P["steel"])
   kit.part_anchor("chip", 0, 0.2, 3.8)
   for x, nm in ((-2.5, "A"), (2.5, "K")):
       kit.box(f"lead_{nm}", 0.5, 0.3, 14.0, x, -1.6, -14.0, P["tin"])
       kit.pin_anchor(nm, x, -1.6, -15.5)
   kit.export()
   ''',
   [pin("A", "Anode", "lead", "To ground (or the amplifier's input) in photoconductive use.", []),
    pin("K", "Cathode", "lead", "To the positive bias, or the op-amp input. The cathode is marked on the package.", [])],
   [part("chip", "Silicon chip", "A large PIN photodiode chip. Light frees charge in it, giving a current proportional to brightness.")],
   [["Spectral range", "430 to 1100 nm"], ["Reverse voltage", "60 V max"], ["Capacitance", "70 pF at 0 V, 25 pF at 3 V"], ["Use", "with a transimpedance amplifier or a large resistor"]],
   ["The current is microamps. Read it with a large resistor (100 kOhm+) or an op-amp, not directly.",
    "Reverse-biasing it (a few volts) makes it faster and more linear.",
    "It sees infrared as well as visible light, so lamps and sunlight read differently from what your eyes see."],
   [S("Vishay BPW34 datasheet (PDF)", VI + "81521/bpw34.pdf", "spectral range, ratings, capacitance")],
   "Body size, the chip outline and lead spacing are approximate.", "Light level on A0", "photodiode", """
   // BPW34 reverse-biased with a 1 MOhm load resistor: brighter light = higher voltage.
   // Wiring: 5V -> BPW34 cathode; anode -> A0 -> 1 MOhm -> GND

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     Serial.println(analogRead(A0));
     delay(100);
   }
   """, interfaces=["Analog"], camera=(14, 20, 34))

# ------------------------------------------------------------------ TCRT5000
mk("tcrt5000", "TCRT5000 reflective sensor", "sensor",
   "An IR LED and a phototransistor side by side, looking at the same spot: it sees whether the surface in front reflects. The classic line-follower sensor.",
   '''
   """Vishay TCRT5000 reflective optical sensor. Units: mm. Body 10.2 x 5.8 x 7 mm from the Vishay datasheet; lead positions approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 10.2, 5.8, 5.0, 0, 0, 0, P["plastic"], 0.2)
   for x, nm, col in ((-2.4, "det", (0.02, 0.02, 0.02)), (2.4, "emit", (0.15, 0.25, 0.85))):
       kit.cyl(f"{nm}_lens", 1.6, 2.0, x, 0, 5.0, kit.glass(f"lens_{nm}", col, 0.7), 40)
       kit.dome(f"{nm}_dome", 1.6, x, 0, 7.0, kit.glass(f"lens_{nm}2", col, 0.7), 0.5)
   kit.box("divider", 0.8, 5.8, 6.0, 0, 0, 0, P["plastic"])
   kit.part_anchor("detector", -2.4, 0, 8.6)
   kit.part_anchor("emitter", 2.4, 0, 8.6)
   for x, y, nm in ((-3.8, 1.3, "C"), (-3.8, -1.3, "E"), (3.8, 1.3, "A"), (3.8, -1.3, "K")):
       kit.box(f"lead_{nm}", 0.5, 0.5, 14.0, x, y, -14.0, P["tin"])
       kit.pin_anchor(nm, x + (-2.5 if x < 0 else 2.5), y, -15.0)
   kit.export()
   ''',
   [pin("C", "Collector", "lead", "Phototransistor collector: to an input with a 10 kOhm pull-up (or to 5 V through it).", ["detector"]),
    pin("E", "Emitter", "lead", "Phototransistor emitter, to ground.", ["detector"]),
    pin("A", "Anode", "anode", "IR LED anode, through a resistor (220 Ohm from 5 V is about 15 mA).", ["emitter"]),
    pin("K", "Cathode", "cathode", "IR LED cathode, to ground.", ["emitter"])],
   [part("detector", "Phototransistor (black lens)", "Conducts more as more reflected IR reaches it. The black lens blocks visible daylight."),
    part("emitter", "IR LED (blue lens)", "Shines 950 nm infrared at the surface.")],
   [["Emitter wavelength", "950 nm"], ["Best distance", "2.5 mm (works 0.2 to 15 mm)"], ["LED current", "60 mA max"], ["Size", "10.2 x 5.8 x 7 mm"]],
   ["It works at millimetres, not centimetres. Mount it just above the surface.",
    "Black tape reflects little IR, white paper a lot; some 'black' inks reflect IR and look white to it.",
    "Sunlight swamps it. Shield it or read with the LED on and off and subtract."],
   [S("Vishay TCRT5000 datasheet (PDF)", VI + "83760/tcrt5000.pdf", "pin layout (top view), dimensions, wavelength, distances, LED ratings")],
   "Body size follows the Vishay datasheet; lead positions and lens shapes are approximate.", "Black or white?", "line", """
   // TCRT5000: read reflectance on A0.
   // Wiring: A -> 220 Ohm -> 5V, K -> GND, C -> A0 and 10 kOhm to 5V, E -> GND
   // Low reading = lots of reflection (white), high = little (black).

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int v = analogRead(A0);
     Serial.print(v);
     Serial.println(v > 600 ? "  black / nothing" : "  white");
     delay(100);
   }
   """, interfaces=["Analog"], camera=(24, 26, 36),
   wiring=[dict(pin="A", to=f"{UNO}:5V", via="220 Ohm"), dict(pin="K", to=f"{UNO}:GND_1"), dict(pin="C", to=f"{UNO}:A0"), dict(pin="E", to=f"{UNO}:GND_2")])

# ------------------------------------------------------------------ AMS1117
mk("ams1117", "AMS1117-3.3 regulator", "power",
   "The tiny 3.3 V regulator on almost every ESP32 and ESP8266 board, turning USB's 5 V into 3.3 V.",
   '''
   """AMS1117 low-dropout regulator, SOT-223. Units: mm. Package size from KiCad's SOT-223 footprint (approximate body height); pinout from the AMS datasheet."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 6.5, 3.5, 1.6, 0, 0, 0.1, P["ic"], 0.1)
   kit.box("tab", 3.0, 1.6, 0.25, 0, 2.55, 0.0, P["tin"])
   kit.text("AMS1117", 0.9, 0, 0.4, 1.71, kit.mat("ink", (0.62, 0.62, 0.6), 0, .6))
   kit.text("3.3", 0.9, 0, -0.8, 1.71, kit.mat("ink", (0.62, 0.62, 0.6), 0, .6))
   kit.part_anchor("tab", 0, 3.0, 1.2)
   kit.part_anchor("die", 0, 0, 2.6)
   for i, nm in enumerate(("GND", "VOUT", "VIN")):
       x = -2.3 + i * 2.3
       kit.box(f"leg_{nm}", 0.7, 1.8, 0.25, x, -2.6, 0.0, P["tin"])
       kit.pin_anchor(nm, x, -4.6 - (2.2 if i == 1 else 0), 0.3)
   kit.export()
   ''',
   [G("GND", "GND / ADJ", "Ground (on the fixed 3.3 V version).", ["pin 1"]),
    pin("VOUT", "VOUT", "power", "3.3 V out. The tab is also VOUT.", ["pin 2", "tab"], volts=3.3),
    pin("VIN", "VIN", "power", "Input, up to 15 V; at least about 4.6 V for a solid 3.3 V at 1 A.", ["pin 3"], accepts=[4.5, 15.0])],
   [part("tab", "Tab (VOUT)", "Soldered to a copper area to carry heat away; it is the output."),
    part("die", "Regulator", "A linear regulator: it burns (Vin - 3.3 V) x current as heat.")],
   [["Output", "3.3 V (fixed version)"], ["Current", "1 A"], ["Dropout", "1.3 V max at 1 A"], ["Input", "15 V max"], ["Package", "SOT-223"]],
   ["From 5 V at 500 mA it burns (5 - 3.3) x 0.5 = 0.85 W. That is why ESP32 boards get warm near it.",
    "It needs 10 uF (tantalum or ceramic with a little series resistance) on the output to stay stable.",
    "Its 1.3 V dropout means it cannot make 3.3 V from a nearly flat 3.7 V Li-ion cell."],
   [S("Advanced Monolithic Systems AMS1117 datasheet (PDF)", "http://www.advanced-monolithic.com/pdf/ds1117.pdf", "pinout, current, dropout, input limit"),
    kicad("Package_TO_SOT_SMD.pretty/SOT-223-3_TabPin2.kicad_mod", "package size")],
   "Package size follows KiCad's SOT-223 footprint; the pinout follows the AMS datasheet. Body height is approximate.", "Check the 3.3 V rail", "rail_ams1117",
   RAIL_SKETCH.replace("{v}", "3.3").replace("{{", "{").replace("}}", "}"), camera=(14, 26, 24))
print("discrete batch written")
