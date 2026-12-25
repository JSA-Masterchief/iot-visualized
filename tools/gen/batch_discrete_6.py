"""Batch (discrete4): a slotted optical switch, a photodiode, a magnetic buzzer indicator, two TO-18 metal-can transistors,
a radial ferrite inductor and a radial PTC resettable fuse. Pin orders and ratings come from each datasheet's text or drawing.
Geometry notes say what is exact and what is approximate."""
from common import S, pin, part, emit, UNO

VI = "https://www.vishay.com/docs/"
OS = "https://www.onsemi.com/download/data-sheet/pdf/"


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def W(pin_id, board_pin, via=None, supply_v=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if via:
        d["via"] = via
    if supply_v:
        d["supply_v"] = supply_v
    return d


# ------------------------------------------------------------------ TCST2103 slotted optical switch
mk("tcst2103", "TCST2103 slot optical sensor", "sensor",
   "A black plastic fork with an infrared LED on one side of a 3.1 mm slot and a phototransistor on the other. Something that passes through the slot blocks the light.",
   '''
   """Vishay TCST2103 transmissive optical sensor, leaded (through-hole) package. Units: mm.
   Body 24.5 x 6.3 mm, 10.8 mm body height and 3.1 mm slot gap from the Vishay package drawing (6.550-5040.01-4).
   Lead positions: 7.6 mm between the LED pair and the phototransistor pair, 2.54 mm between the two pins on each side,
   from the drawing and the bottom-view labels. The slot arms, the flange and the lead length (drawn as 7.8 mm below the flange)
   are approximate: the drawing gives the lead length only in the front view."""
   import kit
   kit.start()
   P = kit.palette()
   blk = kit.mat("housing_black", (0.02, 0.02, 0.025), 0, .6)
   kit.box("flange", 24.5, 6.3, 3.3, 0, 0, 7.8, blk, 0.3)
   kit.box("arm_led", 4.4, 6.3, 7.5, -3.75, 0, 11.1, blk, 0.3)
   kit.box("arm_det", 4.4, 6.3, 7.5, 3.75, 0, 11.1, blk, 0.3)
   kit.box("ir_led", 1.0, 1.6, 1.6, -1.8, 0, 14.0, kit.mat("ir_led", (0.2, 0.02, 0.02), 0, .3), 0.2)
   kit.box("phototransistor", 1.0, 1.6, 1.6, 1.8, 0, 14.0, kit.mat("photo", (0.05, 0.05, 0.06), 0, .4), 0.2)
   for x, y, nm in ((-3.8, 1.27, "A"), (-3.8, -1.27, "K"), (3.8, 1.27, "E"), (3.8, -1.27, "C")):
       kit.box(f"lead_{nm}", 0.4, 0.4, 7.8, x, y, 0, P["tin"])
       kit.pin_anchor(nm, x, y, -0.5)
   kit.part_anchor("ir_led", -1.8, 0, 14.0)
   kit.part_anchor("phototransistor", 1.8, 0, 14.0)
   kit.part_anchor("housing", 0, 0, 18.6)
   kit.export()
   ''',
   [pin("A", "LED anode (+)", "anode", "Anode of the infrared LED. Put a 220 Ohm resistor between it and 5 V. The datasheet labels it '+'.", ["LED +"]),
    pin("K", "LED cathode", "cathode", "Cathode of the infrared LED, to ground. The datasheet top view labels this pin 'E', which is easy to mix up with the emitter.", ["LED -"]),
    pin("C", "Phototransistor collector (+)", "lead", "Collector of the light sensor, labelled '+' on the detector side of the drawing (not the LED's '+'). Connect it to 5 V; it conducts more when IR light reaches it.", ["detector collector"]),
    pin("E", "Phototransistor emitter (D)", "lead", "Emitter of the light sensor, labelled 'D' on the drawing (the transistor's arrow is on this lead). Read it through a 10 kOhm pull-down to ground.", ["detector emitter"])],
   [part("ir_led", "Infrared LED", "The emitter on one arm of the slot, 950 nm. It is not visible light, so you cannot see whether it is on."),
    part("phototransistor", "Phototransistor", "The detector on the other arm. It has a daylight-blocking filter, so most room light is ignored, not all."),
    part("housing", "Black plastic housing", "The fork that holds both parts 3.1 mm apart. The slot is the only opening for the light.")],
   [["Slot gap", "3.1 mm"], ["Aperture width", "1 mm (TCST2103)"], ["Body size", "24.5 x 6.3 x 10.8 mm"],
    ["Emitter wavelength", "950 nm"], ["Typical output current under test", "4 mA (TCST2103)"],
    ["LED forward current", "60 mA max"], ["LED reverse voltage", "6 V max"], ["Total power", "250 mW max at 25 C"],
    ["Operating temperature", "-55 to +85 C"]],
   ["The LED side and the phototransistor side are fixed. The phototransistor needs its collector pulled up, or the output floats.",
    "Both sides of the drawing have a pin marked '+': on the LED side it is the anode, on the detector side it is the collector. The detector's emitter is the pin marked 'D'.",
    "Limit the LED current with a resistor (220 Ohm on 5 V is well under the 60 mA rating). Do not connect the LED straight to 5 V.",
    "Dust, fingers or a wheel edge sitting in the slot changes the reading. Mount it so the thing you detect passes through the middle of the gap."],
   [S("Vishay TCST2103 datasheet (PDF)", VI + "81147/tcst2103.pdf",
      "Top-view drawing: LED side '+' = anode, 'E' = cathode; detector side 'D' = emitter (arrow lead), '+' = collector, 24.5 x 6.3 x 10.8 mm, 3.1 mm gap, 950 nm, 60 mA and 6 V ratings")],
   "Body size, the 3.1 mm slot and the lead spacings come from the Vishay drawing. The slot arms, the flange thickness and the internal positions of the LED and phototransistor are approximate. The lead length of 7.8 mm is read from the front view.",
   "Light gate", "tcst2103_gate", """
   // TCST2103 wiring: LED anode (A) -> 5 V through 220 Ohm, LED cathode (K) -> GND.
   // Phototransistor: C -> 5 V, E -> A0 and E -> GND through 10 kOhm.
   // Prints a 0-1023 reading every 300 ms. Blocking the slot makes the number go down.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int reading = analogRead(A0);
     Serial.print("slot: ");
     Serial.println(reading);
     delay(300);
   }
   """,
   wiring=[W("A", "5V", via="220 Ohm"), W("K", "GND_1"), W("C", "5V"), W("E", "A0"), W("E", "GND_1", via="10 kOhm")],
   interfaces=["Analog"], camera=(28, 22, 34))

# ------------------------------------------------------------------ BPV10 PIN photodiode
mk("bpv10", "BPV10 PIN photodiode (5 mm)", "sensor",
   "A clear 5 mm photodiode that turns light into a small current. It is faster and more linear than a phototransistor, and it needs a reverse bias.",
   '''
   """Vishay BPV10 silicon PIN photodiode, clear T-1 3/4 (5 mm) leaded package. Units: mm.
   Body diameter 5.0 mm, flange 5.75 mm and the 8.6 mm height to the lens top from the Vishay drawing (6.544-5185.02-4).
   The C (left) and A (right) lead positions are read from the top-view drawing. The lens is a 2.45 mm sphere. The lead
   length is shortened in the model (the datasheet gives 34.8 mm overall)."""
   import kit
   kit.start()
   P = kit.palette()
   clear = kit.glass("epoxy_clear", (0.85, 0.9, 0.95), 0.3)
   kit.cyl("flange", 2.875, 0.7, 0, 0, 0, clear, 48)
   kit.cyl("body", 2.5, 5.45, 0, 0, 0.7, clear, 48)
   kit.dome("lens", 2.45, 0, 0, 6.15, clear)
   kit.box("die", 0.9, 0.9, 0.1, 0, 0, 0.9, P["steel"])
   kit.part_anchor("die", 0, 0, 1.0)
   kit.part_anchor("lens", 0, 0, 8.6)
   for x, nm in ((-1.27, "C"), (1.27, "A")):
       kit.box(f"lead_{nm}", 0.5, 0.5, 15.0, x, 0, -15.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -15.5)
   kit.export()
   ''',
   [pin("C", "Cathode (C)", "lead", "Cathode, the lead on the left in the top view. Connect it to the higher voltage (5 V) for reverse bias.", ["cathode"]),
    pin("A", "Anode (A)", "lead", "Anode, the lead on the right in the top view. Light makes current flow from the cathode to here. Read the voltage here.", ["anode"])],
   [part("die", "Photodiode chip", "A PIN silicon chip under the clear lens. Light creates a small reverse current through it."),
    part("lens", "Clear epoxy lens", "A clear dome that passes visible and near-infrared light (380 to 1100 nm).")],
   [["Reverse voltage", "60 V max"], ["Reverse light current (product summary)", "70 uA"], ["Spectral range", "380 to 1100 nm"],
    ["Half-sensitivity angle", "+/- 20 degrees"], ["Package", "T-1 3/4, 5 mm, clear, leaded"],
    ["Thermal resistance, junction to ambient", "350 K/W"]],
   ["The cathode (C) goes to 5 V and the anode (A) to the reading pin. Backwards, it still conducts but the reading is wrong and the part can be damaged.",
    "Without a pull-down resistor from the anode to ground the reading floats. 10 kOhm is a start; a bigger value gives more swing but is slower.",
    "The clear lens lets in room light and infrared from lamps and remotes too. Shield it if you want only one source."],
   [S("Vishay BPV10 datasheet (PDF)", VI + "81502/bpv10.pdf",
      "C and A lead positions from the top-view drawing, 60 V reverse voltage, 380 to 1100 nm, +/-20 degrees, 5 mm T-1 3/4 package")],
   "Body, flange and lens height are from the Vishay drawing. The C and A lead positions are from the top view. The lead length is shortened and the die position is approximate.",
   "Light meter", "bpv10_meter", """
   // BPV10 wiring: C -> 5 V, A -> A0, A -> GND through 10 kOhm.
   // The anode voltage rises as more light hits the photodiode.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int reading = analogRead(A0);
     Serial.print("light: ");
     Serial.println(reading);
     delay(300);
   }
   """,
   wiring=[W("C", "5V"), W("A", "A0"), W("A", "GND_1", via="10 kOhm")], interfaces=["Analog"], camera=(28, 22, 34))

# ------------------------------------------------------------------ CMI-1295-0585T magnetic buzzer indicator
mk("cmi-1295-0585t", "Magnetic buzzer indicator 5 V (CMI-1295-0585T)", "output",
   "A 12 mm round buzzer with two pins. Give it its rated 5 V and it sounds a steady tone about 85 dB loud at 10 cm.",
   '''
   """Same Sky CMI-1295-0585T magnetic buzzer indicator, 12 mm diameter, pins on a 7.6 mm pitch. Units: mm.
   Body diameter 12 mm and height 9.5 mm, and the 7.6 mm pin spacing, from the Same Sky mechanical drawing (date 09/11/2024).
   The +/- pin positions are from the drawing's top view. The 5.5 mm pin length is read from the side view; the pin end
   is drawn at the PCB plane."""
   import kit
   kit.start()
   P = kit.palette()
   blk = kit.mat("buzzer_pbt", (0.03, 0.03, 0.035), 0, .5)
   kit.cyl("body", 6.0, 9.5, 0, 0, 5.5, blk, 48)
   kit.cyl("top_cap", 5.6, 0.4, 0, 0, 15.0, kit.mat("buzzer_top", (0.06, 0.06, 0.07), 0, .4), 48)
   for y, nm in ((3.8, "PLUS"), (-3.8, "MINUS")):
       kit.cyl(f"pin_{nm}", 0.3, 5.5, 0, y, 0, P["tin"], 16)
       kit.pin_anchor(nm, 0, y, -0.5)
   kit.part_anchor("body", 0, 0, 10.0)
   kit.part_anchor("coil", 0, 0, 5.5)
   kit.export()
   ''',
   [pin("PLUS", "+ (positive)", "power", "The positive pin, marked '+' on the drawing. Rated 5 V; the working range is 4 to 7 V.", ["+"], accepts=[4.0, 7.0]),
    pin("MINUS", "- (negative)", "gnd", "The negative pin, marked '-'. Pulling it to ground through the Uno pin (LOW) turns the buzzer on.", ["-"])],
   [part("body", "PBT housing", "A round plastic case with the sounding element inside. It is potted in epoxy on the top."),
    part("coil", "Magnetic sounding element", "A magnetic buzzer element that makes the tone when powered at its rated voltage.")],
   [["Rated voltage", "5 Vdc"], ["Operating voltage", "4 to 7 Vdc"], ["Current at rated voltage", "30 mA"],
    ["Rated frequency", "2000 / 2300 / 2600 Hz (min / typ / max)"], ["Sound pressure level", "85 dB at 10 cm, rated voltage"],
    ["Body", "12 mm diameter x 9.5 mm"], ["Pin", "0.6 mm diameter, 7.6 mm pitch"], ["Operating temperature", "-40 to +85 C"]],
   ["Keep the voltage in its 4 to 7 V range. Above it the current and loudness change; this is an indicator, not a sound source you can tune.",
    "A Uno pin is rated 40 mA and this part draws about 30 mA at 5 V. Use it alone on its pin, or switch it with a transistor for a louder or longer job.",
    "The datasheet's rated frequency is fixed at rated voltage. Do not feed it a PWM tone expecting a different pitch."],
   [S("Same Sky CMI-1295-0585T datasheet (PDF)", "https://www.sameskydevices.com/product/resource/cmi-1295-0585t.pdf",
      "5 Vdc, 4 to 7 Vdc, 30 mA, 2000 to 2600 Hz, 85 dB at 10 cm, 12 x 9.5 mm body, +/- pin positions, 7.6 mm pitch")],
   "Body diameter, height and the 7.6 mm pin pitch are from the Same Sky drawing. The pin length and the internal element position are approximate.",
   "Power on", "cmi_power", """
   // CMI-1295-0585T wiring: PLUS -> 5 V, MINUS -> GND.
   // It sounds as soon as it has power. To switch it from a pin, put an NPN transistor
   // (see the 2N2222A TO-18 entry) between MINUS and GND, with the base driven from the pin.
   // This sketch only prints a message; it does not drive the buzzer.

   void setup() {
     Serial.begin(9600);
     Serial.println("Buzzer is on whenever 5 V and GND are connected.");
   }

   void loop() {
     delay(5000);
   }
   """,
   wiring=[W("PLUS", "5V"), W("MINUS", "GND_1")], camera=(16, 22, 34))

# ------------------------------------------------------------------ 2N2222A in TO-18 metal can
mk("2n2222a-to18", "2N2222A NPN transistor (TO-18 metal can)", "basic",
   "The same NPN transistor as the plastic PN2222A, in a small metal can. Used where the case needs to be metal, for example to bolt it to something.",
   '''
   """onsemi 2N2222A in TO-18 (case 206AA) metal can, 3 leads. Units: mm.
   Can diameter 5.84 mm max and height 4.32 to 5.33 mm from the onsemi package drawing (98AON45207E style). Leads are 0.41 to 0.53
   mm diameter, at least 12.7 mm long. The lead circle is drawn as an equilateral triangle with 2.54 mm sides: the datasheet
   gives the 2.54 mm spacing but not the exact circle, so the lead positions are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   can = kit.mat("can_steel", (0.7, 0.7, 0.72), 1, .35)
   kit.cyl("can", 2.8, 4.8, 0, 0, 0, can, 40)
   kit.cyl("key", 0.3, 0.6, 0, 2.8, 0.0, can, 12)
   kit.part_anchor("can", 0, 0, 2.4)
   kit.part_anchor("die", 0, 0, 2.5)
   for x, y, nm in ((0.0, 1.47, "C"), (-1.27, -0.73, "E"), (1.27, -0.73, "B")):
       kit.cyl(f"lead_{nm}", 0.23, 13.0, x, y, -13.0, P["tin"], 12)
       kit.pin_anchor(nm, x, y, -13.5)
   kit.export()
   ''',
   [pin("E", "Emitter (pin 1)", "lead", "Pin 1 on the datasheet. The current leaves here. Goes to ground in a low-side switch.", ["pin 1"]),
    pin("B", "Base (pin 2)", "lead", "Pin 2. The control input. Always through a resistor (1 kOhm is typical from a 5 V pin).", ["pin 2"], warn=True),
    pin("C", "Collector (pin 3)", "lead", "Pin 3. Goes to the low side of the load (relay coil, lamp, motor). The load's other end goes to the supply.", ["pin 3"])],
   [part("die", "Silicon die", "The NPN chip inside the can. Base current controls the collector-to-emitter current."),
    part("can", "Metal can", "A steel can, connected to the case. It gets warm: the power limit is 500 mW total.")],
   [["Collector-emitter voltage (VCEO)", "50 V max"], ["Collector current, continuous", "800 mA max"],
    ["Total device dissipation at 25 C", "500 mW"], ["Package", "TO-18 metal can, 3 leads (case 206AA)"],
    ["Lead length", "12.7 mm min"]],
   ["Pin order is by the datasheet: 1 emitter, 2 base, 3 collector. Check the pin order against the can, not against a TO-92 PN2222A: the layout is different.",
    "Leave the base resistor in. Without it the base pin is driven straight from the Uno pin and the part is at risk.",
    "The metal can is hot after a few hundred milliamps. Keep the load current below the 500 mW dissipation limit."],
   [S("onsemi 2N2222A datasheet (PDF)", OS + "2n2222a-d.pdf",
      "Pin 1 emitter, 2 base, 3 collector; VCEO 50 V; IC 800 mA; PT 500 mW; TO-18 package dimensions (case 206AA)")],
   "Can diameter and height are from the TO-18 package drawing. The lead circle is approximate. The lead length is the datasheet minimum.",
   "Switch a load", "2n2222a_to18", """
   // 2N2222A TO-18 wiring: base -> D9 through 1 kOhm, emitter -> GND, load on the collector.
   // Turns on the transistor for 2 s, then off for 2 s.

   const int BASE_PIN = 9;

   void setup() {
     pinMode(BASE_PIN, OUTPUT);
     digitalWrite(BASE_PIN, LOW);
   }

   void loop() {
     digitalWrite(BASE_PIN, HIGH);
     delay(2000);
     digitalWrite(BASE_PIN, LOW);
     delay(2000);
   }
   """,
   wiring=[W("B", "D9", via="1 kOhm"), W("E", "GND_1")], interfaces=["Digital"])

# ------------------------------------------------------------------ 2N2907A in TO-18 metal can
mk("2n2907a-to18", "2N2907A PNP transistor (TO-18 metal can)", "basic",
   "The PNP partner of the 2N2222A in a small metal can. It switches the high side: a low signal on the base turns the load on.",
   '''
   """onsemi 2N2907A in TO-18 (case 206AA) metal can, 3 leads. Units: mm.
   Same TO-18 package as the 2N2222A: can diameter 5.84 mm max and height 4.32 to 5.33 mm, leads 0.41 to 0.53 mm, at least 12.7 mm
   long, from the onsemi drawing. The lead circle is approximate (2.54 mm equilateral triangle), as for the 2N2222A."""
   import kit
   kit.start()
   P = kit.palette()
   can = kit.mat("can_steel", (0.7, 0.7, 0.72), 1, .35)
   kit.cyl("can", 2.8, 4.8, 0, 0, 0, can, 40)
   kit.cyl("key", 0.3, 0.6, 0, 2.8, 0.0, can, 12)
   kit.part_anchor("can", 0, 0, 2.4)
   kit.part_anchor("die", 0, 0, 2.5)
   for x, y, nm in ((0.0, 1.47, "C"), (-1.27, -0.73, "E"), (1.27, -0.73, "B")):
       kit.cyl(f"lead_{nm}", 0.23, 13.0, x, y, -13.0, P["tin"], 12)
       kit.pin_anchor(nm, x, y, -13.5)
   kit.export()
   ''',
   [pin("E", "Emitter (pin 1)", "lead", "Pin 1 on the datasheet. Goes to the positive supply (5 V in the example). Current flows in here.", ["pin 1"]),
    pin("B", "Base (pin 2)", "lead", "Pin 2. Pulled low to turn the transistor on. Always through a resistor (1 kOhm from a 5 V pin).", ["pin 2"], warn=True),
    pin("C", "Collector (pin 3)", "lead", "Pin 3. Goes to the high side of the load; the load's other end goes to ground.", ["pin 3"])],
   [part("die", "Silicon die", "The PNP chip inside the can. Base current pulls the emitter-to-collector current on."),
    part("can", "Metal can", "A steel can. It gets warm: the power limit is 500 mW total.")],
   [["Collector-emitter voltage (VCEO)", "-60 V max (PNP)"], ["Collector current, continuous", "-600 mA max"],
    ["Package", "TO-18 metal can, 3 leads (case 206AA)"], ["Lead length", "12.7 mm min"]],
   ["Pin order is by the datasheet: 1 emitter, 2 base, 3 collector. A PNP is the mirror image of the NPN: the emitter is the one on the supply.",
    "A PNP on the high side turns on with a LOW base. Make sure the sketch's logic matches, or the load stays on.",
    "Keep the base resistor. Without it a 5 V logic pin can overload the base junction."],
   [S("onsemi 2N2907A datasheet (PDF)", OS + "2n2907a-d.pdf",
      "Pin 1 emitter, 2 base, 3 collector; VCEO -60 V; IC -600 mA; TO-18 package (case 206AA)")],
   "Can diameter and height are from the TO-18 package drawing. The lead circle is approximate. The lead length is the datasheet minimum.",
   "High-side switch", "2n2907a_to18", """
   // 2N2907A TO-18 wiring: emitter -> 5 V, base -> D9 through 1 kOhm, load on the collector.
   // A LOW on D9 turns the load on. Turns it on 2 s, off 2 s.

   const int BASE_PIN = 9;

   void setup() {
     pinMode(BASE_PIN, OUTPUT);
     digitalWrite(BASE_PIN, HIGH);
   }

   void loop() {
     digitalWrite(BASE_PIN, LOW);
     delay(2000);
     digitalWrite(BASE_PIN, HIGH);
     delay(2000);
   }
   """,
   wiring=[W("E", "5V"), W("B", "D9", via="1 kOhm")], interfaces=["Digital"])

# ------------------------------------------------------------------ Bourns RLB0812 radial inductor
mk("bourns-rlb0812", "Radial inductor (Bourns RLB0812)", "basic",
   "A ferrite-core inductor with two wire leads, about 6.7 mm across. It stores energy in a magnetic field: used in filters and switching power supplies.",
   '''
   """Bourns RLB0812 series radial lead inductor. Units: mm.
   Body diameter 6.7 mm (+/- 0.5), body height 10.0 mm (+/- 1.0), lead spacing 3.0 mm (+/- 0.5), standoff 2.5 mm and
   lead length 25 mm (+/- 5), lead diameter 0.65 mm, all from the Bourns RLB product dimension table. The lead length in the
   model is the datasheet's nominal value, and the body is a plain cylinder (the datasheet has a drawing of the shape)."""
   import kit
   kit.start()
   P = kit.palette()
   tube = kit.mat("shrink_tube", (0.45, 0.25, 0.1), 0, .5)
   kit.cyl("body", 3.35, 10.0, 0, 0, 2.5, kit.mat("ferrite_core", (0.04, 0.04, 0.045), 0, .45), 40)
   kit.cyl("tube", 3.4, 10.0, 0, 0, 2.5, tube, 40)
   kit.part_anchor("core", 0, 0, 7.5)
   kit.part_anchor("tube", 0, 0, 12.5)
   for x, nm in ((-1.5, "P1"), (1.5, "P2")):
       kit.cyl(f"lead_{nm}", 0.325, 25.0, x, 0, -22.5, P["tin"], 12)
       kit.pin_anchor(nm, x, 0, -22.5)
   kit.export()
   ''',
   [pin("P1", "Lead 1", "lead", "One wire lead. An inductor has no polarity: either lead can go to either side of the circuit.", ["lead 1"]),
    pin("P2", "Lead 2", "lead", "The other lead. Use the datasheet's inductance value: the RLB0812 range is 47 uH to 47 mH.", ["lead 2"])],
   [part("core", "Ferrite drum core", "A ferrite core with a copper wire wound around it. The core is what makes the inductance."),
    part("tube", "Insulating sleeve", "A heat-shrink tube over the winding, rated 125 C.")],
   [["Inductance range (RLB0812)", "47 uH to 47 mH"], ["Body diameter", "6.7 mm (+/- 0.5)"], ["Body height", "10.0 mm (+/- 1.0)"],
    ["Lead spacing", "3.0 mm (+/- 0.5)"], ["Lead diameter", "0.65 mm"], ["Operating temperature", "-40 to +125 C"]],
   ["Look up the rated current for the exact inductance on the datasheet table: it drops as the value goes up. Too much current saturates the core.",
    "Inductance is not the same as resistance: an inductor looks like a short to DC, and it resists current changes, not current. Do not put one across a supply with no series resistance.",
    "The leads are long (about 25 mm). Cut them to length before mounting, or they short to neighbours."],
   [S("Bourns RLB series radial lead inductor datasheet (PDF)", "https://www.bourns.com/docs/Product-Datasheets/RLB.pdf",
      "RLB0812 row: body 6.7 mm dia x 10.0 mm, 3.0 mm lead spacing, 0.65 mm leads, 47 uH to 47 mH, -40 to +125 C")],
   "Body diameter, height, lead spacing and lead diameter for the RLB0812 are from the datasheet table. The body is a plain cylinder (the datasheet drawing shows a drum shape with a sleeve). The lead length is the nominal value.",
   "Inductor note", "rlb0812_note", """
   // The RLB0812 is a passive inductor: there is nothing to program.
   // This sketch just says so on the serial monitor.

   void setup() {
     Serial.begin(9600);
     Serial.println("RLB0812: passive inductor, no pins to drive.");
   }

   void loop() {
     delay(5000);
   }
   """)

# ------------------------------------------------------------------ Bourns MF-R010 PTC resettable fuse
mk("bourns-mfr010", "PTC resettable fuse 0.10 A hold (Bourns MF-R010)", "basic",
   "A radial polymer fuse that trips when the current goes too high, then resets itself after the fault is removed and it cools.",
   '''
   """Bourns MF-R010 PTC resettable fuse, radial leaded. Units: mm.
   Body diameter 7.4 mm max, height 12.7 mm max, lead spacing 5.1 mm (+/- 0.7), 7.6 mm minimum lead length and 0.51 mm leads,
   from the Bourns MF-R product dimension table. The disc is modelled as a 3.1 mm thick cylinder above the 7.6 mm of leads."""
   import kit
   kit.start()
   P = kit.palette()
   blk = kit.mat("ptc_coating", (0.3, 0.3, 0.32), 0, .6)
   kit.cyl("disc", 3.7, 3.1, 0, 0, 7.6, blk, 40)
   kit.part_anchor("ptc", 0, 0, 9.2)
   for x, nm in ((-2.55, "P1"), (2.55, "P2")):
       kit.cyl(f"lead_{nm}", 0.255, 7.6, x, 0, 0, P["tin"], 12)
       kit.pin_anchor(nm, x, 0, -0.5)
   kit.export()
   ''',
   [pin("P1", "Lead 1", "lead", "One lead. A PTC fuse has no polarity: either lead can be the supply side.", ["lead 1"]),
    pin("P2", "Lead 2", "lead", "The other lead. It goes to the load.", ["lead 2"])],
   [part("ptc", "PTC polymer disc", "A conductive polymer that heats up and turns resistive when the current is too high. It resets when it cools.")],
   [["Max DC voltage (Vmax)", "60 V"], ["Max interrupt current (Imax)", "40 A"], ["Hold current (Ihold)", "0.10 A"],
    ["Trip current (Itrip)", "0.20 A"], ["Initial resistance", "2.50 to 4.50 Ohm"],
    ["Max time to trip", "0.38 s at 4.0 A (23 C, still air)"], ["Body", "7.4 mm dia x 12.7 mm max"], ["Lead spacing", "5.1 mm (+/- 0.7)"]],
   ["It is slow: a trip takes time (0.38 s at 4 A here). It protects against sustained overcurrent, not a short that you want to stop at once.",
    "It can get very hot while tripped. Do not touch it, and do not put it in a fully enclosed spot with no airflow.",
    "The hold current (0.10 A) is the current it keeps conducting. A load above that for long enough trips it: size it for the load, not for the supply."],
   [S("Bourns MF-R series PTC resettable fuse datasheet (PDF)", "https://www.bourns.com/docs/Product-Datasheets/mfr.pdf",
      "MF-R010 row: Vmax 60 V, Imax 40 A, Ihold 0.10 A, Itrip 0.20 A, initial resistance 2.5 to 4.5 Ohm, 0.38 s at 4.0 A, 7.4 x 12.7 mm, 5.1 mm lead spacing")],
   "Body diameter, height, lead spacing and lead diameter are from the MF-R product dimension table. The disc thickness and the lead length are approximate: the table gives the body height and lead minimum only.",
   "Fuse note", "mfr010_note", """
   // The MF-R010 is a passive resettable fuse: it needs nothing from the Uno.
   // This sketch just says so on the serial monitor.

   void setup() {
     Serial.begin(9600);
     Serial.println("MF-R010: PTC fuse, trips at 0.20 A and resets when cool.");
   }

   void loop() {
     delay(5000);
   }
   """)

print("discrete_6 batch written")
