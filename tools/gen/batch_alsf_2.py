"""Batch alsf_2 (ti-als-f / alsf2): more 74ALS and 74F logic in DIP packages.

Sources, all downloaded and read in this round:
- TI datasheets from https://www.ti.com/lit/ds/symlink/<part>.pdf (PyMuPDF text, plus a rendered PNG of each TOP VIEW
  drawing). Pin numbers come from the drawing: the text pin block of these 20-pin datasheets came out scrambled, so each
  drawing was rendered at 2-2.5x and read by eye. Where a datasheet's own pin block was clean, it was checked against the drawing.
- Recommended operating conditions (VIH, VIL, IOH, IOL, VCC, temperature) and function tables are taken from each
  datasheet's own tables (SN74 column).
- KiCad Package_DIP footprints (DIP-14_W7.62mm, DIP-16_W7.62mm, DIP-20_W7.62mm) for the package geometry.

Skipped in this round: 74F109 and 74ALS518 / 74ALS520 (the drawing or the function table did not settle the overbars or
the output type from the text), 74F299 and 74F646 / 74F543 / 74ALS867 (24-pin or multi-mode parts not read),
74F657 (24-pin parity part, not modelled). ti.com returned 404 stubs for 74F139, 74F151, 74F158, 74F377, 74F533, 74F534, 74F564 and 74F640.
"""
from common import S, pin, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
VIH_MIN = 2.0

ALS_SUPPLY = "4.5 to 5.5 V (SN74ALS, 5 V nominal)"
F_SUPPLY = "4.5 to 5.5 V (SN74F, 5 V nominal)"
IN_RULE = "Unused inputs must not float. Tie each one to GND or 5 V on purpose."
F_IN = IN_RULE
ALS_FAM = ("Family figures from the SN74ALS00A datasheet: input low current IIL is -0.1 mA max (against -0.6 mA for the 74F), "
           "and propagation delay is 3 to 11 ns (tPLH) and 2 to 8 ns (tPHL) at 50 pF.")
F_FAM = ("Family figures from the SN74F00 datasheet: input low current IIL is -0.6 mA (against -0.1 mA for the 74ALS), "
         "and propagation delay is 1.6 to 6 ns (tPLH) and 1 to 5.3 ns (tPHL) at 50 pF. The 74F is the faster family.")
ALS_OUT = ("The 74ALS output is only guaranteed HIGH down to VCC minus 2 V at IOH -0.4 mA (2.5 V at 4.5 V, SN74ALS00A table). "
           "A weakly loaded HIGH can read as LOW, so check the level with a meter before you trust it.")
F_OUT = ("The 74F output is guaranteed HIGH down to 2.5 V at IOH -1 mA (2.7 V at 4.75 V, SN74F00 table) and can sink 20 mA "
         "(IOL, 0.5 V max). Never short an output: the datasheet's IOS is -60 to -150 mA.")
BUF_ALS = ("Bus-driver outputs: the SN74ALS table rates them at IOH -15 mA and IOL 24 mA. Never let two outputs drive one line "
           "at the same time; a 3-state output must be disabled before another drives the same wire.")
BUF_F = ("Bus-driver outputs: the SN74F table rates them at IOH -15 mA and IOL 64 mA for the high-drive side. Never let two "
         "outputs drive one line at the same time; a 3-state output must be disabled before another drives the same wire.")
REG_ALS = ("Register outputs: the SN74ALS table rates them at IOH -2.6 mA and IOL 24 mA. Each output is still a "
           "TTL output, so do not use it to drive LEDs without a series resistor.")
REG_F = ("Register outputs: the SN74F table rates them at IOH -3 mA and IOL 24 mA (SN74F374 family). Each output is still a "
         "TTL output, so do not use it to drive LEDs without a series resistor.")


def I(name, text):
    return ("sig_in", name, text)


def O(name, text):
    return ("sig_out", name, text)


def IO(name, text):
    return ("io", name, text)


def NC(text="No internal connection. Leave it open."):
    return ("nc", "NC", text)


GND_META = ("gnd", "GND", "Ground.")
VCC_META = ("power", "VCC", "Supply. Put a 100 nF capacitor from here to GND, close to the chip.")


def W(p, to, tie=False):
    d = dict(pin=p, to=f"{UNO}:{to}")
    if tie:
        d["tie"] = True
    return d


def wires(d):
    """d: {pin label: Uno pin id | "GND" | "5V"}. GND and 5V are ties (the input is held on purpose)."""
    w = [W("VCC", "5V"), W("GND", "GND_1")]
    for lab, to in d.items():
        if to == "GND":
            w.append(W(lab, "GND_1", True))
        elif to == "5V":
            w.append(W(lab, "5V", True))
        else:
            w.append(W(lab, to))
    return w


def chip(cid, name, summary, order, meta, label, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch,
         wiring, family, outputs_note="", model_extra=""):
    n = len(order)
    assert n in (14, 16, 20), (cid, n)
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
        elif kind == "io":
            p = pin(lab, nm, "io", tx, [f"pin {i}"], min_high_v=VIH_MIN, drives_v="vcc")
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
                     "Pin names and numbering follow the TI datasheet's TOP VIEW drawing (pin 1 at the notch)." + model_extra),
        sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers, function table, recommended operating conditions, family figures" + (", switching characteristics (max clock)" if any(k.startswith(("Max clock", "Count frequency", "Shift clock")) for k, _ in specs) else "")),
                 S(f"KiCad footprint DIP-{n}_W7.62mm", "https://gitlab.com/kicad/libraries/kicad-footprints/-/raw/master/" + fp,
                   "pin pitch, row spacing, package outline")],
        code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    data["outputs_note"] = outputs_note or (ALS_OUT if family == "ALS" else F_OUT)
    data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", order, label, "TI"), data, sketch_name, sketch)


# ----------------------------------------------------------------------------- sketch templates
FF_TEMPLATE = """
// @TITLE@
// Wiring: CLK -> D@CLK@, D input -> D@D@, Q output -> D@Q@, VCC -> 5V, GND -> GND.
// @HOW@
const int CLK_PIN = @CLK@;
const int D_PIN = @D@;
const int Q_PIN = @Q@;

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
    digitalWrite(CLK_PIN, HIGH);      // rising edge stores D
    delay(5);
    Serial.print("D=");
    Serial.print(d);
    Serial.print(" stored, Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
"""

LATCH_TEMPLATE = """
// @TITLE@
// Wiring: LE -> D@LE@, D input -> D@D@, Q output -> D@Q@, VCC -> 5V, GND -> GND.
// @HOW@
const int LE_PIN = @LE@;
const int D_PIN = @D@;
const int Q_PIN = @Q@;

void setup() {
  Serial.begin(9600);
  pinMode(LE_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(LE_PIN, LOW);
}

void loop() {
  // Step 1: LE high, D = 1: the latch is transparent, Q follows D.
  digitalWrite(D_PIN, HIGH);
  digitalWrite(LE_PIN, HIGH);
  delay(5);
  Serial.print("LE high, D=1, Q=");
  Serial.println(digitalRead(Q_PIN));
  // Step 2: LE low: the latch holds. Change D to 0 and check that Q does not move.
  digitalWrite(LE_PIN, LOW);
  delay(5);
  digitalWrite(D_PIN, LOW);
  delay(5);
  Serial.print("LE low, D=0, Q still=");
  Serial.println(digitalRead(Q_PIN));
  Serial.println();
  delay(2000);
}
"""

BUF_TEMPLATE = """
// @TITLE@
// Wiring: input -> D@IN@, output -> D@OUT@, VCC -> 5V, GND -> GND.
// @HOW@
const int IN_PIN = @IN@;
const int OUT_PIN = @OUT@;

void setup() {
  Serial.begin(9600);
  pinMode(IN_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(IN_PIN, v);
    delay(5);
    Serial.print("in=");
    Serial.print(v);
    Serial.print(" out=");
    Serial.println(digitalRead(OUT_PIN));
  }
  Serial.println();
  delay(2000);
}
"""

BUS_TEMPLATE = """
// @TITLE@
// Wiring: DIR -> D@DIR@, A1 -> D@A@, B1 -> D@B@, OE tied LOW (enabled), VCC -> 5V, GND -> GND.
// @HOW@
const int DIR_PIN = @DIR@;
const int A_PIN = @A@;
const int B_PIN = @B@;

void setup() {
  Serial.begin(9600);
  pinMode(DIR_PIN, OUTPUT);
}

void loop() {
  // DIR HIGH: A to B. The Uno drives the A side and reads the B side.
  digitalWrite(DIR_PIN, HIGH);
  pinMode(B_PIN, INPUT);
  pinMode(A_PIN, OUTPUT);
  for (int v = 0; v < 2; v++) {
    digitalWrite(A_PIN, v);
    delay(5);
    Serial.print("A to B: A=");
    Serial.print(v);
    Serial.print(" B=");
    Serial.println(digitalRead(B_PIN));
  }
  // DIR LOW: B to A. The Uno drives the B side and reads the A side.
  digitalWrite(DIR_PIN, LOW);
  pinMode(A_PIN, INPUT);
  pinMode(B_PIN, OUTPUT);
  for (int v = 0; v < 2; v++) {
    digitalWrite(B_PIN, v);
    delay(5);
    Serial.print("B to A: B=");
    Serial.print(v);
    Serial.print(" A=");
    Serial.println(digitalRead(A_PIN));
  }
  Serial.println();
  delay(2000);
}
"""

COUNT_TEMPLATE = """
// @TITLE@
// Wiring: clock -> D@CLK@, QA -> D@QA@, QB -> D@QB@, QC -> D@QC@, QD -> D@QD@, VCC -> 5V, GND -> GND.
// @HOW@
const int CLK_PIN = @CLK@;
const int QA_PIN = @QA@;
const int QB_PIN = @QB@;
const int QC_PIN = @QC@;
const int QD_PIN = @QD@;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(QA_PIN, INPUT);
  pinMode(QB_PIN, INPUT);
  pinMode(QC_PIN, INPUT);
  pinMode(QD_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

int readCount() {
  return digitalRead(QA_PIN) + 2 * digitalRead(QB_PIN) + 4 * digitalRead(QC_PIN) + 8 * digitalRead(QD_PIN);
}

void loop() {
  for (int i = 0; i < 20; i++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    Serial.print("count=");
    Serial.println(readCount());
  }
  Serial.println();
  delay(2000);
}
"""


def ff_sketch(title, clk, d, q, how):
    s = FF_TEMPLATE
    for k, v in {"@TITLE@": title, "@HOW@": how, "@CLK@": str(clk), "@D@": str(d), "@Q@": str(q)}.items():
        s = s.replace(k, v)
    return s


def latch_sketch(title, le, d, q, how):
    s = LATCH_TEMPLATE
    for k, v in {"@TITLE@": title, "@HOW@": how, "@LE@": str(le), "@D@": str(d), "@Q@": str(q)}.items():
        s = s.replace(k, v)
    return s


def buf_sketch(title, a, y, how):
    s = BUF_TEMPLATE
    for k, v in {"@TITLE@": title, "@HOW@": how, "@IN@": str(a), "@OUT@": str(y)}.items():
        s = s.replace(k, v)
    return s


def bus_sketch(title, dr, a, b, how):
    s = BUS_TEMPLATE
    for k, v in {"@TITLE@": title, "@HOW@": how, "@DIR@": str(dr), "@A@": str(a), "@B@": str(b)}.items():
        s = s.replace(k, v)
    return s


def count_sketch(title, clk, qa, qb, qc, qd, how):
    s = COUNT_TEMPLATE
    for k, v in {"@TITLE@": title, "@HOW@": how, "@CLK@": str(clk), "@QA@": str(qa), "@QB@": str(qb),
                 "@QC@": str(qc), "@QD@": str(qd)}.items():
        s = s.replace(k, v)
    return s


# ----------------------------------------------------------------------------- pin orders (TOP VIEW, pin 1 first)
# Each order lists pin 1 to pin N. The drawing that gave each order is named in the comment.
ORDER_174 = ["CLR", "1Q", "1D", "2D", "2Q", "3D", "3Q", "GND", "CLK", "4Q", "4D", "5Q", "5D", "6D", "6Q", "VCC"]
ORDER_175 = ["CLR", "1Q", "1QN", "1D", "2D", "2QN", "2Q", "GND", "CLK", "3Q", "3QN", "3D", "4D", "4QN", "4Q", "VCC"]
ORDER_191 = ["B", "QB", "QA", "CTEN", "DU", "QC", "QD", "GND", "D", "C", "LOAD", "MAXMIN", "RCO", "CLK", "A", "VCC"]
ORDER_193 = ["B", "QB", "QA", "DOWN", "UP", "QC", "QD", "GND", "D", "C", "LOAD", "CO", "BO", "CLR", "A", "VCC"]
ORDER_30 = ["A", "B", "C", "D", "E", "F", "GND", "Y", "NC1", "NC2", "G", "H", "NC3", "VCC"]
ORDER_257 = ["AB", "1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3B", "3A", "4Y", "4B", "4A", "OE", "VCC"]
ORDER_240 = ["1OE", "1A1", "2Y4", "1A2", "2Y3", "1A3", "2Y2", "1A4", "2Y1", "GND",
             "2A1", "1Y4", "2A2", "1Y3", "2A3", "1Y2", "2A4", "1Y1", "2OE", "VCC"]
ORDER_245 = ["DIR", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND",
             "B8", "B7", "B6", "B5", "B4", "B3", "B2", "B1", "OE", "VCC"]
ORDER_273 = ["CLR", "1Q", "1D", "2D", "2Q", "3Q", "3D", "4D", "4Q", "GND",
             "CLK", "5Q", "5D", "6D", "6Q", "7Q", "7D", "8D", "8Q", "VCC"]
ORDER_373 = ["OE", "1Q", "1D", "2D", "2Q", "3Q", "3D", "4D", "4Q", "GND",
             "LE", "5Q", "5D", "6D", "6Q", "7Q", "7D", "8D", "8Q", "VCC"]
ORDER_374 = ["OE", "1Q", "1D", "2D", "2Q", "3Q", "3D", "4D", "4Q", "GND",
             "CLK", "5Q", "5D", "6D", "6Q", "7Q", "7D", "8D", "8Q", "VCC"]
ORDER_573 = ["OE", "1D", "2D", "3D", "4D", "5D", "6D", "7D", "8D", "GND",
             "LE", "8Q", "7Q", "6Q", "5Q", "4Q", "3Q", "2Q", "1Q", "VCC"]
ORDER_574 = ["OE", "1D", "2D", "3D", "4D", "5D", "6D", "7D", "8D", "GND",
             "CLK", "8Q", "7Q", "6Q", "5Q", "4Q", "3Q", "2Q", "1Q", "VCC"]
ORDER_688 = ["G", "P0", "Q0", "P1", "Q1", "P2", "Q2", "P3", "Q3", "GND",
             "P4", "Q4", "P5", "Q5", "P6", "Q6", "P7", "Q7", "PEQ", "VCC"]
ORDER_1034 = ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"]
ORDER_161 = ["CLR", "CLK", "A", "B", "C", "D", "ENP", "GND", "LOAD", "ENT", "QD", "QC", "QB", "QA", "RCO", "VCC"]
ORDER_283 = ["S2", "B2", "A2", "S1", "A1", "B1", "C0", "GND", "C4", "S4", "B4", "A4", "S3", "A3", "B3", "VCC"]
ORDER_541 = ["OE1", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND",
             "Y8", "Y7", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "OE2", "VCC"]
ORDER_253 = ["1G", "B", "1C3", "1C2", "1C1", "1C0", "1Y", "GND", "2Y", "2C0", "2C1", "2C2", "2C3", "A", "2G", "VCC"]
ORDER_112 = ["1CLK", "1K", "1J", "1PRE", "1Q", "1QN", "2QN", "GND", "2Q", "2PRE", "2J", "2K", "2CLK", "2CLR", "1CLR", "VCC"]


# ============================================================================ 74ALS (advanced low-power Schottky)

# ---- 74ALS174: six D flip-flops with clear (single-rail outputs)
META_174 = {"CLR": I("CLR", "Clear, active LOW. A LOW here forces all six Q outputs LOW, whatever CLK does."),
            "CLK": I("CLK", "Clock. Each D is stored on the rising edge."),
            "1D": I("1D", "Data input, flip-flop 1."), "2D": I("2D", "Data input, flip-flop 2."),
            "3D": I("3D", "Data input, flip-flop 3."), "4D": I("4D", "Data input, flip-flop 4."),
            "5D": I("5D", "Data input, flip-flop 5."), "6D": I("6D", "Data input, flip-flop 6."),
            "1Q": O("1Q", "Output 1 (Q). Follows D on the rising clock edge."),
            "2Q": O("2Q", "Output 2 (Q)."), "3Q": O("3Q", "Output 3 (Q)."), "4Q": O("4Q", "Output 4 (Q)."),
            "5Q": O("5Q", "Output 5 (Q)."), "6Q": O("6Q", "Output 6 (Q)."),
            }
chip("74als174", "74ALS174 hex D flip-flop with clear",
     "Six D flip-flops that share one clock and one active-LOW clear, in the 74ALS family. Each Q follows its D on the rising clock edge.",
     ORDER_174, META_174, "SN74ALS174",
     "Six bipolar D-type flip-flops with a common clock and a common direct clear. Single-rail outputs (Q only, no Q-bar).",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "6 x D, positive edge, common clock"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Pin 1 is CLR and pin 9 is CLK. CLR is active LOW and clears without a clock edge, so a glitch on CLR clears the whole register.",
      "This chip has only Q outputs (no Q-bar). The '175 is the version with complement outputs.",
      "Unused D inputs must be tied, not left open."],
     "sn74als174.pdf", "Store one bit on the rising clock edge and print it", "alsf_reg174",
     ff_sketch("74ALS174 hex D flip-flop: flip-flop 1 used", 2, 3, 4,
               "Only flip-flop 1 is used. CLR (pin 1) is tied HIGH (inactive)."),
     wires({"CLR": "5V", "CLK": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND"}),
     "ALS", outputs_note=REG_ALS, model_extra="")

# ---- 74ALS175: four D flip-flops with clear and complementary outputs
META_175 = {"CLR": I("CLR", "Clear, active LOW. A LOW here forces all Q outputs LOW and all QN outputs HIGH."),
            "CLK": I("CLK", "Clock. Each D is stored on the rising edge."),
            "1D": I("1D", "Data input, flip-flop 1."), "2D": I("2D", "Data input, flip-flop 2."),
            "3D": I("3D", "Data input, flip-flop 3."), "4D": I("4D", "Data input, flip-flop 4."),
            "1Q": O("1Q", "Output 1 (Q)."), "1QN": O("1QN", "Output 1 complement (Q-bar): the opposite of 1Q."),
            "2Q": O("2Q", "Output 2 (Q)."), "2QN": O("2QN", "Output 2 complement (Q-bar)."),
            "3Q": O("3Q", "Output 3 (Q)."), "3QN": O("3QN", "Output 3 complement (Q-bar)."),
            "4Q": O("4Q", "Output 4 (Q)."), "4QN": O("4QN", "Output 4 complement (Q-bar)."),
            }
chip("74als175", "74ALS175 quad D flip-flop with clear",
     "Four D flip-flops with a shared clock and clear, in the 74ALS family. Each flip-flop has both Q and Q-bar outputs.",
     ORDER_175, META_175, "SN74ALS175",
     "Four bipolar D-type flip-flops with a common clock and a common direct clear, with complementary outputs.",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "4 x D, positive edge, common clock"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Pin 1 is CLR and pin 9 is CLK. CLR is active LOW and works without a clock edge.",
      "The QN pins (pins 3, 6, 11, 14) are the complement of the Q pins next to them. Do not confuse them with Q.",
      "Unused D inputs must be tied, not left open."],
     "sn74als175.pdf", "Store one bit and read Q and Q-bar", "alsf_reg175",
     ff_sketch("74ALS175 quad D flip-flop: flip-flop 1 used", 2, 3, 4,
               "Flip-flop 1: CLK = pin 9 (D2), D = pin 4 (D3), Q = pin 2 (D4). Pin 3 is Q-bar and is not wired. CLR is tied HIGH."),
     wires({"CLR": "5V", "CLK": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS191A: synchronous 4-bit up/down counter
META_191 = {"B": I("B", "Data input B for parallel load (used when LOAD is LOW)."),
            "A": I("A", "Data input A for parallel load."), "C": I("C", "Data input C for parallel load."),
            "D": I("D", "Data input D for parallel load."),
            "QA": O("QA", "Counter output bit 0 (least significant)."), "QB": O("QB", "Counter output bit 1."),
            "QC": O("QC", "Counter output bit 2."), "QD": O("QD", "Counter output bit 3 (most significant)."),
            "CTEN": I("CTEN", "Count enable, active LOW. HIGH stops counting; the outputs hold."),
            "DU": I("D/U", "Down/up select. LOW counts up; HIGH counts down."),
            "CLK": I("CLK", "Clock. The outputs change on the rising edge while CTEN is LOW."),
            "LOAD": I("LOAD", "Parallel load, active LOW. Loads A to D into the counter."),
            "MAXMIN": O("MAX/MIN", "Maximum/minimum count output: goes active at the top (up) or bottom (down) of the count."),
            "RCO": O("RCO", "Ripple clock output, for cascading counters."),
            }
chip("74als191a", "74ALS191A 4-bit up/down binary counter",
     "A synchronous 4-bit binary counter that counts up or down, with parallel load, in the 74ALS family. A counter that changes all its outputs on the same clock edge.",
     ORDER_191, META_191, "SN74ALS191A",
     "Synchronous 4-bit reversible binary counter with count enable, direction control and parallel load. Outputs change together on the clock edge.",
     [["Supply", ALS_SUPPLY], ["Function", "4-bit binary up/down counter, synchronous"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Max clock", "at least 30 MHz guaranteed (no typical value given)"],["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["The counter counts on the rising clock edge only while CTEN is LOW. CTEN HIGH stops the count.",
      "D/U LOW counts up and D/U HIGH counts down, per the datasheet's description.",
      "LOAD LOW loads the A to D inputs into the counter instead of counting. Keep LOAD HIGH while counting.",
      IN_RULE + " " + ALS_FAM],
     "sn74als191a.pdf", "Count up and print the 4-bit value", "alsf_cnt191a",
     count_sketch("74ALS191A up counter", 3, 4, 5, 6, 7,
                  "Clock = pin 14 (D3). D/U (pin 5) is tied LOW (count up). CTEN (pin 4) is tied LOW. LOAD (pin 11) is tied HIGH. A to D are tied LOW."),
     wires({"CTEN": "GND", "DU": "GND", "LOAD": "5V", "A": "GND", "B": "GND", "C": "GND", "D": "GND", "CLK": "D3",
            "QA": "D4", "QB": "D5", "QC": "D6", "QD": "D7"}),
     "ALS", outputs_note=ALS_OUT)

# ---- 74ALS193A: synchronous 4-bit up/down counter with separate clocks
META_193 = {"B": I("B", "Data input B for parallel load."), "A": I("A", "Data input A for parallel load."),
            "C": I("C", "Data input C for parallel load."), "D": I("D", "Data input D for parallel load."),
            "QA": O("QA", "Counter output bit 0 (least significant)."), "QB": O("QB", "Counter output bit 1."),
            "QC": O("QC", "Counter output bit 2."), "QD": O("QD", "Counter output bit 3 (most significant)."),
            "DOWN": I("DOWN", "Count-down clock. The count goes down on its rising edge while UP is HIGH."),
            "UP": I("UP", "Count-up clock. The count goes up on its rising edge while DOWN is HIGH."),
            "LOAD": I("LOAD", "Parallel load, active LOW."),
            "CLR": I("CLR", "Clear, active HIGH. A HIGH here forces all outputs LOW, independent of count and LOAD."),
            "CO": O("CO", "Carry output, for cascading (count-up terminal count)."),
            "BO": O("BO", "Borrow output, for cascading (count-down terminal count)."),
            }
chip("74als193a", "74ALS193A 4-bit up/down counter (separate clocks)",
     "A 4-bit binary up/down counter with separate UP and DOWN clock inputs, in the 74ALS family. Clear is active HIGH here, unlike the 74F161A.",
     ORDER_193, META_193, "SN74ALS193A",
     "Synchronous 4-bit reversible binary counter with separate count-up and count-down clocks, parallel load, and a clear that is active HIGH.",
     [["Supply", ALS_SUPPLY], ["Function", "4-bit binary up/down counter, separate clocks"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Max clock", "at least 30 MHz guaranteed (no typical value given)"],["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["CLR (pin 14) is active HIGH: a HIGH here clears all outputs. Tying it to 5 V clears the counter; the 74F161A uses an active-LOW clear.",
      "Pulse UP while DOWN is HIGH to count up. The datasheet says the direction is set by which clock is pulsed while the other is HIGH.",
      "CO and BO are the carry and borrow outputs. Do not use them as counter data outputs.",
      IN_RULE + " " + ALS_FAM],
     "sn74als193a.pdf", "Count up and print the 4-bit value", "alsf_cnt193a",
     count_sketch("74ALS193A up counter", 2, 4, 5, 6, 7,
                  "UP (pin 5) = D2. DOWN (pin 4) is tied HIGH (not counting down). CLR (pin 14) is tied LOW. LOAD is tied HIGH."),
     wires({"CLR": "GND", "LOAD": "5V", "DOWN": "5V", "A": "GND", "B": "GND", "C": "GND", "D": "GND", "UP": "D2",
            "QA": "D4", "QB": "D5", "QC": "D6", "QD": "D7"}),
     "ALS", outputs_note=ALS_OUT)

# ---- 74ALS30A: 8-input NAND
META_30 = {"A": I("A", "NAND input A."), "B": I("B", "NAND input B."), "C": I("C", "NAND input C."),
           "D": I("D", "NAND input D."), "E": I("E", "NAND input E."), "F": I("F", "NAND input F."),
           "G": I("G", "NAND input G."), "H": I("H", "NAND input H."),
           "Y": O("Y", "Output. LOW only when all eight inputs are HIGH."),
           "NC1": NC("Pin 9: no internal connection. Leave it open."),
           "NC2": NC("Pin 10: no internal connection. Leave it open."),
           "NC3": NC("Pin 13: no internal connection. Leave it open."),
           }
chip("74als30a", "74ALS30A 8-input NAND gate",
     "One 8-input NAND gate in the 74ALS family. The output is LOW only when all eight inputs are HIGH.",
     ORDER_30, META_30, "SN74ALS30A",
     "One bipolar 8-input positive NAND gate. Pins 9, 10 and 13 are not connected.",
     [["Supply", ALS_SUPPLY], ["Gates", "1 x 8-input NAND"], ["Input high (VIH min)", "2 V"], ["Input low (VIL max)", "0.8 V"],
      ["Output high (IOH max)", "-0.4 mA"], ["Output low (IOL max)", "8 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-14"]],
     ["Every unused input must be tied HIGH (5 V). An unused input tied LOW forces the output HIGH and the gate stops working.",
      "Pins 9, 10 and 13 are not connected inside the chip. Leave them open.",
      "The NAND output is LOW only when all inputs are HIGH; any single LOW input makes it HIGH."],
     "sn74als30a.pdf", "Print the NAND output for A and B", "alsf_nand30a",
     """
// 74ALS30A 8-input NAND: A = pin 1 (D2), B = pin 2 (D3), Y = pin 8 (D4).
// Pins C to H (3, 4, 5, 6, 11, 12) are tied HIGH on the board, so Y = NOT (A AND B).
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
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    delay(5);
    Serial.print("A=");
    Serial.print(a);
    Serial.print(" B=");
    Serial.print(b);
    Serial.print(" -> Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     wires({"A": "D2", "B": "D3", "C": "5V", "D": "5V", "E": "5V", "F": "5V", "G": "5V", "H": "5V", "Y": "D4"}),
     "ALS", outputs_note=ALS_OUT,
     model_extra=(" The DB (shrink) drawing was used for the pin numbers: the datasheet states that its pin numbers hold for the D, DB, J and N packages."))

# ---- 74ALS257A: quad 2-to-1 data selector/multiplexer, 3-state outputs
META_257 = {"AB": I("A/B", "Select. LOW passes the A inputs, HIGH passes the B inputs."),
            "1A": I("1A", "Data input 1A, selected when A/B is LOW."), "1B": I("1B", "Data input 1B, selected when A/B is HIGH."),
            "2A": I("2A", "Data input 2A."), "2B": I("2B", "Data input 2B."),
            "3A": I("3A", "Data input 3A."), "3B": I("3B", "Data input 3B."),
            "4A": I("4A", "Data input 4A."), "4B": I("4B", "Data input 4B."),
            "OE": I("OE", "Output enable, active LOW. HIGH puts all four outputs in the high-impedance state."),
            "1Y": O("1Y", "Output 1 (the selected input, same polarity)."), "2Y": O("2Y", "Output 2."),
            "3Y": O("3Y", "Output 3."), "4Y": O("4Y", "Output 4."),
            }
chip("74als257a", "74ALS257A quad 2-to-1 multiplexer",
     "Four 2-to-1 data selectors in the 74ALS family. One select pin chooses the A or B input for all four outputs; OE disables them.",
     ORDER_257, META_257, "SN74ALS257A",
     "Quadruple two-line-to-one-line data selector/multiplexer with 3-state outputs, in bipolar advanced low-power Schottky logic.",
     [["Supply", ALS_SUPPLY], ["Function", "4 x 2-to-1 multiplexer, 3-state, non-inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["A/B LOW selects the A inputs (1A, 2A, 3A, 4A); A/B HIGH selects the B inputs. The output follows the selected input without inverting it.",
      "OE is active LOW. With OE HIGH, all outputs are high-impedance, so a floating output can read as anything.",
      "The output is non-inverting: the selected input's polarity comes out unchanged."],
     "sn74als257a.pdf", "Select A or B and print the output", "alsf_mux257a",
     """
// 74ALS257A quad 2-to-1 mux, channel 1 used. Select A/B = pin 1 (D2), 1A = pin 2 (D3), 1B = pin 3 (D4), 1Y = pin 4 (D5).
// OE (pin 15) is tied LOW (enabled). Unused data inputs are tied LOW.
const int SEL_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  // Set 1A = 1 and 1B = 0. Selecting A should give 1; selecting B should give 0.
  digitalWrite(A_PIN, HIGH);
  digitalWrite(B_PIN, LOW);
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(SEL_PIN, sel);
    delay(5);
    Serial.print("A/B=");
    Serial.print(sel);
    Serial.print(" -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     wires({"AB": "D2", "1A": "D3", "1B": "D4", "1Y": "D5", "OE": "GND",
            "2A": "GND", "2B": "GND", "3A": "GND", "3B": "GND", "4A": "GND", "4B": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS240A: octal inverting buffer/line driver, 3-state
META_240 = {"1OE": I("1OE", "Output enable 1, active LOW. HIGH puts outputs 1Y1 to 1Y4 in the high-impedance state."),
            "2OE": I("2OE", "Output enable 2, active LOW. HIGH puts outputs 2Y1 to 2Y4 in the high-impedance state."),
            "1A1": I("1A1", "Input 1A1 (inverted to 1Y1)."), "1A2": I("1A2", "Input 1A2 (inverted to 1Y2)."),
            "1A3": I("1A3", "Input 1A3 (inverted to 1Y3)."), "1A4": I("1A4", "Input 1A4 (inverted to 1Y4)."),
            "2A1": I("2A1", "Input 2A1 (inverted to 2Y1)."), "2A2": I("2A2", "Input 2A2 (inverted to 2Y2)."),
            "2A3": I("2A3", "Input 2A3 (inverted to 2Y3)."), "2A4": I("2A4", "Input 2A4 (inverted to 2Y4)."),
            "1Y1": O("1Y1", "Output 1Y1: the inverse of 1A1 when enabled."), "1Y2": O("1Y2", "Output 1Y2: the inverse of 1A2."),
            "1Y3": O("1Y3", "Output 1Y3: the inverse of 1A3."), "1Y4": O("1Y4", "Output 1Y4: the inverse of 1A4."),
            "2Y1": O("2Y1", "Output 2Y1: the inverse of 2A1."), "2Y2": O("2Y2", "Output 2Y2: the inverse of 2A2."),
            "2Y3": O("2Y3", "Output 2Y3: the inverse of 2A3."), "2Y4": O("2Y4", "Output 2Y4: the inverse of 2A4."),
            }
chip("74als240a", "74ALS240A octal inverting buffer",
     "Eight inverting buffers in the 74ALS family, in two groups of four with their own active-LOW enables. Outputs can be turned off to share a bus.",
     ORDER_240, META_240, "SN74ALS240A",
     "Octal buffers and line drivers with 3-state outputs. Inverting: the output is the opposite of the input.",
     [["Supply", ALS_SUPPLY], ["Buffers", "8 x inverting, two enables"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Inverting: when the enable is LOW, a HIGH input gives a LOW output and a LOW input gives a HIGH output.",
      "Both enables are active LOW. With the enable HIGH the outputs are high-impedance, not LOW.",
      "Pin 2 and pin 18 are the first buffer's input and output. The pin numbers are not in row order: 1A1 is pin 2, 1Y1 is pin 18.",
      IN_RULE],
     "sn74als240a.pdf", "Invert a signal through one buffer", "alsf_buf240a",
     buf_sketch("74ALS240A inverter: buffer 1Y1 used", 2, 3,
                "Buffer 1Y1: input 1A1 = pin 2 (D2), output 1Y1 = pin 18 (D3). Enable 1OE is tied LOW; 2OE is tied HIGH (disabled)."),
     wires({"1OE": "GND", "2OE": "5V", "1A1": "D2", "1Y1": "D3",
            "1A2": "GND", "1A3": "GND", "1A4": "GND", "2A1": "GND", "2A2": "GND", "2A3": "GND", "2A4": "GND"}),
     "ALS", outputs_note=BUF_ALS)

# ---- 74ALS245A: octal bus transceiver, 3-state, non-inverting
META_245 = {"DIR": I("DIR", "Direction. HIGH sends A to B; LOW sends B to A."),
            "OE": I("OE", "Output enable, active LOW. HIGH isolates the A and B buses."),
            "A1": IO("A1", "Bus A, bit 1. Input or output depending on DIR."),
            "A2": IO("A2", "Bus A, bit 2."), "A3": IO("A3", "Bus A, bit 3."), "A4": IO("A4", "Bus A, bit 4."),
            "A5": IO("A5", "Bus A, bit 5."), "A6": IO("A6", "Bus A, bit 6."), "A7": IO("A7", "Bus A, bit 7."),
            "A8": IO("A8", "Bus A, bit 8."),
            "B1": IO("B1", "Bus B, bit 1. Input or output depending on DIR."),
            "B2": IO("B2", "Bus B, bit 2."), "B3": IO("B3", "Bus B, bit 3."), "B4": IO("B4", "Bus B, bit 4."),
            "B5": IO("B5", "Bus B, bit 5."), "B6": IO("B6", "Bus B, bit 6."), "B7": IO("B7", "Bus B, bit 7."),
            "B8": IO("B8", "Bus B, bit 8."),
            }
chip("74als245a", "74ALS245A octal bus transceiver",
     "Eight bidirectional buffers in the 74ALS family. One DIR pin sends a byte from side A to side B or from B to A.",
     ORDER_245, META_245, "SN74ALS245A",
     "Octal bus transceivers with 3-state outputs. Non-inverting: the output has the same polarity as the input it comes from.",
     [["Supply", ALS_SUPPLY], ["Channels", "8, bidirectional, non-inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["DIR HIGH: data goes from A to B. DIR LOW: data goes from B to A. Changing DIR while a bus is driven makes two outputs fight.",
      "OE HIGH isolates both buses. OE LOW enables the transfer.",
      "Bus pins that are not wired on the board stay unconnected. If another device drives those lines, DIR and OE must keep two outputs from fighting.",
      IN_RULE],
     "sn74als245a.pdf", "Pass a bit from A to B, then B to A", "alsf_bus245a",
     bus_sketch("74ALS245A transceiver: bit 1 only", 2, 3, 4,
                "DIR = pin 1 (D2), A1 = pin 2 (D3), B1 = pin 18 (D4), OE = pin 19 tied LOW (enabled). The Uno switches its pin direction with DIR."),
     wires({"DIR": "D2", "OE": "GND", "A1": "D3", "B1": "D4"}),
     "ALS", outputs_note=BUF_ALS)

# ---- 74ALS273: octal D flip-flop with clear
META_273 = {"CLR": I("CLR", "Clear, active LOW. Forces all eight Q outputs LOW."),
            "CLK": I("CLK", "Clock. Each D is stored on the rising edge."),
            "1D": I("1D", "Data input 1."), "2D": I("2D", "Data input 2."), "3D": I("3D", "Data input 3."),
            "4D": I("4D", "Data input 4."), "5D": I("5D", "Data input 5."), "6D": I("6D", "Data input 6."),
            "7D": I("7D", "Data input 7."), "8D": I("8D", "Data input 8."),
            "1Q": O("1Q", "Output 1."), "2Q": O("2Q", "Output 2."), "3Q": O("3Q", "Output 3."), "4Q": O("4Q", "Output 4."),
            "5Q": O("5Q", "Output 5."), "6Q": O("6Q", "Output 6."), "7Q": O("7Q", "Output 7."), "8Q": O("8Q", "Output 8."),
            }
chip("74als273", "74ALS273 octal D flip-flop with clear",
     "Eight D flip-flops with one shared clock and one active-LOW clear, in the 74ALS family. Each Q follows its D on the rising edge.",
     ORDER_273, META_273, "SN74ALS273",
     "Eight bipolar D-type flip-flops with a common clock and a common direct clear. Non-inverting outputs.",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "8 x D, positive edge, common clock"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Pin 1 is CLR (active LOW) and pin 11 is CLK. Pin 11 is not pin 9 as on the 8-bit '374.",
      "This part has no 3-state outputs: all eight Q pins are always driven.",
      "Unused D inputs must be tied, not left open."],
     "sn74als273.pdf", "Store one bit on the rising clock edge and print it", "alsf_reg273",
     ff_sketch("74ALS273 octal D flip-flop: flip-flop 1 used", 2, 3, 4,
               "Flip-flop 1: CLK = pin 11 (D2), D = pin 3 (D3), Q = pin 2 (D4). CLR is tied HIGH (inactive)."),
     wires({"CLR": "5V", "CLK": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS373A: octal transparent latch, 3-state
META_373 = {"OE": I("OE", "Output enable, active LOW. HIGH puts the outputs in the high-impedance state."),
            "LE": I("LE", "Latch enable. HIGH: the outputs follow D. LOW: the outputs hold the last value."),
            "1D": I("1D", "Data input 1."), "2D": I("2D", "Data input 2."), "3D": I("3D", "Data input 3."),
            "4D": I("4D", "Data input 4."), "5D": I("5D", "Data input 5."), "6D": I("6D", "Data input 6."),
            "7D": I("7D", "Data input 7."), "8D": I("8D", "Data input 8."),
            "1Q": O("1Q", "Output 1 (3-state)."), "2Q": O("2Q", "Output 2 (3-state)."), "3Q": O("3Q", "Output 3 (3-state)."),
            "4Q": O("4Q", "Output 4 (3-state)."), "5Q": O("5Q", "Output 5 (3-state)."), "6Q": O("6Q", "Output 6 (3-state)."),
            "7Q": O("7Q", "Output 7 (3-state)."), "8Q": O("8Q", "Output 8 (3-state)."),
            }
chip("74als373a", "74ALS373A octal transparent latch",
     "Eight transparent D latches with 3-state outputs in the 74ALS family. While LE is HIGH the outputs follow D; when LE goes LOW they hold.",
     ORDER_373, META_373, "SN74ALS373A",
     "Octal transparent D-type latches with 3-state outputs, bipolar advanced low-power Schottky logic.",
     [["Supply", ALS_SUPPLY], ["Latches", "8 x transparent D, LE enable"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["This is a latch, not a flip-flop: the outputs follow D for as long as LE stays HIGH. Change D while LE is LOW and the output stays the same.",
      "OE is active LOW. With OE HIGH the outputs are high-impedance.",
      "Pin 11 is LE and pin 1 is OE. The '373 layout is not the '573 layout: on the '373, 1Q is pin 2 and 1D is pin 3."],
     "sn74als373a.pdf", "Show the latch holding a value", "alsf_latch373a",
     latch_sketch("74ALS373A latch: latch 1 used", 2, 3, 4,
                  "Latch 1: LE = pin 11 (D2), D = pin 3 (D3), Q = pin 2 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "LE": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS374A: octal D flip-flop, 3-state
META_374 = {"OE": I("OE", "Output enable, active LOW. HIGH puts the outputs in the high-impedance state."),
            "CLK": I("CLK", "Clock. Each D is stored on the rising edge."),
            "1D": I("1D", "Data input 1."), "2D": I("2D", "Data input 2."), "3D": I("3D", "Data input 3."),
            "4D": I("4D", "Data input 4."), "5D": I("5D", "Data input 5."), "6D": I("6D", "Data input 6."),
            "7D": I("7D", "Data input 7."), "8D": I("8D", "Data input 8."),
            "1Q": O("1Q", "Output 1 (3-state)."), "2Q": O("2Q", "Output 2 (3-state)."), "3Q": O("3Q", "Output 3 (3-state)."),
            "4Q": O("4Q", "Output 4 (3-state)."), "5Q": O("5Q", "Output 5 (3-state)."), "6Q": O("6Q", "Output 6 (3-state)."),
            "7Q": O("7Q", "Output 7 (3-state)."), "8Q": O("8Q", "Output 8 (3-state)."),
            }
chip("74als374a", "74ALS374A octal D flip-flop, 3-state",
     "Eight D flip-flops with a shared clock and 3-state outputs in the 74ALS family. Each Q follows its D on the rising clock edge.",
     ORDER_374, META_374, "SN74ALS374A",
     "Octal edge-triggered D-type flip-flops with 3-state outputs, bipolar advanced low-power Schottky logic.",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "8 x D, positive edge, 3-state outputs"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Pin 11 is CLK and pin 1 is OE. OE HIGH makes the outputs high-impedance; the flip-flops still store data while OE is HIGH.",
      "The '374 has no clear. The '273 has a clear but no output enable.",
      "Unused D inputs must be tied, not left open."],
     "sn74als374a.pdf", "Store one bit on the rising edge and print it", "alsf_reg374a",
     ff_sketch("74ALS374A octal D flip-flop: flip-flop 1 used", 2, 3, 4,
               "Flip-flop 1: CLK = pin 11 (D2), D = pin 3 (D3), Q = pin 2 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "CLK": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS573C: octal transparent latch, 3-state
META_573 = {"OE": I("OE", "Output enable, active LOW. HIGH puts the outputs in the high-impedance state."),
            "LE": I("LE", "Latch enable. HIGH: the outputs follow D. LOW: the outputs hold."),
            "1D": I("1D", "Data input 1."), "2D": I("2D", "Data input 2."), "3D": I("3D", "Data input 3."),
            "4D": I("4D", "Data input 4."), "5D": I("5D", "Data input 5."), "6D": I("6D", "Data input 6."),
            "7D": I("7D", "Data input 7."), "8D": I("8D", "Data input 8."),
            "1Q": O("1Q", "Output 1 (3-state)."), "2Q": O("2Q", "Output 2 (3-state)."), "3Q": O("3Q", "Output 3 (3-state)."),
            "4Q": O("4Q", "Output 4 (3-state)."), "5Q": O("5Q", "Output 5 (3-state)."), "6Q": O("6Q", "Output 6 (3-state)."),
            "7Q": O("7Q", "Output 7 (3-state)."), "8Q": O("8Q", "Output 8 (3-state)."),
            }
chip("74als573c", "74ALS573C octal transparent latch",
     "Eight transparent D latches with 3-state outputs in the 74ALS family. The data inputs are on the left side and the Q outputs on the right.",
     ORDER_573, META_573, "SN74ALS573C",
     "Octal transparent D-type latches with 3-state outputs. Pin layout differs from the 373: here the D inputs are on one side and the Q outputs on the other.",
     [["Supply", ALS_SUPPLY], ["Latches", "8 x transparent D, LE enable"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["The '573 and '373 have the same function but different pinouts: on the '573 the D inputs are pins 2 to 9 and the Q outputs are pins 12 to 19 (1Q is pin 19). Check the part number before you wire.",
      "LE is pin 11. While LE is HIGH the outputs follow D; when LE goes LOW they hold.",
      "OE is active LOW and disables the outputs when HIGH."],
     "sn74als573c.pdf", "Show the latch holding a value", "alsf_latch573c",
     latch_sketch("74ALS573C latch: latch 1 used", 2, 3, 4,
                  "Latch 1: LE = pin 11 (D2), D = pin 2 (D3), Q = pin 19 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "LE": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS574B: octal D flip-flop, 3-state (inputs on the left side)
META_574 = {"OE": I("OE", "Output enable, active LOW. HIGH puts the outputs in the high-impedance state."),
            "CLK": I("CLK", "Clock. Each D is stored on the rising edge."),
            "1D": I("1D", "Data input 1."), "2D": I("2D", "Data input 2."), "3D": I("3D", "Data input 3."),
            "4D": I("4D", "Data input 4."), "5D": I("5D", "Data input 5."), "6D": I("6D", "Data input 6."),
            "7D": I("7D", "Data input 7."), "8D": I("8D", "Data input 8."),
            "1Q": O("1Q", "Output 1 (3-state)."), "2Q": O("2Q", "Output 2 (3-state)."), "3Q": O("3Q", "Output 3 (3-state)."),
            "4Q": O("4Q", "Output 4 (3-state)."), "5Q": O("5Q", "Output 5 (3-state)."), "6Q": O("6Q", "Output 6 (3-state)."),
            "7Q": O("7Q", "Output 7 (3-state)."), "8Q": O("8Q", "Output 8 (3-state)."),
            }
chip("74als574b", "74ALS574B octal D flip-flop, 3-state",
     "Eight D flip-flops with a shared clock and 3-state outputs in the 74ALS family. The D inputs are on the left side of the package.",
     ORDER_574, META_574, "SN74ALS574B",
     "Octal edge-triggered D-type flip-flops with 3-state outputs. Pin layout: the D inputs are pins 2 to 9 and the Q outputs are pins 12 to 19.",
     [["Supply", ALS_SUPPLY], ["Flip-flops", "8 x D, positive edge, 3-state outputs"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["This is the same function as the '374A but with a different pinout: here the D inputs are pins 2 to 9 and the Q outputs are pins 12 to 19 (1Q is pin 19). Do not mix the two layouts.",
      "OE is active LOW. It disables the outputs only; the flip-flops still store data.",
      "Unused D inputs must be tied, not left open."],
     "sn74als574b.pdf", "Store one bit on the rising edge and print it", "alsf_reg574b",
     ff_sketch("74ALS574B octal D flip-flop: flip-flop 1 used", 2, 3, 4,
               "Flip-flop 1: CLK = pin 11 (D2), D = pin 2 (D3), Q = pin 19 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "CLK": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS640B: octal bus transceiver, inverting
META_640 = {"DIR": I("DIR", "Direction. HIGH sends A to B; LOW sends B to A."),
            "OE": I("OE", "Output enable, active LOW. HIGH isolates the A and B buses."),
            "A1": IO("A1", "Bus A, bit 1 (inverting side)."), "A2": IO("A2", "Bus A, bit 2."),
            "A3": IO("A3", "Bus A, bit 3."), "A4": IO("A4", "Bus A, bit 4."), "A5": IO("A5", "Bus A, bit 5."),
            "A6": IO("A6", "Bus A, bit 6."), "A7": IO("A7", "Bus A, bit 7."), "A8": IO("A8", "Bus A, bit 8."),
            "B1": IO("B1", "Bus B, bit 1 (inverted copy)."), "B2": IO("B2", "Bus B, bit 2."),
            "B3": IO("B3", "Bus B, bit 3."), "B4": IO("B4", "Bus B, bit 4."), "B5": IO("B5", "Bus B, bit 5."),
            "B6": IO("B6", "Bus B, bit 6."), "B7": IO("B7", "Bus B, bit 7."), "B8": IO("B8", "Bus B, bit 8."),
            }
chip("74als640b", "74ALS640B octal inverting bus transceiver",
     "Eight bidirectional inverting buffers in the 74ALS family. DIR picks the direction; the data comes out inverted on the other bus.",
     ORDER_245, META_640, "SN74ALS640B",
     "Octal bus transceivers with 3-state outputs and inverting logic: each output is the opposite of the input it comes from.",
     [["Supply", ALS_SUPPLY], ["Channels", "8, bidirectional, inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Inverting: a HIGH on the sending bus appears as LOW on the receiving bus. Use the '645 if you want the same polarity.",
      "DIR HIGH: A to B. DIR LOW: B to A. OE HIGH isolates the buses.",
      "Changing DIR while a bus is driven makes two outputs fight, so disable one side first (OE HIGH).",
      IN_RULE],
     "sn74als640b.pdf", "Send one bit through the inverting transceiver", "alsf_bus640b",
     bus_sketch("74ALS640B inverting transceiver: bit 1 only", 2, 3, 4,
                "DIR = pin 1 (D2), A1 = pin 2 (D3), B1 = pin 18 (D4), OE = pin 19 tied LOW (enabled). The printed B value is the inverse of A."),
     wires({"DIR": "D2", "OE": "GND", "A1": "D3", "B1": "D4"}),
     "ALS", outputs_note=BUF_ALS)

# ---- 74ALS645A: octal bus transceiver, non-inverting
META_645 = dict(META_245)
chip("74als645a", "74ALS645A octal bus transceiver",
     "Eight bidirectional non-inverting buffers in the 74ALS family. DIR picks the direction; the data keeps its polarity on the other bus.",
     ORDER_245, META_645, "SN74ALS645A",
     "Octal bus transceivers with 3-state outputs. Non-inverting: the output has the same polarity as the input. Pin layout matches the 245A.",
     [["Supply", ALS_SUPPLY], ["Channels", "8, bidirectional, non-inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["DIR HIGH: A to B. DIR LOW: B to A. OE HIGH isolates both buses.",
      "The 645A shares the 245A pinout and is non-inverting. The 640B has the same pinout but inverts.",
      "Changing DIR while a bus is driven makes two outputs fight, so disable one side first (OE HIGH).",
      IN_RULE],
     "sn74als645a.pdf", "Send one bit through the transceiver", "alsf_bus645a",
     bus_sketch("74ALS645A transceiver: bit 1 only", 2, 3, 4,
                "DIR = pin 1 (D2), A1 = pin 2 (D3), B1 = pin 18 (D4), OE = pin 19 tied LOW (enabled)."),
     wires({"DIR": "D2", "OE": "GND", "A1": "D3", "B1": "D4"}),
     "ALS", outputs_note=BUF_ALS)

# ---- 74ALS688: 8-bit identity comparator, P = Q output
META_688 = {"G": I("G", "Enable, active LOW. HIGH forces the P = Q output HIGH (no comparison)."),
            "PEQ": O("P = Q", "Output. LOW when P equals Q (and G is LOW); HIGH when they differ or G is HIGH."),
            }
for _i in range(8):
    META_688[f"P{_i}"] = I(f"P{_i}", f"Word P, bit {_i}.")
    META_688[f"Q{_i}"] = I(f"Q{_i}", f"Word Q, bit {_i}.")
chip("74als688", "74ALS688 8-bit identity comparator",
     "Compares two 8-bit words, P and Q, and drives one output LOW when they match, in the 74ALS family.",
     ORDER_688, META_688, "SN74ALS688",
     "Two 8-bit words are compared bit by bit. The P = Q output is LOW only when every bit matches and G is LOW. Totem-pole outputs.",
     [["Supply", ALS_SUPPLY], ["Function", "8-bit identity comparator, P = Q output"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-2.6 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["P = Q goes LOW only when all eight pairs of bits match. A single mismatched bit holds it HIGH.",
      "G is an enable: with G HIGH the output is HIGH no matter what P and Q are.",
      "Unused bit pairs must be tied to the same level on both sides (for example both to GND), or the comparison fails on that bit.",
      IN_RULE],
     "sn74als688.pdf", "Compare two bits and print the P = Q output", "alsf_cmp688",
     """
// 74ALS688 identity comparator. Bit 0 is compared: P0 = pin 2 (D2), Q0 = pin 3 (D3), P = Q = pin 19 (D4).
// G (pin 1) is tied LOW (enabled). Bits 1 to 7 are tied LOW on both sides, so they always match.
const int P0_PIN = 2;
const int Q0_PIN = 3;
const int PEQ_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(P0_PIN, OUTPUT);
  pinMode(Q0_PIN, OUTPUT);
  pinMode(PEQ_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    int p = (v >> 1) & 1;
    int q = v & 1;
    digitalWrite(P0_PIN, p);
    digitalWrite(Q0_PIN, q);
    delay(5);
    Serial.print("P0=");
    Serial.print(p);
    Serial.print(" Q0=");
    Serial.print(q);
    Serial.print(" -> P=Q is ");
    Serial.println(digitalRead(PEQ_PIN) == LOW ? "equal (LOW)" : "not equal (HIGH)");
  }
  Serial.println();
  delay(2000);
}
""",
     wires({"G": "GND", "P0": "D2", "Q0": "D3", "PEQ": "D4",
            "P1": "GND", "Q1": "GND", "P2": "GND", "Q2": "GND", "P3": "GND", "Q3": "GND",
            "P4": "GND", "Q4": "GND", "P5": "GND", "Q5": "GND", "P6": "GND", "Q6": "GND", "P7": "GND", "Q7": "GND"}),
     "ALS", outputs_note=REG_ALS)

# ---- 74ALS1034: six non-inverting buffers
META_1034 = {f"{_n}A": I(f"{_n}A", f"Buffer {_n} input.") for _n in range(1, 7)}
META_1034.update({f"{_n}Y": O(f"{_n}Y", f"Buffer {_n} output (same polarity as the input).") for _n in range(1, 7)})
chip("74als1034", "74ALS1034 hex non-inverting buffer",
     "Six non-inverting buffers in the 74ALS family. Each output follows its input.",
     ORDER_1034, META_1034, "SN74ALS1034",
     "Six bipolar non-inverting drivers (Y = A). A drive-strength buffer for short bus runs.",
     [["Supply", ALS_SUPPLY], ["Buffers", "6 x non-inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-14"]],
     ["Y = A: the output follows the input. Use an inverting buffer if you need the opposite.",
      "Unused inputs must be tied to GND or 5 V. An unused input that floats can oscillate.",
      "The pin order is input then output for each buffer: 1A is pin 1 and 1Y is pin 2."],
     "sn74als1034.pdf", "Pass a signal through one buffer", "alsf_buf1034",
     buf_sketch("74ALS1034 buffer: buffer 1 used", 2, 3,
                "Buffer 1: input 1A = pin 1 (D2), output 1Y = pin 2 (D3). The other inputs are tied LOW."),
     wires({"1A": "D2", "1Y": "D3", "2A": "GND", "3A": "GND", "4A": "GND", "5A": "GND", "6A": "GND"}),
     "ALS", outputs_note=BUF_ALS)


# ============================================================================ 74F (Fast)

# ---- 74F161A: synchronous 4-bit binary counter, asynchronous clear
META_161 = {"CLR": I("CLR", "Clear, active LOW. Asynchronous: a LOW clears all outputs whatever CLK does."),
            "CLK": I("CLK", "Clock. The outputs change on the rising edge."),
            "A": I("A", "Parallel data input A (used when LOAD is LOW)."), "B": I("B", "Parallel data input B."),
            "C": I("C", "Parallel data input C."), "D": I("D", "Parallel data input D."),
            "ENP": I("ENP", "Count enable (parallel). Must be HIGH, together with ENT, for counting."),
            "ENT": I("ENT", "Count enable (trickle). Must be HIGH to count; also feeds RCO."),
            "LOAD": I("LOAD", "Parallel load, active LOW. Synchronous: loads A to D on the next rising clock edge."),
            "QA": O("QA", "Counter output bit 0 (least significant)."), "QB": O("QB", "Counter output bit 1."),
            "QC": O("QC", "Counter output bit 2."), "QD": O("QD", "Counter output bit 3 (most significant)."),
            "RCO": O("RCO", "Ripple carry output: HIGH at terminal count (1111) with ENT HIGH; used to cascade counters."),
            }
chip("74f161a", "74F161A synchronous 4-bit binary counter",
     "A 4-bit binary counter in the 74F (Fast) family. Clear is asynchronous, load and counting are synchronous to the clock.",
     ORDER_161, META_161, "SN74F161A",
     "Synchronous, presettable, 4-bit binary counter with internal carry look-ahead. Counting, load and enable all change on the clock edge; the clear does not wait for it.",
     [["Supply", F_SUPPLY], ["Function", "4-bit binary counter, asynchronous clear"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["CLR is active LOW and asynchronous: it clears the counter without a clock edge. A glitch on CLR clears the count.",
      "Counting needs both ENP and ENT HIGH. RCO goes HIGH at the terminal count (all outputs HIGH) while ENT is HIGH, which is how counters cascade.",
      "LOAD is synchronous and active LOW: the data is loaded on the next rising clock edge, not immediately.",
      IN_RULE],
     "sn74f161a.pdf", "Count up on each clock pulse and print it", "alsf_cnt161a",
     count_sketch("74F161A up counter", 2, 4, 5, 6, 7,
                  "CLK = pin 2 (D2). QA to QD = pins 14, 13, 12, 11 (D4 to D7). CLR, LOAD, ENP, ENT are tied HIGH (inactive, enabled). A to D are tied LOW."),
     wires({"CLR": "5V", "LOAD": "5V", "ENP": "5V", "ENT": "5V", "CLK": "D2",
            "A": "GND", "B": "GND", "C": "GND", "D": "GND",
            "QA": "D4", "QB": "D5", "QC": "D6", "QD": "D7"}),
     "F", outputs_note=REG_F)

# ---- 74F240: octal inverting buffer, 3-state
META_F240 = dict(META_240)
chip("74f240", "74F240 octal inverting buffer",
     "Eight inverting buffers in the 74F (Fast) family, in two groups of four with active-LOW enables. Faster than the 74ALS240A.",
     ORDER_240, META_F240, "SN74F240",
     "Octal buffers and line drivers with 3-state outputs, Fast TTL. Inverting: the output is the opposite of the input.",
     [["Supply", F_SUPPLY], ["Buffers", "8 x inverting, two enables"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "64 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Inverting: a HIGH input gives a LOW output when enabled. Both enables are active LOW; HIGH disables the outputs to high-impedance.",
      "Pin 2 is 1A1 and pin 18 is 1Y1. The pins are not in row order, so check the labels before you wire.",
      "The 74F sinks much more current than the 74ALS, so a short on an output can do real damage. Never short an output to GND or 5 V.",
      F_IN],
     "sn74f240.pdf", "Invert a signal through one buffer", "alsf_buf74f240",
     buf_sketch("74F240 inverter: buffer 1Y1 used", 2, 3,
                "Buffer 1Y1: input 1A1 = pin 2 (D2), output 1Y1 = pin 18 (D3). Enable 1OE is tied LOW; 2OE is tied HIGH (disabled)."),
     wires({"1OE": "GND", "2OE": "5V", "1A1": "D2", "1Y1": "D3",
            "1A2": "GND", "1A3": "GND", "1A4": "GND", "2A1": "GND", "2A2": "GND", "2A3": "GND", "2A4": "GND"}),
     "F", outputs_note=BUF_F)

# ---- 74F244: octal buffer, 3-state, non-inverting
META_F244 = {"1OE": I("1OE", "Output enable 1, active LOW. HIGH puts outputs 1Y1 to 1Y4 in the high-impedance state."),
             "2OE": I("2OE", "Output enable 2, active LOW. HIGH puts outputs 2Y1 to 2Y4 in the high-impedance state."),
             "1A1": I("1A1", "Input 1A1 (passes to 1Y1)."), "1A2": I("1A2", "Input 1A2 (passes to 1Y2)."),
             "1A3": I("1A3", "Input 1A3 (passes to 1Y3)."), "1A4": I("1A4", "Input 1A4 (passes to 1Y4)."),
             "2A1": I("2A1", "Input 2A1 (passes to 2Y1)."), "2A2": I("2A2", "Input 2A2 (passes to 2Y2)."),
             "2A3": I("2A3", "Input 2A3 (passes to 2Y3)."), "2A4": I("2A4", "Input 2A4 (passes to 2Y4)."),
             "1Y1": O("1Y1", "Output 1Y1 (same polarity as 1A1)."), "1Y2": O("1Y2", "Output 1Y2."),
             "1Y3": O("1Y3", "Output 1Y3."), "1Y4": O("1Y4", "Output 1Y4."),
             "2Y1": O("2Y1", "Output 2Y1."), "2Y2": O("2Y2", "Output 2Y2."),
             "2Y3": O("2Y3", "Output 2Y3."), "2Y4": O("2Y4", "Output 2Y4."),
             }
chip("74f244", "74F244 octal buffer, non-inverting",
     "Eight non-inverting buffers in the 74F (Fast) family, in two groups of four with active-LOW enables.",
     ORDER_240, META_F244, "SN74F244",
     "Octal buffers and line drivers with 3-state outputs, Fast TTL. Non-inverting: each output has the same polarity as its input.",
     [["Supply", F_SUPPLY], ["Buffers", "8 x non-inverting, two enables"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "64 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Non-inverting: the output follows the input when enabled. The 74F240 has the same pinout but inverts.",
      "Both enables are active LOW. HIGH disables the outputs to high-impedance.",
      "Pin 2 is 1A1 and pin 18 is 1Y1. The pins are not in row order.",
      F_IN],
     "sn74f244.pdf", "Pass a signal through one buffer", "alsf_buf74f244",
     buf_sketch("74F244 buffer: buffer 1Y1 used", 2, 3,
                "Buffer 1Y1: input 1A1 = pin 2 (D2), output 1Y1 = pin 18 (D3). Enable 1OE is tied LOW; 2OE is tied HIGH (disabled)."),
     wires({"1OE": "GND", "2OE": "5V", "1A1": "D2", "1Y1": "D3",
            "1A2": "GND", "1A3": "GND", "1A4": "GND", "2A1": "GND", "2A2": "GND", "2A3": "GND", "2A4": "GND"}),
     "F", outputs_note=BUF_F)

# ---- 74F245: octal bus transceiver, non-inverting
chip("74f245", "74F245 octal bus transceiver",
     "Eight bidirectional buffers in the 74F (Fast) family. One DIR pin sends a byte from side A to side B or from B to A.",
     ORDER_245, META_245, "SN74F245",
     "Octal bus transceivers with 3-state outputs, Fast TTL. Non-inverting. The A side is the lighter-drive side (IOH -3 mA).",
     [["Supply", F_SUPPLY], ["Channels", "8, bidirectional, non-inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "A side -3 mA, B side -15 mA"],
      ["Output low (IOL max)", "A side 24 mA, B side 64 mA"], ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["DIR HIGH: A to B. DIR LOW: B to A. OE HIGH isolates both buses.",
      "The A side and B side have different drive strengths in the datasheet: the B side is the high-drive side (IOH -15 mA, IOL 64 mA).",
      "Changing DIR while a bus is driven makes two outputs fight, so disable one side first (OE HIGH).",
      F_IN],
     "sn74f245.pdf", "Pass one bit from A to B, then B to A", "alsf_bus74f245",
     bus_sketch("74F245 transceiver: bit 1 only", 2, 3, 4,
                "DIR = pin 1 (D2), A1 = pin 2 (D3), B1 = pin 18 (D4), OE = pin 19 tied LOW (enabled)."),
     wires({"DIR": "D2", "OE": "GND", "A1": "D3", "B1": "D4"}),
     "F", outputs_note=BUF_F)

# ---- 74F253: dual 4-to-1 multiplexer, 3-state
META_253 = {"1G": I("1G", "Enable for section 1, active LOW. HIGH puts 1Y in the high-impedance state."),
            "2G": I("2G", "Enable for section 2, active LOW. HIGH puts 2Y in the high-impedance state."),
            "A": I("A", "Select, bit 0 (least significant). Common to both sections."),
            "B": I("B", "Select, bit 1. Common to both sections."),
            "1C0": I("1C0", "Section 1 data input 0 (chosen when A=0, B=0)."), "1C1": I("1C1", "Section 1 data input 1 (A=1, B=0)."),
            "1C2": I("1C2", "Section 1 data input 2 (A=0, B=1)."), "1C3": I("1C3", "Section 1 data input 3 (A=1, B=1)."),
            "2C0": I("2C0", "Section 2 data input 0."), "2C1": I("2C1", "Section 2 data input 1."),
            "2C2": I("2C2", "Section 2 data input 2."), "2C3": I("2C3", "Section 2 data input 3."),
            "1Y": O("1Y", "Section 1 output: the selected data input."), "2Y": O("2Y", "Section 2 output: the selected data input."),
            }
chip("74f253", "74F253 dual 4-to-1 multiplexer",
     "Two 4-to-1 data selectors in the 74F (Fast) family, sharing the A and B select pins, with 3-state outputs.",
     ORDER_253, META_253, "SN74F253",
     "Dual 4-line-to-1-line data selectors/multiplexers with 3-state outputs and separate enables. The select pins are shared between the two halves.",
     [["Supply", F_SUPPLY], ["Function", "2 x 4-to-1 multiplexer, 3-state"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-3 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Select A is pin 14 and select B is pin 2. A is the low bit: A=1, B=0 chooses input C1.",
      "1G and 2G are active LOW enables. A HIGH enable puts that output in the high-impedance state.",
      "The select pins are shared by both sections, so one select change moves both outputs."],
     "sn74f253.pdf", "Select one of four inputs and print it", "alsf_mux74f253",
     """
// 74F253 dual 4-to-1 mux, section 1 used. Select A = pin 14 (D4), B = pin 2 (D5); data 1C0 = pin 6 (D2), 1C1 = pin 5 (D3).
// Output 1Y = pin 7 (D6). 1G (pin 1) is tied LOW (enabled). 1C2 and 1C3 are tied LOW.
const int D0_PIN = 2;
const int D1_PIN = 3;
const int SELA_PIN = 4;
const int SELB_PIN = 5;
const int Y_PIN = 6;

void setup() {
  Serial.begin(9600);
  pinMode(D0_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(SELA_PIN, OUTPUT);
  pinMode(SELB_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  digitalWrite(D0_PIN, HIGH);   // 1C0 = 1
  digitalWrite(D1_PIN, LOW);    // 1C1 = 0
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(SELB_PIN, LOW);
    digitalWrite(SELA_PIN, sel);
    delay(5);
    Serial.print("A=");
    Serial.print(sel);
    Serial.print(" B=0 -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     wires({"1G": "GND", "A": "D4", "B": "D5", "1C0": "D2", "1C1": "D3", "1Y": "D6",
            "1C2": "GND", "1C3": "GND", "2G": "5V", "2C0": "GND", "2C1": "GND", "2C2": "GND", "2C3": "GND"}),
     "F", outputs_note=BUF_F)

# ---- 74F258: quad 2-to-1 multiplexer, inverting, 3-state
META_258 = {"AB": I("A/B", "Select. LOW passes the A inputs, HIGH passes the B inputs."),
            "1A": I("1A", "Data input 1A (inverted to 1Y when selected)."), "1B": I("1B", "Data input 1B."),
            "2A": I("2A", "Data input 2A."), "2B": I("2B", "Data input 2B."),
            "3A": I("3A", "Data input 3A."), "3B": I("3B", "Data input 3B."),
            "4A": I("4A", "Data input 4A."), "4B": I("4B", "Data input 4B."),
            "OE": I("OE", "Output enable, active LOW. HIGH puts all four outputs in the high-impedance state."),
            "1Y": O("1Y", "Output 1: the inverse of the selected input."), "2Y": O("2Y", "Output 2: inverted."),
            "3Y": O("3Y", "Output 3: inverted."), "4Y": O("4Y", "Output 4: inverted."),
            }
chip("74f258", "74F258 quad 2-to-1 multiplexer, inverting",
     "Four 2-to-1 data selectors in the 74F (Fast) family with inverted outputs. Same pin layout as the 74F257.",
     ORDER_257, META_258, "SN74F258",
     "Quadruple two-line-to-one-line data selectors/multiplexers with 3-state outputs. Inverting: the outputs are the complement of the selected input.",
     [["Supply", F_SUPPLY], ["Function", "4 x 2-to-1 multiplexer, 3-state, inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-3 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["The output is the inverse of the selected input. A LOW on 1A makes 1Y HIGH when A/B is LOW.",
      "A/B LOW selects the A inputs; A/B HIGH selects the B inputs. OE HIGH makes all outputs high-impedance.",
      "The 74F257 has the same pins without the inversion. Check the part number before you wire it."],
     "sn74f258.pdf", "Select A or B and print the inverted output", "alsf_mux74f258",
     """
// 74F258 quad 2-to-1 mux (inverting), channel 1 used. A/B = pin 1 (D2), 1A = pin 2 (D3), 1B = pin 3 (D4), 1Y = pin 4 (D5).
// OE (pin 15) is tied LOW (enabled). Unused data inputs are tied LOW.
const int SEL_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  // 1A = 1 and 1B = 0. The output is inverted: selecting A gives 0 on 1Y, selecting B gives 1.
  digitalWrite(A_PIN, HIGH);
  digitalWrite(B_PIN, LOW);
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(SEL_PIN, sel);
    delay(5);
    Serial.print("A/B=");
    Serial.print(sel);
    Serial.print(" -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     wires({"AB": "D2", "1A": "D3", "1B": "D4", "1Y": "D5", "OE": "GND",
            "2A": "GND", "2B": "GND", "3A": "GND", "3B": "GND", "4A": "GND", "4B": "GND"}),
     "F", outputs_note=BUF_F)

# ---- 74F257: quad 2-to-1 multiplexer, 3-state
chip("74f257", "74F257 quad 2-to-1 multiplexer",
     "Four 2-to-1 data selectors in the 74F (Fast) family. One select pin chooses the A or B input for all four outputs; OE disables them.",
     ORDER_257, META_257, "SN74F257",
     "Quadruple two-line-to-one-line data selector/multiplexer with 3-state outputs, Fast TTL. Non-inverting.",
     [["Supply", F_SUPPLY], ["Function", "4 x 2-to-1 multiplexer, 3-state, non-inverting"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-3 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["A/B LOW selects the A inputs; A/B HIGH selects the B inputs. The output keeps the polarity of the selected input.",
      "OE is active LOW. With OE HIGH all outputs are high-impedance.",
      "The 74F258 has the same pins but inverts the output. Check the part number before you wire it."],
     "sn74f257.pdf", "Select A or B and print the output", "alsf_mux74f257",
     """
// 74F257 quad 2-to-1 mux, channel 1 used. A/B = pin 1 (D2), 1A = pin 2 (D3), 1B = pin 3 (D4), 1Y = pin 4 (D5).
// OE (pin 15) is tied LOW (enabled). Unused data inputs are tied LOW.
const int SEL_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  // 1A = 1 and 1B = 0. Selecting A gives 1 on 1Y; selecting B gives 0.
  digitalWrite(A_PIN, HIGH);
  digitalWrite(B_PIN, LOW);
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(SEL_PIN, sel);
    delay(5);
    Serial.print("A/B=");
    Serial.print(sel);
    Serial.print(" -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
""",
     wires({"AB": "D2", "1A": "D3", "1B": "D4", "1Y": "D5", "OE": "GND",
            "2A": "GND", "2B": "GND", "3A": "GND", "3B": "GND", "4A": "GND", "4B": "GND"}),
     "F", outputs_note=BUF_F)

# ---- 74F283: 4-bit binary full adder with fast carry
META_283 = {"C0": I("C0", "Carry input to bit 0. Tie LOW for a plain add."),
            "A1": I("A1", "Addend A, bit 1 (least significant)."), "B1": I("B1", "Addend B, bit 1."),
            "A2": I("A2", "Addend A, bit 2."), "B2": I("B2", "Addend B, bit 2."),
            "A3": I("A3", "Addend A, bit 3."), "B3": I("B3", "Addend B, bit 3."),
            "A4": I("A4", "Addend A, bit 4 (most significant)."), "B4": I("B4", "Addend B, bit 4."),
            "S1": O("S1", "Sum bit 1."), "S2": O("S2", "Sum bit 2."), "S3": O("S3", "Sum bit 3."), "S4": O("S4", "Sum bit 4."),
            "C4": O("C4", "Carry output from bit 4: the 5th bit of the result."),
            }
chip("74f283", "74F283 4-bit binary full adder",
     "A 4-bit binary adder in the 74F (Fast) family with fast carry look-ahead. Adds two 4-bit numbers and a carry in.",
     ORDER_283, META_283, "SN74F283",
     "Full adder that adds two 4-bit binary words with a carry input. Sum outputs for each bit, and a carry output from bit 4.",
     [["Supply", F_SUPPLY], ["Function", "4-bit binary full adder, look-ahead carry"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["Pin 1 is sum bit 2 and pin 13 is sum bit 3. The sum pins are not in bit order around the chip.",
      "C0 is the carry in for bit 1. Tie it LOW for a plain addition. The datasheet's C4 is the carry out of bit 4.",
      "Unused addend inputs must be tied LOW, not left open: an open input is not a valid LOW or HIGH, so the sum is unpredictable.",
      F_IN],
     "sn74f283.pdf", "Add two 2-bit numbers and print the sum", "alsf_add283",
     """
// 74F283 adder used for two 2-bit numbers. A1 = pin 5 (D2), B1 = pin 6 (D3), S1 = pin 4 (D4).
// A2 = pin 3 (D5), B2 = pin 2 (D6), S2 = pin 1 (D7), S3 = pin 13 (D8) (this is bit 2 of the sum, the carry out of bit 2).
// C0 (pin 7) is tied LOW. A3, B3, A4, B4 are tied LOW, so the sum is at most 3 bits (0..7).
const int A1_PIN = 2;
const int B1_PIN = 3;
const int S1_PIN = 4;
const int A2_PIN = 5;
const int B2_PIN = 6;
const int S2_PIN = 7;
const int S3_PIN = 8;

void setup() {
  Serial.begin(9600);
  pinMode(A1_PIN, OUTPUT);
  pinMode(B1_PIN, OUTPUT);
  pinMode(A2_PIN, OUTPUT);
  pinMode(B2_PIN, OUTPUT);
  pinMode(S1_PIN, INPUT);
  pinMode(S2_PIN, INPUT);
  pinMode(S3_PIN, INPUT);
}

void loop() {
  for (int a = 0; a < 4; a++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(A1_PIN, a & 1);
      digitalWrite(A2_PIN, (a >> 1) & 1);
      digitalWrite(B1_PIN, b & 1);
      digitalWrite(B2_PIN, (b >> 1) & 1);
      delay(5);
      int sum = digitalRead(S1_PIN) + 2 * digitalRead(S2_PIN) + 4 * digitalRead(S3_PIN);
      Serial.print(a);
      Serial.print(" + ");
      Serial.print(b);
      Serial.print(" = ");
      Serial.println(sum);
    }
  }
  Serial.println();
  delay(3000);
}
""",
     wires({"C0": "GND", "A1": "D2", "B1": "D3", "S1": "D4", "A2": "D5", "B2": "D6", "S2": "D7", "S3": "D8",
            "A3": "GND", "B3": "GND", "A4": "GND", "B4": "GND"}),
     "F", outputs_note=F_OUT)

# ---- 74F373: octal transparent latch, 3-state
chip("74f373", "74F373 octal transparent latch",
     "Eight transparent D latches with 3-state outputs in the 74F (Fast) family. While LE is HIGH the outputs follow D; when LE goes LOW they hold.",
     ORDER_373, META_373, "SN74F373",
     "Octal transparent D-type latches with 3-state outputs, Fast TTL. Pin layout matches the 74ALS373A.",
     [["Supply", F_SUPPLY], ["Latches", "8 x transparent D, LE enable"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-3 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["The outputs follow D while LE is HIGH and hold when LE goes LOW. Changing D while LE is LOW does not change Q.",
      "OE is active LOW. HIGH makes the outputs high-impedance.",
      "Pin 11 is LE. Pin 2 is 1Q (output) and pin 3 is 1D (input): the outputs and inputs are on alternating pins in the first group."],
     "sn74f373.pdf", "Show the latch holding a value", "alsf_latch74f373",
     latch_sketch("74F373 latch: latch 1 used", 2, 3, 4,
                  "Latch 1: LE = pin 11 (D2), D = pin 3 (D3), Q = pin 2 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "LE": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "F", outputs_note=REG_F)

# ---- 74F374: octal D flip-flop, 3-state
chip("74f374", "74F374 octal D flip-flop, 3-state",
     "Eight D flip-flops with a shared clock and 3-state outputs in the 74F (Fast) family. Each Q follows its D on the rising clock edge.",
     ORDER_374, META_374, "SN74F374",
     "Octal edge-triggered D-type flip-flops with 3-state outputs, Fast TTL. Pin layout matches the 74ALS374A.",
     [["Supply", F_SUPPLY], ["Flip-flops", "8 x D, positive edge, 3-state outputs"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-3 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Pin 11 is CLK and pin 1 is OE. OE HIGH makes the outputs high-impedance; the flip-flops still store data.",
      "The '374 has no clear. The '574 has the same function but the inputs on the other side.",
      "Unused D inputs must be tied, not left open."],
     "sn74f374.pdf", "Store one bit on the rising edge and print it", "alsf_reg74f374",
     ff_sketch("74F374 octal D flip-flop: flip-flop 1 used", 2, 3, 4,
               "Flip-flop 1: CLK = pin 11 (D2), D = pin 3 (D3), Q = pin 2 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "CLK": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "F", outputs_note=REG_F)

# ---- 74F541: octal buffer/line driver, 3-state, non-inverting, opposite-side pins
META_541 = {"OE1": I("OE1", "Output enable 1, active LOW. Either enable HIGH puts all outputs in the high-impedance state."),
            "OE2": I("OE2", "Output enable 2, active LOW. Either enable HIGH puts all outputs in the high-impedance state."),
            "Y8": O("Y8", "Output 8 (same polarity as A8)."), "Y7": O("Y7", "Output 7."), "Y6": O("Y6", "Output 6."),
            "Y5": O("Y5", "Output 5."), "Y4": O("Y4", "Output 4."), "Y3": O("Y3", "Output 3."),
            "Y2": O("Y2", "Output 2."), "Y1": O("Y1", "Output 1."),
            }
for _n in range(1, 9):
    META_541[f"A{_n}"] = I(f"A{_n}", f"Input {_n}. Passes to Y{_n} when enabled.")
chip("74f541", "74F541 octal buffer/line driver",
     "Eight non-inverting buffers in the 74F (Fast) family with inputs on one side and outputs on the other, for bus drive and board layout.",
     ORDER_541, META_541, "SN74F541",
     "Octal buffers and line drivers with 3-state outputs. Inputs and outputs are on opposite sides of the package. Non-inverting.",
     [["Supply", F_SUPPLY], ["Buffers", "8 x non-inverting, two active-LOW enables"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-15 mA"], ["Output low (IOL max)", "64 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["The inputs are pins 2 to 9 and the outputs are pins 11 to 18 (Y1 is pin 18, Y8 is pin 11). The pins are not in row order.",
      "Either OE pin HIGH disables all eight outputs. Both must be LOW to pass data.",
      "The 74F541 is a one-way buffer: it has no direction pin. Use the 245 for two-way traffic.",
      F_IN],
     "sn74f541.pdf", "Pass a signal through one buffer", "alsf_buf74f541",
     buf_sketch("74F541 buffer: buffer 1 used", 2, 3,
                "Buffer 1: input A1 = pin 2 (D2), output Y1 = pin 18 (D3). Both enables are tied LOW (enabled)."),
     wires({"OE1": "GND", "OE2": "GND", "A1": "D2", "Y1": "D3",
            "A2": "GND", "A3": "GND", "A4": "GND", "A5": "GND", "A6": "GND", "A7": "GND", "A8": "GND"}),
     "F", outputs_note=BUF_F)

# ---- 74F573: octal transparent latch, 3-state
chip("74f573", "74F573 octal transparent latch",
     "Eight transparent D latches with 3-state outputs in the 74F (Fast) family. The D inputs are on the left and the Q outputs on the right.",
     ORDER_573, META_573, "SN74F573",
     "Octal transparent D-type latches with 3-state outputs, Fast TTL. Pin layout matches the 74ALS573C.",
     [["Supply", F_SUPPLY], ["Latches", "8 x transparent D, LE enable"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-3 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Same function as the 373 but a different pinout: the D inputs are pins 2 to 9 and the Q outputs are pins 12 to 19 (1Q is pin 19).",
      "LE is pin 11. While LE is HIGH the outputs follow D; when LE goes LOW they hold.",
      "OE is active LOW and disables the outputs when HIGH."],
     "sn74f573.pdf", "Show the latch holding a value", "alsf_latch74f573",
     latch_sketch("74F573 latch: latch 1 used", 2, 3, 4,
                  "Latch 1: LE = pin 11 (D2), D = pin 2 (D3), Q = pin 19 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "LE": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "F", outputs_note=REG_F)

# ---- 74F574: octal D flip-flop, 3-state (inputs on the left side)
chip("74f574", "74F574 octal D flip-flop, 3-state",
     "Eight D flip-flops with a shared clock and 3-state outputs in the 74F (Fast) family. The D inputs are on the left side of the package.",
     ORDER_574, META_574, "SN74F574",
     "Octal edge-triggered D-type flip-flops with 3-state outputs, Fast TTL. The D inputs are pins 2 to 9 and the Q outputs are pins 12 to 19.",
     [["Supply", F_SUPPLY], ["Flip-flops", "8 x D, positive edge, 3-state outputs"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-3 mA"], ["Output low (IOL max)", "24 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-20"]],
     ["Same function as the 374 with a different pinout: here the D inputs are pins 2 to 9 and the clock is pin 11.",
      "OE is active LOW. HIGH makes the outputs high-impedance.",
      "Unused D inputs must be tied, not left open."],
     "sn74f574.pdf", "Store one bit on the rising edge and print it", "alsf_reg74f574",
     ff_sketch("74F574 octal D flip-flop: flip-flop 1 used", 2, 3, 4,
               "Flip-flop 1: CLK = pin 11 (D2), D = pin 2 (D3), Q = pin 19 (D4). OE is tied LOW (enabled)."),
     wires({"OE": "GND", "CLK": "D2", "1D": "D3", "1Q": "D4",
            "2D": "GND", "3D": "GND", "4D": "GND", "5D": "GND", "6D": "GND", "7D": "GND", "8D": "GND"}),
     "F", outputs_note=REG_F)

# ---- 74F112: dual negative-edge J-K flip-flop with preset and clear
META_112 = {"1CLK": I("1CLK", "Clock, section 1. Acts on the FALLING edge."),
            "1J": I("1J", "J input, section 1."), "1K": I("1K", "K input, section 1."),
            "1PRE": I("1PRE", "Preset, active LOW. Sets 1Q HIGH regardless of the clock."),
            "1CLR": I("1CLR", "Clear, active LOW. Resets 1Q LOW regardless of the clock."),
            "1Q": O("1Q", "Output 1."), "1QN": O("1QN", "Output 1 complement (Q-bar)."),
            "2QN": O("2QN", "Output 2 complement (Q-bar)."), "2Q": O("2Q", "Output 2."),
            "2PRE": I("2PRE", "Preset, active LOW, section 2."), "2J": I("2J", "J input, section 2."),
            "2K": I("2K", "K input, section 2."), "2CLK": I("2CLK", "Clock, section 2. Acts on the FALLING edge."),
            "2CLR": I("2CLR", "Clear, active LOW, section 2."),
            }
chip("74f112", "74F112 dual J-K flip-flop, falling edge",
     "Two J-K flip-flops in the 74F (Fast) family that change state on the falling clock edge, each with active-LOW preset and clear.",
     ORDER_112, META_112, "SN74F112",
     "Dual negative-edge-triggered J-K flip-flops with preset and clear, Fast TTL. The outputs change when the clock goes from HIGH to LOW.",
     [["Supply", F_SUPPLY], ["Flip-flops", "2 x J-K, negative edge, PRE and CLR active LOW"], ["Input high (VIH min)", "2 V"],
      ["Input low (VIL max)", "0.8 V"], ["Output high (IOH max)", "-1 mA"], ["Output low (IOL max)", "20 mA"],
      ["Operating temp (SN74)", "0 to 70 C"], ["Package", "DIP-16"]],
     ["The outputs change on the FALLING clock edge. J and K both HIGH makes the flip-flop toggle on each falling edge.",
      "PRE and CLR are active LOW. Holding both LOW at once gives a non-stable state that the datasheet does not guarantee; avoid it.",
      "Pin 1 is the section-1 clock and pin 15 is the section-1 clear. The 74F112 is a negative-edge part, so the falling edge is the active one."],
     "sn74f112.pdf", "Toggle a flip-flop on each falling edge", "alsf_jk74f112",
     """
// 74F112 dual negative-edge J-K flip-flop, section 1 used. CLK = pin 1 (D2), Q = pin 5 (D3).
// J (pin 3) and K (pin 2) are tied HIGH, so Q toggles on every falling clock edge.
// PRE (pin 4) and CLR (pin 15) are tied HIGH (inactive).
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, HIGH);
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(CLK_PIN, LOW);      // falling edge: toggle
    delay(5);
    Serial.print("after falling edge, Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
""",
     wires({"1CLK": "D2", "1J": "5V", "1K": "5V", "1PRE": "5V", "1CLR": "5V", "1Q": "D3",
            "2J": "GND", "2K": "GND", "2CLK": "GND", "2PRE": "5V", "2CLR": "5V"}),
     "F", outputs_note=F_OUT)
