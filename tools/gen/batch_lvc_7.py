"""Batch lvc_7: 74HCT logic in DIP-14 / DIP-16 / DIP-20 that is not on the site yet (TI CD74HCT / SN74HCT datasheets).

Pin numbers and names: the pin drawing ("Pin Configuration and Functions" / "Pinout", top view) of each TI datasheet,
rendered with PyMuPDF and read by eye, and checked against the 74HC part of the same function on the site
(components/74hc<n>): every pin position agrees. Function facts (for example the 280's even/odd outputs, the 4094's
serial order) come from the datasheet text. Supply: 4.5 V to 5.5 V (HCT).
Helpers (make_hct, sk_count, sk_monostable, sk_seq_latch) are in batch_lvc_6.py; switch and gate sketches in batch_lvc_4.py.
"""
from batch_lvc_6 import make_hct, sk_count, sk_monostable, sk_seq_latch
from batch_lvc_4 import sk_switch, sk_gate3

PARTS = []


def add(**kw):
    kw.setdefault("notes", "")
    kw.setdefault("texts", {})
    kw.setdefault("ties", {})
    kw.setdefault("used", {})
    PARTS.append(kw)


# ---------------------------------------------------------------- sketches local to this file
SK_153 = '''// 74HCT153 dual 4-to-1 multiplexer, section 1. S0 on D2 (pin 14), S1 on D3 (pin 2).
// 1I0..1I3 on D4..D7 (pins 6, 5, 4, 3), 1Y on D8 (pin 7). The sketch selects each input in turn.
// Section 2 has its enable (2E) tied HIGH (off); 1E is tied LOW (on).
const int S0_PIN = 2, S1_PIN = 3;
const int I_PIN[4] = {4, 5, 6, 7};
const int Y_PIN = 8;
const int PATTERN[4] = {1, 0, 1, 0};

void setup() {
  Serial.begin(9600);
  pinMode(S0_PIN, OUTPUT);
  pinMode(S1_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(I_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(S0_PIN, sel & 1);
    digitalWrite(S1_PIN, (sel >> 1) & 1);
    for (int i = 0; i < 4; i++) digitalWrite(I_PIN[i], PATTERN[i]);
    delay(5);
    int y = digitalRead(Y_PIN);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == PATTERN[sel] ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
'''

SK_367 = '''// 74HCT367 hex buffer, 3-state. Buffer 1 (1A on D2, 1Y on D3) and buffer 2 (2A on D4, 2Y on D5).
// OE1 and OE2 are tied LOW (enabled). The unused inputs 3A..6A are tied LOW.
// The sketch drives the two inputs with opposite levels and checks that each output follows its input.
const int A1_PIN = 2, Y1_PIN = 3, A2_PIN = 4, Y2_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(A1_PIN, OUTPUT);
  pinMode(Y1_PIN, INPUT);
  pinMode(A2_PIN, OUTPUT);
  pinMode(Y2_PIN, INPUT);
}

void loop() {
  for (int v = 0; v <= 1; v++) {
    digitalWrite(A1_PIN, v);
    digitalWrite(A2_PIN, !v);
    delay(5);
    int y1 = digitalRead(Y1_PIN), y2 = digitalRead(Y2_PIN);
    Serial.print("A1="); Serial.print(v); Serial.print(" -> Y1="); Serial.print(y1);
    Serial.print("   A2="); Serial.print(!v); Serial.print(" -> Y2="); Serial.print(y2);
    Serial.println((y1 == v && y2 == !v) ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
'''


SK_4094 = '''// 74HCT4094 8-bit shift-and-store register. DATA on D2, CP on D3, STROBE on D4, OE tied LOW (enabled).
// Q0..Q3 (pins 4 to 7) are read on D5..D8. The sketch shifts 0xA5 in, most significant bit first, then strobes it out.
// Q0 holds the last bit shifted in, so the low nibble 0101 (0x5) should read back.
const int DATA_PIN = 2, CP_PIN = 3, STROBE_PIN = 4;
const int Q_PIN[4] = {5, 6, 7, 8};

void setup() {
  Serial.begin(9600);
  pinMode(DATA_PIN, OUTPUT);
  pinMode(CP_PIN, OUTPUT);
  pinMode(STROBE_PIN, OUTPUT);
  digitalWrite(CP_PIN, LOW);
  digitalWrite(STROBE_PIN, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
}

void loop() {
  byte value = 0xA5;
  for (int bit = 7; bit >= 0; bit--) {
    digitalWrite(DATA_PIN, (value >> bit) & 1);
    digitalWrite(CP_PIN, HIGH);          // rising edge shifts one bit
    delay(2);
    digitalWrite(CP_PIN, LOW);
    delay(2);
  }
  digitalWrite(STROBE_PIN, HIGH);        // copy the shift register to the outputs
  delay(2);
  digitalWrite(STROBE_PIN, LOW);
  int low = 0;
  for (int i = 0; i < 4; i++) low |= digitalRead(Q_PIN[i]) << i;
  Serial.print("low nibble read back 0x"); Serial.print(low, HEX);
  Serial.println(low == 0x5 ? "  ok" : "  MISMATCH");
  delay(2000);
}
'''

SK_4511 = '''// 74HCT4511 BCD to 7-segment decoder/driver. D0..D3 on D2..D5 (D0 is the least significant bit).
// Segments a..g are read on D6..D12. LT and BL are tied HIGH (no lamp test, no blanking); LE is tied LOW (transparent).
// Segment outputs are active HIGH. The sketch shows digits 0 to 9 and checks the segment pattern for each.
const int BCD_PIN[4] = {2, 3, 4, 5};
const int SEG_PIN[7] = {6, 7, 8, 9, 10, 11, 12};     // a, b, c, d, e, f, g
const unsigned char SEG[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  for (int i = 0; i < 7; i++) pinMode(SEG_PIN[i], INPUT);
}

void loop() {
  for (int d = 0; d < 10; d++) {
    for (int i = 0; i < 4; i++) digitalWrite(BCD_PIN[i], (d >> i) & 1);
    delay(5);
    unsigned char mask = 0;
    for (int i = 0; i < 7; i++) mask |= digitalRead(SEG_PIN[i]) << i;
    Serial.print("digit "); Serial.print(d);
    Serial.print(" segments 0x"); Serial.print(mask, HEX);
    Serial.println(mask == SEG[d] ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
'''

SK_4052 = '''// 74HCT4052 dual 4-channel analog multiplexer, section A. COM (AN, pin 13) on D2 (driven).
// Channels A0..A3 (pins 12, 14, 15, 11) are read on D3, D6, D7, D8. S0 (pin 10) on D4, S1 (pin 9) on D5.
// E (pin 6) is tied LOW (enabled). The sketch selects each channel and checks that it follows COM.
const int COM_PIN = 2, S0_PIN = 4, S1_PIN = 5;
const int CH_PIN[4] = {3, 6, 7, 8};

void setup() {
  Serial.begin(9600);
  pinMode(COM_PIN, OUTPUT);
  pinMode(S0_PIN, OUTPUT);
  pinMode(S1_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(CH_PIN[i], INPUT);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(S0_PIN, sel & 1);
    digitalWrite(S1_PIN, (sel >> 1) & 1);
    for (int v = 0; v <= 1; v++) {
      digitalWrite(COM_PIN, v);
      delay(5);
      int got = digitalRead(CH_PIN[sel]);
      Serial.print("channel "); Serial.print(sel);
      Serial.print(" COM="); Serial.print(v);
      Serial.print(" -> "); Serial.print(got);
      Serial.println(got == v ? "  ok" : "  MISMATCH");
    }
  }
  delay(3000);
}
'''

SK_4053 = '''// 74HCT4053 triple SPDT analog switch, section A. COM AN (pin 14) on D2 (driven). A0 (pin 12) on D3, A1 (pin 13) on D5.
// S0 (pin 11) on D4 picks the channel: LOW = A0, HIGH = A1. E (pin 6) is tied LOW (enabled); S1 and S2 are tied LOW.
const int AN_PIN = 2, A0_PIN = 3, S0_PIN = 4, A1_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(AN_PIN, OUTPUT);
  pinMode(S0_PIN, OUTPUT);
  pinMode(A0_PIN, INPUT);
  pinMode(A1_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel <= 1; sel++) {
    digitalWrite(S0_PIN, sel);
    for (int v = 0; v <= 1; v++) {
      digitalWrite(AN_PIN, v);
      delay(5);
      int got = digitalRead(sel ? A1_PIN : A0_PIN);
      Serial.print(sel ? "S0=1 (A1)" : "S0=0 (A0)");
      Serial.print(" COM="); Serial.print(v);
      Serial.print(" -> "); Serial.print(got);
      Serial.println(got == v ? "  ok" : "  MISMATCH");
    }
  }
  delay(3000);
}
'''

SK_540 = '''// 74HCT540 octal inverting buffer, 3-state. A1..A4 on D2..D5, Y1..Y4 on D6..D9 (inverting).
// A5..A8 are driven LOW from D10..D13 so the inputs do not float. OE1 and OE2 are tied LOW (enabled).
const int A_PIN[4] = {2, 3, 4, 5};
const int Y_PIN[4] = {6, 7, 8, 9};
const int IDLE_PIN[4] = {10, 11, 12, 13};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(Y_PIN[i], INPUT);
    pinMode(IDLE_PIN[i], OUTPUT);
    digitalWrite(IDLE_PIN[i], LOW);
  }
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern += 5) {   // 0, 5, 10, 15
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (pattern >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(Y_PIN[i]) << i;
    int expected = (~pattern) & 0x0F;                  // inverting
    Serial.print("A="); Serial.print(pattern);
    Serial.print("  Y="); Serial.print(got);
    Serial.println(got == expected ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
'''

SK_4020 = '''// 74HCT4020 14-stage ripple counter. The count advances on each FALLING edge of CP (pin 10).
// CP on D2. Q1 (pin 9, divide by 2) is read on D3 and Q4 (pin 7, divide by 16) on D4. MR is tied LOW.
// Q2 and Q3 are not read. After 16 pulses Q4 changes once.
const int CP_PIN = 2, Q1_PIN = 3, Q4_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CP_PIN, OUTPUT);
  digitalWrite(CP_PIN, HIGH);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q4_PIN, INPUT);
}

void loop() {
  for (int k = 1; k <= 32; k++) {
    digitalWrite(CP_PIN, HIGH);
    delay(2);
    digitalWrite(CP_PIN, LOW);           // falling edge counts
    delay(2);
    Serial.print("pulse "); Serial.print(k);
    Serial.print("  Q1="); Serial.print(digitalRead(Q1_PIN));
    Serial.print("  Q4="); Serial.println(digitalRead(Q4_PIN));
  }
  delay(3000);
}
'''

SK_280 = '''// 74HCT280 9-bit parity generator/checker. Inputs I0..I8 on D2..D10 (pin 3 is not connected).
// SE (sum even, pin 5) on D11 is HIGH when an even number of inputs is HIGH; SO (sum odd, pin 6) on D12 is the opposite.
// The sketch raises 0, 1, 2 ... 9 inputs in turn and checks both outputs.
const int IN_PIN[9] = {2, 3, 4, 5, 6, 7, 8, 9, 10};
const int SE_PIN = 11, SO_PIN = 12;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 9; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(SE_PIN, INPUT);
  pinMode(SO_PIN, INPUT);
}

void loop() {
  for (int k = 0; k <= 9; k++) {
    for (int i = 0; i < 9; i++) digitalWrite(IN_PIN[i], i < k ? HIGH : LOW);
    delay(5);
    int se = digitalRead(SE_PIN), so = digitalRead(SO_PIN);
    int even = (k % 2 == 0);
    Serial.print(k); Serial.print(" inputs HIGH -> SE="); Serial.print(se);
    Serial.print(" SO="); Serial.print(so);
    Serial.println((se == even && so == !even) ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
'''


# ---------------------------------------------------------------- the parts
add(cid="74hct153", name="74HCT153 dual 4-to-1 data selector/multiplexer (DIP-16)", label="74HCT153", sub="TI CD74HCT153", pdf="cd74hct153.pdf",
    tokens="1E:in S1:in 1I3:in 1I2:in 1I1:in 1I0:in 1Y:out GND:gnd 2Y:out 2I0:in 2I1:in 2I2:in 2I3:in S0:in 2E:in VCC:vcc",
    used={"S0": "D2", "S1": "D3", "1I0": "D4", "1I1": "D5", "1I2": "D6", "1I3": "D7", "1Y": "D8"},
    ties={"1E": "L", "2E": "H", "2I0": "L", "2I1": "L", "2I2": "L", "2I3": "L"},
    texts={"S0": "Select bit 0 (least significant). It is pin 14, shared by both sections.", "S1": "Select bit 1 (most significant). Shared by both sections.",
           "1E": "Enable section 1, active LOW. LOW lets 1Y follow the selected input; HIGH forces 1Y LOW.", "2E": "Enable section 2, active LOW."},
    summary="Two independent 4-to-1 multiplexers that share the two select lines. Each has an active-LOW enable.",
    specs=[["Select", "S1 S0 choose I0 (00) to I3 (11)"], ["Enable", "1E and 2E active LOW"]],
    gotchas=["Pin order: 1E 1, S1 2, 1I3 3, 1I2 4, 1I1 5, 1I0 6, 1Y 7, GND 8, 2Y 9, 2I0 10, 2I1 11, 2I2 12, 2I3 13, S0 14, 2E 15, VCC 16.",
             "S0 is pin 14 and S1 is pin 2: the select bits are not next to each other on the package.",
             "Section 2 is disabled (2E tied HIGH) and its inputs are tied LOW so they do not float."],
    inside="Two 4-to-1 multiplexer stages with a shared select decoder.",
    sketch_name="test_74hct153", sketch=SK_153,
    title="Select one of four inputs", used_for="pin drawing (Pinout, top view), function table (E, S1, S0, Y)")

add(cid="74hct367", name="74HCT367 hex buffer with 3-state outputs (DIP-16)", label="74HCT367", sub="TI CD74HCT367", pdf="cd74hct367.pdf",
    tokens="OE1:in 1A:in 1Y:out 2A:in 2Y:out 3A:in 3Y:out GND:gnd 4Y:out 4A:in 5Y:out 5A:in 6Y:out 6A:in OE2:in VCC:vcc",
    used={"1A": "D2", "1Y": "D3", "2A": "D4", "2Y": "D5"}, ties={"OE1": "L", "OE2": "L", "3A": "L", "4A": "L", "5A": "L", "6A": "L"},
    texts={"OE1": "Output enable 1, active LOW. LOW enables its group of outputs; HIGH puts them in high impedance.",
           "OE2": "Output enable 2, active LOW. LOW enables its group of outputs; HIGH puts them in high impedance."},
    summary="Six non-inverting buffers with 3-state outputs in two enable groups. Each output follows its input when its group is enabled.",
    specs=[["Function", "Y = A (non-inverting)"], ["Enable", "OE1 and OE2 active LOW"]],
    gotchas=["Pin order: OE1 1, 1A 2, 1Y 3, 2A 4, 2Y 5, 3A 6, 3Y 7, GND 8, 4Y 9, 4A 10, 5Y 11, 5A 12, 6Y 13, 6A 14, OE2 15, VCC 16.",
             "The HCT367 is non-inverting; the HCT368 has the same pinout with inverted outputs.",
             "Unused inputs 3A to 6A are tied LOW so they do not float."],
    inside="Six buffers with 3-state outputs and two active-LOW enables.",
    sketch_name="test_74hct367", sketch=SK_367,
    title="Test two buffers", used_for="pin drawing (Pinout, top view), function table (OE, A, Y)")

add(cid="74hct393", name="74HCT393 dual 4-bit binary counter (DIP-14)", label="74HCT393", sub="TI CD74HCT393", pdf="cd74hct393.pdf",
    tokens="1CPN:in 1MR:in 1Q0:out 1Q1:out 1Q2:out 1Q3:out GND:gnd 2Q3:out 2Q2:out 2Q1:out 2Q0:out 2MR:in 2CPN:in VCC:vcc",
    used={"1CPN": "D2", "1Q0": "D3", "1Q1": "D4", "1Q2": "D5", "1Q3": "D6"}, ties={"1MR": "L", "2MR": "L", "2CPN": "H"},
    texts={"1CPN": "Clock 1, active on the falling edge (drawn with an overbar). The count goes up when this input goes LOW.",
           "1MR": "Master reset for counter 1, active HIGH. Tie LOW to count.", "2CPN": "Clock 2, falling edge. Tie HIGH when the counter is not used.",
           "1Q0": "Counter 1, bit 0 (least significant)."},
    summary="Two independent 4-bit binary ripple counters in one 14-pin package. Each counts on the falling edge of its clock.",
    specs=[["Clock", "falling edge (1CP-bar, 2CP-bar)"], ["Reset", "MR active HIGH"]],
    gotchas=["Each counter counts on the falling edge of its clock. A rising edge does nothing.",
             "Pin 1 is clock 1 and pin 13 is clock 2; the second counter's outputs are on pins 8 to 11, in reverse order.",
             "Counter 2 is idle here: its clock is tied HIGH."],
    inside="Two 4-stage ripple counters.",
    sketch_name="test_74hct393", sketch=sk_count("74HCT393 counter 1", "Counts falling edges on 1CP; the 4 bits are read LSB first.", [3, 4, 5, 6], 2, "falling", 16),
    title="Count falling edges", used_for="pin drawing (Pinout, top view), function (ripple counter, falling-edge clock)")

add(cid="74hct4040", name="74HCT4040 12-stage binary ripple counter (DIP-16)", label="74HCT4040", sub="TI CD74HCT4040", pdf="cd74hct4040.pdf",
    tokens="Q12:out Q6:out Q5:out Q7:out Q4:out Q3:out Q2:out GND:gnd Q1:out CP:in MR:in Q9:out Q8:out Q10:out Q11:out VCC:vcc",
    used={"CP": "D2", "Q1": "D3", "Q2": "D4", "Q3": "D5", "Q4": "D6"}, ties={"MR": "L"},
    texts={"CP": "Clock. The count advances on the falling edge of CP (HIGH to LOW).", "MR": "Master reset, active HIGH. Tie LOW to count.",
           "Q1": "Output of stage 1 (divide by 2). It is the least significant bit of the count."},
    summary="A 12-stage binary ripple counter. Each stage divides the clock by two, so Q1 is the first output and Q12 divides by 4096.",
    specs=[["Clock", "falling edge of CP"], ["Reset", "MR active HIGH"]],
    gotchas=["Counts on the FALLING edge of CP. A HIGH to LOW transition moves the count on by one.",
             "Pin 9 is Q1 (the least significant bit). Pins 5, 6, 7 are Q4, Q3, Q2 in that order, so do not read them in pin order.",
             "The ripple outputs settle a little after each clock edge; read them after a short delay, as the sketch does."],
    inside="Twelve toggle flip-flops in a ripple chain.",
    sketch_name="test_74hct4040", sketch=sk_count("74HCT4040 counter", "Counts falling edges on CP; Q1..Q4 are read LSB first (Q1 = bit 0).", [3, 4, 5, 6], 2, "falling", 16),
    title="Count falling edges", used_for="pin drawing (Pinout, top view), function (ripple counter, falling-edge clock)")

add(cid="74hct4066", name="74HCT4066 quad bilateral analog switch (DIP-14)", label="74HCT4066", sub="TI CD74HCT4066", pdf="cd74hct4066.pdf",
    tokens="1Y:an 1Z:an 2Z:an 2Y:an 2E:in 3E:in GND:gnd 3Y:an 3Z:an 4Z:an 4Y:an 4E:in 1E:in VCC:vcc",
    used={"1Y": "D2", "1Z": "D3", "1E": "D4"}, ties={"2E": "L", "3E": "L", "4E": "L"},
    texts={"1E": "Control for switch 1. HIGH turns it ON, LOW turns it OFF.", "1Y": "Switch 1 terminal Y (bidirectional).", "1Z": "Switch 1 terminal Z (bidirectional).",
           "2E": "Control for switch 2. Tied LOW (off) here.", "3E": "Control for switch 3. Tied LOW (off) here.", "4E": "Control for switch 4. Tied LOW (off) here."},
    summary="Four independent bilateral switches, each with an active-HIGH control. The HCT version runs from 5 V.",
    specs=[["Switch I/O voltage", "0 V to VCC (datasheet)"], ["Control", "active HIGH (E)"]],
    gotchas=["The control is named E on this datasheet: HIGH turns a switch ON. Switch 1 is pins 1, 2 and 13 (Z, Y and E).",
             "Pin order: 1Y 1, 1Z 2, 2Z 3, 2Y 4, 2E 5, 3E 6, GND 7, 3Y 8, 3Z 9, 4Z 10, 4Y 11, 4E 12, 1E 13, VCC 14.",
             "The other three switches are off (their controls are tied LOW)."],
    inside="Four CMOS transmission gates with their own control inputs.",
    sketch_name="test_74hct4066", sketch=sk_switch("74HCT4066 analog switch", "Turns switch 1 ON and checks that the Z terminal follows Y."),
    title="Pass a signal through a switch", used_for="pin drawing (Pinout, top view), function table (E), Recommended Operating Conditions (VCC 4.5 V to 5.5 V)")

add(cid="74hct4094", name="74HCT4094 8-bit shift-and-store register with 3-state outputs (DIP-16)", label="74HCT4094", sub="TI CD74HCT4094", pdf="cd74hct4094.pdf",
    tokens="STROBE:in DATA:in CP:in Q0:out Q1:out Q2:out Q3:out GND:gnd QS1:out QS2:out Q7:out Q6:out Q5:out Q4:out OE:in VCC:vcc",
    used={"DATA": "D2", "CP": "D3", "STROBE": "D4", "Q0": "D5", "Q1": "D6", "Q2": "D7", "Q3": "D8"}, ties={"OE": "L"},
    texts={"STROBE": "Strobe. HIGH copies the shift register to the output latches.", "CP": "Shift clock. Each rising edge shifts one bit in.",
           "DATA": "Serial data input.", "QS1": "Serial output 1 (the last stage, for chaining).", "QS2": "Serial output 2 (for chaining)."},
    summary="An 8-bit serial-in, parallel-out shift register with a storage latch and 3-state outputs (the 'shift-and-store' type).",
    specs=[["Clock", "rising edge on CP shifts the register"], ["Output enable", "OE active HIGH (tied LOW here)"]],
    gotchas=["Pin order: STROBE 1, DATA 2, CP 3, Q0 4, Q1 5, Q2 6, Q3 7, GND 8, QS1 9, QS2 10, Q7 11, Q6 12, Q5 13, Q4 14, OE 15, VCC 16.",
             "Data enters on DATA and the first bit shifted in ends at Q7. Shift the most significant bit first.",
             "The outputs show the latch, not the shift register, so the STROBE pulse is needed after each byte."],
    inside="Eight shift stages, eight storage latches and 3-state output buffers.",
    sketch_name="test_74hct4094", sketch=SK_4094,
    title="Shift a byte in and strobe it out", used_for="pin drawing (Pinout, top view), function table (STROBE, CP, OE)")

add(cid="74hct4511", name="74HCT4511 BCD to 7-segment latch/decoder/driver (DIP-16)", label="74HCT4511", sub="TI CD74HCT4511", pdf="cd74hct4511.pdf",
    tokens="D1:in D2:in LT:in BL:in LE:in D3:in D0:in GND:gnd SEG_E:out SEG_D:out SEG_C:out SEG_B:out SEG_A:out SEG_G:out SEG_F:out VCC:vcc",
    used={"D0": "D2", "D1": "D3", "D2": "D4", "D3": "D5", "SEG_A": "D6", "SEG_B": "D7", "SEG_C": "D8", "SEG_D": "D9", "SEG_E": "D10", "SEG_F": "D11", "SEG_G": "D12"},
    ties={"LT": "H", "BL": "H", "LE": "L"},
    texts={"LT": "Lamp test, active LOW. Tie HIGH for normal operation.", "BL": "Blanking, active LOW. Tie HIGH so the segments are not blanked.",
           "LE": "Latch enable, active HIGH. Tie LOW so the outputs follow the BCD inputs.",
           "SEG_A": "Segment a output. Active HIGH: HIGH lights the segment.", "D0": "BCD bit 0 (least significant)."},
    summary="Takes a 4-bit BCD number and drives a common-cathode 7-segment LED display with active-HIGH segment outputs.",
    specs=[["Outputs", "7 segment outputs, active HIGH"], ["Inputs", "BCD D0 to D3; LT, BL and LE control the display"]],
    gotchas=["Put a current-limiting resistor on every segment output (for example 220 Ohm). The model does not show the resistors.",
             "Pins 1 and 2 are D1 and D2, pins 6 and 7 are D3 and D0: the BCD bits are not in pin order.",
             "Use a common-CATHODE display. The outputs are HIGH to light a segment."],
    inside="A BCD-to-7-segment decoder, a latch and segment output drivers.",
    sketch_name="test_74hct4511", sketch=SK_4511,
    title="Show the digits 0 to 9", used_for="pin drawing (Pinout, top view), function (BCD to 7-segment truth table)")

add(cid="74hct4052", name="74HCT4052 dual 4-channel analog multiplexer/demultiplexer (DIP-16)", label="74HCT4052", sub="TI CD74HCT4052", pdf="cd74hct4052.pdf",
    tokens="B0:io B2:io BN:io B3:io B1:io E:in VEE:gnd GND:gnd S1:in S0:in A3:io A0:io AN:io A1:io A2:io VCC:vcc",
    used={"AN": "D2", "A0": "D3", "S0": "D4", "S1": "D5", "A1": "D6", "A2": "D7", "A3": "D8", "VEE": "GND_1"}, ties={"E": "L"},
    texts={"E": "Enable, active LOW. LOW connects the selected channel; HIGH turns all switches off.", "AN": "Common terminal of section A (COM OUT/IN).",
           "A0": "Section A, channel 0.", "S0": "Select bit 0 for both sections (least significant).", "VEE": "Negative supply for analog signals below 0 V. Tie to GND for 0 V to VCC operation."},
    summary="Two independent 4-channel analog multiplexers with shared select lines and an active-LOW enable. Only section A is used here.",
    specs=[["Select", "S1 S0 choose the channel (00 to 11)"], ["Enable", "E active LOW"]],
    gotchas=["Pin order: B0 1, B2 2, BN 3, B3 4, B1 5, E 6, VEE 7, GND 8, S1 9, S0 10, A3 11, A0 12, AN 13, A1 14, A2 15, VCC 16.",
             "AN (pin 13) is the common terminal of section A. The channels A0 to A3 are on pins 12, 14, 15 and 11.",
             "Section B is not wired. Its terminals are left open."],
    inside="Two 4-channel analog switch arrays with a shared 2-bit select decoder.",
    sketch_name="test_74hct4052", sketch=SK_4052,
    title="Select an analog channel", used_for="pin drawing (Figure 4-2, top view), function table (E, S1, S0)")

add(cid="74hct540", name="74HCT540 octal inverting buffer/line driver, 3-state (DIP-20)", label="74HCT540", sub="TI SN74HCT540", pdf="sn74hct540.pdf",
    tokens="OE1:in A1:in A2:in A3:in A4:in A5:in A6:in A7:in A8:in GND:gnd Y8:out Y7:out Y6:out Y5:out Y4:out Y3:out Y2:out Y1:out OE2:in VCC:vcc",
    used={"A1": "D2", "A2": "D3", "A3": "D4", "A4": "D5", "Y1": "D6", "Y2": "D7", "Y3": "D8", "Y4": "D9", "A5": "D10", "A6": "D11", "A7": "D12", "A8": "D13"},
    ties={"OE1": "L", "OE2": "L"},
    texts={"OE1": "Output enable 1, active LOW. HIGH puts Y1 to Y4 in high impedance.", "OE2": "Output enable 2, active LOW. HIGH puts Y5 to Y8 in high impedance.",
           "A5": "Input A5. Driven LOW from D10 in this wiring so it does not float."},
    summary="Eight inverting buffers with 3-state outputs in two enable groups. Y is the inverse of A.",
    specs=[["Function", "Y = NOT A (inverting)"], ["Enable", "OE1 and OE2 active LOW"]],
    gotchas=["The outputs are inverted: an input of 1 gives an output of 0. The sketch checks for NOT A.",
             "Pin order: OE1 1, A1 2 ... A8 9, GND 10, Y8 11 ... Y1 18, OE2 19, VCC 20. The outputs are numbered from the far side.",
             "A5 to A8 are driven LOW from D10 to D13 so they never float."],
    inside="Eight inverting buffer stages with 3-state outputs and two active-LOW enables.",
    sketch_name="test_74hct540", sketch=SK_540,
    title="Test an inverting buffer", used_for="pin drawing (Pinout, top view), function table (OE1, OE2, A, Y)")

add(cid="74hct573", name="74HCT573 octal transparent latch, 3-state (DIP-20)", label="74HCT573", sub="TI SN74HCT573", pdf="sn74hct573.pdf",
    tokens="OE:in 1D:in 2D:in 3D:in 4D:in 5D:in 6D:in 7D:in 8D:in GND:gnd LE:in 8Q:out 7Q:out 6Q:out 5Q:out 4Q:out 3Q:out 2Q:out 1Q:out VCC:vcc",
    used={"LE": "D2", "1D": "D3", "2D": "D4", "1Q": "D5", "2Q": "D6"},
    ties={"OE": "L", "3D": "L", "4D": "L", "5D": "L", "6D": "L", "7D": "L", "8D": "L"},
    texts={"OE": "Output enable, active LOW. Tie LOW to drive the outputs.", "LE": "Latch enable. While HIGH the outputs follow D; when it goes LOW they hold.",
           "1D": "Data input, channel 1."},
    summary="Eight transparent latches with 3-state outputs. While LE is HIGH each Q follows its D; when LE goes LOW the value is held.",
    specs=[["Latch enable", "LE HIGH: transparent; LE LOW: holds"], ["Output enable", "OE active LOW"]],
    gotchas=["Pin order: OE 1, 1D 2 ... 8D 9, GND 10, LE 11, 8Q 12 ... 1Q 19, VCC 20. The outputs run from pin 19 (1Q) down to pin 12 (8Q).",
             "A latch follows its input while LE is HIGH, unlike a flip-flop, which only samples on the edge.",
             "Channels 3 to 8 have their D inputs tied LOW so they do not float."],
    inside="Eight D latches with a common enable and 3-state output buffers.",
    sketch_name="test_74hct573", sketch=sk_seq_latch("74HCT573 latch", "Shows the latch following D while LE is HIGH, then holding."),
    title="Latch a value and change the input", used_for="pin drawing (Pinout, top view), function table (OE, LE, D)")

add(cid="74hct4020", name="74HCT4020 14-stage binary ripple counter (DIP-16)", label="74HCT4020", sub="TI CD74HCT4020", pdf="cd74hct4020.pdf",
    tokens="Q12:out Q13:out Q14:out Q6:out Q5:out Q7:out Q4:out GND:gnd Q1:out CP:in MR:in Q9:out Q8:out Q10:out Q11:out VCC:vcc",
    used={"CP": "D2", "Q1": "D3", "Q4": "D4"}, ties={"MR": "L"},
    texts={"CP": "Clock. The count advances on the falling edge of CP (drawn with an overbar).", "MR": "Master reset, active HIGH. Tie LOW to count.",
           "Q1": "Stage 1 output (divide by 2, the least significant bit)."},
    summary="A 14-stage binary ripple counter. Each stage divides by two; Q4 divides the clock by 16 and Q14 by 16384.",
    specs=[["Clock", "falling edge of CP"], ["Reset", "MR active HIGH"]],
    gotchas=["The count advances on the falling edge of CP. Pin 10 is the clock.",
             "Pin 9 is Q1 (the first stage) and pin 7 is Q4. Q2 and Q3 are not wired here.",
             "The ripple outputs settle after each clock edge; the sketch waits before it reads them."],
    inside="Fourteen toggle flip-flops in a ripple chain.",
    sketch_name="test_74hct4020", sketch=SK_4020,
    title="Count with a ripple counter", used_for="pin drawing (Pinout, top view), function (ripple counter, falling-edge clock)")

add(cid="74hct4024", name="74HCT4024 7-stage binary ripple counter (DIP-14)", label="74HCT4024", sub="TI CD74HCT4024", pdf="cd74hct4024.pdf",
    tokens="CP:in MR:in Q7:out Q6:out Q5:out Q4:out GND:gnd NC8:nc Q3:out NC10:nc Q2:out Q1:out NC13:nc VCC:vcc",
    used={"CP": "D2", "Q1": "D3", "Q2": "D4", "Q3": "D5", "Q4": "D6"}, ties={"MR": "L"},
    texts={"CP": "Clock. The count advances on the falling edge of CP.", "MR": "Master reset, active HIGH. Tie LOW to count.",
           "Q1": "Stage 1 output (divide by 2, the least significant bit)."},
    summary="A 7-stage binary ripple counter in a 14-pin package. Each stage divides by two; Q7 divides the clock by 128.",
    specs=[["Clock", "falling edge of CP"], ["Reset", "MR active HIGH"]],
    gotchas=["Pin order: CP 1, MR 2, Q7 3, Q6 4, Q5 5, Q4 6, GND 7, NC 8, Q3 9, NC 10, Q2 11, Q1 12, NC 13, VCC 14. Pins 8, 10 and 13 are not connected.",
             "Q1 is on pin 12, not pin 3. Read the bits in order of their weight (Q1 = bit 0).",
             "The count advances on the falling edge of CP."],
    inside="Seven toggle flip-flops in a ripple chain.",
    sketch_name="test_74hct4024", sketch=sk_count("74HCT4024 counter", "Counts falling edges on CP; Q1..Q4 are read LSB first (Q1 = bit 0).", [3, 4, 5, 6], 2, "falling", 16),
    title="Count falling edges", used_for="pin drawing (Pinout, top view), function (ripple counter, falling-edge clock)")

add(cid="74hct280", name="74HCT280 9-bit odd/even parity generator/checker (DIP-14)", label="74HCT280", sub="TI CD74HCT280", pdf="cd74hct280.pdf",
    tokens="I6:in I7:in NC3:nc I8:in SE:out SO:out GND:gnd I0:in I1:in I2:in I3:in I4:in I5:in VCC:vcc",
    used={"I0": "D2", "I1": "D3", "I2": "D4", "I3": "D5", "I4": "D6", "I5": "D7", "I6": "D8", "I7": "D9", "I8": "D10", "SE": "D11", "SO": "D12"},
    texts={"SE": "Sum even output. HIGH when an even number of the nine data inputs is HIGH.",
           "SO": "Sum odd output. HIGH when an odd number of the nine data inputs is HIGH.", "I8": "Data input 8 (the ninth bit)."},
    summary="Checks or makes parity for a 9-bit word. Two outputs give the parity: SE is HIGH for even parity and SO is HIGH for odd.",
    specs=[["Inputs", "9 data inputs (I0 to I8)"], ["Outputs", "SE (even) and SO (odd)"]],
    gotchas=["SE (pin 5) is HIGH when an even number of inputs is HIGH; SO (pin 6) is HIGH when an odd number is HIGH. They are always opposite.",
             "Pin 3 is not connected. Pins 1, 2 and 4 are I6, I7 and I8; the other inputs follow in pin order.",
             "For words longer than nine bits, tie SE of one chip to an input of another, as the datasheet describes."],
    inside="A tree of exclusive-OR stages that gives the parity of the nine inputs.",
    sketch_name="test_74hct280", sketch=SK_280,
    title="Check parity of nine bits", used_for="pin drawing (Pinout, top view), function (SE and SO definitions in the description)")

add(cid="74hct4520", name="74HCT4520 dual 4-bit binary counter (DIP-16)", label="74HCT4520", sub="TI CD74HCT4520", pdf="cd74hct4520.pdf",
    tokens="1CP:in 1E:in 1Q0:out 1Q1:out 1Q2:out 1Q3:out 1MR:in GND:gnd 2CP:in 2E:in 2Q0:out 2Q1:out 2Q2:out 2Q3:out 2MR:in VCC:vcc",
    used={"1CP": "D2", "1Q0": "D3", "1Q1": "D4", "1Q2": "D5", "1Q3": "D6"},
    ties={"1E": "H", "1MR": "L", "2CP": "L", "2E": "L", "2MR": "L"},
    texts={"1CP": "Clock 1. With E HIGH the count advances on each rising edge of CP.", "1E": "Enable 1. HIGH lets the clock count.",
           "1MR": "Master reset for counter 1, active HIGH. Tie LOW to count.", "1Q0": "Counter 1, bit 0 (least significant)."},
    summary="Two independent 4-bit binary counters in one 16-pin package. Each counts on the rising edge of its clock while its enable is HIGH.",
    specs=[["Clock", "rising edge of CP with E HIGH"], ["Reset", "MR active HIGH"]],
    gotchas=["Pin order: 1CP 1, 1E 2, 1Q0 3, 1Q1 4, 1Q2 5, 1Q3 6, 1MR 7, GND 8, 2CP 9, 2E 10, 2Q0 11, 2Q1 12, 2Q2 13, 2Q3 14, 2MR 15, VCC 16.",
             "Counter 1 counts while 1E is HIGH; counter 2 is idle here (its clock and enable are tied LOW).",
             "The counter is clocked from the rising edge of CP, unlike the 4040 or 4020 ripple counters."],
    inside="Two 4-stage synchronous counters with enable logic.",
    sketch_name="test_74hct4520", sketch=sk_count("74HCT4520 counter 1", "Counts rising edges on 1CP (1E HIGH); the 4 bits are read LSB first.", [3, 4, 5, 6], 2, "rising", 16),
    title="Count rising edges", used_for="pin drawing (Pinout, top view), function (CP and E clock definition)")

add(cid="74hct4075", name="74HCT4075 triple 3-input OR gate (DIP-14)", label="74HCT4075", sub="TI CD74HCT4075", pdf="cd74hct4075.pdf",
    tokens="2A:in 2B:in 1A:in 1B:in 1C:in 1Y:out GND:gnd 2C:in 2Y:out 3Y:out 3A:in 3B:in 3C:in VCC:vcc",
    used={"1A": "D2", "1B": "D3", "1C": "D4", "1Y": "D5"}, ties={"2A": "L", "2B": "L", "2C": "L", "3A": "L", "3B": "L", "3C": "L"},
    texts={"1A": "Gate 1, input A.", "1B": "Gate 1, input B.", "1C": "Gate 1, input C.", "1Y": "Gate 1, output Y."},
    summary="Three 3-input OR gates in the HCT family. The output is HIGH when any of its three inputs is HIGH.",
    specs=[["Function", "Y = A OR B OR C, each gate"]],
    gotchas=["Pin order is not in gate order: gate 2 uses pins 1, 2 and 8 (inputs) and 9 (output); gate 1 uses pins 3, 4, 5 and 6.",
             "Unused inputs are tied LOW, which is neutral for an OR gate."],
    inside="Three 3-input OR gates sharing VCC and GND.",
    sketch_name="test_74hct4075", sketch=sk_gate3("74HCT4075 3-input OR", "A on D2, B on D3, C on D4, Y on D5.", "a || b || c"),
    title="Test a 3-input OR gate", used_for="pin drawing (Pinout, top view), function (Y = A + B + C)")

add(cid="74hct4316", name="74HCT4316 quad bilateral analog switch (DIP-16)", label="74HCT4316", sub="TI CD74HCT4316", pdf="cd74hct4316.pdf",
    tokens="1Z:an 1Y:an 2Y:an 2Z:an 2S:in 3S:in E:in GND:gnd VEE:gnd 3Z:an 3Y:an 4Y:an 4Z:an 4S:in 1S:in VCC:vcc",
    used={"1Y": "D2", "1Z": "D3", "1S": "D4", "VEE": "GND_1"}, ties={"E": "L", "2S": "L", "3S": "L", "4S": "L"},
    texts={"E": "Enable, active LOW. HIGH disables all four switches.", "1S": "Control for switch 1. HIGH turns it ON.",
           "VEE": "Negative supply for analog signals. Tie to GND for 0 V to VCC operation.", "1Y": "Switch 1 terminal Y.", "1Z": "Switch 1 terminal Z."},
    summary="Four independent bilateral analog switches with active-HIGH controls (S) and an active-LOW enable (E). It has a VEE pin for negative analog swings.",
    specs=[["Switch I/O", "VEE to VCC (datasheet; here 0 V to VCC)"], ["Control", "S HIGH = ON; E LOW = enabled"]],
    gotchas=["Pin order: 1Z 1, 1Y 2, 2Y 3, 2Z 4, 2S 5, 3S 6, E 7, GND 8, VEE 9, 3Z 10, 3Y 11, 4Y 12, 4Z 13, 4S 14, 1S 15, VCC 16.",
             "The enable E (pin 7) is active LOW: tie it LOW to turn the switches on at all. The sketch ties it LOW.",
             "VEE (pin 9) is tied to GND for 0 V to VCC operation. The switch terminals must stay between VEE and VCC."],
    inside="Four CMOS transmission gates with control inputs and a shared enable.",
    sketch_name="test_74hct4316", sketch=sk_switch("74HCT4316 analog switch", "Turns switch 1 ON and checks that Z follows Y."),
    title="Pass a signal through a switch", used_for="pin drawing (Pinout, top view), function table (E, S), VEE description")

add(cid="74hct4053", name="74HCT4053 triple SPDT analog switch (DIP-16)", label="74HCT4053", sub="TI CD74HCT4053", pdf="cd74hct4053.pdf",
    tokens="B1:an B0:an C1:an CN:an C0:an E:in VEE:gnd GND:gnd S2:in S1:in S0:in A0:an A1:an AN:an BN:an VCC:vcc",
    used={"AN": "D2", "A0": "D3", "S0": "D4", "A1": "D5", "VEE": "GND_1"}, ties={"E": "L", "S1": "L", "S2": "L"},
    texts={"E": "Enable, active LOW. LOW lets the selected channels connect.", "S0": "Select for switch A: LOW = A0, HIGH = A1.",
           "AN": "Common terminal of switch A (COM OUT/IN).", "VEE": "Negative supply for analog signals. Tie to GND for 0 V to VCC operation."},
    summary="Three independent single-pole double-throw analog switches. Each switch has its own select line (S0 for A, S1 for B, S2 for C).",
    specs=[["Select", "S0 picks the channel of switch A"], ["Enable", "E active LOW"]],
    gotchas=["Pin order: B1 1, B0 2, C1 3, CN 4, C0 5, E 6, VEE 7, GND 8, S2 9, S1 10, S0 11, A0 12, A1 13, AN 14, BN 15, VCC 16.",
             "Switch A is the pins AN (14), A0 (12) and A1 (13). Switches B and C are not wired.",
             "VEE (pin 7) is tied to GND for 0 V to VCC operation."],
    inside="Three SPDT CMOS switches with a shared enable.",
    sketch_name="test_74hct4053", sketch=SK_4053,
    title="Switch an analog signal between two channels", used_for="pin drawing (Figure 4-3, top view), function table (E, S0)")

add(cid="74hct221", name="74HCT221 dual monostable multivibrator with reset (DIP-16)", label="74HCT221", sub="TI CD74HCT221", pdf="cd74hct221.pdf",
    tokens="1AN:in 1B:in 1RN:in 1QN:out 2Q:out 2CX:an 2RCX:an GND:gnd 2AN:in 2B:in 2RN:in 2QN:out 1Q:out 1CX:an 1RCX:an VCC:vcc",
    used={"1AN": "D2", "1Q": "D3"}, ties={"1B": "H", "1RN": "H", "2AN": "H", "2B": "L", "2RN": "H"},
    texts={"1AN": "Trigger 1, active LOW (falling edge starts the pulse when B is HIGH).", "1CX": "Timing capacitor node 1 (external C between this pin and pin 15).",
           "1RCX": "Timing resistor and capacitor node 1 (external R to VCC, C to pin 14).", "1RN": "Reset 1, active LOW. Tie HIGH to let the pulse run."},
    summary="Two monostable multivibrators with reset. Each makes a pulse whose length is set by an external resistor and capacitor. Only the first one is used here.",
    specs=[["Trigger", "A active LOW (falling edge), B active HIGH"], ["Timing", "external R and C on the Cx and Rx/Cx pins"]],
    gotchas=["The pulse length is set by the external R and C on pins 14 and 15, which this model does not show. Fit them before you run the sketch.",
             "Tie B (pin 2) HIGH for the falling-edge trigger on A, or the one-shot never fires.",
             "Pin order is the same as the 74HCT123 monostable; the 221 has a different internal circuit and a different timing range."],
    inside="Two monostable cells with external timing pins and reset inputs.",
    sketch_name="test_74hct221", sketch=sk_monostable("74HCT221 one-shot", "Measures the HIGH pulse that one falling edge makes."),
    title="Time a one-shot pulse", used_for="pin drawing (Pinout, top view), function table (A, B, R inputs), timing description (Rx, Cx)")


# ---------------------------------------------------------------- emit
if __name__ == "__main__":
    for c in PARTS:
        make_hct(c)
    print("emitted", len(PARTS))
