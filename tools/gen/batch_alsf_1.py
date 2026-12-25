"""Batch alsf_1 (ti-als-f): 74ALS (advanced low-power Schottky) and 74F (Fast) logic in DIP packages.

Sources, all downloaded and read in this round:
- TI datasheets from https://www.ti.com/lit/ds/symlink/<part>.pdf (text extracted with PyMuPDF). Pin numbers come from
  each datasheet's "(TOP VIEW)" pin block: pins 1-7 run down the left side and pins 14-8 (or 16-9) back up the right.
  Where the datasheet also lists pin numbers on its logic symbol, they were checked against the block.
- Recommended operating conditions and electrical / switching tables of the SN74ALS00A and SN74F00 datasheets give the
  family figures quoted below. Each part's own VIH / VIL / IOH / IOL come from its own recommended-conditions table.
- KiCad Package_DIP footprints (DIP-14_W7.62mm, DIP-16_W7.62mm) for the package geometry.

Parts whose DIP pin block could not be read from the text (74ALS174/175, 74ALS240A, 74ALS245A, 74ALS373A, 74ALS374A,
74ALS273, 74F240, 74F245, 74F541, 74F573, 74F574, 74F161A, 74F283, 74F399, 74F280, 74ALS193A, 74ALS191A, 74ALS640B,
74ALS573C, 74ALS688) were left out instead of guessing their pins. The 74F02 / 74F04 / 74F08 / 74F10 / 74F32 / 74F86
"""
from common import S, pin, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
VIH_MIN = 2.0

ALS_SUPPLY = "4.5 to 5.5 V (SN74ALS, 5 V nominal)"
F_SUPPLY = "4.5 to 5.5 V (SN74F, 5 V nominal)"
ALS_IN = "Unused inputs must not float. Tie each one to GND or 5 V on purpose."
F_IN = "Unused inputs must not float. Tie each one to GND or 5 V on purpose."
ALS_FAM = ("Family figures from the SN74ALS00A datasheet: input low current IIL is -0.1 mA max (against -0.6 mA for the 74F), "
           "and propagation delay is 3 to 11 ns (tPLH) and 2 to 8 ns (tPHL) at 50 pF.")
F_FAM = ("Family figures from the SN74F00 datasheet: input low current IIL is -0.6 mA (against -0.1 mA for the 74ALS), "
         "and propagation delay is 1.6 to 6 ns (tPLH) and 1 to 5.3 ns (tPHL) at 50 pF. The 74F is the faster family.")
ALS_OUT = ("The 74ALS output is only guaranteed HIGH down to VCC minus 2 V at IOH -0.4 mA (2.5 V at 4.5 V, SN74ALS00A table). "
           "A weakly loaded HIGH can read as LOW, so check the level with a meter before you trust it.")
F_OUT = ("The 74F output is guaranteed HIGH down to 2.5 V at IOH -1 mA (2.7 V at 4.75 V, SN74F00 table) and can sink 20 mA "
         "(IOL, 0.5 V max). Never short an output: the datasheet's IOS is -60 to -150 mA.")


def I(name, text):
    return ("sig_in", name, text)


def O(name, text):
    return ("sig_out", name, text)


def NC(text="No internal connection. Leave it open."):
    return ("nc", "NC", text)


GND_META = ("gnd", "GND", "Ground.")
VCC_META = ("power", "VCC", "Supply. Put a 100 nF capacitor from here to GND, close to the chip.")


def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


def gate_wire(ins, out, ties):
    """ins: {input label: Uno pin}, out: (output label, Uno pin), ties: input labels tied to GND (unused)."""
    w = [W("VCC", "5V"), W("GND", "GND_1")]
    for lab, p in ins.items():
        w.append(W(lab, p))
    w.append(W(out[0], out[1]))
    for lab in ties:
        w.append(W(lab, "GND_1", True))
    return w


def chip(cid, name, summary, order, meta, label, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch,
         wiring, family, dip_n=None, outputs_note="", model_extra="", temp_note=None):
    n = len(order)
    assert n in (14, 16), (cid, n)
    pins = []
    for i, lab in enumerate(order, start=1):
        if lab == "GND":
            kind, nm, tx = GND_META
        elif lab == "VCC":
            kind, nm, tx = VCC_META
        else:
            kind, nm, tx = meta[lab]
        if kind == "power":
            p = pin(lab, nm, "power", tx, [f"pin {i}", "4.5-5.5 V"], accepts=[4.5, 5.5])
        elif kind == "gnd":
            p = pin(lab, nm, "gnd", tx, [f"pin {i}"])
        elif kind == "sig_in":
            p = pin(lab, nm, "sig_in", tx, [f"pin {i}"], min_high_v=VIH_MIN)
        elif kind == "sig_out":
            p = pin(lab, nm, "sig_out", tx, [f"pin {i}"], drives_v="vcc")
        elif kind == "nc":
            p = pin(lab, nm, "nc", tx, [f"pin {i}"])
        else:
            raise ValueError(kind)
        pins.append(p)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    fam_name = "74ALS" if family == "ALS" else "74F"
    data = dict(
        name=name, category="ic", summary=summary, interfaces=["Logic"],
        camera=[14, 26, 30] if n <= 16 else [18, 34, 36],
        specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
        model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                     "Pin names and numbering follow the TI datasheet's TOP VIEW pin block (pin 1 at the notch)." + model_extra),
        sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers, function table, recommended operating conditions, family figures" + (", switching characteristics (max clock)" if any(k.startswith(("Max clock", "Count frequency", "Shift clock")) for k, _ in specs) else "")),
                 S(f"KiCad footprint DIP-{n}_W7.62mm", "https://gitlab.com/kicad/libraries/kicad-footprints/-/raw/master/" + fp,
                   "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    data["outputs_note"] = outputs_note or (ALS_OUT if family == "ALS" else F_OUT)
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
  pinMode(OUT, INPUT);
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


def tt_sketch(title, ins, out, how):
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
        "@COMBOS@": str(1 << n),
        "@N1@": str(n - 1),
    }.items():
        s = s.replace(key, val)
    return s


def G2(g, x):
    return I(f"{g}{x}", f"Gate {g} input {x}.")


# Meta dictionaries: the chip() call only looks up the labels that appear in its pin order.
META_G2 = {f"{g}{x}": G2(g, x) for g in "1234" for x in "AB"}
META_G2.update({f"{g}Y": O(f"{g}Y", f"Gate {g} output.") for g in "1234"})
META_G3 = {f"{g}{x}": I(f"{g}{x}", f"Gate {g} input {x}.") for g in "123" for x in "ABC"}
META_G3.update({f"{g}Y": O(f"{g}Y", f"Gate {g} output.") for g in "123"})
META_G4 = {f"{g}{x}": I(f"{g}{x}", f"Gate {g} input {x}.") for g in "12" for x in "ABCD"}
META_G4.update({"1Y": O("1Y", "Gate 1 output."), "2Y": O("2Y", "Gate 2 output.")})
META_G4.update({"NC1": NC("Pin 3: no internal connection."), "NC2": NC("Pin 11: no internal connection.")})
META_INV = {f"{g}A": I(f"{g}A", f"Inverter {g} input.") for g in "123456"}
META_INV.update({f"{g}Y": O(f"{g}Y", f"Inverter {g} output (inverted input).") for g in "123456"})

# ----------------------------------------------------------------------------- 74ALS gates
ORDER_00 = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"]
ORDER_02 = ["1Y", "1A", "1B", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4A", "4B", "4Y", "VCC"]
ORDER_04 = ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"]
ORDER_10 = ["1A", "1B", "2A", "2B", "2C", "2Y", "GND", "3Y", "3A", "3B", "3C", "1Y", "1C", "VCC"]
ORDER_20 = ["1A", "1B", "NC1", "1C", "1D", "1Y", "GND", "2Y", "2A", "2B", "NC2", "2C", "2D", "VCC"]

# 74ALS00A: NAND
chip("74als00a", "74ALS00A quad 2-input NAND gate",
     "Four 2-input NAND gates in the 74ALS family, 5 V only. An output goes LOW only when both of its inputs are HIGH.",
     ORDER_00, META_G2, "SN74ALS00A",
     "Four bipolar 2-input NAND gates (advanced low-power Schottky process).",
     [["Supply", ALS_SUPPLY], ["Gates", "4 x 2-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["Gate 1 is pins 1, 2 and 3 (inputs 1A and 1B, output 1Y). Pin 3 is an output. Check the numbers before you wire.",
      ALS_IN, ALS_FAM],
     "sn74als00a.pdf", "Print the NAND truth table", "alsf_tt_nand00a",
     tt_sketch("74ALS00A NAND gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "ALS")

# 74ALS02A: NOR
chip("74als02a", "74ALS02A quad 2-input NOR gate",
     "Four 2-input NOR gates in the 74ALS family, 5 V only. An output goes HIGH only when both of its inputs are LOW.",
     ORDER_02, META_G2, "SN74ALS02A",
     "Four bipolar 2-input NOR gates.",
     [["Supply", ALS_SUPPLY], ["Gates", "4 x 2-input NOR"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["The output pin comes first in the pin order on this chip: gate 1 is output pin 1 and inputs pins 2 and 3. Pins 2 and 3 are not outputs.",
      "A NOR gate's output is HIGH only when both inputs are LOW. A floating input is not LOW, so tie unused inputs on purpose.",
      ALS_FAM],
     "sn74als02a.pdf", "Print the NOR truth table", "alsf_tt_nor02a",
     tt_sketch("74ALS02A NOR gate 1", [2, 3], 4, "Gate 1: A = pin 2 (D2), B = pin 3 (D3), Y = pin 1 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "ALS")

# 74ALS04B: hex inverter
chip("74als04b", "74ALS04B hex inverter",
     "Six inverters in the 74ALS family, 5 V only. The output is the opposite of the input.",
     ORDER_04, META_INV, "SN74ALS04B",
     "Six bipolar inverters (one input and one output each).",
     [["Supply", ALS_SUPPLY], ["Gates", "6 x inverter"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["Inverter 1 is pin 1 (input) and pin 2 (output). The order is input, output, input, output, so the inputs are the odd pins (1, 3, 5, 9, 11, 13).",
      "An inverter input that is left open is not a safe logic level. Tie every unused input to GND.",
      ALS_FAM],
     "sn74als04b.pdf", "Print the inverter truth table", "alsf_tt_inv04b",
     tt_sketch("74ALS04B inverter 1", [2], 3, "Inverter 1: input = pin 1 (D2), output = pin 2 (D3)."),
     gate_wire({"1A": "D2"}, ("1Y", "D3"), ["2A", "3A", "4A", "5A", "6A"]),
     "ALS")

# 74ALS08: AND
chip("74als08", "74ALS08 quad 2-input AND gate",
     "Four 2-input AND gates in the 74ALS family, 5 V only. An output goes HIGH only when both of its inputs are HIGH.",
     ORDER_00, META_G2, "SN74ALS08",
     "Four bipolar 2-input AND gates.",
     [["Supply", ALS_SUPPLY], ["Gates", "4 x 2-input AND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["The 74ALS08 and 74ALS00A have the same pin layout but opposite logic: the 08 is AND, the 00 is NAND. Use the part name on the label.",
      ALS_IN, ALS_FAM],
     "sn74als08.pdf", "Print the AND truth table", "alsf_tt_and08",
     tt_sketch("74ALS08 AND gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "ALS")

# 74ALS10A: triple 3-input NAND
chip("74als10a", "74ALS10A triple 3-input NAND gate",
     "Three 3-input NAND gates in the 74ALS family, 5 V only. The output is LOW only when all three inputs are HIGH.",
     ORDER_10, META_G3, "SN74ALS10A",
     "Three bipolar 3-input NAND gates.",
     [["Supply", ALS_SUPPLY], ["Gates", "3 x 3-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["Gate 1's third input (1C) is pin 13, not pin 3. Pin 3 is gate 2's first input (2A). Count the pins before you wire.",
      "Gate 1's output (1Y) is pin 12. The output pins are 6, 8 and 12.",
      ALS_IN + " " + ALS_FAM],
     "sn74als10a.pdf", "Print the 3-input NAND truth table", "alsf_tt_nand10a",
     tt_sketch("74ALS10A NAND gate 1", [2, 3, 4], 5,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 13 (D4), Y = pin 12 (D5)."),
     gate_wire({"1A": "D2", "1B": "D3", "1C": "D4"}, ("1Y", "D5"), ["2A", "2B", "2C", "3A", "3B", "3C"]),
     "ALS")

# 74ALS11A: triple 3-input AND
chip("74als11a", "74ALS11A triple 3-input AND gate",
     "Three 3-input AND gates in the 74ALS family, 5 V only. The output is HIGH only when all three inputs are HIGH.",
     ORDER_10, META_G3, "SN74ALS11A",
     "Three bipolar 3-input AND gates.",
     [["Supply", ALS_SUPPLY], ["Gates", "3 x 3-input AND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["Same pin layout as the 74ALS10A NAND: gate 1 takes pins 1, 2 and 13, and its output is pin 12.",
      "The 74ALS11A is AND, the 74ALS10A is NAND. Read the label before you assume the output polarity.",
      ALS_IN + " " + ALS_FAM],
     "sn74als11a.pdf", "Print the 3-input AND truth table", "alsf_tt_and11a",
     tt_sketch("74ALS11A AND gate 1", [2, 3, 4], 5,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 13 (D4), Y = pin 12 (D5)."),
     gate_wire({"1A": "D2", "1B": "D3", "1C": "D4"}, ("1Y", "D5"), ["2A", "2B", "2C", "3A", "3B", "3C"]),
     "ALS")

# 74ALS20A: dual 4-input NAND
chip("74als20a", "74ALS20A dual 4-input NAND gate",
     "Two 4-input NAND gates in the 74ALS family, 5 V only. The output is LOW only when all four inputs are HIGH.",
     ORDER_20, META_G4, "SN74ALS20A",
     "Two bipolar 4-input NAND gates. Pins 3 and 11 are not connected.",
     [["Supply", ALS_SUPPLY], ["Gates", "2 x 4-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["Pins 3 and 11 are not connected inside the chip. Leave them open, do not use them as inputs.",
      "Gate 1 has inputs 1A, 1B, 1C, 1D on pins 1, 2, 4, 5 and output 1Y on pin 6. Pin 3 sits between the inputs and is not an input.",
      ALS_IN + " " + ALS_FAM],
     "sn74als20a.pdf", "Print the 4-input NAND truth table", "alsf_tt_nand20a",
     tt_sketch("74ALS20A NAND gate 1", [2, 3, 4, 5], 6,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 4 (D4), D = pin 5 (D5), Y = pin 6 (D6)."),
     gate_wire({"1A": "D2", "1B": "D3", "1C": "D4", "1D": "D5"}, ("1Y", "D6"), ["2A", "2B", "2C", "2D"]),
     "ALS")

# 74ALS21A: dual 4-input AND
chip("74als21a", "74ALS21A dual 4-input AND gate",
     "Two 4-input AND gates in the 74ALS family, 5 V only. The output is HIGH only when all four inputs are HIGH.",
     ORDER_20, META_G4, "SN74ALS21A",
     "Two bipolar 4-input AND gates. Pins 3 and 11 are not connected.",
     [["Supply", ALS_SUPPLY], ["Gates", "2 x 4-input AND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["The 74ALS21A has the same pin layout as the 74ALS20A, but it is AND, not NAND. Its output is HIGH only when all four inputs are HIGH.",
      "Pins 3 and 11 are not connected. Leave them open.",
      ALS_IN + " " + ALS_FAM],
     "sn74als21a.pdf", "Print the 4-input AND truth table", "alsf_tt_and21a",
     tt_sketch("74ALS21A AND gate 1", [2, 3, 4, 5], 6,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 4 (D4), D = pin 5 (D5), Y = pin 6 (D6)."),
     gate_wire({"1A": "D2", "1B": "D3", "1C": "D4", "1D": "D5"}, ("1Y", "D6"), ["2A", "2B", "2C", "2D"]),
     "ALS")

# 74ALS27A: triple 3-input NOR (same pin layout as 74ALS10A)
chip("74als27a", "74ALS27A triple 3-input NOR gate",
     "Three 3-input NOR gates in the 74ALS family, 5 V only. The output is HIGH only when all three inputs are LOW.",
     ORDER_10, META_G3, "SN74ALS27A",
     "Three bipolar 3-input NOR gates.",
     [["Supply", ALS_SUPPLY], ["Gates", "3 x 3-input NOR"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["Gate 1 is pins 1, 2 and 13 (inputs) and pin 12 (output). Gate 2's first input is pin 3, which is easy to mix up with pin 13.",
      "A NOR output is HIGH only with every input LOW. Any input held HIGH forces the output LOW.",
      ALS_IN + " " + ALS_FAM],
     "sn74als27a.pdf", "Print the 3-input NOR truth table", "alsf_tt_nor27a",
     tt_sketch("74ALS27A NOR gate 1", [2, 3, 4], 5,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 13 (D4), Y = pin 12 (D5)."),
     gate_wire({"1A": "D2", "1B": "D3", "1C": "D4"}, ("1Y", "D5"), ["2A", "2B", "2C", "3A", "3B", "3C"]),
     "ALS")

# 74ALS32: quad OR
chip("74als32", "74ALS32 quad 2-input OR gate",
     "Four 2-input OR gates in the 74ALS family, 5 V only. An output goes HIGH when either of its inputs is HIGH.",
     ORDER_00, META_G2, "SN74ALS32",
     "Four bipolar 2-input OR gates.",
     [["Supply", ALS_SUPPLY], ["Gates", "4 x 2-input OR"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["Same pin layout as the 74ALS00A NAND and the 74ALS08 AND: the part number on the chip decides the logic.",
      ALS_IN, ALS_FAM],
     "sn74als32.pdf", "Print the OR truth table", "alsf_tt_or32",
     tt_sketch("74ALS32 OR gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "ALS")

# 74ALS86: quad XOR
chip("74als86", "74ALS86 quad 2-input XOR gate",
     "Four 2-input exclusive-OR gates in the 74ALS family, 5 V only. An output is HIGH when its two inputs differ.",
     ORDER_00, META_G2, "SN74ALS86",
     "Four bipolar 2-input exclusive-OR gates.",
     [["Supply", ALS_SUPPLY], ["Gates", "4 x 2-input XOR"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Package", "DIP-14"]],
     ["An XOR output is HIGH only when the two inputs differ. Tie one input HIGH and the gate becomes an inverter; tie it LOW and it passes the input through.",
      ALS_IN, ALS_FAM],
     "sn74als86.pdf", "Print the XOR truth table", "alsf_tt_xor86",
     tt_sketch("74ALS86 XOR gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "ALS")

# ----------------------------------------------------------------------------- 74ALS flip-flops
ORDER_74A = ["1CLR", "1D", "1CLK", "1PRE", "1Q", "1QN", "GND", "2QN", "2Q", "2PRE", "2CLK", "2D", "2CLR", "VCC"]
META_74A = {
    "1CLR": I("1CLR", "Gate 1 clear, active LOW: forces 1Q LOW."),
    "1D": I("1D", "Gate 1 data input: copied to 1Q on the rising clock edge."),
    "1CLK": I("1CLK", "Gate 1 clock. The flip-flop changes only on the positive (rising) edge."),
    "1PRE": I("1PRE", "Gate 1 preset, active LOW: forces 1Q HIGH."),
    "1Q": O("1Q", "Gate 1 output."),
    "1QN": O("1Q*", "Gate 1 complement output (the datasheet's 1Q-bar)."),
    "2QN": O("2Q*", "Gate 2 complement output (the datasheet's 2Q-bar)."),
    "2Q": O("2Q", "Gate 2 output."),
    "2PRE": I("2PRE", "Gate 2 preset, active LOW."),
    "2CLK": I("2CLK", "Gate 2 clock. Rising edge."),
    "2D": I("2D", "Gate 2 data input."),
    "2CLR": I("2CLR", "Gate 2 clear, active LOW."),
}
chip("74als74a", "74ALS74A dual D flip-flop",
     "Two positive-edge D flip-flops with preset and clear, in the 74ALS family, 5 V only. Q follows D only on the rising clock edge.",
     ORDER_74A, META_74A, "SN74ALS74A",
     "Two bipolar positive-edge-triggered D flip-flops with active-low preset and clear.",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "2 x D, positive edge"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 34 MHz guaranteed (no typical value given)"],
      ["Package", "DIP-14"]],
     ["Q changes only on the rising edge of CLK. Changing D while CLK is LOW or HIGH does nothing to Q until the next rising edge.",
      "PRE and CLR are active LOW and override the clock. Tie them HIGH (to 5 V) when you do not use them. A LOW on either one forces the output.",
      "The 'QN' pin is the complement (Q-bar) of Q. It is the datasheet's 1Q with an overbar, so it is the opposite of pin 5."],
     "sn74als74a.pdf", "Show the D flip-flop capturing data on the rising edge", "alsf_dff74a",
     """
// 74ALS74A: dual D flip-flop, gate 1 only.
// Wiring: 1D = D2, 1CLK = D3, 1Q = D4. 1CLR and 1PRE are tied HIGH (inactive).
// Q may change only on the rising edge of CLK.
const int D_PIN = 2;
const int CLK_PIN = 3;
const int Q_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(D_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);          // change D while CLK is LOW
    delay(5);
    Serial.print("D=");
    Serial.print(d);
    Serial.print(" before edge, Q=");
    Serial.print(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, HIGH);     // rising edge captures D
    delay(5);
    Serial.print("  after rising edge, Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("1CLR", "5V", True), W("1PRE", "5V", True),
      W("1D", "D2"), W("1CLK", "D3"), W("1Q", "D4"),
      W("2CLR", "5V", True), W("2PRE", "5V", True), W("2D", "GND_1", True), W("2CLK", "GND_1", True)],
     "ALS")

ORDER_109 = ["1CLR", "1J", "1K", "1CLK", "1PRE", "1Q", "1QN", "GND", "2QN", "2Q", "2PRE", "2CLK", "2K", "2J", "2CLR", "VCC"]
META_109 = {
    "1CLR": I("1CLR", "Gate 1 clear, active LOW."), "1J": I("1J", "Gate 1 J input."), "1K": I("1K", "Gate 1 K input."),
    "1CLK": I("1CLK", "Gate 1 clock. Rising edge."), "1PRE": I("1PRE", "Gate 1 preset, active LOW."),
    "1Q": O("1Q", "Gate 1 output."), "1QN": O("1Q*", "Gate 1 complement output."),
    "2QN": O("2Q*", "Gate 2 complement output."), "2Q": O("2Q", "Gate 2 output."),
    "2PRE": I("2PRE", "Gate 2 preset, active LOW."), "2CLK": I("2CLK", "Gate 2 clock. Rising edge."),
    "2K": I("2K", "Gate 2 K input."), "2J": I("2J", "Gate 2 J input."), "2CLR": I("2CLR", "Gate 2 clear, active LOW."),
}
chip("74als109a", "74ALS109A dual JK flip-flop",
     "Two JK flip-flops with preset and clear, rising-edge clocked, in the 74ALS family. With J and K both HIGH, Q toggles on every rising clock edge.",
     ORDER_109, META_109, "SN74ALS109A",
     "Two bipolar positive-edge-triggered JK flip-flops with active-low preset and clear.",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "2 x JK, positive edge"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-16"]],
     ["Pin 1 is gate 1's clear (1CLR, active LOW). Gate 1's J and K inputs are pins 2 and 3, and its clock is pin 4, so check the order before wiring.",
      "With J = K = HIGH the flip-flop toggles on each rising clock edge. With J = K = LOW it holds. J = HIGH and K = LOW sets Q to 1.",
      ALS_IN + " " + ALS_FAM],
     "sn74als109a.pdf", "Show the JK flip-flop toggling on the rising edge", "alsf_jk109a",
     """
// 74ALS109A: JK flip-flop, gate 1. J = K = HIGH (tied to 5 V), so Q toggles on every rising edge of CLK.
// Wiring: 1CLK = D2, 1Q = D3. 1CLR, 1PRE, 1J and 1K are tied HIGH.
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  for (int n = 0; n < 6; n++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge: Q toggles
    delay(5);
    Serial.print("Q after rising edge: ");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("1CLR", "5V", True), W("1PRE", "5V", True), W("1J", "5V", True),
      W("1K", "5V", True), W("1CLK", "D2"), W("1Q", "D3"),
      W("2CLR", "5V", True), W("2PRE", "5V", True), W("2J", "5V", True), W("2K", "5V", True),
      W("2CLK", "GND_1", True)],
     "ALS")

ORDER_112 = ["1CLK", "1K", "1J", "1PRE", "1Q", "1QN", "2QN", "GND", "2Q", "2PRE", "2J", "2K", "2CLK", "2CLR", "1CLR", "VCC"]
META_112 = {
    "1CLK": I("1CLK", "Gate 1 clock. The flip-flop changes on the NEGATIVE (falling) edge."),
    "1K": I("1K", "Gate 1 K input."), "1J": I("1J", "Gate 1 J input."), "1PRE": I("1PRE", "Gate 1 preset, active LOW."),
    "1Q": O("1Q", "Gate 1 output."), "1QN": O("1Q*", "Gate 1 complement output."),
    "2QN": O("2Q*", "Gate 2 complement output."), "2Q": O("2Q", "Gate 2 output."),
    "2PRE": I("2PRE", "Gate 2 preset, active LOW."), "2J": I("2J", "Gate 2 J input."), "2K": I("2K", "Gate 2 K input."),
    "2CLK": I("2CLK", "Gate 2 clock. Falling edge."), "2CLR": I("2CLR", "Gate 2 clear, active LOW."),
    "1CLR": I("1CLR", "Gate 1 clear, active LOW."),
}
chip("74als112a", "74ALS112A dual JK flip-flop (falling edge)",
     "Two JK flip-flops with preset and clear that change on the FALLING clock edge, in the 74ALS family. Pin order differs from the 74ALS109A.",
     ORDER_112, META_112, "SN74ALS112A",
     "Two bipolar negative-edge-triggered JK flip-flops with active-low preset and clear.",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "2 x JK, negative edge"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-16"]],
     ["This chip is the FALLING-edge JK. The 74ALS109A is the rising-edge JK. The two have different pin orders: here the clock is pin 1 and the clear is pin 15.",
      "Q changes when CLK goes from HIGH to LOW. A slow fall or a bounce from a switch will clock it more than once.",
      ALS_IN + " " + ALS_FAM],
     "sn74als112a.pdf", "Show the JK flip-flop toggling on the falling edge", "alsf_jk112a",
     """
// 74ALS112A: JK flip-flop, gate 1, falling-edge clock. J = K = HIGH, so Q toggles on every falling edge of CLK.
// Wiring: 1CLK = D2, 1Q = D3. 1CLR, 1PRE, 1J and 1K are tied HIGH.
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, HIGH);
}

void loop() {
  for (int n = 0; n < 6; n++) {
    digitalWrite(CLK_PIN, LOW);      // falling edge: Q toggles
    delay(5);
    Serial.print("Q after falling edge: ");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("1CLR", "5V", True), W("1PRE", "5V", True), W("1J", "5V", True),
      W("1K", "5V", True), W("1CLK", "D2"), W("1Q", "D3"),
      W("2CLR", "5V", True), W("2PRE", "5V", True), W("2J", "5V", True), W("2K", "5V", True),
      W("2CLK", "5V", True)],
     "ALS")

# ----------------------------------------------------------------------------- 74ALS MSI
ORDER_138 = ["A", "B", "C", "G2A", "G2B", "G1", "Y7", "GND", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "Y0", "VCC"]
META_138 = {
    "A": I("A", "Address bit A (LSB)."), "B": I("B", "Address bit B."), "C": I("C", "Address bit C (MSB)."),
    "G2A": I("G2A", "Enable, active LOW. Both G2A and G2B must be LOW for the decoder to work."),
    "G2B": I("G2B", "Enable, active LOW."), "G1": I("G1", "Enable, active HIGH."),
    **{f"Y{i}": O(f"Y{i}", f"Output {i}, active LOW: LOW only when the address is {i} and the decoder is enabled.") for i in range(8)},
}
chip("74als138a", "74ALS138A 3-to-8 line decoder",
     "A 3-to-8 decoder in the 74ALS family. Three address bits pick one of eight outputs, and that output goes LOW.",
     ORDER_138, META_138, "SN74ALS138A",
     "Bipolar 3-line to 8-line decoder/demultiplexer with three enable inputs.",
     [["Supply", ALS_SUPPLY], ["Outputs", "8 active-LOW"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-16"]],
     ["The outputs are active LOW: the selected output goes LOW and the other seven stay HIGH.",
      "Enables: G1 must be HIGH and G2A and G2B must be LOW. If you leave G2A or G2B floating, the decoder may stay off.",
      "The output pins are not in count order: Y0 is pin 15 and Y7 is pin 7."],
     "sn74als138a.pdf", "Print which of the 8 outputs is LOW for each address", "alsf_dec138a",
     """
// 74ALS138A: 3-to-8 decoder. Address A = D2 (LSB), B = D3, C = D4 (MSB).
// Enables: G1 tied HIGH, G2A and G2B tied LOW (decoder enabled).
// Outputs Y0..Y7 are on D5..D12. They are active LOW: exactly one reads LOW for each address.
const int SEL[3] = {2, 3, 4};
const int Y[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(SEL[i], OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Y[i], INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(SEL[0], v & 1);
    digitalWrite(SEL[1], (v >> 1) & 1);
    digitalWrite(SEL[2], (v >> 2) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(v);
    Serial.print(" -> LOW output: Y");
    for (int i = 0; i < 8; i++) {
      if (digitalRead(Y[i]) == LOW) {
        Serial.println(i);
      }
    }
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("A", "D2"), W("B", "D3"), W("C", "D4"),
      W("G1", "5V", True), W("G2A", "GND_1", True), W("G2B", "GND_1", True),
      W("Y0", "D5"), W("Y1", "D6"), W("Y2", "D7"), W("Y3", "D8"), W("Y4", "D9"), W("Y5", "D10"),
      W("Y6", "D11"), W("Y7", "D12")],
     "ALS")

ORDER_139 = ["1G", "1A", "1B", "1Y0", "1Y1", "1Y2", "1Y3", "GND", "2Y3", "2Y2", "2Y1", "2Y0", "2B", "2A", "2G", "VCC"]
META_139 = {
    "1G": I("1G", "Gate 1 enable, active LOW. Tie LOW to decode."), "1A": I("1A", "Gate 1 address A (LSB)."),
    "1B": I("1B", "Gate 1 address B (MSB)."),
    "1Y0": O("1Y0", "Output 0, active LOW."), "1Y1": O("1Y1", "Output 1, active LOW."),
    "1Y2": O("1Y2", "Output 2, active LOW."), "1Y3": O("1Y3", "Output 3, active LOW."),
    "2Y3": O("2Y3", "Gate 2 output 3, active LOW."), "2Y2": O("2Y2", "Gate 2 output 2, active LOW."),
    "2Y1": O("2Y1", "Gate 2 output 1, active LOW."), "2Y0": O("2Y0", "Gate 2 output 0, active LOW."),
    "2B": I("2B", "Gate 2 address B (MSB)."), "2A": I("2A", "Gate 2 address A (LSB)."),
    "2G": I("2G", "Gate 2 enable, active LOW."),
}
chip("74als139", "74ALS139 dual 2-to-4 line decoder",
     "Two independent 2-to-4 decoders in the 74ALS family. Each one turns a 2-bit address into one of four active-LOW outputs.",
     ORDER_139, META_139, "SN74ALS139",
     "Bipolar dual 2-line to 4-line decoder/demultiplexer with active-low enables and outputs.",
     [["Supply", ALS_SUPPLY], ["Decoders", "2 x 2-to-4, active LOW"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-16"]],
     ["Pin 1 is gate 1's enable (1G), and pin 15 is gate 2's enable (2G). Pins 1 and 15 are both enables, not addresses.",
      "The outputs are active LOW: the selected output goes LOW, the other three stay HIGH. A disabled gate (enable HIGH) keeps all four outputs HIGH.",
      "Gate 2's address pins are 2B (pin 13) and 2A (pin 14), the reverse of gate 1's A-then-B order. Read the pin numbers, not the label order."],
     "sn74als139.pdf", "Print the active-LOW output of gate 1 for each address", "alsf_dec139",
     """
// 74ALS139: dual 2-to-4 decoder, gate 1 only. Address A = D2 (LSB), B = D3 (MSB).
// Enable 1G is tied LOW (enabled). Outputs 1Y0..1Y3 are on D4..D7, active LOW.
const int A_PIN = 2;
const int B_PIN = 3;
const int Y[4] = {4, 5, 6, 7};

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Y[i], INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    digitalWrite(A_PIN, v & 1);
    digitalWrite(B_PIN, (v >> 1) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(v);
    Serial.print(" -> LOW output: 1Y");
    for (int i = 0; i < 4; i++) {
      if (digitalRead(Y[i]) == LOW) {
        Serial.println(i);
      }
    }
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("1G", "GND_1", True), W("1A", "D2"), W("1B", "D3"),
      W("1Y0", "D4"), W("1Y1", "D5"), W("1Y2", "D6"), W("1Y3", "D7"),
      W("2G", "5V", True), W("2A", "GND_1", True), W("2B", "GND_1", True)],
     "ALS")

ORDER_151 = ["D3", "D2", "D1", "D0", "Y", "W", "G", "GND", "C", "B", "A", "D7", "D6", "D5", "D4", "VCC"]
META_151 = {
    "D0": I("D0", "Data input 0 (selected when A, B, C = 000)."), "D1": I("D1", "Data input 1."),
    "D2": I("D2", "Data input 2."), "D3": I("D3", "Data input 3."), "D4": I("D4", "Data input 4."),
    "D5": I("D5", "Data input 5."), "D6": I("D6", "Data input 6."), "D7": I("D7", "Data input 7."),
    "A": I("A", "Select A (LSB)."), "B": I("B", "Select B."), "C": I("C", "Select C (MSB)."),
    "G": I("G", "Strobe, active LOW. HIGH forces W HIGH and Y LOW."),
    "Y": O("Y", "True output: the selected data input."),
    "W": O("W", "Complement output: the inverse of Y."),
}
chip("74als151", "74ALS151 8-to-1 multiplexer",
     "An 8-to-1 data selector in the 74ALS family. Three select bits pick one of eight data inputs and send it to Y, with the inverse on W.",
     ORDER_151, META_151, "SN74ALS151",
     "Bipolar 8-line to 1-line data selector with complementary outputs and an active-low strobe.",
     [["Supply", ALS_SUPPLY], ["Data inputs", "8"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"], ["Package", "DIP-16"]],
     ["The select bits are not in count order on the pins: A is pin 11, B is pin 10 and C is pin 9. A is the least significant bit.",
      "The strobe G is active LOW. Tie it LOW to make the chip select a data input. A HIGH on G forces Y LOW.",
      "On the SN74ALS151 the output is high-drive (IOH -2.6 mA, IOL 24 mA): it can drive more current than the other 74ALS gates, but a LED still needs a resistor."],
     "sn74als151.pdf", "Select each data input and print Y and W", "alsf_mux151",
     """
// 74ALS151: 8-to-1 multiplexer. Select A = D2 (LSB), B = D3, C = D4 (MSB). Output Y = D5, complement W = D6.
// D0 is tied HIGH (5 V) and D1..D7 are tied LOW, so Y = 1 only when the select is 000.
const int SEL[3] = {2, 3, 4};
const int Y_PIN = 5;
const int W_PIN = 6;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(SEL[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
  pinMode(W_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(SEL[0], v & 1);
    digitalWrite(SEL[1], (v >> 1) & 1);
    digitalWrite(SEL[2], (v >> 2) & 1);
    delay(5);
    Serial.print("select ");
    Serial.print(v);
    Serial.print(": Y=");
    Serial.print(digitalRead(Y_PIN));
    Serial.print(" W=");
    Serial.println(digitalRead(W_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("D0", "5V", True),
      W("D1", "GND_1", True), W("D2", "GND_1", True), W("D3", "GND_1", True), W("D4", "GND_1", True),
      W("D5", "GND_1", True), W("D6", "GND_1", True), W("D7", "GND_1", True),
      W("G", "GND_1", True), W("A", "D2"), W("B", "D3"), W("C", "D4"),
      W("Y", "D5"), W("W", "D6")],
     "ALS")

ORDER_153 = ["1G", "B", "1C3", "1C2", "1C1", "1C0", "1Y", "GND", "2Y", "2C0", "2C1", "2C2", "2C3", "A", "2G", "VCC"]
META_153 = {
    "1G": I("1G", "Gate 1 strobe, active LOW. HIGH forces 1Y LOW."),
    "B": I("B", "Common select B (MSB), shared by both 4-to-1 selectors."),
    "A": I("A", "Common select A (LSB), shared by both 4-to-1 selectors."),
    "1C3": I("1C3", "Gate 1 data input 3."), "1C2": I("1C2", "Gate 1 data input 2."),
    "1C1": I("1C1", "Gate 1 data input 1."), "1C0": I("1C0", "Gate 1 data input 0."),
    "1Y": O("1Y", "Gate 1 output."),
    "2Y": O("2Y", "Gate 2 output."),
    "2C0": I("2C0", "Gate 2 data input 0."), "2C1": I("2C1", "Gate 2 data input 1."),
    "2C2": I("2C2", "Gate 2 data input 2."), "2C3": I("2C3", "Gate 2 data input 3."),
    "2G": I("2G", "Gate 2 strobe, active LOW."),
}
chip("74als153", "74ALS153 dual 4-to-1 multiplexer",
     "Two 4-to-1 data selectors in the 74ALS family that share the select bits A and B. Each has its own active-LOW strobe.",
     ORDER_153, META_153, "SN74ALS153",
     "Bipolar dual 4-line to 1-line data selector with shared select inputs and separate strobes.",
     [["Supply", ALS_SUPPLY], ["Selectors", "2 x 4-to-1, shared A/B"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"], ["Package", "DIP-16"]],
     ["Select A is pin 14 and select B is pin 2. A is the least significant bit. Both gates use the same A and B pins.",
      "Each strobe (1G, 2G) is active LOW. Tie a strobe HIGH to disable its half of the chip.",
      "This is a high-drive 74ALS (IOH -2.6 mA, IOL 24 mA on the SN74 version): it sinks more current than the 74ALS gates."],
     "sn74als153.pdf", "Select each data input of gate 1 and print Y", "alsf_mux153",
     """
// 74ALS153: dual 4-to-1 multiplexer, gate 1 only. Select A = D2 (LSB), B = D3 (MSB). Output 1Y = D4.
// 1C0 is tied HIGH and 1C1..1C3 are tied LOW, so 1Y = 1 only when the select is 0 (A = 0, B = 0).
// 1G is tied LOW (enabled). Gate 2 is disabled (2G tied HIGH).
const int A_PIN = 2;
const int B_PIN = 3;
const int Y_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    digitalWrite(A_PIN, v & 1);
    digitalWrite(B_PIN, (v >> 1) & 1);
    delay(5);
    Serial.print("select ");
    Serial.print(v);
    Serial.print(": 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("1G", "GND_1", True), W("1C0", "5V", True),
      W("1C1", "GND_1", True), W("1C2", "GND_1", True), W("1C3", "GND_1", True),
      W("A", "D2"), W("B", "D3"), W("1Y", "D4"),
      W("2G", "5V", True), W("2C0", "GND_1", True), W("2C1", "GND_1", True),
      W("2C2", "GND_1", True), W("2C3", "GND_1", True)],
     "ALS")

ORDER_157 = ["AB", "1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3B", "3A", "4Y", "4B", "4A", "G", "VCC"]
META_157 = {
    "AB": I("AB", "Common select (A/B). LOW picks the A inputs, HIGH picks the B inputs."),
    "G": I("G", "Strobe, active LOW. HIGH forces every output LOW."),
    "1A": I("1A", "Gate 1 data input A."), "1B": I("1B", "Gate 1 data input B."), "1Y": O("1Y", "Gate 1 output."),
    "2A": I("2A", "Gate 2 data input A."), "2B": I("2B", "Gate 2 data input B."), "2Y": O("2Y", "Gate 2 output."),
    "3Y": O("3Y", "Gate 3 output."), "3B": I("3B", "Gate 3 data input B."), "3A": I("3A", "Gate 3 data input A."),
    "4Y": O("4Y", "Gate 4 output."), "4B": I("4B", "Gate 4 data input B."), "4A": I("4A", "Gate 4 data input A."),
}
chip("74als157a", "74ALS157A quad 2-to-1 multiplexer",
     "Four 2-to-1 data selectors in the 74ALS family. One shared select picks the A or B input for all four outputs, and the strobe clears them.",
     ORDER_157, META_157, "SN74ALS157A",
     "Bipolar quad 2-line to 1-line data selector with a common select and an active-low strobe. True (non-inverting) data.",
     [["Supply", ALS_SUPPLY], ["Selectors", "4 x 2-to-1"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-16"]],
     ["Pin 1 is the shared select (A/B), and pin 15 is the strobe (G). The strobe is active LOW: HIGH forces every output LOW.",
      "The 74ALS157A passes true data. The 74ALS158 (not this part) has the same pins with inverted outputs.",
      "All four data-input pairs share one select, so unused gates still need their inputs tied."],
     "sn74als157a.pdf", "Show gate 1 choosing between its A and B inputs", "alsf_mux157a",
     """
// 74ALS157A: quad 2-to-1 multiplexer, gate 1. Select AB = D2 (LOW picks 1A, HIGH picks 1B).
// Data 1A = D3, 1B = D4, output 1Y = D5. Strobe G is tied LOW (enabled).
const int AB_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(AB_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(AB_PIN, v & 1);
    digitalWrite(A_PIN, (v >> 1) & 1);
    digitalWrite(B_PIN, (v >> 2) & 1);
    delay(5);
    Serial.print("AB=");
    Serial.print(v & 1);
    Serial.print(" 1A=");
    Serial.print((v >> 1) & 1);
    Serial.print(" 1B=");
    Serial.print((v >> 2) & 1);
    Serial.print(" -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("AB", "D2"), W("G", "GND_1", True),
      W("1A", "D3"), W("1B", "D4"), W("1Y", "D5"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)],
     "ALS")

ORDER_161 = ["CLR", "CLK", "A", "B", "C", "D", "ENP", "GND", "LOAD", "ENT", "QD", "QC", "QB", "QA", "RCO", "VCC"]
META_161 = {
    "CLR": I("CLR", "Clear, active LOW. Clears the counter at once (asynchronous on the 161B)."),
    "CLK": I("CLK", "Clock. Counts on the rising edge."),
    "A": I("A", "Parallel data A (LSB), used only when LOAD is LOW."), "B": I("B", "Parallel data B."),
    "C": I("C", "Parallel data C."), "D": I("D", "Parallel data D (MSB)."),
    "ENP": I("ENP", "Count enable P. Both ENP and ENT must be HIGH to count."),
    "LOAD": I("LOAD", "Parallel load, active LOW."), "ENT": I("ENT", "Count enable T (also drives the carry)."),
    "QD": O("QD", "Counter output bit 3 (MSB)."), "QC": O("QC", "Counter output bit 2."),
    "QB": O("QB", "Counter output bit 1."), "QA": O("QA", "Counter output bit 0 (LSB)."),
    "RCO": O("RCO", "Ripple carry out: HIGH at the terminal count (15) while ENT is HIGH."),
}
chip("74als161b", "74ALS161B 4-bit binary counter (asynchronous clear)",
     "A synchronous 4-bit binary counter in the 74ALS family. It counts 0 to 15 on each rising clock edge, with an asynchronous clear.",
     ORDER_161, META_161, "SN74ALS161B",
     "Bipolar 4-bit synchronous presettable binary counter with direct (asynchronous) clear and carry look-ahead.",
     [["Supply", ALS_SUPPLY], ["Count", "0 to 15 (binary)"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Pin 1 is CLR (clear) and pin 9 is LOAD. The ALS161B clears at once when CLR goes LOW, even between clock edges. The ALS163B waits for the next clock edge.",
      "Outputs are QA (pin 14, least significant) to QD (pin 11, most significant). RCO (pin 15) goes HIGH at the maximum count while ENT is HIGH.",
      "Tie LOAD, ENP and ENT HIGH and CLR HIGH to count. A floating LOAD or ENP can stop or scramble the count."],
     "sn74als161b.pdf", "Count pulses on CLK and print the 4-bit value", "alsf_cnt161b",
     """
// 74ALS161B: 4-bit binary counter. CLK = D2. Outputs QA (LSB) = D3, QB = D4, QC = D5, QD (MSB) = D6.
// CLR, LOAD, ENP and ENT are tied HIGH (count enabled). Data A..D are tied LOW (unused while LOAD is HIGH).
const int CLK_PIN = 2;
const int Q[4] = {3, 4, 5, 6};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q[i], INPUT);
}

void loop() {
  for (int n = 0; n < 18; n++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    int value = 0;
    for (int i = 0; i < 4; i++) {
      value |= digitalRead(Q[i]) << i;
    }
    Serial.println(value);           // 1..15, then 0 again
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("CLR", "5V", True), W("CLK", "D2"),
      W("A", "GND_1", True), W("B", "GND_1", True), W("C", "GND_1", True), W("D", "GND_1", True),
      W("ENP", "5V", True), W("LOAD", "5V", True), W("ENT", "5V", True),
      W("QA", "D3"), W("QB", "D4"), W("QC", "D5"), W("QD", "D6"), W("RCO", "D7")],
     "ALS")

META_163 = dict(META_161)
META_163["CLR"] = I("CLR", "Clear, active LOW. Clears the counter on the next rising clock edge (synchronous on the 163B).")
chip("74als163b", "74ALS163B 4-bit binary counter (synchronous clear)",
     "A synchronous 4-bit binary counter in the 74ALS family with the same pinout as the 74ALS161B. Its clear waits for the next clock edge.",
     ORDER_161, META_163, "SN74ALS163B",
     "Bipolar 4-bit synchronous presettable binary counter with synchronous clear and carry look-ahead.",
     [["Supply", ALS_SUPPLY], ["Count", "0 to 15 (binary)"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"], ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Same pins as the 74ALS161B. The difference is the clear: on the 163B, CLR LOW clears the outputs only after the next rising clock edge.",
      "Do not assume the 161B and 163B are interchangeable in a design that needs an immediate clear.",
      "Outputs are QA (pin 14) to QD (pin 11). RCO (pin 15) is the ripple carry, HIGH at count 15 while ENT is HIGH."],
     "sn74als163b.pdf", "Count pulses on CLK and print the 4-bit value", "alsf_cnt163b",
     """
// 74ALS163B: 4-bit binary counter, synchronous clear. Same wiring as the 74ALS161B.
// CLK = D2. Outputs QA (LSB) = D3, QB = D4, QC = D5, QD (MSB) = D6.
// CLR, LOAD, ENP and ENT are tied HIGH (count enabled). Data A..D are tied LOW.
const int CLK_PIN = 2;
const int Q[4] = {3, 4, 5, 6};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q[i], INPUT);
}

void loop() {
  for (int n = 0; n < 18; n++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    int value = 0;
    for (int i = 0; i < 4; i++) {
      value |= digitalRead(Q[i]) << i;
    }
    Serial.println(value);           // 1..15, then 0 again
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("CLR", "5V", True), W("CLK", "D2"),
      W("A", "GND_1", True), W("B", "GND_1", True), W("C", "GND_1", True), W("D", "GND_1", True),
      W("ENP", "5V", True), W("LOAD", "5V", True), W("ENT", "5V", True),
      W("QA", "D3"), W("QB", "D4"), W("QC", "D5"), W("QD", "D6"), W("RCO", "D7")],
     "ALS")

# ----------------------------------------------------------------------------- 74F
chip("74f00", "74F00 quad 2-input NAND gate",
     "Four 2-input NAND gates in the 74F (Fast) family, 5 V only. Faster than the 74ALS00A, with heavier input current and a 20 mA output sink.",
     ORDER_00, META_G2, "SN74F00",
     "Four 2-input NAND gates in Fast TTL (Schottky) technology.",
     [["Supply", F_SUPPLY], ["Gates", "4 x 2-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["Gate 1 is pins 1, 2 and 3 (inputs 1A and 1B, output 1Y). Pin 3 is an output. Check the pins against the label before you wire.",
      F_IN, F_FAM],
     "sn74f00.pdf", "Print the NAND truth table", "alsf_tt_f00",
     tt_sketch("74F00 NAND gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "F")

chip("74f02", "74F02 quad 2-input NOR gate",
     "Four 2-input NOR gates in the 74F (Fast) family, 5 V only. The output goes HIGH only when both inputs are LOW.",
     ORDER_02, META_G2, "SN74F02",
     "Four 2-input NOR gates in Fast TTL technology.",
     [["Supply", F_SUPPLY], ["Gates", "4 x 2-input NOR"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["Pin 1 is gate 1's output and pins 2 and 3 are its inputs. The output comes first in the pin order on this chip.",
      "The 74F02 and 74ALS02A are both NOR gates with the same pin layout, but different families: different speed, input current and drive.",
      F_IN + " " + F_FAM],
     "sn74f02.pdf", "Print the NOR truth table", "alsf_tt_f02",
     tt_sketch("74F02 NOR gate 1", [2, 3], 4, "Gate 1: A = pin 2 (D2), B = pin 3 (D3), Y = pin 1 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "F")

chip("74f04", "74F04 hex inverter",
     "Six inverters in the 74F (Fast) family, 5 V only. The output is the opposite of the input.",
     ORDER_04, META_INV, "SN74F04",
     "Six inverters in Fast TTL technology.",
     [["Supply", F_SUPPLY], ["Gates", "6 x inverter"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["Inverter 1 is pin 1 (input) and pin 2 (output). The inputs are the odd pins (1, 3, 5, 9, 11, 13).",
      "A 74F04 output can sink 20 mA, so it can drive an LED with a resistor, but it is still a logic output: do not connect it straight to a motor or to 12 V.",
      F_IN + " " + F_FAM],
     "sn74f04.pdf", "Print the inverter truth table", "alsf_tt_f04",
     tt_sketch("74F04 inverter 1", [2], 3, "Inverter 1: input = pin 1 (D2), output = pin 2 (D3)."),
     gate_wire({"1A": "D2"}, ("1Y", "D3"), ["2A", "3A", "4A", "5A", "6A"]),
     "F")

chip("74f08", "74F08 quad 2-input AND gate",
     "Four 2-input AND gates in the 74F (Fast) family, 5 V only. The output goes HIGH only when both inputs are HIGH.",
     ORDER_00, META_G2, "SN74F08",
     "Four 2-input AND gates in Fast TTL technology.",
     [["Supply", F_SUPPLY], ["Gates", "4 x 2-input AND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["Same pin layout as the 74F00 NAND. The 08 is AND and the 00 is NAND: the part number decides the logic.",
      F_IN, F_FAM],
     "sn74f08.pdf", "Print the AND truth table", "alsf_tt_f08",
     tt_sketch("74F08 AND gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "F")

chip("74f10", "74F10 triple 3-input NAND gate",
     "Three 3-input NAND gates in the 74F (Fast) family, 5 V only. The output is LOW only when all three inputs are HIGH.",
     ORDER_10, META_G3, "SN74F10",
     "Three 3-input NAND gates in Fast TTL technology.",
     [["Supply", F_SUPPLY], ["Gates", "3 x 3-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["Gate 1's third input (1C) is pin 13, not pin 3. Pin 3 is gate 2's first input. Count the pins before you wire.",
      "Gate 1's output (1Y) is pin 12. The output pins are 6, 8 and 12.",
      F_IN + " " + F_FAM],
     "sn74f10.pdf", "Print the 3-input NAND truth table", "alsf_tt_f10",
     tt_sketch("74F10 NAND gate 1", [2, 3, 4], 5,
               "Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 13 (D4), Y = pin 12 (D5)."),
     gate_wire({"1A": "D2", "1B": "D3", "1C": "D4"}, ("1Y", "D5"), ["2A", "2B", "2C", "3A", "3B", "3C"]),
     "F")

chip("74f32", "74F32 quad 2-input OR gate",
     "Four 2-input OR gates in the 74F (Fast) family, 5 V only. The output goes HIGH when either input is HIGH.",
     ORDER_00, META_G2, "SN74F32",
     "Four 2-input OR gates in Fast TTL technology.",
     [["Supply", F_SUPPLY], ["Gates", "4 x 2-input OR"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["Same pin layout as the 74F00 NAND and the 74F08 AND. The part number on the chip decides the logic.",
      F_IN, F_FAM],
     "sn74f32.pdf", "Print the OR truth table", "alsf_tt_f32",
     tt_sketch("74F32 OR gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "F")

chip("74f86", "74F86 quad 2-input XOR gate",
     "Four 2-input exclusive-OR gates in the 74F (Fast) family, 5 V only. An output is HIGH when its two inputs differ.",
     ORDER_00, META_G2, "SN74F86",
     "Four 2-input exclusive-OR gates in Fast TTL technology.",
     [["Supply", F_SUPPLY], ["Gates", "4 x 2-input XOR"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["An XOR output is HIGH only when the two inputs differ. Tie one input HIGH and the gate becomes an inverter; tie it LOW and it passes the input through.",
      F_IN, F_FAM],
     "sn74f86.pdf", "Print the XOR truth table", "alsf_tt_f86",
     tt_sketch("74F86 XOR gate 1", [2, 3], 4, "Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4)."),
     gate_wire({"1A": "D2", "1B": "D3"}, ("1Y", "D4"), ["2A", "2B", "3A", "3B", "4A", "4B"]),
     "F")

chip("74f74", "74F74 dual D flip-flop",
     "Two positive-edge D flip-flops with preset and clear, in the 74F (Fast) family, 5 V only. Q follows D only on the rising clock edge.",
     ORDER_74A, META_74A, "SN74F74",
     "Two Fast TTL positive-edge-triggered D flip-flops with active-low preset and clear.",
     [["Supply", F_SUPPLY], ["Flip-flops", "2 x D, positive edge"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-14"]],
     ["Pin order is the same as the 74ALS74A, but the 74F is a different family (see the family note for its speed and input current).",
      "PRE and CLR are active LOW and override the clock. Tie them HIGH (to 5 V) when you do not use them.",
      "The 'QN' pin is the complement (Q-bar) of Q, the opposite of pin 5. Do not tie it to the clock by mistake."],
     "sn74f74.pdf", "Show the D flip-flop capturing data on the rising edge", "alsf_dff74f",
     """
// 74F74: dual D flip-flop, gate 1 only.
// Wiring: 1D = D2, 1CLK = D3, 1Q = D4. 1CLR and 1PRE are tied HIGH (inactive).
// Q may change only on the rising edge of CLK.
const int D_PIN = 2;
const int CLK_PIN = 3;
const int Q_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(D_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);          // change D while CLK is LOW
    delay(5);
    Serial.print("D=");
    Serial.print(d);
    Serial.print(" before edge, Q=");
    Serial.print(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, HIGH);     // rising edge captures D
    delay(5);
    Serial.print("  after rising edge, Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("1CLR", "5V", True), W("1PRE", "5V", True),
      W("1D", "D2"), W("1CLK", "D3"), W("1Q", "D4"),
      W("2CLR", "5V", True), W("2PRE", "5V", True), W("2D", "GND_1", True), W("2CLK", "GND_1", True)],
     "F")

# 74F MSI
chip("74f138", "74F138 3-to-8 line decoder",
     "A 3-to-8 decoder in the 74F (Fast) family. Three address bits pick one of eight active-LOW outputs.",
     ORDER_138, META_138, "SN74F138",
     "Fast TTL 3-line to 8-line decoder/demultiplexer with three enable inputs.",
     [["Supply", F_SUPPLY], ["Outputs", "8 active-LOW"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-16"]],
     ["The outputs are active LOW: the selected output goes LOW and the other seven stay HIGH.",
      "Enables: G1 must be HIGH and G2A and G2B must be LOW. Tie them on purpose: a floating enable is not a safe level.",
      "The output pins are not in count order: Y0 is pin 15 and Y7 is pin 7. The 74ALS138A has the same pin order."],
     "sn74f138.pdf", "Print which of the 8 outputs is LOW for each address", "alsf_dec138f",
     """
// 74F138: 3-to-8 decoder. Address A = D2 (LSB), B = D3, C = D4 (MSB).
// Enables: G1 tied HIGH, G2A and G2B tied LOW (decoder enabled).
// Outputs Y0..Y7 are on D5..D12. They are active LOW: exactly one reads LOW for each address.
const int SEL[3] = {2, 3, 4};
const int Y[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(SEL[i], OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Y[i], INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(SEL[0], v & 1);
    digitalWrite(SEL[1], (v >> 1) & 1);
    digitalWrite(SEL[2], (v >> 2) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(v);
    Serial.print(" -> LOW output: Y");
    for (int i = 0; i < 8; i++) {
      if (digitalRead(Y[i]) == LOW) {
        Serial.println(i);
      }
    }
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("A", "D2"), W("B", "D3"), W("C", "D4"),
      W("G1", "5V", True), W("G2A", "GND_1", True), W("G2B", "GND_1", True),
      W("Y0", "D5"), W("Y1", "D6"), W("Y2", "D7"), W("Y3", "D8"), W("Y4", "D9"), W("Y5", "D10"),
      W("Y6", "D11"), W("Y7", "D12")],
     "F")

ORDER_153F = ORDER_153
chip("74f153", "74F153 dual 4-to-1 multiplexer",
     "Two 4-to-1 data selectors in the 74F (Fast) family that share the select bits A and B. Each has its own active-LOW strobe.",
     ORDER_153F, META_153, "SN74F153",
     "Fast TTL dual 4-line to 1-line data selector with shared select inputs and separate strobes.",
     [["Supply", F_SUPPLY], ["Selectors", "2 x 4-to-1, shared A/B"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Package", "DIP-16"]],
     ["The pin layout matches the 74ALS153, but the 74F is a different family. Its outputs sink 20 mA (IOL, SN74F153 table), less than the 24 mA of the high-drive 74ALS153.",
      "Select A is pin 14 and select B is pin 2. A is the least significant bit. Both halves share these pins.",
      "Each strobe (1G, 2G) is active LOW. Tie a strobe HIGH to disable its half of the chip."],
     "sn74f153.pdf", "Select each data input of gate 1 and print Y", "alsf_mux153f",
     """
// 74F153: dual 4-to-1 multiplexer, gate 1 only. Select A = D2 (LSB), B = D3 (MSB). Output 1Y = D4.
// 1C0 is tied HIGH and 1C1..1C3 are tied LOW, so 1Y = 1 only when the select is 0.
// 1G is tied LOW (enabled). Gate 2 is disabled (2G tied HIGH).
const int A_PIN = 2;
const int B_PIN = 3;
const int Y_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    digitalWrite(A_PIN, v & 1);
    digitalWrite(B_PIN, (v >> 1) & 1);
    delay(5);
    Serial.print("select ");
    Serial.print(v);
    Serial.print(": 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("1G", "GND_1", True), W("1C0", "5V", True),
      W("1C1", "GND_1", True), W("1C2", "GND_1", True), W("1C3", "GND_1", True),
      W("A", "D2"), W("B", "D3"), W("1Y", "D4"),
      W("2G", "5V", True), W("2C0", "GND_1", True), W("2C1", "GND_1", True),
      W("2C2", "GND_1", True), W("2C3", "GND_1", True)],
     "F")

chip("74f157a", "74F157A quad 2-to-1 multiplexer",
     "Four 2-to-1 data selectors in the 74F (Fast) family. One shared select picks the A or B input for all four outputs.",
     ORDER_157, META_157, "SN74F157A",
     "Fast TTL quad 2-line to 1-line data selector with a common select and an active-low strobe.",
     [["Supply", F_SUPPLY], ["Selectors", "4 x 2-to-1"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Same pin layout as the 74ALS157A. Pin 1 is the common select (A/B) and pin 15 is the strobe (G): HIGH forces every output LOW.",
      "The 74F157A passes true data, and the SN74F157A is rated 0 to 70 C.",
      F_IN + " " + F_FAM],
     "sn74f157a.pdf", "Show gate 1 choosing between its A and B inputs", "alsf_mux157f",
     """
// 74F157A: quad 2-to-1 multiplexer, gate 1. Select AB = D2 (LOW picks 1A, HIGH picks 1B).
// Data 1A = D3, 1B = D4, output 1Y = D5. Strobe G is tied LOW (enabled).
const int AB_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(AB_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(AB_PIN, v & 1);
    digitalWrite(A_PIN, (v >> 1) & 1);
    digitalWrite(B_PIN, (v >> 2) & 1);
    delay(5);
    Serial.print("AB=");
    Serial.print(v & 1);
    Serial.print(" 1A=");
    Serial.print((v >> 1) & 1);
    Serial.print(" 1B=");
    Serial.print((v >> 2) & 1);
    Serial.print(" -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("AB", "D2"), W("G", "GND_1", True),
      W("1A", "D3"), W("1B", "D4"), W("1Y", "D5"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)],
     "F")

chip("74f163a", "74F163A 4-bit binary counter (synchronous clear)",
     "A synchronous 4-bit binary counter in the 74F (Fast) family. It counts 0 to 15 on each rising clock edge, and its clear waits for the next clock.",
     ORDER_161, META_163, "SN74F163A",
     "Fast TTL 4-bit synchronous presettable binary counter with synchronous clear and carry look-ahead.",
     [["Supply", F_SUPPLY], ["Count", "0 to 15 (binary)"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Same pinout as the 74ALS161B and 74ALS163B. Pin 1 is CLR, pin 9 is LOAD, and pin 15 is RCO. The 74F163A clears on the next clock edge, like the 163B.",
      "Tie unused data inputs (A to D) firmly to GND or 5 V, as the wiring here does.",
      "The SN74F163A is rated 0 to 70 C. Do not use it where the design needs military temperature range."],
     "sn74f163a.pdf", "Count pulses on CLK and print the 4-bit value", "alsf_cnt163f",
     """
// 74F163A: 4-bit binary counter, synchronous clear. Same wiring as the 74ALS161B.
// CLK = D2. Outputs QA (LSB) = D3, QB = D4, QC = D5, QD (MSB) = D6.
// CLR, LOAD, ENP and ENT are tied HIGH (count enabled). Data A..D are tied LOW.
const int CLK_PIN = 2;
const int Q[4] = {3, 4, 5, 6};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q[i], INPUT);
}

void loop() {
  for (int n = 0; n < 18; n++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    int value = 0;
    for (int i = 0; i < 4; i++) {
      value |= digitalRead(Q[i]) << i;
    }
    Serial.println(value);           // 1..15, then 0 again
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("CLR", "5V", True), W("CLK", "D2"),
      W("A", "GND_1", True), W("B", "GND_1", True), W("C", "GND_1", True), W("D", "GND_1", True),
      W("ENP", "5V", True), W("LOAD", "5V", True), W("ENT", "5V", True),
      W("QA", "D3"), W("QB", "D4"), W("QC", "D5"), W("QD", "D6"), W("RCO", "D7")],
     "F")

ORDER_175 = ["CLR", "1Q", "1QN", "1D", "2D", "2Q", "2QN", "GND", "CLK", "3QN", "3Q", "3D", "4D", "4QN", "4Q", "VCC"]
META_175 = {
    "CLR": I("CLR", "Direct clear, active LOW. Clears all four Q outputs at once, without a clock edge."),
    "CLK": I("CLK", "Common clock for all four flip-flops. Rising edge."),
    "1D": I("1D", "Gate 1 data input."), "1Q": O("1Q", "Gate 1 output."), "1QN": O("1Q*", "Gate 1 complement output."),
    "2D": I("2D", "Gate 2 data input."), "2Q": O("2Q", "Gate 2 output."), "2QN": O("2Q*", "Gate 2 complement output."),
    "3D": I("3D", "Gate 3 data input."), "3Q": O("3Q", "Gate 3 output."), "3QN": O("3Q*", "Gate 3 complement output."),
    "4D": I("4D", "Gate 4 data input."), "4Q": O("4Q", "Gate 4 output."), "4QN": O("4Q*", "Gate 4 complement output."),
}
chip("74f175", "74F175 quad D flip-flop with clear",
     "Four D flip-flops that share one clock and one active-LOW clear, in the 74F (Fast) family. Q follows D on the rising clock edge.",
     ORDER_175, META_175, "SN74F175",
     "Fast TTL quad positive-edge-triggered D flip-flops with a common direct clear and complementary outputs.",
     [["Supply", F_SUPPLY], ["Flip-flops", "4 x D, positive edge, common clock"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Pin 1 is CLR and pin 9 is CLK. The clear is active LOW and works without a clock edge, but every Q goes LOW at once: a glitch on CLR clears the whole register.",
      "The complement outputs (1QN to 4QN) are the Q-bar pins: the opposite of the Q pins next to them.",
      "Unused D inputs must be tied, not left open."],
     "sn74f175.pdf", "Store one bit on the rising clock edge and print it", "alsf_reg175f",
     """
// 74F175: quad D flip-flop, gate 1 used. CLK = D2, 1D = D3, 1Q = D4. CLR is tied HIGH (inactive).
// The unused flip-flops take their D inputs from GND (tied on the board).
const int CLK_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);     // rising edge stores D
    delay(5);
    Serial.print("D=");
    Serial.print(d);
    Serial.print(" stored, 1Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
""",
     [W("VCC", "5V"), W("GND", "GND_1"), W("CLR", "5V", True), W("CLK", "D2"),
      W("1D", "D3"), W("1Q", "D4"),
      W("2D", "GND_1", True), W("3D", "GND_1", True), W("4D", "GND_1", True)],
     "F")
