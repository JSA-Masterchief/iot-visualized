"""Batch: DFRobot sensor modules, part 3 (round 9, group dfrobot3).

Facts come from the DFRobot wiki pages (wiki.dfrobot.com/<sku>): specification tables, pinout tables and FAQs,
read before each entry. Where the wiki gives no pin order, the pin order comes from the product's schematic PDF
(SEN0193) or from the chip's datasheet (MLX90614, TCA9548A). Board outlines are the sizes the wiki gives.
Headers, lenses, chips and housings are simplified shapes placed by eye: no DFRobot drawing with those
positions was used, so the geometry is approximate for every part here.

    python tools/gen/batch_dfrobot_3.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.dfrobot.com/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BLACK = "(0.02, 0.02, 0.025)"
BT = 1.6


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def U(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def board_build(doc, w, h, rows, body, parts_at, holes=(), colour=BLACK):
    """A PCB w x h mm (centred on the origin), header rows, body lines, then the part anchors."""
    lines = [
        '"""' + doc + '"""',
        "import kit, fam",
        "kit.start()",
        "P = kit.palette()",
        "BT = 1.6",
        "fam.board(%s, %s, BT, %s, holes=%r, hole_r=1.6)" % (w, h, colour, list(holes)),
    ]
    for r in rows:
        lines.append("fam.header_row(%r, %s, %s, BT, direction=%r, label_side=%s, label_text=%r)"
                     % (r["pins"], r["x"], r["y"], r.get("dir", "x"), r["side"], r.get("text", {})))
    lines += body
    for pid, x, y, z in parts_at:
        lines.append('kit.part_anchor("%s", %s, %s, %s)' % (pid, x, y, z))
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


def case_build(doc, body, pins_at, parts_at):
    """A housing with no PCB: body lines, short pin posts (pins_at = [(pin id, x, y)] at z=0) and anchors."""
    lines = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", "BT = 1.6"]
    lines += body
    for pid, x, y in pins_at:
        lines.append('kit.cyl("post_%s", 0.32, 5.0, %s, %s, 0.0, P["tin"], 10)' % (pid, x, y))
        lines.append('kit.pin_anchor("%s", %s, %s, 5.5)' % (pid, x, y))
    for pid, x, y, z in parts_at:
        lines.append('kit.part_anchor("%s", %s, %s, %s)' % (pid, x, y, z))
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


I2C_SCAN = """
// Scan the I2C bus and print the address of every device that answers.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found 0x");
      if (addr < 16) {
        Serial.print("0");
      }
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("no devices found");
  }
  Serial.println("---");
  delay(3000);
}
"""

# ================================================================ 1. SEN0018 digital infrared motion sensor
PIR_BUILD = case_build(
    "DFRobot Gravity digital infrared motion sensor (SEN0018). Units: mm. Z up, housing bottom at z=0, lens facing up.\n"
    "Board 28 x 36 mm from the wiki. The lens dome, sensing can, trigger jumper and latency potentiometer are simple\n"
    "shapes placed by eye. The three pins are placed by eye on the front edge.",
    [
        'kit.box("pcb", 28.0, 36.0, BT, 0, 0, 0, kit.mat("pcb_pir", (0.02, 0.02, 0.025), 0, .5), 0.0)',
        'kit.cyl("sensor_can", 5.5, 7.0, 0.0, -4.0, BT, P["steel"], 24)',
        'kit.cyl("lens_dome", 10.0, 6.0, 0.0, 4.0, BT, P["white"], 40)',
        'kit.box("trigger_jumper", 2.5, 5.0, 3.0, -8.0, -12.0, BT, P["plastic"], 0.2)',
        'kit.cyl("latency_pot", 2.6, 3.5, 8.0, -12.0, BT, P["ceramic"], 20)',
        'fam.chip_text("PIR", 1.2, 0.0, -4.0, BT + 7.1)',
    ],
    [("OUT", -2.54, -15.0), ("VCC", 0.0, -15.0), ("GND", 2.54, -15.0)],
    [("lens", 0.0, 4.0, BT + 6.0), ("sensor", 0.0, -4.0, BT + 7.0),
     ("jumper", -8.0, -12.0, BT + 3.0), ("pot", 8.0, -12.0, BT + 3.5)],
)
PIR_DATA = dict(
    name="DFRobot Gravity digital infrared motion sensor (SEN0018)", category="sensor",
    summary="A 28 x 36 mm infrared motion sensor with one digital output. The output goes LOW when it sees movement after a short warm-up.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Supply voltage", "3 V to 5 V (wiki)"],
           ["Current", "50 uA (wiki)"],
           ["Output HIGH", "4 V (wiki)"],
           ["Output LOW", "0.4 V (wiki)"],
           ["Detect angle", "110 degrees (wiki)"],
           ["Detect distance", "7 m (wiki)"],
           ["Trigger latency", "0.5 s to 50 s, set by the potentiometer (wiki)"],
           ["Trigger mode", "Jumper H = repeatable, L = not repeatable (wiki)"],
           ["Working temperature", "0 C to +70 C (wiki)"],
           ["Size", "28 x 36 mm (wiki)"],
           ["Weight", "25 g (wiki)"]],
    pins=[
        P_("OUT", "OUT", "sig_out", "Digital signal output (wiki pin 1: Digital Signal Out). The wiki says the output goes LOW when movement is seen after the warm-up. HIGH is about 4 V and LOW about 0.4 V.", drives_v=4.0),
        P_("VCC", "VCC", "power", "Power input, 3 V to 5 V (wiki pin 2: VCC).", accepts=[3.0, 5.0]),
        P_("GND", "GND", "gnd", "Ground (wiki pin 3: GND)."),
    ],
    parts=[part("lens", "Lens dome", "The plastic lens over the sensor. The wiki gives no drawing, so the model shows a simple dome."),
           part("sensor", "Infrared sensing element", "The element and its amplifier behind the lens. The wiki does not name the part."),
           part("jumper", "Trigger jumper", "Sets repeatable (H) or not repeatable (L) triggering (wiki pin 4)."),
           part("pot", "Latency potentiometer", "Sets the trigger latency from 0.5 s to 50 s (wiki pin 5).")],
    gotchas=["The output is LOW when movement is seen. The wiki says the alarm pin goes LOW after movement, so count LOW as motion and HIGH as still.",
             "After power-up, wait 1 to 2 seconds before you trust the output. The wiki says the sensor first takes a snapshot of the still room.",
             "The jumper chooses repeatable (H) or not repeatable (L) triggering, and the potentiometer sets the latency from 0.5 s to 50 s (wiki). Set both before you test the wiring.",
             "The detect angle is 110 degrees and the distance is 7 m (wiki). The wiki gives no test conditions for those figures."],
    model_notes="Board size (28 x 36 mm), supply (3 to 5 V), output levels (about 4 V HIGH, 0.4 V LOW), current, angle, distance, the LOW-on-motion behaviour, the 1 to 2 s warm-up and the pin order are from the wiki's specification and pinout tables. The lens, sensing element, jumper and potentiometer are simple shapes placed by eye; the wiki has no drawing with their positions.",
    sources=[S("DFRobot SEN0018 wiki", WIKI + "sen0018/", "specs (3 to 5 V, 50 uA, 4 V and 0.4 V levels, 110 degrees, 7 m, 28 x 36 mm, 25 g, 0 to 70 C), pinout (1 Digital Signal Out, 2 VCC, 3 GND, 4 jumper, 5 potentiometer), LOW on motion and 1 to 2 s snapshot in the description")],
    code=dict(title="Print motion on D2", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("OUT", "D2"), U("VCC", "5V"), U("GND", "GND_1")],
)
PIR_SKETCH = """
// Watch the SEN0018 output on D2. The wiki says the output goes LOW when it sees movement.
const int PIR_PIN = 2;
int last = HIGH;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
  Serial.println("Waiting 2 seconds for the sensor to settle...");
  delay(2000);
}

void loop() {
  int now = digitalRead(PIR_PIN);
  if (now != last) {
    if (now == LOW) {
      Serial.println("motion");
    } else {
      Serial.println("still");
    }
    last = now;
  }
  delay(50);
}
"""
emit("dfrobot-pir-motion-sen0018", PIR_BUILD, PIR_DATA, "read_motion", PIR_SKETCH)


# ================================================================ 2. URM37 ultrasonic (SEN0001)
URM37_BUILD = board_build(
    "DFRobot Fermion URM37 ultrasonic distance sensor (SEN0001). Units: mm. Z up, board bottom at z=0, transducer up.\n"
    "Board 22 x 51 mm from the wiki. The nine-pin header is placed by eye along the short edge at -Y. The transducer and\n"
    "the controller are simple shapes placed by eye; the wiki gives no drawing with their positions.",
    22.0, 51.0,
    [dict(pins=["VCC", "GND", "NRST", "ECHO", "SERVO", "COMP_TRIG", "DAC_OUT", "RXD", "TXD"],
          x=-10.16, y=-22.0, side=1,
          text={"COMP_TRIG": "COMP/TRIG", "DAC_OUT": "DAC", "NRST": "NRST", "SERVO": "SERVO", "RXD": "RXD", "TXD": "TXD"})],
    [
        'kit.cyl("transducer", 7.5, 5.0, 0, 9.0, BT, P["steel"], 36)',
        'kit.cyl("transducer_ring", 8.0, 0.8, 0, 9.0, BT, P["plastic"], 36)',
        'kit.box("controller", 8.0, 8.0, 1.2, 0, -6.0, BT, P["ic"], 0.1)',
        'fam.chip_text("URM37", 1.1, 0.0, -6.0, BT + 1.25)',
    ],
    [("transducer", 0.0, 9.0, BT + 5.0), ("controller", 0.0, -6.0, BT + 1.5)],
)
URM37_PINS = [
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5.5 V (wiki pin 1).", accepts=[3.3, 5.5]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2)."),
    P_("NRST", "NRST", "ctl", "Reset (wiki pin 3: NRST, Reset). The wiki gives no polarity or use, so it is not wired here."),
    P_("ECHO", "ECHO", "sig_out", "Measured distance as a PWM pulse width: 0 to 25000 us, 1 cm per 50 us (wiki pin 4). The wiki gives no output level, so no voltage is set here."),
    P_("SERVO", "SERVO", "io", "Servo control pin (wiki pin 5). The wiki FAQ says an ordinary 180-degree servo can be used with it. Not used here."),
    P_("COMP_TRIG", "COMP/TRIG", "sig_in", "COMP/TRIG (wiki pin 6). In on/off mode the pin is pulled low when the distance is under a preset value. In PWM mode it is the trigger input. Not wired here."),
    P_("DAC_OUT", "DAC", "sig_out", "Analog voltage output, proportional to distance (wiki pin 7). The wiki gives no volts-per-centimetre scale, so the sketch prints raw counts."),
    P_("RXD", "RXD", "uart", "Serial pin RXD (wiki pin 8). The wiki FAQ says the module works at RS232 levels, not TTL, so check its mode before connecting it to an Arduino."),
    P_("TXD", "TXD", "uart", "Serial pin TXD (wiki pin 9). The wiki's description repeats the word receiving for both serial pins, so check the direction on your board."),
]
URM37_DATA = dict(
    name="DFRobot Fermion URM37 ultrasonic distance sensor (SEN0001)", category="sensor",
    summary="A 22 x 51 mm ultrasonic distance sensor with nine pins. It has an analog voltage output, a PWM echo, and a serial port that works at RS232 levels.",
    interfaces=["Analog", "PWM", "UART"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.5 V (wiki)"],
           ["Operating current", "20 mA (wiki)"],
           ["Working temperature", "-10 C to 70 C (wiki)"],
           ["Detecting range", "2 cm to 800 cm, ultimate range 1000 cm (wiki)"],
           ["Resolution", "1 cm (wiki)"],
           ["Accuracy", "1 % (wiki)"],
           ["Measuring period", "under 100 ms (wiki)"],
           ["Dimensions", "22 x 51 mm (wiki)"],
           ["Weight", "about 25 g (wiki)"]],
    pins=URM37_PINS,
    parts=[part("transducer", "Ultrasonic transducer", "Sends the pulse and listens for the echo. The wiki gives no transducer size, so the model uses a simple cylinder."),
           part("controller", "Controller chip", "Times the echo and drives the outputs. The wiki does not name the chip.")],
    gotchas=["The serial pins work at RS232 levels, not TTL (wiki FAQ). Check the serial mode before you connect RXD or TXD to an Arduino; RS232 swings can damage a 5 V input.",
             "The DAC_OUT voltage follows distance, but the wiki gives no scale. Calibrate it against a known distance before you use it as a measurement.",
             "The wiki FAQ says a wall gives the longest reliable range and a pen gives a good close target. Results on soft or angled surfaces vary."],
    model_notes="Board size (22 x 51 mm), supply range (3.3 to 5.5 V), range (2 to 800 cm, 1000 cm ultimate), resolution, accuracy, measuring period, the nine pin names and order, the 1 cm per 50 us echo scale and the RS232 FAQ are from the wiki. The transducer and controller are simple shapes placed by eye. The wiki gives no drawing with pin positions, so the header position is approximate.",
    sources=[S("DFRobot SEN0001 URM37 wiki", WIKI + "sen0001/", "specs (3.3 to 5.5 V, 20 mA, -10 to 70 C, 2 to 800 cm, 1000 cm ultimate, 1 cm, 1 %, under 100 ms, 22 x 51 mm), pinout table (nine pins), FAQ (RS232 level warning, test surfaces)")],
    code=dict(title="Print the DAC counts on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("DAC_OUT", "A0")],
)
URM37_SKETCH = """
// Read the URM37 DAC_OUT voltage on A0 and print the raw count.
// The wiki says the voltage is proportional to distance but gives no scale, so only counts are printed.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("dac counts: ");
  Serial.println(raw);
  delay(200);
}
"""
emit("dfrobot-urm37-ultrasonic-sen0001", URM37_BUILD, URM37_DATA, "read_dac", URM37_SKETCH)


# ================================================================ 3. DFR0576 8-channel I2C multiplexer
MUX_BUILD = board_build(
    "DFRobot Gravity digital 1-to-8 I2C multiplexer (DFR0576). Units: mm. Z up, board bottom at z=0, chips facing up.\n"
    "Board 32 x 32 mm from the wiki. The five-pin header is placed by eye on the -Y edge. The switch chip (TCA9548A,\n"
    "from the module datasheet) and the address dial switches are simple boxes placed by eye.",
    32.0, 32.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA", "RESET"], x=-5.08, y=-14.0, side=1,
          text={"VCC": "+", "GND": "-", "SCL": "SCL", "SDA": "SDA", "RESET": "RST"})],
    [
        'kit.box("switch_chip", 6.0, 6.0, 1.0, -3.0, 3.0, BT, P["ic"], 0.1)',
        'fam.chip_text("TCA9548A", 0.8, -3.0, 3.0, BT + 1.05)',
        'kit.box("dial_switches", 7.0, 4.0, 2.5, 10.0, 8.0, BT, P["plastic"], 0.2)',
        'kit.box("dial_switch_a", 1.2, 1.2, 0.8, 8.0, 8.0, BT + 2.5, P["white"], 0.1)',
        'kit.box("dial_switch_b", 1.2, 1.2, 0.8, 10.0, 8.0, BT + 2.5, P["white"], 0.1)',
        'kit.box("dial_switch_c", 1.2, 1.2, 0.8, 12.0, 8.0, BT + 2.5, P["white"], 0.1)',
    ],
    [("switch", -3.0, 3.0, BT + 1.6), ("dials", 10.0, 8.0, BT + 3.0)],
)
MUX_PINS = [
    P_("VCC", "+", "power", "Power input, 3.3 V to 5.0 V (wiki pin '+', label VCC).", accepts=[3.3, 5.0]),
    P_("GND", "-", "gnd", "Ground (wiki pin '-', label GND)."),
    P_("SCL", "C", "io", "I2C clock on the controller side (wiki pin 'C', label SCL). Wire it to the controller's SCL."),
    P_("SDA", "D", "io", "I2C data on the controller side (wiki pin 'D', label SDA). Wire it to the controller's SDA."),
    P_("RESET", "R", "ctl", "Reset, active low (wiki pin 'R', label RESET). The wiki does not say whether the board holds it high, so the example leaves it unwired."),
]
MUX_DATA = dict(
    name="DFRobot Gravity digital 1-to-8 I2C multiplexer (DFR0576)", category="module",
    summary="A 32 x 32 mm board that splits one I2C bus into eight. It has three dial switches for the address and one control byte picks the channel.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.0 V (wiki)"],
           ["Interface level", "3.3 V high, 0 V low (wiki)"],
           ["Protocol", "I2C, 100 kHz or 400 kHz (wiki)"],
           ["I2C ports", "8 (wiki)"],
           ["Default address", "0x70, with all dials at 0 (wiki)"],
           ["Address range", "0x70 to 0x77, set by the dial switches (wiki)"],
           ["Dimension", "32 x 32 mm (wiki)"],
           ["Connector", "PH2.0-4P (wiki); the pinout table lists five pins, see gotchas"]],
    pins=MUX_PINS,
    parts=[part("switch", "I2C switch chip", "The TCA9548A chip named in the module's datasheet file. It has one control register: each bit turns one channel on or off."),
           part("dials", "Address dial switches", "Three dial switches (A0, A1, A2). All at 0 gives 0x70; all at 1 gives 0x77 (wiki).")],
    gotchas=["The wiki's connector line says PH2.0-4P, but its pinout table lists five pins: +, -, C, D and R. This model follows the pinout table. Check the pins on your board before you crimp a cable.",
             "The channels are picked by one control byte sent to the module's address. Bit n high turns on channel n (TCA9548A datasheet). Turn on one channel at a time or devices with the same address will clash.",
             "Two devices with the same address can sit on different channels; that is the reason to use the chip.",
             "RESET is active low (wiki). The wiki does not say whether it is pulled high on the board, so leave it unwired unless you need a reset."],
    model_notes="Board size (32 x 32 mm), the supply (3.3 to 5.0 V), I2C speeds, the 8 ports, the 0x70 to 0x77 address range and the five pin names are from the wiki. The pin order follows the wiki's pinout table, which disagrees with its connector line (see gotchas). The chip identity (TCA9548A) and the control-byte behaviour come from the TI TCA9548A datasheet linked from the wiki's download list, because the wiki itself does not name the chip. Chip, dial switches and header are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0576 wiki", WIKI + "dfr0576/", "specs (3.3 to 5.0 V, 3.3 V logic, 100/400 kHz, 8 ports, 0x70 default and 0x70 to 0x77 range, 32 x 32 mm), pinout table (+, -, C, D, R), dial switch text"),
             S("DFRobot DFR0576 TCA9548A datasheet", "https://dfimg.dfrobot.com/wiki/19287/DFR0576_gravity-tca9548a-i2c-multiplexer-module_datasheet_V1.0.pdf", "chip identity (TCA9548A), control register (one bit per channel, bit n high enables channel n), eight channels")],
    code=dict(title="Scan each multiplexer channel", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
MUX_SKETCH = """
// Scan each channel of the DFR0576 in turn and print the I2C addresses found on it.
// The control register at 0x70 takes one byte: bit n high turns on channel n (TCA9548A datasheet).
#include <Wire.h>

const byte MUX_ADDR = 0x70;

void selectChannel(byte mask) {
  Wire.beginTransmission(MUX_ADDR);
  Wire.write(mask);
  Wire.endTransmission();
}

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  for (byte ch = 0; ch < 8; ch++) {
    selectChannel(1 << ch);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(": ");
    int found = 0;
    for (byte addr = 8; addr < 120; addr++) {
      if (addr == MUX_ADDR) {
        continue;
      }
      Wire.beginTransmission(addr);
      if (Wire.endTransmission() == 0) {
        Serial.print("0x");
        Serial.print(addr, HEX);
        Serial.print(" ");
        found++;
      }
    }
    if (found == 0) {
      Serial.print("none");
    }
    Serial.println();
  }
  selectChannel(0);
  Serial.println("---");
  delay(3000);
}
"""
emit("dfrobot-i2c-mux-dfr0576", MUX_BUILD, MUX_DATA, "scan_channels", MUX_SKETCH)


# ================================================================ 4. MAX30102 heart rate and oximeter (SEN0344)
MAX_BUILD = board_build(
    "DFRobot Fermion MAX30102 heart rate and blood oxygen sensor breakout (SEN0344). Units: mm. Z up, board bottom at z=0,\n"
    "sensor window facing up. Board 18 x 22 mm from the wiki. The two six-pin rows are placed by eye on the long edges.\n"
    "The optical window and the chip are simple shapes placed by eye.",
    18.0, 22.0,
    [dict(pins=["V3_1", "GND_1", "SCL", "SDA", "RST", "NC_1"], x=-6.35, y=9.5, side=-1,
          text={"V3_1": "3V3", "GND_1": "GND", "SCL": "SCL", "SDA": "SDA", "RST": "RST", "NC_1": "NC"}),
     dict(pins=["V3_2", "GND_2", "RX", "TX", "INT", "NC_2"], x=-6.35, y=-9.5, side=1,
          text={"V3_2": "3V3", "GND_2": "GND", "RX": "RX", "TX": "TX", "INT": "INT", "NC_2": "NC"})],
    [
        'kit.box("optical_window", 8.0, 5.0, 0.6, 0, 1.0, BT, kit.mat("glass_dark_red", (0.32, 0.04, 0.05), 0, .15, 0.9), 0.1)',
        'kit.box("sensor_chip", 4.0, 4.0, 0.9, -4.0, -4.0, BT, P["ic"], 0.1)',
        'fam.chip_text("MAX30102", 0.7, -4.0, -4.0, BT + 0.95)',
    ],
    [("window", 0.0, 1.0, BT + 0.6), ("chip", -4.0, -4.0, BT + 1.0)],
)
MAX_PINS = [
    P_("V3_1", "3V3", "power", "Power, 3.3 V (wiki pin 1, silkscreen 3V3 and +).", accepts=[3.3, 3.3]),
    P_("GND_1", "GND", "gnd", "Ground (wiki pin 2, silkscreen -)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 3). The module runs at 3.3 V: connect it only to a 3.3 V host or through a level shifter."),
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 4). The module runs at 3.3 V: connect it only to a 3.3 V host or through a level shifter."),
    P_("RST", "RST", "ctl", "Reset pin (wiki pin 5). The wiki does not give its polarity, so it is not wired here."),
    P_("NC_1", "NC", "nc", "Empty pin (wiki pin 6)."),
    P_("V3_2", "3V3", "power", "Second 3.3 V pad (wiki pin 7).", accepts=[3.3, 3.3]),
    P_("GND_2", "GND", "gnd", "Second ground pad (wiki pin 8)."),
    P_("RX", "RX", "uart", "Serial receive pin (wiki pin 9). The wiki gives the serial rate as 9600 bps."),
    P_("TX", "TX", "uart", "Serial transmit pin (wiki pin 10)."),
    P_("INT", "INT", "sig_out", "Interrupt output (wiki pin 11). The wiki says it pulses when new heart rate and blood oxygen data is ready. Its level is not given."),
    P_("NC_2", "NC", "nc", "Empty pin (wiki pin 12)."),
]
MAX_DATA = dict(
    name="DFRobot Fermion MAX30102 heart rate and blood oxygen sensor (SEN0344)", category="sensor",
    summary="An 18 x 22 mm optical heart rate and blood oxygen breakout on a 3.3 V supply, with I2C and serial pins and an interrupt output.",
    interfaces=["I2C", "UART"], camera=CAM,
    specs=[["Power supply", "3.3 V (wiki)"],
           ["Working current", "under 50 mA (wiki)"],
           ["Communication", "I2C and UART (wiki)"],
           ["I2C address", "0x57 (wiki)"],
           ["Baud rate", "9600 bps (wiki)"],
           ["Operating temperature", "-40 C to 85 C (wiki)"],
           ["Dimension", "18 x 22 mm (wiki)"]],
    pins=MAX_PINS,
    parts=[part("window", "Optical window", "The light path of the sensor. The wiki does not describe the parts behind it, so the model shows only the window."),
           part("chip", "MAX30102 sensor chip", "The sensor chip named in the wiki's product title.")],
    gotchas=["The module is a 3.3 V part (wiki). Power it from the 3V3 pin. The wiki gives no 5 V supply, so do not feed it 5 V.",
             "The I2C and serial lines are 3.3 V. An Uno's I2C pins are 5 V, so this example powers the module only. Use a 3.3 V board or a level shifter to connect SDA and SCL.",
             "The I2C address is 0x57 (wiki). Run the check in the sketch before you try to read data.",
             "The wiki gives no register map for reading heart rate or oxygen values, so this example only checks that the device answers."],
    model_notes="Board size (18 x 22 mm), the 3.3 V supply, the I2C address (0x57), the 9600 bps serial rate and the twelve pin names and order are from the wiki's specification and pinout tables. The optical window and chip are simple shapes placed by eye. The wiring example powers the module only, because the I2C lines are 3.3 V and the Uno's are 5 V.",
    sources=[S("DFRobot SEN0344 MAX30102 wiki", WIKI + "sen0344/", "specs (3.3 V, under 50 mA, I2C and UART, 0x57, 9600 bps, -40 to 85 C, 18 x 22 mm), pinout table (twelve pins, 3V3, GND, SCL, SDA, RST, NC, RX, TX, INT)")],
    code=dict(title="Check the sensor answers at 0x57", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("V3_1", "3V3"), U("GND_1", "GND_1")],
)
MAX_SKETCH = """
// Check that the MAX30102 breakout answers at its I2C address 0x57 (wiki).
// The wiring powers the module only. Connect SDA and SCL to a 3.3 V I2C host before running this.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  Wire.beginTransmission(0x57);
  byte err = Wire.endTransmission();
  if (err == 0) {
    Serial.println("MAX30102 answers at 0x57");
  } else {
    Serial.print("no answer, error ");
    Serial.println(err);
  }
  delay(2000);
}
"""
emit("dfrobot-max30102-sen0344", MAX_BUILD, MAX_DATA, "check_address", MAX_SKETCH)


# ================================================================ 5. SEN0193 capacitive soil moisture (probe)
SOIL_BUILD = board_build(
    "DFRobot Gravity capacitive soil moisture sensor (SEN0193). Units: mm. Z up, board bottom at z=0, probe along X.\n"
    "Probe board 98 x 23 mm from the wiki (3.86 x 0.905 in). The three-pin PH2.0 connector is at the +X end and its pin\n"
    "order (GND, VCC, SIG) is from the schematic PDF. The sensing fingers, regulator and timer are simple shapes placed by eye.",
    98.0, 23.0,
    [dict(pins=["GND_1", "VCC", "SIG"], x=44.0, y=6.0, dir="y", side=-1,
          text={"GND_1": "GND", "VCC": "VCC", "SIG": "SIG"})],
    [
        'kit.box("sensing_fingers", 70.0, 14.0, 0.2, -10.0, 0.0, BT, P["gold"], 0.0)',
        'kit.box("regulator", 3.5, 3.5, 1.2, 28.0, -4.0, BT, P["ic"], 0.1)',
        'fam.chip_text("3.0V", 0.7, 28.0, -4.0, BT + 1.25)',
        'kit.box("timer", 5.0, 4.0, 1.6, 18.0, 5.0, BT, P["ic"], 0.1)',
        'fam.chip_text("555", 0.8, 18.0, 5.0, BT + 1.65)',
    ],
    [("probe", -10.0, 0.0, BT + 0.2), ("regulator", 28.0, -4.0, BT + 1.4), ("timer", 18.0, 5.0, BT + 1.8)],
)
SOIL_PINS = [
    P_("GND_1", "GND", "gnd", "Ground: connector pin 1 (schematic J1 pin 1 goes to GND)."),
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5.5 V (wiki). Connector pin 2 (schematic J1 pin 2 goes to VCC).", accepts=[3.3, 5.5]),
    P_("SIG", "SIG", "sig_out", "Analog output, 0 to 3.0 V (wiki). Connector pin 3, the only signal pin in the schematic.", drives_v=3.0),
]
SOIL_DATA = dict(
    name="DFRobot Gravity capacitive soil moisture sensor (SEN0193)", category="sensor",
    summary="A 98 x 23 mm capacitive soil probe with a three-wire PH2.0 connector. Its analog output stays between 0 and 3.0 V.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.5 V DC (wiki)"],
           ["Output voltage", "0 to 3.0 V DC (wiki)"],
           ["Operating current", "5 mA (wiki)"],
           ["Interface", "PH2.0-3P (wiki)"],
           ["Dimensions", "3.86 x 0.905 in, about 98 x 23 mm (wiki)"],
           ["Weight", "15 g (wiki)"]],
    pins=SOIL_PINS,
    parts=[part("probe", "Probe", "The board that goes into the soil, with its sensing fingers. The wiki gives no drawing, so the model shows a flat strip."),
           part("regulator", "3.0 V regulator", "The regulator named XC6206P302 in the schematic. It is marked 3.0 V there."),
           part("timer", "Timer chip", "The timer named TLC555CDR in the schematic. The wiki does not describe its job.")],
    gotchas=["The output stops at about 3.0 V (wiki) even though the sensor runs from 3.3 to 5.5 V. On a 5 V Uno the readings cover only the lower part of the scale.",
             "The connector is PH2.0-3P. Pin 1 is GND, pin 2 is VCC and pin 3 is the signal (schematic). Check the cable before you power it.",
             "Take a reading in dry air and another in wet soil, and use those two readings as your scale. The wiki gives no calibration numbers.",
             "Keep the electronics end out of the soil. The wiki gives no rating for it."],
    model_notes="Dimensions (3.86 x 0.905 in, about 98 x 23 mm), supply range, output range, current and connector type are from the wiki's specification table. The pin order (GND, VCC, signal) and the part names (XC6206P302, TLC555CDR) are from the wiki's schematic PDF, because the wiki gives no pinout text for this sensor. The probe, regulator and timer shapes are placed by eye; the schematic gives names, not positions.",
    sources=[S("DFRobot SEN0193 wiki", WIKI + "sen0193/", "specs (3.3 to 5.5 V, 0 to 3.0 V output, 5 mA, PH2.0-3P, 3.86 x 0.905 in, 15 g)"),
             S("DFRobot SEN0193 schematic PDF", "https://dfimg.dfrobot.com/wiki/17627/SEN0193_capacitive-soil-moisture-sensor_schematics_1.0.pdf", "connector J1 pin order (1 GND, 2 VCC, 3 signal), regulator XC6206P302 (3.0 V), timer TLC555CDR")],
    code=dict(title="Print the soil reading on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("GND_1", "GND_1"), U("VCC", "5V"), U("SIG", "A0")],
)
SOIL_SKETCH = """
// Read the capacitive soil sensor on A0 and print the raw count and the voltage.
// The wiki says the output stays between 0 and 3.0 V, so the top of the range is about 3 V.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
emit("dfrobot-capacitive-soil-sen0193", SOIL_BUILD, SOIL_DATA, "read_soil", SOIL_SKETCH)


# ================================================================ 6. SEN0206 MLX90614 infrared thermometer
MLX_BUILD = board_build(
    "DFRobot Gravity IR thermometer with the MLX90614 sensor (SEN0206). Units: mm. Z up, board bottom at z=0, sensor facing up.\n"
    "Board 31.5 x 18 mm from the wiki. The four-pin header is placed by eye on the -Y edge. The round sensor can and the\n"
    "window are simple shapes placed by eye; the wiki gives no drawing with their positions.",
    31.5, 18.0,
    [dict(pins=["VCC", "GND", "SCL", "SDA"], x=-3.81, y=-7.0, side=1,
          text={"VCC": "VCC", "GND": "GND", "SCL": "SCL", "SDA": "SDA"})],
    [
        'kit.cyl("ir_can", 4.0, 4.0, 0.0, 1.0, BT, P["steel"], 24)',
        'kit.cyl("ir_window", 3.0, 0.8, 0.0, 1.0, BT + 4.0, P["crystal"], 24)',
        'fam.chip_text("MLX90614", 0.7, 0.0, -4.5, BT + 0.05)',
    ],
    [("ir_sensor", 0.0, 1.0, BT + 2.0), ("lens", 0.0, 1.0, BT + 4.8)],
)
MLX_PINS = [
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5 V (wiki pin 1, Positive Terminal).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2, Negative Terminal)."),
    P_("SCL", "SCL", "io", "I2C clock (wiki pin 3)."),
    P_("SDA", "SDA", "io", "I2C data (wiki pin 4)."),
]
MLX_DATA = dict(
    name="DFRobot Gravity IR thermometer with the MLX90614 sensor (SEN0206)", category="sensor",
    summary="A 31.5 x 18 mm non-contact infrared thermometer on I2C. It reads the temperature of the object it points at, not the air.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5 V (wiki)"],
           ["Operating current", "1.2 mA (wiki)"],
           ["Temperature range", "-70.01 C to 382.19 C, 0.01 C resolution (wiki)"],
           ["Interface", "I2C, line order VCC, GND, SCL, SDA (wiki)"],
           ["Field of view", "35 degrees (wiki)"],
           ["Dimensions", "31.5 x 18 mm (wiki)"]],
    pins=MLX_PINS,
    parts=[part("ir_sensor", "Infrared sensor", "The MLX90614 infrared sensing element (the chip name is on the wiki's pinout heading). The wiki gives no drawing of its package."),
           part("lens", "Sensor window", "The window over the sensor. The wiki gives a 35 degree field of view for the sensor.")],
    gotchas=["It reads the object in view, not the air around it. Aim it at the target and keep the target inside the 35 degree field of view (wiki).",
             "The factory I2C address is 0x5A (datasheet). The sketch uses it; run a scan first if your board differs.",
             "RAM 0x07 holds the object temperature and RAM 0x06 holds the sensor's own temperature (datasheet). Each count is 0.02 K: multiply the count by 0.02 and subtract 273.15 for Celsius (datasheet example).",
             "A value with bit 15 set (0x8xxx) is an error flag, not a temperature (datasheet)."],
    model_notes="Supply range, current, temperature range, field of view, size, the pin names and order and the interface line order are from the wiki. The I2C address (0x5A), the RAM addresses (0x06 ambient, 0x07 object), the 0.02 K resolution, the error flag and the Kelvin conversion are from the Melexis MLX90614 datasheet linked from the wiki. The can and window are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0206 wiki", WIKI + "sen0206/", "specs (3.3 to 5 V, 1.2 mA, -70.01 to 382.19 C, 35 degrees, 31.5 x 18 mm), pinout table (VCC, GND, SCL, SDA)"),
             S("DFRobot SEN0206 MLX90614 datasheet", "https://dfimg.dfrobot.com/wiki/20499/SEN0206_ir-thermometer-sensor_datasheet_1.0.pdf", "factory slave address 0x5A, RAM 0x06 (Ta) and 0x07 (Tobj1), 0.02 K resolution, error flag 0x8xxx, Kelvin conversion example")],
    code=dict(title="Read the object temperature", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SCL", "SCL"), U("SDA", "SDA")],
)
MLX_SKETCH = """
// Read the object temperature (RAM 0x07, TOBJ1) of the MLX90614 at its factory address 0x5A.
// Each count is 0.02 K (datasheet). Subtract 273.15 to get Celsius. Bit 15 set means an error flag.
#include <Wire.h>

const byte MLX_ADDR = 0x5A;
const byte TOBJ1 = 0x07;

float readObjectC() {
  Wire.beginTransmission(MLX_ADDR);
  Wire.write(TOBJ1);
  if (Wire.endTransmission(false) != 0) {
    return -999.0;
  }
  Wire.requestFrom(MLX_ADDR, (byte)3);
  if (Wire.available() < 3) {
    return -999.0;
  }
  byte lo = Wire.read();
  byte hi = Wire.read();
  Wire.read();
  unsigned int raw = ((unsigned int)hi << 8) | lo;
  if (raw & 0x8000) {
    return -998.0;
  }
  return raw * 0.02 - 273.15;
}

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  float c = readObjectC();
  Serial.print("object C: ");
  Serial.println(c, 2);
  delay(500);
}
"""
emit("dfrobot-mlx90614-sen0206", MLX_BUILD, MLX_DATA, "read_object", MLX_SKETCH)
