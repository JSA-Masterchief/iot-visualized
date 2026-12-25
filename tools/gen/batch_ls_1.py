"""Batch ls_1 (ti-74ls): 74LS (bipolar TTL, 5 V only) logic in DIP packages.

Pin numbers were read from the TI datasheets (SDLS/SCLS revisions, downloaded from
https://www.ti.com/lit/ds/symlink/<part>.pdf). Text-layer drawings were read with PyMuPDF word positions;
drawings that exist only as images were rendered and read by eye. Supply range, input thresholds and
output currents come from the datasheet's recommended operating conditions for the SN74LS part.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm row spacing)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
SUPPLY = "4.75 to 5.25 V (SN74LS)"
LS_RULE = "LS inputs float HIGH: an open input reads as 1. Tie unused inputs to GND or 5V on purpose."


def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


def meta_in(name, text):
    return ("sig_in", name, text)


def meta_out(name, text):
    return ("sig_out", name, text)


GND_META = ("gnd", "GND", "Ground.")
VCC_META = ("power", "VCC", "Supply, 4.75 to 5.25 V (5 V only: LS parts are not safe on 3.3 V). Put a 100 nF capacitor from here to GND, close to the chip.")


def chip(cid, name, summary, order, meta, label, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch,
         wiring, vih=True, outputs_note="", model_extra=""):
    """order: pin labels for pins 1..N. meta: label -> (kind, name, text). vih: inputs carry min_high_v 2 V (datasheet VIH min)."""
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
        elif kind == "io":
            extra = {"min_high_v": 2.0} if vih else {}
            p = pin(lab, nm, "io", tx, [f"pin {i}"], drives_v="vcc", **extra)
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
        sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers, recommended operating conditions, function" + (", switching characteristics (max clock)" if any(k.startswith(("Max clock", "Count frequency", "Shift clock")) for k, _ in specs) else "")),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", order, label, "TI"), data, sketch_name, sketch)


STD_SPECS = lambda pkg, extra: [["Supply", SUPPLY]] + extra + [["Package", pkg]]

# ---------------------------------------------------------------- gates
ORDER_14_GATE = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3B", "3A", "4Y", "4B", "4A", "VCC"]
GATE_META = {
    "1A": meta_in("1A", "Gate 1 input A."), "1B": meta_in("1B", "Gate 1 input B."), "1Y": meta_out("1Y", "Gate 1 output."),
    "2A": meta_in("2A", "Gate 2 input A."), "2B": meta_in("2B", "Gate 2 input B."), "2Y": meta_out("2Y", "Gate 2 output."),
    "3Y": meta_out("3Y", "Gate 3 output."), "3B": meta_in("3B", "Gate 3 input B. Pin 9, not pin 10 (the 3A input is pin 10)."),
    "3A": meta_in("3A", "Gate 3 input A. Pin 10, not pin 9 (the 3B input is pin 9)."),
    "4Y": meta_out("4Y", "Gate 4 output."), "4B": meta_in("4B", "Gate 4 input B. Pin 12."), "4A": meta_in("4A", "Gate 4 input A. Pin 13."),
}

NAND_SKETCH = """
// 74LS00: print the truth table of gate 1 (inputs on D2 and D3, output read on D4).
// Wiring: 1A -> D2, 1B -> D3, 1Y -> D4, VCC -> 5V, GND -> GND. Unused inputs 2A..4B -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  for (int v = 0; v < 4; v++) {
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(2, a);
    digitalWrite(3, b);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print(" B="); Serial.print(b);
    Serial.print("  Y="); Serial.println(digitalRead(4));
  }
}

void loop() {}
"""

chip("74ls00", "74LS00 quad NAND gate", "Four 2-input NAND gates in the 5 V TTL family. Same job as the 74HC00, but a different family with different input and output levels.",
     ORDER_14_GATE, GATE_META, "SN74LS00", "Four bipolar TTL 2-input NAND gates.",
     STD_SPECS("DIP-14", [["Gates", "4 x 2-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output low (IOL max)", "8 mA"], ["Output high (IOH max)", "-0.4 mA"]]),
     ["74LS is 5 V only. On a 3.3 V board it is out of spec and the inputs read wrong; 74HC is the choice for 3.3 V.",
      LS_RULE,
      "The output's guaranteed high is 2.5 V at worst (datasheet VOH min). An AVR needs about 3.0 V at 5 V to read a 1, so a 74LS output can read as 0 on a weak chip. Typical output is 3.4 V; if reads are unreliable, use a 74HC buffer in between.",
      "Pin 14 is VCC and pin 7 is GND. Gate 3 and gate 4 have pins that are out of order (3B is pin 9, 3A is pin 10, 4A is pin 13): check the drawing before wiring."],
     "sn74ls00.pdf", "Print the truth table", "ls_truth_nand", NAND_SKETCH,
     [W("1A", "D2"), W("1B", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("2B", "GND_1", True), W("3A", "GND_1", True), W("3B", "GND_1", True),
      W("4A", "GND_1", True), W("4B", "GND_1", True)])

INV_ORDER = ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"]
INV_META = {
    "1A": meta_in("1A", "Input of inverter 1."), "1Y": meta_out("1Y", "Output of inverter 1: the opposite of 1A."),
    "2A": meta_in("2A", "Input of inverter 2."), "2Y": meta_out("2Y", "Output of inverter 2."),
    "3A": meta_in("3A", "Input of inverter 3."), "3Y": meta_out("3Y", "Output of inverter 3."),
    "4Y": meta_out("4Y", "Output of inverter 4."), "4A": meta_in("4A", "Input of inverter 4."),
    "5Y": meta_out("5Y", "Output of inverter 5."), "5A": meta_in("5A", "Input of inverter 5."),
    "6Y": meta_out("6Y", "Output of inverter 6."), "6A": meta_in("6A", "Input of inverter 6."),
}

INV_SKETCH = """
// 74LS04 hex inverter: drive 1A from D2 and read 1Y on D3. 1Y is the opposite of 1A.
// Wiring: 1A -> D2, 1Y -> D3, VCC -> 5V, GND -> GND. Unused inputs 2A..6A -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("1A = "); Serial.print(a);
    Serial.print("  ->  1Y = "); Serial.println(digitalRead(3));
  }
  delay(1000);
}
"""

chip("74ls04", "74LS04 hex inverter", "Six NOT gates (inverters) in one 5 V TTL package. The simplest logic chip: it flips a 0 to a 1 and back.",
     INV_ORDER, INV_META, "SN74LS04", "Six bipolar TTL inverters with totem-pole outputs.",
     STD_SPECS("DIP-14", [["Gates", "6 x inverter"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"]]),
     ["Unused inverter inputs must go to GND or 5V. Left open they read 1, and the output is 0.",
      LS_RULE,
      "Drive an LED through a series resistor. A motor or relay needs a transistor between it and the output."],
     "sn74ls04.pdf", "Invert one signal", "ls_inv04", INV_SKETCH,
     [W("1A", "D2"), W("1Y", "D3"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("3A", "GND_1", True), W("4A", "GND_1", True), W("5A", "GND_1", True), W("6A", "GND_1", True)])

OC_SKETCH = """
// 74LS05 hex inverter with OPEN-COLLECTOR outputs. A 1 on 1Y only comes from a pull-up resistor.
// Wiring: 1A -> D2, 1Y -> D3, VCC -> 5V, GND -> GND. Unused inputs 2A..6A -> GND.
// The internal pull-up on D3 is weak (about 35 kOhm): it is enough for this test, not for a real design (use 1-10 kOhm to 5 V).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT_PULLUP);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("1A = "); Serial.print(a);
    Serial.print("  ->  1Y = "); Serial.println(digitalRead(3));
  }
  delay(1000);
}
"""

chip("74ls05", "74LS05 hex inverter, open collector", "Six inverters whose outputs can only pull LOW. A high output needs an external pull-up resistor to 5 V. Used for wired-OR signals and for level shifting up.",
     INV_ORDER, INV_META, "SN74LS05", "Six bipolar TTL inverters with open-collector outputs (no pull-up inside).",
     STD_SPECS("DIP-14", [["Gates", "6 x inverter, open collector"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Pull-up", "external, to 5 V (required)"]]),
     ["Open collector: without a pull-up resistor the output never goes high. The datasheet calls the pull-up 'required'.",
      "The pull-up sets the high level. A 5 V pull-up gives a 5 V high; a 3.3 V pull-up makes a 3.3 V high for the next chip.",
      "Several open-collector outputs on one pull-up make a wired-OR: any one output pulling low pulls the line low.",
      LS_RULE],
     "sn74ls05.pdf", "Invert with a pull-up", "ls_inv05", OC_SKETCH,
     [W("1A", "D2"), W("1Y", "D3"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("3A", "GND_1", True), W("4A", "GND_1", True), W("5A", "GND_1", True), W("6A", "GND_1", True)],
     outputs_note="Open collector: the output can only pull low. Add a pull-up resistor to the supply on each output that must go high.")

SCHMITT_SKETCH = """
// 74LS14 hex Schmitt-trigger inverter. Its inputs switch at two thresholds (hysteresis), so a slow or noisy edge is cleaned up.
// Wiring: 1A -> D2, 1Y -> D3, VCC -> 5V, GND -> GND. Unused inputs 2A..6A -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("1A = "); Serial.print(a);
    Serial.print("  ->  1Y = "); Serial.println(digitalRead(3));
  }
  delay(1000);
}
"""

chip("74ls14", "74LS14 hex Schmitt inverter", "Six inverters with Schmitt-trigger inputs: they switch cleanly on slow or noisy signals. Used to square up a sensor edge or to clean a switch.",
     INV_ORDER, INV_META, "SN74LS14", "Six bipolar TTL Schmitt-trigger inverters.",
     STD_SPECS("DIP-14", [["Gates", "6 x Schmitt inverter"], ["Output low (IOL max)", "8 mA"], ["Output high (IOH max)", "-0.4 mA"]]),
     ["A Schmitt input has two switching levels. The output changes only after the input crosses the upper or lower level, not at a single point.",
      "Schmitt inputs do not remove switch bounce by themselves: a bouncing button can still toggle the output more than once. Add an RC filter or debounce in code.",
      LS_RULE],
     "sn74ls14.pdf", "Invert with hysteresis", "ls_schmitt14", SCHMITT_SKETCH,
     [W("1A", "D2"), W("1Y", "D3"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2A", "GND_1", True), W("3A", "GND_1", True), W("4A", "GND_1", True), W("5A", "GND_1", True), W("6A", "GND_1", True)],
     vih=False)

# ---------------------------------------------------------------- tri-state buffers
TRI_ORDER = ["1G", "1A", "1Y", "2G", "2A", "2Y", "GND", "3Y", "3A", "3G", "4Y", "4A", "4G", "VCC"]


def tri_meta(active_low):
    en = "active low: low enables the output, high puts it in high impedance" if active_low else "active high: high enables the output, low puts it in high impedance"
    return {
        "1G": meta_in("1G" + ("*" if active_low else ""), f"Enable of buffer 1, {en}."),
        "2G": meta_in("2G" + ("*" if active_low else ""), f"Enable of buffer 2, {en}."),
        "3G": meta_in("3G" + ("*" if active_low else ""), f"Enable of buffer 3, {en}."),
        "4G": meta_in("4G" + ("*" if active_low else ""), f"Enable of buffer 4, {en}."),
        "1A": meta_in("1A", "Data input of buffer 1."), "2A": meta_in("2A", "Data input of buffer 2."),
        "3A": meta_in("3A", "Data input of buffer 3."), "4A": meta_in("4A", "Data input of buffer 4."),
        "1Y": meta_out("1Y", "Output of buffer 1. Floats (high impedance) when its enable is off."),
        "2Y": meta_out("2Y", "Output of buffer 2. Floats (high impedance) when its enable is off."),
        "3Y": meta_out("3Y", "Output of buffer 3. Floats (high impedance) when its enable is off."),
        "4Y": meta_out("4Y", "Output of buffer 4. Floats (high impedance) when its enable is off."),
    }


def tri_sketch(part_no, active_low):
    enabled_expr = "en == 0" if active_low else "en == 1"
    lvl = "low" if active_low else "high"
    return f"""
// 74LS{part_no}: buffer 1. Data 1A on D2, enable 1G on D3 (enabled when {lvl}), output 1Y read on D4.
// When the buffer is disabled its output floats, so the pull-up on D4 makes it read 1 whatever 1A is.
// Wiring: 1A -> D2, 1G -> D3, 1Y -> D4, VCC -> 5V, GND -> GND. Other enables tied off; unused data inputs -> GND.

void setup() {{
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT_PULLUP);
  Serial.begin(9600);
}}

void loop() {{
  for (int en = 0; en < 2; en++) {{
    for (int a = 0; a < 2; a++) {{
      digitalWrite(3, en);
      digitalWrite(2, a);
      delay(5);
      Serial.print("G = "); Serial.print(en);
      Serial.print({enabled_expr} ? "  (enabled)  " : "  (disabled) ");
      Serial.print("A = "); Serial.print(a);
      Serial.print("  Y = "); Serial.println(digitalRead(4));
    }}
  }}
  Serial.println();
  delay(3000);
}}
"""


TRI_WIRING = lambda: [W("1A", "D2"), W("1G", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
                      W("2G", "5V", True), W("3G", "5V", True), W("4G", "5V", True),
                      W("2A", "GND_1", True), W("3A", "GND_1", True), W("4A", "GND_1", True)]

chip("74ls125a", "74LS125A quad tri-state buffer", "Four buffers, each with an enable that can disconnect its output. Lets several chips share one wire. Enables are active low.",
     TRI_ORDER, tri_meta(True), "SN74LS125A", "Four bipolar TTL buffers with 3-state outputs and active-low enables.",
     STD_SPECS("DIP-14", [["Buffers", "4, separate enables"], ["Enable", "active low (G low = on)"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"]]),
     ["The enables are active low: tie a G pin to GND to keep that buffer on, to 5V to switch it off.",
      "A disabled output floats. Add a pull-up or pull-down if the line must have a known level when nothing drives it.",
      "The 74LS126A has the same pinout but active-high enables. Check which part you have before wiring.",
      LS_RULE],
     "sn74ls125a.pdf", "Show the tri-state output", "ls_tri125", tri_sketch("125A", True), TRI_WIRING(), outputs_note="Tri-state: the output can float when disabled.")

chip("74ls126a", "74LS126A quad tri-state buffer", "Four buffers with 3-state outputs and active-high enables. Same pinout as the 74LS125A, opposite enable polarity.",
     TRI_ORDER, tri_meta(False), "SN74LS126A", "Four bipolar TTL buffers with 3-state outputs and active-high enables.",
     STD_SPECS("DIP-14", [["Buffers", "4, separate enables"], ["Enable", "active high (G high = on)"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"]]),
     ["The enables are active high: tie a G pin to 5V to keep that buffer on, to GND to switch it off.",
      "The 74LS125A has the same pinout with active-low enables. Do not swap them without checking the enable polarity.",
      "A disabled output floats; add a pull resistor if the line must not drift.",
      LS_RULE],
     "sn74ls126a.pdf", "Show the tri-state output", "ls_tri126", tri_sketch("126A", False),
     [W("1A", "D2"), W("1G", "D3"), W("1Y", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
      W("2G", "GND_1", True), W("3G", "GND_1", True), W("4G", "GND_1", True),
      W("2A", "GND_1", True), W("3A", "GND_1", True), W("4A", "GND_1", True)],
     outputs_note="Tri-state: the output can float when disabled.")

# ---------------------------------------------------------------- decoder
DEC_ORDER = ["A", "B", "C", "G2A", "G2B", "G1", "Y7", "GND", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "Y0", "VCC"]
DEC_META = {
    "A": meta_in("A", "Select bit A, least significant. A, B and C pick which output goes low."),
    "B": meta_in("B", "Select bit B."), "C": meta_in("C", "Select bit C, most significant."),
    "G2A": meta_in("G2A*", "Enable 2A, active low. Both G2A and G2B must be low for the decoder to work."),
    "G2B": meta_in("G2B*", "Enable 2B, active low."),
    "G1": meta_in("G1", "Enable 1, active high: must be high for the decoder to work."),
    "Y0": meta_out("Y0*", "Output 0: goes low when A B C = 0 0 0 and the chip is enabled."),
    "Y1": meta_out("Y1*", "Output 1: low when A B C = 1 0 0."), "Y2": meta_out("Y2*", "Output 2: low when A B C = 0 1 0."),
    "Y3": meta_out("Y3*", "Output 3: low when A B C = 1 1 0."), "Y4": meta_out("Y4*", "Output 4: low when A B C = 0 0 1."),
    "Y5": meta_out("Y5*", "Output 5: low when A B C = 1 0 1."), "Y6": meta_out("Y6*", "Output 6: low when A B C = 0 1 1."),
    "Y7": meta_out("Y7*", "Output 7: low when A B C = 1 1 1."),
}

DEC_SKETCH = """
// 74LS138 3-to-8 decoder: step the select inputs A, B, C through 0..7 and show which output goes low.
// G1 is driven high from D5; G2A and G2B are tied low. Outputs Y0..Y7 are read on D6..D13.
// Wiring: A -> D2, B -> D3, C -> D4, G1 -> D5, Y0 -> D6, Y1 -> D7, ..., Y7 -> D13, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  for (int p = 2; p <= 5; p++) pinMode(p, OUTPUT);
  for (int p = 6; p <= 13; p++) pinMode(p, INPUT);
  digitalWrite(5, HIGH);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    digitalWrite(2, n & 1);
    digitalWrite(3, (n >> 1) & 1);
    digitalWrite(4, (n >> 2) & 1);
    delay(5);
    Serial.print("select "); Serial.print(n);
    Serial.print(" -> Y7..Y0 = ");
    for (int p = 13; p >= 6; p--) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
"""

dec_wiring = [W("A", "D2"), W("B", "D3"), W("C", "D4"), W("G1", "D5"), W("G2A", "GND_1", True), W("G2B", "GND_1", True),
              W("VCC", "5V"), W("GND", "GND_1")] + [W(f"Y{k}", f"D{6 + k}") for k in range(8)]
chip("74ls138", "74LS138 3-to-8 line decoder", "Turns a 3-bit number into one of eight active-low outputs. Three enable inputs let several decoders cascade.",
     DEC_ORDER, DEC_META, "SN74LS138", "Bipolar TTL 3-to-8 decoder/demultiplexer with active-low outputs.",
     STD_SPECS("DIP-16", [["Function", "3-to-8 decoder"], ["Outputs", "active low"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
                          ["Output low (IOL max)", "8 mA"], ["Output high (IOH max)", "-0.4 mA"]]),
     ["Outputs are active low: the selected one goes LOW and the other seven stay high. That suits chip-select lines.",
      "All three enables must be in the right state: G1 high, G2A low and G2B low. A floating enable reads as the wrong state and gives random output.",
      "The datasheet marks G2A and G2B with bars: both are active low, and G1 is the one that is active high.",
      LS_RULE],
     "sn74ls138.pdf", "Walk through the eight outputs", "ls_dec138", DEC_SKETCH, dec_wiring)

# ---------------------------------------------------------------- shift register
SR_ORDER = ["SH_LD", "CLK", "E", "F", "G", "H", "QH_N", "GND", "QH", "SER", "A", "B", "C", "D", "CLK_INH", "VCC"]
SR_META = {
    "SH_LD": meta_in("SH/LD*", "Shift/load, active low: low copies the parallel inputs A..H into the register; high shifts."),
    "CLK": meta_in("CLK", "Clock. Data shifts on the rising edge while CLK INH is low."),
    "E": meta_in("E", "Parallel data input E."), "F": meta_in("F", "Parallel data input F."),
    "G": meta_in("G", "Parallel data input G."), "H": meta_in("H", "Parallel data input H."),
    "QH_N": meta_out("QH*", "Complement of the last bit: the inverse of QH (pin 9)."),
    "QH": meta_out("QH", "Serial data output: the last bit of the register. Read this one."),
    "SER": meta_in("SER", "Serial data input for shifting in. Tie to GND when unused."),
    "A": meta_in("A", "Parallel data input A (the first bit)."), "B": meta_in("B", "Parallel data input B."),
    "C": meta_in("C", "Parallel data input C."), "D": meta_in("D", "Parallel data input D."),
    "CLK_INH": meta_in("CLK INH", "Clock inhibit, active high: when high the clock is ignored. Tie to GND to clock."),
}

SR_SKETCH = """
// 74LS165A: load a fixed 8-bit pattern in parallel, then read it back one bit at a time on QH.
// Wiring: SH/LD -> D2, CLK -> D3, QH -> D4. The parallel inputs are tied: A, C, E, G to 5V and B, D, F, H to GND,
// so the pattern is A=1 B=0 C=1 D=0 E=1 F=0 G=1 H=0. SER and CLK INH are tied to GND.
// QH shows the H bit first, then G, F ... A, so the expected line is 0 1 0 1 0 1 0 1.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, HIGH);   // SH/LD high = shift mode
  digitalWrite(3, LOW);
}

void loop() {
  digitalWrite(2, LOW);    // load the parallel pattern
  delay(1);
  digitalWrite(2, HIGH);
  delay(1);
  Serial.print("QH bits, first to last: ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(4));
    digitalWrite(3, HIGH);  // rising edge shifts the next bit onto QH
    delay(1);
    digitalWrite(3, LOW);
    delay(1);
  }
  Serial.println();
  delay(1000);
}
"""

sr_wiring = [W("SH_LD", "D2"), W("CLK", "D3"), W("QH", "D4"), W("VCC", "5V"), W("GND", "GND_1"),
             W("A", "5V", True), W("B", "GND_1", True), W("C", "5V", True), W("D", "GND_1", True),
             W("E", "5V", True), W("F", "GND_1", True), W("G", "5V", True), W("H", "GND_1", True),
             W("SER", "GND_1", True), W("CLK_INH", "GND_1", True)]
chip("74ls165a", "74LS165A 8-bit parallel-to-serial shift register", "Loads eight parallel inputs at once, then shifts them out one bit at a time on QH. Turns eight switches into two wires.",
     SR_ORDER, SR_META, "SN74LS165A", "Bipolar TTL 8-bit parallel-load shift register.",
     STD_SPECS("DIP-16", [["Function", "8-bit parallel load, serial out"], ["Clock", "active on rising edge"]]),
     ["SH/LD is active low: pull it low to load the inputs, then high to shift. Shifting while loading gives nonsense.",
      "CLK INH (pin 15) must be low for the clock to work. A floating CLK INH blocks the clock.",
      "The QH bar output (pin 7) is the inverse of QH (pin 9). Use one, not both, on the same bit.",
      LS_RULE],
     "sn74ls165a.pdf", "Read eight switches over two wires", "ls_sr165", SR_SKETCH, sr_wiring, vih=False)

# ---------------------------------------------------------------- buffers and bus transceivers
BUF_ORDER = ["1G", "1A1", "2Y4", "1A2", "2Y3", "1A3", "2Y2", "1A4", "2Y1", "GND",
             "2A1", "1Y4", "2A2", "1Y3", "2A3", "1Y2", "2A4", "1Y1", "2G", "VCC"]


def buf_meta(inverting):
    kind = "inverting" if inverting else "non-inverting"
    m = {
        "1G": meta_in("1G*", "Enable of the first four buffers, active low: low turns them on, high puts their outputs in high impedance."),
        "2G": meta_in("2G*", "Enable of the second four buffers, active low."),
        "GND": None,
    }
    for lab in ["1A1", "1A2", "1A3", "1A4", "2A1", "2A2", "2A3", "2A4"]:
        m[lab] = meta_in(lab, f"Data input {lab[-1]} of the {'first' if lab[0] == '1' else 'second'} group of four. Tie unused inputs to GND or 5V.")
    for lab in ["1Y1", "1Y2", "1Y3", "1Y4", "2Y1", "2Y2", "2Y3", "2Y4"]:
        m[lab] = meta_out(lab, f"Output of a {kind} buffer: follows its input when enabled, floats when disabled.")
    return {k: v for k, v in m.items() if v}


BUF_SKETCH = """
// 74LS{p}: one buffer from the octal group. Input 1A1 is driven from D2 and output 1Y1 is read on D3.
// The enable 1G (pin 1) and 2G (pin 19) are tied to GND so the outputs are on.
// Wiring: 1A1 -> D2, 1Y1 -> D3, 1G and 2G -> GND, VCC -> 5V, GND -> GND, the other inputs -> GND.

void setup() {{
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}}

void loop() {{
  for (int a = 0; a <= 1; a++) {{
    digitalWrite(2, a);
    delay(5);
    Serial.print("1A1 = "); Serial.print(a);
    Serial.print("  ->  1Y1 = "); Serial.println(digitalRead(3));
  }}
  delay(1000);
}}
"""

BUF_WIRING = [W("1G", "GND_1", True), W("2G", "GND_1", True), W("1A1", "D2"), W("1Y1", "D3"), W("VCC", "5V"), W("GND", "GND_1")] + \
    [W(lab, "GND_1", True) for lab in ["1A2", "1A3", "1A4", "2A1", "2A2", "2A3", "2A4"]]

chip("74ls240", "74LS240 octal inverting buffer", "Eight inverting buffers in two groups of four, with 3-state outputs. Used to drive a bus or a set of LEDs from a small number of pins.",
     BUF_ORDER, buf_meta(True), "SN74LS240", "Bipolar TTL octal buffer/line driver, inverting, with 3-state outputs (TI shares one datasheet with the 74LS241 and 74LS244).",
     STD_SPECS("DIP-20", [["Function", "8 inverting buffers, 2 enables"], ["Enable", "active low"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"]]),
     ["Inverting: a 1 on an input gives a 0 on its output. The 74LS244 has the same pins but does not invert.",
      "Both enables are active low: tie 1G and 2G to GND for normal use.",
      "A disabled output floats. Pull it up or down if the line must have a known level when no buffer drives it.",
      LS_RULE],
     "sn74ls244.pdf", "Invert one signal", "ls_buf240", BUF_SKETCH.replace("{p}", "240").replace("{{", "{").replace("}}", "}"), BUF_WIRING,
     outputs_note="3-state outputs: when disabled the output floats.")

chip("74ls244", "74LS244 octal buffer", "Eight non-inverting buffers in two groups of four, with 3-state outputs. Outputs follow the inputs. The usual choice for buffering a bus or a switch bank.",
     BUF_ORDER, buf_meta(False), "SN74LS244", "Bipolar TTL octal buffer/line driver, non-inverting, with 3-state outputs (TI shares one datasheet with the 74LS240 and 74LS241).",
     STD_SPECS("DIP-20", [["Function", "8 non-inverting buffers, 2 enables"], ["Enable", "active low"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"]]),
     ["Non-inverting: the output has the same level as the input. The 74LS240 has the same pins but inverts.",
      "Both enables are active low: tie 1G and 2G to GND to turn the buffers on.",
      "The 74LS244 can drive a few LEDs directly through a resistor; for a motor or a bank of relays use a transistor or a driver chip.",
      LS_RULE],
     "sn74ls244.pdf", "Buffer one signal", "ls_buf244", BUF_SKETCH.replace("{p}", "244").replace("{{", "{").replace("}}", "}"), BUF_WIRING,
     outputs_note="3-state outputs: when disabled the output floats.")

BUS_ORDER = ["DIR", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND", "B8", "B7", "B6", "B5", "B4", "B3", "B2", "B1", "OE", "VCC"]
BUS_META = {"DIR": meta_in("DIR", "Direction: high sends A to B, low sends B to A."),
            "OE": meta_in("OE*", "Output enable, active low: low turns both sides on; high puts both in high impedance.")}
for k in range(1, 9):
    BUS_META[f"A{k}"] = ("io", f"A{k}", f"A-side bus line {k}: input when sending A to B, output when sending B to A.")
    BUS_META[f"B{k}"] = ("io", f"B{k}", f"B-side bus line {k}: output when sending A to B, input when sending B to A.")

BUS_SKETCH = """
// 74LS245 octal bus transceiver: DIR high sends the A side to the B side.
// Wiring: DIR -> 5V (high: A to B), OE -> GND (low: outputs on), A1 -> D2, B1 -> D3, VCC -> 5V, GND -> GND.
// The other A and B lines are left open (A lines are bidirectional, so the check does not allow a tie).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A1 = "); Serial.print(a);
    Serial.print("  ->  B1 = "); Serial.println(digitalRead(3));
  }
  delay(1000);
}
"""

chip("74ls245", "74LS245 octal bus transceiver", "Eight bidirectional buffers between two 8-line buses. A DIR pin sets which way data flows. Used to connect a bus to a set of 5 V devices.",
     BUS_ORDER, BUS_META, "SN74LS245", "Bipolar TTL octal bus transceiver with 3-state outputs and a direction control.",
     STD_SPECS("DIP-20", [["Function", "octal bus transceiver, DIR control"], ["Output low (IOL max)", "24 mA"], ["Output high (IOH max)", "-15 mA"]]),
     ["DIR picks the direction for all eight lines at once. Changing DIR while a bus is driven makes two outputs fight each other.",
      "OE (pin 19) switches both sides off when high. Use it to share the bus with another driver.",
      "Its outputs are rated for 24 mA low and -15 mA high (datasheet, SN74LS245): enough for a bus line, not for a motor.",
      LS_RULE],
     "sn74ls245.pdf", "Send A to B", "ls_bus245", BUS_SKETCH,
     [W("DIR", "5V", True), W("OE", "GND_1", True), W("A1", "D2"), W("B1", "D3"), W("VCC", "5V"), W("GND", "GND_1")] +
     [])

# ---------------------------------------------------------------- flip-flops and latches
FF_ORDER = ["CLR", "1Q", "1D", "2D", "2Q", "3Q", "3D", "4D", "4Q", "GND", "CLK", "5Q", "5D", "6D", "6Q", "7Q", "7D", "8D", "8Q", "VCC"]
FF_META = {"CLR": meta_in("CLR*", "Clear, active low: low resets all eight Q outputs to 0. Tie to 5V when not used."),
           "CLK": meta_in("CLK", "Clock. D is copied to Q on the rising edge.")}
for k in range(1, 9):
    FF_META[f"{k}D"] = meta_in(f"{k}D", f"Data input of flip-flop {k}.")
    FF_META[f"{k}Q"] = meta_out(f"{k}Q", f"Output of flip-flop {k}.")

FF_SKETCH = """
// 74LS273 octal D flip-flop, used here as a 4-bit output latch.
// Data bits go to 1D, 2D, 3D, 4D (D2..D5); CLK (pin 11) on D6; outputs 1Q..4Q (pins 2, 5, 6, 9) read on D7..D10.
// CLR (pin 1) is tied to 5V (not cleared). 5D..8D are tied to GND.
// Each rising edge of CLK copies the four data bits to the outputs.

void setup() {
  Serial.begin(9600);
  for (int p = 2; p <= 6; p++) pinMode(p, OUTPUT);
  for (int p = 7; p <= 10; p++) pinMode(p, INPUT);
  digitalWrite(6, LOW);
}

void loop() {
  for (int v = 0; v < 16; v++) {
    digitalWrite(2, v & 1);
    digitalWrite(3, (v >> 1) & 1);
    digitalWrite(4, (v >> 2) & 1);
    digitalWrite(5, (v >> 3) & 1);
    digitalWrite(6, HIGH);   // rising edge latches the data
    delayMicroseconds(10);
    digitalWrite(6, LOW);
    delay(5);
    Serial.print("D = ");
    Serial.print((v >> 3) & 1); Serial.print((v >> 2) & 1); Serial.print((v >> 1) & 1); Serial.print(v & 1);
    Serial.print("   Q = ");
    Serial.print(digitalRead(10)); Serial.print(digitalRead(9)); Serial.print(digitalRead(8)); Serial.println(digitalRead(7));
    delay(300);
  }
  Serial.println();
  delay(1000);
}
"""

ff_wiring = [W("CLR", "5V", True), W("1D", "D2"), W("2D", "D3"), W("3D", "D4"), W("4D", "D5"), W("CLK", "D6"),
             W("1Q", "D7"), W("2Q", "D8"), W("3Q", "D9"), W("4Q", "D10"),
             W("5D", "GND_1", True), W("6D", "GND_1", True), W("7D", "GND_1", True), W("8D", "GND_1", True),
             W("VCC", "5V"), W("GND", "GND_1")]
chip("74ls273", "74LS273 octal D flip-flop", "Eight D flip-flops sharing one clock and one clear. Stores a byte on each clock edge: the usual way to hold outputs steady.",
     FF_ORDER, FF_META, "SN74LS273", "Bipolar TTL octal D-type flip-flop with common clock and clear.",
     STD_SPECS("DIP-20", [["Flip-flops", "8 D-type, common clock and clear"], ["Clock", "rising edge"], ["Max clock", "at least 30 MHz guaranteed (typ 40 MHz)"]]),
     ["Only the rising edge of CLK loads D into Q. Changing D between edges changes nothing on the outputs.",
      "CLR is active low and clears all eight outputs at once. Tie it to 5V when you do not want a clear.",
      "The Q outputs are ordinary LS outputs: drive LEDs through resistors and use a buffer for anything bigger.",
      LS_RULE],
     "sn74ls273.pdf", "Latch four bits", "ls_ff273", FF_SKETCH, ff_wiring)

LATCH_ORDER = ["OC", "1Q", "1D", "2D", "2Q", "3Q", "3D", "4D", "4Q", "GND", "C", "5Q", "5D", "6D", "6Q", "7Q", "7D", "8D", "8Q", "VCC"]
LATCH_META = {"OC": meta_in("OC*", "Output control, active low: low turns on the outputs; high puts them in high impedance. Tie to GND to keep them on."),
              "C": meta_in("C", "Latch enable (called C in the datasheet): while high, Q follows D; when it falls, Q holds the last value.")}
for k in range(1, 9):
    LATCH_META[f"{k}D"] = meta_in(f"{k}D", f"Data input of latch {k}.")
    LATCH_META[f"{k}Q"] = meta_out(f"{k}Q", f"Output of latch {k}.")

LATCH_SKETCH = """
// 74LS373 octal transparent latch, used with two bits.
// Data on 1D (D2) and 2D (D3); latch enable C (pin 11) on D4; outputs 1Q (pin 2) on D5 and 2Q (pin 5) on D6.
// OC (pin 1) is tied to GND so the outputs are on.
// While C is high the outputs follow D. When C falls, the outputs hold the last value even if D changes.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
}

void loop() {
  digitalWrite(4, HIGH);            // transparent
  digitalWrite(2, HIGH);
  digitalWrite(3, LOW);
  delay(5);
  Serial.print("transparent: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(4, LOW);             // latch closes
  delay(5);
  digitalWrite(2, LOW);             // change the data while latched
  digitalWrite(3, HIGH);
  delay(5);
  Serial.print("latched:     1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));
  Serial.println();
  delay(1500);
}
"""

latch_wiring = [W("OC", "GND_1", True), W("1D", "D2"), W("2D", "D3"), W("C", "D4"), W("1Q", "D5"), W("2Q", "D6"),
                W("VCC", "5V"), W("GND", "GND_1")] + [W(f"{k}D", "GND_1", True) for k in range(3, 9)]
chip("74ls373", "74LS373 octal transparent latch", "Eight D latches sharing one enable. While the enable is high the outputs follow the inputs; when it falls they hold the value. Used to freeze a bus for a moment.",
     LATCH_ORDER, LATCH_META, "SN74LS373", "Bipolar TTL octal transparent D-type latch with 3-state outputs.",
     STD_SPECS("DIP-20", [["Latches", "8 transparent D-type, common enable C"], ["Output control", "OC, active low"]]),
     ["Latches are transparent while C is high: the outputs follow the inputs and the timing is not a clock edge. Change D only while C is low if you want a stored value.",
      "The 74LS374 has the same pins but is edge-triggered: it stores on the rising edge of its CLK pin (pin 11), not a level.",
      "OC is active low: with it high the outputs float. Tie it to GND if you do not need to switch them off.",
      LS_RULE],
     "sn74ls373.pdf", "Hold two bits", "ls_latch373", LATCH_SKETCH, latch_wiring,
     outputs_note="3-state outputs: OC high puts them in high impedance.")

FF374_SKETCH = """
// 74LS374 octal D flip-flop, used with two bits.
// Data on 1D (D2) and 2D (D3); CLK (pin 11) on D4; outputs 1Q (pin 2) on D5 and 2Q (pin 5) on D6; OC (pin 1) tied to GND.
// Q takes the D value on each rising edge of CLK. Changing D without an edge changes nothing.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
  digitalWrite(4, LOW);
}

void loop() {
  digitalWrite(2, HIGH); digitalWrite(3, LOW);
  digitalWrite(4, HIGH); delayMicroseconds(10); digitalWrite(4, LOW);   // rising edge
  delay(5);
  Serial.print("after edge, D=10: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(2, LOW); digitalWrite(3, HIGH);                            // change D, no edge
  delay(5);
  Serial.print("D changed, no edge: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(4, HIGH); delayMicroseconds(10); digitalWrite(4, LOW);   // rising edge
  delay(5);
  Serial.print("after edge, D=01: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));
  Serial.println();
  delay(1500);
}
"""

ff374_wiring = [W("OC", "GND_1", True), W("1D", "D2"), W("2D", "D3"), W("CLK", "D4"), W("1Q", "D5"), W("2Q", "D6"),
                W("VCC", "5V"), W("GND", "GND_1")] + [W(f"{k}D", "GND_1", True) for k in range(3, 9)]
chip("74ls374", "74LS374 octal D flip-flop, 3-state", "Eight D flip-flops with 3-state outputs and a shared clock. Same pins as the 74LS373, but edge-triggered.",
     LATCH_ORDER[:10] + ["CLK"] + LATCH_ORDER[11:], {**LATCH_META, "CLK": meta_in("CLK", "Clock. D is copied to Q on the rising edge of CLK.")},
     "SN74LS374", "Bipolar TTL octal D-type flip-flop with 3-state outputs (TI shares one datasheet with the 74LS373).",
     STD_SPECS("DIP-20", [["Flip-flops", "8 D-type, common clock"], ["Clock", "rising edge"], ["Output control", "OC, active low"]]),
     ["It is edge-triggered: the outputs change only on the rising edge of CLK (pin 11). The 74LS373 with the same pins is a level-triggered latch.",
      "OC is active low: with it high the outputs float. Tie it to GND for normal use.",
      "Do not leave CLK floating; tie it to a defined level or drive it from a pin.",
      LS_RULE],
     "sn74ls374.pdf", "Store two bits on a clock edge", "ls_ff374", FF374_SKETCH, ff374_wiring,
     outputs_note="3-state outputs: OC high puts them in high impedance.")
