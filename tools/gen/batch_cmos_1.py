"""Batch cmos_1 (cd4000b): CD4000B-series CMOS parts. Pin numbers and functions were read from the TI datasheets
(Harris-origin drawings rendered at 2x-6x and read; the CD4077B pinout page and the CD4067B pin table are text in the PDF).
Where a drawing did not show a pin, the part says so (CD4082B/CD4072B pins 6 and 8). Overbars were checked on
close crops of the drawings. Geometry: KiCad DIP footprints (7.62 mm row) via dip_build."""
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


def VDD(n, lo=3.0, hi=18.0, note="Supply, 3 to 18 V."):
    return P("VDD", n, "power", "VDD", f"{note} Put a 100 nF capacitor between this pin and VSS, close to the chip.",
             accepts=[lo, hi])


def VSS(n):
    return P("VSS", n, "gnd", "VSS", "Ground (0 V).")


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


# ------------------------------------------------------------------ CD4068B 8-input NAND/AND
dip_part("cd4068b", "CD4068B 8-input NAND/AND gate",
         "One 8-input gate with two buffered outputs. J (pin 13) is the NAND of the eight inputs A to H. K (pin 1) is the AND of the same eight inputs.",
         [OUT("K", 1, "K", "Output K = A.B.C.D.E.F.G.H (AND of the eight inputs, not inverted)."),
          IN("A", 2, "A", "Input A."),
          IN("B", 3, "B", "Input B."),
          IN("C", 4, "C", "Input C."),
          IN("D", 5, "D", "Input D."),
          NC(6),
          VSS(7),
          NC(8),
          IN("E", 9, "E", "Input E."),
          IN("F", 10, "F", "Input F."),
          IN("G", 11, "G", "Input G."),
          IN("H", 12, "H", "Input H."),
          OUT("J", 13, "J", "Output J = NOT(A.B.C.D.E.F.G.H) (NAND of the eight inputs)."),
          VDD(14)],
         "CD4068B", "TI CD4068B",
         "An 8-input NAND/AND gate in the 4000B family (5 to 15 V ratings, 20 V absolute maximum).",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Inputs", "8 (A to H)"],
          ["Outputs", "J = NAND, K = AND (both buffered)"],
          ["Package", "DIP-14"]],
         ["The two outputs are opposite. J (pin 13) is the NAND and K (pin 1) is the AND of the same eight inputs. Read the one you wired.",
          "All eight inputs must be HIGH for the AND output to be HIGH. One LOW input is enough to make J HIGH.",
          "Pins 6 and 8 are no-connect. Pin 7 is VSS (ground) and pin 14 is VDD.",
          "Unused inputs must go to VDD or VSS, never be left open."],
         src("TI CD4068B datasheet (PDF, SCHS053C)", "cd4068b.pdf",
             "terminal assignment (14-lead drawing, page 1), functional diagram, output definitions (overbar on J)"),
         "Test the 8-input gate", "nand8_cd4068b", """
// CD4068B 8-input NAND/AND. Inputs A to H on D2 to D9.
// J (pin 13) = NOT(A.B.C.D.E.F.G.H) is read on D10. K (pin 1) = A.B.C.D.E.F.G.H is read on D11.
// Test 1: all inputs HIGH -> J LOW, K HIGH.
// Test 2: only input D LOW -> J HIGH, K LOW.

const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};  // A, B, C, D, E, F, G, H
const int J_PIN = 10;
const int K_PIN = 11;

void setAll(int level) {
  for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J (NAND) = ");
  Serial.print(digitalRead(J_PIN));
  Serial.print("  K (AND) = ");
  Serial.println(digitalRead(K_PIN));
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(HIGH);
  delay(5);
  report("all inputs HIGH   ");
  digitalWrite(IN_PIN[3], LOW);  // input D
  delay(5);
  report("only D is LOW     ");
  setAll(HIGH);
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"), W("E", "D6"), W("F", "D7"),
             W("G", "D8"), W("H", "D9"), W("J", "D10"), W("K", "D11"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4078B 8-input NOR/OR
dip_part("cd4078b", "CD4078B 8-input NOR/OR gate",
         "One 8-input gate with two buffered outputs. J (pin 13) is the NOR of the eight inputs A to H. K (pin 1) is the OR of the same eight inputs.",
         [OUT("K", 1, "K", "Output K = A+B+C+D+E+F+G+H (OR of the eight inputs, not inverted)."),
          IN("A", 2, "A", "Input A."),
          IN("B", 3, "B", "Input B."),
          IN("C", 4, "C", "Input C."),
          IN("D", 5, "D", "Input D."),
          NC(6),
          VSS(7),
          NC(8),
          IN("E", 9, "E", "Input E."),
          IN("F", 10, "F", "Input F."),
          IN("G", 11, "G", "Input G."),
          IN("H", 12, "H", "Input H."),
          OUT("J", 13, "J", "Output J = NOT(A+B+C+D+E+F+G+H) (NOR of the eight inputs)."),
          VDD(14)],
         "CD4078B", "TI CD4078B",
         "An 8-input NOR/OR gate in the 4000B family. Any single HIGH input makes K HIGH and J LOW.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Inputs", "8 (A to H)"],
          ["Outputs", "J = NOR, K = OR (both buffered)"],
          ["Package", "DIP-14"]],
         ["J (pin 13) is the NOR and K (pin 1) is the OR of the same inputs. They are opposite, so check which pin you read.",
          "One HIGH input is enough to make K HIGH. All eight must be LOW for J to be HIGH.",
          "Pins 6 and 8 are no-connect. Pin 7 is VSS and pin 14 is VDD.",
          "Unused inputs must be tied to VDD or VSS, not left open."],
         src("TI CD4078B datasheet (PDF, SCHS059C)", "cd4078b.pdf",
             "functional diagram (overbar on J, no overbar on K), supply pins, recommended supply range"),
         "Test the 8-input NOR", "nor8_cd4078b", """
// CD4078B 8-input NOR/OR. Inputs A to H on D2 to D9.
// K (pin 1) = A+B+C+D+E+F+G+H is read on D11. J (pin 13) = NOT(A+B+...+H) is read on D10.
// Test 1: all inputs LOW -> J HIGH, K LOW.
// Test 2: only input E HIGH -> J LOW, K HIGH.

const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};  // A, B, C, D, E, F, G, H
const int J_PIN = 10;
const int K_PIN = 11;

void setAll(int level) {
  for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J (NOR) = ");
  Serial.print(digitalRead(J_PIN));
  Serial.print("  K (OR) = ");
  Serial.println(digitalRead(K_PIN));
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(LOW);
  delay(5);
  report("all inputs LOW  ");
  digitalWrite(IN_PIN[4], HIGH);  // input E
  delay(5);
  report("only E is HIGH  ");
  setAll(LOW);
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"), W("E", "D6"), W("F", "D7"),
             W("G", "D8"), W("H", "D9"), W("J", "D10"), W("K", "D11"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4082B dual 4-input AND
dip_part("cd4082b", "CD4082B dual 4-input AND gate",
         "Two 4-input AND gates in one 14-pin package. J (pin 1) = A.B.C.D and K (pin 13) = E.F.G.H. The pin order is not the usual one: outputs are on pins 1 and 13.",
         [OUT("J", 1, "J", "Output J = A.B.C.D (AND of inputs A, B, C and D)."),
          IN("D", 2, "D", "Gate 1 input D."),
          IN("C", 3, "C", "Gate 1 input C."),
          IN("B", 4, "B", "Gate 1 input B."),
          IN("A", 5, "A", "Gate 1 input A."),
          NC(6),
          VSS(7),
          NC(8),
          IN("E", 9, "E", "Gate 2 input E."),
          IN("F", 10, "F", "Gate 2 input F."),
          IN("G", 11, "G", "Gate 2 input G."),
          IN("H", 12, "H", "Gate 2 input H."),
          OUT("K", 13, "K", "Output K = E.F.G.H (AND of inputs E, F, G and H)."),
          VDD(14)],
         "CD4082B", "TI CD4073B, CD4081B, CD4082B",
         "Two 4-input AND gates. The same datasheet also covers the CD4073B (triple 3-input AND) and CD4081B (quad 2-input AND), which are different parts.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Gates", "2 x 4-input AND"],
          ["Outputs", "buffered, not inverted"],
          ["Package", "DIP-14"]],
         ["Gate 1 is J (pin 1) and gate 2 is K (pin 13). The outputs are not on pins 3 and 4 as in most 14-pin gate chips.",
          "Pins 6 and 8 are not used by either gate in the datasheet drawing. Leave them open.",
          "An AND output is HIGH only when all four inputs of that gate are HIGH. Unused inputs must go to VDD (not to ground) to act as HIGH.",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4073B/CD4081B/CD4082B datasheet (PDF, SCHS057C)", "cd4082b.pdf",
             "functional diagram (inputs on pins 2 to 5 and 9 to 12, outputs on pins 1 and 13), supply pins"),
         "Test two 4-input ANDs", "and4_cd4082b", """
// CD4082B dual 4-input AND. Gate 1 chip pins 2, 3, 4, 5 are inputs D, C, B, A (wired to D2, D3, D4, D5).
// Gate 2: inputs E, F, G, H on D6 to D9, output K (pin 13) on A1. Output J (pin 1) on A0.
// Test: all HIGH -> both outputs HIGH. Then input A (D5) LOW -> J LOW, K still HIGH.

const int G1_IN[4] = {2, 3, 4, 5};  // chip pins 2, 3, 4, 5 = D, C, B, A
const int G2_IN[4] = {6, 7, 8, 9};  // E, F, G, H
const int J_PIN = A0;
const int K_PIN = A1;

void setGroup(const int pins[], int level) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J = ");
  Serial.print(digitalRead(J_PIN));
  Serial.print("  K = ");
  Serial.println(digitalRead(K_PIN));
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(G1_IN[i], OUTPUT);
    pinMode(G2_IN[i], OUTPUT);
  }
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setGroup(G1_IN, HIGH);
  setGroup(G2_IN, HIGH);
  delay(5);
  report("all HIGH          ");
  digitalWrite(G1_IN[3], LOW);  // input A (chip pin 5, board D5)
  delay(5);
  report("A LOW             ");
  setGroup(G1_IN, HIGH);
  delay(2000);
}
""", wiring=[W("A", "D5"), W("B", "D4"), W("C", "D3"), W("D", "D2"), W("E", "D6"), W("F", "D7"),
             W("G", "D8"), W("H", "D9"), W("J", "A0"), W("K", "A1"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4072B dual 4-input OR
dip_part("cd4072b", "CD4072B dual 4-input OR gate",
         "Two 4-input OR gates in one 14-pin package. J (pin 1) = A+B+C+D and K (pin 13) = E+F+G+H.",
         [OUT("J", 1, "J", "Output J = A+B+C+D (OR of inputs A, B, C and D)."),
          IN("A", 2, "A", "Gate 1 input A."),
          IN("B", 3, "B", "Gate 1 input B."),
          IN("C", 4, "C", "Gate 1 input C."),
          IN("D", 5, "D", "Gate 1 input D."),
          NC(6),
          VSS(7),
          NC(8),
          IN("E", 9, "E", "Gate 2 input E."),
          IN("F", 10, "F", "Gate 2 input F."),
          IN("G", 11, "G", "Gate 2 input G."),
          IN("H", 12, "H", "Gate 2 input H."),
          OUT("K", 13, "K", "Output K = E+F+G+H (OR of inputs E, F, G and H)."),
          VDD(14)],
         "CD4072B", "TI CD4071B, CD4072B, CD4075B",
         "Two 4-input OR gates. The same datasheet also covers the CD4071B (quad 2-input OR) and CD4075B (triple 3-input OR), which are different parts.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Gates", "2 x 4-input OR"],
          ["Outputs", "buffered, not inverted"],
          ["Package", "DIP-14"]],
         ["Outputs are on pins 1 and 13, not the usual 3 and 4 of a 14-pin gate chip.",
          "One HIGH input on a gate is enough to make that gate's output HIGH. Unused inputs must go to VSS (ground), since ground acts as LOW for an OR.",
          "Pins 6 and 8 are not used by either gate in the datasheet drawing. Leave them open.",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4071B/CD4072B/CD4075B datasheet (PDF, SCHS056D)", "cd4072b.pdf",
             "functional diagram (inputs on pins 2 to 5 and 9 to 12, outputs on pins 1 and 13), supply pins"),
         "Test two 4-input ORs", "or4_cd4072b", """
// CD4072B dual 4-input OR. Gate 1: inputs A, B, C, D on D2 to D5, output J (pin 1) on A0.
// Gate 2: inputs E, F, G, H on D6 to D9, output K (pin 13) on A1.
// Test: all LOW -> both outputs LOW. Then input B HIGH -> J HIGH, K still LOW.

const int G1_IN[4] = {2, 3, 4, 5};  // A, B, C, D
const int G2_IN[4] = {6, 7, 8, 9};  // E, F, G, H
const int J_PIN = A0;
const int K_PIN = A1;

void setGroup(const int pins[], int level) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J = ");
  Serial.print(digitalRead(J_PIN));
  Serial.print("  K = ");
  Serial.println(digitalRead(K_PIN));
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(G1_IN[i], OUTPUT);
    pinMode(G2_IN[i], OUTPUT);
  }
  pinMode(J_PIN, INPUT);
  pinMode(K_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setGroup(G1_IN, LOW);
  setGroup(G2_IN, LOW);
  delay(5);
  report("all LOW           ");
  digitalWrite(G1_IN[1], HIGH);  // input B
  delay(5);
  report("B HIGH            ");
  setGroup(G1_IN, LOW);
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"), W("E", "D6"), W("F", "D7"),
             W("G", "D8"), W("H", "D9"), W("J", "A0"), W("K", "A1"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4075B triple 3-input OR
dip_part("cd4075b", "CD4075B triple 3-input OR gate",
         "Three 3-input OR gates: J = A+B+C (pin 9), K = D+E+F (pin 6), L = G+H+I (pin 10). The inputs are lettered A to I, and their pin numbers are not in order.",
         [IN("C", 1, "C", "Gate J input C."),
          IN("B", 2, "B", "Gate J input B."),
          IN("F", 3, "F", "Gate K input F."),
          IN("E", 4, "E", "Gate K input E."),
          IN("D", 5, "D", "Gate K input D."),
          OUT("K", 6, "K", "Output K = D+E+F (OR of inputs D, E and F)."),
          VSS(7),
          IN("A", 8, "A", "Gate J input A."),
          OUT("J", 9, "J", "Output J = A+B+C (OR of inputs A, B and C)."),
          OUT("L", 10, "L", "Output L = G+H+I (OR of inputs G, H and I)."),
          IN("I", 11, "I", "Gate L input I."),
          IN("H", 12, "H", "Gate L input H."),
          IN("G", 13, "G", "Gate L input G."),
          VDD(14)],
         "CD4075B", "TI CD4071B, CD4072B, CD4075B",
         "Three 3-input OR gates. The same datasheet also covers the CD4071B and CD4072B, which are different parts.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Gates", "3 x 3-input OR"],
          ["Outputs", "buffered, not inverted"],
          ["Package", "DIP-14"]],
         ["The input letters do not follow the pin order: gate J uses pins 1, 2 and 8; gate K uses pins 3, 4 and 5; gate L uses pins 11, 12 and 13. Check each gate's letters on the drawing.",
          "Any HIGH input makes its gate's output HIGH. Unused inputs must go to VSS (ground).",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4071B/CD4072B/CD4075B datasheet (PDF, SCHS056D)", "cd4075b.pdf",
             "functional diagram of the CD4075B (letters and pins for the three gates), supply pins"),
         "Test three 3-input ORs", "or3_cd4075b", """
// CD4075B triple 3-input OR.
// Gate J = A+B+C: inputs A (D2), B (D3), C (D4); output J on A0.
// Gate K = D+E+F: inputs D (D5), E (D6), F (D7); output K on A1.
// Gate L = G+H+I: inputs G (D8), H (D9), I (D10); output L on A2.
// Test: all LOW -> all outputs LOW. Then E HIGH -> only K HIGH. Then I HIGH -> L HIGH too.

const int IN_PIN[9] = {2, 3, 4, 5, 6, 7, 8, 9, 10};  // A, B, C, D, E, F, G, H, I
const int OUT_PIN[3] = {A0, A1, A2};                  // J, K, L

void setAll(int level) {
  for (int i = 0; i < 9; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J=");
  Serial.print(digitalRead(OUT_PIN[0]));
  Serial.print(" K=");
  Serial.print(digitalRead(OUT_PIN[1]));
  Serial.print(" L=");
  Serial.println(digitalRead(OUT_PIN[2]));
}

void setup() {
  for (int i = 0; i < 9; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(LOW);
  delay(5);
  report("all inputs LOW   ");
  digitalWrite(IN_PIN[4], HIGH);  // E
  delay(5);
  report("E HIGH           ");
  digitalWrite(IN_PIN[8], HIGH);  // I
  delay(5);
  report("E and I HIGH     ");
  setAll(LOW);
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"), W("E", "D6"), W("F", "D7"),
             W("G", "D8"), W("H", "D9"), W("I", "D10"), W("J", "A0"), W("K", "A1"), W("L", "A2"),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4023B triple 3-input NAND
dip_part("cd4023b", "CD4023B triple 3-input NAND gate",
         "Three 3-input NAND gates: J = NOT(A.B.C) (pin 9), K = NOT(D.E.F) (pin 6), L = NOT(G.H.I) (pin 10). Inputs are lettered A to I.",
         [IN("A", 1, "A", "Gate J input A."),
          IN("B", 2, "B", "Gate J input B."),
          IN("D", 3, "D", "Gate K input D."),
          IN("E", 4, "E", "Gate K input E."),
          IN("F", 5, "F", "Gate K input F."),
          OUT("K", 6, "K", "Output K = NOT(D.E.F)."),
          VSS(7),
          IN("C", 8, "C", "Gate J input C."),
          OUT("J", 9, "J", "Output J = NOT(A.B.C)."),
          OUT("L", 10, "L", "Output L = NOT(G.H.I)."),
          IN("I", 11, "I", "Gate L input I."),
          IN("H", 12, "H", "Gate L input H."),
          IN("G", 13, "G", "Gate L input G."),
          VDD(14)],
         "CD4023B", "TI CD4011B, CD4012B, CD4023B",
         "Three 3-input NAND gates. The same datasheet also covers the CD4011B (quad 2-input NAND) and CD4012B (dual 4-input NAND), which are different parts.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Gates", "3 x 3-input NAND"],
          ["Outputs", "buffered, active-low (NAND)"],
          ["Package", "DIP-14"]],
         ["The pin numbers are not in gate order: gate J uses pins 1, 2 and 8; gate K uses pins 3, 4 and 5; gate L uses pins 11, 12 and 13.",
          "An unused NAND input must go to VDD (HIGH). A LOW input forces that gate's output HIGH.",
          "The output is LOW only when all three inputs of its gate are HIGH.",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4011B/CD4012B/CD4023B datasheet (PDF, SCHS021D)", "cd4023b.pdf",
             "terminal assignments (14-lead drawing, page 1, read at 5x), functional diagram with overbars on J, K and L"),
         "Test three 3-input NANDs", "nand3_cd4023b", """
// CD4023B triple 3-input NAND.
// J = NOT(A.B.C): inputs A (D2), B (D3), C (D4); output J (pin 9) on A0.
// K = NOT(D.E.F): inputs D (D5), E (D6), F (D7); output K (pin 6) on A1.
// L = NOT(G.H.I): inputs G (D8), H (D9), I (D10); output L (pin 10) on A2.
// Test: all inputs HIGH -> all outputs LOW. Then A LOW -> J HIGH, the others stay LOW.

const int IN_PIN[9] = {2, 3, 4, 5, 6, 7, 8, 9, 10};  // A, B, C, D, E, F, G, H, I
const int OUT_PIN[3] = {A0, A1, A2};                  // J, K, L

void setAll(int level) {
  for (int i = 0; i < 9; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J=");
  Serial.print(digitalRead(OUT_PIN[0]));
  Serial.print(" K=");
  Serial.print(digitalRead(OUT_PIN[1]));
  Serial.print(" L=");
  Serial.println(digitalRead(OUT_PIN[2]));
}

void setup() {
  for (int i = 0; i < 9; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(HIGH);
  delay(5);
  report("all inputs HIGH  ");
  digitalWrite(IN_PIN[0], LOW);  // A
  delay(5);
  report("A LOW            ");
  setAll(HIGH);
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"), W("E", "D6"), W("F", "D7"),
             W("G", "D8"), W("H", "D9"), W("I", "D10"), W("J", "A0"), W("K", "A1"), W("L", "A2"),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4025B triple 3-input NOR
dip_part("cd4025b", "CD4025B triple 3-input NOR gate",
         "Three 3-input NOR gates: J = NOT(A+B+C) (pin 9), K = NOT(D+E+F) (pin 6), L = NOT(G+H+I) (pin 10). Inputs are lettered A to I.",
         [IN("A", 1, "A", "Gate J input A."),
          IN("B", 2, "B", "Gate J input B."),
          IN("D", 3, "D", "Gate K input D."),
          IN("E", 4, "E", "Gate K input E."),
          IN("F", 5, "F", "Gate K input F."),
          OUT("K", 6, "K", "Output K = NOT(D+E+F)."),
          VSS(7),
          IN("C", 8, "C", "Gate J input C."),
          OUT("J", 9, "J", "Output J = NOT(A+B+C)."),
          OUT("L", 10, "L", "Output L = NOT(G+H+I)."),
          IN("I", 11, "I", "Gate L input I."),
          IN("H", 12, "H", "Gate L input H."),
          IN("G", 13, "G", "Gate L input G."),
          VDD(14)],
         "CD4025B", "TI CD4001B, CD4002B, CD4025B",
         "Three 3-input NOR gates. The same datasheet also covers the CD4001B (quad 2-input NOR) and CD4002B (dual 4-input NOR), which are different parts.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Gates", "3 x 3-input NOR"],
          ["Outputs", "buffered, active-low (NOR)"],
          ["Package", "DIP-14"]],
         ["The pin numbers are not in gate order: gate J uses pins 1, 2 and 8; gate K uses pins 3, 4 and 5; gate L uses pins 11, 12 and 13.",
          "An unused NOR input must go to VSS (LOW). A HIGH input forces that gate's output LOW.",
          "The output is HIGH only when all three inputs of its gate are LOW.",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4001B/CD4002B/CD4025B datasheet (PDF, SCHS015C)", "cd4025b.pdf",
             "terminal functional diagram of the CD4025B (read at 5x: inputs, overbars on J, K and L), supply pins"),
         "Test three 3-input NORs", "nor3_cd4025b", """
// CD4025B triple 3-input NOR.
// J = NOT(A+B+C): inputs A (D2), B (D3), C (D4); output J (pin 9) on A0.
// K = NOT(D+E+F): inputs D (D5), E (D6), F (D7); output K (pin 6) on A1.
// L = NOT(G+H+I): inputs G (D8), H (D9), I (D10); output L (pin 10) on A2.
// Test: all inputs LOW -> all outputs HIGH. Then A HIGH -> J LOW, the others stay HIGH.

const int IN_PIN[9] = {2, 3, 4, 5, 6, 7, 8, 9, 10};  // A, B, C, D, E, F, G, H, I
const int OUT_PIN[3] = {A0, A1, A2};                  // J, K, L

void setAll(int level) {
  for (int i = 0; i < 9; i++) digitalWrite(IN_PIN[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  J=");
  Serial.print(digitalRead(OUT_PIN[0]));
  Serial.print(" K=");
  Serial.print(digitalRead(OUT_PIN[1]));
  Serial.print(" L=");
  Serial.println(digitalRead(OUT_PIN[2]));
}

void setup() {
  for (int i = 0; i < 9; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(LOW);
  delay(5);
  report("all inputs LOW   ");
  digitalWrite(IN_PIN[0], HIGH);  // A
  delay(5);
  report("A HIGH           ");
  setAll(LOW);
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"), W("E", "D6"), W("F", "D7"),
             W("G", "D8"), W("H", "D9"), W("I", "D10"), W("J", "A0"), W("K", "A1"), W("L", "A2"),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4077B quad XNOR
dip_part("cd4077b", "CD4077B quad exclusive-NOR gate",
         "Four 2-input XNOR gates. Each output is HIGH when its two inputs are the same. The XOR version is the CD4070B (cd4070b in this library).",
         [IN("A", 1, "A", "Gate J input A."),
          IN("B", 2, "B", "Gate J input B."),
          OUT("J", 3, "J", "Output J = NOT(A XOR B) (XNOR)."),
          OUT("K", 4, "K", "Output K = NOT(C XOR D) (XNOR)."),
          IN("C", 5, "C", "Gate K input C."),
          IN("D", 6, "D", "Gate K input D."),
          VSS(7),
          IN("E", 8, "E", "Gate L input E."),
          IN("F", 9, "F", "Gate L input F."),
          OUT("L", 10, "L", "Output L = NOT(E XOR F) (XNOR)."),
          OUT("M", 11, "M", "Output M = NOT(G XOR H) (XNOR)."),
          IN("G", 12, "G", "Gate M input G."),
          IN("H", 13, "H", "Gate M input H."),
          VDD(14, 3.0, 18.0, "Supply, 3 to 18 V (recommended range; parametric ratings are at 5, 10 and 15 V).")],
         "CD4077B", "TI CD4070B, CD4077B",
         "Four 2-input XNOR gates. Output is HIGH when the two inputs match, LOW when they differ. Good for comparing two bits.",
         [["Supply", "3 V to 18 V recommended; 5 V, 10 V and 15 V parametric ratings (datasheet)"],
          ["Gates", "4 x 2-input XNOR"],
          ["Outputs", "buffered, active-high when inputs match"],
          ["Package", "DIP-14"]],
         ["These are XNOR gates, not XOR: the output is HIGH when the inputs are equal. The XOR part is the CD4070B.",
          "The pins are in pairs 1,2 -> 3; 5,6 -> 4; 8,9 -> 10; 12,13 -> 11. Outputs are on pins 3, 4, 10 and 11.",
          "Two HIGH or two LOW inputs give HIGH out. An unused input must be tied to VDD or VSS, not left open.",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4070B/CD4077B datasheet (PDF, SCHS055E)", "cd4077b.pdf",
             "Pinouts page (text layer, page 2): pins, functions and overbars on J, K, L and M; supply pins"),
         "Compare pairs of bits", "xnor_cd4077b", """
// CD4077B quad XNOR. Gate J = NOT(A XOR B): inputs A (D2), B (D3), output J (pin 3) on A0.
// Gate K = NOT(C XOR D): inputs C (D4), D (D5), output K (pin 4) on A1.
// Test: A=0, B=0 -> J HIGH. A=1, B=0 -> J LOW. A=1, B=1 -> J HIGH.

const int A_PIN = 2;
const int B_PIN = 3;
const int J_PIN = A0;

void report(int a, int b) {
  Serial.print("A=");
  Serial.print(a);
  Serial.print(" B=");
  Serial.print(b);
  Serial.print("  J (XNOR) = ");
  Serial.println(digitalRead(J_PIN));
}

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(J_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int table[3][2] = {{0, 0}, {1, 0}, {1, 1}};
  for (int t = 0; t < 3; t++) {
    digitalWrite(A_PIN, table[t][0]);
    digitalWrite(B_PIN, table[t][1]);
    delay(5);
    report(table[t][0], table[t][1]);
  }
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("J", "A0"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4063B 4-bit magnitude comparator
dip_part("cd4063b", "CD4063B 4-bit magnitude comparator",
         "Compares two 4-bit words, A3..A0 and B3..B0, and shows A>B, A=B or A<B. Cascade inputs let several chips compare longer words.",
         [IN("B3", 1, "B3", "Word B, bit 3 (most significant)."),
          IN("LTIN", 2, "(A<B) IN", "Cascade input from the lower-order chip: A less than B."),
          IN("EQIN", 3, "(A=B) IN", "Cascade input: A equal to B."),
          IN("GTIN", 4, "(A>B) IN", "Cascade input: A greater than B."),
          OUT("GTOUT", 5, "(A>B) OUT", "Output HIGH when A is greater than B."),
          OUT("EQOUT", 6, "(A=B) OUT", "Output HIGH when A equals B."),
          OUT("LTOUT", 7, "(A<B) OUT", "Output HIGH when A is less than B."),
          VSS(8),
          IN("B0", 9, "B0", "Word B, bit 0 (least significant)."),
          IN("A0", 10, "A0", "Word A, bit 0 (least significant)."),
          IN("B1", 11, "B1", "Word B, bit 1."),
          IN("A1", 12, "A1", "Word A, bit 1."),
          IN("A2", 13, "A2", "Word A, bit 2."),
          IN("B2", 14, "B2", "Word B, bit 2."),
          IN("A3", 15, "A3", "Word A, bit 3 (most significant)."),
          VDD(16)],
         "CD4063B", "TI CD4063B",
         "A 4-bit magnitude comparator. The datasheet says it is pin-compatible with the 7485 TTL comparator. It can be cascaded for 8, 12, 16 bits or more.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Inputs", "8 data (A0 to A3, B0 to B3) and 3 cascade"],
          ["Outputs", "3: A>B, A=B, A<B (buffered)"],
          ["Package", "DIP-16"]],
         ["For a single chip, tie the cascade inputs as the datasheet says: (A<B) IN low, (A=B) IN high, (A>B) IN low. Leaving them open gives wrong results.",
          "Word bits are not in order around the chip. A0 is pin 10, A3 is pin 15, B0 is pin 9, B3 is pin 1.",
          "For longer words, feed the outputs of the lower-order chip into the cascade inputs of the higher-order chip.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4063B datasheet (PDF, SCHS050C)", "cd4063b.pdf",
             "TERMINAL ASSIGNMENT drawing (16-lead, top view, read at 6x), single-chip cascade connections from the text"),
         "Compare two 4-bit numbers", "cmp4_cd4063b", """
// CD4063B 4-bit comparator, single chip.
// Word A bits A0..A3 on D2..D5. Word B bits B0..B3 on D6..D9.
// Outputs: A>B on D10, A=B on D11, A<B on D12.
// Cascade inputs: (A<B) IN low, (A=B) IN high, (A>B) IN low (from the datasheet, single chip).

const int A_PIN[4] = {2, 3, 4, 5};   // A0..A3
const int B_PIN[4] = {6, 7, 8, 9};   // B0..B3
const int GT_PIN = 10;
const int EQ_PIN = 11;
const int LT_PIN = 12;

void setWord(const int pins[], int value) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], (value >> i) & 1);
}

void compare(int a, int b) {
  setWord(A_PIN, a);
  setWord(B_PIN, b);
  delay(5);
  Serial.print("A=");
  Serial.print(a);
  Serial.print(" B=");
  Serial.print(b);
  Serial.print("  A>B=");
  Serial.print(digitalRead(GT_PIN));
  Serial.print(" A=B=");
  Serial.print(digitalRead(EQ_PIN));
  Serial.print(" A<B=");
  Serial.println(digitalRead(LT_PIN));
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(B_PIN[i], OUTPUT);
  }
  pinMode(GT_PIN, INPUT);
  pinMode(EQ_PIN, INPUT);
  pinMode(LT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  compare(5, 3);
  compare(2, 9);
  compare(7, 7);
  delay(2000);
}
""", wiring=[W("A0", "D2"), W("A1", "D3"), W("A2", "D4"), W("A3", "D5"), W("B0", "D6"), W("B1", "D7"),
             W("B2", "D8"), W("B3", "D9"), W("GTOUT", "D10"), W("EQOUT", "D11"), W("LTOUT", "D12"),
             W("LTIN", "GND_1", tie=True), W("EQIN", "5V", tie=True), W("GTIN", "GND_1", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4585B 4-bit magnitude comparator
dip_part("cd4585b", "CD4585B 4-bit magnitude comparator",
         "A 4-bit magnitude comparator with cascade inputs. It does the same job as the CD4063B but its pins are in a different order.",
         [IN("B2", 1, "B2", "Word B, bit 2."),
          IN("A2", 2, "A2", "Word A, bit 2."),
          OUT("EQOUT", 3, "A=B OUT", "Output HIGH when A equals B."),
          IN("GTIN", 4, "A>B IN", "Cascade input: A greater than B (from the lower-order chip)."),
          IN("LTIN", 5, "A<B IN", "Cascade input: A less than B."),
          IN("EQIN", 6, "A=B IN", "Cascade input: A equal to B."),
          IN("A1", 7, "A1", "Word A, bit 1."),
          VSS(8),
          IN("B1", 9, "B1", "Word B, bit 1."),
          IN("A0", 10, "A0", "Word A, bit 0 (least significant)."),
          IN("B0", 11, "B0", "Word B, bit 0 (least significant)."),
          OUT("LTOUT", 12, "A<B OUT", "Output HIGH when A is less than B."),
          OUT("GTOUT", 13, "A>B OUT", "Output HIGH when A is greater than B."),
          IN("B3", 14, "B3", "Word B, bit 3 (most significant)."),
          IN("A3", 15, "A3", "Word A, bit 3 (most significant)."),
          VDD(16)],
         "CD4585B", "TI CD4585B",
         "A 4-bit magnitude comparator with cascade inputs. Same function as the CD4063B, different pin order. Can be cascaded for longer words.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Inputs", "8 data (A0 to A3, B0 to B3) and 3 cascade"],
          ["Outputs", "3: A>B, A=B, A<B"],
          ["Package", "DIP-16"]],
         ["Its pin order is not the CD4063B's. Do not swap the two parts in a design without rewiring: A0 is pin 10 here, pin 7 is A1, pin 2 is A2 and pin 15 is A3.",
          "For one chip, tie the cascade inputs as the datasheet says: A<B IN low (pin 5), A=B IN high (pin 6), A>B IN low (pin 4).",
          "A>B is pin 13, A=B is pin 3 and A<B is pin 12. Read the one you need.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4585B datasheet (PDF, SCHS091B)", "cd4585b.pdf",
             "FUNCTIONAL DIAGRAM pin labels (read at 6x: word A, word B, cascade inputs, outputs), single-chip cascade rule from the text"),
         "Compare two 4-bit numbers", "cmp4_cd4585b", """
// CD4585B 4-bit comparator, single chip.
// Word A bits A0..A3 on D2, D3, D4, D5. Word B bits B0..B3 on D6, D7, D8, D9.
// Outputs: A>B on D10, A=B on D11, A<B on D12.
// Cascade inputs: A>B IN low (pin 4), A<B IN low (pin 5), A=B IN high (pin 6).

const int A_PIN[4] = {2, 3, 4, 5};   // A0, A1, A2, A3 (pins 10, 7, 2, 15 on the chip)
const int B_PIN[4] = {6, 7, 8, 9};   // B0, B1, B2, B3 (pins 11, 9, 1, 14 on the chip)
const int GT_PIN = 10;
const int EQ_PIN = 11;
const int LT_PIN = 12;

void setWord(const int pins[], int value) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], (value >> i) & 1);
}

void compare(int a, int b) {
  setWord(A_PIN, a);
  setWord(B_PIN, b);
  delay(5);
  Serial.print("A=");
  Serial.print(a);
  Serial.print(" B=");
  Serial.print(b);
  Serial.print("  A>B=");
  Serial.print(digitalRead(GT_PIN));
  Serial.print(" A=B=");
  Serial.print(digitalRead(EQ_PIN));
  Serial.print(" A<B=");
  Serial.println(digitalRead(LT_PIN));
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(B_PIN[i], OUTPUT);
  }
  pinMode(GT_PIN, INPUT);
  pinMode(EQ_PIN, INPUT);
  pinMode(LT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  compare(4, 12);
  compare(9, 6);
  compare(11, 11);
  delay(2000);
}
""", wiring=[W("A0", "D2"), W("A1", "D3"), W("A2", "D4"), W("A3", "D5"), W("B0", "D6"), W("B1", "D7"),
             W("B2", "D8"), W("B3", "D9"), W("GTOUT", "D10"), W("EQOUT", "D11"), W("LTOUT", "D12"),
             W("GTIN", "GND_1", tie=True), W("LTIN", "GND_1", tie=True), W("EQIN", "5V", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD40174B hex D flip-flop
dip_part("cd40174b", "CD40174B hex D-type flip-flop",
         "Six D flip-flops sharing one clock and one active-low clear. On each rising clock edge, every Q takes its D input. CLEAR LOW resets all six Q outputs to 0.",
         [IN("CLEAR", 1, "CLEAR", "Clear, active LOW. LOW sets all six Q outputs to 0, whatever the clock does."),
          OUT("Q1", 2, "Q1", "Output of flip-flop 1."),
          IN("D1", 3, "D1", "Data input of flip-flop 1."),
          IN("D2", 4, "D2", "Data input of flip-flop 2."),
          OUT("Q2", 5, "Q2", "Output of flip-flop 2."),
          IN("D3", 6, "D3", "Data input of flip-flop 3."),
          OUT("Q3", 7, "Q3", "Output of flip-flop 3."),
          VSS(8),
          IN("CLK", 9, "CLOCK", "Clock. Data is copied to Q on the positive-going (rising) edge."),
          OUT("Q4", 10, "Q4", "Output of flip-flop 4."),
          IN("D4", 11, "D4", "Data input of flip-flop 4."),
          OUT("Q5", 12, "Q5", "Output of flip-flop 5."),
          IN("D5", 13, "D5", "Data input of flip-flop 5."),
          IN("D6", 14, "D6", "Data input of flip-flop 6."),
          OUT("Q6", 15, "Q6", "Output of flip-flop 6."),
          VDD(16, 3.0, 18.0, "Supply, 3 to 18 V (recommended range; parametric ratings are at 5, 10 and 15 V).")],
         "CD40174B", "TI CD40174B",
         "Six D-type flip-flops with a common clock and clear. Only true Q outputs (no Q-bar). Used as a 6-bit storage register.",
         [["Supply", "3 V to 18 V recommended; 5 V, 10 V and 15 V parametric ratings; absolute maximum 20 V"],
          ["Flip-flops", "6 x D-type, common CLOCK and CLEAR"],
          ["Outputs", "Q only, buffered"],
          ["Package", "DIP-16"]],
         ["The data pins and outputs are not in order: D1 is pin 3 and Q1 is pin 2; D2 is pin 4 and Q2 is pin 5; D4 is pin 11 and Q4 is pin 10.",
          "CLEAR is active LOW. Keep it HIGH for normal operation, or the outputs stay at 0.",
          "Data goes in on the rising clock edge only. Changing D between edges has no effect on Q.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD40174B datasheet (PDF, SCHS104C)", "cd40174b.pdf",
             "FUNCTIONAL DIAGRAM pin numbers (D1 to D6, Q1 to Q6, CLOCK, CLEAR), truth table for one of six flip-flops, logic diagram pin list"),
         "Store and read 6 bits", "dff6_cd40174b", """
// CD40174B hex D flip-flop. Data D1..D6 on D2..D7, CLEAR on D8 (keep HIGH to run), CLOCK on D9.
// Outputs Q1..Q6 on A0..A5. Each clock pulse copies D into Q.
// Test: clear, then load the pattern 101101 (D1 = 1 ... D6 = 1).

const int D_PIN[6] = {2, 3, 4, 5, 6, 7};   // D1..D6
const int Q_PIN[6] = {A0, A1, A2, A3, A4, A5};
const int CLEAR_PIN = 8;
const int CLK_PIN = 9;

void clockPulse() {
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);  // rising edge loads D into Q
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  for (int i = 0; i < 6; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 6; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CLEAR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  // Clear: CLEAR LOW forces every Q to 0.
  digitalWrite(CLEAR_PIN, LOW);
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);

  int pattern[6] = {1, 0, 1, 1, 0, 1};
  for (int i = 0; i < 6; i++) digitalWrite(D_PIN[i], pattern[i]);
  clockPulse();

  Serial.print("Q1..Q6 = ");
  for (int i = 0; i < 6; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println("   (expect 101101)");
  delay(2000);
}
""", wiring=[W("D1", "D2"), W("D2", "D3"), W("D3", "D4"), W("D4", "D5"), W("D5", "D6"), W("D6", "D7"),
             W("CLEAR", "D8"), W("CLK", "D9"), W("Q1", "A0"), W("Q2", "A1"), W("Q3", "A2"),
             W("Q4", "A3"), W("Q5", "A4"), W("Q6", "A5"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD40175B quad D flip-flop
dip_part("cd40175b", "CD40175B quad D-type flip-flop",
         "Four D flip-flops with true and complementary outputs (Q and Q-bar), one common clock and an active-low clear.",
         [IN("CLEAR", 1, "CLEAR", "Clear, active LOW. LOW forces every Q to 0 and every Q-bar to 1."),
          OUT("Q1", 2, "Q1", "True output of flip-flop 1."),
          OUT("Q1N", 3, "Q1-bar", "Complementary output of flip-flop 1 (Q-bar)."),
          IN("D1", 4, "D1", "Data input of flip-flop 1."),
          IN("D2", 5, "D2", "Data input of flip-flop 2."),
          OUT("Q2N", 6, "Q2-bar", "Complementary output of flip-flop 2 (Q-bar)."),
          OUT("Q2", 7, "Q2", "True output of flip-flop 2."),
          VSS(8),
          IN("CLK", 9, "CLOCK", "Clock. Data is copied to Q on the rising edge."),
          OUT("Q3", 10, "Q3", "True output of flip-flop 3."),
          OUT("Q3N", 11, "Q3-bar", "Complementary output of flip-flop 3 (Q-bar)."),
          IN("D3", 12, "D3", "Data input of flip-flop 3."),
          IN("D4", 13, "D4", "Data input of flip-flop 4."),
          OUT("Q4N", 14, "Q4-bar", "Complementary output of flip-flop 4 (Q-bar)."),
          OUT("Q4", 15, "Q4", "True output of flip-flop 4."),
          VDD(16, 3.0, 18.0, "Supply, 3 to 18 V (recommended range; parametric ratings are at 5, 10 and 15 V).")],
         "CD40175B", "TI CD40175B",
         "Quad D-type flip-flop with Q and Q-bar outputs, common clock and clear. Also usable as a T flip-flop or shift register stage.",
         [["Supply", "3 V to 18 V recommended; 5 V, 10 V and 15 V parametric ratings; absolute maximum 20 V"],
          ["Flip-flops", "4 x D-type, common CLOCK and CLEAR"],
          ["Outputs", "Q and Q-bar, buffered"],
          ["Package", "DIP-16"]],
         ["The outputs are interleaved: Q1 is pin 2, Q1-bar is pin 3, and Q2 is pin 7, Q2-bar is pin 6. Check the pin numbers before you wire.",
          "CLEAR is active LOW: keep it HIGH for normal operation.",
          "Data is captured on the rising clock edge. Q-bar is always the opposite of Q.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD40175B datasheet (PDF, SCHS105C)", "cd40175b.pdf",
             "TERMINAL ASSIGNMENT drawing (16-lead, top view, read at 2x), function description (clear is active low, rising edge)"),
         "Store 4 bits", "dff4_cd40175b", """
// CD40175B quad D flip-flop. Data D1..D4 on D2, D3, D4, D5. CLEAR on D6 (keep HIGH to run). CLOCK on D7.
// True outputs Q1..Q4 on A0..A3.
// Test: clear, then load 1011 (D1 = 1, D2 = 0, D3 = 1, D4 = 1) and clock once.

const int D_PIN[4] = {2, 3, 4, 5};   // D1..D4 (pins 4, 5, 12, 13 on the chip)
const int Q_PIN[4] = {A0, A1, A2, A3};
const int CLEAR_PIN = 6;
const int CLK_PIN = 7;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CLEAR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLEAR_PIN, LOW);   // clear
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);

  int pattern[4] = {1, 0, 1, 1};
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], pattern[i]);
  digitalWrite(CLK_PIN, HIGH);    // rising edge
  delay(2);
  digitalWrite(CLK_PIN, LOW);

  Serial.print("Q1..Q4 = ");
  for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println("   (expect 1011)");
  delay(2000);
}
""", wiring=[W("D1", "D2"), W("D2", "D3"), W("D3", "D4"), W("D4", "D5"), W("CLEAR", "D6"), W("CLK", "D7"),
             W("Q1", "A0"), W("Q2", "A1"), W("Q3", "A2"), W("Q4", "A3"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4503B hex 3-state buffer
dip_part("cd4503b", "CD4503B hex buffer with 3-state outputs",
         "Six non-inverting buffers with 3-state outputs. DIS A switches off buffers 1 to 4 and DIS B switches off buffers 5 and 6. DIS HIGH puts the outputs in high impedance.",
         [IN("DISA", 1, "DIS A", "Disable for buffers 1 to 4. HIGH puts their outputs in high impedance."),
          IN("D1", 2, "D1", "Data input 1."),
          OUT("Q1", 3, "Q1", "Output 1, same logic as its input when enabled."),
          IN("D2", 4, "D2", "Data input 2."),
          OUT("Q2", 5, "Q2", "Output 2."),
          IN("D3", 6, "D3", "Data input 3."),
          OUT("Q3", 7, "Q3", "Output 3."),
          VSS(8),
          OUT("Q4", 9, "Q4", "Output 4."),
          IN("D4", 10, "D4", "Data input 4."),
          OUT("Q5", 11, "Q5", "Output 5."),
          IN("D5", 12, "D5", "Data input 5."),
          OUT("Q6", 13, "Q6", "Output 6."),
          IN("D6", 14, "D6", "Data input 6."),
          IN("DISB", 15, "DIS B", "Disable for buffers 5 and 6. HIGH puts their outputs in high impedance."),
          VDD(16, 3.0, 18.0, "Supply, 3 to 18 V (recommended range; parametric ratings are at 5, 10 and 15 V).")],
         "CD4503B", "TI CD4503B",
         "Six non-inverting buffers with 3-state outputs, for putting several chips on one data bus. The outputs can be disabled so they do not fight.",
         [["Supply", "3 V to 18 V recommended; 5 V, 10 V and 15 V parametric ratings; absolute maximum 20 V"],
          ["Buffers", "6, non-inverting, 3-state"],
          ["Enables", "DIS A (buffers 1-4), DIS B (buffers 5-6); HIGH disables"],
          ["Package", "DIP-16"]],
         ["DIS HIGH does not drive the output LOW: it disconnects it (high impedance). Keep the DIS pins LOW for a normal output.",
          "The two disable inputs are not per-buffer: DIS A controls four buffers, DIS B controls two.",
          "Never leave DIS pins floating: a floating disable makes the outputs unpredictable.",
          "Datasheet rates one TTL-load drive. Use a transistor for LEDs or relays."],
         src("TI CD4503B datasheet (PDF, SCHS068C)", "cd4503b.pdf",
             "FUNCTIONAL DIAGRAM and TERMINAL ASSIGNMENT drawing (read at 2x), TRUTH TABLE (DIS A / D to Q, HIGH-Z when disabled)"),
         "Pass 6 bits through", "buf6_cd4503b", """
// CD4503B hex 3-state buffer. Data D1..D6 on D2..D7. Outputs Q1..Q6 on A0..A5.
// DIS A (pin 1) on D10 and DIS B (pin 15) on D11 are held LOW so every output is driven.
// Test: send 101101 on the inputs and read it back on the outputs.

const int D_PIN[6] = {2, 3, 4, 5, 6, 7};            // D1..D6
const int Q_PIN[6] = {A0, A1, A2, A3, A4, A5};      // Q1..Q6
const int DISA_PIN = 10;
const int DISB_PIN = 11;

void setup() {
  for (int i = 0; i < 6; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 6; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(DISA_PIN, OUTPUT);
  pinMode(DISB_PIN, OUTPUT);
  digitalWrite(DISA_PIN, LOW);   // enable buffers 1-4
  digitalWrite(DISB_PIN, LOW);   // enable buffers 5-6
  Serial.begin(9600);
}

void loop() {
  int pattern[6] = {1, 0, 1, 1, 0, 1};
  for (int i = 0; i < 6; i++) digitalWrite(D_PIN[i], pattern[i]);
  delay(5);
  Serial.print("Q1..Q6 = ");
  for (int i = 0; i < 6; i++) Serial.print(digitalRead(Q_PIN[i]));
  Serial.println("   (expect 101101)");
  delay(2000);
}
""", wiring=[W("DISA", "D10"), W("D1", "D2"), W("Q1", "A0"), W("D2", "D3"), W("Q2", "A1"), W("D3", "D4"),
             W("Q3", "A2"), W("D4", "D5"), W("Q4", "A3"), W("D5", "D6"), W("Q5", "A4"), W("D6", "D7"),
             W("Q6", "A5"), W("DISB", "D11"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4512B 8-channel data selector
dip_part("cd4512b", "CD4512B 8-channel data selector",
         "Selects one of eight data inputs (D0 to D7) with a 3-bit address (A, B, C) and sends it to one 3-state output. INHIBIT forces the output LOW. 3-STATE DISABLE puts it in high impedance.",
         [IN("D0", 1, "D0", "Data input 0."),
          IN("D1", 2, "D1", "Data input 1."),
          IN("D2", 3, "D2", "Data input 2."),
          IN("D3", 4, "D3", "Data input 3."),
          IN("D4", 5, "D4", "Data input 4."),
          IN("D5", 6, "D5", "Data input 5."),
          IN("D6", 7, "D6", "Data input 6."),
          VSS(8),
          IN("D7", 9, "D7", "Data input 7."),
          IN("INH", 10, "INHIBIT", "HIGH forces the output LOW, whatever the address and data."),
          IN("A", 11, "A", "Address bit A (least significant, value 1)."),
          IN("B", 12, "B", "Address bit B (value 2)."),
          IN("C", 13, "C", "Address bit C (most significant, value 4)."),
          OUT("SEL", 14, "SELECT OUTPUT", "Output: the selected data input (3-state)."),
          IN("DIS", 15, "3-STATE DISABLE", "HIGH puts the output in high impedance."),
          VDD(16)],
         "CD4512B", "TI CD4512B",
         "8-channel data selector with a 3-state output, for putting data onto a shared bus or picking one of eight signals.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Inputs", "8 data, 3 address (A, B, C), INHIBIT, 3-STATE DISABLE"],
          ["Output", "1, 3-state"],
          ["Package", "DIP-16"]],
         ["Address is binary with A as the least significant bit: the channel is A + 2B + 4C. A=1, B=0, C=0 selects D1.",
          "INHIBIT HIGH makes the output LOW. 3-STATE DISABLE HIGH makes it high impedance. Both should be LOW for a normal output.",
          "The data pins are not in order: D7 is pin 9, after D6 at pin 7, and the address pins are 11, 12 and 13.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4512B datasheet (PDF, SCHS073C)", "cd4512b.pdf",
             "TERMINAL ASSIGNMENT drawing (16-lead, top view, read at 2x), truth table (A, B, C address, INHIBIT, 3-STATE DISABLE)"),
         "Read 8 channels", "sel8_cd4512b", """
// CD4512B 8-channel data selector. Data D0..D7 on D2..D9. Address A (LSB), B, C on A0, A1, A2.
// INHIBIT (pin 10) and 3-STATE DISABLE (pin 15) are tied low on the board, so the output is enabled.
// Output (pin 14) on D10.
// Test: data pattern 10100101 (D0 = 1, D1 = 0, D2 = 1 ... D7 = 1); step the address 0..7.

const int D_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int A_PIN = A0;
const int B_PIN = A1;
const int C_PIN = A2;
const int OUT_PIN = 10;

void setup() {
  for (int i = 0; i < 8; i++) pinMode(D_PIN[i], OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int data[8] = {1, 0, 1, 0, 0, 1, 0, 1};
  for (int i = 0; i < 8; i++) digitalWrite(D_PIN[i], data[i]);

  for (int addr = 0; addr < 8; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    digitalWrite(C_PIN, (addr >> 2) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(" -> output ");
    Serial.print(digitalRead(OUT_PIN));
    Serial.print(" (data bit ");
    Serial.print(data[addr]);
    Serial.println(")");
  }
  delay(2000);
}
""", wiring=[W("D0", "D2"), W("D1", "D3"), W("D2", "D4"), W("D3", "D5"), W("D4", "D6"), W("D5", "D7"),
             W("D6", "D8"), W("D7", "D9"), W("INH", "GND_1", tie=True), W("A", "A0"), W("B", "A1"),
             W("C", "A2"), W("SEL", "D10"), W("DIS", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4520B dual binary counter (counter A used)
dip_part("cd4520b", "CD4520B dual 4-bit binary counter",
         "Two identical 4-stage binary up-counters in one package (this entry wires counter A). Counts 0 to 15 on the rising CLOCK edge while ENABLE is HIGH.",
         [IN("CLKA", 1, "CLOCK A", "Clock input, counter A. Counts on the rising edge while ENABLE A is HIGH."),
          IN("ENA", 2, "ENABLE A", "Enable, counter A. HIGH allows counting on the rising clock edge."),
          OUT("Q1A", 3, "Q1A", "Counter A output bit 0 (value 1)."),
          OUT("Q2A", 4, "Q2A", "Counter A output bit 1 (value 2)."),
          OUT("Q3A", 5, "Q3A", "Counter A output bit 2 (value 4)."),
          OUT("Q4A", 6, "Q4A", "Counter A output bit 3 (value 8)."),
          IN("RSTA", 7, "RESET A", "Reset, counter A. HIGH clears it to 0."),
          VSS(8),
          IN("CLKB", 9, "CLOCK B", "Clock input, counter B."),
          IN("ENB", 10, "ENABLE B", "Enable, counter B."),
          OUT("Q1B", 11, "Q1B", "Counter B output bit 0."),
          OUT("Q2B", 12, "Q2B", "Counter B output bit 1."),
          OUT("Q3B", 13, "Q3B", "Counter B output bit 2."),
          OUT("Q4B", 14, "Q4B", "Counter B output bit 3."),
          IN("RSTB", 15, "RESET B", "Reset, counter B. HIGH clears it to 0."),
          VDD(16, 3.0, 18.0, "Supply, 3 to 18 V (recommended range; parametric ratings are at 5, 10 and 15 V).")],
         "CD4520B", "TI CD4518B, CD4520B",
         "Two 4-stage binary up-counters (CD4520B). Each counts 0 to 15. The CD4518B in the same datasheet is the BCD (0 to 9) version.",
         [["Supply", "3 V to 18 V recommended; 5 V, 10 V and 15 V parametric ratings; absolute maximum 20 V"],
          ["Counters", "2 x 4-stage binary, 0 to 15"],
          ["Outputs", "Q1 to Q4 per counter, bit 0 is Q1"],
          ["Package", "DIP-16"]],
         ["This is the binary part (0 to 15). The CD4518B is BCD (0 to 9). Check the part number.",
          "With ENABLE HIGH the count goes up on each rising CLOCK edge. ENABLE can also be used as the clock: it counts on its falling edge while CLOCK is LOW.",
          "RESET HIGH clears all four bits to 0 and holds them there.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4518B/CD4520B datasheet (PDF, SCHS076D)", "cd4520b.pdf",
             "TERMINAL ASSIGNMENT drawing (16-lead, top view, read at 2x), TRUTH TABLE (clock, enable, reset, action), pin list for both counters"),
         "Count to 20 on counter A", "bincount_cd4520b", """
// CD4520B counter A. CLOCK A on D2, ENABLE A (pin 2) tied HIGH, RESET A on D3, outputs Q1A..Q4A on A0..A3.
// Counter B is not used: its clock, enable and reset are tied low.
// Test: reset, then 20 clock pulses. The count should read 0..15 then wrap to 0..3.

const int CLK_PIN = 2;
const int RST_PIN = 3;
const int Q_PIN[4] = {A0, A1, A2, A3};   // bit 0 .. bit 3

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) value |= digitalRead(Q_PIN[i]) << i;
  return value;
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(RST_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST_PIN, HIGH);   // reset
  delay(2);
  digitalWrite(RST_PIN, LOW);

  for (int pulse = 1; pulse <= 20; pulse++) {
    digitalWrite(CLK_PIN, HIGH); // rising edge: one count
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(" count ");
    Serial.println(readCount());
  }
  delay(3000);
}
""", wiring=[W("CLKA", "D2"), W("ENA", "5V", tie=True), W("RSTA", "D3"), W("Q1A", "A0"), W("Q2A", "A1"),
             W("Q3A", "A2"), W("Q4A", "A3"), W("CLKB", "GND_1", tie=True), W("ENB", "GND_1", tie=True),
             W("RSTB", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4022B divide-by-8 Johnson counter
dip_part("cd4022b", "CD4022B octal Johnson counter",
         "A 4-stage Johnson counter with 8 decoded outputs (0 to 7). Each decoded output goes HIGH for one clock period in turn. CARRY OUT gives one pulse every 8 clock inputs.",
         [OUT("D1", 1, "Decoded 1", "Decoded output for count 1."),
          OUT("D0", 2, "Decoded 0", "Decoded output for count 0."),
          OUT("D2", 3, "Decoded 2", "Decoded output for count 2."),
          OUT("D5", 4, "Decoded 5", "Decoded output for count 5."),
          OUT("D6", 5, "Decoded 6", "Decoded output for count 6."),
          NC(6),
          OUT("D3", 7, "Decoded 3", "Decoded output for count 3."),
          VSS(8),
          NC(9),
          OUT("D7", 10, "Decoded 7", "Decoded output for count 7."),
          OUT("D4", 11, "Decoded 4", "Decoded output for count 4."),
          OUT("CO", 12, "CARRY OUT", "One pulse for every 8 clock inputs. Use it to clock the next counter."),
          IN("INH", 13, "CLOCK INHIBIT", "HIGH stops the count. LOW lets the clock advance it."),
          IN("CLK", 14, "CLOCK", "Clock. The count advances on the positive-going edge when CLOCK INHIBIT is LOW."),
          IN("RST", 15, "RESET", "HIGH clears the counter to count 0."),
          VDD(16)],
         "CD4022B", "TI CD4017B, CD4022B",
         "A divide-by-8 Johnson counter with decoded outputs. The CD4017B in the same datasheet is the decade (divide-by-10) version.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Counting", "8 states, Johnson (not binary) counter"],
          ["Outputs", "8 decoded (0 to 7), 1 carry"],
          ["Package", "DIP-16"]],
         ["The decoded outputs are not binary bits. Each one is HIGH for one count only: read them as 'which output is HIGH', not as a number.",
          "Pins 6 and 9 are no-connect. CLOCK INHIBIT (pin 13) HIGH stops counting; RESET (pin 15) HIGH clears to count 0.",
          "The CARRY OUT pulse (pin 12) is the ripple clock for a second counter. It is not a divided clock output.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4017B/CD4022B datasheet (PDF, SCHS027C)", "cd4022b.pdf",
             "TERMINAL DIAGRAM for the CD4022B (16-lead, top view, read at 6x), CLOCK INHIBIT and RESET behaviour from the text"),
         "Read the decoded outputs", "johnson_cd4022b", """
// CD4022B octal Johnson counter. CLOCK on D2, RESET on D3, CLOCK INHIBIT tied low.
// Decoded outputs 0..3 on A0..A3 (pins 2, 1, 3, 7). CARRY OUT on D10.
// Test: reset, then 12 clock pulses. Print which of decoded 0..3 is HIGH after each pulse.

const int CLK_PIN = 2;
const int RST_PIN = 3;
const int CO_PIN = 10;
const int D_PIN[4] = {A0, A1, A2, A3};   // decoded 0, 1, 2, 3

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(RST_PIN, OUTPUT);
  pinMode(CO_PIN, INPUT);
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST_PIN, HIGH);
  delay(2);
  digitalWrite(RST_PIN, LOW);
  delay(2);

  for (int pulse = 1; pulse <= 12; pulse++) {
    digitalWrite(CLK_PIN, HIGH);
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print("  decoded 0..3 high: ");
    int found = -1;
    for (int i = 0; i < 4; i++) {
      if (digitalRead(D_PIN[i])) found = i;
    }
    if (found < 0) Serial.print("none (count 4..7)");
    else Serial.print(found);
    Serial.print("  carry=");
    Serial.println(digitalRead(CO_PIN));
  }
  delay(3000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("INH", "GND_1", tie=True), W("D0", "A0"), W("D1", "A1"),
             W("D2", "A2"), W("D3", "A3"), W("CO", "D10"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4021B 8-stage static shift register
dip_part("cd4021b", "CD4021B 8-stage static shift register",
         "An 8-bit shift register with serial and parallel inputs. PARALLEL/SERIAL LOW shifts SERIAL IN on each rising clock edge. PARALLEL/SERIAL HIGH loads P1 to P8.",
         [IN("P8", 1, "P8", "Parallel input 8 (loaded when PARALLEL/SERIAL is HIGH)."),
          OUT("Q6", 2, "Q6", "Output of stage 6."),
          OUT("Q8", 3, "Q8", "Output of stage 8 (serial output)."),
          IN("P4", 4, "P4", "Parallel input 4."),
          IN("P3", 5, "P3", "Parallel input 3."),
          IN("P2", 6, "P2", "Parallel input 2."),
          IN("P1", 7, "P1", "Parallel input 1."),
          VSS(8),
          IN("PS", 9, "PARALLEL/SERIAL", "HIGH loads P1 to P8 into the register. LOW shifts serial data in on each clock edge."),
          IN("CLK", 10, "CLOCK", "Clock. Serial data shifts on the rising edge."),
          IN("SER", 11, "SERIAL IN", "Serial data input, sampled on the rising clock edge."),
          OUT("Q7", 12, "Q7", "Output of stage 7."),
          IN("P5", 13, "P5", "Parallel input 5."),
          IN("P6", 14, "P6", "Parallel input 6."),
          IN("P7", 15, "P7", "Parallel input 7."),
          VDD(16)],
         "CD4021B", "TI CD4014B, CD4021B",
         "An 8-stage static shift register with parallel and serial inputs. The CD4014B in the same datasheet is the synchronous-parallel version.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Stages", "8, D-type, master-slave"],
          ["Outputs", "Q6, Q7 and Q8 (Q8 is the serial output)"],
          ["Package", "DIP-16"]],
         ["In the CD4021B, parallel loading is asynchronous: P1 to P8 are loaded the moment PARALLEL/SERIAL goes HIGH, not on a clock edge.",
          "Data shifts only on the rising clock edge in serial mode. Q8 is the bit that went in 8 clocks ago.",
          "Unused parallel inputs must be tied to VSS or VDD. They are inputs, so a floating one can change the output.",
          "Pin 8 is VSS and pin 16 is VDD."],
         src("TI CD4014B/CD4021B datasheet (PDF, SCHS024C)", "cd4021b.pdf",
             "TERMINAL DIAGRAM for the CD4014B and CD4021B (16-lead, top view, read at 2x), the function description (asynchronous parallel entry on CD4021B)"),
         "Shift a byte in serial", "shift8_cd4021b", """
// CD4021B 8-stage shift register in serial mode. PARALLEL/SERIAL (pin 9) tied LOW on D4.
// SERIAL IN (pin 11) on D2, CLOCK (pin 10) on D3, Q8 (pin 3) read on D4 after the switch to input.
// Parallel inputs P1..P8 are tied low on the board.
// Test: shift the bits 1,0,1,1,0,0,1,0 in. Q8 shows each bit 8 clocks later.

const int SER_PIN = 2;
const int CLK_PIN = 3;
const int Q8_PIN = 4;

void setup() {
  pinMode(SER_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(Q8_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int bits[8] = {1, 0, 1, 1, 0, 0, 1, 0};
  for (int k = 0; k < 16; k++) {
    digitalWrite(SER_PIN, bits[k % 8]);
    digitalWrite(CLK_PIN, HIGH);   // rising edge shifts the register
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("clock ");
    Serial.print(k + 1);
    Serial.print("  sent ");
    Serial.print(bits[k % 8]);
    Serial.print("  Q8 = ");
    Serial.println(digitalRead(Q8_PIN));
  }
  delay(3000);
}
""", wiring=[W("SER", "D2"), W("CLK", "D3"), W("PS", "GND_1", tie=True), W("Q8", "D4"),
             W("P1", "GND_1", tie=True), W("P2", "GND_1", tie=True), W("P3", "GND_1", tie=True),
             W("P4", "GND_1", tie=True), W("P5", "GND_1", tie=True), W("P6", "GND_1", tie=True),
             W("P7", "GND_1", tie=True), W("P8", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4532B 8-input priority encoder
dip_part("cd4532b", "CD4532B 8-input priority encoder",
         "Encodes the highest-priority active input (D7 is the highest, D0 the lowest) as a 3-bit binary number on Q2 to Q0. GS shows any input is active. EO chains encoders.",
         [IN("D4", 1, "D4", "Data input 4."),
          IN("D5", 2, "D5", "Data input 5."),
          IN("D6", 3, "D6", "Data input 6."),
          IN("D7", 4, "D7", "Data input 7 (highest priority)."),
          IN("EI", 5, "EI", "Enable input. LOW inhibits the encoder."),
          OUT("Q2", 6, "Q2", "Binary output, bit 2 (value 4)."),
          OUT("Q1", 7, "Q1", "Binary output, bit 1 (value 2)."),
          VSS(8),
          OUT("Q0", 9, "Q0", "Binary output, bit 0 (value 1)."),
          IN("D0", 10, "D0", "Data input 0 (lowest priority)."),
          IN("D1", 11, "D1", "Data input 1."),
          IN("D2", 12, "D2", "Data input 2."),
          IN("D3", 13, "D3", "Data input 3."),
          OUT("GS", 14, "GS", "Group select: HIGH when at least one input is active."),
          OUT("EO", 15, "EO", "Enable out: LOW when any input is active. Use it to chain encoders."),
          VDD(16)],
         "CD4532B", "TI CD4532B",
         "8-input priority encoder. The highest-numbered active input wins. Used for keyboards, interrupt priority and binary coding of 1-of-8 lines.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Inputs", "8 (D0 to D7), priority: D7 highest"],
          ["Outputs", "Q2 to Q0 (binary), GS, EO"],
          ["Package", "DIP-16"]],
         ["Only the highest-priority input is encoded. If D7 and D2 are both HIGH, the output is 7.",
          "Read GS first: when no input is HIGH, GS is LOW and the Q code does not mean anything.",
          "EI LOW inhibits the encoder. EO goes LOW when any input is active, so it can be used to inhibit the next encoder in a chain.",
          "The inputs are not in order on the chip: D4 is pin 1, D5 is pin 2, and D0 is pin 10."],
         src("TI CD4532B datasheet (PDF, SCHS082C)", "cd4532b.pdf",
             "TERMINAL ASSIGNMENT drawing (16-lead, top view, read at 2x), function description (D7 highest, GS, EO, EI)"),
         "Encode the highest input", "prio8_cd4532b", """
// CD4532B 8-input priority encoder. Inputs D0..D7 on D2..D9. EI (pin 5) tied HIGH (enabled).
// Binary code Q0, Q1, Q2 on A0, A1, A2 (pins 9, 7, 6). GS on A3 (pin 14). EO on D10 (pin 15).
// Test: no input -> GS LOW. Only D0 -> code 0. D2 and D5 both high -> code 5 (the higher one wins).

const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};   // D0..D7
const int Q0_PIN = A0;
const int Q1_PIN = A1;
const int Q2_PIN = A2;
const int GS_PIN = A3;
const int EO_PIN = 10;

void setInputs(int a, int b, int c, int d, int e, int f, int g, int h) {
  int v[8] = {a, b, c, d, e, f, g, h};
  for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], v[i]);
  delay(5);
}

void report(const char* label) {
  int code = digitalRead(Q2_PIN) * 4 + digitalRead(Q1_PIN) * 2 + digitalRead(Q0_PIN);
  Serial.print(label);
  Serial.print("  GS=");
  Serial.print(digitalRead(GS_PIN));
  Serial.print(" EO=");
  Serial.print(digitalRead(EO_PIN));
  Serial.print(" code=");
  Serial.println(code);
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(Q0_PIN, INPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
  pinMode(GS_PIN, INPUT);
  pinMode(EO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setInputs(0, 0, 0, 0, 0, 0, 0, 0);
  report("no input        ");
  setInputs(1, 0, 0, 0, 0, 0, 0, 0);
  report("D0 only         ");
  setInputs(0, 0, 1, 0, 0, 1, 0, 0);
  report("D2 and D5       ");
  delay(2000);
}
""", wiring=[W("D0", "D2"), W("D1", "D3"), W("D2", "D4"), W("D3", "D5"), W("D4", "D6"), W("D5", "D7"),
             W("D6", "D8"), W("D7", "D9"), W("EI", "5V", tie=True), W("Q0", "A0"), W("Q1", "A1"),
             W("Q2", "A2"), W("GS", "A3"), W("EO", "D10"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4019B quad AND-OR select gate
dip_part("cd4019b", "CD4019B quad AND-OR select gate",
         "Four outputs, each D = (A AND Ka) OR (B AND Kb). Ka and Kb are shared control bits: Ka selects channel A, Kb selects channel B, both together give A OR B.",
         [OUT("D1", 10, "D1", "Output 1 = A1.Ka + B1.Kb."),
          VSS(8),
          IN("B4", 1, "B4", "Channel B input for output 4."),
          IN("A3", 2, "A3", "Channel A input for output 3."),
          IN("B3", 3, "B3", "Channel B input for output 3."),
          IN("A2", 4, "A2", "Channel A input for output 2."),
          IN("B2", 5, "B2", "Channel B input for output 2."),
          IN("A1", 6, "A1", "Channel A input for output 1."),
          IN("B1", 7, "B1", "Channel B input for output 1."),
          IN("KA", 9, "Ka", "Control bit Ka: selects channel A for all four outputs."),
          OUT("D2", 11, "D2", "Output 2 = A2.Ka + B2.Kb."),
          OUT("D3", 12, "D3", "Output 3 = A3.Ka + B3.Kb."),
          OUT("D4", 13, "D4", "Output 4 = A4.Ka + B4.Kb."),
          IN("KB", 14, "Kb", "Control bit Kb: selects channel B for all four outputs."),
          IN("A4", 15, "A4", "Channel A input for output 4."),
          VDD(16)],
         "CD4019B", "TI CD4019B",
         "Four AND-OR select gates sharing two control bits. Each output picks channel A, channel B, both (OR), or neither.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Outputs", "4, each (A.Ka + B.Kb)"],
          ["Controls", "Ka and Kb, shared by all four"],
          ["Package", "DIP-16"]],
         ["Ka LOW and Kb LOW force every output LOW. Ka HIGH with Kb LOW passes channel A; Ka LOW with Kb HIGH passes channel B.",
          "With both controls HIGH the output is A OR B (the datasheet truth table).",
          "Each output has its own A and B inputs. Unused A and B inputs must be tied to VSS or VDD.",
          "The pins are not in order: Ka is pin 9, Kb is pin 14, and the outputs are on pins 10, 11, 12 and 13."],
         src("TI CD4019B datasheet (PDF, SCHS029C)", "cd4019b.pdf",
             "TERMINAL DIAGRAM (16-lead, top view, read at 2x), TRUTH TABLE (Ka, Kb, An, Bn, Dn), output equations from the terminal drawing"),
         "Pick channel A or B", "andor_cd4019b", """
// CD4019B AND-OR select. Output D1 = A1.Ka + B1.Kb.
// Ka on D2 (pin 9), Kb on D3 (pin 14), A1 on D4 (pin 6), B1 on D5 (pin 7). Output D1 (pin 10) on A0.
// Output D2 = A2.Ka + B2.Kb uses A2 (pin 4) on D6 and B2 (pin 5) on D7; output D2 (pin 11) on A1.
// A3, B3, A4, B4 are tied low on the board.
// Test: A1=1, B1=0 -> (Ka,Kb)=(1,0) gives 1, (0,1) gives 0, (1,1) gives 1.

const int KA_PIN = 2;
const int KB_PIN = 3;
const int A1_PIN = 4;
const int B1_PIN = 5;
const int D1_PIN = A0;

void setControls(int ka, int kb) {
  digitalWrite(KA_PIN, ka);
  digitalWrite(KB_PIN, kb);
  delay(5);
}

void setup() {
  pinMode(KA_PIN, OUTPUT);
  pinMode(KB_PIN, OUTPUT);
  pinMode(A1_PIN, OUTPUT);
  pinMode(B1_PIN, OUTPUT);
  pinMode(D1_PIN, INPUT);
  Serial.begin(9600);
}

void show(int a, int b, int ka, int kb) {
  digitalWrite(A1_PIN, a);
  digitalWrite(B1_PIN, b);
  setControls(ka, kb);
  Serial.print("A1=");
  Serial.print(a);
  Serial.print(" B1=");
  Serial.print(b);
  Serial.print(" Ka=");
  Serial.print(ka);
  Serial.print(" Kb=");
  Serial.print(kb);
  Serial.print("  D1=");
  Serial.println(digitalRead(D1_PIN));
}

void loop() {
  show(1, 0, 1, 0);   // expect 1 (channel A)
  show(1, 0, 0, 1);   // expect 0 (channel B, which is 0)
  show(1, 0, 1, 1);   // expect 1 (A OR B)
  show(0, 1, 0, 1);   // expect 1 (channel B)
  show(0, 0, 0, 0);   // expect 0 (both controls LOW)
  delay(2000);
}
""", wiring=[W("KA", "D2"), W("KB", "D3"), W("A1", "D4"), W("B1", "D5"), W("A2", "D6"), W("B2", "D7"),
             W("A3", "GND_1", tie=True), W("B3", "GND_1", tie=True), W("A4", "GND_1", tie=True),
             W("B4", "GND_1", tie=True), W("D1", "A0"), W("D2", "A1"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4085B dual AND-OR-INVERT
dip_part("cd4085b", "CD4085B dual 2-wide AND-OR-INVERT gate",
         "Two AND-OR-INVERT gates. Each output is NOT((A.B) + (C.D) + INHIBIT). The inhibit input forces its output LOW when HIGH.",
         [IN("A1", 1, "A1", "Half 1, AND pair input A1 (pairs with B1)."),
          IN("B1", 2, "B1", "Half 1, AND pair input B1."),
          OUT("E1", 3, "E1", "Output E1 = NOT(INH1 + A1.B1 + C1.D1)."),
          OUT("E2", 4, "E2", "Output E2 = NOT(INH2 + A2.B2 + C2.D2)."),
          IN("A2", 5, "A2", "Half 2, AND pair input A2."),
          IN("B2", 6, "B2", "Half 2, AND pair input B2."),
          VSS(7),
          IN("C2", 8, "C2", "Half 2, AND pair input C2 (pairs with D2)."),
          IN("D2", 9, "D2", "Half 2, AND pair input D2."),
          IN("INH1", 10, "INHIBIT 1", "Half 1 inhibit. HIGH forces E1 LOW."),
          IN("INH2", 11, "INHIBIT 2", "Half 2 inhibit. HIGH forces E2 LOW."),
          IN("C1", 12, "C1", "Half 1, AND pair input C1 (pairs with D1)."),
          IN("D1", 13, "D1", "Half 1, AND pair input D1."),
          VDD(14, 3.0, 18.0, "Supply, 3 to 18 V (recommended range).")],
         "CD4085B", "TI CD4085B",
         "Two 2-wide AND-OR-INVERT gates: each one is two 2-input AND gates into a 3-input NOR, with its own inhibit.",
         [["Supply", "3 to 18 V (recommended range)"],
          ["Gates", "2 x (2 AND pairs into NOR with inhibit)"],
          ["Outputs", "inverted (AOI), buffered"],
          ["Package", "DIP-14"]],
         ["The output is inverted: it goes LOW as soon as either AND pair is fully HIGH, or the inhibit is HIGH.",
          "Output E1 is pin 3 and E2 is pin 4. INHIBIT 1 is pin 10 and INHIBIT 2 is pin 11.",
          "Tie the inhibits to VSS for normal use. A floating inhibit input is undefined.",
          "Pin 7 is VSS and pin 14 is VDD."],
         src("TI CD4085B datasheet (PDF, SCHS060C)", "cd4085b.pdf",
             "TERMINAL ASSIGNMENT drawing (14-lead, top view, read at 2x), functional diagram (E = INHIBIT + AB + CD, NOR output)"),
         "Test the AND-OR-INVERT", "aoi_cd4085b", """
// CD4085B dual AND-OR-INVERT. Half 1: E1 = NOT(INH1 + A1.B1 + C1.D1) on A0.
// Half 2: E2 = NOT(INH2 + A2.B2 + C2.D2) on A1. Inputs A1, B1, C1, D1, A2, B2, C2, D2 on D2..D9.
// INHIBIT 1 and INHIBIT 2 are tied low on the board.
// Test: all LOW -> E1 HIGH, E2 HIGH. A1 and B1 HIGH -> E1 LOW. A2 and B2 HIGH -> E2 LOW.

const int A1_PIN = 2;
const int B1_PIN = 3;
const int C1_PIN = 4;
const int D1_PIN = 5;
const int A2_PIN = 6;
const int B2_PIN = 7;
const int C2_PIN = 8;
const int D2_PIN = 9;
const int E1_PIN = A0;
const int E2_PIN = A1;

void setAll(int level) {
  int pins[8] = {A1_PIN, B1_PIN, C1_PIN, D1_PIN, A2_PIN, B2_PIN, C2_PIN, D2_PIN};
  for (int i = 0; i < 8; i++) digitalWrite(pins[i], level);
}

void report(const char* label) {
  Serial.print(label);
  Serial.print("  E1=");
  Serial.print(digitalRead(E1_PIN));
  Serial.print(" E2=");
  Serial.println(digitalRead(E2_PIN));
}

void setup() {
  int pins[8] = {A1_PIN, B1_PIN, C1_PIN, D1_PIN, A2_PIN, B2_PIN, C2_PIN, D2_PIN};
  for (int i = 0; i < 8; i++) pinMode(pins[i], OUTPUT);
  pinMode(E1_PIN, INPUT);
  pinMode(E2_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAll(LOW);
  delay(5);
  report("all inputs LOW   ");
  digitalWrite(A1_PIN, HIGH);
  digitalWrite(B1_PIN, HIGH);
  delay(5);
  report("A1 and B1 HIGH   ");
  setAll(LOW);
  digitalWrite(A2_PIN, HIGH);
  digitalWrite(B2_PIN, HIGH);
  delay(5);
  report("A2 and B2 HIGH   ");
  setAll(LOW);
  delay(2000);
}
""", wiring=[W("A1", "D2"), W("B1", "D3"), W("C1", "D4"), W("D1", "D5"), W("A2", "D6"), W("B2", "D7"),
             W("C2", "D8"), W("D2", "D9"), W("INH1", "GND_1", tie=True), W("INH2", "GND_1", tie=True),
             W("E1", "A0"), W("E2", "A1"), W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4067B 16-channel analog multiplexer
dip_part("cd4067b", "CD4067B 16-channel analog multiplexer",
         "Connects one of 16 channels (0 to 15) to the COMMON pin. Address A (LSB), B, C and D select the channel. INHIBIT HIGH disconnects all channels.",
         [AN("COM", 1, "COMMON OUT/IN", "Common pin. Connected to the selected channel."),
          AN("CH7", 2, "CH7", "Channel 7."),
          AN("CH6", 3, "CH6", "Channel 6."),
          AN("CH5", 4, "CH5", "Channel 5."),
          AN("CH4", 5, "CH4", "Channel 4."),
          AN("CH3", 6, "CH3", "Channel 3."),
          AN("CH2", 7, "CH2", "Channel 2."),
          AN("CH1", 8, "CH1", "Channel 1."),
          AN("CH0", 9, "CH0", "Channel 0."),
          IN("A", 10, "A", "Address bit A (least significant, value 1)."),
          IN("B", 11, "B", "Address bit B (value 2)."),
          VSS(12),
          IN("D", 13, "D", "Address bit D (most significant, value 8)."),
          IN("C", 14, "C", "Address bit C (value 4)."),
          IN("INH", 15, "INHIBIT", "HIGH disconnects every channel from COMMON."),
          AN("CH15", 16, "CH15", "Channel 15."),
          AN("CH14", 17, "CH14", "Channel 14."),
          AN("CH13", 18, "CH13", "Channel 13."),
          AN("CH12", 19, "CH12", "Channel 12."),
          AN("CH11", 20, "CH11", "Channel 11."),
          AN("CH10", 21, "CH10", "Channel 10."),
          AN("CH9", 22, "CH9", "Channel 9."),
          AN("CH8", 23, "CH8", "Channel 8."),
          VDD(24, 3.0, 18.0, "Supply, 3 to 18 V (recommended range; parametric ratings are at 5, 10 and 15 V; 20 V absolute maximum).")],
         "CD4067B", "TI CD4067B and CD4097B",
         "A 16-channel analog multiplexer/demultiplexer with a 4-bit address and an inhibit input. Signals pass both ways. The CD4097B in the same datasheet is a dual 8-channel version.",
         [["Supply", "3 V to 18 V recommended; 5 V, 10 V and 15 V parametric ratings (20 V rating)"],
          ["Channels", "16, bidirectional, one common"],
          ["Address", "4 bits (A, B, C, D), A is the least significant"],
          ["Package", "DIP-24"]],
         ["Channel number = 8 x D + 4 x C + 2 x B + A. A=1, B=0, C=0, D=0 selects channel 1 (from the datasheet truth table).",
          "INHIBIT HIGH disconnects every channel. The datasheet truth table shows 'None' for that row.",
          "The channel pins are analog switch terminals, not logic pins. Check the datasheet's analog signal limit before switching anything other than logic levels.",
          "Pins are not in order: CH0 is pin 9 and CH15 is pin 16. The common pin is pin 1 and VDD is pin 24."],
         src("TI CD4067B/CD4097B datasheet (PDF, SCHS052D)", "cd4067b.pdf",
             "Pin Configuration and Functions (Figure 4-1, 24-pin top view, read at 2.5x), Table 4-1 function table (channel selection and inhibit)"),
         "Read 4 channels", "mux16_cd4067b", """
// CD4067B 16-channel multiplexer. Channels CH0..CH3 driven by the board on D2..D5 (pins 9, 8, 7, 6).
// COMMON (pin 1) read on A0. Address A on D6 (pin 10), B on D7 (pin 11). C and D (pins 14, 13) and INHIBIT (pin 15) tied low.
// Test: address 0..3 selects CH0..CH3 in turn; COMMON should follow the channel's level.

const int CH_PIN[4] = {2, 3, 4, 5};    // CH0..CH3
const int A_PIN = 6;
const int B_PIN = 7;
const int COM_PIN = A0;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(CH_PIN[i], OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(COM_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int levels[4] = {1, 0, 1, 0};   // what each channel is driven to
  for (int i = 0; i < 4; i++) digitalWrite(CH_PIN[i], levels[i]);

  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    delay(5);
    Serial.print("channel ");
    Serial.print(addr);
    Serial.print(" driven ");
    Serial.print(levels[addr]);
    Serial.print("  COMMON reads ");
    Serial.println(digitalRead(COM_PIN));
  }
  delay(2000);
}
""", wiring=[W("CH0", "D2"), W("CH1", "D3"), W("CH2", "D4"), W("CH3", "D5"), W("COM", "A0"),
             W("A", "D6"), W("B", "D7"), W("C", "GND_1", tie=True), W("D", "GND_1", tie=True),
             W("INH", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])
