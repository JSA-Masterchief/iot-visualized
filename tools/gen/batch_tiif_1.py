"""Batch tiif_1: TI interface, driver and peripheral ICs in DIP packages (ti-interface group).

Pin numbers come from each TI datasheet's pin figure or pin-function table (top view, pin 1 at the notch),
downloaded from https://www.ti.com/lit/ds/symlink/<part>.pdf and read by eye where the text was unclear.
Ratings and conditions come from the datasheet's absolute-maximum and recommended-operating-conditions tables.
Parts left out (see the agent report): SN75468/SN75469 (the datasheet's pin table and pin drawing disagree on
pins 7 and 8), UCC27322 (the PDIP drawing is not in the datasheet), PWM controllers UC2842 / UC3825 / SG3524 (they run
from 8 to 40 V and no Uno sketch would be meaningful), MAX3232 / SN75C3232 (no DIP package in the datasheet),
ULN2803A / ULN2804A / SN75161 (no TI datasheet URL answered)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


# ------------------------------------------------------------------ pin helpers
# A pin spec is (id, kind, name, text, kwargs). The id is the DIP label used by fam.dip.

def sin(pid, name, text, vih=None):
    kw = {"min_high_v": vih} if vih is not None else {}
    return (pid, "sig_in", name, text, kw)


def sout(pid, name, text):
    """Output that swings to the chip's own supply."""
    return (pid, "sig_out", name, text, {"drives_v": "vcc"})


def lead(pid, name, text):
    return (pid, "lead", name, text, {})


def gnd(pid, name, text):
    return (pid, "gnd", name, text, {})


def pw(pid, lo, hi, text, name="VCC"):
    return (pid, "power", name, text, {"accepts": [lo, hi]})


def io(pid, name, text, vih=None):
    kw = {"min_high_v": vih} if vih is not None else {}
    return (pid, "io", name, text, kw)


# ------------------------------------------------------------------ wiring helpers
def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


def V5(p):
    return W(p, "5V")


def G1(p):
    return W(p, "GND_1")


def TIE_HI(p):
    return W(p, "5V", tie=True)


def TIE_LO(p):
    return W(p, "GND_1", tie=True)


def chip(cid, name, summary, spec, label, doc, inside, specs, gotchas, pdf, ti_label, code_title, sketch_name,
         sketch, wiring, interfaces, model_src, model_extra=""):
    """spec: pin specs in pin-number order (1..N). label: text printed on the chip model."""
    n = len(spec)
    pins = []
    for i, (pid, kind, nm, tx, kw) in enumerate(spec, start=1):
        if kind == "power":
            pins.append(pin(pid, nm, "power", tx, [f"pin {i}"], **kw))
        else:
            pins.append(pin(pid, nm, kind, tx, [f"pin {i}"], **kw))
    order = [s[0] for s in spec]
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(
        name=name, category="ic", summary=summary, interfaces=interfaces,
        camera=[14, 26, 30] if n <= 16 else [18, 34, 36],
        specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
        model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and marking text are approximate. "
                     f"Pin numbers and names follow the TI datasheet ({model_src}), top view with pin 1 at the notch." + model_extra),
        sources=[S(f"TI {ti_label} datasheet (PDF)", TI + pdf, model_src + "; ratings and recommended operating conditions"),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]),
        logic_v=5.0,
        wiring=wiring,
    )
    emit(cid, dip_build(doc, order, label, "TI"), data, sketch_name, sketch)


def fill(template, values):
    s = template
    for k, v in values.items():
        s = s.replace(k, v)
    return s


# ================================================================== SN7545xB dual peripheral drivers (DIP-8)
GATE_TEMPLATE = """// @TITLE@
// Wiring: 1A -> D2, 1B -> D3, VCC -> 5V, GND -> GND.
// The output is open collector: 1Y is pulled LOW (driver ON) when @WHEN@.
// Optional: an LED from 5V (through 220 Ohm) to 1Y lights when the driver is on.

const int IN_A = 2;
const int IN_B = 3;

void setup() {
  Serial.begin(9600);
  pinMode(IN_A, OUTPUT);
  pinMode(IN_B, OUTPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(IN_A, a);
    digitalWrite(IN_B, b);
    bool on = @EXPR@;
    Serial.print("1A=");
    Serial.print(a);
    Serial.print(" 1B=");
    Serial.print(b);
    Serial.print(" -> driver should be ");
    Serial.println(on ? "ON (1Y pulled LOW)" : "OFF (1Y released)");
    delay(1500);
  }
  Serial.println();
}
"""

SN7545_FAMILY = [
    # id, label, function word, C expression, human "when" text, gotcha on the function
    ("sn75451b", "SN75451B", "AND", "a && b", "1A AND 1B are both high",
     "Function is AND: the driver is ON only when BOTH inputs are high."),
    ("sn75452b", "SN75452B", "NAND", "!(a && b)", "NOT (1A AND 1B) is true, i.e. the inputs are not both high",
     "Function is NAND: the driver is ON unless BOTH inputs are high."),
    ("sn75453b", "SN75453B", "OR", "a || b", "1A OR 1B is high",
     "Function is OR: the driver is ON when EITHER input is high."),
    ("sn75454b", "SN75454B", "NOR", "!(a || b)", "NOT (1A OR 1B) is true, i.e. both inputs are low",
     "Function is NOR: the driver is ON only when BOTH inputs are low."),
]


def sn7545_part(cid, label, fn, expr, when, fn_gotcha):
    spec = [
        sin("1A", "1A", "Channel 1 logic input A (pin 1). TTL input: reads high at 2 V or more.", vih=2.0),
        sin("1B", "1B", "Channel 1 logic input B (pin 2). TTL input: reads high at 2 V or more.", vih=2.0),
        lead("1Y", "1Y", "Channel 1 open-collector output (pin 3). Pulled to ground when the function is true. "
                         "The load goes between its own supply and this pin."),
        gnd("GND", "GND", "Ground (pin 4)."),
        lead("2Y", "2Y", "Channel 2 open-collector output (pin 5). Same rule as channel 1, using 2A and 2B."),
        sin("2A", "2A", "Channel 2 logic input A (pin 6). TTL input.", vih=2.0),
        sin("2B", "2B", "Channel 2 logic input B (pin 7). TTL input.", vih=2.0),
        pw("VCC", 4.75, 5.25, "Supply, 4.75 to 5.25 V (SN7545xB, 0 to 70 C). 100 nF from here to GND."),
    ]
    sketch = fill(GATE_TEMPLATE, {"@TITLE@": f"{label} dual peripheral {fn} driver: step the four input combinations on channel 1.",
                                  "@WHEN@": when, "@EXPR@": expr})
    chip(cid, f"{label} dual peripheral {fn} driver",
         f"Dual peripheral {fn} driver: two open-collector outputs that sink up to 300 mA, for lamps, relays and LED strings from 5 V logic.",
         spec, label, f"{label} dual peripheral {fn} driver. Same datasheet covers the SN7545xB family (AND, NAND, OR, NOR).",
         "Two TTL gates, one per channel, each driving an NPN open-collector output that can sink 300 mA.",
         [["Supply (VCC)", "4.75 to 5.25 V (0 to 70 C)"],
          ["Inputs", "TTL: high needs 2 V or more, low 0.8 V or less"],
          ["Output", "Open collector, pulls to ground only"],
          ["Off-state output voltage", "30 V max"],
          ["Output current", "300 mA characterized; 400 mA continuous absolute max; 500 mA peak"],
          ["Logic function", f"{fn} of the two inputs, per channel"],
          ["Package", "DIP-8 (P)"]],
         [fn_gotcha,
          "Open collector: the output can only pull LOW. With no load, or with no supply on the load side, the pin floats.",
          "The datasheet describes no output clamp diodes for this family. Put a flyback diode across any relay coil or solenoid.",
          "Inputs are TTL with diode clamps. An unused input floats high, so tie it on purpose (to 5 V for an unused AND input, to GND for an unused OR input)."],
         f"{cid}.pdf", label, f"{label}: step the input combinations",
         f"{cid}_steps", sketch,
         [V5("VCC"), G1("GND"), W("1A", "D2"), W("1B", "D3")],
         ["TTL", "Open collector"],
         "Pin Functions table and logic diagram")


for _cid, _label, _fn, _expr, _when, _gotcha in SN7545_FAMILY:
    sn7545_part(_cid, _label, _fn, _expr, _when, _gotcha)


# ================================================================== MC1488 / SN75188 quad line drivers (DIP-14)
RS232_DRV_SPEC = [
    pw("VCCN", -15, -7.5, "Negative supply, -7.5 to -15 V (-9 V typical), external. The Uno cannot supply it.", name="VCC-"),
    sin("1A", "1A", "Driver 1 input (pin 2). Driver 1 is an inverter: 1Y = NOT 1A. TTL input.", vih=1.9),
    lead("1Y", "1Y", "Driver 1 output (pin 3). RS-232 level from the external rails. Never wire this to an Arduino pin."),
    sin("2A", "2A", "Driver 2 input A (pin 4). Drivers 2 to 4 are NAND gates. TTL input.", vih=1.9),
    sin("2B", "2B", "Driver 2 input B (pin 5). TTL input.", vih=1.9),
    lead("2Y", "2Y", "Driver 2 output (pin 6). NOT (2A AND 2B). RS-232 level."),
    gnd("GND", "GND", "Ground (pin 7). Network and logic ground."),
    lead("3Y", "3Y", "Driver 3 output (pin 8). NOT (3A AND 3B). RS-232 level."),
    sin("3A", "3A", "Driver 3 input A (pin 9). TTL input.", vih=1.9),
    sin("3B", "3B", "Driver 3 input B (pin 10). TTL input.", vih=1.9),
    lead("4Y", "4Y", "Driver 4 output (pin 11). NOT (4A AND 4B). RS-232 level."),
    sin("4A", "4A", "Driver 4 input A (pin 12). TTL input.", vih=1.9),
    sin("4B", "4B", "Driver 4 input B (pin 13). TTL input.", vih=1.9),
    pw("VCCP", 7.5, 15, "Positive supply, 7.5 to 15 V (9 V typical), external. The Uno cannot supply it.", name="VCC+"),
]

RS232_DRV_SPECS = [
    ["Supplies", "VCC+ 7.5 to 15 V and VCC- -7.5 to -15 V (recommended, 9 V typical)"],
    ["Inputs", "TTL: high needs 1.9 V or more, low 0.8 V or less"],
    ["Output current", "10 mA typical (current-limited)"],
    ["Power-off output impedance", "300 ohm min"],
    ["Temperature", "0 to 70 C"],
    ["Package", "DIP-14 (N)"],
]

RS232_DRV_GOTCHAS = [
    "Needs a +/-7.5 to +/-15 V supply. The Uno's 5 V cannot run it, so this model has no wiring: wire the inputs from the Uno yourself.",
    "Driver 1 inverts; drivers 2 to 4 are NAND gates. Tie the unused NAND input HIGH (to 5 V) to make that driver an inverter.",
    "The outputs swing to RS-232 levels, well above 5 V. Never connect them to an Arduino pin; read a line with an RS-232 receiver (SN75189A, MC1489) or a MAX232-type level shifter.",
    "Slew rate is set by the load capacitance on each output (datasheet feature), so a long or capacitive cable changes the edge speed.",
]

BITBANG_SKETCH = """// @TITLE@
// Bit-bang one line at 9600 baud, 8N1, idle HIGH, out of driver 1.
// Wiring (outside this model): D2 -> 1A. VCC+ and VCC- rails on the chip, GND shared with the Uno.
// Driver 1 is an inverter, so a HIGH 1A (idle) gives a negative RS-232 level (mark), as UART idle requires.

const int TX_PIN = 2;
const unsigned long BIT_US = 104;  // one bit at 9600 baud (about 104 microseconds)

void sendByte(uint8_t b) {
  digitalWrite(TX_PIN, LOW);             // start bit
  delayMicroseconds(BIT_US);
  for (int i = 0; i < 8; i++) {          // data bits, least significant first
    digitalWrite(TX_PIN, (b >> i) & 1);
    delayMicroseconds(BIT_US);
  }
  digitalWrite(TX_PIN, HIGH);            // stop bit
  delayMicroseconds(BIT_US);
}

void setup() {
  pinMode(TX_PIN, OUTPUT);
  digitalWrite(TX_PIN, HIGH);            // idle
}

void loop() {
  const char *msg = "HELLO";
  for (int i = 0; msg[i] != 0; i++) {
    sendByte(msg[i]);
  }
  sendByte('\\r');
  sendByte('\\n');
  delay(1000);
}
"""


def rs232_driver(cid, label, name, text_doc, pdf, src_note):
    sketch = fill(BITBANG_SKETCH, {"@TITLE@": f"{label} quad line driver: send a text line as RS-232 level serial."})
    chip(cid, name,
         f"{label} quadruple RS-232 line driver. Turns 5 V TTL inputs into RS-232 outputs whose levels come from its +/-7.5 to +/-15 V supply.",
         RS232_DRV_SPEC, label, text_doc, "Four TTL-input drivers (one inverter, three NAND gates) feeding RS-232 output stages on the external rails.",
         RS232_DRV_SPECS, RS232_DRV_GOTCHAS, pdf, "MC1488 / SN75188", f"{label}: send a text line",
         f"{cid}_bitbang", sketch, [], ["RS-232"], src_note,
         model_extra=" Wiring is empty on purpose: the chip needs external +/-7.5 to +/-15 V rails, which an Uno cannot provide.")


rs232_driver("sn75188", "SN75188", "SN75188 quadruple RS-232 line driver",
             "SN75188 quadruple line driver (MC1488 and SN75188 share this datasheet).", "sn75188.pdf",
             "pin figure, driver functions (function table and logic diagram), recommended supplies")
rs232_driver("mc1488", "MC1488", "MC1488 quadruple RS-232 line driver",
             "MC1488 quadruple line driver (the 0 to 70 C part in the same datasheet as SN75188).", "mc1488.pdf",
             "pin figure, driver functions (function table and logic diagram), recommended supplies")


# ================================================================== SN75189A / MC1489 quad RS-232 receivers (DIP-14)
RS232_RX_SPEC = [
    lead("1A", "1A", "RS-232 input 1 (pin 1). Up to +/-30 V. Never wire it to an Arduino pin."),
    lead("1CONT", "1 CONT", "Response control for receiver 1 (pin 2). Open = default thresholds. A resistor to GND shifts the thresholds; a capacitor to GND filters noise."),
    sout("1Y", "1Y", "Receiver 1 output (pin 3). 5 V logic. HIGH when the input is negative (mark, the RS-232 idle level)."),
    lead("2A", "2A", "RS-232 input 2 (pin 4)."),
    lead("2CONT", "2 CONT", "Response control for receiver 2 (pin 5)."),
    sout("2Y", "2Y", "Receiver 2 output (pin 6). HIGH when input 2 is negative."),
    gnd("GND", "GND", "Ground (pin 7)."),
    sout("3Y", "3Y", "Receiver 3 output (pin 8). HIGH when input 3 is negative."),
    lead("3CONT", "3 CONT", "Response control for receiver 3 (pin 9)."),
    lead("3A", "3A", "RS-232 input 3 (pin 10)."),
    sout("4Y", "4Y", "Receiver 4 output (pin 11). HIGH when input 4 is negative."),
    lead("4CONT", "4 CONT", "Response control for receiver 4 (pin 12)."),
    lead("4A", "4A", "RS-232 input 4 (pin 13)."),
    pw("VCC", 4.5, 5.5, "Supply, 4.5 to 5.5 V (5 V). 100 nF from here to GND."),
]

RX_SKETCH = """// @TITLE@
// Watch receiver 1's output on D3. Its input is an RS-232 line on pin 1A (from an SN75188 or a PC port).
// Wiring: VCC -> 5V, GND -> GND, 1Y -> D3. The receiver output is inverted: a negative line reads HIGH.

const int RX_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(RX_PIN, INPUT);
}

void loop() {
  int level = digitalRead(RX_PIN);
  Serial.println(level ? "HIGH: line is negative (mark / idle)" : "LOW: line is positive (space)");
  delay(200);
}
"""


def rs232_rx(cid, label, name, text_doc, pdf):
    sketch = fill(RX_SKETCH, {"@TITLE@": f"{label} quad line receiver: report line 1 as a logic level."})
    chip(cid, name,
         f"{label} quadruple RS-232 line receiver. Reads RS-232 levels up to +/-30 V and gives a 5 V logic output for each line.",
         RS232_RX_SPEC, label, text_doc, "Four RS-232 input stages with threshold (response) control, each driving a 5 V TTL output stage.",
         [["Supply (VCC)", "4.5 to 5.5 V"],
          ["Input range", "+/-30 V"],
          ["Input resistance", "3 kohm to 7 kohm"],
          ["Output (VOH)", "2.6 V min at -0.5 mA"],
          ["Output sink", "10 mA"],
          ["Hysteresis", "built in (double thresholds)"],
          ["Temperature", "0 to 70 C"],
          ["Package", "DIP-14 (N)"]],
         ["The output is inverted: a negative line (the RS-232 mark, idle level) gives a HIGH output. The datasheet's VOH test uses a low input to get a high output.",
          "The inputs take +/-30 V. A line from a PC must go through this chip; it must never reach an Arduino pin.",
          "CONT pins set the thresholds. Leave one open for the default; a resistor to GND moves the trip point (datasheet response-control terminal)."],
         pdf, label, f"{label}: report line 1", f"{cid}_monitor", sketch,
         [V5("VCC"), G1("GND"), W("1Y", "D3")],
         ["RS-232"],
         "pin figure, logic diagram (inverting receiver), input and output ratings")


rs232_rx("sn75189a", "SN75189A", "SN75189A quadruple RS-232 line receiver", "SN75189A quadruple line receiver (same datasheet as MC1489).", "sn75189a.pdf")
rs232_rx("mc1489", "MC1489", "MC1489 quadruple RS-232 line receiver", "MC1489 quadruple line receiver (same datasheet as SN75189A).", "mc1489.pdf")


# ================================================================== SN65176B RS-485 transceiver (DIP-8)
RS485_SKETCH = """// @TITLE@
// Half-duplex RS-485: drive the bus for half a second, release it, then read R.
// Wiring: D -> D2, DE -> D3, R -> D4, RE tied to GND (receiver always on), VCC -> 5V, GND -> GND.
// A and B go to the bus pair. With one node on the bus you only read back your own signal; a second node is needed
// to see a message from another device.

const int D_PIN = 2;
const int DE_PIN = 3;
const int R_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(D_PIN, OUTPUT);
  pinMode(DE_PIN, OUTPUT);
  pinMode(R_PIN, INPUT);
  digitalWrite(DE_PIN, LOW);           // driver off: bus released
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(D_PIN, level);
    digitalWrite(DE_PIN, HIGH);        // driver on: A and B carry the level
    delay(500);
    digitalWrite(DE_PIN, LOW);         // driver off: bus released
    delay(10);
    Serial.print("sent ");
    Serial.print(level);
    Serial.print(", R reads ");
    Serial.println(digitalRead(R_PIN));
    delay(500);
  }
}
"""

sn65176b_spec = [
    sout("R", "R", "Receiver output (pin 1). Logic level from the bus. Driven from VCC."),
    sin("RE", "RE", "Receiver enable, active LOW (pin 2). Tie it low to keep the receiver on.", vih=2.0),
    sin("DE", "DE", "Driver enable, active HIGH (pin 3). High turns the bus driver on; low releases the bus.", vih=2.0),
    sin("D", "D", "Driver data input (pin 4). TTL input.", vih=2.0),
    gnd("GND", "GND", "Ground (pin 5)."),
    lead("A", "A", "Bus line A (pin 6). The non-inverting line of the differential pair."),
    lead("B", "B", "Bus line B (pin 7). The inverting line of the differential pair."),
    pw("VCC", 4.75, 5.25, "Supply, 4.75 to 5.25 V (5 V). 100 nF from here to GND."),
]

chip("sn65176b", "SN65176B RS-485 transceiver",
     "SN65176B half-duplex RS-485 transceiver in DIP-8. Same pinout as SN75176B, rated for -40 to 105 C instead of 0 to 70 C.",
     sn65176b_spec, "SN65176B", "SN65176B differential bus transceiver (RS-422 / RS-485)",
     "Half-duplex differential transceiver: one pair (A, B) in and out, one logic input and one logic output.",
     [["Supply (VCC)", "4.75 to 5.25 V"],
      ["Bus voltage range", "-7 to 12 V"],
      ["Driver output current", "60 mA (high and low)"],
      ["Input voltage (logic)", "VIH 2 V min, VIL 0.8 V max (D, DE, RE)"],
      ["Temperature", "-40 to 105 C"],
      ["Package", "DIP-8 (P)"]],
     ["Same pinout as the SN75176B already in the library. The difference that matters here is the temperature: SN65176B is -40 to 105 C, SN75176B is 0 to 70 C.",
      "DE and RE are inputs, not optional: DE high turns the driver on, DE low releases the bus; RE low turns the receiver on.",
      "Bus lines A and B see -7 to 12 V. Never wire them to Arduino pins; they go to the RS-485 cable.",
      "The datasheet gives no termination value. Long cables need termination chosen for your cable and bus standard."],
     "sn65176b.pdf", "SN65176B", "SN65176B: send and listen",
     "sn65176b_halfduplex", RS485_SKETCH,
     [V5("VCC"), G1("GND"), TIE_LO("RE"), W("DE", "D3"), W("D", "D2"), W("R", "D4")],
     ["RS-485"],
     "pin table (Pin Functions), recommended operating conditions, the SNx5176B family note")


# ================================================================== L293 quadruple half-H driver (DIP-16, no clamp diodes)
L293_SKETCH = """// @TITLE@
// One DC motor on channel 1 (1Y, 2Y): forward, pause, reverse, pause, with PWM speed on the enable.
// Wiring: EN12 -> D9 (PWM), 1A -> D7, 2A -> D8, VCC1 -> 5V, VCC2 -> motor supply (external, 4.5 to 36 V),
// GND pins -> GND, EN34 tied high and 3A, 4A tied low (channels 3 and 4 unused).
// The L293 has NO clamp diodes: put a flyback diode across the motor.

const int EN12 = 9;
const int IN1 = 7;
const int IN2 = 8;

void setup() {
  pinMode(EN12, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
}

void drive(bool forward, int speed) {
  digitalWrite(IN1, forward ? HIGH : LOW);
  digitalWrite(IN2, forward ? LOW : HIGH);
  analogWrite(EN12, speed);
}

void stopMotor() {
  analogWrite(EN12, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
}

void loop() {
  drive(true, 180);
  delay(2000);
  stopMotor();
  delay(500);
  drive(false, 180);
  delay(2000);
  stopMotor();
  delay(500);
}
"""

L293_SPEC = [
    sin("EN12", "1,2EN", "Enable for channels 1 and 2 (pin 1). High enables both; PWM here sets the speed.", vih=2.3),
    sin("A1", "1A", "Input 1 (pin 2). Non-inverting: with 1,2EN high, 1Y follows this input.", vih=2.3),
    lead("Y1", "1Y", "Output 1 (pin 3). One motor terminal. Up to 1 A continuous."),
    gnd("GND1", "GND", "Ground and heat sink (pin 4). Solder to a ground pour with several vias."),
    gnd("GND2", "GND", "Ground and heat sink (pin 5)."),
    lead("Y2", "2Y", "Output 2 (pin 6). The other motor terminal."),
    sin("A2", "2A", "Input 2 (pin 7).", vih=2.3),
    pw("VCC2", 4.5, 36, "Motor supply, 4.5 to 36 V (pin 8). External; not from the Uno.", name="VCC2"),
    sin("EN34", "3,4EN", "Enable for channels 3 and 4 (pin 9).", vih=2.3),
    sin("A3", "3A", "Input 3 (pin 10).", vih=2.3),
    lead("Y3", "3Y", "Output 3 (pin 11)."),
    gnd("GND3", "GND", "Ground and heat sink (pin 12)."),
    gnd("GND4", "GND", "Ground and heat sink (pin 13)."),
    lead("Y4", "4Y", "Output 4 (pin 14)."),
    sin("A4", "4A", "Input 4 (pin 15).", vih=2.3),
    pw("VCC1", 4.5, 7, "Logic supply, 4.5 to 7 V (pin 16). Use 5 V.", name="VCC1"),
]

chip("l293", "L293 quadruple half-H driver",
     "L293 quadruple half-H driver without clamp diodes: two DC motors or one stepper, 1 A per channel. The L293D is the same chip with diodes built in.",
     L293_SPEC, "L293", "L293 / L293D quadruple half-H driver",
     "Four half-H (push-pull) drivers in pairs; each pair is enabled by one enable pin.",
     [["Output current", "1 A continuous per channel (L293); 2 A peak, nonrepetitive 5 ms"],
      ["Motor supply (VCC2)", "4.5 to 36 V"],
      ["Logic supply (VCC1)", "4.5 to 7 V"],
      ["Input logic", "VIH 2.3 V min (VCC1 7 V or less), VIL 1.5 V max"],
      ["Clamp diodes", "none (the L293D has them)"],
      ["Temperature", "0 to 70 C"],
      ["Package", "DIP-16 (NE)"]],
     ["No clamp diodes on the L293: put an external flyback diode across each motor or coil. The L293D has these built in.",
      "The GND pins (4, 5, 12, 13) are the heat-sink path as well as ground. Connect them to a ground plane with several vias.",
      "1,2EN enables both channels of a pair at once; a PWM signal here sets motor speed."],
     "l293.pdf", "L293", "L293: forward, pause, reverse",
     "l293_motor", L293_SKETCH,
     [V5("VCC1"), G1("GND1"), G1("GND2"), W("GND3", "GND_2"), W("GND4", "GND_2"),
      W("EN12", "D9"), W("A1", "D7"), W("A2", "D8"), TIE_HI("EN34"), TIE_LO("A3"), TIE_LO("A4")],
     ["H-bridge"],
     "pin table (Pin Functions), recommended operating conditions, clamp-diode feature list")


# ================================================================== TLC5916 / TLC5917 8-channel constant-current LED sink (DIP-16)
TLC_SKETCH = """// @TITLE@
// Shift 8 bits into the driver, latch them, and alternate two patterns. Each HIGH bit turns that LED on.
// Wiring: SDI -> D11, CLK -> D13, LE -> D10, OE tied to GND (outputs enabled), VDD -> 5V, GND -> GND.
// LED anodes go to the LED supply (VLED, up to 20 V); each LED cathode goes to an OUTn pin through the LED.
// R-EXT needs a resistor to GND to set the current (see the datasheet formula); it is not in this model.

const int SDI_PIN = 11;
const int CLK_PIN = 13;
const int LE_PIN = 10;

void setup() {
  pinMode(SDI_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(LE_PIN, OUTPUT);
  digitalWrite(LE_PIN, LOW);
}

void showPattern(byte bits) {
  shiftOut(SDI_PIN, CLK_PIN, MSBFIRST, bits);
  digitalWrite(LE_PIN, HIGH);          // LE high: shift register moves to the latches
  digitalWrite(LE_PIN, LOW);           // LE low: the latches hold the data
}

void loop() {
  showPattern(0xAA);                   // alternate LEDs
  delay(500);
  showPattern(0x55);
  delay(500);
}
"""

TLC_SPEC = [
    gnd("GND", "GND", "Ground for the control logic and the current sinks (pin 1)."),
    sin("SDI", "SDI", "Serial data input (pin 2). Data shifts in on the rising edge of CLK.", vih=3.5),
    sin("CLK", "CLK", "Shift clock (pin 3). Data shifts on the rising edge.", vih=3.5),
    sin("LE", "LE", "Latch enable (pin 4). High copies the shift register into the latches; the data is held when LE goes low.", vih=3.5),
    lead("OUT0", "OUT0", "Constant-current sink, channel 0 (pin 5). LED cathode goes here; anode goes to VLED."),
    lead("OUT1", "OUT1", "Constant-current sink, channel 1 (pin 6)."),
    lead("OUT2", "OUT2", "Constant-current sink, channel 2 (pin 7)."),
    lead("OUT3", "OUT3", "Constant-current sink, channel 3 (pin 8)."),
    lead("OUT4", "OUT4", "Constant-current sink, channel 4 (pin 9)."),
    lead("OUT5", "OUT5", "Constant-current sink, channel 5 (pin 10)."),
    lead("OUT6", "OUT6", "Constant-current sink, channel 6 (pin 11)."),
    lead("OUT7", "OUT7", "Constant-current sink, channel 7 (pin 12)."),
    sin("OE", "OE", "Output enable, active LOW (pin 13). High blanks all outputs. Has an internal pull-up.", vih=3.5),
    sout("SDO", "SDO", "Serial data output (pin 14) to the next driver in a chain or to the microcontroller."),
    lead("REXT", "R-EXT", "Current-set resistor pin (pin 15). A resistor from here to GND sets the current for all outputs."),
    pw("VDD", 3, 5.5, "Supply, 3 to 5.5 V (pin 16). 100 nF from here to GND."),
]

TLC_SPECS = [
    ["Supply (VDD)", "3 to 5.5 V"],
    ["Output current", "3 to 120 mA per channel, set by one resistor on R-EXT"],
    ["LED supply (VLED)", "20 V max"],
    ["Outputs", "8 constant-current sinks"],
    ["Logic input", "VIH 0.7 x VDD min, VIL 0.3 x VDD max"],
    ["Temperature", "-40 to 125 C (ambient)"],
    ["Package", "DIP-16 (N)"],
]

chip("tlc5916", "TLC5916 8-channel LED driver",
     "TLC5916: eight constant-current LED sinks with a serial shift register and latch. Set the current with one resistor, up to 120 mA per channel.",
     TLC_SPEC, "TLC5916", "TLC5916 / TLC5917 8-channel constant-current LED sink drivers",
     "Eight constant-current outputs fed from one shift register and a latch.",
     TLC_SPECS,
     ["LE latches the shift register on the falling edge: pulse LE high after the data is shifted, as the sketch does.",
      "The current is set by one resistor on R-EXT for all eight channels. Each LED needs its anode at VLED (up to 20 V) and its cathode on an OUTn pin.",
      "The TLC5916 has no short-to-VLED detection; the TLC5917 (the sibling in the same datasheet) adds it (device comparison table)."],
     "tlc5916.pdf", "TLC5916", "TLC5916: alternate 8 LEDs",
     "tlc5916_leds", TLC_SKETCH,
     [V5("VDD"), G1("GND"), W("SDI", "D11"), W("CLK", "D13"), W("LE", "D10"), TIE_LO("OE")],
     ["Serial in, parallel out", "LED driver"],
     "pin figure and pin-function table, device comparison table, recommended operating conditions")

chip("tlc5917", "TLC5917 8-channel LED driver",
     "TLC5917: the TLC5916 with added short-to-VLED error detection. Eight constant-current LED sinks up to 120 mA each, set by one resistor.",
     TLC_SPEC, "TLC5917", "TLC5916 / TLC5917 8-channel constant-current LED sink drivers",
     "Eight constant-current outputs fed from one shift register and a latch, with error detection.",
     TLC_SPECS,
     ["Error detection (open load, overtemperature, short to GND, short to VLED) is entered through LE and OE. The sketch does not use it.",
      "LE latches the shift register on the falling edge: pulse LE high after the data is shifted, as the sketch does.",
      "The current is set by one resistor on R-EXT for all eight channels. Each LED needs its anode at VLED (up to 20 V)."],
     "tlc5917.pdf", "TLC5917", "TLC5917: alternate 8 LEDs",
     "tlc5917_leds", TLC_SKETCH,
     [V5("VDD"), G1("GND"), W("SDI", "D11"), W("CLK", "D13"), W("LE", "D10"), TIE_LO("OE")],
     ["Serial in, parallel out", "LED driver"],
     "pin figure and pin-function table (same as TLC5916), device comparison table, recommended operating conditions")


# ================================================================== TPIC6A595 / TPIC6C595 power shift registers
TPIC6A_SKETCH = """// @TITLE@
// Walk one output on at a time through all 8 drain outputs (chase).
// Wiring: SERIN -> D11, SRCK -> D13, RCK -> D10, G tied to GND (outputs enabled), SRCLR tied to 5V (no clear),
// VCC -> 5V, all PGND and LGND pins -> GND. Each DRAIN pin sinks current from a load on its own supply (up to 50 V).

const int SERIN = 11;
const int SRCK = 13;
const int RCK = 10;

void setup() {
  pinMode(SERIN, OUTPUT);
  pinMode(SRCK, OUTPUT);
  pinMode(RCK, OUTPUT);
}

void loop() {
  for (int b = 0; b < 8; b++) {
    digitalWrite(RCK, LOW);
    shiftOut(SERIN, SRCK, MSBFIRST, 1 << b);
    digitalWrite(RCK, HIGH);           // copy the shift register to the outputs
    delay(200);
  }
}
"""

TPIC6A_SPEC = [
    lead("DRAIN2", "DRAIN2", "Open-drain output 2 (pin 1). Sinks up to 350 mA continuous. The load runs from its own supply (up to 50 V) to this pin."),
    lead("DRAIN3", "DRAIN3", "Open-drain output 3 (pin 2)."),
    sin("SRCLR", "SRCLR", "Shift register clear, active LOW (pin 3). Tie HIGH when not clearing.", vih=4.25),
    sin("G", "G", "Output enable, active LOW (pin 4). Low lets the outputs work.", vih=4.25),
    gnd("PGND_1", "PGND", "Power ground (pin 5). Carries the load return current."),
    gnd("PGND_2", "PGND", "Power ground (pin 6)."),
    sin("RCK", "RCK", "Register clock (pin 7). Copies the shift register into the outputs.", vih=4.25),
    sin("SRCK", "SRCK", "Shift register clock (pin 8). Data shifts on the rising edge.", vih=4.25),
    lead("DRAIN4", "DRAIN4", "Open-drain output 4 (pin 9)."),
    lead("DRAIN5", "DRAIN5", "Open-drain output 5 (pin 10)."),
    lead("DRAIN6", "DRAIN6", "Open-drain output 6 (pin 11)."),
    lead("DRAIN7", "DRAIN7", "Open-drain output 7 (pin 12)."),
    sout("SEROUT", "SER OUT", "Serial data output (pin 13) to the next chip in a chain."),
    gnd("LGND", "LGND", "Logic ground (pin 14)."),
    gnd("PGND_3", "PGND", "Power ground (pin 15)."),
    gnd("PGND_4", "PGND", "Power ground (pin 16)."),
    pw("VCC", 4.5, 5.5, "Logic supply, 4.5 to 5.5 V (pin 17). Not the load supply."),
    sin("SERIN", "SER IN", "Serial data input (pin 18).", vih=4.25),
    lead("DRAIN0", "DRAIN0", "Open-drain output 0 (pin 19). TI's pin figure prints this as 'DRAN0'."),
    lead("DRAIN1", "DRAIN1", "Open-drain output 1 (pin 20)."),
]

TPIC6A_SPECS = [
    ["Logic supply (VCC)", "4.5 to 5.5 V"],
    ["Output voltage (VDS)", "50 V max"],
    ["Continuous current", "350 mA per output (all outputs on, 25 C)"],
    ["Pulsed current", "1.1 A per output"],
    ["Single-pulse avalanche energy", "75 mJ"],
    ["Logic input", "VIH 0.85 x VCC min, VIL 0.15 x VCC max"],
    ["Temperature (case)", "-40 to 125 C"],
    ["Package", "DIP-20 (NE)"],
]

TPIC6A_GOTCHAS = [
    "Power ground and logic ground are separate pins. Wire all four PGND pins (5, 6, 15, 16) and LGND (14) to the Uno ground.",
    "350 mA continuous per output, 50 V off-state. Put a flyback diode across inductive loads; the datasheet's 75 mJ avalanche rating is for a single pulse.",
    "SRCLR is active LOW. Tie it HIGH when you are not clearing the register.",
]

chip("tpic6a595", "TPIC6A595 power shift register",
     "TPIC6A595: 8-bit serial-in shift register with eight 350 mA, 50 V DMOS outputs, for relays, lamp strings and solenoids.",
     TPIC6A_SPEC, "TPIC6A595N", "TPIC6A595 power shift register (PDIP NE package)",
     "Eight power DMOS drain outputs behind an 8-bit shift register and output latch.",
     TPIC6A_SPECS, TPIC6A_GOTCHAS,
     "tpic6a595.pdf", "TPIC6A595", "TPIC6A595: chase across 8 outputs",
     "tpic6a595_chase", TPIC6A_SKETCH,
     [V5("VCC"), G1("LGND"), G1("PGND_1"), G1("PGND_2"), W("PGND_3", "GND_2"), W("PGND_4", "GND_2"),
      TIE_LO("G"), TIE_HI("SRCLR"), W("SERIN", "D11"), W("SRCK", "D13"), W("RCK", "D10")],
     ["Serial in, parallel out", "Power switch"],
     "pin figure and PDIP pin-function table, recommended operating conditions, ratings",
     model_extra=" The TI pin figure prints pin 19 as DRAN0 (a typo); the PDIP pin-function table names it DRAIN0, and this model uses DRAIN0.")


TPIC6C_SKETCH = """// @TITLE@
// Walk one output on at a time through all 8 drain outputs (chase).
// Wiring: SER IN -> D11, SRCK -> D13, RCK -> D10, G tied to GND (outputs enabled), CLR tied to 5V (no clear),
// VCC -> 5V, GND -> GND. Each output is limited to 100 mA continuous.

const int SERIN = 11;
const int SRCK = 13;
const int RCK = 10;

void setup() {
  pinMode(SERIN, OUTPUT);
  pinMode(SRCK, OUTPUT);
  pinMode(RCK, OUTPUT);
}

void loop() {
  for (int b = 0; b < 8; b++) {
    digitalWrite(RCK, LOW);
    shiftOut(SERIN, SRCK, MSBFIRST, 1 << b);
    digitalWrite(RCK, HIGH);           // copy the shift register to the outputs
    delay(200);
  }
}
"""

TPIC6C_SPEC = [
    pw("VCC", 4.5, 5.5, "Logic supply, 4.5 to 5.5 V (pin 1)."),
    sin("SERIN", "SER IN", "Serial data input (pin 2).", vih=4.25),
    lead("DRAIN0", "DRAIN0", "Open-drain output 0 (pin 3). 100 mA continuous; load from its own supply (max 33 V)."),
    lead("DRAIN1", "DRAIN1", "Open-drain output 1 (pin 4)."),
    lead("DRAIN2", "DRAIN2", "Open-drain output 2 (pin 5)."),
    lead("DRAIN3", "DRAIN3", "Open-drain output 3 (pin 6)."),
    sin("CLR", "CLR", "Shift register clear, active LOW (pin 7). Tie HIGH when not clearing.", vih=4.25),
    sin("G", "G", "Output enable, active LOW (pin 8). Low lets the outputs work.", vih=4.25),
    sout("SEROUT", "SER OUT", "Serial data output (pin 9) to the next chip in a chain."),
    sin("RCK", "RCK", "Register clock (pin 10). Copies the shift register into the outputs.", vih=4.25),
    lead("DRAIN4", "DRAIN4", "Open-drain output 4 (pin 11)."),
    lead("DRAIN5", "DRAIN5", "Open-drain output 5 (pin 12)."),
    lead("DRAIN6", "DRAIN6", "Open-drain output 6 (pin 13)."),
    lead("DRAIN7", "DRAIN7", "Open-drain output 7 (pin 14)."),
    sin("SRCK", "SRCK", "Shift register clock (pin 15). Data shifts on the rising edge.", vih=4.25),
    gnd("GND", "GND", "Power ground (pin 16)."),
]

TPIC6C_SPECS = [
    ["Logic supply (VCC)", "4.5 to 5.5 V"],
    ["Output voltage (VDS)", "33 V max"],
    ["Continuous current", "100 mA per output (all outputs on, 25 C)"],
    ["Peak current (current limit)", "250 mA per output"],
    ["Single-pulse avalanche energy", "30 mJ"],
    ["Logic input", "VIH 0.85 x VCC min, VIL 0.15 x VCC max"],
    ["Temperature (case)", "-40 to 125 C"],
    ["Package", "DIP-16 (N)"],
]

chip("tpic6c595", "TPIC6C595 power shift register",
     "TPIC6C595: 8-bit serial-in shift register with eight 100 mA, 33 V DMOS outputs. Lower-voltage, lower-current sibling of the TPIC6A595.",
     TPIC6C_SPEC, "TPIC6C595", "TPIC6C595 power shift register (D, PW, or N package)",
     "Eight power DMOS drain outputs behind an 8-bit shift register and output latch.",
     TPIC6C_SPECS,
     ["Each output is rated 100 mA continuous. The 250 mA figure is a peak with current limiting, not a continuous rating.",
      "The breakdown rating is 33 V, not the TPIC6A595's 50 V. Do not use this part for a 50 V load.",
      "CLR is active LOW. Tie it HIGH when you are not clearing the register."],
     "tpic6c595.pdf", "TPIC6C595", "TPIC6C595: chase across 8 outputs",
     "tpic6c595_chase", TPIC6C_SKETCH,
     [V5("VCC"), G1("GND"), W("SERIN", "D11"), W("SRCK", "D13"), W("RCK", "D10"), TIE_HI("CLR"), TIE_LO("G")],
     ["Serial in, parallel out", "Power switch"],
     "pin figure (D, PW or N package), pin-function table, recommended operating conditions, ratings")


# ================================================================== SN75160B GPIB transceiver (DIP-20)
GPIB_SKETCH = """// @TITLE@
// Drive the terminal side of bus line B1 by toggling D2 (wired to D1). TE high = talk: D pins drive the B pins.
// Wiring: TE -> 5V (talk), PE -> GND (passive pull-up mode), D1 -> D2, VCC -> 5V, GND -> GND.
// The B pins are the IEEE-488 bus. Without a bus and its termination, B1 only shows the level you drive.

const int TERM_D1 = 2;

void setup() {
  pinMode(TERM_D1, OUTPUT);
  digitalWrite(TERM_D1, LOW);
}

void loop() {
  digitalWrite(TERM_D1, HIGH);       // B1 follows D1 while TE is high
  delay(1000);
  digitalWrite(TERM_D1, LOW);
  delay(1000);
}
"""

GPIB_SPEC = [
    sin("TE", "TE", "Talk enable (pin 1). High: the D pins drive the B pins (talk). Low: the B pins feed the D pins (listen).", vih=2.0),
    lead("B1", "B1", "GPIB bus line 1 (pin 2). Bus side: do not connect to an Arduino pin."),
    lead("B2", "B2", "GPIB bus line 2 (pin 3)."),
    lead("B3", "B3", "GPIB bus line 3 (pin 4)."),
    lead("B4", "B4", "GPIB bus line 4 (pin 5)."),
    lead("B5", "B5", "GPIB bus line 5 (pin 6)."),
    lead("B6", "B6", "GPIB bus line 6 (pin 7)."),
    lead("B7", "B7", "GPIB bus line 7 (pin 8)."),
    lead("B8", "B8", "GPIB bus line 8 (pin 9)."),
    gnd("GND", "GND", "Ground (pin 10)."),
    sin("PE", "PE", "Pull-up enable (pin 11). Low: bus lines use passive pull-ups. High: bus lines are 3-state. Tie it, do not float it.", vih=2.0),
    io("D8", "D8", "Terminal I/O 8 (pin 12). A driver input when TE is high; a receiver output when TE is low.", vih=2.0),
    io("D7", "D7", "Terminal I/O 7 (pin 13).", vih=2.0),
    io("D6", "D6", "Terminal I/O 6 (pin 14).", vih=2.0),
    io("D5", "D5", "Terminal I/O 5 (pin 15).", vih=2.0),
    io("D4", "D4", "Terminal I/O 4 (pin 16).", vih=2.0),
    io("D3", "D3", "Terminal I/O 3 (pin 17).", vih=2.0),
    io("D2", "D2", "Terminal I/O 2 (pin 18).", vih=2.0),
    io("D1", "D1", "Terminal I/O 1 (pin 19). Wired to the Uno in the example.", vih=2.0),
    pw("VCC", 4.75, 5.25, "Supply, 4.75 to 5.25 V (pin 20). 100 nF from here to GND."),
]

chip("sn75160b", "SN75160B GPIB bus transceiver",
     "SN75160B: octal GPIB (IEEE-488) bus transceiver. Eight bidirectional bus lines with 48 mA bus sink, for the 16-wire GPIB interface.",
     GPIB_SPEC, "SN75160B", "SN75160B octal general-purpose interface bus transceiver",
     "Eight bidirectional bus transceivers: terminal side (D) and GPIB side (B), with talk and pull-up enables.",
     [["Supply (VCC)", "4.75 to 5.25 V"],
      ["Bus-side sink (IOL, bus ports)", "48 mA"],
      ["Terminal-side sink (IOL)", "16 mA"],
      ["Logic input", "VIH 2 V min, VIL 0.8 V max"],
      ["Propagation delay", "22 ns max"],
      ["Temperature", "0 to 70 C"],
      ["Package", "DIP-20 (N)"]],
     ["TE is the direction control: high makes the D pins drive the bus, low makes the bus feed the D pins (datasheet function tables).",
      "PE low gives the bus lines passive pull-ups; PE high makes them 3-state. Tie PE; a floating PE is not defined.",
      "The B pins are the IEEE-488 bus. One chip on a breadboard is not a bus: the other devices and the termination belong to the bus, not to this part."],
     "sn75160b.pdf", "SN75160B", "SN75160B: toggle bus line B1",
     "sn75160b_toggle", GPIB_SKETCH,
     [V5("VCC"), G1("GND"), TIE_HI("TE"), TIE_LO("PE"), W("D1", "D2")],
     ["GPIB (IEEE-488)"],
     "pin figure (DW or N package), function tables, recommended operating conditions")
