"""Batch essentials_2: matrix keypads (4x4, 3x4 membrane, 3x4 phone style), a slide switch, a toggle switch and a reed door sensor.
Keypad pin order: Adafruit "Matrix Keypad" Pinouts page drawings (PID 3844, 419, 1824). Specs: Adafruit product pages."""
from batch_essentials_0 import *

AF = "https://www.adafruit.com/product/"
KPG = "https://learn.adafruit.com/matrix-keypad/pinouts"


def keypad_wiring(rows, cols, rpin, cpin):
    w = []
    for i in range(rows):
        w.append({"pin": f"R{i + 1}", "to": f"{UNO}:D{rpin[i]}"})
    for i in range(cols):
        w.append({"pin": f"C{i + 1}", "to": f"{UNO}:D{cpin[i]}"})
    return w


def keypad_pins(rows, cols, order, note_c, note_r):
    """order: list of pin ids in package pin order (pin 1 first)."""
    out = []
    for n, pid in enumerate(order, 1):
        if pid.startswith("C"):
            out.append(pin(pid, f"Column {pid[1:]}", "io", f"Pin {n}. {note_c}", [f"pin {n}", "column"]))
        else:
            out.append(pin(pid, f"Row {pid[1:]}", "io", f"Pin {n}. {note_r}", [f"pin {n}", "row"]))
    return out


NOTE_C = "One wire per column: a key press joins its column to its row. Scan by driving rows and reading columns (the Keypad library does this)."
NOTE_R = "One wire per row. The Keypad library makes one row LOW at a time and reads the columns with pull-ups."


def keypad_sketch(rows, cols, keys, rpin, cpin, title):
    kmap = ",\n  ".join("{" + ", ".join(f"'{k}'" for k in r) + "}" for r in keys)
    return f"""// {title}
// Uses the Keypad library (Mark Stanley, Alexander Brevig).
// Wiring: rows R1..R{rows} -> D{rpin[0]}..D{rpin[-1]}, columns C1..C{cols} -> D{cpin[0]}..D{cpin[-1]}. No power wire is needed.

#include <Keypad.h>

const byte ROWS = {rows};
const byte COLS = {cols};
char keys[ROWS][COLS] = {{
  {kmap}
}};
byte rowPins[ROWS] = {{{", ".join(map(str, rpin))}}};
byte colPins[COLS] = {{{", ".join(map(str, cpin))}}};

Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  char k = pad.getKey();
  if (k) Serial.println(k);
}}
"""


K4 = [["1", "2", "3", "A"], ["4", "5", "6", "B"], ["7", "8", "9", "C"], ["*", "0", "#", "D"]]
K3 = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["*", "0", "#"]]

KEYPAD_BUILD = '''
   """{doc} Units: mm. {dim}"""
   import kit
   kit.start()
   P = kit.palette()
   KEYS = {keys!r}
   W, D, T = {W}, {D}, {T}
   kit.box("panel", W, D, T, 0, 0, 0, {panelmat}, 0.6)
   n_r, n_c = len(KEYS), len(KEYS[0])
   px, py = {px}, {py}
   for r, row in enumerate(KEYS):
       for c, k in enumerate(row):
           x = (c - (n_c - 1) / 2) * px
           y = ((n_r - 1) / 2 - r) * py
           kit.box(f"key_{{r}}{{c}}", {kw}, {kh}, 1.2, x, y, T, {keymat}, 0.3)
           kit.text(k, 3.0, x, y, T + 1.25, {txtmat})
   kit.part_anchor("keys", 0, 0, T + 2.5)
   kit.part_anchor("matrix", 0, -D / 2 + 3.0, T / 2)
{pins}
   kit.export()
   '''


def pins_code(order, x0, pitch, y, z, below):
    lines = []
    for i, pid in enumerate(order):
        x = x0 + i * pitch
        lines.append(f'   kit.box("pin_{pid}", 0.64, 0.64, {below}, {x}, {y}, {z - below}, P["gold"], 0.05)')
        lines.append(f'   kit.pin_anchor("{pid}", {x}, {y - 3.0 - (i % 2) * 3.0}, {z - below})')
    return "\n".join(lines)


# ------------------------------------------------------------------ 4x4 keypad (3844)
ORDER4 = ["C1", "C2", "C3", "C4", "R1", "R2", "R3", "R4"]
mk("adafruit-keypad-4x4", "Adafruit 4x4 matrix keypad (3844)", "module",
   "A 16-key telephone-style pad with letters A-D, wired as a 4x4 matrix: 8 pins give you all 16 keys. No power needed.",
   KEYPAD_BUILD.format(doc="Adafruit 3844 4x4 matrix keypad.", dim="Overall 69.0 x 65.5 x 9.7 mm from the page; key size and header position approximate.",
                       keys=K4, W=69.0, D=65.5, T=8.0, px=15.5, py=14.5, kw=12.0, kh=11.0, panelmat='kit.mat("kp_dark", (0.05, 0.05, 0.055), 0, .5)',
                       keymat='kit.mat("kp_key", (0.07, 0.07, 0.075), 0, .45)', txtmat='P["silk"]',
                       pins=pins_code(ORDER4, -8.89, 2.54, -34.5, 1.0, 11.0)),
   keypad_pins(4, 4, ORDER4, NOTE_C, NOTE_R),
   [part("keys", "16 keys", "Each key closes one row-column crossing. Keys read 1 2 3 A / 4 5 6 B / 7 8 9 C / * 0 # D."),
    part("matrix", "Row and column wires", "Eight header pins on the bottom edge; two outer solder pads are not connected.")],
   [["Keys", "16 buttons, 4x4 grid (page)"], ["Pins", "8 microcontroller pins (4-columns and 4-rows) (page)"], ["Force", "160-180g (page)"], ["Contact resistance", "<100Ω (page)"],
    ["Dimensions", "69.0mm x 65.5mm x 9.7mm (page)"], ["Weight", "21.2g (page)"]],
   ["Read the pin order from the drawing, not the text: Adafruit's pinout drawing (PID 3844) numbers C1-C4 as pins 1-4 and R1-R4 as pins 5-8 from the left, keys up, while the product page prose says rows are on the left. If your keys come out transposed, swap the row and column arrays.",
    "No power is connected: the pad is only switches, so there is no VCC pin. The Keypad library turns on the Uno's internal pull-ups.",
    "Two outer pads (NC) on the header are not connected.",
    "The header needs light soldering: it comes loose in the bag."],
   [S("Adafruit product page 3844", AF + "3844", "key count, force, contact resistance, dimensions"),
    S("Adafruit Matrix Keypad: Pinouts (PID 3844 drawing)", KPG, "pin numbering: C1-C4 = 1-4, R1-R4 = 5-8")],
   "Overall size follows the product page; key size, text and header position are approximate.", "Print each key", "keypad_4x4",
   keypad_sketch(4, 4, K4, [9, 8, 7, 6], [5, 4, 3, 2], "4x4 keypad: print the key you press"),
   libs=("Keypad",), wiring=keypad_wiring(4, 4, [9, 8, 7, 6], [5, 4, 3, 2]), interfaces=["Matrix scan"], camera=(80, 80, 60))

# ------------------------------------------------------------------ 3x4 membrane (419)
ORDER34M = ["R1", "R2", "R3", "R4", "C1", "C2", "C3"]
mk("adafruit-keypad-3x4-membrane", "Adafruit membrane 3x4 matrix keypad (419)", "module",
   "A flexible, sticker-backed 12-key phone pad on a thin 7-pin tail: 4 row wires and 3 column wires. No power needed.",
   KEYPAD_BUILD.format(doc="Adafruit 419 membrane 3x4 keypad.", dim="70 x 77 x 1 mm from the page; the tail and key marks are approximate.",
                       keys=K3, W=70.0, D=77.0, T=1.0, px=17.0, py=15.5, kw=13.0, kh=12.0, panelmat='kit.mat("kp_membrane", (0.1, 0.1, 0.11), 0, .6)',
                       keymat='kit.mat("kp_mem_key", (0.75, 0.2, 0.15), 0, .4)', txtmat='P["silk"]',
                       pins=pins_code(ORDER34M, -7.62, 2.54, -42.0, 0.5, 11.0)) .replace("kit.box(f\"key_", "kit.box(f\"key_"),
   keypad_pins(4, 3, ORDER34M, NOTE_C, NOTE_R),
   [part("keys", "12 membrane keys", "Thin printed keys: 1 2 3 / 4 5 6 / 7 8 9 / * 0 #."),
    part("matrix", "Tail and connector", "A seven-pin 0.1 inch connector on an 85 mm tail.")],
   [["Keys", "12 buttons, 3x4 grid (page)"], ["Pins", "7 microcontroller pins (3-columns and 4-rows) (page)"], ["Keypad dimensions", "70mm x 77mm x 1mm (page)"], ["Cable", "85mm; 7-pin 0.1\" pitch connector (page)"], ["Weight", "7.5 grams (page)"]],
   ["The drawing numbers R1-R4 as pins 1-4 and C1-C3 as pins 5-7 (Adafruit Pinouts page, PID 419).",
    "It has no power pin: the pad is only switches.",
    "Pull the backing paper off the adhesive only once the position is final; the membrane tears if you re-stick it.",
    "Some 3x4 pads from other sellers have a different pin order; test with a multimeter if rows and columns come out wrong."],
   [S("Adafruit product page 419", AF + "419", "key count, size, cable, pin count"),
    S("Adafruit Matrix Keypad: Pinouts (PID 419 drawing)", KPG, "pin numbering: R1-R4 = 1-4, C1-C3 = 5-7")],
   "Size follows the product page; keys and tail are approximate.", "Print each key", "keypad_3x4_membrane",
   keypad_sketch(4, 3, K3, [9, 8, 7, 6], [5, 4, 3], "3x4 membrane keypad: print the key you press"),
   libs=("Keypad",), wiring=keypad_wiring(4, 3, [9, 8, 7, 6], [5, 4, 3]), interfaces=["Matrix scan"], camera=(80, 90, 50))

# ------------------------------------------------------------------ 3x4 phone-style (1824)
ORDER34P = ["C1", "C2", "C3", "R1", "R2", "R3", "R4"]
mk("adafruit-keypad-3x4-phone", "Adafruit 3x4 phone-style matrix keypad (1824)", "module",
   "A sturdy 12-key plastic keypad with pre-soldered header pins: 3 column wires and 4 row wires. No power needed.",
   '''
   """Adafruit 1824 phone-style 3x4 keypad. Units: mm. Overall size is NOT given on the product page; body about 70 x 50 mm is an estimate, key layout and pin positions approximate."""
   import kit
   kit.start()
   P = kit.palette()
   KEYS = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["*", "0", "#"]]
   kit.box("panel", 48.0, 58.0, 8.0, 0, 0, 0, kit.mat("kp_dark", (0.05, 0.05, 0.055), 0, .5), 0.6)
   for r, row in enumerate(KEYS):
       for c, k in enumerate(row):
           x, y = (c - 1) * 14.0, (1.5 - r) * 13.0
           kit.box(f"key_{r}{c}", 11.0, 10.0, 2.0, x, y, 8.0, kit.mat("kp_key", (0.07, 0.07, 0.075), 0, .45), 0.4)
           kit.text(k, 3.0, x, y, 10.05, P["silk"])
   kit.part_anchor("keys", 0, 0, 11.0)
   kit.part_anchor("matrix", 0, -29.0, 4.0)
''' + pins_code(["C1", "C2", "C3", "R1", "R2", "R3", "R4"], 7.62, -2.54, -31.0, 1.0, 11.0).replace("{x}", "") + '''
   kit.export()
   ''',
   keypad_pins(4, 3, ORDER34P, NOTE_C, NOTE_R) ,
   [part("keys", "12 plastic keys", "Sturdy individual buttons: 1 2 3 / 4 5 6 / 7 8 9 / * 0 #."),
    part("matrix", "Header pins", "Seven pins (an eighth, unused pin may be present).")],
   [["Keys", "12 buttons, 3x4 grid (page)"], ["Pins", "7 microcontroller pins (3-columns and 4-rows) (page)"], ["Force", "160-180g (page)"], ["Contact resistance", "<100Ω (page)"], ["Weight", "23g (page)"]],
   ["The drawing (PID 1824) shows C1 = pin 1 on the right and R4 = pin 7, with an unused NC eighth pin on the other end. Seen from the other side the order reads left to right C1, C2, C3, R1-R4, as the product page says.",
    "If yours has 8 pins, leave the 8th disconnected (page).",
    "No power pin: the keypad is only switches.",
    "The product page gives no size; measure yours before cutting a panel hole."],
   [S("Adafruit product page 1824", AF + "1824", "key count, force, contact resistance, weight, header pins"),
    S("Adafruit Matrix Keypad: Pinouts (PID 1824 drawing)", KPG, "pin numbering: C1-C3 = 1-3, R1-R4 = 4-7, pin 8 NC")],
   "No dimensions are published: the body size, keys and pin spacing are estimates.", "Print each key", "keypad_3x4_phone",
   keypad_sketch(4, 3, K3, [9, 8, 7, 6], [5, 4, 3], "3x4 phone-style keypad: print the key you press"),
   libs=("Keypad",), wiring=keypad_wiring(4, 3, [9, 8, 7, 6], [5, 4, 3]), interfaces=["Matrix scan"], camera=(70, 80, 50))

# ------------------------------------------------------------------ slide switch 805
mk("adafruit-slide-switch", "Adafruit breadboard-friendly SPDT slide switch (805)", "basic",
   "A tiny 3-pin on/off slider with 0.1 inch spacing that plugs into a breadboard: the middle pin joins either the left or the right pin.",
   '''
   """Adafruit 805 slide switch (SS-12E17 type). Units: mm. Body size approximate (not on the product page); pitch 0.1 inch from the page."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 8.6, 3.6, 3.5, 0, 0, 0, P["steel"], 0.2)
   kit.box("slider", 3.0, 2.0, 2.5, -1.27, 0, 3.5, P["plastic"], 0.3)
   kit.part_anchor("slider", -1.27, 0, 6.5)
   kit.part_anchor("body", 3.0, 0, 3.6)
   for nm, x in (("LEFT", -2.54), ("COMMON", 0.0), ("RIGHT", 2.54)):
       kit.box(f"pin_{nm}", 0.5, 0.5, 6.0, x, 0, -6.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -6.5)
   kit.export()
   ''',
   [pin("LEFT", "Left", "lead", "Connected to the middle pin when the slider is pushed left.", ["throw"]),
    pin("COMMON", "Middle (common)", "lead", "The common pin: joined to the left or the right pin depending on the slider.", ["common"]),
    pin("RIGHT", "Right", "lead", "Connected to the middle pin when the slider is pushed right.", ["throw"])],
   [part("slider", "Slider", "Pushes a contact from one side to the other."),
    part("body", "Metal case", "Snaps into a solderless breadboard on 0.1 inch spacing.")],
   [["Type", "SPDT (middle pin joins the left or right pin) (page)"], ["Pin spacing", "0.1\" (page)"], ["Rating", "DC50V 0.5A (SS-12E17 spec)"], ["Weight", ".07g (page)"]],
   ["It is a small signal switch: 0.5 A at 50 V DC is the limit on the spec, so do not use it to switch a motor or a battery pack carrying amps.",
    "For a plain on/off, use only two pins (middle and one side); the third is just the other throw.",
    "A floating Arduino input reads random values. Wire LEFT to GND, RIGHT to 5V and the middle to the input, so it always sees a level, as in the wiring example."],
   [S("Adafruit product page 805", AF + "805", "SPDT action, 0.1 inch spacing"),
    S("SS-12E17G2 specification (PDF)", "https://cdn-shop.adafruit.com/product-files/805/SS-12E17G2-revised.pdf", "rating DC50V 0.5A, SPDT function")],
   "The body size is an estimate; the 0.1 inch pitch comes from the product page.", "Read the slider", "slide_switch",
   """
   // Slide switch: middle pin -> D2, left -> GND, right -> 5 V (so the input always sees a level).

   void setup() {
     pinMode(2, INPUT);
     Serial.begin(9600);
   }

   void loop() {
     Serial.println(digitalRead(2) ? "right" : "left");
     delay(300);
   }
   """, wiring=[{"pin": "COMMON", "to": f"{UNO}:D2"}, {"pin": "LEFT", "to": f"{UNO}:GND_1"}, {"pin": "RIGHT", "to": f"{UNO}:5V"}], interfaces=["Digital"], camera=(20, 20, 20))

# ------------------------------------------------------------------ mini toggle 3221
mk("adafruit-toggle-switch-spdt", "Adafruit mini panel-mount SPDT toggle switch (3221)", "basic",
   "A blue ON-ON toggle for a 6 mm panel hole: three solder lugs, the middle one is the common, the lever swings it to one outer lug or the other.",
   '''
   """Adafruit 3221 mini toggle switch (MTS-102 type). Units: mm. 32.9 x 13.1 x 12.0 mm overall from the page; lug pitch 4.7 mm from the drawing; thread and lever approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 13.2, 7.9, 9.5, 0, 0, 0, kit.mat("tog_blue", (0.05, 0.2, 0.55), 0, .4), 0.4)
   kit.cyl("thread", 3.0, 8.8, 0, 0, 9.5, P["steel"], 32)
   kit.cyl("nut", 4.5, 1.5, 0, 0, 14.0, P["steel"], 6)
   kit.cyl("lever", 1.5, 11.0, 0, 0, 18.3, P["tin"], 24)
   kit.part_anchor("lever", 0, 0, 29.0)
   kit.part_anchor("body", 6.0, 3.0, 5.0)
   for nm, x in (("LUG_A", -4.7), ("COMMON", 0.0), ("LUG_B", 4.7)):
       kit.box(f"lug_{nm}", 0.8, 2.0, 4.0, x, 0, -4.0, P["tin"])
       kit.pin_anchor(nm, x, 0, -4.5)
   kit.export()
   ''',
   [pin("LUG_A", "Outer lug A", "lead", "Joined to the common lug when the lever is on one side.", ["throw"]),
    pin("COMMON", "Common (middle lug)", "lead", "The middle lug of the three (centre of the circuit drawing): the lever connects it to lug A or lug B.", ["common"]),
    pin("LUG_B", "Outer lug B", "lead", "Joined to the common lug when the lever is on the other side.", ["throw"])],
   [part("lever", "Lever", "A 2-position latching toggle: it stays where you leave it."),
    part("body", "Body", "SPDT, 3 terminals, ON-ON.")],
   [["Type", "SPDT 3 Terminal ON-ON 2 - Position Latching Toggle Switch (page)"], ["Mounting hole", "fits into any 6mm hole (page)"], ["Dimensions", "32.9mm x 13.1mm x 12.0mm (page)"], ["Weight", "5.0g (page)"], ["Recommended limit", "no more than 1A at 24V (page)"]],
   ["The case is marked 6A 125VAC, but Adafruit says they haven't tested it at that level and do not recommend more than 1A at 24V.",
    "ON-ON means there is no centre off position: the common is always connected to one of the two outer lugs.",
    "Pin spacing is 4.7 mm (drawing), not 0.1 inch: it does not fit a breadboard. Solder wires to the lugs.",
    "It comes with two hex nuts, a flat and a locking washer for a panel."],
   [S("Adafruit product page 3221", AF + "3221", "type, mounting hole, dimensions, current advice"),
    S("Adafruit 3221 switch drawing (JPG)", "https://cdn-shop.adafruit.com/product-files/3221/singe_blue_switch_diagram.jpg", "outline, 4.7 mm lug spacing, ON-ON circuit")],
   "Overall height and body width follow the product page and drawing; the lever length and thread are approximate.", "Read the toggle", "toggle_switch",
   """
   // Toggle switch: common -> D2, lug A -> GND, lug B -> 5 V.

   void setup() {
     pinMode(2, INPUT);
     Serial.begin(9600);
   }

   void loop() {
     Serial.println(digitalRead(2) ? "lug B side" : "lug A side");
     delay(300);
   }
   """, wiring=[{"pin": "COMMON", "to": f"{UNO}:D2"}, {"pin": "LUG_A", "to": f"{UNO}:GND_1"}, {"pin": "LUG_B", "to": f"{UNO}:5V"}], interfaces=["Digital"], camera=(40, 40, 40))

# ------------------------------------------------------------------ reed door sensor 375
mk("adafruit-reed-door-sensor", "Adafruit magnetic contact switch, door sensor (375)", "sensor",
   "A reed switch in a plastic case plus a magnet half: the two wires connect when the magnet is within about 13 mm. For doors and drawers.",
   '''
   """Adafruit 375 magnetic contact switch. Units: mm. Each box 29 x 15.2 x 9 mm from the page; the magnet half and cable are approximate."""
   import kit
   kit.start()
   P = kit.palette()
   white = kit.mat("door_white", (0.9, 0.9, 0.88), 0, .5)
   kit.box("sensor", 29.0, 15.2, 9.0, 0, 0, 0, white, 0.6)
   kit.box("magnet_half", 29.0, 15.2, 9.0, 0, 25.0, 0, white, 0.6)
   kit.cyl("reed", 1.0, 20.0, 0, 0, 4.5, P["tin"], 12, axis="X")
   kit.part_anchor("reed", 0, 0, 9.5)
   kit.part_anchor("magnet", 0, 25.0, 9.5)
   kit.cyl("wire_A", 0.5, 30.0, 29.5, -1.27, 4.0, kit.mat("w_a", (0.85, 0.08, 0.05), 0, .5), 12, axis="X")
   kit.cyl("wire_B", 0.5, 30.0, 29.5, 1.27, 4.0, kit.mat("w_b", (0.05, 0.05, 0.05), 0, .5), 12, axis="X")
   kit.pin_anchor("WIRE_A", 45.5, -1.27, 4.0)
   kit.pin_anchor("WIRE_B", 45.5, 1.27, 4.0)
   kit.export()
   ''',
   [pin("WIRE_A", "Wire A", "lead", "One reed wire (no polarity). Closes to wire B when the magnet half is near.", ["reed"]),
    pin("WIRE_B", "Wire B", "lead", "The other reed wire. Use with INPUT_PULLUP: wire A to a pin, wire B to GND.", ["reed"])],
   [part("reed", "Reed switch half", "A glass-encased reed switch, normally open, inside the ABS case."),
    part("magnet", "Magnet half", "Fixed to the door; no wires.")],
   [["Type", "Normally open reed switch (page)"], ["Enclosure", "ABS (page)"], ["Rated current", "100 mA max (page)"], ["Rated voltage", "200 VDC max (page)"], ["Distance", "15mm max (page)"],
    ["Box size", "29mm x 15.2mm x 9mm (page)"], ["Cable length", "~29cm / ~11.4\" (page)"]],
   ["The reed is normally open: with the magnet away the wires are not connected. A door open therefore reads HIGH with INPUT_PULLUP.",
    "The description says it closes within 13mm (0.5\"), the specs say 15mm max distance: mount the magnet a few millimetres from the sensor.",
    "Only 100mA and 200V DC maximum: keep it to logic-level signals."],
   [S("Adafruit product page 375", AF + "375", "type, ratings, distance, size, cable")],
   "Box size follows the product page; the reed and cable are approximate.", "Is the door open?", "reed_door",
   """
   // Door sensor: wire A -> D2 (INPUT_PULLUP), wire B -> GND.
   // Magnet near = switch closed = LOW.

   void setup() {
     pinMode(2, INPUT_PULLUP);
     Serial.begin(9600);
   }

   void loop() {
     Serial.println(digitalRead(2) == LOW ? "closed" : "open");
     delay(300);
   }
   """, wiring=[{"pin": "WIRE_A", "to": f"{UNO}:D2"}, {"pin": "WIRE_B", "to": f"{UNO}:GND_1"}], interfaces=["Digital"], camera=(60, 40, 30))
