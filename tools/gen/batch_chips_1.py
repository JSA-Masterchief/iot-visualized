"""Batch chips_1: 74HC logic in DIP packages.
Every pin number was read from the TI datasheet's pin table or pin drawing (TI symlink PDFs, N/PDIP package);
supply ranges and output drive come from the same datasheets. Package geometry: KiCad Package_DIP footprints."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def chip(cid, name, summary, pins, label, inside, specs, gotchas, src, code_title, sketch_name, sketch,
         wiring=None, interfaces=("Logic",)):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30] if n <= 16 else [18, 34, 36],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             "Pin names and numbering follow the TI datasheet (N/PDIP package)."),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0)
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, "TI"), data, sketch_name, sketch)


def I(pid, n, text, name=None):
    return pin(pid, name or pid, "sig_in", text, [f"pin {n}"])


def O(pid, n, text, name=None):
    return pin(pid, name or pid, "sig_out", text, [f"pin {n}"], drives_v="vcc")


def GND(n):
    return pin("GND", "GND", "gnd", "Ground.", [f"pin {n}"])


def VCC(n):
    return pin("VCC", "VCC", "power", "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.", [f"pin {n}", "2-6 V"], accepts=[2.0, 6.0])


def NC(pid, n):
    return pin(pid, "NC", "nc", "Not connected inside the chip. Leave it unconnected.", [f"pin {n}"])


def gate_pins(layout, kind_word):
    """layout: list of pin labels in pin-number order; 'GND'/'VCC'/'NC' are special."""
    out, ncs = [], 0
    for k, lab in enumerate(layout, start=1):
        if lab == "GND":
            out.append(GND(k))
        elif lab == "VCC":
            out.append(VCC(k))
        elif lab == "NC":
            ncs += 1
            out.append(NC(f"NC{ncs}", k))
        elif lab.endswith("Y"):
            out.append(O(lab, k, f"Output of {kind_word} gate {lab[0]}."))
        else:
            out.append(I(lab, k, f"Input {lab[1:]} of {kind_word} gate {lab[0]}. Tie unused inputs to GND or VCC; never leave them floating."))
    return out


def sw(pid, name, n, text):
    return pin(pid, name, "lead", text, [f"pin {n}"])


HC_SPECS = lambda extra, pkg: [["Supply", "2 to 6 V"]] + extra + [["Package", pkg]]
SRC = lambda part_no, used="pinout, supply range, output drive": S(f"TI {part_no.upper()} datasheet (PDF)", TI + f"{part_no}.pdf", used)

TRUTH = """
// Print the truth table of gate 1: inputs driven from {pins_in}, output read on D4.
// Wiring: {wiring_text}, 1Y -> D4, VCC -> 5V, GND -> GND.
// Tie every unused input of the other gates to GND.

const int IN_PINS[] = {{{arr}}};
const int N = sizeof(IN_PINS) / sizeof(IN_PINS[0]);

void setup() {{
  Serial.begin(9600);
  for (int i = 0; i < N; i++) pinMode(IN_PINS[i], OUTPUT);
  pinMode(4, INPUT);
  for (int v = 0; v < (1 << N); v++) {{
    for (int i = 0; i < N; i++) {{
      int bit = (v >> (N - 1 - i)) & 1;
      digitalWrite(IN_PINS[i], bit);
      Serial.print(bit);
      Serial.print(' ');
    }}
    delay(2);
    Serial.print("-> ");
    Serial.println(digitalRead(4));
  }}
}}

void loop() {{}}
"""


def truth(nin):
    ard = [2, 3, 5, 6][:nin]
    names = ["1A", "1B", "1C", "1D"][:nin]
    sk = TRUTH.format(pins_in=", ".join(f"D{a}" for a in ard), wiring_text=", ".join(f"{n} -> D{a}" for n, a in zip(names, ard)),
                      arr=", ".join(str(a) for a in ard))
    wiring = [dict(pin=n, to=f"{UNO}:D{a}") for n, a in zip(names, ard)] + [
        dict(pin="1Y", to=f"{UNO}:D4"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")]
    return sk, wiring


# ------------------------------------------------------------------ simple gates
sk, wr = truth(2)
chip("74hc02", "74HC02 quad NOR gate", "Four 2-input NOR gates: the output is high only when both inputs are low. Two of them cross-wired make a simple set/reset latch.",
     gate_pins(["1Y", "1A", "1B", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4A", "4B", "4Y", "VCC"], "NOR"),
     "74HC02", "Four CMOS NOR gates.", HC_SPECS([["Gates", "4 x 2-input NOR"], ["Output drive", "4 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["Its pinout is not the 74HC00's: on the 74HC02 the output comes first (pin 1 is 1Y). Swapping one for the other in a socket does not work.",
      "Tie unused inputs to GND or VCC. A floating CMOS input picks up noise and makes the chip draw extra current.",
      "Two NOR gates with each output fed back to the other gate's input form an SR latch: a handy way to remember a button press without a microcontroller."],
     SRC("sn74hc02"), "Print the truth table", "truth_nor", sk, wr)

sk, wr = truth(3)
L3 = ["1A", "1B", "2A", "2B", "2C", "2Y", "GND", "3Y", "3A", "3B", "3C", "1Y", "1C", "VCC"]
chip("74hc10", "74HC10 triple 3-input NAND gate", "Three NAND gates with three inputs each: the output goes low only when all three inputs are high.",
     gate_pins(L3, "NAND"), "74HC10", "Three CMOS 3-input NAND gates.",
     HC_SPECS([["Gates", "3 x 3-input NAND"], ["Output drive", "4 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["Gate 1's third input (1C) is on pin 13 and its output (1Y) on pin 12, across the chip from 1A and 1B. Check the pinout before wiring.",
      "To use it as a 2-input NAND, tie the spare input high (to VCC), not low.",
      "Tie unused inputs to GND or VCC."],
     SRC("sn74hc10"), "Print the truth table", "truth_nand3", sk, wr)

chip("74hc11", "74HC11 triple 3-input AND gate", "Three AND gates with three inputs each: the output is high only when all three inputs are high.",
     gate_pins(L3, "AND"), "74HC11", "Three CMOS 3-input AND gates.",
     HC_SPECS([["Gates", "3 x 3-input AND"], ["Output drive", "4 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["Same pinout as the 74HC10 (NAND) and 74HC27 (NOR); only the marking tells them apart.",
      "To use a gate as a 2-input AND, tie the spare input to VCC.",
      "Gate 1's output (1Y) is pin 12, not pin 3."],
     SRC("sn74hc11"), "Print the truth table", "truth_and3", sk, wr)

chip("74hc27", "74HC27 triple 3-input NOR gate", "Three NOR gates with three inputs each: the output is high only when all three inputs are low.",
     gate_pins(L3, "NOR"), "74HC27", "Three CMOS 3-input NOR gates.",
     HC_SPECS([["Gates", "3 x 3-input NOR"], ["Output drive", "4 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["To use a gate as a 2-input NOR, tie the spare input to GND (tying it high would force the output low).",
      "Same pinout as the 74HC10 and 74HC11.",
      "Tie unused inputs to GND or VCC."],
     SRC("sn74hc27"), "Print the truth table", "truth_nor3", sk, wr)

sk, wr = truth(4)
chip("74hc20", "74HC20 dual 4-input NAND gate", "Two NAND gates with four inputs each: the output goes low only when all four inputs are high. Handy for detecting one 4-bit pattern.",
     gate_pins(["1A", "1B", "NC", "1C", "1D", "1Y", "GND", "2Y", "2A", "2B", "NC", "2C", "2D", "VCC"], "NAND"),
     "74HC20", "Two CMOS 4-input NAND gates.",
     HC_SPECS([["Gates", "2 x 4-input NAND"], ["Output drive", "4 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["Pins 3 and 11 are not connected inside. They are not inputs.",
      "Tie spare inputs high (VCC) so they do not block the gate.",
      "Tie unused inputs to GND or VCC; never leave them floating."],
     SRC("sn74hc20"), "Print the truth table", "truth_nand4", sk, wr)

TRI = """
// One buffer of the {part}: drive 1A from D2 and the enable from D3, read 1Y on D4 with the pull-up on.
// When the buffer is disabled its output floats, so the pull-up makes it read 1 whatever 1A is.
// Wiring: 1A -> D2, 1OE -> D3, 1Y -> D4, VCC -> 5V, GND -> GND

void setup() {{
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT_PULLUP);
  Serial.begin(9600);
}}

void loop() {{
  for (int en = 0; en < 2; en++) {{
    for (int a = 0; a < 2; a++) {{
      digitalWrite(3, en); digitalWrite(2, a); delay(2);
      Serial.print("OE pin = "); Serial.print(en);
      Serial.print({enabled_expr} ? "  (enabled)  " : "  (disabled) ");
      Serial.print("A = "); Serial.print(a);
      Serial.print("  Y = "); Serial.println(digitalRead(4));
    }}
  }}
  Serial.println();
  delay(3000);
}}
"""
TRIW = [dict(pin="1A", to=f"{UNO}:D2"), dict(pin="1OE", to=f"{UNO}:D3"), dict(pin="1Y", to=f"{UNO}:D4"),
        dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")]


def buf_pins(active_low):
    oe_txt = ("Output enable for buffer {k}, active low: low passes A to Y, high lets Y float (high impedance)."
              if active_low else
              "Output enable for buffer {k}, active high: high passes A to Y, low lets Y float (high impedance).")
    lay = [("1OE", 1), ("1A", 2), ("1Y", 3), ("2OE", 4), ("2A", 5), ("2Y", 6), ("GND", 7), ("3Y", 8), ("3A", 9), ("3OE", 10),
           ("4Y", 11), ("4A", 12), ("4OE", 13), ("VCC", 14)]
    out = []
    for lab, n in lay:
        if lab == "GND":
            out.append(GND(n))
        elif lab == "VCC":
            out.append(VCC(n))
        elif lab.endswith("OE"):
            out.append(I(lab, n, oe_txt.format(k=lab[0]), name=f"{lab[0]}OE" + ("(low)" if active_low else "")))
        elif lab.endswith("A"):
            out.append(I(lab, n, f"Data input of buffer {lab[0]}."))
        else:
            out.append(O(lab, n, f"Output of buffer {lab[0]}: follows {lab[0]}A when enabled, floats when disabled. Drives about 6 mA."))
    return out


chip("74hc125", "74HC125 quad tri-state buffer", "Four buffers, each with its own enable that can disconnect the output. Used to share one wire between several drivers, such as a MISO line.",
     buf_pins(True), "74HC125", "Four CMOS buffers with 3-state outputs and separate active-low enables.",
     HC_SPECS([["Buffers", "4, separate enables"], ["Enable", "active low"], ["Output drive", "6 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["The enables are active low: tie an OE pin to GND to keep that buffer always on.",
      "A disabled output floats. If the line must be at a known level then, add a pull-up or pull-down resistor.",
      "The 74HC126 has the same pinout but active-high enables. Check which one you have.",
      "Tie the inputs of unused buffers to GND."],
     SRC("sn74hc125"), "Show the tri-state output", "tristate125",
     TRI.format(part="74HC125", enabled_expr="en == 0"), TRIW)

chip("74hc126", "74HC126 quad tri-state buffer", "Four buffers whose outputs switch off (float) when their enable pin is low. The active-high twin of the 74HC125.",
     buf_pins(False), "74HC126", "Four CMOS buffers with 3-state outputs and separate active-high enables.",
     HC_SPECS([["Buffers", "4, separate enables"], ["Enable", "active high"], ["Output drive", "6 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["The enables are active high: tie an OE pin to VCC to keep that buffer always on.",
      "Same pinout as the 74HC125, opposite enable polarity.",
      "A disabled output floats; add a pull resistor if the line must not drift."],
     SRC("sn74hc126"), "Show the tri-state output", "tristate126",
     TRI.format(part="74HC126", enabled_expr="en == 1"), TRIW)

sk, wr = truth(2)
chip("74hc132", "74HC132 quad Schmitt-trigger NAND", "Four NAND gates with Schmitt-trigger inputs: they switch cleanly even on slow or noisy signals, so they are used to clean up buttons and to build RC oscillators.",
     gate_pins(["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"], "Schmitt NAND"),
     "74HC132", "Four CMOS NAND gates whose inputs have hysteresis: they switch high at one threshold and back low at a lower one.",
     HC_SPECS([["Gates", "4 x 2-input NAND, Schmitt inputs"], ["Hysteresis", "0.9 V typical at 4.5 V"], ["Output drive", "4 mA (datasheet test point, 4.5 V)"]], "DIP-14"),
     ["Same pinout as the 74HC00, so it is a drop-in replacement when inputs are noisy.",
      "One gate, a resistor from output back to input and a capacitor from input to GND make a square-wave oscillator (tie the gate's other input high).",
      "Hysteresis cleans up a slow edge but does not remove mechanical switch bounce on its own; add an RC filter in front for that."],
     SRC("sn74hc132", "pinout, supply range, hysteresis, output drive"), "Print the truth table", "truth_schmitt", sk, wr)

# ------------------------------------------------------------------ decoders and multiplexers
chip("74hc139", "74HC139 dual 2-to-4 decoder", "Two independent decoders: a 2-bit number on A and B pulls exactly one of four outputs low. Used to pick one of four chips with two pins.",
     [I("1G", 1, "Enable of decoder 1, active low. When high, all four 1Y outputs stay high.", "1G (low)"),
      I("1A", 2, "Select bit A (least significant) of decoder 1."), I("1B", 3, "Select bit B of decoder 1."),
      O("1Y0", 4, "Output 0 of decoder 1: low when B A = 0 0 and 1G is low."), O("1Y1", 5, "Output 1 of decoder 1: low when B A = 0 1."),
      O("1Y2", 6, "Output 2 of decoder 1: low when B A = 1 0."), O("1Y3", 7, "Output 3 of decoder 1: low when B A = 1 1."), GND(8),
      O("2Y3", 9, "Output 3 of decoder 2."), O("2Y2", 10, "Output 2 of decoder 2."), O("2Y1", 11, "Output 1 of decoder 2."), O("2Y0", 12, "Output 0 of decoder 2."),
      I("2B", 13, "Select bit B of decoder 2."), I("2A", 14, "Select bit A of decoder 2."),
      I("2G", 15, "Enable of decoder 2, active low.", "2G (low)"), VCC(16)],
     "74HC139", "Two 2-to-4 line decoders with active-low outputs and enables.",
     HC_SPECS([["Function", "2 x 2-to-4 decoder"], ["Outputs", "active low"], ["Output drive", "4 mA at 5 V"]], "DIP-16"),
     ["The outputs are active low: the selected one goes LOW, the other three stay high. That suits chip-select (CS) pins.",
      "Decoder 2's outputs run backwards up the right side (2Y3 is pin 9, 2Y0 is pin 12).",
      "Tie G low to enable a decoder; leaving it floating gives random behaviour."],
     SRC("sn74hc139"), "Walk through the four outputs", "decode139", """
// 74HC139 decoder 1: step A/B through 0-3 and print which output went low.
// Wiring: 1A -> D2, 1B -> D3, 1G -> GND, 1Y0..1Y3 -> D4..D7, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT);
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 4; n++) {
    digitalWrite(2, n & 1); digitalWrite(3, (n >> 1) & 1); delay(2);
    Serial.print("select "); Serial.print(n); Serial.print(" -> Y0..Y3 = ");
    for (int p = 4; p <= 7; p++) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
""", [dict(pin="1A", to=f"{UNO}:D2"), dict(pin="1B", to=f"{UNO}:D3"), dict(pin="1G", to=f"{UNO}:GND_1", tie=True),
      dict(pin="1Y0", to=f"{UNO}:D4"), dict(pin="1Y1", to=f"{UNO}:D5"), dict(pin="1Y2", to=f"{UNO}:D6"), dict(pin="1Y3", to=f"{UNO}:D7"),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

chip("74hc153", "74HC153 dual 4-to-1 multiplexer", "Two 4-input selectors sharing the same select lines: A and B choose which of four inputs appears on each output.",
     [I("1G", 1, "Strobe (enable) of multiplexer 1, active low. When high, 1Y is forced low.", "1G (low)"),
      I("B", 2, "Select bit B (most significant), shared by both multiplexers."),
      I("1C3", 3, "Data input 3 of multiplexer 1."), I("1C2", 4, "Data input 2 of multiplexer 1."),
      I("1C1", 5, "Data input 1 of multiplexer 1."), I("1C0", 6, "Data input 0 of multiplexer 1."),
      O("1Y", 7, "Output of multiplexer 1: copies the selected 1C input."), GND(8),
      O("2Y", 9, "Output of multiplexer 2."), I("2C0", 10, "Data input 0 of multiplexer 2."), I("2C1", 11, "Data input 1 of multiplexer 2."),
      I("2C2", 12, "Data input 2 of multiplexer 2."), I("2C3", 13, "Data input 3 of multiplexer 2."),
      I("A", 14, "Select bit A (least significant), shared by both multiplexers."),
      I("2G", 15, "Strobe of multiplexer 2, active low.", "2G (low)"), VCC(16)],
     "74HC153", "Two 4-to-1 digital multiplexers with common select inputs.",
     HC_SPECS([["Function", "2 x 4-to-1 mux, shared select"], ["Output drive", "6 mA at 5 V"]], "DIP-16"),
     ["It is a digital selector: it passes logic levels, not analog voltages. For analog signals use a 4051/4053/4067 analog switch.",
      "The select pins A and B are shared, so both halves always pick the same input number.",
      "Input order on side 1 is reversed: 1C3 is pin 3 and 1C0 is pin 6."],
     SRC("sn74hc153"), "Read four inputs through one pin", "mux153", """
// 74HC153 half 1: select each of the four inputs in turn and read it on D4.
// Wiring: A -> D2, B -> D3, 1G -> GND, 1Y -> D4, 1C0..1C3 -> switches or fixed levels, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 4; ch++) {
    digitalWrite(2, ch & 1); digitalWrite(3, (ch >> 1) & 1); delay(1);
    Serial.print("1C"); Serial.print(ch); Serial.print(" = "); Serial.print(digitalRead(4)); Serial.print("   ");
  }
  Serial.println();
  delay(500);
}
""", [dict(pin="A", to=f"{UNO}:D2"), dict(pin="B", to=f"{UNO}:D3"), dict(pin="1G", to=f"{UNO}:GND_1", tie=True),
      dict(pin="1Y", to=f"{UNO}:D4"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

chip("74hc157", "74HC157 quad 2-to-1 multiplexer", "Four switches that each pick input A or input B, all flipped together by one select pin. Lets four lines come from either of two sources.",
     [I("A_B", 1, "Select: low passes the A inputs to the Y outputs, high passes the B inputs.", "A/B"),
      I("1A", 2, "Input A of channel 1."), I("1B", 3, "Input B of channel 1."), O("1Y", 4, "Output of channel 1."),
      I("2A", 5, "Input A of channel 2."), I("2B", 6, "Input B of channel 2."), O("2Y", 7, "Output of channel 2."), GND(8),
      O("3Y", 9, "Output of channel 3."), I("3B", 10, "Input B of channel 3."), I("3A", 11, "Input A of channel 3."),
      O("4Y", 12, "Output of channel 4."), I("4B", 13, "Input B of channel 4."), I("4A", 14, "Input A of channel 4."),
      I("G", 15, "Strobe, active low. When high, every Y output is forced low.", "G (low)"), VCC(16)],
     "74HC157", "Four 2-to-1 data selectors with one shared select and one shared strobe.",
     HC_SPECS([["Function", "4 x 2-to-1 mux"], ["Output drive", "6 mA at 5 V"]], "DIP-16"),
     ["Tie G (pin 15) low, or every output stays low no matter what you select.",
      "On channels 3 and 4 the B input comes before the A input in pin order.",
      "It is a logic selector, not an analog switch."],
     SRC("sn74hc157"), "Switch between two inputs", "mux157", """
// 74HC157 channel 1: 1A is tied low, 1B tied high, so 1Y shows which input is selected.
// Wiring: A/B -> D2, G -> GND, 1A -> GND, 1B -> 5V, 1Y -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(2, LOW);  delay(1); Serial.print("select A -> Y = "); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH); delay(1); Serial.print("select B -> Y = "); Serial.println(digitalRead(4));
  delay(1000);
}
""", [dict(pin="A_B", to=f"{UNO}:D2"), dict(pin="G", to=f"{UNO}:GND_1", tie=True), dict(pin="1A", to=f"{UNO}:GND_2", tie=True),
      dict(pin="1B", to=f"{UNO}:5V", tie=True), dict(pin="1Y", to=f"{UNO}:D4"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_3")])

# ------------------------------------------------------------------ counters and registers
COUNT_SKETCH = """
// {part}: pulse the clock from D2 and print the 4-bit count read back on D4..D7.
// Wiring: {wiring_text}, VCC -> 5V, GND -> GND

void setup() {{
  pinMode(2, OUTPUT);{extra_setup}
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  Serial.begin(9600);
}}

void loop() {{
  digitalWrite(2, {idle}); delayMicroseconds(5);
  digitalWrite(2, {active}); delayMicroseconds(5);   // the counting edge
  digitalWrite(2, {idle});
  int n = 0;
  for (int b = 0; b < 4; b++) n |= digitalRead(4 + b) << b;
  Serial.println(n);
  delay(400);
}}
"""

chip("74hc161", "74HC161 4-bit synchronous counter", "A presettable 4-bit binary counter (0-15) with carry out for chaining. All outputs change together on the clock edge.",
     [I("CLR", 1, "Clear, active low and asynchronous: low forces all outputs to 0 at once. Tie to VCC normally.", "CLR (low)"),
      I("CLK", 2, "Clock: the count advances on the rising edge."),
      I("A", 3, "Preset data bit A (least significant), loaded when LOAD is low on a clock edge."),
      I("B", 4, "Preset data bit B."), I("C", 5, "Preset data bit C."), I("D", 6, "Preset data bit D (most significant)."),
      I("ENP", 7, "Count enable P. Both ENP and ENT must be high to count."), GND(8),
      I("LOAD", 9, "Load, active low and synchronous: low copies A-D into the counter on the next clock edge.", "LOAD (low)"),
      I("ENT", 10, "Count enable T. Also enables the ripple carry output; chain it from the previous counter's RCO."),
      O("QD", 11, "Count bit D (most significant, worth 8)."), O("QC", 12, "Count bit C (worth 4)."),
      O("QB", 13, "Count bit B (worth 2)."), O("QA", 14, "Count bit A (least significant, worth 1)."),
      O("RCO", 15, "Ripple carry out: high while the count is 15 and ENT is high. Feed it to the next counter's ENT."), VCC(16)],
     "74HC161", "Four flip-flops with look-ahead carry logic, clocked together (synchronous).",
     HC_SPECS([["Count", "0-15 binary, synchronous"], ["Clear", "asynchronous, active low"], ["Output drive", "4 mA at 5 V"]], "DIP-16"),
     ["Both ENP and ENT must be high or it will not count.",
      "CLR acts immediately; LOAD waits for the next clock edge. The 74HC163 is the same chip with a clear that also waits for the clock.",
      "The outputs are in reverse order on the right side: QA is pin 14, QD is pin 11.",
      "A noisy or bouncing clock (for example a push button) counts many times per press."],
     SRC("sn74hc161", "pinout, supply range, clear/load behaviour, output drive"), "Count clock pulses", "count161",
     COUNT_SKETCH.format(part="74HC161", wiring_text="CLK -> D2, QA..QD -> D4..D7, CLR, LOAD, ENP, ENT -> 5V",
                         extra_setup="", idle="LOW", active="HIGH"),
     [dict(pin="CLK", to=f"{UNO}:D2"), dict(pin="QA", to=f"{UNO}:D4"), dict(pin="QB", to=f"{UNO}:D5"), dict(pin="QC", to=f"{UNO}:D6"),
      dict(pin="QD", to=f"{UNO}:D7"), dict(pin="CLR", to=f"{UNO}:5V", tie=True), dict(pin="LOAD", to=f"{UNO}:5V", tie=True),
      dict(pin="ENP", to=f"{UNO}:5V", tie=True), dict(pin="ENT", to=f"{UNO}:5V", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])

chip("74hc193", "74HC193 4-bit up/down counter", "A 4-bit binary counter with separate count-up and count-down clock pins, presettable, with carry and borrow outputs for chaining.",
     [I("B", 1, "Preset data bit B."), O("QB", 2, "Count bit B (worth 2)."), O("QA", 3, "Count bit A (least significant)."),
      I("DOWN", 4, "Count-down clock: counts down on a rising edge while UP is held high."),
      I("UP", 5, "Count-up clock: counts up on a rising edge while DOWN is held high."),
      O("QC", 6, "Count bit C (worth 4)."), O("QD", 7, "Count bit D (most significant, worth 8)."), GND(8),
      I("D", 9, "Preset data bit D."), I("C", 10, "Preset data bit C."),
      I("LOAD", 11, "Load, active low: low copies A-D to the outputs straight away, without a clock.", "LOAD (low)"),
      O("CO", 12, "Carry out, active low: pulses low while the count is 15 and UP is low. Connect to the next counter's UP.", "CO (low)"),
      O("BO", 13, "Borrow out, active low: pulses low while the count is 0 and DOWN is low. Connect to the next counter's DOWN.", "BO (low)"),
      I("CLR", 14, "Clear, active HIGH: high forces the count to 0. Tie to GND normally."),
      I("A", 15, "Preset data bit A (least significant)."), VCC(16)],
     "74HC193", "Four flip-flops with steering logic for up or down counting, all clocked together.",
     HC_SPECS([["Count", "0-15 binary, up or down"], ["Clear", "active high"], ["Output drive", "4 mA at 5 V"]], "DIP-16"),
     ["CLR is active HIGH here, unlike most 74HC counters. Tie it to GND or the counter is held at 0.",
      "Hold the clock pin you are not using HIGH. The count only moves when one clock pulses while the other stays high.",
      "LOAD is asynchronous: while it is low the outputs just follow A-D."],
     SRC("sn74hc193", "pinout, supply range, up/down/clear/load behaviour"), "Count up and down", "updown193", """
// 74HC193: count up five times, then down five times, printing the 4-bit value.
// Wiring: UP -> D2, DOWN -> D3, QA..QD -> D4..D7, CLR -> GND, LOAD -> 5V, VCC -> 5V, GND -> GND

int readCount() {
  int n = 0;
  for (int b = 0; b < 4; b++) n |= digitalRead(4 + b) << b;
  return n;
}

void pulse(int pin) {
  digitalWrite(pin, LOW); delayMicroseconds(5);
  digitalWrite(pin, HIGH);                 // counts on this rising edge
}

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT);
  digitalWrite(2, HIGH); digitalWrite(3, HIGH);   // both clocks idle high
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 5; i++) { pulse(2); Serial.print("up   -> "); Serial.println(readCount()); delay(300); }
  for (int i = 0; i < 5; i++) { pulse(3); Serial.print("down -> "); Serial.println(readCount()); delay(300); }
}
""", [dict(pin="UP", to=f"{UNO}:D2"), dict(pin="DOWN", to=f"{UNO}:D3"), dict(pin="QA", to=f"{UNO}:D4"), dict(pin="QB", to=f"{UNO}:D5"),
      dict(pin="QC", to=f"{UNO}:D6"), dict(pin="QD", to=f"{UNO}:D7"), dict(pin="CLR", to=f"{UNO}:GND_1", tie=True),
      dict(pin="LOAD", to=f"{UNO}:5V", tie=True), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

chip("74hc393", "74HC393 dual 4-bit binary counter", "Two independent 4-bit ripple counters. Chain them for divide-by-256, or take any output to divide a clock by 2, 4, 8 or 16.",
     [I("1CLK", 1, "Clock of counter 1: counts on the FALLING edge.", "1CLK (falling)"),
      I("1CLR", 2, "Clear of counter 1, active HIGH: high resets it to 0. Tie to GND to count."),
      O("1QA", 3, "Counter 1 bit A (input clock / 2)."), O("1QB", 4, "Counter 1 bit B (/4)."),
      O("1QC", 5, "Counter 1 bit C (/8)."), O("1QD", 6, "Counter 1 bit D (/16). Feed it to 2CLK to chain the counters."), GND(7),
      O("2QD", 8, "Counter 2 bit D."), O("2QC", 9, "Counter 2 bit C."), O("2QB", 10, "Counter 2 bit B."), O("2QA", 11, "Counter 2 bit A."),
      I("2CLR", 12, "Clear of counter 2, active high."), I("2CLK", 13, "Clock of counter 2, falling edge.", "2CLK (falling)"), VCC(14)],
     "74HC393", "Eight toggle flip-flops arranged as two 4-bit ripple counters with clear.",
     HC_SPECS([["Counters", "2 x 4-bit"], ["Clock", "falling edge"], ["Clock frequency", "at least 25 MHz at 4.5 V, guaranteed over -40 to 85 C (SN74HC393 minimum f clock)"], ["Output drive", "4 mA at 5 V"]], "DIP-14"),
     ["It counts on the falling edge, and clear is active HIGH. Both are the opposite of what many people assume.",
      "It is a ripple counter: the bits change one after another a few nanoseconds apart, so decoding the outputs can glitch briefly.",
      "There is no preset or enable; to stop counting, stop the clock or hold CLR high."],
     SRC("sn74hc393", "pinout, supply range, clock edge, clear polarity, clock frequency"), "Count clock pulses", "count393",
     COUNT_SKETCH.format(part="74HC393 counter 1", wiring_text="1CLK -> D2, 1QA..1QD -> D4..D7, 1CLR -> GND",
                         extra_setup="", idle="HIGH", active="LOW"),
     [dict(pin="1CLK", to=f"{UNO}:D2"), dict(pin="1QA", to=f"{UNO}:D4"), dict(pin="1QB", to=f"{UNO}:D5"), dict(pin="1QC", to=f"{UNO}:D6"),
      dict(pin="1QD", to=f"{UNO}:D7"), dict(pin="1CLR", to=f"{UNO}:GND_1", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

Q40 = {1: "Q12", 2: "Q6", 3: "Q5", 4: "Q7", 5: "Q4", 6: "Q3", 7: "Q2", 9: "Q1", 12: "Q9", 13: "Q8", 14: "Q10", 15: "Q11"}
p4040 = []
for n in range(1, 17):
    if n in Q40:
        q = int(Q40[n][1:])
        p4040.append(O(Q40[n], n, f"Stage {q} output: the input clock divided by {2 ** q}."))
    elif n == 8:
        p4040.append(GND(8))
    elif n == 10:
        p4040.append(I("CP", 10, "Clock input: the counter advances on each FALLING edge."))
    elif n == 11:
        p4040.append(I("MR", 11, "Master reset, active HIGH: high clears every stage to 0. Tie to GND to count."))
    else:
        p4040.append(VCC(16))
chip("74hc4040", "74HC4040 12-stage binary counter", "A 12-bit ripple counter: each output is the clock divided by 2, 4, 8 ... up to 4096. Used to slow a fast clock right down.",
     p4040, "74HC4040", "Twelve toggle flip-flops in a chain (a ripple counter) with one reset line.",
     HC_SPECS([["Stages", "12 (divide by up to 4096)"], ["Clock", "falling edge"], ["Reset", "active high"]], "DIP-16"),
     ["The outputs are scattered around the package (Q1 is pin 9, Q12 is pin 1). Follow the pinout, not the order you expect.",
      "MR is active high: leave it floating and the counter may sit at zero.",
      "It is a ripple counter, so the outputs settle one after another; do not decode several bits on a fast clock without care."],
     SRC("cd74hc4040", "pinout, supply range, clock edge, reset behaviour"), "Divide a clock", "count4040",
     COUNT_SKETCH.format(part="74HC4040 (first four stages)", wiring_text="CP -> D2, Q1..Q4 -> D4..D7, MR -> GND",
                         extra_setup="", idle="HIGH", active="LOW"),
     [dict(pin="CP", to=f"{UNO}:D2"), dict(pin="Q1", to=f"{UNO}:D4"), dict(pin="Q2", to=f"{UNO}:D5"), dict(pin="Q3", to=f"{UNO}:D6"),
      dict(pin="Q4", to=f"{UNO}:D7"), dict(pin="MR", to=f"{UNO}:GND_1", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

LATCH_SKETCH = """
// {part}: store the level on D2 into flip-flop 1 with a clock pulse on D3, read {q} back on D4.
// Wiring: {wiring_text}, VCC -> 5V, GND -> GND

void setup() {{
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  digitalWrite(3, LOW);
  Serial.begin(9600);
}}

void store(int v) {{
  digitalWrite(2, v);
  digitalWrite(3, HIGH); delayMicroseconds(5); digitalWrite(3, LOW);   // rising edge captures D
}}

void loop() {{
  store(HIGH); digitalWrite(2, LOW);    // change D afterwards: Q keeps the stored value
  Serial.print("stored 1, D now 0 -> Q = "); Serial.println(digitalRead(4));
  delay(1000);
  store(LOW); digitalWrite(2, HIGH);
  Serial.print("stored 0, D now 1 -> Q = "); Serial.println(digitalRead(4));
  delay(1000);
}}
"""

chip("74hc174", "74HC174 hex D flip-flop", "Six one-bit memories sharing one clock and one clear: on each rising clock edge every Q copies its D input.",
     [I("CLR", 1, "Clear, active low: low forces all six Q outputs low. Tie to VCC normally.", "CLR (low)"),
      O("1Q", 2, "Output of flip-flop 1."), I("1D", 3, "Data input of flip-flop 1."), I("2D", 4, "Data input of flip-flop 2."),
      O("2Q", 5, "Output of flip-flop 2."), I("3D", 6, "Data input of flip-flop 3."), O("3Q", 7, "Output of flip-flop 3."), GND(8),
      I("CLK", 9, "Clock shared by all six flip-flops: they load on the rising edge."),
      O("4Q", 10, "Output of flip-flop 4."), I("4D", 11, "Data input of flip-flop 4."), O("5Q", 12, "Output of flip-flop 5."),
      I("5D", 13, "Data input of flip-flop 5."), I("6D", 14, "Data input of flip-flop 6."), O("6Q", 15, "Output of flip-flop 6."), VCC(16)],
     "74HC174", "Six positive-edge-triggered D flip-flops with a common clock and common clear.",
     HC_SPECS([["Flip-flops", "6, common clock and clear"], ["Output drive", "4 mA at 5 V"]], "DIP-16"),
     ["Only true outputs (Q); for inverted outputs too, use the 74HC175 (four flip-flops).",
      "Tie CLR high. A floating clear can wipe the stored bits at random.",
      "Data must be steady a little before the clock edge (setup time), so change D, then clock."],
     SRC("sn74hc174"), "Store a bit", "store174",
     LATCH_SKETCH.format(part="74HC174", q="1Q", wiring_text="1D -> D2, CLK -> D3, 1Q -> D4, CLR -> 5V"),
     [dict(pin="1D", to=f"{UNO}:D2"), dict(pin="CLK", to=f"{UNO}:D3"), dict(pin="1Q", to=f"{UNO}:D4"), dict(pin="CLR", to=f"{UNO}:5V", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])

chip("74hc175", "74HC175 quad D flip-flop", "Four one-bit memories with both normal and inverted outputs, sharing one clock and one clear.",
     [I("CLR", 1, "Clear, active low: low forces every Q low (and every inverted Q high).", "CLR (low)"),
      O("1Q", 2, "Output of flip-flop 1."), O("1QN", 3, "Inverted output of flip-flop 1.", "1Q (inverted)"),
      I("1D", 4, "Data input of flip-flop 1."), I("2D", 5, "Data input of flip-flop 2."),
      O("2QN", 6, "Inverted output of flip-flop 2.", "2Q (inverted)"), O("2Q", 7, "Output of flip-flop 2."), GND(8),
      I("CLK", 9, "Clock shared by all four flip-flops: they load on the rising edge."),
      O("3Q", 10, "Output of flip-flop 3."), O("3QN", 11, "Inverted output of flip-flop 3.", "3Q (inverted)"),
      I("3D", 12, "Data input of flip-flop 3."), I("4D", 13, "Data input of flip-flop 4."),
      O("4QN", 14, "Inverted output of flip-flop 4.", "4Q (inverted)"), O("4Q", 15, "Output of flip-flop 4."), VCC(16)],
     "74HC175", "Four positive-edge-triggered D flip-flops with complementary outputs, common clock and clear.",
     HC_SPECS([["Flip-flops", "4, Q and inverted Q"], ["Output drive", "4 mA at 5 V"]], "DIP-16"),
     ["Q and inverted Q swap sides between pairs (pin 6 is 2Q inverted, pin 7 is 2Q). Check the pinout.",
      "Tie CLR to VCC in normal use.",
      "Tie unused D inputs to GND."],
     SRC("sn74hc175"), "Store a bit", "store175",
     LATCH_SKETCH.format(part="74HC175", q="1Q", wiring_text="1D -> D2, CLK -> D3, 1Q -> D4, CLR -> 5V"),
     [dict(pin="1D", to=f"{UNO}:D2"), dict(pin="CLK", to=f"{UNO}:D3"), dict(pin="1Q", to=f"{UNO}:D4"), dict(pin="CLR", to=f"{UNO}:5V", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])


def octal_ff(first):
    out = [first,
           O("1Q", 2, "Output of flip-flop 1."), I("1D", 3, "Data input of flip-flop 1."), I("2D", 4, "Data input of flip-flop 2."),
           O("2Q", 5, "Output of flip-flop 2."), O("3Q", 6, "Output of flip-flop 3."), I("3D", 7, "Data input of flip-flop 3."),
           I("4D", 8, "Data input of flip-flop 4."), O("4Q", 9, "Output of flip-flop 4."), GND(10),
           I("CLK", 11, "Clock shared by all eight flip-flops: they load on the rising edge."),
           O("5Q", 12, "Output of flip-flop 5."), I("5D", 13, "Data input of flip-flop 5."), I("6D", 14, "Data input of flip-flop 6."),
           O("6Q", 15, "Output of flip-flop 6."), O("7Q", 16, "Output of flip-flop 7."), I("7D", 17, "Data input of flip-flop 7."),
           I("8D", 18, "Data input of flip-flop 8."), O("8Q", 19, "Output of flip-flop 8."), VCC(20)]
    return out


chip("74hc273", "74HC273 octal D flip-flop with clear", "Eight one-bit memories on one clock: a whole byte is captured on each rising edge and held. It has a clear pin but no output enable.",
     octal_ff(I("CLR", 1, "Clear, active low: low forces all eight Q outputs low. Tie to VCC normally.", "CLR (low)")),
     "74HC273", "Eight positive-edge-triggered D flip-flops with a common clock and clear.",
     HC_SPECS([["Flip-flops", "8 (one byte)"], ["Clear", "active low"], ["Output drive", "4 mA at 5 V"]], "DIP-20"),
     ["Same pinout as the 74HC374 except pin 1: here it is a clear, there it is an output enable. Tying pin 1 the wrong way either clears your data or floats the outputs.",
      "The outputs are always driven; to share a bus use the 74HC374 instead.",
      "Inputs and outputs zig-zag (1Q, 1D, 2D, 2Q ...). Route carefully."],
     SRC("sn74hc273"), "Store a bit", "store273",
     LATCH_SKETCH.format(part="74HC273", q="1Q", wiring_text="1D -> D2, CLK -> D3, 1Q -> D4, CLR -> 5V"),
     [dict(pin="1D", to=f"{UNO}:D2"), dict(pin="CLK", to=f"{UNO}:D3"), dict(pin="1Q", to=f"{UNO}:D4"), dict(pin="CLR", to=f"{UNO}:5V", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])

chip("74hc374", "74HC374 octal D flip-flop, tri-state", "Eight edge-triggered flip-flops whose outputs can be switched off: captures a byte on a clock edge and can release the bus when not selected.",
     octal_ff(I("OE", 1, "Output enable, active low: low drives the outputs, high lets all eight float (stored data is kept).", "OE (low)")),
     "74HC374", "Eight positive-edge-triggered D flip-flops with 3-state outputs.",
     HC_SPECS([["Flip-flops", "8, tri-state outputs"], ["Output drive", "6 mA at 5 V"]], "DIP-20"),
     ["OE only switches the outputs; the flip-flops still load on every clock edge while OE is high.",
      "Edge-triggered, unlike the 74HC373 latch, which is transparent while its enable is high.",
      "Tie OE to GND if you never need the outputs off."],
     SRC("sn74hc374"), "Store a bit", "store374",
     LATCH_SKETCH.format(part="74HC374", q="1Q", wiring_text="1D -> D2, CLK -> D3, 1Q -> D4, OE -> GND"),
     [dict(pin="1D", to=f"{UNO}:D2"), dict(pin="CLK", to=f"{UNO}:D3"), dict(pin="1Q", to=f"{UNO}:D4"), dict(pin="OE", to=f"{UNO}:GND_1", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

L240 = [("1OE", 1), ("1A1", 2), ("2Y4", 3), ("1A2", 4), ("2Y3", 5), ("1A3", 6), ("2Y2", 7), ("1A4", 8), ("2Y1", 9), ("GND", 10),
        ("2A1", 11), ("1Y4", 12), ("2A2", 13), ("1Y3", 14), ("2A3", 15), ("1Y2", 16), ("2A4", 17), ("1Y1", 18), ("2OE", 19), ("VCC", 20)]
p240 = []
for lab, n in L240:
    if lab == "GND":
        p240.append(GND(n))
    elif lab == "VCC":
        p240.append(VCC(n))
    elif lab.endswith("OE"):
        p240.append(I(lab, n, f"Output enable for group {lab[0]}, active low: low drives the four {lab[0]}Y outputs, high lets them float.", f"{lab[0]}OE (low)"))
    elif "A" in lab:
        p240.append(I(lab, n, f"Input {lab[-1]} of buffer group {lab[0]}."))
    else:
        p240.append(O(lab, n, f"Inverted output {lab[-1]} of group {lab[0]}: the opposite of {lab[0]}A{lab[-1]}."))
chip("74hc240", "74HC240 octal inverting buffer, tri-state", "Eight inverting line drivers in two groups of four, each group with its own output enable. The outputs are the opposite of the inputs.",
     p240, "74HC240", "Eight inverting buffers with 3-state outputs, enabled four at a time.",
     HC_SPECS([["Buffers", "8 inverting, 2 enables"], ["Output drive", "6 mA at 5 V"]], "DIP-20"),
     ["It INVERTS. For a non-inverting version with the same pinout use the 74HC244.",
      "The two groups interleave: group 2's outputs sit between group 1's inputs on the left side.",
      "Both enables are active low; tie them to GND to keep the outputs on."],
     SRC("sn74hc240"), "Invert a signal", "invert240", """
// 74HC240: drive 1A1 from D2 and read the inverted 1Y1 on D4.
// Wiring: 1A1 -> D2, 1Y1 -> D4, 1OE -> GND, VCC -> 5V, GND -> GND (tie unused inputs to GND)

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v); delay(2);
    Serial.print("A = "); Serial.print(v); Serial.print("  Y = "); Serial.println(digitalRead(4));
  }
  delay(1000);
}
""", [dict(pin="1A1", to=f"{UNO}:D2"), dict(pin="1Y1", to=f"{UNO}:D4"), dict(pin="1OE", to=f"{UNO}:GND_1", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

# ------------------------------------------------------------------ analog switch and display decoder
chip("74hc4053", "74HC4053 triple 2-channel analog switch", "Three analog single-pole double-throw switches controlled by logic: each common pin connects to its 0 or its 1 pin. Works with audio and analog voltages, both directions.",
     [sw("B1", "B1", 1, "Channel B, position 1: connected to COM B when S1 is high."),
      sw("B0", "B0", 2, "Channel B, position 0: connected to COM B when S1 is low."),
      sw("C1", "C1", 3, "Channel C, position 1: connected to COM C when S2 is high."),
      sw("COMC", "COM C", 4, "Common pin of switch C."),
      sw("C0", "C0", 5, "Channel C, position 0: connected to COM C when S2 is low."),
      I("E", 6, "Enable, active low: high turns all three switches off.", "E (low)"),
      sw("VEE", "VEE", 7, "Negative supply for the switches. Tie to GND for signals between 0 V and VCC, or to a negative rail (VCC - VEE up to 10 V) to pass signals below ground."),
      GND(8),
      I("S2", 9, "Select for switch C: low = C0, high = C1."), I("S1", 10, "Select for switch B: low = B0, high = B1."),
      I("S0", 11, "Select for switch A: low = A0, high = A1."),
      sw("A0", "A0", 12, "Channel A, position 0: connected to COM A when S0 is low."),
      sw("A1", "A1", 13, "Channel A, position 1: connected to COM A when S0 is high."),
      sw("COMA", "COM A", 14, "Common pin of switch A."), sw("COMB", "COM B", 15, "Common pin of switch B."), VCC(16)],
     "74HC4053", "Three CMOS transmission-gate switches with their own select lines and a shared enable.",
     HC_SPECS([["Switches", "3 x SPDT, analog, bidirectional"], ["On resistance", "70 Ohm typical (VCC - VEE = 4.5 V)"], ["VCC - VEE", "up to 10 V"]], "DIP-16"),
     ["Signals must stay between VEE and VCC. Anything outside is clamped by protection diodes and distorted.",
      "With a single 5 V supply, tie VEE (pin 7) to GND; it is easy to leave it floating.",
      "S0 controls switch A, S1 switch B and S2 switch C, even though their pins are far from those channels.",
      "About 70 Ohm in series: fine for signals into high-impedance inputs, not for switching power."],
     SRC("cd74hc4053", "pinout, select mapping, supply ranges, on-resistance"), "Switch an analog input", "switch4053", """
// 74HC4053 switch A: route either A0 or A1 to COM A and measure it on A0 of the Arduino.
// Wiring: S0 -> D2, E -> GND, VEE -> GND, COM A -> A0, A0 pin of chip -> 1.5 V source, A1 pin -> 3.3V, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int s = 0; s < 2; s++) {
    digitalWrite(2, s); delay(5);
    float v = analogRead(A0) * 5.0 / 1023.0;
    Serial.print("S0 = "); Serial.print(s); Serial.print("  COM A = "); Serial.print(v, 2); Serial.println(" V");
  }
  delay(1000);
}
""", [dict(pin="S0", to=f"{UNO}:D2"), dict(pin="E", to=f"{UNO}:GND_1", tie=True), dict(pin="VEE", to=f"{UNO}:GND_2"),
      dict(pin="COMA", to=f"{UNO}:A0"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_3")],
     interfaces=("Analog switch",))

SEG = lambda s, n: pin(s, s, "sig_out", f"Segment {s} output (active high, sources current): through a resistor to segment {s} of a common-cathode display.", [f"pin {n}"], drives_v="vcc")
chip("74hc4511", "74HC4511 BCD to 7-segment decoder", "Turns a 4-bit number (0-9) into the seven segment signals for a common-cathode LED display, with a latch to hold the digit.",
     [I("D1", 1, "BCD input bit 1 (worth 2)."), I("D2", 2, "BCD input bit 2 (worth 4)."),
      I("LT", 3, "Lamp test, active low: low lights all seven segments. Tie to VCC.", "LT (low)"),
      I("BL", 4, "Blanking, active low: low turns all segments off. Tie to VCC, or PWM it to dim.", "BL (low)"),
      I("LE", 5, "Latch enable: low = outputs follow the inputs, high = hold the last digit."),
      I("D3", 6, "BCD input bit 3 (worth 8, most significant)."), I("D0", 7, "BCD input bit 0 (worth 1, least significant)."), GND(8),
      SEG("e", 9), SEG("d", 10), SEG("c", 11), SEG("b", 12), SEG("a", 13), SEG("g", 14), SEG("f", 15), VCC(16)],
     "74HC4511", "A 4-bit latch, a BCD-to-7-segment decoder and seven source drivers.",
     HC_SPECS([["Display", "common cathode, digits 0-9"], ["Segment drive", "sources up to 10 mA at 6 V"], ["Inputs", "BCD 0-9 (10-15 blank)"]], "DIP-16"),
     ["It is for COMMON-CATHODE displays only: the outputs source current. A common-anode display stays dark.",
      "Each segment still needs its own resistor (for example 470 Ohm to 1 kOhm).",
      "The input bits are out of order on the package: D0 is pin 7, D3 is pin 6, D1 and D2 are pins 1 and 2.",
      "Codes 10-15 blank the display rather than showing A-F."],
     SRC("cd74hc4511", "pinout, supply range, output current, latch/blank/lamp-test behaviour"), "Count 0-9 on a display", "count4511", """
// 74HC4511: count 0-9 on a common-cathode 7-segment display.
// Wiring: D0..D3 -> D2..D5, LE -> GND, BL and LT -> 5V, segments a..g -> 680 Ohm -> display, display cathode -> GND

const int BCD[4] = {2, 3, 4, 5};   // D0, D1, D2, D3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD[i], OUTPUT);
}

void loop() {
  for (int n = 0; n < 10; n++) {
    for (int i = 0; i < 4; i++) digitalWrite(BCD[i], (n >> i) & 1);
    delay(700);
  }
}
""", [dict(pin="D0", to=f"{UNO}:D2"), dict(pin="D1", to=f"{UNO}:D3"), dict(pin="D2", to=f"{UNO}:D4"), dict(pin="D3", to=f"{UNO}:D5"),
      dict(pin="LE", to=f"{UNO}:GND_1", tie=True), dict(pin="BL", to=f"{UNO}:5V", tie=True), dict(pin="LT", to=f"{UNO}:5V", tie=True),
      dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")], interfaces=("Display driver",))

print("chips_1 batch written")
