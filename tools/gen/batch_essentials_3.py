"""Batch essentials_3: Pololu micro metal gearmotor and two Pololu bipolar steppers, three Adafruit LiPo cells and a 4xAA holder.
Specs: each vendor's product page (named in sources); wire pairs from the Pololu pages."""
from batch_essentials_0 import *

AF = "https://www.adafruit.com/product/"
PO = "https://www.pololu.com/product/"

# ------------------------------------------------------------------ Pololu micro metal gearmotor
mk("pololu-micro-metal-gearmotor-hp-6v-50", "Pololu 50:1 micro metal gearmotor HP 6V (998)", "output",
   "A thumb-sized brushed gearmotor (10 x 12 mm gearbox, 3 mm D-shaft), 6 V, 590 RPM at no load. The classic small-robot motor, often called an N20.",
   '''
   """Pololu 998 micro metal gearmotor HP 6V. Units: mm. Gearbox cross section 10 x 12 mm and shaft 9 mm long x 3 mm D from the product page; lengths and terminals approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("gearbox", 9.0, 10.0, 12.0, -6.0, 0, 0, P["steel"], 0.5)
   kit.cyl("motor", 5.0, 15.0, 7.5, 0, 6.0, kit.mat("mm_can", (0.75, 0.75, 0.78), 1, .35), 32, axis="X")
   kit.cyl("cap", 4.2, 1.5, 15.0, 0, 6.0, kit.mat("mm_cap", (0.05, 0.05, 0.05), 0, .6), 24, axis="X")
   kit.cyl("shaft", 1.5, 9.0, -14.5, 0, 6.0, P["tin"], 24, axis="X")
   kit.part_anchor("gearbox", -6.0, 0, 12.5)
   kit.part_anchor("shaft", -19.0, 0, 6.0)
   kit.part_anchor("motor", 8.0, 0, 11.5)
   for nm, y in (("TERM_A", -2.0), ("TERM_B", 2.0)):
       kit.box(f"tab_{nm}", 4.0, 0.5, 1.2, 16.5, y, 5.4, P["gold"])
       kit.pin_anchor(nm, 20.0, y, 6.0)
   kit.export()
   ''',
   [pin("TERM_A", "Motor terminal A", "lead", "One of the two terminals on the back of the motor. Solder a wire here; swap the two to reverse the spin.", ["motor"]),
    pin("TERM_B", "Motor terminal B", "lead", "The other terminal. Both go to a motor driver's outputs.", ["motor"])],
   [part("gearbox", "51.45:1 gearbox", "Metal gears with brass plates (page)."),
    part("shaft", "D output shaft", "9 mm long, 3 mm diameter, D-shaped."),
    part("motor", "6 V motor", "High-power (HP) winding with precious metal brushes.")],
   [["Gearbox", "10×12 mm cross section; 51.45:1 with brass plates (page)"], ["Shaft", "9 mm long, 3 mm diameter D-shaped (page)"], ["Voltage", "6 V (page)"], ["No-load", "590 RPM, 100 mA (page)"],
    ["Stall (extrapolated)", "0.86 kg⋅cm (11 oz⋅in), 1.6 A (page)"]],
   ["Stall values are theoretical: the page warns that stalls could damage the motor or gearbox, and gives 2.5 kg⋅cm as the upper limit for instantaneous torque.",
    "It is a 6 V motor with precious-metal brushes (shorter life than the HPCB version): keep it at or under about 6 V.",
    "It cannot be driven from an Uno pin: use a motor driver such as the drv8833, tb6612fng or the pololu-drv8833 carrier on this site.",
    "Pololu sells the same size with a 12 CPR encoder or an extended shaft; this entry is the plain version without encoder."],
   [S("Pololu product page 998", PO + "998", "gearbox, shaft, voltage, no-load speed and current, stall values"),
    S("Pololu micro metal gearmotor datasheet (PDF)", "https://www.pololu.com/file/0J1487/pololu-micro-metal-gearmotors-rev-6-2.pdf", "family datasheet")],
   "Gearbox cross section and shaft follow the product page; the motor length and terminal position are approximate.", "Spin through a driver", "micro_metal",
   sketch_dc_driver("Micro metal gearmotor forward, coast, reverse"), camera=(40, 35, 30))


# ------------------------------------------------------------------ Pololu bipolar steppers
def stepper(cid, name, summary, doc, size, length, hole, shaft_r, shaft_len, specs, gotchas, srcs, notes, title, sk, sketch, camera):
    build = f'''
   """{doc} Units: mm. Square {size} mm, length {length} mm from the product page; shaft, holes and leads approximate."""
   import kit
   kit.start()
   P = kit.palette()
   S_, L_ = {size}, {length}
   kit.box("body", S_, S_, L_ - 10.0, 0, 0, 5.0, kit.mat("st_body", (0.03, 0.03, 0.035), 0, .5), 0.5)
   kit.box("front", S_, S_, 5.0, 0, 0, L_ - 5.0, P["steel"], 0.5)
   kit.box("back", S_, S_, 5.0, 0, 0, 0.0, P["steel"], 0.5)
   kit.cyl("boss", {size} * 0.26, 1.5, 0, 0, L_, P["steel"], 48)
   kit.cyl("shaft", {shaft_r}, {shaft_len}, 0, 0, L_, P["tin"], 32)
   for sx in (-{hole}, {hole}):
       for sy in (-{hole}, {hole}):
           kit.cyl("m3_hole", 1.5, 5.2, sx, sy, L_ - 5.0, kit.mat("void", (0, 0, 0), 0, 1), 16)
   kit.part_anchor("shaft", 0, 0, L_ + {shaft_len} + 1.0)
   kit.part_anchor("coils", 0, S_ / 2 + 0.5, L_ / 2)
   kit.part_anchor("mount", {hole}, {hole}, L_ + 0.5)
   cols = [("BLACK", (0.02, 0.02, 0.02)), ("GREEN", (0.1, 0.65, 0.2)), ("RED", (0.85, 0.08, 0.05)), ("BLUE", (0.1, 0.2, 0.85))]
   for i, (nm, col) in enumerate(cols):
       x = -3.81 + i * 2.54
       kit.cyl(f"wire_{{nm}}", 0.6, 22.0, x, S_ / 2 + 11.0, 3.0, kit.mat(f"w_{{nm}}", col, 0, .5), 12, axis="Y")
       kit.pin_anchor(nm, x, S_ / 2 + 23.0, 3.0)
   kit.export()
   '''
    mk(cid, name, "output", summary, build,
       [pin("BLACK", "Coil 1 - Black", "lead", "One end of coil 1 (black and green are one coil, per Pololu). Swap the two wires of one coil to reverse direction.", ["coil 1"]),
        pin("GREEN", "Coil 1 - Green", "lead", "The other end of coil 1.", ["coil 1"]),
        pin("RED", "Coil 2 - Red", "lead", "One end of coil 2 (red and blue are the other coil).", ["coil 2"]),
        pin("BLUE", "Coil 2 - Blue", "lead", "The other end of coil 2.", ["coil 2"])],
       [part("shaft", "Output shaft", "D-shaped shaft that fits Pololu's universal mounting hubs."),
        part("coils", "Two coils", "Four wires = two separate coils (bipolar). Each coil needs a full H-bridge."),
        part("mount", "M3 mounting holes", "Mounting holes on the front face.")],
       specs, gotchas, srcs, notes, title, sk, sketch, camera=camera)


STEP_SKETCH = """
   // One revolution each way (200 full steps) through an A4988 / DRV8825 / DRV8834 style STEP/DIR driver board.
   // Wiring: D3 -> STEP, D2 -> DIR, black/green -> 1A/1B, red/blue -> 2A/2B. Set the driver's current limit first.

   const int STEP = 3, DIR = 2;

   void spin(bool fwd, int steps) {
     digitalWrite(DIR, fwd);
     for (int i = 0; i < steps; i++) {
       digitalWrite(STEP, HIGH); delayMicroseconds(1500);
       digitalWrite(STEP, LOW);  delayMicroseconds(1500);
     }
   }

   void setup() {
     pinMode(STEP, OUTPUT);
     pinMode(DIR, OUTPUT);
   }

   void loop() {
     spin(true, 200);
     delay(500);
     spin(false, 200);
     delay(500);
   }
   """

STEP_GOTCHA = ["A bipolar stepper needs two H-bridges: use the a4988, drv8825 or drv8833 driver on this site; the uln2003a is for unipolar motors like the 28BYJ-48 and will not work.",
               "Black and green are one coil, red and blue the other (Pololu). Swapping the two wires of ONE coil reverses the direction; mixing wires of different coils makes the shaft shake instead of turn.",
               "Unplugging a stepper from a powered driver can destroy the driver: switch the supply off first.",
               "The wires are bare leads: crimp or solder a header on."]

stepper("pololu-stepper-nema17-2267", "Pololu bipolar stepper 200 steps/rev 42x38 mm 2.8 V 1.7 A (2267)",
        "A NEMA 17 bipolar stepper from Pololu: 200 steps per revolution, 3.7 kg-cm holding torque, 1.68 A per coil at 2.8 V.",
        "Pololu 2267 (SY42STH38-1684A) NEMA 17 stepper.", 42.3, 38.0, 15.5, 2.5, 24.0,
        [["Size", "42.3 mm square × 38 mm, not including the shaft (NEMA 17) (page)"], ["Weight", "285 g (10 oz) (page)"], ["Shaft", "5 mm “D” (page)"], ["Steps per revolution", "200 (page)"],
         ["Current rating", "1.68 A per coil (page)"], ["Voltage rating", "2.8 V (page)"], ["Resistance", "1.65 Ω per coil (page)"], ["Holding torque", "3.7 kg-cm (51 oz-in) (page)"], ["Inductance", "3.2 mH per coil (page)"], ["Lead length", "30 cm (12″) (page)"]],
        STEP_GOTCHA + ["2.8 V at 1.68 A per coil: run it from a higher supply (for example 12 V) with a current-limited driver and set its current limit to about 1.68 A; do not wire the coils straight to a 2.8 V supply."],
        [S("Pololu product page 2267", PO + "2267", "size, steps, current, voltage, resistance, holding torque, wire pairs"),
         S("SY42STH38-1684A datasheet (PDF)", "https://www.pololu.com/file/0J714/SY42STH38-1684A.pdf", "manufacturer datasheet")],
        "Square size and length follow the product page; the shaft length, hole positions and leads are approximate.", "One turn each way", "stepper_2267", STEP_SKETCH, (70, 80, 70))

stepper("pololu-stepper-nema8-1204", "Pololu bipolar stepper 200 steps/rev 20x30 mm 3.9 V 0.6 A (1204)",
        "A tiny NEMA 8 bipolar stepper: 200 steps per revolution, 600 mA per coil at 3.9 V, 4 mm D-shaft, small enough for 3D-printer extruders and lens focus.",
        "Pololu 1204 (SY20STH30-0604A) NEMA 8 stepper.", 20.0, 30.0, 7.75, 2.0, 15.0,
        [["Size", "20 mm square × 30 mm, not including the shaft (NEMA 8) (page)"], ["Weight", "60 g (2 oz) (page)"], ["Shaft", "4 mm “D” (page)"], ["Steps per revolution", "200 (page)"],
         ["Current rating", "600 mA per coil (page)"], ["Voltage rating", "3.9 V (page)"], ["Resistance", "6.5 Ω per coil (page)"], ["Holding torque", "180 g-cm (2.5 oz-in) (page)"], ["Inductance", "1.7 mH per coil (page)"], ["Lead length", "30 cm (12″) (page)"]],
        STEP_GOTCHA + ["The page lists the hole spacing only in its drawing; the model uses an approximate spacing."],
        [S("Pololu product page 1204", PO + "1204", "size, steps, current, voltage, resistance, holding torque, wire pairs"),
         S("SY20STH30-0604A datasheet (PDF)", "https://www.pololu.com/file/0J635/SY20STH30-0604A.pdf", "manufacturer datasheet")],
        "Square size, length and shaft diameter follow the product page; shaft length and holes are approximate.", "One turn each way", "stepper_1204", STEP_SKETCH, (45, 50, 45))

# ------------------------------------------------------------------ Adafruit LiPo cells
LIPO_BUILD = '''
   """{doc} Units: mm. {dim}"""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("cell", {W}, {H}, {T}, 0, 0, 0, kit.mat("lipo_foil", (0.55, 0.57, 0.65), 0.6, .4), 0.5)
   kit.box("label", {W} - 4.0, {H} - 12.0, 0.1, 0, -2.0, {T}, kit.mat("lipo_label", (0.85, 0.85, 0.8), 0, .6))
   kit.box("pcm", {W} - 2.0, 4.0, {T} * 0.6, 0, {H} / 2 + 2.0, {T} * 0.2, kit.mat("pcm_g", (0.05, 0.2, 0.1), 0, .5), 0.2)
   kit.part_anchor("cell", 0, -2.0, {T} + 0.3)
   kit.part_anchor("protection", 0, {H} / 2 + 2.0, {T} + 0.5)
   kit.cyl("wire_PLUS", 0.6, 40.0, -1.0, {H} / 2 + 24.0, {T} / 2, kit.mat("w_r", (0.85, 0.08, 0.05), 0, .5), 12, axis="Y")
   kit.cyl("wire_MINUS", 0.6, 40.0, 1.0, {H} / 2 + 24.0, {T} / 2, kit.mat("w_k", (0.05, 0.05, 0.05), 0, .5), 12, axis="Y")
   kit.box("jst", 8.0, 6.0, 4.5, 0, {H} / 2 + 46.0, {T} / 2 - 2.0, kit.mat("jst_white", (0.9, 0.9, 0.85), 0, .5), 0.3)
   kit.part_anchor("jst", 0, {H} / 2 + 46.0, {T} / 2 + 3.0)
   kit.pin_anchor("PLUS", -1.0, {H} / 2 + 50.0, {T} / 2)
   kit.pin_anchor("MINUS", 1.0, {H} / 2 + 50.0, {T} / 2)
   kit.export()
   '''
LIPO_PARTS = [part("cell", "LiPo cell", "The lithium-ion polymer pouch cell."),
              part("protection", "Protection circuit", "Built-in protection that cuts out at 3.0 V, and guards against overcharge and short circuits (page)."),
              part("jst", "JST-PH connector", "2-pin JST-PH plug. Polarity matches Adafruit's chargers and boards (page).")]
LIPO_PINS = [pin("PLUS", "+ (battery positive)", "power", "Positive terminal on the JST-PH plug: 4.2 V full, 3.7 V nominal, about 3.0 V when the protection cuts out. Check the plug polarity against the board you connect it to.", ["JST-PH"], volts=3.7),
             G("MINUS", "- (battery negative)", "Negative terminal on the JST-PH plug.", ["JST-PH"])]
LIPO_GOTCHA = ["Polarity matches Adafruit LiPoly/LiIon chargers and boards only; the page warns other brands may have reverse polarity and can destroy your battery. Check before plugging into anything not from Adafruit.",
               "Charge only with a LiIon/LiPoly constant-voltage/constant-current charger (for example the adafruit-microlipo-usbc-charger on this site). NiMH, NiCad or lead-acid chargers are dangerous.",
               "Never charge unattended, and do not crush, bend, puncture or short it.",
               "It outputs 3.7 V nominal and up to 4.2 V: not a direct 5 V supply. Use a boost board (for example adafruit-powerboost-500-basic) for 5 V projects."]
LIPO_SKETCH = """
   // Read the LiPo voltage on A0 (4.2 V at most, inside the Uno's 0-5 V range).
   // Wiring: battery + -> A0, battery - -> GND. The Uno itself still runs from USB.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0;
     Serial.print(v, 2);
     Serial.println(" V");
     delay(1000);
   }
   """
LIPO_WIRING = [{"pin": "PLUS", "to": f"{UNO}:A0"}, {"pin": "MINUS", "to": f"{UNO}:GND_1"}]

mk("adafruit-lipo-500mah", "Adafruit LiPo battery 3.7 V 500 mAh (1578)", "power",
   "A small flat 3.7 V 500 mAh lithium polymer cell with protection circuit and a 2-pin JST-PH plug.",
   LIPO_BUILD.format(doc="Adafruit 1578 LiPo 500 mAh.", dim="29 x 36 x 4.75 mm from the page; the protection board and cable are approximate.", W=29.0, H=36.0, T=4.75),
   LIPO_PINS, LIPO_PARTS,
   [["Output", "500mAh at 3.7V nominal (page)"], ["Size", "29mm x 36mm x 4.75mm (page)"], ["Weight", "10.5g (page)"], ["Power lead length", "102mm / 4\" (page)"], ["Voltage range", "4.2V when completely charged to 3.7V; cuts out at 3.0V (page)"]],
   LIPO_GOTCHA, [S("Adafruit product page 1578", AF + "1578", "capacity, size, weight, lead length, protection, polarity note")],
   "Size follows the product page; the wire and connector are approximate.", "Read the battery voltage", "lipo_500", LIPO_SKETCH, wiring=LIPO_WIRING, camera=(60, 60, 50))

mk("adafruit-lipo-1200mah", "Adafruit LiPo battery 3.7 V 1200 mAh (258)", "power",
   "A 3.7 V 1200 mAh lithium polymer cell, about 4.5 Wh, with protection circuit and a 2-pin JST-PH plug.",
   LIPO_BUILD.format(doc="Adafruit 258 LiPo 1200 mAh.", dim="34 x 62 x 5 mm from the page; the protection board and cable are approximate.", W=34.0, H=62.0, T=5.0),
   LIPO_PINS, LIPO_PARTS,
   [["Output", "1200mAh at 3.7V nominal (page)"], ["Dimensions", "34mm x 62mm x 5mm (page)"], ["Weight", "23g (page)"], ["Energy", "about 4.5 Wh (page)"], ["Cable rating", "rated for 2A (page)"], ["Charge rate", "500mA or less (page)"]],
   LIPO_GOTCHA, [S("Adafruit product page 258", AF + "258", "capacity, size, weight, energy, cable rating, charge rate, polarity note")],
   "Size follows the product page; the wire and connector are approximate.", "Read the battery voltage", "lipo_1200", LIPO_SKETCH, wiring=LIPO_WIRING, camera=(80, 90, 60))

mk("adafruit-lipo-2000mah", "Adafruit Li-ion battery 3.7 V 2000 mAh (2011)", "power",
   "A 3.7 V 2000 mAh lithium polymer cell with protection circuit and a genuine 2-pin JST-PH plug.",
   LIPO_BUILD.format(doc="Adafruit 2011 Li-ion 2000 mAh.", dim="60 x 36 x 7 mm from the page; the protection board and cable are approximate.", W=36.0, H=60.0, T=7.0),
   LIPO_PINS, LIPO_PARTS,
   [["Nominal capacity", "2000mAh ±2% (page)"], ["Nominal voltage", "3.7V (page)"], ["Dimensions", "60mm x 36mm x 7mm (page)"], ["Weight", "34g (page)"], ["Standard charge current", "~0.2C / 0.5A (page)"],
    ["Charge cut-off voltage", "4.2V (page)"], ["Standard discharge current", "~0.2C / 0.5A (page)"]],
   LIPO_GOTCHA, [S("Adafruit product page 2011", AF + "2011", "capacity, voltage, size, weight, charge and discharge current, polarity note")],
   "Size follows the product page; the wire and connector are approximate.", "Read the battery voltage", "lipo_2000", LIPO_SKETCH, wiring=LIPO_WIRING, camera=(80, 90, 60))

# ------------------------------------------------------------------ 4xAA holder with switch
mk("adafruit-aa-holder-4x-switch", "Adafruit 4 x AA battery holder with on/off switch (830)", "power",
   "A plastic case for four AA cells in series (6 V alkaline, 4.8 V rechargeable) with a slide switch and a 6 inch cable ending in 0.1 inch header pins.",
   '''
   """Adafruit 830 4xAA holder with switch. Units: mm. Box 2.5 x 2.75 x 0.75 in = 63.5 x 69.9 x 19.1 mm from the page; switch and cable approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("case", 63.5, 69.9, 19.0, 0, 0, 0, kit.mat("aa_black", (0.03, 0.03, 0.035), 0, .6), 1.0)
   kit.box("cover", 60.0, 66.0, 1.0, 0, 0, 19.0, kit.mat("aa_cover", (0.06, 0.06, 0.065), 0, .6), 0.5)
   kit.box("switch", 10.0, 4.0, 3.0, 20.0, 36.5, 12.0, P["white"], 0.4)
   kit.part_anchor("switch", 20.0, 37.0, 16.0)
   kit.part_anchor("cells", 0, 0, 20.5)
   kit.cyl("wire_PLUS", 0.6, 60.0, -1.27, -65.0, 9.5, kit.mat("w_r", (0.85, 0.08, 0.05), 0, .5), 12, axis="Y")
   kit.cyl("wire_MINUS", 0.6, 60.0, 1.27, -65.0, 9.5, kit.mat("w_k", (0.05, 0.05, 0.05), 0, .5), 12, axis="Y")
   kit.box("dupont", 5.2, 8.0, 2.5, 0, -97.0, 8.2, P["plastic"], 0.2)
   kit.pin_anchor("PLUS", -1.27, -102.0, 9.5)
   kit.pin_anchor("MINUS", 1.27, -102.0, 9.5)
   kit.export()
   ''',
   [pin("PLUS", "+ (output)", "power", "Positive output through the switch: about 6 V from fresh alkalines (6.4 V new, 4 V dead), 4.8 V from rechargeables. Wire colours are not stated on the page; check which lead is positive before using it.", ["cable"], volts=6.0),
    G("MINUS", "- (output)", "Negative output.", ["cable"])],
   [part("switch", "On/off switch", "Cuts the output without removing the batteries."),
    part("cells", "Four AA cells in series", "Four cells in series: nominal 6V DC for alkaline, 4.8V DC for rechargeables (page).")],
   [["Cells", "4 x AA, in series (page)"], ["Alkaline", "nominal 6V DC (6.4V when fresh, 4V when dead) (page)"], ["Rechargeable", "4.8V DC (5.2V fully charged, 4.4V discharged) (page)"], ["Box", "2.5 x 2.75 x 0.75 +-0.1\" (page)"], ["Cable", "6\" long, 0.1\" headers on the ends (page)"], ["Weight", "34.9g (page)"]],
   ["Fresh alkalines give about 6.4 V, too high for a 5 V logic board: the page suggests a 1N4001 diode in series to drop 6 V to about 5.3 V, or use rechargeables (4.8 V).",
    "Do not mix old and new cells, or alkaline and rechargeable, in the holder.",
    "A 6 V pack is awkward for an Uno: use a regulator or boost board for 5 V, or step the voltage down/up as needed; never feed 6 V into the 5V pin.",
    "The switch turns the whole holder off; the Uno does not need it when USB-powered."],
   [S("Adafruit product page 830", AF + "830", "cell count, voltages, box size, cable, weight")],
   "Box size follows the product page; the switch, cover and cable are approximate.", "Read the pack voltage", "aa_pack",
   """
   // Measure the pack voltage on A0 through a 1:2 divider (two 10 kOhm resistors) so up to 6.4 V stays under 5 V.
   // Wiring: pack + -> 10 kOhm -> A0 -> 10 kOhm -> GND; pack - -> GND.

   void setup() {
     Serial.begin(9600);
   }

   void loop() {
     float v = analogRead(A0) * 5.0 / 1023.0 * 2.0;
     Serial.print(v, 2);
     Serial.println(" V");
     delay(1000);
   }
   """, wiring=[{"pin": "PLUS", "to": f"{UNO}:A0", "via": "10 kOhm"}, {"pin": "MINUS", "to": f"{UNO}:GND_1"}], camera=(100, 100, 80))
