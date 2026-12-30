"""Batch essentials_4: more Pololu micro metal gearmotors and NEMA 11 steppers, a 20x4 character LCD, the DFRobot L298N board,
the SparkFun nRF24L01+ breakout and Adafruit's mini PIR. Sources named in each part."""
from batch_essentials_0 import *
from batch_essentials_3 import stepper, STEP_SKETCH, STEP_GOTCHA

PO = "https://www.pololu.com/product/"
AF = "https://www.adafruit.com/product/"

MM_BUILD = '''
   """Pololu micro metal gearmotor ({name}). Units: mm. Gearbox cross section 10 x 12 mm and shaft 9 mm long x 3 mm D from the product page; lengths and terminals approximate."""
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
       kit.box(f"tab_{{nm}}", 4.0, 0.5, 1.2, 16.5, y, 5.4, P["gold"])
       kit.pin_anchor(nm, 20.0, y, 6.0)
   kit.export()
   '''


def micro_metal(cid, num, label, ratio, brush, volts, rpm, ma, torque, amps, carbon):
    mk(cid, f"Pololu {label} micro metal gearmotor {brush} ({num})", "output",
       f"A thumb-sized brushed gearmotor with a {ratio}:1 gearbox, {volts} V, {rpm} RPM at no load (10 x 12 mm gearbox, 3 mm D-shaft).",
       MM_BUILD.format(name=f"{label} {brush}"),
       [pin("TERM_A", "Motor terminal A", "lead", "One of the two terminals on the back of the motor. Solder a wire here; swap the two to reverse the spin.", ["motor"]),
        pin("TERM_B", "Motor terminal B", "lead", "The other terminal. Both go to a motor driver's outputs.", ["motor"])],
       [part("gearbox", f"{ratio}:1 gearbox", "Metal gears with brass plates (page)."),
        part("shaft", "D output shaft", "9 mm long, 3 mm diameter, D-shaped."),
        part("motor", f"{brush} motor", "Brushed DC motor." + (" Long-life carbon brushes." if carbon else " Precious-metal brushes."))],
       [["Gearbox", f"10×12 mm cross section; {ratio}:1 with brass plates (page)"], ["Shaft", "9 mm long, 3 mm diameter D-shaped (page)"], ["Voltage", f"{volts} V (page)"],
        ["No-load", f"{rpm} RPM, {ma} mA (page)"], ["Stall (extrapolated)", f"{torque} (page), {amps} A"]],
       ["Stall values are theoretical: the page warns that stalls could damage the motor or gearbox.",
        f"It is a {volts} V motor: do not run it far above that voltage." + (" HPCB motors give the same performance at their own nominal voltage, the 12 V one at half the current of the 6 V one (page)." if carbon else ""),
        "It cannot be driven from an Uno pin: use a motor driver such as the drv8833, tb6612fng or pololu-drv8833 on this site.",
        "Pololu sells the same size with a 12 CPR encoder or an extended shaft; this entry is the plain version without encoder."],
       [S(f"Pololu product page {num}", PO + str(num), "gearbox, shaft, voltage, no-load speed and current, stall values"),
        S("Pololu micro metal gearmotor datasheet (PDF)", "https://www.pololu.com/file/0J1487/pololu-micro-metal-gearmotors-rev-6-2.pdf", "family datasheet")],
       "Gearbox cross section and shaft follow the product page; the motor length and terminal position are approximate.", "Spin through a driver", f"micro_metal_{num}",
       sketch_dc_driver("Micro metal gearmotor forward, coast, reverse"), camera=(40, 35, 30))


micro_metal("pololu-micro-metal-gearmotor-hpcb-12v-10", 3037, "10:1", "9.96", "HPCB 12V", 12, 3400, 80, "0.17 kg⋅cm (2.4 oz⋅in)", "0.75", True)
micro_metal("pololu-micro-metal-gearmotor-hpcb-12v-100", 3041, "100:1", "100.37", "HPCB 12V", 12, 330, 80, "1.3 kg⋅cm (18 oz⋅in)", "0.75", True)
micro_metal("pololu-micro-metal-gearmotor-hpcb-6v-50", 3063, "50:1", "51.45", "HPCB 6V", 6, 650, 150, "0.74 kg⋅cm (10 oz⋅in)", "1.5", True)
micro_metal("pololu-micro-metal-gearmotor-hpcb-6v-75", 3064, "75:1", "75.81", "HPCB 6V", 6, 430, 150, "1.1 kg⋅cm (15 oz⋅in)", "1.5", True)

# ------------------------------------------------------------------ Pololu NEMA 11 steppers
stepper("pololu-stepper-nema11-1205", "Pololu bipolar stepper 200 steps/rev 28x32 mm 3.8 V 0.67 A (1205)",
        "A NEMA 11 bipolar stepper: 200 steps per revolution, 670 mA per coil at 3.8 V, 5 mm D-shaft.",
        "Pololu 1205 (SY28STH32-0674A) NEMA 11 stepper.", 28.0, 32.0, 11.0, 2.5, 18.0,
        [["Size", "28 mm square × 32 mm, not including the shaft (NEMA 11) (page)"], ["Weight", "110 g (4 oz) (page)"], ["Shaft", "5 mm “D” (page)"], ["Steps per revolution", "200 (page)"],
         ["Current rating", "670 mA per coil (page)"], ["Voltage rating", "3.8 V (page)"], ["Resistance", "5.6 Ω per coil (page)"], ["Holding torque", "600 g-cm (8.3 oz-in) (page)"], ["Inductance", "4.2 mH per coil (page)"], ["Lead length", "30 cm (12″) (page)"]],
        STEP_GOTCHA + ["The hole spacing and shaft length are not on the product page; the model uses estimates."],
        [S("Pololu product page 1205", PO + "1205", "size, steps, current, voltage, resistance, holding torque, wire pairs"),
         S("SY28STH32-0674A datasheet (PDF)", "https://www.pololu.com/file/0J686/SY28STH32-0674A.pdf", "manufacturer datasheet")],
        "Square size and length follow the product page; the shaft length, holes and leads are approximate.", "One turn each way", "stepper_1205", STEP_SKETCH, (55, 60, 55))

stepper("pololu-stepper-nema11-1206", "Pololu bipolar stepper 200 steps/rev 28x45 mm 4.5 V 0.67 A (1206)",
        "A longer NEMA 11 bipolar stepper: 200 steps per revolution, 670 mA per coil at 4.5 V, 950 g-cm holding torque.",
        "Pololu 1206 (SY28STH45-0674A) NEMA 11 stepper.", 28.0, 45.0, 11.0, 2.5, 18.0,
        [["Size", "28 mm square × 45 mm, not including the shaft (NEMA 11) (page)"], ["Weight", "140 g (5 oz) (page)"], ["Shaft", "5 mm “D” (page)"], ["Steps per revolution", "200 (page)"],
         ["Current rating", "670 mA per coil (page)"], ["Voltage rating", "4.5 V (page)"], ["Resistance", "6.8 Ω per coil (page)"], ["Holding torque", "950 g-cm (13 oz-in) (page)"], ["Inductance", "4.9 mH per coil (page)"], ["Lead length", "30 cm (12″) (page)"]],
        STEP_GOTCHA + ["The hole spacing and shaft length are not on the product page; the model uses estimates."],
        [S("Pololu product page 1206", PO + "1206", "size, steps, current, voltage, resistance, holding torque, wire pairs"),
         S("SY28STH45-0674A datasheet (PDF)", "https://www.pololu.com/file/0J687/SY28STH45-0674A.pdf", "manufacturer datasheet")],
        "Square size and length follow the product page; the shaft length, holes and leads are approximate.", "One turn each way", "stepper_1206", STEP_SKETCH, (55, 70, 55))

# ------------------------------------------------------------------ 20x4 LCD
LCD_NAMES = ["VSS", "VDD", "V0", "RS", "RW", "E", "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "A", "K"]
LCD_TXT = {"VSS": "Ground.", "VDD": "5 V supply (4.5 to 5.5 V on the datasheet).",
           "V0": "Contrast. Connect the wiper of a 10 kOhm pot between 5 V and ground. Wrong contrast shows blocks or nothing.",
           "RS": "Register select: low = command, high = character data.",
           "RW": "Read/write. Tie it to ground (always write).",
           "E": "Enable: a pulse here latches the data.",
           "A": "Backlight anode. Adafruit says the backlight has its resistor included and can be powered from 5 V; add a resistor or PWM to dim it.",
           "K": "Backlight cathode, to ground."}
lcd_pins = []
for i, nm in enumerate(LCD_NAMES, 1):
    if nm == "VSS":
        lcd_pins.append(pin(nm, nm, "gnd", f"Pin {i}. " + LCD_TXT[nm], [f"pin {i}"]))
    elif nm == "VDD":
        lcd_pins.append(pin(nm, nm, "power", f"Pin {i}. " + LCD_TXT[nm], [f"pin {i}"], accepts=[4.5, 5.5]))
    elif nm == "V0":
        lcd_pins.append(pin(nm, nm, "lead", f"Pin {i}. " + LCD_TXT[nm], [f"pin {i}"]))
    elif nm == "A":
        lcd_pins.append(pin(nm, nm, "anode", f"Pin {i}. " + LCD_TXT[nm], [f"pin {i}"]))
    elif nm == "K":
        lcd_pins.append(pin(nm, nm, "cathode", f"Pin {i}. " + LCD_TXT[nm], [f"pin {i}"]))
    elif nm.startswith("D"):
        use = "Used in 4-bit mode." if int(nm[1]) >= 4 else "Unused in 4-bit mode; leave it unconnected."
        lcd_pins.append(pin(nm, nm, "sig_in", f"Pin {i}. Data bit {nm[1]}. " + use, [f"pin {i}"]))
    else:
        lcd_pins.append(pin(nm, nm, "sig_in", f"Pin {i}. " + LCD_TXT[nm], [f"pin {i}"]))

mk("adafruit-lcd-20x4", "Adafruit standard LCD 20x4, white on blue (198)", "display",
   "A 20 characters by 4 rows HD44780-style text display with 16 pins on a 0.1 inch single row. Needs about 6 Uno pins in 4-bit mode.",
   '''
   """20x4 character LCD (2004A, datasheet v3.0). Units: mm. Board 98 x 60 x 13.8 mm and visible area 76 x 26 mm from the datasheet; hole positions and pin row position approximate."""
   import kit
   kit.start()
   P = kit.palette()
   blue = kit.mat("lcd_pcb", (0.02, 0.1, 0.3), 0, .5)
   board = kit.box("pcb", 98.0, 60.0, 1.6, 0, 0, 0, blue)
   for x, y in ((-46.5, -26.5), (46.5, -26.5), (-46.5, 26.5), (46.5, 26.5)):
       kit.drill(board, 1.25, x, y)
       kit.torus("hole_ring", 1.6, 0.2, x, y, 1.6, P["tin"])
   kit.box("bezel", 87.0, 38.0, 6.0, 0, -1.0, 1.6, P["steel"], 0.2)
   kit.box("glass", 76.0, 26.0, 0.3, 0, -1.0, 7.6, kit.mat("lcd_glass", (0.1, 0.2, 0.7), 0, .25))
   cell = kit.mat("cell", (0.08, 0.17, 0.6), 0, .3)
   for row in range(4):
       for col in range(20):
           kit.box("cell", 2.95, 4.35, 0.02, -35.0 + col * 3.7, 9.5 - row * 6.0 - 1.0, 7.95, cell)
   kit.part_anchor("glass", 0, -1.0, 8.5)
   kit.box("controller", 14.0, 14.0, 1.5, -20.0, -1.0, -1.5, P["ic"])
   kit.part_anchor("controller", -20.0, -1.0, -2.6)
   kit.box("backlight", 3.0, 36.0, 2.0, 41.0, -1.0, 1.6, kit.mat("led_diffuser", (0.9, 0.9, 0.85), 0, .4))
   kit.part_anchor("backlight", 41.0, -1.0, 4.0)
   names = @@NAMES@@
   for i, nm in enumerate(names):
       x = (i - 7.5) * 2.54
       kit.cyl("pad", 0.9, 0.04, x, 26.0, 1.6, P["gold"], 20)
       kit.box(f"hdr_{nm}", 2.5, 2.5, 2.5, x, 26.0, -2.5, P["plastic"], 0.12)
       kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, x, 26.0, -9.0, P["gold"])
       kit.pin_anchor(nm, x, 26.0 + (3.0 if i % 2 == 0 else 6.0), 1.8)
   kit.export()
   '''.replace('@@NAMES@@', repr(LCD_NAMES)),
   lcd_pins,
   [part("glass", "Display glass", "20 columns by 4 rows of 5x7 dot characters, white text on a blue background."),
    part("controller", "Controller", "An HD44780-compatible controller (the datasheet names SPLC780D or compatible)."),
    part("backlight", "LED backlight", "Single LED backlight with a resistor included (page).")],
   [["Characters", "20 characters wide, 4 rows (page)"], ["Colours", "White text on blue background (page)"], ["Size", "98 x 60 x 13.8 mm (datasheet)"], ["Viewing area", "76 x 26 mm (datasheet)"],
    ["Supply", "4.5 to 5.5 V; 2.7 to 4.5 V also listed (datasheet)"], ["Backlight current", "38 mA typical, 40 mA max (datasheet)"], ["Connection", "0.1\" pitch, single row (page)"], ["Control", "6 digital lines (page)"]],
   ["The 16-pin order follows the display datasheet: VSS, VDD, V0, RS, RW, E, DB0-DB7, A, K. Some modules in this size are marked with the backlight pins first or have two rows: check the print on your board.",
    "Contrast (V0) must be set with a potentiometer or you see nothing or solid blocks.",
    "Adafruit's page says it changed LCD suppliers in 2021 and the display is otherwise identical and generic; the datasheet linked is the newer supplier's 2004A-V3.0 document.",
    "Tie RW to ground; 4-bit mode needs only RS, E and D4-D7."],
   [S("Adafruit product page 198", AF + "198", "20x4, white on blue, 0.1 inch pitch, 6 digital lines, backlight resistor"),
    S("2004A-V3.0 datasheet (PDF)", "https://cdn-shop.adafruit.com/product-files/198/C1646-001_datasheet.pdf", "pin table, size, supply, backlight current")],
   "Board and glass sizes follow the datasheet; the mounting holes and the pin row position are estimates.", "Hello on four lines", "lcd_20x4",
   """
   // 20x4 LCD in 4-bit mode with the LiquidCrystal library.
   // Wiring: RS -> D12, E -> D11, D4 -> D5, D5 -> D4, D6 -> D3, D7 -> D2,
   //         RW -> GND, VSS -> GND, VDD -> 5V, V0 -> 10 kOhm pot wiper,
   //         A -> 5V (resistor is on the module), K -> GND

   #include <LiquidCrystal.h>

   LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

   void setup() {
     lcd.begin(20, 4);
     lcd.print("Line 1");
     lcd.setCursor(0, 1); lcd.print("Line 2");
     lcd.setCursor(0, 2); lcd.print("Line 3");
     lcd.setCursor(0, 3); lcd.print("Line 4");
   }

   void loop() {
   }
   """, libs=("LiquidCrystal",), interfaces=["Parallel (4 or 8 bit)"], camera=(40, 110, 110),
   wiring=[{"pin": "VSS", "to": f"{UNO}:GND_1"}, {"pin": "VDD", "to": f"{UNO}:5V"}, {"pin": "RS", "to": f"{UNO}:D12"}, {"pin": "RW", "to": f"{UNO}:GND_2", "tie": True},
           {"pin": "E", "to": f"{UNO}:D11"}, {"pin": "D4", "to": f"{UNO}:D5"}, {"pin": "D5", "to": f"{UNO}:D4"}, {"pin": "D6", "to": f"{UNO}:D3"}, {"pin": "D7", "to": f"{UNO}:D2"},
           {"pin": "A", "to": f"{UNO}:5V", "via": "220 Ohm"}, {"pin": "K", "to": f"{UNO}:GND_3"}])

# ------------------------------------------------------------------ DFRobot L298N board
mk("dfrobot-l298n-dri0002", "DFRobot L298N MDV 2x2A DC motor controller (DRI0002)", "module",
   "A dual H-bridge board built on the L298N: two DC motors, 4.8 to 46 V motor supply, 2 A each. Four logic pins (enable and direction per motor).",
   '''
   """DFRobot DRI0002 L298N motor controller board v1.3. Units: mm. Board 47 x 53 mm from the wiki; component and terminal positions follow the wiki's board drawing, approximate."""
   import kit
   kit.start()
   P = kit.palette()
   board = kit.box("pcb", 47.0, 53.0, 1.6, 0, 0, 0, kit.mat("pcb_k", (0.02, 0.02, 0.025), 0, .5))
   for x, y in ((-20.0, -22.0), (20.0, -22.0), (-20.0, 22.0), (20.0, 22.0)):
       kit.drill(board, 1.6, x, y)
   kit.box("l298", 15.0, 6.0, 12.0, 0, 20.0, 1.6, P["ic"], 0.3)
   kit.box("heatsink", 17.0, 4.0, 14.0, 0, 20.0, 13.6, P["steel"], 0.3)
   kit.part_anchor("l298", 0, 20.0, 28.0)
   kit.part_anchor("motor_a", -17.0, 3.0, 9.0)
   kit.part_anchor("motor_b", 17.0, 3.0, 9.0)
   green = kit.mat("term_green", (0.1, 0.65, 0.2), 0, .5)
   blue = kit.mat("term_blue", (0.1, 0.3, 0.8), 0, .5)
   kit.box("m1_block", 8.0, 12.0, 9.0, -17.0, 3.0, 1.6, green, 0.3)
   kit.box("m2_block", 8.0, 12.0, 9.0, 17.0, 3.0, 1.6, green, 0.3)
   kit.pin_anchor("M1_PLUS", -17.0, 7.0, 11.0)
   kit.pin_anchor("M1_MINUS", -17.0, -1.0, 11.0)
   kit.pin_anchor("M2_PLUS", 17.0, -1.0, 11.0)
   kit.pin_anchor("M2_MINUS", 17.0, 7.0, 11.0)
   kit.box("power_block", 20.0, 8.0, 9.0, 0, -15.0, 1.6, blue, 0.3)
   kit.part_anchor("power", 0, -15.0, 11.5)
   for nm, x in (("VD", -6.5), ("GND", 0.0), ("VS", 6.5)):
       kit.pin_anchor(nm, x, -20.0, 7.0)
   for nm, x, y in (("E1", -14.0, -21.0), ("M1", -11.46, -21.0), ("E2", 11.46, -21.0), ("M2", 14.0, -21.0)):
       kit.box(f"hdr_{nm}", 0.64, 0.64, 8.0, x, y, 1.6, P["gold"], 0.05)
       kit.pin_anchor(nm, x, y - 3.0, 9.6)
   kit.export()
   ''',
   [pin("E1", "E1", "sig_in", "Motor 1 enable (PWM): LOW stops the motor; PWM sets the speed (wiki).", ["motor 1", "PWM"]),
    pin("M1", "M1", "sig_in", "Motor 1 direction: with E1 HIGH, M1 = 0 turns forward, M1 = 1 turns back (wiki).", ["motor 1"]),
    pin("E2", "E2", "sig_in", "Motor 2 enable (PWM).", ["motor 2", "PWM"]),
    pin("M2", "M2", "sig_in", "Motor 2 direction.", ["motor 2"]),
    pin("VD", "VD", "power", "Logic supply, 6.5 to 12 V (wiki). Needs a supply above 5 V: do not connect it to the Uno's 5V pin.", ["logic supply"], accepts=[6.5, 12]),
    pin("GND", "GND", "gnd", "Common ground of the logic and motor supplies: join it to the Arduino's GND.", ["ground"]),
    pin("VS", "VS", "power", "Motor supply, 4.8 to 46 V (wiki).", ["motor supply"], accepts=[4.8, 46]),
    pin("M1_PLUS", "M1 +", "lead", "Motor 1 terminal marked + (the motor's polarity mark).", ["motor 1"]),
    pin("M1_MINUS", "M1 -", "lead", "Motor 1 terminal marked -.", ["motor 1"]),
    pin("M2_PLUS", "M2 +", "lead", "Motor 2 terminal marked +.", ["motor 2"]),
    pin("M2_MINUS", "M2 -", "lead", "Motor 2 terminal marked -.", ["motor 2"])],
   [part("l298", "L298N driver", "The dual full-bridge driver chip with its heatsink."),
    part("motor_a", "Motor 1 terminal", "Screw terminal for the first motor."),
    part("motor_b", "Motor 2 terminal", "Screw terminal for the second motor."),
    part("power", "Power terminal", "VD, GND and VS screw terminals.")],
   [["Logic supply", "6.5~12V (wiki details); 6 ~ 12V (wiki table)"], ["Motor supply Vs", "4.8 ~ 46V (wiki)"], ["Logic current", "36mA (wiki)"], ["Drive current", "2A (wiki)"],
    ["Max power dissipation", "25W (T = 75 degree Celsius) (wiki)"], ["Control signal high", "2.3V = Vin = Vss (wiki)"], ["Control signal low", "-0.3V = Vin = 1.5V (wiki)"],
    ["Module size", "47 mm × 53mm (wiki)"], ["Weight", "About 29g (wiki)"]],
   ["The logic part needs 6.5 to 12 V on VD, so this board needs a supply above 5 V. With the VD=VS jumper shorted, the motor supply also powers the logic: use that only when the motor supply is under 12 V (wiki).",
    "Join the grounds: the board's GND to the Arduino GND, or the logic inputs have no reference.",
    "An L298N drops a lot of voltage inside, so the motors see noticeably less than VS; for low-voltage or battery motors a drv8833 or tb6612fng wastes less.",
    "Each motor uses an enable (PWM) pin and a direction pin; there is no separate brake or standby pin on this board."],
   [S("DFRobot DRI0002 wiki", "https://wiki.dfrobot.com/dri0002/", "specification table, pin labels, power and jumper description, control table"),
    S("DFRobot DRI0002 datasheet (PDF)", "https://dfimg.dfrobot.com/wiki/17611/DRI0002_l298n-dual-motor-controller-module_datasheet_1.0.pdf", "manufacturer datasheet")],
   "Board size follows the wiki; the terminal blocks, header pins and the L298N position are placed from the wiki's board drawing, approximate.", "Two motors, forward and back", "l298n_dri0002",
   """
   // DFRobot DRI0002 L298N board: M1 -> D4, E1 -> D5 (PWM), M2 -> D7, E2 -> D6 (PWM), GND -> GND.
   // Motors on the M1 and M2 screw terminals; motor supply (4.8-46 V) on VS and GND; logic supply 6.5-12 V on VD (or short the VD=VS jumper).

   const int M1 = 4, E1 = 5, M2 = 7, E2 = 6;

   void setup() {
     pinMode(M1, OUTPUT); pinMode(E1, OUTPUT);
     pinMode(M2, OUTPUT); pinMode(E2, OUTPUT);
   }

   void loop() {
     digitalWrite(M1, LOW); analogWrite(E1, 200);   // M = 0 is forward, per the wiki
     digitalWrite(M2, LOW); analogWrite(E2, 200);
     delay(2000);
     analogWrite(E1, 0); analogWrite(E2, 0);
     delay(500);
     digitalWrite(M1, HIGH); analogWrite(E1, 200);  // M = 1 is back
     digitalWrite(M2, HIGH); analogWrite(E2, 200);
     delay(2000);
     analogWrite(E1, 0); analogWrite(E2, 0);
     delay(500);
   }
   """, wiring=[{"pin": "E1", "to": f"{UNO}:D5"}, {"pin": "M1", "to": f"{UNO}:D4"}, {"pin": "E2", "to": f"{UNO}:D6"}, {"pin": "M2", "to": f"{UNO}:D7"}, {"pin": "GND", "to": f"{UNO}:GND_1"}],
   interfaces=["Digital + PWM"], camera=(60, 70, 50))

# ------------------------------------------------------------------ SparkFun nRF24L01+
mk("sparkfun-nrf24l01-chip-antenna", "SparkFun transceiver breakout nRF24L01+ with chip antenna (WRL-00691)", "wireless",
   "A 2.4 GHz nRF24L01+ radio on an 8-pin breakout with an on-board regulator: power it from 3.3 to 7 V, and talk to it over SPI with 5 V-tolerant signal pins.",
   '''
   """SparkFun WRL-00691 nRF24L01+ breakout. Units: mm. Board size is not published on the hookup guide: about 25 x 25 mm is an estimate. Pin order from the board's back silkscreen."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("pcb", 25.0, 25.0, 1.6, 0, 0, 0, kit.mat("pcb_red", (0.6, 0.02, 0.02), 0, .5))
   kit.box("chip", 4.0, 4.0, 0.9, -2.0, 0, 1.6, P["ic"], 0.1)
   kit.box("crystal", 3.2, 2.5, 0.8, -2.0, -6.0, 1.6, P["crystal"], 0.1)
   kit.box("antenna", 6.0, 2.0, 1.0, 5.0, 7.0, 1.6, kit.mat("ant", (0.7, 0.75, 0.85), 0, .4), 0.2)
   kit.part_anchor("chip", -2.0, 0, 2.7)
   kit.part_anchor("antenna", 5.0, 7.0, 2.8)
   names = ["GND", "IRQ", "MISO", "MOSI", "SCK", "CSN", "CE", "VCC"]
   for i, nm in enumerate(names):
       y = 8.89 - i * 2.54
       kit.cyl("pad", 0.9, 0.04, -11.0, y, 1.6, P["gold"], 20)
       kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, -11.0, y, -7.4, P["gold"], 0.05)
       kit.pin_anchor(nm, -14.5 - (i % 2) * 2.0, y, 1.8)
   kit.export()
   ''',
   [pin("GND", "GND", "gnd", "Ground.", ["pin 1"]),
    pin("IRQ", "IRQ", "sig_out", "Interrupt pin, active LOW (hookup guide).", ["pin 2"], drives_v=3.3),
    pin("MISO", "MISO", "sig_out", "SPI slave output; the guide says the signal pins are 3.3V-5V tolerant.", ["pin 3", "SPI"], drives_v=3.3),
    pin("MOSI", "MOSI", "sig_in", "SPI slave input, 3.3V-5V tolerant.", ["pin 4", "SPI"]),
    pin("SCK", "SCK", "sig_in", "SPI clock, 3.3V-5V tolerant.", ["pin 5", "SPI"]),
    pin("CSN", "CSN", "sig_in", "SPI chip select, 3.3V-5V tolerant.", ["pin 6", "SPI"]),
    pin("CE", "CE", "sig_in", "Chip enable, 3.3V-5V tolerant: toggles the chip between transmit, receive, standby and power-down.", ["pin 7"]),
    pin("VCC", "VCC", "power", "Labelled VCC but actually VRAW: regulated on the board down to 3.3 V. Range 3.3V-7V (hookup guide).", ["pin 8"], accepts=[3.3, 7])],
   [part("chip", "nRF24L01+ transceiver", "The Nordic 2.4 GHz radio chip."),
    part("antenna", "Chip antenna", "A compact on-board antenna: shorter range than the RP-SMA version (hookup guide).")],
   [["Band", "2.4GHz (guide)"], ["Supply (VCC pin)", "3.3V-7V, regulated on-board to 3.3V (guide)"], ["Signal pins", "3.3V-5V tolerant SPI pins (guide)"], ["Pins", "8 (the IC has 20) (guide)"]],
   ["The pin labelled VCC is really VRAW (3.3 to 7 V in): the 5V pin of an Uno is fine.",
    "The chip is 3.3 V; the guide says the signals are 5V tolerant, so an Uno can talk to it directly.",
    "Transmit bursts draw current spikes: add a capacitor of about 10 uF near the module if you see lost packets (common practice).",
    "The chip antenna gives less range than the RP-SMA version, and an enclosure reduces it more (guide).",
    "On an Uno use SPI pins D11 (MOSI), D12 (MISO), D13 (SCK) plus any two pins for CE and CSN."],
   [S("SparkFun nRF24L01+ Transceiver Hookup Guide", "https://learn.sparkfun.com/tutorials/nrf24l01-transceiver-hookup-guide/all", "pin functions, voltage ranges, antenna options"),
    S("SparkFun back-of-board pin photo", "https://cdn.sparkfun.com/assets/learn_tutorials/2/9/0/back_pins_crop.jpg", "pin order GND, IRQ, MISO, MOSI, SCK, CSN, CE, VCC")],
   "Pin order is read from SparkFun's back-silkscreen photo; the board size, parts and positions are estimates (no dimensions are published).", "Check the radio over SPI", "nrf24_status",
   """
   // Read the nRF24L01+ CONFIG register over SPI (default value 0x08 after reset).
   // Wiring: VCC -> 5V, GND -> GND, SCK -> D13, MISO -> D12, MOSI -> D11, CSN -> D10, CE -> D9.

   #include <SPI.h>

   const int CSN = 10, CE = 9;

   void setup() {
     Serial.begin(9600);
     pinMode(CSN, OUTPUT); digitalWrite(CSN, HIGH);
     pinMode(CE, OUTPUT);  digitalWrite(CE, LOW);
     SPI.begin();
     delay(100);
   }

   void loop() {
     SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
     digitalWrite(CSN, LOW);
     SPI.transfer(0x00);            // R_REGISTER, CONFIG
     byte cfg = SPI.transfer(0xFF);
     digitalWrite(CSN, HIGH);
     SPI.endTransaction();
     Serial.print("CONFIG = 0x"); Serial.println(cfg, HEX);
     delay(1000);
   }
   """, wiring=[{"pin": "VCC", "to": f"{UNO}:5V"}, {"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "SCK", "to": f"{UNO}:D13"}, {"pin": "MISO", "to": f"{UNO}:D12"},
                {"pin": "MOSI", "to": f"{UNO}:D11"}, {"pin": "CSN", "to": f"{UNO}:D10"}, {"pin": "CE", "to": f"{UNO}:D9"}],
   interfaces=["SPI"], camera=(35, 35, 40))

# ------------------------------------------------------------------ Adafruit mini PIR 4871
mk("adafruit-mini-pir-4871", "Adafruit breadboard-friendly mini PIR motion sensor (4871)", "sensor",
   "A tiny 3-pin PIR: power 3 to 12 V, output goes high (3.3 V) on motion and stays high about 2 seconds.",
   '''
   """Adafruit 4871 mini PIR. Units: mm. Lens diameter 13.8 mm from the page; board size and pin spacing approximate (0.1 inch)."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("pcb", 24.0, 17.0, 1.2, 0, 0, 0, kit.mat("pcb_k", (0.02, 0.02, 0.025), 0, .5))
   kit.cyl("lens_base", 7.5, 3.0, 0, 0, 1.2, P["white"], 48)
   kit.dome("lens", 6.9, 0, 0, 4.2, kit.mat("pir_lens", (0.95, 0.95, 0.92), 0, .5), 0.7)
   kit.part_anchor("lens", 0, 0, 9.0)
   kit.part_anchor("sensor", 0, 0, 2.0)
   for i, nm in enumerate(("GND", "OUT", "VCC")):
       x = (i - 1) * 2.54
       kit.cyl("pad", 0.85, 0.04, x, -7.0, 1.2, P["gold"], 20)
       kit.box(f"pin_{nm}", 0.64, 0.64, 9.0, x, -7.0, -7.8, P["gold"], 0.05)
       kit.pin_anchor(nm, x, -10.5 - (i % 2) * 2.0, 1.4)
   kit.export()
   ''',
   [pin("GND", "GND", "gnd", "Pin 1: ground (a tiny minus sign marks it).", ["pin 1"]),
    pin("OUT", "OUT", "sig_out", "Pin 2: digital output, 3.3V high on motion, low otherwise; stays high for another 2 seconds after motion (page).", ["pin 2"], drives_v=3.3),
    pin("VCC", "VCC", "power", "Pin 3: power, 3 to 12V DC (an on-board regulator); a tiny plus sign marks it (page).", ["pin 3"], accepts=[3, 12])],
   [part("lens", "Fresnel lens", "The 13.8 mm lens is focused 2 to 5 meters away with a 100-degree spread (page)."),
    part("sensor", "PIR element", "Detects the change in infrared as a warm body moves.")],
   [["Power", "3 to 12V DC, on-board regulator (page)"], ["Output", "digital, 3.3V high/low (page)"], ["Hold time", "stays high for another 2 seconds (page)"], ["Lens", "13.8mm diameter, focused to 2 to 5 meters, 100-degree spread (page)"], ["Range", "about 5 meters (page)"]],
   ["It does not need much: only power and ground plus the output (page).",
    "The output is 3.3 V, enough to read as HIGH on a 5 V Uno input.",
    "The page says it is smaller and less expensive than Adafruit's larger PIR modules, with not as wide a range and a longer time to trigger.",
    "The page warns PIR sensors and a Raspberry Pi sometimes cause false triggers: keep the sensor away from the Pi."],
   [S("Adafruit product page 4871", AF + "4871", "power range, output level, hold time, lens, pin order"),
    S("Adafruit 4871 datasheet (PDF)", "https://cdn-shop.adafruit.com/product-files/4871/4871_C15784.pdf", "manufacturer datasheet")],
   "Lens diameter follows the product page; the board size and pin positions are estimates.", "Motion alarm", "mini_pir",
   """
   // Mini PIR: OUT -> D2, VCC -> 5V, GND -> GND.

   void setup() {
     pinMode(2, INPUT);
     Serial.begin(9600);
   }

   void loop() {
     Serial.println(digitalRead(2) ? "motion" : "quiet");
     delay(500);
   }
   """, wiring=[{"pin": "VCC", "to": f"{UNO}:5V"}, {"pin": "OUT", "to": f"{UNO}:D2"}, {"pin": "GND", "to": f"{UNO}:GND_1"}], interfaces=["Digital"], camera=(30, 30, 30))
