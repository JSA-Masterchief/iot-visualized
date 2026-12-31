"""Batch lvc_5: 74LV parts not on the site yet (SOIC-16 D and SOIC-20W DW packages).

Pin numbers and names: the "Pin Functions" table of each TI datasheet (https://www.ti.com/lit/ds/symlink/<part>.pdf,
SN74LV<part>A), read from the downloaded PDF text. Each table has one NO. column for the SOIC/SO package.
Supply: Recommended Operating Conditions, 2 V to 5.5 V (all parts here). Functions: the function tables.
Skipped from this family (see the report): 74LV164 (the table has two pins labelled 11 and no QH' output on this
package, so the pin list cannot be confirmed) and 74LV574 (the table describes pin 1 as "Clear all channels").
Pad geometry: KiCad SOIC footprints (batch_lvc_1.py FP table).
"""
from common import S, pin, part, kicad, emit, COMP
from batch_lvc_1 import FP, build_src, _with_ids, pid_of, W
from batch_lvc_4 import make_x, PARTS as _UNUSED  # noqa: F401  (make_x: shared emitter; _UNUSED is not emitted here)

TI = "https://www.ti.com/lit/ds/symlink/"
PARTS = []
LV_V = (2.0, 5.5)


def spec_pins(tokens, texts=None, notes=None):
    """tokens: 'NAME:kind' in pin-number order. kinds: in, out, io, gnd, vcc, nc, an, od."""
    texts = texts or {}
    out = []
    for i, tok in enumerate(tokens.split(), start=1):
        nm, k = tok.split(":")
        out.append(dict(num=i, pid=pid_of(nm), name=nm, kind=k, text=texts.get(nm, ""), extra={}))
    return out


def add(cid, name, pkg, pdf, label, tokens, wires, ties, summary, specs, gotchas, inside, sketch_name, sketch, title, used_for, texts=None, notes=""):
    PARTS.append(dict(
        cid=cid, name=name, pkg=pkg, pdf=pdf, label=label, label_size=0.3, vcc=LV_V, vcc_wire="5V", logic_v=5.0,
        pins=spec_pins(tokens, texts), wires=wires, ties=ties, summary=summary,
        specs=[["Logic family", "LV (low-voltage CMOS)"]] + specs, gotchas=gotchas, inside=inside,
        sketch_name=sketch_name, sketch=sketch, title=title, used_for=used_for, notes=notes))


SK_138 = '''// 74LV138 3-to-8 line decoder. A0..A2 on D2..D4. Outputs Y0..Y7 (active LOW) on D5..D12.
// G0 and G1 are tied LOW and G2 is tied HIGH, so the decoder is enabled.
// The sketch counts the address 0..7 and checks that only the selected output is LOW.
const int A_PIN[3] = {2, 3, 4};
const int Y_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(A_PIN[i], OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Y_PIN[i], INPUT);
}

void loop() {
  for (int addr = 0; addr < 8; addr++) {
    for (int i = 0; i < 3; i++) digitalWrite(A_PIN[i], (addr >> i) & 1);
    delay(5);
    Serial.print("address "); Serial.print(addr); Serial.print(" -> LOW output: ");
    for (int y = 0; y < 8; y++) {
      if (digitalRead(Y_PIN[y]) == LOW) { Serial.println(y); }
    }
  }
  delay(2000);
}
'''

SK_165 = '''// 74LV165 8-bit parallel-in, serial-out shift register.
// SH/LD (active LOW load) on D2, CLK on D3, QH (serial out) on D4, parallel inputs A..D on D5..D8.
// E..H, SER and CLK INH are tied LOW. The sketch loads 0xA5 (A..D are the low nibble here) and shifts it out.
const int LD_PIN = 2, CLK_PIN = 3, QH_PIN = 4;
const int PAR_PIN[4] = {5, 6, 7, 8};   // A, B, C, D (E..H tied LOW, so only the low nibble is loaded)

void setup() {
  Serial.begin(9600);
  pinMode(LD_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(QH_PIN, INPUT);
  for (int i = 0; i < 4; i++) pinMode(PAR_PIN[i], OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  digitalWrite(LD_PIN, HIGH);
}

void loop() {
  int nibble = 0xA;   // 1010: A = 0, B = 1, C = 0, D = 1 (A is the least significant bit)
  for (int i = 0; i < 4; i++) digitalWrite(PAR_PIN[i], (nibble >> i) & 1);
  digitalWrite(LD_PIN, LOW);      // load the parallel inputs
  delay(2);
  digitalWrite(LD_PIN, HIGH);     // shift mode
  delay(2);
  Serial.print("shifted out (QH first): ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(QH_PIN));
    digitalWrite(CLK_PIN, HIGH);  // rising edge shifts the register
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
  }
  Serial.println();
  delay(2000);
}
'''

SK_245 = '''// 74LV245 octal bus transceiver. DIR is tied HIGH (A to B), OE is tied LOW (enabled).
// A1..A4 are driven from D2..D5; B1..B4 are read on D6..D9. A5..A8 are driven LOW from D10..D13 (inputs must not float).
const int A_PIN[4] = {2, 3, 4, 5};
const int B_PIN[4] = {6, 7, 8, 9};
const int IDLE_PIN[4] = {10, 11, 12, 13};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(B_PIN[i], INPUT);
    pinMode(IDLE_PIN[i], OUTPUT);
    digitalWrite(IDLE_PIN[i], LOW);
  }
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern += 5) {   // 0, 5, 10, 15
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (pattern >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(B_PIN[i]) << i;
    Serial.print("A="); Serial.print(pattern);
    Serial.print("  B="); Serial.print(got);
    Serial.println(got == pattern ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
'''

SK_273 = '''// 74LV273 octal D flip-flop with common clock and active-LOW clear.
// CLR is tied HIGH (not clearing). CLK on D2. D on channel 1 (D3) and channel 2 (D4); Q1 on D5, Q2 on D6.
// Channels 3..8 have their D inputs tied LOW. The sketch loads D1 and D2, clocks them in, and reads Q.
const int CLK_PIN = 2, D1_PIN = 3, D2_PIN = 4, Q1_PIN = 5, Q2_PIN = 6;

void pulse() {
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);   // rising edge stores all D inputs
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(D2_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  int pattern[4][2] = {{1, 0}, {0, 1}, {1, 1}, {0, 0}};
  for (int i = 0; i < 4; i++) {
    digitalWrite(D1_PIN, pattern[i][0]);
    digitalWrite(D2_PIN, pattern[i][1]);
    delay(2);
    pulse();
    delay(2);
    Serial.print("D1="); Serial.print(pattern[i][0]);
    Serial.print(" D2="); Serial.print(pattern[i][1]);
    Serial.print(" -> Q1="); Serial.print(digitalRead(Q1_PIN));
    Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));
  }
  delay(2000);
}
'''

SK_373 = '''// 74LV373 octal transparent latch. OE is tied LOW (outputs enabled).
// LE on D2, D on channel 1 (D3), Q on channel 1 (D5). Channel 2 D is on D4 and Q2 on D6.
// Channels 3..8 have their D inputs tied LOW. While LE is HIGH, Q follows D; when LE goes LOW, Q holds.
const int LE_PIN = 2, D1_PIN = 3, D2_PIN = 4, Q1_PIN = 5, Q2_PIN = 6;

void setup() {
  Serial.begin(9600);
  pinMode(LE_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(D2_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
}

void loop() {
  digitalWrite(LE_PIN, HIGH);           // transparent: Q follows D
  digitalWrite(D1_PIN, HIGH);
  digitalWrite(D2_PIN, LOW);
  delay(5);
  Serial.print("LE=1 D1=1 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));

  digitalWrite(LE_PIN, LOW);            // latch: Q holds the value
  digitalWrite(D1_PIN, LOW);
  digitalWrite(D2_PIN, HIGH);
  delay(5);
  Serial.print("LE=0 D1=0 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));
  delay(2000);
}
'''

SK_374 = '''// 74LV374 octal D flip-flop, 3-state outputs. OE is tied LOW (enabled).
// CLK on D2, D on channel 1 (D3) and channel 2 (D4), Q1 on D5, Q2 on D6. Channels 3..8 have D tied LOW.
// On each rising CLK edge the D values are stored; the sketch loads a pattern and clocks it.
const int CLK_PIN = 2, D1_PIN = 3, D2_PIN = 4, Q1_PIN = 5, Q2_PIN = 6;

void pulse() {
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);   // rising edge stores D
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(D2_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  int pattern[4][2] = {{1, 1}, {0, 1}, {1, 0}, {0, 0}};
  for (int i = 0; i < 4; i++) {
    digitalWrite(D1_PIN, pattern[i][0]);
    digitalWrite(D2_PIN, pattern[i][1]);
    delay(2);
    pulse();
    delay(2);
    Serial.print("D1="); Serial.print(pattern[i][0]);
    Serial.print(" D2="); Serial.print(pattern[i][1]);
    Serial.print(" -> Q1="); Serial.print(digitalRead(Q1_PIN));
    Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));
  }
  delay(2000);
}
'''

SK_541 = '''// 74LV541 octal buffer and line driver, non-inverting, 3-state. OE1 and OE2 are tied LOW (enabled).
// A1..A4 are driven from D2..D5; Y1..Y4 are read on D6..D9. A5..A8 are tied LOW so the inputs do not float.
const int A_PIN[4] = {2, 3, 4, 5};
const int Y_PIN[4] = {6, 7, 8, 9};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(Y_PIN[i], INPUT);
  }
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern += 5) {   // 0, 5, 10, 15
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (pattern >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(Y_PIN[i]) << i;
    Serial.print("A="); Serial.print(pattern);
    Serial.print("  Y="); Serial.print(got);
    Serial.println(got == pattern ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
'''

SK_573 = '''// 74LV573 octal transparent latch. OE is tied LOW (outputs enabled).
// LE on D2, D on channel 1 (D3), Q on channel 1 (D5). Channel 2 D is on D4 and Q2 on D6.
// Channels 3..8 have D tied LOW. While LE is HIGH, Q follows D; when LE goes LOW, Q holds the value.
const int LE_PIN = 2, D1_PIN = 3, D2_PIN = 4, Q1_PIN = 5, Q2_PIN = 6;

void setup() {
  Serial.begin(9600);
  pinMode(LE_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(D2_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
}

void loop() {
  digitalWrite(LE_PIN, HIGH);           // transparent: Q follows D
  digitalWrite(D1_PIN, HIGH);
  digitalWrite(D2_PIN, LOW);
  delay(5);
  Serial.print("LE=1 D1=1 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));

  digitalWrite(LE_PIN, LOW);            // latch: Q holds the value
  digitalWrite(D1_PIN, LOW);
  digitalWrite(D2_PIN, HIGH);
  delay(5);
  Serial.print("LE=0 D1=0 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));
  delay(2000);
}
'''

SK_595 = '''// 74LV595 8-bit shift register with storage latch and serial output.
// SER on D2, SRCLK on D3, RCLK on D4. SRCLR is tied HIGH (no clear), OE is tied LOW (outputs enabled).
// QA..QH are read on D5..D12. The sketch shifts in one byte, MSB first, then pulses RCLK to show it on the outputs.
const int SER_PIN = 2, SRCLK_PIN = 3, RCLK_PIN = 4;
const int Q_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};   // QA..QH

void setup() {
  Serial.begin(9600);
  pinMode(SER_PIN, OUTPUT);
  pinMode(SRCLK_PIN, OUTPUT);
  pinMode(RCLK_PIN, OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(SRCLK_PIN, LOW);
  digitalWrite(RCLK_PIN, LOW);
}

void loop() {
  byte value = 0xA5;
  for (int bit = 7; bit >= 0; bit--) {        // most significant bit first
    digitalWrite(SER_PIN, (value >> bit) & 1);
    digitalWrite(SRCLK_PIN, HIGH);            // rising edge shifts one bit in
    delay(2);
    digitalWrite(SRCLK_PIN, LOW);
    delay(2);
  }
  digitalWrite(RCLK_PIN, HIGH);               // rising edge copies the shift register to the outputs
  delay(2);
  digitalWrite(RCLK_PIN, LOW);
  byte readback = 0;
  for (int i = 0; i < 8; i++) readback |= digitalRead(Q_PIN[i]) << i;   // QA is bit 0
  Serial.print("sent 0xA5 read back 0x"); Serial.println(readback, HEX);
  delay(2000);
}
'''


# ---------------------------------------------------------------- the parts
add("74lv138", "SN74LV138A 3-to-8 line decoder/demultiplexer (SOIC-16, D)", "SOIC-16", "sn74lv138a.pdf", "SN74LV138A",
    "A0:in A1:in A2:in G0:in G1:in G2:in Y7:out GND:gnd Y6:out Y5:out Y4:out Y3:out Y2:out Y1:out Y0:out VCC:vcc",
    [("A0", "D2"), ("A1", "D3"), ("A2", "D4"), ("Y0", "D5"), ("Y1", "D6"), ("Y2", "D7"), ("Y3", "D8"), ("Y4", "D9"), ("Y5", "D10"), ("Y6", "D11"), ("Y7", "D12")],
    {"G0": "L", "G1": "L", "G2": "H"},
    "Decodes a 3-bit address into one of eight active-LOW outputs. Enable inputs G0 and G1 (active LOW) and G2 (active HIGH) must all be in their enable state.",
    [["Outputs", "active LOW"], ["Enable", "G0 and G1 active LOW, G2 active HIGH (function table)"]],
    ["Pin 4 is G0 and pin 5 is G1 (both active LOW); pin 6 is G2 (active HIGH). Tying G2 LOW disables every output.",
     "Pin 15 is Y0 and pin 7 is Y7: the outputs count down from the top of the package."],
    "Three address inputs, three enable inputs and a row of NAND-style output gates.",
    "test_74lv138", SK_138, "Decode addresses 0 to 7", "pin table (Pin Functions, NO. column), function table (G2, G0, G1, A2..A0)")

add("74lv165", "SN74LV165A 8-bit parallel-load shift register (SOIC-16, D)", "SOIC-16", "sn74lv165a.pdf", "SN74LV165A",
    "SHLD:in CLK:in E:in F:in G:in H:in QHN:out GND:gnd QH:out SER:in A:in B:in C:in D:in CLKINH:in VCC:vcc",
    [("SHLD", "D2"), ("CLK", "D3"), ("QH", "D4"), ("A", "D5"), ("B", "D6"), ("C", "D7"), ("D", "D8")],
    {"E": "L", "F": "L", "G": "L", "H": "L", "SER": "L", "CLKINH": "L"},
    "Loads 8 parallel bits when SH/LD is LOW, then shifts them out serially on QH with each rising CLK edge.",
    [["Load", "SH/LD active LOW"], ["Clock inhibit", "CLK INH HIGH stops the clock"]],
    ["Pin 1 is SH/LD (load, active LOW). Pin 15 is CLK INH: it must be LOW for the clock to shift.",
     "Pin 9 is QH (true output) and pin 7 is QH' (inverted). The sketch reads QH on D4.",
     "Pin 10 is the serial input SER; the chain is shifted by the clock, not by the load."],
    "An 8-bit shift register with parallel load inputs.",
    "test_74lv165", SK_165, "Load a nibble and shift it out", "pin table (Pin Functions, NO. column), function table (SH/LD, CLK, CLK INH)")

add("74lv245", "SN74LV245A octal bus transceiver, 3-state (SOIC-20W, DW)", "SOIC-20W", "sn74lv245a.pdf", "SN74LV245A",
    "DIR:in A1:io A2:io A3:io A4:io A5:io A6:io A7:io A8:io GND:gnd B8:io B7:io B6:io B5:io B4:io B3:io B2:io B1:io OE:in VCC:vcc",
    [("A1", "D2"), ("A2", "D3"), ("A3", "D4"), ("A4", "D5"), ("B1", "D6"), ("B2", "D7"), ("B3", "D8"), ("B4", "D9"), ("DIR", "5V", True), ("OE", "GND_2", True),
     ("A5", "D10"), ("A6", "D11"), ("A7", "D12"), ("A8", "D13")],
    {},
    "Eight bidirectional buffers. DIR chooses the direction (HIGH: A to B) and OE enables the outputs (active LOW).",
    [["Direction", "DIR HIGH: A to B, LOW: B to A"], ["Enable", "OE active LOW"]],
    ["OE is active LOW: tie it LOW to enable. A HIGH on OE puts both sides in high impedance.",
     "Pin 1 is DIR and pin 19 is OE. Pins 2 to 9 are the A side and pins 11 to 18 are the B side (B8 is pin 11).",
     "With DIR HIGH the A side is the input side. A5 to A8 are driven LOW from D10 to D13 so they never float; B5 to B8 are left unconnected."],
    "Eight CMOS transceiver stages with direction control.",
    "test_74lv245", SK_245, "Send a nibble through the transceiver", "pin table (Pin Functions, NO. column), function table (DIR, OE)",
    texts={"A1": "A side, bit 1. An input when DIR is HIGH.", "A2": "A side, bit 2.", "A3": "A side, bit 3.", "A4": "A side, bit 4.", "A5": "A side, bit 5.", "A6": "A side, bit 6.", "A7": "A side, bit 7.", "A8": "A side, bit 8.",
           "B1": "B side, bit 1. An output when DIR is HIGH.", "B2": "B side, bit 2.", "B3": "B side, bit 3.", "B4": "B side, bit 4.", "B5": "B side, bit 5.", "B6": "B side, bit 6.", "B7": "B side, bit 7.", "B8": "B side, bit 8."})

add("74lv273", "SN74LV273A octal D flip-flop with clear (SOIC-20W, DW)", "SOIC-20W", "sn74lv273a.pdf", "SN74LV273A",
    "CLR:in 1Q:out 1D:in 2D:in 2Q:out 3Q:out 3D:in 4D:in 4Q:out GND:gnd CLK:in 5Q:out 5D:in 6D:in 6Q:out 7Q:out 7D:in 8D:in 8Q:out VCC:vcc",
    [("CLK", "D2"), ("1D", "D3"), ("2D", "D4"), ("1Q", "D5"), ("2Q", "D6"), ("CLR", "5V", True), ("3D", "GND_2", True), ("4D", "GND_2", True), ("5D", "GND_2", True), ("6D", "GND_2", True), ("7D", "GND_2", True), ("8D", "GND_2", True)],
    {},
    "Eight D flip-flops sharing one clock. Each Q takes its D value on the rising edge of CLK; CLR (active LOW) clears all outputs.",
    [["Clock", "rising edge"], ["Clear", "CLR active LOW"]],
    ["Pin 1 is CLR (active LOW). Tie it HIGH for normal operation; a LOW clears all eight outputs.",
     "Pin 11 is CLK. The D inputs of channels 3 to 8 are tied LOW here so they do not float."],
    "Eight D-type flip-flops with a common clock and a common clear.",
    "test_74lv273", SK_273, "Clock two bits into a 273", "pin table (Pin Functions, NO. column), function table (CLR, CLK, D)")

add("74lv373", "SN74LV373A octal transparent latch (SOIC-20W, DW)", "SOIC-20W", "sn74lv373a.pdf", "SN74LV373A",
    "OE:in 1Q:out 1D:in 2D:in 2Q:out 3Q:out 3D:in 4D:in 4Q:out GND:gnd LE:in 5Q:out 5D:in 6D:in 6Q:out 7Q:out 7D:in 8D:in 8Q:out VCC:vcc",
    [("LE", "D2"), ("1D", "D3"), ("2D", "D4"), ("1Q", "D5"), ("2Q", "D6"), ("OE", "GND_2", True), ("3D", "GND_2", True), ("4D", "GND_2", True), ("5D", "GND_2", True), ("6D", "GND_2", True), ("7D", "GND_2", True), ("8D", "GND_2", True)],
    {},
    "Eight transparent latches. While LE is HIGH the outputs follow D; when LE goes LOW they hold the last value. OE (active LOW) enables the outputs.",
    [["Latch enable", "LE HIGH: transparent; LE LOW: holds"], ["Output enable", "OE active LOW"]],
    ["Pin 1 is OE (active LOW). Tie it LOW to enable the outputs.",
     "Pin 11 is LE. A latch is not a flip-flop: the outputs follow D for as long as LE is HIGH."],
    "Eight D latches with a common latch enable and 3-state outputs.",
    "test_74lv373", SK_373, "Latch a value and change the input", "pin table (Pin Functions, NO. column), function table (OE, LE, D)")

add("74lv374", "SN74LV374A octal D flip-flop, 3-state (SOIC-20W, DW)", "SOIC-20W", "sn74lv374a.pdf", "SN74LV374A",
    "OE:in 1Q:out 1D:in 2D:in 2Q:out 3Q:out 3D:in 4D:in 4Q:out GND:gnd CLK:in 5Q:out 5D:in 6D:in 6Q:out 7Q:out 7D:in 8D:in 8Q:out VCC:vcc",
    [("CLK", "D2"), ("1D", "D3"), ("2D", "D4"), ("1Q", "D5"), ("2Q", "D6"), ("OE", "GND_2", True), ("3D", "GND_2", True), ("4D", "GND_2", True), ("5D", "GND_2", True), ("6D", "GND_2", True), ("7D", "GND_2", True), ("8D", "GND_2", True)],
    {},
    "Eight D flip-flops with a common clock and 3-state outputs. Each Q takes its D value on the rising edge of CLK. OE (active LOW) enables the outputs.",
    [["Clock", "rising edge"], ["Output enable", "OE active LOW"]],
    ["Pin 1 is OE (active LOW). Tie it LOW to drive the outputs; a HIGH puts them in high impedance.",
     "Pin 11 is CLK. The D inputs of channels 3 to 8 are tied LOW here so they do not float."],
    "Eight D-type flip-flops with a common clock and 3-state outputs.",
    "test_74lv374", SK_374, "Clock two bits into a 374", "pin table (Pin Functions, NO. column), function table (OE, CLK, D)")

add("74lv541", "SN74LV541A octal buffer/line driver, 3-state (SOIC-20W, DW)", "SOIC-20W", "sn74lv541a.pdf", "SN74LV541A",
    "OE1:in A1:in A2:in A3:in A4:in A5:in A6:in A7:in A8:in GND:gnd Y8:out Y7:out Y6:out Y5:out Y4:out Y3:out Y2:out Y1:out OE2:in VCC:vcc",
    [("OE1", "GND_2", True), ("OE2", "GND_2", True), ("A1", "D2"), ("A2", "D3"), ("A3", "D4"), ("A4", "D5"), ("Y1", "D6"), ("Y2", "D7"), ("Y3", "D8"), ("Y4", "D9"), ("A5", "GND_2", True), ("A6", "GND_2", True), ("A7", "GND_2", True), ("A8", "GND_2", True)],
    {},
    "Eight non-inverting buffers in two banks of four. Y = A when the bank's output enable is LOW; otherwise the outputs are high impedance.",
    [["Function", "Y = A (non-inverting)"], ["Enable", "OE1 and OE2 active LOW"]],
    ["Pins 1 and 19 are the two active-LOW output enables (OE1 and OE2). Both are tied LOW here.",
     "Pin 11 is Y8 and pin 18 is Y1: the outputs are numbered from the far side of the package."],
    "Eight CMOS buffers with 3-state outputs.",
    "test_74lv541", SK_541, "Pass a nibble through the buffers", "pin table (Pin Functions, NO. column), function table (OE1, OE2, A to Y)")

add("74lv573", "SN74LV573A octal transparent latch (SOIC-20W, DW)", "SOIC-20W", "sn74lv573a.pdf", "SN74LV573A",
    "OE:in 1D:in 2D:in 3D:in 4D:in 5D:in 6D:in 7D:in 8D:in GND:gnd LE:in 8Q:out 7Q:out 6Q:out 5Q:out 4Q:out 3Q:out 2Q:out 1Q:out VCC:vcc",
    [("LE", "D2"), ("1D", "D3"), ("2D", "D4"), ("1Q", "D5"), ("2Q", "D6"), ("OE", "GND_2", True), ("3D", "GND_2", True), ("4D", "GND_2", True), ("5D", "GND_2", True), ("6D", "GND_2", True), ("7D", "GND_2", True), ("8D", "GND_2", True)],
    {},
    "Eight transparent latches with a common latch enable and 3-state outputs. While LE is HIGH the outputs follow D; when LE goes LOW they hold.",
    [["Latch enable", "LE HIGH: transparent; LE LOW: holds"], ["Output enable", "OE active LOW"]],
    ["Pin 1 is OE (active LOW). Tie it LOW to enable the outputs.",
     "Pin 19 is 1Q and pin 12 is 8Q: the outputs are numbered from the far side of the package."],
    "Eight D latches with a common latch enable and 3-state outputs.",
    "test_74lv573", SK_573, "Latch a value and change the input", "pin table (Pin Functions, NO. column), function table (OE, LE, D)")

add("74lv595", "SN74LV595A 8-bit shift register with output latch (SOIC-16, D)", "SOIC-16", "sn74lv595a.pdf", "SN74LV595A",
    "QB:out QC:out QD:out QE:out QF:out QG:out QH:out GND:gnd QHN:out SRCLR:in SRCLK:in RCLK:in OE:in SER:in QA:out VCC:vcc",
    [("SER", "D2"), ("SRCLK", "D3"), ("RCLK", "D4"), ("QA", "D5"), ("QB", "D6"), ("QC", "D7"), ("QD", "D8"), ("QE", "D9"), ("QF", "D10"), ("QG", "D11"), ("QH", "D12"), ("SRCLR", "5V", True), ("OE", "GND_2", True)],
    {},
    "Shifts serial data in on SRCLK and copies the 8 bits to the outputs on RCLK. SRCLR (active LOW) clears the shift register; OE (active LOW) enables the outputs.",
    [["Shift", "SRCLK rising edge"], ["Latch", "RCLK rising edge"], ["Clear / enable", "SRCLR and OE active LOW"]],
    ["Pin 13 is OE (active LOW). Tie it LOW to show the latched outputs.",
     "Pin 10 is SRCLR (active LOW). Tie it HIGH unless you want to clear the register.",
     "Pin 9 (QH') is the serial output for chaining. Pin 14 is SER and pin 15 is QA: QA is the first output after the latch."],
    "A shift register feeding an 8-bit output latch.",
    "test_74lv595", SK_595, "Shift a byte in and latch it", "pin table (Pin Functions, NO. column), function table (SER, SRCLK, RCLK, SRCLR, OE)")


# ---------------------------------------------------------------- emit
if __name__ == "__main__":
    for c in PARTS:
        c = dict(c)
        ties = c.pop("ties")
        # wires: the explicit list plus each tie (board pin GND_2 for L, 5V for H), added after the explicit wires
        c["wires"] = list(c["wires"]) + [(k, "5V" if v == "H" else "GND_2", True) for k, v in ties.items()]
        make_x(c)
    print("emitted", len(PARTS))
