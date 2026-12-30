"""Batch essentials_6: two Sanyo 14 mm Pololu steppers (red/yellow + orange/blue) and three Pololu shaftless vibration motors."""
from batch_essentials_0 import *
from batch_essentials_3 import STEP_SKETCH

PO = "https://www.pololu.com/product/"

SANYO_BUILD = '''
   """Sanyo SH2141-5541 14 mm stepper ({tag}). Units: mm. 14 mm square x 30 mm from the Pololu page; shaft length, flange and leads approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 14.0, 14.0, 26.0, 0, 0, 2.0, kit.mat("st_body", (0.03, 0.03, 0.035), 0, .5), 0.4)
   kit.box("front", 14.0, 14.0, 2.0, 0, 0, 28.0, P["steel"], 0.3)
   kit.box("back", 14.0, 14.0, 2.0, 0, 0, 0.0, P["steel"], 0.3)
   kit.cyl("boss", 3.5, 1.0, 0, 0, 30.0, P["steel"], 32)
   kit.cyl("shaft", 2.0, 10.0, 0, 0, 30.0, P["tin"], 24)
   {rear}
   kit.part_anchor("shaft", 0, 0, 41.0)
   kit.part_anchor("coils", 0, 7.5, 15.0)
   cols = [("RED", (0.85, 0.08, 0.05)), ("YELLOW", (0.95, 0.85, 0.1)), ("ORANGE", (0.95, 0.5, 0.05)), ("BLUE", (0.1, 0.2, 0.85))]
   for i, (nm, col) in enumerate(cols):
       x = -3.81 + i * 2.54
       kit.cyl(f"wire_{{nm}}", 0.6, 22.0, x, 18.0, 3.0, kit.mat(f"w_{{nm}}", col, 0, .5), 12, axis="Y")
       kit.pin_anchor(nm, x, 30.0, 3.0)
   kit.export()
   '''


def sanyo(cid, num, dbl):
    tag = "double shaft" if dbl else "single shaft"
    rear = 'kit.cyl("rear_shaft", 2.0, 8.0, 0, 0, -8.0, P["tin"], 24)' if dbl else "pass"
    mk(cid, f"Pololu Sanyo miniature stepper 14x30 mm 6.3 V 0.3 A, {tag} ({num})", "output",
       "A tiny 14 mm square bipolar stepper: 200 steps per revolution, 300 mA per coil at 6.3 V, 4 mm shaft" + (" out of both ends." if dbl else "."),
       SANYO_BUILD.format(tag=tag, rear=rear),
       [pin("RED", "Coil 1 - Red", "lead", "One end of coil 1 (red and yellow are one coil, per Pololu).", ["coil 1"]),
        pin("YELLOW", "Coil 1 - Yellow", "lead", "The other end of coil 1.", ["coil 1"]),
        pin("ORANGE", "Coil 2 - Orange", "lead", "One end of coil 2 (orange and blue are the other coil).", ["coil 2"]),
        pin("BLUE", "Coil 2 - Blue", "lead", "The other end of coil 2.", ["coil 2"])],
       [part("shaft", "4 mm output shaft", "Round 4 mm shaft (the page gives no flat)."), part("coils", "Two coils", "Four wires = two separate coils (bipolar); each needs a full H-bridge.")],
       [["Size", "14 mm square × 30 mm, not including the shaft (page)"], ["Weight", "27 g (single shaft) or 28 g (double shaft) (page)"], ["Shaft", "4 mm (page)"], ["Steps per revolution", "200 (page)"],
        ["Current rating", "300 mA per coil (page)"], ["Voltage rating", "6.3 V (page)"], ["Resistance", "21 Ω per coil (page)"], ["Holding torque", "66 g-cm (0.92 oz-in) (page)"], ["Inductance", "4.2 mH per coil (page)"], ["Lead length", "30 cm (12″) (page)"]],
       ["Unlike Pololu's other steppers, the colours here are red and yellow for one coil and orange and blue for the other (page), not black/green and red/blue.",
        "A bipolar stepper needs two H-bridges: use the a4988, drv8825 or drv8833 driver on this site; the uln2003a is for unipolar motors and will not work.",
        "Swap the two wires of ONE coil to reverse direction; mixing wires of different coils makes the shaft shake.",
        "Do not unplug it from a powered driver: the inductive spike can destroy the driver."],
       [S(f"Pololu product page {num}", PO + str(num), "size, steps, current, voltage, resistance, holding torque, wire pairs"),
        S("SH2141-5541 datasheet (PDF)", "https://www.pololu.com/file/0J613/SH2141-5541.pdf", "manufacturer datasheet")],
       "Square size and length follow the product page; the shaft length, flange and leads are approximate.", "One turn each way", f"stepper_{num}",
       STEP_SKETCH.replace("black/green -> 1A/1B, red/blue -> 2A/2B", "red/yellow -> 1A/1B, orange/blue -> 2A/2B"), camera=(40, 40, 40))


sanyo("pololu-stepper-sanyo-14x30", 2294, False)
sanyo("pololu-stepper-sanyo-14x30-double-shaft", 2295, True)

VIB_BUILD = '''
   """Pololu shaftless vibration motor {d} x {h} mm. Units: mm. Diameter and height from the Pololu page; lead length approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("disc", {r}, {h}, 0, 0, 0, P["steel"], 48)
   kit.box("adhesive", {d} - 1.0, {d} - 1.0, 0.2, 0, 0, -0.2, kit.mat("vib_tape", (0.9, 0.9, 0.85), 0, .6))
   kit.part_anchor("disc", 0, 0, {h} + 0.5)
   kit.cyl("wire_A", 0.4, 25.0, {r} + 12.5, -1.2, {h} / 2, kit.mat("w_a", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
   kit.cyl("wire_B", 0.4, 25.0, {r} + 12.5, 1.2, {h} / 2, kit.mat("w_b", (0.05, 0.05, 0.05), 0, .5), 12, axis="X")
   kit.pin_anchor("LEAD_A", {r} + 26.0, -1.2, {h} / 2)
   kit.pin_anchor("LEAD_B", {r} + 26.0, 1.2, {h} / 2)
   kit.export()
   '''


def vib(cid, num, d, h):
    mk(cid, f"Pololu shaftless vibration motor {d}x{h} mm ({num})", "output",
       f"A fully enclosed button-type vibration motor, {d} mm across and {h} mm tall, about 60 mA at 3 V, with 3M adhesive on the back.",
       VIB_BUILD.format(d=float(d), h=float(h), r=float(d) / 2),
       [pin("LEAD_A", "Lead A", "lead", "One of the two motor leads. Pololu's page does not mark polarity; swapping the leads reverses the spin, which does not matter for vibration.", ["motor"]),
        pin("LEAD_B", "Lead B", "lead", "The other motor lead.", ["motor"])],
       [part("disc", "Sealed vibration disc", "An off-centre weight spins inside the sealed case: fully enclosed with no exposed moving parts (page).")],
       [["Diameter", f"{d} mm (page)"], ["Height", f"{h} mm (page)"], ["Vibration amplitude", "0.75g (page)"], ["Current", "approximately 60 mA when 3 V is applied (page)"]],
       ["About 60 mA at 3 V is more than an Uno pin should supply: switch it with a transistor (for example 2n2222a-to18 on this site) or a driver such as the drv8833.",
        "It is a motor: add a flyback diode when switching it with a transistor.",
        "It is rated around 3 V: do not run it from 5 V for long without a series resistor or PWM.",
        "Peel the 3M adhesive backing and stick it firmly to the part that should vibrate."],
       [S(f"Pololu product page {num}", PO + str(num), "size, amplitude, current at 3 V, adhesive backing")],
       "Diameter and height follow the product page; lead length is approximate.", "Buzz pattern via a transistor", f"vibe_{num}",
       """
       // Three short buzzes every two seconds.
       // Wiring: D9 -> 1 kOhm -> NPN transistor base, emitter -> GND, motor lead A -> 3.3 V, lead B -> collector,
       // 1N4001 diode across the motor (stripe toward the 3.3 V side).

       const int MOTOR = 9;

       void setup() {
         pinMode(MOTOR, OUTPUT);
       }

       void loop() {
         for (int i = 0; i < 3; i++) {
           digitalWrite(MOTOR, HIGH); delay(150);
           digitalWrite(MOTOR, LOW);  delay(150);
         }
         delay(2000);
       }
       """, camera=(35, 30, 30))


vib("pololu-vibration-motor-10x3-4", 1636, "10", "3.4")
vib("pololu-vibration-motor-8x3-4", 1637, "8", "3.4")
vib("pololu-vibration-motor-10x2", 1638, "10", "2.0")
