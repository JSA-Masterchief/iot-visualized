"""Batch chips_8 (chips2, round 2): more 74HC logic in DIP packages. Pin numbers and names were read off the TI
datasheets' "Pin Configuration and Functions" drawings (TOP VIEW), rendered and checked. Polarity claims are only those
the datasheet text states (for example "data inputs and outputs are active at the low logic level" for 74HC148,
"falling-edge" clocking for 74HC390). Where a polarity is in the function table only, the part says so.
Supply: 2 V to 6 V (HC). Geometry: KiCad DIP footprints (7.62 mm row for 14/16/20 pin, 15.24 mm for 24 pin)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",), wide=False):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W{'15.24' if wide else '7.62'}mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30] if n <= 16 else [18, 34, 36],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing ({15.24 if wide else 7.62} mm) follow KiCad's DIP-{n} footprint. "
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


def GND(n, pid="GND"):
    return P(pid, n, "gnd", "GND", "Ground.")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


HC_SPECS = lambda pkg: [["Supply", "2 to 6 V (HC)"], ["Logic", "CMOS, 5 V compatible"], ["Package", pkg]]

# ------------------------------------------------------------------ 74HC148
dip_part("74hc148", "74HC148 8-to-3 priority encoder",
         "Takes eight active-LOW request lines and outputs the number of the highest-numbered one as a 3-bit code.",
         [I("I4", 1, "4", "Data input 4 (active LOW)."),
          I("I5", 2, "5", "Data input 5 (active LOW)."),
          I("I6", 3, "6", "Data input 6 (active LOW)."),
          I("I7", 4, "7", "Data input 7 (active LOW). Highest priority."),
          I("EI", 5, "EI (enable input, bar)", "Enable input, active LOW. HIGH disables the encoder: all outputs go HIGH."),
          O("A2", 6, "A2 (bar)", "Code output bit 2 (value 4), active LOW."),
          O("A1", 7, "A1 (bar)", "Code output bit 1 (value 2), active LOW."),
          GND(8),
          O("A0", 9, "A0 (bar)", "Code output bit 0 (value 1), active LOW."),
          I("I0", 10, "0", "Data input 0 (active LOW). Lowest priority."),
          I("I1", 11, "1", "Data input 1 (active LOW)."),
          I("I2", 12, "2", "Data input 2 (active LOW)."),
          I("I3", 13, "3", "Data input 3 (active LOW)."),
          O("GS", 14, "GS (group signal, bar)", "Goes LOW when any data input is active. Used for cascading."),
          O("EO", 15, "EO (enable output, bar)", "Enable output, LOW when enabled and no input is active. Used for cascading."),
          VCC(16)],
         "74HC148", "TI", "An 8-line priority encoder with active-LOW inputs and outputs; the highest-numbered active input wins.",
         HC_SPECS("DIP-16"),
         ["The datasheet states that data inputs and outputs are active at the LOW logic level: an active input is LOW and the output code is inverted.",
          "Priority: if several inputs are LOW, the highest-numbered one sets the code. Unused inputs must be tied HIGH (5 V), not left open.",
          "EI must be LOW to enable the encoder. Tie it to GND when you do not use the enable."],
         S("TI SN74HC148 datasheet (PDF)", TI + "sn74hc148.pdf", "pin drawing (top view), active-low statement, supply range"),
         "Encode one button", "encode_74hc148", """
// 74HC148: pull input 3 LOW (press a button on D2) and read the active-low 3-bit code on D3..D5.
// Wiring: I3 (pin 13) <- D2 (button to GND, with a pull-up on D2 or the internal one),
//         I0, I1, I2, I4, I5, I6, I7 (pins 10, 11, 12, 1, 2, 3, 4) -> 5V (tied HIGH, inactive),
//         EI (pin 5) -> GND (enabled), A0 (9) -> D3, A1 (7) -> D4, A2 (6) -> D5, VCC (16) -> 5V, GND (8) -> GND.
// The code is inverted: input 3 gives A2 A1 A0 = 1 0 0.

const int BTN = 2;
const int A0_PIN = 3, A1_PIN = 4, A2_PIN = 5;

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  pinMode(A0_PIN, INPUT);
  pinMode(A1_PIN, INPUT);
  pinMode(A2_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  // Button pressed = D2 LOW, which drives I3 LOW through the wiring above.
  int a0 = digitalRead(A0_PIN);
  int a1 = digitalRead(A1_PIN);
  int a2 = digitalRead(A2_PIN);
  Serial.print("A2A1A0 (active low) = ");
  Serial.print(a2); Serial.print(a1); Serial.println(a0);
  delay(300);
}
""", wiring=[W("I3", "D2"), W("I0", "5V", tie=True), W("I1", "5V", tie=True), W("I2", "5V", tie=True),
             W("I4", "5V", tie=True), W("I5", "5V", tie=True), W("I6", "5V", tie=True), W("I7", "5V", tie=True),
             W("EI", "GND_1", tie=True), W("A0", "D3"), W("A1", "D4"), W("A2", "D5"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC390
dip_part("74hc390", "74HC390 dual decade counter",
         "Two independent decade counters in one chip. Each counts on the falling edge of its clock.",
         [I("1CLKA", 1, "1CLK A (bar)", "Clock A of counter 1. Counts on the HIGH-to-LOW (falling) edge."),
          I("1CLR", 2, "1CLR", "Clear of counter 1. Forces its outputs LOW."),
          O("1QA", 3, "1QA", "Output A of counter 1."),
          I("1CLKB", 4, "1CLK B (bar)", "Clock B of counter 1. Counts on the falling edge."),
          O("1QB", 5, "1QB", "Output B of counter 1."),
          O("1QC", 6, "1QC", "Output C of counter 1."),
          O("1QD", 7, "1QD", "Output D of counter 1."),
          GND(8),
          O("2QD", 9, "2QD", "Output D of counter 2."),
          O("2QC", 10, "2QC", "Output C of counter 2."),
          O("2QB", 11, "2QB", "Output B of counter 2."),
          I("2CLKB", 12, "2CLK B (bar)", "Clock B of counter 2. Counts on the falling edge."),
          O("2QA", 13, "2QA", "Output A of counter 2."),
          I("2CLR", 14, "2CLR", "Clear of counter 2."),
          I("2CLKA", 15, "2CLK A (bar)", "Clock A of counter 2. Counts on the falling edge."),
          VCC(16)],
         "74HC390", "TI", "Two decade counters, each with its own clock and clear. The clocks count on the falling edge.",
         HC_SPECS("DIP-16"),
         ["The clock inputs count on the HIGH-to-LOW transition (the datasheet's falling-edge wording), not the rising edge.",
          "The clear inputs (1CLR, 2CLR) are active HIGH: tie them LOW when you are not clearing.",
          "The two counters are independent: each one has its own clock, clear and outputs."],
         S("TI CD74HC390 datasheet (PDF)", TI + "cd74hc390.pdf", "pin drawing (top view), falling-edge statement, supply range"),
         "Count on the falling edge", "count_74hc390", """
// 74HC390 counter 1, clock A: send a falling edge on D2 and read QA on D3.
// Wiring: 1CLKA (pin 1) <- D2, 1QA (pin 3) -> D3, 1CLR (pin 2) -> GND, 1CLKB (pin 4) -> 5V (unused),
//         2CLKA (15), 2CLKB (12) -> 5V, 2CLR (14) -> GND, VCC (16) -> 5V, GND (8) -> GND.

const int CLK = 2;
const int QA = 3;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(QA, INPUT);
  digitalWrite(CLK, HIGH);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLK, LOW);               // falling edge counts
  delay(5);
  digitalWrite(CLK, HIGH);
  delay(5);
  Serial.print("1QA = ");
  Serial.println(digitalRead(QA));
  delay(500);
}
""", wiring=[W("1CLKA", "D2"), W("1QA", "D3"), W("1CLR", "GND_1", tie=True), W("1CLKB", "5V", tie=True),
             W("2CLKA", "5V", tie=True), W("2CLKB", "5V", tie=True), W("2CLR", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC4094
dip_part("74hc4094", "74HC4094 8-bit shift-and-store register",
         "An 8-bit serial-in shift register with a storage latch. Data shifts in on CP; STROBE copies it to the outputs.",
         [I("STROBE", 1, "STROBE", "Strobe: copies the shift register into the storage register and outputs while HIGH."),
          I("DATA", 2, "DATA", "Serial data input."),
          I("CP", 3, "CP (clock)", "Shift clock: shifts the serial data one bit per clock."),
          O("Q0", 4, "Q0", "Parallel output bit 0."),
          O("Q1", 5, "Q1", "Parallel output bit 1."),
          O("Q2", 6, "Q2", "Parallel output bit 2."),
          O("Q3", 7, "Q3", "Parallel output bit 3."),
          GND(8),
          O("QS1", 9, "QS1", "Serial output of the shift register stage 8 (for cascading)."),
          O("QS2", 10, "QS2", "Serial output of the storage stage (for cascading)."),
          O("Q7", 11, "Q7", "Parallel output bit 7."),
          O("Q6", 12, "Q6", "Parallel output bit 6."),
          O("Q5", 13, "Q5", "Parallel output bit 5."),
          O("Q4", 14, "Q4", "Parallel output bit 4."),
          I("OE", 15, "OE", "Output enable. Its active level is given in the datasheet's function table."),
          VCC(16)],
         "74HC4094", "TI", "A shift register that holds its outputs steady while new data shifts in, then copies them on STROBE.",
         HC_SPECS("DIP-16"),
         ["Data shifts on CP; the outputs change only when STROBE is HIGH. That lets you shift a whole byte before showing it.",
          "Check the OE active level in the datasheet function table before tying it.",
          "QS1 and QS2 let you chain more of these registers without extra logic."],
         S("TI CD74HC4094 datasheet (PDF)", TI + "cd74hc4094.pdf", "pin drawing (top view), function description, supply range"),
         "Shift a byte out", "shift_74hc4094", """
// 74HC4094: shift a byte in on DATA and copy it to the outputs with STROBE.
// Wiring: DATA (pin 2) <- D2, CP (3) <- D3, STROBE (1) <- D4, Q0 (4) -> D5 (read),
//         OE (15): tie per the datasheet function table, VCC (16) -> 5V, GND (8) -> GND.

const int DATA = 2, CP = 3, STROBE = 4, Q0 = 5;

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CP, OUTPUT);
  pinMode(STROBE, OUTPUT);
  pinMode(Q0, INPUT);
  digitalWrite(STROBE, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 7; i >= 0; i--) {         // most significant bit first
    digitalWrite(DATA, (0xA5 >> i) & 1);
    digitalWrite(CP, HIGH); delayMicroseconds(10);
    digitalWrite(CP, LOW);  delayMicroseconds(10);
  }
  digitalWrite(STROBE, HIGH);            // copy to outputs
  delayMicroseconds(10);
  digitalWrite(STROBE, LOW);
  Serial.print("Q0 after strobe = ");
  Serial.println(digitalRead(Q0));
  delay(1000);
}
""", wiring=[W("STROBE", "D4"), W("DATA", "D2"), W("CP", "D3"), W("Q0", "D5"), W("VCC", "5V"), W("GND", "GND_1")])

# ------------------------------------------------------------------ 74HC4024
dip_part("74hc4024", "74HC4024 7-stage binary ripple counter",
         "A 7-stage binary counter: Q1 is the first stage (divide by 2), Q7 the last (divide by 128).",
         [I("CP", 1, "CP (clock)", "Clock input for the counter."),
          I("MR", 2, "MR (master reset)", "Reset: clears the count when HIGH."),
          O("Q7", 3, "Q7", "Output of stage 7 (divide by 128)."),
          O("Q6", 4, "Q6", "Output of stage 6 (divide by 64)."),
          O("Q5", 5, "Q5", "Output of stage 5 (divide by 32)."),
          O("Q4", 6, "Q4", "Output of stage 4 (divide by 16)."),
          GND(7),
          P("NC8", 8, "nc", "NC", "No connection."),
          O("Q3", 9, "Q3", "Output of stage 3 (divide by 8)."),
          P("NC10", 10, "nc", "NC", "No connection."),
          O("Q2", 11, "Q2", "Output of stage 2 (divide by 4)."),
          O("Q1", 12, "Q1", "Output of stage 1 (divide by 2)."),
          P("NC13", 13, "nc", "NC", "No connection."),
          VCC(14)],
         "74HC4024", "TI", "A 7-stage binary ripple counter with a master reset.",
         HC_SPECS("DIP-14"),
         ["Pins 8, 10 and 13 are not connected: do not wire them.",
          "Ripple counter: each stage is clocked by the one before it, so the outputs settle one after another. Do not read them at the same instant as fast clock edges.",
          "MR clears the count when HIGH; tie it LOW (GND) when not clearing."],
         S("TI CD74HC4024 datasheet (PDF)", TI + "cd74hc4024.pdf", "pin drawing (top view), 7-stage description, supply range"),
         "Divide by 2 and 4", "divide_74hc4024", """
// 74HC4024: count clock pulses on CP (pin 1) and read Q1 (pin 12) and Q2 (pin 11) to see the divide-by-2 and divide-by-4.
// Wiring: CP (1) <- D2, MR (2) -> GND, Q1 (12) -> D3 (read), Q2 (11) -> D4 (read), VCC (14) -> 5V, GND (7) -> GND.

const int CP = 2, Q1 = 3, Q2 = 4;

void setup() {
  pinMode(CP, OUTPUT);
  pinMode(Q1, INPUT);
  pinMode(Q2, INPUT);
  digitalWrite(CP, HIGH);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 8; i++) {
    digitalWrite(CP, LOW);
    delay(5);
    digitalWrite(CP, HIGH);
    delay(5);
    Serial.print("Q1="); Serial.print(digitalRead(Q1));
    Serial.print(" Q2="); Serial.println(digitalRead(Q2));
  }
  delay(1000);
}
""", wiring=[W("CP", "D2"), W("MR", "GND_1", tie=True), W("Q1", "D3"), W("Q2", "D4"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC574
dip_part("74hc574", "74HC574 octal D flip-flop with 3-state outputs",
         "Eight D flip-flops sharing one clock. The outputs can be switched off (high-impedance) to share a bus.",
         [I("OE", 1, "OE (bar)", "Output enable, active LOW. HIGH puts all eight outputs in high-impedance (off)."),
          I("1D", 2, "1D", "Data input 1."),
          I("2D", 3, "2D", "Data input 2."),
          I("3D", 4, "3D", "Data input 3."),
          I("4D", 5, "4D", "Data input 4."),
          I("5D", 6, "5D", "Data input 5."),
          I("6D", 7, "6D", "Data input 6."),
          I("7D", 8, "7D", "Data input 7."),
          I("8D", 9, "8D", "Data input 8."),
          GND(10),
          I("CLK", 11, "CLK", "Clock: the flip-flops take their D inputs on the clock edge (see the datasheet function table for the edge)."),
          O("8Q", 12, "8Q", "Output 8."),
          O("7Q", 13, "7Q", "Output 7."),
          O("6Q", 14, "6Q", "Output 6."),
          O("5Q", 15, "5Q", "Output 5."),
          O("4Q", 16, "4Q", "Output 4."),
          O("3Q", 17, "3Q", "Output 3."),
          O("2Q", 18, "2Q", "Output 2."),
          O("1Q", 19, "1Q", "Output 1."),
          VCC(20)],
         "74HC574", "TI", "Eight edge-triggered D flip-flops with three-state outputs, sharing one clock and one output enable.",
         HC_SPECS("DIP-20"),
         ["OE is active LOW. With OE HIGH the outputs are off (high-impedance), so do not drive them from two places at once.",
          "The flip-flops store on the clock edge; the datasheet function table gives the exact edge.",
          "Tie OE LOW (GND) if you do not need the three-state feature."],
         S("TI SN74HC574 datasheet (PDF)", TI + "sn74hc574.pdf", "pin drawing (top view), supply range, OE statement"),
         "Store a byte", "store_74hc574", """
// 74HC574: put the byte 0xA5 on D1..D8 and clock it in; read Q1 on D2.
// Wiring: OE (1) -> GND (outputs on), CLK (11) <- D2 (clock), 1D..8D (2..9) <- D3..D10 (data, shared with the reads),
//         1Q (19) -> A0 (read), VCC (20) -> 5V, GND (10) -> GND.

const int CLK = 2;
const int DATA_PINS[8] = {3, 4, 5, 6, 7, 8, 9, 10};

void setup() {
  pinMode(CLK, OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(DATA_PINS[i], OUTPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 8; i++) digitalWrite(DATA_PINS[i], (0xA5 >> i) & 1);
  digitalWrite(CLK, HIGH);              // clock edge stores the byte
  delay(5);
  digitalWrite(CLK, LOW);
  delay(1000);
  Serial.println("stored 0xA5 (read back the 1Q pin on A0 to check)");
}
""", wiring=[W("OE", "GND_1", tie=True), W("CLK", "D2"), W("1D", "D3"), W("2D", "D4"), W("3D", "D5"), W("4D", "D6"),
             W("5D", "D7"), W("6D", "D8"), W("7D", "D9"), W("8D", "D10"), W("1Q", "A0"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC573
dip_part("74hc573", "74HC573 octal transparent latch",
         "Eight latches that follow their D inputs while LE is at its transparent level, and hold the last value when LE changes.",
         [I("OE", 1, "OE (bar)", "Output enable, active LOW. HIGH puts all outputs in high-impedance."),
          I("1D", 2, "1D", "Data input 1."),
          I("2D", 3, "2D", "Data input 2."),
          I("3D", 4, "3D", "Data input 3."),
          I("4D", 5, "4D", "Data input 4."),
          I("5D", 6, "5D", "Data input 5."),
          I("6D", 7, "6D", "Data input 6."),
          I("7D", 8, "7D", "Data input 7."),
          I("8D", 9, "8D", "Data input 8."),
          GND(10),
          I("LE", 11, "LE (latch enable)", "Latch enable. The datasheet function table gives the level at which the latch is transparent."),
          O("8Q", 12, "8Q", "Output 8."),
          O("7Q", 13, "7Q", "Output 7."),
          O("6Q", 14, "6Q", "Output 6."),
          O("5Q", 15, "5Q", "Output 5."),
          O("4Q", 16, "4Q", "Output 4."),
          O("3Q", 17, "3Q", "Output 3."),
          O("2Q", 18, "2Q", "Output 2."),
          O("1Q", 19, "1Q", "Output 1."),
          VCC(20)],
         "74HC573", "TI", "Eight transparent D latches with three-state outputs. Unlike the 574, the outputs follow the inputs while the latch is open.",
         HC_SPECS("DIP-20"),
         ["A latch is transparent while LE is at its active level: the outputs then follow the D inputs. The function table gives that level.",
          "A latch is not a flip-flop: it does not capture on a single edge; it holds the value while LE is closed.",
          "OE is active LOW, like the 574."],
         S("TI CD74HC573 datasheet (PDF)", TI + "cd74hc573.pdf", "pin drawing (top view), latch description, supply range"),
         "Latch a value", "latch_74hc573", """
// 74HC573: hold the outputs with LE closed. This sketch shows the wiring; check the latch level in the function table.
// Wiring: OE (1) -> GND, LE (11) <- D2, 1D (2) <- D3, 1Q (19) -> A0 (read), VCC (20) -> 5V, GND (10) -> GND.

const int LE_PIN = 2;
const int D1_PIN = 3;

void setup() {
  pinMode(LE_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(D1_PIN, HIGH);
  digitalWrite(LE_PIN, HIGH);            // whichever level the function table calls transparent
  delay(5);
  digitalWrite(LE_PIN, LOW);             // latch closes: outputs keep their value
  delay(5);
  digitalWrite(D1_PIN, LOW);             // input changes; the held output must not follow
  delay(1000);
  Serial.println("held value on 1Q should stay HIGH while LE is closed");
}
""", wiring=[W("OE", "GND_1", tie=True), W("LE", "D2"), W("1D", "D3"), W("1Q", "A0"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC365
dip_part("74hc365", "74HC365 hex buffer with two enables",
         "Six non-inverting buffers in two groups, each group with its own active-LOW output enable.",
         [I("OE1", 1, "OE1 (bar)", "Output enable for one group of buffers, active LOW."),
          I("A1", 2, "A1", "Input 1."),
          O("Y1", 3, "Y1", "Output 1."),
          I("A2", 4, "A2", "Input 2."),
          O("Y2", 5, "Y2", "Output 2."),
          I("A3", 6, "A3", "Input 3."),
          O("Y3", 7, "Y3", "Output 3."),
          GND(8),
          O("Y4", 9, "Y4", "Output 4."),
          I("A4", 10, "A4", "Input 4."),
          O("Y5", 11, "Y5", "Output 5."),
          I("A5", 12, "A5", "Input 5."),
          O("Y6", 13, "Y6", "Output 6."),
          I("A6", 14, "A6", "Input 6."),
          I("OE2", 15, "OE2 (bar)", "Output enable for the other group, active LOW."),
          VCC(16)],
         "74HC365", "TI", "A hex buffer with two active-LOW output enables. Use it to put several signals on one bus.",
         HC_SPECS("DIP-16"),
         ["The outputs are three-state: when the enable is HIGH the output is off (high-impedance), not LOW.",
          "Two enables, one for each group of buffers; the function table gives the group assignments.",
          "Tie unused inputs to GND or VCC, never leave them open."],
         S("TI SN74HC365 datasheet (PDF)", TI + "sn74hc365.pdf", "pin drawing (top view), supply range, enable statement"),
         "Buffer one signal", "buffer_74hc365", """
// 74HC365: buffer the signal on A1 (pin 2) to Y1 (pin 3), enabled by OE1 (pin 1) tied LOW.
// Wiring: OE1 (1) -> GND, A1 (2) <- D2, Y1 (3) -> D3 (read), A2 (4), A3 (6), A4..A6 (10, 12, 14) -> GND,
//         OE2 (15) -> 5V (disabled), VCC (16) -> 5V, GND (8) -> GND.

const int A1_PIN = 2;
const int Y1_PIN = 3;

void setup() {
  pinMode(A1_PIN, OUTPUT);
  pinMode(Y1_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v <= 1; v++) {
    digitalWrite(A1_PIN, v);
    delay(5);
    Serial.print("A1=");
    Serial.print(v);
    Serial.print("  Y1=");
    Serial.println(digitalRead(Y1_PIN));
    delay(800);
  }
}
""", wiring=[W("OE1", "GND_1", tie=True), W("A1", "D2"), W("Y1", "D3"), W("A2", "GND_1", tie=True),
             W("A3", "GND_1", tie=True), W("A4", "GND_1", tie=True), W("A5", "GND_1", tie=True), W("A6", "GND_1", tie=True),
             W("OE2", "5V", tie=True), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC688
dip_part("74hc688", "74HC688 8-bit identity comparator",
         "Compares two 8-bit numbers P and Q. Its P = Q output says whether they are equal.",
         [I("OE", 1, "OE (bar)", "Output enable, active LOW for the P = Q output."),
          I("P0", 2, "P0", "Bit 0 of number P."),
          I("Q0", 3, "Q0", "Bit 0 of number Q."),
          I("P1", 4, "P1", "Bit 1 of number P."),
          I("Q1", 5, "Q1", "Bit 1 of number Q."),
          I("P2", 6, "P2", "Bit 2 of number P."),
          I("Q2", 7, "Q2", "Bit 2 of number Q."),
          I("P3", 8, "P3", "Bit 3 of number P."),
          I("Q3", 9, "Q3", "Bit 3 of number Q."),
          GND(10),
          I("P4", 11, "P4", "Bit 4 of number P."),
          I("Q4", 12, "Q4", "Bit 4 of number Q."),
          I("P5", 13, "P5", "Bit 5 of number P."),
          I("Q5", 14, "Q5", "Bit 5 of number Q."),
          I("P6", 15, "P6", "Bit 6 of number P."),
          I("Q6", 16, "Q6", "Bit 6 of number Q."),
          I("P7", 17, "P7", "Bit 7 of number P."),
          I("Q7", 18, "Q7", "Bit 7 of number Q."),
          O("PEQ", 19, "P = Q", "Comparison output: its level says whether P equals Q (polarity in the datasheet function table)."),
          VCC(20)],
         "74HC688", "TI", "An 8-bit comparator with a single output that reports whether the two 8-bit words are equal.",
         HC_SPECS("DIP-20"),
         ["Read the P = Q output polarity in the datasheet's function table before you use it: the output is not HIGH-when-equal by name.",
          "Each Q pin is an input in use; the names P and Q are the two words being compared, not a clock.",
          "OE is active LOW and enables the P = Q output."],
         S("TI SN74HC688 datasheet (PDF)", TI + "sn74hc688.pdf", "pin drawing (top view), P = Q output name, supply range"),
         "Compare two bytes", "compare_74hc688", """
// 74HC688: P and Q set to the same value give the P = Q output on pin 19; read it on A0.
// Wiring: OE (1) -> GND, P0..P7 (2, 4, 6, 8, 11, 13, 15, 17) and Q0..Q7 (3, 5, 7, 9, 12, 14, 16, 18) are tied to the same
// levels (a jumper per bit pair). Here P and Q are both 0x0F: P0..P3 and Q0..Q3 -> 5V, P4..P7 and Q4..Q7 -> GND.
//         PEQ (19) -> A0 (read), VCC (20) -> 5V, GND (10) -> GND.
// The sketch prints the raw level; check the datasheet for whether LOW or HIGH means equal.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int level = analogRead(A0) > 512 ? 1 : 0;
  Serial.print("P=Q output: ");
  Serial.println(level);
  delay(500);
}
""", wiring=[W("OE", "GND_1", tie=True), W("P0", "5V", tie=True), W("Q0", "5V", tie=True), W("P1", "5V", tie=True),
             W("Q1", "5V", tie=True), W("P2", "5V", tie=True), W("Q2", "5V", tie=True), W("P3", "5V", tie=True), W("Q3", "5V", tie=True),
             W("P4", "GND_1", tie=True), W("Q4", "GND_1", tie=True), W("P5", "GND_1", tie=True), W("Q5", "GND_1", tie=True),
             W("P6", "GND_1", tie=True), W("Q6", "GND_1", tie=True), W("P7", "GND_1", tie=True), W("Q7", "GND_1", tie=True),
             W("PEQ", "A0"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC154
dip_part("74hc154", "74HC154 4-to-16 line decoder",
         "Selects one of sixteen outputs from a 4-bit address. The selected output goes LOW; all others stay HIGH.",
         [O("Y0", 1, "Y0 (bar)", "Output 0, active LOW when the address is 0 and both enables are LOW."),
          O("Y1", 2, "Y1 (bar)", "Output 1, active LOW for address 1."),
          O("Y2", 3, "Y2 (bar)", "Output 2, active LOW for address 2."),
          O("Y3", 4, "Y3 (bar)", "Output 3, active LOW for address 3."),
          O("Y4", 5, "Y4 (bar)", "Output 4, active LOW for address 4."),
          O("Y5", 6, "Y5 (bar)", "Output 5, active LOW for address 5."),
          O("Y6", 7, "Y6 (bar)", "Output 6, active LOW for address 6."),
          O("Y7", 8, "Y7 (bar)", "Output 7, active LOW for address 7."),
          O("Y8", 9, "Y8 (bar)", "Output 8, active LOW for address 8."),
          O("Y9", 10, "Y9 (bar)", "Output 9, active LOW for address 9."),
          O("Y10", 11, "Y10 (bar)", "Output 10, active LOW for address 10."),
          GND(12),
          O("Y11", 13, "Y11 (bar)", "Output 11, active LOW for address 11."),
          O("Y12", 14, "Y12 (bar)", "Output 12, active LOW for address 12."),
          O("Y13", 15, "Y13 (bar)", "Output 13, active LOW for address 13."),
          O("Y14", 16, "Y14 (bar)", "Output 14, active LOW for address 14."),
          O("Y15", 17, "Y15 (bar)", "Output 15, active LOW for address 15."),
          I("E1", 18, "E1 (bar)", "Enable 1, active LOW. A HIGH on either enable forces all outputs HIGH."),
          I("E2", 19, "E2 (bar)", "Enable 2, active LOW."),
          I("A3", 20, "A3", "Address bit 3 (value 8)."),
          I("A2", 21, "A2", "Address bit 2 (value 4)."),
          I("A1", 22, "A1", "Address bit 1 (value 2)."),
          I("A0", 23, "A0", "Address bit 0 (value 1)."),
          VCC(24)],
         "74HC154", "TI", "A 4-to-16 decoder with active-LOW outputs and two enables.",
         HC_SPECS("DIP-24"),
         ["The outputs are active LOW: the selected output goes LOW and the other fifteen stay HIGH.",
          "A HIGH on either enable forces every output HIGH. Tie both enables LOW to decode.",
          "The package is 24 pins on a 600 mil (15.24 mm) row spacing, not the 300 mil of a 16-pin DIP."],
         S("TI CD74HC154 datasheet (PDF)", TI + "cd74hc154.pdf", "pin drawing (top view), enable statement, supply range"),
         "Decode an address", "decode_74hc154", """
// 74HC154: step the address 0..15 on A0..A3 and show whether output Y0 is the selected (LOW) one.
// Wiring: A0 (23) <- D2, A1 (22) <- D3, A2 (21) <- D4, A3 (20) <- D5, E1 (18) and E2 (19) -> GND,
//         Y0 (1) -> D6 (read), VCC (24) -> 5V, GND (12) -> GND.

const int A_PINS[4] = {2, 3, 4, 5};
const int Y0_PIN = 6;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(A_PINS[i], OUTPUT);
  pinMode(Y0_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int addr = 0; addr < 16; addr++) {
    for (int i = 0; i < 4; i++) digitalWrite(A_PINS[i], (addr >> i) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(": Y0 is ");
    Serial.println(digitalRead(Y0_PIN) ? "HIGH (not selected)" : "LOW (selected)");
    delay(300);
  }
  delay(1000);
}
""", wiring=[W("A0", "D2"), W("A1", "D3"), W("A2", "D4"), W("A3", "D5"), W("E1", "GND_1", tie=True), W("E2", "GND_1", tie=True),
             W("Y0", "D6"), W("VCC", "5V"), W("GND", "GND_2")], wide=True)

# ------------------------------------------------------------------ 74HC597
dip_part("74hc597", "74HC597 8-bit shift register with input storage",
         "An 8-bit shift register that can also load a parallel byte asynchronously. Two clocks: one shifts, one stores.",
         [I("D1", 1, "D1", "Parallel data input 1."),
          I("D2", 2, "D2", "Parallel data input 2."),
          I("D3", 3, "D3", "Parallel data input 3."),
          I("D4", 4, "D4", "Parallel data input 4."),
          I("D5", 5, "D5", "Parallel data input 5."),
          I("D6", 6, "D6", "Parallel data input 6."),
          I("D7", 7, "D7", "Parallel data input 7."),
          GND(8),
          O("Q7", 9, "Q7", "Serial output of the shift register (bit 7)."),
          I("MR", 10, "MR (bar)", "Master reset, active LOW: clears the shift register."),
          I("SHCP", 11, "SHCP (shift clock)", "Shift clock: shifts the serial data on its rising edge."),
          I("STCP", 12, "STCP (storage clock)", "Storage clock: copies the shift register to the output storage."),
          I("PL", 13, "PL (parallel load, bar)", "Asynchronous parallel load, active LOW: loads D0..D7 into the input storage."),
          I("DS", 14, "DS (serial in)", "Serial data input into the shift register."),
          I("D0", 15, "D0", "Parallel data input 0."),
          VCC(16)],
         "74HC597", "TI", "A shift register with an input storage register: load a byte in parallel, or shift serial data in.",
         HC_SPECS("DIP-16"),
         ["PL is active LOW and asynchronous: it loads the parallel data at once. Tie it HIGH when you shift serial data.",
          "MR is active LOW and clears the shift register. Tie it HIGH when not clearing.",
          "SHCP shifts the serial data on its rising edge; STCP copies it to the storage stage; they are separate clocks."],
         S("TI CD74HC597 datasheet (PDF)", TI + "cd74hc597.pdf", "pin drawing (top view), datasheet description, supply range"),
         "Shift a byte in", "shift_74hc597", """
// 74HC597: shift 0xA5 in on DS (serial), then pulse STCP and read Q7 on D2.
// Wiring: DS (14) <- D3, SHCP (11) <- D4, STCP (12) <- D5, Q7 (9) -> D2 (read),
//         MR (10) -> 5V, PL (13) -> 5V, D0..D7 (15, 1..7) -> GND, VCC (16) -> 5V, GND (8) -> GND.

const int Q7 = 2, DS = 3, SHCP = 4, STCP = 5;

void setup() {
  pinMode(Q7, INPUT);
  pinMode(DS, OUTPUT);
  pinMode(SHCP, OUTPUT);
  pinMode(STCP, OUTPUT);
  digitalWrite(SHCP, LOW);
  digitalWrite(STCP, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 7; i >= 0; i--) {
    digitalWrite(DS, (0xA5 >> i) & 1);
    digitalWrite(SHCP, HIGH); delayMicroseconds(10);
    digitalWrite(SHCP, LOW);  delayMicroseconds(10);
  }
  digitalWrite(STCP, HIGH); delayMicroseconds(10);   // store
  digitalWrite(STCP, LOW);
  Serial.print("Q7 after shifting 0xA5 = ");
  Serial.println(digitalRead(Q7));
  delay(1000);
}
""", wiring=[W("DS", "D3"), W("SHCP", "D4"), W("STCP", "D5"), W("Q7", "D2"), W("MR", "5V", tie=True), W("PL", "5V", tie=True),
             W("D0", "GND_1", tie=True), W("D1", "GND_1", tie=True), W("D2", "GND_1", tie=True), W("D3", "GND_1", tie=True),
             W("D4", "GND_1", tie=True), W("D5", "GND_1", tie=True), W("D6", "GND_1", tie=True), W("D7", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])
