"""Batch chips_2: more through-hole DIP logic and mixed-signal ICs that run from the Uno's 5 V rail.
Every pin number was read from the manufacturer's pin table or pin drawing (TI symlink PDFs; Microchip
datasheets). Supply ranges and limits come from the same datasheets. Package geometry: KiCad Package_DIP footprints."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
MCHP = "https://ww1.microchip.com/downloads/en/DeviceDoc/"


def chip(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
         wiring=None, interfaces=("Logic",)):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbering follow the {sub} datasheet's pin table or pin drawing."),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0)
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def pn(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def GND(n, pid="GND", name="GND", text="Ground."):
    return pn(pid, n, "gnd", name, text)


def VCC(n, lo, hi, text):
    return pn("VCC", n, "power", "VCC", text, accepts=[lo, hi])


def W(pin_id, board_pin, tie=False):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


# ------------------------------------------------------------------ 74HC4066
chip("74hc4066", "74HC4066 quad analog switch", "Four independent on/off switches: each one passes a signal both ways when its control pin is HIGH.",
     [pn("S1A", 1, "io", "1A", "Switch 1, one side. Digital or analog; the switch passes it both ways while 1C is HIGH."),
      pn("S1B", 2, "io", "1B", "Switch 1, other side. Connected to 1A while 1C is HIGH; open while it is LOW."),
      pn("S2B", 3, "io", "2B", "Switch 2, one side."),
      pn("S2A", 4, "io", "2A", "Switch 2, other side. Connected to 2B while 2C is HIGH."),
      pn("C2", 5, "sig_in", "2C", "Control for switch 2. HIGH closes it, LOW opens it. Tie it to GND if the switch is not used."),
      pn("C3", 6, "sig_in", "3C", "Control for switch 3. HIGH closes it."),
      GND(7),
      pn("S3A", 8, "io", "3A", "Switch 3, one side."),
      pn("S3B", 9, "io", "3B", "Switch 3, other side."),
      pn("S4B", 10, "io", "4B", "Switch 4, one side."),
      pn("S4A", 11, "io", "4A", "Switch 4, other side."),
      pn("C4", 12, "sig_in", "4C", "Control for switch 4. HIGH closes it."),
      pn("C1", 13, "sig_in", "1C", "Control for switch 1. HIGH closes it. This is the pin the sketch drives."),
      VCC(14, 1.0, 6.0, "Supply, 1 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.")],
     "74HC4066", "TI", "Four CMOS bilateral switches, each a pair of transmission gates with one control input.",
     [["Supply", "1 to 6 V"], ["Switches", "4 independent, bidirectional, one control each"], ["Switch current", "+/-25 mA max (absolute maximum)"], ["Switch voltage", "0 to VCC"], ["Package", "DIP-14"]],
     ["It is not the 74HC4053: that chip has three switches with two outputs each. The 74HC4066 has four plain on/off switches with one control pin each.",
      "A switch only passes voltages between GND and VCC. Keep analog levels inside the supply rails.",
      "Each closed switch has a small resistance that changes with voltage, so it suits switching signals, not precise measurement.",
      "Tie unused control pins to GND or VCC. A floating control pin leaves its switch in an unknown state."],
     S("TI SN74HC4066 datasheet (PDF)", TI + "sn74hc4066.pdf", "pinout (pin table), supply range, switch voltage and current limits"),
     "Toggle switch 1", "toggle_74hc4066", """
// 74HC4066: open and close switch 1 once a second.
// Wiring: 1C -> D2, 2C/3C/4C -> GND (unused switches stay open), VCC -> 5V, GND -> GND.
// To see it switch, wire a signal to 1A and an LED with a 220 Ohm resistor on 1B, then watch the LED.

const int CONTROL = 2;   // 1C

void setup() {
  pinMode(CONTROL, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CONTROL, HIGH);
  Serial.println("switch 1 closed");
  delay(1000);
  digitalWrite(CONTROL, LOW);
  Serial.println("switch 1 open");
  delay(1000);
}
""", wiring=[W("C1", "D2"), W("C2", "GND_1", tie=True), W("C3", "GND_1", tie=True), W("C4", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")], interfaces=("Analog switch",))

# ------------------------------------------------------------------ 74HC85
chip("74hc85", "74HC85 4-bit magnitude comparator", "Compares two 4-bit numbers A and B and says whether A is less than, equal to, or greater than B.",
     [pn("B3", 1, "sig_in", "B3", "Bit 3 (worth 8) of number B."),
      pn("LT_IN", 2, "sig_in", "(A<B) IN", "Cascade input from the lower chip in a chain. For a single chip tie it LOW (GND)."),
      pn("EQ_IN", 3, "sig_in", "(A=B) IN", "Cascade input for equal. For a single chip tie it HIGH (5 V)."),
      pn("GT_IN", 4, "sig_in", "(A>B) IN", "Cascade input for greater. For a single chip tie it LOW (GND)."),
      pn("GT_OUT", 5, "sig_out", "(A>B) OUT", "HIGH when A is greater than B.", drives_v="vcc"),
      pn("EQ_OUT", 6, "sig_out", "(A=B) OUT", "HIGH when A equals B.", drives_v="vcc"),
      pn("LT_OUT", 7, "sig_out", "(A<B) OUT", "HIGH when A is less than B.", drives_v="vcc"),
      GND(8),
      pn("B0", 9, "sig_in", "B0", "Bit 0 (worth 1, least significant) of B."),
      pn("A0", 10, "sig_in", "A0", "Bit 0 (worth 1) of number A."),
      pn("B1", 11, "sig_in", "B1", "Bit 1 (worth 2) of B."),
      pn("A1", 12, "sig_in", "A1", "Bit 1 (worth 2) of A."),
      pn("A2", 13, "sig_in", "A2", "Bit 2 (worth 4) of A."),
      pn("B2", 14, "sig_in", "B2", "Bit 2 (worth 4) of B."),
      pn("A3", 15, "sig_in", "A3", "Bit 3 (worth 8) of A."),
      VCC(16, 2.0, 6.0, "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.")],
     "74HC85", "TI", "Bit-by-bit comparison logic. Each output is decided by the cascade inputs and the eight data inputs.",
     [["Supply", "2 to 6 V"], ["Inputs", "two 4-bit numbers, 0 to 15 each"], ["Propagation delay", "13 ns typical at 5 V, 25 C"], ["Package", "DIP-16"]],
     ["The three cascade inputs must be set for a single chip: (A=B) HIGH, the other two LOW. Leaving them floating gives wrong outputs.",
      "The comparison is unsigned: 1111 (15) is greater than 0001 (1). There is no sign bit.",
      "To compare wider numbers, chain chips: the output of the lower chip feeds the cascade inputs of the upper one. The datasheet shows the wiring for 12-bit words."],
     S("TI CD74HC85 datasheet (PDF)", TI + "cd74hc85.pdf", "pin drawing (page 3), supply range, propagation delay, cascading figure"),
     "Compare two numbers", "compare_74hc85", """
// 74HC85: compare A with a fixed B = 7 and print the result. A counts 0 to 15.
// Wiring: A0..A3 -> D2..D5 (A0 is the 1s bit), B0..B3 -> D6..D9,
// (A<B) out -> D10, (A=B) out -> D11, (A>B) out -> D12.
// Cascade inputs: (A<B) IN and (A>B) IN tied to GND, (A=B) IN tied to 5V.

const int A_PINS[4] = {2, 3, 4, 5};
const int B_PINS[4] = {6, 7, 8, 9};
const int LT_PIN = 10, EQ_PIN = 11, GT_PIN = 12;

void setNumber(const int pins[4], int value) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], (value >> i) & 1);
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PINS[i], OUTPUT);
    pinMode(B_PINS[i], OUTPUT);
  }
  pinMode(LT_PIN, INPUT);
  pinMode(EQ_PIN, INPUT);
  pinMode(GT_PIN, INPUT);
}

void loop() {
  for (int a = 0; a < 16; a++) {
    setNumber(A_PINS, a);
    setNumber(B_PINS, 7);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  B=7  ");
    if (digitalRead(LT_PIN)) Serial.println("A < B");
    else if (digitalRead(EQ_PIN)) Serial.println("A = B");
    else Serial.println("A > B");
    delay(500);
  }
}
""", wiring=[W("A0", "D2"), W("A1", "D3"), W("A2", "D4"), W("A3", "D5"),
             W("B0", "D6"), W("B1", "D7"), W("B2", "D8"), W("B3", "D9"),
             W("LT_IN", "GND_1", tie=True), W("GT_IN", "GND_1", tie=True), W("EQ_IN", "5V", tie=True),
             W("LT_OUT", "D10"), W("EQ_OUT", "D11"), W("GT_OUT", "D12"),
             W("VCC", "5V"), W("GND", "GND_2")], interfaces=("Comparator",))

# ------------------------------------------------------------------ 74HC283
chip("74hc283", "74HC283 4-bit binary adder", "Adds two 4-bit binary numbers and a carry in, giving a 4-bit sum and a carry out.",
     [pn("S1", 1, "sig_out", "S1", "Sum bit 1 (worth 2).", drives_v="vcc"),
      pn("B1", 2, "sig_in", "B1", "Bit 1 (worth 2) of number B."),
      pn("A1", 3, "sig_in", "A1", "Bit 1 (worth 2) of number A."),
      pn("S0", 4, "sig_out", "S0", "Sum bit 0 (worth 1, least significant).", drives_v="vcc"),
      pn("A0", 5, "sig_in", "A0", "Bit 0 (worth 1) of number A."),
      pn("B0", 6, "sig_in", "B0", "Bit 0 (worth 1) of number B."),
      pn("CIN", 7, "sig_in", "CIN", "Carry in. Tie it LOW (GND) for a plain add; HIGH adds one more."),
      GND(8),
      pn("COUT", 9, "sig_out", "COUT", "Carry out: HIGH when the total is 16 or more.", drives_v="vcc"),
      pn("S3", 10, "sig_out", "S3", "Sum bit 3 (worth 8).", drives_v="vcc"),
      pn("B3", 11, "sig_in", "B3", "Bit 3 (worth 8) of number B."),
      pn("A3", 12, "sig_in", "A3", "Bit 3 (worth 8) of number A."),
      pn("S2", 13, "sig_out", "S2", "Sum bit 2 (worth 4).", drives_v="vcc"),
      pn("A2", 14, "sig_in", "A2", "Bit 2 (worth 4) of number A."),
      pn("B2", 15, "sig_in", "B2", "Bit 2 (worth 4) of number B."),
      VCC(16, 2.0, 6.0, "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.")],
     "74HC283", "TI", "Four full-adder stages with fast internal carry lookahead.",
     [["Supply", "2 to 6 V"], ["Inputs", "A0-A3, B0-B3, CIN"], ["Outputs", "S0-S3, COUT"], ["Package", "DIP-16"]],
     ["The pins are not in order: S1 is pin 1, S0 is pin 4, S3 is pin 10. Wire by the names, not by counting pins.",
      "Sum bits have weights 1, 2, 4, 8 (S0 to S3), and COUT is the 16s bit. Reading only S0-S3 gives the sum modulo 16.",
      "A floating CIN adds a random extra 1. Tie it to GND for a plain add."],
     S("TI CD74HC283 datasheet (PDF)", TI + "cd74hc283.pdf", "pin drawing (page 3), supply range, adder description"),
     "Add two numbers", "add_74hc283", """
// 74HC283: add two 4-bit numbers on the chip and read the 5-bit result back.
// Wiring: A0..A3 -> D2..D5, B0..B3 -> D6..D9, CIN -> GND,
// S0..S3 -> A0..A3 (read as inputs), COUT -> A4.

const int A_PINS[4] = {2, 3, 4, 5};
const int B_PINS[4] = {6, 7, 8, 9};
const int S_PINS[4] = {A0, A1, A2, A3};
const int COUT_PIN = A4;

void setNumber(const int pins[4], int value) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], (value >> i) & 1);
}

int readSum() {
  int sum = 0;
  for (int i = 0; i < 4; i++) sum |= digitalRead(S_PINS[i]) << i;
  sum |= digitalRead(COUT_PIN) << 4;
  return sum;
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PINS[i], OUTPUT);
    pinMode(B_PINS[i], OUTPUT);
    pinMode(S_PINS[i], INPUT);
  }
  pinMode(COUT_PIN, INPUT);
}

void loop() {
  for (int a = 0; a < 16; a++) {
    int b = (a * 5) % 16;
    setNumber(A_PINS, a);
    setNumber(B_PINS, b);
    delay(5);
    Serial.print(a); Serial.print(" + "); Serial.print(b);
    Serial.print(" = "); Serial.println(readSum());
    delay(500);
  }
}
""", wiring=[W("A0", "D2"), W("A1", "D3"), W("A2", "D4"), W("A3", "D5"),
             W("B0", "D6"), W("B1", "D7"), W("B2", "D8"), W("B3", "D9"),
             W("CIN", "GND_1", tie=True),
             W("S0", "A0"), W("S1", "A1"), W("S2", "A2"), W("S3", "A3"), W("COUT", "A4"),
             W("VCC", "5V"), W("GND", "GND_2")], interfaces=("Arithmetic",))

# ------------------------------------------------------------------ 74HC259
chip("74hc259", "74HC259 8-bit addressable latch", "Eight one-bit memories: a 3-bit address picks one of them, and D is written into that one only.",
     [pn("S0", 1, "sig_in", "S0", "Address bit 0 (worth 1). Chooses which latch is written."),
      pn("S1", 2, "sig_in", "S1", "Address bit 1 (worth 2)."),
      pn("S2", 3, "sig_in", "S2", "Address bit 2 (worth 4)."),
      pn("Q0", 4, "sig_out", "Q0", "Output of latch 0. It keeps its value until it is written or cleared.", drives_v="vcc"),
      pn("Q1", 5, "sig_out", "Q1", "Output of latch 1.", drives_v="vcc"),
      pn("Q2", 6, "sig_out", "Q2", "Output of latch 2.", drives_v="vcc"),
      pn("Q3", 7, "sig_out", "Q3", "Output of latch 3.", drives_v="vcc"),
      GND(8),
      pn("Q4", 9, "sig_out", "Q4", "Output of latch 4.", drives_v="vcc"),
      pn("Q5", 10, "sig_out", "Q5", "Output of latch 5.", drives_v="vcc"),
      pn("Q6", 11, "sig_out", "Q6", "Output of latch 6.", drives_v="vcc"),
      pn("Q7", 12, "sig_out", "Q7", "Output of latch 7.", drives_v="vcc"),
      pn("D", 13, "sig_in", "D", "Data in. Copied into the addressed latch while G is LOW."),
      pn("G", 14, "sig_in", "G", "Enable, active LOW (bar on the pin). LOW: the addressed latch follows D. HIGH: every latch holds."),
      pn("CLR", 15, "sig_in", "CLR", "Clear, active LOW. LOW sets all eight outputs to 0 whatever the other pins do. Tie HIGH to disable it."),
      VCC(16, 2.0, 6.0, "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.")],
     "74HC259", "TI", "Eight latches sharing one data input and one three-bit address. A decoder and enable select which latch is written.",
     [["Supply", "2 to 6 V"], ["Outputs", "8 latches, 10 LSTTL loads"], ["Output drive", "+/-4 mA at 5 V"], ["Package", "DIP-16"]],
     ["In addressable-latch mode the addressed output equals D (not inverted). The other seven outputs do not change.",
      "CLR is asynchronous and clears all eight outputs at once. It is useful for a power-on reset.",
      "If G is HIGH, nothing is written. Tie G to GND for writes that happen at once."],
     S("TI SN74HC259 datasheet (PDF)", TI + "sn74hc259.pdf", "pin drawing (page 3), function table, supply range, output drive"),
     "Write one bit at a time", "latch_74hc259", """
// 74HC259: write single bits into an 8-bit addressable latch and read the first three outputs.
// Wiring: S0..S2 -> D2..D4 (address), D -> D5 (data), G -> GND (writes happen at once),
// CLR -> 5V (no clear), Q0..Q2 -> A0..A2 (read back). Q3..Q7 are not wired.

const int ADDR[3] = {2, 3, 4};
const int DATA_PIN = 5;

void writeLatch(int address, int bit) {
  for (int i = 0; i < 3; i++) digitalWrite(ADDR[i], (address >> i) & 1);
  digitalWrite(DATA_PIN, bit);
  delay(1);
}

void report(const char *what) {
  Serial.print(what);
  Serial.print("   Q2 Q1 Q0 = ");
  Serial.print(digitalRead(A2));
  Serial.print(digitalRead(A1));
  Serial.println(digitalRead(A0));
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(ADDR[i], OUTPUT);
  pinMode(DATA_PIN, OUTPUT);
  pinMode(A0, INPUT);
  pinMode(A1, INPUT);
  pinMode(A2, INPUT);
}

void loop() {
  writeLatch(2, 1);  report("write latch 2 = 1");
  writeLatch(0, 1);  report("write latch 0 = 1");
  writeLatch(2, 0);  report("write latch 2 = 0");
  delay(2000);
}
""", wiring=[W("S0", "D2"), W("S1", "D3"), W("S2", "D4"), W("D", "D5"),
             W("G", "GND_1", tie=True), W("CLR", "5V", tie=True),
             W("Q0", "A0"), W("Q1", "A1"), W("Q2", "A2"),
             W("VCC", "5V"), W("GND", "GND_2")], interfaces=("Memory",))

# ------------------------------------------------------------------ 74HC4020
chip("74hc4020", "74HC4020 14-stage binary counter", "A ripple counter with 14 stages: each output is the clock divided by 2, 4, 8 ... up to 16384.",
     [pn("Q12", 1, "sig_out", "Q12", "Stage 12 output: the clock divided by 4096.", drives_v="vcc"),
      pn("Q13", 2, "sig_out", "Q13", "Stage 13 output: the clock divided by 8192.", drives_v="vcc"),
      pn("Q14", 3, "sig_out", "Q14", "Stage 14 output: the clock divided by 16384.", drives_v="vcc"),
      pn("Q6", 4, "sig_out", "Q6", "Stage 6 output: the clock divided by 64.", drives_v="vcc"),
      pn("Q5", 5, "sig_out", "Q5", "Stage 5 output: the clock divided by 32.", drives_v="vcc"),
      pn("Q7", 6, "sig_out", "Q7", "Stage 7 output: the clock divided by 128.", drives_v="vcc"),
      pn("Q4", 7, "sig_out", "Q4", "Stage 4 output: the clock divided by 16.", drives_v="vcc"),
      GND(8),
      pn("Q1", 9, "sig_out", "Q1", "Stage 1 output: the clock divided by 2.", drives_v="vcc"),
      pn("CP", 10, "sig_in", "CP", "Clock input. Each count happens on the falling (HIGH to LOW) edge."),
      pn("MR", 11, "sig_in", "MR", "Master reset, active HIGH. HIGH sets every stage to 0. Hold it LOW to count."),
      pn("Q9", 12, "sig_out", "Q9", "Stage 9 output: the clock divided by 512.", drives_v="vcc"),
      pn("Q8", 13, "sig_out", "Q8", "Stage 8 output: the clock divided by 256.", drives_v="vcc"),
      pn("Q10", 14, "sig_out", "Q10", "Stage 10 output: the clock divided by 1024.", drives_v="vcc"),
      pn("Q11", 15, "sig_out", "Q11", "Stage 11 output: the clock divided by 2048.", drives_v="vcc"),
      VCC(16, 2.0, 6.0, "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.")],
     "74HC4020", "TI", "Fourteen toggle stages in a ripple chain. The stage outputs are brought out on pins, except stages 2 and 3.",
     [["Supply", "2 to 6 V"], ["Stages", "14 (divide by 2 up to 16384)"], ["Clock", "falling edge"], ["Package", "DIP-16"]],
     ["Stages 2 and 3 have no pins. The pin list jumps from Q1 to Q4. Do not look for a Q2 or Q3.",
      "The state is random at power-up. Pulse MR HIGH then LOW before you count, or the counts start from an unknown value.",
      "It counts on the falling edge: a pulse counts as it goes from HIGH to LOW, so keep the clock idle HIGH."],
     S("TI CD74HC4020 datasheet (PDF)", TI + "cd74hc4020.pdf", "pin drawing (page 3), falling-edge clocking, master reset behaviour"),
     "Count clock pulses", "count_74hc4020", """
// 74HC4020: send clock pulses and check that Q1 and Q4 match bits 0 and 3 of the count.
// Wiring: CP -> D2 (clock from the Uno), MR -> D5 (reset at start), Q1 -> D3 (divide by 2), Q4 -> D4 (divide by 16),
// VCC -> 5V, GND -> GND. Q1 is bit 0 of the count and Q4 is bit 3.

const int CLK = 2, Q1_PIN = 3, Q4_PIN = 4, MR_PIN = 5;
long total = 0;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, HIGH);      // idle HIGH: each LOW pulse is one falling edge
  pinMode(MR_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q4_PIN, INPUT);

  digitalWrite(MR_PIN, HIGH);   // reset all stages to 0
  delayMicroseconds(10);
  digitalWrite(MR_PIN, LOW);
}

void loop() {
  for (int n = 0; n < 40; n++) {
    digitalWrite(CLK, LOW);     // falling edge: one count
    delayMicroseconds(200);
    digitalWrite(CLK, HIGH);
    delayMicroseconds(200);
  }
  total += 40;
  Serial.print("pulses="); Serial.print(total);
  Serial.print("  Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" (bit0="); Serial.print(total & 1);
  Serial.print(")  Q4="); Serial.print(digitalRead(Q4_PIN));
  Serial.print(" (bit3="); Serial.print((total >> 3) & 1);
  Serial.println(")");
  delay(1000);
}
""", wiring=[W("CP", "D2"), W("Q1", "D3"), W("Q4", "D4"), W("MR", "D5"),
             W("VCC", "5V"), W("GND", "GND_1")], interfaces=("Counter",))

# ------------------------------------------------------------------ MCP41010
chip("mcp41010", "MCP41010 digital potentiometer", "A 10 kOhm potentiometer you set over SPI with a number from 0 to 255 instead of turning a knob.",
     [pn("CS", 1, "sig_in", "CS", "Chip select, active LOW. Pull it LOW to send a command; the command runs when it goes HIGH again."),
      pn("SCK", 2, "sig_in", "SCK", "SPI clock. The chip works in SPI mode 0,0 or 1,1."),
      pn("SI", 3, "sig_in", "SI", "SPI data in (MOSI)."),
      pn("VSS", 4, "gnd", "VSS", "Ground."),
      pn("PA0", 5, "lead", "PA0", "End A of the resistive track. Resistance from A to B is 10 kOhm."),
      pn("PW0", 6, "lead", "PW0", "Wiper: the moving tap. Its position is set by the data byte (0 = B end, 255 = A end)."),
      pn("PB0", 7, "lead", "PB0", "End B of the resistive track."),
      pn("VDD", 8, "power", "VDD", "Supply, 2.7 to 5.5 V. Put a 100 nF capacitor from here to VSS, close to the chip.", accepts=[2.7, 5.5])],
     "MCP41010", "MCP", "A 256-step resistor ladder with a wiper that an SPI shift register sets.",
     [["Resistance", "10 kOhm (A to B)"], ["Steps", "256 taps (8-bit)"], ["Interface", "SPI, modes 0,0 and 1,1"], ["Supply", "2.7 to 5.5 V"], ["Package", "DIP-8"]],
     ["This is the single-pot MCP41XXX. The MCP42XXX (two pots, a SHDN pin) has the same pin style but different pinout.",
      "A write only takes effect if the frame is a multiple of 16 clock pulses. Send exactly two bytes per write with CS held low.",
      "The wiper is a resistance, not a voltage source. Use it into an analog input or a buffer, and keep the current through it small."],
     S("Microchip MCP41XXX/42XXX datasheet DS11195C (PDF)", MCHP + "11195c.pdf", "pin drawing (page 1), command byte and write command (page 17), SPI modes, supply range"),
     "Sweep the wiper", "sweep_mcp41010", """
// MCP41010 digital pot: sweep the wiper from 0 to 255 over SPI and read the wiper voltage on A0.
// Wiring: CS -> D10, SCK -> D13, SI -> D11, VSS -> GND, VDD -> 5V,
// PA0 -> 5V, PB0 -> GND, PW0 -> A0.
#include <SPI.h>

const int CS_PIN = 10;
const byte CMD_WRITE_POT0 = 0x11;   // command bits C1 C0 = 01 (write), P0 = 1 (potentiometer 0)

void writeWiper(byte value) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(CMD_WRITE_POT0);
  SPI.transfer(value);
  digitalWrite(CS_PIN, HIGH);       // the write takes effect when CS goes HIGH
  SPI.endTransaction();
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  for (int v = 0; v < 256; v += 8) {
    writeWiper(v);
    delay(20);
    Serial.print("wiper "); Serial.print(v);
    Serial.print("  A0 "); Serial.println(analogRead(A0));
  }
  delay(1000);
}
""", wiring=[W("CS", "D10"), W("SCK", "D13"), W("SI", "D11"), W("VSS", "GND_1"), W("VDD", "5V"),
             W("PA0", "5V"), W("PB0", "GND_2"), W("PW0", "A0")], interfaces=("SPI",))

# ------------------------------------------------------------------ MCP3208
chip("mcp3208", "MCP3208 12-bit ADC", "Eight 12-bit analog inputs read over SPI, so an Uno can read more sensors than its own analog pins.",
     [pn("CH0", 1, "analog", "CH0", "Analog input 0. Measured against AGND; keep it between AGND and VREF."),
      pn("CH1", 2, "analog", "CH1", "Analog input 1."),
      pn("CH2", 3, "analog", "CH2", "Analog input 2."),
      pn("CH3", 4, "analog", "CH3", "Analog input 3."),
      pn("CH4", 5, "analog", "CH4", "Analog input 4 (MCP3208 only)."),
      pn("CH5", 6, "analog", "CH5", "Analog input 5 (MCP3208 only)."),
      pn("CH6", 7, "analog", "CH6", "Analog input 6 (MCP3208 only)."),
      pn("CH7", 8, "analog", "CH7", "Analog input 7 (MCP3208 only)."),
      pn("DGND", 9, "gnd", "DGND", "Digital ground for the SPI logic."),
      pn("CS", 10, "sig_in", "CS/SHDN", "Chip select, active LOW. Pull it LOW to start a conversion, HIGH when done."),
      pn("DIN", 11, "sig_in", "DIN", "SPI data in (MOSI). Sends the start, mode and channel bits."),
      pn("DOUT", 12, "sig_out", "DOUT", "SPI data out (MISO). Sends the 12-bit result.", drives_v=5.0),
      pn("CLK", 13, "sig_in", "CLK", "SPI clock."),
      pn("AGND", 14, "gnd", "AGND", "Analog ground for the sampling circuit."),
      pn("VREF", 15, "sig_in", "VREF", "Reference. Full scale (4095) is VREF. Connect it to 5 V for a 0 to 5 V range."),
      pn("VDD", 16, "power", "VDD", "Supply, 2.7 to 5.5 V. Put a 100 nF capacitor from here to DGND, close to the chip.", accepts=[2.7, 5.5])],
     "MCP3208", "MCP", "A 12-bit successive-approximation converter with an 8-channel multiplexer and a sample-and-hold stage.",
     [["Resolution", "12 bits (0 to 4095)"], ["Channels", "8 single-ended"], ["Supply", "2.7 to 5.5 V"], ["Sampling", "100 ksps max at 5 V"], ["Interface", "SPI, modes 0,0 and 1,1"], ["Package", "DIP-16"]],
     ["The MCP3204 is the four-channel version in the same package; its pins 5 and 6 are unused, so do not expect CH4 and CH5 on it.",
      "Each read is a three-byte SPI frame. The 12 result bits start after a null bit, so skip it when you decode the bytes.",
      "Every input must stay between AGND and VREF. A voltage above VREF reads as full scale."],
     S("Microchip MCP3204/3208 datasheet DS21298E (PDF)", MCHP + "21298e.pdf", "pin drawing and package page 1, SPI frame format (page 19), resolution and sample rate"),
     "Read channel 0", "read_mcp3208", """
// MCP3208: read channel 0 over SPI and print the 12-bit value (0 to 4095) and the voltage.
// Wiring: CS -> D10, DIN -> D11 (MOSI), DOUT -> D12 (MISO), CLK -> D13,
// VDD and VREF -> 5V, DGND and AGND -> GND.
// To see values move, put a 10 kOhm potentiometer between 5V and GND, wiper on CH0.
#include <SPI.h>

const int CS_PIN = 10;

int readChannel(int ch) {
  byte b0 = 0x06 | ((ch >> 2) & 0x01);   // start bit, single-ended mode, channel bit D2
  byte b1 = (ch & 0x03) << 6;             // channel bits D1 D0
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(b0);
  byte r1 = SPI.transfer(b1);             // holds the null bit and the top four result bits
  byte r2 = SPI.transfer(0x00);           // the low eight result bits
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((r1 & 0x0F) << 8) | r2;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  int raw = readChannel(0);
  Serial.print("CH0 raw="); Serial.print(raw);
  Serial.print("  volts="); Serial.println(raw * 5.0 / 4095.0, 3);
  delay(250);
}
""", wiring=[W("CS", "D10"), W("DIN", "D11"), W("DOUT", "D12"), W("CLK", "D13"),
             W("VDD", "5V"), W("VREF", "5V", tie=True), W("DGND", "GND_1"), W("AGND", "GND_2")], interfaces=("ADC", "SPI"))

# ------------------------------------------------------------------ MCP4822
chip("mcp4822", "MCP4822 dual 12-bit DAC", "Two 12-bit analog outputs set over SPI, with an internal 2.048 V reference.",
     [pn("VDD", 1, "power", "VDD", "Supply, 2.7 to 5.5 V. Put a 100 nF capacitor from here to VSS, close to the chip.", accepts=[2.7, 5.5]),
      pn("CS", 2, "sig_in", "CS", "Chip select, active LOW. Hold it LOW while the 16-bit word is clocked in."),
      pn("SCK", 3, "sig_in", "SCK", "SPI clock, up to 20 MHz."),
      pn("SDI", 4, "sig_in", "SDI", "SPI data in (MOSI)."),
      pn("LDAC", 5, "sig_in", "LDAC", "Load DAC, active LOW. LOW moves the new value to the output at once; tie it LOW for immediate updates."),
      pn("VOUTB", 6, "sig_out", "VOUTB", "Output of DAC B.", drives_v=2.048),
      pn("VSS", 7, "gnd", "VSS", "Ground."),
      pn("VOUTA", 8, "sig_out", "VOUTA", "Output of DAC A. With gain 1x it runs from 0 V to 2.048 V.", drives_v=2.048)],
     "MCP4822", "MCP", "Two 12-bit resistor-string DACs with input latches and a 2.048 V internal reference.",
     [["Resolution", "12 bits, 2 channels"], ["Output range", "0 to 2.048 V (1x) or 0 to 4.096 V (2x)"], ["Reference", "internal 2.048 V"], ["Supply", "2.7 to 5.5 V"], ["Interface", "SPI up to 20 MHz"], ["Package", "DIP-8"]],
     ["With the gain bit at 1x the full scale is 2.048 V, not 5 V. Use 2x for 4.096 V, which is the most a 5 V supply can give.",
      "The outputs stay high-impedance after power-up until a write sets the SHDN bit (bit 12) to 1.",
      "Each write is one 16-bit word with CS held LOW for the whole word. Channel A is selected with bit 15 = 0, channel B with bit 15 = 1."],
     S("Microchip MCP4802/4812/4822 datasheet DS20002249B (PDF)", MCHP + "20002249B.pdf", "pin drawing (page 1), write register bits (page 22), LDAC (page 21), output range and supply"),
     "Ramp the output", "ramp_mcp4822", """
// MCP4822: ramp DAC A from 0 to full scale and read the output on A0.
// Wiring: CS -> D10, SCK -> D13, SDI -> D11, LDAC -> GND (immediate update), VDD -> 5V, VSS -> GND, VOUTA -> A0.
// Gain is 1x, so the output runs 0 V to 2.048 V and A0 reads about 0 to 418 counts.
#include <SPI.h>

const int CS_PIN = 10;

void writeDac(bool channelB, unsigned int code) {
  // Bit 15: channel (0 = A, 1 = B). Bit 14: don't care. Bit 13: GA (1 = 1x gain).
  // Bit 12: SHDN (1 = output active). Bits 11-0: the 12-bit code.
  unsigned int word = (channelB ? 0x8000 : 0x0000) | 0x3000 | (code & 0x0FFF);
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer16(word);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  for (unsigned int code = 0; code <= 4095; code += 128) {
    writeDac(false, code);
    delay(20);
    Serial.print("code "); Serial.print(code);
    Serial.print("  A0 "); Serial.println(analogRead(A0));
  }
  delay(1000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_1"), W("CS", "D10"), W("SCK", "D13"), W("SDI", "D11"),
             W("LDAC", "GND_2", tie=True), W("VOUTA", "A0")], interfaces=("DAC", "SPI"))

print("chips_2 batch written")
