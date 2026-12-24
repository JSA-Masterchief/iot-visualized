"""Batch: crimp connectors, a 5 mm terminal block, a 40 mm speaker, a piezo disc, a vibration motor,
AA and 9 V alkaline cells, a 5x20 mm fuse and a 100 nF radial ceramic capacitor.
Sizes, pitches and ratings are quoted from each manufacturer's datasheet; geometry notes say what is approximate."""
from common import S, pin, part, kicad, emit, UNO

JST = "https://www.jst-mfg.com/product/pdf/eng/"
SAME = "https://www.sameskydevices.com/product/resource/"
ENERGIZER = "https://data.energizer.com/pdfs/"
VI = "https://www.vishay.com/docs/"
G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


# ------------------------------------------------------------------ JST XH 2-pin header
mk("jst-xh-2pin", "JST XH 2-pin connector (2.5 mm)", "basic",
   "A small locking-style 2-pin connector with 2.5 mm pitch, common on LiPo chargers, servos and fan leads. The wires crimp on; nothing is soldered.",
   '''
   """JST B2B-XH-A style 2-pin board header, 2.5 mm pitch. Units: mm. Pitch and 9.8 mm mounting height from the JST XH
   datasheet; housing width, depth and the pin tails are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("housing", 7.5, 5.0, 9.8, 0, 0, 0, kit.mat("housing", (0.95, 0.95, 0.92), 0, .55), 0.2)
   kit.part_anchor("housing", 0, 0, 9.8)
   for x, nm in ((-1.25, "P1"), (1.25, "P2")):
       kit.box(f"pin_{nm}", 0.64, 0.64, 13.0, x, 0, -3.2, P["tin"])
       kit.pin_anchor(nm, x, 0, -4.6)
   kit.export()
   ''',
   [pin("P1", "Pin 1", "lead", "One contact. The wire crimps to a JST crimp terminal that slides into the housing.", ["pin 1"]),
    pin("P2", "Pin 2", "lead", "The other contact, 2.5 mm from pin 1.", ["pin 2"])],
   [part("housing", "Plastic housing", "The housing sets the 2.5 mm pitch and keeps the two terminals apart.")],
   [["Pitch", "2.5 mm"], ["Mounting height", "9.8 mm"], ["Current rating", "3 A AC/DC (AWG 22 wire)"], ["Terminal style", "crimp, disconnectable"]],
   ["It is 2.5 mm, not the 2.54 mm (0.1 in) of a breadboard: it will not fit a breadboard or a 0.1 in header.",
    "The wires are crimped, not soldered. You need the JST crimp terminals and a crimp tool; a loose crimp is the usual failure.",
    "A JST XH and a JST PH look similar but have different pitch (2.5 vs 2.0 mm): check before you buy the wires."],
   [S("JST XH series datasheet (PDF)", JST + "eXH.pdf", "2.5 mm pitch, 9.8 mm height, 3 A rating, crimp style")],
   "Pitch and mounting height from the JST datasheet; housing width, depth and pin-tail geometry are approximate.",
   "Read a 2-pin sensor", "xh_read", """
   // Read a 2-wire sensor (or a voltage) on a JST XH connector.
   // Wiring: JST pin 1 -> GND, JST pin 2 -> A0 (use the pin order on your own cable)

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.print(v, 2);
     Serial.println(" V");
     delay(500);
   }
   """, camera=(16, 22, 34),
   wiring=[dict(pin="P1", to=f"{UNO}:GND_1"), dict(pin="P2", to=f"{UNO}:A0")])

# ------------------------------------------------------------------ JST PH 2-pin
mk("jst-ph-2pin", "JST PH 2-pin connector (2.0 mm)", "basic",
   "A tiny 2-pin crimp connector with 2.0 mm pitch, used on small LiPo batteries and compact modules.",
   '''
   """JST B2B-PH-K-S style 2-pin board header, 2.0 mm pitch. Units: mm. Pitch from the JST PH datasheet; the housing
   size and the pin tails are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("housing", 6.0, 4.6, 6.0, 0, 0, 0, kit.mat("housing", (0.95, 0.95, 0.92), 0, .55), 0.2)
   kit.part_anchor("housing", 0, 0, 6.0)
   for x, nm in ((-1.0, "P1"), (1.0, "P2")):
       kit.box(f"pin_{nm}", 0.5, 0.5, 9.0, x, 0, -2.2, P["tin"])
       kit.pin_anchor(nm, x, 0, -3.6)
   kit.export()
   ''',
   [pin("P1", "Pin 1", "lead", "One contact on the crimp terminal row.", ["pin 1"]),
    pin("P2", "Pin 2", "lead", "The other contact, 2.0 mm away.", ["pin 2"])],
   [part("housing", "Plastic housing", "The housing sets the 2.0 mm pitch and holds the terminals.")],
   [["Pitch", "2.0 mm"], ["Terminal style", "crimp, disconnectable"]],
   ["2.0 mm pitch: not the same as the 2.5 mm JST XH, and the two do not mate.",
    "The wires crimp on: you need crimp terminals for the PH series and a crimp tool to make a reliable connection.",
    "The housing is small: check the pin count from the number of cavities before you order."],
   [S("JST PH series datasheet (PDF)", JST + "ePH.pdf", "2.0 mm pitch, crimp style")],
   "Pitch from the JST datasheet; housing size, pin tails and the body height are approximate.",
   "Read a 2-pin sensor", "ph_read", """
   // Read a voltage on a JST PH 2-pin connector.
   // Wiring: JST pin 1 -> GND, JST pin 2 -> A0

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.print(v, 2);
     Serial.println(" V");
     delay(500);
   }
   """, camera=(16, 22, 34),
   wiring=[dict(pin="P1", to=f"{UNO}:GND_1"), dict(pin="P2", to=f"{UNO}:A0")])

# ------------------------------------------------------------------ TB001-500 terminal block (2 poles)
mk("terminal-block-5mm", "5 mm screw terminal block (2 poles)", "basic",
   "A two-way screw terminal for bringing mains-free wires onto a board: loosen a screw, put the wire in, tighten.",
   '''
   """Same Sky TB001-500 series 5.0 mm pitch screw terminal, 2 poles. Units: mm. Pitch from the datasheet; the body and screw
   sizes are approximate, and the pins are shown as straight board pins."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 10.0, 8.0, 8.0, 0, 0, 0, kit.mat("body", (0.1, 0.4, 0.75), 0, .5), 0.2)
   for x, nm in ((-2.5, "P1"), (2.5, "P2")):
       kit.cyl(f"screw_{nm}", 1.0, 1.5, x, 0, 8.0, P["steel"], 24)
       kit.cyl(f"hole_{nm}", 1.8, 0.6, x, 0, 8.0, P["tin"], 24, axis="Z")
       kit.box(f"pin_{nm}", 0.8, 0.8, 9.0, x, 0, -9.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -10.5)
   kit.part_anchor("body", 0, 0, 4.0)
   kit.export()
   ''',
   [pin("P1", "Pole 1", "lead", "Screw terminal, pole 1. Strip the wire to the length the datasheet shows, and tighten the screw.", ["pole 1"]),
    pin("P2", "Pole 2", "lead", "Screw terminal, pole 2, 5 mm from pole 1.", ["pole 2"])],
   [part("body", "Plastic housing", "The housing carries the screw clamps; each pole is a separate clamp.")],
   [["Pitch", "5.0 mm"], ["Poles", "2 to 24 (2- and 3-pole modules can be combined)"], ["Approvals", "UL and CE"]],
   ["5.0 mm pitch: it will not fit a 2.54 mm breadboard or header.",
    "A loose screw is a heater: tighten it fully, and check it after the first few days of use.",
    "Count poles, not wires, when you order: the series is built from 2 and 3 pole modules."],
   [S("Same Sky (CUI) TB001-500 terminal block datasheet (PDF)", SAME + "tb001-500.pdf", "5.0 mm pitch, 2-24 poles, UL and CE")],
   "Pitch and pole range from the datasheet; body, screw head and pin sizes are approximate.",
   "Switch a load", "terminal_check", """
   // A screw terminal is only a connection: use it with a sensor or a load.
   // Wiring: pole 1 -> GND, pole 2 -> A0 (through a 10 kOhm resistor to 5V for a switch)

   void setup() {
     Serial.begin(9600);
     pinMode(A0, INPUT);
   }

   void loop() {
     int v = analogRead(A0);
     Serial.println(v > 512 ? "closed to 5V" : "open or low");
     delay(300);
   }
   """, camera=(20, 22, 34),
   wiring=[dict(pin="P1", to=f"{UNO}:GND_1"), dict(pin="P2", to=f"{UNO}:A0")])

# ------------------------------------------------------------------ 40 mm speaker
mk("speaker-40mm-8ohm", "40 mm speaker (8 ohm, 0.5 W)", "output",
   "A round 40 mm speaker with a neodymium magnet: a real sound source for tones and simple audio from an amplifier.",
   '''
   """Same Sky CLS0402MA-1 40 mm round speaker. Units: mm. 40 mm diameter and 5.3 mm depth from the datasheet.
   The cone, dust cap and frame shape are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("frame", 20.0, 5.3, 0, 0, 0, kit.mat("frame", (0.05, 0.05, 0.05), 0, .5), 64)
   kit.cyl("cone", 17.0, 0.6, 0, 0, 3.0, kit.mat("cone", (0.85, 0.85, 0.82), 0, .6), 64)
   kit.cyl("cap", 5.0, 1.4, 0, 0, 3.6, P["steel"], 32)
   kit.part_anchor("cone", 0, 0, 5.0)
   kit.part_anchor("cap", 0, 0, 5.0)
   for x, nm in ((-6.0, "T1"), (6.0, "T2")):
       kit.box(f"pad_{nm}", 3.0, 2.0, 0.3, x, -14.0, 0.0, P["tin"])
       kit.pin_anchor(nm, x, -14.0, -1.2)
   kit.export()
   ''',
   [pin("T1", "Terminal 1", "lead", "Solder pad on the back, one of two. The datasheet gives no marked polarity.", ["pad 1"]),
    pin("T2", "Terminal 2", "lead", "Solder pad on the back, the other one.", ["pad 2"])],
   [part("cone", "Cone", "The paper or PET cone moves air; it is what makes the sound."),
    part("cap", "Dust cap", "The centre cap keeps dirt out of the voice coil gap.")],
   [["Diameter", "40 mm"], ["Depth", "5.3 mm"], ["Impedance", "8 Ohm (6.8 to 9.2 at 1 kHz)"], ["Rated input", "0.5 W"],
    ["Resonant frequency", "580 Hz (typical)"], ["Sound pressure", "92 dB typical at 1 W, 50 cm"], ["Frequency response", "to 13 kHz"]],
   ["Driven straight from an Arduino pin it is very quiet: use a 5 V class-D amplifier for real volume.",
    "Its resonance is around 580 Hz: tones near that sound loudest, and very low or very high notes sound weak.",
    "The datasheet's hand-soldering limit is 3 seconds at about 350 C. Keep the iron moving."],
   [S("Same Sky CLS0402MA-1 speaker datasheet (PDF)", SAME + "cls0402ma-1.pdf", "40 mm, 8 ohm, 0.5 W, 580 Hz resonance, 92 dB SPL")],
   "Diameter and depth from the datasheet; cone, cap and frame shape are approximate; the pads are shown on the back edge.",
   "Play a tone", "speaker_tone", """
   // Play a melody through an 8 ohm speaker on pin 9 (tone() is built in).
   // Wiring: speaker terminal 1 -> pin 9 through 100 Ohm; terminal 2 -> GND.
   // A bare pin gives a quiet sound; an amplifier board gives a loud one.

   const int SPK = 9;
   const int notes[] = {523, 587, 659, 698, 784};

   void setup() {}

   void loop() {
     for (int i = 0; i < 5; i++) {
       tone(SPK, notes[i], 300);
       delay(400);
     }
     delay(1000);
   }
   """, interfaces=["Audio"], camera=(28, 22, 34),
   wiring=[dict(pin="T1", to=f"{UNO}:D9", via="100 Ohm"), dict(pin="T2", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 27 mm piezo disc
mk("piezo-disc-27mm", "27 mm piezo disc (CEB-27D44)", "output",
   "A bare piezo element: a brass disc with a ceramic layer that buzzes at about 4.6 kHz when driven with an AC signal.",
   '''
   """Same Sky CEB-27D44 piezo diaphragm, 27 mm disc. Units: mm. Diameter 27 mm and 0.51 mm thickness from the datasheet;
   the ceramic layer and the wire leads are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("brass", 13.5, 0.3, 0, 0, 0, P["gold"], 64)
   kit.cyl("ceramic", 10.0, 0.21, 0, 0, 0.3, kit.mat("ceramic", (0.6, 0.6, 0.6), 0, .5), 64)
   kit.part_anchor("ceramic", 0, 0, 0.5)
   kit.cyl("lead_1", 0.25, 40.0, -13.5, 0, 0.2, P["tin"], 12, axis="X")
   kit.cyl("lead_2", 0.25, 40.0, -13.5, 1.2, 0.2, P["tin"], 12, axis="X")
   kit.pin_anchor("W1", -34.0, 0, 0.2)
   kit.pin_anchor("W2", -34.0, 1.2, 0.2)
   kit.export()
   ''',
   [pin("W1", "Lead 1", "lead", "One wire lead. Two wires, no marked polarity in the datasheet.", ["wire"]),
    pin("W2", "Lead 2", "lead", "The other wire lead.", ["wire"])],
   [part("ceramic", "Ceramic layer", "A ceramic that bends when a voltage is applied, making the disc buzz.")],
   [["Diameter", "27 mm"], ["Thickness", "0.51 mm"], ["Rated frequency", "4600 Hz"], ["Maximum drive", "30 Vp-p"]],
   ["Its rated frequency is 4.6 kHz: a tone far from that is much quieter.",
    "Never drive it above 30 Vp-p. A 5 V Arduino output is fine; a boost converter is not without a limit.",
    "A DC voltage on a piezo does not make it buzz and wastes current: drive it with tone() or an AC signal."],
   [S("Same Sky CEB-27D44 piezo diaphragm datasheet (PDF)", SAME + "ceb-27d44.pdf", "27 mm disc, 0.51 mm, 4600 Hz, 30 Vp-p max")],
   "Disc diameter and thickness from the datasheet; the ceramic layer and wire leads are approximate.",
   "Play a tone", "piezo_tone", """
   // Beep a bare piezo disc with tone() at its rated 4.6 kHz.
   // Wiring: lead 1 -> pin 8 (through 100 Ohm); lead 2 -> GND

   const int PZ = 8;

   void setup() {}

   void loop() {
     tone(PZ, 4600, 200);
     delay(500);
     tone(PZ, 2300, 200);
     delay(500);
   }
   """, interfaces=["Audio"], camera=(24, 18, 34),
   wiring=[dict(pin="W1", to=f"{UNO}:D8", via="100 Ohm"), dict(pin="W2", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 9 V cell (Energizer 522)
mk("battery-9v", "9 V alkaline battery (522)", "power",
   "The rectangular 9 V battery with two snap terminals: alkaline, non-rechargeable, about 48 mm tall, for small projects and smoke detectors.",
   '''
   """Energizer 522 alkaline 9 V battery. Units: mm. Maximum dimensions from the Energizer datasheet: 26.5 mm wide,
   17.5 mm deep, 48.5 mm tall. The snap positions and the label are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 26.5, 17.5, 46.4, 0, 0, 0, kit.mat("jacket", (0.12, 0.12, 0.14), 0.1, .45), 0.6)
   kit.box("cap", 18.0, 12.0, 2.1, 0, 0, 46.4, kit.mat("cap", (0.7, 0.7, 0.72), 1, .35), 0.2)
   kit.text("9V  ALKALINE", 2.4, 0, 0, 46.4, kit.mat("ink", (0.9, 0.9, 0.9), 0, .6))
   kit.part_anchor("body", 0, 0, 25.0)
   kit.cyl("snap_minus", 1.8, 1.0, -5.0, 0, 48.5, P["steel"], 24)
   kit.cyl("snap_plus", 1.8, 1.0, 5.0, 0, 48.5, P["steel"], 24)
   kit.pin_anchor("MINUS", -5.0, 0, 50.5)
   kit.pin_anchor("PLUS", 5.0, 0, 50.5)
   kit.export()
   ''',
   [pin("PLUS", "+ (snap)", "power", "Positive snap terminal, on the right when the snaps face you.", ["snap"], volts=9.0),
    G("MINUS", "- (snap)", "Negative snap terminal, on the left.")],
   [part("body", "Cell body", "Six small cells in series inside the rectangular case, giving 9 V.")],
   [["Nominal voltage", "9.0 V"], ["Chemistry", "alkaline, Zn/MnO2"], ["Size", "26.5 x 17.5 x 48.5 mm max"],
    ["Weight", "45 g"], ["Terminal", "miniature snap"], ["Shelf life", "5 years at 21 C"]],
   ["The snap connector only fits one way: do not force it, and check which snap is + before you clip it on.",
    "Alkaline 9 V cells are not rechargeable. Their voltage drops fast: at the 10 mA draw in the datasheet charts, the output sags well below 9 V.",
    "A 9 V cell cannot power a 5 V Arduino directly through its pins; use a regulator or the barrel jack."],
   [S("Energizer 522 9 V datasheet (PDF)", ENERGIZER + "522.pdf", "9.0 V, 26.5 x 17.5 x 48.5 mm max, 45 g, snap terminal")],
   "Overall dimensions from the datasheet; the snap positions, the cap and the label are approximate.",
   "Read the 9 V cell", "nine_v_read", """
   // Read a 9 V battery through a 3:1 divider on A0.
   // Wiring: battery + -> 20 kOhm -> A0 -> 10 kOhm -> GND; battery - -> GND
   // The divider makes 9 V read as 9 * 10 / 30 = 3 V on the pin.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0 * 3.0;
     Serial.print(v, 2);
     Serial.println(" V");
     delay(1000);
   }
   """, camera=(16, 26, 40),
   wiring=[dict(pin="PLUS", to=f"{UNO}:A0", via="20 kOhm"), dict(pin="MINUS", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 5x20 mm glass fuse
mk("fuse-5x20-glass", "5x20 mm glass fuse (quick-acting)", "basic",
   "A glass-tube fuse with metal end caps: the classic protection for mains-powered bench supplies and DC lab circuits.",
   '''
   """Bel Fuse 5SF series quick-acting fuse, 5 x 20 mm glass tube. Units: mm. Overall 5 mm diameter and 20 mm length from the
   datasheet title; the end-cap width and the wire ends are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("glass", 2.5, 15.0, 0, 0, 3.0, kit.glass("glass_tube", (0.75, 0.85, 0.9), 0.4), 40, axis="X")
   kit.cyl("cap_1", 2.5, 2.5, -8.75, 0, 3.0, P["tin"], 32, axis="X")
   kit.cyl("cap_2", 2.5, 2.5, 8.75, 0, 3.0, P["tin"], 32, axis="X")
   kit.part_anchor("glass", 0, 0, 5.5)
   kit.pin_anchor("C1", -10.5, 0, 3.0)
   kit.pin_anchor("C2", 10.5, 0, 3.0)
   kit.export()
   ''',
   [pin("C1", "End cap 1", "lead", "One metal end cap. A fuse has no polarity: either end can go to the supply.", ["cap"]),
    pin("C2", "End cap 2", "lead", "The other end cap. The fuse is in series with the load.", ["cap"])],
   [part("glass", "Glass tube", "The filament inside the tube melts open when the current is too high.")],
   [["Size", "5 x 20 mm"], ["Body", "glass tube"], ["Type", "quick-acting, low breaking capacity (5SF series)"]],
   ["Quick-acting: a motor's start-up surge can blow it. A slow-blow fuse is the right choice for motors and transformers.",
    "Low breaking capacity: it is not rated to stop a very large short from a big battery. Put it close to the supply and choose a current rating just above normal load.",
    "A fuse blowing again and again means a fault, not a bad fuse. Find it before you put in a bigger one."],
   [S("Bel Fuse 5SF / 5SFP datasheet (PDF)", "https://www.belfuse.com/resources/datasheets/circuitprotection/ds-cp-5sf-5sfp-series.pdf", "5 x 20 mm glass tube, quick-acting, low breaking capacity")],
   "Diameter and length from the datasheet title; the cap width and wire ends are approximate.",
   "Watch a fuse", "fuse_watch", """
   // A fuse is a wire: this just reads the supply voltage on both sides of it.
   // Wiring: supply + -> fuse C1 ; fuse C2 -> A0 (through 10 kOhm) and the load
   // If A0 reads 0 V with the load on, the fuse has blown.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.println(v < 0.5 ? "no voltage after the fuse: blown or open" : "fuse is passing current");
     delay(500);
   }
   """, camera=(24, 18, 34),
   wiring=[dict(pin="C1", to=f"{UNO}:5V"), dict(pin="C2", to=f"{UNO}:A0", via="10 kOhm")])

print("discrete_3 batch written")
