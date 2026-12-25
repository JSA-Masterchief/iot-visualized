"""Batch ls_5 (ls5): 26 more 74LS parts, 5 V TTL only.

Pin numbers come from the TI datasheet pin drawings (top view, pin 1 at the notch), read from page renders of
https://www.ti.com/lit/ds/symlink/<part>.pdf. Supply, VIH, VIL, IOH and IOL are the SN74LS values from each
datasheet's recommended-operating-conditions table (VIH and VIL come from the same table or from the electrical
characteristics page of the same datasheet). Package geometry: KiCad Package_DIP footprints (2.54 mm pitch,
7.62 mm row spacing).

Parts in this batch: 74LS148, 164, 166A, 191, 193, 194A, 247, 279A, 280, 365A, 367A, 377, 390, 393, 540, 541,
595, 640, 688, 47, 85, 123, 163A, 241, 283, 92.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
OUT_RULE = ("A 74LS output is guaranteed HIGH only down to 2.4 V to 2.7 V at its rated IOH (see the datasheet's VOH row). "
            "An Arduino Uno reads HIGH only above about 3.0 V, so a weak 74LS output can read as LOW. Check the level before you trust it.")
OC_RULE = ("Open collector: the output can only pull LOW. Without a pull-up resistor to 5 V it never reads HIGH. "
           "This entry does not set the pull-up value; choose it for your load.")
LS_RULE = "LS inputs float HIGH: an open input reads as 1. Tie unused inputs to GND or 5V on purpose."
UNUSED_RULE = "All unused inputs must be held at VCC or GND (datasheet note 4). Do not leave them open."


def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


GND_META = ("gnd", "GND", "Ground.")
VCC_META = ("power", "VCC", "Supply, 4.75 to 5.25 V (5 V only: LS parts are not safe on 3.3 V). "
            "Put a 100 nF capacitor from here to GND, close to the chip.")


def I(name, text):
    return ("sig_in", name, text)


def O(name, text):
    return ("sig_out", name, text)


def NC(name="NC", text="No internal connection. Leave it open."):
    return ("nc", name, text)


def chip(cid, name, summary, order, meta, label, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch,
         wiring, model_extra="", outputs_note=""):
    """order: pin labels for pins 1..N. meta: label -> (kind, name, text). Inputs carry min_high_v 2 V."""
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
                     "Pin names and numbering follow the TI datasheet's pin drawing (top view, pin 1 at the notch). "
                     "Supply and input/output limits follow the recommended-operating-conditions table of the same datasheet." + model_extra),
        sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers, function, recommended operating conditions" + (", switching characteristics (max clock)" if any(k.startswith(("Max clock", "Count frequency")) for k, _ in specs) else "")),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    if outputs_note:
        data["outputs_note"] = outputs_note
    data["wiring"] = list(wiring) + [W("VCC", "5V"), W("GND", "GND_1")]
    emit(cid, dip_build(f"{name}, DIP-{n}.", order, label, "TI"), data, sketch_name, sketch)


# ----------------------------------------------------------------- sketch templates
COMB = """// @TITLE@
// Wiring: inputs on @INS@, outputs on @OUTS@. Other inputs are tied as the wiring list says.
// The loop tries every input combination and prints the output pin levels.
const int N_IN = @N@;
const int IN_PIN[N_IN] = {@IA@};
const int N_OUT = @M@;
const int OUT_PIN[N_OUT] = {@OA@};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < N_IN; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int j = 0; j < N_OUT; j++) pinMode(OUT_PIN[j], @MODE@);
}

void loop() {
  for (int v = 0; v < (1 << N_IN); v++) {
    for (int i = 0; i < N_IN; i++) digitalWrite(IN_PIN[i], (v >> (N_IN - 1 - i)) & 1);
    delay(5);
    for (int i = 0; i < N_IN; i++) Serial.print((v >> (N_IN - 1 - i)) & 1);
    Serial.print(" ->");
    for (int j = 0; j < N_OUT; j++) Serial.print(digitalRead(OUT_PIN[j]));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
"""

CLK = """// @TITLE@
// Wiring: clock on D@CLK@@DATA_TXT@; outputs read on @OUTS@.
// Each pass pulses the clock once (HIGH then LOW) and prints the output levels.
const int CLK_PIN = @CLK@;
const int DATA_PIN = @DATA@;   // -1 when no data pin is used
const int N_OUT = @M@;
const int OUT_PIN[N_OUT] = {@OA@};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  if (DATA_PIN >= 0) pinMode(DATA_PIN, OUTPUT);
  for (int j = 0; j < N_OUT; j++) pinMode(OUT_PIN[j], INPUT);
}

void loop() {
  for (int k = 0; k < 16; k++) {
    if (DATA_PIN >= 0) digitalWrite(DATA_PIN, k & 1);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    for (int j = 0; j < N_OUT; j++) Serial.print(digitalRead(OUT_PIN[j]));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
"""


def _fill(tpl, rep):
    s = tpl
    for k, v in rep.items():
        s = s.replace(k, v)
    return s


def comb(title, ins, outs, pullup=False):
    """ins/outs: lists of (chip pin label, uno pin like 'D2'). Returns (sketch, input labels, output labels)."""
    ia = ", ".join(str(int(u[1:])) for _, u in ins)
    oa = ", ".join(str(int(u[1:])) for _, u in outs)
    sk = _fill(COMB, {"@TITLE@": title, "@INS@": ", ".join(u for _, u in ins), "@OUTS@": ", ".join(u for _, u in outs),
                      "@N@": str(len(ins)), "@M@": str(len(outs)), "@IA@": ia, "@OA@": oa,
                      "@MODE@": "INPUT_PULLUP" if pullup else "INPUT"})
    return sk


def clk(title, clk_uno, outs, data_uno=None):
    oa = ", ".join(str(int(u[1:])) for _, u in outs)
    dt = f" and data on D{int(data_uno[1:])}" if data_uno else ""
    sk = _fill(CLK, {"@TITLE@": title, "@CLK@": str(int(clk_uno[1:])), "@DATA_TXT@": dt,
                     "@DATA@": str(int(data_uno[1:])) if data_uno else "-1",
                     "@M@": str(len(outs)), "@OA@": oa,
                     "@OUTS@": ", ".join(u for _, u in outs)})
    return sk


def wires(ins, outs, ties=()):
    """ins/outs: (label, uno). ties: (label, 'H' or 'L')."""
    w = [W(l, u) for l, u in ins] + [W(l, u) for l, u in outs]
    for lab, lvl in ties:
        w.append(W(lab, "5V" if lvl == "H" else "GND_1", True))
    return w


# ================================================================= 74LS148  8-to-3 priority encoder, DIP-16
ORDER_148 = ["I4", "I5", "I6", "I7", "EI", "A2", "A1", "GND", "A0", "I0", "I1", "I2", "I3", "GS", "EO", "VCC"]
META_148 = {
    "I4": I("I4", "Data input 4 (pin 1)."), "I5": I("I5", "Data input 5 (pin 2)."),
    "I6": I("I6", "Data input 6 (pin 3)."), "I7": I("I7", "Data input 7 (pin 4)."),
    "EI": I("EI", "Enable input (pin 5). The chip encodes only while this is held at its enabling level."),
    "A2": O("A2", "Binary output bit 2 (pin 6), the most significant bit of the encoded number."),
    "A1": O("A1", "Binary output bit 1 (pin 7)."), "A0": O("A0", "Binary output bit 0 (pin 9), the least significant bit."),
    "I0": I("I0", "Data input 0 (pin 10)."), "I1": I("I1", "Data input 1 (pin 11)."),
    "I2": I("I2", "Data input 2 (pin 12)."), "I3": I("I3", "Data input 3 (pin 13)."),
    "GS": O("GS", "Group select output (pin 14). Shows that some data input is active."),
    "EO": O("EO", "Enable output (pin 15). Used to cascade several 148 chips."),
}
s148 = comb("74LS148 8-to-3 priority encoder: try the inputs I0 to I3, with I4 to I7 and EI tied low",
                         [("I0", "D2"), ("I1", "D3"), ("I2", "D4"), ("I3", "D5")],
                         [("A0", "D9"), ("A1", "D10"), ("A2", "D11"), ("GS", "D12"), ("EO", "D13")])
chip("74ls148", "74LS148 8-line to 3-line priority encoder",
     "Encodes 8 data lines into a 3-bit binary code, with priority: the highest-numbered active input wins.",
     ORDER_148, META_148, "SN74LS148", "Bipolar TTL 8-to-3 priority encoder with an enable input.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-16"]],
     ["Pin 9 is A0 and pin 10 is I0. The outputs are A2, A1, A0 on pins 6, 7 and 9, not on the adjacent pins.",
      "The enable input EI is on pin 5. Leave it at its enabling level or the outputs stay inactive.",
      UNUSED_RULE, OUT_RULE],
     "sn74ls148.pdf", "Read the encoder's outputs for each input pattern", "ls5_74ls148", s148,
     wires([("I0", "D2"), ("I1", "D3"), ("I2", "D4"), ("I3", "D5")], [("A0", "D9"), ("A1", "D10"), ("A2", "D11"), ("GS", "D12"), ("EO", "D13")], [("I4", "GND"), ("I5", "GND"), ("I6", "GND"), ("I7", "GND"), ("EI", "GND")]),
     model_extra=" The datasheet's function table is not restated here; the sketch prints raw pin levels only.")

# ================================================================= 74LS164  8-bit serial-in, parallel-out shift register, DIP-14
ORDER_164 = ["A", "B", "QA", "QB", "QC", "QD", "GND", "CLK", "CLR", "QE", "QF", "QG", "QH", "VCC"]
META_164 = {
    "A": I("A", "Serial data input A (pin 1). A and B are ANDed; the shift takes A times B."),
    "B": I("B", "Serial data input B (pin 2). Tie it HIGH to use A alone."),
    "QA": O("QA", "Output of flip-flop A (pin 3), the first stage."), "QB": O("QB", "Output of flip-flop B (pin 4)."),
    "QC": O("QC", "Output of flip-flop C (pin 5)."), "QD": O("QD", "Output of flip-flop D (pin 6)."),
    "CLK": I("CLK", "Clock (pin 8). Data shifts on the LOW to HIGH edge."),
    "CLR": I("CLR", "Asynchronous clear (pin 9), active LOW. LOW sets all outputs LOW."),
    "QE": O("QE", "Output of flip-flop E (pin 10)."), "QF": O("QF", "Output of flip-flop F (pin 11)."),
    "QG": O("QG", "Output of flip-flop G (pin 12)."), "QH": O("QH", "Output of flip-flop H (pin 13), the last stage."),
}
s164, i164, o164 = None, None, None
s164 = clk("74LS164 8-bit shift register: a 1 on A shifts across QA to QH on each clock", "D3",
           [("QA", "D4"), ("QB", "D5"), ("QC", "D6"), ("QD", "D7"), ("QE", "D8"), ("QF", "D9"), ("QG", "D10"), ("QH", "D11")],
           data_uno="D2")
chip("74ls164", "74LS164 8-bit serial-in parallel-out shift register",
     "Eight flip-flops in a row. Serial data enters at A or B and shifts one stage on each clock rising edge.",
     ORDER_164, META_164, "SN74LS164", "Bipolar TTL 8-bit serial-in, parallel-out shift register with asynchronous clear.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 25 MHz guaranteed (typ 36 MHz)"],
      ["Clear pulse width (min)", "20 ns"], ["Package", "DIP-14"]],
     ["The clock is on pin 8 and clear on pin 9. Pin 7 is GND, pin 14 is VCC. The first stage QA is pin 3.",
      "A and B are both serial inputs. Holding B LOW blocks all new data, so tie B HIGH to shift in data on A.",
      "CLR is active LOW. Leaving it open is the same as HIGH, but a floating input can pick up noise: tie it on purpose.",
      LS_RULE],
     "sn74ls164.pdf", "Shift a serial bit across a 74LS164", "ls5_74ls164", s164,
     wires(i164 or [("A", "D2"), ("CLK", "D3")], o164 or [("QA", "D4"), ("QB", "D5"), ("QC", "D6"), ("QD", "D7"),
                                                       ("QE", "D8"), ("QF", "D9"), ("QG", "D10"), ("QH", "D11")],
           [("B", "H"), ("CLR", "H")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS166A  8-bit parallel-in, serial-out shift register, DIP-16
ORDER_166 = ["SER", "A", "B", "C", "D", "CLKINH", "CLK", "GND", "CLR", "E", "F", "G", "QH", "H", "SHLD", "VCC"]
META_166 = {
    "SER": I("SER", "Serial data input (pin 1)."),
    "A": I("A", "Parallel data input A (pin 2)."), "B": I("B", "Parallel data input B (pin 3)."),
    "C": I("C", "Parallel data input C (pin 4)."), "D": I("D", "Parallel data input D (pin 5)."),
    "CLKINH": I("CLKINH", "Clock inhibit (pin 6). HIGH stops the clock from shifting or loading."),
    "CLK": I("CLK", "Clock (pin 7). Shifts or loads on the LOW to HIGH edge while CLKINH is LOW."),
    "CLR": I("CLR", "Direct overriding clear (pin 9), active LOW. LOW sets all flip-flops LOW."),
    "E": I("E", "Parallel data input E (pin 10)."), "F": I("F", "Parallel data input F (pin 11)."),
    "G": I("G", "Parallel data input G (pin 12)."), "QH": O("QH", "Serial output QH (pin 13)."),
    "H": I("H", "Parallel data input H (pin 14)."),
    "SHLD": I("SH/LD", "Shift/load (pin 15). HIGH shifts serial data; LOW loads the parallel inputs."),
}
s166 = clk("74LS166A: serial data on SER, the QH output follows the shift register", "D3", [("QH", "D5")], data_uno="D2")
chip("74ls166a", "74LS166A 8-bit parallel-load shift register",
     "Loads 8 parallel bits or shifts serially. The output QH is the serial output.",
     ORDER_166, META_166, "SN74LS166A", "Bipolar TTL 8-bit parallel-load shift register (serial in, serial out, or parallel in).",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 25 MHz guaranteed (typ 35 MHz)"],
      ["Clear pulse width (min)", "20 ns"], ["Package", "DIP-16"]],
     ["The output is QH on pin 13 and the other serial input SER is pin 1. Pin 14 is the parallel input H, not an output.",
      "Pin 15 is SH/LD: HIGH shifts, LOW loads the parallel inputs. Leaving it floating is not a valid state.",
      "CLKINH (pin 6) must change only while the clock is HIGH, or the register can see a false clock edge.",
      LS_RULE],
     "sn74ls166a.pdf", "Shift a serial bit out of a 74LS166A", "ls5_74ls166a", s166,
     wires([("SER", "D2"), ("CLK", "D3")], [("QH", "D5")],
           [("A", "GND"), ("B", "GND"), ("C", "GND"), ("D", "GND"), ("E", "GND"), ("F", "GND"), ("G", "GND"),
            ("H", "GND"), ("CLKINH", "GND"), ("CLR", "H"), ("SHLD", "H")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS191  synchronous up/down binary counter, DIP-16
ORDER_191 = ["B", "QB", "QA", "CTEN", "DU", "QC", "QD", "GND", "D", "C", "LOAD", "MAXMIN", "RCO", "CLK", "A", "VCC"]
META_191 = {
    "B": I("B", "Parallel data input B (pin 1)."), "QB": O("QB", "Counter output QB (pin 2)."),
    "QA": O("QA", "Counter output QA (pin 3), the least significant bit."),
    "CTEN": I("CTEN", "Count enable, active LOW (pin 4). HIGH stops the count."),
    "DU": I("D/U", "Down/up control (pin 5). LOW counts up, HIGH counts down."),
    "QC": O("QC", "Counter output QC (pin 6)."), "QD": O("QD", "Counter output QD (pin 7), the most significant bit."),
    "D": I("D", "Parallel data input D (pin 9)."), "C": I("C", "Parallel data input C (pin 10)."),
    "LOAD": I("LOAD", "Asynchronous parallel load, active LOW (pin 11)."),
    "MAXMIN": O("MAX/MIN", "Maximum/minimum output (pin 12). Goes HIGH at the terminal count."),
    "RCO": O("RCO", "Ripple clock output, active LOW (pin 13). Used to cascade counters."),
    "CLK": I("CLK", "Clock (pin 14). The count changes on the low to high edge while CTEN is LOW."),
    "A": I("A", "Parallel data input A (pin 15)."),
}
s191 = clk("74LS191 binary up/down counter: the count rises on each clock edge while D/U is LOW", "D2",
           [("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6")])
chip("74ls191", "74LS191 synchronous up/down binary counter",
     "A 4-bit binary counter that counts up or down on the clock, with a parallel load and a count enable.",
     ORDER_191, META_191, "SN74LS191", "Bipolar TTL 4-bit synchronous up/down binary counter with parallel load.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 20 MHz guaranteed (typ 25 MHz)"],
      ["Clock pulse width (min)", "25 ns"], ["Package", "DIP-16"]],
     ["The count outputs are QA (pin 3) to QD (pin 7). Pin 4 is CTEN, not an output.",
      "LOAD (pin 11) is active LOW. Tie it HIGH to count; a LOW pulse presets the counter from A to D.",
      "CTEN must change only while the clock is HIGH, or the counter can miscount.",
      LS_RULE],
     "sn74ls191.pdf", "Count up on a 74LS191", "ls5_74ls191", s191,
     wires([("CLK", "D2")], [("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6")],
           [("CTEN", "GND"), ("DU", "GND"), ("LOAD", "H"), ("A", "GND"), ("B", "GND"), ("C", "GND"), ("D", "GND")]),
     model_extra=" The LS table page used is the SN74LS191 column of the combined 190/191 datasheet.")

# ================================================================= 74LS193  synchronous 4-bit up/down counter with clear, DIP-16
ORDER_193 = ["B", "QB", "QA", "DOWN", "UP", "QC", "QD", "GND", "D", "C", "LOAD", "CO", "BO", "CLR", "A", "VCC"]
META_193 = {
    "B": I("B", "Parallel data input B (pin 1)."), "QB": O("QB", "Counter output QB (pin 2)."),
    "QA": O("QA", "Counter output QA (pin 3), the least significant bit."),
    "DOWN": I("DOWN", "Count-down clock (pin 4). Keep it HIGH while counting up."),
    "UP": I("UP", "Count-up clock (pin 5). Keep it HIGH while counting down."),
    "QC": O("QC", "Counter output QC (pin 6)."), "QD": O("QD", "Counter output QD (pin 7)."),
    "D": I("D", "Parallel data input D (pin 9)."), "C": I("C", "Parallel data input C (pin 10)."),
    "LOAD": I("LOAD", "Asynchronous parallel load, active LOW (pin 11)."),
    "CO": O("CO", "Carry output, active LOW (pin 12). Pulses LOW when counting up past 15."),
    "BO": O("BO", "Borrow output, active LOW (pin 13). Pulses LOW when counting down past 0."),
    "CLR": I("CLR", "Clear, active HIGH (pin 14). HIGH forces all outputs LOW."),
    "A": I("A", "Parallel data input A (pin 15)."),
}
s193 = clk("74LS193 4-bit up/down counter: clock on UP counts up (DOWN held HIGH)", "D2",
           [("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6")])
chip("74ls193", "74LS193 4-bit up/down binary counter",
     "A 4-bit binary up/down counter with separate count-up and count-down clocks and an active-high clear.",
     ORDER_193, META_193, "SN74LS193", "Bipolar TTL synchronous 4-bit up/down binary counter with clear, dual clock.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 25 MHz guaranteed (typ 32 MHz)"],
      ["Clear pulse width (min)", "20 ns"], ["Package", "DIP-16"]],
     ["The clocks are on pin 4 (DOWN) and pin 5 (UP). Pin 14 is CLR, which is active HIGH, the opposite of most LS counters.",
      "While counting up, DOWN must stay HIGH, and while counting down, UP must stay HIGH. Otherwise the count is wrong.",
      "LOAD (pin 11) is active LOW. Tie it HIGH to count normally.",
      LS_RULE],
     "sn74ls193.pdf", "Count up on a 74LS193", "ls5_74ls193", s193,
     wires([("UP", "D2")], [("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6")],
           [("DOWN", "H"), ("CLR", "GND"), ("LOAD", "H"), ("A", "GND"), ("B", "GND"), ("C", "GND"), ("D", "GND")]),
     model_extra=" The LS table page used is the SN74LS193 column of the combined 192/193 datasheet.")

# ================================================================= 74LS194A  4-bit bidirectional universal shift register, DIP-16
ORDER_194 = ["CLR", "SRSER", "A", "B", "C", "D", "SLSER", "GND", "S0", "S1", "CLK", "QD", "QC", "QB", "QA", "VCC"]
META_194 = {
    "CLR": I("CLR", "Direct overriding clear, active LOW (pin 1). LOW sets all outputs LOW."),
    "SRSER": I("SRSER", "Serial data input for shift right (pin 2)."),
    "A": I("A", "Parallel data input A (pin 3)."), "B": I("B", "Parallel data input B (pin 4)."),
    "C": I("C", "Parallel data input C (pin 5)."), "D": I("D", "Parallel data input D (pin 6)."),
    "SLSER": I("SLSER", "Serial data input for shift left (pin 7)."),
    "S0": I("S0", "Mode control S0 (pin 9). With S1 it selects hold, shift right, shift left or parallel load."),
    "S1": I("S1", "Mode control S1 (pin 10)."),
    "CLK": I("CLK", "Clock (pin 11). Data moves on the low to high edge."),
    "QD": O("QD", "Output QD (pin 12)."), "QC": O("QC", "Output QC (pin 13)."),
    "QB": O("QB", "Output QB (pin 14)."), "QA": O("QA", "Output QA (pin 15)."),
}
s194 = clk("74LS194A shift right: serial data on SR SER moves across QA to QD (S0 HIGH, S1 LOW)", "D5",
           [("QA", "D6"), ("QB", "D7"), ("QC", "D8"), ("QD", "D9")], data_uno="D2")
chip("74ls194a", "74LS194A 4-bit bidirectional universal shift register",
     "A 4-bit register that can hold, shift right, shift left or load 4 parallel bits, chosen by two mode inputs.",
     ORDER_194, META_194, "SN74LS194A", "Bipolar TTL 4-bit bidirectional universal shift register with direct clear.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 25 MHz guaranteed (typ 36 MHz)"],
      ["Clear pulse width (min)", "20 ns"], ["Package", "DIP-16"]],
     ["Pin 1 is the active-LOW clear and pin 9 is S0. The outputs QA to QD are on pins 15, 14, 13 and 12 (counting down).",
      "Shift right needs S0 HIGH and S1 LOW (datasheet text). Holding both LOW freezes the register.",
      "Change the mode inputs S0 and S1 only while the clock is HIGH, or the register can take a wrong mode.",
      LS_RULE],
     "sn74ls194a.pdf", "Shift right on a 74LS194A", "ls5_74ls194a", s194,
     wires([("SRSER", "D2"), ("CLK", "D5")], [("QA", "D6"), ("QB", "D7"), ("QC", "D8"), ("QD", "D9")],
           [("CLR", "H"), ("S0", "H"), ("S1", "GND"), ("A", "GND"), ("B", "GND"), ("C", "GND"), ("D", "GND"),
            ("SLSER", "GND")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS247  BCD to 7-segment decoder, open collector, DIP-16
ORDER_247 = ["B", "C", "LT", "BIRBO", "RBI", "D", "A", "GND", "SEGE", "SEGD", "SEGC", "SEGB", "SEGA", "SEGG", "SEGF", "VCC"]
META_247 = {
    "B": I("B", "BCD input bit 1 (pin 1)."), "C": I("C", "BCD input bit 2 (pin 2)."),
    "LT": I("LT", "Lamp test, active LOW (pin 3). LOW turns on all segments."),
    "BIRBO": ("sig_in", "BI/RBO", "Blanking input or ripple-blanking output, pin 4 (wire-AND of both functions)."),
    "RBI": I("RBI", "Ripple-blanking input, active LOW (pin 5). LOW blanks a leading or trailing zero."),
    "D": I("D", "BCD input bit 3 (pin 6)."), "A": I("A", "BCD input bit 0, the least significant bit (pin 7)."),
    "SEGE": O("e", "Segment e, active LOW open collector (pin 9)."), "SEGD": O("d", "Segment d, active LOW open collector (pin 10)."),
    "SEGC": O("c", "Segment c, active LOW open collector (pin 11)."), "SEGB": O("b", "Segment b, active LOW open collector (pin 12)."),
    "SEGA": O("a", "Segment a, active LOW open collector (pin 13)."), "SEGG": O("g", "Segment g, active LOW open collector (pin 14)."),
    "SEGF": O("f", "Segment f, active LOW open collector (pin 15)."),
}
s247 = comb("74LS247 BCD to 7-segment: the segment outputs are active LOW (open collector, pull-ups needed)",
            [("A", "D2"), ("B", "D3"), ("C", "D4"), ("D", "D5")],
            [("SEGA", "D6"), ("SEGB", "D7"), ("SEGC", "D8"), ("SEGD", "D9"), ("SEGE", "D10"), ("SEGF", "D11"), ("SEGG", "D12")], pullup=True)
chip("74ls247", "74LS247 BCD to 7-segment decoder/driver",
     "Turns a 4-bit BCD number into the segment drive for a common-anode 7-segment display. Outputs are open collector.",
     ORDER_247, META_247, "SN74LS247", "Bipolar TTL BCD to 7-segment decoder/driver with open-collector outputs, 15 V rated.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Off-state output voltage (VO(off), max)", "15 V"], ["On-state output current (IO(on), max)", "24 mA"],
      ["BI/RBO output high (IOH max)", "-50 uA"], ["BI/RBO output low (IOL max)", "3.2 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-16"]],
     ["The segment outputs are open collector and active LOW. They need a pull-up resistor to the display supply, or they never read HIGH.",
      "Pin 4 is BI/RBO, a wire-AND pin. Do not drive it hard from a logic output; leave it HIGH to show all digits.",
      "Pin 3 is LT (lamp test) and pin 5 is RBI. Both are active LOW and should be tied HIGH for normal use.",
      "Outputs are rated 15 V off-state (VO(off) max in the recommended table), so the pull-up can go to a supply above 5 V within that rating."],
     "sn74ls247.pdf", "Show digits 0 to 9 on a 74LS247 display", "ls5_74ls247", s247,
     wires([("A", "D2"), ("B", "D3"), ("C", "D4"), ("D", "D5")],
           [("SEGA", "D6"), ("SEGB", "D7"), ("SEGC", "D8"), ("SEGD", "D9"), ("SEGE", "D10"), ("SEGF", "D11"), ("SEGG", "D12")],
           [("LT", "H"), ("BIRBO", "H"), ("RBI", "H")]),
     outputs_note=OC_RULE, model_extra=" The LS column values come from the SN74LS247 recommended table on the combined 246/247/LS247/LS248 datasheet.")

# ================================================================= 74LS279A  quadruple S-R latch, DIP-16
ORDER_279 = ["1R", "1S1", "1S2", "1Q", "2R", "2S", "2Q", "GND", "3Q", "3R", "3S1", "3S2", "4Q", "4R", "4S", "VCC"]
META_279 = {
    "1R": I("1R", "Latch 1 reset, active LOW (pin 1)."), "1S1": I("1S1", "Latch 1 set input 1, active LOW (pin 2)."),
    "1S2": I("1S2", "Latch 1 set input 2, active LOW (pin 3). Both set inputs LOW together set the latch."),
    "1Q": O("1Q", "Latch 1 output (pin 4)."), "2R": I("2R", "Latch 2 reset, active LOW (pin 5)."),
    "2S": I("2S", "Latch 2 set, active LOW (pin 6)."), "2Q": O("2Q", "Latch 2 output (pin 7)."),
    "3Q": O("3Q", "Latch 3 output (pin 9)."), "3R": I("3R", "Latch 3 reset, active LOW (pin 10)."),
    "3S1": I("3S1", "Latch 3 set input 1, active LOW (pin 11)."), "3S2": I("3S2", "Latch 3 set input 2, active LOW (pin 12)."),
    "4Q": O("4Q", "Latch 4 output (pin 13)."), "4R": I("4R", "Latch 4 reset, active LOW (pin 14)."),
    "4S": I("4S", "Latch 4 set, active LOW (pin 15)."),
}
s279 = comb("74LS279A S-R latch 1: the 1S1 input sets Q HIGH and 1R resets Q LOW (both active LOW)",
            [("1S1", "D2"), ("1R", "D3")], [("1Q", "D4")])
chip("74ls279a", "74LS279A quadruple S-R latch",
     "Four set-reset latches. Each set and reset input is active LOW; the output follows the last action.",
     ORDER_279, META_279, "SN74LS279A", "Bipolar TTL quadruple S-R latch with active-LOW set and reset.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Pulse duration, low (min)", "20 ns"],
      ["Package", "DIP-16"]],
     ["Latches 1 and 3 have two set inputs (1S1/1S2 and 3S1/3S2) and latches 2 and 4 have one set input. Read the pin numbers.",
      "Both set and reset LOW at the same time is not a stable state. Do not drive both inputs LOW together.",
      "Set and reset are active LOW: a HIGH on an unused input is the inactive level, so tie unused inputs HIGH.",
      LS_RULE],
     "sn74ls279a.pdf", "Set and reset latch 1 on a 74LS279A", "ls5_74ls279a", s279,
     wires([("1S1", "D2"), ("1R", "D3")], [("1Q", "D4")],
           [("1S2", "H"), ("2R", "H"), ("2S", "H"), ("3R", "H"), ("3S1", "H"), ("3S2", "H"), ("4R", "H"), ("4S", "H")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS280  9-bit odd/even parity generator/checker, DIP-14
ORDER_280 = ["G", "H", "NC", "I", "EVEN", "ODD", "GND", "A", "B", "C", "D", "E", "F", "VCC"]
META_280 = {
    "G": I("G", "Data input G (pin 1)."), "H": I("H", "Data input H (pin 2)."),
    "NC": NC("NC", "No internal connection (pin 3). Leave it open."), "I": I("I", "Data input I (pin 4)."),
    "EVEN": O("SigmaEVEN", "Even-parity output (pin 5). HIGH when an even number of inputs is HIGH."),
    "ODD": O("SigmaODD", "Odd-parity output (pin 6). HIGH when an odd number of inputs is HIGH."),
    "A": I("A", "Data input A (pin 8)."), "B": I("B", "Data input B (pin 9)."), "C": I("C", "Data input C (pin 10)."),
    "D": I("D", "Data input D (pin 11)."), "E": I("E", "Data input E (pin 12)."), "F": I("F", "Data input F (pin 13)."),
}
s280 = comb("74LS280 parity: 6 data bits on A to F, G H I tied LOW; read the EVEN and ODD outputs",
            [("A", "D2"), ("B", "D3"), ("C", "D4"), ("D", "D5"), ("E", "D6"), ("F", "D7")],
            [("EVEN", "D8"), ("ODD", "D9")])
chip("74ls280", "74LS280 9-bit odd/even parity generator/checker",
     "Counts the HIGH inputs among 9 data lines and shows whether the count is even or odd.",
     ORDER_280, META_280, "SN74LS280", "Bipolar TTL 9-bit odd/even parity generator and checker, cascadable.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Package", "DIP-14"]],
     ["The EVEN and ODD outputs are pins 5 and 6, not the data inputs. Pins 3 is NC and must not be used.",
      "The chip has 9 data inputs (A to I). A 6-bit test leaves G, H and I to be tied on purpose, as the wiring shows.",
      "The parity output for 9 bits is not the same as the parity of fewer bits. Tie unused inputs LOW and count them.",
      UNUSED_RULE],
     "sn74ls280.pdf", "Check parity on a 74LS280", "ls5_74ls280", s280,
     wires([("A", "D2"), ("B", "D3"), ("C", "D4"), ("D", "D5"), ("E", "D6"), ("F", "D7")],
           [("EVEN", "D8"), ("ODD", "D9")],
           [("G", "L"), ("H", "L"), ("I", "L")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS365A  hex bus driver with 3-state outputs, DIP-16
ORDER_365 = ["G1", "A1", "Y1", "A2", "Y2", "A3", "Y3", "GND", "Y4", "A4", "Y5", "A5", "Y6", "A6", "G2", "VCC"]
META_365 = {
    "G1": I("G1", "Output enable 1, active LOW (pin 1). Both G1 and G2 must be LOW for the outputs to drive."),
    "A1": I("A1", "Data input 1 (pin 2)."), "Y1": O("Y1", "Buffered output 1 (pin 3). 3-state."),
    "A2": I("A2", "Data input 2 (pin 4)."), "Y2": O("Y2", "Buffered output 2 (pin 5). 3-state."),
    "A3": I("A3", "Data input 3 (pin 6)."), "Y3": O("Y3", "Buffered output 3 (pin 7). 3-state."),
    "Y4": O("Y4", "Buffered output 4 (pin 9). 3-state."), "A4": I("A4", "Data input 4 (pin 10)."),
    "Y5": O("Y5", "Buffered output 5 (pin 11). 3-state."), "A5": I("A5", "Data input 5 (pin 12)."),
    "Y6": O("Y6", "Buffered output 6 (pin 13). 3-state."), "A6": I("A6", "Data input 6 (pin 14)."),
    "G2": I("G2", "Output enable 2, active LOW (pin 15)."),
}
s365 = comb("74LS365A buffer 1: A1 drives Y1 while G1 and G2 are both LOW",
            [("A1", "D2")], [("Y1", "D3")])
chip("74ls365a", "74LS365A hex buffer/line driver, 3-state",
     "Six non-inverting buffers with 3-state outputs, enabled in two groups by active-LOW controls G1 and G2.",
     ORDER_365, META_365, "SN74LS365A", "Bipolar TTL hex buffer/line driver with 3-state outputs (non-inverting).",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-16"]],
     ["Both G1 (pin 1) and G2 (pin 15) must be LOW to enable the outputs. The outputs are 3-state: when disabled they float.",
      "Y1 is pin 3 and A1 is pin 2. Pin 15 is G2, not an output.",
      "Two outputs wired together on one bus need a driver disabled at the same time; otherwise they fight.",
      LS_RULE],
     "sn74ls365a.pdf", "Buffer one signal through a 74LS365A", "ls5_74ls365a", s365,
     wires([("A1", "D2")], [("Y1", "D3")],
           [("G1", "GND"), ("G2", "GND"), ("A2", "GND"), ("A3", "GND"), ("A4", "GND"), ("A5", "GND"), ("A6", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The LS column of the combined 365A-368A datasheet is used; the 'LS365A' and 'LS367A' share one recommended table.")

# ================================================================= 74LS367A  hex buffer, 4+2 3-state groups, DIP-16
ORDER_367 = ["1G", "1A1", "1Y1", "1A2", "1Y2", "1A3", "1Y3", "GND", "1Y4", "1A4", "2Y1", "2A1", "2Y2", "2A2", "2G", "VCC"]
META_367 = {
    "1G": I("1G", "Enable for buffers 1A1 to 1A4, active LOW (pin 1)."),
    "1A1": I("1A1", "Data input 1A1 (pin 2)."), "1Y1": O("1Y1", "Output 1Y1 (pin 3). 3-state."),
    "1A2": I("1A2", "Data input 1A2 (pin 4)."), "1Y2": O("1Y2", "Output 1Y2 (pin 5). 3-state."),
    "1A3": I("1A3", "Data input 1A3 (pin 6)."), "1Y3": O("1Y3", "Output 1Y3 (pin 7). 3-state."),
    "1Y4": O("1Y4", "Output 1Y4 (pin 9). 3-state."), "1A4": I("1A4", "Data input 1A4 (pin 10)."),
    "2Y1": O("2Y1", "Output 2Y1 (pin 11). 3-state."), "2A1": I("2A1", "Data input 2A1 (pin 12)."),
    "2Y2": O("2Y2", "Output 2Y2 (pin 13). 3-state."), "2A2": I("2A2", "Data input 2A2 (pin 14)."),
    "2G": I("2G", "Enable for buffers 2A1 and 2A2, active LOW (pin 15)."),
}
s367 = comb("74LS367A buffer 1A1: the 1Y1 output follows 1A1 while 1G is LOW",
            [("1A1", "D2")], [("1Y1", "D3")])
chip("74ls367a", "74LS367A hex buffer, 4 and 2 outputs with separate enables",
     "Six non-inverting buffers with 3-state outputs. Four share enable 1G and two share enable 2G.",
     ORDER_367, META_367, "SN74LS367A", "Bipolar TTL hex buffer with 3-state outputs in a 4-plus-2 arrangement (non-inverting).",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-16"]],
     ["The two enables are separate: 1G (pin 1) for four buffers and 2G (pin 15) for two. Do not assume one enable controls all six.",
      "The outputs are 3-state; when disabled they float. Two drivers on one bus must not be enabled together.",
      "Pin 9 is 1Y4 and pin 10 is 1A4. The second group's outputs are 2Y1 (pin 11) and 2Y2 (pin 13).",
      LS_RULE],
     "sn74ls367a.pdf", "Buffer one signal through a 74LS367A", "ls5_74ls367a", s367,
     wires([("1A1", "D2")], [("1Y1", "D3")],
           [("1G", "GND"), ("2G", "H"), ("1A2", "GND"), ("1A3", "GND"), ("1A4", "GND"), ("2A1", "GND"), ("2A2", "GND")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS377  octal D flip-flop with enable, DIP-20
ORDER_377 = ["G", "1Q", "1D", "2D", "2Q", "3Q", "3D", "4D", "4Q", "GND", "CLK", "5Q", "5D", "6D", "6Q", "7Q", "7D", "8D", "8Q", "VCC"]
META_377 = {
    "G": I("G", "Enable, active LOW (pin 1). The flip-flops load D only while G is LOW."),
    "1Q": O("1Q", "Output 1Q (pin 2)."), "1D": I("1D", "Data input 1D (pin 3)."), "2D": I("2D", "Data input 2D (pin 4)."),
    "2Q": O("2Q", "Output 2Q (pin 5)."), "3Q": O("3Q", "Output 3Q (pin 6)."), "3D": I("3D", "Data input 3D (pin 7)."),
    "4D": I("4D", "Data input 4D (pin 8)."), "4Q": O("4Q", "Output 4Q (pin 9)."),
    "CLK": I("CLK", "Clock (pin 11). The flip-flops load on the positive-going edge."),
    "5Q": O("5Q", "Output 5Q (pin 12)."), "5D": I("5D", "Data input 5D (pin 13)."), "6D": I("6D", "Data input 6D (pin 14)."),
    "6Q": O("6Q", "Output 6Q (pin 15)."), "7Q": O("7Q", "Output 7Q (pin 16)."), "7D": I("7D", "Data input 7D (pin 17)."),
    "8D": I("8D", "Data input 8D (pin 18)."), "8Q": O("8Q", "Output 8Q (pin 19)."),
}
s377 = clk("74LS377 octal register: D on 1D is stored on each rising clock edge while G is LOW", "D2",
           [("1Q", "D4")], data_uno="D3")
chip("74ls377", "74LS377 octal D flip-flop with enable",
     "Eight D flip-flops with one shared clock and one active-LOW enable. Data loads on the rising clock edge.",
     ORDER_377, META_377, "SN74LS377", "Bipolar TTL octal D-type flip-flop with common clock and active-LOW enable.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 30 MHz guaranteed (typ 40 MHz)"],
      ["Data setup time (min)", "20 ns"], ["Package", "DIP-20"]],
     ["Pin 1 is the enable G, active LOW. A HIGH on G blocks new data; the outputs keep the last value.",
      "The clock is on pin 11 and VCC is on pin 20. Pin 10 is GND.",
      "Data must be stable for the setup time (20 ns min) before the clock rises. Changing D right at the edge is a race.",
      LS_RULE],
     "sn74ls377.pdf", "Store a bit in a 74LS377", "ls5_74ls377", s377,
     wires([("CLK", "D2"), ("1D", "D3")], [("1Q", "D4")],
           [("G", "GND"), ("2D", "GND"), ("3D", "GND"), ("4D", "GND"), ("5D", "GND"), ("6D", "GND"), ("7D", "GND"), ("8D", "GND")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS390  dual decade counter, DIP-16
ORDER_390 = ["1CKA", "1CLR", "1QA", "1CKB", "1QB", "1QC", "1QD", "GND", "2QD", "2QC", "2QB", "2CKB", "2QA", "2CLR", "2CKA", "VCC"]
META_390 = {
    "1CKA": I("1CKA", "Clock input A for counter 1, the divide-by-2 stage (pin 1)."),
    "1CLR": I("1CLR", "Clear for counter 1, active HIGH (pin 2). HIGH forces the outputs LOW."),
    "1QA": O("1QA", "Counter 1 output QA (pin 3), the divide-by-2 output."),
    "1CKB": I("1CKB", "Clock input B for counter 1, the divide-by-5 stage (pin 4)."),
    "1QB": O("1QB", "Counter 1 output QB (pin 5)."), "1QC": O("1QC", "Counter 1 output QC (pin 6)."),
    "1QD": O("1QD", "Counter 1 output QD (pin 7)."),
    "2QD": O("2QD", "Counter 2 output QD (pin 9)."), "2QC": O("2QC", "Counter 2 output QC (pin 10)."),
    "2QB": O("2QB", "Counter 2 output QB (pin 11)."), "2CKB": I("2CKB", "Clock input B for counter 2 (pin 12)."),
    "2QA": O("2QA", "Counter 2 output QA (pin 13)."), "2CLR": I("2CLR", "Clear for counter 2, active HIGH (pin 14)."),
    "2CKA": I("2CKA", "Clock input A for counter 2 (pin 15)."),
}
s390 = clk("74LS390 counter 1 used as a divide-by-2: clock on 1CKA, output on 1QA", "D2", [("1QA", "D3")])
chip("74ls390", "74LS390 dual decade counter",
     "Two independent counters, each with a divide-by-2 and a divide-by-5 section that can be chained into a BCD decade.",
     ORDER_390, META_390, "SN74LS390", "Bipolar TTL dual decade counter with separate divide-by-2 and divide-by-5 clocks and clear.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Count frequency, A input", "at least 25 MHz guaranteed (typ 35 MHz)"],
      ["Count frequency, B input", "at least 12.5 MHz guaranteed (typ 20 MHz)"], ["Package", "DIP-16"]],
     ["Counter 1 has its divide-by-2 clock on pin 1 (1CKA) and its divide-by-5 clock on pin 4 (1CKB). A BCD count needs QA wired to CKB.",
      "Clear is active HIGH (pins 2 and 14). Tie them LOW for normal counting.",
      "The sketch counts on 1CKA only and reads 1QA (pin 3). It does not show the full BCD sequence; that needs the QA to CKB wire.",
      LS_RULE],
     "sn74ls390.pdf", "Divide a clock by 2 with a 74LS390", "ls5_74ls390", s390,
     wires([("1CKA", "D2")], [("1QA", "D3")],
           [("1CLR", "GND"), ("1CKB", "GND"), ("2CKA", "GND"), ("2CKB", "GND"), ("2CLR", "GND")]),
     model_extra=" The LS column of the combined 390/393 datasheet gives the clock figures (A input at least 25 MHz, B input at least 12.5 MHz, both guaranteed) and clear HIGH.")

# ================================================================= 74LS393  dual 4-bit binary counter, DIP-14
ORDER_393 = ["1A", "1CLR", "1QA", "1QB", "1QC", "1QD", "GND", "2QD", "2QC", "2QB", "2QA", "2CLR", "2A", "VCC"]
META_393 = {
    "1A": I("1A", "Clock input for counter 1, the divide-by-2 stage (pin 1)."),
    "1CLR": I("1CLR", "Clear for counter 1, active HIGH (pin 2)."),
    "1QA": O("1QA", "Counter 1 output QA (pin 3), the least significant bit."),
    "1QB": O("1QB", "Counter 1 output QB (pin 4)."), "1QC": O("1QC", "Counter 1 output QC (pin 5)."),
    "1QD": O("1QD", "Counter 1 output QD (pin 6), the most significant bit."),
    "2QD": O("2QD", "Counter 2 output QD (pin 8)."), "2QC": O("2QC", "Counter 2 output QC (pin 9)."),
    "2QB": O("2QB", "Counter 2 output QB (pin 10)."), "2QA": O("2QA", "Counter 2 output QA (pin 11)."),
    "2CLR": I("2CLR", "Clear for counter 2, active HIGH (pin 12)."), "2A": I("2A", "Clock input for counter 2 (pin 13)."),
}
s393 = clk("74LS393 counter 1: clock on 1A, the four outputs form a 4-bit binary count", "D2",
           [("1QA", "D3"), ("1QB", "D4"), ("1QC", "D5"), ("1QD", "D6")])
chip("74ls393", "74LS393 dual 4-bit binary counter",
     "Two independent 4-bit binary counters, each with its own clock and clear.",
     ORDER_393, META_393, "SN74LS393", "Bipolar TTL dual 4-bit binary counter with individual clocks and clears.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Count frequency, A input", "at least 25 MHz guaranteed (typ 35 MHz)"],
      ["Count frequency, B input", "12.5 MHz recommended max (no guaranteed minimum given)"], ["Package", "DIP-14"]],
     ["Counter 1's clock is pin 1 (1A) and its clear is pin 2 (1CLR, active HIGH). Pin 13 is 2A, the clock for counter 2.",
      "The outputs of counter 1 are pins 3, 4, 5 and 6. Pin 7 is GND, pin 14 is VCC.",
      "Counter 2 is tied off in this entry. Its clear (pin 12) is active HIGH and must be tied LOW to count.",
      LS_RULE],
     "sn74ls393.pdf", "Count with a 74LS393", "ls5_74ls393", s393,
     wires([("1A", "D2")], [("1QA", "D3"), ("1QB", "D4"), ("1QC", "D5"), ("1QD", "D6")],
           [("1CLR", "GND"), ("2CLR", "GND"), ("2A", "GND")]),
     model_extra=" The LS column of the combined 390/393 datasheet is used. The A input is guaranteed at least 25 MHz (typ 35 MHz); the switching table gives no B-input minimum for the 393, so 12.5 MHz is only the recommended maximum.")

# ================================================================= 74LS540  octal buffer, inverting, 3-state, DIP-20
ORDER_540 = ["G1", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND", "Y8", "Y7", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "G2", "VCC"]
META_540 = {
    "G1": I("G1", "Output enable 1, active LOW (pin 1). Both G1 and G2 LOW enable the outputs."),
    "A1": I("A1", "Data input A1 (pin 2)."), "A2": I("A2", "Data input A2 (pin 3)."), "A3": I("A3", "Data input A3 (pin 4)."),
    "A4": I("A4", "Data input A4 (pin 5)."), "A5": I("A5", "Data input A5 (pin 6)."), "A6": I("A6", "Data input A6 (pin 7)."),
    "A7": I("A7", "Data input A7 (pin 8)."), "A8": I("A8", "Data input A8 (pin 9)."),
    "Y8": O("Y8", "Inverted output Y8 (pin 11). 3-state."), "Y7": O("Y7", "Inverted output Y7 (pin 12). 3-state."),
    "Y6": O("Y6", "Inverted output Y6 (pin 13). 3-state."), "Y5": O("Y5", "Inverted output Y5 (pin 14). 3-state."),
    "Y4": O("Y4", "Inverted output Y4 (pin 15). 3-state."), "Y3": O("Y3", "Inverted output Y3 (pin 16). 3-state."),
    "Y2": O("Y2", "Inverted output Y2 (pin 17). 3-state."), "Y1": O("Y1", "Inverted output Y1 (pin 18). 3-state."),
    "G2": I("G2", "Output enable 2, active LOW (pin 19)."),
}
s540 = comb("74LS540 inverter buffer 1: Y1 is the inverse of A1 while G1 and G2 are LOW",
            [("A1", "D2")], [("Y1", "D3")])
chip("74ls540", "74LS540 octal buffer/line driver, inverting, 3-state",
     "Eight inverting buffers with 3-state outputs, split into two enable groups of four by a 2-input NOR control.",
     ORDER_540, META_540, "SN74LS540", "Bipolar TTL octal inverting buffer/line driver with 3-state outputs.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.6 V"],
      ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-20"]],
     ["The output is the inverse of the input: A HIGH gives Y LOW. Do not expect the same polarity as the 74LS541.",
      "Both G1 (pin 1) and G2 (pin 19) must be LOW to enable the outputs. Pin 10 is GND, pin 20 is VCC.",
      "VIL max for this part is 0.6 V, lower than the usual 0.8 V. Keep input LOW levels below 0.6 V.",
      UNUSED_RULE],
     "sn74ls540.pdf", "Invert a signal with a 74LS540", "ls5_74ls540", s540,
     wires([("A1", "D2")], [("Y1", "D3")],
           [("G1", "GND"), ("G2", "GND"), ("A2", "GND"), ("A3", "GND"), ("A4", "GND"), ("A5", "GND"), ("A6", "GND"),
            ("A7", "GND"), ("A8", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The 540 and 541 share one datasheet (the same PDF is used for both).")

# ================================================================= 74LS541  octal buffer, non-inverting, 3-state, DIP-20
ORDER_541 = ORDER_540
META_541 = dict(META_540)
META_541.update({
    "Y8": O("Y8", "Output Y8 (pin 11). Non-inverting, 3-state."), "Y7": O("Y7", "Output Y7 (pin 12). Non-inverting, 3-state."),
    "Y6": O("Y6", "Output Y6 (pin 13). Non-inverting, 3-state."), "Y5": O("Y5", "Output Y5 (pin 14). Non-inverting, 3-state."),
    "Y4": O("Y4", "Output Y4 (pin 15). Non-inverting, 3-state."), "Y3": O("Y3", "Output Y3 (pin 16). Non-inverting, 3-state."),
    "Y2": O("Y2", "Output Y2 (pin 17). Non-inverting, 3-state."), "Y1": O("Y1", "Output Y1 (pin 18). Non-inverting, 3-state."),
})
s541 = comb("74LS541 buffer 1: Y1 follows A1 while G1 and G2 are LOW",
            [("A1", "D2")], [("Y1", "D3")])
chip("74ls541", "74LS541 octal buffer/line driver, non-inverting, 3-state",
     "Eight non-inverting buffers with 3-state outputs, split into two enable groups of four by a 2-input NOR control.",
     ORDER_541, META_541, "SN74LS541", "Bipolar TTL octal non-inverting buffer/line driver with 3-state outputs.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.6 V"],
      ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-20"]],
     ["The output follows the input (not inverted). The 540 is the inverting part, so do not swap them without checking the pin table.",
      "Both G1 (pin 1) and G2 (pin 19) must be LOW to enable the outputs. Pin 10 is GND, pin 20 is VCC.",
      "VIL max for this part is 0.6 V, lower than the usual 0.8 V. Keep input LOW levels below 0.6 V.",
      UNUSED_RULE],
     "sn74ls541.pdf", "Buffer a signal through a 74LS541", "ls5_74ls541", s541,
     wires([("A1", "D2")], [("Y1", "D3")],
           [("G1", "GND"), ("G2", "GND"), ("A2", "GND"), ("A3", "GND"), ("A4", "GND"), ("A5", "GND"), ("A6", "GND"),
            ("A7", "GND"), ("A8", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The 540 and 541 share one datasheet (the same PDF is used for both).")

# ================================================================= 74LS595  8-bit shift register with output latches, DIP-16
ORDER_595 = ["QB", "QC", "QD", "QE", "QF", "QG", "QH", "GND", "QHP", "SRCLR", "SRCK", "RCK", "G", "SER", "QA", "VCC"]
META_595 = {
    "QB": O("QB", "Storage output QB (pin 1). 3-state."), "QC": O("QC", "Storage output QC (pin 2). 3-state."),
    "QD": O("QD", "Storage output QD (pin 3). 3-state."), "QE": O("QE", "Storage output QE (pin 4). 3-state."),
    "QF": O("QF", "Storage output QF (pin 5). 3-state."), "QG": O("QG", "Storage output QG (pin 6). 3-state."),
    "QH": O("QH", "Storage output QH (pin 7). 3-state."),
    "QHP": O("QH'", "Serial output QH' (pin 9). Follows the shift register, not the storage latch."),
    "SRCLR": I("SRCLR", "Shift register clear, active LOW (pin 10)."),
    "SRCK": I("SRCK", "Shift register clock (pin 11). Shifts on the LOW to HIGH edge."),
    "RCK": I("RCK", "Storage register clock (pin 12). Copies the shift register to the outputs on the rising edge."),
    "G": I("G", "Output enable, active LOW (pin 13)."),
    "SER": I("SER", "Serial data input (pin 14)."),
    "QA": O("QA", "Storage output QA (pin 15). 3-state."),
}
s595 = clk("74LS595 serial-out: data on SER shifts through, read the serial output QH' (pin 9)", "D3",
           [("QHP", "D5")], data_uno="D2")
chip("74ls595", "74LS595 8-bit shift register with output latches, 3-state",
     "Shifts 8 bits in serially, then copies them to 8 latched 3-state outputs. Cascades to make longer registers.",
     ORDER_595, META_595, "SN74LS595", "Bipolar TTL 8-bit serial-in, storage-latch parallel-out shift register with 3-state outputs.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-2.6 mA (QA to QH); -1 mA (QH')"], ["Output low (IOL max)", "24 mA (QA to QH); 16 mA (QH')"],
      ["Shift clock (recommended max)", "20 MHz (no guaranteed minimum given)"], ["Package", "DIP-16"]],
     ["Pin 9 (QH') is the serial output and changes with the shift clock. QA to QH (pins 15, 1 to 7) change only on the register clock (pin 12).",
      "The shift clock is pin 11 and the register clock is pin 12. Both are positive-edge triggered. Tie them together and the outputs lag by one pulse.",
      "The outputs are 3-state: G (pin 13) must be LOW to drive them. Pin 10 is the active-LOW shift clear.",
      LS_RULE],
     "sn74ls595.pdf", "Shift a serial byte through a 74LS595", "ls5_74ls595", s595,
     wires([("SER", "D2"), ("SRCK", "D3")], [("QHP", "D5")],
           [("RCK", "GND"), ("G", "GND"), ("SRCLR", "H")]),
     outputs_note=OUT_RULE, model_extra=" The sketch reads the serial output QH' (pin 9); the storage outputs need the RCK clock.")

# ================================================================= 74LS640  octal bus transceiver, inverting, 3-state, DIP-20
ORDER_640 = ["DIR", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND", "B8", "B7", "B6", "B5", "B4", "B3", "B2", "B1", "G", "VCC"]
META_640 = {
    "DIR": I("DIR", "Direction control (pin 1). HIGH sends A data to the B side; LOW sends B data to A."),
    "A1": ("sig_in", "A1", "Bus A side, bit 1 (pin 2). An input when sending A to B."),
    "A2": ("sig_in", "A2", "Bus A side, bit 2 (pin 3)."), "A3": ("sig_in", "A3", "Bus A side, bit 3 (pin 4)."),
    "A4": ("sig_in", "A4", "Bus A side, bit 4 (pin 5)."), "A5": ("sig_in", "A5", "Bus A side, bit 5 (pin 6)."),
    "A6": ("sig_in", "A6", "Bus A side, bit 6 (pin 7)."), "A7": ("sig_in", "A7", "Bus A side, bit 7 (pin 8)."),
    "A8": ("sig_in", "A8", "Bus A side, bit 8 (pin 9)."),
    "B8": ("sig_out", "B8", "Bus B side, bit 8 (pin 11). Inverted; 3-state."),
    "B7": ("sig_out", "B7", "Bus B side, bit 7 (pin 12). Inverted; 3-state."),
    "B6": ("sig_out", "B6", "Bus B side, bit 6 (pin 13). Inverted; 3-state."),
    "B5": ("sig_out", "B5", "Bus B side, bit 5 (pin 14). Inverted; 3-state."),
    "B4": ("sig_out", "B4", "Bus B side, bit 4 (pin 15). Inverted; 3-state."),
    "B3": ("sig_out", "B3", "Bus B side, bit 3 (pin 16). Inverted; 3-state."),
    "B2": ("sig_out", "B2", "Bus B side, bit 2 (pin 17). Inverted; 3-state."),
    "B1": ("sig_out", "B1", "Bus B side, bit 1 (pin 18). Inverted; 3-state."),
    "G": I("G", "Output enable, active LOW (pin 19). HIGH isolates both buses."),
}
s640 = comb("74LS640 transceiver, A to B: A1 sends to B1 inverted while DIR is HIGH and G is LOW",
            [("A1", "D2")], [("B1", "D3")])
chip("74ls640", "74LS640 octal bus transceiver, inverting, 3-state",
     "Eight bidirectional buffers that send data from bus A to bus B or back, with a direction pin and an enable.",
     ORDER_640, META_640, "SN74LS640", "Bipolar TTL octal bus transceiver, inverting, 3-state outputs.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.6 V"],
      ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-20"]],
     ["The B side is inverted: a HIGH on A gives a LOW on B. Use the 645 if you need non-inverting data.",
      "DIR (pin 1) sets the direction and G (pin 19) enables. With G HIGH both buses are isolated.",
      "A side and B side are on opposite sides of the package: A1 is pin 2, B1 is pin 18. Do not mix them up.",
      "VIL max for this part is 0.6 V, lower than the usual 0.8 V."],
     "sn74ls640.pdf", "Send a bit from bus A to bus B", "ls5_74ls640", s640,
     wires([("A1", "D2")], [("B1", "D3")],
           [("DIR", "H"), ("G", "GND"), ("A2", "GND"), ("A3", "GND"), ("A4", "GND"), ("A5", "GND"), ("A6", "GND"),
            ("A7", "GND"), ("A8", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The LS640 is the inverting member of the 640-645 family; the datasheet covers 640 to 645 together.")

# ================================================================= 74LS688  8-bit identity comparator, totem-pole, DIP-20
ORDER_688 = ["G", "P0", "Q0", "P1", "Q1", "P2", "Q2", "P3", "Q3", "GND", "P4", "Q4", "P5", "Q5", "P6", "Q6", "P7", "Q7", "PEQQ", "VCC"]
META_688 = {
    "G": I("G", "Enable, active LOW (pin 1). LOW lets the output show the comparison."),
    "P0": I("P0", "Word P, bit 0 (pin 2)."), "Q0": I("Q0", "Word Q, bit 0 (pin 3)."),
    "P1": I("P1", "Word P, bit 1 (pin 4)."), "Q1": I("Q1", "Word Q, bit 1 (pin 5)."),
    "P2": I("P2", "Word P, bit 2 (pin 6)."), "Q2": I("Q2", "Word Q, bit 2 (pin 7)."),
    "P3": I("P3", "Word P, bit 3 (pin 8)."), "Q3": I("Q3", "Word Q, bit 3 (pin 9)."),
    "P4": I("P4", "Word P, bit 4 (pin 11)."), "Q4": I("Q4", "Word Q, bit 4 (pin 12)."),
    "P5": I("P5", "Word P, bit 5 (pin 13)."), "Q5": I("Q5", "Word Q, bit 5 (pin 14)."),
    "P6": I("P6", "Word P, bit 6 (pin 15)."), "Q6": I("Q6", "Word Q, bit 6 (pin 16)."),
    "P7": I("P7", "Word P, bit 7 (pin 17)."), "Q7": I("Q7", "Word Q, bit 7 (pin 18)."),
    "PEQQ": O("P=Q", "Output, active LOW (pin 19). LOW when the two 8-bit words are equal (and G is LOW)."),
}
s688 = comb("74LS688 identity comparator: P0 against Q0, all other bits tied LOW; P=Q goes LOW when they match",
            [("P0", "D2"), ("Q0", "D3")], [("PEQQ", "D4")])
chip("74ls688", "74LS688 8-bit identity comparator",
     "Compares two 8-bit words and makes its output LOW when they are equal. Totem-pole output.",
     ORDER_688, META_688, "SN74LS688", "Bipolar TTL 8-bit identity comparator with totem-pole output and active-LOW enable.",
     [["Supply", "4.85 to 5.25 V (as printed in the datasheet table)"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "24 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-20"]],
     ["The output on pin 19 is P=Q (active LOW). It is LOW when the words match, so the output reads inverted to a normal equality flag.",
      "The supply minimum in the printed table is 4.85 V (the other LS parts list 4.75 V). Use 5 V nominal.",
      "Pin 1 is the enable G (active LOW). Tie it LOW when you want the comparison to show.",
      UNUSED_RULE],
     "sn74ls688.pdf", "Compare two 8-bit words with a 74LS688", "ls5_74ls688", s688,
     wires([("P0", "D2"), ("Q0", "D3")], [("PEQQ", "D4")],
           [("G", "GND"), ("P1", "GND"), ("Q1", "GND"), ("P2", "GND"), ("Q2", "GND"), ("P3", "GND"), ("Q3", "GND"),
            ("P4", "GND"), ("Q4", "GND"), ("P5", "GND"), ("Q5", "GND"), ("P6", "GND"), ("Q6", "GND"), ("P7", "GND"), ("Q7", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The LS688 is one of the 682-688 family; its pinout is the one drawn for the SN74LS688 DW/N package.")

# ================================================================= 74LS47  BCD to 7-segment decoder, open collector, active-LOW, DIP-16
ORDER_47 = ["B", "C", "LT", "BIRBO", "RBI", "D", "A", "GND", "SEGE", "SEGD", "SEGC", "SEGB", "SEGA", "SEGG", "SEGF", "VCC"]
META_47 = {
    "B": I("B", "BCD input bit 1 (pin 1)."), "C": I("C", "BCD input bit 2 (pin 2)."),
    "LT": I("LT", "Lamp test, active LOW (pin 3)."),
    "BIRBO": ("sig_in", "BI/RBO", "Blanking input or ripple-blanking output (pin 4)."),
    "RBI": I("RBI", "Ripple-blanking input, active LOW (pin 5)."),
    "D": I("D", "BCD input bit 3 (pin 6)."), "A": I("A", "BCD input bit 0 (pin 7)."),
    "SEGE": O("e", "Segment e, active LOW open collector (pin 9)."), "SEGD": O("d", "Segment d, active LOW open collector (pin 10)."),
    "SEGC": O("c", "Segment c, active LOW open collector (pin 11)."), "SEGB": O("b", "Segment b, active LOW open collector (pin 12)."),
    "SEGA": O("a", "Segment a, active LOW open collector (pin 13)."), "SEGG": O("g", "Segment g, active LOW open collector (pin 14)."),
    "SEGF": O("f", "Segment f, active LOW open collector (pin 15)."),
}
s47 = comb("74LS47 BCD to 7-segment: active-LOW open-collector outputs (pull-ups needed)",
           [("A", "D2"), ("B", "D3"), ("C", "D4"), ("D", "D5")],
           [("SEGA", "D6"), ("SEGB", "D7"), ("SEGC", "D8"), ("SEGD", "D9"), ("SEGE", "D10"), ("SEGF", "D11"), ("SEGG", "D12")], pullup=True)
chip("74ls47", "74LS47 BCD to 7-segment decoder/driver, open collector",
     "Turns a 4-bit BCD number into the segment drive for a common-anode 7-segment display, with 15 V open-collector outputs.",
     ORDER_47, META_47, "SN74LS47", "Bipolar TTL BCD to 7-segment decoder/driver with open-collector outputs, 15 V rated.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Off-state output voltage (VO(off), max)", "15 V"], ["On-state output current (IO(on), max)", "24 mA"],
      ["BI/RBO output high (IOH max)", "-50 uA"], ["BI/RBO output low (IOL max)", "3.2 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-16"]],
     ["The outputs are active LOW open collector. A segment lights when its output is pulled LOW, so pull-ups to the display supply are needed.",
      "Pin 4 is BI/RBO (blanking input or ripple-blanking output). Tie it HIGH for normal display.",
      "Pin 3 (LT) is lamp test, active LOW. Tie it HIGH unless you want all segments on.",
      "The LS47 is for common-anode displays. A common-cathode display needs the 48 or 49 family."],
     "sn74ls47.pdf", "Show digits on a 74LS47 common-anode display", "ls5_74ls47", s47,
     wires([("A", "D2"), ("B", "D3"), ("C", "D4"), ("D", "D5")],
           [("SEGA", "D6"), ("SEGB", "D7"), ("SEGC", "D8"), ("SEGD", "D9"), ("SEGE", "D10"), ("SEGF", "D11"), ("SEGG", "D12")],
           [("LT", "H"), ("BIRBO", "H"), ("RBI", "H")]),
     outputs_note=OC_RULE)

# ================================================================= 74LS85  4-bit magnitude comparator, DIP-16
ORDER_85 = ["B3", "ALTBIN", "AEQBIN", "AGTBIN", "AGTBOUT", "AEQBOUT", "ALTBOUT", "GND", "B0", "A0", "B1", "A1", "A2", "B2", "A3", "VCC"]
META_85 = {
    "B3": I("B3", "Word B, bit 3 (pin 1), the most significant bit."),
    "ALTBIN": I("A<B in", "Cascade input: A less than B from the lower stage (pin 2). Tie LOW for the least significant stage."),
    "AEQBIN": I("A=B in", "Cascade input: A equal to B from the lower stage (pin 3). Tie HIGH for the least significant stage."),
    "AGTBIN": I("A>B in", "Cascade input: A greater than B from the lower stage (pin 4). Tie LOW for the least significant stage."),
    "AGTBOUT": O("A>B out", "Output: A greater than B (pin 5)."),
    "AEQBOUT": O("A=B out", "Output: A equal to B (pin 6)."),
    "ALTBOUT": O("A<B out", "Output: A less than B (pin 7)."),
    "B0": I("B0", "Word B, bit 0 (pin 9)."), "A0": I("A0", "Word A, bit 0 (pin 10)."),
    "B1": I("B1", "Word B, bit 1 (pin 11)."), "A1": I("A1", "Word A, bit 1 (pin 12)."),
    "A2": I("A2", "Word A, bit 2 (pin 13)."), "B2": I("B2", "Word B, bit 2 (pin 14)."),
    "A3": I("A3", "Word A, bit 3 (pin 15), the most significant bit."),
}
s85 = comb("74LS85 4-bit comparator: A1 and B1 are the high bits, A0 and B0 the low bits; the cascade inputs are set for a single chip",
           [("A1", "D4"), ("B1", "D5"), ("A0", "D2"), ("B0", "D3")],
           [("AGTBOUT", "D6"), ("AEQBOUT", "D7"), ("ALTBOUT", "D8")])
chip("74ls85", "74LS85 4-bit magnitude comparator",
     "Compares two 4-bit words and shows A greater than B, A equal to B, or A less than B. Cascades for longer words.",
     ORDER_85, META_85, "SN74LS85", "Bipolar TTL 4-bit magnitude comparator with cascade inputs.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.7 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-16"]],
     ["Pin 2 (A<B in), pin 3 (A=B in) and pin 4 (A>B in) are cascade inputs. A single chip needs 2 LOW, 3 HIGH and 4 LOW.",
      "The cascade inputs are not the outputs. The outputs are pins 5, 6 and 7 (A>B, A=B, A<B).",
      "B3 is pin 1 and A3 is pin 15. The word order is not the same as a 4-bit adder's pin order.",
      "The datasheet says a single stage needs a HIGH on A=B in, so tie pin 3 HIGH."],
     "sn74ls85.pdf", "Compare two 4-bit numbers with a 74LS85", "ls5_74ls85", s85,
     wires([("A0", "D2"), ("B0", "D3"), ("A1", "D4"), ("B1", "D5")],
           [("AGTBOUT", "D6"), ("AEQBOUT", "D7"), ("ALTBOUT", "D8")],
           [("B3", "GND"), ("A2", "GND"), ("B2", "GND"), ("A3", "GND"), ("ALTBIN", "GND"), ("AEQBIN", "H"), ("AGTBIN", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The LS column (VIL max 0.7 V) of the 85 datasheet is used.")

# ================================================================= 74LS123  dual retriggerable monostable, DIP-16
ORDER_123 = ["1A", "1B", "1CLR", "1QN", "2Q", "2CEXT", "2REXT", "GND", "2A", "2B", "2CLR", "2QN", "1Q", "1CEXT", "1REXT", "VCC"]
META_123 = {
    "1A": I("1A", "Trigger input A, gated, active LOW (pin 1)."),
    "1B": I("1B", "Trigger input B, gated, active HIGH (pin 2). A rising edge here triggers the output pulse."),
    "1CLR": I("1CLR", "Clear, active LOW (pin 3). LOW ends the output pulse early."),
    "1QN": O("1Q-bar", "Complement output, active LOW (pin 4)."),
    "2Q": O("2Q", "Output 2Q (pin 5)."),
    "2CEXT": ("sig_out", "2Cext", "External timing capacitor, pin 6. Connect a capacitor from here to 2Rext/Cext."),
    "2REXT": ("sig_in", "2Rext/Cext", "External timing resistor and capacitor node, pin 7. Connect a resistor to VCC."),
    "2A": I("2A", "Trigger input A for monostable 2 (pin 9)."), "2B": I("2B", "Trigger input B for monostable 2 (pin 10)."),
    "2CLR": I("2CLR", "Clear for monostable 2, active LOW (pin 11)."),
    "2QN": O("2Q-bar", "Complement output 2Q-bar (pin 12)."),
    "1Q": O("1Q", "Output 1Q (pin 13)."),
    "1CEXT": ("sig_out", "1Cext", "External timing capacitor for monostable 1 (pin 14)."),
    "1REXT": ("sig_in", "1Rext/Cext", "External timing resistor for monostable 1 (pin 15). Connect a resistor to VCC."),
}
s123 = clk("74LS123 monostable 1: each rising edge on 1B starts an output pulse on 1Q (needs external R and C)", "D2", [("1Q", "D3")])
chip("74ls123", "74LS123 dual retriggerable monostable multivibrator",
     "Two one-shots. A trigger starts a pulse whose length is set by an external resistor and capacitor; a new trigger can extend it.",
     ORDER_123, META_123, "SN74LS123", "Bipolar TTL dual retriggerable monostable multivibrator with clear.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"],
      ["Timing resistor, Rext (min to max)", "5 kOhm to 260 kOhm"], ["Input pulse width (min)", "40 ns"],
      ["Package", "DIP-16"]],
     ["The output pulse length is set by an external resistor (pin 15 or 7 to VCC) and an external capacitor (pins 14 or 6). Without them the output does not time.",
      "Pin 13 is 1Q and pin 4 is 1Q-bar (the bar is on pin 4, not pin 13). Check the drawing before wiring.",
      "Trigger 1A is active LOW and 1B is active HIGH. Both 1A and 1B must be in the active state for a pulse.",
      LS_RULE],
     "sn74ls123.pdf", "Make a one-shot pulse with a 74LS123", "ls5_74ls123", s123,
     wires([("1B", "D2")], [("1Q", "D3")],
           [("1A", "GND"), ("1CLR", "H"), ("2A", "GND"), ("2B", "GND"), ("2CLR", "H")]),
     outputs_note=OUT_RULE, model_extra=" The external R and C are not in the model; the wiring does not show them, so the sketch will not time without them.")

# ================================================================= 74LS163A  synchronous 4-bit binary counter, DIP-16
ORDER_163 = ["CLR", "CLK", "A", "B", "C", "D", "ENP", "GND", "LOAD", "ENT", "QD", "QC", "QB", "QA", "RCO", "VCC"]
META_163 = {
    "CLR": I("CLR", "Synchronous clear, active LOW (pin 1). The clear takes effect on the next clock edge."),
    "CLK": I("CLK", "Clock (pin 2). The counter changes on the rising edge."),
    "A": I("A", "Parallel data input A (pin 3)."), "B": I("B", "Parallel data input B (pin 4)."),
    "C": I("C", "Parallel data input C (pin 5)."), "D": I("D", "Parallel data input D (pin 6)."),
    "ENP": I("ENP", "Count enable P (pin 7). HIGH is needed, with ENT, to count."),
    "LOAD": I("LOAD", "Synchronous parallel load, active LOW (pin 9)."),
    "ENT": I("ENT", "Count enable T (pin 10). HIGH is needed, with ENP, to count."),
    "QD": O("QD", "Counter output QD (pin 11)."), "QC": O("QC", "Counter output QC (pin 12)."),
    "QB": O("QB", "Counter output QB (pin 13)."), "QA": O("QA", "Counter output QA (pin 14)."),
    "RCO": O("RCO", "Ripple carry output (pin 15). HIGH at the terminal count while ENT is HIGH."),
}
s163 = clk("74LS163A binary counter: count on each rising edge with ENP and ENT HIGH", "D2",
           [("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6"), ("RCO", "D7")])
chip("74ls163a", "74LS163A synchronous 4-bit binary counter",
     "A 4-bit binary counter with synchronous clear, synchronous parallel load and two count enables.",
     ORDER_163, META_163, "SN74LS163A", "Bipolar TTL synchronous 4-bit binary counter with synchronous clear, parallel load and carry output.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Max clock", "at least 25 MHz guaranteed (typ 32 MHz)"],
      ["Clock pulse width (min)", "25 ns"], ["Package", "DIP-16"]],
     ["The clear (pin 1) is synchronous: it works only on the next rising clock edge, not immediately.",
      "The counter counts only when both ENP (pin 7) and ENT (pin 10) are HIGH. Leaving either floating stops the count.",
      "The outputs are QA (pin 14) to QD (pin 11), counting down the pins. RCO is pin 15.",
      LS_RULE],
     "sn74ls163a.pdf", "Count up on a 74LS163A", "ls5_74ls163a", s163,
     wires([("CLK", "D2")], [("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6"), ("RCO", "D7")],
           [("CLR", "H"), ("LOAD", "H"), ("ENP", "H"), ("ENT", "H"), ("A", "GND"), ("B", "GND"), ("C", "GND"), ("D", "GND")]),
     outputs_note=OUT_RULE)

# ================================================================= 74LS241  octal buffer, non-inverting, 3-state, DIP-20
ORDER_241 = ["1G", "1A1", "2Y4", "1A2", "2Y3", "1A3", "2Y2", "1A4", "2Y1", "GND", "2A1", "1Y4", "2A2", "1Y3", "2A3", "1Y2", "2A4", "1Y1", "2G", "VCC"]
META_241 = {
    "1G": I("1G", "Enable for buffers 1, active LOW (pin 1)."),
    "1A1": I("1A1", "Data input 1A1 (pin 2)."), "2Y4": O("2Y4", "Output 2Y4 (pin 3). 3-state."),
    "1A2": I("1A2", "Data input 1A2 (pin 4)."), "2Y3": O("2Y3", "Output 2Y3 (pin 5). 3-state."),
    "1A3": I("1A3", "Data input 1A3 (pin 6)."), "2Y2": O("2Y2", "Output 2Y2 (pin 7). 3-state."),
    "1A4": I("1A4", "Data input 1A4 (pin 8)."), "2Y1": O("2Y1", "Output 2Y1 (pin 9). 3-state."),
    "2A1": I("2A1", "Data input 2A1 (pin 11)."), "1Y4": O("1Y4", "Output 1Y4 (pin 12). 3-state."),
    "2A2": I("2A2", "Data input 2A2 (pin 13)."), "1Y3": O("1Y3", "Output 1Y3 (pin 14). 3-state."),
    "2A3": I("2A3", "Data input 2A3 (pin 15)."), "1Y2": O("1Y2", "Output 1Y2 (pin 16). 3-state."),
    "2A4": I("2A4", "Data input 2A4 (pin 17)."), "1Y1": O("1Y1", "Output 1Y1 (pin 18). 3-state."),
    "2G": I("2G", "Enable for buffers 2, active HIGH (pin 19). Note the opposite sense to 1G."),
}
s241 = comb("74LS241 buffer 1: Y1 follows A1 while 1G is LOW",
            [("1A1", "D2")], [("1Y1", "D3")])
chip("74ls241", "74LS241 octal buffer/line driver, 3-state",
     "Eight non-inverting buffers with 3-state outputs. Two groups of four, with 1G active LOW and 2G active HIGH.",
     ORDER_241, META_241, "SN74LS241", "Bipolar TTL octal buffer/line driver with 3-state outputs, one enable active LOW and one active HIGH.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-20"]],
     ["The two enables have opposite sense: 1G (pin 1) is active LOW and 2G (pin 19) is active HIGH. Check each one before wiring.",
      "The outputs are not in the same order as the inputs on the chip: Y1 is pin 18 and A1 is pin 2.",
      "The outputs are 3-state. Disable a group before another driver puts data on the same bus.",
      LS_RULE],
     "sn74ls241.pdf", "Buffer a signal through a 74LS241", "ls5_74ls241", s241,
     wires([("1A1", "D2")], [("1Y1", "D3")],
           [("1G", "GND"), ("2G", "GND"), ("1A2", "GND"), ("1A3", "GND"), ("1A4", "GND"),
            ("2A1", "GND"), ("2A2", "GND"), ("2A3", "GND"), ("2A4", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The LS241 is the non-inverting member of the 240-244 family; the same PDF covers the 240 and 244.")

# ================================================================= 74LS283  4-bit binary full adder with fast carry, DIP-16
ORDER_283 = ["S2", "B2", "A2", "S1", "A1", "B1", "C0", "GND", "C4", "S4", "B4", "A4", "S3", "A3", "B3", "VCC"]
META_283 = {
    "S2": O("S2", "Sum bit 2 (pin 1)."), "B2": I("B2", "Addend B, bit 2 (pin 2)."), "A2": I("A2", "Addend A, bit 2 (pin 3)."),
    "S1": O("S1", "Sum bit 1 (pin 4)."), "A1": I("A1", "Addend A, bit 1 (pin 5)."), "B1": I("B1", "Addend B, bit 1 (pin 6)."),
    "C0": I("C0", "Carry in (pin 7)."), "C4": O("C4", "Carry out (pin 9)."),
    "S4": O("S4", "Sum bit 4 (pin 10)."), "B4": I("B4", "Addend B, bit 4 (pin 11)."), "A4": I("A4", "Addend A, bit 4 (pin 12)."),
    "S3": O("S3", "Sum bit 3 (pin 13)."), "A3": I("A3", "Addend A, bit 3 (pin 14)."), "B3": I("B3", "Addend B, bit 3 (pin 15)."),
}
s283 = comb("74LS283 adder: A1 and B1 are added with carry C0 (tied LOW), with A2 and B2 on the next bits",
            [("A2", "D4"), ("B2", "D5"), ("A1", "D2"), ("B1", "D3")],
            [("S1", "D6"), ("S2", "D7")])
chip("74ls283", "74LS283 4-bit binary full adder",
     "Adds two 4-bit binary numbers and a carry in, with fast internal carry look-ahead.",
     ORDER_283, META_283, "SN74LS283", "Bipolar TTL 4-bit binary full adder with fast carry.",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Operating temperature", "0 to 70 C"],
      ["Package", "DIP-16"]],
     ["The sum outputs are S1 (pin 4), S2 (pin 1), S3 (pin 13) and S4 (pin 10). The sums are not in pin order.",
      "The carry in (C0) is pin 7 and the carry out (C4) is pin 9. Carry in must be LOW for a plain add.",
      "Each addend bit is on two pins (A and B). A2 is pin 3 and B2 is pin 2: check the drawing before wiring.",
      UNUSED_RULE],
     "sn74ls283.pdf", "Add two 2-bit numbers with a 74LS283", "ls5_74ls283", s283,
     wires([("A1", "D2"), ("B1", "D3"), ("A2", "D4"), ("B2", "D5")], [("S1", "D6"), ("S2", "D7")],
           [("C0", "GND"), ("A3", "GND"), ("B3", "GND"), ("A4", "GND"), ("B4", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The sketch adds two 2-bit numbers (A3, B3, A4, B4 tied LOW); S3, S4 and C4 are not wired.")

# ================================================================= 74LS92  divide-by-12 counter, DIP-14
ORDER_92 = ["CKB", "NC1", "NC2", "NC3", "VCC", "R01", "R02", "QD", "QC", "GND", "QB", "QA", "NC4", "CKA"]
META_92 = {
    "CKB": I("CKB", "Clock input B, the divide-by-6 stage (pin 1)."),
    "NC1": NC("NC", "No internal connection (pin 2)."), "NC2": NC("NC", "No internal connection (pin 3)."),
    "NC3": NC("NC", "No internal connection (pin 4)."),
    "R01": I("R0(1)", "Reset input 1, active HIGH (pin 6). Both R0 inputs HIGH clear the counter."),
    "R02": I("R0(2)", "Reset input 2, active HIGH (pin 7)."),
    "QD": O("QD", "Counter output QD (pin 8)."), "QC": O("QC", "Counter output QC (pin 9)."),
    "QB": O("QB", "Counter output QB (pin 11)."), "QA": O("QA", "Counter output QA (pin 12), the divide-by-2 output."),
    "NC4": NC("NC", "No internal connection (pin 13)."),
    "CKA": I("CKA", "Clock input A, the divide-by-2 stage (pin 14)."),
}
s92 = clk("74LS92 counter A: clock on CKA, output QA toggles on each clock pulse (divide by 2)", "D2", [("QA", "D3")])
chip("74ls92", "74LS92 divide-by-twelve counter",
     "A counter with a divide-by-2 stage and a divide-by-6 stage that can be chained into a divide-by-12.",
     ORDER_92, META_92, "SN74LS92", "Bipolar TTL divide-by-twelve counter (divide-by-2 plus divide-by-6 stages).",
     [["Supply", "4.75 to 5.25 V"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-400 uA"], ["Output low (IOL max)", "8 mA"], ["Count frequency, A input", "at least 32 MHz guaranteed (typ 42 MHz)"],
      ["Count frequency, B input", "at least 16 MHz guaranteed (no typical value given)"], ["Package", "DIP-14"]],
     ["Pin 12 is QA (divide-by-2) and pin 14 is CKA. For a full divide-by-12, QA must be wired to CKB (pin 1): that wire is not in this model.",
      "Pins 2, 3, 4 and 13 have no internal connection. Pin 5 is VCC and pin 10 is GND.",
      "Both reset inputs (pins 6 and 7) must be HIGH to clear the counter. Leave one LOW and the reset does nothing.",
      LS_RULE],
     "sn74ls92.pdf", "Divide a clock by 2 with a 74LS92", "ls5_74ls92", s92,
     wires([("CKA", "D2")], [("QA", "D3")], [("CKB", "GND"), ("R01", "GND"), ("R02", "GND")]),
     outputs_note=OUT_RULE, model_extra=" The sketch counts on CKA only; a divide-by-12 needs the QA to CKB connection, which is not in the wiring list.")

if __name__ == "__main__":
    pass
