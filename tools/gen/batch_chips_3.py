"""Batch chips_3 (chips2 round): CMOS logic from the CD4000 and 74HC families, DIP packages.
Pin numbers and names come from the TI datasheets' Pin Functions tables (text extracted from the PDFs).
Supply ranges come from each datasheet's Recommended Operating Conditions. Package geometry: KiCad Package_DIP footprints."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def chip(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
         wiring=None, interfaces=("Logic",), logic_v=5.0, extra_sources=()):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet's Pin Functions table."),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline"), *extra_sources],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    if logic_v is not None:
        data["logic_v"] = logic_v
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def pn(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def GND(n, pid="GND", name="GND", text="Ground."):
    return pn(pid, n, "gnd", name, text)


def VDD(n, lo, hi, text):
    return pn("VDD", n, "power", "VDD", text, accepts=[lo, hi])


def W(pin_id, board_pin, tie=False):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


# ------------------------------------------------------------------ CD4013B
chip("cd4013b", "CD4013B dual D flip-flop", "Two D flip-flops in one chip. On each rising clock edge the output takes the value on D.",
     [pn("Q1", 1, "sig_out", "Q1", "Output of flip-flop 1. After a rising clock edge it copies D1.", drives_v="vcc"),
      pn("Q1N", 2, "sig_out", "Q1 (inverted)", "Inverted output of flip-flop 1: the opposite of Q1.", drives_v="vcc"),
      pn("CLK1", 3, "sig_in", "CLOCK1", "Clock input of flip-flop 1. Data is copied on the positive-going (rising) edge."),
      pn("RST1", 4, "sig_in", "RESET1", "Reset of flip-flop 1. A HIGH level resets it independently of the clock."),
      pn("D1", 5, "sig_in", "D1", "Data input of flip-flop 1. Its value is copied to Q1 on the clock edge."),
      pn("SET1", 6, "sig_in", "SET1", "Set of flip-flop 1. A HIGH level sets it independently of the clock."),
      GND(7, "VSS", "VSS", "Ground."),
      pn("SET2", 8, "sig_in", "SET2", "Set of flip-flop 2. A HIGH level sets it independently of the clock."),
      pn("D2", 9, "sig_in", "D2", "Data input of flip-flop 2."),
      pn("RST2", 10, "sig_in", "RESET2", "Reset of flip-flop 2. A HIGH level resets it independently of the clock."),
      pn("CLK2", 11, "sig_in", "CLOCK2", "Clock input of flip-flop 2."),
      pn("Q2N", 12, "sig_out", "Q2 (inverted)", "Inverted output of flip-flop 2.", drives_v="vcc"),
      pn("Q2", 13, "sig_out", "Q2", "Output of flip-flop 2.", drives_v="vcc"),
      VDD(14, 3.0, 18.0, "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip.")],
     "CD4013B", "TI", "Two identical D flip-flops. Each one stores a bit on the clock edge and holds it until the next edge.",
     [["Supply", "3 to 18 V"], ["Clock", "rising (positive-going) edge"], ["Set and reset", "active HIGH, independent of the clock"], ["Package", "DIP-14"]],
     ["Its supply is 3 to 18 V, so it runs from the Uno's 5 V pin, or from a 9 V or 12 V supply.",
      "Set and reset are active HIGH. A floating set or reset pin can flip the output at random, so tie unused ones to VSS (GND).",
      "A HIGH on set or reset works without the clock: while one is HIGH, clock edges do not change Q.",
      "Data is only copied on the rising edge. Changing D between edges does nothing to Q."],
     S("TI CD4013B datasheet (PDF)", TI + "cd4013b.pdf", "pin table, supply range, clock, set and reset behaviour"),
     "Store and read a bit", "dff_cd4013b", """
// CD4013B dual D flip-flop, channel 1 only.
// Wiring: CLOCK1 (pin 3) -> D2, D1 (pin 5) -> D3, Q1 (pin 1) -> D4 (input),
//         RESET1 (pin 4), SET1 (pin 6), CLOCK2 (pin 11), D2 (pin 9), RESET2 (pin 10), SET2 (pin 8) -> GND,
//         VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// Each loop: put a bit on D, pulse the clock, then read Q. Q takes the value of D on the clock edge.

const int CLK = 2;
const int DATA = 3;
const int Q = 4;

void clockBit(int bit) {
  digitalWrite(DATA, bit);
  delayMicroseconds(10);
  digitalWrite(CLK, HIGH);      // rising edge: Q copies D
  delayMicroseconds(10);
  digitalWrite(CLK, LOW);
  delayMicroseconds(10);
  Serial.print("D=");
  Serial.print(bit);
  Serial.print("  Q=");
  Serial.println(digitalRead(Q));
}

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(DATA, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

void loop() {
  clockBit(1);
  delay(500);
  clockBit(0);
  delay(500);
}
""", wiring=[W("CLK1", "D2"), W("D1", "D3"), W("RST1", "GND_1", tie=True), W("SET1", "GND_1", tie=True),
             W("CLK2", "GND_1", tie=True), W("D2", "GND_1", tie=True), W("RST2", "GND_1", tie=True), W("SET2", "GND_1", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4069UB
chip("cd4069ub", "CD4069UB hex inverter", "Six NOT gates in one chip. A HIGH input gives a LOW output and the other way round.",
     [pn("A", 1, "sig_in", "A", "Input of gate A."),
      pn("GN", 2, "sig_out", "G (= NOT A)", "Output of gate A: the inverse of A.", drives_v="vcc"),
      pn("B", 3, "sig_in", "B", "Input of gate B. Tie to VSS or VDD if the gate is unused."),
      pn("HN", 4, "sig_out", "H (= NOT B)", "Output of gate B: the inverse of B.", drives_v="vcc"),
      pn("C", 5, "sig_in", "C", "Input of gate C. Tie to VSS or VDD if the gate is unused."),
      pn("IN", 6, "sig_out", "I (= NOT C)", "Output of gate C: the inverse of C.", drives_v="vcc"),
      GND(7, "VSS", "VSS", "Ground."),
      pn("JN", 8, "sig_out", "J (= NOT D)", "Output of gate D: the inverse of D.", drives_v="vcc"),
      pn("D", 9, "sig_in", "D", "Input of gate D. Tie to VSS or VDD if the gate is unused."),
      pn("KN", 10, "sig_out", "K (= NOT E)", "Output of gate E: the inverse of E.", drives_v="vcc"),
      pn("E", 11, "sig_in", "E", "Input of gate E. Tie to VSS or VDD if the gate is unused."),
      pn("LN", 12, "sig_out", "L (= NOT F)", "Output of gate F: the inverse of F.", drives_v="vcc"),
      pn("F", 13, "sig_in", "F", "Input of gate F. Tie to VSS or VDD if the gate is unused."),
      VDD(14, 3.0, 18.0, "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip.")],
     "CD4069UB", "TI", "Six independent inverters. Each input and output is a single pin pair; there is no shared enable.",
     [["Supply", "3 to 18 V"], ["Gates", "6 inverters"], ["Package", "DIP-14"]],
     ["It runs from 3 to 18 V, so it works from a 9 V or 12 V supply where a 74HC part would not.",
      "Unused inputs must be tied to VSS or VDD. A floating CMOS input can oscillate and draw extra current.",
      "Its output is a weak driver: switch LEDs, relays or motors through a transistor rather than straight from the pin.",
      "The outputs are the even-numbered pins 2, 4, 6, 8, 10 and 12 (G to L), so the output pins are not beside their inputs."],
     S("TI CD4069UB datasheet (PDF)", TI + "cd4069ub.pdf", "pin table, supply range (3 to 18 V)"),
     "Invert a signal", "invert_cd4069ub", """
// CD4069UB hex inverter: send a signal into gate A and read the inverted output on gate G.
// Wiring: A (pin 1) <- D2, G (pin 2) -> D3, B..F (pins 3, 5, 9, 11, 13) -> GND,
//         VDD (pin 14) -> 5V, VSS (pin 7) -> GND.

const int IN_PIN = 2;
const int OUT_PIN = 3;

void setup() {
  pinMode(IN_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(IN_PIN, level);
    delay(5);
    Serial.print("A=");
    Serial.print(level);
    Serial.print("  G=");
    Serial.println(digitalRead(OUT_PIN));   // always the opposite of A
    delay(800);
  }
}
""", wiring=[W("A", "D2"), W("GN", "D3"), W("B", "GND_1", tie=True), W("C", "GND_1", tie=True),
             W("D", "GND_1", tie=True), W("E", "GND_1", tie=True), W("F", "GND_1", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD40106B
chip("cd40106b", "CD40106B Schmitt-trigger hex inverter", "Six inverters with Schmitt-trigger inputs: they switch cleanly even when the input creeps through the middle slowly.",
     [pn("A", 1, "sig_in", "A", "Input of inverter A. Slow or noisy edges are cleaned up by the Schmitt trigger."),
      pn("GN", 2, "sig_out", "G (= NOT A)", "Output of inverter A: the inverse of A.", drives_v="vcc"),
      pn("B", 3, "sig_in", "B", "Input of inverter B. Tie to VSS or VDD if unused."),
      pn("HN", 4, "sig_out", "H (= NOT B)", "Output of inverter B: the inverse of B.", drives_v="vcc"),
      pn("C", 5, "sig_in", "C", "Input of inverter C. Tie to VSS or VDD if unused."),
      pn("IN", 6, "sig_out", "I (= NOT C)", "Output of inverter C: the inverse of C.", drives_v="vcc"),
      GND(7, "VSS", "VSS", "Ground."),
      pn("JN", 8, "sig_out", "J (= NOT D)", "Output of inverter D: the inverse of D.", drives_v="vcc"),
      pn("D", 9, "sig_in", "D", "Input of inverter D. Tie to VSS or VDD if unused."),
      pn("KN", 10, "sig_out", "K (= NOT E)", "Output of inverter E: the inverse of E.", drives_v="vcc"),
      pn("E", 11, "sig_in", "E", "Input of inverter E. Tie to VSS or VDD if unused."),
      pn("LN", 12, "sig_out", "L (= NOT F)", "Output of inverter F: the inverse of F.", drives_v="vcc"),
      pn("F", 13, "sig_in", "F", "Input of inverter F. Tie to VSS or VDD if unused."),
      VDD(14, 3.0, 18.0, "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip.")],
     "CD40106B", "TI", "Six Schmitt-trigger inverters. Each input has two switching thresholds, so the output changes once and does not chatter.",
     [["Supply", "3 to 18 V"], ["Inputs", "Schmitt trigger (two thresholds)"], ["Package", "DIP-14"]],
     ["Schmitt inputs are the reason to pick this part: use it to clean up a slow sensor signal or a button edge before a counter or a MCU pin.",
      "The CD40106B uses the same 14-pin layout as the CD4069UB, but its inputs are Schmitt triggers, so the two are not interchangeable in a circuit that needs the threshold behaviour.",
      "Unused inputs still must not float: tie them to VSS or VDD.",
      "Switch LEDs, relays or motors through a transistor rather than straight from the pin."],
     S("TI CD40106B datasheet (PDF)", TI + "cd40106b.pdf", "pin table, supply range, Schmitt-trigger inputs"),
     "Clean up a slow edge", "schmitt_cd40106b", """
// CD40106B Schmitt inverter: invert a signal from D2 and read the result on D3.
// Wiring: A (pin 1) <- D2, G (pin 2) -> D3, B..F (pins 3, 5, 9, 11, 13) -> GND,
//         VDD (pin 14) -> 5V, VSS (pin 7) -> GND.

const int IN_PIN = 2;
const int OUT_PIN = 3;

void setup() {
  pinMode(IN_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(IN_PIN, HIGH);
  delay(500);
  Serial.print("A=1  G=");
  Serial.println(digitalRead(OUT_PIN));   // 0
  digitalWrite(IN_PIN, LOW);
  delay(500);
  Serial.print("A=0  G=");
  Serial.println(digitalRead(OUT_PIN));   // 1
}
""", wiring=[W("A", "D2"), W("GN", "D3"), W("B", "GND_1", tie=True), W("C", "GND_1", tie=True),
             W("D", "GND_1", tie=True), W("E", "GND_1", tie=True), W("F", "GND_1", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ 74HC4051
chip("cd74hc4051", "74HC4051 8-channel analog multiplexer", "One common pin connected to one of eight channels, picked with three select pins.",
     [pn("CH4", 1, "io", "CH A4", "Channel 4 input/output. Connected to COM when the select code is 4 and the chip is enabled."),
      pn("CH6", 2, "io", "CH A6", "Channel 6 input/output."),
      pn("COM", 3, "io", "COM", "Common input/output: the one pin that connects to whichever channel is selected."),
      pn("CH7", 4, "io", "CH A7", "Channel 7 input/output."),
      pn("CH5", 5, "io", "CH A5", "Channel 5 input/output."),
      pn("EN", 6, "sig_in", "E (enable, active low)", "Enable. LOW turns the selected channel on. HIGH disconnects every channel. Tie to GND to keep it always on."),
      pn("VEE", 7, "gnd", "VEE", "Negative supply. Connect to GND for a single-supply use."),
      GND(8),
      pn("S2", 9, "sig_in", "S2", "Select bit 2 (value 4) of the channel number."),
      pn("S1", 10, "sig_in", "S1", "Select bit 1 (value 2) of the channel number."),
      pn("S0", 11, "sig_in", "S0", "Select bit 0 (value 1, least significant) of the channel number."),
      pn("CH3", 12, "io", "CH A3", "Channel 3 input/output."),
      pn("CH0", 13, "io", "CH A0", "Channel 0 input/output."),
      pn("CH1", 14, "io", "CH A1", "Channel 1 input/output."),
      pn("CH2", 15, "io", "CH A2", "Channel 2 input/output."),
      pn("VCC", 16, "power", "VCC", "Supply, 2 to 6 V for the 74HC type. Put a 100 nF capacitor from here to GND, close to the chip.", accepts=[2.0, 6.0])],
     "74HC4051", "TI", "Eight analog switches sharing one common pin. The three select bits pick the channel, the enable pin turns the whole chip on or off.",
     [["Supply", "2 to 6 V (74HC)"], ["Channels", "8 to 1 (one common pin)"], ["Select", "3 bits, S0 least significant"], ["Enable", "active LOW"], ["Package", "DIP-16"]],
     ["It is not the CD4051B: the 74HC4051 runs from 2 to 6 V, while the CD4051B is a 3 to 18 V part.",
      "The analog voltage on a channel should stay between VEE and VCC. With VEE tied to GND, that means 0 V to VCC.",
      "A closed channel has a resistance that changes with the voltage across it: good for switching, not for precise measurement.",
      "Leave E tied to GND (or driven LOW) while you use the chip. A floating enable leaves the state unknown."],
     S("TI CD74HC4051 datasheet (PDF)", TI + "cd74hc4051.pdf", "pin table, supply range (2 to 6 V for HC types)"),
     "Read eight inputs", "mux_74hc4051", """
// 74HC4051 8-to-1 analog multiplexer: read channel 0 and channel 1 through the COM pin.
// Wiring: S0 (pin 11) -> D2, S1 (pin 10) -> D3, S2 (pin 9) -> D4, E (pin 6) -> GND,
//         COM (pin 3) -> A0, CH A0 (pin 13) -> D6 (driven HIGH by the sketch),
//         CH A1 (pin 14) -> D7 (driven LOW by the sketch),
//         VCC (pin 16) -> 5V, VEE (pin 7) -> GND, GND (pin 8) -> GND.

const int S0 = 2, S1 = 3, S2 = 4;
const int SRC_HIGH = 6;   // feeds channel 0
const int SRC_LOW = 7;    // feeds channel 1

void selectChannel(int ch) {
  digitalWrite(S0, ch & 1);
  digitalWrite(S1, (ch >> 1) & 1);
  digitalWrite(S2, (ch >> 2) & 1);
}

void setup() {
  pinMode(S0, OUTPUT);
  pinMode(S1, OUTPUT);
  pinMode(S2, OUTPUT);
  pinMode(SRC_HIGH, OUTPUT);
  pinMode(SRC_LOW, OUTPUT);
  digitalWrite(SRC_HIGH, HIGH);
  digitalWrite(SRC_LOW, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 2; ch++) {
    selectChannel(ch);
    delay(5);                              // let the switch settle
    int raw = analogRead(A0);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(" = ");
    Serial.print(raw * 5.0 / 1023.0, 2);
    Serial.println(" V");
    delay(800);
  }
}
""", wiring=[W("S0", "D2"), W("S1", "D3"), W("S2", "D4"), W("EN", "GND_1", tie=True), W("COM", "A0"),
             W("CH0", "D6"), W("CH1", "D7"), W("VCC", "5V"), W("VEE", "GND_1"), W("GND", "GND_2")],
     interfaces=("Analog switch",))

# ------------------------------------------------------------------ LM2903
chip("lm2903", "LM2903 dual comparator", "Two comparators: each output says whether its + input is above its - input.",
     [pn("OUT1", 1, "sig_out", "1OUT", "Output of comparator 1. Open-collector: it can only pull LOW, so use a pull-up resistor to the supply.", drives_v="vcc"),
      pn("IN1M", 2, "sig_in", "1IN-", "Inverting input of comparator 1."),
      pn("IN1P", 3, "sig_in", "1IN+", "Non-inverting input of comparator 1."),
      GND(4),
      pn("IN2P", 5, "sig_in", "2IN+", "Non-inverting input of comparator 2."),
      pn("IN2M", 6, "sig_in", "2IN-", "Inverting input of comparator 2."),
      pn("OUT2", 7, "sig_out", "2OUT", "Output of comparator 2. Open-collector, as above.", drives_v="vcc"),
      pn("VCC", 8, "power", "VCC", "Supply, 2 to 30 V (the datasheet's range for the non-V part). Put a 100 nF capacitor close to the chip.", accepts=[2.0, 30.0])],
     "LM2903", "TI", "Two comparators with open-collector outputs that work from a single supply down to GND.",
     [["Supply", "2 to 30 V (single or split)"], ["Outputs", "open-collector"], ["Package", "DIP-8"]],
     ["The output is open-collector: with nothing on it, it floats. Add a pull-up (for example 10 kOhm to 5 V) before reading it with the Uno.",
      "The datasheet lists several variants (for example a V part with a higher supply limit). Check the suffix before you choose the supply.",
      "Keep the supply within the range for your variant: the non-V part is listed at 2 to 30 V."],
     S("TI LM2903 datasheet (PDF)", TI + "lm2903.pdf", "pin table, supply range (2 to 30 V), open-collector outputs"),
     "Compare a sensor to a level", "compare_lm2903", """
// LM2903 comparator 1: IN1- is held at GND, IN1+ is a potentiometer wiper on A0.
// Wiring: 1OUT (pin 1) -> D2 with a 10 kOhm pull-up to 5V, 1IN- (pin 2) -> GND,
//         1IN+ (pin 3) -> A0 (potentiometer wiper), 2IN+/2IN-/2OUT left unconnected (or tied to GND),
//         VCC (pin 8) -> 5V, GND (pin 4) -> GND.
// With this wiring the output goes HIGH when the wiper is above 0 V.

const int OUT_PIN = 2;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level = analogRead(A0);
  Serial.print("wiper=");
  Serial.print(level);
  Serial.print("  comparator=");
  Serial.println(digitalRead(OUT_PIN) ? "HIGH" : "LOW");
  delay(300);
}
""", wiring=[W("OUT1", "D2"), W("IN1M", "GND_1", tie=True), W("IN1P", "A0"), W("GND", "GND_2"), W("VCC", "5V")],
     interfaces=("Analog",))
