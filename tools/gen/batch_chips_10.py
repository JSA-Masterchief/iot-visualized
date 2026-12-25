"""Batch chips_10 (chips3): logic, timing and power parts whose pin tables or drawings were read from the
manufacturer PDFs in the chips2/chips3 download folders (TI). Pin numbers come from the "Pin Functions" tables where the
text layer had them, and from the drawings (top view or logic diagram, rendered and read) where it did not.
Where a datasheet contradicts itself, the part says which source it followed (74HC147 pin 9).
Geometry: KiCad DIP footprints (7.62 mm row), TO-92_Inline and TO-220-3_Vertical for the packages."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
TO92_NOTE = ("Lead spacing (1.27 mm) and body outline follow KiCad's TO-92_Inline footprint; the rounded body and flat face are approximate. "
              "Pin order is the datasheet's, read left to right with the flat face toward the viewer.")
TO220_NOTE = ("Lead spacing (2.54 mm) and body outline follow KiCad's TO-220-3_Vertical footprint. The tab height and the mounting hole are approximate. "
              "Pin order follows the datasheet.")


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


def to92_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92({pins!r}, {label!r})
    kit.export()
    '''


def to220_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({pins!r}, {label!r})
    kit.export()
    '''


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def P(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def I(pid, n, name, text):
    return P(pid, n, "sig_in", name, text)


def O(pid, n, name, text):
    return P(pid, n, "sig_out", name, text, drives_v="vcc")


def A(pid, n, name, text):
    return P(pid, n, "analog", name, text)


def VCC(n, lo=2.0, hi=6.0):
    return P("VCC", n, "power", "VCC", "Supply. Put a 100 nF capacitor from here to GND, close to the chip.", accepts=[lo, hi])


def GND(n, pid="GND"):
    return P(pid, n, "gnd", "GND", "Ground.")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


HC_SUMMARY = "Supply 2 V to 6 V for the HC family; the datasheet's absolute maximum for VCC is 7 V."

# ------------------------------------------------------------------ 74HC147
dip_part("74hc147", "74HC147 10-to-4 priority encoder",
         "Takes nine active-LOW request lines and gives the number of the highest-numbered active one as a 4-bit BCD code.",
         [I("I4", 1, "4 (bar)", "Active-LOW input 4."),
          I("I5", 2, "5 (bar)", "Active-LOW input 5."),
          I("I6", 3, "6 (bar)", "Active-LOW input 6."),
          I("I7", 4, "7 (bar)", "Active-LOW input 7."),
          I("I8", 5, "8 (bar)", "Active-LOW input 8."),
          O("Y2", 6, "Y2 (bar)", "Code bit 2 (value 4), active LOW."),
          O("Y1", 7, "Y1 (bar)", "Code bit 1 (value 2), active LOW."),
          GND(8),
          O("Y0", 9, "Y0 (bar)", "Code bit 0 (value 1), active LOW. The pin table labels pin 9 as input 0; the drawing and the description (nine inputs, outputs Y0 to Y3) make it an output, so this model does too."),
          I("I9", 10, "9 (bar)", "Active-LOW input 9. Highest priority."),
          I("I1", 11, "1 (bar)", "Active-LOW input 1."),
          I("I2", 12, "2 (bar)", "Active-LOW input 2."),
          I("I3", 13, "3 (bar)", "Active-LOW input 3."),
          O("Y3", 14, "Y3 (bar)", "Code bit 3 (value 8), active LOW."),
          P("NC", 15, "nc", "NC", "No internal connection. Leave it open."),
          VCC(16)],
         "74HC147", "TI", "A 10-line to 4-line priority encoder: the highest-numbered active-LOW input wins, and no input active reads as zero.",
         [["Supply", "2 V to 6 V (HC)"], ["Inputs", "9 active-LOW (1 to 9)"], ["Outputs", "4 active-LOW BCD code bits"], ["Package", "DIP-16"]],
         ["Outputs are active LOW: a LOW output is a 1 bit. All outputs HIGH means no input is active (the implied decimal zero).",
          "Unused inputs must be tied HIGH, not left open, or a floating input can trigger a code.",
          "Pin 9 is an output (Y0). The datasheet's pin table labels it I0, which is an error in the table; the drawing and the text agree on the output."],
         S("TI CD74HC147 datasheet (PDF)", TI + "cd74hc147.pdf", "pin table, pin 9 identity (drawing, description), supply range"),
         "Read a priority code", "priority_74hc147", """
// 74HC147: drive one of inputs 1, 2 or 3 LOW at a time and read the BCD code on the four outputs.
// Wiring: I1 (11) <- D2, I2 (12) <- D3, I3 (13) <- D4, I4..I8 and I9 tied HIGH (5V), NC open,
//         Y0 (9) -> D5, Y1 (7) -> D6, Y2 (6) -> D7, Y3 (14) -> D8, VCC (16) -> 5V, GND (8) -> GND.
// The outputs are active LOW, so a LOW output counts as a 1 bit.

const int IN_PIN[3] = {2, 3, 4};   // inputs 1, 2, 3
const int OUT_PIN[4] = {5, 6, 7, 8};  // Y0, Y1, Y2, Y3

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(IN_PIN[i], OUTPUT);
    digitalWrite(IN_PIN[i], HIGH);   // inactive
  }
  for (int i = 0; i < 4; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int k = 0; k < 3; k++) {
    for (int i = 0; i < 3; i++) digitalWrite(IN_PIN[i], HIGH);
    digitalWrite(IN_PIN[k], LOW);          // make input k+1 active
    delay(5);
    int code = 0;
    for (int b = 0; b < 4; b++) {
      if (digitalRead(OUT_PIN[b]) == LOW) code |= (1 << b);   // active-LOW output
    }
    Serial.print("input ");
    Serial.print(k + 1);
    Serial.print(" active -> code ");
    Serial.println(code);
    delay(800);
  }
  delay(800);
}
""", wiring=[W("I1", "D2"), W("I2", "D3"), W("I3", "D4"), W("I4", "5V", tie=True), W("I5", "5V", tie=True),
             W("I6", "5V", tie=True), W("I7", "5V", tie=True), W("I8", "5V", tie=True), W("I9", "5V", tie=True),
             W("Y0", "D5"), W("Y1", "D6"), W("Y2", "D7"), W("Y3", "D8"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC4052
dip_part("74hc4052", "74HC4052 dual 4-channel analog multiplexer",
         "Two 4-to-1 analog switches sharing the same select lines: one channel from each group is connected to its common pin.",
         [A("B0", 1, "B0", "Channel B0 input/output."),
          A("B2", 2, "B2", "Channel B2 input/output."),
          A("COMB", 3, "COM B", "Common pin for the B group. Connects to one of B0 to B3."),
          A("B3", 4, "B3", "Channel B3 input/output."),
          A("B1", 5, "B1", "Channel B1 input/output."),
          I("ENB", 6, "E (bar)", "Enable, active LOW. HIGH disconnects every channel. Tie LOW to enable."),
          P("VEE", 7, "gnd", "VEE", "Negative power input for the switches. For a single-supply design, tie it to GND (the datasheet lists VEE as a power input; the absolute maximum is -7 V to +0.5 V)."),
          GND(8),
          I("S1", 9, "S1", "Channel select, high bit."),
          I("S0", 10, "S0", "Channel select, low bit."),
          A("A3", 11, "A3", "Channel A3 input/output."),
          A("A0", 12, "A0", "Channel A0 input/output."),
          A("COMA", 13, "COM A", "Common pin for the A group. Connects to one of A0 to A3."),
          A("A1", 14, "A1", "Channel A1 input/output."),
          A("A2", 15, "A2", "Channel A2 input/output."),
          VCC(16, 2.0, 6.0)],
         "74HC4052", "TI", "Two analog 4-to-1 switches (A and B) with shared select pins. It passes analog or digital signals in either direction.",
         [["Supply", "HC family, 2 V to 6 V; absolute maximum VCC 7 V"], ["Channels", "two sets of 4 (A0-A3, B0-B3)"], ["Enable", "active LOW"], ["Package", "DIP-16"]],
         ["Signals on a channel must stay between VEE and VCC. With VEE tied to GND, that means 0 V to VCC only.",
          "Leave the enable pin tied (LOW for on). A floating enable pin makes the switch state unpredictable.",
          "The channel pins are bidirectional: a common pin can drive a channel as well as receive from it."],
         S("TI CD74HC4052 datasheet (PDF)", TI + "cd74hc4052.pdf", "pin table (Table 4-2), VCC absolute maximum, VEE range"),
         "Read four switch channels", "mux_74hc4052", """
// 74HC4052 (A group): select A0..A3 with S0 (bit 0) and S1 (bit 1), read the common pin COM A.
// Wiring: S0 (10) <- D2, S1 (9) <- D3, COM A (13) -> D4, A0 (12) <- D5, A1 (14) <- D6,
//         A2 (15) <- D7, A3 (11) <- D8, E (6) -> GND (enabled), VEE (7) -> GND, VCC (16) -> 5V, GND (8) -> GND.
// The sketch drives the four channels to a known pattern: D5 HIGH, D6 LOW, D7 HIGH, D8 LOW.
// Expected readings: channel 0 and 2 HIGH, channel 1 and 3 LOW.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, OUTPUT); digitalWrite(5, HIGH);
  pinMode(6, OUTPUT); digitalWrite(6, LOW);
  pinMode(7, OUTPUT); digitalWrite(7, HIGH);
  pinMode(8, OUTPUT); digitalWrite(8, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 4; ch++) {
    digitalWrite(2, ch & 1);          // S0
    digitalWrite(3, (ch >> 1) & 1);   // S1
    delay(10);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(" -> COM A reads ");
    Serial.println(digitalRead(4));
    delay(600);
  }
  delay(1000);
}
""", wiring=[W("S0", "D2"), W("S1", "D3"), W("COMA", "D4"), W("A0", "D5"), W("A1", "D6"), W("A2", "D7"),
             W("A3", "D8"), W("ENB", "GND_1", tie=True), W("VEE", "GND_1"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ CD4070B
dip_part("cd4070b", "CD4070B quad exclusive-OR gate",
         "Four XOR gates in one chip. Each output is HIGH when its two inputs are different.",
         [I("A", 1, "A", "Input A of gate J."),
          I("B", 2, "B", "Input B of gate J."),
          O("J", 3, "J (A XOR B)", "Output of gate J: HIGH when A and B differ."),
          O("K", 4, "K (C XOR D)", "Output of gate K: HIGH when C and D differ."),
          I("C", 5, "C", "Input C of gate K."),
          I("D", 6, "D", "Input D of gate K."),
          GND(7, "VSS"),
          I("E", 8, "E", "Input E of gate L."),
          I("F", 9, "F", "Input F of gate L."),
          O("L", 10, "L (E XOR F)", "Output of gate L: HIGH when E and F differ."),
          O("M", 11, "M (G XOR H)", "Output of gate M: HIGH when G and H differ."),
          I("G", 12, "G", "Input G of gate M."),
          I("H", 13, "H", "Input H of gate M."),
          P("VDD", 14, "power", "VDD", "Supply, 3 to 18 V typical (20 V absolute maximum). Put a 100 nF capacitor from here to GND.", accepts=[3.0, 18.0])],
         "CD4070B", "TI", "Four exclusive-OR gates. An XOR output is HIGH when exactly one of its two inputs is HIGH.",
         [["Supply", "3 V to 18 V typical; 20 V absolute max"], ["Gates", "4 XOR"], ["Logic", "CMOS, high-voltage type"], ["Package", "DIP-14"]],
         ["Unused inputs must go to VDD or VSS. A floating CMOS input can oscillate and draw current.",
          "An XOR used as a 'not' needs one input at a fixed level: tie the other input to VDD to invert the first.",
          "Its outputs swing between VSS and VDD. At VDD = 5 V a HIGH output is 5 V, which is fine for the Uno's inputs, but the part is slow compared with a 74HC gate."],
         S("TI CD4070B datasheet (PDF)", TI + "cd4070b.pdf", "pinout (Pinouts drawing, top view), supply range (operating conditions), 20 V absolute maximum"),
         "Compare two bits with XOR", "xor_cd4070b", """
// CD4070B gate J (A = pin 1, B = pin 2, output J = pin 3): show the XOR truth table on the serial monitor.
// Wiring: A (1) <- D2, B (2) <- D3, J (3) -> D4 (read), VDD (14) -> 5V, VSS (7) -> GND.
// Unused inputs C, D, E, F, G, H are tied to GND (pins 5, 6, 8, 9, 12, 13) so they do not float.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 4; n++) {
    int a = (n >> 1) & 1;
    int b = n & 1;
    digitalWrite(2, a);
    digitalWrite(3, b);
    delay(10);
    Serial.print("A=");
    Serial.print(a);
    Serial.print(" B=");
    Serial.print(b);
    Serial.print(" -> J=");
    Serial.println(digitalRead(4));
    delay(700);
  }
  delay(1000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("J", "D4"), W("C", "GND_1", tie=True), W("D", "GND_1", tie=True),
             W("E", "GND_1", tie=True), W("F", "GND_1", tie=True), W("G", "GND_1", tie=True), W("H", "GND_1", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

# ------------------------------------------------------------------ CD4026B
dip_part("cd4026b", "CD4026B decade counter with 7-segment decoder",
         "A decade counter that drives a seven-segment display directly: it counts 0 to 9 and shows each digit, with a carry output.",
         [I("CLK", 1, "Clock", "Clock input. The counter steps on the clock's rising edge."),
          I("INH", 2, "Clock inhibit", "Clock inhibit. Tie LOW to let the counter run."),
          I("DEI", 3, "Display enable in", "Display enable input. Tie HIGH to show the digit; the output is blanked when it is low."),
          O("DEO", 4, "Display enable out", "Follows the display enable input for cascading the blanking to the next display."),
          O("COUT", 5, "Carry out", "Clock divided by 10: changes once per ten clock pulses, for chaining the next decade."),
          O("SEG_F", 6, "f", "Segment f output."),
          O("SEG_G", 7, "g", "Segment g output."),
          GND(8, "VSS"),
          O("SEG_D", 9, "d", "Segment d output."),
          O("SEG_A", 10, "a", "Segment a output."),
          O("SEG_E", 11, "e", "Segment e output."),
          O("SEG_B", 12, "b", "Segment b output."),
          O("SEG_C", 13, "c", "Segment c output."),
          O("SEG_CU", 14, "C (ungated)", "Segment c output that is not blanked by the display enable. Used for the decimal point or a fixed segment."),
          I("RST", 15, "Reset", "Reset. A HIGH pulse sets the count back to zero."),
          P("VDD", 16, "power", "VDD", "Supply, 3 to 18 V (recommended range). The datasheet tables are tested at 5, 10 and 15 V. Put a 100 nF capacitor from here to GND.", accepts=[3.0, 18.0])],
         "CD4026B", "TI", "A decade counter that drives a seven-segment display directly, with a carry output for chaining counters.",
         [["Supply", "3 V to 18 V recommended; tested at VDD 5, 10 and 15 V in the datasheet's dynamic table"], ["Display", "seven segments, active HIGH outputs"], ["Carry", "clock divided by 10"], ["Package", "DIP-16"]],
         ["The segment outputs are CMOS outputs that source current: each segment needs its own series resistor (about 220 Ohm at 5 V) for a common-cathode display.",
          "Clock inhibit must be LOW, or the counter ignores the clock and looks stuck.",
          "The CD4026B and CD4033B have different pins 3, 4 and 14: the 4033B uses the same pins for ripple blanking and lamp test, so the two chips are not drop-in swaps."],
         S("TI CD4026B / CD4033B datasheet (PDF)", TI + "cd4026b.pdf", "pin numbers from the logic diagram (Fig. 1), segment letters, carry output, dynamic table voltages (5, 10, 15 V)"),
         "Count to ten and watch carry", "count_cd4026b", """
// CD4026B: clock it from D2, reset from D3, and watch the carry line (pin 5) on D4 as the count goes around.
// Wiring: CLK (1) <- D2, RST (15) <- D3, COUT (5) -> D4, INH (2) -> GND, DEI (3) -> 5V,
//         VDD (16) -> 5V, VSS (8) -> GND. The segment outputs are left open here.
// The sketch prints the carry level after every clock pulse so you can watch the divide-by-ten.

const int CLK = 2, RST = 3, COUT = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(COUT, INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST, HIGH);   // reset to zero
  delay(2);
  digitalWrite(RST, LOW);
  delay(2);
  for (int i = 1; i <= 22; i++) {
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("pulse ");
    Serial.print(i);
    Serial.print(" carry=");
    Serial.println(digitalRead(COUT));
  }
  Serial.println("--- reset ---");
  delay(2000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("COUT", "D4"), W("INH", "GND_1", tie=True), W("DEI", "5V", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")], extra_notes='Pin numbers come from the logic diagram (Fig. 1) of the CD4026B / CD4033B datasheet, which labels each pin number.')

# ------------------------------------------------------------------ CD4033B (same datasheet)
dip_part("cd4033b", "CD4033B decade counter with 7-segment decoder and ripple blanking",
         "A decade counter like the CD4026B, with ripple blanking to hide leading zeros and a lamp test to light every segment.",
         [I("CLK", 1, "Clock", "Clock input. The counter steps on the clock's rising edge."),
          I("INH", 2, "Clock inhibit", "Clock inhibit. Tie LOW to let the counter run."),
          I("RBI", 3, "Ripple blanking in (bar)", "Ripple blanking input, active LOW. Tie HIGH for normal counting. Pulling it LOW blanks a leading zero."),
          O("RBO", 4, "Ripple blanking out (bar)", "Ripple blanking output, active LOW. Connect it to the next display's RBI."),
          O("COUT", 5, "Carry out", "Clock divided by 10: changes once per ten clock pulses."),
          O("SEG_F", 6, "f", "Segment f output."),
          O("SEG_G", 7, "g", "Segment g output."),
          GND(8, "VSS"),
          O("SEG_D", 9, "d", "Segment d output."),
          O("SEG_A", 10, "a", "Segment a output."),
          O("SEG_E", 11, "e", "Segment e output."),
          O("SEG_B", 12, "b", "Segment b output."),
          O("SEG_C", 13, "c", "Segment c output."),
          I("LT", 14, "Lamp test (bar)", "Lamp test, active LOW. Pulling it LOW lights all segments. Tie HIGH for normal use."),
          I("RST", 15, "Reset", "Reset. A HIGH pulse sets the count back to zero."),
          P("VDD", 16, "power", "VDD", "Supply, 3 to 18 V (recommended range). The datasheet tables are tested at 5, 10 and 15 V. Put a 100 nF capacitor from here to GND.", accepts=[3.0, 18.0])],
         "CD4033B", "TI", "A decade counter with seven-segment outputs, ripple blanking for leading zeros and a lamp test.",
         [["Supply", "3 V to 18 V recommended; tested at VDD 5, 10 and 15 V in the datasheet's dynamic table"], ["Display", "seven segments, active HIGH outputs"], ["Blanking", "ripple blanking input and output (active LOW)"], ["Package", "DIP-16"]],
         ["The CD4033B has no display-enable pins: its pins 3, 4 and 14 are ripple blanking and lamp test. Do not swap it for a CD4026B without re-wiring.",
          "Each segment output needs a series resistor (about 220 Ohm at 5 V) for a common-cathode display.",
          "Leave the lamp test pin tied HIGH: at LOW every segment lights and the display looks broken."],
         S("TI CD4026B / CD4033B datasheet (PDF)", TI + "cd4026b.pdf", "pin numbers from the logic diagram (Fig. 2), active-LOW marks on RBI, RBO and lamp test"),
         "Count with a blank leading zero", "count_cd4033b", """
// CD4033B: clock it from D2, reset from D3, and watch the carry line (pin 5) on D4. Ripple blanking is left
// tied HIGH (no blanking). Wiring: CLK (1) <- D2, RST (15) <- D3, COUT (5) -> D4, INH (2) -> GND,
//         RBI (3) -> 5V, LT (14) -> 5V, VDD (16) -> 5V, VSS (8) -> GND. Segment outputs are left open here.

const int CLK = 2, RST = 3, COUT = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  pinMode(COUT, INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  delay(2);
  for (int i = 1; i <= 22; i++) {
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("pulse ");
    Serial.print(i);
    Serial.print(" carry=");
    Serial.println(digitalRead(COUT));
  }
  Serial.println("--- reset ---");
  delay(2000);
}
""", wiring=[W("CLK", "D2"), W("RST", "D3"), W("COUT", "D4"), W("INH", "GND_1", tie=True), W("RBI", "5V", tie=True),
             W("LT", "5V", tie=True), W("VDD", "5V"), W("VSS", "GND_2")], extra_notes='Pin numbers come from the logic diagram (Fig. 2) of the same CD4026B / CD4033B datasheet, which labels each pin number.')

# ------------------------------------------------------------------ LM335
mk("lm335", "LM335 temperature sensor", "sensor",
   "A two-terminal sensor: it passes a current like a zener diode, and its voltage rises 10 mV for every kelvin.",
   to92_build("LM335 precision temperature sensor, TO-92.", ["ADJ", "PLUS", "MINUS"], "LM335"),
   [pin("ADJ", "ADJ", "analog", "Calibration adjust. Leave it open unless you trim the reading (the datasheet's adjust pin).", ["TO-92 left"]),
    pin("PLUS", "+", "cathode", "Positive terminal (the cathode). The sensor voltage is measured between + and -. Current flows into + from the bias resistor.", ["TO-92 middle"]),
    pin("MINUS", "-", "anode", "Negative terminal (the anode). Tie it to GND for the simple circuit.", ["TO-92 right"])],
   [part("die", "Sensor chip", "A reference whose voltage is proportional to absolute temperature: 10 mV per kelvin, so about 2.98 V at 25 C.")],
   [["Scale", "10 mV per kelvin"], ["Operating current", "400 uA to 5 mA"], ["Dynamic impedance", "under 1 Ohm"], ["Range", "-40 C to 100 C (LM335)"]],
   ["It needs a bias resistor from the supply to the + pin: with 5 V and 2.2 kOhm the current is about 0.9 mA, inside the 400 uA to 5 mA range.",
    "The reading is in kelvin: 0 C is 273.15 on the scale, so subtract 273.15 after converting.",
    "The datasheet's bottom-view pin order is ADJ, +, - from left to right. Check the flat face before soldering: a backwards part reads negative."],
   [S("TI LM135/LM235/LM335 datasheet (PDF)", TI + "lm335.pdf", "TO-92 pin order (bottom view), 10 mV/K scale, operating current, dynamic impedance, range"), TO92],
   TO92_NOTE + " The datasheet draws the TO-92 from the bottom, so the left-to-right order in this model is the bottom-view order (ADJ, +, -).",
   "Degrees C from the sensor voltage", "lm335_temp", """
// LM335 on A0: the voltage across the sensor is 10 mV per kelvin.
// Wiring: + (cathode) -> A0 and through a 2.2 kOhm resistor to 5V, - (anode) -> GND, ADJ open.
// Note: the Uno's 5 V ADC reads the sensor voltage (about 2.98 V at 25 C) directly.

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(A0);
  float volts = (sum / 16.0) * 5.0 / 1023.0;
  float kelvin = volts / 0.010;            // 10 mV per kelvin
  float celsius = kelvin - 273.15;
  Serial.print("sensor ");
  Serial.print(volts, 3);
  Serial.print(" V  ");
  Serial.print(celsius, 1);
  Serial.println(" C");
  delay(500);
}
""", fqbn="arduino:avr:uno", interfaces=("Analog",), camera=(16, 22, 34))

# ------------------------------------------------------------------ TL431
mk("tl431", "TL431 adjustable shunt reference", "power",
   "A programmable voltage reference: it holds about 2.5 V across itself, the standard chip for stable voltage references and simple shunt regulators.",
   to92_build("TL431 programmable shunt reference, TO-92 (LP) package.", ["CATHODE", "ANODE", "REF"], "TL431"),
   [pin("CATHODE", "CATHODE", "cathode", "Cathode: the voltage that is regulated sits between the cathode and the anode. Current flows in here and out through the anode.", ["pin 1"]),
    pin("ANODE", "ANODE", "anode", "Anode: the common pin. Tie it to GND in the simple reference circuit.", ["pin 2"]),
    pin("REF", "REF", "analog", "Reference input. Tie it to the cathode for a fixed 2.5 V reference, or to a divider to set another voltage.", ["pin 3"])],
   [part("die", "Reference chip", "An internal 2.495 V reference and an error amplifier that shunts current to hold the voltage at REF.")],
   [["Reference", "2.495 V typical, 2.44 to 2.55 V at 10 mA"], ["Package", "TO-92 (LP)"], ["Use", "shunt reference or adjustable regulator"]],
   ["It needs a series resistor from the supply: it shunts current, so with no resistor it can draw too much and burn out.",
    "The TO-92 pin order in the datasheet is CATHODE 1, ANODE 2, REF 3 (its table). Mind the flat side of the part when soldering.",
    "The reference is only accurate at the test current (10 mA in the datasheet). At much lower current it drifts."],
   [S("TI TL431 / TL432 datasheet (PDF)", TI + "tl431.pdf", "TO-92 pin numbers (Table 5-1), reference voltage 2440/2495/2550 mV at 10 mA"), TO92],
   TO92_NOTE + " Pin numbers come from the datasheet table (CATHODE 1, ANODE 2, REF 3).",
   "Check the 2.5 V reference", "ref_tl431", """
// TL431 used as a 2.5 V shunt reference, read on A0 through a 2.2 kOhm resistor from 5V.
// Wiring: CATHODE -> 5V through 2.2 kOhm, and CATHODE -> A0 (the reading point), REF -> CATHODE, ANODE -> GND.
// The Uno's 5 V ADC reads the cathode voltage: expect about 2.5 V.

void setup() {
  Serial.begin(9600);
  analogReference(DEFAULT);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(A0);
  float v = (sum / 16.0) * 5.0 / 1023.0;
  Serial.print("reference voltage about ");
  Serial.print(v, 3);
  Serial.println(" V (datasheet 2.495 V)");
  delay(500);
}
""", fqbn="arduino:avr:uno", interfaces=("Analog",), camera=(16, 22, 34))

# ------------------------------------------------------------------ LM2937 (5 V TO-220)
mk("lm2937", "LM2937 5 V low-dropout regulator", "power",
   "A 500 mA regulator that drops only about half a volt, so it keeps 5 V with a smaller input margin than the LM7805.",
   to220_build("LM2937 500 mA low-dropout regulator, TO-220 (5 V fixed version modeled).", ["INPUT", "GND", "OUTPUT"], "LM2937"),
   [pin("INPUT", "INPUT", "power", "Unregulated input. It must be at least 2 V above the output (7 V for the 5 V version) and no more than 26 V. Add a 22 uF or larger capacitor here if the supply is far away.", ["pin 1"], accepts=[7.0, 26.0]),
    pin("GND", "GND", "gnd", "Ground. The metal tab is connected to it.", ["pin 2", "tab"]),
    pin("OUTPUT", "OUTPUT", "power", "Regulated 5 V output. It needs an output capacitor (the datasheet asks for a minimum value, check the table) for stability.", ["pin 3"], volts=5.0)],
   [part("tab", "Metal tab", "Connected to GND. Bolt it to a heatsink for more than a few hundred mA at a high drop."),
    part("die", "Regulator chip", "A PNP pass transistor with a low-dropout error amplifier. It is stable only with an output capacitor.")],
   [["Output", "5 V (fixed version modeled)"], ["Output current", "500 mA"], ["Dropout", "about 0.5 V at full rated load"], ["Input", "up to 26 V"], ["Package", "TO-220"]],
   ["Heat: (input - 5 V) x current. 9 V in at 0.3 A burns (9 - 5) x 0.3 = 1.2 W, so it needs a heatsink.",
    "The 0.5 V dropout applies at full 500 mA load. The datasheet's operating conditions start the input at VOUT + 2 V, so keep 7 V minimum for the 5 V version.",
    "Pin numbers are INPUT 1, GND 2, OUTPUT 3, the same order as the LM7805. Check the numbers, not the look of the part, before wiring a board."],
   [S("TI LM2937 datasheet (PDF)", TI + "lm2937.pdf", "pin table (INPUT 1, GND 2, OUTPUT 3), 500 mA, 0.5 V dropout, 26 V input limit"), TO220],
   TO220_NOTE + " The 5 V version is the one modeled.",
   "Check the 5 V rail", "rail_lm2937", """
// Measure the LM2937's 5 V output on A0 (the Uno's ADC maximum is 5 V, so this is the largest reading possible).
// Wiring: input supply -> INPUT (pin 1), GND (pin 2) -> GND, OUTPUT (pin 3) -> A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("regulator output: ");
  Serial.print(v, 2);
  Serial.println(v > 4.8 ? " V  (in regulation)" : " V  (low: input below about 7 V?)");
  delay(500);
}
""", fqbn="arduino:avr:uno", camera=(16, 22, 34))

# ------------------------------------------------------------------ LM7812 (TO-220)
mk("lm7812", "LM7812 12 V linear regulator", "power",
   "Turns a 14.5 V to 27 V supply into a steady 12 V, for relays, motors and other 12 V parts.",
   to220_build("LM7812 12 V fixed regulator, TO-220 (LM340 / LM7805 family datasheet).", ["INPUT", "GND", "OUTPUT"], "LM7812"),
   [pin("INPUT", "INPUT", "power", "Unregulated input. The datasheet's electrical table for the 12 V output tests it from 14.5 V to 27 V. Add a 0.33 uF capacitor here if the supply is far away.", ["pin 1"], accepts=[14.5, 27.0]),
    pin("GND", "GND", "gnd", "Ground. The metal tab is connected to it.", ["pin 2", "tab"]),
    pin("OUTPUT", "OUTPUT", "power", "Regulated 12 V output. Add a 0.1 uF capacitor here for quick load changes.", ["pin 3"], volts=12.0)],
   [part("tab", "Metal tab", "Connected to GND. It bolts to a heatsink; it is at ground potential."),
    part("die", "Regulator chip", "A reference, an error amplifier and a pass transistor that drops the extra voltage as heat.")],
   [["Output", "12 V"], ["Output current", "up to 1.5 A with a heatsink"], ["Input", "14.5 V to 27 V"], ["Package", "TO-220"]],
   ["Heat: (input - 12 V) x current. 20 V in at 0.5 A burns (20 - 12) x 0.5 = 4 W: that needs a heatsink.",
    "Below about 14.5 V in, the output sags below 12 V.",
    "Same package and pin order as the LM7805, but the output is 12 V: the output voltage is set by the part number, so a 7805 cannot be swapped in."],
   [S("TI LM340 / LM7805 family datasheet (PDF)", TI + "lm7800.pdf", "pin table (INPUT 1, GND 2, OUTPUT 3), 12 V output, 14.5 V to 27 V input, 1.5 A"), TO220],
   TO220_NOTE + " Pin order is the same as the LM7805 family.",
   "Check the 12 V rail", "rail_lm7812", """
// Measure the LM7812's 12 V output through a divider: 10 kOhm from OUTPUT to A0, 4.7 kOhm from A0 to GND.
// The divider scales 12 V down to about 3.9 V, inside the Uno's 5 V range.
// Wiring: input 14.5 V to 27 V -> INPUT (pin 1), GND (pin 2) -> GND, OUTPUT (pin 3) -> 10k -> A0, A0 -> 4.7k -> GND.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float rail = adc * (10.0 + 4.7) / 4.7;   // undo the divider
  Serial.print("12 V rail: ");
  Serial.print(rail, 2);
  Serial.println(rail > 11.5 ? " V  (in regulation)" : " V  (low: input below 14.5 V?)");
  delay(500);
}
""", fqbn="arduino:avr:uno", camera=(16, 22, 34))

# ------------------------------------------------------------------ 74HC4316
dip_part("74hc4316", "74HC4316 quad analog switch with VEE",
         "Four separate analog switches, each with its own control pin. Its VEE pin lets the switches pass signals below ground.",
         [A("1Z", 1, "1Z", "Input/output of switch 1 (the Z side)."),
          A("1Y", 2, "1Y", "Input/output of switch 1 (the Y side)."),
          A("2Y", 3, "2Y", "Input/output of switch 2 (the Y side)."),
          A("2Z", 4, "2Z", "Input/output of switch 2 (the Z side)."),
          I("2S", 5, "2S", "Control for switch 2."),
          I("3S", 6, "3S", "Control for switch 3."),
          I("E", 7, "E", "Enable, active LOW (truth table 16-1): with E low each switch follows its S pin; with E high all four switches are off."),
          GND(8),
          P("VEE", 9, "gnd", "VEE", "Negative power pin for the switch section. Tie it to GND for a 0 V to VCC signal range."),
          A("3Z", 10, "3Z", "Input/output of switch 3 (the Z side)."),
          A("3Y", 11, "3Y", "Input/output of switch 3 (the Y side)."),
          A("4Y", 12, "4Y", "Input/output of switch 4 (the Y side)."),
          A("4Z", 13, "4Z", "Input/output of switch 4 (the Z side)."),
          I("4S", 14, "4S", "Control for switch 4."),
          I("1S", 15, "1S", "Control for switch 1: HIGH closes it (when E is low)."),
          VCC(16, 2.0, 6.0)],
         "74HC4316", "TI", "Four analog switches, each on its own control pin, with a VEE pin for signals that go below ground.",
         [["Supply", "VCC 2 V to 6 V (HC); the datasheet's rise-time table lists 2, 4.5 and 6 V"], ["Switches", "4 (SPST each)"], ["Package", "DIP-16"]],
         ["E is shared and active LOW: one high level on E turns all four switches off, whatever the S pins say. Each S pin closes its switch when HIGH.",
          "The Z and Y terminals of a switch are interchangeable: a switch passes a signal either way.",
          "Analog signals must stay between VEE and VCC. With VEE at GND, signals may only go from 0 V to VCC."],
         S("TI CD74HC4316 datasheet (PDF)", TI + "cd74hc4316.pdf", "pin table (Table 3-1), truth table (Table 16-1: E low and S high = on), VCC range, VEE role"),
         "Toggle a switch", "switch_74hc4316", """
// 74HC4316: toggle switch 1 through its control pin 1S (pin 15) on D2 and read the 1Z side on D3.
// Wiring: 1S (15) <- D2, 1Z (1) -> D3 (add a 10 kOhm pull-up from D3 to 5V), 1Y (2) <- D5 (driven LOW in the sketch),
//         E (7) -> GND (E is active LOW: truth table 16-1),
//         VEE (9) -> GND, VCC (16) -> 5V, GND (8) -> GND, 2S..4S tied to GND.
// With E low, 1S HIGH closes switch 1 (D3 reads LOW through the switch); 1S LOW opens it (D3 pulled HIGH).

const int CTRL = 2;
const int SENSE = 3;
const int COMMON_Y = 5;

void setup() {
  pinMode(CTRL, OUTPUT);
  pinMode(SENSE, INPUT);
  pinMode(COMMON_Y, OUTPUT);
  digitalWrite(COMMON_Y, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(CTRL, level);
    delay(20);
    Serial.print("1S = ");
    Serial.print(level);
    Serial.print("  sense pin reads ");
    Serial.println(digitalRead(SENSE));
    delay(1000);
  }
}
""", wiring=[W("1S", "D2"), W("1Z", "D3"), W("1Y", "D5"), W("E", "GND_1", tie=True),
             W("VEE", "GND_1"), W("VCC", "5V"), W("GND", "GND_2"), W("2S", "GND_1", tie=True),
             W("3S", "GND_1", tie=True), W("4S", "GND_1", tie=True)])
