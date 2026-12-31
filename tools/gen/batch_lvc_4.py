"""Batch lvc_4: 74LVC1G / 2G / 3G parts not on the site yet (SOT-23-5, SOT-23-6 DBV; VSSOP-8 DCU).

Pin numbers and names: the "Pin Functions" table of each TI datasheet (https://www.ti.com/lit/ds/symlink/<part>.pdf),
read from the downloaded PDF text (Pin Functions, DBV or DCU column). Every table lists the same numbers for the
same names in the SOT-23 and VSSOP packages used here. Supply: Recommended Operating Conditions (1.65 V to 5.5 V).
Functions: the Function Table or Description of each datasheet.
Pad centres and sizes: KiCad footprints (see build_src in batch_lvc_1.py).

The analog switches (1G66, 2G66) run from 5 V here: their switch I/O voltage is limited to 0..VCC (datasheet
Recommended Operating Conditions), and the Uno drives 5 V.
"""
from common import S, pin, part, kicad, emit, UNO, COMP
from batch_lvc_1 import FP, build_src, _with_ids, sk_gates, sk_gates1, sk_ff, pid_of, pins_from_names, GEN_TEXT, W

TI = "https://www.ti.com/lit/ds/symlink/"
LVC_V = (1.65, 5.5)
PARTS = []


def mkpins(c):
    lo, hi = c["vcc"]
    out = []
    for p in c["pins"]:
        tags = [f"pin {p['num']}"]
        kind, nm = p["kind"], p["name"]
        if kind == "vcc":
            d = pin(p["pid"], nm, "power", f"Supply, {lo:g} V to {hi:g} V (datasheet recommended range). Put a 100 nF capacitor between this pin and GND, close to the chip.", tags, accepts=[lo, hi])
        elif kind == "gnd":
            d = pin(p["pid"], nm, "gnd", "Ground.", tags)
        elif kind == "in":
            d = pin(p["pid"], nm, "sig_in", p["text"] or GEN_TEXT["in"], tags)
        elif kind == "out":
            d = pin(p["pid"], nm, "sig_out", p["text"] or GEN_TEXT["out"], tags, drives_v="vcc")
        elif kind == "od":
            d = pin(p["pid"], nm, "sig_out", p["text"] or GEN_TEXT["od"], tags)
        elif kind == "an":
            d = pin(p["pid"], nm, "analog", p["text"], tags)
        elif kind == "io":
            d = pin(p["pid"], nm, "io", p["text"], tags, drives_v="vcc")
        elif kind == "nc":
            d = pin(p["pid"], nm, "nc", p["text"] or GEN_TEXT["nc"], tags)
        else:
            raise ValueError(kind)
        out.append(d)
    return out


def make_x(c):
    """c keys: cid, name, pkg, pdf, label, label_size, vcc_wire ('3V3' or '5V'), logic_v, pins (pins_from_names
    output with kinds set in c['kinds'] or inferred), wires (list of (pin name, board pin[, True to tie])),
    summary, specs (extra rows), gotchas, inside, sketch_name, sketch, title, used_for, notes."""
    pkg = c["pkg"]
    lo, hi = c["vcc"]
    ids = [p["pid"] for p in c["pins"]]
    specs = [["Supply", f"{lo:g} V to {hi:g} V (datasheet recommended range)"]] + c["specs"] + [["Package", pkg]]
    wires = [W(pid_of(w[0]), w[1], tie=True) if len(w) == 3 else W(pid_of(w[0]), w[1]) for w in c["wires"]]
    data = dict(
        name=c["name"], category="ic", summary=c["summary"], interfaces=["Logic"], camera=[14, 26, 30],
        specs=specs, pins=mkpins(c),
        parts=[part("die", "Silicon die", c["inside"]),
               part("notch", "Pin 1 marker", "The dot on the top left of the package marks pin 1. Pin numbers count from it.")],
        gotchas=c["gotchas"],
        model_notes=(f"Pad centres and sizes follow KiCad's {FP[pkg].split('/')[-1][:-10]} footprint (exact pad geometry). "
                     f"The body is the nominal {pkg} outline; the marking and the exact lead shape are approximate. "
                     f"Pin numbers and names follow the TI datasheet's Pin Functions table. {c.get('notes', '')}").strip(),
        sources=[S(f"TI {c['label']} datasheet (PDF)", TI + c["pdf"], c["used_for"]),
                 kicad(FP[pkg], "pad centres and sizes")],
        code=dict(title=c["title"], fqbn="arduino:avr:uno", libraries=[]),
        logic_v=c["logic_v"],
        wiring=[W("VCC", "3V3" if c["vcc_wire"] == "3V3" else "5V"), W("GND", "GND_1")] + wires,
    )
    doc = f"{c['name']}, {pkg}."
    build = _with_ids(build_src(c["cid"], pkg, c["label"], c["label_size"], doc), ids)
    if (COMP / c["cid"]).exists():
        raise SystemExit(f"refusing to overwrite {c['cid']}")
    emit(c["cid"], build, data, c["sketch_name"], c["sketch"])


def P(names, kinds=None, texts=None):
    return pins_from_names(names, kinds=kinds or {}, texts=texts or {})


def add(**kw):
    kw.setdefault("label_size", 0.3)
    kw.setdefault("vcc_wire", "3V3")
    kw.setdefault("logic_v", 3.3 if kw["vcc_wire"] == "3V3" else 5.0)
    kw.setdefault("vcc", LVC_V)
    kw.setdefault("specs", [["Logic family", "LVC (low-voltage CMOS)"]])
    kw.setdefault("inside", "CMOS logic stages sharing one VCC and one GND pin.")
    kw.setdefault("notes", "")
    PARTS.append(kw)


# ---------------------------------------------------------------- sketches local to this file
def sk_gate3(title, desc, expr, notes=""):
    return f'''// {title}
// {desc}
// {notes}
// A on D2, B on D3, C on D4, Y read on D5. The sketch tries all eight A, B, C combinations.
const int A_PIN = 2, B_PIN = 3, C_PIN = 4, Y_PIN = 5;

void setup() {{
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}}

void loop() {{
  for (int v = 0; v < 8; v++) {{
    int a = (v >> 2) & 1, b = (v >> 1) & 1, c = v & 1;
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    digitalWrite(C_PIN, c);
    delay(5);
    int y = digitalRead(Y_PIN);
    int expected = {expr};
    Serial.print(a); Serial.print(b); Serial.print(c);
    Serial.print(" -> "); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }}
  delay(3000);
}}
'''


def sk_ff_inv(title, desc, notes=""):
    return f'''// {title}
// {desc}
// {notes}
// CLK on D2, D on D3, Q-bar on D4. Q-bar is the inverse of the stored bit, so the sketch expects NOT D.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int QN_PIN = 4;

void pulse() {{
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);   // rising edge captures D
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}}

void setup() {{
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(QN_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}}

void loop() {{
  int pattern[4] = {{1, 0, 1, 1}};
  for (int i = 0; i < 4; i++) {{
    digitalWrite(D_PIN, pattern[i]);
    delay(2);
    pulse();
    delay(2);
    int qn = digitalRead(QN_PIN);
    Serial.print("D="); Serial.print(pattern[i]);
    Serial.print(" -> Q-bar="); Serial.print(qn);
    Serial.println(qn == !pattern[i] ? "  ok" : "  MISMATCH");
  }}
  delay(2000);
}}
'''


def sk_switch(title, desc, notes=""):
    return f'''// {title}
// {desc}
// {notes}
// Control C on D4 (HIGH turns the switch ON). Signal side A is driven from D2, side B is read on D3.
// Only the ON state is tested: with the switch OFF, B floats and reads nothing reliable.
const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN = 4;

void setup() {{
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, INPUT);
  pinMode(C_PIN, OUTPUT);
  digitalWrite(C_PIN, HIGH);     // switch ON
}}

void loop() {{
  for (int v = 0; v <= 1; v++) {{
    digitalWrite(A_PIN, v);
    delay(5);
    Serial.print("A="); Serial.print(v);
    Serial.print("  B="); Serial.println(digitalRead(B_PIN));
  }}
  delay(2000);
}}
'''


# ---------------------------------------------------------------- single gates (SOT-23-5 / SOT-23-6)
add(cid="74lvc1g06", name="SN74LVC1G06 single inverter, open-drain output (SOT-23-5, DBV)", pkg="SOT-23-5", pdf="sn74lvc1g06.pdf",
    label="SN74LVC1G06", label_size=0.36, pins=P(["NC", "A", "GND", "Y", "VCC"], kinds={"Y": "od"}, texts={"Y": "Open-drain output. It pulls LOW when A is HIGH and is high impedance when A is LOW; a pull-up holds it HIGH."}),
    wires=[("A", "D2"), ("Y", "D3")], summary="Single inverter with an open-drain output in a 5-pin package. Y is LOW when A is HIGH; when A is LOW, Y is high impedance.",
    specs=[["Logic family", "LVC (low-voltage CMOS)"], ["Output", "Open drain, VO 0 V to 5.5 V (datasheet Recommended Operating Conditions)"], ["Function", "Y = NOT A (L: Hi-Z, H: L, function table)"]],
    gotchas=["Open drain: the output can only pull LOW. The sketch uses the Uno's internal pull-up on Y, which holds Y HIGH when A is LOW.",
             "Pin 1 is not connected. Pins 2 to 5 are A, GND, Y, VCC."],
    inside="One CMOS inverter whose output stage is an open-drain NMOS (no pull-up device).",
    sketch_name="test_74lvc1g06", sketch=sk_gates1("SN74LVC1G06 open-drain inverter", "A on D2, Y read on D3.", "!a", [(2, 3)], od=True, notes="VCC on 3V3, GND on GND. Y uses the internal pull-up."),
    title="Test an open-drain inverter", used_for="pin table (Pin Functions, DBV column), function table, Recommended Operating Conditions (VCC, VO)")

add(cid="74lvc1g11", name="SN74LVC1G11 single 3-input AND gate (SOT-23-6, DBV)", pkg="SOT-23-6", pdf="sn74lvc1g11.pdf",
    label="SN74LVC1G11", label_size=0.3, pins=P(["A", "GND", "B", "Y", "VCC", "C"]),
    wires=[("A", "D2"), ("B", "D3"), ("C", "D4"), ("Y", "D5")], summary="Single 3-input AND gate in a 6-pin package. Y is HIGH only when A, B and C are all HIGH.",
    specs=[["Function", "Y = A AND B AND C"]],
    gotchas=["Pin order is A, GND, B, Y, VCC, C: pin 2 is ground and pin 5 is the supply.", "Pin 6 is C, the third input. Pin 4 is the output."],
    sketch_name="test_74lvc1g11", sketch=sk_gate3("SN74LVC1G11 3-input AND", "A on D2, B on D3, C on D4, Y on D5.", "a && b && c"),
    title="Test a 3-input AND gate", used_for="pin table (Pin Functions, DBV column), function (Y = A AND B AND C, description)")

add(cid="74lvc1g27", name="SN74LVC1G27 single 3-input NOR gate (SOT-23-6, DBV)", pkg="SOT-23-6", pdf="sn74lvc1g27.pdf",
    label="SN74LVC1G27", label_size=0.3, pins=P(["A", "GND", "B", "Y", "VCC", "C"]),
    wires=[("A", "D2"), ("B", "D3"), ("C", "D4"), ("Y", "D5")], summary="Single 3-input NOR gate in a 6-pin package. Y is HIGH only when A, B and C are all LOW.",
    specs=[["Function", "Y = NOT (A OR B OR C)"]],
    gotchas=["Pin order is A, GND, B, Y, VCC, C (pin 2 ground, pin 5 supply, the same layout as the 1G11).", "An unused input must not float. Tie it to GND or VCC."],
    sketch_name="test_74lvc1g27", sketch=sk_gate3("SN74LVC1G27 3-input NOR", "A on D2, B on D3, C on D4, Y on D5.", "!(a || b || c)"),
    title="Test a 3-input NOR gate", used_for="pin table (Pin Functions, DBV column), function (Y = A + B + C)")

add(cid="74lvc1g34", name="SN74LVC1G34 single buffer (SOT-23-5, DBV)", pkg="SOT-23-5", pdf="sn74lvc1g34.pdf",
    label="SN74LVC1G34", label_size=0.36, pins=P(["NC", "A", "GND", "Y", "VCC"]),
    wires=[("A", "D2"), ("Y", "D3")], summary="Single non-inverting buffer in a 5-pin package. Y follows A.",
    specs=[["Function", "Y = A"], ["Output drive", "IOH and IOL by supply voltage: see the datasheet Recommended Operating Conditions"]],
    gotchas=["Pin 1 is not connected. Pins 2 to 5 are A, GND, Y, VCC.", "Unlike the 1G04 inverter, Y is the same logic level as A."],
    inside="Two CMOS inverters in series (a non-inverting buffer).",
    sketch_name="test_74lvc1g34", sketch=sk_gates1("SN74LVC1G34 buffer", "A on D2, Y read on D3.", "a", [(2, 3)], notes="VCC on 3V3, GND on GND."),
    title="Test a buffer", used_for="pin table (Pin Functions, DBV column), function (Y = A), Recommended Operating Conditions (IOH, IOL)")

add(cid="74lvc1g66", name="SN74LVC1G66 single bilateral analog switch (SOT-23-5, DBV)", pkg="SOT-23-5", pdf="sn74lvc1g66.pdf",
    label="SN74LVC1G66", label_size=0.3, vcc_wire="5V",
    pins=P(["A", "B", "GND", "C", "VCC"], kinds={"A": "an", "B": "an", "C": "in"},
           texts={"A": "Bidirectional switch terminal A. Passes the signal to B when C is HIGH.", "B": "Bidirectional switch terminal B. Connects to A when C is HIGH.",
                  "C": "Control. HIGH turns the switch ON, LOW turns it OFF."}),
    wires=[("A", "D2"), ("B", "D3"), ("C", "D4")], summary="One bilateral analog switch in a 5-pin package. A control HIGH connects A to B; LOW isolates them.",
    specs=[["Switch I/O voltage", "0 V to VCC (datasheet Recommended Operating Conditions)"], ["Control", "active HIGH (L = OFF, H = ON)"]],
    gotchas=["The switch passes voltages only between 0 V and VCC. VCC is 5 V here so the Uno's 5 V signal fits.",
             "Pin order is A, B, GND, C, VCC: the control is pin 4, not pin 3.", "When OFF, B is not driven. Do not read it as a logic level."],
    inside="One CMOS transmission gate (an NMOS and a PMOS in parallel) with a control inverter.",
    sketch_name="test_74lvc1g66", sketch=sk_switch("SN74LVC1G66 analog switch", "Turns the switch ON and checks that B follows A."),
    title="Pass a signal through a switch", used_for="pin table (Pin Functions, DBV column), function table, Recommended Operating Conditions (VI/O 0 to VCC)")

add(cid="74lvc1g79", name="SN74LVC1G79 single positive-edge D flip-flop (SOT-23-5, DBV)", pkg="SOT-23-5", pdf="sn74lvc1g79.pdf",
    label="SN74LVC1G79", label_size=0.3, pins=P(["D", "CLK", "GND", "Q", "VCC"], texts={"CLK": "Positive-edge-triggered clock input. Q takes D on the rising edge.", "D": "Data input, captured on the rising edge of CLK.", "Q": "Non-inverted output."}),
    wires=[("CLK", "D2"), ("D", "D3"), ("Q", "D4")], summary="A single positive-edge D flip-flop in a 5-pin package. Q takes the value of D on each rising edge of CLK.",
    specs=[["Clock", "positive edge"]],
    gotchas=["Pin order is D, CLK, GND, Q, VCC. The clock is pin 2, not the data input.", "Q is non-inverted. Use the 1G80 if you need the inverted output."],
    inside="A D-type flip-flop with a master and slave latch.",
    sketch_name="test_74lvc1g79", sketch=sk_ff("SN74LVC1G79 D flip-flop", "Loads D and clocks it into Q."),
    title="Clock a D flip-flop", used_for="pin table (Pin Functions, DBV column), function table (positive edge)")

add(cid="74lvc1g80", name="SN74LVC1G80 single positive-edge D flip-flop, inverted output (SOT-23-5, DBV)", pkg="SOT-23-5", pdf="sn74lvc1g80.pdf",
    label="SN74LVC1G80", label_size=0.3, pins=P(["D", "CLK", "GND", "Q", "VCC"], texts={"Q": "Inverted output: Q-bar. It is the opposite of the value D had at the last rising CLK edge.", "CLK": "Positive-edge-triggered clock input.", "D": "Data input, captured on the rising edge of CLK."}),
    wires=[("CLK", "D2"), ("D", "D3"), ("Q", "D4")], summary="A single positive-edge D flip-flop in a 5-pin package with an inverted output (the datasheet's Q column is the inverted Q-bar).",
    specs=[["Clock", "positive edge"], ["Output", "inverted (NOT Q)"]],
    gotchas=["The output is inverted: it reads 0 when the stored bit is 1. The sketch checks for NOT D.", "Pin order is D, CLK, GND, Q, VCC (pin 2 clock, pin 4 output)."],
    inside="A D-type flip-flop followed by an inverter on the output.",
    sketch_name="test_74lvc1g80", sketch=sk_ff_inv("SN74LVC1G80 D flip-flop, inverted output", "Loads D and clocks it in; Q-bar on D4 must equal NOT D."),
    title="Clock a D flip-flop with inverted output", used_for="pin table (Pin Functions, DBV column), function table (positive edge, inverted output)")

# ---------------------------------------------------------------- dual parts (VSSOP-8 DCU; SOT-23-6 DBV)
add(cid="74lvc2g02", name="SN74LVC2G02 dual 2-input NOR gate (VSSOP-8, DCU)", pkg="VSSOP-8", pdf="sn74lvc2g02.pdf",
    label="SN74LVC2G02", label_size=0.28, pins=P(["1A", "1B", "2Y", "GND", "2A", "2B", "1Y", "VCC"]),
    wires=[("1A", "D2"), ("1B", "D3"), ("1Y", "D4"), ("2A", "D5"), ("2B", "D6"), ("2Y", "D7")],
    summary="Two independent 2-input NOR gates in an 8-pin package. Each output is HIGH only when both of its inputs are LOW.",
    specs=[["Function", "Y = NOT (A OR B), each gate"]],
    gotchas=["Pin order is 1A 1, 1B 2, 2Y 3, GND 4, 2A 5, 2B 6, 1Y 7, VCC 8. Output 2Y is pin 3, next to pin 4 (GND).", "Unused inputs must not float."],
    inside="Two CMOS NOR gates sharing the VCC and GND pins.",
    sketch_name="test_74lvc2g02", sketch=sk_gates("SN74LVC2G02 dual NOR", "Gate 1 uses D2, D3, D4; gate 2 uses D5, D6, D7.", "!(a || b)", [(2, 3, 4), (5, 6, 7)], notes="VCC on 3V3, GND on GND."),
    title="Test two NOR gates", used_for="pin table (Pin Functions, DCU column), function (Y = A + B)")

for cid, name, pdf, label, func, expr, summ, gots, od, sk, title, sp in [
    ("74lvc2g06", "SN74LVC2G06 dual inverter, open-drain outputs (SOT-23-6, DBV)", "sn74lvc2g06.pdf", "SN74LVC2G06", "open-drain inverter", "!a",
     "Two inverters with open-drain outputs in a 6-pin package. Each output pulls LOW when its input is HIGH and is high impedance when the input is LOW.",
     ["Open drain: each output needs a pull-up. The sketch uses the Uno's internal pull-up on 1Y and 2Y.", "Pin order is 1A 1, GND 2, 2A 3, 2Y 4, VCC 5, 1Y 6. The 1Y output is pin 6."], True,
     sk_gates1("SN74LVC2G06 open-drain inverters", "Gate 1 (D2 to D3) and gate 2 (D4 to D5).", "!a", [(2, 3), (4, 5)], notes="Y pins use the internal pull-up."),
     "Test two open-drain inverters", [["Output", "Open drain, VO 0 V to 5.5 V (datasheet Recommended Operating Conditions)"]]),
    ("74lvc2g07", "SN74LVC2G07 dual buffer, open-drain outputs (SOT-23-6, DBV)", "sn74lvc2g07.pdf", "SN74LVC2G07", "open-drain buffer", "a",
     "Two non-inverting buffers with open-drain outputs in a 6-pin package. Each output pulls LOW when its input is LOW and is released when its input is HIGH.",
     ["Open drain: the output only pulls LOW. Without a pull-up, a HIGH input leaves the output floating.", "Pin order is 1A 1, GND 2, 2A 3, 2Y 4, VCC 5, 1Y 6."], True,
     sk_gates1("SN74LVC2G07 open-drain buffers", "Gate 1 (D2 to D3) and gate 2 (D4 to D5).", "a", [(2, 3), (4, 5)], notes="Y pins use the internal pull-up."),
     "Test two open-drain buffers", [["Output", "Open drain, VO 0 V to 5.5 V (datasheet Recommended Operating Conditions)"]]),
    ("74lvc2g17", "SN74LVC2G17 dual Schmitt-trigger buffer (SOT-23-6, DBV)", "sn74lvc2g17.pdf", "SN74LVC2G17", "Schmitt-trigger buffer", "a",
     "Two non-inverting buffers with Schmitt-trigger inputs in a 6-pin package. The inputs have hysteresis, so slow or noisy edges come out clean.",
     ["Pin order is 1A 1, GND 2, 2A 3, 2Y 4, VCC 5, 1Y 6 (pin 2 is ground).", "The hysteresis makes the input accept slow edges; the output is not inverted."], False,
     sk_gates1("SN74LVC2G17 Schmitt buffers", "Gate 1 (D2 to D3) and gate 2 (D4 to D5).", "a", [(2, 3), (4, 5)], notes="VCC on 3V3, GND on GND."),
     "Test two Schmitt buffers", []),
    ("74lvc2g34", "SN74LVC2G34 dual buffer (SOT-23-6, DBV)", "sn74lvc2g34.pdf", "SN74LVC2G34", "buffer", "a",
     "Two non-inverting buffers in a 6-pin package. Each output follows its input.",
     ["Pin order is 1A 1, GND 2, 2A 3, 2Y 4, VCC 5, 1Y 6 (pin 2 is ground).", "The 2G34 is a buffer, not an inverter like the 2G04: the output has the same level as the input."], False,
     sk_gates1("SN74LVC2G34 buffers", "Gate 1 (D2 to D3) and gate 2 (D4 to D5).", "a", [(2, 3), (4, 5)], notes="VCC on 3V3, GND on GND."),
     "Test two buffers", []),
]:
    names = ["1A", "GND", "2A", "2Y", "VCC", "1Y"]
    kinds = {"1Y": "od", "2Y": "od"} if od else {}
    texts = {"1Y": "Open-drain output 1. Pulls LOW only; a pull-up holds it HIGH.", "2Y": "Open-drain output 2. Pulls LOW only; a pull-up holds it HIGH."} if od else {}
    add(cid=cid, name=name, pkg="SOT-23-6", pdf=pdf, label=label, label_size=0.3, pins=P(names, kinds=kinds, texts=texts),
        wires=[("1A", "D2"), ("1Y", "D3"), ("2A", "D4"), ("2Y", "D5")], summary=summ, specs=[["Logic family", "LVC (low-voltage CMOS)"], ["Function", func]] + sp,
        gotchas=gots, inside="Two CMOS " + func.split(" ")[-1] + " stages sharing VCC and GND.", sketch_name="test_" + cid, sketch=sk, title=title,
        used_for="pin table (Pin Functions, DBV column), function table, Recommended Operating Conditions (VCC, IOH, IOL)")

add(cid="74lvc2g66", name="SN74LVC2G66 dual bilateral analog switch (VSSOP-8, DCU)", pkg="VSSOP-8", pdf="sn74lvc2g66.pdf",
    label="SN74LVC2G66", label_size=0.28, vcc_wire="5V",
    pins=P(["1A", "1B", "2C", "GND", "2A", "2B", "1C", "VCC"], kinds={"1A": "an", "1B": "an", "2A": "an", "2B": "an", "2C": "in", "1C": "in"},
           texts={"1C": "Control for switch 1. HIGH turns it ON.", "2C": "Control for switch 2. HIGH turns it ON.", "1A": "Switch 1 terminal A (bidirectional).", "1B": "Switch 1 terminal B (bidirectional).", "2A": "Switch 2 terminal A (bidirectional).", "2B": "Switch 2 terminal B (bidirectional)."}),
    wires=[("1A", "D2"), ("1B", "D3"), ("1C", "D4"), ("2A", "D5"), ("2B", "D6"), ("2C", "D7")],
    summary="Two independent analog switches in an 8-pin package. Each control HIGH connects its A and B terminals.",
    specs=[["Switch I/O voltage", "0 V to VCC (datasheet Recommended Operating Conditions)"], ["Control", "active HIGH (L = OFF, H = ON)"]],
    gotchas=["Switch I/O is limited to 0 V to VCC. VCC is 5 V here so the Uno's 5 V signals fit.",
             "The controls are pin 7 (1C) and pin 3 (2C), not the pins next to the A and B terminals."],
    inside="Two CMOS transmission gates with their own control inverters.",
    sketch_name="test_74lvc2g66", sketch=sk_switch("SN74LVC2G66 analog switches", "Switch 1 (D2 to D3, control D4) is tested. Switch 2 is wired the same way on D5, D6, D7.",
                                                  notes="Switch 2 control (pin 3) is on D7; drive it HIGH as well."),
    title="Pass a signal through a switch", used_for="pin table (Pin Functions, DCU column), function table, Recommended Operating Conditions (VI/O 0 to VCC)")

add(cid="74lvc2g241", name="SN74LVC2G241 dual buffer and line driver, 3-state (VSSOP-8, DCU)", pkg="VSSOP-8", pdf="sn74lvc2g241.pdf",
    label="SN74LVC2G241", label_size=0.28,
    pins=P(["1OE", "1A", "2Y", "GND", "2A", "1Y", "2OE", "VCC"], texts={"1OE": "Output enable 1, active LOW. LOW enables 1Y; HIGH puts it in high impedance.", "2OE": "Output enable 2, active HIGH. HIGH enables 2Y; LOW puts it in high impedance."}),
    wires=[("1OE", "GND_2", True), ("1A", "D2"), ("1Y", "D3"), ("2A", "D4"), ("2Y", "D5"), ("2OE", "3V3", True)],
    summary="Two buffers with 3-state outputs in an 8-pin package. The two output enables have opposite polarity: 1OE is active LOW, 2OE is active HIGH.",
    specs=[["Function", "Y = A when enabled"], ["Output enable", "1OE active LOW, 2OE active HIGH"]],
    gotchas=["The two enables differ: 1OE (pin 1) is active LOW and 2OE (pin 7) is active HIGH. Tie 1OE to GND and 2OE to VCC to enable both.",
             "Pin order is 1OE 1, 1A 2, 2Y 3, GND 4, 2A 5, 1Y 6, 2OE 7, VCC 8. Output 1Y is pin 6."],
    inside="Two buffer stages, each with a 3-state output enable.",
    sketch_name="test_74lvc2g241", sketch=sk_gates1("SN74LVC2G241 dual buffer", "Buffer 1 (D2 to D3) and buffer 2 (D4 to D5). Both are enabled by the wiring.", "a", [(2, 3), (4, 5)],
                                                    notes="1OE is tied to GND (enabled) and 2OE to 3V3 (enabled)."),
    title="Test two buffers", used_for="pin table (Pin Functions, DCU column), function table, Recommended Operating Conditions (VCC)")

# ---------------------------------------------------------------- triple parts (VSSOP-8 DCU)
for cid, name, pdf, label, summ, sk_title, expr, gots in [
    ("74lvc3g17", "SN74LVC3G17 triple Schmitt-trigger buffer (VSSOP-8, DCU)", "sn74lvc3g17.pdf", "SN74LVC3G17",
     "Three non-inverting buffers with Schmitt-trigger inputs in an 8-pin package. The inputs have hysteresis.",
     "SN74LVC3G17 Schmitt buffers", "a",
     ["The outputs are on pins 2, 5 and 7 (3Y, 2Y, 1Y); the inputs are on pins 1, 3 and 6 (1A, 2A, 3A). The outputs are not next to their inputs.", "Pin 4 is GND and pin 8 is VCC."]),
    ("74lvc3g34", "SN74LVC3G34 triple buffer (VSSOP-8, DCU)", "sn74lvc3g34.pdf", "SN74LVC3G34",
     "Three non-inverting buffers in an 8-pin package. Each output follows its input.",
     "SN74LVC3G34 buffers", "a",
     ["The outputs are on pins 2, 5 and 7 (3Y, 2Y, 1Y); the inputs are on pins 1, 3 and 6 (1A, 2A, 3A).", "Pin 4 is GND and pin 8 is VCC. This is the same pin order as the 3G17 Schmitt buffer."]),
]:
    names = ["1A", "3Y", "2A", "GND", "2Y", "3A", "1Y", "VCC"]
    sk = sk_gates1(sk_title, "Buffer 1 (D2 to D3), buffer 2 (D4 to D5), buffer 3 (D6 to D7).", expr, [(2, 3), (4, 5), (6, 7)], notes="VCC on 3V3, GND on GND.")
    add(cid=cid, name=name, pkg="VSSOP-8", pdf=pdf, label=label, label_size=0.28, pins=P(names),
        wires=[("1A", "D2"), ("1Y", "D3"), ("2A", "D4"), ("2Y", "D5"), ("3A", "D6"), ("3Y", "D7")], summary=summ,
        specs=[["Logic family", "LVC (low-voltage CMOS)"], ["Function", "Y = A, three channels"]], gotchas=gots,
        inside="Three CMOS buffer stages sharing VCC and GND.", sketch_name="test_" + cid, sketch=sk, title="Test three buffers",
        used_for="pin table (Pin Functions, DCU column), function (Y = A), Recommended Operating Conditions (VCC)")


# ---------------------------------------------------------------- emit
if __name__ == "__main__":
    for c in PARTS:
        make_x(c)
    print("emitted", len(PARTS))
