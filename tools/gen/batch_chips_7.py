"""Batch chips_7 (chips2, round 2): 74HC/HCT logic in DIP packages. Every pin number and name was read off the TI
datasheet's "Pin Configuration and Functions" drawing (TOP VIEW), rendered and checked; the polarity and function
claims are only those stated in the datasheet text. Supply: 2 V to 6 V for the HC parts (from each datasheet's features/
recommended operating conditions). Package geometry: KiCad DIP footprints (7.62 mm row spacing for 14/16/20 pin, 15.24 mm for 24 pin)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",), wide=False):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W{'15.24' if wide else '7.62'}mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30] if n <= 16 else [18, 34, 36],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing ({15.24 if wide else 7.62} mm) follow KiCad's {fp.split('/')[-1][:-10]} footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet's pin drawing."),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0)
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub, wide=wide), data, sketch_name, sketch)


def P(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def I(pid, n, name, text):
    return P(pid, n, "sig_in", name, text)


def O(pid, n, name, text):
    return P(pid, n, "sig_out", name, text, drives_v="vcc")


def VCC(n):
    return P("VCC", n, "power", "VCC", "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.", accepts=[2.0, 6.0])


def GND(n):
    return P("GND", n, "gnd", "GND", "Ground.")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


HC_SPECS = lambda pkg: [["Supply", "2 to 6 V (HC)"], ["Logic", "CMOS, 5 V compatible"], ["Package", pkg]]

# ------------------------------------------------------------------ 74HC4017
dip_part("74hc4017", "74HC4017 decade counter (Johnson, 10 outputs)",
         "A counter with ten decoded outputs. Each clock pulse moves the one HIGH output along by one place.",
         [O("Q5", 1, "5 (Q5)", "Decoded output 5. HIGH for one count."),
          O("Q1", 2, "1 (Q1)", "Decoded output 1."),
          O("Q0", 3, "0 (Q0)", "Decoded output 0. HIGH at the start of the count."),
          O("Q2", 4, "2 (Q2)", "Decoded output 2."),
          O("Q6", 5, "6 (Q6)", "Decoded output 6."),
          O("Q7", 6, "7 (Q7)", "Decoded output 7."),
          O("Q3", 7, "3 (Q3)", "Decoded output 3."),
          GND(8),
          O("Q8", 9, "8 (Q8)", "Decoded output 8."),
          O("Q4", 10, "4 (Q4)", "Decoded output 4."),
          O("Q9", 11, "9 (Q9)", "Decoded output 9."),
          O("TC", 12, "TC (carry)", "Carry output: goes LOW when the count passes 5, for cascading another counter."),
          I("CE", 13, "CE (clock enable)", "Clock enable, active LOW. HIGH stops the counting."),
          I("CP", 14, "CP (clock)", "Clock input: counts on the low-to-high edge."),
          I("MR", 15, "MR (reset)", "Reset, active HIGH. Forces count 0."),
          VCC(16)],
         "74HC4017", "TI", "Ten decoded outputs, one HIGH at a time, advanced by a clock. The '4017 is a Johnson counter, not a binary counter.",
         HC_SPECS("DIP-16"),
         ["It is not the CD4017B in the library: the 74HC4017 runs from 2 to 6 V; check the supply before you swap them.",
          "Outputs go HIGH one at a time. You do not read a binary number from them; read the output that is HIGH.",
          "Tie MR LOW (GND) and CE LOW when not used, so the count is not reset or stopped by accident."],
         S("TI CD74HC4017 datasheet (PDF)", TI + "cd74hc4017.pdf", "pin drawing (top view), supply range, function description"),
         "Step through the outputs", "count_74hc4017", """
// 74HC4017: step the counter with a clock on D2 and show which output is HIGH.
// Wiring: CP (pin 14) -> D2, Q0 (pin 3) -> D3, Q1 (pin 2) -> D4 (read), MR (pin 15) -> GND, CE (pin 13) -> GND,
//         VCC (pin 16) -> 5V, GND (pin 8) -> GND.

const int CLK = 2;
const int Q0 = 3;
const int Q1 = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(Q0, INPUT);
  pinMode(Q1, INPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(CLK, HIGH);            // low-to-high edge advances the count
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("Q0=");
    Serial.print(digitalRead(Q0));
    Serial.print(" Q1=");
    Serial.println(digitalRead(Q1));
  }
  delay(1000);
}
""", wiring=[W("CP", "D2"), W("Q0", "D3"), W("Q1", "D4"), W("MR", "GND_1", tie=True), W("CE", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC190 / 74HC191 (same drawing)
HC19X_PINS = lambda: [
    I("DATA_B", 1, "B", "Preset data input B (bit 1). Loaded when LOAD is LOW."),
    O("QB", 2, "QB", "Counter output B."),
    O("QA", 3, "QA", "Counter output A (bit 0)."),
    I("CTEN", 4, "CTEN (count enable)", "Count enable, active LOW. LOW lets the counter count; HIGH stops it."),
    I("DU", 5, "D/U (down/up)", "Direction: HIGH counts down, LOW counts up."),
    O("QC", 6, "QC", "Counter output C."),
    O("QD", 7, "QD", "Counter output D (bit 3)."),
    GND(8),
    I("DATA_D", 9, "D", "Preset data input D."),
    I("DATA_C", 10, "C", "Preset data input C."),
    I("LOAD", 11, "LOAD (parallel load)", "Asynchronous parallel load, active LOW. LOW loads A to D into the counter at once."),
    O("MAXMIN", 12, "MAX/MIN", "Goes HIGH at the maximum or minimum count, used with RCO for cascading."),
    O("RCO", 13, "RCO (ripple clock out)", "Ripple clock output, active LOW. Feeds the clock of the next counter in a chain."),
    I("CLK", 14, "CLK (clock)", "Clock input: the counter changes on a low-to-high edge while CTEN is LOW."),
    I("DATA_A", 15, "A", "Preset data input A (bit 0)."),
    VCC(16)]

dip_part("74hc190", "74HC190 BCD decade up/down counter",
         "A decade (0 to 9) up/down counter with parallel preset. It counts up or down on the clock, under control of D/U.",
         HC19X_PINS(), "74HC190", "TI", "A BCD decade counter with up/down control, preset inputs A to D and a ripple clock output.",
         HC_SPECS("DIP-16"),
         ["The 74HC190 counts 0 to 9 (decade). The 74HC191 uses the same pins but counts 0 to 15 (binary).",
          "LOAD is active LOW and asynchronous: it overrides the clock. Tie it HIGH (5 V) when you do not preset.",
          "CTEN must be LOW to count: a floating CTEN stops or randomises the count."],
         S("TI CD74HC190 datasheet (PDF)", TI + "cd74hc190.pdf", "pin drawing (top view), function description, supply range"),
         "Count up to 9", "count_74hc190", """
// 74HC190 decade counter: count up from 0 to 9 on a clock from D2 and read QA..QD on D3..D6.
// Wiring: CLK (pin 14) -> D2, QA (3) -> D3, QB (2) -> D4, QC (6) -> D5, QD (7) -> D6,
//         LOAD (11) -> 5V, CTEN (4) -> GND, D/U (5) -> GND (count up), A..D (15, 1, 10, 9) -> GND,
//         VCC (16) -> 5V, GND (8) -> GND.

const int CLK = 2;
const int BITS[4] = {3, 4, 5, 6};   // QA, QB, QC, QD

void setup() {
  pinMode(CLK, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(BITS[i], INPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

int readCount() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(BITS[i]) << i;
  return v;
}

void loop() {
  digitalWrite(CLK, HIGH);
  delay(5);
  digitalWrite(CLK, LOW);
  delay(5);
  Serial.print("count = ");
  Serial.println(readCount());
  delay(500);
}
""", wiring=[W("CLK", "D2"), W("QA", "D3"), W("QB", "D4"), W("QC", "D5"), W("QD", "D6"),
             W("LOAD", "5V", tie=True), W("CTEN", "GND_1", tie=True), W("DU", "GND_1", tie=True),
             W("DATA_A", "GND_1", tie=True), W("DATA_B", "GND_1", tie=True), W("DATA_C", "GND_1", tie=True), W("DATA_D", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

dip_part("74hc191", "74HC191 4-bit binary up/down counter",
         "A binary (0 to 15) up/down counter with parallel preset. Same pins as the 74HC190, but it counts in binary.",
         HC19X_PINS(), "74HC191", "TI", "A binary up/down counter with preset inputs A to D, a ripple clock output and up/down control.",
         HC_SPECS("DIP-16"),
         ["Same pin layout as the 74HC190. The only difference is the count: 0 to 15 here, 0 to 9 on the 190.",
          "LOAD is active LOW and asynchronous, like the 190: tie it HIGH when you do not preset.",
          "CTEN must be LOW to count."],
         S("TI CD74HC191 datasheet (PDF)", TI + "cd74hc191.pdf", "pin drawing (top view), function description, supply range"),
         "Count 0 to 15", "count_74hc191", """
// 74HC191 binary counter: count up from 0 to 15 on a clock from D2 and read QA..QD on D3..D6.
// Wiring is the same as the 74HC190: CLK (14) -> D2, QA (3) -> D3, QB (2) -> D4, QC (6) -> D5, QD (7) -> D6,
//         LOAD (11) -> 5V, CTEN (4) -> GND, D/U (5) -> GND, A..D -> GND, VCC (16) -> 5V, GND (8) -> GND.

const int CLK = 2;
const int BITS[4] = {3, 4, 5, 6};

void setup() {
  pinMode(CLK, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(BITS[i], INPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

int readCount() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(BITS[i]) << i;
  return v;
}

void loop() {
  digitalWrite(CLK, HIGH);
  delay(5);
  digitalWrite(CLK, LOW);
  delay(5);
  Serial.print("count = ");
  Serial.println(readCount());
  delay(500);
}
""", wiring=[W("CLK", "D2"), W("QA", "D3"), W("QB", "D4"), W("QC", "D5"), W("QD", "D6"),
             W("LOAD", "5V", tie=True), W("CTEN", "GND_1", tie=True), W("DU", "GND_1", tie=True),
             W("DATA_A", "GND_1", tie=True), W("DATA_B", "GND_1", tie=True), W("DATA_C", "GND_1", tie=True), W("DATA_D", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC195
dip_part("74hc195", "74HC195 4-bit parallel-access shift register",
         "A 4-bit shift register that can also load all four bits in parallel. Shifts right on the clock while PE is HIGH.",
         [I("MR", 1, "MR (master reset)", "Asynchronous master reset, active LOW. Sets all Q outputs LOW."),
          I("J", 2, "J", "Serial input of the first stage (with K)."),
          I("KN", 3, "K (bar)", "Serial input of the first stage, complementary to J. Tie J and K together for a D input."),
          I("D0", 4, "D0", "Parallel data input bit 0 (Q0)."),
          I("D1", 5, "D1", "Parallel data input bit 1 (Q1)."),
          I("D2", 6, "D2", "Parallel data input bit 2 (Q2)."),
          I("D3", 7, "D3", "Parallel data input bit 3 (Q3)."),
          GND(8),
          I("PE", 9, "PE (parallel enable, bar)", "Parallel enable, active LOW: LOW loads D0 to D3 on the clock edge; HIGH shifts."),
          I("CP", 10, "CP (clock)", "Clock: data moves on the low-to-high edge."),
          O("Q3N", 11, "Q3 (bar)", "Complementary output of the last stage."),
          O("Q3", 12, "Q3", "Output of the last stage."),
          O("Q2", 13, "Q2", "Output of stage 2."),
          O("Q1", 14, "Q1", "Output of stage 1."),
          O("Q0", 15, "Q0", "Output of stage 0 (first stage)."),
          VCC(16)],
         "74HC195", "TI", "A shift register with parallel load: load a 4-bit value, or shift serial data in on the clock.",
         HC_SPECS("DIP-16"),
         ["PE is active LOW for parallel load: while it is LOW, the clock loads D0 to D3. When it is HIGH, the clock shifts data.",
          "MR is active LOW and clears all outputs at once, independent of the clock.",
          "The J and K inputs are for serial data; tie them together to use the first stage as a plain D input."],
         S("TI CD74HC195 datasheet (PDF)", TI + "cd74hc195.pdf", "pin drawing (top view), function description, supply range"),
         "Load then shift", "shift_74hc195", """
// 74HC195: load 0101 in parallel, then read the outputs. PE LOW loads on the clock edge.
// Wiring: CP (10) -> D2, PE (9) -> D3, D0 (4) -> 5V, D1 (5) -> GND, D2 (6) -> 5V, D3 (7) -> GND,
//         MR (1) -> 5V (not reset), J (2) and K (3) -> GND (unused for parallel load),
//         Q0 (15) -> D4, Q1 (14) -> D5, Q2 (13) -> D6, Q3 (12) -> D7 (read),
//         VCC (16) -> 5V, GND (8) -> GND.

const int CLK = 2;
const int PE = 3;
const int Q_PINS[4] = {4, 5, 6, 7};   // Q0..Q3

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(PE, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PINS[i], INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(PE, LOW);                // parallel load mode
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLK, HIGH);              // rising edge loads D0..D3
  delay(5);
  digitalWrite(CLK, LOW);
  delay(5);
  Serial.print("Q3..Q0 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PINS[i]));
  Serial.println();
  delay(1000);
}
""", wiring=[W("CP", "D2"), W("PE", "D3"), W("D0", "5V", tie=True), W("D1", "GND_1", tie=True),
             W("D2", "5V", tie=True), W("D3", "GND_1", tie=True), W("MR", "5V", tie=True),
             W("J", "GND_1", tie=True), W("KN", "GND_1", tie=True),
             W("Q0", "D4"), W("Q1", "D5"), W("Q2", "D6"), W("Q3", "D7"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC192
dip_part("74hc192", "74HC192 BCD decade up/down counter (two clocks)",
         "A decade up/down counter with separate count-up and count-down clock inputs, and a parallel preset.",
         [I("P1", 1, "P1", "Preset data input 1 (bit 1)."),
          O("Q1", 2, "Q1", "Counter output 1."),
          O("Q0", 3, "Q0", "Counter output 0 (bit 0)."),
          I("CPD", 4, "CPD (count down clock)", "Count-down clock. A rising edge counts down; tie HIGH when not used."),
          I("CPU", 5, "CPU (count up clock)", "Count-up clock. A rising edge counts up; tie HIGH when not used."),
          O("Q2", 6, "Q2", "Counter output 2."),
          O("Q3", 7, "Q3", "Counter output 3 (bit 3)."),
          GND(8),
          I("P3", 9, "P3", "Preset data input 3."),
          I("P2", 10, "P2", "Preset data input 2."),
          I("PL", 11, "PL (parallel load, bar)", "Parallel load, active LOW: asynchronously loads P0 to P3."),
          O("TCU", 12, "TCU (carry, bar)", "Terminal count up: goes LOW near the top of the count (for cascading)."),
          O("TCD", 13, "TCD (borrow, bar)", "Terminal count down: goes LOW near the bottom of the count (for cascading)."),
          I("MR", 14, "MR (master reset)", "Asynchronous reset, active HIGH. Forces count 0."),
          I("P0", 15, "P0", "Preset data input 0 (bit 0)."),
          VCC(16)],
         "74HC192", "TI", "A BCD decade counter that counts up or down on two separate clocks, with preset and reset.",
         HC_SPECS("DIP-16"),
         ["Unlike the 74HC190, this part has two clocks: CPU counts up, CPD counts down. Keep the unused one HIGH.",
          "MR is active HIGH and clears the count; PL is active LOW and loads the preset.",
          "It is a decade (0 to 9) counter. The 74HC193 is the binary (0 to 15) version of the same pinout."],
         S("TI CD74HC192 datasheet (PDF)", TI + "cd74hc192.pdf", "pin drawing (top view), function description, supply range"),
         "Count up", "count_74hc192", """
// 74HC192 decade up counter: pulse CPU (pin 5) and read Q0..Q3 on D3..D6.
// Wiring: CPU (5) -> D2, CPD (4) -> 5V (unused), MR (14) -> GND, PL (11) -> 5V,
//         P0..P3 (15, 1, 10, 9) -> GND, Q0 (3) -> D3, Q1 (2) -> D4, Q2 (6) -> D5, Q3 (7) -> D6,
//         VCC (16) -> 5V, GND (8) -> GND.

const int CPU = 2;
void setup() {
  pinMode(CPU, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
  digitalWrite(CPU, HIGH);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CPU, LOW);
  delay(5);
  digitalWrite(CPU, HIGH);              // rising edge counts up
  delay(5);
  int v = digitalRead(3) | (digitalRead(4) << 1) | (digitalRead(5) << 2) | (digitalRead(6) << 3);
  Serial.print("count = ");
  Serial.println(v);
  delay(500);
}
""", wiring=[W("CPU", "D2"), W("CPD", "5V", tie=True), W("MR", "GND_1", tie=True), W("PL", "5V", tie=True),
             W("P0", "GND_1", tie=True), W("P1", "GND_1", tie=True), W("P2", "GND_1", tie=True), W("P3", "GND_1", tie=True),
             W("Q0", "D3"), W("Q1", "D4"), W("Q2", "D5"), W("Q3", "D6"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC123
dip_part("74hc123", "74HC123 dual retriggerable monostable",
         "Two one-shots. Each makes a timed output pulse when its B input is triggered, and the pulse length is set by an external R and C.",
         [I("1A", 1, "1A (bar)", "Trigger A of one-shot 1, active LOW. With A LOW, a rising edge on B triggers the pulse."),
          I("1B", 2, "1B", "Trigger B of one-shot 1. Rising edge triggers when A is LOW."),
          I("1RN", 3, "1R (bar)", "Clear of one-shot 1, active LOW: stops the pulse."),
          O("1QN", 4, "1Q (bar)", "Inverted output of one-shot 1.", ),
          O("2Q", 5, "2Q", "Output of one-shot 2."),
          P("2CX", 6, "io", "2Cx", "Timing capacitor connection for one-shot 2."),
          P("2RXCX", 7, "io", "2Rx/Cx", "Timing resistor and capacitor connection for one-shot 2."),
          GND(8),
          I("2AN", 9, "2A (bar)", "Trigger A of one-shot 2, active LOW."),
          I("2B", 10, "2B", "Trigger B of one-shot 2."),
          I("2RN", 11, "2R (bar)", "Clear of one-shot 2, active LOW."),
          O("2QN", 12, "2Q (bar)", "Inverted output of one-shot 2."),
          O("1Q", 13, "1Q", "Output of one-shot 1."),
          P("1CX", 14, "io", "1Cx", "Timing capacitor connection for one-shot 1."),
          P("1RXCX", 15, "io", "1Rx/Cx", "Timing resistor and capacitor connection for one-shot 1."),
          VCC(16)],
         "74HC123", "TI", "Two retriggerable one-shots. The pulse length depends on an external resistor and capacitor.",
         [["Supply", "2 to 6 V (HC)"], ["Outputs", "2 pulse generators (Q and Q-bar)"], ["Timing", "external R (Rx) and C (Cx)"], ["Package", "DIP-16"]],
         ["Pulse length is set by the external R and C. The datasheet gives the formula; do not guess a value without it.",
          "Retriggerable: a new trigger during a pulse extends it.",
          "Tie unused trigger and clear inputs to a defined level (for example GND or VCC) rather than leaving them open."],
         S("TI CD74HC123 datasheet (PDF)", TI + "cd74hc123.pdf", "pin drawing (top view), truth table, supply range"),
         "Make a timed pulse", "oneshot_74hc123", """
// 74HC123 one-shot 1: a rising edge on 1B (pin 2) starts a pulse on 1Q (pin 13). 1A (pin 1) is tied LOW.
// Wiring: 1B (2) <- D2, 1Q (13) -> D3 (read), 1A (1) -> GND, 1R (3) -> 5V,
//         1Cx (14) and 1Rx/Cx (15): a capacitor between 14 and 15, and a resistor from 15 to 5V (set the pulse length),
//         2A (9) -> 5V, 2B (10) -> GND, 2R (11) -> 5V, 2Cx (6) and 2Rx/Cx (7) left open or as its own R-C,
//         VCC (16) -> 5V, GND (8) -> GND.
// The sketch triggers the pulse with a LOW-then-HIGH on pin 2 and reads 1Q.

const int TRIG = 2;
const int OUT = 3;

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(OUT, INPUT);
  digitalWrite(TRIG, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(TRIG, LOW);
  delay(2);
  digitalWrite(TRIG, HIGH);             // rising edge on 1B starts the pulse
  unsigned long start = millis();
  while (digitalRead(OUT) == LOW && millis() - start < 200) { }
  while (digitalRead(OUT) == HIGH) { }
  Serial.print("pulse ms: ");
  Serial.println(millis() - start);
  delay(1000);
}
""", wiring=[W("1B", "D2"), W("1Q", "D3"), W("1A", "GND_1", tie=True), W("1RN", "5V", tie=True),
             W("2AN", "5V", tie=True), W("2B", "GND_1", tie=True), W("2RN", "5V", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])
