"""Batch: Pololu parts (part 4): VNH5019 motor driver carrier (1451) and QTR-8A reflectance sensor array (960).

Pin names and ratings come from the Pololu product pages (pinout table and specifications text). Pin positions come
from Pololu's LABELLED TOP VIEW photos (VNH5019: picture 0J10255; QTR-8A: picture 0J621, the 11x1 pin row). Board
sizes come from the dimensioned photos (VNH5019: 1.5 x 1.1 in; QTR-8A: 2.95 x 0.5 in, from its product page). Pad
and chip positions are read from the photos by eye (about 0.5 mm); chips and the capacitor are placed by eye.

    python tools/gen/batch_pololu_4.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PRODUCT = "https://www.pololu.com/product/"
IMG = "https://a.pololu-files.com/picture/"
BT = 1.6
PCB_GREEN = (0.04, 0.32, 0.10)
PCB_RED = (0.42, 0.05, 0.06)
UNO = "arduino-uno-r3"


def build(W, H, colour, pads, chips=(), labels=(), parts_at=(), doc=""):
    """pads: (pid, x, y, ax, ay, radius, male). (ax, ay) is the anchor the wire attaches to, outside the pad.
    chips: (name, w, h, d, x, y, label). labels: (text, size, x, y). parts_at: (part id, x, y, z)."""
    rgb = PCB_GREEN if colour == "green" else PCB_RED
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb_{colour}", {rgb}, 0, .5), 0.0)']
    for k, (pid, x, y, ax, ay, r, male) in enumerate(pads):
        L.append(f'kit.cyl("pad", {r}, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        if male:
            L.append(f'kit.male_pin("h{k}", {x:.3f}, {y:.3f}, BT, P["gold"], P["plastic"])')
        L.append(f'kit.pin_anchor("{pid}", {ax:.3f}, {ay:.3f}, BT + 0.8)')
    for nm, w, h, d, x, y, label in chips:
        L.append(f'kit.box("{nm}", {w}, {h}, {d}, {x}, {y}, BT, P["ic"], 0.05)')
        if label:
            L.append(f'fam.chip_text("{label}", {min(w, h) * 0.2:.2f}, {x}, {y}, BT + {d} + 0.01)')
    for text, size, x, y in labels:
        L.append(f'kit.text("{text}", {size}, {x}, {y}, BT + 0.02, P["silk"])')
    for pid, x, y, z in parts_at:
        L.append(f'kit.part_anchor("{pid}", {x}, {y}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


# ================================================================ VNH5019 motor driver carrier (Pololu 1451)
VNH_SKETCH = """
// VNH5019 motor test: ramp one direction, coast, ramp the other direction, coast. Repeats.
// Wiring: VDD -> 5V, GND -> GND, INA -> D7, INB -> D8, PWM -> D9.
// The motor and its power come from a separate 5.5 to 24 V supply on VIN and GND, never from the Uno.
// ENA/DIAGA and ENB/DIAGB have pull-ups on the board, so leave them open.
// The sketch drives INA high with INB low, then INB high with INA low. Check the datasheet truth table
// for which way that spins your motor. PWM sets the speed, and PWM low disables both outputs.

const int INA_PIN = 7;
const int INB_PIN = 8;
const int PWM_PIN = 9;

void drive(bool a, bool b, int speed) {
  digitalWrite(INA_PIN, a ? HIGH : LOW);
  digitalWrite(INB_PIN, b ? HIGH : LOW);
  analogWrite(PWM_PIN, speed);
}

void setup() {
  pinMode(INA_PIN, OUTPUT);
  pinMode(INB_PIN, OUTPUT);
  pinMode(PWM_PIN, OUTPUT);
  drive(false, false, 0);
}

void ramp(bool a, bool b) {
  for (int s = 0; s <= 255; s += 5) {
    drive(a, b, s);
    delay(40);
  }
  drive(false, false, 0);
  delay(1000);
}

void loop() {
  ramp(true, false);
  ramp(false, true);
}
"""

VNH_LOGIC = ["INA", "ENA_DIAGA", "PWM", "CS", "ENB_DIAGB", "INB", "VDD", "GND_1", "VOUT", "GND_2"]
VNH_PITCH = 2.54
VNH_PADS = []
for i, nm in enumerate(VNH_LOGIC):
    y = (4.5 - i) * VNH_PITCH                       # top pad at +11.43 mm, bottom at -11.43 mm
    VNH_PADS.append((nm, -18.10, y, -21.10, y, 0.85, True))
VNH_PADS.append(("CS_DIS", -15.30, 3.81, -15.30, 6.80, 0.70, False))
VNH_PADS += [("VIN", 15.70, -5.10, 18.70, -5.10, 1.30, False),
             ("OUTB", 15.70, 5.00, 18.70, 5.00, 1.30, False),
             ("OUTA", 15.70, 9.90, 18.70, 9.90, 1.30, False),
             ("GND_3", 15.70, 0.00, 18.70, 0.00, 1.30, False)]
VNH_BUILD = build(38.10, 27.94, "green", VNH_PADS,
                  chips=[("driver", 16.10, 17.30, 1.60, -0.74, 4.75, "VNH5019")],
                  labels=[("VNH5019", 1.0, 8.5, -11.0)],
                  parts_at=[("driver", -0.74, 4.75, BT + 1.6 + 0.6), ("cap", -4.46, -8.86, BT + 2.0)],
                  doc="VNH5019 motor driver carrier (Pololu 1451). Top-view layout from Pololu's labelled photo.")
# The 47 uF electrolytic is drawn as a cylinder; the chip uses the 'ic' colour and the pads gold.
VNH_BUILD = VNH_BUILD.replace("kit.export()", 'kit.cyl("cap", 2.50, 5.0, -4.46, -8.86, BT, P["ic"], 24)\nkit.export()')

VNH_PINS = [
    P_("INA", "INA", "sig_in", "Motor direction input A (clockwise input, product page). Floats on the board by default, so drive it from a pin."),
    P_("ENA_DIAGA", "ENA/DIAGA", "io", "Combination enable input and diagnostic output for half-bridge A. High enables it. The IC pulls it low on a fault, and the board pulls it up to VDD, so it can be left open."),
    P_("PWM", "PWM", "sig_in", "PWM input. A PWM signal here sets the motor speed. Pulled low on the board, so the outputs are disabled until it is driven (product page)."),
    P_("CS", "CS", "analog", "Current sense output, about 140 mV per amp of motor current (product page). Only active while the H-bridge drives. Use a capacitor to GND if PWM is below 5 kHz."),
    P_("ENB_DIAGB", "ENB/DIAGB", "io", "Combination enable input and diagnostic output for half-bridge B. Same as ENA/DIAGA."),
    P_("INB", "INB", "sig_in", "Motor direction input B (counterclockwise input, product page). Floats on the board by default."),
    P_("VDD", "VDD", "power", "Logic supply, typically 2.5 to 5 V (product page). It only powers the internal pull-ups on the two enable lines.", accepts=[2.5, 5.0]),
    P_("GND_1", "GND", "gnd", "Ground for logic and motor supplies."),
    P_("VOUT", "VOUT", "power", "The motor supply after the reverse-voltage MOSFET. It is an output for powering other parts, not a second input (product page). Do not use it for high current.", accepts=[5.5, 24.0]),
    P_("GND_2", "GND", "gnd", "Ground (second GND pin on the logic row)."),
    P_("CS_DIS", "CS_DIS", "sig_in", "Disables the CS output when high. Low or open leaves CS working. Can be left disconnected in most applications (product page)."),
    P_("VIN", "VIN", "power", "Motor supply, 5.5 to 24 V (product page). Overvoltage protection can trigger as low as 24 V, so 24 V batteries are not recommended.", accepts=[5.5, 24.0]),
    P_("OUTA", "OUTA", "lead", "Output of half-bridge A. One motor terminal."),
    P_("OUTB", "OUTB", "lead", "Output of half-bridge B. The other motor terminal."),
    P_("GND_3", "GND", "gnd", "Ground on the motor terminal row (same net as the logic GND pins)."),
]

VNH_DATA = dict(
    name="VNH5019 motor driver carrier (Pololu)", category="output",
    summary="Drives one brushed DC motor both ways at up to 12 A continuous, from 5.5 to 24 V, with PWM speed control and a current sense output.",
    interfaces=["PWM", "digital direction"], camera=[16, 22, 34],
    specs=[["Motor supply (VIN)", "5.5 to 24 V (product page)"],
           ["Output current", "12 A continuous, 30 A peak (product page)"],
           ["PWM", "up to 20 kHz (product page)"],
           ["Logic inputs", "3 V compatible; inputs above 2.1 V read as high (product page)"],
           ["Current sense", "about 140 mV per amp (product page)"],
           ["Board", "1.5 x 1.1 in (38.1 x 27.9 mm), 10-pin logic row plus motor terminals (dimensioned photo)"]],
    parts=[part("driver", "VNH5019 driver IC", "STMicroelectronics' fully integrated H-bridge. It has reverse-voltage, under- and over-voltage, thermal and short-circuit protection (product page)."),
           part("cap", "47 uF electrolytic", "The power capacitor on the board (product page: 47 uF electrolytic). Add more capacitors across VIN and GND for long supply wires.")],
    gotchas=["VIN is the motor supply, 5.5 to 24 V. Do not power the motor from the Uno's 5V pin, and do not connect the motor through a breadboard (product page).",
             "The overvoltage protection can trigger as low as 24 V, so 24 V batteries, which charge above 24 V, are not recommended (product page).",
             "INA and INB float by default and the PWM pin is pulled low. Drive INA, INB and PWM from the MCU, or the motor may move unexpectedly or not at all.",
             "The CS output is about 140 mV per amp only while the bridge drives. Add a capacitor from CS to GND when PWM is below 5 kHz (product page)."],
    model_notes="Board size (1.5 x 1.1 in) is from Pololu's dimensioned photo. The pin names and their order come from Pololu's labelled top-view photo and the pinout table on the product page. The 10-pin logic row and the motor terminals are placed from that photo by eye (about 0.5 mm). The driver IC and the 47 uF capacitor are placed by eye; the optional capacitor footprints and the reverse-protection MOSFET are not modelled. The motor terminals are shown as pads; the screw terminals sold with the board are not modelled.",
    sources=[S("Pololu product 1451: VNH5019 Motor Driver Carrier", PRODUCT + "1451", "pinout table, ratings, PWM and CS behaviour, capacitor"),
             S("Pololu VNH5019 carrier, labelled top view (picture 0J10255)", IMG + "0J10255.1200.jpg", "top-view pin names and positions"),
             S("Pololu VNH5019 carrier, bottom view with dimensions (picture 0J10256)", IMG + "0J10256.1200.jpg", "board size 1.5 x 1.1 in")],
    code=dict(title="Ramp one direction, then the other, with PWM", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("VDD", "5V"), UNO_W("GND_1", "GND_1"), UNO_W("INA", "D7"), UNO_W("INB", "D8"), UNO_W("PWM", "D9")],
)
emit("pololu-vnh5019", VNH_BUILD, dict(VNH_DATA, pins=VNH_PINS, parts=VNH_DATA["parts"]), "ramp_both_ways", VNH_SKETCH)


# ================================================================ QTR-8A reflectance sensor array (Pololu 960)
QTR_SKETCH = """
// QTR-8A test: read six of the eight analog sensor outputs and print them once per 200 ms.
// Lower values mean more reflection (white surface). Read a white and a black surface to see the range.
// Wiring: VCC -> 5V, GND -> GND, LEDON -> 5V (IR LEDs on), OUT1 -> A0, OUT2 -> A1, OUT3 -> A2,
//         OUT4 -> A3, OUT5 -> A4, OUT6 -> A5. OUT7 and OUT8 are not wired here (the Uno has six analog inputs).
// Use 3.3 V or 5 V on VCC. At 3.3 V, short the 3.3V BYPASS pads on the board.

const int SENSOR_PINS[6] = {A0, A1, A2, A3, A4, A5};

void setup() {
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 6; i++) {
    Serial.print(analogRead(SENSOR_PINS[i]));
    Serial.print(' ');
  }
  Serial.println();
  delay(200);
}
"""

# 11 pads on one row, left to right in the labelled photo: OUT8 ... OUT1, LEDON, VCC, GND (pads 2.54 mm apart).
QTR_ROW = ["OUT8", "OUT7", "OUT6", "OUT5", "OUT4", "OUT3", "OUT2", "OUT1", "LEDON", "VCC", "GND"]
QTR_PADS = []
for i, nm in enumerate(QTR_ROW):
    x = -8.74 + 2.54 * i
    QTR_PADS.append((nm, x, -1.26, x, -8.00, 0.85, False))
QTR_BUILD = build(74.93, 12.70, "red", QTR_PADS,
                  labels=[("QTR-8A", 1.8, -26.0, -3.0)],
                  parts_at=[("sensors", 0.0, 3.0, BT + 1.0)],
                  doc="QTR-8A reflectance sensor array (Pololu 960). Row of 11 pads from Pololu's labelled photo.")
QTR_BUILD = QTR_BUILD.replace("kit.export()",
    "".join(f'kit.box("ir{k}", 3.00, 3.00, 1.20, {-33.35 + 9.525 * k:.3f}, 3.00, BT, P["ic"], 0.05)\n' for k in range(8))
    + "kit.export()")

QTR_PINS = [
    P_("OUT1", "OUT1", "analog", "Analog output of sensor 1 (product page: 0 V to supply, lower means more reflection)."),
    P_("OUT2", "OUT2", "analog", "Analog output of sensor 2."),
    P_("OUT3", "OUT3", "analog", "Analog output of sensor 3."),
    P_("OUT4", "OUT4", "analog", "Analog output of sensor 4."),
    P_("OUT5", "OUT5", "analog", "Analog output of sensor 5."),
    P_("OUT6", "OUT6", "analog", "Analog output of sensor 6."),
    P_("OUT7", "OUT7", "analog", "Analog output of sensor 7."),
    P_("OUT8", "OUT8", "analog", "Analog output of sensor 8 (the leftmost pad on the labelled row)."),
    P_("LEDON", "LEDON", "sig_in", "Turns the IR emitters on when high (product page: the LED MOSFET gate is normally pulled high). Drive it low to save power or to vary brightness with PWM."),
    P_("VCC", "VCC", "power", "Supply, 3.3 to 5.0 V (product page). About 100 mA total at 5 V.", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground."),
]

QTR_DATA = dict(
    name="QTR-8A reflectance sensor array (Pololu)", category="sensor",
    summary="A line sensor with eight infrared reflectance sensors on 0.375 in centres, each with its own analog output.",
    interfaces=["analog"], camera=[16, 22, 34],
    specs=[["Supply", "3.3 to 5.0 V (product page)"],
           ["Supply current", "about 100 mA (product page)"],
           ["Outputs", "8 analog voltages, 0 V to supply (product page)"],
           ["Sensor spacing", "0.375 in (9.525 mm)"],
           ["Sensing distance", "about 3 mm optimal, 6 mm maximum (product page)"],
           ["Board", "2.95 x 0.5 in (74.9 x 12.7 mm)"]],
    parts=[part("sensors", "Eight IR emitter and phototransistor pairs", "Each pair is an infrared LED and a phototransistor with a pull-up resistor. The phototransistor voltage falls as reflection rises.")],
    gotchas=["Lower output means more reflection. A white surface reads low and a black surface reads high, which is the reverse of what many people expect (product page).",
             "The Uno has only six analog inputs, so this sketch reads six of the eight outputs. Read all eight with a board that has more analog inputs.",
             "At 3.3 V, short the 3.3V BYPASS pads on the board. Otherwise the LEDs get too little current (product page).",
             "The IR LEDs stay off unless LEDON is driven high. Leaving it open turns the emitters off, so tie it high or drive it from the MCU."],
    model_notes="Board size (2.95 x 0.5 in) is from Pololu's product page. Pad order and positions come from Pololu's labelled photo of the 11x1 pin row (OUT8 to OUT1, then LEDON, VCC and GND, left to right, as printed on the board). Pad spacing 2.54 mm; row position and the sensor spacing (9.525 mm) are read from the photo by eye (about 0.5 mm). The eight IR pairs are drawn as simple blocks, not as the exact emitter and phototransistor packages. The 100 ohm resistor and header strip shipped loose are not modelled.",
    sources=[S("Pololu product 960: QTR-8A Reflectance Sensor Array", PRODUCT + "960", "supply, output, sensing distance and LEDON behaviour, 3.3 V bypass note"),
             S("Pololu QTR-8x reflectance sensor array with 11x1 connection pins labeled (picture 0J621)", IMG + "0J621.1200.jpg", "pin order and names of the 11-pin row")],
    code=dict(title="Read six sensors and print them", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("LEDON", "5V", True),
            UNO_W("OUT1", "A0"), UNO_W("OUT2", "A1"), UNO_W("OUT3", "A2"),
            UNO_W("OUT4", "A3"), UNO_W("OUT5", "A4"), UNO_W("OUT6", "A5")],
)
emit("pololu-qtr-8a", QTR_BUILD, dict(QTR_DATA, pins=QTR_PINS, parts=QTR_DATA["parts"]), "read_six", QTR_SKETCH)
