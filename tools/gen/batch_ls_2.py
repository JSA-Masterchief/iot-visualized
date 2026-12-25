"""Batch ls_2 (ti-74ls): more 74LS (bipolar TTL, 5 V only) logic in DIP packages.

Pin order was read from the TI datasheet pin drawings (top view, pin 1 at the notch) and the
recommended operating conditions (VIH, VIL, IOH, IOL, VCC) from the same datasheets. Downloaded from
https://www.ti.com/lit/ds/symlink/<part>.pdf. Scanned pages were rendered with PyMuPDF and read by eye.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm row spacing)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
SUPPLY = "4.75 to 5.25 V (SN74LS)"
LS_RULE = "LS inputs float HIGH: an open input reads as 1. Tie unused inputs to GND or 5V on purpose."
OUT_RULE = ("A 74LS output is guaranteed HIGH only down to 2.7 V (VOH min, SN74LS; typical 3.4 V). An Arduino Uno reads HIGH "
            "only above about 3.0 V, so a 74LS output can read as LOW on a weak chip. Check the level before you trust it.")


def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


def meta_for(order, outs, extra=None):
    """Pin metadata from a pin order list. Labels in `outs` are outputs; NC* labels are no-connect pins."""
    d = {}
    for i, lab in enumerate(order, start=1):
        if lab in ("GND", "VCC"):
            continue
        if lab.startswith("NC"):
            d[lab] = ("nc", "NC", f"No internal connection (datasheet pin {i}). Leave it open.")
        elif lab in outs:
            d[lab] = ("sig_out", lab, f"{lab} output, datasheet pin {i}.")
        else:
            d[lab] = ("sig_in", lab, f"{lab} input, datasheet pin {i}.")
    if extra:
        d.update(extra)
    return d


GND_META = ("gnd", "GND", "Ground.")
VCC_META = ("power", "VCC", "Supply, 4.75 to 5.25 V (5 V only: LS parts are not safe on 3.3 V). Put a 100 nF capacitor from here to GND, close to the chip.")


def chip(cid, name, summary, order, meta, label, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch, wiring, vih=True):
    """order: pin labels for pins 1..N. meta: label -> (kind, name, text)."""
    n = len(order)
    pins = []
    for i, lab in enumerate(order, start=1):
        if lab == "GND":
            kind, nm, tx = GND_META
        elif lab == "VCC":
            kind, nm, tx = VCC_META
        else:
            kind, nm, tx = meta[lab]
        if kind == "power":
            p = pin(lab, nm, "power", tx, [f"pin {i}", "4.75-5.25 V"], accepts=[4.75, 5.25])
        elif kind == "gnd":
            p = pin(lab, nm, "gnd", tx, [f"pin {i}"])
        elif kind == "sig_in":
            extra = {"min_high_v": 2.0} if vih else {}
            p = pin(lab, nm, "sig_in", tx, [f"pin {i}"], **extra)
        elif kind == "sig_out":
            p = pin(lab, nm, "sig_out", tx, [f"pin {i}"], drives_v="vcc")
        elif kind == "nc":
            p = pin(lab, nm, "nc", tx, [f"pin {i}"])
        else:
            raise ValueError(kind)
        pins.append(p)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(
        name=name, category="ic", summary=summary, interfaces=["Logic"],
        camera=[14, 26, 30] if n <= 16 else [18, 34, 36],
        specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
        model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                     "Pin names and numbering follow the TI datasheet's pin drawing (top view, pin 1 at the notch)."),
        sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers, recommended operating conditions, function" + (", switching characteristics (max clock)" if any(k.startswith(("Max clock", "Count frequency", "Shift clock")) for k, _ in specs) else "")),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", order, label, "TI"), data, sketch_name, sketch)


STD_SPECS = lambda pkg, extra: [["Supply", SUPPLY]] + extra + [["Package", pkg]]


def tt_sketch(title, ins, out, how):
    """Generic truth table: drives the inputs in `ins` (first listed is the MSB) and prints the output pin."""
    n = len(ins)
    arr = ", ".join(str(p) for p in ins)
    return f"""
// {title}: step through every input combination and print the output.
// Wiring: inputs on D{', D'.join(str(p) for p in ins)}, output on D{out}, VCC -> 5V, GND -> GND.
// {how}

const int IN[{n}] = {{{arr}}};
const int OUT = {out};

void setup() {{
  Serial.begin(9600);
  for (int i = 0; i < {n}; i++) pinMode(IN[i], OUTPUT);
  pinMode(OUT, INPUT);
}}

void loop() {{
  for (int v = 0; v < {1 << n}; v++) {{
    for (int i = 0; i < {n}; i++) {{
      digitalWrite(IN[i], (v >> ({n - 1} - i)) & 1);
    }}
    delay(5);
    for (int i = 0; i < {n}; i++) {{
      Serial.print(String((v >> ({n - 1} - i)) & 1));
    }}
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }}
  Serial.println();
  delay(2000);
}}
"""


# ----------------------------------------------------------------- 2-input gates, 14 pins
ORDER_QUAD_2IN_A = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"]
ORDER_QUAD_2IN_B = ["1Y", "1A", "1B", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4A", "4B", "4Y", "VCC"]
QUAD_OUTS = ["1Y", "2Y", "3Y", "4Y"]

GATE_SPECS = lambda func, ioh="-0.4 mA": STD_SPECS("DIP-14", [
    ["Gates", "4 x 2-input " + func], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
    ["Output high (IOH max)", ioh], ["Output low (IOL max)", "8 mA"], ["Temperature (SN74LS)", "0 to 70 C"]])

chip("74ls02", "74LS02 quad NOR gate",
     "Four 2-input NOR gates in the 5 V TTL family. The output is HIGH only when both inputs are LOW.",
     ORDER_QUAD_2IN_B, meta_for(ORDER_QUAD_2IN_B, QUAD_OUTS), "SN74LS02",
     "Four bipolar TTL 2-input NOR gates.", GATE_SPECS("NOR"),
     ["Pin 1 is an output (1Y) and pin 14 is VCC. This is the reverse of the 74LS00, where pin 1 is an input. Check the pin number before you wire.",
      LS_RULE, OUT_RULE,
      "Gate 3 and gate 4 pins are not in the order of gate 1 and gate 2 (3A is pin 8 and 3Y is pin 10). Use the drawing."],
     "sn74ls02.pdf", "Print the NOR truth table", "ls2_truth_nor", tt_sketch("74LS02 NOR gate 1", [2, 3], 4,
     "Gate 1: A = pin 2 (1A), B = pin 3 (1B), Y = pin 4 (1Y). Unused inputs are tied to GND."),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)])

chip("74ls08", "74LS08 quad AND gate",
     "Four 2-input AND gates in the 5 V TTL family. The output is HIGH only when both inputs are HIGH.",
     ORDER_QUAD_2IN_A, meta_for(ORDER_QUAD_2IN_A, QUAD_OUTS), "SN74LS08",
     "Four bipolar TTL 2-input AND gates.", GATE_SPECS("AND"),
     ["Gate 3 is wired 3A = pin 9 and 3B = pin 10. The 74LS00 has them the other way round, so do not copy the wiring from a 00.",
      LS_RULE, OUT_RULE,
      "Pins 1 to 7 are the gates 1 and 2 and GND is pin 7. VCC is pin 14."],
     "sn74ls08.pdf", "Print the AND truth table", "ls2_truth_and", tt_sketch("74LS08 AND gate 1", [2, 3], 4,
     "Gate 1: A = pin 1 (1A), B = pin 2 (1B), Y = pin 3 (1Y). This sketch uses D2, D3 and D4 as the wiring."),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)])

chip("74ls32", "74LS32 quad OR gate",
     "Four 2-input OR gates in the 5 V TTL family. The output is HIGH when either input is HIGH.",
     ORDER_QUAD_2IN_A, meta_for(ORDER_QUAD_2IN_A, QUAD_OUTS), "SN74LS32",
     "Four bipolar TTL 2-input OR gates.", GATE_SPECS("OR"),
     ["The output is HIGH when either input is HIGH. Two-input OR is not the same as the 74LS08 AND: a single HIGH input is enough here.",
      LS_RULE, OUT_RULE, "Pins 1 to 7 are the gates 1 and 2 and GND is pin 7. VCC is pin 14."],
     "sn74ls32.pdf", "Print the OR truth table", "ls2_truth_or", tt_sketch("74LS32 OR gate 1", [2, 3], 4,
     "Gate 1: A = pin 1 (1A), B = pin 2 (1B), Y = pin 3 (1Y)."),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)])

chip("74ls86a", "74LS86A quad XOR gate (obsolete)",
     "Four 2-input exclusive-OR gates. The output is HIGH only when the two inputs differ. TI marks the 74LS86A obsolete; the datasheet is still served.",
     ORDER_QUAD_2IN_A, meta_for(ORDER_QUAD_2IN_A, QUAD_OUTS), "SN74LS86A",
     "Four bipolar TTL 2-input XOR gates (TI status: obsolete, no longer available for new designs).", GATE_SPECS("XOR", "-400 uA"),
     ["TI's datasheet is marked OBSOLETE. Use it to learn the part, and pick a current XOR (e.g. 74HC86) for a new build.",
      "XOR output is HIGH when the inputs differ: 0,1 and 1,0 give 1; 0,0 and 1,1 give 0.",
      LS_RULE, OUT_RULE],
     "sn74ls86a.pdf", "Print the XOR truth table", "ls2_truth_xor", tt_sketch("74LS86A XOR gate 1", [2, 3], 4,
     "Gate 1: A = pin 1 (1A), B = pin 2 (1B), Y = pin 3 (1Y)."),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)])

# ----------------------------------------------------------------- 3-input gates, 14 pins
ORDER_TRIPLE = ["1A", "1B", "2A", "2B", "2C", "2Y", "GND", "3Y", "3A", "3B", "3C", "1Y", "1C", "VCC"]
TRIPLE_OUTS = ["1Y", "2Y", "3Y"]
TRIPLE_SPECS = lambda func: STD_SPECS("DIP-14", [
    ["Gates", "3 x 3-input " + func], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
    ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Temperature (SN74LS)", "0 to 70 C"]])

chip("74ls10", "74LS10 triple 3-input NAND gate",
     "Three 3-input NAND gates in the 5 V TTL family. The output is LOW only when all three inputs are HIGH.",
     ORDER_TRIPLE, meta_for(ORDER_TRIPLE, TRIPLE_OUTS), "SN74LS10",
     "Three bipolar TTL 3-input NAND gates.", TRIPLE_SPECS("NAND"),
     ["Pin 12 is 1Y and pin 13 is 1C. Gate 1 uses pins 1, 2 and 13 for its inputs, so the 1C pin is not next to the 1Y pin.",
      LS_RULE, OUT_RULE, "Unused inputs must be tied, or they float HIGH and the gate acts as a 2-input NAND."],
     "sn74ls10.pdf", "Print the 3-input NAND truth table", "ls2_truth_nand3", tt_sketch("74LS10 NAND gate 1", [2, 3, 4], 5,
     "Gate 1: A = pin 1 (1A), B = pin 2 (1B), C = pin 13 (1C), Y = pin 12 (1Y). Wired to D2, D3, D4 (inputs) and D5 (output)."),
     [W("1A", "D2"), W("1B", "D3"), W("1C", "D4"), W("1Y", "D5"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("2C", "GND_1", True),
      W("3A", "GND_1", True), W("3B", "GND_1", True), W("3C", "GND_1", True)])

chip("74ls27", "74LS27 triple 3-input NOR gate",
     "Three 3-input NOR gates in the 5 V TTL family. The output is HIGH only when all three inputs are LOW.",
     ORDER_TRIPLE, meta_for(ORDER_TRIPLE, TRIPLE_OUTS), "SN74LS27",
     "Three bipolar TTL 3-input NOR gates.", TRIPLE_SPECS("NOR"),
     ["Pin 12 is 1Y and pin 13 is 1C, the same as the 74LS10. Gate 1 uses 1A, 1B and 1C.",
      LS_RULE, OUT_RULE, "A NOR output goes LOW as soon as any input goes HIGH. Tie unused inputs LOW."],
     "sn74ls27.pdf", "Print the 3-input NOR truth table", "ls2_truth_nor3", tt_sketch("74LS27 NOR gate 1", [2, 3, 4], 5,
     "Gate 1: A = pin 1 (1A), B = pin 2 (1B), C = pin 13 (1C), Y = pin 12 (1Y). Wired as in the 74LS10 batch."),
     [W("1A", "D2"), W("1B", "D3"), W("1C", "D4"), W("1Y", "D5"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("2C", "GND_1", True),
      W("3A", "GND_1", True), W("3B", "GND_1", True), W("3C", "GND_1", True)])

# ----------------------------------------------------------------- dual 4-input NAND, 14 pins
ORDER_20 = ["1A", "1B", "NC3", "1C", "1D", "1Y", "GND", "2Y", "2A", "2B", "NC11", "2C", "2D", "VCC"]
chip("74ls20", "74LS20 dual 4-input NAND gate",
     "Two 4-input NAND gates in the 5 V TTL family. The output is LOW only when all four inputs of that gate are HIGH.",
     ORDER_20, meta_for(ORDER_20, ["1Y", "2Y"]), "SN74LS20",
     "Two bipolar TTL 4-input NAND gates.",
     STD_SPECS("DIP-14", [["Gates", "2 x 4-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Temperature (SN74LS)", "0 to 70 C"]]),
     ["Pins 3 and 11 are not connected inside the chip. Do not use them as inputs.",
      "Each gate has four inputs: gate 1 is 1A, 1B, 1C, 1D (pins 1, 2, 4, 5). Gate 2 is 2A, 2B, 2C, 2D (pins 9, 10, 12, 13).",
      LS_RULE, OUT_RULE],
     "sn74ls20.pdf", "Print the 4-input NAND truth table", "ls2_truth_nand4", tt_sketch("74LS20 NAND gate 1", [2, 3, 4, 5], 6,
     "Gate 1: A = pin 1 (1A), B = pin 2 (1B), C = pin 4 (1C), D = pin 5 (1D), Y = pin 6 (1Y). Only 16 combinations."),
     [W("1A", "D2"), W("1B", "D3"), W("1C", "D4"), W("1D", "D5"), W("1Y", "D6"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("2C", "GND_1", True), W("2D", "GND_1", True)])

# ----------------------------------------------------------------- 74LS139A dual 2-to-4 decoder, 16 pins
ORDER_139 = ["1G", "1A", "1B", "1Y0", "1Y1", "1Y2", "1Y3", "GND", "2Y3", "2Y2", "2Y1", "2Y0", "2B", "2A", "2G", "VCC"]
OUTS_139 = ["1Y0", "1Y1", "1Y2", "1Y3", "2Y0", "2Y1", "2Y2", "2Y3"]
META_139 = meta_for(ORDER_139, OUTS_139, {
    "1G": ("sig_in", "1G", "Enable 1, active LOW (datasheet pin 1). Tie HIGH to disable the decoder."),
    "2G": ("sig_in", "2G", "Enable 2, active LOW (datasheet pin 15). Tie HIGH to disable the decoder."),
})
chip("74ls139a", "74LS139A dual 2-to-4 decoder",
     "Two independent 2-line to 4-line decoders. Each has an active-LOW enable and two select inputs. The selected output goes LOW.",
     ORDER_139, META_139, "SN74LS139A",
     "Two bipolar TTL 2-to-4 line decoders with active-LOW enables and active-LOW outputs.",
     STD_SPECS("DIP-16", [["Decoders", "2 x 2-to-4, active-LOW outputs"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Temperature (SN74LS)", "0 to 70 C"]]),
     ["The outputs are active LOW: the chosen output goes to 0 and the other three stay at 1. Read the output as an inverted signal.",
      "The enable 1G (pin 1) and 2G (pin 15) are active LOW. A HIGH enable turns the whole decoder off, with all outputs HIGH.",
      "Select input A is the low bit (pin 2 for decoder 1, pin 14 for decoder 2). B is the high bit.",
      LS_RULE, OUT_RULE],
     "sn74ls139a.pdf", "Walk the 2-to-4 decoder", "ls2_dec139", """
// 74LS139A decoder 1: enable 1G on D2 (LOW = on), select A on D3 (low bit), select B on D4 (high bit).
// Outputs 1Y0..1Y3 are on D5..D8 and are active LOW.
// Wiring: 1G -> D2, 1A -> D3, 1B -> D4, 1Y0 -> D5, 1Y1 -> D6, 1Y2 -> D7, 1Y3 -> D8,
// 2G tied to 5V (decoder 2 off), 2A and 2B tied to GND, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  for (int p = 5; p <= 8; p++) pinMode(p, INPUT);
  digitalWrite(2, LOW);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(3, sel & 1);
    digitalWrite(4, (sel >> 1) & 1);
    delay(5);
    Serial.print("select="); Serial.print(sel);
    Serial.print("  outputs(0..3)=");
    for (int p = 5; p <= 8; p++) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
""", [W("1G", "D2"), W("1A", "D3"), W("1B", "D4"), W("1Y0", "D5"), W("1Y1", "D6"), W("1Y2", "D7"), W("1Y3", "D8"),
      W("2G", "5V", True), W("2A", "GND_1", True), W("2B", "GND_1", True), W("VCC", "5V"), W("GND", "GND_1")])

# ----------------------------------------------------------------- 74LS153 dual 4-to-1 mux, 16 pins
ORDER_153 = ["1G", "B", "1C3", "1C2", "1C1", "1C0", "1Y", "GND", "2Y", "2C0", "2C1", "2C2", "2C3", "A", "2G", "VCC"]
chip("74ls153", "74LS153 dual 4-to-1 multiplexer",
     "Two 4-input data selectors in one package. A and B pick one of four data inputs, and an active-LOW strobe enables each half.",
     ORDER_153, meta_for(ORDER_153, ["1Y", "2Y"], {
         "1G": ("sig_in", "1G", "Strobe 1, active LOW (datasheet pin 1). HIGH forces 1Y to 0."),
         "2G": ("sig_in", "2G", "Strobe 2, active LOW (datasheet pin 15). HIGH forces 2Y to 0."),
         "A": ("sig_in", "A", "Select A, the low bit, shared by both halves (datasheet pin 14)."),
         "B": ("sig_in", "B", "Select B, the high bit, shared by both halves (datasheet pin 2)."),
     }), "SN74LS153",
     "Two bipolar TTL 4-to-1 data selectors with shared select inputs and separate active-LOW strobes.",
     STD_SPECS("DIP-16", [["Data selectors", "2 x 4-to-1"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Temperature (SN74LS)", "0 to 70 C"]]),
     ["Select A and B are shared by both halves. Strobes 1G (pin 1) and 2G (pin 15) are active LOW.",
      "Pin 14 is A and pin 2 is B. The 74LS157 has a different pin order, so do not copy this wiring to it.",
      "The strobe must be LOW to pass data. A HIGH strobe forces the output LOW, not HIGH.",
      LS_RULE, OUT_RULE],
     "sn74ls153.pdf", "Select one of four data bits", "ls2_mux153", """
// 74LS153, first half: data on 1C0..1C3, select on A (low bit) and B (high bit), strobe 1G active LOW.
// Wiring: 1C0 -> D4, 1C1 -> D5, 1C2 -> D6, 1C3 -> D7, A -> D2, B -> D3, 1G -> D9 (held LOW = enabled),
// 1Y -> D8. Second half: 2G tied to 5V (off), 2C0..2C3 tied to GND.
// The data is fixed at 1,0,1,0 (1C0=1, 1C1=0, 1C2=1, 1C3=0) and the select walks 0..3.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT); pinMode(3, OUTPUT);
  pinMode(4, OUTPUT); pinMode(5, OUTPUT); pinMode(6, OUTPUT); pinMode(7, OUTPUT);
  pinMode(9, OUTPUT);
  digitalWrite(9, LOW);   // strobe 1G active: data passes
  pinMode(8, INPUT);
  digitalWrite(4, HIGH); digitalWrite(5, LOW); digitalWrite(6, HIGH); digitalWrite(7, LOW);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(2, sel & 1);
    digitalWrite(3, (sel >> 1) & 1);
    delay(5);
    Serial.print("sel="); Serial.print(sel);
    Serial.print(" -> 1Y="); Serial.println(digitalRead(8));
  }
  Serial.println();
  delay(2000);
}
""", [W("1G", "D9"), W("1C0", "D4"), W("1C1", "D5"), W("1C2", "D6"), W("1C3", "D7"),
      W("A", "D2"), W("B", "D3"), W("1Y", "D8"), W("2G", "5V", True),
      W("2C0", "GND_1", True), W("2C1", "GND_1", True), W("2C2", "GND_1", True), W("2C3", "GND_1", True),
      W("VCC", "5V"), W("GND", "GND_1")])

# ----------------------------------------------------------------- 74LS157 quad 2-to-1 mux, 16 pins
ORDER_157 = ["SEL", "1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3B", "3A", "4Y", "4B", "4A", "G", "VCC"]
chip("74ls157", "74LS157 quad 2-to-1 multiplexer",
     "Four 2-input data selectors sharing one select line and one active-LOW strobe. Each output follows A or B.",
     ORDER_157, meta_for(ORDER_157, ["1Y", "2Y", "3Y", "4Y"], {
         "SEL": ("sig_in", "SEL", "Select (A/B bar on the datasheet, pin 1). LOW passes the A inputs, HIGH passes the B inputs."),
         "G": ("sig_in", "G", "Strobe, active LOW (datasheet pin 15). HIGH forces all outputs LOW."),
     }), "SN74LS157",
     "Four bipolar TTL 2-to-1 data selectors with a shared select and a shared active-LOW strobe.",
     STD_SPECS("DIP-16", [["Data selectors", "4 x 2-to-1"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Temperature (SN74LS)", "0 to 70 C"]]),
     ["Pin 1 is the select, not an input. A LOW select picks the A inputs; a HIGH select picks the B inputs.",
      "The strobe (pin 15) is active LOW. A HIGH strobe forces every output LOW.",
      "Pin order differs from the 74LS153: gate 3 is 3B = pin 10 and 3A = pin 11. Check the drawing before wiring.",
      LS_RULE, OUT_RULE],
     "sn74ls157.pdf", "Pick A or B with one select pin", "ls2_mux157", """
// 74LS157, first channel: SEL on D2, strobe G on D3 (LOW = enabled), A on D4, B on D5, output 1Y on D6.
// Wiring: SEL -> D2, G -> D3, 1A -> D4, 1B -> D5, 1Y -> D6, 2A, 2B, 3A, 3B, 4A, 4B -> GND (unused, tie LOW).
// Prints the output for each select value with A = 1 and B = 0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, OUTPUT); pinMode(5, OUTPUT);
  pinMode(6, INPUT);
  digitalWrite(3, LOW);   // strobe enabled
  digitalWrite(4, HIGH);  // A input
  digitalWrite(5, LOW);   // B input
}

void loop() {
  for (int s = 0; s <= 1; s++) {
    digitalWrite(2, s);
    delay(5);
    Serial.print("SEL="); Serial.print(s);
    Serial.print("  1Y="); Serial.println(digitalRead(6));
  }
  Serial.println();
  delay(2000);
}
""", [W("SEL", "D2"), W("G", "D3"), W("1A", "D4"), W("1B", "D5"), W("1Y", "D6"),
      W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)])

# ----------------------------------------------------------------- 74LS42 BCD to decimal, 16 pins
ORDER_42 = ["Y0", "Y1", "Y2", "Y3", "Y4", "Y5", "Y6", "GND", "Y7", "Y8", "Y9", "D", "C", "B", "A", "VCC"]
META_42 = meta_for(ORDER_42, [f"Y{k}" for k in range(10)], {
    "A": ("sig_in", "A", "BCD input A, the least significant bit (datasheet pin 15)."),
    "B": ("sig_in", "B", "BCD input B (datasheet pin 14)."),
    "C": ("sig_in", "C", "BCD input C (datasheet pin 13)."),
    "D": ("sig_in", "D", "BCD input D, the most significant bit (datasheet pin 12)."),
})
chip("74ls42", "74LS42 BCD to decimal decoder",
     "Turns a 4-bit BCD code (0 to 9) into one of ten active-LOW outputs. Codes 10 to 15 turn every output HIGH.",
     ORDER_42, META_42, "SN74LS42",
     "Bipolar TTL BCD-to-decimal decoder with ten active-LOW outputs.",
     STD_SPECS("DIP-16", [["Outputs", "10, active LOW"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Temperature (SN74LS)", "0 to 70 C"]]),
     ["The outputs are active LOW. Output 3 goes LOW for the code 0011. All other outputs stay HIGH.",
      "A is the least significant bit (pin 15) and D is the most significant bit (pin 12). Wire them the other way round and every digit is wrong.",
      "Codes 10 to 15 are invalid. The decoder turns every output HIGH for them, so no LED lights.",
      LS_RULE, OUT_RULE],
     "sn74ls42.pdf", "Show each BCD digit on the outputs", "ls2_bcd42", """
// 74LS42 BCD to decimal. Inputs A (LSB), B, C, D (MSB) on D2..D5. Outputs Y0..Y7 on D6..D13 (active LOW).
// Y8 and Y9 are not read here. Wiring: A -> D2, B -> D3, C -> D4, D -> D5, Y0..Y7 -> D6..D13, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  for (int p = 2; p <= 5; p++) pinMode(p, OUTPUT);
  for (int p = 6; p <= 13; p++) pinMode(p, INPUT);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    digitalWrite(2, digit & 1);
    digitalWrite(3, (digit >> 1) & 1);
    digitalWrite(4, (digit >> 2) & 1);
    digitalWrite(5, (digit >> 3) & 1);
    delay(5);
    int low = -1;
    for (int k = 0; k < 8; k++) {
      if (digitalRead(6 + k) == LOW) low = k;
    }
    Serial.print("BCD "); Serial.print(digit);
    Serial.print(" -> active-LOW output "); Serial.println(low);
  }
  Serial.println();
  delay(2000);
}
""", [W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"),
      W("Y0", "D6"), W("Y1", "D7"), W("Y2", "D8"), W("Y3", "D9"),
      W("Y4", "D10"), W("Y5", "D11"), W("Y6", "D12"), W("Y7", "D13"),
      W("VCC", "5V"), W("GND", "GND_1")])

# ----------------------------------------------------------------- 74LS107A dual JK, 14 pins
ORDER_107 = ["1J", "1QB", "1Q", "1K", "2Q", "2QB", "GND", "2J", "2CLK", "2CLR", "2K", "1CLK", "1CLR", "VCC"]
chip("74ls107a", "74LS107A dual JK flip-flop with clear",
     "Two JK flip-flops that change state on the falling edge of the clock. Each has an active-LOW clear.",
     ORDER_107, meta_for(ORDER_107, ["1QB", "1Q", "2Q", "2QB"], {
         "1J": ("sig_in", "1J", "J input, flip-flop 1 (datasheet pin 1)."),
         "1K": ("sig_in", "1K", "K input, flip-flop 1 (datasheet pin 4)."),
         "1CLK": ("sig_in", "1CLK", "Clock, flip-flop 1: the outputs change on the falling edge (datasheet pin 12)."),
         "1CLR": ("sig_in", "1CLR", "Clear, flip-flop 1, active LOW (datasheet pin 13). LOW forces Q to 0."),
         "2J": ("sig_in", "2J", "J input, flip-flop 2 (datasheet pin 8)."),
         "2K": ("sig_in", "2K", "K input, flip-flop 2 (datasheet pin 11)."),
         "2CLK": ("sig_in", "2CLK", "Clock, flip-flop 2: falling edge (datasheet pin 9)."),
         "2CLR": ("sig_in", "2CLR", "Clear, flip-flop 2, active LOW (datasheet pin 10)."),
     }), "SN74LS107A",
     "Two bipolar TTL JK flip-flops with clear. Negative-edge clocked (74LS107A).",
     STD_SPECS("DIP-14", [["Flip-flops", "2 x JK, negative-edge clock"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 30 MHz guaranteed (typ 45 MHz)"]]),
     ["The 74LS107A changes state on the FALLING edge of the clock (HIGH to LOW), not the rising edge. Pulse the clock LOW to step it.",
      "The clear is active LOW: pulling CLR LOW forces Q to 0 no matter what the clock does. Tie it HIGH for normal use.",
      "J and K both HIGH makes the flip-flop toggle on every falling edge. The 74LS107A has no preset.",
      LS_RULE],
     "sn74ls107a.pdf", "Toggle a JK flip-flop", "ls2_jk107", """
// 74LS107A, flip-flop 1 in toggle mode: J = K = HIGH, clock on the falling edge.
// Wiring: 1J -> 5V, 1K -> 5V, 1CLK -> D2, 1CLR -> D3, 1Q -> D4, 1QB unconnected.
// Second flip-flop: 2J, 2K -> GND (hold), 2CLK -> GND, 2CLR -> 5V, outputs unconnected.
// Each falling edge on D2 should flip the output on D4.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, HIGH);
  digitalWrite(3, HIGH);  // clear inactive (HIGH)
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(2, LOW);   // falling edge
    delay(5);
    Serial.print("after falling edge: 1Q="); Serial.println(digitalRead(4));
    digitalWrite(2, HIGH);  // rising edge does nothing here
    delay(5);
  }
  digitalWrite(3, LOW);     // clear: Q forced to 0
  delay(5);
  Serial.print("after clear: 1Q="); Serial.println(digitalRead(4));
  digitalWrite(3, HIGH);
  Serial.println();
  delay(2000);
}
""", [W("1J", "5V", True), W("1K", "5V", True), W("1CLK", "D2"), W("1CLR", "D3"), W("1Q", "D4"),
      W("VCC", "5V"), W("GND", "GND_1"),
      W("2J", "GND_1", True), W("2K", "GND_1", True), W("2CLK", "GND_1", True), W("2CLR", "5V", True)])

# ----------------------------------------------------------------- 74LS74A dual D flip-flop, 14 pins
ORDER_74 = ["1CLR", "1D", "1CLK", "1PRE", "1Q", "1QB", "GND", "2QB", "2Q", "2PRE", "2CLK", "2D", "2CLR", "VCC"]
chip("74ls74a", "74LS74A dual D flip-flop with preset and clear",
     "Two D flip-flops that copy D to Q on the rising edge of the clock. Each has active-LOW preset and clear.",
     ORDER_74, meta_for(ORDER_74, ["1Q", "1QB", "2Q", "2QB"], {
         "1CLR": ("sig_in", "1CLR", "Clear, flip-flop 1, active LOW (datasheet pin 1). LOW forces Q to 0."),
         "1D": ("sig_in", "1D", "Data, flip-flop 1 (datasheet pin 2). Copied to Q on the rising clock edge."),
         "1CLK": ("sig_in", "1CLK", "Clock, flip-flop 1: rising edge (datasheet pin 3)."),
         "1PRE": ("sig_in", "1PRE", "Preset, flip-flop 1, active LOW (datasheet pin 4). LOW forces Q to 1."),
         "2PRE": ("sig_in", "2PRE", "Preset, flip-flop 2, active LOW (datasheet pin 10)."),
         "2CLK": ("sig_in", "2CLK", "Clock, flip-flop 2: rising edge (datasheet pin 11)."),
         "2D": ("sig_in", "2D", "Data, flip-flop 2 (datasheet pin 12)."),
         "2CLR": ("sig_in", "2CLR", "Clear, flip-flop 2, active LOW (datasheet pin 13)."),
     }), "SN74LS74A",
     "Two bipolar TTL positive-edge D flip-flops with preset and clear.",
     STD_SPECS("DIP-14", [["Flip-flops", "2 x D, positive-edge clock"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 15 MHz guaranteed (typ 25 MHz)"]]),
     ["Q changes only on the RISING clock edge (LOW to HIGH). Data changes while the clock is steady do not show on Q.",
      "Preset and clear are active LOW. Tie them HIGH for normal use: a floating preset or clear makes the output unpredictable.",
      "Pin 1 is the clear of flip-flop 1 and pin 4 is its preset. Pin 6 is the complement of 1Q.",
      LS_RULE],
     "sn74ls74a.pdf", "Store one bit on the rising edge", "ls2_dff74", """
// 74LS74A, flip-flop 1: D on D2, clock on D3, Q on D4. Preset and clear are tied inactive (HIGH).
// Wiring: 1CLR -> 5V, 1D -> D2, 1CLK -> D3, 1PRE -> 5V, 1Q -> D4, 1QB unconnected.
// Second flip-flop: 2CLR, 2PRE -> 5V, 2CLK, 2D -> GND, outputs unconnected.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, LOW);
}

void pulse() {
  digitalWrite(3, HIGH);  // rising edge
  delay(5);
  digitalWrite(3, LOW);
  delay(5);
}

void loop() {
  digitalWrite(2, HIGH);
  pulse();
  Serial.print("D=1 after rising edge: Q="); Serial.println(digitalRead(4));
  digitalWrite(2, LOW);
  pulse();
  Serial.print("D=0 after rising edge: Q="); Serial.println(digitalRead(4));
  Serial.println();
  delay(1500);
}
""", [W("1CLR", "5V", True), W("1D", "D2"), W("1CLK", "D3"), W("1PRE", "5V", True), W("1Q", "D4"),
      W("VCC", "5V"), W("GND", "GND_1"),
      W("2CLR", "5V", True), W("2PRE", "5V", True), W("2CLK", "GND_1", True), W("2D", "GND_1", True)])
