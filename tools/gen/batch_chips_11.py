"""Batch chips_11 (chips4): CMOS 4000B-series parts. Pin numbers and names were read from the TI datasheets
(Harris-origin CD4000B drawings, rendered and read: terminal assignments and the 2026 CD4049UB/CD4050B pin tables).
Where a truth table is only an image, the gotchas say which polarity came from a pin label overbar and which from the text.
Geometry: KiCad DIP footprints (7.62 mm row) via dip_build."""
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


def VDD(n, lo, hi):
    return P("VDD", n, "power", "VDD", "Positive supply. Put a 100 nF capacitor between this pin and VSS, close to the chip.",
             accepts=[lo, hi])


def VSS(n):
    return P("VSS", n, "gnd", "VSS", "Ground (0 V).")


def NC(n):
    return P(f"NC_{n}", n, "nc", "NC", "No internal connection. Leave it open.")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",), extra_notes=""):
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


# ------------------------------------------------------------------ CD4020B (14-stage ripple counter)
dip_part("cd4020b", "CD4020B 14-stage ripple counter",
         "A 14-stage binary ripple counter. It counts the falling edges on CLOCK and shows the count on 12 buffered outputs (Q1, Q4 to Q14).",
         [OUT("Q12", 1, "Q12", "Stage 12 output: bit 11 of the count (toggles every 2048 input pulses)."),
          OUT("Q13", 2, "Q13", "Stage 13 output (bit 12 of the count)."),
          OUT("Q14", 3, "Q14", "Stage 14 output, the slowest one (bit 13 of the count)."),
          OUT("Q6", 4, "Q6", "Stage 6 output (bit 5 of the count)."),
          OUT("Q5", 5, "Q5", "Stage 5 output (bit 4 of the count)."),
          OUT("Q7", 6, "Q7", "Stage 7 output (bit 6 of the count)."),
          OUT("Q4", 7, "Q4", "Stage 4 output: bit 3 of the count, so it changes every 8 input pulses."),
          VSS(8),
          OUT("Q1", 9, "Q1", "Stage 1 output: bit 0 of the count, toggling on every input pulse."),
          IN("CLK", 10, "CLOCK", "Input pulses. The counter advances on each negative (falling) edge. The input has a Schmitt trigger, so slow edges are fine."),
          IN("RST", 11, "RESET", "Reset. A HIGH level clears all stages to zero. Keep it LOW to count."),
          OUT("Q9", 12, "Q9", "Stage 9 output (bit 8 of the count)."),
          OUT("Q8", 13, "Q8", "Stage 8 output (bit 7 of the count)."),
          OUT("Q10", 14, "Q10", "Stage 10 output (bit 9 of the count)."),
          OUT("Q11", 15, "Q11", "Stage 11 output (bit 10 of the count)."),
          VDD(16, 3.0, 18.0)],
         "CD4020B", "TI CD4020B",
         "A 14-stage ripple-carry binary counter. Outputs change one after another, so read them a few microseconds after the clock edge.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Stages", "14, binary ripple-carry"],
          ["Outputs", "12 buffered (Q1, Q4 to Q14)"],
          ["Package", "DIP-16"]],
         ["Outputs ripple: each stage changes after the one before it. Reading the outputs right on a clock edge can show a count that is one step off. Wait a few microseconds.",
          "RESET is active HIGH and it holds the counter at zero. A RESET pin left floating or stuck HIGH makes the counter look dead.",
          "This is the CMOS 4000B family (5 to 15 V ratings). The 74HC4020 in this library is a different family with a 2 to 6 V supply: do not swap them in a 5 V-only design without checking the rating."],
         S("TI CD4020B, CD4024B, CD4040B datasheet (PDF, SCHS030)", TI + "cd4020b.pdf",
           "terminal assignment (16-lead drawing), stage count, outputs, 5/10/15 V parametric ratings, 20 V absolute maximum"),
         "Count 16 pulses", "count_cd4020b", """
// CD4020B: give 16 clock pulses and read Q4 (pin 7), which is bit 3 of the count.
// Expected: Q4 is LOW for pulses 1 to 7, HIGH for 8 to 15, and LOW again at 16.
// Wiring: CLOCK (10) <- D2, RESET (11) <- D3, Q4 (7) -> D4, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q4 = 4;

void pulseReset() {
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  delay(2);
}

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(Q4, INPUT);
  digitalWrite(CLK, HIGH);   // idle HIGH: each falling edge is one count
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  pulseReset();
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, LOW);  // falling edge: one count
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print("  Q4 = ");
    Serial.println(digitalRead(Q4));
  }
  delay(3000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("Q4", "D4"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4024B (7-stage ripple counter)
dip_part("cd4024b", "CD4024B 7-stage ripple counter",
         "A 7-stage binary ripple counter in a 14-pin package. It counts falling edges on CLOCK and shows the count on Q1 to Q7.",
         [IN("CLK", 1, "CLOCK", "Input pulses. The counter advances on each negative (falling) edge."),
          IN("RST", 2, "RESET", "Reset. HIGH clears all stages to zero. Keep it LOW to count."),
          OUT("Q7", 3, "Q7", "Stage 7 output, the slowest one (bit 6 of the count)."),
          OUT("Q6", 4, "Q6", "Stage 6 output (bit 5 of the count)."),
          OUT("Q5", 5, "Q5", "Stage 5 output (bit 4 of the count)."),
          OUT("Q4", 6, "Q4", "Stage 4 output: bit 3 of the count, changes every 8 pulses."),
          VSS(7),
          NC(8),
          OUT("Q3", 9, "Q3", "Stage 3 output (bit 2 of the count)."),
          NC(10),
          OUT("Q2", 11, "Q2", "Stage 2 output (bit 1 of the count)."),
          OUT("Q1", 12, "Q1", "Stage 1 output: bit 0 of the count, toggling on every input pulse."),
          NC(13),
          P("VDD", 14, "power", "VDD", "Positive supply. Put a 100 nF capacitor between this pin and VSS, close to the chip.", accepts=[3.0, 18.0])],
         "CD4024B", "TI CD4020B, CD4024B, CD4040B",
         "A 7-stage ripple-carry binary counter. Its outputs ripple, so read them a few microseconds after a clock edge.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Stages", "7, binary ripple-carry"],
          ["Outputs", "7 buffered (Q1 to Q7)"],
          ["Package", "DIP-14"]],
         ["Pins 8, 10 and 13 are not connected. Leave them open; do not use them as extra ground or supply pins.",
          "Like the CD4020B, the outputs ripple. A read taken right on a clock edge can be a step behind.",
          "RESET is active HIGH. Tie it LOW for normal counting."],
         S("TI CD4020B, CD4024B, CD4040B datasheet (PDF, SCHS030)", TI + "cd4024b.pdf",
           "terminal assignment (14-lead drawing), NC pins 8, 10 and 13, stage count, parametric ratings"),
         "Count 16 pulses", "count_cd4024b", """
// CD4024B: give 16 clock pulses and read Q4 (pin 6), which is bit 3 of the count.
// Wiring: CLOCK (1) <- D2, RESET (2) <- D3, Q4 (6) -> D4, VDD (14) -> 5V, VSS (7) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q4 = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(Q4, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(RST, HIGH);   // reset first
  delay(2);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST, HIGH);   // clear the counter at the start of each run
  delay(2);
  digitalWrite(RST, LOW);
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, LOW);
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print("  Q4 = ");
    Serial.println(digitalRead(Q4));
  }
  delay(3000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("Q4", "D4"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4040B (12-stage ripple counter)
dip_part("cd4040b", "CD4040B 12-stage ripple counter",
         "A 12-stage binary ripple counter. It counts falling edges on CLOCK and shows the count on Q1 to Q12.",
         [OUT("Q12", 1, "Q12", "Stage 12 output, the slowest one (bit 11 of the count)."),
          OUT("Q6", 2, "Q6", "Stage 6 output (bit 5 of the count)."),
          OUT("Q5", 3, "Q5", "Stage 5 output (bit 4 of the count)."),
          OUT("Q7", 4, "Q7", "Stage 7 output (bit 6 of the count)."),
          OUT("Q4", 5, "Q4", "Stage 4 output: bit 3 of the count, changes every 8 pulses."),
          OUT("Q3", 6, "Q3", "Stage 3 output (bit 2 of the count)."),
          OUT("Q2", 7, "Q2", "Stage 2 output (bit 1 of the count)."),
          VSS(8),
          OUT("Q1", 9, "Q1", "Stage 1 output: bit 0 of the count, toggling on every input pulse."),
          IN("CLK", 10, "CLOCK", "Input pulses. The counter advances on each negative (falling) edge."),
          IN("RST", 11, "RESET", "Reset. HIGH clears all stages to zero. Keep it LOW to count."),
          OUT("Q9", 12, "Q9", "Stage 9 output (bit 8 of the count)."),
          OUT("Q8", 13, "Q8", "Stage 8 output (bit 7 of the count)."),
          OUT("Q10", 14, "Q10", "Stage 10 output (bit 9 of the count)."),
          OUT("Q11", 15, "Q11", "Stage 11 output (bit 10 of the count)."),
          VDD(16, 3.0, 18.0)],
         "CD4040B", "TI CD4020B, CD4024B, CD4040B",
         "A 12-stage ripple-carry binary counter. Each output is a binary bit of the pulse count, with Q1 the fastest and Q12 the slowest.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Stages", "12, binary ripple-carry"],
          ["Outputs", "12 buffered (Q1 to Q12)"],
          ["Package", "DIP-16"]],
         ["The outputs ripple, so a read right on a clock edge can be one step behind. Wait a few microseconds.",
          "RESET is active HIGH. A floating RESET can clear the count at random.",
          "Pin 1 is the slowest output (Q12), not a supply pin. Check the notch before you wire it."],
         S("TI CD4020B, CD4024B, CD4040B datasheet (PDF, SCHS030)", TI + "cd4040b.pdf",
           "terminal assignment (16-lead drawing), 12-stage count, outputs and parametric ratings"),
         "Count 16 pulses", "count_cd4040b", """
// CD4040B: give 16 clock pulses and read Q4 (pin 5), which is bit 3 of the count.
// Wiring: CLOCK (10) <- D2, RESET (11) <- D3, Q4 (5) -> D4, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q4 = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(Q4, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST, HIGH);   // clear
  delay(2);
  digitalWrite(RST, LOW);
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, LOW);
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print("  Q4 = ");
    Serial.println(digitalRead(Q4));
  }
  delay(3000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("Q4", "D4"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4028B (BCD to decimal decoder)
dip_part("cd4028b", "CD4028B BCD-to-decimal decoder",
         "Takes a 4-bit BCD code (A to D) and turns on one of ten outputs, 0 to 9. Codes 10 to 15 turn all outputs off.",
         [OUT("Q4", 1, "Output 4", "Decoded output 4. HIGH when the BCD code is 4."),
          OUT("Q2", 2, "Output 2", "Decoded output 2. HIGH when the BCD code is 2."),
          OUT("Q0", 3, "Output 0", "Decoded output 0. HIGH when the BCD code is 0."),
          OUT("Q7", 4, "Output 7", "Decoded output 7. HIGH when the BCD code is 7."),
          OUT("Q9", 5, "Output 9", "Decoded output 9. HIGH when the BCD code is 9."),
          OUT("Q5", 6, "Output 5", "Decoded output 5. HIGH when the BCD code is 5."),
          OUT("Q6", 7, "Output 6", "Decoded output 6. HIGH when the BCD code is 6."),
          VSS(8),
          OUT("Q8", 9, "Output 8", "Decoded output 8. HIGH when the BCD code is 8."),
          IN("A", 10, "A", "BCD input, weight 1 (bit 0)."),
          IN("D", 11, "D", "BCD input, weight 8 (bit 3)."),
          IN("C", 12, "C", "BCD input, weight 4 (bit 2)."),
          IN("B", 13, "B", "BCD input, weight 2 (bit 1)."),
          OUT("Q1", 14, "Output 1", "Decoded output 1. HIGH when the BCD code is 1."),
          OUT("Q3", 15, "Output 3", "Decoded output 3. HIGH when the BCD code is 3."),
          VDD(16, 3.0, 18.0)],
         "CD4028B", "TI CD4028B",
         "A BCD-to-decimal decoder. Put a BCD code on A to D and the matching one of outputs 0 to 9 goes HIGH.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Inputs", "4 BCD bits (A = 1, B = 2, C = 4, D = 8)"],
          ["Outputs", "10 buffered, active HIGH"],
          ["Package", "DIP-16"]],
         ["Outputs go HIGH when selected. A common LED wired from an output to GND lights when that digit is selected.",
          "Codes 10 to 15 are not decoded: all ten outputs are LOW. A count above 9 looks like a blank display.",
          "The inputs are CMOS: leave none of A to D floating. Tie unused inputs to a known level."],
         S("TI CD4028B datasheet (PDF, SCHS033)", TI + "cd4028b.pdf",
           "terminal diagram (16-lead, top view), output-to-pin mapping from the logic diagram, truth table, parametric ratings"),
         "Show BCD codes 0 to 9", "bcd_cd4028b", """
// CD4028B: put the BCD codes 0 to 9 on A to D and report which output (0 to 3 shown) is HIGH.
// Wiring: A (10) <- D2, B (13) <- D3, C (12) <- D4, D (11) <- D5,
//         output 0 (3) -> D6, output 1 (14) -> D7, output 2 (2) -> D8, output 3 (15) -> D9,
//         VDD (16) -> 5V, VSS (8) -> GND.
// Outputs 4 to 9 are wired on the chip but not read here.

const int IN_PIN[4] = {2, 3, 4, 5};   // A (weight 1), B (2), C (4), D (8)
const int OUT_PIN[4] = {6, 7, 8, 9};  // outputs 0, 1, 2, 3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int code = 0; code <= 9; code++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(IN_PIN[b], (code >> b) & 1 ? HIGH : LOW);
    }
    delay(5);
    Serial.print("BCD ");
    Serial.print(code);
    Serial.print(" -> outputs 0-3 read: ");
    for (int o = 0; o < 4; o++) {
      Serial.print(digitalRead(OUT_PIN[o]));
    }
    Serial.println();
    delay(1000);
  }
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"),
             W("Q0", "D6"), W("Q1", "D7"), W("Q2", "D8"), W("Q3", "D9"),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4029B (presettable up/down counter)
dip_part("cd4029b", "CD4029B presettable up/down counter",
         "A 4-stage up/down counter that counts in binary or BCD decade. It can be preset from four JAM inputs and cascaded.",
         [IN("PE", 1, "PRESET ENABLE", "Preset enable. HIGH presets the counter from the JAM inputs. With it HIGH, a LOW on any JAM input resets the counter to zero (datasheet). Tie LOW to count normally."),
          OUT("Q4", 2, "Q4", "Counter bit 3 (weight 8)."),
          IN("J4", 3, "JAM 4", "Preset data input for bit 3."),
          IN("J1", 4, "JAM 1", "Preset data input for bit 0."),
          IN("CI", 5, "CARRY IN", "Active-LOW carry input. When LOW it acts as a clock enable: the counter counts only while it is LOW. Tie LOW to count."),
          OUT("Q1", 6, "Q1", "Counter bit 0 (weight 1)."),
          OUT("CO", 7, "CARRY OUT", "Active-LOW carry output. Normally HIGH, it goes LOW at the terminal count (15 counting up in binary mode)."),
          VSS(8),
          IN("BD", 9, "BINARY/DECADE", "HIGH for binary counting (0 to 15). LOW for BCD decade counting (0 to 9)."),
          IN("UD", 10, "UP/DOWN", "HIGH counts up, LOW counts down."),
          OUT("Q2", 11, "Q2", "Counter bit 1 (weight 2)."),
          IN("J2", 12, "JAM 2", "Preset data input for bit 1."),
          IN("J3", 13, "JAM 3", "Preset data input for bit 2."),
          OUT("Q3", 14, "Q3", "Counter bit 2 (weight 4)."),
          IN("CLK", 15, "CLOCK", "Count clock. The counter advances on each positive (rising) edge when CARRY IN and PRESET ENABLE are LOW."),
          VDD(16, 3.0, 18.0)],
         "CD4029B", "TI CD4029B",
         "A presettable up/down counter. Binary or BCD mode, up or down, with carry in and carry out for cascading.",
         [["Supply", "3 V to 18 V recommended (datasheet table); absolute maximum 20 V"],
          ["Clock", "8 MHz typical at VDD - VSS = 10 V (datasheet)"],
          ["Modes", "binary (0 to 15) or BCD decade (0 to 9), up or down"],
          ["Package", "DIP-16"]],
         ["Tie PRESET ENABLE and CARRY IN LOW for a normal count. A floating PRESET ENABLE or CARRY IN gives unpredictable counts.",
          "CARRY OUT is active LOW and normally HIGH. Use it to chain packages: feed it into the next package's CARRY IN.",
          "The CLOCK edge is rising. The datasheet says advancing happens on the positive transition, unlike the ripple counters."],
         S("TI CD4029B datasheet (PDF, SCHS034)", TI + "cd4029b.pdf",
           "terminal diagram (16-lead, top view), pin functions, recommended supply range 3 to 18 V, clock frequency"),
         "Count up in binary", "count_cd4029b", """
// CD4029B: count up in binary and show the four bits 16 times, then start again.
// Wiring: CLOCK (15) <- D2, Q1 (6) -> D3, Q2 (11) -> D4, Q3 (14) -> D5, Q4 (2) -> D6,
//         PRESET ENABLE (1) -> GND, CARRY IN (5) -> GND, JAM 1..4 (4, 3, 12, 13) -> GND,
//         BINARY/DECADE (9) -> 5V, UP/DOWN (10) -> 5V, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // Q1 (bit 0) .. Q4 (bit 3)

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void loop() {
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, HIGH);   // rising edge: one count
    delay(2);
    digitalWrite(CLK, LOW);
    delay(2);
    Serial.print("after pulse ");
    Serial.print(pulse);
    Serial.print(": count = ");
    Serial.println(readCount());
    delay(300);
  }
  delay(2000);
}
""", wiring=[W("PE", "GND_1", tie=True), W("CI", "GND_1", tie=True), W("J1", "GND_1", tie=True),
             W("J2", "GND_1", tie=True), W("J3", "GND_1", tie=True), W("J4", "GND_1", tie=True),
             W("BD", "5V", tie=True), W("UD", "5V", tie=True), W("CLK", "D2"),
             W("Q1", "D3"), W("Q2", "D4"), W("Q3", "D5"), W("Q4", "D6"),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4060B (14-stage counter with oscillator)
dip_part("cd4060b", "CD4060B 14-stage counter and oscillator",
         "A 14-stage ripple counter with its own oscillator on the chip. Add an RC network or a crystal to make it run, or drive CLOCK from your own source.",
         [OUT("Q12", 1, "Q12", "Stage 12 output (bit 11 of the count)."),
          OUT("Q13", 2, "Q13", "Stage 13 output (bit 12 of the count)."),
          OUT("Q14", 3, "Q14", "Stage 14 output, the slowest one (bit 13 of the count)."),
          OUT("Q6", 4, "Q6", "Stage 6 output (bit 5 of the count)."),
          OUT("Q5", 5, "Q5", "Stage 5 output (bit 4 of the count)."),
          OUT("Q7", 6, "Q7", "Stage 7 output (bit 6 of the count)."),
          OUT("Q4", 7, "Q4", "Stage 4 output: bit 3 of the count, changes every 8 pulses."),
          VSS(8),
          OUT("OSC_O", 9, "Oscillator output", "Oscillator output (phi O). Connect to the RC network or crystal, or leave open when CLOCK is driven externally."),
          OUT("OSC_OB", 10, "Oscillator output (bar)", "Inverted oscillator output (phi O bar). Leave open unless you use the oscillator."),
          IN("CLK", 11, "Oscillator input / clock", "Oscillator input (phi I). Counts on each negative transition. Drive it from an external source, or use it with an RC or crystal network to the oscillator output."),
          IN("RST", 12, "RESET", "Reset. HIGH clears the counter and stops the oscillator. HIGH dominates."),
          OUT("Q9", 13, "Q9", "Stage 9 output (bit 8 of the count)."),
          OUT("Q8", 14, "Q8", "Stage 8 output (bit 7 of the count)."),
          OUT("Q10", 15, "Q10", "Stage 10 output (bit 9 of the count)."),
          VDD(16, 3.0, 18.0)],
         "CD4060B", "TI CD4060B",
         "A 14-stage binary ripple counter with an on-chip oscillator. Drive its clock input from your own pulses, or add an RC or crystal to make it run alone.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Stages", "14, binary ripple-carry"],
          ["Oscillator", "RC or crystal configuration, all active parts on chip (datasheet features)"],
          ["Package", "DIP-16"]],
         ["Pin 11 is the clock input, not a supply. If you drive it from the Arduino, leave pins 9 and 10 open.",
          "RESET is active HIGH and also stops the oscillator. Keep it LOW while the counter runs.",
          "Pin 11 is a Schmitt-trigger input, so slow edges work. Still keep the edges clean: noise on the line counts as extra pulses."],
         S("TI CD4060B datasheet (PDF, SCHS049)", TI + "cd4060b.pdf",
           "functional diagram pin numbers (Q4 to Q14, phi I, phi O, RESET), oscillator features, parametric ratings"),
         "Count external pulses", "count_cd4060b", """
// CD4060B: use the chip as a divider. Give 16 external pulses to pin 11 and read Q4 (pin 7).
// Wiring: CLOCK (11) <- D2, RESET (12) <- D3, Q4 (7) -> D4, VDD (16) -> 5V, VSS (8) -> GND.
// Oscillator pins 9 and 10 are left open (no RC or crystal fitted).

const int CLK = 2;
const int RST = 3;
const int Q4 = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(Q4, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST, HIGH);   // clear
  delay(2);
  digitalWrite(RST, LOW);
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, LOW);  // negative transition: one count
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print("  Q4 = ");
    Serial.println(digitalRead(Q4));
  }
  delay(3000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("Q4", "D4"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4094B (8-stage shift-and-store register)
dip_part("cd4094b", "CD4094B 8-bit shift-and-store register",
         "An 8-bit serial-in shift register with a storage latch and 3-state parallel outputs. Shift in a byte, then strobe it to the outputs.",
         [IN("STB", 1, "STROBE", "Strobe. While HIGH, the shift register contents pass to the storage latches (the outputs follow them)."),
          IN("DATA", 2, "DATA", "Serial data in. Sampled on each positive clock edge."),
          IN("CLK", 3, "CLOCK", "Shift clock. The register shifts on each positive edge."),
          OUT("Q1", 4, "Q1", "Parallel output 1 (3-state). Shows shift stage 1, the newest bit shifted in."),
          OUT("Q2", 5, "Q2", "Parallel output 2 (3-state)."),
          OUT("Q3", 6, "Q3", "Parallel output 3 (3-state)."),
          OUT("Q4", 7, "Q4", "Parallel output 4 (3-state)."),
          VSS(8),
          OUT("QS", 9, "QS", "Serial output, changes on a positive clock edge. Use it to cascade another CD4094B."),
          OUT("QSB", 10, "QS (bar)", "Serial output on the negative clock edge. Use it when clock rise time is slow."),
          OUT("Q8", 11, "Q8", "Parallel output 8 (3-state)."),
          OUT("Q7", 12, "Q7", "Parallel output 7 (3-state)."),
          OUT("Q6", 13, "Q6", "Parallel output 6 (3-state)."),
          OUT("Q5", 14, "Q5", "Parallel output 5 (3-state)."),
          IN("OE", 15, "OUTPUT ENABLE", "Output enable. HIGH turns the parallel outputs on. LOW puts them in the high-impedance state."),
          VDD(16, 3.0, 18.0)],
         "CD4094B", "TI CD4094B",
         "An 8-bit shift-and-store register: shift a byte in serially, strobe it into the latches, and read it on eight 3-state outputs.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Speed", "5 MHz typical at 10 V (datasheet)"],
          ["Outputs", "8 parallel 3-state, plus serial QS and QS bar"],
          ["Package", "DIP-16"]],
         ["Shifting does not change the outputs. Strobe after shifting the whole byte, or the outputs show a half-loaded value.",
          "Tie OUTPUT ENABLE HIGH unless you want the outputs disconnected. A floating OUTPUT ENABLE gives unpredictable outputs.",
          "Bit order: the first bit shifted in ends up in Q8 after eight clocks, so send the most significant bit first to read Q8 as the MSB."],
         S("TI CD4094B datasheet (PDF, SCHS063)", TI + "cd4094b.pdf",
           "terminal assignment (16-lead, top view), serial and parallel outputs, OUTPUT ENABLE and STROBE function, speed"),
         "Shift in a byte", "shift_cd4094b", """
// CD4094B: shift the byte 0xA5 in MSB first, strobe it, then read Q1 to Q4 (the low nibble).
// Q1 holds bit 0 of the byte: 0xA5 has a low nibble of 0101, so Q1 = 1, Q2 = 0, Q3 = 1, Q4 = 0.
// Wiring: DATA (2) <- D2, CLOCK (3) <- D3, STROBE (1) <- D4, Q1 (4) -> D5, Q2 (5) -> D6,
//         Q3 (6) -> D7, Q4 (7) -> D8, OUTPUT ENABLE (15) -> 5V, VDD (16) -> 5V, VSS (8) -> GND.

const int DATA = 2;
const int CLK = 3;
const int STB = 4;
const int Q_PIN[4] = {5, 6, 7, 8};   // Q1 .. Q4

void shiftByte(byte value) {
  for (int bit = 7; bit >= 0; bit--) {          // most significant bit first
    digitalWrite(DATA, (value >> bit) & 1);
    digitalWrite(CLK, HIGH);                    // positive edge shifts the bit in
    delayMicroseconds(10);
    digitalWrite(CLK, LOW);
    delayMicroseconds(10);
  }
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CLK, OUTPUT);
  pinMode(STB, OUTPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(STB, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  shiftByte(0xA5);
  digitalWrite(STB, HIGH);                      // copy the register to the outputs
  delayMicroseconds(10);
  digitalWrite(STB, LOW);

  int low = 0;
  for (int i = 0; i < 4; i++) {
    low |= digitalRead(Q_PIN[i]) << i;
  }
  Serial.print("low nibble read = ");
  Serial.print(low);
  Serial.println(" (expected 5)");
  delay(1000);
}
""", wiring=[W("DATA", "D2"), W("CLK", "D3"), W("STB", "D4"), W("Q1", "D5"), W("Q2", "D6"),
             W("Q3", "D7"), W("Q4", "D8"), W("OE", "5V", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4543B (BCD to 7-segment latch decoder driver)
dip_part("cd4543b", "CD4543B BCD-to-seven-segment latch/decoder/driver",
         "Turns a 4-bit BCD code into the seven segment outputs a to g. It has a code latch, a phase input for LCDs or LEDs, and a blanking input.",
         [IN("LD", 1, "LATCH DISABLE", "Latch disable. HIGH lets the display follow the BCD inputs; LOW freezes the last code (truth table: LD = 1 for every displayed digit). Tie it HIGH for a live display."),
          IN("C", 2, "C", "BCD input, weight 4 (bit 2)."),
          IN("B", 3, "B", "BCD input, weight 2 (bit 1)."),
          IN("D", 4, "D", "BCD input, weight 8 (bit 3)."),
          IN("A", 5, "A", "BCD input, weight 1 (bit 0)."),
          IN("PH", 6, "PHASE", "Phase. LOW for common-cathode LED displays, HIGH for common-anode (datasheet). For an LCD, feed it the square-wave backplane signal."),
          IN("BL", 7, "BLANKING", "Blanking. HIGH turns every segment off (truth table: BI = 1 gives all outputs 0). Tie LOW for a normal display."),
          VSS(8),
          OUT("a", 9, "a", "Segment a output."),
          OUT("b", 10, "b", "Segment b output."),
          OUT("c", 11, "c", "Segment c output."),
          OUT("d", 12, "d", "Segment d output."),
          OUT("e", 13, "e", "Segment e output."),
          OUT("g", 14, "g", "Segment g output."),
          OUT("f", 15, "f", "Segment f output."),
          VDD(16, 3.0, 18.0)],
         "CD4543B", "TI CD4543B",
         "A BCD-to-seven-segment decoder with a code latch and a blanking input. It drives LED displays directly and also drives LCDs with a backplane signal.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Inputs", "4-bit BCD (A = 1, B = 2, C = 4, D = 8)"],
          ["Outputs", "7 segments, a to g, active HIGH"],
          ["Package", "DIP-16"]],
         ["LATCH DISABLE works the opposite way to most latch pins: it must be HIGH for the display to follow the inputs. Tied LOW, the display freezes on whatever code was there.",
          "For a common-cathode LED display, PHASE must be LOW. A common-anode display needs PHASE HIGH, which lights the opposite segments.",
          "Put a resistor in series with each segment output to limit the LED current. The chip is a driver, not a current limiter.",
          "Codes 10 to 15 are blanked (all segments off). This is a feature, not a fault."],
         S("TI CD4543B datasheet (PDF, SCHS086)", TI + "cd4543b.pdf",
           "terminal assignment (16-lead, top view), truth table (LD = 1 to display, BI = 1 blanks, Ph = 0 for common-cathode LEDs), blanking of illegal codes"),
         "Count 0 to 9 on the BCD inputs", "bcd_cd4543b", """
// CD4543B: set the BCD inputs to 0..9 once a second. Wire a common-cathode seven-segment display
// to a..g through 220 Ohm resistors (not shown in the wiring list).
// Wiring: LD (1) -> 5V, PH (6) -> GND, BL (7) -> GND, A (5) <- D2, B (3) <- D3,
//         C (2) <- D4, D (4) <- D5, VDD (16) -> 5V, VSS (8) -> GND.

const int BCD_PIN[4] = {2, 3, 4, 5};   // A (weight 1), B (2), C (4), D (8)

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(BCD_PIN[b], (digit >> b) & 1 ? HIGH : LOW);
    }
    Serial.print("showing digit ");
    Serial.println(digit);
    delay(1000);
  }
}
""", wiring=[W("LD", "5V", tie=True), W("PH", "GND_1", tie=True), W("BL", "GND_1", tie=True),
             W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4046B (micropower phase-locked loop)
dip_part("cd4046b", "CD4046B micropower phase-locked loop",
         "A phase-locked loop: a low-power VCO, two phase comparators and a source-follower output. R1 and C1 (not on the chip) set the VCO frequency.",
         [OUT("PP", 1, "PHASE PULSES", "Phase pulses from phase comparator II. Pulses at this output show the loop is out of lock, used for lock indication."),
          OUT("PC1", 2, "PHASE COMP I OUT", "Phase comparator I output (exclusive-OR). Average level is VDD/2 when there is no input signal."),
          AN("CIN", 3, "COMPARATOR IN", "Comparator input. Feed it the signal to lock to, through a coupling capacitor for small signals."),
          OUT("VCOOUT", 4, "VCO OUT", "VCO output, a full CMOS-level square wave. Connect it to the frequency divider or back to COMPARATOR IN."),
          IN("INH", 5, "INHIBIT", "Inhibit. LOW enables the VCO and the source follower. HIGH turns both off to save power."),
          AN("C1A", 6, "C1 (1)", "One side of the VCO timing capacitor C1."),
          AN("C1B", 7, "C1 (2)", "The other side of the VCO timing capacitor C1."),
          VSS(8),
          AN("VCOIN", 9, "VCO IN", "VCO control input. It is high impedance: give it a defined voltage, or the VCO frequency wanders."),
          AN("DEMOD", 10, "DEMODULATOR OUT", "Source-follower output of the VCO control voltage. If used, put a load of 10 kOhm or more from here to VSS. Leave open if not used."),
          AN("R1", 11, "R1 to VSS", "Frequency-setting resistor R1 is connected from here to VSS."),
          AN("R2", 12, "R2 to VSS", "Offset resistor R2 is connected from here to VSS (for a frequency offset)."),
          OUT("PC2", 13, "PHASE COMP II OUT", "Phase comparator II output (edge-controlled memory network)."),
          AN("SIG", 14, "SIGNAL IN", "Signal input to the phase comparator. Its swing must fit within CMOS logic levels, or be AC coupled."),
          AN("ZEN", 15, "ZENER", "5.2 V zener diode for supply regulation if needed. Leave open if the supply is already regulated."),
          VDD(16, 3.0, 18.0)],
         "CD4046B", "TI CD4046B",
         "A CMOS phase-locked loop: a micropower VCO and two phase comparators. Use R1 and C1 to set the VCO range, and feed the comparator a signal to track.",
         [["Supply", "3 to 18 V for the fixed oscillator and comparators; 5 to 18 V for phase-locked-loop (VCO) operation (datasheet recommended operating conditions); parametric ratings at 5, 10 and 15 V"],
          ["VCO", "up to about 1.4 MHz at VDD = 10 V, RI = 5 kOhm (datasheet features)"],
          ["Power", "70 uW typical at 10 kHz VCO and VDD = 5 V (datasheet)"],
          ["Package", "DIP-16"]],
         ["R1, C1 and R2 are not on the chip. The VCO does not oscillate until you fit them, as the datasheet describes.",
          "VCO IN (pin 9) must have a defined voltage. A floating VCO IN gives a random frequency.",
          "The VCO OUT pin is a full logic swing: drive a divider or a counter from it, not a sensor input."],
         S("TI CD4046B datasheet (PDF, SCHS043)", TI + "cd4046b.pdf",
           "terminal assignment (16-lead, top view), VCO and comparator descriptions, 5.2 V zener, parametric ratings"),
         "Measure the VCO frequency", "vco_cd4046b", """
// CD4046B: measure the frequency of the VCO output (pin 4, wired to D2) and print it once a second.
// R1 and C1 are not on the chip: fit them as the datasheet describes, or the output stays quiet.
// Wiring: VCO OUT (4) -> D2, INHIBIT (5) -> GND (VCO on), VDD (16) -> 5V, VSS (8) -> GND.

const int VCO_PIN = 2;

void setup() {
  pinMode(VCO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  unsigned long high = pulseIn(VCO_PIN, HIGH, 100000UL);
  unsigned long low = pulseIn(VCO_PIN, LOW, 100000UL);
  if (high == 0 || low == 0) {
    Serial.println("no VCO output: check R1, C1 and VCO IN");
  } else {
    float periodUs = (float)(high + low);
    Serial.print("VCO frequency: ");
    Serial.print(1000000.0 / periodUs);
    Serial.println(" Hz");
  }
  delay(1000);
}
""", wiring=[W("VCOOUT", "D2"), W("INH", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4049UB (hex inverting buffer)
dip_part("cd4049ub", "CD4049UB hex inverting buffer",
         "Six inverting buffers in one package. Each output is the opposite of its input. The UB type has no input buffer, so it is a plain inverter.",
         [P("VCC", 1, "power", "VCC", "Positive supply. Put a 100 nF capacitor between this pin and VSS, close to the chip.", accepts=[3.0, 18.0]),
          OUT("G", 2, "G", "Output 1 (inverting): G = NOT A."),
          IN("A", 3, "A", "Input 1."),
          OUT("H", 4, "H", "Output 2 (inverting): H = NOT B."),
          IN("B", 5, "B", "Input 2."),
          OUT("I", 6, "I", "Output 3 (inverting): I = NOT C."),
          IN("C", 7, "C", "Input 3."),
          VSS(8),
          IN("D", 9, "D", "Input 4. Tie unused inputs to VCC or VSS; do not leave them open."),
          OUT("J", 10, "J", "Output 4 (inverting): J = NOT D."),
          IN("E", 11, "E", "Input 5."),
          OUT("K", 12, "K", "Output 5 (inverting): K = NOT E."),
          NC(13),
          IN("F", 14, "F", "Input 6."),
          OUT("L", 15, "L", "Output 6 (inverting): L = NOT F."),
          NC(16)],
         "CD4049UB", "TI CD4049UB and CD4050B",
         "Six inverters in one package. Each output is the opposite of its input, and it works from 3 V to 18 V.",
         [["Supply", "3 V to 18 V recommended (datasheet); absolute maximum 20 V"],
          ["Gates", "6 inverting buffers, unbuffered 'UB' type"],
          ["Package", "DIP-16"]],
         ["Unused inputs must go to VCC or VSS. A floating CMOS input floats between levels and wastes current.",
          "Pins 13 and 16 are not connected: leave them open.",
          "This is the inverting type. The CD4050B in this library has the same pin layout but is non-inverting."],
         S("TI CD4049UB and CD4050B datasheet (PDF, SCHS046L, 2026)", TI + "cd4049ub.pdf",
           "pin figure and pin function table for CD4049UB (pins 1 to 16), recommended VCC 3 V to 18 V, inverting function"),
         "Invert two signals", "invert_cd4049ub", """
// CD4049UB: use two of the six inverters. Input A (pin 3) <- D2, output G (pin 2) -> D3.
// Input B (pin 5) <- D4, output H (pin 4) -> D5. The sketch drives both inputs and reads the outputs.
// Wiring: A (3) <- D2, G (2) -> D3, B (5) <- D4, H (4) -> D5, C (7), D (9), E (11), F (14) -> GND,
//         VCC (1) -> 5V, VSS (8) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    digitalWrite(4, level);
    delay(10);
    Serial.print("input ");
    Serial.print(level);
    Serial.print("  -> G = ");
    Serial.print(digitalRead(3));
    Serial.print("  H = ");
    Serial.println(digitalRead(5));
    delay(1000);
  }
}
""", wiring=[W("A", "D2"), W("G", "D3"), W("B", "D4"), W("H", "D5"),
             W("C", "GND_1", tie=True), W("D", "GND_1", tie=True), W("E", "GND_1", tie=True),
             W("F", "GND_1", tie=True), W("VCC", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4050B (hex non-inverting buffer / level converter)
dip_part("cd4050b", "CD4050B hex non-inverting buffer",
         "Six non-inverting buffers in one package. It is also used as a logic-level converter from a lower input level to the VCC level.",
         [P("VCC", 1, "power", "VCC", "Positive supply. Put a 100 nF capacitor between this pin and VSS, close to the chip.", accepts=[3.0, 18.0]),
          OUT("G", 2, "G", "Output 1 (non-inverting): G = A."),
          IN("A", 3, "A", "Input 1."),
          OUT("H", 4, "H", "Output 2 (non-inverting): H = B."),
          IN("B", 5, "B", "Input 2."),
          OUT("I", 6, "I", "Output 3 (non-inverting): I = C."),
          IN("C", 7, "C", "Input 3."),
          VSS(8),
          IN("D", 9, "D", "Input 4. Tie unused inputs to VCC or VSS."),
          OUT("J", 10, "J", "Output 4 (non-inverting): J = D."),
          IN("E", 11, "E", "Input 5."),
          OUT("K", 12, "K", "Output 5 (non-inverting): K = E."),
          NC(13),
          IN("F", 14, "F", "Input 6."),
          OUT("L", 15, "L", "Output 6 (non-inverting): L = F."),
          NC(16)],
         "CD4050B", "TI CD4049UB and CD4050B",
         "Six buffers in one package, from 3 V to 18 V. Each output follows its input, and it can shift a lower input level up to the VCC level.",
         [["Supply", "3 V to 18 V recommended (datasheet); absolute maximum 20 V"],
          ["Gates", "6 non-inverting buffers"],
          ["Package", "DIP-16"]],
         ["The datasheet describes it for logic-level conversion from one supply (VCC): the output swings to VCC. Check the input-level limits in the datasheet before you rely on it for that.",
          "Unused inputs must go to VCC or VSS. Pins 13 and 16 are not connected.",
          "The 2026 TI datasheet's CD4050B pin table text repeats the inverting wording from the CD4049UB block. The same document describes the CD4050B as a noninverting buffer, and this model follows that."],
         S("TI CD4049UB and CD4050B datasheet (PDF, SCHS046L, 2026)", TI + "cd4049ub.pdf",
           "pin figure for CD4050B (same numbering as CD4049UB), noninverting description, recommended VCC 3 V to 18 V, level conversion using one supply"),
         "Buffer two signals", "buffer_cd4050b", """
// CD4050B: pass two signals through the buffers. Input A (pin 3) <- D2, output G (pin 2) -> D3.
// Input B (pin 5) <- D4, output H (pin 4) -> D5. The output follows the input (non-inverting).
// Wiring: A (3) <- D2, G (2) -> D3, B (5) <- D4, H (4) -> D5, C (7), D (9), E (11), F (14) -> GND,
//         VCC (1) -> 5V, VSS (8) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    digitalWrite(4, !level);
    delay(10);
    Serial.print("A = ");
    Serial.print(level);
    Serial.print("  G = ");
    Serial.print(digitalRead(3));
    Serial.print("   B = ");
    Serial.print(!level);
    Serial.print("  H = ");
    Serial.println(digitalRead(5));
    delay(1000);
  }
}
""", wiring=[W("A", "D2"), W("G", "D3"), W("B", "D4"), W("H", "D5"),
             W("C", "GND_1", tie=True), W("D", "GND_1", tie=True), W("E", "GND_1", tie=True),
             W("F", "GND_1", tie=True), W("VCC", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4511B (BCD to 7-segment latch decoder driver)
dip_part("cd4511b", "CD4511B BCD-to-seven-segment latch decoder driver",
         "Turns a BCD code into seven segment drives, with a latch, lamp test and blanking. Its outputs source current, so it drives common-cathode LED displays directly.",
         [IN("B", 1, "B", "BCD input, weight 2 (bit 1)."),
          IN("C", 2, "C", "BCD input, weight 4 (bit 2)."),
          IN("LT", 3, "LAMP TEST", "Lamp test, active LOW. Pulls all segments on for testing. Tie HIGH for normal use."),
          IN("BL", 4, "BLANKING", "Blanking, active LOW. Turns the display off. Tie HIGH for normal use."),
          IN("LE", 5, "LATCH ENABLE", "Latch enable (strobe). Tie LOW to let the display follow the BCD inputs. HIGH holds the last code."),
          IN("D", 6, "D", "BCD input, weight 8 (bit 3)."),
          IN("A", 7, "A", "BCD input, weight 1 (bit 0)."),
          VSS(8),
          OUT("e", 9, "e", "Segment e drive. Sources up to 25 mA into a common-cathode LED."),
          OUT("d", 10, "d", "Segment d drive."),
          OUT("c", 11, "c", "Segment c drive."),
          OUT("b", 12, "b", "Segment b drive."),
          OUT("a", 13, "a", "Segment a drive."),
          OUT("g", 14, "g", "Segment g drive."),
          OUT("f", 15, "f", "Segment f drive."),
          VDD(16, 3.0, 18.0)],
         "CD4511B", "TI CD4511B",
         "A BCD-to-seven-segment driver with a code latch, lamp test and blanking. It sources enough current to drive common-cathode LED digits directly.",
         [["Supply", "3 V to 18 V (datasheet operating table); absolute maximum 20 V"],
          ["Outputs", "seven segment drives, up to 25 mA source (datasheet features)"],
          ["Codes", "BCD 0 to 9 shown; 10 to 15 blanked"],
          ["Package", "DIP-16"]],
         ["This is a common-cathode driver. Do not use it with a common-anode display.",
          "Each segment drive still needs a series resistor between the output and the LED. Pick it from the LED current you want.",
          "LT and BL are active LOW. Leave them HIGH (5 V) for a normal display. A floating LT or BL can blank or fill the display at random."],
         S("TI CD4511B datasheet (PDF, SCHS072B)", TI + "cd4511b.pdf",
           "terminal assignment (16-lead, top view), operating table 3 V to 18 V, 25 mA source for common-cathode LEDs, LT and BL active-LOW overbars"),
         "Count 0 to 9", "count_cd4511b", """
// CD4511B: set the BCD inputs to 0..9 once a second. Each segment output drives an LED of a
// common-cathode display through a series resistor (not in the wiring list).
// Wiring: A (7) <- D2, B (1) <- D3, C (2) <- D4, D (6) <- D5, LT (3) -> 5V, BL (4) -> 5V,
//         LE (5) -> GND, VDD (16) -> 5V, VSS (8) -> GND.

const int BCD_PIN[4] = {2, 3, 4, 5};   // A (1), B (2), C (4), D (8)

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(BCD_PIN[b], (digit >> b) & 1 ? HIGH : LOW);
    }
    Serial.print("showing ");
    Serial.println(digit);
    delay(1000);
  }
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"),
             W("LT", "5V", tie=True), W("BL", "5V", tie=True), W("LE", "GND_1", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4510B (BCD presettable up/down counter)
dip_part("cd4510b", "CD4510B BCD presettable up/down counter",
         "A decade (BCD) up/down counter with preset inputs. It counts 0 to 9 and rolls over, and it cascades with a carry in and carry out.",
         [IN("PE", 1, "PRESET ENABLE", "Preset enable. HIGH loads the JAM inputs P1 to P4. Tie LOW to count."),
          OUT("Q4", 2, "Q4", "Counter bit 3 (weight 8)."),
          IN("P4", 3, "P4", "Preset data input for bit 3."),
          IN("P1", 4, "P1", "Preset data input for bit 0."),
          IN("CI", 5, "CARRY IN", "Carry in. Held LOW, the counter counts on each clock edge. HIGH stops the count."),
          OUT("Q1", 6, "Q1", "Counter bit 0 (weight 1)."),
          OUT("CO", 7, "CARRY OUT", "Carry out. Use it to clock the next decade, or gate it with the clock for synchronous cascading."),
          VSS(8),
          IN("RST", 9, "RESET", "Reset. HIGH clears the counter to zero."),
          IN("UD", 10, "UP/DOWN", "HIGH counts up, LOW counts down."),
          OUT("Q2", 11, "Q2", "Counter bit 1 (weight 2)."),
          IN("P2", 12, "P2", "Preset data input for bit 1."),
          IN("P3", 13, "P3", "Preset data input for bit 2."),
          OUT("Q3", 14, "Q3", "Counter bit 2 (weight 4)."),
          IN("CLK", 15, "CLOCK", "Clock. Counts on each positive-going edge."),
          VDD(16, 3.0, 18.0)],
         "CD4510B", "TI CD4510B and CD4516B",
         "A decade up/down counter. It counts 0 to 9 in BCD, and it preset and cascades like the other 4000B up/down counters.",
         [["Supply", "3 V to 18 V (datasheet operating table); absolute maximum 20 V"],
          ["Count", "BCD 0 to 9 (decade)"],
          ["Package", "DIP-16"]],
         ["Out-of-range states: a counter that starts above 9 will go back into the decade within a couple of clock pulses in the up direction and within four in the down direction (datasheet text).",
          "Hold PRESET ENABLE LOW and CARRY IN LOW for normal counting.",
          "Q1 is the 1s bit (weight 1). The binary CD4516B is in the library too: do not mix the two up when you read the outputs."],
         S("TI CD4510B and CD4516B datasheet (PDF, SCHS071B)", TI + "cd4510b.pdf",
           "functional diagram pin numbers (PE 1, P4 3, P1 4, CI 5, Q1 6, CO 7, RESET 9, UD 10, Q2 11, P2 12, P3 13, Q3 14, CLK 15, Q4 2), supply range 3 V to 18 V"),
         "Count 0 to 9 and roll over", "count_cd4510b", """
// CD4510B: count up in BCD. Read Q1 to Q4 (the BCD value) after each clock pulse.
// Wiring: CLOCK (15) <- D2, RESET (9) <- D3, Q1 (6) -> D4, Q2 (11) -> D5, Q3 (14) -> D6, Q4 (2) -> D7,
//         UP/DOWN (10) -> 5V, CARRY IN (5) -> GND, PRESET ENABLE (1) -> GND,
//         P1 (4), P2 (12), P3 (13), P4 (3) -> GND, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q_PIN[4] = {4, 5, 6, 7};   // Q1 (1s) .. Q4 (8s)

int readBcd() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(RST, HIGH);     // clear
  delay(2);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int pulse = 1; pulse <= 12; pulse++) {
    digitalWrite(CLK, HIGH);   // positive-going edge: one count
    delay(2);
    digitalWrite(CLK, LOW);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(": BCD ");
    Serial.println(readBcd());
    delay(300);
  }
  digitalWrite(RST, HIGH);     // clear and start again
  delay(2);
  digitalWrite(RST, LOW);
  delay(2000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("Q1", "D4"), W("Q2", "D5"), W("Q3", "D6"), W("Q4", "D7"),
             W("UD", "5V", tie=True), W("CI", "GND_1", tie=True), W("PE", "GND_1", tie=True),
             W("P1", "GND_1", tie=True), W("P2", "GND_1", tie=True), W("P3", "GND_1", tie=True),
             W("P4", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4516B (binary presettable up/down counter)
dip_part("cd4516b", "CD4516B binary presettable up/down counter",
         "A 4-bit binary up/down counter with preset inputs. It counts 0 to 15 and rolls over, and it cascades with a carry in and carry out.",
         [IN("PE", 1, "PRESET ENABLE", "Preset enable. HIGH loads the JAM inputs P1 to P4. Tie LOW to count."),
          OUT("Q4", 2, "Q4", "Counter bit 3 (weight 8)."),
          IN("P4", 3, "P4", "Preset data input for bit 3."),
          IN("P1", 4, "P1", "Preset data input for bit 0."),
          IN("CI", 5, "CARRY IN", "Carry in. Held LOW, the counter counts on each clock edge. HIGH stops the count."),
          OUT("Q1", 6, "Q1", "Counter bit 0 (weight 1)."),
          OUT("CO", 7, "CARRY OUT", "Carry out. Use it to clock the next stage, or gate it with the clock for synchronous cascading."),
          VSS(8),
          IN("RST", 9, "RESET", "Reset. HIGH clears the counter to zero."),
          IN("UD", 10, "UP/DOWN", "HIGH counts up, LOW counts down."),
          OUT("Q2", 11, "Q2", "Counter bit 1 (weight 2)."),
          IN("P2", 12, "P2", "Preset data input for bit 1."),
          IN("P3", 13, "P3", "Preset data input for bit 2."),
          OUT("Q3", 14, "Q3", "Counter bit 2 (weight 4)."),
          IN("CLK", 15, "CLOCK", "Clock. Counts on each positive-going edge."),
          VDD(16, 3.0, 18.0)],
         "CD4516B", "TI CD4510B and CD4516B",
         "A 4-bit binary up/down counter. It counts 0 to 15 and rolls over, and it has preset inputs and carry in and out for cascading.",
         [["Supply", "3 V to 18 V (datasheet operating table); absolute maximum 20 V"],
          ["Count", "binary 0 to 15"],
          ["Package", "DIP-16"]],
         ["Shares its pin layout with the CD4510B in the same datasheet. The difference is the count: 0 to 15 here, 0 to 9 on the CD4510B.",
          "Hold PRESET ENABLE LOW and CARRY IN LOW for normal counting.",
          "For cascading, follow the datasheet's ripple or synchronous figure: CARRY OUT and CARRY IN are the chaining pins."],
         S("TI CD4510B and CD4516B datasheet (PDF, SCHS071B)", TI + "cd4516b.pdf",
           "functional diagram pin numbers (shared with CD4510B), binary count type, supply range 3 V to 18 V"),
         "Count 0 to 15 and roll over", "count_cd4516b", """
// CD4516B: count up in binary and read Q1 to Q4 (0 to 15). Give 20 pulses so it rolls over once.
// Wiring: CLOCK (15) <- D2, RESET (9) <- D3, Q1 (6) -> D4, Q2 (11) -> D5, Q3 (14) -> D6, Q4 (2) -> D7,
//         UP/DOWN (10) -> 5V, CARRY IN (5) -> GND, PRESET ENABLE (1) -> GND,
//         P1 (4), P2 (12), P3 (13), P4 (3) -> GND, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q_PIN[4] = {4, 5, 6, 7};

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int pulse = 1; pulse <= 20; pulse++) {
    digitalWrite(CLK, HIGH);   // positive-going edge: one count
    delay(2);
    digitalWrite(CLK, LOW);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(": count ");
    Serial.println(readCount());
    delay(300);
  }
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  delay(2000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("Q1", "D4"), W("Q2", "D5"), W("Q3", "D6"), W("Q4", "D7"),
             W("UD", "5V", tie=True), W("CI", "GND_1", tie=True), W("PE", "GND_1", tie=True),
             W("P1", "GND_1", tie=True), W("P2", "GND_1", tie=True), W("P3", "GND_1", tie=True),
             W("P4", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])
