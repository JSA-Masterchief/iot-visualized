"""Batch (discrete3): a phototransistor pair, a microswitch, three 5 mm / 3 mm LEDs, a 10-segment bar graph,
a common-anode 7-segment digit, a Schottky rectifier, a 3/8 in trimmer and a 100 nF film capacitor.
Pin orders come from each datasheet's drawing or text. Geometry notes say what is exact and what is approximate."""
from common import S, pin, part, emit, UNO

VI = "https://www.vishay.com/docs/"
KB = "https://www.kingbrightusa.com/images/catalog/SPEC/"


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


# ------------------------------------------------------------------ TEPT5600 ambient light phototransistor
mk("tept5600", "TEPT5600 ambient light sensor", "sensor",
   "A 5 mm phototransistor that is most sensitive to visible light, like the human eye. More light, more current through it.",
   '''
   """Vishay TEPT5600 ambient light sensor, T-1 3/4 (5 mm) leaded. Units: mm.
   Body diameter 5.0 mm, flange 5.75 mm and 2.54 mm lead spacing from the Vishay drawing 6.544-5185.03-4.
   The C/E positions are the lead-end view of that drawing. The lens height is set so the top is 8.6 mm above the
   flange plane. Lead length is shortened in the model (the drawing gives 34.8 mm overall)."""
   import kit
   kit.start()
   P = kit.palette()
   blk = kit.glass("epoxy_dark", (0.04, 0.04, 0.05), 0.9)
   kit.cyl("flange", 2.875, 0.7, 0, 0, 0, blk, 48)
   kit.cyl("body", 2.5, 5.45, 0, 0, 0.7, blk, 48)
   kit.dome("lens", 2.45, 0, 0, 6.15, blk)
   kit.box("die", 0.6, 0.6, 0.1, 0, 0, 0.9, P["steel"])
   kit.part_anchor("die", 0, 0, 1.0)
   kit.part_anchor("lens", 0, 0, 8.6)
   for x, nm in ((-1.27, "C"), (1.27, "E")):
       kit.box(f"lead_{nm}", 0.5, 0.5, 15.0, x, 0, -15.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -15.5)
   kit.export()
   ''',
   [pin("C", "Collector", "lead", "The leg to the positive supply. Light makes current flow from it to the emitter.", ["collector"]),
    pin("E", "Emitter", "lead", "The leg that goes to the reading pin and, through a resistor, to ground. The voltage here rises with light.", ["emitter"])],
   [part("die", "Phototransistor chip", "A silicon NPN chip under the lens: light on its base area turns it on."),
    part("lens", "Epoxy lens", "A dark epoxy dome that passes visible light (peak sensitivity near 570 nm) and blocks most infrared.")],
   [["Peak sensitivity", "570 nm (about 440 to 800 nm)"], ["Collector-emitter voltage", "6 V max"], ["Collector current", "20 mA max"],
    ["Power dissipation", "100 mW at 55 C"], ["Half-sensitivity angle", "+/- 20 degrees"], ["Package", "T-1 3/4, 5 mm, leaded"]],
   ["It is a phototransistor, not a photoresistor: it has a C and an E leg, and the current direction matters. Do not put it in backwards.",
    "The reading pin needs a pull-down resistor to ground (10 kOhm is a good start), or the voltage floats when the room is dark.",
    "Bright sunlight can saturate it: it reads its top value and does not tell brighter from very bright."],
   [S("Vishay TEPT5600 ambient light sensor datasheet (PDF)", VI + "84768/tept5600.pdf",
      "C and E lead positions from the package drawing, 6 V, 20 mA, 100 mW, 570 nm peak, 5 mm T-1 3/4 package")],
   "Body, flange and lead spacing are from the Vishay drawing. The C and E lead positions are the drawing's lead-end labels. The lens height and the lead length are approximate.",
   "Read the light", "tept5600_light", """
   // TEPT5600 wiring: C -> 5V, E -> A0 and E -> GND through 10 kOhm.
   // Prints a 0-1023 reading; more light gives a bigger number.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int light = analogRead(A0);
     Serial.print("light: ");
     Serial.println(light);
     delay(300);
   }
   """,
   wiring=[W("C", "5V"), W("E", "A0"), W("E", "GND_1", via="10 kOhm")],
   interfaces=["Analog"], camera=(28, 22, 34))

# ------------------------------------------------------------------ Omron D2F microswitch
mk("omron-d2f", "Omron D2F micro switch", "basic",
   "A tiny snap-action switch: press the plunger and it clicks over from one contact to the other. Common and NO are open at rest, NC is closed.",
   '''
   """Omron D2F ultra-subminiature basic switch, PCB straight terminals, general-purpose pin plunger. Units: mm.
   Terminal row C, NO, NC at 5.08 mm pitch and the 12.8 x 5.8 mm footprint from the Omron Terminals/Appearances
   drawing. The middle terminal is NO, from the front view labels. Body height, plunger and the pin length
   (drawing gives 3.5 mm below the body) are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 12.8, 5.8, 6.5, 0, 0, 1.5, kit.mat("body", (0.05, 0.05, 0.05), 0, .45), 0.2)
   kit.box("plunger_base", 2.0, 2.0, 1.0, 0, 0, 8.0, kit.mat("plunger", (0.85, 0.85, 0.82), 0, .5))
   kit.cyl("plunger", 1.0, 1.0, 0, 0, 9.0, kit.mat("plunger", (0.85, 0.85, 0.82), 0, .5), 24)
   kit.box("contacts", 6.0, 2.0, 1.0, 0, 0, 4.0, P["tin"])
   kit.part_anchor("body", 0, 0, 8.0)
   kit.part_anchor("plunger", 0, 0, 10.0)
   kit.part_anchor("contacts", 0, 0, 4.5)
   for x, nm in ((-5.08, "C"), (0.0, "NO"), (5.08, "NC")):
       kit.box(f"pin_{nm}", 0.4, 0.4, 4.0, x, 0, -2.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -2.5)
   kit.export()
   ''',
   [pin("C", "COM (common)", "lead", "The common contact. Wire it to ground for the pull-up button example; the switch connects it to NO when pressed.", ["common"]),
    pin("NO", "NO (normally open)", "lead", "Connected to COM only while the plunger is pressed. This is the usual pin to read.", ["normally open"]),
    pin("NC", "NC (normally closed)", "nc", "Connected to COM while the plunger rests. Leave it unwired for a plain button.", ["normally closed"])],
   [part("body", "Plastic case", "The 12.8 x 5.8 mm case holds the two split springs and sets the 5.08 mm terminal pitch."),
    part("contacts", "Snap springs", "Two split springs snap the contact over: a fast, reliable click, even if you press slowly."),
    part("plunger", "Pin plunger", "The button you press. It moves about 0.5 mm before the contact flips.")],
   [["Operating force", "1.47 N (150 gf), general purpose"], ["Operating position", "5.5 +/- 0.3 mm"], ["Rated load", "3 A at 125 VAC, 2 A at 30 VDC"],
    ["Terminals", "PCB straight, 5.08 mm pitch (C, NO, NC)"], ["Body", "12.8 x 5.8 mm"], ["Contact", "Silver alloy"]],
   ["The rating is 3 A at 125 VAC (2 A at 30 VDC). At 5 V logic it is not stressed, but do not use it for a motor or a lamp with a large inrush.",
    "The NO pin is the middle one, not the outer one. Read the marks on the body ('COM', 'NO', 'NC') before you solder.",
    "Without a pull-up or pull-down the input floats and the Uno reads random presses. Use INPUT_PULLUP and wire COM to ground."],
   [S("Omron D2F datasheet (PDF)", "https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf",
      "C, NO, NC layout (middle = NO), 5.08 mm pitch, 12.8 x 5.8 mm, 1.47 N, 3 A 125 VAC")],
   "Terminal positions, pitch and footprint are from the Omron drawing. Body height, plunger position and pin length are approximate.",
   "Press to light", "d2f_button", """
   // D2F wiring: COM -> GND, NO -> D2 (NC not wired).
   // INPUT_PULLUP keeps D2 high until the plunger closes the contact to ground.

   const int BUTTON = 2;
   const int LED = 13;

   void setup() {
     pinMode(BUTTON, INPUT_PULLUP);
     pinMode(LED, OUTPUT);
   }

   void loop() {
     bool pressed = (digitalRead(BUTTON) == LOW);
     digitalWrite(LED, pressed ? HIGH : LOW);
   }
   """,
   wiring=[W("C", "GND_1"), W("NO", "D2")], interfaces=["Digital"], camera=(16, 22, 34))

# ------------------------------------------------------------------ WP7104SRD 3 mm red LED
mk("wp7104srd-3mm-red", "3 mm red LED (WP7104SRD)", "output",
   "A small 3 mm super bright red LED. Same job as the 5 mm LED with a smaller, narrower package.",
   '''
   """Kingbright WP7104SRD/D 3 mm (T-1) super bright red LED. Units: mm.
   Lead spacing 2.54 mm, the 3.2 mm flange, the 2.9 mm body and the 5.4 mm overall height are from the Kingbright
   package drawing. The cathode is the lead marked CATHODE on the drawing. Lead length is shortened in the model
   (the datasheet gives 27 mm minimum); the dome is approximate."""
   import kit
   kit.start()
   P = kit.palette()
   red = kit.glass("epoxy_red", (0.95, 0.08, 0.05), 0.5)
   kit.cyl("flange", 1.6, 1.0, 0, 0, 0, red, 40)
   kit.cyl("body", 1.45, 2.95, 0, 0, 1.0, red, 40)
   kit.dome("tip", 1.45, 0, 0, 3.95, red)
   kit.box("anvil", 0.9, 0.4, 2.0, -0.6, 0, 1.2, P["steel"])
   kit.box("die", 0.3, 0.3, 0.15, -0.6, 0, 2.2, kit.mat("die", (1, 0.3, 0.2), 0, .3))
   kit.part_anchor("die", -0.6, 0, 2.3)
   kit.part_anchor("lens", 0, 0, 5.4)
   for x, nm, ln in ((-1.27, "K", 15.0), (1.27, "A", 15.0)):
       kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln, P["tin"])
       kit.pin_anchor(nm, x, 0, -ln - 0.5)
   kit.export()
   ''',
   [pin("A", "Anode (+)", "anode", "The leg without the CATHODE label. Current flows in here, through a resistor from the pin.", ["anode leg"]),
    pin("K", "Cathode (-)", "cathode", "The leg labelled CATHODE on the Kingbright drawing. Connect it to ground.", ["cathode leg"])],
   [part("die", "LED chip", "The red chip sits on the anvil in the reflector cup, the piece that glows."),
    part("lens", "Red diffused lens", "A diffused dome that spreads the light to about 40 degrees.")],
   [["Forward voltage", "1.85 V typ, 2.5 V max at 20 mA"], ["Luminous intensity", "110 mcd min, 150 mcd typ at 20 mA"],
    ["Peak wavelength", "660 nm"], ["DC forward current", "30 mA max"], ["Peak forward current", "155 mA (1/10 duty, 0.1 ms)"],
    ["Reverse voltage", "5 V max"], ["Viewing angle", "40 degrees"]],
   ["No resistor means too much current: the LED burns out. On 5 V, 220 Ohm gives about 14 mA.",
    "The 5 V reverse rating is low: do not put it across an AC supply.",
    "Diffused lens: the light spreads out, so it looks dimmer from straight on than a clear 5 mm LED."],
   [S("Kingbright WP7104SRD/D 3 mm LED datasheet (PDF)", KB + "WP7104SRD-D.pdf",
      "Package dimensions, 2.54 mm lead spacing, CATHODE label, 1.85 V typ at 20 mA, 30 mA DC, 5 V reverse")],
   "Body, flange and lead spacing are from the Kingbright drawing. The cathode is the lead the drawing labels. The lens dome and lead length are approximate.",
   "Fade a 3 mm LED", "fade_3mm", """
   // Fade the 3 mm red LED on a PWM pin. The 220 Ohm resistor is on the anode leg.

   const int LED = 9;

   void setup() {
     pinMode(LED, OUTPUT);
   }

   void loop() {
     for (int v = 0; v <= 255; v += 5) {
       analogWrite(LED, v);
       delay(20);
     }
     for (int v = 255; v >= 0; v -= 5) {
       analogWrite(LED, v);
       delay(20);
     }
   }
   """,
   wiring=[W("A", "D9", via="220 Ohm"), W("K", "GND_1")], interfaces=["Digital", "PWM"], camera=(28, 22, 34))

# ------------------------------------------------------------------ WP7113QWC white 5 mm LED
def led5_build(doc, colour_rgb, die_rgb, cid_note):
    return f'''
    """{doc} Units: mm.
    Flange 5.9 mm, body 5.0 mm, 1.0 mm flange height and the 8.6 mm overall height are from the Kingbright drawing.
    The cathode is the lead the drawing labels Cathode. The datasheet shows no flat on the flange, so none is modelled.
    Lead length is shortened in the model (the datasheet gives 27 mm minimum). {cid_note}"""
    import kit
    kit.start()
    P = kit.palette()
    lens = kit.glass("water_clear", {colour_rgb}, 0.25)
    kit.cyl("flange", 2.95, 1.0, 0, 0, 0, lens, 48)
    kit.cyl("body", 2.5, 5.1, 0, 0, 1.0, lens, 48)
    kit.dome("lens", 2.5, 0, 0, 6.1, lens)
    kit.box("anvil", 1.4, 0.5, 4.0, -0.9, 0, 1.2, P["steel"])
    kit.box("cup", 1.6, 1.0, 0.5, -0.9, 0, 4.2, P["steel"])
    kit.box("die", 0.35, 0.35, 0.2, -0.9, 0, 4.7, kit.mat("die", {die_rgb}, 0, .3))
    kit.box("post", 0.8, 0.5, 4.0, 0.95, 0, 1.2, P["steel"])
    kit.part_anchor("die", -0.9, 0, 4.9)
    kit.part_anchor("lens", 0.0, 0, 8.6)
    for x, nm, ln in ((-1.27, "K", 15.0), (1.27, "A", 15.0)):
        kit.box(f"lead_{{nm}}", 0.5, 0.5, ln, x, 0, -ln, P["tin"])
        kit.pin_anchor(nm, x, 0, -ln - 0.5)
    kit.export()
    '''


mk("wp7113qwc-white-5mm", "5 mm white LED (WP7113QWC)", "output",
   "A bright white 5 mm LED with a clear lens. It needs a resistor like any LED, and its forward voltage is much higher than a red one.",
   led5_build("Kingbright WP7113QWC/D 5 mm (T-1 3/4) white LED, water clear lens.", "(0.75, 0.9, 1.0)", "(0.95, 0.95, 0.9)",
              "Lens height and anvil are approximate."),
   [pin("A", "Anode (+)", "anode", "The longer leg, away from the Cathode label. Current flows in here, through a resistor.", ["anode leg"]),
    pin("K", "Cathode (-)", "cathode", "The leg labelled Cathode on the Kingbright drawing. Connect it to ground.", ["cathode leg"])],
   [part("die", "InGaN chip", "A white-emitting chip: a blue InGaN die with a phosphor on top (the datasheet calls it white InGaN)."),
    part("lens", "Water-clear lens", "A clear dome: the light is focused tighter (20 degree half angle) than a diffused LED.")],
   [["Forward voltage", "3.3 V typ, 4.0 V max at 20 mA"], ["Luminous intensity", "2000 mcd min, 3600 mcd typ at 20 mA"],
    ["Viewing angle", "20 degrees"], ["DC forward current", "30 mA max"], ["Peak forward current", "150 mA (1/10 duty, 0.1 ms)"],
    ["Reverse voltage", "5 V max"], ["Power dissipation", "120 mW"]],
   ["A 220 Ohm resistor on 5 V gives only about 8 mA here: the LED is dim. 100 Ohm gives about 17 mA.",
    "5 V reverse is the limit, so do not put it straight on an AC supply.",
    "Static (ESD) damage is possible: the datasheet rates the part at 250 V HBM."],
   [S("Kingbright WP7113QWC/D white LED datasheet (PDF)", KB + "WP7113QWC-D.pdf",
      "Package dimensions, 3.3 V typ / 4.0 V max, 2000/3600 mcd, 30 mA DC, 20 degree angle")],
   "Flange, body and overall height are from the Kingbright drawing. The lens dome and the anvil inside are approximate.",
   "Dim a white LED", "dim_white5mm", """
   // White LED on a PWM pin, with 100 Ohm in series on the anode leg (about 17 mA at 5 V).
   const int LED = 9;

   void setup() {
     pinMode(LED, OUTPUT);
   }

   void loop() {
     for (int v = 0; v <= 255; v += 5) {
       analogWrite(LED, v);
       delay(20);
     }
   }
   """,
   wiring=[W("A", "D9", via="100 Ohm"), W("K", "GND_1")], interfaces=["Digital", "PWM"], camera=(28, 22, 34))

# ------------------------------------------------------------------ WP7113QBC blue 5 mm LED
mk("wp7113qbc-blue-5mm", "5 mm blue LED (WP7113QBC)", "output",
   "A bright blue 5 mm LED with a clear lens. It drops more voltage than a red LED, so check the resistor value.",
   led5_build("Kingbright WP7113QBC/D 5 mm (T-1 3/4) blue LED, water clear lens.", "(0.25, 0.45, 1.0)", "(0.2, 0.4, 1.0)",
              "Lens height and anvil are approximate."),
   [pin("A", "Anode (+)", "anode", "The longer leg, away from the Cathode label. Current flows in here, through a resistor.", ["anode leg"]),
    pin("K", "Cathode (-)", "cathode", "The leg labelled Cathode on the Kingbright drawing. Connect it to ground.", ["cathode leg"])],
   [part("die", "InGaN chip", "A blue InGaN chip: the light is emitted straight from the chip, no phosphor."),
    part("lens", "Water-clear lens", "A clear dome: the light is focused tighter (20 degree half angle) than a diffused LED.")],
   [["Forward voltage", "3.3 V typ, 4.0 V max at 20 mA"], ["Luminous intensity", "3100 mcd min, 4500 mcd typ at 20 mA"],
    ["Dominant wavelength", "465 nm typ"], ["Peak wavelength", "460 nm typ"], ["DC forward current", "30 mA max"],
    ["Peak forward current", "150 mA (1/10 duty, 0.1 ms)"], ["Reverse voltage", "5 V max"]],
   ["On 5 V, a 220 Ohm resistor gives about 8 mA: the LED is dim. 100 Ohm gives about 17 mA.",
    "Like a white LED, its forward voltage is 3.3 V typical, so a 3.3 V supply leaves almost no room for the resistor.",
    "Keep the current at or below 30 mA DC. The datasheet tests at 20 mA, which is the usual design point."],
   [S("Kingbright WP7113QBC/D blue LED datasheet (PDF)", KB + "WP7113QBC-D.pdf",
      "Package dimensions, 3.3 V typ / 4.0 V max, 3100/4500 mcd, 465 nm dominant, 30 mA DC")],
   "Flange, body and overall height are from the Kingbright drawing. The lens dome and the anvil inside are approximate.",
   "Blink a blue LED", "blink_blue5mm", """
   // Blue LED on D9 with 100 Ohm in series. Blinks once a second.
   const int LED = 9;

   void setup() {
     pinMode(LED, OUTPUT);
   }

   void loop() {
     digitalWrite(LED, HIGH);
     delay(500);
     digitalWrite(LED, LOW);
     delay(500);
   }
   """,
   wiring=[W("A", "D9", via="100 Ohm"), W("K", "GND_1")], interfaces=["Digital"], camera=(28, 22, 34))

# ------------------------------------------------------------------ DC10EWA 10-segment bar graph
mk("dc10ewa-bar-graph", "10-segment bar graph (DC10EWA)", "display",
   "Ten red LED bars in one 20-pin package. Light them one by one to show a level, like the bars on a radio.",
   '''
   """Kingbright DC10EWA 10-segment bar graph, high efficiency red, gray face. Units: mm.
   Body 25.4 x 10.16 x 8.0 mm, 2.54 mm pin pitch, pin rows 7.5 mm apart, and the 20 pins from the Kingbright drawing.
   Pin 1 is at the anode-mark corner (bottom left in the drawing), the top row runs pins 20 to 11 left to right.
   Segment bar shapes are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   gray = kit.mat("face", (0.55, 0.55, 0.55), 0, .5)
   kit.box("body", 25.4, 10.16, 8.0, 0, 0, 0, gray, 0.2)
   red = kit.mat("seg_red", (0.9, 0.2, 0.05), 0.3, .4)
   for n in range(10):
       x = (n - 4.5) * 2.54
       kit.box(f"seg_{n + 1}", 1.8, 5.08, 0.1, x, 0, 8.0, red)
   kit.part_anchor("segments", 0, 0, 8.2)
   for n in range(10):
       x = (n - 4.5) * 2.54
       kit.box(f"pin_P{n + 1}", 0.5, 0.5, 4.0, x, -3.75, -4.0, P["tin"])
       kit.pin_anchor(f"P{n + 1}", x, -3.75, -4.5)
       kit.box(f"pin_P{20 - n}", 0.5, 0.5, 4.0, x, 3.75, -4.0, P["tin"])
       kit.pin_anchor(f"P{20 - n}", x, 3.75, -4.5)
   kit.export()
   ''',
   [pin(f"P{i}", f"Pin {i} ({'anode, segment ' + str(i) if i <= 10 else 'cathode, segment ' + str(21 - i)})",
        "anode" if i <= 10 else "cathode",
        ("Anode of one bar. Put a resistor in series here, then a digital pin." if i <= 10 else
         "Cathode of the bar whose anode is pin " + str(21 - i) + ". Connect it to ground."),
        ["anode"] if i <= 10 else ["cathode"]) for i in range(1, 21)],
   [part("segments", "Ten LED bars", "Each bar is its own red LED. Each has its own anode and cathode: this is not a common-cathode display.")],
   [["Luminous intensity", "3600 mcd min, 9000 mcd typ at 10 mA (datasheet unit: ucd)"], ["Forward voltage", "1.9 V typ, 2.3 V max at 10 mA"],
    ["Peak wavelength", "627 nm typ"], ["DC forward current", "30 mA max per bar"], ["Peak forward current", "160 mA"],
    ["Reverse voltage", "5 V max"], ["Body", "25.4 x 10.16 x 8.0 mm, 2.54 mm pins"]],
   ["Each bar needs its own resistor on its anode: there is no common anode to put one resistor on.",
    "Pin 1 is marked by the anode mark on the drawing. Count the pins from there before you plug it into a breadboard.",
    "Each bar is independent: you can light one bar, many bars, or none. The 'common' wire is the cathode row, tied to ground."],
   [S("Kingbright DC10EWA 10-segment bar graph datasheet (PDF)", KB + "DC10EWA.pdf",
      "Pin numbering (anodes 1-10, cathodes 11-20), 25.4 x 10.16 x 8.0 mm body, 2.54 mm pitch, 9000 mcd typ at 10 mA")],
   "Body, pin pitch, pin-row spacing and the pin numbering are from the Kingbright drawing. The bar shapes and the lead length are approximate.",
   "Level meter", "bar_level", """
   // Light the bar graph from left to right, one bar at a time.
   // Bar n is driven from pin D(n+1): D2 = bar 1 ... D11 = bar 10. All cathodes are on GND.

   const int BARS = 10;

   void setup() {
     for (int i = 0; i < BARS; i++) {
       pinMode(i + 2, OUTPUT);
       digitalWrite(i + 2, LOW);
     }
   }

   void loop() {
     for (int i = 0; i < BARS; i++) {
       digitalWrite(i + 2, HIGH);
       delay(120);
     }
     for (int i = BARS - 1; i >= 0; i--) {
       digitalWrite(i + 2, LOW);
       delay(120);
     }
   }
   """,
   wiring=[W("P1", "D2", via="220 Ohm"), W("P2", "D3", via="220 Ohm"), W("P3", "D4", via="220 Ohm"),
           W("P4", "D5", via="220 Ohm"), W("P5", "D6", via="220 Ohm"), W("P6", "D7", via="220 Ohm"),
           W("P7", "D8", via="220 Ohm"), W("P8", "D9", via="220 Ohm"), W("P9", "D10", via="220 Ohm"),
           W("P10", "D11", via="220 Ohm"), W("P11", "GND_1"), W("P12", "GND_1"), W("P13", "GND_1"),
           W("P14", "GND_1"), W("P15", "GND_1"), W("P16", "GND_1"), W("P17", "GND_1"), W("P18", "GND_1"),
           W("P19", "GND_1"), W("P20", "GND_1")],
   interfaces=["Digital"], camera=(18, 34, 40))

# ------------------------------------------------------------------ SA52-11EWA 7-segment (common anode)
mk("sa52-11ewa-7seg", "0.52 inch 7-segment display, common anode (SA52-11EWA)", "display",
   "A single digit made of seven red bars plus a dot. The common pins go to +5 V and each segment is lit by pulling it to ground.",
   '''
   """Kingbright SA52-11EWA 13.2 mm (0.52 in) single-digit 7-segment display, common anode, high efficiency red,
   white diffused. Units: mm. Body 12.4 x 17.5 x 7.0 mm, two rows of five pins at 2.54 mm, rows 15.24 mm apart, from the
   Kingbright package drawing. Pin map: top row 10 to 6 (left to right), bottom row 1 to 5. Segment shapes are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   W_, H_, D_ = 12.4, 17.5, 7.0
   kit.box("body", W_, H_, D_, 0, 0, 0, P["plastic"], 0.1)
   seg_on = kit.glass("seg_red", (1.0, 0.08, 0.05), 0.95)
   seg_off = kit.mat("seg_off", (0.16, 0.15, 0.14), 0, .6)
   lit = set("abcdef")                      # shows a 0
   segs = {"a": (0.8, 7.0, 6.0, 1.2), "g": (0.0, 0.0, 6.0, 1.2), "d": (-0.8, -7.0, 6.0, 1.2),
           "f": (-3.3, 3.6, 1.2, 6.0), "b": (4.2, 3.6, 1.2, 6.0), "e": (-4.2, -3.6, 1.2, 6.0), "c": (3.3, -3.6, 1.2, 6.0)}
   for s, (x, y, w, h) in segs.items():
       o = kit.box(f"seg_{s}", w, h, 0.1, x, y, D_, seg_on if s in lit else seg_off)
       o.rotation_euler[2] = 0.17 if w < h else 0.0
   kit.cyl("seg_dp", 0.75, 0.1, 5.0, -7.4, D_, seg_off, 24)
   kit.part_anchor("segments", 0, 0, D_ + 1.5)
   kit.part_anchor("dp", 5.0, -7.4, D_ + 1.2)
   top = ["G", "F", "COM_8", "A", "B"]     # pins 10..6, left to right
   bot = ["E", "D", "COM_3", "C", "DP"]    # pins 1..5, left to right
   for row, names, y in ((0, bot, -7.62), (1, top, 7.62)):
       for i, nm in enumerate(names):
           x = -5.08 + i * 2.54
           kit.box(f"pin_{nm}", 0.5, 0.25, 6.0, x, y, -6.0, P["tin"])
           kit.pin_anchor(nm, x, y + (-1 if row == 0 else 1) * (2.5 if i % 2 == 0 else 5.5), -6.5)
   kit.export()
   ''',
   [pin("A", "Segment a", "cathode", "Top bar. Lit when this pin is pulled to ground through a resistor and the commons are at +5 V.", ["pin 7"]),
    pin("B", "Segment b", "cathode", "Upper right bar.", ["pin 6"]),
    pin("C", "Segment c", "cathode", "Lower right bar.", ["pin 4"]),
    pin("D", "Segment d", "cathode", "Bottom bar.", ["pin 2"]),
    pin("E", "Segment e", "cathode", "Lower left bar.", ["pin 1"]),
    pin("F", "Segment f", "cathode", "Upper left bar.", ["pin 9"]),
    pin("G", "Segment g", "cathode", "Middle bar.", ["pin 10"]),
    pin("DP", "Decimal point", "cathode", "The dot, bottom right.", ["pin 5"]),
    pin("COM_3", "Common anode (pin 3)", "anode", "One of two common anodes, tied together inside. Connect to +5 V. Pins 3 and 8 are the same net.", ["common"]),
    pin("COM_8", "Common anode (pin 8)", "anode", "The other common anode, tied to pin 3 inside. Connect to +5 V.", ["common"])],
   [part("segments", "Seven LED bars", "Each bar is its own red LED. The common anode ties the bars on one side together."),
    part("dp", "Decimal point LED", "A small red dot LED at the bottom right.")],
   [["Luminous intensity", "3000 mcd min, 6400 mcd typ at 10 mA (datasheet unit: ucd)"], ["Digit height", "13.2 mm (0.52 in)"],
    ["Peak wavelength", "627 nm typ"], ["DC forward current", "30 mA max per segment"], ["Peak forward current", "160 mA (1/10 duty, 0.1 ms)"],
    ["Reverse voltage", "5 V max"], ["Common", "Common anode (pins 3 and 8)"]],
   ["Common anode means the commons go to +5 V and the segments go to the pins: the opposite of the 5161AS, which is a common-cathode part.",
    "Each segment needs its own resistor: 220 Ohm is a safe starting value on 5 V. Check the forward voltage on the datasheet table.",
    "The pin numbers are not in order: 'a' is pin 7, 'g' is pin 10. Use the table in the datasheet or the pin map on this page, not a guess."],
   [S("Kingbright SA52-11EWA datasheet (PDF)", KB + "SA52-11EWA.pdf",
      "Pin map (a=7, b=6, c=4, d=2, e=1, f=9, g=10, DP=5, commons 3 and 8), 13.2 mm digit, 30 mA DC, 5 V reverse")],
   "Body, digit size and the two pin rows are from the Kingbright drawing. The bar shapes, the lit pattern and the decimal point position are approximate.",
   "Count 0 to 9", "count_sa52", """
   // Common anode digit: COM (pins 3 and 8) -> +5 V through the board. Each segment pin is LOW to light it.
   // Wiring here: a..g and DP on D2..D9 through 220 Ohm, in the order a b c d e f g dp.

   const byte SEG[8] = {2, 3, 4, 5, 6, 7, 8, 9};
   // bit 0 = a ... bit 6 = g, for digits 0 to 9
   const byte DIGITS[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

   void setup() {
     for (int i = 0; i < 8; i++) {
       pinMode(SEG[i], OUTPUT);
       digitalWrite(SEG[i], HIGH);       // off: common anode, so HIGH is off
     }
   }

   void show(byte digit) {
     for (int s = 0; s < 7; s++) {
       bool on = (DIGITS[digit] >> s) & 1;
       digitalWrite(SEG[s], on ? LOW : HIGH);
     }
     digitalWrite(SEG[7], HIGH);         // decimal point off
   }

   void loop() {
     for (byte d = 0; d < 10; d++) {
       show(d);
       delay(800);
     }
   }
   """,
   wiring=[W("A", "D2", via="220 Ohm"), W("B", "D3", via="220 Ohm"), W("C", "D4", via="220 Ohm"),
           W("D", "D5", via="220 Ohm"), W("E", "D6", via="220 Ohm"), W("F", "D7", via="220 Ohm"),
           W("G", "D8", via="220 Ohm"), W("DP", "D9", via="220 Ohm")],
   interfaces=["Digital"], camera=(18, 34, 40))

# ------------------------------------------------------------------ 1N5820 Schottky (DO-201AD, 3 A)
DIODE_SKETCH = """
// Measure the drop across the 1N5820. A is on 5V, K goes to A0 and to GND through 10 kOhm.
// Reading at K is close to 5 V minus the forward drop, so the drop = 5 V - reading.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("cathode: ");
  Serial.print(v, 3);
  Serial.print(" V, drop about ");
  Serial.print(5.0 - v, 3);
  Serial.println(" V");
  delay(500);
}
"""

mk("1n5820", "1N5820 Schottky rectifier (3 A, 20 V)", "basic",
   "A big 3 A Schottky diode in the DO-201 case. It drops less voltage than a 1N400x, which matters on battery supplies.",
   '''
   """Vishay 1N5820 3 A Schottky, DO-201AD. Units: mm. Body 9.5 mm long and 5.3 mm across, lead 1.32 mm, from the
   DO-201AD outline in the Vishay datasheet (values quoted as 0.375, 0.210 and 0.052 in). Lead spacing (15.24 mm)
   and the bend are approximate."""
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
   [pin("A", "Anode", "lead", "Current flows in here. The end with no band.", ["no band"]),
    pin("K", "Cathode", "lead", "Current flows out. The end with the band.", ["band"])],
   [part("band", "Cathode band", "The silver band marks the cathode."),
    part("junction", "Metal-semiconductor junction", "A Schottky junction: lower forward drop than a silicon diode, with more leakage when hot.")],
   [["Reverse voltage", "20 V (1N5820)"], ["Forward current", "3.0 A"], ["Forward drop", "0.475 V max (20 V part)"],
    ["Surge", "80 A (8.3 ms half sine)"], ["Package", "DO-201AD"]],
   ["Forward drop is lower than a 1N400x, which saves power, but the reverse leakage is higher and rises with heat.",
    "20 V is the limit: do not use it on a 12 V or 24 V supply without checking the reverse voltage margin.",
    "Keep the leads a few millimetres from the body when bending them."],
   [S("Vishay 1N5820 - 1N5822 datasheet (PDF)", VI + "88526/1n5820.pdf",
      "20 V, 3 A, 0.475 V forward drop (20 V part), 80 A surge, DO-201AD outline (9.5 mm long, 5.3 mm across)")],
   "Body size and lead diameter are from the DO-201AD outline in the Vishay datasheet. Lead spacing and the bend are approximate.",
   "Measure the drop", "drop_1n5820", DIODE_SKETCH,
   wiring=[W("A", "5V"), W("K", "A0"), W("K", "GND_1", via="10 kOhm")],
   interfaces=["Analog"], camera=(16, 22, 34))

# ------------------------------------------------------------------ TEMT6000 SMD ambient light sensor
mk("temt6000", "TEMT6000 ambient light sensor (SMD)", "sensor",
   "A surface-mount ambient light sensor, about 4 x 2 mm. Same idea as the TEPT5600 but for a board that gets SMD parts.",
   '''
   """Vishay TEMT6000X01 ambient light sensor, SMD, 4.0 x 2.0 x 1.05 mm. Units: mm.
   Body and height from the Vishay package drawing (6.541-5053.01-4). Pad centres at +/- 1.225 mm and pad size 1.1 x 0.8 mm
   from the recommended footprint on the same drawing. Emitter on the left, collector on the right."""
   import kit
   kit.start()
   P = kit.palette()
   blk = kit.glass("epoxy_dark", (0.04, 0.04, 0.05), 0.9)
   kit.box("body", 4.0, 2.0, 1.05, 0, 0, 0.45, blk, 0.1)
   kit.box("die", 0.9, 0.9, 0.05, 0, 0, 1.4, P["steel"])
   kit.part_anchor("die", 0, 0, 1.5)
   kit.part_anchor("lens", 0, 0, 1.5)
   for x, nm in ((-1.225, "E"), (1.225, "C")):
       kit.box(f"pad_{nm}", 1.1, 0.8, 0.1, x, 0, 0.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -0.2)
   kit.export()
   ''',
   [pin("E", "Emitter", "lead", "The end on the left side of the body. Goes to the reading pin, and through a resistor to ground.", ["left pad"]),
    pin("C", "Collector", "lead", "The end on the right side. Goes to the positive supply.", ["right pad"])],
   [part("die", "Phototransistor chip", "A silicon NPN chip under the clear window: light turns it on."),
    part("lens", "Window", "The top window of the package, which lets visible light reach the chip.")],
   [["Package", "SMD, 4.0 x 2.0 x 1.05 mm"], ["Collector-emitter voltage", "6 V max"], ["Collector current", "20 mA max"],
    ["Power dissipation", "100 mW"], ["Measurement", "Light current at 20 lx, VCE = 5 V (datasheet test)"]],
   ["It has a polarity: the emitter pad is on the left in the drawing. Reversing the pads makes the reading meaningless.",
    "Solder with a hot-air or reflow process or a fine tip: the pads are about 1 mm wide.",
    "Without a pull-down resistor on the reading pin, the voltage floats in the dark."],
   [S("Vishay TEMT6000X01 datasheet (PDF)", VI + "81579/temt6000.pdf",
      "SMD package drawing 4.0 x 2.0 x 1.05 mm, Emitter and Collector pad labels, recommended pad footprint, 6 V, 20 mA, 100 mW")],
   "Body size, pad positions and pad size are from the Vishay drawing and footprint. The internal chip and window positions are approximate.",
   "Read the light", "temt6000_light", """
   // TEMT6000 wiring: C -> 5V, E -> A0 and E -> GND through 10 kOhm.
   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int light = analogRead(A0);
     Serial.print("light: ");
     Serial.println(light);
     delay(300);
   }
   """,
   wiring=[W("C", "5V"), W("E", "A0"), W("E", "GND_1", via="10 kOhm")],
   interfaces=["Analog"], camera=(28, 22, 34))

# ------------------------------------------------------------------ Bourns 3296 trimmer
mk("bourns-3296", "Bourns 3296 trimmer potentiometer (3/8 in)", "basic",
   "A small square trimmer you set with a screwdriver. Set it once, and it stays put: a fixed voltage divider for calibration.",
   '''
   """Bourns 3296 Square Trimpot, 3/8 in (9.5 mm) square, top adjust (3296W) and side adjust (3296X) styles.
   Units: mm. Three in-line pins at 2.54 mm (the drawing states all pins in-line on 2.54 mm centres). Pin 1 is at the right
   in the front view, pin 3 at the left, from the circled numbers on the drawing. Body height and the adjust screw are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 9.5, 9.5, 4.8, 0, 0, 2.0, kit.mat("body", (0.9, 0.7, 0.2), 0, .4), 0.2)
   kit.cyl("screw", 1.5, 0.8, 0, 0, 6.8, kit.mat("screw", (0.1, 0.1, 0.1), 0, .5), 20)
   kit.part_anchor("wiper_track", 0, 0, 5.0)
   kit.part_anchor("screw", 0, 0, 7.5)
   for x, nm in ((2.54, "P1"), (0.0, "P2"), (-2.54, "P3")):
       kit.box(f"pin_{nm}", 0.5, 0.5, 8.0, x, 0, -4.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -4.5)
   kit.export()
   ''',
   [pin("P1", "Pin 1 (CW end)", "lead", "One end of the track. On the datasheet this is marked 1 and CW (clockwise). Connect it to +5 V.", ["CW end"]),
    pin("P2", "Pin 2 (wiper)", "sig_out", "The sliding contact, the middle pin. Its voltage moves between the two ends as you turn the screw. Read it with analogRead.", ["wiper"], drives_v="vcc"),
    pin("P3", "Pin 3 (CCW end)", "lead", "The other end of the track, marked 3 and CCW. Connect it to ground.", ["CCW end"])],
   [part("wiper_track", "Resistive track", "A cermet track with a wiper that runs along it: turning the screw moves the wiper along the track."),
    part("screw", "Adjust screw", "The slot you turn with a small screwdriver. It is not a knob: set it and leave it.")],
   [["Standard resistance", "10 Ohm to 2 MOhm"], ["Power rating", "0.5 W at 70 C, 0 W at 125 C"], ["Resistance tolerance", "+/- 10 percent"],
    ["Mechanical stops", "Wiper idles at the end of travel"], ["Terminals", "Solderable pins, 2.54 mm in-line"], ["Max voltage", "300 V"]],
   ["It is a trimmer: adjust it with a screwdriver, not like a knob. A 'set and forget' part for calibration.",
    "The wiper is the MIDDLE pin (2). Wiring the end pins to the wrong rail reverses the direction of the reading.",
    "Power is limited to 0.5 W at 70 C: never put it across the supply with no resistor in series with the track."],
   [S("Bourns 3296 trimmer datasheet (PDF)", "https://www.bourns.com/docs/Product-Datasheets/3296.pdf",
      "Pins 1 (CW), 2 (wiper), 3 (CCW) from the drawing and terminal labels; 2.54 mm in-line; 10 Ohm to 2 MOhm; 0.5 W at 70 C")],
   "Pin positions and the pin numbering follow the Bourns drawing and terminal labels. The 9.5 mm square footprint is from the title. The body height and screw are approximate.",
   "Read the trimmer", "trim_3296", """
   // Bourns 3296 wiring: pin 1 (CW) -> 5V, pin 3 (CCW) -> GND, pin 2 (wiper) -> A0.
   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int raw = analogRead(A0);
     float volts = raw * 5.0 / 1023.0;
     Serial.print("wiper: ");
     Serial.print(volts, 2);
     Serial.println(" V");
     delay(300);
   }
   """,
   wiring=[W("P1", "5V"), W("P3", "GND_1"), W("P2", "A0", supply_v=5)],
   interfaces=["Analog"], camera=(30, 26, 44))

# ------------------------------------------------------------------ WIMA MKS2 100 nF film capacitor
mk("wima-mks2-100nf", "100 nF film capacitor (WIMA MKS2, 100 V)", "basic",
   "A plastic film capacitor, 100 nF at 100 V with 5 mm wire spacing. Stable and good for timing or filtering.",
   '''
   """WIMA MKS 2 100 nF (0.1 uF), 100 VDC, PET film, 5 mm pitch (PCM 5), radial. Units: mm.
   Body 7.2 mm long along the lead row, 2.5 mm thick, 6.5 mm high, from the WIMA MKS 2 table (part MKS2D031001A00).
   The wire gauge and the lead length are approximate: the table does not give them."""
   import kit
   kit.start()
   P = kit.palette()
   red = kit.mat("film", (0.75, 0.1, 0.08), 0, .5)
   kit.box("body", 7.2, 2.5, 6.5, 0, 0, 0.0, red, 0.3)
   kit.part_anchor("body", 0, 0, 6.5)
   for x, nm in ((-2.5, "P1"), (2.5, "P2")):
       kit.box(f"lead_{nm}", 0.5, 0.5, 6.0, x, 0, -6.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -6.5)
   kit.export()
   ''',
   [pin("P1", "Lead 1", "lead", "One wire. Either end works: a film capacitor is not polarised.", ["lead 1"]),
    pin("P2", "Lead 2", "lead", "The other wire, 5 mm from lead 1.", ["lead 2"])],
   [part("body", "Film body", "Two metallised polyester films rolled together and sealed in a red plastic case.")],
   [["Capacitance", "100 nF (0.1 uF)"], ["Voltage", "100 VDC (63 VAC)"], ["Lead spacing", "5 mm (PCM 5)"],
    ["Body", "7.2 long x 2.5 thick x 6.5 high mm"], ["Dielectric", "PET (polyester) film"]],
   ["It is not polarised: either wire can go to ground, unlike an electrolytic.",
    "Keep the leads short and the 5 mm spacing right: the drill holes must match or the wire has to bend.",
    "Its 100 V rating is for DC. Do not put it across mains without checking the AC rating (63 VAC)."],
   [S("WIMA MKS 2 datasheet (PDF)", "https://www.wima.de/wp-content/uploads/media/e_WIMA_MKS_2.pdf",
      "100 nF row: 100 VDC/63 VAC (part MKS2D031001A00), W 2.5, H 6.5, L 7.2 mm, PCM 5 mm")],
   "Body size and lead spacing are from the WIMA table. The lead gauge and lead length are approximate.",
   "RC timing", "rc_wima100nf", """
   // A 1 MOhm resistor from D7 charges the 100 nF cap on A0: tau = R x C = 0.1 s.
   // Wiring: lead 1 -> A0 directly and lead 1 -> D7 through 1 MOhm; lead 2 -> GND.
   void setup() {
     Serial.begin(9600);
     pinMode(7, OUTPUT);
   }

   void loop() {
     digitalWrite(7, LOW);
     delay(500);                        // let the capacitor discharge
     digitalWrite(7, HIGH);
     delay(100);                        // one time constant
     int raw = analogRead(A0);
     Serial.print("after 0.1 s: ");
     Serial.print(raw * 5.0 / 1023.0, 2);
     Serial.println(" V (about 3.2 V expected)");
   }
   """,
   wiring=[W("P1", "A0"), W("P1", "D7", via="1 MOhm"), W("P2", "GND_1")],
   interfaces=["Analog", "Digital"], camera=(16, 22, 34))

print("discrete_5 batch written")
