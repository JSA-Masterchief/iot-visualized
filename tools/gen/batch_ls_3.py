"""Batch ls_3 (ls3): more 74LS (bipolar TTL, 5 V only) logic in DIP packages.

Pin numbers were read from the TI datasheet pin drawings (top view, pin 1 at the notch), downloaded from
https://www.ti.com/lit/ds/symlink/<part>.pdf. In these PDFs the drawings are images, so the pages were rendered
with PyMuPDF and read by eye (and cropped at higher zoom where the labels were small). Input thresholds and output
currents come from the SN74LS recommended operating conditions on the page that was read for each part; a part
whose LS table was not read has no input-threshold spec (vih=False) instead of a value borrowed from another family.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm row spacing)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
SUPPLY = "4.75 to 5.25 V (SN74LS)"
LS_RULE = "LS inputs float HIGH: an open input reads as 1. Tie unused inputs to GND or 5V on purpose."
OUT_RULE = ("A 74LS output is guaranteed HIGH only down to 2.7 V (VOH min, SN74LS; typical 3.4 V). An Arduino Uno reads HIGH "
            "only above about 3.0 V, so a 74LS output can read as LOW on a weak chip. Check the level before you trust it.")
OC_RULE = "Open collector: the output can only pull LOW. Without a pull-up resistor to 5 V it never reads HIGH."


def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


def I(name, text):
    return ("sig_in", name, text)


def O(name, text):
    return ("sig_out", name, text)


def NC(text="No internal connection. Leave it open."):
    return ("nc", "NC", text)


GND_META = ("gnd", "GND", "Ground.")
VCC_META = ("power", "VCC", "Supply, 4.75 to 5.25 V (5 V only: LS parts are not safe on 3.3 V). Put a 100 nF capacitor from here to GND, close to the chip.")


def chip(cid, name, summary, order, meta, label, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch,
         wiring, vih=True, model_extra="", outputs_note=""):
    """order: pin labels for pins 1..N (labels must be unique). meta: label -> (kind, name, text).
    vih: inputs carry min_high_v 2 V (the SN74LS VIH min, only when that table was read)."""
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
                     "Pin names and numbering follow the TI datasheet's pin drawing (top view, pin 1 at the notch)." + model_extra),
        sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers, function, recommended operating conditions" + (", switching characteristics (max clock)" if any(k.startswith(("Max clock", "Count frequency", "Shift clock")) for k, _ in specs) else "")),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    if outputs_note:
        data["outputs_note"] = outputs_note
    data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", order, label, "TI"), data, sketch_name, sketch)


TT_TEMPLATE = """
// @TITLE@: step through every input combination and print the output.
// Wiring: inputs on @INPUTS_TXT@, output on D@OUT@, VCC -> 5V, GND -> GND.
// @HOW@

const int IN[@N@] = {@ARR@};
const int OUT = @OUT@;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < @N@; i++) pinMode(IN[i], OUTPUT);
  pinMode(OUT, @MODE@);
}

void loop() {
  for (int v = 0; v < @COMBOS@; v++) {
    for (int i = 0; i < @N@; i++) {
      digitalWrite(IN[i], (v >> (@N1@ - i)) & 1);
    }
    delay(5);
    for (int i = 0; i < @N@; i++) {
      Serial.print((v >> (@N1@ - i)) & 1);
    }
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }
  Serial.println();
  delay(2000);
}
"""


def tt_sketch(title, ins, out, how, pullup=False):
    """Truth table for a gate. ins: Uno pin numbers (first listed is the MSB), out: Uno pin number."""
    n = len(ins)
    s = TT_TEMPLATE
    for key, val in {
        "@TITLE@": title,
        "@INPUTS_TXT@": ", ".join(f"D{p}" for p in ins),
        "@OUT@": str(out),
        "@HOW@": how,
        "@N@": str(n),
        "@ARR@": ", ".join(str(p) for p in ins),
        "@MODE@": "INPUT_PULLUP" if pullup else "INPUT",
        "@COMBOS@": str(1 << n),
        "@N1@": str(n - 1),
    }.items():
        s = s.replace(key, val)
    return s


# ----------------------------------------------------------------- 3-input AND, 14 pins
ORDER_11 = ["1A", "1B", "2A", "2B", "2C", "2Y", "GND", "3Y", "3A", "3B", "3C", "1Y", "1C", "VCC"]
META_11 = {
    "1A": I("1A", "Gate 1 input A (pin 1)."), "1B": I("1B", "Gate 1 input B (pin 2)."),
    "1C": I("1C", "Gate 1 input C (pin 13, not next to 1B)."), "1Y": O("1Y", "Gate 1 output, pin 12: high only when 1A, 1B and 1C are all high."),
    "2A": I("2A", "Gate 2 input A (pin 3)."), "2B": I("2B", "Gate 2 input B (pin 4)."), "2C": I("2C", "Gate 2 input C (pin 5)."),
    "2Y": O("2Y", "Gate 2 output (pin 6)."),
    "3A": I("3A", "Gate 3 input A (pin 9)."), "3B": I("3B", "Gate 3 input B (pin 10)."), "3C": I("3C", "Gate 3 input C (pin 11)."),
    "3Y": O("3Y", "Gate 3 output (pin 8)."),
}
chip("74ls11", "74LS11 triple 3-input AND gate",
     "Three AND gates, each with three inputs, in the 5 V TTL family. The output is HIGH only when all three inputs are HIGH.",
     ORDER_11, META_11, "SN74LS11", "Three bipolar TTL 3-input AND gates.",
     [["Supply", SUPPLY], ["Gates", "3 x 3-input AND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-14"]],
     ["Gate 1's inputs are pins 1, 2 and 13 (1C is pin 13, not pin 3). The output 1Y is pin 12. Check the numbers before you wire.",
      LS_RULE, OUT_RULE,
      "Each gate has three inputs, so a 2-input gate's wiring (for example the 74LS08) does not fit this chip."],
     "sn74ls11.pdf", "Print the 3-input AND truth table", "ls3_tt_and11",
     tt_sketch("74LS11 AND gate 1", [2, 3, 4], 5,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 13 (D4), Y = pin 12 (D5). Unused inputs are tied to GND."),
     [W("1A", "D2"), W("1B", "D3"), W("1C", "D4"), W("1Y", "D5"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("2C", "GND_1", True),
      W("3A", "GND_1", True), W("3B", "GND_1", True), W("3C", "GND_1", True)])

# ----------------------------------------------------------------- dual 4-input AND, 14 pins
ORDER_21 = ["1A", "1B", "NC1", "1C", "1D", "1Y", "GND", "2Y", "2A", "2B", "NC2", "2C", "2D", "VCC"]
META_21 = {
    "1A": I("1A", "Gate 1 input A (pin 1)."), "1B": I("1B", "Gate 1 input B (pin 2)."),
    "1C": I("1C", "Gate 1 input C (pin 4)."), "1D": I("1D", "Gate 1 input D (pin 5)."),
    "1Y": O("1Y", "Gate 1 output (pin 6): high only when all four inputs are high."),
    "2A": I("2A", "Gate 2 input A (pin 9)."), "2B": I("2B", "Gate 2 input B (pin 10)."),
    "2C": I("2C", "Gate 2 input C (pin 12)."), "2D": I("2D", "Gate 2 input D (pin 13)."),
    "2Y": O("2Y", "Gate 2 output (pin 8)."),
    "NC1": NC("Pin 3: no internal connection."), "NC2": NC("Pin 11: no internal connection."),
}
chip("74ls21", "74LS21 dual 4-input AND gate",
     "Two AND gates, each with four inputs, in the 5 V TTL family. Each output is HIGH only when all four of its inputs are HIGH.",
     ORDER_21, META_21, "SN74LS21", "Two bipolar TTL 4-input AND gates.",
     [["Supply", SUPPLY], ["Gates", "2 x 4-input AND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-14"]],
     ["Pins 3 and 11 are not connected. Do not use them as inputs.",
      "Gate 1 output is pin 6 and gate 2 output is pin 8. Gate 2's inputs are on pins 9, 10, 12 and 13.",
      LS_RULE, OUT_RULE],
     "sn74ls21.pdf", "Print the 4-input AND truth table", "ls3_tt_and21",
     tt_sketch("74LS21 AND gate 1", [2, 3, 4, 5], 6,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 4 (D4), D = pin 5 (D5), Y = pin 6 (D6)."),
     [W("1A", "D2"), W("1B", "D3"), W("1C", "D4"), W("1D", "D5"), W("1Y", "D6"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("2C", "GND_1", True), W("2D", "GND_1", True)])

# ----------------------------------------------------------------- 8-input NAND, 14 pins
ORDER_30 = ["A", "B", "C", "D", "E", "F", "GND", "Y", "NC1", "NC2", "G", "H", "NC3", "VCC"]
META_30 = {
    "A": I("A", "Input A (pin 1). One of eight inputs: the output is LOW only when all eight are HIGH."),
    "B": I("B", "Input B (pin 2)."), "C": I("C", "Input C (pin 3)."), "D": I("D", "Input D (pin 4)."),
    "E": I("E", "Input E (pin 5)."), "F": I("F", "Input F (pin 6)."),
    "G": I("G", "Input G (pin 11)."), "H": I("H", "Input H (pin 12)."),
    "Y": O("Y", "Output (pin 8): LOW only when A to H are all HIGH, HIGH otherwise."),
    "NC1": NC("Pin 9: no internal connection."), "NC2": NC("Pin 10: no internal connection."), "NC3": NC("Pin 13: no internal connection."),
}
chip("74ls30", "74LS30 8-input NAND gate",
     "One NAND gate with eight inputs in the 5 V TTL family. The output goes LOW only when every input is HIGH.",
     ORDER_30, META_30, "SN74LS30", "One bipolar TTL 8-input NAND gate.",
     [["Supply", SUPPLY], ["Gates", "1 x 8-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-14"]],
     ["Pins 9, 10 and 13 are not connected. The output is on pin 8 and VCC on pin 14.",
      "Every input must be driven or tied on purpose: a floating LS input reads as 1, the same as an input tied to 5V.",
      "The output goes LOW only when all eight inputs are HIGH. A single LOW input makes the output HIGH.",
      OUT_RULE],
     "sn74ls30.pdf", "Print the 8-input NAND table", "ls3_tt_nand30",
     tt_sketch("74LS30 8-input NAND", [2, 3, 4, 5, 6, 7, 8, 9], 10,
               "Inputs A..H = pins 1..6, 11, 12 (D2..D9). Y = pin 8 (D10). Prints 256 rows."),
     [W("A", "D2"), W("B", "D3"), W("C", "D4"), W("D", "D5"), W("E", "D6"), W("F", "D7"), W("G", "D8"), W("H", "D9"),
      W("Y", "D10"), W("VCC", "5V"), W("GND", "GND_1")])

# ----------------------------------------------------------------- quad NOR buffers, open collector, 14 pins
ORDER_33 = ["1Y", "1A", "1B", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4A", "4B", "4Y", "VCC"]
META_33 = {
    "1Y": O("1Y*", "Gate 1 output, open collector (pin 1). Needs a pull-up to 5 V to read HIGH. The example wiring uses 10 kOhm, a typical choice (the datasheet gives no value). The Uno's internal pull-up is too weak here: the datasheet allows up to 0.25 mA of leakage, so a smaller value such as 4.7 kOhm gives more margin."),
    "1A": I("1A", "Gate 1 input A (pin 2)."), "1B": I("1B", "Gate 1 input B (pin 3)."),
    "2Y": O("2Y*", "Gate 2 output, open collector (pin 4)."), "2A": I("2A", "Gate 2 input A (pin 5)."),
    "2B": I("2B", "Gate 2 input B (pin 6)."),
    "3A": I("3A", "Gate 3 input A (pin 8)."), "3B": I("3B", "Gate 3 input B (pin 9)."),
    "3Y": O("3Y*", "Gate 3 output, open collector (pin 10)."),
    "4A": I("4A", "Gate 4 input A (pin 11)."), "4B": I("4B", "Gate 4 input B (pin 12)."),
    "4Y": O("4Y*", "Gate 4 output, open collector (pin 13)."),
}
chip("74ls33", "74LS33 quad NOR buffer, open collector",
     "Four 2-input NOR buffers with open-collector outputs. Each output can only pull LOW, so it needs a pull-up resistor to make a HIGH.",
     ORDER_33, META_33, "SN74LS33", "Four bipolar TTL 2-input NOR buffers with open-collector outputs.",
     [["Supply", SUPPLY], ["Gates", "4 x 2-input NOR buffer, open collector"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (VOH max, pulled up)", "5.5 V"], ["Output low (IOL max)", "24 mA"], ["Package", "DIP-14"]],
     [OC_RULE,
      "Gate 1's output is pin 1, not pin 3. The pin order is the same as the 74LS02, but the 02 has totem-pole outputs and needs no pull-up.",
      "The outputs can pull up to 5.5 V through a resistor, so a pull-up to a higher voltage can level-shift the output.",
      LS_RULE],
     "sn74ls33.pdf", "Print the NOR truth table (open collector)", "ls3_tt_nor33",
     tt_sketch("74LS33 NOR buffer 1, open collector", [2, 3], 4,
               "Gate 1: A = pin 2 (D2), B = pin 3 (D3), Y = pin 1 (D4). The 10 kOhm pull-up from Y to 5 V is in the wiring; INPUT_PULLUP adds a weak one as well.",
               pullup=True),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True), dict(pin="1Y", to=f"{UNO}:5V", via="10 kOhm")],
     outputs_note="Open collector: the output can only pull low. Add a pull-up resistor to the supply on each output that must go high.")

# ----------------------------------------------------------------- quad NAND buffers, 14 pins
ORDER_37 = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"]
META_37 = {
    "1A": I("1A", "Gate 1 input A (pin 1)."), "1B": I("1B", "Gate 1 input B (pin 2)."), "1Y": O("1Y", "Gate 1 output (pin 3), totem-pole, 1.2 mA source."),
    "2A": I("2A", "Gate 2 input A (pin 4)."), "2B": I("2B", "Gate 2 input B (pin 5)."), "2Y": O("2Y", "Gate 2 output (pin 6)."),
    "3Y": O("3Y", "Gate 3 output (pin 8)."), "3A": I("3A", "Gate 3 input A (pin 9)."), "3B": I("3B", "Gate 3 input B (pin 10)."),
    "4Y": O("4Y", "Gate 4 output (pin 11)."), "4A": I("4A", "Gate 4 input A (pin 12)."), "4B": I("4B", "Gate 4 input B (pin 13)."),
}
chip("74ls37", "74LS37 quad NAND buffer",
     "Four 2-input NAND gates with stronger totem-pole outputs (24 mA sink). Same logic as the 74LS00, but built to drive more current.",
     ORDER_37, META_37, "SN74LS37", "Four bipolar TTL 2-input NAND buffers (totem-pole outputs).",
     [["Supply", SUPPLY], ["Gates", "4 x 2-input NAND buffer"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1.2 mA"], ["Output low (IOL max)", "24 mA"], ["Package", "DIP-14"]],
     ["Gate 3 is 3A = pin 9, 3B = pin 10, 3Y = pin 8. This differs from the 74LS00 for gate 3, so check the drawing before you copy wiring.",
      "The output is only good for -1.2 mA high (datasheet IOH max). Do not use it to source LED currents.",
      "A 74LS37 output sinks up to 24 mA, enough for a few LEDs or a relay driver input, but not a motor.",
      LS_RULE],
     "sn74ls37.pdf", "Print the NAND truth table", "ls3_tt_nand37",
     tt_sketch("74LS37 NAND buffer 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)])

chip("74ls38", "74LS38 quad NAND buffer, open collector",
     "Four 2-input NAND buffers with open-collector outputs. Pin order is the same as the 74LS37, but the outputs need a pull-up.",
     ORDER_37, {**META_37,
                "1Y": O("1Y*", "Gate 1 output, open collector (pin 3). Needs a pull-up to 5 V. The example wiring uses 10 kOhm, a typical choice (the datasheet gives no value). The Uno's internal pull-up is too weak here: the datasheet allows up to 0.25 mA of leakage, so a smaller value such as 4.7 kOhm gives more margin."),
                "2Y": O("2Y*", "Gate 2 output, open collector (pin 6)."),
                "3Y": O("3Y*", "Gate 3 output, open collector (pin 8)."),
                "4Y": O("4Y*", "Gate 4 output, open collector (pin 11).")},
     "SN74LS38", "Four bipolar TTL 2-input NAND buffers with open-collector outputs.",
     [["Supply", SUPPLY], ["Gates", "4 x 2-input NAND buffer, open collector"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (VOH max, pulled up)", "5.5 V"], ["Output low (IOL max)", "24 mA"], ["Package", "DIP-14"]],
     [OC_RULE,
      "The 74LS37 and 74LS38 have the same pins. The 38 is open collector, so a 37 will not work in its place without a pull-up change.",
      "Open-collector outputs can be wired together (wired-AND) with one pull-up. Any output pulling low pulls the line low.",
      LS_RULE],
     "sn74ls38.pdf", "Print the NAND truth table (open collector)", "ls3_tt_nand38",
     tt_sketch("74LS38 NAND buffer 1, open collector", [2, 3], 4,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4). The 10 kOhm pull-up from Y to 5 V is in the wiring; INPUT_PULLUP adds a weak one as well.",
               pullup=True),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True), dict(pin="1Y", to=f"{UNO}:5V", via="10 kOhm")],
     outputs_note="Open collector: the output can only pull low. Add a pull-up resistor to the supply on each output that must go high.")

# ----------------------------------------------------------------- quad Schmitt NAND, 14 pins
ORDER_132 = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"]
META_132 = {
    "1A": I("1A", "Gate 1 input A (pin 1). Schmitt input: two switching levels."), "1B": I("1B", "Gate 1 input B (pin 2)."),
    "1Y": O("1Y", "Gate 1 output (pin 3): NAND of the two inputs, with clean edges."),
    "2A": I("2A", "Gate 2 input A (pin 4)."), "2B": I("2B", "Gate 2 input B (pin 5)."), "2Y": O("2Y", "Gate 2 output (pin 6)."),
    "3Y": O("3Y", "Gate 3 output (pin 8)."), "3A": I("3A", "Gate 3 input A (pin 9)."), "3B": I("3B", "Gate 3 input B (pin 10)."),
    "4Y": O("4Y", "Gate 4 output (pin 11)."), "4A": I("4A", "Gate 4 input A (pin 12)."), "4B": I("4B", "Gate 4 input B (pin 13)."),
}
chip("74ls132", "74LS132 quad Schmitt-trigger NAND",
     "Four 2-input NAND gates with Schmitt-trigger inputs. The inputs switch at two different levels, so a slow or noisy edge gives a clean output.",
     ORDER_132, META_132, "SN74LS132", "Four bipolar TTL 2-input Schmitt-trigger NAND gates.",
     [["Supply", SUPPLY], ["Gates", "4 x 2-input Schmitt NAND"], ["Positive-going threshold (VT+)", "1.4 to 1.9 V"],
      ["Negative-going threshold (VT-)", "0.5 to 1.0 V"], ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["The pin order is the same as the 74LS00, but the inputs are Schmitt inputs: the output switches at 1.4 to 1.9 V going up and 0.5 to 1.0 V going down.",
      "A Schmitt input does not debounce a switch by itself. A bouncing button can still toggle the output more than once.",
      "Unused inputs must go to GND or 5V on purpose: an open LS input reads as 1."],
     "sn74ls132.pdf", "Print the Schmitt NAND truth table", "ls3_tt_schmitt132",
     tt_sketch("74LS132 Schmitt NAND gate 1", [2, 3], 4,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4). The Schmitt inputs are not tested for hysteresis here."),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)],
     vih=False, model_extra=" The LS table lists VT+ and VT- (not VIH/VIL) for the Schmitt inputs.")

# ----------------------------------------------------------------- 4-bit bistable latch, 16 pins
ORDER_75 = ["1Q_N", "1D", "2D", "C34", "VCC", "3D", "4D", "4Q_N", "4Q", "3Q", "3Q_N", "GND", "C12", "2Q_N", "2Q", "1Q"]
META_75 = {
    "1Q_N": O("1Q_N", "Latch 1 complement output, 1 Q-bar (pin 1)."),
    "1D": I("1D", "Latch 1 data input (pin 2)."), "2D": I("2D", "Latch 2 data input (pin 3)."),
    "C34": I("3C,4C", "Enable for latches 3 and 4 (pin 4), active HIGH: high = transparent."),
    "3D": I("3D", "Latch 3 data input (pin 6)."), "4D": I("4D", "Latch 4 data input (pin 7)."),
    "4Q_N": O("4Q_N", "Latch 4 complement output (pin 8)."), "4Q": O("4Q", "Latch 4 output (pin 9)."),
    "3Q": O("3Q", "Latch 3 output (pin 10)."), "3Q_N": O("3Q_N", "Latch 3 complement output (pin 11)."),
    "C12": I("1C,2C", "Enable for latches 1 and 2 (pin 13), active HIGH: high = transparent."),
    "2Q_N": O("2Q_N", "Latch 2 complement output (pin 14)."), "2Q": O("2Q", "Latch 2 output (pin 15)."),
    "1Q": O("1Q", "Latch 1 output (pin 16)."),
}
LATCH75_SKETCH = """
// 74LS75 4-bit latch, used with two bits.
// Data on 1D (D2) and 2D (D3); enable 1C,2C (pin 13) on D4; outputs 1Q (pin 16) on D5 and 2Q (pin 15) on D6.
// 3C,4C (pin 4), 3D and 4D are tied to GND.
// While the enable is HIGH the Q outputs follow D. When it falls they hold the value, even if D changes.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
}

void loop() {
  digitalWrite(4, HIGH);             // transparent
  digitalWrite(2, HIGH);
  digitalWrite(3, LOW);
  delay(5);
  Serial.print("transparent: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(4, LOW);              // enable falls: latch closes
  delay(5);
  digitalWrite(2, LOW);              // change the data while latched
  digitalWrite(3, HIGH);
  delay(5);
  Serial.print("latched:     1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));
  Serial.println();
  delay(1500);
}
"""
chip("74ls75", "74LS75 4-bit bistable latch",
     "Four D latches in two enable groups (1-2 and 3-4), with complementary outputs on each latch. Stores a bit while its enable is LOW.",
     ORDER_75, META_75, "SN74LS75", "Four bipolar TTL D latches with complementary outputs.",
     [["Supply", SUPPLY], ["Latches", "4 D latches, 2 enable groups"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Setup time (data before enable falls)", "20 ns"],
      ["Package", "DIP-16"]],
     ["Pin 1 is the complement of latch 1 (1Q-bar) and pin 16 is 1Q. Latch 2's Q is pin 15, its complement is pin 14.",
      "The enable pins are shared: pin 13 enables latches 1 and 2, pin 4 enables latches 3 and 4. Do not treat them as one pin per latch.",
      "Latch 1 data is pin 2, latch 2 data is pin 3. Pin 1 is an output, not an input.",
      LS_RULE],
     "sn74ls75.pdf", "Hold two bits in a latch", "ls3_latch75", LATCH75_SKETCH,
     [W("1Q", "D5"), W("1D", "D2"), W("2D", "D3"), W("C12", "D4"), W("2Q", "D6"),
      W("C34", "GND_1", True), W("3D", "GND_1", True), W("4D", "GND_1", True),
      W("VCC", "5V"), W("GND", "GND_1")],
     vih=True, model_extra=" The pins labelled 1C,2C and 3C,4C are the enables for the two groups of two latches.")

# ----------------------------------------------------------------- 8-to-1 multiplexers, 16 pins
MUX_ORDER = ["D3", "D2", "D1", "D0", "Y", "W", "G", "GND", "C", "B", "A", "D7", "D6", "D5", "D4", "VCC"]


def mux_meta(enable_name, enable_text, out_text):
    return {
        "D0": I("D0", "Data input 0 (pin 4). Selected when A, B, C = 0 0 0."), "D1": I("D1", "Data input 1 (pin 3)."),
        "D2": I("D2", "Data input 2 (pin 2)."), "D3": I("D3", "Data input 3 (pin 1)."),
        "D4": I("D4", "Data input 4 (pin 15)."), "D5": I("D5", "Data input 5 (pin 14)."),
        "D6": I("D6", "Data input 6 (pin 13)."), "D7": I("D7", "Data input 7 (pin 12)."),
        "Y": O("Y", out_text), "W": O("W", "Complement of Y (pin 6): the inverse of the selected data input."),
        "G": I(enable_name, enable_text), "A": I("A", "Select bit A, least significant (pin 11)."),
        "B": I("B", "Select bit B (pin 10)."), "C": I("C", "Select bit C, most significant (pin 9)."),
    }


MUX_SKETCH = """
// 74LS{p} 8-to-1 multiplexer: step the select inputs A, B, C through 0..7 and read the output Y.
// Wiring: A (pin 11) -> D2, B (pin 10) -> D3, C (pin 9) -> D4, Y (pin 5) -> D5, G (pin 7) tied to GND (enabled).
// The data inputs are tied to a fixed pattern: D0, D2, D4, D6 to 5V and D1, D3, D5, D7 to GND.
// Expected: Y = 1 for even select numbers and 0 for odd ones.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
}

void loop() {
  for (int s = 0; s < 8; s++) {
    digitalWrite(2, s & 1);
    digitalWrite(3, (s >> 1) & 1);
    digitalWrite(4, (s >> 2) & 1);
    delay(5);
    Serial.print("select "); Serial.print(s);
    Serial.print(" -> Y = "); Serial.println(digitalRead(5));
  }
  Serial.println();
  delay(2000);
}
"""

mux_wiring = [W("A", "D2"), W("B", "D3"), W("C", "D4"), W("Y", "D5"), W("G", "GND_1", True),
              W("D0", "5V", True), W("D1", "GND_1", True), W("D2", "5V", True), W("D3", "GND_1", True),
              W("D4", "5V", True), W("D5", "GND_1", True), W("D6", "5V", True), W("D7", "GND_1", True),
              W("VCC", "5V"), W("GND", "GND_1")]

MUX_GOTCHAS = ["Y is pin 5 and W is pin 6. W is the complement of Y, so do not wire both to the same input.",
               "The select input A is pin 11 and C is pin 9: the order is not 1-2-3 down the chip.",
               LS_RULE]

chip("74ls151", "74LS151 8-to-1 multiplexer",
     "Selects one of eight data inputs with three select bits and passes it to Y. Used to read many switches over one wire.",
     MUX_ORDER, mux_meta("G", "Enable, active LOW (pin 7): low lets the selected data through. High forces Y LOW and W HIGH.",
                         "Selected data input (pin 5), true polarity."),
     "SN74LS151", "Bipolar TTL 8-to-1 data selector with complementary outputs.",
     [["Supply", SUPPLY], ["Inputs", "8 data, 3 select, 1 active-low strobe"], ["Outputs", "Y (true) and W (complement)"],
      ["Package", "DIP-16"]],
     ["G is active LOW: tie it to GND to use the chip. With G high, Y is forced LOW and W HIGH."] + MUX_GOTCHAS,
     "sn74ls151.pdf", "Read the selected data input", "ls3_mux151", MUX_SKETCH.replace("{p}", "151"),
     mux_wiring, vih=False,
     model_extra=" The LS-specific input thresholds were not read from the LS table in this datasheet, so no VIH value is given.")

chip("74ls251", "74LS251 8-to-1 multiplexer, 3-state",
     "Eight-input data selector with 3-state outputs. Like the 74LS151, but its outputs can be disconnected so several chips can share one bus.",
     MUX_ORDER, mux_meta("G", "Output enable, active LOW (pin 7): low turns the outputs on. High puts Y and W in high impedance.",
                         "Selected data input (pin 5). 3-state: floats when G is high."),
     "SN74LS251", "Bipolar TTL 8-to-1 data selector with 3-state outputs.",
     [["Supply", SUPPLY], ["Inputs", "8 data, 3 select, 1 active-low enable"], ["Outputs", "Y and W, 3-state"],
      ["Package", "DIP-16"]],
     ["G is active LOW: tie it to GND to turn the outputs on. With G high, Y and W float (3-state), they are not forced to a level.",
      "A floating output on a bus needs a pull resistor if nothing else drives it."] + MUX_GOTCHAS[:2],
     "sn74ls251.pdf", "Read the selected data input", "ls3_mux251", MUX_SKETCH.replace("{p}", "251"),
     mux_wiring, vih=False,
     model_extra=" The LS-specific input thresholds were not read from the LS table in this datasheet, so no VIH value is given.",
     outputs_note="3-state outputs: when G is high, Y and W float.")

# ----------------------------------------------------------------- 4-to-1 decoder pair, 16 pins
DEC155_ORDER = ["1C", "1G", "B", "1Y3", "1Y2", "1Y1", "1Y0", "GND", "2Y0", "2Y1", "2Y2", "2Y3", "A", "2G", "2C", "VCC"]
DEC155_META = {
    "1C": I("1C", "Data input for decoder 1 (pin 1). Inverted: a HIGH here makes the selected output LOW."),
    "1G": I("1G*", "Strobe for decoder 1, active LOW (pin 2). Low enables the decoder."),
    "B": I("B", "Select bit B, shared by both decoders (pin 3)."), "A": I("A", "Select bit A, shared by both decoders (pin 13)."),
    "1Y3": O("1Y3*", "Decoder 1 output 3 (pin 4), active LOW."), "1Y2": O("1Y2*", "Decoder 1 output 2 (pin 5), active LOW."),
    "1Y1": O("1Y1*", "Decoder 1 output 1 (pin 6), active LOW."), "1Y0": O("1Y0*", "Decoder 1 output 0 (pin 7), active LOW."),
    "2Y0": O("2Y0*", "Decoder 2 output 0 (pin 9), active LOW."), "2Y1": O("2Y1*", "Decoder 2 output 1 (pin 10), active LOW."),
    "2Y2": O("2Y2*", "Decoder 2 output 2 (pin 11), active LOW."), "2Y3": O("2Y3*", "Decoder 2 output 3 (pin 12), active LOW."),
    "2G": I("2G*", "Strobe for decoder 2, active LOW (pin 14)."),
    "2C": I("2C", "Data input for decoder 2 (pin 15). Not inverted: a HIGH here makes the selected output HIGH."),
}
DEC155_SKETCH = """
// 74LS155A dual 2-to-4 decoder: decoder 1 with its data input 1C held HIGH, so the selected output goes LOW.
// Wiring: A (pin 13) -> D2, B (pin 3) -> D3, 1C (pin 1) -> 5V, 1G (pin 2) -> GND (enabled),
// 1Y0, 1Y1, 1Y2, 1Y3 (pins 7, 6, 5, 4) -> D4, D5, D6, D7. 2G (pin 14) -> 5V (disabled), 2C (pin 15) -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
}

void loop() {
  for (int s = 0; s < 4; s++) {
    digitalWrite(2, s & 1);
    digitalWrite(3, (s >> 1) & 1);
    delay(5);
    Serial.print("select "); Serial.print(s);
    Serial.print(" -> 1Y0..1Y3 = ");
    for (int p = 4; p <= 7; p++) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
"""
chip("74ls155a", "74LS155A dual 2-to-4 decoder",
     "Two 2-line-to-4-line decoders in one 16-pin package, each with an active-low strobe. Turns a 2-bit number into one of four outputs.",
     DEC155_ORDER, DEC155_META, "SN74LS155A", "Two bipolar TTL 2-to-4 decoders/demultiplexers with active-low outputs and strobes.",
     [["Supply", "4.75 to 5.25 V (SN74155 table in this datasheet)"], ["Decoders", "2 x 2-to-4, shared A and B"],
      ["Outputs", "active LOW, totem pole"], ["Package", "DIP-16"]],
     ["Decoder 1's data input (1C, pin 1) is inverted: a HIGH on it makes the selected output go LOW. Decoder 2's data input (2C, pin 15) is not inverted.",
      "Pin 13 is A and pin 3 is B. The strobes are pin 2 (1G) and pin 14 (2G), both active LOW.",
      "Unused strobes must be tied HIGH (5V) to disable that decoder, or the outputs are active with a random select."],
     "sn74ls155a.pdf", "Show the 2-to-4 decode", "ls3_dec155", DEC155_SKETCH,
     [W("A", "D2"), W("B", "D3"), W("1C", "5V", True), W("1G", "GND_1", True),
      W("1Y0", "D4"), W("1Y1", "D5"), W("1Y2", "D6"), W("1Y3", "D7"),
      W("2G", "5V", True), W("2C", "GND_1", True), W("VCC", "5V"), W("GND", "GND_1")],
     vih=False,
     model_extra=" The LS-specific input thresholds for the 155A were not read from this datasheet, so no VIH value is given. The supply range is the SN74155 table.")

# ----------------------------------------------------------------- synchronous 4-bit counter, async clear, 16 pins
CNT161_ORDER = ["CLR", "CLK", "A", "B", "C", "D", "ENP", "GND", "LOAD", "ENT", "QD", "QC", "QB", "QA", "RCO", "VCC"]
CNT161_META = {
    "CLR": I("CLR*", "Asynchronous clear, active LOW (pin 1): low clears all four outputs at once, without a clock edge."),
    "CLK": I("CLK", "Clock (pin 2). Counts on the rising edge when ENP and ENT are HIGH and LOAD is HIGH."),
    "A": I("A", "Parallel data A, least significant (pin 3). Used only when LOAD is LOW."),
    "B": I("B", "Parallel data B (pin 4)."), "C": I("C", "Parallel data C (pin 5)."), "D": I("D", "Parallel data D, most significant (pin 6)."),
    "ENP": I("ENP", "Count enable P (pin 7). Must be HIGH to count."),
    "LOAD": I("LOAD*", "Synchronous load, active LOW (pin 9): loads A to D on the next clock edge."),
    "ENT": I("ENT", "Count enable T (pin 10). Must be HIGH to count; also drives RCO."),
    "QD": O("QD", "Counter bit 3, most significant (pin 11)."), "QC": O("QC", "Counter bit 2 (pin 12)."),
    "QB": O("QB", "Counter bit 1 (pin 13)."), "QA": O("QA", "Counter bit 0, least significant (pin 14)."),
    "RCO": O("RCO", "Ripple carry out (pin 15): HIGH when the count is 15 and ENT is HIGH. Chain it to the next counter's ENT."),
}
CNT161_SKETCH = """
// 74LS161A 4-bit synchronous binary counter: pulse CLK from D2 and read QA..QD on D3..D6 (QA = bit 0).
// Wiring: CLK (pin 2) -> D2, QA (pin 14) -> D3, QB (pin 13) -> D4, QC (pin 12) -> D5, QD (pin 11) -> D6.
// CLR (pin 1), LOAD (pin 9), ENP (pin 7) and ENT (pin 10) are tied to 5V (no clear, no load, count enabled).
// A to D (pins 3 to 6) are tied to GND (they are only used when LOAD is low).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  for (int p = 3; p <= 6; p++) pinMode(p, INPUT);
  digitalWrite(2, LOW);
  delay(10);
}

int readCount() {
  int c = 0;
  for (int i = 0; i < 4; i++) c |= digitalRead(3 + i) << i;
  return c;
}

void loop() {
  for (int n = 0; n < 16; n++) {
    Serial.print("count "); Serial.println(readCount());
    digitalWrite(2, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(2, LOW);
    delay(5);
  }
  Serial.println("wrapped back to 0");
  Serial.println();
  delay(2000);
}
"""
chip("74ls161a", "74LS161A 4-bit synchronous counter",
     "Synchronous 4-bit binary counter with an asynchronous clear, parallel load and carry out. Counts 0 to 15 and wraps to 0.",
     CNT161_ORDER, CNT161_META, "SN74LS161A", "Bipolar TTL 4-bit synchronous binary counter with direct (asynchronous) clear.",
     [["Supply", SUPPLY], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"],
      ["Max clock", "at least 25 MHz guaranteed (typ 32 MHz)"], ["Clock pulse width (min)", "25 ns"], ["Clear pulse width (min)", "20 ns"],
      ["Package", "DIP-16"]],
     ["CLR (pin 1) clears at once and does not wait for the clock: a glitch on CLR clears the count. Tie it to 5V if you do not want a clear.",
      "LOAD (pin 9) is synchronous: the data on A to D is loaded on the next rising clock edge, not immediately.",
      "Counting needs both ENP (pin 7) and ENT (pin 10) HIGH. A floating enable stops the count.",
      "The 74LS163A has the same pinout with a synchronous clear (CLR is then read only on the clock edge). The 74LS160A is the decade (count 0 to 9) version."],
     "sn74ls161a.pdf", "Count 0 to 15 with the clock", "ls3_cnt161", CNT161_SKETCH,
     [W("CLR", "5V", True), W("CLK", "D2"), W("QA", "D3"), W("QB", "D4"), W("QC", "D5"), W("QD", "D6"),
      W("A", "GND_1", True), W("B", "GND_1", True), W("C", "GND_1", True), W("D", "GND_1", True),
      W("ENP", "5V", True), W("LOAD", "5V", True), W("ENT", "5V", True), W("VCC", "5V"), W("GND", "GND_1")],
     vih=True, outputs_note="Outputs are ordinary LS outputs: a LED needs a resistor, and a read by an Uno is HIGH only above about 3 V.")


# ----------------------------------------------------------------- hex and quad D flip-flops with clear, 16 pins
FF174_ORDER = ["CLR", "1Q", "1D", "2D", "2Q", "3D", "3Q", "GND", "CLK", "4Q", "4D", "5Q", "5D", "6D", "6Q", "VCC"]
FF174_META = {
    "CLR": I("CLR*", "Clear, active LOW (pin 1): low resets all six Q outputs to 0, without waiting for the clock. Tie to 5V when not used."),
    "CLK": I("CLK", "Clock (pin 9). D is copied to Q on the rising edge."),
    "1D": I("1D", "Data input of flip-flop 1 (pin 3)."), "2D": I("2D", "Data input of flip-flop 2 (pin 4)."),
    "3D": I("3D", "Data input of flip-flop 3 (pin 6)."), "4D": I("4D", "Data input of flip-flop 4 (pin 11)."),
    "5D": I("5D", "Data input of flip-flop 5 (pin 13)."), "6D": I("6D", "Data input of flip-flop 6 (pin 14)."),
    "1Q": O("1Q", "Output of flip-flop 1 (pin 2)."), "2Q": O("2Q", "Output of flip-flop 2 (pin 5)."),
    "3Q": O("3Q", "Output of flip-flop 3 (pin 7)."), "4Q": O("4Q", "Output of flip-flop 4 (pin 10)."),
    "5Q": O("5Q", "Output of flip-flop 5 (pin 12)."), "6Q": O("6Q", "Output of flip-flop 6 (pin 15)."),
}
FF174_SKETCH = """
// 74LS174 hex D flip-flop: store D on each rising CLK edge. Only flip-flop 1 is used here.
// Wiring: 1D (pin 3) -> D2, CLK (pin 9) -> D3, 1Q (pin 2) -> D4. CLR (pin 1) -> 5V (no clear).
// 2D, 3D, 4D, 5D and 6D (pins 4, 6, 11, 13, 14) are tied to GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, LOW);
}

void loop() {
  for (int d = 1; d >= 0; d--) {
    digitalWrite(2, d);
    digitalWrite(3, HIGH);             // rising edge loads D
    delayMicroseconds(10);
    digitalWrite(3, LOW);
    delay(5);
    Serial.print("D="); Serial.print(d);
    Serial.print("  Q="); Serial.println(digitalRead(4));
  }
  Serial.println();
  delay(1500);
}
"""
chip("74ls174", "74LS174 hex D flip-flop with clear",
     "Six D flip-flops sharing one clock and one clear. Each Q follows its D input on the rising clock edge.",
     FF174_ORDER, FF174_META, "SN74LS174", "Bipolar TTL hex D-type flip-flop with a common clock and a direct clear.",
     [["Supply", SUPPLY], ["Flip-flops", "6 D-type, common clock and clear"], ["Clock", "rising edge"],
      ["Package", "DIP-16"]],
     ["The clock is pin 9 and the clear is pin 1 (active LOW). The 74LS175 has the same pins for CLR and CLK but four flip-flops with complementary outputs.",
      "Only the rising edge loads D. Changing D between edges changes nothing on Q.",
      "Pins 4, 6, 11, 13 and 14 are the D inputs of flip-flops 2 to 6, not their outputs. Pins 5, 7, 10, 12 and 15 are the outputs."],
     "sn74ls174.pdf", "Store one bit on a clock edge", "ls3_ff174", FF174_SKETCH,
     [W("CLR", "5V", True), W("1D", "D2"), W("CLK", "D3"), W("1Q", "D4"),
      W("2D", "GND_1", True), W("3D", "GND_1", True), W("4D", "GND_1", True), W("5D", "GND_1", True), W("6D", "GND_1", True),
      W("VCC", "5V"), W("GND", "GND_1")],
     vih=False,
     model_extra=" The LS-specific input thresholds for the 174 were not read from this datasheet (its recommended-conditions table shown is the SN74174 one), so no VIH value is given.")

FF175_ORDER = ["CLR", "1Q", "1Q_N", "1D", "2D", "2Q_N", "2Q", "GND", "CLK", "3Q", "3Q_N", "3D", "4D", "4Q_N", "4Q", "VCC"]
FF175_META = {
    "CLR": I("CLR*", "Clear, active LOW (pin 1): low resets all Q outputs to 0. Tie to 5V when not used."),
    "CLK": I("CLK", "Clock (pin 9). D is copied to Q and Q-bar on the rising edge."),
    "1D": I("1D", "Data input of flip-flop 1 (pin 4)."), "2D": I("2D", "Data input of flip-flop 2 (pin 5)."),
    "3D": I("3D", "Data input of flip-flop 3 (pin 12)."), "4D": I("4D", "Data input of flip-flop 4 (pin 13)."),
    "1Q": O("1Q", "Output of flip-flop 1 (pin 2)."), "1Q_N": O("1Q_N", "Complement of flip-flop 1 (Q-bar, pin 3)."),
    "2Q": O("2Q", "Output of flip-flop 2 (pin 7)."), "2Q_N": O("2Q_N", "Complement of flip-flop 2 (Q-bar, pin 6)."),
    "3Q": O("3Q", "Output of flip-flop 3 (pin 10)."), "3Q_N": O("3Q_N", "Complement of flip-flop 3 (Q-bar, pin 11)."),
    "4Q": O("4Q", "Output of flip-flop 4 (pin 15)."), "4Q_N": O("4Q_N", "Complement of flip-flop 4 (Q-bar, pin 14)."),
}
FF175_SKETCH = """
// 74LS175 quad D flip-flop with complementary outputs: store D on each rising CLK edge.
// Wiring: 1D (pin 4) -> D2, CLK (pin 9) -> D3, 1Q (pin 2) -> D4, 1Q-bar (pin 3) -> D5. CLR (pin 1) -> 5V (no clear).
// 2D (pin 5), 3D (pin 12) and 4D (pin 13) are tied to GND.
// Expected: Q and Q-bar are always opposite.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT);
  digitalWrite(3, LOW);
}

void loop() {
  for (int d = 1; d >= 0; d--) {
    digitalWrite(2, d);
    digitalWrite(3, HIGH);             // rising edge loads D
    delayMicroseconds(10);
    digitalWrite(3, LOW);
    delay(5);
    Serial.print("D="); Serial.print(d);
    Serial.print("  Q="); Serial.print(digitalRead(4));
    Serial.print("  Q-bar="); Serial.println(digitalRead(5));
  }
  Serial.println();
  delay(1500);
}
"""
chip("74ls175", "74LS175 quad D flip-flop with complementary outputs",
     "Four D flip-flops sharing one clock and one clear, each with Q and Q-bar outputs. Q-bar is always the opposite of Q.",
     FF175_ORDER, FF175_META, "SN74LS175", "Bipolar TTL quad D-type flip-flop with complementary outputs and a common clear.",
     [["Supply", SUPPLY], ["Flip-flops", "4 D-type, common clock and clear"], ["Clock", "rising edge"],
      ["Max clock", "at least 30 MHz guaranteed (typ 40 MHz)"], ["Package", "DIP-16"]],
     ["Q-bar is pin 3 for flip-flop 1 and pin 14 for flip-flop 4: the pins for Q and Q-bar are not next to each other.",
      "The 74LS174 has the same CLR and CLK pins but six flip-flops with Q only.",
      "Only the rising edge loads D. Q-bar follows Q on the same edge, so both change together."],
     "sn74ls175.pdf", "Store a bit and read Q and Q-bar", "ls3_ff175", FF175_SKETCH,
     [W("CLR", "5V", True), W("1D", "D2"), W("CLK", "D3"), W("1Q", "D4"), W("1Q_N", "D5"),
      W("2D", "GND_1", True), W("3D", "GND_1", True), W("4D", "GND_1", True),
      W("VCC", "5V"), W("GND", "GND_1")],
     vih=False,
     model_extra=" The LS-specific input thresholds for the 175 were not read from this datasheet, so no VIH value is given.")

# ----------------------------------------------------------------- decade and binary counters, 14 pins (one datasheet, two parts)
CNT90_ORDER = ["CKB", "R0_1", "R0_2", "NC1", "VCC", "R9_1", "R9_2", "QC", "QB", "GND", "QD", "QA", "NC2", "CKA"]
CNT90_META = {
    "CKB": I("CKB", "Clock for the divide-by-5 stage (pin 1). QB, QC and QD follow this clock."),
    "CKA": I("CKA", "Clock for the divide-by-2 stage (pin 14). Count is 0 to 9 when QA is wired to CKB."),
    "R0_1": I("R0(1)", "Reset to 0, input 1 (pin 2). Both R0 inputs HIGH clear the count to 0."),
    "R0_2": I("R0(2)", "Reset to 0, input 2 (pin 3)."),
    "R9_1": I("R9(1)", "Set to 9, input 1 (pin 6). Both R9 inputs HIGH set the count to 9. Tie LOW when unused."),
    "R9_2": I("R9(2)", "Set to 9, input 2 (pin 7)."),
    "QA": O("QA", "Divide-by-2 output (pin 12), bit 0 of the BCD count."), "QB": O("QB", "Output bit 1 (pin 9)."),
    "QC": O("QC", "Output bit 2 (pin 8)."), "QD": O("QD", "Output bit 3 (pin 11)."),
    "NC1": NC("Pin 4: no internal connection."), "NC2": NC("Pin 13: no internal connection."),
}
CNT90_SKETCH = """
// 74LS90 used as a divide-by-5 (bi-quinary) counter: clock on CKB, read QB, QC and QD.
// Wiring: CKB (pin 1) -> D2, QB (pin 9) -> D3, QC (pin 8) -> D4, QD (pin 11) -> D5.
// CKA (pin 14), R0(1), R0(2), R9(1) and R9(2) are tied to GND (no reset, no preset). QA (pin 12) is not used.
// Expected: the value (QB + 2*QC + 4*QD) counts 0, 1, 2, 3, 4 and then back to 0.
// For the full BCD count (0 to 9) wire QA to CKB and clock CKA instead.

const int CLK = 2;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT);
  digitalWrite(CLK, LOW);
}

void loop() {
  for (int n = 0; n < 6; n++) {
    int value = digitalRead(3) + 2 * digitalRead(4) + 4 * digitalRead(5);
    Serial.print("count "); Serial.println(value);
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
"""
chip("74ls90", "74LS90 decade counter",
     "Decade counter with a divide-by-2 stage (CKA) and a divide-by-5 stage (CKB). Counts 0 to 9 in BCD when QA is wired to CKB, or runs as a divide-by-5 on CKB alone.",
     CNT90_ORDER, CNT90_META, "SN74LS90", "Bipolar TTL decade counter with gated reset (R0) and set-to-nine (R9) inputs.",
     [["Supply", SUPPLY], ["Stages", "divide-by-2 (CKA) and divide-by-5 (CKB)"], ["Typical power", "45 mW (LS90)"],
      ["Package", "DIP-14"]],
     ["For a BCD count, QA (pin 12) must be wired to CKB (pin 1) and the clock goes to CKA (pin 14). The sketch does not do that link, so it runs the divide-by-5 on its own.",
      "Both R0 inputs must be HIGH to clear the count, and both R9 inputs must be HIGH to set it to 9. Tie any unused reset or set input LOW.",
      "The datasheet's SN74LS90 recommended-conditions table was not read for this part, so no input-threshold spec is given."],
     "sn74ls90.pdf", "Divide by five with the CKB stage", "ls3_cnt90", CNT90_SKETCH,
     [W("CKB", "D2"), W("QB", "D3"), W("QC", "D4"), W("QD", "D5"),
      W("CKA", "GND_1", True), W("R0_1", "GND_1", True), W("R0_2", "GND_1", True),
      W("R9_1", "GND_1", True), W("R9_2", "GND_1", True), W("VCC", "5V"), W("GND", "GND_1")],
     vih=False, model_extra=" The 74LS90 is in the same datasheet as the 74LS92 and 74LS93 (SDLS940A).")

CNT93_ORDER = ["CKB", "R0_1", "R0_2", "NC1", "VCC", "NC2", "NC3", "QC", "QB", "GND", "QD", "QA", "NC4", "CKA"]
CNT93_META = {
    "CKB": I("CKB", "Clock for the divide-by-8 stage (pin 1). QB, QC and QD follow this clock as a 3-bit count."),
    "CKA": I("CKA", "Clock for the divide-by-2 stage (pin 14). Wire QA to CKB for a 4-bit binary count."),
    "R0_1": I("R0(1)", "Reset to 0, input 1 (pin 2). Both R0 inputs HIGH clear the count to 0."),
    "R0_2": I("R0(2)", "Reset to 0, input 2 (pin 3)."),
    "QA": O("QA", "Divide-by-2 output (pin 12), bit 0 of a 4-bit binary count."),
    "QB": O("QB", "Output bit 0 of the divide-by-8 stage (pin 9)."), "QC": O("QC", "Output bit 1 of the divide-by-8 stage (pin 8)."),
    "QD": O("QD", "Output bit 2 of the divide-by-8 stage (pin 11)."),
    "NC1": NC("Pin 4: no internal connection."), "NC2": NC("Pin 6: no internal connection."),
    "NC3": NC("Pin 7: no internal connection."), "NC4": NC("Pin 13: no internal connection."),
}
CNT93_SKETCH = """
// 74LS93 binary counter used as a 3-bit counter: clock on CKB, read QB (bit 0), QC (bit 1) and QD (bit 2).
// Wiring: CKB (pin 1) -> D2, QB (pin 9) -> D3, QC (pin 8) -> D4, QD (pin 11) -> D5.
// CKA (pin 14), R0(1) (pin 2) and R0(2) (pin 3) are tied to GND. QA (pin 12) is not used.
// Expected: the value (QB + 2*QC + 4*QD) counts 0 to 7, then wraps to 0.
// For a full 4-bit binary count (0 to 15) wire QA to CKB and clock CKA instead.

const int CLK = 2;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT);
  digitalWrite(CLK, LOW);
}

void loop() {
  for (int n = 0; n < 9; n++) {
    int value = digitalRead(3) + 2 * digitalRead(4) + 4 * digitalRead(5);
    Serial.print("count "); Serial.println(value);
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
"""
chip("74ls93", "74LS93 4-bit binary counter",
     "Binary counter with a divide-by-2 stage (CKA) and a divide-by-8 stage (CKB). Counts in binary: 0 to 15 when QA is wired to CKB.",
     CNT93_ORDER, CNT93_META, "SN74LS93", "Bipolar TTL 4-bit binary counter with gated reset (R0 inputs).",
     [["Supply", SUPPLY], ["Stages", "divide-by-2 (CKA) and divide-by-8 (CKB)"], ["Typical power", "45 mW (LS93)"],
      ["Package", "DIP-14"]],
     ["For a full 4-bit count, wire QA (pin 12) to CKB (pin 1) and clock CKA (pin 14). Without that link you only get a 3-bit count from CKB.",
      "Both R0 inputs must be HIGH to clear the count. Tie them LOW when you do not want a reset.",
      "The datasheet's SN74LS93 recommended-conditions table was not read for this part, so no input-threshold spec is given."],
     "sn74ls93.pdf", "Count three bits with the CKB stage", "ls3_cnt93", CNT93_SKETCH,
     [W("CKB", "D2"), W("QB", "D3"), W("QC", "D4"), W("QD", "D5"),
      W("CKA", "GND_1", True), W("R0_1", "GND_1", True), W("R0_2", "GND_1", True),
      W("VCC", "5V"), W("GND", "GND_1")],
     vih=False, model_extra=" The 74LS93 is in the same datasheet as the 74LS90 and 74LS92 (SDLS940A).")

# ----------------------------------------------------------------- dual 4-to-1 multiplexer, 3-state, 16 pins
MUX253_ORDER = ["1G", "B", "1C3", "1C2", "1C1", "1C0", "1Y", "GND", "2Y", "2C0", "2C1", "2C2", "2C3", "A", "2G", "VCC"]
MUX253_META = {
    "1G": I("1G*", "Output control for section 1, active LOW (pin 1). Low turns on 1Y; high puts 1Y in high impedance."),
    "2G": I("2G*", "Output control for section 2, active LOW (pin 15). Low turns on 2Y; high puts 2Y in high impedance."),
    "A": I("A", "Select bit A, least significant (pin 14). Shared by both sections."),
    "B": I("B", "Select bit B, most significant (pin 2). Shared by both sections."),
    "1C0": I("1C0", "Section 1 data input 0 (pin 6)."), "1C1": I("1C1", "Section 1 data input 1 (pin 5)."),
    "1C2": I("1C2", "Section 1 data input 2 (pin 4)."), "1C3": I("1C3", "Section 1 data input 3 (pin 3)."),
    "2C0": I("2C0", "Section 2 data input 0 (pin 10)."), "2C1": I("2C1", "Section 2 data input 1 (pin 11)."),
    "2C2": I("2C2", "Section 2 data input 2 (pin 12)."), "2C3": I("2C3", "Section 2 data input 3 (pin 13)."),
    "1Y": O("1Y", "Section 1 output (pin 7), 3-state."), "2Y": O("2Y", "Section 2 output (pin 9), 3-state."),
}
MUX253_SKETCH = """
// 74LS253 dual 4-to-1 multiplexer, section 1: select 1C0..1C3 with A (least significant) and B (most significant).
// Wiring: A (pin 14) -> D2, B (pin 2) -> D3, 1Y (pin 7) -> D4, 1G (pin 1) tied to GND (section 1 enabled).
// Data: 1C0 (pin 6) and 1C2 (pin 4) tied to 5V; 1C1 (pin 5) and 1C3 (pin 3) tied to GND.
// Section 2 is disabled: 2G (pin 15) tied to 5V.
// Expected: 1Y = 1 for select 0 and 2, and 0 for select 1 and 3.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
}

void loop() {
  for (int s = 0; s < 4; s++) {
    digitalWrite(2, s & 1);
    digitalWrite(3, (s >> 1) & 1);
    delay(5);
    Serial.print("select "); Serial.print(s);
    Serial.print(" -> 1Y = "); Serial.println(digitalRead(4));
  }
  Serial.println();
  delay(2000);
}
"""
chip("74ls253", "74LS253 dual 4-to-1 multiplexer, 3-state",
     "Two 4-to-1 data selectors in one 16-pin package, sharing the same two select bits. Each output can be switched off, so the two sections can drive a shared bus.",
     MUX253_ORDER, MUX253_META, "SN74LS253", "Bipolar TTL dual 4-line-to-1-line data selector with 3-state outputs and separate active-low output controls.",
     [["Supply", SUPPLY], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-16"]],
     ["Select A is pin 14 (least significant) and select B is pin 2 (most significant). The two are not next to each other on the chip.",
      "Each section has its own output control: 1G (pin 1) for 1Y and 2G (pin 15) for 2Y. Both are active LOW, and tie one to 5V to switch its section off.",
      "The two sections share A and B, so one select change moves both outputs at once.",
      LS_RULE],
     "sn74ls253.pdf", "Select one of four data inputs", "ls3_mux253", MUX253_SKETCH,
     [W("1G", "GND_1", True), W("B", "D3"), W("A", "D2"), W("1C0", "5V", True), W("1C1", "GND_1", True),
      W("1C2", "5V", True), W("1C3", "GND_1", True), W("1Y", "D4"),
      W("2G", "5V", True), W("2C0", "GND_1", True), W("2C1", "GND_1", True), W("2C2", "GND_1", True), W("2C3", "GND_1", True),
      W("VCC", "5V"), W("GND", "GND_1")],
     outputs_note="3-state outputs: when the output control is high, the output floats.")

# ----------------------------------------------------------------- quad XNOR, open collector, 14 pins
ORDER_266 = ["1A", "1B", "1Y", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4Y", "4A", "4B", "VCC"]
META_266 = {
    "1A": I("1A", "Gate 1 input A (pin 1)."), "1B": I("1B", "Gate 1 input B (pin 2)."),
    "1Y": O("1Y*", "Gate 1 output, open collector (pin 3): HIGH when 1A and 1B are equal."),
    "2Y": O("2Y*", "Gate 2 output, open collector (pin 4)."), "2A": I("2A", "Gate 2 input A (pin 5)."),
    "2B": I("2B", "Gate 2 input B (pin 6)."),
    "3A": I("3A", "Gate 3 input A (pin 8)."), "3B": I("3B", "Gate 3 input B (pin 9)."),
    "3Y": O("3Y*", "Gate 3 output, open collector (pin 10)."),
    "4Y": O("4Y*", "Gate 4 output, open collector (pin 11)."), "4A": I("4A", "Gate 4 input A (pin 12)."),
    "4B": I("4B", "Gate 4 input B (pin 13)."),
}
chip("74ls266", "74LS266 quad XNOR gate, open collector",
     "Four 2-input exclusive-NOR gates with open-collector outputs. Each output is HIGH when its two inputs are equal, and the outputs can be wired together to compare words.",
     ORDER_266, META_266, "SN74LS266", "Four bipolar TTL 2-input exclusive-NOR gates with open-collector outputs.",
     [["Supply", SUPPLY], ["Gates", "4 x 2-input XNOR, open collector"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (VOH max, pulled up)", "5.5 V"], ["Output low (IOL max)", "8 mA"],
      ["Output leakage (IOH max, at 5.5 V)", "100 uA"], ["Package", "DIP-14"]],
     [OC_RULE,
      "The outputs are open collector, so several of them can share one pull-up. Tying all four outputs together with one pull-up gives a 4-bit equality test (the datasheet calls this a 4-bit digital comparator).",
      "Gate 2 output is pin 4 and its inputs are pins 5 and 6, so the output comes before the inputs in the pin order. Gate 1 is the same way (output pin 3, inputs pins 1 and 2).",
      LS_RULE],
     "sn74ls266.pdf", "Print the XNOR truth table (open collector)", "ls3_tt_xnor266",
     tt_sketch("74LS266 XNOR gate 1, open collector", [2, 3], 4,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4). Uses the internal pull-up (about 35 kOhm). A real design needs 1-10 kOhm to 5 V.",
               pullup=True),
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)],
     outputs_note="Open collector: the output can only pull low. Add a pull-up resistor to the supply on each output that must go high.")
