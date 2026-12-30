"""Batch essentials_1: hobby motors, a stepper, pumps, a fan and continuous-rotation servos from Adafruit product pages.
Specs are copied from each product page's Technical Details; wire order/colours from the datasheet or diagram named in sources."""
from batch_essentials_0 import *

AF = "https://www.adafruit.com/product/"

VOID = 'kit.mat("void", (0, 0, 0), 0, 1)'

# ------------------------------------------------------------------ TT gear motor
mk("adafruit-tt-motor", "Adafruit TT DC gearbox motor 1:48 (3777)", "output",
   "The yellow plastic gearbox motor in most robot-car kits: 3 to 6 V, a 1:48 gear train and two 200 mm leads with header ends.",
   '''
   """Adafruit 3777 TT DC gearbox motor. Units: mm. Body 70 x 22 x 18 mm and 200 mm leads from the product page; shaft, holes and colours approximate."""
   import kit
   kit.start()
   P = kit.palette()
   yellow = kit.mat("tt_yellow", (0.95, 0.72, 0.05), 0, .45)
   kit.box("gearbox", 37.0, 22.0, 18.0, -16.0, 0, 0, yellow, 1.0)
   kit.box("motor", 33.0, 22.0, 18.0, 18.0, 0, 0, kit.mat("tt_can", (0.7, 0.7, 0.72), 0.8, .4), 2.5)
   kit.cyl("shaft", 2.7, 26.0, -29.0, 0, 9.0, P["tin"], 24, axis="Y")
   kit.part_anchor("gearbox", -16.0, 0, 18.5)
   kit.part_anchor("shaft", -29.0, 14.0, 9.0)
   kit.part_anchor("motor", 18.0, 0, 18.5)
   kit.cyl("wire_A", 0.6, 30.0, 49.0, -1.27, 6.0, kit.mat("w_a", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
   kit.cyl("wire_B", 0.6, 30.0, 49.0, 1.27, 6.0, kit.mat("w_b", (0.05, 0.05, 0.05), 0, .5), 12, axis="X")
   kit.pin_anchor("LEAD_A", 65.0, -1.27, 6.0)
   kit.pin_anchor("LEAD_B", 65.0, 1.27, 6.0)
   kit.export()
   ''',
   [pin("LEAD_A", "Lead A", "lead", "One of the two motor wires (0.1 inch male header end). Swap A and B to spin the other way.", ["motor"]),
    pin("LEAD_B", "Lead B", "lead", "The other motor wire. Neither lead is ground: both go to a driver's motor outputs.", ["motor"])],
   [part("gearbox", "1:48 gearbox", "Plastic gears turn the motor's fast spin into slower, stronger rotation."),
    part("shaft", "Double output shaft", "The shaft sticks out of both sides so you can fit a wheel on either."),
    part("motor", "DC motor", "A plain brushed motor: voltage in, rotation out. No encoder.")],
   [["Rated voltage", "3~6V (page)"], ["No-load current", "150mA +/- 10% (page)"], ["Min. speed (3V)", "90+/- 10% RPM (page)"], ["Min. speed (6V)", "200+/- 10% RPM (page)"],
    ["Stall torque (3V)", "0.4kg.cm (page)"], ["Stall torque (6V)", "0.8kg.cm (page)"], ["Gear ratio", "1:48 (page)"], ["Body", "70 x 22 x 18mm (page)"], ["Wires", "200mm & 28 AWG (page)"]],
   ["Never wire it to an Uno pin: the page says a high-current motor driver is required. Use the drv8833 (Adafruit's recommendation, works down to 3 V) or the tb6612fng (needs at least 4.5 V) on this site.",
    "Stall current is high (the page measured 1.1 Amps at 3 V), so choose a driver rated above it or one with current limiting.",
    "There is no encoder or speed control: two motors at the same voltage run at slightly different speeds, so a robot drifts to one side.",
    "Lead A/B are not marked + and -: reversing them just reverses the rotation."],
   [S("Adafruit product page 3777", AF + "3777", "rated voltage, current, speed, torque, gear ratio, dimensions, wire length, driver advice")],
   "Body size and wire length follow the product page; the shaft and colours are approximate.", "Spin through a DRV8833", "tt_motor", sketch_dc_driver("TT motor forward, coast, reverse"), camera=(70, 60, 50))

# ------------------------------------------------------------------ DC hobby motor 130
mk("adafruit-dc-hobby-motor", "Adafruit DC hobby motor 130 size (711)", "output",
   "The standard 130-size hobby motor in toys and fans: 4.5 to 9 V, about 9,100 rpm without load, two solder tabs.",
   '''
   """Adafruit 711 DC hobby motor. Units: mm. Body 27.5 x 20 x 15 mm and shaft 8 mm long x 2 mm diameter from the page; tabs and end cap approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("can", 27.5, 20.0, 15.0, 0, 0, 0, kit.mat("m_can", (0.72, 0.73, 0.75), 1, .38), 5.0)
   kit.box("cap", 4.0, 16.0, 11.0, 15.5, 0, 2.0, kit.mat("m_cap", (0.05, 0.05, 0.05), 0, .6), 1.0)
   kit.cyl("boss", 3.0, 2.0, -14.5, 0, 7.5, P["steel"], 32, axis="X")
   kit.cyl("shaft", 1.0, 8.0, -19.0, 0, 7.5, P["tin"], 24, axis="X")
   kit.part_anchor("shaft", -23.5, 0, 7.5)
   kit.part_anchor("can", 0, 0, 15.5)
   for nm, y in (("LEAD_A", -4.0), ("LEAD_B", 4.0)):
       kit.box(f"tab_{nm}", 6.0, 1.0, 0.4, 19.0, y, 7.0, P["gold"])
       kit.pin_anchor(nm, 24.5, y, 7.2)
   kit.export()
   ''',
   [pin("LEAD_A", "Tab A", "lead", "A solder tab on the rear of the motor. Either tab can take the positive supply; swapping them reverses the spin.", ["terminal"]),
    pin("LEAD_B", "Tab B", "lead", "The other solder tab. Both go to a driver's motor outputs.", ["terminal"])],
   [part("shaft", "Output shaft", "8 mm long, 2 mm diameter. Fit a gear, fan blade or wheel."),
    part("can", "Motor can", "The steel case holds the magnets and the brushes.")],
   [["Rated voltage", "6.0VDC (page)"], ["Operating range", "4.5 to 9VDC (page)"], ["No-load current", "70 mA max (page)"], ["No-load speed", "9100 ±1800 rpm (page)"],
    ["Loaded current", "250 mA max (page)"], ["Loaded speed", "4500 ±1500 rpm (page)"], ["Starting torque", "20 g*cm (page)"], ["Stall current", "500mA max (page)"],
    ["Body", "27.5mm x 20mm x 15mm (page)"], ["Shaft", "8mm x 2mm diameter (page)"], ["Weight", "17.5 grams (page)"]],
   ["Do not connect it to an Uno pin: stall current reaches 500mA, far above a pin's limit. Use a driver such as the tb6612fng, drv8833 or l293d on this site.",
    "A motor is a coil and kicks back when it stops suddenly. Driver chips have the needed diodes; a bare transistor needs a flyback diode.",
    "A brushed motor makes electrical noise that can reset a microcontroller on the same supply; a 0.1 uF ceramic capacitor across the tabs helps.",
    "The page gives a starting voltage of 2.0: below that it will not start turning."],
   [S("Adafruit product page 711", AF + "711", "all electrical and size numbers"),
    S("Adafruit 711 datasheet (PDF)", "https://cdn-shop.adafruit.com/product-files/711/P711+C26-001+datasheet.pdf", "manufacturer datasheet for the same motor")],
   "Can size and shaft follow the product page; tabs, end cap and rounding are approximate.", "Spin through a driver", "hobby_motor", sketch_dc_driver("130 hobby motor forward, coast, reverse"), camera=(50, 40, 40))

# ------------------------------------------------------------------ NEMA 17 stepper (324)
mk("adafruit-nema17-stepper", "Adafruit NEMA 17 bipolar stepper 200 steps/rev (324)", "output",
   "A 42 mm square, 4-wire bipolar stepper: 1.8 degrees per step, 12 V and 350 mA per winding. Needs two H-bridges, so use a stepper driver board.",
   '''
   """Adafruit 324 stepper (42 mm class). Units: mm. 42 mm square body, 31 mm hole spacing, 5 mm shaft 24 mm long from the page; body length (about 34 mm) from the datasheet."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 42.0, 42.0, 22.0, 0, 0, 6.0, kit.mat("st_body", (0.03, 0.03, 0.035), 0, .5), 0.8)
   kit.box("front", 42.0, 42.0, 6.0, 0, 0, 28.0, P["steel"], 0.8)
   kit.box("back", 42.0, 42.0, 6.0, 0, 0, 0.0, P["steel"], 0.8)
   kit.cyl("boss", 11.0, 2.0, 0, 0, 34.0, P["steel"], 48)
   kit.cyl("shaft", 2.5, 24.0, 0, 0, 34.0, P["tin"], 32)
   for sx in (-15.5, 15.5):
       for sy in (-15.5, 15.5):
           kit.cyl("m3_hole", 1.5, 6.2, sx, sy, 28.0, kit.mat("void", (0, 0, 0), 0, 1), 16)
   kit.part_anchor("shaft", 0, 0, 60.0)
   kit.part_anchor("coils", 0, 21.5, 17.0)
   kit.part_anchor("mount", 15.5, 15.5, 34.5)
   cols = [("A1_RED", (0.85, 0.08, 0.05)), ("A2_YELLOW", (0.95, 0.85, 0.1)), ("B1_GREEN", (0.1, 0.65, 0.2)), ("B2_GRAY", (0.55, 0.55, 0.55))]
   for i, (nm, col) in enumerate(cols):
       x = -3.81 + i * 2.54
       kit.cyl(f"wire_{nm}", 0.6, 22.0, x, 32.0, 3.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="Y")
       kit.pin_anchor(nm, x, 44.0, 3.0)
   kit.export()
   ''',
   [pin("A1_RED", "Coil 1 - Red", "lead", "One end of winding 1 (the red/yellow pair, about 35 ohm). Swapping the two wires of one coil reverses the direction.", ["coil 1"]),
    pin("A2_YELLOW", "Coil 1 - Yellow", "lead", "The other end of winding 1.", ["coil 1"]),
    pin("B1_GREEN", "Coil 2 - Green", "lead", "One end of winding 2 (the green/gray pair).", ["coil 2"]),
    pin("B2_GRAY", "Coil 2 - Gray/Brown", "lead", "The other end of winding 2. Adafruit's page says Brown/Gray depending on the batch.", ["coil 2"])],
   [part("shaft", "5 mm drive shaft", "24 mm long with a machined flat for a set screw."),
    part("coils", "Two windings", "Four wires = two separate coils; each needs a full H-bridge to reverse its current."),
    part("mount", "M3 mounting holes", "31 mm square spacing, 3 mm metric screws.")],
   [["Steps per revolution", "200 steps per revolution, 1.8 degrees (page)"], ["Coil 1", "Red & Yellow wire pair (page)"], ["Coil 2", "Green & Brown/Gray wire pair (page)"], ["Leads", "4-wire, 8 inch leads (page)"],
    ["Body", "42mm/1.65\" square body (page)"], ["Mounting holes", "31mm/1.22\" square mounting holes, 3mm metric screws (M3) (page)"], ["Shaft", "5mm diameter drive shaft, 24mm long, with a machined flat (page)"],
    ["Rated", "12V rated voltage at 350mA max current (page)"], ["Holding torque", "28 oz*in, 20 N*cm, 2 Kg*cm holding torque per phase (page)"], ["Winding resistance", "35 ohms per winding (page; datasheet table: 34)"]],
   ["A bipolar stepper needs two full H-bridges. Use the a4988 or drv8825 (STEP/DIR), or the tb6612fng/drv8833 on this site; the uln2003a is for unipolar motors like the 28BYJ-48 and will not drive this one.",
    "Pair the wires with a multimeter if the colours are unclear: the two wires of one coil read about 35 ohms, wires from different coils read open. Wrong pairing only makes it shake.",
    "Do not unplug or plug the motor while the driver is powered: the inductive spike can kill the driver.",
    "The page says it can be driven at a lower voltage, but the torque will drop; with a current-limited driver (A4988/DRV8825) set the limit to about 350mA per coil.",
    "The datasheet image is for a 34 mm-long XY42STH34-0354A and lists 34 ohm; the product page says 35 ohms per winding."],
   [S("Adafruit product page 324", AF + "324", "steps, coil wire pairs, size, shaft, voltage, current, torque, resistance"),
    S("Adafruit 324 datasheet (JPG)", "https://cdn-shop.adafruit.com/product-files/324/P324+C140-A+datasheet.jpg", "wiring diagram (A red, C yellow, B gray, D green), body length")],
   "Body width, shaft length and hole spacing follow the product page; body length is from the datasheet drawing; the wire exit is approximate.", "Step with an A4988 driver", "nema17_step",
   """
   // Turn the NEMA 17 one revolution each way through an A4988 or DRV8825 driver board.
   // Wiring: D3 -> STEP, D2 -> DIR, driver 1A/1B -> red/yellow, 2A/2B -> green/gray, 12 V -> VMOT (+100 uF), logic 5 V, shared GND.

   const int STEP = 3, DIR = 2;

   void spin(bool fwd, int steps) {
     digitalWrite(DIR, fwd);
     for (int i = 0; i < steps; i++) {
       digitalWrite(STEP, HIGH); delayMicroseconds(1000);
       digitalWrite(STEP, LOW);  delayMicroseconds(1000);
     }
   }

   void setup() {
     pinMode(STEP, OUTPUT);
     pinMode(DIR, OUTPUT);
   }

   void loop() {
     spin(true, 200);     // 200 full steps = one turn
     delay(500);
     spin(false, 200);
     delay(500);
   }
   """, camera=(70, 80, 70))

# ------------------------------------------------------------------ vibration disc 1201
mk("adafruit-vibration-motor-disc", "Adafruit vibrating mini motor disc (1201)", "output",
   "A sealed 10 mm coin-shaped vibration motor for haptic feedback: red wire positive, blue negative, 2 to 5 V.",
   '''
   """Adafruit 1201 vibrating mini motor disc. Units: mm. 10 mm diameter, 2.7 mm thick from the page; wire length approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("disc", 5.0, 2.7, 0, 0, 0, P["steel"], 48)
   kit.cyl("wire_RED", 0.4, 25.0, 17.5, -1.2, 1.2, kit.mat("w_red", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
   kit.cyl("wire_BLUE", 0.4, 25.0, 17.5, 1.2, 1.2, kit.mat("w_blue", (0.1, 0.2, 0.85), 0, .5), 12, axis="X")
   kit.part_anchor("disc", 0, 0, 3.5)
   kit.pin_anchor("RED", 30.5, -1.2, 1.2)
   kit.pin_anchor("BLUE", 30.5, 1.2, 1.2)
   kit.export()
   ''',
   [pin("RED", "Red (+)", "lead", "Positive wire. 2 to 5 V; a higher voltage means stronger vibration and more current.", ["red wire"]),
    pin("BLUE", "Blue (-)", "lead", "Negative wire, to ground or to the transistor that switches it.", ["blue wire"])],
   [part("disc", "Sealed vibration disc", "An off-centre weight spins inside the sealed case, so the whole disc shakes.")],
   [["Size", "10mm diameter, 2.7mm thick (page)"], ["Voltage", "2V - 5V (page)"], ["Current at 5 V", "100mA (page)"], ["Current at 4 V", "80mA (page)"], ["Current at 3 V", "60mA (page)"], ["Current at 2 V", "40mA (page)"],
    ["Speed at 5 V", "11000 RPM (page)"], ["Weight", "0.9 gram (page)"]],
   ["Up to 100mA is more than an Uno pin should give. Switch it with a small transistor such as the PN2222 the page suggests, or use a driver such as the drv8833.",
    "The page says a 100 to 1000 ohm series resistor lets you run it from a pin at reduced strength.",
    "It is a motor: add a flyback diode when switching it with a transistor.",
    "Stick it firmly to the thing that should vibrate; a loose disc just buzzes in the air."],
   [S("Adafruit product page 1201", AF + "1201", "size, voltage, currents, speed, wire colours"),
    S("Adafruit 1201 datasheet (PDF)", "https://cdn-shop.adafruit.com/product-files/1201/P1012_datasheet.pdf", "manufacturer specification of the 10B27.3018 motor")],
   "Diameter and thickness follow the product page; wire length is approximate.", "Buzz pattern via a transistor", "vibe_disc",
   """
   // Three short buzzes every two seconds.
   // Wiring: D9 -> 1 kOhm -> NPN transistor base (PN2222), emitter -> GND, motor red -> 5 V, motor blue -> collector,
   // 1N4001 diode across the motor (stripe toward the 5 V side).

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

# ------------------------------------------------------------------ peristaltic pump 3910
mk("adafruit-peristaltic-pump", "Adafruit peristaltic pump 5-6 V (3910)", "output",
   "A geared DC motor that squeezes silicone tubing, so liquid never touches the pump: 5 to 6 V, 500 mA, up to 100 mL/min, direction reverses with polarity.",
   '''
   """Adafruit 3910 peristaltic pump. Units: mm. 27.8 mm motor diameter, 66.8 mm total length, 3.7 mm mounting holes 50 mm apart from the page; the rest approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.cyl("motor", 13.9, 30.0, 0, -15.0, 13.9, P["steel"], 64, axis="Y")
   kit.box("head", 50.0, 36.8, 27.8, 0, 18.4, 0, kit.mat("pump_white", (0.88, 0.88, 0.85), 0, .5), 2.0)
   kit.cyl("rotor", 11.0, 2.0, 0, 18.4, 27.8, P["steel"], 48)
   kit.cyl("tube_in", 2.5, 25.0, -20.0, 52.0, 10.0, kit.mat("silicone", (0.8, 0.8, 0.78), 0, .4), 20, axis="Y")
   kit.cyl("tube_out", 2.5, 25.0, 20.0, 52.0, 10.0, kit.mat("silicone", (0.8, 0.8, 0.78), 0, .4), 20, axis="Y")
   kit.part_anchor("head", 0, 18.4, 30.5)
   kit.part_anchor("tube_in", -20.0, 65.0, 10.0)
   kit.part_anchor("tube_out", 20.0, 65.0, 10.0)
   kit.cyl("wire_A", 0.6, 25.0, -1.27, -42.5, 13.9, kit.mat("w_a", (0.85, 0.08, 0.05), 0, .5), 12, axis="Y")
   kit.cyl("wire_B", 0.6, 25.0, 1.27, -42.5, 13.9, kit.mat("w_b", (0.05, 0.05, 0.05), 0, .5), 12, axis="Y")
   kit.pin_anchor("LEAD_A", -1.27, -56.0, 13.9)
   kit.pin_anchor("LEAD_B", 1.27, -56.0, 13.9)
   kit.export()
   ''',
   [pin("LEAD_A", "Motor lead A", "lead", "One motor wire. Swapping A and B makes the pump push fluid the other way.", ["motor"]),
    pin("LEAD_B", "Motor lead B", "lead", "The other motor wire. Neither is ground; both go to a driver's outputs.", ["motor"])],
   [part("head", "Roller head", "A 'clover' of rollers presses the tube; the fluid is pushed ahead of each roller."),
    part("tube_in", "Tube", "Silicone tube, 3.5 mm inside and 5 mm outside diameter."),
    part("tube_out", "Tube", "The second half-metre tube on the other barb.")],
   [["Motor voltage", "5 to 6 VDC (page)"], ["Motor current", "500mA (page)"], ["Flow rate", "up to 100 mL/min (page)"], ["Working temperature", "0℃ - 40℃ (page)"],
    ["Weight", "104 grams (page)"], ["Dimensions", "27.8mm diameter motor, 66.8mm total length (page)"], ["Mounting holes", "3.7mm diameter, 50mm center-to-center distance (page)"],
    ["Tube", "approx 530mm; inner diameter 3.5mm, outer diameter 5mm (page)"]],
   ["500mA is far beyond an Uno pin. The page suggests a power transistor (on/off) or a motor driver chip such as the L293D; on this site use the l293d, drv8833 or tb6612fng.",
    "Pump direction follows the polarity, so a driver with reverse lets you pump both ways; PWM changes the flow rate (page).",
    "The page warns that the included tubing is not sterile and not FDA/USDA compliant: sterilise it, or replace it, before using it for food or drink.",
    "This is the 5 to 6 V version; Adafruit also sells a 12 V pump (page), so do not connect this one to 12 V."],
   [S("Adafruit product page 3910", AF + "3910", "voltage, current, flow, dimensions, tube, mounting holes")],
   "Motor diameter, overall length, mounting-hole spacing and tube diameters follow the product page; the head's shape is approximate.", "Pump forward and back", "peristaltic",
   sketch_dc_driver("Peristaltic pump: 2 s forward, pause, 2 s reverse"), camera=(100, 100, 70))

# ------------------------------------------------------------------ submersible pump 4547
mk("adafruit-submersible-pump", "Adafruit submersible 3 V water pump, vertical (4547)", "output",
   "A tiny 3 V, 100 mA pump for fountains and plant watering. It must stay under water; reversing the polarity does not make it suck.",
   '''
   """Adafruit 4547 submersible pump. Units: mm. 45 mm long body, 23.5 mm diameter from the page; inlet and outlet shapes approximate."""
   import kit
   kit.start()
   P = kit.palette()
   blk = kit.mat("pump_blk", (0.03, 0.03, 0.035), 0, .5)
   kit.cyl("body", 11.75, 45.0, 0, 0, 0, blk, 64)
   kit.cyl("outlet", 3.0, 8.0, 0, 6.0, 45.0, blk, 24)
   kit.box("inlet", 8.0, 3.0, 8.0, 0, 11.75, 15.0, P["steel"], 0.3)
   kit.part_anchor("outlet", 0, 6.0, 55.0)
   kit.part_anchor("inlet", 0, 14.0, 19.0)
   kit.cyl("wire_A", 0.6, 30.0, -1.27, -15.0, 3.0, kit.mat("w_a", (0.85, 0.08, 0.05), 0, .5), 12, axis="Y")
   kit.cyl("wire_B", 0.6, 30.0, 1.27, -15.0, 3.0, kit.mat("w_b", (0.05, 0.05, 0.05), 0, .5), 12, axis="Y")
   kit.pin_anchor("LEAD_A", -1.27, -31.0, 3.0)
   kit.pin_anchor("LEAD_B", 1.27, -31.0, 3.0)
   kit.export()
   ''',
   [pin("LEAD_A", "Power lead A", "lead", "One of the two power wires (the cable is 1 m long). Swapping them does not reverse the flow: the pump only ever pushes water out.", ["motor"]),
    pin("LEAD_B", "Power lead B", "lead", "The other power wire. Both go to a transistor or driver, not an Uno pin.", ["motor"])],
   [part("inlet", "Side inlet", "Water is sucked in from the side of the plastic casing."),
    part("outlet", "Outlet", "A tubing port; push a tube onto it.")],
   [["Voltage", "powered with 3V (page)"], ["Current", "draws 100mA (page)"], ["Wire length", "1 meter (page)"], ["Pump body", "45mm long (page)"], ["Pump body diameter", "23.5mm (page)"]],
   ["It is just the pump and its wires: tubing is not included (page).",
    "Do not run it dry. The page says it must be primed by keeping it inside water at all times, and it is not for drinking water.",
    "100mA is too much for an Uno pin; use a transistor or a driver (drv8833, l293d, tb6612fng on this site). PWM changes the flow rate (page).",
    "Reversing the polarity does not turn it into a suction device (page): it only pumps water."],
   [S("Adafruit product page 4547", AF + "4547", "voltage, current, wire length, body size, notes"),
    S("Adafruit 4547 specification drawing (JPG)", "https://cdn-shop.adafruit.com/product-files/4547/4547_C144374-001+vertical+pump+specs.jpg", "manufacturer drawing")],
   "Body length and diameter follow the product page; inlet and outlet shapes are approximate.", "Water the plant for 3 s", "submersible_pump",
   sketch_dc_driver("Submersible pump: on for 3 s through a driver (keep the pump under water!)"), camera=(60, 80, 50))

# ------------------------------------------------------------------ 5 V fan 3368
mk("adafruit-fan-5v-3368", "Adafruit miniature 5 V cooling fan 30 mm (3368)", "output",
   "A 30 x 30 x 8 mm brushless 5 V fan that draws 0.2 A: it has its own driver electronics, so it simply connects to 5 V and ground.",
   '''
   """Adafruit 3368 miniature fan. Units: mm. 30 x 30 x 8 mm, 80 mm wire from the page; blades and screw holes approximate."""
   import kit
   kit.start()
   P = kit.palette()
   blk = kit.mat("fan_black", (0.03, 0.03, 0.035), 0, .5)
   kit.box("frame", 30.0, 30.0, 8.0, 0, 0, 0, blk, 1.0)
   kit.cyl("hub", 6.0, 8.5, 0, 0, 0, P["steel"], 32)
   for k in range(7):
       kit.box("blade", 10.0, 2.5, 0.8, 0, 0, 3.0, blk).rotation_euler[2] = k * 0.8976
   kit.part_anchor("rotor", 0, 0, 9.0)
   kit.part_anchor("frame", 14.0, 14.0, 8.5)
   kit.cyl("wire_VCC", 0.6, 30.0, 30.0, -1.27, 4.0, kit.mat("w_r", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
   kit.cyl("wire_GND", 0.6, 30.0, 30.0, 1.27, 4.0, kit.mat("w_k", (0.05, 0.05, 0.05), 0, .5), 12, axis="X")
   kit.pin_anchor("VCC", 46.0, -1.27, 4.0)
   kit.pin_anchor("GND", 46.0, 1.27, 4.0)
   kit.export()
   ''',
   [pin("VCC", "5 V", "power", "Fan supply, 5 V. Adafruit's photo plugs it into the 5V and GND pins of a Raspberry Pi; the page does not state wire colours, so check the + / - marking on yours.", ["power"], accepts=[5, 5]),
    G("GND", "GND", "Ground.", ["power"])],
   [part("rotor", "Brushless rotor", "A motor with its own driver inside the hub: it needs only DC power."),
    part("frame", "Frame", "30 mm square; mounting screws and nuts are included.")],
   [["Operating voltage", "5V (page)"], ["Current", "0.2 A (page)"], ["Type", "Brushless DC fan (page)"], ["Size", "30mm x 30mm x 8mm (page)"], ["Wire length", "3.25\" / 80mm (page)"], ["Weight", "6.2g (page)"]],
   ["A fan with built-in electronics has a + and a -: wire it the right way round before powering it.",
    "0.2 A is fine from the Uno's 5 V pin when it is USB-powered, but never from a data pin; to switch it on and off use a transistor (for example 2n2222a-to18 on this site).",
    "It is rated for 5V only: do not connect it to 9 V or 12 V."],
   [S("Adafruit product page 3368", AF + "3368", "voltage, current, type, size, wire length")],
   "Size and wire length follow the product page; blade shape is approximate.", "Fan on 5 V", "fan_on",
   """
   // The fan is wired straight to the Uno's 5 V and GND pins, so it runs whenever the board is powered.
   // Nothing to program: this sketch only prints a reminder.

   void setup() {
     Serial.begin(9600);
     Serial.println("Fan is powered from the 5 V pin (0.2 A).");
   }

   void loop() {
     delay(1000);
   }
   """, wiring=[{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"}], camera=(55, 55, 45))

# ------------------------------------------------------------------ continuous rotation servos
SERVO_BUILD = '''
   """{doc} Units: mm. {dim}"""
   import kit
   kit.start()
   P = kit.palette()
   blue = kit.mat("servo_body", {col}, 0, .5)
   kit.box("case", {L}, {W}, {H}, 0, 0, 0, blue, 0.6)
   kit.box("tabs", {T}, {W}, 2.0, 0, 0, {tabz}, blue, 0.4)
   kit.cyl("tower", {tr}, 4.0, {sx}, 0, {H}, blue, 40)
   kit.cyl("shaft", 2.4, 3.0, {sx}, 0, {H} + 4.0, P["tin"], 24)
   kit.box("horn", {horn}, 6.0, 1.6, {sx}, 0, {H} + 6.0, kit.mat("horn", (0.95, 0.95, 0.93), 0, .5), 1.0)
   kit.part_anchor("shaft", {sx}, 0, {H} + 9.0)
   kit.part_anchor("gears", {gx}, 0, {H} * 0.6)
   x0 = {L} / 2 + 30.0
   cols = {{"GND": (0.35, 0.18, 0.08), "VCC": (0.85, 0.08, 0.05), "SIG": (0.95, 0.55, 0.05)}}
   for i, (nm, col) in enumerate(cols.items()):
       y = -1.27 + i * 1.27
       kit.cyl(f"wire_{{nm}}", 0.5, 30.0, {L} / 2 + 15.0, y, 5.0, kit.mat(f"w_{{nm}}", col, 0, .5), 12, axis="X")
       kit.pin_anchor(nm, x0 + 4.0, -2.54 + i * 2.54, 5.0)
   kit.box("plug", 4.0, 7.6, 2.6, x0, 0, 3.7, P["plastic"], 0.2)
   kit.part_anchor("plug", x0, 0, 7.0)
   kit.export()
   '''

CR_GOTCHA = ["It is not a position servo: write(90) (1500 us) is stop, higher numbers spin one way and lower ones the other, with speed set by distance from 90. You cannot ask for an angle.",
             "If it creeps at 'stop', trim in software with writeMicroseconds(1500) or the small adjustment hole if your unit has one.",
             "A loaded motor draws far more than at idle; power it from a separate 5 V supply and join the grounds, not from an Arduino pin."]
SERVO_WIRING = [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "SIG", "to": "arduino-uno-r3:D9"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"}]
SERVO_SKETCH = """
   // Continuous rotation servo: 90 = stop, below = one way, above = the other.
   // Wiring: signal -> D9, V+ -> 5 V (a separate supply is safer), ground -> GND.

   #include <Servo.h>

   Servo s;

   void setup() {
     s.attach(9);
   }

   void loop() {
     s.write(0);    // full speed one way
     delay(2000);
     s.write(90);   // stop
     delay(1000);
     s.write(180);  // full speed the other way
     delay(2000);
     s.write(90);
     delay(1000);
   }
   """

mk("adafruit-fs90r-servo", "Adafruit continuous rotation micro servo FS90R (2442)", "output",
   "A 9 g micro servo modified to spin freely: a pulse of 1500 us stops it, shorter or longer pulses spin it one way or the other. Often used for tiny wheeled robots.",
   SERVO_BUILD.format(doc="FeeTech FS90R continuous rotation micro servo.", dim="Body 23.2 x 12.5 x 22 mm (FeeTech drawing: A 23.2, B 12.5, C 22); tabs, horn, cable approximate.",
                      col="(0.05, 0.08, 0.35)", L=23.2, W=12.5, H=22.0, T=32.6, tabz=16.0, tr=5.5, sx=-5.5, horn=18.0, gx=4.0),
   [G("GND", "Ground", "Ground, shared with the board sending the signal.", ["wire"]),
    pin("VCC", "V+", "power", "4.8 to 6 V (FeeTech spec table lists 4.8 V and 6 V).", ["wire"], accepts=[4.8, 6]),
    pin("SIG", "Signal", "sig_in", "The orange control wire (page). 1500 us pulse = stop, 700 to 2300 us is the pulse range (FeeTech spec).", ["orange wire"])],
   [part("shaft", "Output shaft (21 teeth)", "Fits the five horns in the bag; spline count 21 per the page."),
    part("gears", "Plastic gears", "Nylon and POM gears; a light-duty 1.5 kg.cm servo."),
    part("plug", "Connector", "Three-pin servo plug.")],
   [["Operating voltage", "4.8v / 6v (page)"], ["No-load speed", "110RPM (4.8v) / 130RPM (6v) (page)"], ["Running current (no load)", "100mA (4.8v) / 120mA (6v) (page)"], ["Peak stall torque", "1.3 kg/cm (4.8v) / 1.5 kg/cm (6v) (page)"],
    ["Stall current", "550mA (4.8v) / 650mA (6v) (page)"], ["Pulse width range", "700~2300 us; stop 1500 us (FeeTech spec)"], ["Dimensions", "32mm x 30mm x 12mm (page)"], ["Wire length", "240mm (page)"], ["Weight", "10g (page)"], ["Spline count", "21 (page)"]],
   CR_GOTCHA + ["The FeeTech spec gives a 700 to 2300 us pulse range, 1500 us (+-45) stop and a 90 us dead band; the Servo library's write(0) to write(180) covers 544 to 2400 us, so the extremes may just run flat out."],
   [S("Adafruit product page 2442", AF + "2442", "speed, current, torque, size, wire length, spline count, orange control wire"),
    S("FeeTech FS90R specification (PDF)", "https://cdn-shop.adafruit.com/product-files/2442/FS90R-V2.0_specs.pdf", "pulse width range, stop position, dead band, drawing")],
   "Case size follows the FeeTech drawing (23.2 x 12.5 x 22 mm); tabs, horn and cable are approximate, and only the orange wire colour is stated by the source.", "Spin, stop, spin back", "fs90r",
   SERVO_SKETCH, libs=("Servo",), wiring=SERVO_WIRING, interfaces=["PWM (servo pulse)"], camera=(55, 40, 45))

mk("adafruit-fs5103r-servo", "Adafruit continuous rotation servo FS5103R (154)", "output",
   "A standard-size continuous rotation servo: 4.8 to 6 V, about 3 kg.cm of torque, 500 to 2500 us pulses, 90 means stop.",
   SERVO_BUILD.format(doc="FeeTech FS5103R continuous rotation servo.", dim="Page lists 37 x 54 x 20 mm overall; the split into case and tabs is approximate.",
                      col="(0.03, 0.03, 0.035)", L=40.0, W=20.0, H=37.0, T=54.0, tabz=26.0, tr=7.0, sx=-10.0, horn=36.0, gx=8.0),
   [G("GND", "-", "Ground, shared with the board sending the signal (FeeTech interface diagram: S, +, -).", ["wire"]),
    pin("VCC", "+", "power", "4.8V~6V, 5V works best (page).", ["wire"], accepts=[4.8, 6]),
    pin("SIG", "S (signal)", "sig_in", "Control pulse: 2V-5V high, 20ms period, 500us-2500us (FeeTech spec).", ["signal"])],
   [part("shaft", "Output shaft (25 teeth)", "Spline count 25 per the page."),
    part("gears", "Plastic gears", "Plastic gears and plastic case (FeeTech spec title)."),
    part("plug", "Connector", "30 cm cable ending in a three-pin servo plug.")],
   [["Operating voltage", "4.8V~6V (5V works best) (page)"], ["Average speed", "~0.18sec/60° (page)"], ["Stall torque (4.8V)", "3kg.cm/41.74oz.in (page)"], ["Stall torque (6V)", "3.2kg.com/44.52oz.in (page)"],
    ["Required pulse", "500us-2500us (page)"], ["Connector wire length", "30cm / 11.8\" (page)"], ["Dimensions", "37mm x 54mm x 20mm (page)"], ["Weight (no horns)", "40g (page)"], ["Spline count", "25 (page)"]],
   CR_GOTCHA + ["Adafruit notes this revision no longer has the hole to adjust the zero point, so fix creep in software."],
   [S("Adafruit product page 154", AF + "154", "voltage, speed, torque, pulse, size, wire length, spline count"),
    S("FeeTech FS5103R specification (PDF)", "https://cdn-shop.adafruit.com/product-files/154/P154+C50-003+FS5103R+SPEC.pdf", "interface definition (S, +, -), signal voltage, pulse width")],
   "Overall size follows the product page; the case/tab split, horn and cable are approximate. Wire colours are not stated by the source (the model shows the usual brown/red/orange).", "Spin, stop, spin back", "fs5103r",
   SERVO_SKETCH, libs=("Servo",), wiring=SERVO_WIRING, interfaces=["PWM (servo pulse)"], camera=(70, 60, 60))
