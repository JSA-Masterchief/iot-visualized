"""Batch cmos_2 (cd4000b, second pass): more CD4000B-series CMOS parts.

Pin numbers and functions were read from the TI datasheets (Harris-origin drawings rendered at 4x and read by eye;
the CD4052B/CD4053B/CD405xB datasheet has a text layer for its pin tables and truth table). Truth tables were read
from the rendered tables before any polarity was written. Parts whose drawings or tables could not be read cleanly
were left out (see the report). Geometry: KiCad DIP footprints (7.62 mm row) via dip_build."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def P(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def IN(pid, n, name, text):
    return P(pid, n, "sig_in", name, text)


def OUT(pid, n, name, text):
    return P(pid, n, "sig_out", name, text, drives_v="vcc")


def AN(pid, n, name, text):
    return P(pid, n, "analog", name, text)


def IO(pid, n, name, text):
    return P(pid, n, "io", name, text)


def VDD(n, lo=3.0, hi=18.0, note="Supply, 3 to 18 V (recommended range)."):
    return P("VDD", n, "power", "VDD", f"{note} Put a 100 nF capacitor between this pin and VSS, close to the chip.",
             accepts=[lo, hi])


def VSS(n, pid="VSS"):
    return P(pid, n, "gnd", "VSS", "Ground (0 V).")


def NC(n):
    return P(f"NC_{n}", n, "nc", "NC", "No connection in the datasheet drawing. Leave it open.")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",), extra_notes=""):
    pins = sorted(pins, key=lambda p: int(p["tags"][0].split()[1]))   # dip_build wants pin order 1..N
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet. {extra_notes}").strip(),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0)
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def src(label, file, used):
    return S(label, TI + file, used)


# ------------------------------------------------------------------ CD40109B quad level shifter
dip_part("cd40109b", "CD40109B quad low-to-high level shifter",
         "Four level-shifting buffers with a separate 3-state enable for each output. Inputs are on the VCC side and outputs swing to VDD.",
         [P("VCC", 1, "power", "VCC", "Input-side (low-voltage) supply. The datasheet gives no separate VCC range; its examples use VCC = 5 V with VDD = 10 V, and VCC = 10 V with VDD = 15 V.",
            accepts=[5.0, 10.0]),
          IN("ENA", 2, "ENABLE A", "Enable for output E. HIGH: E follows A. LOW: E is high impedance."),
          IN("A", 3, "A", "Input A (VCC logic level)."),
          OUT("E", 4, "E", "Output E = A when ENABLE A is HIGH. Swings between VSS and VDD."),
          OUT("F", 5, "F", "Output F = B when ENABLE B is HIGH. High impedance when ENABLE B is LOW."),
          IN("B", 6, "B", "Input B (VCC logic level)."),
          IN("ENB", 7, "ENABLE B", "Enable for output F."),
          VSS(8),
          IN("ENC", 9, "ENABLE C", "Enable for output G."),
          IN("C", 10, "C", "Input C (VCC logic level)."),
          OUT("G", 11, "G", "Output G = C when ENABLE C is HIGH. High impedance when ENABLE C is LOW."),
          NC(12),
          OUT("H", 13, "H", "Output H = D when ENABLE D is HIGH. High impedance when ENABLE D is LOW."),
          IN("D", 14, "D", "Input D (VCC logic level)."),
          IN("END", 15, "ENABLE D", "Enable for output H."),
          VDD(16)],
         "CD40109B", "TI CD40109B",
         "Four level shifters with 3-state outputs. Each output follows its input when its enable is HIGH, and floats when the enable is LOW.",
         [["Output-side supply (VDD)", "3 to 18 V (recommended range)"],
          ["Input-side supply (VCC)", "Examples in the datasheet: 5 V and 10 V"],
          ["Channels", "4 (A to D in, E to H out), each with its own enable"],
          ["Package", "DIP-16"]],
         ["Input-to-output pairs: A goes to E (enable pin 2), B goes to F (enable pin 7), C goes to G (enable pin 9), D goes to H (enable pin 15). Each enable only controls its own output.",
          "A LOW enable makes the output high impedance, so the pin floats. Tie the enable HIGH if you want the output always driven.",
          "Pin 12 is no-connect. Pin 8 is VSS and pin 16 is VDD.",
          "Do not leave an ENABLE input open. Tie it to VCC (HIGH) when that output should always be driven."],
         src("TI CD40109B datasheet (PDF, Harris scan, SCHS099B)", "cd40109b.pdf",
             "terminal assignment (page 4 of the PDF), truth table and logic diagram (page 1), recommended supply range (page 2)"),
         "Test the level shifter", "level_cd40109b", """
// CD40109B quad level shifter. Enables are tied HIGH, so each output follows its input.
// Inputs A, B, C, D on D2..D5. Outputs E, F, G, H are read on D6..D9.
// VCC and VDD are both on the Uno 5 V rail here, so the part acts as a buffer.

const int IN_PIN[4] = {2, 3, 4, 5};    // A, B, C, D
const int OUT_PIN[4] = {6, 7, 8, 9};   // E (from A), F (from B), G (from C), H (from D)

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(IN_PIN[i], OUTPUT);
    pinMode(OUT_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern++) {
    for (int i = 0; i < 4; i++) {
      digitalWrite(IN_PIN[i], (pattern >> i) & 1);
    }
    delay(5);
    Serial.print("in ABCD = ");
    for (int i = 0; i < 4; i++) Serial.print((pattern >> i) & 1);
    Serial.print("  out EFGH = ");
    for (int i = 0; i < 4; i++) Serial.print(digitalRead(OUT_PIN[i]));
    Serial.println();
    delay(500);
  }
  delay(2000);
}
""", wiring=[W("VCC", "5V"), W("VDD", "5V"), W("VSS", "GND_2"),
             W("ENA", "5V", tie=True), W("ENB", "5V", tie=True), W("ENC", "5V", tie=True), W("END", "5V", tie=True),
             W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"),
             W("E", "D6"), W("F", "D7"), W("G", "D8"), W("H", "D9")],
         extra_notes="Pin 1 (VCC) and pin 16 (VDD) are both wired to 5 V here, so this is the buffer case of the level shifter.")

# ------------------------------------------------------------------ CD40192B BCD up/down counter
dip_part("cd40192b", "CD40192B presettable BCD up/down counter",
         "Decade (BCD) up/down counter with asynchronous reset and preset. CARRY and BORROW are active-low ripple outputs for cascading.",
         [IN("J2", 1, "J2", "Preset data input 2. Loaded into Q2 when PRESET ENABLE is LOW."),
          OUT("Q2", 2, "Q2", "Counter output bit 2 (weight 2)."),
          OUT("Q1", 3, "Q1", "Counter output bit 1 (weight 1)."),
          IN("CDN", 4, "CLOCK DOWN", "Count-down clock. Counts on its rising edge while CLOCK UP is HIGH."),
          IN("CUP", 5, "CLOCK UP", "Count-up clock. Counts on its rising edge while CLOCK DOWN is HIGH."),
          OUT("Q3", 6, "Q3", "Counter output bit 3 (weight 4)."),
          OUT("Q4", 7, "Q4", "Counter output bit 4 (weight 8)."),
          VSS(8),
          IN("J4", 9, "J4", "Preset data input 4."),
          IN("J3", 10, "J3", "Preset data input 3."),
          IN("PEN", 11, "PRESET ENABLE", "Active LOW. While LOW, the J inputs are loaded into the counter."),
          OUT("CARRY", 12, "CARRY", "Active LOW. Pulses LOW for half a clock when the count goes from 9 to 0 while counting up."),
          OUT("BORROW", 13, "BORROW", "Active LOW. Pulses LOW for half a clock when the count goes from 0 to 9 while counting down."),
          IN("RST", 14, "RESET", "Active HIGH. A HIGH clears the counter to 0000 asynchronously."),
          IN("J1", 15, "J1", "Preset data input 1."),
          VDD(16)],
         "CD40192B", "TI CD40192B / CD40193B",
         "A presettable BCD up/down counter. Counts 0 to 9 and then wraps. Clocks are separate for up and down counting.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Count", "BCD (0 to 9)"],
          ["Clock inputs", "CLOCK UP (pin 5), CLOCK DOWN (pin 4)"],
          ["Outputs", "Q1 to Q4, CARRY and BORROW (active LOW)"],
          ["Package", "DIP-16"]],
         ["The counter counts on the rising edge of the selected clock. CLOCK UP counts only while CLOCK DOWN is HIGH, and CLOCK DOWN counts only while CLOCK UP is HIGH. Tie the unused clock HIGH.",
          "PRESET ENABLE (pin 11) and CARRY/BORROW (pins 12, 13) are active LOW, so their overbars matter. Tie PRESET ENABLE HIGH when not presetting.",
          "RESET (pin 14) is active HIGH. A HIGH on RESET overrides the clocks. Tie it LOW when not resetting.",
          "This is the BCD version. The binary version (CD40193B) has the same pinout but counts 0 to 15."],
         src("TI CD40192B / CD40193B datasheet (PDF, Harris scan, SCHS106B)", "cd40192b.pdf",
             "terminal assignment (page 1 of the PDF), truth table (page 2), functional description of CARRY and BORROW (page 1)"),
         "Count up with BCD output", "bcd_count_cd40192b", """
// CD40192B presettable BCD up/down counter. Wiring: CLOCK UP on D2. CLOCK DOWN, PRESET ENABLE tied HIGH.
// RESET and J1..J4 tied LOW. Q1..Q4 read on D3..D6 (Q1 = bit 0). CARRY on D7, BORROW on D8.
// Each rising edge on CLOCK UP adds one. CARRY and BORROW are active LOW.

const int CLK_UP = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // Q1, Q2, Q3, Q4
const int CARRY_PIN = 7;
const int BORROW_PIN = 8;

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) value |= digitalRead(Q_PIN[i]) << i;
  return value;
}

void setup() {
  pinMode(CLK_UP, OUTPUT);
  digitalWrite(CLK_UP, HIGH);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CARRY_PIN, INPUT);
  pinMode(BORROW_PIN, INPUT);
  Serial.begin(9600);
  delay(100);
}

void loop() {
  for (int n = 0; n < 12; n++) {
    digitalWrite(CLK_UP, LOW);
    delay(2);
    digitalWrite(CLK_UP, HIGH);   // rising edge counts
    delay(5);
    Serial.print("count ");
    Serial.print(readCount());
    Serial.print("  CARRY ");
    Serial.print(digitalRead(CARRY_PIN));
    Serial.print("  BORROW ");
    Serial.println(digitalRead(BORROW_PIN));
    delay(300);
  }
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("CUP", "D2"), W("CDN", "5V", tie=True), W("RST", "GND_1", tie=True), W("PEN", "5V", tie=True),
             W("J1", "GND_1", tie=True), W("J2", "GND_1", tie=True), W("J3", "GND_1", tie=True), W("J4", "GND_1", tie=True),
             W("Q1", "D3"), W("Q2", "D4"), W("Q3", "D5"), W("Q4", "D6"),
             W("CARRY", "D7"), W("BORROW", "D8")])

# ------------------------------------------------------------------ CD40193B binary up/down counter
dip_part("cd40193b", "CD40193B presettable binary up/down counter",
         "Four-bit binary up/down counter with asynchronous reset and preset. Same pinout as the CD40192B BCD counter.",
         [IN("J2", 1, "J2", "Preset data input 2. Loaded into Q2 when PRESET ENABLE is LOW."),
          OUT("Q2", 2, "Q2", "Counter output bit 2 (weight 2)."),
          OUT("Q1", 3, "Q1", "Counter output bit 1 (weight 1)."),
          IN("CDN", 4, "CLOCK DOWN", "Count-down clock. Counts on its rising edge while CLOCK UP is HIGH."),
          IN("CUP", 5, "CLOCK UP", "Count-up clock. Counts on its rising edge while CLOCK DOWN is HIGH."),
          OUT("Q3", 6, "Q3", "Counter output bit 3 (weight 4)."),
          OUT("Q4", 7, "Q4", "Counter output bit 4 (weight 8)."),
          VSS(8),
          IN("J4", 9, "J4", "Preset data input 4."),
          IN("J3", 10, "J3", "Preset data input 3."),
          IN("PEN", 11, "PRESET ENABLE", "Active LOW. While LOW, the J inputs are loaded into the counter."),
          OUT("CARRY", 12, "CARRY", "Active LOW. Pulses LOW for half a clock when the count goes from 15 to 0 while counting up."),
          OUT("BORROW", 13, "BORROW", "Active LOW. Pulses LOW for half a clock when the count goes from 0 to 15 while counting down."),
          IN("RST", 14, "RESET", "Active HIGH. A HIGH clears the counter to 0000 asynchronously."),
          IN("J1", 15, "J1", "Preset data input 1."),
          VDD(16)],
         "CD40193B", "TI CD40192B / CD40193B",
         "A presettable 4-bit binary up/down counter (0 to 15). Same pinout as the CD40192B BCD counter.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Count", "Binary (0 to 15)"],
          ["Clock inputs", "CLOCK UP (pin 5), CLOCK DOWN (pin 4)"],
          ["Outputs", "Q1 to Q4, CARRY and BORROW (active LOW)"],
          ["Package", "DIP-16"]],
         ["The pinout is identical to the CD40192B. Only the count changes: 0 to 15 here and 0 to 9 on the BCD part. Check which one you bought.",
          "The counter counts on the rising edge of the selected clock. Tie the unused clock HIGH.",
          "PRESET ENABLE (pin 11), CARRY (pin 12) and BORROW (pin 13) are active LOW. Tie PRESET ENABLE HIGH when not presetting.",
          "RESET (pin 14) is active HIGH. Tie it LOW when not resetting."],
         src("TI CD40192B / CD40193B datasheet (PDF, Harris scan, SCHS106B)", "cd40193b.pdf",
             "terminal assignment (page 1 of the PDF), truth table (page 2), binary/BCD type description (page 1)"),
         "Count up in binary", "binary_count_cd40193b", """
// CD40193B presettable binary up/down counter. Wiring is the same as CD40192B: CLOCK UP on D2,
// CLOCK DOWN and PRESET ENABLE tied HIGH, RESET and J1..J4 tied LOW. Q1..Q4 on D3..D6 (Q1 = bit 0).
// CARRY on D7, BORROW on D8. Expect 0 to 15, then wrap. CARRY and BORROW are active LOW.

const int CLK_UP = 2;
const int Q_PIN[4] = {3, 4, 5, 6};
const int CARRY_PIN = 7;
const int BORROW_PIN = 8;

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) value |= digitalRead(Q_PIN[i]) << i;
  return value;
}

void setup() {
  pinMode(CLK_UP, OUTPUT);
  digitalWrite(CLK_UP, HIGH);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CARRY_PIN, INPUT);
  pinMode(BORROW_PIN, INPUT);
  Serial.begin(9600);
  delay(100);
}

void loop() {
  for (int n = 0; n < 17; n++) {
    digitalWrite(CLK_UP, LOW);
    delay(2);
    digitalWrite(CLK_UP, HIGH);   // rising edge counts
    delay(5);
    Serial.print("count ");
    Serial.print(readCount());
    Serial.print("  CARRY ");
    Serial.print(digitalRead(CARRY_PIN));
    Serial.print("  BORROW ");
    Serial.println(digitalRead(BORROW_PIN));
    delay(300);
  }
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("CUP", "D2"), W("CDN", "5V", tie=True), W("RST", "GND_1", tie=True), W("PEN", "5V", tie=True),
             W("J1", "GND_1", tie=True), W("J2", "GND_1", tie=True), W("J3", "GND_1", tie=True), W("J4", "GND_1", tie=True),
             W("Q1", "D3"), W("Q2", "D4"), W("Q3", "D5"), W("Q4", "D6"),
             W("CARRY", "D7"), W("BORROW", "D8")])

# ------------------------------------------------------------------ CD4099B 8-bit addressable latch
dip_part("cd4099b", "CD4099B 8-bit addressable latch",
         "Eight latches with one shared DATA input. The address (A0 to A2) picks which latch follows DATA. WRITE DISABLE and RESET modify the mode.",
         [OUT("Q7", 1, "Q7", "Latch 7 output."),
          IN("RST", 2, "RESET", "Active HIGH. With WRITE DISABLE LOW, a HIGH makes the addressed latch follow DATA and clears all the others. With WRITE DISABLE HIGH, a HIGH clears all latches."),
          IN("DATA", 3, "DATA", "Data input. Written into the addressed latch while WRITE DISABLE is LOW."),
          IN("WD", 4, "WRITE DISABLE", "Active HIGH. A HIGH locks all latches (the addressed one holds)."),
          IN("A0", 5, "A0", "Address bit 0 (weight 1)."),
          IN("A1", 6, "A1", "Address bit 1 (weight 2)."),
          IN("A2", 7, "A2", "Address bit 2 (weight 4)."),
          VSS(8),
          OUT("Q0", 9, "Q0", "Latch 0 output."),
          OUT("Q1", 10, "Q1", "Latch 1 output."),
          OUT("Q2", 11, "Q2", "Latch 2 output."),
          OUT("Q3", 12, "Q3", "Latch 3 output."),
          OUT("Q4", 13, "Q4", "Latch 4 output."),
          OUT("Q5", 14, "Q5", "Latch 5 output."),
          OUT("Q6", 15, "Q6", "Latch 6 output."),
          VDD(16)],
         "CD4099B", "TI CD4099B",
         "An 8-bit addressable latch. The addressed latch follows DATA while the other seven hold their values.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Address", "A0 to A2 (3 bits, 8 latches)"],
          ["Data", "One DATA input, one WRITE DISABLE, one RESET"],
          ["Outputs", "Q0 to Q7"],
          ["Package", "DIP-16"]],
         ["Pin 1 is Q7 and pin 9 is Q0, so the outputs are not in the order you might expect. Check the drawing before you wire them.",
          "Mode table (datasheet): WD LOW, R LOW: the addressed latch follows DATA and the others hold. WD LOW, R HIGH: the addressed latch follows DATA and the others are reset to 0. WD HIGH, R LOW: all latches hold. WD HIGH, R HIGH: all latches reset to 0.",
          "WRITE DISABLE and RESET are active HIGH. Tie both LOW when you only want to write.",
          "Changing the address while DATA is HIGH briefly writes the new latch. Set the address first, then DATA, if that matters."],
         src("TI CD4099B datasheet (PDF, Harris scan, SCHS066C)", "cd4099b.pdf",
             "terminal assignment (page 1 of the PDF), mode selection table (page 2)"),
         "Write and hold", "addr_latch_cd4099b", """
// CD4099B 8-bit addressable latch. Wiring: DATA on D2, WRITE DISABLE and RESET tied LOW.
// Address A0, A1, A2 on D3, D4, D5. Q0 read on D6, Q7 read on D7.
// Write 1 to latch 0, write 0 to latch 1 (latch 0 must hold), then write 1 to latch 7.

const int DATA_PIN = 2;
const int A_PIN[3] = {3, 4, 5};
const int Q0_PIN = 6;
const int Q7_PIN = 7;

void setAddress(int a) {
  for (int i = 0; i < 3; i++) digitalWrite(A_PIN[i], (a >> i) & 1);
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(A_PIN[i], OUTPUT);
  pinMode(Q0_PIN, INPUT);
  pinMode(Q7_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAddress(0);
  digitalWrite(DATA_PIN, HIGH);
  delay(5);
  Serial.print("write 1 to latch 0: Q0 = ");
  Serial.println(digitalRead(Q0_PIN));

  setAddress(1);                    // latch 0 is now unaddressed and should hold
  digitalWrite(DATA_PIN, LOW);
  delay(5);
  Serial.print("write 0 to latch 1: Q0 still = ");
  Serial.println(digitalRead(Q0_PIN));

  setAddress(7);
  digitalWrite(DATA_PIN, HIGH);
  delay(5);
  Serial.print("write 1 to latch 7: Q7 = ");
  Serial.println(digitalRead(Q7_PIN));
  delay(3000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("DATA", "D2"), W("WD", "GND_1", tie=True), W("RST", "GND_1", tie=True),
             W("A0", "D3"), W("A1", "D4"), W("A2", "D5"),
             W("Q0", "D6"), W("Q7", "D7")])

# ------------------------------------------------------------------ CD4521B 24-stage divider
dip_part("cd4521b", "CD4521B 24-stage frequency divider",
         "Twenty-four ripple-carry binary stages with an on-chip oscillator input (IN1, IN2). Outputs Q18 to Q24 are the high-order stages.",
         [OUT("Q24", 1, "Q24", "Stage 24 output (weight 2^24). Toggles once every 2^24 input pulses."),
          IN("RST", 2, "RESET", "Active HIGH. A HIGH drives the counter to all zeros and disables the oscillator."),
          VSS(3, "VSS2"),
          IO("OUT2", 4, "OUT 2", "Oscillator output 2. Used only with an RC or crystal oscillator. Leave it open otherwise."),
          P("VDD2", 5, "power", "VDD'", "Oscillator supply pin (VDD'). The datasheet brings it out for the external-resistor low-power oscillator option. In this example it is tied to VDD.",
            accepts=[3.0, 18.0]),
          IN("IN2", 6, "IN 2", "Oscillator input 2. Tie it HIGH or LOW when not used."),
          IO("OUT1", 7, "OUT 1", "Oscillator output 1. Used only with an RC or crystal oscillator. Leave it open otherwise."),
          VSS(8),
          IN("IN1", 9, "IN 1", "Count input. The count advances on the falling (negative) edge of IN1."),
          OUT("Q18", 10, "Q18", "Stage 18 output (weight 2^18 = 262,144). The first output in this example."),
          OUT("Q19", 11, "Q19", "Stage 19 output (weight 2^19 = 524,288)."),
          OUT("Q20", 12, "Q20", "Stage 20 output (weight 2^20 = 1,048,576)."),
          OUT("Q21", 13, "Q21", "Stage 21 output (weight 2^21 = 2,097,152)."),
          OUT("Q22", 14, "Q22", "Stage 22 output (weight 2^22 = 4,194,304)."),
          OUT("Q23", 15, "Q23", "Stage 23 output (weight 2^23 = 8,388,608)."),
          VDD(16)],
         "CD4521B", "TI CD4521B",
         "A 24-stage ripple counter with an on-chip oscillator input. Counts on the falling edge of IN1. Output Q18 toggles every 262,144 counts.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Count input", "IN1, falling edge"],
          ["Stages", "24 (Q18 to Q24 on the outputs shown; Q1 to Q17 are not brought out)"],
          ["Package", "DIP-16"]],
         ["Q18 is the first output on this part. Its weight is 2^18 = 262,144, so you need that many input edges before it changes.",
          "The count advances on the falling edge of IN1, not the rising edge.",
          "IN2 and the oscillator pins (VSS' and VDD', pins 3 and 5) matter only for the on-chip oscillator. Connect them to the rails in this example and tie IN2 to a fixed level.",
          "Reset first. A HIGH on RESET (pin 2) clears the counter to all zeros, so power-up output is undefined until you reset."],
         src("TI CD4521B datasheet (PDF, Harris scan, SCHS078C)", "cd4521b.pdf",
             "terminal assignment (page 1 of the PDF), count-capacity table (page 1), description of IN1, IN2 and RESET (page 1)"),
         "Count to 2^18", "div_2pow18_cd4521b", """
// CD4521B 24-stage ripple counter. IN1 (count input, falls) on D2. RESET on D4 (HIGH clears).
// Q18 read on D3. IN2 tied LOW. The sketch counts 262,143 falling edges, reads Q18 (expect LOW),
// then counts one more edge and reads Q18 again (expect HIGH, since 2^18 = 262,144).

const int CLK_PIN = 2;
const int Q18_PIN = 3;
const int RST_PIN = 4;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, HIGH);
  pinMode(RST_PIN, OUTPUT);
  pinMode(Q18_PIN, INPUT);
  Serial.begin(9600);

  digitalWrite(RST_PIN, HIGH);   // reset to all zeros
  delay(2);
  digitalWrite(RST_PIN, LOW);
  delay(2);

  Serial.println("counting 262143 falling edges");
  for (long i = 0; i < 262143L; i++) {
    digitalWrite(CLK_PIN, LOW);   // falling edge
    digitalWrite(CLK_PIN, HIGH);
  }
  delay(10);
  Serial.print("after 262143 edges, Q18 = ");
  Serial.println(digitalRead(Q18_PIN));

  digitalWrite(CLK_PIN, LOW);
  digitalWrite(CLK_PIN, HIGH);
  delay(10);
  Serial.print("after 262144 edges, Q18 = ");
  Serial.println(digitalRead(Q18_PIN));
}

void loop() {}
""", wiring=[W("VDD", "5V"), W("VDD2", "5V"), W("VSS", "GND_2"), W("VSS2", "GND_2"),
             W("IN1", "D2"), W("IN2", "GND_1", tie=True), W("RST", "D4"),
             W("Q18", "D3")])

# ------------------------------------------------------------------ CD4042B quad clocked D latch
dip_part("cd4042b", "CD4042B quad clocked D latch",
         "Four D latches with a common CLOCK and a common POLARITY input. Each latch has a true and a complement output.",
         [OUT("Q4", 1, "Q4", "Latch 4 output (true)."),
          OUT("Q1", 2, "Q1", "Latch 1 output (true)."),
          OUT("Q1N", 3, "Q1-bar", "Latch 1 complement output."),
          IN("D1", 4, "D1", "Data input 1."),
          IN("CLK", 5, "CLOCK", "Common clock. Which level transfers data depends on POLARITY."),
          IN("POL", 6, "POLARITY", "Selects the clock level that is transparent. LOW: transparent while CLOCK is LOW. HIGH: transparent while CLOCK is HIGH."),
          IN("D2", 7, "D2", "Data input 2."),
          VSS(8),
          OUT("Q2N", 9, "Q2-bar", "Latch 2 complement output."),
          OUT("Q2", 10, "Q2", "Latch 2 output (true)."),
          OUT("Q3", 11, "Q3", "Latch 3 output (true)."),
          OUT("Q3N", 12, "Q3-bar", "Latch 3 complement output."),
          IN("D3", 13, "D3", "Data input 3."),
          IN("D4", 14, "D4", "Data input 4."),
          OUT("Q4N", 15, "Q4-bar", "Latch 4 complement output."),
          VDD(16)],
         "CD4042B", "TI CD4042B",
         "Four clocked D latches with a shared CLOCK and POLARITY. With POLARITY LOW, each latch is transparent while CLOCK is LOW and holds when CLOCK goes HIGH.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Latches", "4, each with Q and Q-bar outputs"],
          ["Control", "CLOCK and POLARITY, shared by all four"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet Figure 1): POLARITY LOW: Q follows D while CLOCK is LOW, and holds after CLOCK rises. POLARITY HIGH: Q follows D while CLOCK is HIGH, and holds after CLOCK falls.",
          "Pin 1 is Q4, pin 15 is Q4-bar and pin 9 is Q2-bar. The complement outputs are on separate pins, so check each one.",
          "POLARITY is shared, so all four latches use the same clock level.",
          "Pin 16 is VDD and pin 8 is VSS."],
         src("TI CD4042B datasheet (PDF, Harris scan, SCHS040D)", "cd4042b.pdf",
             "terminal assignment and functional diagram (page 1 of the PDF), clock/polarity truth table (page 1, Figure 1)"),
         "Latch while clock rises", "latch_cd4042b", """
// CD4042B quad clocked D latch. POLARITY tied LOW: a latch is transparent while CLOCK is LOW.
// D1..D4 on D2, D3, D4, D5. CLOCK on D6. Q1..Q4 read on D7..D10.
// Set D = 1011 while CLOCK is LOW (Q follows), raise CLOCK (Q holds), change D, Q must not change.

const int D_PIN[4] = {2, 3, 4, 5};
const int CLK_PIN = 6;
const int Q_PIN[4] = {7, 8, 9, 10};

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q1..Q4 = ");
  for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(D_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  pinMode(CLK_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int d[4] = {1, 0, 1, 1};     // D1, D2, D3, D4
  digitalWrite(CLK_PIN, LOW);  // transparent phase
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], d[i]);
  delay(5);
  showQ("clock LOW, D=1011");

  digitalWrite(CLK_PIN, HIGH); // latch
  delay(5);
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], 0);
  delay(5);
  showQ("clock HIGH, D=0000 (should hold)");
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("D1", "D2"), W("D2", "D3"), W("D3", "D4"), W("D4", "D5"),
             W("CLK", "D6"), W("POL", "GND_1", tie=True),
             W("Q1", "D7"), W("Q2", "D8"), W("Q3", "D9"), W("Q4", "D10")])

# ------------------------------------------------------------------ CD4043B quad R/S latch, active HIGH
dip_part("cd4043b", "CD4043B quad 3-state R/S latch (NOR type)",
         "Four R/S latches with set and reset active HIGH and a common ENABLE for the 3-state outputs.",
         [OUT("Q4", 1, "Q4", "Latch 4 output. 3-state: open circuit when ENABLE is LOW."),
          OUT("Q1", 2, "Q1", "Latch 1 output. 3-state."),
          IN("R1", 3, "R1", "Reset for latch 1. Active HIGH."),
          IN("S1", 4, "S1", "Set for latch 1. Active HIGH."),
          IN("EN", 5, "ENABLE", "Output enable. HIGH: outputs driven. LOW: outputs open (high impedance)."),
          IN("S2", 6, "S2", "Set for latch 2. Active HIGH."),
          IN("R2", 7, "R2", "Reset for latch 2. Active HIGH."),
          VSS(8),
          OUT("Q2", 9, "Q2", "Latch 2 output. 3-state."),
          OUT("Q3", 10, "Q3", "Latch 3 output. 3-state."),
          IN("R3", 11, "R3", "Reset for latch 3. Active HIGH."),
          IN("S3", 12, "S3", "Set for latch 3. Active HIGH."),
          NC(13),
          IN("S4", 14, "S4", "Set for latch 4. Active HIGH."),
          IN("R4", 15, "R4", "Reset for latch 4. Active HIGH."),
          VDD(16)],
         "CD4043B", "TI CD4043B / CD4044B",
         "Four cross-coupled R/S latches with active-HIGH set and reset and a 3-state output enable. Set and reset are read as S and R on each latch.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Latches", "4 R/S latches, each with its own S and R"],
          ["Enable", "one common ENABLE (3-state outputs)"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet): S=0, R=0 holds the old Q. S=1, R=0 makes Q HIGH. S=0, R=1 makes Q LOW. S=1, R=1 makes Q HIGH, because the datasheet marks that row as dominated by S=1.",
          "ENABLE LOW puts every output in high impedance. The output pin floats, so tie ENABLE HIGH to drive the outputs.",
          "This is the active-HIGH type. The CD4044B has the same pinout with active-LOW inputs, so do not swap the two parts.",
          "Pin 13 is no-connect. Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4043B / CD4044B datasheet (PDF, Harris scan, SCHS041D)", "cd4043b.pdf",
             "terminal assignments and truth tables (page 1 of the PDF, CD4043B half), recommended supply range (page 2)"),
         "Set and reset four latches", "rs_latch_cd4043b", """
// CD4043B quad R/S latch, active HIGH inputs. ENABLE tied HIGH (outputs driven).
// S1 on D2, R1 on D3, S2 on D4, R2 on D5, S3 on D6, R3 on D7, S4 on D8, R4 on D9.
// Q1..Q4 read on A0..A3.

const int S_PIN[4] = {2, 4, 6, 8};
const int R_PIN[4] = {3, 5, 7, 9};
const int Q_PIN[4] = {A0, A1, A2, A3};

void setLatch(int i, int s, int r) {
  digitalWrite(S_PIN[i], s);
  digitalWrite(R_PIN[i], r);
}

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q1..Q4 = ");
  for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(S_PIN[i], OUTPUT);
    pinMode(R_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 4; i++) setLatch(i, 0, 1);   // reset all: Q = 0000
  delay(5);
  showQ("reset all");

  setLatch(0, 1, 0);                                // set latch 1
  setLatch(2, 1, 0);                                // set latch 3
  for (int i = 1; i < 4; i += 2) setLatch(i, 0, 0); // hold latches 2 and 4 (R = S = 0)
  delay(5);
  showQ("set 1 and 3, hold rest");

  for (int i = 0; i < 4; i++) setLatch(i, 0, 0);   // hold all
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("S1", "D2"), W("R1", "D3"), W("S2", "D4"), W("R2", "D5"),
             W("S3", "D6"), W("R3", "D7"), W("S4", "D8"), W("R4", "D9"),
             W("EN", "5V", tie=True),
             W("Q1", "A0"), W("Q2", "A1"), W("Q3", "A2"), W("Q4", "A3")])

# ------------------------------------------------------------------ CD4044B quad R/S latch, active LOW
dip_part("cd4044b", "CD4044B quad 3-state R/S latch (NAND type)",
         "Four R/S latches with set and reset active LOW and a common ENABLE for the 3-state outputs.",
         [OUT("Q4", 1, "Q4", "Latch 4 output. 3-state: open circuit when ENABLE is LOW."),
          NC(2),
          IN("S1", 3, "S1", "Set for latch 1. Active LOW."),
          IN("R1", 4, "R1", "Reset for latch 1. Active LOW."),
          IN("EN", 5, "ENABLE", "Output enable. HIGH: outputs driven. LOW: outputs open (high impedance)."),
          IN("R2", 6, "R2", "Reset for latch 2. Active LOW."),
          IN("S2", 7, "S2", "Set for latch 2. Active LOW."),
          VSS(8),
          OUT("Q2", 9, "Q2", "Latch 2 output. 3-state."),
          OUT("Q3", 10, "Q3", "Latch 3 output. 3-state."),
          IN("S3", 11, "S3", "Set for latch 3. Active LOW."),
          IN("R3", 12, "R3", "Reset for latch 3. Active LOW."),
          OUT("Q1", 13, "Q1", "Latch 1 output. 3-state."),
          IN("R4", 14, "R4", "Reset for latch 4. Active LOW."),
          IN("S4", 15, "S4", "Set for latch 4. Active LOW."),
          VDD(16)],
         "CD4044B", "TI CD4043B / CD4044B",
         "Four cross-coupled R/S latches with active-LOW set and reset and a 3-state output enable. Same family as the CD4043B, with the inputs inverted.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Latches", "4 R/S latches, each with its own S and R (active LOW)"],
          ["Enable", "one common ENABLE (3-state outputs)"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet): S=1, R=1 holds the old Q. S=0, R=1 makes Q HIGH. S=1, R=0 makes Q LOW. S=0, R=0 is not a hold state: the datasheet marks it as dominated by the R=0 input.",
          "Set and reset are active LOW here. The CD4043B has active-HIGH inputs with the same pin numbers for the outputs, so do not swap them.",
          "ENABLE LOW puts every output in high impedance. Tie ENABLE HIGH to drive the outputs.",
          "Pin 2 is no-connect. Pin 13 is Q1 and pin 1 is Q4, which is not the same order as the CD4043B."],
         src("TI CD4043B / CD4044B datasheet (PDF, Harris scan, SCHS041D)", "cd4044b.pdf",
             "terminal assignment and truth table (page 1 of the PDF, CD4044B half), recommended supply range (page 2)"),
         "Set and reset with active-low inputs", "rs_latch_cd4044b", """
// CD4044B quad R/S latch, active LOW inputs. ENABLE tied HIGH (outputs driven).
// S1 on D2, R1 on D3, S2 on D4, R2 on D5, S3 on D6, R3 on D7, S4 on D8, R4 on D9.
// Q1..Q4 read on A0..A3. Hold = both inputs HIGH.

const int S_PIN[4] = {2, 4, 6, 8};
const int R_PIN[4] = {3, 5, 7, 9};
const int Q_PIN[4] = {A0, A1, A2, A3};

void setLatch(int i, int s, int r) {
  digitalWrite(S_PIN[i], s);
  digitalWrite(R_PIN[i], r);
}

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q1..Q4 = ");
  for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(S_PIN[i], OUTPUT);
    pinMode(R_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 4; i++) setLatch(i, 1, 0);   // reset all: Q = 0000
  delay(5);
  showQ("reset all");

  setLatch(0, 0, 1);                                // set latch 1 (S low)
  setLatch(2, 0, 1);                                // set latch 3
  for (int i = 1; i < 4; i += 2) setLatch(i, 1, 1); // hold latches 2 and 4
  delay(5);
  showQ("set 1 and 3, hold rest");

  for (int i = 0; i < 4; i++) setLatch(i, 1, 1);   // hold all
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("S1", "D2"), W("R1", "D3"), W("S2", "D4"), W("R2", "D5"),
             W("S3", "D6"), W("R3", "D7"), W("S4", "D8"), W("R4", "D9"),
             W("EN", "5V", tie=True),
             W("Q1", "A0"), W("Q2", "A1"), W("Q3", "A2"), W("Q4", "A3")])

# ------------------------------------------------------------------ CD4052B dual 4-channel multiplexer
dip_part("cd4052b", "CD4052B dual 4-channel analog multiplexer",
         "Two 4-channel analog multiplexers sharing select A, B and INHIBIT. The X side is used here as a digital 4-to-1 selector.",
         [AN("YCH0", 1, "Y CH0 IN/OUT", "Y side channel 0. Not used in this example."),
          AN("YCH2", 2, "Y CH2 IN/OUT", "Y side channel 2. Not used in this example."),
          AN("YCOM", 3, "Y COMMON OUT/IN", "Y side common terminal. Not used in this example."),
          AN("YCH3", 4, "Y CH3 IN/OUT", "Y side channel 3. Not used in this example."),
          AN("YCH1", 5, "Y CH1 IN/OUT", "Y side channel 1. Not used in this example."),
          IN("INH", 6, "INH", "Inhibit. HIGH turns all channels off. LOW enables the channel selected by A and B."),
          P("VEE", 7, "gnd", "VEE", "Negative power input. Tied to VSS (0 V) for single-supply use. The datasheet's electrical tests use VEE = 0 V."),
          VSS(8),
          IN("B", 9, "B", "Select input B (weight 2)."),
          IN("A", 10, "A", "Select input A (weight 1)."),
          AN("XCH3", 11, "X CH3 IN/OUT", "X side channel 3 (selected when A = 1 and B = 1)."),
          AN("XCH0", 12, "X CH0 IN/OUT", "X side channel 0 (selected when A = 0 and B = 0)."),
          AN("XCOM", 13, "X COMMON OUT/IN", "X side common terminal (follows the selected channel)."),
          AN("XCH1", 14, "X CH1 IN/OUT", "X side channel 1 (selected when A = 1 and B = 0)."),
          AN("XCH2", 15, "X CH2 IN/OUT", "X side channel 2 (selected when A = 0 and B = 1)."),
          VDD(16, lo=3.0, hi=20.0, note="Digital supply, 3 to 20 V (datasheet features list, digital range).")],
         "CD4052B", "TI CD4051B / CD4052B / CD4053B",
         "Two 4-channel analog multiplexers (X and Y) with a shared A/B select and INHIBIT. Used here as a digital 4-to-1 selector on the X side.",
         [["Digital supply (VDD)", "3 to 20 V"],
          ["Select", "A (weight 1), B (weight 2), INH (inhibit)"],
          ["Channels", "X: CH0 to CH3 to COM. Y: CH0 to CH3 to COM"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet Table 7-1): INH LOW, B = 0, A = 0 selects channel 0; B = 0, A = 1 selects 1; B = 1, A = 0 selects 2; B = 1, A = 1 selects 3. INH HIGH turns every channel off.",
          "The switches are bidirectional. Driving a channel from the Uno while the common pin is read is fine in this example, but do not drive two channels at once.",
          "VEE is a separate pin from VSS. For a single supply, tie VEE to ground.",
          "Pin 8 is VSS and pin 16 is VDD. Digital inputs are rated 3 to 20 V on this part."],
         src("TI CD4051B / CD4052B / CD4053B datasheet (PDF, SCHS470, revised 2026)", "cd4052b.pdf",
             "pin functions (Table 4-2, page 4 of the PDF), truth table (Table 7-1, page 17), digital supply range (features, page 1)"),
         "Select one of four channels", "mux4_cd4052b", """
// CD4052B dual 4-channel multiplexer, X side used as a 4-to-1 selector.
// X CH0..X CH3 on D2..D5 are driven by the Uno (levels 1, 0, 1, 0). X COMMON is read on A0.
// A on D6 (weight 1), B on D7 (weight 2). INH, VEE and VSS are tied to GND. VDD is 5 V.
// Expect COMMON to follow the selected channel: addr 0 -> 1, addr 1 -> 0, addr 2 -> 1, addr 3 -> 0.

const int CH_PIN[4] = {2, 3, 4, 5};
const int COM_PIN = A0;
const int A_PIN = 6;
const int B_PIN = 7;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(CH_PIN[i], OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(COM_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level[4] = {1, 0, 1, 0};
  for (int i = 0; i < 4; i++) digitalWrite(CH_PIN[i], level[i]);

  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    delay(5);
    Serial.print("select ");
    Serial.print(addr);
    Serial.print(" driven ");
    Serial.print(level[addr]);
    Serial.print(" COMMON reads ");
    Serial.println(digitalRead(COM_PIN));
  }
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"), W("VEE", "GND_1"), W("INH", "GND_1", tie=True),
             W("XCH0", "D2"), W("XCH1", "D3"), W("XCH2", "D4"), W("XCH3", "D5"),
             W("XCOM", "A0"), W("A", "D6"), W("B", "D7")])

# ------------------------------------------------------------------ CD4053B triple 2-channel multiplexer
dip_part("cd4053b", "CD4053B triple 2-channel analog switch",
         "Three single-pole double-throw analog switches, each with its own select input (A, B, C) and a shared INHIBIT.",
         [AN("BY", 1, "B channel Y IN/OUT", "B switch, channel Y side."),
          AN("BX", 2, "B channel X IN/OUT", "B switch, channel X side."),
          AN("CY", 3, "C channel Y IN/OUT", "C switch, channel Y side."),
          AN("CCOM", 4, "C common (CX or CY)", "C switch common. Connects to CX when C = 0, to CY when C = 1."),
          AN("CX", 5, "C channel X IN/OUT", "C switch, channel X side."),
          IN("INH", 6, "INH", "Inhibit. HIGH turns all three switches off. LOW enables them."),
          P("VEE", 7, "gnd", "VEE", "Negative power input. Tied to VSS (0 V) for single-supply use. The datasheet's electrical tests use VEE = 0 V."),
          VSS(8),
          IN("C", 9, "C", "Select for the C switch."),
          IN("B", 10, "B", "Select for the B switch."),
          IN("A", 11, "A", "Select for the A switch."),
          AN("AX", 12, "A channel X IN/OUT", "A switch, channel X side (selected when A = 0)."),
          AN("AY", 13, "A channel Y IN/OUT", "A switch, channel Y side (selected when A = 1)."),
          AN("ACOM", 14, "A common (AX or AY)", "A switch common. Connects to AX when A = 0, to AY when A = 1."),
          AN("BCOM", 15, "B common (BX or BY)", "B switch common. Connects to BX when B = 0, to BY when B = 1."),
          VDD(16, lo=3.0, hi=20.0, note="Digital supply, 3 to 20 V (datasheet features list, digital range).")],
         "CD4053B", "TI CD4051B / CD4052B / CD4053B",
         "Three SPDT analog switches with separate select inputs A, B and C and a shared INHIBIT. Used here as one switch selected by A.",
         [["Digital supply (VDD)", "3 to 20 V"],
          ["Switches", "3 SPDT (A, B, C), each with a common pin"],
          ["Select", "A, B, C (each picks X or Y), INH"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet Table 7-1): with INH LOW, A = 0 connects the A common to AX; A = 1 connects it to AY. Same logic for B (BX or BY) and C (CX or CY). INH HIGH opens all switches.",
          "Pin 14 is the A common and pin 12 is AX. The common pin is not the same as the channel pin, so check the number before you wire it.",
          "Unused select inputs must be tied to a rail, not left open. This example ties B and C LOW.",
          "VEE is a separate pin from VSS. For a single supply, tie VEE to ground."],
         src("TI CD4051B / CD4052B / CD4053B datasheet (PDF, SCHS470, revised 2026)", "cd4053b.pdf",
             "pin functions (Table 4-3, page 4 of the PDF), truth table (Table 7-1, page 17), digital supply range (features, page 1)"),
         "Switch one SPDT with A", "spdt_cd4053b", """
// CD4053B triple SPDT switch. A on D2 selects AX (A = 0) or AY (A = 1).
// AX is driven HIGH from D5. AY is driven LOW from D6. The A common (pin 14) is read on A0.
// Expect COMMON HIGH when A = 0 and LOW when A = 1. B and C are tied LOW, INH tied LOW.

const int A_PIN = 2;
const int AX_PIN = 5;
const int AY_PIN = 6;
const int ACOM_PIN = A0;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(AX_PIN, OUTPUT);
  digitalWrite(AX_PIN, HIGH);
  pinMode(AY_PIN, OUTPUT);
  digitalWrite(AY_PIN, LOW);
  pinMode(ACOM_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(A_PIN, LOW);     // A = 0 selects AX
  delay(5);
  Serial.print("A=0 COMMON reads ");
  Serial.println(digitalRead(ACOM_PIN));

  digitalWrite(A_PIN, HIGH);    // A = 1 selects AY (driven LOW)
  delay(5);
  Serial.print("A=1 COMMON reads ");
  Serial.println(digitalRead(ACOM_PIN));
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"), W("VEE", "GND_1"), W("INH", "GND_1", tie=True),
             W("A", "D2"), W("B", "GND_1", tie=True), W("C", "GND_1", tie=True),
             W("AX", "D5"), W("AY", "D6"), W("ACOM", "A0")])

# ------------------------------------------------------------------ CD4555B / CD4556B dual 1-of-4 decoders
dip_part("cd4555b", "CD4555B dual 1-of-4 decoder (outputs high on select)",
         "Two 1-of-4 decoders with active-LOW enables. The selected output goes HIGH. Only one half is wired in this example.",
         [IN("EN1", 1, "E-bar (half 1)", "Enable for half 1, active LOW. HIGH forces all four outputs LOW."),
          IN("A1", 2, "A (half 1)", "Select bit A (weight 1) for half 1."),
          IN("B1", 3, "B (half 1)", "Select bit B (weight 2) for half 1."),
          OUT("Q0", 4, "Q0 (half 1)", "Output 0 of half 1. HIGH when selected."),
          OUT("Q1", 5, "Q1 (half 1)", "Output 1 of half 1. HIGH when selected."),
          OUT("Q2", 6, "Q2 (half 1)", "Output 2 of half 1. HIGH when selected."),
          OUT("Q3", 7, "Q3 (half 1)", "Output 3 of half 1. HIGH when selected."),
          VSS(8),
          OUT("Q3B", 9, "Q3 (half 2)", "Output 3 of half 2."),
          OUT("Q2B", 10, "Q2 (half 2)", "Output 2 of half 2."),
          OUT("Q1B", 11, "Q1 (half 2)", "Output 1 of half 2."),
          OUT("Q0B", 12, "Q0 (half 2)", "Output 0 of half 2."),
          IN("B2", 13, "B (half 2)", "Select bit B for half 2."),
          IN("A2", 14, "A (half 2)", "Select bit A for half 2."),
          IN("EN2", 15, "E-bar (half 2)", "Enable for half 2, active LOW."),
          VDD(16)],
         "CD4555B", "TI CD4555B / CD4556B",
         "Dual 1-of-4 decoder or demultiplexer. The addressed output goes HIGH when the enable is LOW. The CD4556B is the same pinout with active-LOW outputs.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Select", "A (weight 1), B (weight 2), per half"],
          ["Enable", "E-bar, active LOW, per half"],
          ["Outputs", "Q0 to Q3 per half, active HIGH on select"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet): E-bar HIGH: all outputs LOW for both A and B. E-bar LOW: the output selected by B and A goes HIGH (A = 0, B = 0 gives Q0; A = 1, B = 0 gives Q1; A = 0, B = 1 gives Q2; A = 1, B = 1 gives Q3).",
          "The CD4555B has outputs that go HIGH on select. The CD4556B has the same pinout with outputs that go LOW on select, so check the part number before using the output polarity.",
          "The two halves share VSS and VDD only. Each half has its own A, B and E-bar pins.",
          "Pin 1 is the half-1 enable and pin 15 the half-2 enable. Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4555B / CD4556B datasheet (PDF, Harris scan, SCHS087D)", "cd4555b.pdf",
             "terminal assignment (page 1 of the PDF), truth table (page 3 of the PDF), recommended supply range (page 1)"),
         "Decode with one half", "dec14_cd4555b", """
// CD4555B dual 1-of-4 decoder, half 1 used. E-bar on D4 (LOW enables), A on D2, B on D3.
// Outputs Q0..Q3 read on A0..A3. The selected output goes HIGH.
// Half 2: E-bar tied HIGH (disabled), A and B tied LOW, outputs open.

const int A_PIN = 2;
const int B_PIN = 3;
const int EBAR_PIN = 4;
const int Q_PIN[4] = {A0, A1, A2, A3};

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(EBAR_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void report(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q3 Q2 Q1 Q0 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void loop() {
  digitalWrite(EBAR_PIN, LOW);     // enabled
  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(": ");
    report("enabled");
  }
  digitalWrite(EBAR_PIN, HIGH);    // disabled: all outputs LOW
  delay(5);
  report("disabled (E-bar HIGH)");
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("EN1", "D4"), W("A1", "D2"), W("B1", "D3"),
             W("Q0", "A0"), W("Q1", "A1"), W("Q2", "A2"), W("Q3", "A3"),
             W("EN2", "5V", tie=True), W("A2", "GND_1", tie=True), W("B2", "GND_1", tie=True)])

dip_part("cd4556b", "CD4556B dual 1-of-4 decoder (outputs low on select)",
         "Two 1-of-4 decoders with active-LOW enables. The selected output goes LOW and the others stay HIGH. Only one half is wired in this example.",
         [IN("EN1", 1, "E-bar (half 1)", "Enable for half 1, active LOW. HIGH forces all four outputs HIGH."),
          IN("A1", 2, "A (half 1)", "Select bit A (weight 1) for half 1."),
          IN("B1", 3, "B (half 1)", "Select bit B (weight 2) for half 1."),
          OUT("Q0N", 4, "Q0-bar (half 1)", "Output 0 of half 1. LOW when selected, HIGH otherwise."),
          OUT("Q1N", 5, "Q1-bar (half 1)", "Output 1 of half 1. LOW when selected, HIGH otherwise."),
          OUT("Q2N", 6, "Q2-bar (half 1)", "Output 2 of half 1. LOW when selected, HIGH otherwise."),
          OUT("Q3N", 7, "Q3-bar (half 1)", "Output 3 of half 1. LOW when selected, HIGH otherwise."),
          VSS(8),
          OUT("Q3NB", 9, "Q3-bar (half 2)", "Output 3 of half 2."),
          OUT("Q2NB", 10, "Q2-bar (half 2)", "Output 2 of half 2."),
          OUT("Q1NB", 11, "Q1-bar (half 2)", "Output 1 of half 2."),
          OUT("Q0NB", 12, "Q0-bar (half 2)", "Output 0 of half 2."),
          IN("B2", 13, "B (half 2)", "Select bit B for half 2."),
          IN("A2", 14, "A (half 2)", "Select bit A for half 2."),
          IN("EN2", 15, "E-bar (half 2)", "Enable for half 2, active LOW."),
          VDD(16)],
         "CD4556B", "TI CD4555B / CD4556B",
         "Dual 1-of-4 decoder with active-LOW outputs. The addressed output goes LOW when the enable is LOW. Same pinout as the CD4555B.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Select", "A (weight 1), B (weight 2), per half"],
          ["Enable", "E-bar, active LOW, per half"],
          ["Outputs", "Q0-bar to Q3-bar per half, active LOW on select"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet): E-bar HIGH: all outputs HIGH for both A and B. E-bar LOW: the output selected by B and A goes LOW and the other three stay HIGH.",
          "The output labels have overbars. The CD4555B has the same pinout with outputs that go HIGH on select, so the output polarity is the only difference.",
          "Pin 1 is the half-1 enable and pin 15 the half-2 enable. Pin 8 is VSS and pin 16 is VDD.",
          "Half 2 is not used here. Tie its enable, A and B pins to a rail."],
         src("TI CD4555B / CD4556B datasheet (PDF, Harris scan, SCHS087D)", "cd4556b.pdf",
             "terminal assignment (page 1 of the PDF, CD4556B drawing), truth table (page 3 of the PDF)"),
         "Decode with active-low outputs", "dec14n_cd4556b", """
// CD4556B dual 1-of-4 decoder, half 1 used, active-LOW outputs. E-bar on D4 (LOW enables), A on D2, B on D3.
// Q0-bar..Q3-bar read on A0..A3. The selected output is LOW, the other three are HIGH.

const int A_PIN = 2;
const int B_PIN = 3;
const int EBAR_PIN = 4;
const int QN_PIN[4] = {A0, A1, A2, A3};

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(EBAR_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(QN_PIN[i], INPUT);
  Serial.begin(9600);
}

void report(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q3-bar Q2-bar Q1-bar Q0-bar = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(QN_PIN[i]));
  Serial.println();
}

void loop() {
  digitalWrite(EBAR_PIN, LOW);     // enabled
  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(": ");
    report("enabled");
  }
  digitalWrite(EBAR_PIN, HIGH);    // disabled: all outputs HIGH
  delay(5);
  report("disabled (E-bar HIGH)");
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("EN1", "D4"), W("A1", "D2"), W("B1", "D3"),
             W("Q0N", "A0"), W("Q1N", "A1"), W("Q2N", "A2"), W("Q3N", "A3"),
             W("EN2", "5V", tie=True), W("A2", "GND_1", tie=True), W("B2", "GND_1", tie=True)])

# ------------------------------------------------------------------ CD4514B / CD4515B 4-bit latch and 4-to-16 decoder
_LATCH_DEC_PINS = [
    IN("STB", 1, "STROBE", "Strobe. HIGH: the latches are transparent and the decoder follows DATA. LOW: the latches hold the last data."),
    IN("D1", 2, "DATA 1", "Data input 1 (bit 0, weight 1). The logic diagram feeds it to decoder input A."),
    IN("D2", 3, "DATA 2", "Data input 2 (bit 1, weight 2). Feeds decoder input B."),
    OUT("S7", 4, "S7", "Decoder output 7."),
    OUT("S6", 5, "S6", "Decoder output 6."),
    OUT("S5", 6, "S5", "Decoder output 5."),
    OUT("S4", 7, "S4", "Decoder output 4."),
    OUT("S3", 8, "S3", "Decoder output 3."),
    OUT("S1", 9, "S1", "Decoder output 1."),
    OUT("S2", 10, "S2", "Decoder output 2."),
    OUT("S0", 11, "S0", "Decoder output 0."),
    VSS(12),
    OUT("S13", 13, "S13", "Decoder output 13."),
    OUT("S12", 14, "S12", "Decoder output 12."),
    OUT("S15", 15, "S15", "Decoder output 15."),
    OUT("S14", 16, "S14", "Decoder output 14."),
    OUT("S9", 17, "S9", "Decoder output 9."),
    OUT("S8", 18, "S8", "Decoder output 8."),
    OUT("S11", 19, "S11", "Decoder output 11."),
    OUT("S10", 20, "S10", "Decoder output 10."),
    IN("D3", 21, "DATA 3", "Data input 3 (bit 2, weight 4). Feeds decoder input C."),
    IN("D4", 22, "DATA 4", "Data input 4 (bit 3, weight 8). Feeds decoder input D."),
    IN("INH", 23, "INHIBIT", "Inhibit. HIGH forces every output to its inhibited level (all LOW on CD4514B, all HIGH on CD4515B)."),
    VDD(24),
]

_LATCH_DEC_SPECS = [["Supply (VDD)", "3 to 18 V (recommended range)"],
                    ["Data", "4-bit latch, STROBE, DATA 1 to DATA 4 (bit 0 to bit 3)"],
                    ["Outputs", "16 decoded outputs S0 to S15"],
                    ["Package", "DIP-24"]]

_LATCH_DEC_WIRING = [W("VDD", "5V"), W("VSS", "GND_1"),
                     W("STB", "D2"), W("D1", "D3"), W("D2", "D4"), W("D3", "D5"), W("D4", "D6"),
                     W("INH", "GND_1", tie=True),
                     W("S0", "A0"), W("S3", "A1"), W("S9", "A2"), W("S15", "A3")]

dip_part("cd4514b", "CD4514B 4-bit latch and 4-to-16 line decoder (outputs high on select)",
         "A 4-bit strobed latch feeding a 4-to-16 decoder. The selected output goes HIGH. INHIBIT forces all outputs LOW.",
         _LATCH_DEC_PINS,
         "CD4514B", "TI CD4514B / CD4515B",
         "A 4-bit strobed latch and a 4-to-16 line decoder. The addressed output (S0 to S15) goes HIGH. The CD4515B is the same with active-LOW selection.",
         _LATCH_DEC_SPECS,
         ["Decode table (datasheet, STROBE = 1): DATA 4 DATA 3 DATA 2 DATA 1 (MSB to LSB) pick the output: 0000 gives S0 and 1111 gives S15. The selected output is HIGH on the CD4514B.",
          "The latches hold the data present when STROBE falls. Changing DATA while STROBE is LOW does nothing.",
          "INHIBIT HIGH forces all outputs LOW on the CD4514B. The CD4515B uses the opposite polarity, so do not mix them up.",
          "Pin 1 is STROBE, pin 23 is INHIBIT. Pin 12 is VSS and pin 24 is VDD. Output numbers are not in pin order (S3 is pin 8, S1 is pin 9)."],
         src("TI CD4514B / CD4515B datasheet (PDF, Harris scan, SCHS074A)", "cd4514b.pdf",
             "terminal assignment (page 4 of the PDF), decode truth table (page 4), logic diagram (Figure 13, page 3)"),
         "Decode with a strobe", "dec16_cd4514b", """
// CD4514B 4-bit latch and 4-to-16 decoder. STROBE on D2 (HIGH = transparent).
// DATA 1 (bit 0) on D3, DATA 2 on D4, DATA 3 on D5, DATA 4 (bit 3) on D6. INHIBIT tied LOW.
// Outputs S0, S3, S9, S15 read on A0..A3. The selected output is HIGH.

const int STROBE_PIN = 2;
const int DATA_PIN[4] = {3, 4, 5, 6};
const int READ_PIN[4] = {A0, A1, A2, A3};   // S0, S3, S9, S15

void setup() {
  pinMode(STROBE_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(DATA_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(READ_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 16; n++) {
    for (int bit = 0; bit < 4; bit++) digitalWrite(DATA_PIN[bit], (n >> bit) & 1);
    digitalWrite(STROBE_PIN, HIGH);   // transparent: decoder follows DATA
    delay(5);
    digitalWrite(STROBE_PIN, LOW);    // latch holds the value
    delay(5);
    Serial.print("data ");
    Serial.print(n);
    Serial.print("  S0 S3 S9 S15 = ");
    for (int i = 0; i < 4; i++) Serial.print(digitalRead(READ_PIN[i]));
    Serial.println();
    delay(500);
  }
  delay(2000);
}
""", wiring=_LATCH_DEC_WIRING,
         extra_notes="Pin 24 (VDD) and pin 12 (VSS) are the supply pins. The four read outputs are S0, S3, S9 and S15.")

dip_part("cd4515b", "CD4515B 4-bit latch and 4-to-16 line decoder (outputs low on select)",
         "A 4-bit strobed latch feeding a 4-to-16 decoder. The selected output goes LOW and the others stay HIGH. INHIBIT forces all outputs HIGH.",
         _LATCH_DEC_PINS,
         "CD4515B", "TI CD4514B / CD4515B",
         "A 4-bit strobed latch and a 4-to-16 line decoder with active-LOW selection. The addressed output (S0 to S15) goes LOW. The CD4514B is the same pinout with active-HIGH selection.",
         _LATCH_DEC_SPECS,
         ["Decode table (datasheet, STROBE = 1): the output picked by DATA 4, DATA 3, DATA 2, DATA 1 goes LOW. The other fifteen outputs are HIGH.",
          "INHIBIT HIGH forces all outputs HIGH on the CD4515B. The CD4514B uses the opposite polarity, so do not mix them up.",
          "The latches hold the data present when STROBE falls. Changing DATA while STROBE is LOW does nothing.",
          "Pin 1 is STROBE, pin 23 is INHIBIT. Pin 12 is VSS and pin 24 is VDD. Output numbers are not in pin order."],
         src("TI CD4514B / CD4515B datasheet (PDF, Harris scan, SCHS074A)", "cd4515b.pdf",
             "terminal assignment (page 4 of the PDF, shared with CD4514B), decode truth table (page 4), logic diagram (Figure 13, page 3)"),
         "Decode with active-low output", "dec16n_cd4515b", """
// CD4515B 4-bit latch and 4-to-16 decoder. Same wiring as CD4514B: STROBE on D2, DATA 1..4 on D3..D6,
// INHIBIT tied LOW. Outputs S0, S3, S9, S15 read on A0..A3. The selected output is LOW (others HIGH).

const int STROBE_PIN = 2;
const int DATA_PIN[4] = {3, 4, 5, 6};
const int READ_PIN[4] = {A0, A1, A2, A3};   // S0, S3, S9, S15

void setup() {
  pinMode(STROBE_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(DATA_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(READ_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 16; n++) {
    for (int bit = 0; bit < 4; bit++) digitalWrite(DATA_PIN[bit], (n >> bit) & 1);
    digitalWrite(STROBE_PIN, HIGH);
    delay(5);
    digitalWrite(STROBE_PIN, LOW);
    delay(5);
    Serial.print("data ");
    Serial.print(n);
    Serial.print("  S0 S3 S9 S15 = ");
    for (int i = 0; i < 4; i++) Serial.print(digitalRead(READ_PIN[i]));
    Serial.println();
    delay(500);
  }
  delay(2000);
}
""", wiring=_LATCH_DEC_WIRING,
         extra_notes="Same drawing as the CD4514B. The CD4515B uses active-LOW selection, and its logic diagram has extra inverters on the outputs.")

# ------------------------------------------------------------------ CD4073B triple 3-input AND
dip_part("cd4073b", "CD4073B triple 3-input AND gate",
         "Three independent 3-input AND gates. Each output is HIGH only when all three of its inputs are HIGH.",
         [IN("A", 1, "A", "Input A of gate J (A, B, C)."),
          IN("B", 2, "B", "Input B of gate J."),
          IN("D", 3, "D", "Input D of gate K (D, E, F)."),
          IN("E", 4, "E", "Input E of gate K."),
          IN("F", 5, "F", "Input F of gate K."),
          OUT("K", 6, "K", "Output K = D.E.F (AND, not inverted)."),
          VSS(7),
          IN("C", 8, "C", "Input C of gate J."),
          OUT("J", 9, "J", "Output J = A.B.C (AND, not inverted)."),
          OUT("L", 10, "L", "Output L = G.H.I (AND, not inverted)."),
          IN("I", 11, "I", "Input I of gate L (G, H, I)."),
          IN("H", 12, "H", "Input H of gate L."),
          IN("G", 13, "G", "Input G of gate L."),
          VDD(14)],
         "CD4073B", "TI CD4073B",
         "Three 3-input AND gates in the 4000B family (3 to 18 V). Outputs are buffered and not inverted.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Gates", "3 x AND3: J = A.B.C, K = D.E.F, L = G.H.I"],
          ["Package", "DIP-14"]],
         ["The three gates are A-B-C to J, D-E-F to K, and G-H-I to L. Pin order is not in gate order: pin 6 is K, pin 9 is J, pin 10 is L.",
          "Every unused input must go to a rail. A floating input on this family can oscillate and draw extra current.",
          "AND outputs are HIGH only when all three inputs are HIGH. One LOW input is enough to make the output LOW.",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4073B datasheet (PDF, Harris scan, SCHS057C)", "cd4073b.pdf",
             "terminal assignments (page 4 of the PDF, CD4073B drawing), recommended supply range (page 2)"),
         "Test the AND gates", "and3_cd4073b", """
// CD4073B triple 3-input AND. Inputs A, B, C on D2, D3, D4 feed J (pin 9), read on A0.
// Input D on D5 with E and F tied HIGH makes K = D (pin 6), read on A1.
// G, H and I are tied LOW. L (pin 10) is not wired.

const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN = 4;
const int D_PIN = 5;
const int J_PIN = A0;
const int K_PIN = A1;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    digitalWrite(C_PIN, (n >> 2) & 1);
    digitalWrite(D_PIN, HIGH);
    delay(5);
    Serial.print("ABC=");
    Serial.print(n);
    Serial.print("  J=");
    Serial.print(digitalRead(J_PIN));
    Serial.print("  K(D=1)=");
    Serial.print(digitalRead(K_PIN));
    digitalWrite(D_PIN, LOW);
    delay(5);
    Serial.print("  K(D=0)=");
    Serial.println(digitalRead(K_PIN));
    delay(300);
  }
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_1"),
             W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"),
             W("E", "5V", tie=True), W("F", "5V", tie=True),
             W("G", "GND_1", tie=True), W("H", "GND_1", tie=True), W("I", "GND_1", tie=True),
             W("J", "A0"), W("K", "A1")])

# ------------------------------------------------------------------ CD4048B expandable 8-input gate
dip_part("cd4048b", "CD4048B expandable 8-input gate",
         "One 8-input multifunction gate. Four control inputs (Ka to Kd) choose NOR, OR, AND, NAND or a mix, with a 3-state output.",
         [OUT("J", 1, "J (output)", "Output J. Function set by Ka, Kb, Kc. 3-state when Kd is LOW."),
          IN("KD", 2, "Kd", "Output control. HIGH: normal output. LOW: output is high impedance."),
          IN("H", 3, "H", "Gate input H."),
          IN("G", 4, "G", "Gate input G."),
          IN("F", 5, "F", "Gate input F."),
          IN("E", 6, "E", "Gate input E."),
          IN("KB", 7, "Kb", "Function select bit b."),
          VSS(8),
          IN("KC", 9, "Kc", "Function select bit c."),
          IN("KA", 10, "Ka", "Function select bit a."),
          IN("D", 11, "D", "Gate input D."),
          IN("C", 12, "C", "Gate input C."),
          IN("B", 13, "B", "Gate input B."),
          IN("A", 14, "A", "Gate input A."),
          IN("EXP", 15, "EXPAND", "Expand input. Tie LOW when not expanding to more inputs."),
          VDD(16)],
         "CD4048B", "TI CD4048B",
         "An 8-input gate that can act as NOR, OR, AND, NAND, AND/NOR or AND/OR, selected by three control bits, with a 3-state output.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Inputs", "8 (A to H) plus EXPAND"],
          ["Function select", "Ka, Kb, Kc (function), Kd (output enable)"],
          ["Package", "DIP-16"]],
         ["Function table (datasheet, EXPAND = 0): Ka Kb Kc = 000 gives NOR, 001 OR, 010 OR/AND, 011 OR/NAND, 100 AND, 101 NAND, 110 AND/NOR, 111 AND/OR.",
          "Unused inputs must go to a rail. The datasheet ties them to VSS for the NOR/OR functions (Ka = 0) and to VDD for the AND functions (Ka = 1).",
          "Kd = 0 makes the output high impedance. Tie Kd HIGH for a normal output.",
          "Pin 8 is VSS and pin 16 is VDD. Pin 15 is EXPAND, which must be LOW unless you are cascading."],
         src("TI CD4048B datasheet (PDF, Harris scan, SCHS045C)", "cd4048b.pdf",
             "terminal assignment (page 1 of the PDF), function truth table with Ka/Kb/Kc and unused-input rule (page 4)"),
         "NOR of four inputs", "nor8_cd4048b", """
// CD4048B expandable 8-input gate in NOR mode: Ka = Kb = Kc = 0 and Kd = 1, EXPAND = 0.
// Inputs A, B, C, D on D2..D5. E..H are tied LOW (unused, to VSS for this mode).
// J is read on A0. Expected: J = NOT(A OR B OR C OR D). J is HIGH only when all four are LOW.

const int IN_PIN[4] = {2, 3, 4, 5};   // A, B, C, D
const int J_PIN = A0;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(J_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 16; n++) {
    for (int i = 0; i < 4; i++) digitalWrite(IN_PIN[i], (n >> i) & 1);
    delay(5);
    int expected = (n == 0) ? 1 : 0;
    Serial.print("ABCD=");
    Serial.print(n);
    Serial.print("  J=");
    Serial.print(digitalRead(J_PIN));
    Serial.print("  expected=");
    Serial.println(expected);
    delay(300);
  }
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_2"),
             W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"),
             W("E", "GND_1", tie=True), W("F", "GND_1", tie=True), W("G", "GND_1", tie=True), W("H", "GND_1", tie=True),
             W("EXP", "GND_1", tie=True), W("KA", "GND_1", tie=True), W("KB", "GND_1", tie=True), W("KC", "GND_1", tie=True),
             W("KD", "5V", tie=True),
             W("J", "A0")])

# ------------------------------------------------------------------ CD4076B 4-bit D register with 3-state outputs
dip_part("cd4076b", "CD4076B 4-bit D register with 3-state outputs",
         "Four D flip-flops with a common clock, a common reset, data-input disables and 3-state outputs.",
         [IN("OM", 1, "OUTPUT DISABLE M", "Output disable M. HIGH puts Q1 to Q4 in high impedance. Sequential operation is not affected."),
          IN("ON", 2, "OUTPUT DISABLE N", "Output disable N. HIGH puts Q1 to Q4 in high impedance."),
          OUT("Q1", 3, "Q1", "Register output 1 (3-state)."),
          OUT("Q2", 4, "Q2", "Register output 2 (3-state)."),
          OUT("Q3", 5, "Q3", "Register output 3 (3-state)."),
          OUT("Q4", 6, "Q4", "Register output 4 (3-state)."),
          IN("CLK", 7, "CLOCK", "Clock. Data is loaded on the rising edge when G1 and G2 are LOW."),
          VSS(8),
          IN("G1", 9, "G1 (data input disable)", "Data input disable 1. HIGH holds the register while G2 is LOW."),
          IN("G2", 10, "G2 (data input disable)", "Data input disable 2. HIGH holds the register while G1 is LOW."),
          IN("D4", 11, "DATA 4", "Data input 4."),
          IN("D3", 12, "DATA 3", "Data input 3."),
          IN("D2", 13, "DATA 2", "Data input 2."),
          IN("D1", 14, "DATA 1", "Data input 1."),
          IN("RST", 15, "RESET", "Active HIGH. Clears all four outputs to 0 asynchronously."),
          VDD(16)],
         "CD4076B", "TI CD4076B",
         "A 4-bit D register. Data loads on the rising clock edge. Outputs have 3-state control and the register has a reset and two data-input disables.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Data", "4 bits (DATA 1 to DATA 4), loaded on the rising CLOCK edge"],
          ["Control", "RESET (HIGH clears), G1 and G2 (data input disables), OUTPUT DISABLE M and N"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet): RESET HIGH clears Q to 0. With RESET LOW and both G1 and G2 LOW, a rising CLOCK loads D into Q. Any HIGH on G1 or G2 holds Q on a rising clock edge.",
          "OUTPUT DISABLE M or N HIGH puts the outputs in high impedance. The register keeps counting internally, so the data is still there when the output is enabled again.",
          "Pins 1 and 2 are both output-disable inputs, so both must be LOW to drive the outputs. Pin 8 is VSS and pin 16 is VDD.",
          "Pin 14 is DATA 1 and pin 11 is DATA 4. The numbers run backwards from the output numbers."],
         src("TI CD4076B datasheet (PDF, Harris scan, SCHS059C)", "cd4076b.pdf",
             "terminal assignment (page 1 of the PDF), truth table (page 2), recommended supply range (page 1)"),
         "Load and hold a 4-bit register", "reg4_cd4076b", """
// CD4076B 4-bit D register. Output disables M and N tied LOW (outputs on), G1 and G2 tied LOW (data enabled),
// RESET tied LOW. DATA 1..4 on D2..D5, CLOCK on D6, Q1..Q4 read on A0..A3.
// Data changes while CLOCK is LOW do not reach Q. A rising edge loads it.

const int D_PIN[4] = {2, 3, 4, 5};
const int CLK_PIN = 6;
const int Q_PIN[4] = {A0, A1, A2, A3};

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q4 Q3 Q2 Q1 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(D_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  int patterns[4] = {10, 5, 15, 0};   // 1010, 0101, 1111, 0000 (DATA 1 is bit 0)
  for (int k = 0; k < 4; k++) {
    int p = patterns[k];
    for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (p >> i) & 1);
    delay(5);
    showQ("data set, clock LOW  ");   // Q should still show the previous value
    digitalWrite(CLK_PIN, HIGH);      // rising edge loads
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    showQ("after rising edge     ");
    delay(1000);
  }
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_1"),
             W("OM", "GND_1", tie=True), W("ON", "GND_1", tie=True), W("G1", "GND_1", tie=True),
             W("G2", "GND_1", tie=True), W("RST", "GND_1", tie=True),
             W("D1", "D2"), W("D2", "D3"), W("D3", "D4"), W("D4", "D5"), W("CLK", "D6"),
             W("Q1", "A0"), W("Q2", "A1"), W("Q3", "A2"), W("Q4", "A3")])

# ------------------------------------------------------------------ CD4508B dual 4-bit latch (section A used)
dip_part("cd4508b", "CD4508B dual 4-bit latch with 3-state outputs",
         "Two 4-bit latches, each with its own STROBE, RESET and OUTPUT DISABLE. Only section A is wired in this example.",
         [IN("RSTA", 1, "RESET A", "Reset for latch A. HIGH clears the Q outputs (when OUTPUT DISABLE A is LOW)."),
          IN("STA", 2, "STROBE A", "Strobe for latch A. HIGH: Q follows D. LOW: Q holds the value it had."),
          IN("ODA", 3, "OUTPUT DISABLE A", "Output disable A. HIGH puts Q0A to Q3A in high impedance."),
          IN("D0A", 4, "D0A", "Data input 0 of latch A (bit 0)."),
          OUT("Q0A", 5, "Q0A", "Output 0 of latch A (3-state)."),
          IN("D1A", 6, "D1A", "Data input 1 of latch A (bit 1)."),
          OUT("Q1A", 7, "Q1A", "Output 1 of latch A (3-state)."),
          IN("D2A", 8, "D2A", "Data input 2 of latch A (bit 2)."),
          OUT("Q2A", 9, "Q2A", "Output 2 of latch A (3-state)."),
          IN("D3A", 10, "D3A", "Data input 3 of latch A (bit 3)."),
          OUT("Q3A", 11, "Q3A", "Output 3 of latch A (3-state)."),
          VSS(12),
          IN("RSTB", 13, "RESET B", "Reset for latch B."),
          IN("STB", 14, "STROBE B", "Strobe for latch B."),
          IN("ODB", 15, "OUTPUT DISABLE B", "Output disable B."),
          IN("D0B", 16, "D0B", "Data input 0 of latch B."),
          OUT("Q0B", 17, "Q0B", "Output 0 of latch B (3-state)."),
          IN("D1B", 18, "D1B", "Data input 1 of latch B."),
          OUT("Q1B", 19, "Q1B", "Output 1 of latch B (3-state)."),
          IN("D2B", 20, "D2B", "Data input 2 of latch B."),
          OUT("Q2B", 21, "Q2B", "Output 2 of latch B (3-state)."),
          IN("D3B", 22, "D3B", "Data input 3 of latch B."),
          OUT("Q3B", 23, "Q3B", "Output 3 of latch B (3-state)."),
          VDD(24)],
         "CD4508B", "TI CD4508B",
         "Two 4-bit transparent latches with strobe, reset and 3-state output disable. Each section is independent.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Sections", "2 x 4-bit latch (A and B), each with STROBE, RESET, OUTPUT DISABLE"],
          ["Outputs", "3-state"],
          ["Package", "DIP-24"]],
         ["Truth table (datasheet): RESET LOW, OUTPUT DISABLE LOW, STROBE HIGH: Q = D. STROBE LOW: Q holds (latched). RESET HIGH with OUTPUT DISABLE LOW: Q = 0. OUTPUT DISABLE HIGH: Q is high impedance.",
          "Unused section inputs must be tied to a rail. In this example section B inputs are all tied LOW.",
          "Pin 12 is VSS and pin 24 is VDD. Each section has its own STROBE (pins 2 and 14), so the two latches can be loaded separately.",
          "The datasheet truth table does not show what happens to the stored value during OUTPUT DISABLE. Do not rely on it; reload the latch after the disable is released."],
         src("TI CD4508B datasheet (PDF, Harris scan, SCHS070B)", "cd4508b.pdf",
             "terminal assignment (page 4 of the PDF), truth table (page 2), recommended supply range (page 1)"),
         "Latch a nibble", "latch4_cd4508b", """
// CD4508B dual 4-bit latch, section A used. STROBE A on D2, RESET A and OUTPUT DISABLE A tied LOW.
// D0A..D3A on D3..D6 (bit 0 to bit 3). Q0A..Q3A read on A0..A3. Section B inputs tied LOW.
// STROBE HIGH: outputs follow the data. STROBE LOW: outputs hold the last value.

const int STROBE_PIN = 2;
const int D_PIN[4] = {3, 4, 5, 6};
const int Q_PIN[4] = {A0, A1, A2, A3};

void showQ(const char* tag) {
  Serial.print(tag);
  Serial.print("  Q3 Q2 Q1 Q0 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println();
}

void setData(int v) {
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (v >> i) & 1);
}

void setup() {
  pinMode(STROBE_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) {
    pinMode(D_PIN[i], OUTPUT);
    pinMode(Q_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(STROBE_PIN, HIGH);   // transparent
  setData(10);                      // 1010
  delay(5);
  showQ("strobe HIGH, D=1010 ");

  digitalWrite(STROBE_PIN, LOW);    // latch
  setData(5);                       // 0101
  delay(5);
  showQ("strobe LOW,  D=0101 ");    // should still show 1010

  digitalWrite(STROBE_PIN, HIGH);
  delay(5);
  showQ("strobe HIGH, D=0101 ");    // now 0101
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_1"),
             W("RSTA", "GND_1", tie=True), W("STA", "D2"), W("ODA", "GND_1", tie=True),
             W("D0A", "D3"), W("D1A", "D4"), W("D2A", "D5"), W("D3A", "D6"),
             W("Q0A", "A0"), W("Q1A", "A1"), W("Q2A", "A2"), W("Q3A", "A3"),
             W("RSTB", "GND_1", tie=True), W("STB", "GND_1", tie=True), W("ODB", "GND_1", tie=True),
             W("D0B", "GND_1", tie=True), W("D1B", "GND_1", tie=True), W("D2B", "GND_1", tie=True), W("D3B", "GND_1", tie=True)])

# ------------------------------------------------------------------ CD40161B 4-bit binary counter, asynchronous clear
dip_part("cd40161b", "CD40161B 4-bit synchronous binary counter (asynchronous clear)",
         "Synchronous 4-bit binary counter with a parallel load, two count enables, an asynchronous active-LOW clear and a carry output.",
         [IN("CLR", 1, "CLEAR", "Asynchronous clear, active LOW. LOW sets Q1 to Q4 to 0 at once, whatever the clock is doing."),
          IN("CLK", 2, "CLOCK", "Clock. Counts and loads on the rising edge."),
          IN("P1", 3, "P1", "Parallel data input 1 (bit 0)."),
          IN("P2", 4, "P2", "Parallel data input 2 (bit 1)."),
          IN("P3", 5, "P3", "Parallel data input 3 (bit 2)."),
          IN("P4", 6, "P4", "Parallel data input 4 (bit 3)."),
          IN("PE", 7, "PE", "Parallel enable. HIGH (with TE HIGH) lets the counter count. LOW holds it."),
          VSS(8),
          IN("LOAD", 9, "LOAD", "Parallel load, active LOW. LOW loads P1 to P4 on the next rising clock."),
          IN("TE", 10, "TE", "Count enable (terminal count). HIGH (with PE HIGH) lets the counter count."),
          OUT("Q4", 11, "Q4", "Counter output bit 3 (weight 8)."),
          OUT("Q3", 12, "Q3", "Counter output bit 2 (weight 4)."),
          OUT("Q2", 13, "Q2", "Counter output bit 1 (weight 2)."),
          OUT("Q1", 14, "Q1", "Counter output bit 0 (weight 1)."),
          OUT("CO", 15, "CARRY OUT", "Carry output, used to cascade counters. The datasheet describes its timing; check it before relying on it."),
          VDD(16)],
         "CD40161B", "TI CD40160B / CD40161B / CD40162B / CD40163B",
         "A 4-bit binary counter with an asynchronous active-LOW clear. Counts on the rising clock edge when PE and TE are HIGH. The CD40163B is the synchronous-clear version.",
         [["Supply (VDD)", "3 to 18 V (recommended range)"],
          ["Count", "Binary (0 to 15)"],
          ["Clear", "CLEAR, asynchronous, active LOW"],
          ["Package", "DIP-16"]],
         ["Truth table (datasheet): CLEAR LOW clears the counter at once for the CD40161B (the CD40163B is synchronous). LOAD LOW with a rising clock loads P1 to P4. PE and TE both HIGH with a rising clock counts.",
          "CLEAR and LOAD are active LOW (overbars on the drawing). Tie them HIGH when not in use.",
          "Pin 1 is CLEAR and pin 15 is CARRY OUT. Output Q1 is pin 14 (bit 0) and Q4 is pin 11 (bit 3), so the output order runs backwards on the pins.",
          "This is the binary part. The CD40160B is the decade version. Check the part number on the box, because the four parts in this datasheet are close in name."],
         src("TI CD40160B / CD40161B / CD40162B / CD40163B datasheet (PDF, Harris scan, SCHS103C)", "cd40161b.pdf",
             "terminal assignment (page 4 of the PDF), truth table and title list (pages 1 and 3), recommended supply range (page 2)"),
         "Count 0 to 15", "count16_cd40161b", """
// CD40161B 4-bit binary counter with asynchronous clear. CLEAR on D2, CLOCK on D3.
// P1..P4 tied LOW, LOAD tied HIGH (no parallel load), PE and TE tied HIGH (counting enabled).
// Q1..Q4 read on A0..A3 (Q1 = bit 0). CARRY OUT read on D4.

const int CLEAR_PIN = 2;
const int CLK_PIN = 3;
const int CARRY_PIN = 4;
const int Q_PIN[4] = {A0, A1, A2, A3};

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) value |= digitalRead(Q_PIN[i]) << i;
  return value;
}

void setup() {
  pinMode(CLEAR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(CARRY_PIN, INPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(CLK_PIN, LOW);
  digitalWrite(CLEAR_PIN, LOW);     // clear
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 17; n++) {
    Serial.print("count ");
    Serial.print(readCount());
    Serial.print("  CARRY OUT ");
    Serial.println(digitalRead(CARRY_PIN));
    digitalWrite(CLK_PIN, HIGH);    // rising edge counts
    delay(3);
    digitalWrite(CLK_PIN, LOW);
    delay(3);
  }
  digitalWrite(CLEAR_PIN, LOW);     // clear, then start again
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);
  delay(2000);
}
""", wiring=[W("VDD", "5V"), W("VSS", "GND_1"),
             W("CLR", "D2"), W("CLK", "D3"), W("P1", "GND_1", tie=True), W("P2", "GND_1", tie=True),
             W("P3", "GND_1", tie=True), W("P4", "GND_1", tie=True), W("PE", "5V", tie=True),
             W("LOAD", "5V", tie=True), W("TE", "5V", tie=True),
             W("Q1", "A0"), W("Q2", "A1"), W("Q3", "A2"), W("Q4", "A3"), W("CO", "D4")])
