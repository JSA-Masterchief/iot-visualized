"""Batch: more DIP chips (logic, comparators, op-amps, drivers, interfaces). Pinouts checked against TI / Microchip datasheets."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
DIPF = {8: "DIP-8_W7.62mm", 14: "DIP-14_W7.62mm", 16: "DIP-16_W7.62mm", 20: "DIP-20_W7.62mm", 24: "DIP-24_W15.24mm"}
G = lambda pid="GND", name="GND", tags=(): pin(pid, name, "gnd", "Ground.", list(tags))


def chip(cid, name, summary, pins, label, sub, inside, specs, gotchas, sources, code_title, sketch_name, sketch,
         wide=False, wiring=None, interfaces=(), libs=(), fqbn="arduino:avr:uno"):
    n = len(pins)
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30] if n <= 16 else [20, 40, 40],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=f"Package outline and pin spacing follow KiCad's {DIPF[n]} footprint; pin names follow the datasheet. Marking text is illustrative.",
                sources=sources + [kicad(f"Package_DIP.pretty/{DIPF[n]}.kicad_mod", "package outline, pin spacing")],
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub, wide), data, sketch_name, sketch)


def gate_pins(kind_in, kind_out, layout, vcc=(2.0, 6.0), what="input"):
    """layout: list of (pin id, role) in pin order; role 'i','o','gnd','vcc'."""
    out = []
    for k, (pid, role) in enumerate(layout, start=1):
        if role == "gnd":
            out.append(G("GND", "GND", [f"pin {k}"]))
        elif role == "vcc":
            out.append(pin("VCC", "VCC", "power", f"Supply, {vcc[0]:g} to {vcc[1]:g} V.", [f"pin {k}"], accepts=list(vcc)))
        elif role == "i":
            out.append(pin(pid, pid, kind_in, f"Gate {pid[0]} {what}. Never leave unused inputs floating; tie them to GND or VCC.", [f"pin {k}"]))
        else:
            out.append(pin(pid, pid, kind_out, f"Gate {pid[0]} output.", [f"pin {k}"], drives_v="vcc"))
    return out


QUAD2 = [("1A", "i"), ("1B", "i"), ("1Y", "o"), ("2A", "i"), ("2B", "i"), ("2Y", "o"), ("GND", "gnd"),
         ("3Y", "o"), ("3A", "i"), ("3B", "i"), ("4Y", "o"), ("4A", "i"), ("4B", "i"), ("VCC", "vcc")]
GATE_SKETCH = """
// Check a logic gate's truth table: drive its inputs from pins 2 and 3, read its output on pin 4.
// Wiring: 1A -> D2, 1B -> D3, 1Y -> D4, VCC -> 5V, GND -> GND (tie all unused inputs to GND)

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
  for (int a = 0; a < 2; a++)
    for (int b = 0; b < 2; b++) {
      digitalWrite(2, a); digitalWrite(3, b); delay(5);
      Serial.print(a); Serial.print(' '); Serial.print(b);
      Serial.print(" -> "); Serial.println(digitalRead(4));
    }
}

void loop() {}
"""
GATE_WIRING = [dict(pin="1A", to=f"{UNO}:D2"), dict(pin="1B", to=f"{UNO}:D3"), dict(pin="1Y", to=f"{UNO}:D4"),
               dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")]

chip("74hc00", "74HC00 quad NAND gate", "Four 2-input NAND gates. NAND is universal: every other logic function can be built from it.",
     gate_pins("sig_in", "sig_out", QUAD2), "74HC00", "TI", "Four CMOS NAND gates: the output is low only when both inputs are high.",
     [["Supply", "2 to 6 V"], ["Gates", "4 x 2-input NAND"], ["Package", "DIP-14"]],
     ["Unused inputs must be tied to GND or VCC; floating CMOS inputs oscillate and draw current.",
      "Pin 14 is VCC and pin 7 is GND, the standard for 14-pin logic."],
     [S("TI SN74HC00 datasheet (PDF)", TI + "sn74hc00.pdf", "pinout, supply range")], "Print the truth table", "truth_nand", GATE_SKETCH,
     wiring=GATE_WIRING, interfaces=["Logic"])
chip("74hc08", "74HC08 quad AND gate", "Four 2-input AND gates: the output is high only when both inputs are high.",
     gate_pins("sig_in", "sig_out", QUAD2), "74HC08", "TI", "Four CMOS AND gates.",
     [["Supply", "2 to 6 V"], ["Gates", "4 x 2-input AND"], ["Package", "DIP-14"]],
     ["Same pinout as the 74HC00, so they are easy to swap by mistake. Read the marking.",
      "Tie unused inputs to GND or VCC."],
     [S("TI SN74HC08 datasheet (PDF)", TI + "sn74hc08.pdf", "pinout, supply range")], "Print the truth table", "truth_and", GATE_SKETCH,
     wiring=GATE_WIRING, interfaces=["Logic"])
HEX = [("1A", "i"), ("1Y", "o"), ("2A", "i"), ("2Y", "o"), ("3A", "i"), ("3Y", "o"), ("GND", "gnd"),
       ("4Y", "o"), ("4A", "i"), ("5Y", "o"), ("5A", "i"), ("6Y", "o"), ("6A", "i"), ("VCC", "vcc")]
chip("74hc14", "74HC14 Schmitt-trigger inverter", "Six inverters with hysteresis: they turn slow, noisy edges (from a button, an RC circuit or a long wire) into clean digital ones.",
     gate_pins("sig_in", "sig_out", HEX, what="input (Schmitt trigger)"), "74HC14", "TI", "Six CMOS inverters whose switching threshold depends on direction: hysteresis.",
     [["Supply", "2 to 6 V"], ["Hysteresis", "about 0.9 V typical at 4.5 V"], ["Gates", "6 inverters"], ["Package", "DIP-14"]],
     ["It inverts: a pressed (low) button gives a high output.",
      "A button + 10 kOhm + 100 nF + this chip is the classic hardware debounce.",
      "Tie unused inputs to GND."],
     [S("TI SN74HC14 datasheet (PDF)", TI + "sn74hc14.pdf", "pinout, supply range, hysteresis")], "Hardware debounce", "debounced", """
// A button debounced in hardware: button -> RC filter -> 74HC14 -> D2. No software debounce needed.
// Wiring: 5V -> 10 kOhm -> node -> button -> GND; node -> 100 nF -> GND; node -> 1A; 1Y -> D2

volatile unsigned long presses = 0;
void onPress() { presses++; }

void setup() {
  pinMode(2, INPUT);
  attachInterrupt(digitalPinToInterrupt(2), onPress, RISING);   // the inverter makes a press a rising edge
  Serial.begin(9600);
}

void loop() {
  static unsigned long last = 0;
  if (presses != last) { last = presses; Serial.println(presses); }
}
""", wiring=[dict(pin="1Y", to=f"{UNO}:D2"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")], interfaces=["Logic"])

Y = lambda k, n: pin(f"Y{k}", f"Y{k}", "sig_out", f"Output {k}, active low: goes low when the inputs select {k}.", [f"pin {n}"], drives_v="vcc")
chip("74hc138", "74HC138 3-to-8 decoder", "Three address pins choose which one of eight outputs goes low: for selecting chips, LEDs or memory banks.",
     [pin("A", "A", "sig_in", "Select bit 0 (value 1).", ["pin 1"]), pin("B", "B", "sig_in", "Select bit 1 (value 2).", ["pin 2"]),
      pin("C", "C", "sig_in", "Select bit 2 (value 4).", ["pin 3"]),
      pin("G2A", "G2A", "sig_in", "Enable, active low. Tie to GND.", ["pin 4"]), pin("G2B", "G2B", "sig_in", "Enable, active low. Tie to GND.", ["pin 5"]),
      pin("G1", "G1", "sig_in", "Enable, active high. Tie to VCC.", ["pin 6"]),
      Y(7, 7), G("GND", "GND", ["pin 8"]), Y(6, 9), Y(5, 10), Y(4, 11), Y(3, 12), Y(2, 13), Y(1, 14), Y(0, 15),
      pin("VCC", "VCC", "power", "Supply, 2 to 6 V.", ["pin 16"], accepts=[2.0, 6.0])],
     "74HC138", "TI", "A 3-to-8 line decoder with three enable inputs.",
     [["Supply", "2 to 6 V"], ["Outputs", "8, active low"], ["Package", "DIP-16"]],
     ["Outputs are active low: the selected one goes low, the others stay high.",
      "Unless G1 is high and G2A, G2B are low, every output stays high.",
      "Y7 is pin 7, but Y0 is pin 15: they run backwards up the right side."],
     [S("TI SN74HC138 datasheet (PDF)", TI + "sn74hc138.pdf", "pinout, supply range, enables")], "Walk through the outputs", "decode", """
// Select each of the 74HC138's eight outputs in turn.
// Wiring: A -> D2, B -> D3, C -> D4, G1 -> 5V, G2A and G2B -> GND, VCC -> 5V, GND -> GND
//         each Y output -> 1 kOhm -> LED -> 5V (the selected one lights, since outputs are active low)

void setup() {
  for (int p = 2; p <= 4; p++) pinMode(p, OUTPUT);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    for (int b = 0; b < 3; b++) digitalWrite(2 + b, bitRead(n, b));
    delay(250);
  }
}
""", wiring=[dict(pin="A", to=f"{UNO}:D2"), dict(pin="B", to=f"{UNO}:D3"), dict(pin="C", to=f"{UNO}:D4"),
             dict(pin="G1", to=f"{UNO}:5V", tie=True), dict(pin="G2A", to=f"{UNO}:GND_1", tie=True), dict(pin="G2B", to=f"{UNO}:GND_1", tie=True),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")], interfaces=["Logic"])

I_ = lambda k, n: pin(f"I{k}", f"I{k}", "lead", f"Channel {k}: connected to COMMON when S0-S3 select {k}.", [f"pin {n}"])
chip("cd74hc4067", "CD74HC4067 16-channel multiplexer", "A sixteen-way analog switch: four select pins connect one of sixteen channels to a single analog input.",
     [pin("COM", "COMMON", "lead", "The common terminal: connect it to your analog input.", ["pin 1"]),
      I_(7, 2), I_(6, 3), I_(5, 4), I_(4, 5), I_(3, 6), I_(2, 7), I_(1, 8), I_(0, 9),
      pin("S0", "S0", "sig_in", "Select bit 0.", ["pin 10"]), pin("S1", "S1", "sig_in", "Select bit 1.", ["pin 11"]),
      G("GND", "GND", ["pin 12"]),
      pin("S3", "S3", "sig_in", "Select bit 3.", ["pin 13"]), pin("S2", "S2", "sig_in", "Select bit 2.", ["pin 14"]),
      pin("E", "E", "sig_in", "Enable, active low. Tie to GND.", ["pin 15"]),
      I_(15, 16), I_(14, 17), I_(13, 18), I_(12, 19), I_(11, 20), I_(10, 21), I_(9, 22), I_(8, 23),
      pin("VCC", "VCC", "power", "Supply, 2 to 6 V (HC series).", ["pin 24"], accepts=[2.0, 6.0])],
     "CD74HC4067", "TI", "Sixteen CMOS analog switches with a 4-to-16 decoder.",
     [["On resistance", "70 Ohm typical at 4.5 V"], ["Channels", "16 to 1, both directions"], ["Package", "DIP-24 (wide)"]],
     ["Signals must stay between GND and VCC.",
      "S2 and S3 are swapped on the pins (S3 is pin 13, S2 is pin 14).",
      "Give the switch a few microseconds to settle after changing channels."],
     [S("TI CD74HC4067 datasheet (PDF)", TI + "cd74hc4067.pdf", "pinout, on resistance")], "Read 16 inputs", "mux16", """
// CD74HC4067: read sixteen analog inputs through A0.
// Wiring: S0..S3 -> D2..D5, COMMON -> A0, E and GND -> GND, VCC -> 5V

void setup() {
  for (int p = 2; p <= 5; p++) pinMode(p, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 16; ch++) {
    for (int b = 0; b < 4; b++) digitalWrite(2 + b, bitRead(ch, b));
    delayMicroseconds(20);
    Serial.print(analogRead(A0));
    Serial.print(ch < 15 ? ' ' : '\\n');
  }
  delay(300);
}
""", wide=True, wiring=[dict(pin="S0", to=f"{UNO}:D2"), dict(pin="S1", to=f"{UNO}:D3"), dict(pin="S2", to=f"{UNO}:D4"), dict(pin="S3", to=f"{UNO}:D5"),
                        dict(pin="COM", to=f"{UNO}:A0"), dict(pin="E", to=f"{UNO}:GND_1", tie=True), dict(pin="GND", to=f"{UNO}:GND_2"), dict(pin="VCC", to=f"{UNO}:5V")],
     interfaces=["Analog switch"])

P8 = lambda k, n: pin(f"P{k}", f"P{k}", "io", f"Quasi-bidirectional port {k}: write 1 to use it as an input (weak pull-up), or 0 to pull it low (sinks up to about 25 mA).", [f"pin {n}"], drives_v="vcc")
chip("pcf8574", "PCF8574 I/O expander", "Eight extra I/O pins over I2C. It is the chip on the 'I2C backpack' that lets a 16x2 LCD run on two wires.",
     [pin("A0", "A0", "sig_in", "Address bit 0. With A0-A2 low the PCF8574 answers at 0x20.", ["pin 1"]),
      pin("A1", "A1", "sig_in", "Address bit 1.", ["pin 2"]), pin("A2", "A2", "sig_in", "Address bit 2.", ["pin 3"]),
      P8(0, 4), P8(1, 5), P8(2, 6), P8(3, 7), G("GND", "GND", ["pin 8"]), P8(4, 9), P8(5, 10), P8(6, 11), P8(7, 12),
      pin("INT", "INT", "sig_out", "Interrupt, open drain, active low: an input changed.", ["pin 13"], drives_v=0),
      pin("SCL", "SCL", "sig_in", "I2C clock (up to 100 kHz). Connect to VCC through a pull-up: 4.7 kOhm is a typical choice (the datasheet gives a formula, not a value). The example wiring adds it.", ["pin 14"]),
      pin("SDA", "SDA", "io", "I2C data. Connect to VCC through a pull-up: 4.7 kOhm is a typical choice (the datasheet gives a formula, not a value). The example wiring adds it.", ["pin 15"], drives_v=0),
      pin("VCC", "VCC", "power", "Supply, 2.5 to 6 V.", ["pin 16"], accepts=[2.5, 6.0])],
     "PCF8574N", "TI", "An I2C interface driving eight quasi-bidirectional port pins.",
     [["Supply", "2.5 to 6 V"], ["I/O", "8, quasi-bidirectional"], ["I2C", "100 kHz"], ["Package", "DIP-16"]],
     ["Its outputs can sink current well but only source a tiny amount. Wire LEDs from VCC to the pin (on when the pin is 0).",
      "To read a pin as input, first write 1 to it.",
      "The PCF8574A version uses addresses 0x38-0x3F instead of 0x20-0x27."],
     [S("TI PCF8574 datasheet (PDF)", TI + "pcf8574.pdf", "pinout (N package), supply range, I2C speed, port behaviour")], "Blink port pins over I2C", "pcf_blink", """
// PCF8574 without a library: walk a low bit across the port (LEDs wired from 5V through 1 kOhm to each pin).
// Wiring: SDA -> A4, SCL -> A5, A0-A2 -> GND, VCC -> 5V, GND -> GND

#include <Wire.h>

const byte ADDR = 0x20;

void setup() {
  Wire.begin();
}

void loop() {
  for (int b = 0; b < 8; b++) {
    Wire.beginTransmission(ADDR);
    Wire.write(~(1 << b));          // a 0 turns that LED on
    Wire.endTransmission();
    delay(150);
  }
}
""", wiring=[dict(pin="SDA", to=f"{UNO}:A4"), dict(pin="SCL", to=f"{UNO}:A5"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
             dict(pin="A0", to=f"{UNO}:GND_2", tie=True), dict(pin="A1", to=f"{UNO}:GND_2", tie=True), dict(pin="A2", to=f"{UNO}:GND_2", tie=True),
             dict(pin="SDA", to=f"{UNO}:5V", via="4.7 kOhm"), dict(pin="SCL", to=f"{UNO}:5V", via="4.7 kOhm")],
     interfaces=["I2C", "GPIO"])

chip("sn75176b", "SN75176B RS-485 transceiver", "Sends serial data over long twisted-pair cables (hundreds of metres) as a difference between two wires, which shrugs off noise.",
     [pin("R", "R", "sig_out", "Receiver output: the data seen on the A/B line, as logic.", ["pin 1"], drives_v="vcc"),
      pin("RE", "RE", "sig_in", "Receiver enable, active low.", ["pin 2"]),
      pin("DE", "DE", "sig_in", "Driver enable, active high. High = this node talks; low = it listens.", ["pin 3"]),
      pin("D", "D", "sig_in", "Driver input: the logic data to send.", ["pin 4"]),
      G("GND", "GND", ["pin 5"]),
      pin("A", "A", "lead", "Non-inverting bus line. All A pins on the bus connect together.", ["pin 6"]),
      pin("B", "B", "lead", "Inverting bus line. All B pins connect together.", ["pin 7"]),
      pin("VCC", "VCC", "power", "Supply, 5 V.", ["pin 8"], accepts=[4.75, 5.25])],
     "SN75176B", "TI", "A differential line driver and receiver sharing the A/B pins.",
     [["Supply", "5 V"], ["Bus", "RS-485 / RS-422, half duplex"], ["Nodes", "up to 32 on one bus"], ["Package", "DIP-8"]],
     ["Only one node may drive the bus at a time (half duplex). Control DE/RE from your code.",
      "Terminate both ends of the cable with a resistor matching its impedance (often 120 Ohm).",
      "A and B naming is not consistent between manufacturers; if nothing works, swap them."],
     [S("TI SN75176B datasheet (PDF)", TI + "sn75176b.pdf", "pinout, supply, half duplex, 32 transceivers")], "Send and receive", "rs485", """
// RS-485 half duplex with an SN75176B on the hardware serial port.
// Wiring: D -> TX (D1), R -> RX (D0), DE and RE tied together -> D2, VCC -> 5V, GND -> GND, A/B -> the bus
// (Disconnect D0/D1 while uploading.)

const int DIR = 2;                 // high = transmit, low = receive

void setup() {
  pinMode(DIR, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(DIR, HIGH);
  Serial.println("hello bus");
  Serial.flush();                  // wait until the last byte has left
  digitalWrite(DIR, LOW);
  delay(1000);
}
""", interfaces=["RS-485"])

DR = lambda k, n: pin(f"DRAIN{k}", f"DRAIN{k}", "lead", f"Open-drain output {k}: sinks current to ground when on. The load goes between your supply (up to 50 V) and this pin.", [f"pin {n}"])
chip("tpic6b595", "TPIC6B595 power shift register", "A 74HC595 with muscle: eight outputs that each switch loads up to 50 V, for big LED displays, relays and solenoids.",
     [pin("NC1", "NC", "nc", "Not connected.", ["pin 1"]), pin("VCC", "VCC", "power", "Logic supply, 5 V.", ["pin 2"], accepts=[4.5, 5.5]),
      pin("SERIN", "SER IN", "sig_in", "Serial data in.", ["pin 3"]),
      DR(0, 4), DR(1, 5), DR(2, 6), DR(3, 7),
      pin("SRCLR", "SRCLR", "sig_in", "Shift register clear, active low. Tie to VCC.", ["pin 8"]),
      pin("G", "G", "sig_in", "Output enable, active low. Tie to GND (or PWM it to dim).", ["pin 9"]),
      G("GND10", "GND", ["pin 10"]), G("GND11", "GND", ["pin 11"]),
      pin("RCK", "RCK", "sig_in", "Register (latch) clock: copies the shifted bits to the outputs.", ["pin 12"]),
      pin("SRCK", "SRCK", "sig_in", "Shift register clock.", ["pin 13"]),
      DR(4, 14), DR(5, 15), DR(6, 16), DR(7, 17),
      pin("SEROUT", "SER OUT", "sig_out", "Serial out, to chain the next chip.", ["pin 18"], drives_v="vcc"),
      G("GND19", "GND", ["pin 19"]), pin("NC20", "NC", "nc", "Not connected.", ["pin 20"])],
     "TPIC6B595N", "TI", "A shift register and latch driving eight power DMOS transistors with open drains.",
     [["Drain voltage", "50 V max"], ["Current", "150 mA continuous per output, 500 mA pulsed"], ["Logic", "5 V"], ["Package", "DIP-20"]],
     ["The outputs only sink current: the load goes from your supply to the DRAIN pin.",
      "All three GND pins must be connected.",
      "Code written for the 74HC595 works unchanged; the pins are just in different places."],
     [S("TI TPIC6B595 datasheet (PDF)", TI + "tpic6b595.pdf", "pinout (package drawing), drain voltage, output current")], "Chase across 8 outputs", "power_chase", """
// TPIC6B595: walk one output on at a time (each drives an LED string or relay from up to 50 V).
// Wiring: SER IN -> D11, SRCK -> D12, RCK -> D8, G -> GND, SRCLR -> 5V, VCC -> 5V, all GND -> GND

const int DATA = 11, CLOCK = 12, LATCH = 8;

void setup() {
  pinMode(DATA, OUTPUT); pinMode(CLOCK, OUTPUT); pinMode(LATCH, OUTPUT);
}

void loop() {
  for (int b = 0; b < 8; b++) {
    digitalWrite(LATCH, LOW);
    shiftOut(DATA, CLOCK, MSBFIRST, 1 << b);
    digitalWrite(LATCH, HIGH);
    delay(200);
  }
}
""", wiring=[dict(pin="SERIN", to=f"{UNO}:D11"), dict(pin="SRCK", to=f"{UNO}:D12"), dict(pin="RCK", to=f"{UNO}:D8"),
             dict(pin="G", to=f"{UNO}:GND_1", tie=True), dict(pin="SRCLR", to=f"{UNO}:5V", tie=True), dict(pin="VCC", to=f"{UNO}:5V"),
             dict(pin="GND10", to=f"{UNO}:GND_2")], interfaces=["Serial in, power out"])

chip("sn754410", "SN754410 quad half-H driver", "A tougher L293D: drives two DC motors (or one stepper) at up to 1 A per channel, with the same pinout.",
     [pin("EN12", "1,2EN", "sig_in", "Enable for channels 1 and 2; PWM it for speed.", ["pin 1"]), pin("A1", "1A", "sig_in", "Input 1.", ["pin 2"]),
      pin("Y1", "1Y", "lead", "Output 1.", ["pin 3"]), G("GND1", "GND", ["pin 4"]), G("GND2", "GND", ["pin 5"]),
      pin("Y2", "2Y", "lead", "Output 2.", ["pin 6"]), pin("A2", "2A", "sig_in", "Input 2.", ["pin 7"]),
      pin("VCC2", "VCC2", "power", "Motor supply, 4.5 to 36 V.", ["pin 8"], accepts=[4.5, 36.0]),
      pin("EN34", "3,4EN", "sig_in", "Enable for channels 3 and 4.", ["pin 9"]), pin("A3", "3A", "sig_in", "Input 3.", ["pin 10"]),
      pin("Y3", "3Y", "lead", "Output 3.", ["pin 11"]), G("GND3", "GND", ["pin 12"]), G("GND4", "GND", ["pin 13"]),
      pin("Y4", "4Y", "lead", "Output 4.", ["pin 14"]), pin("A4", "4A", "sig_in", "Input 4.", ["pin 15"]),
      pin("VCC1", "VCC1", "power", "5 V logic supply.", ["pin 16"], accepts=[4.5, 5.5])],
     "SN754410NE", "TI", "Four half-H drivers, an improved functional replacement for the L293.",
     [["Current", "1 A per channel"], ["Motor supply", "4.5 to 36 V"], ["Package", "DIP-16"]],
     ["Unlike the L293D it has no built-in flyback diodes; add external ones for motors.",
      "The middle GND pins are its heat sink; solder them to a copper area.",
      "Share ground between the motor supply and the logic."],
     [S("TI SN754410 datasheet (PDF)", TI + "sn754410.pdf", "current, supply range, L293 replacement")], "Drive a motor both ways", "motor_754410", """
// One DC motor on an SN754410 (same wiring as the L293D).
// Wiring: 1,2EN -> D9, 1A -> D7, 2A -> D8, VCC1 -> 5V, VCC2 -> motor supply, GNDs -> GND, motor across 1Y/2Y

void setup() {
  pinMode(9, OUTPUT); pinMode(7, OUTPUT); pinMode(8, OUTPUT);
}

void loop() {
  digitalWrite(7, HIGH); digitalWrite(8, LOW); analogWrite(9, 200); delay(2000);
  analogWrite(9, 0); delay(500);
  digitalWrite(7, LOW); digitalWrite(8, HIGH); analogWrite(9, 200); delay(2000);
  analogWrite(9, 0); delay(500);
}
""", wiring=[dict(pin="EN12", to=f"{UNO}:D9"), dict(pin="A1", to=f"{UNO}:D7"), dict(pin="A2", to=f"{UNO}:D8"),
             dict(pin="VCC1", to=f"{UNO}:5V"), dict(pin="GND1", to=f"{UNO}:GND_1")], interfaces=["H-bridge"])

OE = lambda k, n: pin(f"OE{k}", f"{k}OE", "sig_in", f"Output enable {k}, active low. Tie to GND to keep buffer {k} on.", [f"pin {n}"])
BA = lambda k, n: pin(f"A{k}", f"{k}A", "sig_in", f"Input {k}. Any voltage above 2 V counts as high, so 3.3 V logic is enough.", [f"pin {n}"], min_high_v=2.0)
BY = lambda k, n: pin(f"Y{k}", f"{k}Y", "sig_out", f"Output {k}: a full 5 V swing.", [f"pin {n}"], drives_v="vcc")
chip("74ahct125", "74AHCT125 level shifter", "Four buffers whose inputs accept 3.3 V logic but whose outputs swing a full 5 V: the standard fix for driving WS2812B LEDs from an ESP32 or Pico.",
     [OE(1, 1), BA(1, 2), BY(1, 3), OE(2, 4), BA(2, 5), BY(2, 6), G("GND", "GND", ["pin 7"]),
      BY(3, 8), BA(3, 9), OE(3, 10), BY(4, 11), BA(4, 12), OE(4, 13),
      pin("VCC", "VCC", "power", "Supply, 4.5 to 5.5 V.", ["pin 14"], accepts=[4.5, 5.5])],
     "74AHCT125", "TI", "Four tri-state buffers with TTL-level (2 V) input thresholds.",
     [["Supply", "4.5 to 5.5 V"], ["Input high", "2 V minimum"], ["Output current", "8 mA"], ["Package", "DIP-14"]],
     ["It only shifts up (3.3 V to 5 V), one way. For I2C use a bidirectional MOSFET shifter.",
      "Pull the unused OE pins high (or tie their inputs low) so idle buffers do not oscillate."],
     [S("TI SN74AHCT125 datasheet (PDF)", TI + "sn74ahct125.pdf", "pinout, supply range, 2 V input threshold, output current")], "Shift a 3.3 V signal to 5 V", "shift_up", """
// Use a 74AHCT125 to turn a 3.3 V board's data signal into 5 V (for example for WS2812B LEDs).
// Here an Uno just toggles the input so you can see the output follow.
// Wiring: 1A <- D6, 1OE -> GND, VCC -> 5V, GND -> GND; 1Y -> LED strip DIN

void setup() {
  pinMode(6, OUTPUT);
}

void loop() {
  digitalWrite(6, HIGH); delay(500);
  digitalWrite(6, LOW);  delay(500);
}
""", wiring=[dict(pin="A1", to=f"{UNO}:D6"), dict(pin="OE1", to=f"{UNO}:GND_1", tie=True), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")],
     interfaces=["Level shifting"])

chip("mcp4921", "MCP4921 12-bit DAC", "Turns a number into a voltage: 4,096 steps between 0 V and the reference, over SPI. For audio, test signals and setting analog levels.",
     [pin("VDD", "VDD", "power", "Supply, 2.7 to 5.5 V.", ["pin 1"], accepts=[2.7, 5.5]),
      pin("CS", "CS", "sig_in", "Chip select, active low.", ["pin 2"]),
      pin("SCK", "SCK", "sig_in", "SPI clock (up to 20 MHz).", ["pin 3"]),
      pin("SDI", "SDI", "sig_in", "SPI data in: a 16-bit word with 4 config bits and the 12-bit value.", ["pin 4"]),
      pin("LDAC", "LDAC", "sig_in", "Latch: a low pulse updates the output. Tie to GND to update as soon as CS goes high.", ["pin 5"]),
      pin("VREF", "VREF", "power", "Reference voltage: the full-scale output. Often tied to VDD.", ["pin 6"], accepts=[0.04, 5.5]),
      G("VSS", "VSS", ["pin 7"]),
      pin("VOUT", "VOUT", "sig_out", "Analog output, rail to rail.", ["pin 8"], drives_v="vcc")],
     "MCP4921", "Microchip", "A resistor-string DAC with a buffered output stage and an SPI interface.",
     [["Resolution", "12 bit (4,096 steps)"], ["Supply", "2.7 to 5.5 V"], ["SPI clock", "up to 20 MHz"], ["Settling", "4.5 us"], ["Package", "DIP-8"]],
     ["The output can only go as high as VREF (or 2x VREF in gain-2 mode, limited by VDD).",
      "Its output is a voltage, not power; buffer it with an op-amp to drive a speaker or motor.",
      "Send the config bits (0x3 in the top nibble for 1x gain, buffered off, active)."],
     [S("Microchip MCP4901/4911/4921 datasheet (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/22248a.pdf", "pinout, supply range, resolution, SPI speed, settling time")],
     "A sawtooth wave", "saw", """
// MCP4921 over SPI: output a slow sawtooth from 0 V to VREF.
// Wiring: CS -> D10, SCK -> D13, SDI -> D11, LDAC -> GND, VDD and VREF -> 5V, VSS -> GND

#include <SPI.h>

void writeDac(uint16_t v) {
  uint16_t word = 0x3000 | (v & 0x0FFF);      // channel A, unbuffered, 1x gain, active
  digitalWrite(10, LOW);
  SPI.transfer16(word);
  digitalWrite(10, HIGH);
}

void setup() {
  pinMode(10, OUTPUT);
  digitalWrite(10, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(8000000, MSBFIRST, SPI_MODE0));
}

void loop() {
  for (uint16_t v = 0; v < 4096; v += 16) writeDac(v);
}
""", wiring=[dict(pin="CS", to=f"{UNO}:D10"), dict(pin="SCK", to=f"{UNO}:D13"), dict(pin="SDI", to=f"{UNO}:D11"),
             dict(pin="LDAC", to=f"{UNO}:GND_1", tie=True), dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VREF", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_2")],
     interfaces=["SPI", "DAC"])

chip("lm393", "LM393 dual comparator", "Two comparators: each output says which of its two inputs is higher. Turns an analog level into a clean on/off signal.",
     [pin("OUT1", "1OUT", "sig_out", "Output 1: open collector, so it needs a pull-up to VCC. The sketch turns on the board's internal pull-up (INPUT_PULLUP); an external resistor is only needed for long wires. The datasheet's high-level leakage is at most 20 nA at 5 V, so the internal pull-up holds the high level. Low when IN- is above IN+.", ["pin 1", "open collector"], drives_v=0),
      pin("IN1M", "1IN-", "lead", "Inverting input of comparator 1.", ["pin 2"]),
      pin("IN1P", "1IN+", "lead", "Non-inverting input of comparator 1.", ["pin 3"]),
      G("GND", "GND", ["pin 4"]),
      pin("IN2P", "2IN+", "lead", "Non-inverting input of comparator 2.", ["pin 5"]),
      pin("IN2M", "2IN-", "lead", "Inverting input of comparator 2.", ["pin 6"]),
      pin("OUT2", "2OUT", "sig_out", "Output 2, open collector.", ["pin 7"], drives_v=0),
      pin("VCC", "VCC", "power", "Supply, up to 36 V (single supply).", ["pin 8"], accepts=[2.0, 36.0])],
     "LM393P", "TI", "Two high-gain comparators with open-collector outputs.",
     [["Supply", "up to 36 V"], ["Outputs", "open collector"], ["Package", "DIP-8 (same pinout as the LM358)"]],
     ["No output pull-up = no high level. The sketch's INPUT_PULLUP provides one. For a long wire, add a resistor to your logic supply (the datasheet's tests use 5.1 kOhm); it also sets the output high level.",
      "Without a little hysteresis (positive feedback), a slowly changing input makes the output chatter.",
      "It is the chip on many cheap 'sensor modules' with a sensitivity pot."],
     [S("TI LM393 datasheet (PDF)", TI + "lm393.pdf", "pinout, supply limit, open-collector outputs")], "Threshold detector", "threshold", """
// LM393 as a light threshold: an LDR divider on 1IN+, a pot on 1IN-, output to D2.
// Wiring: 1OUT -> D2 (INPUT_PULLUP acts as the pull-up), VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "above threshold" : "below threshold");
  delay(300);
}
""", wiring=[dict(pin="OUT1", to=f"{UNO}:D2"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")], interfaces=["Analog"])

chip("tl072", "TL072 dual JFET op-amp", "A low-noise op-amp with JFET inputs that draw almost no current: the classic choice for audio preamps and filters.",
     [pin("OUT1", "1OUT", "sig_out", "Output of amplifier 1.", ["pin 1"], drives_v="vcc"),
      pin("IN1M", "1IN-", "lead", "Inverting input of amplifier 1.", ["pin 2"]),
      pin("IN1P", "1IN+", "lead", "Non-inverting input of amplifier 1.", ["pin 3"]),
      pin("VCCM", "VCC-", "gnd", "Negative supply (or ground in single-supply use).", ["pin 4"]),
      pin("IN2P", "2IN+", "lead", "Non-inverting input of amplifier 2.", ["pin 5"]),
      pin("IN2M", "2IN-", "lead", "Inverting input of amplifier 2.", ["pin 6"]),
      pin("OUT2", "2OUT", "sig_out", "Output of amplifier 2.", ["pin 7"], drives_v="vcc"),
      pin("VCCP", "VCC+", "power", "Positive supply. Total supply 4.5 to 40 V (+-2.25 to +-20 V).", ["pin 8"], accepts=[4.5, 40.0])],
     "TL072CP", "TI", "Two op-amps with JFET input stages.",
     [["Supply", "4.5 to 40 V total (+-2.25 to +-20 V)"], ["Inputs", "JFET, very high impedance"], ["Package", "DIP-8"]],
     ["Its inputs must stay a few volts away from the negative rail; it is not a rail-to-rail part, so single 5 V operation is poor.",
      "Best on a split supply such as +-9 V or +-12 V."],
     [S("TI TL072 datasheet (PDF)", TI + "tl072.pdf", "TL072 pinout, supply range")], "Read an audio preamp", "preamp", """
// Read the output of a TL072 audio preamp, biased to mid-supply, on A0 and print its peak level.
// Wiring: 1OUT -> 1 kOhm -> A0 (preamp biased around 2.5 V), supplies as in your preamp circuit

void setup() {
  Serial.begin(115200);
}

void loop() {
  int lo = 1023, hi = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 50) { int v = analogRead(A0); lo = min(lo, v); hi = max(hi, v); }
  Serial.println(hi - lo);
}
""", interfaces=["Analog"])
print("dip2 batch written")
