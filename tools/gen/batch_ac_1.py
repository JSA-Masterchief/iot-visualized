"""Batch ac_1 (ti-ac): 74AC and 74ACT logic in DIP packages, 36 parts (18 functions, AC and ACT each).

Sources: TI datasheets from https://www.ti.com/lit/ds/symlink/<name>.pdf, downloaded and read. Pin numbers and names
come from each datasheet's pin table (NO. / NAME rows), checked against the rendered top-view drawing. Supply ranges
come from the recommended operating conditions (SN54/SN74 parts) or the features list (CD54/CD74 parts). Input levels
for the SN parts come from the recommended operating conditions table. Behaviour comes from the function tables.

Families:
  SN74AC...   2 V to 6 V supply, CMOS input levels (VIH min 3.15 V and VIL max 1.35 V at VCC 4.5 V).
  SN74ACT...  4.5 V to 5.5 V supply, TTL input levels (VIH min 2 V, VIL max 0.8 V).
  CD74AC...   1.5 V to 5.5 V supply (features list), noise immunity balanced at 30% of VCC.
  CD74ACT...  4.5 V to 5.5 V supply, TTL-voltage compatible inputs.

Left out (see the report): 74AC/ACT109 (the ACT109 drawing's 2Q / 2Q-bar labels disagree with the AC109 pin table),
and the other numbers on the target list that were not reached this round.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm rows) via dip_build.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

PARTS = []

TI = "https://www.ti.com/lit/ds/symlink/"
SUP = {
    ("SN", "AC"): (2.0, 6.0),
    ("SN", "ACT"): (4.5, 5.5),
    ("CD", "AC"): (1.5, 5.5),
    ("CD", "ACT"): (4.5, 5.5),
}
# (gotcha about the family, value for the 'Input levels' spec row)
FAMILY = {
    ("SN", "AC"): ("AC family: CMOS-level inputs on a 2 V to 6 V supply. At VCC 4.5 V the input high threshold is 3.15 V "
                   "minimum (datasheet 4.2), so a 3.3 V output is not a reliable high. The 5 V Uno is fine.",
                   "VIH min 3.15 V and VIL max 1.35 V at VCC 4.5 V (datasheet recommended conditions)"),
    ("SN", "ACT"): ("ACT family: TTL-compatible inputs (VIH min 2 V, VIL max 0.8 V, datasheet 4.2) on a 4.5 V to 5.5 V "
                    "supply. It shares a 5 V TTL bus, but it cannot run from 3.3 V; the AC version can.",
                    "TTL levels: VIH min 2 V, VIL max 0.8 V (datasheet recommended conditions)"),
    ("CD", "AC"): ("AC types run from 1.5 V to 5.5 V (datasheet features). Noise immunity is balanced at 30% of VCC, so the "
                   "input thresholds move with the supply. Run it from 5 V when it talks to a 5 V Uno.",
                   "CMOS levels, noise immunity balanced at 30% of VCC (datasheet features)"),
    ("CD", "ACT"): ("ACT types are TTL-voltage compatible and need 4.5 V to 5.5 V (datasheet features). Do not run them "
                    "from a 3.3 V supply.",
                    "TTL-voltage compatible (datasheet features)"),
}


def W(pin_id, board_pin, tie=False):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


def build_pins(spec, src, fam):
    lo, hi = SUP[(src, fam)]
    out = []
    for n, (pid, name, kind, text) in enumerate(spec, start=1):
        tags = [f"pin {n}"]
        if kind == "vcc":
            p = pin(pid, name, "power", f"Positive supply, {lo:g} V to {hi:g} V. Put a 100 nF capacitor between this pin "
                    "and GND, close to the chip.", tags, accepts=[lo, hi])
        elif kind == "gnd":
            p = pin(pid, name, "gnd", "Ground.", tags)
        elif kind == "in":
            extra = {}
            if (src, fam) == ("SN", "AC"):
                extra = {"min_high_v": 3.15}
            elif (src, fam) == ("SN", "ACT"):
                extra = {"min_high_v": 2.0}
            p = pin(pid, name, "sig_in", text, tags, **extra)
        elif kind == "out":
            p = pin(pid, name, "sig_out", text, tags, drives_v="vcc")
        elif kind == "io":
            p = pin(pid, name, "io", text, tags, drives_v="vcc")
        elif kind == "nc":
            p = pin(pid, name, "nc", text or "No connection. Leave it open.", tags)
        else:
            raise ValueError(kind)
        out.append(p)
    return out


def part_dict(c):
    spec = c["spec"]
    n = len(spec)
    src, fam = c["src"], c["fam"]
    lo, hi = SUP[(src, fam)]
    fam_gotcha, fam_levels = FAMILY[(src, fam)]
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    pins = build_pins(spec, src, fam)
    specs = ([["Supply", f"{lo:g} V to {hi:g} V"], ["Logic family", c["family_name"]], ["Input levels", fam_levels]]
             + c["specs"] + [["Package", f"DIP-{n}"]])
    data = dict(
        name=c["name"], category="ic", summary=c["summary"], interfaces=["Logic"], camera=[14, 26, 30],
        specs=specs, pins=pins, parts=dip_parts(c["inside"]),
        gotchas=[fam_gotcha] + c["gotchas"],
        model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. Pin numbers and names "
                     f"follow the {c['sub']} datasheet's pin table. {c.get('notes', '')} Body length and width are derived "
                     "from the pitch; body height, lead shape and the marking text are approximate.").strip(),
        sources=[S(c["label"] + " datasheet (PDF)", TI + c["pdf"], c["used_for"]),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=c["title"], fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    wiring = [W("VCC", "5V"), W("GND", "GND_1")]
    for pid, bp in c["used"]:
        wiring.append(W(pid, bp))
    for pid, lvl in c.get("ties", []):
        wiring.append(W(pid, "5V" if lvl == "H" else "GND_2", tie=True))
    data["wiring"] = wiring
    return data


def emit_part(c):
    data = part_dict(c)
    n = len(c["spec"])
    ids = [s[0] for s in c["spec"]]
    emit(c["cid"], dip_build(f"{c['name']}, DIP-{n}.", ids, c["label"], c["sub"]), data, c["sketch_name"], c["sketch"])


def tok(uno):
    """Uno board pin name -> C token: 'D5' -> '5', 'A0' stays 'A0'."""
    return uno[1:] if uno.startswith("D") else uno


def base(cid, src, fam, label, sub, pdf, family_name, name, summary, inside, spec, specs, gotchas, used, ties, title,
         sketch_name, sketch, used_for, notes=""):
    return dict(cid=cid, src=src, fam=fam, label=label, sub=sub, pdf=pdf, family_name=family_name, name=name,
                summary=summary, inside=inside, spec=spec, specs=specs, gotchas=gotchas, used=used, ties=ties,
                title=title, sketch_name=sketch_name, sketch=sketch, used_for=used_for, notes=notes)


def fam_tag(fam):
    return "74AC" if fam == "AC" else "74ACT"


def fam_id(fam):
    return "ac" if fam == "AC" else "act"


# ---------------------------------------------------------------- 2-input gates and inverters
NAND_SPEC = [  # SN74xx00 / 08 / 32 / 86 layout: 1A 1B 1Y 2A 2B 2Y GND 3Y 3A 3B 4Y 4A 4B VCC
    ("A1", "1A", "in", "Gate 1, input A."), ("B1", "1B", "in", "Gate 1, input B."),
    ("Y1", "1Y", "out", "Gate 1, output."), ("A2", "2A", "in", "Gate 2, input A."),
    ("B2", "2B", "in", "Gate 2, input B."), ("Y2", "2Y", "out", "Gate 2, output."),
    ("GND", "GND", "gnd", ""), ("Y3", "3Y", "out", "Gate 3, output."),
    ("A3", "3A", "in", "Gate 3, input A."), ("B3", "3B", "in", "Gate 3, input B."),
    ("Y4", "4Y", "out", "Gate 4, output."), ("A4", "4A", "in", "Gate 4, input A."),
    ("B4", "4B", "in", "Gate 4, input B."), ("VCC", "VCC", "vcc", ""),
]
NOR_CD_SPEC = [  # CD74AC02 / CD74ACT02 layout: 1Y 1A 1B 2Y 2A 2B GND 3A 3B 3Y 4A 4B 4Y VCC
    ("Y1", "1Y", "out", "Gate 1, output."), ("A1", "1A", "in", "Gate 1, input A."),
    ("B1", "1B", "in", "Gate 1, input B."), ("Y2", "2Y", "out", "Gate 2, output."),
    ("A2", "2A", "in", "Gate 2, input A."), ("B2", "2B", "in", "Gate 2, input B."),
    ("GND", "GND", "gnd", ""), ("A3", "3A", "in", "Gate 3, input A."),
    ("B3", "3B", "in", "Gate 3, input B."), ("Y3", "3Y", "out", "Gate 3, output."),
    ("A4", "4A", "in", "Gate 4, input A."), ("B4", "4B", "in", "Gate 4, input B."),
    ("Y4", "4Y", "out", "Gate 4, output."), ("VCC", "VCC", "vcc", ""),
]
INV_SPEC = [  # hex inverter layout: 1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC
    ("A1", "1A", "in", "Inverter 1, input."), ("Y1", "1Y", "out", "Inverter 1, output (NOT of 1A)."),
    ("A2", "2A", "in", "Inverter 2, input."), ("Y2", "2Y", "out", "Inverter 2, output (NOT of 2A)."),
    ("A3", "3A", "in", "Inverter 3, input."), ("Y3", "3Y", "out", "Inverter 3, output (NOT of 3A)."),
    ("GND", "GND", "gnd", ""),
    ("Y4", "4Y", "out", "Inverter 4, output (NOT of 4A)."), ("A4", "4A", "in", "Inverter 4, input."),
    ("Y5", "5Y", "out", "Inverter 5, output (NOT of 5A)."), ("A5", "5A", "in", "Inverter 5, input."),
    ("Y6", "6Y", "out", "Inverter 6, output (NOT of 6A)."), ("A6", "6A", "in", "Inverter 6, input."),
    ("VCC", "VCC", "vcc", ""),
]
# Uno wiring by function-pin name (same names in both 2-input layouts)
WIRE2 = {"A1": "D2", "B1": "D3", "Y1": "D4", "A2": "D5", "B2": "D6", "Y2": "D7",
         "A3": "D8", "B3": "D9", "Y3": "D10", "A4": "D11", "B4": "D12", "Y4": "D13"}
WIREINV = {"A1": "D2", "Y1": "D3", "A2": "D4", "Y2": "D5", "A3": "D6", "Y3": "D7",
           "A4": "D8", "Y4": "D9", "A5": "D10", "Y5": "D11", "A6": "D12", "Y6": "D13"}


def gate2_sketch(title, expr, lab, what):
    rows = [("A1", "B1", "Y1"), ("A2", "B2", "Y2"), ("A3", "B3", "Y3"), ("A4", "B4", "Y4")]
    a = ", ".join(tok(WIRE2[r[0]]) for r in rows)
    b = ", ".join(tok(WIRE2[r[1]]) for r in rows)
    y = ", ".join(tok(WIRE2[r[2]]) for r in rows)
    return (f"""
// {title}
// {lab}: four independent {what} gates. Gate k: inputs on A_PIN[k] and B_PIN[k], output on Y_PIN[k].
// Every loop tests all four input combinations on all gates at once and checks each output.
const int NG = 4;
const int A_PIN[NG] = {{{a}}};
const int B_PIN[NG] = {{{b}}};
const int Y_PIN[NG] = {{{y}}};

int expected(int a, int b) {{
  return {expr};
}}

void setup() {{
  for (int k = 0; k < NG; k++) {{
    pinMode(A_PIN[k], OUTPUT);
    pinMode(B_PIN[k], OUTPUT);
    pinMode(Y_PIN[k], INPUT);
  }}
  Serial.begin(9600);
}}

void loop() {{
  for (int p = 0; p < 4; p++) {{
    int a = p & 1;
    int b = (p >> 1) & 1;
    for (int k = 0; k < NG; k++) {{
      digitalWrite(A_PIN[k], a);
      digitalWrite(B_PIN[k], b);
    }}
    delay(5);
    for (int k = 0; k < NG; k++) {{
      int y = digitalRead(Y_PIN[k]);
      Serial.print("gate ");
      Serial.print(k + 1);
      Serial.print("  A=");
      Serial.print(a);
      Serial.print("  B=");
      Serial.print(b);
      Serial.print("  Y=");
      Serial.print(y);
      Serial.println(y == expected(a, b) ? "  ok" : "  MISMATCH");
    }}
  }}
  Serial.println("---");
  delay(3000);
}}
""").lstrip()


def inv_sketch(title, lab):
    pairs = [("A1", "Y1"), ("A2", "Y2"), ("A3", "Y3"), ("A4", "Y4"), ("A5", "Y5"), ("A6", "Y6")]
    a = ", ".join(tok(WIREINV[p[0]]) for p in pairs)
    y = ", ".join(tok(WIREINV[p[1]]) for p in pairs)
    return (f"""
// {title}
// {lab}: six independent inverters. Inverter k: input on A_PIN[k], output on Y_PIN[k].
const int NG = 6;
const int A_PIN[NG] = {{{a}}};
const int Y_PIN[NG] = {{{y}}};

void setup() {{
  for (int k = 0; k < NG; k++) {{
    pinMode(A_PIN[k], OUTPUT);
    pinMode(Y_PIN[k], INPUT);
  }}
  Serial.begin(9600);
}}

void loop() {{
  for (int a = 0; a < 2; a++) {{
    for (int k = 0; k < NG; k++) {{
      digitalWrite(A_PIN[k], a);
    }}
    delay(5);
    for (int k = 0; k < NG; k++) {{
      int y = digitalRead(Y_PIN[k]);
      Serial.print("inverter ");
      Serial.print(k + 1);
      Serial.print("  A=");
      Serial.print(a);
      Serial.print("  Y=");
      Serial.print(y);
      Serial.println(y == !a ? "  ok" : "  MISMATCH");
    }}
  }}
  Serial.println("---");
  delay(3000);
}}
""").lstrip()


GATE_DEF = {
    # num: (kind, description, expr, summary tail, gotchas for the part)
    "00": ("nand", "Quad 2-input NAND gate.", "!(a && b)",
           ["Unused inputs must go to VCC or GND (datasheet 4.2, note 1). A floating NAND input is a bad input.",
            "The output is HIGH whenever either input is LOW. Read the function table before you test."]),
    "02": ("nor", "Quad 2-input NOR gate.", "!(a || b)",
           ["The pin order differs from the 74xx00 NAND: pin 1 is 1Y and pin 2 is 1A. The wiring follows the CD74 pin table.",
            "The output is HIGH only when both inputs are LOW. Any HIGH input forces it LOW."]),
    "08": ("and", "Quad 2-input AND gate.", "(a && b)",
           ["The output is HIGH only when both inputs are HIGH. Tie a spare input to VCC, not to a floating pin.",
            "An AND gate can gate a signal with an enable: keep the enable steady while the data changes."]),
    "32": ("or", "Quad 2-input OR gate.", "(a || b)",
           ["The output is HIGH when either input is HIGH. Unused inputs must be tied, not left open.",
            "The output stays HIGH while either input is HIGH, so a stuck-HIGH input holds the output HIGH whatever the other input does."]),
    "86": ("xor", "Quad 2-input exclusive-OR gate.", "(a != b)",
           ["The output is HIGH when the inputs differ. With one input HIGH the gate inverts the other input.",
            "With both inputs tied together the output is always LOW, which is a useful check on a wiring mistake."]),
}

GATE_NUMS = ["00", "02", "08", "32", "86"]
for num in GATE_NUMS:
    kind, desc, expr, gots = GATE_DEF[num]
    for src, fam in ((("SN", "AC"), ("SN", "ACT")) if num != "02" else (("CD", "AC"), ("CD", "ACT"))):
        lab = (f"SN{fam_tag(fam)}{num}" if src == "SN" else f"CD{fam_tag(fam)}{num}")
        spec = NOR_CD_SPEC if num == "02" else NAND_SPEC
        used = [(p, WIRE2[p]) for p in ("A1", "B1", "Y1", "A2", "B2", "Y2", "A3", "B3", "Y3", "A4", "B4", "Y4")]
        # pin ids in the spec match the wire names, so 'used' is the same list
        sketch = gate2_sketch(f"{lab}: {desc}", expr, lab, kind)
        datasheet = f"{'SN' if src == 'SN' else 'CD'} {fam_tag(fam)}{num}"
        PARTS.append(base(
            cid=f"74{fam_id(fam)}{num}", src=src, fam=fam, label=lab, sub=f"TI {lab}",
            pdf=f"{lab.lower()}.pdf",
            family_name=f"{fam_tag(fam)} quad 2-input {kind.upper()} gate" if num != "02" else f"{fam_tag(fam)} quad 2-input NOR gate",
            name=f"{lab} quad 2-input {kind.upper()} gate",
            summary=f"Four 2-input {kind.upper()} gates. {'Output is ' + {'nand': 'NOT (A AND B)', 'nor': 'NOT (A OR B)', 'and': 'A AND B', 'or': 'A OR B', 'xor': 'A XOR B'}[kind]} on each gate.",
            inside=f"Four independent 2-input {kind.upper()} gates. Each gate's truth table is in the datasheet's function table.",
            spec=spec, specs=[["Gates", f"4 x 2-input {kind.upper()}"]], gotchas=gots, used=used, ties=[],
            title=f"Check every {kind.upper()} gate", sketch_name=f"gate_{num}_{fam.lower()}", sketch=sketch,
            used_for="pin table (NO. / NAME rows), function table",
        ))

# hex inverters (04 and 14, SN parts only)
for num, kind, lab_word in (("04", "inv", "Hex inverter"), ("14", "schmitt", "Hex Schmitt-trigger inverter")):
    for fam in ("AC", "ACT"):
        lab = f"SN{fam_tag(fam)}{num}"
        used = [(p, WIREINV[p]) for p in ("A1", "Y1", "A2", "Y2", "A3", "Y3", "A4", "Y4", "A5", "Y5", "A6", "Y6")]
        if kind == "inv":
            gots = ["Each inverter is one gate with one input. An unconnected input floats and draws supply current; "
                    "tie spares to GND or VCC.",
                    "Two inverters in a row give a non-inverted copy, but each stage adds a propagation delay."]
            summ = "Six inverters. Each output is the NOT of its input."
        else:
            gots = ["Schmitt inputs have hysteresis: the output switches at a higher input level going up than going down, "
                    "so a slow or noisy edge still gives a clean output edge.",
                    "The sketch checks logic levels only. It does not measure the switching thresholds; read the datasheet's "
                    "threshold table before you design around them."]
            summ = "Six Schmitt-trigger inverters. Each output is the NOT of its input, with hysteresis on the input."
        PARTS.append(base(
            cid=f"74{fam_id(fam)}{num}", src="SN", fam=fam, label=lab, sub=f"TI {lab}", pdf=f"{lab.lower()}.pdf",
            family_name=f"{fam_tag(fam)} {lab_word.lower()}", name=f"{lab} {lab_word.lower()}",
            summary=summ, inside=f"Six {'inverters' if kind == 'inv' else 'Schmitt-trigger inverters'}, each with one input and one output.",
            spec=INV_SPEC, specs=[["Gates", "6 x inverter"]], gotchas=gots, used=used, ties=[],
            title=f"Check every inverter", sketch_name=f"inv_{num}_{fam.lower()}",
            sketch=inv_sketch(f"{lab}: {lab_word.lower()}", lab),
            used_for="pin table (NO. / NAME rows), function table",
        ))

# ---------------------------------------------------------------- dual D flip-flop (74AC74 / 74ACT74)
FF_SPEC = [
    ("CLR1", "1 CLR (clear, active low)", "in", "Channel 1 clear, active LOW. Tied HIGH (inactive) in this wiring."),
    ("D1", "1D", "in", "Channel 1 data input. Captured on the rising edge of 1CLK."),
    ("CLK1", "1CLK", "in", "Channel 1 clock. Positive-edge triggered."),
    ("PRE1", "1 PRE (preset, active low)", "in", "Channel 1 preset, active LOW. Tied HIGH (inactive) in this wiring."),
    ("Q1", "1Q", "out", "Channel 1 output."),
    ("QN1", "1 Q-bar", "out", "Channel 1 inverted output. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("QN2", "2 Q-bar", "out", "Channel 2 inverted output. Not wired."),
    ("Q2", "2Q", "out", "Channel 2 output. Not wired."),
    ("PRE2", "2 PRE (preset, active low)", "in", "Channel 2 preset. Tied HIGH."),
    ("CLK2", "2CLK", "in", "Channel 2 clock. Tied LOW."),
    ("D2", "2D", "in", "Channel 2 data. Tied LOW."),
    ("CLR2", "2 CLR (clear, active low)", "in", "Channel 2 clear. Tied HIGH."),
    ("VCC", "VCC", "vcc", ""),
]
FF_SKETCH = """
// {title}
// Channel 1 only: D on D2, clock on D3, Q on D4. Clear and preset are tied high (inactive); channel 2 is tied off.
// Each step sets D, gives one rising clock edge, and reads Q.
const int D_PIN = 2;
const int CLK_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(D_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  int pattern[6] = {1, 0, 0, 1, 1, 0};
  for (int i = 0; i < 6; i++) {
    digitalWrite(D_PIN, pattern[i]);
    delay(2);
    digitalWrite(CLK_PIN, HIGH);   // rising edge captures D
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("D=");
    Serial.print(pattern[i]);
    Serial.print("  Q after clock=");
    Serial.println(digitalRead(Q_PIN));
  }
  Serial.println("---");
  delay(3000);
}
"""
for fam in ("AC", "ACT"):
    lab = f"SN{fam_tag(fam)}74"
    PARTS.append(base(
        cid=f"74{fam_id(fam)}74", src="SN", fam=fam, label=lab, sub=f"TI {lab}", pdf=f"{lab.lower()}.pdf",
        family_name=f"{fam_tag(fam)} dual D-type flip-flop", name=f"{lab} dual D flip-flop with clear and preset",
        summary=f"Two D flip-flops with active-LOW clear and preset. Q follows D on each rising clock edge.",
        inside="Two D-type flip-flops, each with an active-LOW clear, an active-LOW preset and complementary Q outputs.",
        spec=FF_SPEC, specs=[["Clock", "Positive edge"], ["Clear and preset", "Active LOW, asynchronous"]],
        gotchas=["Clear and preset are active LOW. Tie them HIGH when unused; a floating input can hold the flip-flop in reset or preset.",
                 "Q changes only on the rising edge of CLK. A change on D between edges does not reach Q."],
        used=[("D1", "D2"), ("CLK1", "D3"), ("Q1", "D4")],
        ties=[("CLR1", "H"), ("PRE1", "H"), ("CLR2", "H"), ("PRE2", "H"), ("CLK2", "L"), ("D2", "L")],
        title="Clock one bit into a D flip-flop", sketch_name=f"ff_{fam.lower()}",
        sketch=FF_SKETCH.replace("{title}", f"{lab} dual D flip-flop, channel 1"),
        used_for="pin table (NO. / NAME rows), function table",
        notes="The SN74AC74 and SN74ACT74 datasheets use the same pin table.",
    ))


# ---------------------------------------------------------------- MSI parts: decoders, muxes, counters, buffers, latches
def sk(title, body):
    return f"// {title}\n" + body.lstrip("\n")


SK138 = sk("CD74AC138 / CD74ACT138: 3-to-8 line decoder", r"""
// G1 tied HIGH and G2A, G2B tied LOW (enabled). Address A on D2 (least significant bit), B on D3, C on D4.
// Outputs Y0..Y7 are on D5..D12 and are active LOW, so exactly one output should be LOW.
const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN = 4;
const int Y_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  for (int k = 0; k < 8; k++) {
    pinMode(Y_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    digitalWrite(C_PIN, (n >> 2) & 1);
    delay(5);
    int lows = 0;
    int which = -1;
    for (int k = 0; k < 8; k++) {
      if (digitalRead(Y_PIN[k]) == LOW) {
        lows++;
        which = k;
      }
    }
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  active output Y");
    Serial.print(which);
    Serial.println((lows == 1 && which == n) ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")

SK139 = sk("CD74AC139 / SN74ACT139: dual 2-to-4 decoder, channel 1 used", r"""
// 1G (pin 1) on D2 is active LOW and is held LOW here (enabled). Address bit A (pin 2, least significant) on D3,
// address bit B (pin 3, most significant) on D4. Outputs 1Y0..1Y3 on D5..D8, active LOW.
// Channel 2 is tied off (2G HIGH, its address inputs LOW).
const int G_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN[4] = {5, 6, 7, 8};

void setup() {
  pinMode(G_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  for (int k = 0; k < 4; k++) {
    pinMode(Y_PIN[k], INPUT);
  }
  digitalWrite(G_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 4; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    delay(5);
    int lows = 0;
    int which = -1;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(Y_PIN[k]) == LOW) {
        lows++;
        which = k;
      }
    }
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  active output 1Y");
    Serial.print(which);
    Serial.println((lows == 1 && which == n) ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")

SK151 = sk("CD74AC151 / CD74ACT151: 8-to-1 data selector", r"""
// Data inputs D0..D7 on D2..D9. Select A (least significant), B, C (most significant) on D10, D11, D12.
// Output Y on D13. The strobe G is tied LOW (enabled). W, the inverted output, is not wired.
const int D_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int A_PIN = 10;
const int B_PIN = 11;
const int C_PIN = 12;
const int Y_PIN = 13;
const int PATTERN = 0xB2;   // bit k is the level on data input Dk

void setup() {
  for (int k = 0; k < 8; k++) {
    pinMode(D_PIN[k], OUTPUT);
  }
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int k = 0; k < 8; k++) {
    digitalWrite(D_PIN[k], (PATTERN >> k) & 1);
  }
  for (int n = 0; n < 8; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    digitalWrite(C_PIN, (n >> 2) & 1);
    delay(5);
    int y = digitalRead(Y_PIN);
    int want = (PATTERN >> n) & 1;
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  Y=");
    Serial.print(y);
    Serial.println(y == want ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")

SK153 = sk("CD74AC153 / SN74ACT153: dual 4-to-1 data selector, channel 1 used", r"""
// Shared selects: A (least significant) on D2, B (most significant) on D3.
// Channel 1 data C0..C3 on D4..D7 (C0 on D4). Output 1Y on D8. Channel 2 is disabled (2G HIGH) and its data is tied LOW.
const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN[4] = {4, 5, 6, 7};
const int Y_PIN = 8;
const int PATTERN = 0x9;    // bit k is the level on data input C_k

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  for (int k = 0; k < 4; k++) {
    pinMode(C_PIN[k], OUTPUT);
  }
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int k = 0; k < 4; k++) {
    digitalWrite(C_PIN[k], (PATTERN >> k) & 1);
  }
  for (int n = 0; n < 4; n++) {
    digitalWrite(A_PIN, n & 1);
    digitalWrite(B_PIN, (n >> 1) & 1);
    delay(5);
    int y = digitalRead(Y_PIN);
    int want = (PATTERN >> n) & 1;
    Serial.print("select ");
    Serial.print(n);
    Serial.print("  1Y=");
    Serial.print(y);
    Serial.println(y == want ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")

SK161 = sk("CD74AC161 / CD74ACT161: 4-bit synchronous binary counter", r"""
// Clock on D2. Outputs QA..QD on D3..D6 (QA is the least significant bit). CLR on D7, active LOW.
// Parallel data A..D are tied LOW, LOAD, ENP and ENT are tied HIGH, so the counter counts on each rising clock edge.
const int CLK_PIN = 2;
const int Q_PIN[4] = {3, 4, 5, 6};
const int CLR_PIN = 7;

int readCount() {
  int v = 0;
  for (int k = 0; k < 4; k++) {
    if (digitalRead(Q_PIN[k]) == HIGH) {
      v |= (1 << k);
    }
  }
  return v;
}

void pulseClock() {
  digitalWrite(CLK_PIN, HIGH);
  delay(2);
  digitalWrite(CLK_PIN, LOW);
  delay(2);
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(CLR_PIN, OUTPUT);
  digitalWrite(CLR_PIN, HIGH);
  for (int k = 0; k < 4; k++) {
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLR_PIN, LOW);     // asynchronous clear
  delay(2);
  digitalWrite(CLR_PIN, HIGH);
  delay(2);
  Serial.print("clear  count=");
  Serial.println(readCount());
  for (int i = 1; i <= 18; i++) {
    pulseClock();
    int c = readCount();
    Serial.print("pulse ");
    Serial.print(i);
    Serial.print("  count=");
    Serial.print(c);
    Serial.println(c == i % 16 ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")

SK164 = sk("CD74AC164 / CD74ACT164: 8-bit serial-in parallel-out shift register", r"""
// Serial data on D2 (gated input A; input B is tied HIGH). Clock on D3. Clear, active LOW, on D4.
// Outputs QA..QH on D5..D12. A byte shifted in MSB first appears on QH..QA with bit 0 on QA.
const int SER_PIN = 2;
const int CLK_PIN = 3;
const int CLR_PIN = 4;
const int Q_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void pulseClock() {
  digitalWrite(CLK_PIN, HIGH);
  delay(2);
  digitalWrite(CLK_PIN, LOW);
  delay(2);
}

void setup() {
  pinMode(SER_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(CLR_PIN, OUTPUT);
  digitalWrite(CLR_PIN, HIGH);
  for (int k = 0; k < 8; k++) {
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLR_PIN, LOW);
  delay(2);
  digitalWrite(CLR_PIN, HIGH);
  delay(2);
  int value = 0xA5;
  for (int i = 7; i >= 0; i--) {
    digitalWrite(SER_PIN, (value >> i) & 1);
    pulseClock();
  }
  int got = 0;
  for (int k = 0; k < 8; k++) {
    if (digitalRead(Q_PIN[k]) == HIGH) {
      got |= (1 << k);
    }
  }
  Serial.print("sent 0x");
  Serial.print(value, HEX);
  Serial.print("  read 0x");
  Serial.print(got, HEX);
  Serial.println(got == value ? "  ok" : "  MISMATCH");
  Serial.println("---");
  delay(3000);
}
""")

SK244 = sk("SN74AC244 / SN74ACT244: octal buffer, bank 1 used", r"""
// Bank 1: inputs 1A1..1A4 on D2..D5, outputs 1Y1..1Y4 on D6..D9. 1OE is tied LOW (enabled).
// Bank 2 is disabled: 2OE tied HIGH, its inputs tied LOW, its outputs not wired.
const int A_PIN[4] = {2, 3, 4, 5};
const int Y_PIN[4] = {6, 7, 8, 9};

void setup() {
  for (int k = 0; k < 4; k++) {
    pinMode(A_PIN[k], OUTPUT);
    pinMode(Y_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int p = 0; p < 16; p++) {
    for (int k = 0; k < 4; k++) {
      digitalWrite(A_PIN[k], (p >> k) & 1);
    }
    delay(2);
    int y = 0;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(Y_PIN[k]) == HIGH) {
        y |= (1 << k);
      }
    }
    Serial.print("in 0x");
    Serial.print(p, HEX);
    Serial.print("  out 0x");
    Serial.print(y, HEX);
    Serial.println(y == p ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")

SK245 = sk("SN74AC245 / SN74ACT245: octal bus transceiver, A to B direction", r"""
// DIR tied HIGH: A bus drives B bus. OE tied LOW (enabled). A1..A4 are written from D2..D5 and
// B1..B4 are read on A0..A3. A5..A8 are inputs in this direction and are tied LOW.
const int A_PIN[4] = {2, 3, 4, 5};
const int B_PIN[4] = {A0, A1, A2, A3};

void setup() {
  for (int k = 0; k < 4; k++) {
    pinMode(A_PIN[k], OUTPUT);
    pinMode(B_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int p = 0; p < 16; p++) {
    for (int k = 0; k < 4; k++) {
      digitalWrite(A_PIN[k], (p >> k) & 1);
    }
    delay(2);
    int b = 0;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(B_PIN[k]) == HIGH) {
        b |= (1 << k);
      }
    }
    Serial.print("A 0x");
    Serial.print(p, HEX);
    Serial.print("  B 0x");
    Serial.print(b, HEX);
    Serial.println(b == p ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")

SK373 = sk("SN74AC373 / SN74ACT373: octal transparent latch, four latches used", r"""
// Latch enable LE on D2. Data 1D..4D on D3..D6. Outputs 1Q..4Q on D7..D10. OE tied LOW (enabled).
// LE HIGH: outputs follow D. LE LOW: outputs hold the value present when LE fell.
const int LE_PIN = 2;
const int D_PIN[4] = {3, 4, 5, 6};
const int Q_PIN[4] = {7, 8, 9, 10};

void writeD(int v) {
  for (int k = 0; k < 4; k++) {
    digitalWrite(D_PIN[k], (v >> k) & 1);
  }
}

int readQ() {
  int v = 0;
  for (int k = 0; k < 4; k++) {
    if (digitalRead(Q_PIN[k]) == HIGH) {
      v |= (1 << k);
    }
  }
  return v;
}

void setup() {
  pinMode(LE_PIN, OUTPUT);
  for (int k = 0; k < 4; k++) {
    pinMode(D_PIN[k], OUTPUT);
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LE_PIN, HIGH);          // transparent
  writeD(0x5);
  delay(5);
  Serial.print("LE high, D=0x5, Q=0x");
  Serial.println(readQ(), HEX);
  digitalWrite(LE_PIN, LOW);           // latch
  delay(2);
  writeD(0xC);
  delay(5);
  Serial.print("LE low,  D=0xC, Q=0x");
  Serial.print(readQ(), HEX);
  Serial.println("  (held)");
  digitalWrite(LE_PIN, HIGH);          // transparent again
  delay(5);
  Serial.print("LE high, D=0xC, Q=0x");
  Serial.println(readQ(), HEX);
  Serial.println("---");
  delay(3000);
}
""")

SK574 = sk("SN74AC574 / SN74ACT574: octal D flip-flop, four flip-flops used", r"""
// Clock on D2. Data D1..D4 on D3..D6 (D5..D8 tied LOW). Outputs Q1..Q4 on D7..D10. OE tied LOW (enabled).
// Each rising clock edge loads D1..D8 into the flip-flops; the outputs show the stored value.
const int CLK_PIN = 2;
const int D_PIN[4] = {3, 4, 5, 6};
const int Q_PIN[4] = {7, 8, 9, 10};
const int PATTERN[4] = {0x5, 0xA, 0xF, 0x3};

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  for (int k = 0; k < 4; k++) {
    pinMode(D_PIN[k], OUTPUT);
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int p = 0; p < 4; p++) {
    int v = PATTERN[p];
    for (int k = 0; k < 4; k++) {
      digitalWrite(D_PIN[k], (v >> k) & 1);
    }
    digitalWrite(CLK_PIN, HIGH);       // rising edge loads D
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    int q = 0;
    for (int k = 0; k < 4; k++) {
      if (digitalRead(Q_PIN[k]) == HIGH) {
        q |= (1 << k);
      }
    }
    Serial.print("D=0x");
    Serial.print(v, HEX);
    Serial.print("  Q=0x");
    Serial.print(q, HEX);
    Serial.println(q == v ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(3000);
}
""")


def msi(cid, src, fam, label, pdf, fname, name, summary, inside, spec, specs, gotchas, used, ties, sketch, sketch_name,
        notes=""):
    PARTS.append(base(
        cid=cid, src=src, fam=fam, label=label, sub=f"TI {label}", pdf=pdf, family_name=fname, name=name,
        summary=summary, inside=inside, spec=spec, specs=specs, gotchas=gotchas, used=used, ties=ties,
        title=sketch.split("\n", 1)[0][3:].strip(), sketch_name=sketch_name, sketch=sketch,
        used_for="pin table (NO. / NAME rows), function table", notes=notes))


# 138
SPEC138 = [
    ("A", "A", "in", "Address input A, the least significant bit (the function table lists C, B, A)."),
    ("B", "B", "in", "Address input B."),
    ("C", "C", "in", "Address input C, the most significant bit."),
    ("G2A", "G2A (active low)", "in", "Enable 2A, active LOW. Tied LOW (enabled)."),
    ("G2B", "G2B (active low)", "in", "Enable 2B, active LOW. Tied LOW (enabled)."),
    ("G1", "G1", "in", "Enable 1, active HIGH. Tied HIGH (enabled)."),
    ("Y7", "Y7", "out", "Output 7, active LOW."),
    ("GND", "GND", "gnd", ""),
    ("Y6", "Y6", "out", "Output 6, active LOW."),
    ("Y5", "Y5", "out", "Output 5, active LOW."),
    ("Y4", "Y4", "out", "Output 4, active LOW."),
    ("Y3", "Y3", "out", "Output 3, active LOW."),
    ("Y2", "Y2", "out", "Output 2, active LOW."),
    ("Y1", "Y1", "out", "Output 1, active LOW."),
    ("Y0", "Y0", "out", "Output 0, active LOW."),
    ("VCC", "VCC", "vcc", ""),
]
USED138 = [("A", "D2"), ("B", "D3"), ("C", "D4"), ("Y0", "D5"), ("Y1", "D6"), ("Y2", "D7"), ("Y3", "D8"),
           ("Y4", "D9"), ("Y5", "D10"), ("Y6", "D11"), ("Y7", "D12")]
for fam in ("AC", "ACT"):
    lab = f"CD{fam_tag(fam)}138"
    msi(cid=f"74{fam_id(fam)}138", src="CD", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} 3-to-8 line decoder", name=f"{lab} 3-to-8 line decoder/demultiplexer",
        summary="Decodes a 3-bit address into one of eight active-LOW outputs, when the three enables are set.",
        inside="A 3-to-8 decoder with three enable inputs: two active-LOW (G2A, G2B) and one active-HIGH (G1).",
        spec=SPEC138, specs=[["Outputs", "8, active LOW"], ["Enables", "G1 HIGH and G2A, G2B LOW"]],
        gotchas=["All three enables must be active for the outputs to respond. A floating G1 or G2 can disable the decoder or make it respond at random.",
                 "Exactly one output goes LOW for each address. Two LOW outputs would mean a wiring fault or a chip fault, not a feature."],
        used=USED138, ties=[("G2A", "L"), ("G2B", "L"), ("G1", "H")], sketch=SK138, sketch_name=f"dec138_{fam.lower()}")

# 139
SPEC139_CD = [
    ("G1", "1G (active low)", "in", "Channel 1 enable, active LOW. Held LOW (enabled)."),
    ("A1", "1A", "in", "Channel 1 address A, the least significant bit."),
    ("B1", "1B", "in", "Channel 1 address B, the most significant bit."),
    ("Y1_0", "1Y0", "out", "Channel 1 output 0, active LOW."),
    ("Y1_1", "1Y1", "out", "Channel 1 output 1, active LOW."),
    ("Y1_2", "1Y2", "out", "Channel 1 output 2, active LOW."),
    ("Y1_3", "1Y3", "out", "Channel 1 output 3, active LOW."),
    ("GND", "GND", "gnd", ""),
    ("Y2_3", "2Y3", "out", "Channel 2 output 3, active LOW. Not wired."),
    ("Y2_2", "2Y2", "out", "Channel 2 output 2, active LOW. Not wired."),
    ("Y2_1", "2Y1", "out", "Channel 2 output 1, active LOW. Not wired."),
    ("Y2_0", "2Y0", "out", "Channel 2 output 0, active LOW. Not wired."),
    ("B2", "2B", "in", "Channel 2 address B. Tied LOW."),
    ("A2", "2A", "in", "Channel 2 address A. Tied LOW."),
    ("G2", "2G (active low)", "in", "Channel 2 enable, active LOW. Tied HIGH (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
SPEC139_SN = [
    ("G1", "1G (active low)", "in", "Channel 1 enable, active LOW. Held LOW (enabled)."),
    ("A1_0", "1A0", "in", "Channel 1 address bit 0 (least significant)."),
    ("A1_1", "1A1", "in", "Channel 1 address bit 1 (most significant)."),
    ("Y1_0", "1Y0", "out", "Channel 1 output 0, active LOW."),
    ("Y1_1", "1Y1", "out", "Channel 1 output 1, active LOW."),
    ("Y1_2", "1Y2", "out", "Channel 1 output 2, active LOW."),
    ("Y1_3", "1Y3", "out", "Channel 1 output 3, active LOW."),
    ("GND", "GND", "gnd", ""),
    ("Y2_3", "2Y3", "out", "Channel 2 output 3, active LOW. Not wired."),
    ("Y2_2", "2Y2", "out", "Channel 2 output 2, active LOW. Not wired."),
    ("Y2_1", "2Y1", "out", "Channel 2 output 1, active LOW. Not wired."),
    ("Y2_0", "2Y0", "out", "Channel 2 output 0, active LOW. Not wired."),
    ("A2_1", "2A1", "in", "Channel 2 address bit 1. Tied LOW."),
    ("A2_0", "2A0", "in", "Channel 2 address bit 0. Tied LOW."),
    ("G2", "2G (active low)", "in", "Channel 2 enable, active LOW. Tied HIGH (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
for fam in ("AC", "ACT"):
    cd = fam == "AC"
    spec = SPEC139_CD if cd else SPEC139_SN
    lab = f"CD74AC139" if cd else "SN74ACT139"
    used = [("G1", "D2"), ("A1" if cd else "A1_0", "D3"), ("B1" if cd else "A1_1", "D4"),
            ("Y1_0", "D5"), ("Y1_1", "D6"), ("Y1_2", "D7"), ("Y1_3", "D8")]
    ties = [("G2", "H"), ("B2" if cd else "A2_1", "L"), ("A2" if cd else "A2_0", "L")]
    msi(cid=f"74{fam_id(fam)}139", src="CD" if cd else "SN", fam=fam, label=lab,
        pdf=f"{lab.lower()}.pdf", fname=f"{fam_tag(fam)} dual 2-to-4 line decoder",
        name=f"{lab} dual 2-to-4 line decoder/demultiplexer",
        summary="Two 2-to-4 decoders. Each turns a 2-bit address into one of four active-LOW outputs while its enable is LOW.",
        inside="Two independent 2-to-4 decoders, each with an active-LOW enable and two address inputs.",
        spec=spec, specs=[["Outputs", "4 per channel, active LOW"]],
        gotchas=["The enable is active LOW: hold it LOW to decode, HIGH to force all four outputs of that channel HIGH.",
                 "The address bit A is the least significant bit. Swapping A and B makes the decoder pick the wrong output."],
        used=used, ties=ties, sketch=SK139, sketch_name=f"dec139_{fam.lower()}",
        notes="The CD74 and SN74 datasheets name the address pins differently (A/B and A0/A1), so the pin names follow each datasheet.")

# 151
SPEC151 = [
    ("D3", "D3", "in", "Data input 3."), ("D2", "D2", "in", "Data input 2."),
    ("D1", "D1", "in", "Data input 1."), ("D0", "D0", "in", "Data input 0."),
    ("Y", "Y", "out", "Data output (true). Equal to the selected data input while G is LOW."),
    ("W", "W", "out", "Data output, inverted. Not wired."),
    ("G", "G (strobe, active low)", "in", "Output strobe, active LOW. Tied LOW (enabled)."),
    ("GND", "GND", "gnd", ""),
    ("C", "C", "in", "Select C, the most significant bit."), ("B", "B", "in", "Select B."),
    ("A", "A", "in", "Select A, the least significant bit."),
    ("D7", "D7", "in", "Data input 7."), ("D6", "D6", "in", "Data input 6."),
    ("D5", "D5", "in", "Data input 5."), ("D4", "D4", "in", "Data input 4."),
    ("VCC", "VCC", "vcc", ""),
]
USED151 = [("D0", "D2"), ("D1", "D3"), ("D2", "D4"), ("D3", "D5"), ("D4", "D6"), ("D5", "D7"), ("D6", "D8"),
           ("D7", "D9"), ("A", "D10"), ("B", "D11"), ("C", "D12"), ("Y", "D13")]
for fam in ("AC", "ACT"):
    lab = f"CD{fam_tag(fam)}151"
    msi(cid=f"74{fam_id(fam)}151", src="CD", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} 8-to-1 data selector", name=f"{lab} 8-to-1 data selector/multiplexer",
        summary="Selects one of eight data inputs with a 3-bit address and passes it to Y. The W output is the inverse.",
        inside="An 8-to-1 multiplexer with a strobe input, three select inputs, true and inverted outputs.",
        spec=SPEC151, specs=[["Strobe", "Active LOW"]],
        gotchas=["The strobe G is active LOW. Tie it HIGH and Y goes LOW no matter what the data is, so a floating G gives a false reading.",
                 "The function table lists the selects as C, B, A. A is the least significant bit."],
        used=USED151, ties=[("G", "L")], sketch=SK151, sketch_name=f"mux151_{fam.lower()}")

# 153
SPEC153 = [
    ("G1", "1G (active low)", "in", "Channel 1 enable, active LOW. Tied LOW (enabled)."),
    ("B", "B", "in", "Select B, the most significant bit (shared by both channels)."),
    ("C13", "1C3", "in", "Channel 1 data 3."), ("C12", "1C2", "in", "Channel 1 data 2."),
    ("C11", "1C1", "in", "Channel 1 data 1."), ("C10", "1C0", "in", "Channel 1 data 0."),
    ("Y1", "1Y", "out", "Channel 1 output."),
    ("GND", "GND", "gnd", ""),
    ("Y2", "2Y", "out", "Channel 2 output. Not wired."),
    ("C20", "2C0", "in", "Channel 2 data 0. Tied LOW."), ("C21", "2C1", "in", "Channel 2 data 1. Tied LOW."),
    ("C22", "2C2", "in", "Channel 2 data 2. Tied LOW."), ("C23", "2C3", "in", "Channel 2 data 3. Tied LOW."),
    ("A", "A", "in", "Select A, the least significant bit (shared by both channels)."),
    ("G2", "2G (active low)", "in", "Channel 2 enable, active LOW. Tied HIGH (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
USED153 = [("A", "D2"), ("B", "D3"), ("C10", "D4"), ("C11", "D5"), ("C12", "D6"), ("C13", "D7"), ("Y1", "D8")]
TIES153 = [("G1", "L"), ("G2", "H"), ("C20", "L"), ("C21", "L"), ("C22", "L"), ("C23", "L")]
for fam in ("AC", "ACT"):
    cd = fam == "AC"
    lab = "CD74AC153" if cd else "SN74ACT153"
    msi(cid=f"74{fam_id(fam)}153", src="CD" if cd else "SN", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} dual 4-to-1 data selector", name=f"{lab} dual 4-to-1 data selector/multiplexer",
        summary="Two 4-to-1 multiplexers sharing select inputs A and B. Each passes one of four data inputs to its output.",
        inside="Two 4-to-1 multiplexers with separate enables and data inputs and shared select lines A and B.",
        spec=SPEC153, specs=[["Enables", "Active LOW, one per channel"]],
        gotchas=["The enable is active LOW. A HIGH enable forces that channel's output LOW and ignores its data.",
                 "A is the least significant select bit and B is the most significant. Both are shared by the two channels."],
        used=USED153, ties=TIES153, sketch=SK153, sketch_name=f"mux153_{fam.lower()}",
        notes="The two datasheets use the same pin numbering for this part.")

# 161
SPEC161 = [
    ("CLR", "CLR (clear, active low)", "in", "Asynchronous clear, active LOW. Drives all outputs to 0 while LOW."),
    ("CLK", "CLK", "in", "Clock. Counts on the rising edge when ENP and ENT are HIGH."),
    ("A", "A", "in", "Parallel data A. Loaded on the next clock edge when LOAD is LOW."),
    ("B", "B", "in", "Parallel data B."), ("C", "C", "in", "Parallel data C."), ("D", "D", "in", "Parallel data D."),
    ("ENP", "ENP", "in", "Count enable P. Must be HIGH to count. Does not affect RCO."),
    ("GND", "GND", "gnd", ""),
    ("LOAD", "LOAD (active low)", "in", "Parallel load, active LOW. Synchronous, on the rising clock edge."),
    ("ENT", "ENT", "in", "Count enable T. Must be HIGH to count and to enable RCO."),
    ("QD", "QD", "out", "Counter output D, the most significant bit."),
    ("QC", "QC", "out", "Counter output C."), ("QB", "QB", "out", "Counter output B."),
    ("QA", "QA", "out", "Counter output A, the least significant bit."),
    ("RCO", "RCO", "out", "Ripple-carry output. HIGH at terminal count when ENT is HIGH. Not wired."),
    ("VCC", "VCC", "vcc", ""),
]
USED161 = [("CLK", "D2"), ("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6"), ("CLR", "D7")]
TIES161 = [("A", "L"), ("B", "L"), ("C", "L"), ("D", "L"), ("ENP", "H"), ("LOAD", "H"), ("ENT", "H")]
for fam in ("AC", "ACT"):
    lab = f"CD{fam_tag(fam)}161"
    msi(cid=f"74{fam_id(fam)}161", src="CD", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} 4-bit synchronous binary counter", name=f"{lab} 4-bit synchronous binary counter",
        summary="A 4-bit binary counter that counts on the rising clock edge, with synchronous load and an asynchronous clear.",
        inside="Four synchronous flip-flops with carry look-ahead, parallel load, two count enables and an asynchronous clear.",
        spec=SPEC161, specs=[["Counting", "Synchronous, rising edge"], ["Clear", "Asynchronous, active LOW"]],
        gotchas=["CLR is asynchronous and active LOW. Holding it LOW clears the count at once, whatever the clock does.",
                 "Both ENP and ENT must be HIGH to count. A floating enable can stop the count or let it run at random."],
        used=USED161, ties=TIES161, sketch=SK161, sketch_name=f"cnt161_{fam.lower()}")

# 164
SPEC164 = [
    ("A", "A", "in", "Gated serial data input A. Data enters only when A and B are both HIGH."),
    ("B", "B", "in", "Gated serial data input B. Tied HIGH in this wiring."),
    ("QA", "QA", "out", "Parallel output A, the first stage."),
    ("QB", "QB", "out", "Parallel output B."), ("QC", "QC", "out", "Parallel output C."),
    ("QD", "QD", "out", "Parallel output D."),
    ("GND", "GND", "gnd", ""),
    ("CLK", "CLK", "in", "Clock. Shifts the register on the rising edge."),
    ("CLR", "CLR (clear, active low)", "in", "Asynchronous clear, active LOW."),
    ("QE", "QE", "out", "Parallel output E."), ("QF", "QF", "out", "Parallel output F."),
    ("QG", "QG", "out", "Parallel output G."), ("QH", "QH", "out", "Parallel output H, the last stage."),
    ("VCC", "VCC", "vcc", ""),
]
USED164 = [("A", "D2"), ("CLK", "D3"), ("CLR", "D4"), ("QA", "D5"), ("QB", "D6"), ("QC", "D7"), ("QD", "D8"),
           ("QE", "D9"), ("QF", "D10"), ("QG", "D11"), ("QH", "D12")]
for fam in ("AC", "ACT"):
    lab = f"CD{fam_tag(fam)}164"
    msi(cid=f"74{fam_id(fam)}164", src="CD", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} 8-bit serial-in parallel-out shift register", name=f"{lab} 8-bit serial-in parallel-out shift register",
        summary="Shifts one bit per rising clock edge into an 8-bit register, with eight parallel outputs and an asynchronous clear.",
        inside="An 8-stage D-type shift register with two gated serial inputs and an asynchronous active-LOW clear.",
        spec=SPEC164, specs=[["Serial inputs", "A and B, gated (AND)"], ["Clear", "Asynchronous, active LOW"]],
        gotchas=["The two serial inputs are ANDed: data enters only when both A and B are HIGH. Tie B HIGH to use A alone; a floating B is a bad input.",
                 "The first bit shifted in ends up on QH after eight clocks. A byte sent MSB first reads back on QH..QA."],
        used=USED164, ties=[("B", "H")], sketch=SK164, sketch_name=f"sr164_{fam.lower()}",
        notes="The CD74AC164 and CD74ACT164 datasheets share one pin table.")

# 244
SPEC244 = [
    ("OE1", "1OE (active low)", "in", "Output enable for bank 1, active LOW. Tied LOW (enabled)."),
    ("A1_1", "1A1", "in", "Bank 1 input 1."), ("Y2_4", "2Y4", "out", "Bank 2 output 4. Not wired."),
    ("A1_2", "1A2", "in", "Bank 1 input 2."), ("Y2_3", "2Y3", "out", "Bank 2 output 3. Not wired."),
    ("A1_3", "1A3", "in", "Bank 1 input 3."), ("Y2_2", "2Y2", "out", "Bank 2 output 2. Not wired."),
    ("A1_4", "1A4", "in", "Bank 1 input 4."), ("Y2_1", "2Y1", "out", "Bank 2 output 1. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("A2_1", "2A1", "in", "Bank 2 input 1. Tied LOW."), ("Y1_4", "1Y4", "out", "Bank 1 output 4."),
    ("A2_2", "2A2", "in", "Bank 2 input 2. Tied LOW."), ("Y1_3", "1Y3", "out", "Bank 1 output 3."),
    ("A2_3", "2A3", "in", "Bank 2 input 3. Tied LOW."), ("Y1_2", "1Y2", "out", "Bank 1 output 2."),
    ("A2_4", "2A4", "in", "Bank 2 input 4. Tied LOW."), ("Y1_1", "1Y1", "out", "Bank 1 output 1."),
    ("OE2", "2OE (active low)", "in", "Output enable for bank 2, active LOW. Tied HIGH (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
USED244 = [("A1_1", "D2"), ("A1_2", "D3"), ("A1_3", "D4"), ("A1_4", "D5"),
           ("Y1_1", "D6"), ("Y1_2", "D7"), ("Y1_3", "D8"), ("Y1_4", "D9")]
TIES244 = [("OE1", "L"), ("A2_1", "L"), ("A2_2", "L"), ("A2_3", "L"), ("A2_4", "L"), ("OE2", "H")]
for fam in ("AC", "ACT"):
    lab = f"SN{fam_tag(fam)}244"
    msi(cid=f"74{fam_id(fam)}244", src="SN", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} octal buffer/line driver, 3-state", name=f"{lab} octal buffer/line driver with 3-state outputs",
        summary="Two 4-bit non-inverting buffers with active-LOW output enables. Y follows A while the bank's enable is LOW.",
        inside="Two groups of four non-inverting buffers, each group with an active-LOW output enable and 3-state outputs.",
        spec=SPEC244, specs=[["Banks", "2 x 4, non-inverting"], ["Enables", "Active LOW, one per bank"]],
        gotchas=["A HIGH enable puts that bank's outputs in high impedance. The outputs then float and an LED on them goes dark.",
                 "Unused inputs must be tied, not left open. This wiring ties bank 2's inputs LOW and its enable HIGH."],
        used=USED244, ties=TIES244, sketch=SK244, sketch_name=f"buf244_{fam.lower()}")

# 245
SPEC245 = [
    ("DIR", "DIR", "in", "Direction control. LOW: B data to the A bus. HIGH: A data to the B bus (datasheet function table)."),
    ("A1", "A1", "io", "A bus line 1. Input in this direction."), ("A2", "A2", "io", "A bus line 2."),
    ("A3", "A3", "io", "A bus line 3."), ("A4", "A4", "io", "A bus line 4."),
    ("A5", "A5", "io", "A bus line 5. Tied LOW in this wiring."), ("A6", "A6", "io", "A bus line 6. Tied LOW."),
    ("A7", "A7", "io", "A bus line 7. Tied LOW."), ("A8", "A8", "io", "A bus line 8. Tied LOW."),
    ("GND", "GND", "gnd", ""),
    ("B8", "B8", "io", "B bus line 8. Output in this direction; not wired."),
    ("B7", "B7", "io", "B bus line 7. Output; not wired."), ("B6", "B6", "io", "B bus line 6. Output; not wired."),
    ("B5", "B5", "io", "B bus line 5. Output; not wired."),
    ("B4", "B4", "io", "B bus line 4. Output; read on A3."), ("B3", "B3", "io", "B bus line 3. Output; read on A2."),
    ("B2", "B2", "io", "B bus line 2. Output; read on A1."), ("B1", "B1", "io", "B bus line 1. Output; read on A0."),
    ("OE", "OE (active low)", "in", "Output enable, active LOW. Tied LOW (enabled). HIGH puts both buses in high impedance."),
    ("VCC", "VCC", "vcc", ""),
]
USED245 = [("A1", "D2"), ("A2", "D3"), ("A3", "D4"), ("A4", "D5"), ("B1", "A0"), ("B2", "A1"), ("B3", "A2"), ("B4", "A3")]
TIES245 = [("DIR", "H"), ("OE", "L")]  # A5..A8 are I/O pins, so the checker cannot tie them; see the gotchas
for fam in ("AC", "ACT"):
    lab = f"SN{fam_tag(fam)}245"
    msi(cid=f"74{fam_id(fam)}245", src="SN", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} octal bus transceiver, 3-state", name=f"{lab} octal bus transceiver with 3-state outputs",
        summary="Eight-bit two-way buffer between an A bus and a B bus. DIR sets the direction and OE enables both.",
        inside="Eight bidirectional buffers with a direction input and an active-LOW output enable.",
        spec=SPEC245, specs=[["Direction", "DIR LOW: B to A; DIR HIGH: A to B"], ["Enable", "OE, active LOW"]],
        gotchas=["Set DIR for the direction you want before enabling. Driving both buses at once makes the two drivers fight.",
                 "In A-to-B mode the B pins are outputs. Do not drive them from the Uno; this wiring only reads B1..B4.",
                 "A5 to A8 are left unwired here. In A-to-B mode they are inputs, so tie them to GND on a real board; a floating input draws current."],
        used=USED245, ties=TIES245, sketch=SK245, sketch_name=f"bus245_{fam.lower()}",
        notes="The SN74AC245 and SN74ACT245 pin tables match.")

# 373
SPEC373 = [
    ("OE", "OE (active low)", "in", "Output enable, active LOW. Tied LOW (enabled). HIGH puts the outputs in high impedance."),
    ("Q1", "1Q", "out", "Latch 1 output."), ("D1", "1D", "in", "Latch 1 data input."),
    ("D2", "2D", "in", "Latch 2 data input."), ("Q2", "2Q", "out", "Latch 2 output."),
    ("Q3", "3Q", "out", "Latch 3 output."), ("D3", "3D", "in", "Latch 3 data input."),
    ("D4", "4D", "in", "Latch 4 data input."), ("Q4", "4Q", "out", "Latch 4 output."),
    ("GND", "GND", "gnd", ""),
    ("LE", "LE", "in", "Latch enable. HIGH: outputs follow D. LOW: outputs hold the last value."),
    ("Q5", "5Q", "out", "Latch 5 output. Not wired."), ("D5", "5D", "in", "Latch 5 data input. Tied LOW."),
    ("D6", "6D", "in", "Latch 6 data input. Tied LOW."), ("Q6", "6Q", "out", "Latch 6 output. Not wired."),
    ("Q7", "7Q", "out", "Latch 7 output. Not wired."), ("D7", "7D", "in", "Latch 7 data input. Tied LOW."),
    ("D8", "8D", "in", "Latch 8 data input. Tied LOW."), ("Q8", "8Q", "out", "Latch 8 output. Not wired."),
    ("VCC", "VCC", "vcc", ""),
]
USED373 = [("LE", "D2"), ("D1", "D3"), ("D2", "D4"), ("D3", "D5"), ("D4", "D6"),
           ("Q1", "D7"), ("Q2", "D8"), ("Q3", "D9"), ("Q4", "D10")]
TIES373 = [("OE", "L"), ("D5", "L"), ("D6", "L"), ("D7", "L"), ("D8", "L")]
for fam in ("AC", "ACT"):
    lab = f"SN{fam_tag(fam)}373"
    msi(cid=f"74{fam_id(fam)}373", src="SN", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} octal D-type transparent latch, 3-state", name=f"{lab} octal transparent latch with 3-state outputs",
        summary="Eight transparent D latches. While LE is HIGH the outputs follow D; when LE goes LOW they hold the value.",
        inside="Eight D-type transparent latches sharing one latch enable, with 3-state outputs and an active-LOW output enable.",
        spec=SPEC373, specs=[["Latch enable", "LE: transparent when HIGH"], ["Output enable", "OE, active LOW"]],
        gotchas=["The latches are transparent while LE is HIGH. Changing D then changes Q at once; the output is only held after LE falls.",
                 "OE is active LOW. Tied HIGH, the outputs go to high impedance and an LED on them goes dark."],
        used=USED373, ties=TIES373, sketch=SK373, sketch_name=f"latch373_{fam.lower()}")

# 574
SPEC574 = [
    ("OE", "OE (active low)", "in", "Output enable for all channels, active LOW. Tied LOW (enabled)."),
    ("D1", "D1", "in", "Input for channel 1. Loaded on the rising edge of CLK."),
    ("D2", "D2", "in", "Input for channel 2."), ("D3", "D3", "in", "Input for channel 3."),
    ("D4", "D4", "in", "Input for channel 4."), ("D5", "D5", "in", "Input for channel 5. Tied LOW."),
    ("D6", "D6", "in", "Input for channel 6. Tied LOW."), ("D7", "D7", "in", "Input for channel 7. Tied LOW."),
    ("D8", "D8", "in", "Input for channel 8. Tied LOW."),
    ("GND", "GND", "gnd", ""),
    ("CLK", "CLK", "in", "Clock for all channels. Rising edge loads D."),
    ("Q8", "Q8", "out", "Output for channel 8. Not wired."), ("Q7", "Q7", "out", "Output for channel 7. Not wired."),
    ("Q6", "Q6", "out", "Output for channel 6. Not wired."), ("Q5", "Q5", "out", "Output for channel 5. Not wired."),
    ("Q4", "Q4", "out", "Output for channel 4."), ("Q3", "Q3", "out", "Output for channel 3."),
    ("Q2", "Q2", "out", "Output for channel 2."), ("Q1", "Q1", "out", "Output for channel 1."),
    ("VCC", "VCC", "vcc", ""),
]
USED574 = [("CLK", "D2"), ("D1", "D3"), ("D2", "D4"), ("D3", "D5"), ("D4", "D6"),
           ("Q1", "D7"), ("Q2", "D8"), ("Q3", "D9"), ("Q4", "D10")]
TIES574 = [("OE", "L"), ("D5", "L"), ("D6", "L"), ("D7", "L"), ("D8", "L")]
for fam in ("AC", "ACT"):
    lab = f"SN{fam_tag(fam)}574"
    msi(cid=f"74{fam_id(fam)}574", src="SN", fam=fam, label=lab, pdf=f"{lab.lower()}.pdf",
        fname=f"{fam_tag(fam)} octal D-type flip-flop, 3-state", name=f"{lab} octal D-type flip-flop with 3-state outputs",
        summary="Eight D flip-flops sharing one clock. Each rising clock edge loads the eight inputs; the outputs are 3-state.",
        inside="Eight D-type edge-triggered flip-flops with a common clock and 3-state outputs under an active-LOW output enable.",
        spec=SPEC574, specs=[["Clock", "Rising edge"], ["Output enable", "OE, active LOW"]],
        gotchas=["Data is loaded only on the rising edge of CLK. A changing D between edges does not reach Q.",
                 "OE is active LOW. Tied HIGH, the outputs float; the flip-flops still store the data."],
        used=USED574, ties=TIES574, sketch=SK574, sketch_name=f"ff574_{fam.lower()}")


for c in PARTS:
    emit_part(c)
print("emitted", len(PARTS), "parts")
