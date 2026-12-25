"""Batch: connectors, motors, LEDs, input devices and cells. Facts checked against each source."""
from common import S, pin, part, kicad, emit, UNO

G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(30, 30, 40), logic=None):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    if logic:
        data["logic_v"] = logic
    emit(cid, build, data, sketch_name, sketch)


# ------------------------------------------------------------------ DC barrel jack
mk("barrel-jack", "DC barrel jack (PJ-102AH)", "power",
   "The round power socket on Arduinos and countless gadgets: a centre pin and an outer sleeve, rated for a 24 V, 5 A supply.",
   '''
   """Same Sky (CUI) PJ-102AH DC power jack, 2.0 mm centre pin. Units: mm. Body size and pin positions approximate."""
   import kit
   kit.start()
   P = kit.palette()
   body = kit.box("body", 9.0, 14.4, 11.0, 0, 0, 0, P["plastic"], 0.4)
   kit.cyl("mouth", 3.2, 0.6, 0, -7.4, 6.5, kit.mat("void", (0.0, 0.0, 0.0), 0, 1), 40, axis="Y")
   kit.cyl("sleeve", 2.75, 3.0, 0, -6.0, 6.5, P["steel"], 40, axis="Y")
   kit.cyl("centre_pin", 1.0, 9.0, 0, -3.0, 6.5, P["gold"], 24, axis="Y")
   kit.part_anchor("centre", 0, -8.5, 6.5)
   kit.part_anchor("sleeve", 0, -8.5, 10.0)
   for nm, x, y in (("TIP", 0, 6.0), ("SLEEVE", 0, 0.0), ("SWITCH", 4.7, 3.0)):
       kit.box(f"tab_{nm}", 3.0 if nm != "SWITCH" else 0.5, 0.5 if nm != "SWITCH" else 3.0, 3.5, x, y, -3.5, P["tin"])
       kit.pin_anchor(nm, x + (4.0 if nm == "SWITCH" else -5.5), y, -4.0)
   kit.export()
   ''',
   [pin("TIP", "Centre pin", "power", "The centre contact, usually positive. Check the plug's polarity symbol: most Arduino-style supplies are centre positive.", ["pin 1"], volts=9.0),
    G("SLEEVE", "Sleeve", "The outer barrel contact, usually ground.", ["pin 2"]),
    pin("SWITCH", "Switch", "lead", "A contact that touches the sleeve until a plug is inserted. Used to switch from a battery to the external supply.", ["pin 3"])],
   [part("centre", "Centre pin (2.0 mm)", "Fits plugs with a 2.0 mm hole. A 2.1 mm plug fits loosely and can flicker."),
    part("sleeve", "Sleeve contact", "A spring that grips the outside of the plug.")],
   [["Centre pin", "2.0 mm"], ["Rating", "24 V DC, 5 A"], ["Life", "5,000 insertions"], ["Orientation", "right angle, through hole"]],
   ["2.0 mm and 2.1 mm plugs look identical. A 2.1 mm plug in a 2.0 mm jack makes poor contact.",
    "Polarity is not universal. Check the symbol on the power supply before plugging it in.",
    "The jack does no regulation; the voltage goes straight to whatever is wired to it."],
   [S("Same Sky (CUI) PJ-102AH datasheet (PDF)", "https://www.sameskydevices.com/product/resource/pj-102ah.pdf", "centre pin size, voltage and current rating, life")],
   "Body size and pin positions are approximate; the 2.0 mm centre pin follows the datasheet.", "Is a plug in?", "jack_detect", """
   // Detect whether a plug is in the jack using its switch contact.
   // Wiring: SWITCH -> D2 (INPUT_PULLUP); SLEEVE -> GND
   // With no plug, the switch touches the sleeve (reads LOW); a plug pushes it away (reads HIGH).

   void setup() {
     pinMode(2, INPUT_PULLUP);
     Serial.begin(9600);
   }

   void loop() {
     Serial.println(digitalRead(2) ? "plug in" : "no plug");
     delay(500);
   }
   """, camera=(40, 30, 30))

# ------------------------------------------------------------------ passive buzzer
mk("passive-buzzer", "Passive buzzer (CEM-1203(42))", "output",
   "A magnetic buzzer with no oscillator inside: you choose the pitch by sending it a square wave, so it can play tunes.",
   '''
   """Same Sky (CUI) CEM-1203(42) magnetic transducer. Units: mm. 12.0 mm diameter x 8.5 mm from the datasheet; pin spacing from KiCad Buzzer_12x9.5RM7.6 (approximate fit)."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("housing", 6.0, 8.5, 0, 0, 0, P["plastic"], 64)
   kit.cyl("top", 5.6, 0.05, 0, 0, 8.5, kit.mat("matte", (0.05, 0.05, 0.05), 0, .9), 64)
   kit.cyl("hole", 1.0, 0.1, 0, 0, 8.45, kit.mat("void", (0, 0, 0), 0, 1), 32)
   kit.text("+", 2.0, 3.8, 0, 8.56, P["silk"])
   kit.part_anchor("hole", 0, 0, 9.8)
   kit.part_anchor("coil", -3.5, 0, 5.0)
   for x, nm, ln in ((3.8, "PLUS", 14.0), (-3.8, "MINUS", 14.0)):
       kit.box(f"lead_{nm}", 0.6, 0.6, ln, x, 0, -ln + 0.3, P["gold"])
       kit.pin_anchor(nm, x, 0, -ln - 1.5)
   kit.export()
   ''',
   [pin("PLUS", "+", "sig_in", "Drive it with a square wave (tone()). Marked + on top.", ["drive"]),
    G("MINUS", "-", "To ground (or the transistor driving it).")],
   [part("hole", "Sound hole", "Sound comes out here."),
    part("coil", "Coil and diaphragm", "A coil pulls a metal diaphragm on every pulse. No electronics inside, so a steady DC level only clicks once.")],
   [["Rated voltage", "3.5 V peak (3 to 5 V)"], ["Current", "35 mA at rated voltage"], ["Resonant frequency", "2,048 Hz (loudest there)"], ["Coil resistance", "42 Ohm typical"], ["Size", "12.0 x 8.5 mm"]],
   ["35 mA is above an Arduino pin's comfortable 20 mA. Use a transistor for full volume, or a series resistor for quieter sound.",
    "It is loudest near 2 kHz; very low notes are faint.",
    "A coil kicks back when switched off. Add a diode across it when driving it with a transistor."],
   [S("Same Sky (CUI) CEM-1203(42) datasheet (PDF)", "https://www.sameskydevices.com/product/resource/cem-1203-42-.pdf", "voltage, current, frequency, coil resistance, dimensions")],
   "Diameter and height follow the datasheet; pin spacing is approximate.", "Play a scale", "scale", """
   // Play a scale on a passive buzzer with tone().
   // Wiring: D8 -> 100 Ohm -> buzzer +; buzzer - -> GND

   const int NOTES[] = {262, 294, 330, 349, 392, 440, 494, 523};

   void setup() {}

   void loop() {
     for (int i = 0; i < 8; i++) { tone(8, NOTES[i], 200); delay(250); }
     delay(1000);
   }
   """, camera=(26, 24, 38))

# ------------------------------------------------------------------ FSR 402
mk("fsr-402", "Force-sensing resistor (FSR 402)", "sensor",
   "A thin pad whose resistance falls as you press it: from over a megaohm untouched to a few kilohms under a firm press.",
   '''
   """Interlink FSR 402: 13 mm round sensing area on a tail, 56 mm overall (Interlink FSR 400 series datasheet). Units: mm. Thickness and tail width approximate."""
   import kit
   kit.start()
   P = kit.palette()
   film = kit.mat("film", (0.75, 0.62, 0.32), 0.1, .45)
   kit.cyl("pad", 9.0, 0.35, 0, 18.5, 0, film, 64)
   kit.cyl("active", 6.5, 0.02, 0, 18.5, 0.35, kit.mat("ink", (0.12, 0.12, 0.12), 0, .6), 64)
   kit.box("tail", 7.0, 35.0, 0.3, 0, -8.0, 0, film)
   for x in (-1.25, 1.25):
       kit.box("trace", 0.7, 33.0, 0.02, x, -7.5, 0.3, P["steel"])
       kit.box("crimp", 1.6, 6.0, 0.8, x, -27.5, 0, P["tin"])
   kit.part_anchor("active", 0, 18.5, 1.5)
   kit.pin_anchor("L1", -1.25, -32.5, 0.5)
   kit.pin_anchor("L2", 1.25, -36.0, 0.5)
   kit.export()
   ''',
   [pin("L1", "Lead 1", "lead", "No polarity. To 5 V.", []), pin("L2", "Lead 2", "lead", "To the analog pin, with a 10 kOhm resistor from there to ground.", [])],
   [part("active", "Sensing area", "Two layers of printed ink pressed together: the harder you press, the more paths there are for current.")],
   [["Sensing area", "13 mm circle"], ["Overall length", "56 mm"], ["Force range", "about 0.2 N to 20 N"], ["Life", "up to 10 million presses"]],
   ["It tells you more or less force, not an accurate weight. For weighing, use a load cell.",
    "Do not solder the tabs directly; the plastic melts. Use a connector or crimp.",
    "The response is far from linear: most of the change happens at light presses."],
   [S("Interlink FSR 400 series datasheet (PDF)", "https://cdn-shop.adafruit.com/datasheets/FSR400Series_PD.pdf", "FSR 402 size, force range, actuation force, life")],
   "Size follows the Interlink datasheet; thickness and tail width are approximate.", "How hard is the press?", "fsr", """
   // FSR 402 in a voltage divider on A0.
   // Wiring: 5V -> FSR -> A0 -> 10 kOhm -> GND

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int v = analogRead(A0);
     const char* how = v < 10 ? "nothing" : v < 200 ? "light touch" : v < 500 ? "squeeze" : v < 800 ? "medium" : "hard";
     Serial.print(v); Serial.print("  "); Serial.println(how);
     delay(100);
   }
   """, interfaces=["Analog"], camera=(20, 60, 50))

# ------------------------------------------------------------------ flex sensor
mk("flex-sensor", "Flex sensor (Spectra Symbol 2.2 in)", "sensor",
   "A strip whose resistance rises as it bends: about 10 kOhm flat, 60 to 110 kOhm bent. Used in data gloves.",
   '''
   """Spectra Symbol flex sensor, stock 2.2 in. Units: mm. Width 6.35 mm from the datasheet; length and thickness approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("strip", 6.35, 56.0, 0.4, 0, 8.0, 0, kit.mat("flex_film", (0.12, 0.12, 0.16), 0.2, .35))
   for k in range(22):
       kit.box("ink", 5.0, 1.3, 0.02, 0, 33.0 - k * 2.3, 0.4, kit.mat("ink_c", (0.25, 0.22, 0.2), 0, .5))
   kit.box("base", 7.5, 8.0, 0.8, 0, -24.0, 0, P["plastic"])
   kit.part_anchor("ink", 0, 10.0, 1.5)
   for x, nm in ((-1.27, "L1"), (1.27, "L2")):
       kit.box(f"pin_{nm}", 0.6, 8.0, 0.4, x, -31.0, 0.2, P["tin"])
       kit.pin_anchor(nm, x, -36.0 - (0 if nm == "L1" else 3.0), 0.5)
   kit.export()
   ''',
   [pin("L1", "Lead 1", "lead", "No polarity. To 5 V.", []), pin("L2", "Lead 2", "lead", "To the analog pin, with a 47 kOhm resistor from there to ground.", [])],
   [part("ink", "Carbon ink", "Bending one way stretches the ink and cracks its conductive paths apart, so resistance rises.")],
   [["Flat resistance", "10 kOhm, +-30 %"], ["Bent resistance", "60 to 110 kOhm"], ["Power", "0.5 W continuous"], ["Width", "6.35 mm"]],
   ["It only senses bending one way (ink on the outside of the curve).",
    "The base near the pins is fragile; tape or glue it down so the joint does not flex.",
    "+-30 % between sensors: calibrate each one flat and fully bent."],
   [S("Spectra Symbol flex sensor datasheet (SparkFun copy, PDF)", "https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/FLEXSENSORREVA1.pdf", "resistance flat and bent, tolerance, power, width")],
   "Width follows the datasheet; length, thickness and the printed pattern are approximate.", "Bend angle", "flex", """
   // Flex sensor in a divider on A0, mapped to a rough bend angle.
   // Wiring: 5V -> flex -> A0 -> 47 kOhm -> GND. Calibrate FLAT and BENT for your sensor.

   const int FLAT = 700, BENT = 420;

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     int v = analogRead(A0);
     int angle = map(constrain(v, BENT, FLAT), FLAT, BENT, 0, 90);
     Serial.print(v); Serial.print("  -> about "); Serial.print(angle); Serial.println(" deg");
     delay(100);
   }
   """, interfaces=["Analog"], camera=(30, 50, 60))

# ------------------------------------------------------------------ MG996R
mk("servo-mg996r", "MG996R servo", "output",
   "The SG90's big metal-geared sibling: about 10 kg.cm of torque for robot arms and steering, at the cost of drawing amps when it works hard.",
   '''
   """TowerPro MG996R servo. Units: mm. 40.7 x 19.7 x 42.9 mm from the datasheet; tabs, horn and cable approximate."""
   import kit
   kit.start()
   P = kit.palette()
   black = kit.mat("servo_black", (0.03, 0.03, 0.035), 0, .5)
   kit.box("case", 40.7, 19.7, 36.0, 0, 0, 0, black, 0.6)
   kit.box("tabs", 54.0, 19.7, 2.5, 0, 0, 27.0, black, 0.4)
   for x in (-24.0, 24.0):
       for y in (-5.0, 5.0):
           kit.cyl("tab_hole", 2.2, 2.6, x, y, 26.95, kit.mat("void", (0, 0, 0), 0, 1), 20)
   kit.cyl("tower", 7.0, 4.0, -10.0, 0, 36.0, black, 48)
   kit.cyl("shaft", 2.9, 2.9, -10.0, 0, 40.0, P["tin"], 24)
   kit.box("horn", 40.0, 7.0, 2.0, -10.0, 0, 42.9 - 2.0, kit.mat("horn", (0.95, 0.95, 0.93), 0, .5), 1.4)
   kit.text("MG996R", 3.0, 6.0, -9.86, 18.0, P["silk"]).rotation_euler[0] = 1.5708
   kit.part_anchor("shaft", -10.0, 0, 45.0)
   kit.part_anchor("gears", 8.0, 0, 37.0)
   cols = {"GND": (0.35, 0.18, 0.08), "VCC": (0.85, 0.08, 0.05), "SIG": (0.95, 0.55, 0.05)}
   for i, (nm, col) in enumerate(cols.items()):
       y = -1.27 + i * 1.27
       kit.cyl(f"wire_{nm}", 0.55, 30.0, 20.35 + 15.0, y, 6.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="X")
   x0 = 20.35 + 32.0
   kit.box("plug", 4.0, 7.6, 2.6, x0, 0, 4.7, P["plastic"], 0.2)
   for i, nm in enumerate(cols):
       kit.pin_anchor(nm, x0 + 4.0, -2.54 + i * 2.54, 6.0)
   kit.part_anchor("plug", x0, 0, 8.5)
   kit.export()
   ''',
   [G("GND", "Brown (GND)", "Ground, shared with the controlling board.", ["brown wire"]),
    pin("VCC", "Red (+)", "power", "4.8 to 6 V (about 7.2 V maximum). From a separate supply that can give 2.5 A.", ["red wire"], accepts=[4.8, 7.2]),
    pin("SIG", "Orange (signal)", "sig_in", "Control pulse, every 20 ms.", ["orange wire"])],
   [part("shaft", "Output shaft", "Metal-geared, taking a 25-tooth horn."),
    part("gears", "Metal gear train", "Brass and steel gears survive loads that strip an SG90."),
    part("plug", "Connector", "Brown, red, orange, 0.1 inch spacing.")],
   [["Torque", "9.4 kgf.cm at 4.8 V, 11 kgf.cm at 6 V"], ["Speed", "0.17 s/60 deg at 4.8 V"], ["Current", "500 mA running, up to 2.5 A stalled (6 V)"], ["Size / weight", "40.7 x 19.7 x 42.9 mm, 55 g"]],
   ["At a stall it draws up to 2.5 A. An Arduino's 5 V pin cannot supply that; use a separate supply and join the grounds.",
    "Several servos starting at once can brown out a supply. Add a large capacitor (470 uF+) across it.",
    "It is a 180 degree servo; driving it past its stops grinds the gears."],
   [S("TowerPro MG996R datasheet (PDF)", "https://www.electronicoscaldas.com/datasheet/MG996R_Tower-Pro.pdf", "torque, speed, voltage, currents, size, weight")],
   "Case size follows the datasheet; tabs, horn, tower and cable are approximate.", "Sweep under load", "sweep_mg996r", """
   // Sweep an MG996R. Power it from its own 5-6 V supply rated for 2.5 A or more.
   // Wiring: orange -> D9, red -> external 5-6 V, brown -> GND (shared with the Arduino)

   #include <Servo.h>

   Servo s;

   void setup() {
     s.attach(9);
   }

   void loop() {
     for (int a = 0; a <= 180; a += 1) { s.write(a); delay(10); }
     for (int a = 180; a >= 0; a -= 1) { s.write(a); delay(10); }
   }
   """, libs=["Servo"], interfaces=["PWM (servo pulse)"], camera=(80, 70, 90),
   wiring=[dict(pin="SIG", to=f"{UNO}:D9"), dict(pin="GND", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ WS2812B
mk("ws2812b", "WS2812B addressable LED", "output",
   "An RGB LED with its own driver chip: chain hundreds on one data wire and set every one to any colour. The LED inside 'NeoPixel' strips.",
   '''
   """Worldsemi WS2812B, 5050 package (5.0 x 5.0 mm). Units: mm. Height and internal layout approximate; pin order from the datasheet."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 5.0, 5.0, 1.0, 0, 0, 0, kit.mat("white_body", (0.92, 0.92, 0.9), 0, .4), 0.1)
   kit.cyl("cup", 1.9, 0.6, 0, 0, 1.0, kit.glass("resin", (0.95, 0.92, 0.85), 0.5), 48)
   kit.box("ic", 1.0, 1.0, 0.1, 0.7, 0.6, 1.02, P["ic"])
   for x, col in ((-0.7, (1, .1, .1)), (-0.7, (.1, 1, .2)), (-0.2, (.15, .3, 1))):
       pass
   kit.box("led_r", 0.4, 0.4, 0.1, -0.7, 0.7, 1.02, kit.mat("r", (1, .1, .1), 0, .3))
   kit.box("led_g", 0.4, 0.4, 0.1, -0.7, 0.0, 1.02, kit.mat("g", (.1, 1, .2), 0, .3))
   kit.box("led_b", 0.4, 0.4, 0.1, -0.7, -0.7, 1.02, kit.mat("b", (.15, .3, 1), 0, .3))
   kit.box("corner_mark", 0.6, 0.6, 0.02, -2.2, -2.2, 1.0, kit.mat("mark", (0.3, 0.3, 0.3), 0, .5))
   kit.part_anchor("driver", 0.7, 0.6, 2.4)
   kit.part_anchor("leds", -0.7, 0.0, 2.4)
   pads = {"VDD": (-2.45, 1.6), "DOUT": (-2.45, -1.6), "VSS": (2.45, -1.6), "DIN": (2.45, 1.6)}
   for nm, (x, y) in pads.items():
       kit.box(f"pad_{nm}", 0.8, 1.0, 0.1, x, y, -0.05, P["tin"])
       kit.pin_anchor(nm, x + (-2.6 if x < 0 else 2.6), y, 0.3)
   kit.export()
   ''',
   [pin("VDD", "VDD", "power", "Supply, 3.5 to 5.3 V. Each LED can draw up to about 60 mA at full white.", ["pin 1"], accepts=[3.5, 5.3]),
    pin("DOUT", "DOUT", "sig_out", "Data out: passes the rest of the colours on to the next LED's DIN.", ["pin 2"], drives_v="vcc"),
    G("VSS", "VSS", "Ground.", ["pin 3"]),
    pin("DIN", "DIN", "sig_in", "Data in, 800 kHz. A high must reach 0.7 x VDD: 3.5 V when the LED runs on 5 V.", ["pin 4"], min_high_v=3.5)],
   [part("driver", "Driver chip", "Takes the first 24 bits it receives as its own colour and passes everything after that down the chain."),
    part("leds", "Red, green and blue LEDs", "Each colour gets 256 PWM levels: 16.7 million colours in total.")],
   [["Package", "5050 (5.0 x 5.0 mm)"], ["Supply", "3.5 to 5.3 V"], ["Data", "one wire, 800 kbps"], ["Colour depth", "24 bit"], ["Input high", "0.7 x VDD"]],
   ["A 3.3 V board's data signal is below the 3.5 V needed when the LEDs run on 5 V. It often works, then fails randomly. Use a level shifter (74AHCT125).",
    "60 LEDs at full white can draw 3.6 A. Power strips from a proper 5 V supply, not the Arduino.",
    "Add a 300-500 Ohm resistor in the data line and a 1000 uF capacitor across the supply at the strip.",
    "Data only flows one way: DIN to DOUT, following the arrows on the strip."],
   [S("Worldsemi WS2812B datasheet (Adafruit copy, PDF)", "https://cdn-shop.adafruit.com/datasheets/WS2812B.pdf", "pinout, supply range, data rate, input thresholds, package")],
   "The 5.0 x 5.0 mm footprint and pin order follow the datasheet; height and internal layout are approximate.", "A rainbow", "rainbow", """
   // A rainbow on a strip of WS2812B LEDs.
   // Wiring: DIN <- 330 Ohm <- D6; VDD -> 5 V supply; VSS -> GND (shared with the Arduino)
   // Library: Adafruit NeoPixel

   #include <Adafruit_NeoPixel.h>

   const int N = 30;
   Adafruit_NeoPixel strip(N, 6, NEO_GRB + NEO_KHZ800);

   void setup() {
     strip.begin();
     strip.setBrightness(60);         // keeps current (and heat) down
   }

   void loop() {
     static uint16_t hue = 0;
     for (int i = 0; i < N; i++) strip.setPixelColor(i, strip.ColorHSV(hue + i * 65536L / N));
     strip.show();
     hue += 256;
     delay(20);
   }
   """, libs=["Adafruit NeoPixel"], interfaces=["One-wire LED data"], camera=(8, 12, 9),
   wiring=[dict(pin="DIN", to=f"{UNO}:D6"), dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ rotary encoder
mk("rotary-encoder", "Rotary encoder (Bourns PEC11R)", "sensor",
   "A knob that turns forever in clicks. Two offset switches inside tell you which way it turned, and pressing it is a button.",
   '''
   """Bourns PEC11R 12 mm incremental encoder with push switch. Units: mm. Body, shaft and pin positions approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 12.4, 13.4, 6.5, 0, 0, 0, P["steel"], 0.3)
   kit.box("base", 12.4, 13.4, 1.2, 0, 0, 0, P["plastic"])
   kit.cyl("bushing", 3.5, 5.0, 0, 0, 6.5, P["steel"], 48)
   kit.cyl("shaft", 3.0, 10.0, 0, 0, 11.5, kit.mat("knurl", (0.7, 0.7, 0.72), 0.9, .4), 32)
   kit.box("flat", 6.2, 1.0, 7.0, 0, 2.5, 14.5, kit.mat("void", (0.0, 0.0, 0.0), 0, 1))
   kit.part_anchor("shaft", 0, 0, 22.5)
   kit.part_anchor("contacts", 6.6, 0, 3.0)
   for x, nm in ((-2.5, "A"), (0.0, "C"), (2.5, "B")):
       kit.box(f"pin_{nm}", 0.8, 0.3, 4.0, x, -7.5, -4.0, P["tin"])
       kit.pin_anchor(nm, x, -10.0 - (3.0 if nm == "C" else 0), -4.0)
   for x, nm in ((-2.5, "SW1"), (2.5, "SW2")):
       kit.box(f"pin_{nm}", 0.8, 0.3, 4.0, x, 7.0, -4.0, P["tin"])
       kit.pin_anchor(nm, x, 10.0, -4.0)
   kit.export()
   ''',
   [pin("A", "A", "lead", "Quadrature output A: a switch to C that opens and closes as you turn. Use INPUT_PULLUP.", ["encoder"]),
    pin("C", "C (common)", "lead", "Common for A and B: to ground.", ["encoder"]),
    pin("B", "B", "lead", "Quadrature output B, a quarter-step behind or ahead of A depending on direction.", ["encoder"]),
    pin("SW1", "Switch", "lead", "Push switch, one side. Pressing the shaft connects SW1 and SW2.", ["push"]),
    pin("SW2", "Switch", "lead", "Push switch, other side.", ["push"])],
   [part("shaft", "Shaft", "Turns endlessly, with detents you can feel (12, 18 or 24 per turn by model)."),
    part("contacts", "Contacts", "Two wipers on a slotted disc make A and B: the order they change in gives the direction.")],
   [["Pulses", "12, 18 or 24 per turn (by model)"], ["Contact rating", "10 mA at 5 V DC"], ["Push switch", "optional"], ["Example part", "Bourns PEC11R"]],
   ["The contacts bounce. Read on interrupts with a short debounce, or add 10 nF capacitors to ground on A and B.",
    "Some encoders give one full pulse per detent, others half; check yours.",
    "It is a mechanical switch, not a potentiometer: it has no absolute position."],
   [S("Bourns PEC11R datasheet (PDF)", "https://www.bourns.com/docs/product-datasheets/pec11r.pdf", "pulses and detents, contact rating, push switch")],
   "Body, shaft and pin positions are approximate.", "Count clicks", "encoder", """
   // Count rotary encoder steps and print direction; the push switch resets the count.
   // Wiring: A -> D2, B -> D3, C -> GND, SW1 -> D4, SW2 -> GND (all INPUT_PULLUP)

   volatile long count = 0;

   void onA() {
     if (digitalRead(2) == digitalRead(3)) count--; else count++;
   }

   void setup() {
     pinMode(2, INPUT_PULLUP); pinMode(3, INPUT_PULLUP); pinMode(4, INPUT_PULLUP);
     attachInterrupt(digitalPinToInterrupt(2), onA, CHANGE);
     Serial.begin(9600);
   }

   void loop() {
     static long last = 0;
     if (!digitalRead(4)) count = 0;
     if (count != last) { Serial.println(count); last = count; }
   }
   """, interfaces=["Quadrature"], camera=(30, 34, 44),
   wiring=[dict(pin="A", to=f"{UNO}:D2"), dict(pin="B", to=f"{UNO}:D3"), dict(pin="C", to=f"{UNO}:GND_1"), dict(pin="SW1", to=f"{UNO}:D4"), dict(pin="SW2", to=f"{UNO}:GND_2")])

# ------------------------------------------------------------------ 18650
mk("battery-18650", "18650 Li-ion cell (NCR18650B)", "power",
   "The cylindrical lithium-ion cell inside laptop packs, power banks and Teslas: 18 mm wide, 65 mm long, about 3.4 Ah at 3.6 V.",
   '''
   """Panasonic NCR18650B 18650 cell. Units: mm. Standard 18650 size (18 mm diameter, 65 mm length); terminal details approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("can", 9.0, 65.0, 0, 0, 0, kit.mat("wrap", (0.05, 0.35, 0.55), 0, .4), 64, axis="X")
   kit.cyl("plus_cap", 3.5, 1.2, 33.1, 0, 0, P["steel"], 48, axis="X")
   kit.cyl("minus_end", 8.7, 0.3, -32.65, 0, 0, P["steel"], 64, axis="X")
   kit.cyl("ring", 8.9, 0.8, 31.0, 0, 0, kit.mat("insulator", (0.9, 0.9, 0.88), 0, .5), 64, axis="X")
   t = kit.text("NCR18650B  3.6V", 3.0, 0, -9.05, 0, P["silk"]); t.rotation_euler[0] = 1.5708
   kit.part_anchor("jelly", 0, 0, 10.5)
   kit.pin_anchor("PLUS", 36.5, 0, 4.0)
   kit.pin_anchor("MINUS", -36.0, 0, 4.0)
   kit.export()
   ''',
   [pin("PLUS", "+ (button end)", "power", "Positive terminal, 4.2 V full to about 2.5 V empty.", ["4.2 V full"], volts=3.7),
    G("MINUS", "- (flat end)", "Negative terminal.")],
   [part("jelly", "Electrode roll", "Long strips of cathode, separator and anode rolled up tight: a lot of energy in a small can.")],
   [["Nominal voltage", "3.6 V"], ["Capacity", "3,350 mAh typical (3,250 min)"], ["Charge", "CC-CV to 4.20 V"], ["Discharge cut-off", "2.50 V"], ["Size", "18 x 65 mm"]],
   ["Never charge it without a proper Li-ion charger (CC-CV to 4.2 V) such as a TP4056 board with protection.",
    "Discharging below about 2.5 V damages it; use protected cells or a protection circuit.",
    "A short circuit can deliver tens of amps and start a fire. Do not carry loose cells in a pocket with coins or keys.",
    "Its 3.0 to 4.2 V range is too low for 5 V parts and too high for 3.3 V ones without a regulator."],
   [S("Panasonic NCR18650B datasheet (PDF)", "https://www.batteryspace.com/prod-specs/NCR18650B.pdf", "nominal voltage, capacity, charge voltage, cut-off")],
   "Standard 18650 size; wrapper colour, label and terminal details are illustrative.", "Battery voltage monitor", "battery_monitor", """
   // Read a Li-ion cell's voltage on A0 and estimate its charge.
   // Wiring: cell + -> 100 kOhm -> A0 -> 100 kOhm -> GND; cell - -> GND
   // The divider halves the voltage so 4.2 V reads as 2.1 V.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0 * 2.0;
     int pct = constrain((int)((v - 3.0) / (4.2 - 3.0) * 100), 0, 100);
     Serial.print(v, 2); Serial.print(" V  ~"); Serial.print(pct); Serial.println(" %");
     delay(2000);
   }
   """, camera=(40, 50, 70))

# ------------------------------------------------------------------ CR2032
mk("battery-cr2032", "CR2032 coin cell", "power",
   "A 3 V lithium coin cell: 20 mm across, 3.2 mm thick, about 225 mAh. Runs clocks, remotes and low-power sensors for months.",
   '''
   """Panasonic CR2032 lithium coin cell. Units: mm. 20.0 mm diameter x 3.2 mm (max) from the Panasonic datasheet."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("can", 10.0, 2.7, 0, 0, 0, P["steel"], 96)
   kit.cyl("lip", 9.2, 0.5, 0, 0, 2.7, P["steel"], 96)
   kit.cyl("gasket", 8.6, 0.4, 0, 0, -0.3, P["plastic"], 96)
   kit.cyl("minus", 8.2, 0.2, 0, 0, -0.5, P["tin"], 96)
   kit.text("CR2032", 3.0, 0, 1.5, 3.21, kit.mat("ink", (0.25, 0.25, 0.25), 0, .5))
   kit.text("3V  +", 2.4, 0, -2.5, 3.21, kit.mat("ink", (0.25, 0.25, 0.25), 0, .5))
   kit.part_anchor("cell", 0, 0, 5.0)
   kit.pin_anchor("PLUS", 7.0, 6.0, 3.4)
   kit.pin_anchor("MINUS", -7.0, -6.0, -0.6)
   kit.export()
   ''',
   [pin("PLUS", "+ (flat face with text)", "power", "Positive: the large flat face, which wraps around the side.", ["3 V"], volts=3.0),
    G("MINUS", "- (small face)", "Negative: the smaller raised face on the bottom.")],
   [part("cell", "Lithium / manganese dioxide cell", "Non-rechargeable chemistry that holds charge for years on the shelf.")],
   [["Voltage", "3 V nominal"], ["Capacity", "225 mAh (at 0.2 mA continuous)"], ["Size", "20.0 mm diameter, 3.2 mm max"], ["Weight", "about 2.8 g"]],
   ["It is designed for tiny currents. Pulling 20 mA or more (an LED, a radio burst) makes the voltage sag and wastes capacity.",
    "It is not rechargeable. Never try to charge it.",
    "Keep them away from children: a swallowed coin cell causes serious internal burns within hours."],
   [S("Panasonic CR2032 datasheet (PDF)", "https://energy.panasonic.com/dam/master/pdf/en/datasheet/lithium/CR2032_Datasheet_EN.pdf", "voltage, capacity, dimensions, weight")],
   "Size follows the Panasonic datasheet; the marking is illustrative.", "Is the coin cell still good?", "coin_check", """
   // Check a CR2032 under a light load.
   // Wiring: cell + -> A0 and -> 10 kOhm -> GND (a small test load); cell - -> GND

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.print(v, 2);
     Serial.println(v > 2.8 ? " V  good" : v > 2.5 ? " V  getting low" : " V  replace it");
     delay(2000);
   }
   """, camera=(20, 30, 26))

# ------------------------------------------------------------------ 28BYJ-48
mk("stepper-28byj48", "28BYJ-48 stepper motor", "output",
   "A cheap 5 V geared stepper that moves in tiny exact steps: about 4,000 half-steps per turn of its output shaft. Usually sold with a ULN2003 board.",
   '''
   """Kiatronics 28BYJ-48 5 V geared stepper. Units: mm. 28 mm body diameter (the '28' in the name); other dimensions approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("body", 14.0, 19.0, 0, 0, 0, P["steel"], 96)
   kit.cyl("cap", 14.0, 0.6, 0, 0, 19.0, P["tin"], 96)
   kit.box("ears", 42.0, 7.0, 0.8, 0, 0, 18.4, P["steel"])
   for x in (-17.5, 17.5):
       kit.cyl("ear_hole", 2.1, 0.9, x, 0, 18.35, kit.mat("void", (0, 0, 0), 0, 1), 24)
   kit.cyl("boss", 4.5, 1.5, 0, -8.0, 19.6, P["steel"], 48)
   kit.cyl("shaft", 2.5, 8.0, 0, -8.0, 21.1, P["tin"], 32)
   kit.box("shaft_flats", 3.0, 5.2, 6.0, 0, -8.0, 23.1, P["tin"])
   kit.box("wire_box", 14.0, 6.0, 16.0, 0, 15.0, 1.5, kit.mat("blue_cover", (0.1, 0.3, 0.8), 0, .5), 0.5)
   kit.part_anchor("shaft", 0, -8.0, 30.0)
   kit.part_anchor("gears", 6.0, 3.0, 20.5)
   cols = [("BLUE", (0.1, 0.3, 0.9)), ("PINK", (0.95, 0.5, 0.7)), ("YELLOW", (0.95, 0.85, 0.1)), ("ORANGE", (0.95, 0.5, 0.05)), ("RED", (0.85, 0.08, 0.05))]
   for i, (nm, col) in enumerate(cols):
       x = -5.08 + i * 2.54
       kit.cyl(f"wire_{nm}", 0.5, 26.0, x, 18.0 + 13.0, 6.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="Y")
       kit.pin_anchor(nm, x, 46.0 + (0 if i % 2 == 0 else 3.5), 6.0)
   kit.box("plug", 14.0, 4.0, 3.0, 0, 44.0, 4.5, kit.mat("white_plug", (0.9, 0.9, 0.88), 0, .5))
   kit.export()
   ''',
   [pin("BLUE", "Blue (coil A)", "lead", "Coil end, to ULN2003 OUT1 (IN1).", ["coil"]),
    pin("PINK", "Pink (coil B)", "lead", "Coil end, to OUT2.", ["coil"]),
    pin("YELLOW", "Yellow (coil C)", "lead", "Coil end, to OUT3.", ["coil"]),
    pin("ORANGE", "Orange (coil D)", "lead", "Coil end, to OUT4.", ["coil"]),
    pin("RED", "Red (common)", "power", "Centre tap of all coils: to +5 V.", ["common"], accepts=[4.5, 5.5])],
   [part("shaft", "Output shaft", "Two flats for a coupling; turns slowly but strongly thanks to the gearbox."),
    part("gears", "Gearbox (about 64:1)", "The motor itself takes 64 half-steps per turn; the gears multiply that to about 4,076 at the output. The exact ratio is not a round 64.")],
   [["Rated voltage", "5 V DC"], ["Phases", "4 (unipolar, 5 wires)"], ["Stride angle", "5.625 deg / 64"], ["Gear ratio", "1/64 (nominal)"], ["Coil resistance", "50 Ohm"]],
   ["The red wire is the common supply, not a signal. The four coloured wires go to the driver.",
    "It is slow: around 10-15 RPM at most before it starts skipping steps.",
    "Each coil draws about 100 mA at 5 V, so drive it through a ULN2003, never straight from Arduino pins.",
    "The gear ratio is close to, but not exactly, 64:1. Long moves drift slightly from the step count."],
   [S("Kiatronics 28BYJ-48 datasheet (PDF)", "https://microcontroller-course.web.cern.ch/Project_Material/resources/stepd-01-data-sheet-1143075.pdf", "voltage, phases, stride angle, gear ratio, coil resistance")],
   "The 28 mm body follows the part name and datasheet; the rest of the geometry and the wire colours' positions are approximate.", "One turn with the Stepper library", "turn", """
   // One output-shaft turn of a 28BYJ-48 through a ULN2003 board.
   // Wiring: ULN2003 IN1..IN4 -> D8..D11, motor plug into the board, board + -> 5 V, - -> GND

   #include <Stepper.h>

   const int STEPS_PER_REV = 2048;        // full steps, nominal
   Stepper motor(STEPS_PER_REV, 8, 10, 9, 11);   // IN1, IN3, IN2, IN4 order for this motor

   void setup() {
     motor.setSpeed(10);                  // RPM
   }

   void loop() {
     motor.step(STEPS_PER_REV);
     delay(1000);
     motor.step(-STEPS_PER_REV);
     delay(1000);
   }
   """, libs=["Stepper"], camera=(60, 70, 70))

# ------------------------------------------------------------------ DHT11
mk("dht11", "DHT11 temperature and humidity sensor", "sensor",
   "The DHT22's cheaper, blue sibling: same single-wire protocol, but whole degrees and 5 % humidity steps.",
   '''
   """Aosong DHT11. Units: mm. Body 15.5 x 12 x 5.5 mm with 4 pins at 0.1 in (Adafruit DHT guide). Grille pattern approximate."""
   import kit
   kit.start()
   P = kit.palette()
   blue = kit.mat("dht11_blue", (0.15, 0.4, 0.8), 0, .5)
   W, H, D = 12.0, 15.5, 5.5
   kit.box("body", W, H, D, 0, 0, 0, blue, 0.35)
   for r in range(5):
       for c in range(3):
           kit.box("slot", 2.2, 1.3, 0.2, -3.0 + c * 3.0, 4.8 - r * 2.3, D - 0.15, P["plastic"], 0.1)
   kit.part_anchor("sensor", 0, 1.5, D + 1.0)
   for i, nm in enumerate(["VDD", "DATA", "NC", "GND"]):
       x = -3.81 + i * 2.54
       kit.box(f"pin_{nm}", 0.6, 9.0, 0.25, x, -H / 2 - 4.5, 1.5, P["tin"])
       kit.pin_anchor(nm, x, -H / 2 - (11.5 if i % 2 == 0 else 15.0), 1.6)
   kit.export()
   ''',
   [pin("VDD", "VDD", "power", "Supply, 3 to 5 V.", ["pin 1"], accepts=[3.0, 5.5]),
    pin("DATA", "DATA", "io", "Single-wire data; needs a pull-up resistor to VDD. 10 kOhm is the value Adafruit's DHT guide gives; the example wiring adds it.", ["pin 2"], drives_v=0),
    pin("NC", "NC", "nc", "Not connected.", ["pin 3"]),
    G("GND", "GND", "Ground.", ["pin 4"])],
   [part("sensor", "Sensing element", "A resistive humidity sensor and a thermistor, read by a small chip.")],
   [["Supply", "3 to 5 V"], ["Humidity", "20 to 80 %, +-5 %"], ["Temperature", "0 to 50 C, +-2 C"], ["Rate", "1 reading per second"], ["Body", "15.5 x 12 x 5.5 mm"]],
   ["Below 0 C it simply cannot measure. Use a DHT22 or a digital sensor for outdoors.",
    "Resolution is whole degrees, so readings look 'stuck' even when the room changes a little.",
    "Set the library to DHT11; DHT22 settings give nonsense values."],
   [S("Adafruit: DHT11, DHT22 and AM2302 sensors", "https://learn.adafruit.com/dht", "supply, ranges, accuracy, rate, body size, pin pitch, 10 kOhm pull-up (Connecting page)")],
   "Body size and pin pitch follow the Adafruit guide; the grille pattern is approximate.", "Temperature and humidity", "read_dht11", """
   // DHT11 on an Uno, one reading per second.
   // Wiring: VDD -> 5V, DATA -> D2 (10 kOhm to 5V), GND -> GND
   // Libraries: DHT sensor library, Adafruit Unified Sensor

   #include <DHT.h>

   DHT dht(2, DHT11);

   void setup() {
     Serial.begin(9600);
     dht.begin();
   }

   void loop() {
     float h = dht.readHumidity(), t = dht.readTemperature();
     if (isnan(h) || isnan(t)) Serial.println("read failed");
     else { Serial.print(t, 0); Serial.print(" C  "); Serial.print(h, 0); Serial.println(" %RH"); }
     delay(1000);
   }
   """, libs=["DHT sensor library", "Adafruit Unified Sensor"], interfaces=["Single-wire (Aosong protocol)"], camera=(26, 46, 50),
   wiring=[dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="DATA", to=f"{UNO}:D2"), dict(pin="GND", to=f"{UNO}:GND_1"),
           dict(pin="DATA", to=f"{UNO}:5V", via="10 kOhm")])

# ------------------------------------------------------------------ solenoid
mk("solenoid-12v", "Push-pull solenoid (12 V)", "output",
   "A coil that yanks a steel plunger in when powered: for door latches, kickers and mechanical buttons-pressers.",
   '''
   """Adafruit 412 push-pull solenoid. Units: mm. Frame and plunger dimensions approximate; 5.5 mm throw from Adafruit's product page."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("frame", 20.0, 13.0, 12.0, 0, 0, 0, P["steel"], 0.3)
   kit.cyl("coil", 5.8, 18.0, 0, 0, 6.0, kit.mat("coil_tape", (0.85, 0.65, 0.2), 0, .45), 48, axis="X")
   kit.cyl("plunger", 2.5, 30.0, 6.0, 0, 6.0, P["tin"], 32, axis="X")
   kit.cyl("collar", 4.0, 1.5, 21.75, 0, 6.0, P["steel"], 32, axis="X")
   kit.part_anchor("plunger", 20.0, 0, 11.0)
   kit.part_anchor("coil", 0, 0, 14.0)
   kit.cyl("wire_red", 0.5, 30.0, -10.0, 3.0, 3.0, kit.mat("red", (0.85, 0.08, 0.05), 0, .5), 12, axis="Y")
   kit.cyl("wire_blk", 0.5, 30.0, -10.0, 4.5, 3.0, P["plastic"], 12, axis="Y")
   kit.pin_anchor("L1", -10.0, 19.0, 3.0)
   kit.pin_anchor("L2", -10.0, 23.0, 5.0)
   kit.export()
   ''',
   [pin("L1", "Coil lead", "lead", "One coil wire (no polarity). To +12 V.", []),
    pin("L2", "Coil lead", "lead", "Other coil wire, to the MOSFET's drain (low-side switch).", [])],
   [part("plunger", "Plunger", "Pulled in when the coil is on; a spring pushes it back out when off. Push or pull, depending on which end you use."),
    part("coil", "Coil", "About 40 Ohm: 12 V / 40 Ohm = 300 mA.")],
   [["Voltage", "12 V DC (weaker and slower at lower voltage)"], ["Current", "about 300 mA"], ["Coil resistance", "40 Ohm"], ["Throw", "5.5 mm"], ["Weight", "39 g"]],
   ["300 mA at 12 V needs a transistor or MOSFET; an Arduino pin cannot drive it.",
    "A flyback diode across the coil is mandatory: switching it off throws a big voltage spike.",
    "Left on for a long time it gets hot. Pulse it, or drop the voltage once it has pulled in."],
   [S("Adafruit 412: lock-style solenoid product page", "https://www.adafruit.com/product/412", "voltage, current, coil resistance, throw, force, weight")],
   "Frame, coil and plunger dimensions are approximate; electrical values follow Adafruit's product page.", "Pulse the solenoid", "solenoid", """
   // Pulse a 12 V solenoid through a logic-level MOSFET.
   // Wiring: D9 -> 220 Ohm -> IRLZ44N gate (10 kOhm gate to GND); source -> GND;
   //         drain -> solenoid -> +12 V; 1N4007 across the solenoid (band to +12 V)

   void setup() {
     pinMode(9, OUTPUT);
   }

   void loop() {
     digitalWrite(9, HIGH); delay(150);      // short pulse: enough to pull in
     digitalWrite(9, LOW);  delay(1500);
   }
   """, camera=(60, 40, 60))
print("electromech batch written")
