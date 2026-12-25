"""Batch ls_4 (ls4): 74LS dual J-K flip-flops, 5 V TTL only.

Pin numbers come from the TI datasheet pin drawings (top view, pin 1 at the notch), read from renders of
https://www.ti.com/lit/ds/symlink/<part>.pdf. The recommended-operating-conditions tables (VCC, VIH, VIL, IOH, IOL)
were read from the same datasheets (page 3-4 renders). Package geometry: KiCad Package_DIP footprints (2.54 mm pitch,
7.62 mm row spacing).

Parts in this batch: 74LS73A, 74LS109A, 74LS112A.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
OUT_RULE = ("A 74LS output is guaranteed HIGH only down to 2.4 V to 2.7 V at its rated IOH (see the datasheet's VOH row). "
            "An Arduino Uno reads HIGH only above about 3.0 V, so a weak 74LS output can read as LOW. Check the level before you trust it.")
LS_RULE = "LS inputs float HIGH: an open input reads as 1. Tie unused inputs to GND or 5V on purpose."


def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


def I(name, text):
    return ("sig_in", name, text)


def O(name, text):
    return ("sig_out", name, text)


GND_META = ("gnd", "GND", "Ground.")
VCC_META = ("power", "VCC", "Supply, 4.75 to 5.25 V (5 V only: LS parts are not safe on 3.3 V). "
            "Put a 100 nF capacitor from here to GND, close to the chip.")


def chip(cid, name, summary, order, meta, label, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch,
         wiring, model_extra="", outputs_note=""):
    """order: pin labels for pins 1..N. meta: label -> ("sig_in"|"sig_out", name, text). Inputs carry min_high_v 2 V."""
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
            p = pin(lab, nm, "sig_in", tx, [f"pin {i}"], min_high_v=2.0)
        elif kind == "sig_out":
            p = pin(lab, nm, "sig_out", tx, [f"pin {i}"], drives_v="vcc")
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
                     "Pin names and numbering follow the TI datasheet's pin drawing (top view, pin 1 at the notch). "
                     "Supply and input/output limits follow the recommended-operating-conditions table of the same datasheet." + model_extra),
        sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers, function, recommended operating conditions" + (", switching characteristics (max clock)" if any(k.startswith(("Max clock", "Count frequency", "Shift clock")) for k, _ in specs) else "")),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    if outputs_note:
        data["outputs_note"] = outputs_note
    data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", order, label, "TI"), data, sketch_name, sketch)


FF_TEMPLATE = """
// @TITLE@
// Wiring: @CLK_TXT@ on D2 (clock), 1Q on D4. The J, K, preset and clear inputs are tied to 5V.
// The output toggles on the @EDGE@ clock edge while J = K = HIGH.

const int CLK = 2;
const int Q = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, @IDLE@);
}

void loop() {
  for (int i = 0; i < 6; i++) {
    digitalWrite(CLK, @FIRST@);
    delay(5);
    digitalWrite(CLK, @SECOND@);   // @EDGE@ edge: the flip-flop samples J and K here
    delay(5);
    Serial.print("pulse ");
    Serial.print(i + 1);
    Serial.print(": 1Q = ");
    Serial.println(digitalRead(Q));
  }
  Serial.println();
  delay(2000);
}
"""


def ff_sketch(title, clk_txt, edge):
    """edge: 'falling' (negative-edge parts) or 'rising' (positive-edge parts)."""
    if edge == "falling":
        idle, first, second = "HIGH", "HIGH", "LOW"
    else:
        idle, first, second = "LOW", "LOW", "HIGH"
    s = FF_TEMPLATE
    for key, val in {"@TITLE@": title, "@CLK_TXT@": clk_txt, "@EDGE@": edge,
                     "@IDLE@": idle, "@FIRST@": first, "@SECOND@": second}.items():
        s = s.replace(key, val)
    return s


# ----------------------------------------------------------------- dual J-K, negative edge, with clear, 14 pins
ORDER_73 = ["1CLK", "1CLR", "1K", "VCC", "2CLK", "2CLR", "2J", "2QN", "2Q", "2K", "GND", "1Q", "1QN", "1J"]
META_73 = {
    "1CLK": I("1CLK", "Clock for flip-flop 1 (pin 1). The output changes on the falling (HIGH to LOW) edge."),
    "1CLR": I("1CLR", "Clear 1 (pin 2), active LOW. LOW forces 1Q to LOW whatever the clock does."),
    "1K": I("1K", "Input K for flip-flop 1 (pin 3)."),
    "2CLK": I("2CLK", "Clock for flip-flop 2 (pin 5)."),
    "2CLR": I("2CLR", "Clear 2 (pin 6), active LOW."),
    "2J": I("2J", "Input J for flip-flop 2 (pin 7)."),
    "2QN": O("2Q_N", "Flip-flop 2 complement output, 2Q-bar (pin 8)."),
    "2Q": O("2Q", "Flip-flop 2 output (pin 9)."),
    "2K": I("2K", "Input K for flip-flop 2 (pin 10)."),
    "1Q": O("1Q", "Flip-flop 1 output (pin 12)."),
    "1QN": O("1Q_N", "Flip-flop 1 complement output, 1Q-bar (pin 13)."),
    "1J": I("1J", "Input J for flip-flop 1 (pin 14)."),
}
chip("74ls73a", "74LS73A dual J-K flip-flop with clear",
     "Two negative-edge-triggered J-K flip-flops, each with its own clear. The output changes on the falling clock edge.",
     ORDER_73, META_73, "SN74LS73A", "Two bipolar TTL negative-edge J-K flip-flops with active-LOW clear.",
     [["Supply", "4.75 to 5.25 V"], ["Flip-flops", "2 x J-K, negative edge, with clear"],
      ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "16 mA"],
      ["Max clock", "at least 30 MHz guaranteed (typ 45 MHz)"], ["Package", "DIP-14"]],
     ["The clock is on pin 1 for flip-flop 1 and pin 5 for flip-flop 2. The output is on pin 12 (1Q) and pin 9 (2Q), not on pins 3 and 4.",
      "Pin 4 is VCC, not an input. Pin 11 is GND, not 1Q.",
      "The J and K inputs must be stable while the clock is HIGH. Changes during the falling edge are unpredictable.",
      LS_RULE],
     "sn74ls73a.pdf", "Toggle a J-K flip-flop from the Uno", "ls4_ff73a",
     ff_sketch("74LS73A flip-flop 1 toggles on each falling clock edge", "1CLK on D2", "falling"),
     [W("1CLK", "D2"), W("1CLR", "5V", True), W("1K", "5V", True), W("1J", "5V", True), W("1Q", "D4"),
      W("VCC", "5V"), W("GND", "GND_1"),
      W("2CLK", "GND_1", True), W("2CLR", "5V", True), W("2J", "GND_1", True), W("2K", "GND_1", True)],
     model_extra=" Only flip-flop 1 is demonstrated; flip-flop 2 is tied off.",
     outputs_note="Outputs are totem-pole: 2.4 V minimum at -0.4 mA. Read them as HIGH only above 2.0 V at the Uno input.")

# ----------------------------------------------------------------- dual J-K, positive edge, with preset and clear, 16 pins
ORDER_109 = ["1CLR", "1J", "1K", "1CLK", "1PRE", "1Q", "1QN", "GND", "2QN", "2Q", "2PRE", "2CLK", "2K", "2J", "2CLR", "VCC"]
META_109 = {
    "1CLR": I("1CLR", "Clear 1 (pin 1), active LOW. LOW forces 1Q to LOW."),
    "1J": I("1J", "Input J for flip-flop 1 (pin 2)."),
    "1K": I("1K", "Input K for flip-flop 1 (pin 3)."),
    "1CLK": I("1CLK", "Clock for flip-flop 1 (pin 4). The output changes on the rising (LOW to HIGH) edge."),
    "1PRE": I("1PRE", "Preset 1 (pin 5), active LOW. LOW forces 1Q to HIGH."),
    "1Q": O("1Q", "Flip-flop 1 output (pin 6)."),
    "1QN": O("1Q_N", "Flip-flop 1 complement output, 1Q-bar (pin 7)."),
    "2QN": O("2Q_N", "Flip-flop 2 complement output, 2Q-bar (pin 9)."),
    "2Q": O("2Q", "Flip-flop 2 output (pin 10)."),
    "2PRE": I("2PRE", "Preset 2 (pin 11), active LOW."),
    "2CLK": I("2CLK", "Clock for flip-flop 2 (pin 12)."),
    "2K": I("2K", "Input K for flip-flop 2 (pin 13)."),
    "2J": I("2J", "Input J for flip-flop 2 (pin 14)."),
    "2CLR": I("2CLR", "Clear 2 (pin 15), active LOW."),
}
chip("74ls109a", "74LS109A dual J-K flip-flop with preset and clear",
     "Two positive-edge-triggered J-K flip-flops, each with preset and clear. The output changes on the rising clock edge.",
     ORDER_109, META_109, "SN74LS109A", "Two bipolar TTL positive-edge J-K flip-flops with active-LOW preset and clear.",
     [["Supply", "4.75 to 5.25 V"], ["Flip-flops", "2 x J-K, positive edge, with preset and clear"],
      ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.8 mA"], ["Output low (IOL max)", "16 mA"],
      ["Pulse duration (CLK high or low, min)", "20 ns"], ["Package", "DIP-16"]],
     ["Clock is on pin 4 (1CLK) and pin 12 (2CLK). The outputs are pin 6 (1Q) and pin 10 (2Q). Pin 1 is 1CLR, not an output.",
      "The 74LS109A is positive-edge. The 74LS112A is negative-edge: the two parts look alike, so read the part number.",
      "Preset and clear are both active LOW and both HIGH when inactive. Leaving one floating holds it inactive, but an open LS input reads as 1.",
      LS_RULE],
     "sn74ls109a.pdf", "Toggle a positive-edge J-K flip-flop from the Uno", "ls4_ff109a",
     ff_sketch("74LS109A flip-flop 1 toggles on each rising clock edge", "1CLK on D2", "rising"),
     [W("1CLK", "D2"), W("1CLR", "5V", True), W("1PRE", "5V", True), W("1J", "5V", True), W("1K", "5V", True),
      W("1Q", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2CLK", "GND_1", True), W("2CLR", "5V", True), W("2PRE", "5V", True), W("2J", "GND_1", True), W("2K", "GND_1", True)],
     model_extra=" Only flip-flop 1 is demonstrated; flip-flop 2 is tied off.")

# ----------------------------------------------------------------- dual J-K, negative edge, with preset and clear, 16 pins
ORDER_112 = ["1CLK", "1K", "1J", "1PRE", "1Q", "1QN", "2Q", "GND", "2QN", "2PRE", "2J", "2K", "2CLK", "2CLR", "1CLR", "VCC"]
META_112 = {
    "1CLK": I("1CLK", "Clock for flip-flop 1 (pin 1). The output changes on the falling (HIGH to LOW) edge."),
    "1K": I("1K", "Input K for flip-flop 1 (pin 2)."),
    "1J": I("1J", "Input J for flip-flop 1 (pin 3)."),
    "1PRE": I("1PRE", "Preset 1 (pin 4), active LOW. LOW forces 1Q to HIGH."),
    "1Q": O("1Q", "Flip-flop 1 output (pin 5)."),
    "1QN": O("1Q_N", "Flip-flop 1 complement output, 1Q-bar (pin 6)."),
    "2Q": O("2Q", "Flip-flop 2 output (pin 7)."),
    "2QN": O("2Q_N", "Flip-flop 2 complement output, 2Q-bar (pin 9)."),
    "2PRE": I("2PRE", "Preset 2 (pin 10), active LOW."),
    "2J": I("2J", "Input J for flip-flop 2 (pin 11)."),
    "2K": I("2K", "Input K for flip-flop 2 (pin 12)."),
    "2CLK": I("2CLK", "Clock for flip-flop 2 (pin 13)."),
    "2CLR": I("2CLR", "Clear 2 (pin 14), active LOW."),
    "1CLR": I("1CLR", "Clear 1 (pin 15), active LOW. LOW forces 1Q to LOW."),
}
chip("74ls112a", "74LS112A dual J-K flip-flop with preset and clear",
     "Two negative-edge-triggered J-K flip-flops, each with preset and clear. The output changes on the falling clock edge.",
     ORDER_112, META_112, "SN74LS112A", "Two bipolar TTL negative-edge J-K flip-flops with active-LOW preset and clear.",
     [["Supply", "4.75 to 5.25 V"], ["Flip-flops", "2 x J-K, negative edge, with preset and clear"],
      ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Max clock", "at least 30 MHz guaranteed (typ 45 MHz)"], ["Package", "DIP-16"]],
     ["The pin order is not the same as the 74LS109A. The clock of flip-flop 1 is pin 1 and 1CLR is pin 15, not pin 1 and pin 4.",
      "Pin 1 (1CLK) and pin 15 (1CLR) sit at opposite ends of the chip. Check the numbers before wiring.",
      "The J and K inputs must be stable while the clock is HIGH and for a short time after it falls.",
      LS_RULE],
     "sn74ls112a.pdf", "Toggle a negative-edge J-K flip-flop from the Uno", "ls4_ff112a",
     ff_sketch("74LS112A flip-flop 1 toggles on each falling clock edge", "1CLK on D2", "falling"),
     [W("1CLK", "D2"), W("1K", "5V", True), W("1J", "5V", True), W("1PRE", "5V", True), W("1CLR", "5V", True),
      W("1Q", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2CLK", "GND_1", True), W("2CLR", "5V", True), W("2PRE", "5V", True), W("2J", "GND_1", True), W("2K", "GND_1", True)],
     model_extra=" Only flip-flop 1 is demonstrated; flip-flop 2 is tied off.",
     outputs_note="Outputs are totem-pole: 2.4 V minimum at -0.4 mA. Read them as HIGH only above 2.0 V at the Uno input.")
