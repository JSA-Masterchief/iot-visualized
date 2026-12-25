"""Batch: DFRobot sensor and driver modules, part 4 (round 9, group dfrobot3).

Facts come from the DFRobot wiki pages (wiki.dfrobot.com/<sku>): specification tables, pinout tables and FAQs,
read before each entry. The PM2.5 frame format, the checksum and the SET/RESET behaviour come from the sensor
datasheet linked from the wiki. Board outlines and housings are the sizes the wiki gives. Headers, chips, housings
and fittings are simplified shapes placed by eye: no DFRobot drawing with those positions was used, so the
geometry is approximate for every part here.

    python tools/gen/batch_dfrobot_4.py      (from the repo root; writes components/<id>/)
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

# ================================================================ 7. SEN0177 laser PM2.5 air quality sensor
PM_BUILD = case_build(
    "DFRobot Gravity laser PM2.5 air quality sensor (SEN0177). Units: mm. Z up, housing bottom at z=0, inlet on top.\n"
    "Housing 65 x 42 x 23 mm from the wiki (the sensor datasheet gives 46 x 35 x 20 mm; the wiki size is used). The eight-pin\n"
    "row is placed by eye on the front face. The inlet and fan grille are simple shapes placed by eye.",
    [
        'kit.box("housing", 65.0, 42.0, 23.0, 0.0, 0.0, 0.0, P["white"], 1.0)',
        'kit.box("front_connector", 22.0, 4.0, 4.0, 0.0, -23.0, 9.0, P["plastic"], 0.3)',
        'kit.cyl("inlet", 6.0, 3.0, 0.0, 0.0, 23.0, P["plastic"], 32)',
        'kit.cyl("grille", 5.0, 0.6, 0.0, 0.0, 26.0, P["mesh"], 32)',
        'kit.box("label", 40.0, 0.2, 14.0, 0.0, 21.0, 4.0, P["silk"], 0.0)',
    ],
    [("VCC", -8.89, -26.0), ("GND", -6.35, -26.0), ("SET", -3.81, -26.0), ("RXD", -1.27, -26.0),
     ("TXD", 1.27, -26.0), ("RESET", 3.81, -26.0), ("NC_1", 6.35, -26.0), ("NC_2", 8.89, -26.0)],
    [("sensor", 0.0, 0.0, 12.0), ("laser", -10.0, 0.0, 6.0), ("connector", 0.0, -23.0, 13.0)],
)
PM_PINS = [
    P_("VCC", "VCC", "power", "Power input, 4.95 V to 5.05 V (wiki pin 1). The datasheet asks for a stable 5 V (pin 1, power).", accepts=[4.95, 5.05]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 2)."),
    P_("SET", "SET", "sig_in", "Mode input, 3.3 V logic (wiki pin 3, SET). SET = 1 is continuous sampling and SET = 0 is low-power standby (datasheet)."),
    P_("RXD", "RXD", "sig_in", "Serial receive pin, 3.3 V logic (wiki pin 4). Not used by the example, which only reads."),
    P_("TXD", "TXD", "sig_out", "Serial transmit pin, 3.3 V logic (wiki pin 5). Sends a 32-byte frame each sample (datasheet).", drives_v=3.3),
    P_("RESET", "RESET", "ctl", "Reset, low resets the module (wiki pin 6). The datasheet says it need not be used when hanging or pulled high, so it is left unconnected."),
    P_("NC_1", "NC", "nc", "Empty pin (wiki pins 7 and 8)."),
    P_("NC_2", "NC", "nc", "Empty pin (wiki pins 7 and 8)."),
]
PM_DATA = dict(
    name="DFRobot Gravity laser PM2.5 air quality sensor (SEN0177)", category="sensor",
    summary="A 65 x 42 x 23 mm laser particle sensor with a serial output. Every second it sends a 32-byte frame with PM1.0, PM2.5 and PM10 readings.",
    interfaces=["UART"], camera=CAM,
    specs=[["Operating voltage", "4.95 V to 5.05 V (wiki)"],
           ["Maximum current", "120 mA (wiki)"],
           ["Standby current", "200 uA or less (wiki)"],
           ["Measuring range", "0 to 999 ug/m3 (wiki)"],
           ["Particle sizes", "0.3 to 1.0, 1.0 to 2.5 and 2.5 to 10 um (wiki)"],
           ["Response time", "10 s or less (wiki)"],
           ["Operating temperature", "-20 C to 50 C (wiki)"],
           ["Operating humidity", "0 to 99 % RH (wiki); 0 to 80 % (datasheet)"],
           ["Serial", "9600 baud, no parity, 1 stop bit, 32-byte frame (datasheet)"],
           ["Size", "65 x 42 x 23 mm (wiki); 46 x 35 x 20 mm (datasheet)"]],
    pins=PM_PINS,
    parts=[part("sensor", "Laser sensing chamber", "The optical chamber that counts particles in the air sample. The datasheet describes the principle as laser scattering."),
           part("laser", "Laser and detector", "The laser and the light detector inside the chamber. The wiki does not describe them."),
           part("connector", "Front connector", "The pin row on the front face (VCC, GND, SET, RXD, TXD, RESET and two empty pins).")],
    gotchas=["The wiki asks for 4.95 to 5.05 V with ripple under 100 mV, and at least 5 V at 200 mA. A USB port or an Uno's 5 V pin may not hold that, so use a regulated 5 V supply for real readings.",
             "The wiki gives 0 to 99 % RH and the datasheet gives 0 to 80 % RH. Treat 80 % as the limit the datasheet gives.",
             "The wiki gives a housing of 65 x 42 x 23 mm and the datasheet gives 46 x 35 x 20 mm. Measure the module you have before you design a mount.",
             "SET is a 3.3 V input. The example ties it to the Uno's 3V3 pin so the sensor samples continuously. The Uno's D0 and D1 are the USB serial pins, so the sketch uses SoftwareSerial on D2 and D3 instead."],
    model_notes="Supply range, current, measuring range, particle sizes, response time, temperature and the pin names are from the wiki's specification and pinout tables; the pin table matches the datasheet's table. The 9600 baud serial, the 32-byte frame, the PM1.0, PM2.5 and PM10 positions and the 16-bit checksum (sum of the first 30 bytes) are from the HK-A5 datasheet linked from the SEN0177 wiki page. The wiki and the datasheet disagree on size and humidity; both figures are shown. The housing and inlet are simple shapes placed by eye.",
    sources=[S("DFRobot SEN0177 wiki", WIKI + "sen0177/", "specs (4.95 to 5.05 V, 120 mA, 200 uA standby, 0 to 999 ug/m3, particle sizes, 10 s response, -20 to 50 C, 0 to 99 % RH, 65 x 42 x 23 mm), pinout table (VCC, GND, SET, RXD, TXD, RESET, NC), power quality text"),
             S("DFRobot SEN0177 HK-A5 datasheet", "https://dfimg.dfrobot.com/wiki/19421/SEN0177_laser-pm-air-quality-sensor_datasheet_V1.0.pdf", "9600 baud, 32-byte frame starting 0x42 0x4D, data 1 (PM1.0), data 2 (PM2.5), data 3 (PM10), 16-bit check code, SET and RESET behaviour, 0 to 80 % RH, 46 x 35 x 20 mm")],
    code=dict(title="Print PM1.0, PM2.5 and PM10", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SET", "3V3", tie=True), U("TXD", "D2")],
)
PM_SKETCH = """
// Read PM1.0, PM2.5 and PM10 from the SEN0177 (HK-A5 datasheet protocol) over SoftwareSerial.
// The sensor sends a 32-byte frame: 0x42 0x4D, a length, 13 data words and a 16-bit check code.
// Values are in ug/m3. SET is tied high in the wiring, so the sensor samples continuously.
#include <SoftwareSerial.h>

SoftwareSerial pmSerial(2, 3);  // D2 receives the sensor's TXD; D3 would send to its RXD (not used)
const int FRAME_LEN = 32;
byte frame[FRAME_LEN];

// Fill frame[] with one packet. Returns true only if the start bytes and the check code match.
bool readFrame() {
  unsigned long t0 = millis();
  while (millis() - t0 < 2000) {
    if (pmSerial.available() < 1) {
      continue;
    }
    if (pmSerial.read() != 0x42) {
      continue;
    }
    frame[0] = 0x42;
    int got = 1;
    unsigned long t1 = millis();
    while (got < FRAME_LEN && millis() - t1 < 500) {
      if (pmSerial.available() > 0) {
        frame[got] = pmSerial.read();
        got++;
      }
    }
    if (got == FRAME_LEN && frame[1] == 0x4D) {
      uint16_t sum = 0;
      for (int i = 0; i < 30; i++) {
        sum += frame[i];
      }
      uint16_t check = ((uint16_t)frame[30] << 8) | frame[31];
      if (sum == check) {
        return true;
      }
    }
  }
  return false;
}

uint16_t word_at(int i) {
  return ((uint16_t)frame[i] << 8) | frame[i + 1];
}

void setup() {
  Serial.begin(9600);
  pmSerial.begin(9600);
}

void loop() {
  if (readFrame()) {
    Serial.print("PM1.0 ");
    Serial.print(word_at(4));
    Serial.print("  PM2.5 ");
    Serial.print(word_at(6));
    Serial.print("  PM10 ");
    Serial.println(word_at(8));
  } else {
    Serial.println("no valid frame");
  }
  delay(1000);
}
"""
emit("dfrobot-pm25-laser-sen0177", PM_BUILD, PM_DATA, "read_pm", PM_SKETCH)


# ================================================================ 8. SEN0216 water flow sensor
FLOW_BUILD = case_build(
    "DFRobot Gravity digital water flow sensor, 1/8 inch (SEN0216). Units: mm. Z up, housing bottom at z=0, pipe along X.\n"
    "Overall length 58 mm and body 35 x 26 mm from the wiki. The housing is a box, the pipe fittings are cylinders and the\n"
    "three-wire lead is placed by eye. The flow element inside the housing is not visible and is shown only as an anchor.",
    [
        'kit.box("housing", 36.0, 26.0, 26.0, 0.0, 0.0, 0.0, P["white"], 1.0)',
        'kit.cyl("fitting_left", 3.5, 11.0, -23.5, 0.0, 13.0, P["plastic"], 24, axis="X")',
        'kit.cyl("fitting_right", 3.5, 11.0, 23.5, 0.0, 13.0, P["plastic"], 24, axis="X")',
        'kit.box("lead_block", 8.0, 4.0, 4.0, 0.0, 14.0, 4.0, P["plastic"], 0.3)',
    ],
    [("SIG", -2.54, 16.0), ("VCC", 0.0, 16.0), ("GND", 2.54, 16.0)],
    [("body", 0.0, 0.0, 30.0), ("flow_element", 0.0, 0.0, 13.0), ("connector", 0.0, 14.0, 6.0)],
)
FLOW_PINS = [
    P_("SIG", "Signal", "sig_out", "Pulse output (wiki pin 1, green wire, Signal). The wiki gives the high level as above 4.5 V at a 5 V input and the low level as below 0.5 V. Count the rising edges.", drives_v=4.5),
    P_("VCC", "VCC", "power", "Power input, 5 V to 12 V (wiki pin 2, red wire, 5~12 V).", accepts=[5.0, 12.0]),
    P_("GND", "GND", "gnd", "Ground (wiki pin 3, black wire, GND)."),
]
FLOW_DATA = dict(
    name="DFRobot Gravity digital water flow sensor, 1/8 inch (SEN0216)", category="sensor",
    summary="A plastic in-line water flow sensor with a pulse output. It sends 5880 pulses per litre, so counting pulses gives the flow rate.",
    interfaces=["Digital"], camera=CAM,
    specs=[["Inner diameter", "4 mm (wiki)"],
           ["Outside diameter", "7 mm (wiki)"],
           ["Water flow range", "0.3 to 6 L/min (wiki)"],
           ["Accuracy", "+/-5 % for 0.3 to 3 L/min (wiki)"],
           ["Voltage range", "5 V to 12 V (wiki)"],
           ["Operating current", "15 mA at 5 V (wiki)"],
           ["Pulse high level", "above 4.5 V at a 5 V input (wiki)"],
           ["Pulse low level", "below 0.5 V at a 5 V input (wiki)"],
           ["Pulse duty ratio", "50 % +/- 10 % (wiki)"],
           ["Flow formula", "1 L = 5880 pulses (wiki)"],
           ["Proof water pressure", "under 0.8 MPa (wiki)"],
           ["Working humidity", "35 to 90 % RH, no frost (wiki)"],
           ["Dimension", "58 x 35 x 26 mm (wiki)"],
           ["Weight", "30 g (wiki)"]],
    pins=FLOW_PINS,
    parts=[part("body", "Plastic housing", "The body of the sensor, with a pipe fitting at each end (wiki: 4 mm inner and 7 mm outside diameter)."),
           part("flow_element", "Flow element", "The part inside the housing that turns with the water and makes the pulses. The wiki gives no detail."),
           part("connector", "Three-wire lead", "Green signal, red VCC and black GND wires (wiki pins 1 to 3).")],
    gotchas=["Count pulses, not voltage. The wiki says 1 L is 5880 pulses, so flow in L/min is pulses per second times 60 divided by 5880.",
             "The wiki gives the pulse high level only for a 5 V input (above 4.5 V). For a 12 V supply it gives no level, so check your counter's input rating before you connect it.",
             "The flow range is 0.3 to 6 L/min, but the +/-5 % accuracy is only given up to 3 L/min (wiki).",
             "The proof water pressure is under 0.8 MPa (wiki). Do not run the line above that pressure."],
    model_notes="The pin names and colours, the 5 to 12 V supply, the 5880 pulses per litre formula, the pulse levels, the flow range, the accuracy and the dimensions are from the wiki's specification table and pinout table. The housing, fittings and lead are simple shapes placed by eye; the wiki has no drawing with their positions, and the flow element inside is not drawn.",
    sources=[S("DFRobot SEN0216 wiki", WIKI + "sen0216/", "specs (4 mm inner and 7 mm outside diameter, 0.3 to 6 L/min, 5 to 12 V, 15 mA, pulse levels above 4.5 V and below 0.5 V, 50 % duty, 1 L = 5880 pulses, under 0.8 MPa, 35 to 90 % RH, 58 x 35 x 26 mm, 30 g), pinout (green Signal, red VCC, black GND)")],
    code=dict(title="Count pulses and print L/min", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SIG", "D2")],
)
FLOW_SKETCH = """
// Count pulses from the SEN0216 flow sensor on D2 and print litres per minute once a second.
// The wiki says 1 litre is 5880 pulses.
const int FLOW_PIN = 2;
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  pinMode(FLOW_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN), countPulse, RISING);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  unsigned long count = pulses;
  pulses = 0;
  interrupts();
  // pulses in the last second -> pulses per minute -> litres per minute
  float litresPerMinute = (count * 60.0) / 5880.0;
  Serial.print("L/min: ");
  Serial.println(litresPerMinute, 2);
  delay(1000);
}
"""
emit("dfrobot-water-flow-sen0216", FLOW_BUILD, FLOW_DATA, "count_flow", FLOW_SKETCH)


# ================================================================ 9. DRI0044 TB6612FNG dual motor driver
TB_BUILD = board_build(
    "DFRobot Fermion TB6612FNG dual DC motor driver breakout (DRI0044). Units: mm. Z up, board bottom at z=0, chip up.\n"
    "Board 20 x 19.5 mm from the wiki. The twelve pins are placed by eye in two rows of six along the long edges, in the\n"
    "wiki's numbering (1 to 6 on the top edge, 7 to 12 on the bottom edge). The driver chip is a simple box.",
    20.0, 19.5,
    [dict(pins=["DIR1", "PWM1", "PWM2", "DIR2", "GND_1", "VCC"], x=-6.35, y=8.5, side=-1,
          text={"DIR1": "DIR1", "PWM1": "PWM1", "PWM2": "PWM2", "DIR2": "DIR2", "GND_1": "GND", "VCC": "VCC"}),
     dict(pins=["M1", "M1N", "M2", "M2N", "GND_2", "VM"], x=-6.35, y=-8.5, side=1,
          text={"M1": "M1", "M1N": "M1-", "M2": "M2", "M2N": "M2-", "GND_2": "GND", "VM": "VM"})],
    [
        'kit.box("driver_ic", 8.0, 8.0, 1.2, 0.0, 0.0, BT, P["ic"], 0.1)',
        'fam.chip_text("TB6612FNG", 0.9, 0.0, 0.0, BT + 1.25)',
    ],
    [("driver", 0.0, 0.0, BT + 1.6)],
)
TB_PINS = [
    P_("DIR1", "DIR1", "sig_in", "Motor 1 direction control (wiki pin 1). Logic input."),
    P_("PWM1", "PWM1", "sig_in", "Motor 1 speed control, PWM (wiki pin 2)."),
    P_("PWM2", "PWM2", "sig_in", "Motor 2 speed control, PWM (wiki pin 3)."),
    P_("DIR2", "DIR2", "sig_in", "Motor 2 direction control (wiki pin 4). Logic input."),
    P_("GND_1", "GND", "gnd", "Negative power supply, ground (wiki pin 5)."),
    P_("VCC", "VCC", "power", "Logic power, 2.7 V to 5.5 V (wiki spec table; pin 6 text says 3.3 V to 5 V or an IO port high).", accepts=[2.7, 5.5]),
    P_("M1", "M1", "sig_out", "Motor 1 output 1, the A channel (wiki pin 7)."),
    P_("M1N", "M1-", "sig_out", "Motor 1 output 2, the A channel (wiki pin 8, M1-)."),
    P_("M2", "M2", "sig_out", "Motor 2 output 1, the B channel (wiki pin 9)."),
    P_("M2N", "M2-", "sig_out", "Motor 2 output 2, the B channel (wiki pin 10, M2-)."),
    P_("GND_2", "GND", "gnd", "Negative power supply, ground (wiki pin 11)."),
    P_("VM", "VM", "power", "Motor supply (wiki pin 12: 3.3 V to 12 V). The spec table gives 2.5 V to 12 V; the lower figure is not used here.", accepts=[3.3, 12.0]),
]
TB_DATA = dict(
    name="DFRobot Fermion TB6612FNG dual DC motor driver (DRI0044)", category="module",
    summary="A 20 x 19.5 mm dual motor driver. Each channel takes a direction input and a PWM speed input, and drives up to 1.2 A continuously.",
    interfaces=["PWM", "Digital"], camera=CAM,
    specs=[["Logic supply (VCC)", "2.7 V to 5.5 V (wiki)"],
           ["Motor supply (VM)", "2.5 V to 12 V (wiki spec table); 3.3 V to 12 V (wiki pin table)"],
           ["Output current", "1.2 A continuous per channel (wiki)"],
           ["Start or peak current", "2 A continuous pulse, 3.2 A single pulse (wiki)"],
           ["Dimension", "20 x 19.5 mm (wiki)"]],
    pins=TB_PINS,
    parts=[part("driver", "TB6612FNG driver chip", "The dual motor driver chip named in the wiki's product title. Its outputs leave the board on the M1, M1- and M2, M2- pins that the motors connect to."),],
    gotchas=["VM is the motor supply and is separate from VCC. The wiki's spec table gives 2.5 V to 12 V for VM and its pin table gives 3.3 V to 12 V, so keep VM between 3.3 V and 12 V.",
             "The output current is 1.2 A continuous per channel (wiki), with 2 A as a continuous pulse and 3.2 A for a single pulse. A stalled motor can draw more than its running current, so check its stall current before you connect it.",
             "The wiki's text gives the DIR and PWM pins but no direction table. Which way a motor turns for DIR high depends on how its leads are wired, so test one motor first.",
             "The example wires the logic side and VCC only. The motors and VM are not wired, so the sketch will not turn a motor until a motor supply is added."],
    model_notes="Board size (20 x 19.5 mm), the logic and motor supplies, the output and peak currents and the twelve pin names and order are from the wiki's specification and pinout tables. The VM range differs between the wiki's two tables; the stricter 3.3 V to 12 V is used. The pins are placed by eye in two rows, because the wiki gives a numbered list rather than a drawing. The sparkfun-tb6612fng part in the library is a different board.",
    sources=[S("DFRobot DRI0044 TB6612FNG wiki", WIKI + "dri0044/", "specs (VCC 2.7 to 5.5 V, VM 2.5 to 12 V, 1.2 A continuous, 2 A and 3.2 A peaks, 20 x 19.5 mm), pinout table (twelve pins in numbered order, VM 3.3 to 12 V)")],
    code=dict(title="Run both motor channels", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND_1", "GND_1"), U("DIR1", "D7"), U("PWM1", "D9"), U("DIR2", "D8"), U("PWM2", "D10")],
)
TB_SKETCH = """
// Drive both channels of the DRI0044 in turn at half speed, then stop.
// The wiki gives DIR (direction) and PWM (speed) pins for each channel but no direction table,
// so which way a motor turns for DIR HIGH depends on how the motor is wired.
// No motor supply (VM) or motor is wired in the example, so this only checks the logic side.
const int DIR1 = 7;
const int PWM1 = 9;
const int DIR2 = 8;
const int PWM2 = 10;

void runChannel(int dirPin, int pwmPin, int speed) {
  digitalWrite(dirPin, HIGH);
  analogWrite(pwmPin, speed);
  delay(2000);
  analogWrite(pwmPin, 0);
}

void setup() {
  pinMode(DIR1, OUTPUT);
  pinMode(PWM1, OUTPUT);
  pinMode(DIR2, OUTPUT);
  pinMode(PWM2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println("channel 1");
  runChannel(DIR1, PWM1, 128);
  delay(1000);
  Serial.println("channel 2");
  runChannel(DIR2, PWM2, 128);
  delay(5000);
}
"""
emit("dfrobot-tb6612-dri0044", TB_BUILD, TB_DATA, "run_channels", TB_SKETCH)


# ================================================================ 10. SEN0322 electrochemical oxygen sensor
O2_BUILD = case_build(
    "DFRobot Gravity electrochemical oxygen sensor (SEN0322). Units: mm. Z up, housing bottom at z=0, sensing cell on top.\n"
    "Housing 37 x 27 x 24.5 mm from the wiki. The four-pin row is placed by eye on the front face. The sensing cell and the\n"
    "interface board are simple shapes placed by eye; the wiki gives no drawing with their positions.",
    [
        'kit.box("housing", 37.0, 27.0, 24.5, 0.0, 0.0, 0.0, P["white"], 1.0)',
        'kit.cyl("sensing_cell", 9.0, 8.0, 0.0, 0.0, 24.5, P["steel"], 32)',
        'kit.box("interface_board", 30.0, 20.0, 1.0, 0.0, 0.0, 8.0, P["pcb"], 0.2)',
        'kit.box("front_strip", 14.0, 3.0, 4.0, 0.0, -14.5, 3.0, P["plastic"], 0.3)',
    ],
    [("SDA", -3.81, -16.0), ("SCL", -1.27, -16.0), ("GND", 1.27, -16.0), ("VCC", 3.81, -16.0)],
    [("cell", 0.0, 0.0, 33.0), ("board", 0.0, 0.0, 9.5), ("connector", 0.0, -14.5, 6.0)],
)
O2_PINS = [
    P_("SDA", "SDA", "io", "I2C data line (wiki pin 1, I2C System Data Line)."),
    P_("SCL", "SCL", "io", "I2C clock line (wiki pin 2, I2C System Clock Line)."),
    P_("GND", "GND", "gnd", "Ground (wiki pin 3, -)."),
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5.5 V DC (wiki pin 4, +).", accepts=[3.3, 5.5]),
]
O2_DATA = dict(
    name="DFRobot Gravity electrochemical oxygen sensor (SEN0322)", category="sensor",
    summary="A 37 x 27 x 24.5 mm oxygen sensor with an I2C output. It measures oxygen from 0 to 25 % by volume.",
    interfaces=["I2C"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.5 V DC (wiki)"],
           ["Output", "I2C (wiki)"],
           ["Measurement range", "0 to 25 % vol (wiki)"],
           ["Maximum measurement limit", "30 % vol (wiki)"],
           ["Resolution", "0.15 % vol (wiki)"],
           ["Sensitivity", "(0.10 +/- 0.05) mA in air (wiki)"],
           ["Stability", "under 2 % each month (wiki)"],
           ["Repeatability", "under 2 % (wiki)"],
           ["Response time", "15 s or less (wiki)"],
           ["Operating temperature", "-20 C to 50 C (wiki)"],
           ["Operating humidity", "0 to 99 % RH, no condensation (wiki)"],
           ["Lifetime", "over 2 years in air (wiki)"],
           ["Dimension", "37 x 27 x 24.5 mm (wiki)"],
           ["Weight", "0.037 kg (wiki)"]],
    pins=O2_PINS,
    parts=[part("cell", "Electrochemical sensing cell", "The oxygen cell. The wiki names the sensor type as electrochemical."),
           part("board", "Interface board", "The board that turns the cell signal into I2C. The wiki does not describe its circuit."),
           part("connector", "Four-pin row", "The four wires or pins: SDA, SCL, GND and VCC (wiki pinout table).")],
    gotchas=["The wiki gives no I2C address. Run the scan in the sketch first and use the address it prints.",
             "The measurement range is 0 to 25 % by volume and the wiki's maximum limit is 30 %. Readings above 25 % are outside the stated range.",
             "The wiki gives a lifetime of over 2 years in air. Plan to replace the cell on that schedule.",
             "The wiki gives no calibration steps, so this example only reads the bus."],
    model_notes="Housing (37 x 27 x 24.5 mm), supply (3.3 to 5.5 V), I2C output, range, resolution, sensitivity, stability, response time and the four pin names and order are from the wiki's specification and pinout tables. The sensor type is from the wiki's product name. The cell, interface board and front strip are simple shapes placed by eye. The wiki gives no I2C address.",
    sources=[S("DFRobot SEN0322 oxygen sensor wiki", WIKI + "sen0322/", "specs (3.3 to 5.5 V, I2C output, 0 to 25 % vol, 30 % limit, 0.15 % resolution, 15 s response, -20 to 50 C, 2 years, 37 x 27 x 24.5 mm), pinout table (SDA, SCL, GND, VCC)")],
    code=dict(title="Scan the I2C bus", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND", "GND_1"), U("SDA", "SDA"), U("SCL", "SCL")],
)
emit("dfrobot-o2-sensor-sen0322", O2_BUILD, O2_DATA, "scan_i2c", I2C_SCAN)


# ================================================================ 11. SEN0308 IP65 capacitive soil moisture
IP_BUILD = case_build(
    "DFRobot Gravity IP65 capacitive soil moisture sensor (SEN0308). Units: mm. Z up, probe bottom at z=0, probe along X.\n"
    "Probe 175 x 30 mm from the wiki. The four-pin connector block is at the -X end and is placed by eye. The probe is a\n"
    "simple flat strip; the wiki gives no drawing with its outline.",
    [
        'kit.box("probe_strip", 150.0, 30.0, 2.0, 12.0, 0.0, 0.0, P["pcb"], 0.2)',
        'kit.box("sensing_fingers", 140.0, 14.0, 0.2, 12.0, 0.0, 2.0, P["gold"], 0.0)',
        'kit.box("connector_block", 12.0, 14.0, 6.0, -69.0, 0.0, 0.0, P["white"], 0.5)',
    ],
    [("VCC", -73.0, -3.81), ("GND_1", -73.0, -1.27), ("SIG", -73.0, 1.27), ("GND_2", -73.0, 3.81)],
    [("probe", 12.0, 0.0, 3.0), ("connector", -69.0, 0.0, 8.0)],
)
IP_PINS = [
    P_("VCC", "VCC", "power", "Power input, 3.3 V to 5.5 V DC (wiki, red wire).", accepts=[3.3, 5.5]),
    P_("GND_1", "GND", "gnd", "Ground (wiki pinout table, first black wire)."),
    P_("SIG", "SIG", "sig_out", "Analog output, 0 to 2.9 V DC (wiki, yellow wire, Signal).", drives_v=2.9),
    P_("GND_2", "GND", "gnd", "Second ground (wiki pinout table, second black wire). Connect one of the two black wires; the other is the same net."),
]
IP_DATA = dict(
    name="DFRobot Gravity IP65 capacitive soil moisture sensor (SEN0308)", category="sensor",
    summary="A 175 x 30 mm capacitive soil probe in an IP65 housing, on a four-wire lead. Its analog output stays between 0 and 2.9 V.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Operating voltage", "3.3 V to 5.5 V DC (wiki)"],
           ["Output voltage", "0 to 2.9 V DC (wiki)"],
           ["Interface", "2.54-3P and 2.54-1P connectors (wiki)"],
           ["Dimensions", "175 x 30 mm, 6.89 x 1.18 in (wiki)"],
           ["Weight", "15 g (wiki)"]],
    pins=IP_PINS,
    parts=[part("probe", "Probe", "The capacitive sensing probe that goes into the soil. The wiki gives the IP65 rating in its product title."),
           part("connector", "Connector block", "The 2.54 mm connector block for the lead (wiki: 3-pin and 1-pin connectors).")],
    gotchas=["The output stops at 2.9 V (wiki). On a 5 V Uno the readings cover only the lower part of the scale.",
             "The pinout table lists two black wires, both GND. Connect one of them to ground; the other is the same net.",
             "The wiki gives no calibration numbers. Take a dry reading and a wet reading and use those as your range.",
             "The IP65 rating is in the product title. The wiki gives no rating for the connector end, so keep that end dry."],
    model_notes="Dimensions (175 x 30 mm), supply range, output range, connector types and the four wire colours and names are from the wiki's specification and pinout tables. The probe is a simple strip and the connector a simple block, both placed by eye.",
    sources=[S("DFRobot SEN0308 wiki", WIKI + "sen0308/", "specs (3.3 to 5.5 V, 0 to 2.9 V output, 2.54-3P and 2.54-1P, 175 x 30 mm, 15 g), pinout table (red VCC, black GND, yellow Signal, black GND)")],
    code=dict(title="Print the soil reading on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("VCC", "5V"), U("GND_1", "GND_1"), U("SIG", "A0")],
)
IP_SKETCH = """
// Read the IP65 capacitive soil sensor on A0 and print the raw count and the voltage.
// The wiki says the output stays between 0 and 2.9 V.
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
emit("dfrobot-ip65-soil-sen0308", IP_BUILD, IP_DATA, "read_soil", IP_SKETCH)


# ================================================================ 12. DFR0300 lab-grade analog EC kit
EC_BUILD = board_build(
    "DFRobot lab-grade analog EC sensor kit, signal board (DFR0300). Units: mm. Z up, board bottom at z=0, chips up.\n"
    "Signal board 42 x 32 mm from the wiki. The three-pin header is placed by eye on the -Y edge. The BNC socket for the\n"
    "probe and the signal chip are simple shapes placed by eye; the wiki gives no drawing with their positions.",
    42.0, 32.0,
    [dict(pins=["NEG", "POS", "AOUT"], x=-2.54, y=-13.0, side=1,
          text={"NEG": "-", "POS": "+", "AOUT": "A"})],
    [
        'kit.box("signal_ic", 8.0, 8.0, 1.2, -8.0, 4.0, BT, P["ic"], 0.1)',
        'fam.chip_text("EC", 1.1, -8.0, 4.0, BT + 1.25)',
        'kit.cyl("bnc_socket", 4.0, 6.0, 12.0, 9.0, BT, P["steel"], 24)',
    ],
    [("signal", -8.0, 4.0, BT + 1.6), ("bnc", 12.0, 9.0, BT + 6.0)],
)
EC_PINS = [
    P_("NEG", "-", "gnd", "Power ground, 0 V (wiki pin 1, '-')."),
    P_("POS", "+", "power", "Power input, 3.0 V to 5.0 V (wiki pin 2, '+').", accepts=[3.0, 5.0]),
    P_("AOUT", "A", "sig_out", "Analog signal output, 0 to 3.4 V (wiki pin 3, 'A').", drives_v=3.4),
]
EC_DATA = dict(
    name="DFRobot lab-grade analog EC sensor kit, signal board (DFR0300)", category="sensor",
    summary="A 42 x 32 mm signal board for a BNC conductivity probe. It gives an analog voltage from 0 to 3.4 V that tracks the water's conductivity.",
    interfaces=["Analog"], camera=CAM,
    specs=[["Supply voltage", "3.0 V to 5.0 V (wiki)"],
           ["Output voltage", "0 to 3.4 V (wiki)"],
           ["Probe connector", "BNC (wiki)"],
           ["Signal connector", "PH2.0-3P (wiki)"],
           ["Measurement accuracy", "+/-5 % F.S. (wiki)"],
           ["Board size", "42 x 32 mm (wiki)"],
           ["Probe type", "Laboratory grade, cell constant 1.0 (wiki)"],
           ["Detection range", "0 to 20 mS/cm; recommended 1 to 15 mS/cm (wiki)"],
           ["Probe temperature range", "0 to 40 C (wiki)"],
           ["Probe life", "over 0.5 year at typical use (wiki)"],
           ["Cable length", "100 cm (wiki)"]],
    pins=EC_PINS,
    parts=[part("signal", "Signal conditioner circuit", "The circuit that turns the probe's signal into a 0 to 3.4 V output. The wiki gives no part names."),
           part("bnc", "BNC probe socket", "The socket the lab-grade probe plugs into (wiki pin 4: BNC probe connector). The probe itself (cell constant 1.0, 100 cm cable, per the wiki) is not modelled."),
           ],
    gotchas=["The probe's cell constant is 1.0 and the recommended range is 1 to 15 mS/cm (wiki). Readings outside 0 to 20 mS/cm are beyond the wiki's stated range.",
             "The wiki gives no formula from output voltage to conductivity. The sketch prints volts only. Calibrate with two solutions of known conductivity before you trust the numbers.",
             "The output goes up to 3.4 V (wiki). On a 5 V Uno the readings stay below that level.",
             "The probe's temperature range is 0 to 40 C and its life is over half a year at typical use (wiki). Keep it within those limits."],
    model_notes="Board size (42 x 32 mm), supply (3.0 to 5.0 V), output (0 to 3.4 V), the three board pin names and order, the probe and connector types, the cell constant and the detection ranges are from the wiki's specification and pinout tables for the EC kit. The signal circuit, socket and header are simple shapes placed by eye.",
    sources=[S("DFRobot DFR0300 lab-grade EC kit wiki", WIKI + "dfr0300/", "specs (3.0 to 5.0 V, 0 to 3.4 V output, BNC probe, PH2.0-3P, +/-5 % F.S., 42 x 32 mm, cell constant 1.0, 0 to 20 and 1 to 15 mS/cm, 0 to 40 C, 100 cm cable), pinout table (-, +, A, BNC)")],
    code=dict(title="Print the EC signal voltage on A0", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[U("NEG", "GND_1"), U("POS", "5V"), U("AOUT", "A0")],
)
EC_SKETCH = """
// Read the EC signal board output on A0 and print the voltage.
// The wiki gives no formula from voltage to conductivity, so this sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("EC signal volts ");
  Serial.println(volts, 3);
  delay(1000);
}
"""
emit("dfrobot-ec-kit-dfr0300", EC_BUILD, EC_DATA, "read_ec", EC_SKETCH)
