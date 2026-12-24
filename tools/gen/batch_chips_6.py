"""Batch chips_6 (chips2, round 2): CD4000-series logic in DIP-14/16 packages.
Quad gate pinouts (CD4001B, CD4011B, CD4071B, CD4081B, CD4093B) were read from the TI datasheets' TERMINAL ASSIGNMENTS
and FUNCTIONAL DIAGRAM drawings (rendered and checked). CD4066B pins are from its Pin Functions table; its control
polarity is from Table 7-1 (Function Table). CD4027B pins are from its Pin Functions table; its behaviour is from the
8.2 Device Functional Modes table. Supply ranges are from each datasheet's Recommended Operating Conditions."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",), logic_v=5.0):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet."),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    if logic_v is not None:
        data["logic_v"] = logic_v
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def P(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


def quad_pins(gate_label, gate_text, layout):
    """layout: list of 14 tuples (pin_no, id, kind, name, text) in pin order; gate letters are named in text."""
    out = []
    for no, pid, kind, name, text in layout:
        if kind == "power":
            out.append(P(pid, no, "power", name, text, accepts=[3.0, 18.0]))
        elif kind == "gnd":
            out.append(P(pid, no, "gnd", name, text))
        elif kind == "out":
            out.append(P(pid, no, "sig_out", name, text, drives_v="vcc"))
        else:
            out.append(P(pid, no, "sig_in", name, text))
    return out


# Layout shared by CD4001B, CD4011B, CD4081B, CD4093B (inputs A..H on pins 1,2,5,6,8,9,12,13; outputs J,K,L,M on 3,4,10,11).
def std_quad(gate_text, a_text, outs):
    return [
        (1, "A", "in", "A", a_text.format("A")),
        (2, "B", "in", "B", a_text.format("B")),
        (3, "J", "out", "J", gate_text.format("J", "A", "B")),
        (4, "K", "out", "K", gate_text.format("K", "C", "D")),
        (5, "C", "in", "C", a_text.format("C")),
        (6, "D", "in", "D", a_text.format("D")),
        (7, "VSS", "gnd", "VSS", "Ground (negative supply)."),
        (8, "E", "in", "E", a_text.format("E")),
        (9, "F", "in", "F", a_text.format("F")),
        (10, "L", "out", "L", gate_text.format("L", "E", "F")),
        (11, "M", "out", "M", gate_text.format("M", "G", "H")),
        (12, "G", "in", "G", a_text.format("G")),
        (13, "H", "in", "H", a_text.format("H")),
        (14, "VDD", "power", "VDD", "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip."),
    ]


STD_SPECS = [["Supply", "3 to 18 V"], ["Gates", "4 x 2-input"], ["Package", "DIP-14"]]


def gate_sketch(title, pinA, pinB, outname, table_rows, expect):
    return f"""
// {title}
// Wiring: A (pin 1) -> D2, B (pin 2) -> D3, J (pin 3) -> D4 (read), all other gate inputs -> GND,
//         VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// The sketch applies each A/B combination and prints the output. Expected: {expect}

const int A_PIN = 2;
const int B_PIN = 3;
const int OUT_PIN = 4;

void setup() {{
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}}

void loop() {{
  for (int combo = 0; combo < 4; combo++) {{
    int a = (combo >> 1) & 1;
    int b = combo & 1;
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    delay(5);
    Serial.print("A=");
    Serial.print(a);
    Serial.print(" B=");
    Serial.print(b);
    Serial.print("  OUT=");
    Serial.println(digitalRead(OUT_PIN));
    delay(800);
  }}
}}
"""


GATE_WIRING = [W("A", "D2"), W("B", "D3"), W("J", "D4"),
               W("C", "GND_1", tie=True), W("D", "GND_1", tie=True), W("E", "GND_1", tie=True),
               W("F", "GND_1", tie=True), W("G", "GND_1", tie=True), W("H", "GND_1", tie=True),
               W("VDD", "5V"), W("VSS", "GND_2")]

# ------------------------------------------------------------------ CD4011B
dip_part("cd4011b", "CD4011B quad NAND gate",
         "Four 2-input NAND gates. The output is LOW only when both inputs of that gate are HIGH.",
         quad_pins("NAND", "", std_quad("{0} = NOT({1} AND {2})", "Input {0}.", None)),
         "CD4011B", "TI", "Four NAND gates, each with two inputs and one output.",
         STD_SPECS,
         ["Its layout is the standard 14-pin quad-gate layout (outputs J, K, L, M on pins 3, 4, 10, 11). It is not a 74HC00: check the supply (3 to 18 V here).",
          "Unused gate inputs must be tied to VDD or VSS, never left open.",
          "Buffered outputs, but still only a few mA of drive: use a transistor for LEDs or relays."],
         S("TI CD4011B datasheet (PDF)", TI + "cd4011b.pdf", "terminal assignments (page 1 drawing), functional diagram, supply range"),
         "Test the NAND gate", "nand_cd4011b", gate_sketch("CD4011B NAND gate 1 (J = NOT(A AND B)).", "A", "B", "J", None,
                                                       "J is HIGH unless A and B are both HIGH."),
         wiring=GATE_WIRING)

# ------------------------------------------------------------------ CD4001B
dip_part("cd4001b", "CD4001B quad NOR gate",
         "Four 2-input NOR gates. The output is HIGH only when both inputs of that gate are LOW.",
         quad_pins("NOR", "", [
             (1, "A", "in", "A", "Input A of gate J."),
             (2, "B", "in", "B", "Input B of gate J."),
             (3, "J", "out", "J", "Output J = NOT(A OR B)."),
             (4, "K", "out", "K", "Output K = NOT(C OR D)."),
             (5, "C", "in", "C", "Input C of gate K."),
             (6, "D", "in", "D", "Input D of gate K."),
             (7, "VSS", "gnd", "VSS", "Ground (negative supply)."),
             (8, "E", "in", "E", "Input E of gate L."),
             (9, "F", "in", "F", "Input F of gate L."),
             (10, "L", "out", "L", "Output L = NOT(E OR F)."),
             (11, "M", "out", "M", "Output M = NOT(G OR H)."),
             (12, "G", "in", "G", "Input G of gate M."),
             (13, "H", "in", "H", "Input H of gate M."),
             (14, "VDD", "power", "VDD", "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip.")]),
         "CD4001B", "TI", "Four NOR gates. Each gate's output is HIGH only when both of its inputs are LOW.",
         STD_SPECS,
         ["A NOR gate with one input HIGH is LOW. Tie a NOR input LOW (GND) to use it as an inverter.",
          "Unused gate inputs must be tied to VDD or VSS, never left open: a floating input makes the output unpredictable.",
          "The CD4001B is a 3 to 18 V part, not the 74HC02 (which is a different quad NOR with a 2 to 6 V supply)."],
         S("TI CD4001B datasheet (PDF)", TI + "cd4001b.pdf", "functional diagram (pin numbers), supply range (3 to 18 V)"),
         "Test the NOR gate", "nor_cd4001b", gate_sketch("CD4001B NOR gate 1 (J = NOT(A OR B)).", "A", "B", "J", None,
                                                       "J is HIGH only when A and B are both LOW."),
         wiring=GATE_WIRING)

# ------------------------------------------------------------------ CD4081B
dip_part("cd4081b", "CD4081B quad AND gate",
         "Four 2-input AND gates. The output is HIGH only when both inputs of that gate are HIGH.",
         quad_pins("AND", "", std_quad("{0} = {1} AND {2}", "Input {0}.", None)),
         "CD4081B", "TI", "Four AND gates, each with two inputs and one output.",
         STD_SPECS,
         ["The output is only HIGH when both inputs are HIGH: an unused input must be tied HIGH (VDD) if you want the gate to pass the other input, or LOW to hold the output LOW.",
          "Unused gate inputs must be tied to VDD or VSS, never left open.",
          "Like the other 4000-series gates, its outputs are weak: drive LEDs or relays through a transistor."],
         S("TI CD4081B datasheet (PDF)", TI + "cd4081b.pdf", "functional diagram (pin numbers), supply range"),
         "Test the AND gate", "and_cd4081b", gate_sketch("CD4081B AND gate 1 (J = A AND B).", "A", "B", "J", None,
                                                      "J is HIGH only when A and B are both HIGH."),
         wiring=GATE_WIRING)

# ------------------------------------------------------------------ CD4093B
dip_part("cd4093b", "CD4093B quad NAND Schmitt trigger",
         "Four NAND gates with Schmitt-trigger inputs. The inputs switch cleanly even on slow or noisy edges.",
         quad_pins("NAND Schmitt", "", std_quad("{0} = NOT({1} AND {2})", "Input {0} (Schmitt trigger).", None)),
         "CD4093B", "TI", "Four NAND gates with Schmitt-trigger inputs and a hysteresis of about 0.9 V at 5 V.",
         STD_SPECS,
         ["The Schmitt input switches at different levels going up and going down (hysteresis of about 0.9 V at VDD = 5 V, from the datasheet).",
          "Use it to clean up a slow sensor or a bouncing switch before a counter or microcontroller pin.",
          "Unused inputs must be tied to VDD or VSS."],
         S("TI CD4093B datasheet (PDF)", TI + "cd4093b.pdf", "functional diagram (pin numbers), hysteresis figure, supply range"),
         "Clean a slow edge", "schmitt_cd4093b", gate_sketch("CD4093B Schmitt NAND gate 1 (J = NOT(A AND B)).", "A", "B", "J", None,
                                                       "J is HIGH unless A and B are both HIGH (inputs switch with hysteresis)."),
         wiring=GATE_WIRING)

# ------------------------------------------------------------------ CD4071B (OR)
# Pin layout from the datasheet drawing: 1 B, 2 A, 3 J, 4 K, 5 D, 6 C, 7 VSS, 8 F, 9 E, 10 L, 11 M, 12 H, 13 G, 14 VDD.
dip_part("cd4071b", "CD4071B quad OR gate",
         "Four 2-input OR gates. The output is HIGH when either input of that gate is HIGH.",
         quad_pins("OR", "", [
             (1, "B", "in", "B", "Input B of gate J (pin 1)."),
             (2, "A", "in", "A", "Input A of gate J (pin 2)."),
             (3, "J", "out", "J", "Output J = A OR B."),
             (4, "K", "out", "K", "Output K = C OR D."),
             (5, "D", "in", "D", "Input D of gate K (pin 5)."),
             (6, "C", "in", "C", "Input C of gate K (pin 6)."),
             (7, "VSS", "gnd", "VSS", "Ground (negative supply)."),
             (8, "F", "in", "F", "Input F of gate L (pin 8)."),
             (9, "E", "in", "E", "Input E of gate L (pin 9)."),
             (10, "L", "out", "L", "Output L = E OR F."),
             (11, "M", "out", "M", "Output M = G OR H."),
             (12, "H", "in", "H", "Input H of gate M (pin 12)."),
             (13, "G", "in", "G", "Input G of gate M (pin 13)."),
             (14, "VDD", "power", "VDD", "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip.")]),
         "CD4071B", "TI", "Four OR gates. Each output goes HIGH when either of its two inputs is HIGH.",
         STD_SPECS,
         ["The pin letters are not in the order you might expect: pin 1 is input B and pin 2 is input A of the same gate. Follow the pin numbers, not the letters.",
          "Unused gate inputs must be tied to VDD or VSS, never left open. Tie an unused OR input LOW (GND) so it does not change the output.",
          "The CD4071B is a 3 to 18 V part. The CD4072B (dual 4-input OR) and CD4075B (triple 3-input OR) are different parts."],
         S("TI CD4071B datasheet (PDF)", TI + "cd4071b.pdf", "functional diagram (pin numbers), supply range"),
         "Test the OR gate", "or_cd4071b", gate_sketch("CD4071B OR gate 1 (J = A OR B), A on pin 2 and B on pin 1.", "A", "B", "J", None,
                                                    "J is HIGH unless A and B are both LOW."),
         wiring=GATE_WIRING)

# ------------------------------------------------------------------ CD4066B
dip_part("cd4066b", "CD4066B quad bilateral switch",
         "Four switches. A HIGH on a switch's control pin connects its two signal pins; LOW disconnects them.",
         [P("SA_IO", 1, "io", "SIG A (in/out)", "Signal pin of switch A. Either side can be the input or the output."),
          P("SA_OUT", 2, "io", "SIG A (out/in)", "The other signal pin of switch A."),
          P("SB_OUT", 3, "io", "SIG B (out/in)", "Signal pin of switch B."),
          P("SB_IO", 4, "io", "SIG B (in/out)", "The other signal pin of switch B."),
          P("CB", 5, "sig_in", "CONTROL B", "Control of switch B. HIGH closes it; LOW makes it high-impedance (open)."),
          P("CC", 6, "sig_in", "CONTROL C", "Control of switch C. HIGH closes it; LOW opens it."),
          P("VSS", 7, "gnd", "VSS", "Ground (negative supply)."),
          P("SC_IO", 8, "io", "SIG C (in/out)", "Signal pin of switch C."),
          P("SC_OUT", 9, "io", "SIG C (out/in)", "The other signal pin of switch C."),
          P("SD_OUT", 10, "io", "SIG D (out/in)", "Signal pin of switch D."),
          P("SD_IO", 11, "io", "SIG D (in/out)", "The other signal pin of switch D."),
          P("CD", 12, "sig_in", "CONTROL D", "Control of switch D. HIGH closes it; LOW opens it."),
          P("CA", 13, "sig_in", "CONTROL A", "Control of switch A. HIGH closes it; LOW opens it."),
          P("VDD", 14, "power", "VDD", "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip.", accepts=[3.0, 18.0])],
         "CD4066B", "TI", "Four bilateral switches, each with its own control pin. Works for digital and analog signals.",
         [["Supply", "3 to 18 V"], ["Switches", "4 independent"], ["Control", "HIGH = on, LOW = off (high-impedance)"], ["Package", "DIP-14"]],
         ["Control HIGH closes a switch and LOW opens it (Table 7-1, Function Table). Tie unused controls LOW so they stay open.",
          "A switch passes analog voltages too, but only up to the supply rails. Keep the signal between VSS and VDD.",
          "It is not the 74HC4066 that is already in the library: the CD4066B pinout is different (control pins are 5, 6, 12, 13)."],
         S("TI CD4066B datasheet (PDF)", TI + "cd4066b.pdf", "pin functions table, function table (control polarity), supply range"),
         "Switch a signal on and off", "switch_cd4066b", """
// CD4066B switch A: drive a signal onto SIG A (pin 1) and read it at SIG A (pin 2) on A0, with CONTROL A (pin 13) from D2.
// Wiring: SIG A (in/out, pin 1) -> D3, SIG A (out/in, pin 2) -> A0, CONTROL A (pin 13) -> D2,
//         CONTROL B/C/D (pins 5, 6, 12) -> GND (kept open), VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// With the control HIGH the switch is closed, so A0 follows D3. With the control LOW the switch is open.

const int SIG_PIN = 3;     // drives SIG A
const int CTRL_PIN = 2;    // CONTROL A

void setup() {
  pinMode(SIG_PIN, OUTPUT);
  pinMode(CTRL_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(SIG_PIN, HIGH);
  digitalWrite(CTRL_PIN, HIGH);          // closed
  delay(50);
  Serial.print("closed: A0=");
  Serial.println(analogRead(A0));        // near 1023
  digitalWrite(CTRL_PIN, LOW);           // open
  delay(50);
  Serial.print("open:   A0=");
  Serial.println(analogRead(A0));        // floats: not reliable
  delay(1000);
}
""", wiring=[W("SA_IO", "D3"), W("SA_OUT", "A0"), W("CA", "D2"), W("CB", "GND_1", tie=True),
             W("CC", "GND_1", tie=True), W("CD", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")],
         interfaces=("Analog switch",))

# ------------------------------------------------------------------ CD4027B
dip_part("cd4027b", "CD4027B dual JK flip-flop",
         "Two JK flip-flops. On a rising clock edge: J=1,K=0 sets Q; J=0,K=1 resets Q; J=K=0 holds. Set and reset act without the clock.",
         [P("Q2", 1, "sig_out", "Q2", "Output of flip-flop 2.", drives_v="vcc"),
          P("Q2N", 2, "sig_out", "Q2 (inverted)", "Inverted output of flip-flop 2.", drives_v="vcc"),
          P("CLK2", 3, "sig_in", "CLOCK2", "Clock of flip-flop 2. Data is taken on the positive-going edge."),
          P("RST2", 4, "sig_in", "RESET2", "Reset of flip-flop 2. HIGH resets it; does not need the clock."),
          P("K2", 5, "sig_in", "K2", "K input of flip-flop 2."),
          P("J2", 6, "sig_in", "J2", "J input of flip-flop 2."),
          P("SET2", 7, "sig_in", "SET2", "Set of flip-flop 2. HIGH sets it; does not need the clock."),
          P("VSS", 8, "gnd", "VSS", "Ground (negative supply)."),
          P("SET1", 9, "sig_in", "SET1", "Set of flip-flop 1. HIGH sets it; does not need the clock."),
          P("J1", 10, "sig_in", "J1", "J input of flip-flop 1."),
          P("K1", 11, "sig_in", "K1", "K input of flip-flop 1."),
          P("RST1", 12, "sig_in", "RESET1", "Reset of flip-flop 1. HIGH resets it; does not need the clock."),
          P("CLK1", 13, "sig_in", "CLOCK1", "Clock of flip-flop 1."),
          P("Q1N", 14, "sig_out", "Q1 (inverted)", "Inverted output of flip-flop 1.", drives_v="vcc"),
          P("Q1", 15, "sig_out", "Q1", "Output of flip-flop 1.", drives_v="vcc"),
          P("VDD", 16, "power", "VDD", "Supply, 3 to 18 V. Put a 100 nF capacitor from here to VSS, close to the chip.", accepts=[3.0, 18.0])],
         "CD4027B", "TI", "Two JK flip-flops with independent set and reset inputs.",
         [["Supply", "3 to 18 V"], ["Clock", "positive-going edge"], ["Set and reset", "active HIGH, independent of the clock"], ["Package", "DIP-16"]],
         ["From the Device Functional Modes table: J=1, K=0 sets Q on the rising clock edge; J=0, K=1 resets it; J=K=0 holds it. The table does not list J=K=1 as a toggle, so do not rely on it.",
          "Set and reset work HIGH and do not wait for the clock: keep them LOW (tie to VSS) when you only want the clock to act.",
          "Unused J, K, set and reset inputs must be tied to VSS or VDD, never left open."],
         S("TI CD4027B datasheet (PDF)", TI + "cd4027b.pdf", "pin functions table, device functional modes table, supply range"),
         "Store a bit with JK inputs", "jk_cd4027b", """
// CD4027B JK flip-flop 1 used as a set/reset bit.
// Wiring: J1 (pin 10) -> D2, K1 (pin 11) -> D3, CLOCK1 (pin 13) -> D4, Q1 (pin 15) -> D5 (read),
//         SET1 (pin 9) and RESET1 (pin 12) -> GND, channel 2 inputs (pins 3, 4, 5, 6, 7) -> GND,
//         VDD (pin 16) -> 5V, VSS (pin 8) -> GND.
// Rule from the datasheet table: J=1,K=0 sets Q on the rising edge; J=0,K=1 resets Q; J=K=0 holds Q.

const int J_PIN = 2;
const int K_PIN = 3;
const int CLK_PIN = 4;
const int Q_PIN = 5;

void clockOnce() {
  digitalWrite(CLK_PIN, LOW);
  delayMicroseconds(10);
  digitalWrite(CLK_PIN, HIGH);           // positive-going edge takes J/K
  delayMicroseconds(10);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  pinMode(J_PIN, OUTPUT);
  pinMode(K_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(J_PIN, HIGH); digitalWrite(K_PIN, LOW);   // set
  clockOnce();
  Serial.print("after J=1,K=0 clock: Q=");
  Serial.println(digitalRead(Q_PIN));                     // expect 1
  delay(500);

  digitalWrite(J_PIN, LOW); digitalWrite(K_PIN, HIGH);   // reset
  clockOnce();
  Serial.print("after J=0,K=1 clock: Q=");
  Serial.println(digitalRead(Q_PIN));                     // expect 0
  delay(500);
}
""", wiring=[W("J1", "D2"), W("K1", "D3"), W("CLK1", "D4"), W("Q1", "D5"),
             W("SET1", "GND_1", tie=True), W("RST1", "GND_1", tie=True),
             W("CLK2", "GND_1", tie=True), W("J2", "GND_1", tie=True), W("K2", "GND_1", tie=True),
             W("RST2", "GND_1", tie=True), W("SET2", "GND_1", tie=True),
             W("VDD", "5V"), W("VSS", "GND_2")])

print("chips_6 batch written")
