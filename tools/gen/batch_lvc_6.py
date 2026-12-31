"""Batch lvc_6: 74HCT logic in DIP-14 / DIP-16 that is not on the site yet (TI CD74HCT / SN74HCT datasheets).

Pin numbers and names: the pin drawing ("Pin Configuration and Functions" / "Pinout", top view) of each TI datasheet,
rendered with PyMuPDF and read by eye, and checked against the 74HC part of the same function already on the site
(components/74hc<n>): every pin position agrees. Where the datasheet text names a pin differently from the site, the
drawing's name is used. Supply: 4.5 V to 5.5 V (HCT). Package geometry: KiCad Package_DIP (2.54 mm pitch, 7.62 mm rows).

The helpers here (hct_add, make_hct) are shared with batch_lvc_7.py.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO, COMP
from batch_lvc_1 import pid_of, GEN_TEXT  # noqa: F401
from batch_lvc_4 import sk_gate3, sk_switch, sk_ff  # noqa: F401  (sketch helpers)
from batch_lvc_1 import sk_gates

TI = "https://www.ti.com/lit/ds/symlink/"
HCT_V = (4.5, 5.5)
PARTS = []

DEFAULT = {
    "in": "Input {nm}.",
    "out": "Output {nm}.",
    "io": "Input/output {nm}.",
    "an": "Analog switch or timing terminal {nm}.",
    "nc": "No internal connection. Leave it open.",
}


def W(pid, board_pin, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


def build_pins(tokens, texts):
    """tokens: 'NAME:kind' in pin-number order. kinds: in, out, io, an, gnd, vcc, nc."""
    out = []
    for n, tok in enumerate(tokens.split(), start=1):
        nm, k = tok.split(":")
        pid = pid_of(nm)
        tags = [f"pin {n}"]
        t = texts.get(nm, DEFAULT.get(k, "").format(nm=nm) if k in DEFAULT else "")
        if k == "vcc":
            p = pin(pid, nm, "power", "Positive supply, 4.5 V to 5.5 V (HCT). Put a 100 nF capacitor between this pin and GND, close to the chip.", tags, accepts=[4.5, 5.5])
        elif k == "gnd":
            p = pin(pid, nm, "gnd", t or "Ground.", tags)
        elif k == "in":
            p = pin(pid, nm, "sig_in", t, tags, min_high_v=2.0)
        elif k == "out":
            p = pin(pid, nm, "sig_out", t, tags, drives_v="vcc")
        elif k == "io":
            p = pin(pid, nm, "io", t, tags, drives_v="vcc")
        elif k == "an":
            p = pin(pid, nm, "analog", t, tags)
        elif k == "nc":
            p = pin(pid, nm, "nc", t or DEFAULT["nc"], tags)
        else:
            raise ValueError(k)
        out.append(p)
    return out


def make_hct(c):
    tokens = c["tokens"]
    n = len(tokens.split())
    ids = [pid_of(t.split(":")[0]) for t in tokens.split()]
    fam_tag = "CD74HCT" if c.get("pdf", "").startswith("cd") else "SN74HCT"
    specs = [["Supply", "4.5 V to 5.5 V (HCT)"], ["Inputs", "TTL-compatible (VIL 0.8 V max, VIH 2 V min, datasheet)"]] + c["specs"] + [["Package", f"DIP-{n}"]]
    wiring = [W("VCC", "5V"), W("GND", "GND_1")]
    for pid_name, bp in c["used"].items():
        wiring.append(W(pid_of(pid_name), bp))
    for pid_name, lvl in c.get("ties", {}).items():
        wiring.append(W(pid_of(pid_name), "5V" if lvl == "H" else "GND_2", tie=True))
    data = dict(
        name=c["name"], category="ic", summary=c["summary"], interfaces=["Logic"], camera=[14, 26, 30],
        specs=specs, pins=build_pins(tokens, c.get("texts", {})), parts=dip_parts(c["inside"]), gotchas=c["gotchas"],
        model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                     f"Pin names and numbers follow the {c['sub']} datasheet (pin drawing), checked against the 74HC part of the same function on this site. {c.get('notes', '')}").strip(),
        sources=[S(f"{c['sub']} datasheet (PDF)", TI + c["pdf"], c["used_for"]),
                 kicad(f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod", "pin pitch, row spacing, package outline")],
        code=dict(title=c["title"], fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0, wiring=wiring,
    )
    if (COMP / c["cid"]).exists():
        raise SystemExit(f"refusing to overwrite {c['cid']}")
    emit(c["cid"], dip_build(f"{c['name']}, DIP-{n}.", ids, c["label"], c["sub"]), data, c["sketch_name"], c["sketch"])


def add(**kw):
    kw.setdefault("notes", "")
    kw.setdefault("texts", {})
    kw.setdefault("ties", {})
    kw.setdefault("used", {})
    PARTS.append(kw)


# ---------------------------------------------------------------- sketches (this file)
def sk_monostable(title, notes):
    return f'''// {title}
// One retriggerable one-shot (section 1). 1A (pin 1, active-LOW trigger) is driven from D2 and idles HIGH.
// 1Q (pin 13) is read on D3. 1B (pin 2) and 1RN (pin 3) are tied HIGH; 2AN, 2B and 2RN are tied so section 2 stays idle.
// External timing (not on the board model): R = 100 kOhm from pin 15 (1RCX) to 5 V, C = 10 uF between pin 14 (1CX) and pin 15.
// {notes}
// A falling edge on D2 starts the pulse. The sketch measures how long Q stays HIGH; the length depends on the R and C you fit.
const int TRIG_PIN = 2;
const int Q_PIN = 3;

void setup() {{
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, HIGH);
  pinMode(Q_PIN, INPUT);
}}

void loop() {{
  digitalWrite(TRIG_PIN, LOW);     // falling edge triggers the one-shot
  delay(1);
  digitalWrite(TRIG_PIN, HIGH);
  unsigned long start = millis();
  while (digitalRead(Q_PIN) == LOW && millis() - start < 2000) {{}}   // wait for Q to go HIGH
  unsigned long high_start = millis();
  while (digitalRead(Q_PIN) == HIGH && millis() - high_start < 30000) {{}}   // time the HIGH pulse
  Serial.print("pulse length ms: ");
  Serial.println(millis() - high_start);
  delay(2000);
}}
'''


def sk_count(title, desc, bits_pins, clk_pin, edge, n_pulses, notes=""):
    """Counter test: clk_pin pulsed n_pulses times; bits_pins[i] is bit i of the count (LSB first)."""
    lo, hi = ("HIGH", "LOW") if edge == "falling" else ("LOW", "HIGH")
    arr = ", ".join(str(p) for p in bits_pins)
    return f'''// {title}
// {desc}
// {notes}
// CLK on D{clk_pin}. Count bits (LSB first) on {', '.join('D' + str(p) for p in bits_pins)}.
const int CLK_PIN = {clk_pin};
const int BIT_PIN[{len(bits_pins)}] = {{{arr}}};

void setup() {{
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, {'HIGH' if edge == 'falling' else 'LOW'});
  for (int i = 0; i < {len(bits_pins)}; i++) pinMode(BIT_PIN[i], INPUT);
}}

int read_count() {{
  int v = 0;
  for (int i = 0; i < {len(bits_pins)}; i++) v |= digitalRead(BIT_PIN[i]) << i;
  return v;
}}

void loop() {{
  for (int k = 0; k < {n_pulses}; k++) {{
    digitalWrite(CLK_PIN, {lo});     // {'start of the falling edge' if edge == 'falling' else 'idle level'}
    delay(2);
    digitalWrite(CLK_PIN, {hi});     // {'falling edge' if edge == 'falling' else 'rising edge'} counts
    delay(2);
    Serial.print("count "); Serial.println(read_count());
  }}
  delay(2000);
}}
'''


def sk_seq_latch(title, desc, notes=""):
    return f'''// {title}
// {desc}
// {notes}
// LE on D2, channel 1 D on D3, channel 1 Q on D5; channel 2 D on D4, channel 2 Q on D6. Other D inputs tied LOW.
const int LE_PIN = 2, D1_PIN = 3, D2_PIN = 4, Q1_PIN = 5, Q2_PIN = 6;

void setup() {{
  Serial.begin(9600);
  pinMode(LE_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(D2_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
}}

void loop() {{
  digitalWrite(LE_PIN, HIGH);           // transparent: Q follows D
  digitalWrite(D1_PIN, HIGH);
  digitalWrite(D2_PIN, LOW);
  delay(5);
  Serial.print("LE=1 D1=1 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));

  digitalWrite(LE_PIN, LOW);            // latched: Q holds
  digitalWrite(D1_PIN, LOW);
  digitalWrite(D2_PIN, HIGH);
  delay(5);
  Serial.print("LE=0 D1=0 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));
  delay(2000);
}}
'''


def sk_par4(title, desc, notes, expr):
    return f'''// {title}
// {desc}
// {notes}
// Gate 1 only (other gate inputs are tied HIGH). Inputs A, B, C, D on D2..D5, output Y on D6.
// The sketch tries all sixteen input combinations and checks Y against the truth table.
const int IN_PIN[4] = {{2, 3, 4, 5}};
const int Y_PIN = 6;

void setup() {{
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}}

void loop() {{
  for (int v = 0; v < 16; v++) {{
    int a = v & 1, b = (v >> 1) & 1, c = (v >> 2) & 1, d = (v >> 3) & 1;
    for (int i = 0; i < 4; i++) digitalWrite(IN_PIN[i], (v >> i) & 1);
    delay(5);
    int y = digitalRead(Y_PIN);
    int expected = {expr};
    Serial.print(a); Serial.print(b); Serial.print(c); Serial.print(d);
    Serial.print(" -> "); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }}
  delay(3000);
}}
'''


# ---------------------------------------------------------------- the parts
GATE3_TEXTS = {"1A": "Gate 1, input A.", "1B": "Gate 1, input B.", "1C": "Gate 1, input C.", "1Y": "Gate 1, output Y."}

add(cid="74hct10", name="74HCT10 triple 3-input NAND gate (DIP-14)", label="74HCT10", sub="TI CD74HCT10", pdf="cd74hct10.pdf",
    tokens="1A:in 1B:in 2A:in 2B:in 2C:in 2Y:out GND:gnd 3Y:out 3A:in 3B:in 3C:in 1Y:out 1C:in VCC:vcc",
    used={"1A": "D2", "1B": "D3", "1C": "D4", "1Y": "D5"}, ties={"2A": "H", "2B": "H", "2C": "H", "3A": "H", "3B": "H", "3C": "H"},
    texts=GATE3_TEXTS,
    summary="Three 3-input NAND gates in the HCT family: TTL-compatible inputs, CMOS outputs, 4.5 V to 5.5 V supply.",
    specs=[["Function", "Y = NOT (A AND B AND C), each gate"]],
    gotchas=["Pin order is 1A 1, 1B 2, 2A 3, 2B 4, 2C 5, 2Y 6, GND 7, 3Y 8, 3A 9, 3B 10, 3C 11, 1Y 12, 1C 13, VCC 14. Gate 1 uses pins 1, 2, 13 and 12.",
             "Unused inputs must not float. The wiring ties the inputs of gates 2 and 3 HIGH."],
    inside="Three 3-input NAND gates sharing VCC and GND.",
    sketch_name="test_74hct10", sketch=sk_gate3("74HCT10 3-input NAND", "A on D2, B on D3, C on D4, Y on D5.", "!(a && b && c)"),
    title="Test a 3-input NAND gate", used_for="pin drawing (Pinout, top view), function (Y = NOT(ABC)), Recommended Operating Conditions (4.5 V to 5.5 V)")

add(cid="74hct11", name="74HCT11 triple 3-input AND gate (DIP-14)", label="74HCT11", sub="TI CD74HCT11", pdf="cd74hct11.pdf",
    tokens="1A:in 1B:in 2A:in 2B:in 2C:in 2Y:out GND:gnd 3Y:out 3A:in 3B:in 3C:in 1Y:out 1C:in VCC:vcc",
    used={"1A": "D2", "1B": "D3", "1C": "D4", "1Y": "D5"}, ties={"2A": "H", "2B": "H", "2C": "H", "3A": "H", "3B": "H", "3C": "H"},
    texts=GATE3_TEXTS,
    summary="Three 3-input AND gates in the HCT family. The output is HIGH only when all three inputs are HIGH.",
    specs=[["Function", "Y = A AND B AND C, each gate"]],
    gotchas=["Pin order matches the 74HCT10 NAND: gate 1 is pins 1, 2, 13 (inputs) and 12 (output).",
             "The outputs are not inverted: an AND gate gives HIGH only with all inputs HIGH."],
    inside="Three 3-input AND gates sharing VCC and GND.",
    sketch_name="test_74hct11", sketch=sk_gate3("74HCT11 3-input AND", "A on D2, B on D3, C on D4, Y on D5.", "a && b && c"),
    title="Test a 3-input AND gate", used_for="pin drawing (Pinout, top view), function (Y = ABC), Recommended Operating Conditions (4.5 V to 5.5 V)")

add(cid="74hct20", name="74HCT20 dual 4-input NAND gate (DIP-14)", label="74HCT20", sub="TI CD74HCT20", pdf="cd74hct20.pdf",
    tokens="1A:in 1B:in NC3:nc 1C:in 1D:in 1Y:out GND:gnd 2Y:out 2A:in 2B:in NC11:nc 2C:in 2D:in VCC:vcc",
    used={"1A": "D2", "1B": "D3", "1C": "D4", "1D": "D5", "1Y": "D6"}, ties={"2A": "H", "2B": "H", "2C": "H", "2D": "H"},
    summary="Two 4-input NAND gates in the HCT family, in a 14-pin package. Two pins are not connected.",
    specs=[["Function", "Y = NOT (A AND B AND C AND D), each gate"]],
    gotchas=["Pins 3 and 11 are not connected. Gate 1 uses pins 1, 2, 4, 5 (inputs) and 6 (output).",
             "Gate 2 is pins 9, 10, 12, 13 (inputs) and 8 (output). Its inputs are tied HIGH in this wiring."],
    inside="Two 4-input NAND gates sharing VCC and GND.",
    sketch_name="test_74hct20", sketch=sk_par4("74HCT20 4-input NAND", "Gate 1: inputs on D2..D5, output Y on D6.", "Gate 2 inputs are tied HIGH.", "!(a && b && c && d)"),
    title="Test a 4-input NAND gate", used_for="pin drawing (Pinout, top view), function (Y = NOT(ABCD)), Recommended Operating Conditions (4.5 V to 5.5 V)")

add(cid="74hct27", name="74HCT27 triple 3-input NOR gate (DIP-14)", label="74HCT27", sub="TI CD74HCT27", pdf="cd74hct27.pdf",
    tokens="1A:in 1B:in 2A:in 2B:in 2C:in 2Y:out GND:gnd 3Y:out 3A:in 3B:in 3C:in 1Y:out 1C:in VCC:vcc",
    used={"1A": "D2", "1B": "D3", "1C": "D4", "1Y": "D5"}, ties={"2A": "L", "2B": "L", "2C": "L", "3A": "L", "3B": "L", "3C": "L"},
    texts=GATE3_TEXTS,
    summary="Three 3-input NOR gates in the HCT family. The output is HIGH only when all three inputs are LOW.",
    specs=[["Function", "Y = NOT (A OR B OR C), each gate"]],
    gotchas=["Pin order is the same as the 74HCT10 NAND (gate 1 uses pins 1, 2, 13 and 12).",
             "Unused inputs must not float. The wiring ties the inputs of gates 2 and 3 LOW."],
    inside="Three 3-input NOR gates sharing VCC and GND.",
    sketch_name="test_74hct27", sketch=sk_gate3("74HCT27 3-input NOR", "A on D2, B on D3, C on D4, Y on D5.", "!(a || b || c)"),
    title="Test a 3-input NOR gate", used_for="pin drawing (Pinout, top view), function (Y = NOT(A+B+C)), Recommended Operating Conditions (4.5 V to 5.5 V)")

add(cid="74hct30", name="74HCT30 8-input NAND gate (DIP-14)", label="74HCT30", sub="TI CD74HCT30", pdf="cd74hct30.pdf",
    tokens="A:in B:in C:in D:in E:in F:in GND:gnd Y:out NC9:nc NC10:nc G:in H:in NC13:nc VCC:vcc",
    used={"A": "D2", "B": "D3", "C": "D4", "D": "D5", "E": "D6", "F": "D7", "G": "D8", "H": "D9", "Y": "D10"},
    summary="One 8-input NAND gate in a 14-pin package. Y is LOW only when all eight inputs are HIGH.",
    specs=[["Function", "Y = NOT (A AND B AND C AND D AND E AND F AND G AND H)"]],
    gotchas=["Pins 9, 10 and 13 are not connected. The inputs are on pins 1 to 6, 11 and 12; the output is pin 8.",
             "A single input left floating can make Y unpredictable: all eight inputs are driven in this wiring."],
    inside="A tree of NAND stages that gives an 8-input NAND.",
    sketch_name="test_74hct30", sketch='''// 74HCT30 8-input NAND. Inputs A..H on D2..D9, output Y on D10.
// The sketch sets all inputs HIGH (Y must be LOW), then pulls one input LOW at a time (Y must be HIGH).
const int IN_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int Y_PIN = 10;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 8; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int k = 0; k <= 8; k++) {          // k = 8: all HIGH; otherwise input k is LOW
    for (int i = 0; i < 8; i++) digitalWrite(IN_PIN[i], i == k ? LOW : HIGH);
    delay(5);
    int y = digitalRead(Y_PIN);
    int expected = (k == 8) ? LOW : HIGH;
    Serial.print(k == 8 ? "all HIGH" : "input LOW") ;
    if (k < 8) { Serial.print(" "); Serial.print(k); }
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
''',
    title="Test an 8-input NAND", used_for="pin drawing (Pinout, top view), function (Y = NOT of the AND of A..H), Recommended Operating Conditions (4.5 V to 5.5 V)")

add(cid="74hct132", name="74HCT132 quad 2-input NAND gate with Schmitt-trigger inputs (DIP-14)", label="74HCT132", sub="TI CD74HCT132", pdf="cd74hct132.pdf",
    tokens="1A:in 1B:in 1Y:out 2A:in 2B:in 2Y:out GND:gnd 3Y:out 3A:in 3B:in 4Y:out 4A:in 4B:in VCC:vcc",
    used={"1A": "D2", "1B": "D3", "1Y": "D4", "2A": "D5", "2B": "D6", "2Y": "D7"}, ties={"3A": "H", "3B": "H", "4A": "H", "4B": "H"},
    summary="Four 2-input NAND gates whose inputs are Schmitt triggers: they cope with slow or noisy edges. Two gates are used in the wiring here.",
    specs=[["Function", "Y = NOT (A AND B), each gate"], ["Inputs", "Schmitt-trigger (hysteresis)"]],
    gotchas=["Pin order: 1A 1, 1B 2, 1Y 3, 2A 4, 2B 5, 2Y 6, GND 7, 3Y 8, 3A 9, 3B 10, 4Y 11, 4A 12, 4B 13, VCC 14.",
             "The Schmitt inputs make this a good first stage for a slow or bouncy switch, which is not the case for the plain 74HCT00."],
    inside="Four NAND gates with Schmitt-trigger input stages.",
    sketch_name="test_74hct132", sketch=sk_gates("74HCT132 Schmitt NAND", "Gate 1 uses D2, D3, D4; gate 2 uses D5, D6, D7.", "!(a && b)", [(2, 3, 4), (5, 6, 7)], notes="Gates 3 and 4 have their inputs tied HIGH."),
    title="Test two NAND gates", used_for="pin drawing (Pinout, top view), function (Y = NOT(AB)), Recommended Operating Conditions (4.5 V to 5.5 V)")

add(cid="74hct123", name="74HCT123 dual retriggerable monostable multivibrator (DIP-16)", label="74HCT123", sub="TI CD74HCT123", pdf="cd74hct123.pdf",
    tokens="1AN:in 1B:in 1RN:in 1QN:out 2Q:out 2CX:an 2RCX:an GND:gnd 2AN:in 2B:in 2RN:in 2QN:out 1Q:out 1CX:an 1RCX:an VCC:vcc",
    used={"1AN": "D2", "1Q": "D3"}, ties={"1B": "H", "1RN": "H", "2AN": "H", "2B": "L", "2RN": "H"},
    texts={"1AN": "Trigger 1, active LOW (falling edge starts the pulse when B is HIGH).", "1CX": "Timing capacitor node 1 (external C between this pin and pin 15).",
           "1RCX": "Timing resistor and capacitor node 1 (external R to VCC, C to pin 14)."},
    summary="Two retriggerable one-shots. Each makes a pulse whose length is set by an external resistor and capacitor. Only the first one-shot is used here.",
    specs=[["Trigger", "A active LOW (falling edge), B active HIGH (rising edge)"], ["Timing", "external R and C on the Cx and Rx/Cx pins"]],
    gotchas=["The pulse length is set by the external R and C on pins 14 and 15, which this model does not show. Fit them before you run the sketch.",
             "The 1A input is active LOW. Tie B (pin 2) HIGH, or the falling edge on A does not trigger the one-shot.",
             "Pins 1 and 9 are the two active-LOW trigger inputs (1A and 2A); pins 3 and 11 are the two active-LOW resets."],
    inside="Two retriggerable one-shot cells with external timing pins.",
    sketch_name="test_74hct123", sketch=sk_monostable("74HCT123 one-shot", "Measures the HIGH pulse that one falling edge makes."),
    title="Time a one-shot pulse", used_for="pin drawing (Pinout, top view), function table (A, B, R inputs), timing description (Rx, Cx)")

add(cid="74hct161", name="74HCT161 4-bit synchronous binary counter, asynchronous clear (DIP-16)", label="74HCT161", sub="TI CD74HCT161", pdf="cd74hct161.pdf",
    tokens="MR:in CP:in P0:in P1:in P2:in P3:in PE:in GND:gnd SPE:in TE:in Q3:out Q2:out Q1:out Q0:out TC:out VCC:vcc",
    used={"CP": "D2", "Q0": "D3", "Q1": "D4", "Q2": "D5", "Q3": "D6"}, ties={"MR": "H", "P0": "L", "P1": "L", "P2": "L", "P3": "L", "PE": "H", "SPE": "H", "TE": "H"},
    texts={"MR": "Master reset, active LOW. On the 161 it clears the counter at once (asynchronous); HIGH lets it count.",
           "SPE": "Synchronous parallel enable, active LOW (drawn as SPE-bar). A LOW loads P0..P3 on the next rising CP edge.",
           "PE": "Count enable P. With PE and TE HIGH the counter counts on each rising CP edge.",
           "TE": "Count enable T (carry-enable). Together with PE it lets the counter count."},
    summary="A 4-bit binary counter in the HCT family with asynchronous clear and synchronous parallel load.",
    specs=[["Clock", "rising edge on CP"], ["Clear", "MR active LOW, asynchronous"]],
    gotchas=["MR (pin 1) is active LOW and clears the counter at once. Tie it HIGH to count.",
             "Pins 3 to 6 are the parallel data inputs P0 to P3. They are tied LOW here: only the counting matters for this sketch.",
             "Pin 15 is the terminal count (TC) output, and pin 9 is the active-LOW synchronous load."],
    inside="Four JK flip-flops in a synchronous counter with carry logic.",
    sketch_name="test_74hct161", sketch=sk_count("74HCT161 counter", "Counts rising edges on CP; the 4 bits are read LSB first.", [3, 4, 5, 6], 2, "rising", 16),
    title="Count clock pulses", used_for="pin drawing (Pinout, top view), function table (CLR, LOAD, ENP, ENT, CLK)")

add(cid="74hct163", name="74HCT163 4-bit synchronous binary counter, synchronous clear (DIP-16)", label="74HCT163", sub="TI CD74HCT163", pdf="cd74hct163.pdf",
    tokens="MR:in CP:in P0:in P1:in P2:in P3:in PE:in GND:gnd SPE:in TE:in Q3:out Q2:out Q1:out Q0:out TC:out VCC:vcc",
    used={"CP": "D2", "Q0": "D3", "Q1": "D4", "Q2": "D5", "Q3": "D6"}, ties={"MR": "H", "P0": "L", "P1": "L", "P2": "L", "P3": "L", "PE": "H", "SPE": "H", "TE": "H"},
    texts={"MR": "Master reset, active LOW. On the 163 it is synchronous: the counter clears on the next rising CP edge, not at once.",
           "SPE": "Synchronous parallel enable, active LOW (drawn as SPE-bar). A LOW loads P0..P3 on the next rising CP edge.",
           "PE": "Count enable P. With PE and TE HIGH the counter counts on each rising CP edge.",
           "TE": "Count enable T (carry-enable). Together with PE it lets the counter count."},
    summary="A 4-bit binary counter in the HCT family with a synchronous clear and synchronous parallel load. It has the same pinout as the 74HCT161.",
    specs=[["Clock", "rising edge on CP"], ["Clear", "MR active LOW, synchronous"]],
    gotchas=["The 163 clears on the clock edge, the 161 clears at once. Both have the same pinout, so the sketch works with either.",
             "Tie MR HIGH to count. The data inputs P0 to P3 are tied LOW here.",
             "Pin 9 is the active-LOW synchronous load, pin 15 is the terminal count output."],
    inside="Four JK flip-flops in a synchronous counter with carry logic and synchronous clear.",
    sketch_name="test_74hct163", sketch=sk_count("74HCT163 counter", "Counts rising edges on CP; the 4 bits are read LSB first.", [3, 4, 5, 6], 2, "rising", 16),
    title="Count clock pulses", used_for="pin drawing (Pinout, top view, shared with the 161), function table")

add(cid="74hct166", name="74HCT166 8-bit parallel-load shift register (DIP-16)", label="74HCT166", sub="TI CD74HCT166", pdf="cd74hct166.pdf",
    tokens="SER:in A:in B:in C:in D:in CLKINH:in CLK:in GND:gnd CLR:in E:in F:in G:in QH:out H:in SHLD:in VCC:vcc",
    used={"SER": "D2", "CLK": "D3", "QH": "D4", "SHLD": "D5", "A": "D6", "B": "D7", "C": "D8", "D": "D9"},
    ties={"CLR": "H", "CLKINH": "L", "E": "L", "F": "L", "G": "L", "H": "L"},
    texts={"SHLD": "Shift / load, active LOW (drawn as SH/LD-bar). LOW loads A..H in parallel; HIGH lets the register shift.",
           "CLKINH": "Clock inhibit. It must be LOW for the register to shift; HIGH stops the clock.",
           "CLR": "Clear, active LOW. Tie HIGH for normal use."},
    summary="An 8-bit shift register with parallel load. It loads A..H when SH/LD is LOW and shifts serially on each rising CLK edge.",
    specs=[["Load", "SH/LD active LOW"], ["Clock", "rising edge, enabled by CLK INH LOW"]],
    gotchas=["Pin 15 is SH/LD (LOW loads). Pin 6 is CLK INH: it must be LOW for the register to shift.",
             "Pin 13 (QH) is the serial output. The sketch reads it on D4 after each rising CLK edge.",
             "Inputs E to H are tied LOW here because they must not float; the parallel data is A to D only."],
    inside="Eight D-type flip-flops with parallel load multiplexers.",
    sketch_name="test_74hct166", sketch='''// 74HCT166 8-bit shift register. SER on D2 (held LOW), CLK on D3, QH on D4, SH/LD on D5.
// Parallel inputs A, B, C, D on D6..D9 (E..H are tied LOW). The sketch loads the nibble 1010, then shifts 8 times.
const int SER_PIN = 2, CLK_PIN = 3, QH_PIN = 4, LD_PIN = 5;
const int PAR_PIN[4] = {6, 7, 8, 9};

void setup() {
  Serial.begin(9600);
  pinMode(SER_PIN, OUTPUT);
  digitalWrite(SER_PIN, LOW);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(QH_PIN, INPUT);
  pinMode(LD_PIN, OUTPUT);
  digitalWrite(LD_PIN, HIGH);
  for (int i = 0; i < 4; i++) pinMode(PAR_PIN[i], OUTPUT);
}

void loop() {
  int nibble = 0xA;                              // A = bit 0 = 0, B = 1, C = 0, D = 1
  for (int i = 0; i < 4; i++) digitalWrite(PAR_PIN[i], (nibble >> i) & 1);
  digitalWrite(LD_PIN, LOW);                     // parallel load
  delay(2);
  digitalWrite(LD_PIN, HIGH);                    // shift mode
  delay(2);
  Serial.print("QH, first to last: ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(QH_PIN));
    digitalWrite(CLK_PIN, HIGH);                 // rising edge shifts
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
  }
  Serial.println();
  delay(2000);
}
''',
    title="Load a nibble and shift it out", used_for="pin drawing (Pinout, top view), function table (SH/LD, CLK, CLK INH)")

add(cid="74hct174", name="74HCT174 hex D flip-flop with clear (DIP-16)", label="74HCT174", sub="TI CD74HCT174", pdf="cd74hct174.pdf",
    tokens="MR:in Q0:out D0:in D1:in Q1:out D2:in Q2:out GND:gnd CP:in Q3:out D3:in Q4:out D4:in D5:in Q5:out VCC:vcc",
    used={"CP": "D2", "D0": "D3", "Q0": "D4"}, ties={"MR": "H", "D1": "L", "D2": "L", "D3": "L", "D4": "L", "D5": "L"},
    texts={"MR": "Master reset, active LOW. Clears all six flip-flops. Tie HIGH for normal use.", "CP": "Clock. Each Q takes its D value on the rising edge of CP."},
    summary="Six D flip-flops sharing a clock and an active-LOW clear, in one 16-pin package. Only the first flip-flop is used here.",
    specs=[["Clock", "positive edge"], ["Clear", "MR active LOW"]],
    gotchas=["Pin order: MR 1, Q0 2, D0 3, D1 4, Q1 5, D2 6, Q2 7, GND 8, CP 9, Q3 10, D3 11, Q4 12, D4 13, D5 14, Q5 15, VCC 16.",
             "The outputs are not inverted. Unused D inputs are tied LOW so they do not float."],
    inside="Six D flip-flops with a common clock and clear.",
    sketch_name="test_74hct174", sketch=sk_ff("74HCT174 D flip-flop", "Loads D0 and clocks it into Q0."),
    title="Clock a D flip-flop", used_for="pin drawing (Pinout, top view), function table (MR, CP, D)")

add(cid="74hct175", name="74HCT175 quad D flip-flop with clear (DIP-16)", label="74HCT175", sub="TI CD74HCT175", pdf="cd74hct175.pdf",
    tokens="MR:in Q0:out Q0N:out D0:in D1:in Q1N:out Q1:out GND:gnd CP:in Q2:out Q2N:out D2:in D3:in Q3N:out Q3:out VCC:vcc",
    used={"CP": "D2", "D0": "D3", "Q0": "D4"}, ties={"MR": "H", "D1": "L", "D2": "L", "D3": "L"},
    texts={"MR": "Master reset, active LOW. Clears all four flip-flops. Tie HIGH for normal use.", "Q0N": "Inverted output of flip-flop 0 (Q-bar)."},
    summary="Four D flip-flops with true and complementary outputs, a shared clock and an active-LOW clear. Only the first flip-flop is used here.",
    specs=[["Clock", "positive edge"], ["Outputs", "Q and Q-bar for each flip-flop"]],
    gotchas=["Pin order: MR 1, Q0 2, Q0-bar 3, D0 4, D1 5, Q1-bar 6, Q1 7, GND 8, CP 9, Q2 10, Q2-bar 11, D2 12, D3 13, Q3-bar 14, Q3 15, VCC 16.",
             "The complementary outputs (Q-bar) are on pins 3, 6, 11 and 14; use them if you need the inverse of Q."],
    inside="Four D flip-flops with a common clock and clear, and complementary outputs.",
    sketch_name="test_74hct175", sketch=sk_ff("74HCT175 D flip-flop", "Loads D0 and clocks it into Q0."),
    title="Clock a D flip-flop", used_for="pin drawing (Pinout, top view), function table (MR, CP, D)")

add(cid="74hct193", name="74HCT193 4-bit synchronous up/down counter (DIP-16)", label="74HCT193", sub="TI CD74HCT193", pdf="cd74hct193.pdf",
    tokens="P1:in Q1:out Q0:out CPD:in CPU:in Q2:out Q3:out GND:gnd P3:in P2:in PL:in TCU:out TCD:out MR:in P0:in VCC:vcc",
    used={"CPU": "D2", "Q0": "D3", "Q1": "D4", "Q2": "D5", "Q3": "D6"}, ties={"CPD": "H", "PL": "H", "MR": "L", "P0": "L", "P1": "L", "P2": "L", "P3": "L"},
    texts={"CPU": "Count-up clock. The counter goes up one step on each rising edge while CPD is HIGH.",
           "CPD": "Count-down clock. The counter goes down one step on each rising edge while CPU is HIGH.",
           "PL": "Parallel load, active LOW. A LOW loads P0..P3 at once. Tie HIGH to count.",
           "MR": "Master reset, active HIGH. HIGH clears the counter. Tie LOW to count."},
    summary="A 4-bit binary up/down counter with a separate count-up and count-down clock, parallel load and reset.",
    specs=[["Clock", "CPU counts up, CPD counts down, both on the rising edge"], ["Reset", "MR active HIGH"]],
    gotchas=["Pin order: P1 1, Q1 2, Q0 3, CPD 4, CPU 5, Q2 6, Q3 7, GND 8, P3 9, P2 10, PL 11, TCU 12, TCD 13, MR 14, P0 15, VCC 16.",
             "The reset (MR, pin 14) is active HIGH, the opposite of most TI counters. Tie it LOW to count.",
             "The count-down clock (CPD, pin 4) is tied HIGH here so the counter counts up only."],
    inside="Four flip-flops in a synchronous up/down counter with carry and borrow logic.",
    sketch_name="test_74hct193", sketch=sk_count("74HCT193 up counter", "Counts rising edges on CPU (count up) with CPD tied HIGH.", [3, 4, 5, 6], 2, "rising", 16),
    title="Count up with the clock", used_for="pin drawing (Pinout, top view), function table (CPU, CPD, PL, MR)")

add(cid="74hct251", name="74HCT251 8-to-1 data selector/multiplexer, 3-state (DIP-16)", label="74HCT251", sub="TI CD74HCT251", pdf="cd74hct251.pdf",
    tokens="I3:in I2:in I1:in I0:in Y:out YN:out OE:in GND:gnd S2:in S1:in S0:in I7:in I6:in I5:in I4:in VCC:vcc",
    used={"I0": "D2", "I1": "D3", "I2": "D4", "I3": "D5", "S0": "D6", "S1": "D7", "S2": "D8", "Y": "D9"},
    ties={"OE": "L", "I4": "L", "I5": "L", "I6": "L", "I7": "L"},
    texts={"OE": "Output enable, active LOW. LOW enables Y and Y-bar; HIGH puts both in high impedance.", "S0": "Select bit 0 (least significant).",
           "YN": "Inverted output (Y-bar). Not used here.", "Y": "Output Y: the selected data input."},
    summary="Selects one of eight data inputs with three select bits and gives a true and an inverted output. The output is in high impedance when OE is HIGH.",
    specs=[["Select", "S2 S1 S0 choose I0 (000) to I7 (111)"], ["Output enable", "OE active LOW"]],
    gotchas=["Pin order is not the bit order: pin 4 is I0 and pin 1 is I3. The wiring follows the pin names.",
             "The inverted output YN (pin 6) is not wired. Tie OE LOW to enable Y.",
             "Inputs I4 to I7 are tied LOW so they do not float; the sketch only uses I0 to I3."],
    inside="A tree of 3-state multiplexer stages with an address decoder.",
    sketch_name="test_74hct251", sketch='''// 74HCT251 8-to-1 multiplexer. I0..I3 on D2..D5 (I4..I7 tied LOW), S0..S2 on D6..D8, Y read on D9.
// The sketch selects each input in turn and checks Y against the data pattern.
const int I_PIN[4] = {2, 3, 4, 5};
const int S_PIN[3] = {6, 7, 8};
const int Y_PIN = 9;
const int PATTERN[4] = {1, 0, 1, 1};     // I0..I3

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(I_PIN[i], OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(S_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel < 8; sel++) {
    for (int i = 0; i < 3; i++) digitalWrite(S_PIN[i], (sel >> i) & 1);
    for (int i = 0; i < 4; i++) digitalWrite(I_PIN[i], PATTERN[i]);
    delay(5);
    int expected = (sel < 4) ? PATTERN[sel] : 0;     // I4..I7 are tied LOW
    int y = digitalRead(Y_PIN);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
''',
    title="Select one of eight inputs", used_for="pin drawing (Pinout, top view), function table (OE, S2..S0, Y)")

add(cid="74hct257", name="74HCT257 quad 2-to-1 data selector/multiplexer, 3-state (DIP-16)", label="74HCT257", sub="TI CD74HCT257", pdf="cd74hct257.pdf",
    tokens="ABSEL:in 1A:in 1B:in 1Y:out 2A:in 2B:in 2Y:out GND:gnd 3Y:out 3B:in 3A:in 4Y:out 4B:in 4A:in G:in VCC:vcc",
    used={"ABSEL": "D2", "1A": "D3", "1B": "D4", "1Y": "D5"}, ties={"2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L", "G": "L"},
    texts={"ABSEL": "Select. LOW passes the A inputs, HIGH passes the B inputs (to all four channels).",
           "G": "Output enable, active LOW. LOW enables the outputs; HIGH puts them in high impedance."},
    summary="Four 2-input multiplexers that share one select line and one enable. Each output follows A when SELECT is LOW and B when SELECT is HIGH.",
    specs=[["Select", "LOW: A inputs, HIGH: B inputs"], ["Output enable", "G active LOW"]],
    gotchas=["Pin 1 is the select (A/B-bar in the datasheet). Pin 15 is the active-LOW enable G.",
             "Pin 4 is channel 1 output 1Y and pin 5 is channel 2 input 2A: the channel numbers are not in pin order.",
             "The unused channels' inputs are tied LOW so they do not float."],
    inside="Four 2-to-1 multiplexer stages with 3-state outputs and a shared select.",
    sketch_name="test_74hct257", sketch='''// 74HCT257 quad 2-to-1 multiplexer, channel 1. Select on D2 (LOW = A, HIGH = B), A on D3, B on D4, Y on D5.
// G is tied LOW (enabled); channels 2 to 4 are tied LOW. The sketch checks both select states for all A/B pairs.
const int SEL_PIN = 2, A_PIN = 3, B_PIN = 4, Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int combo = 0; combo < 8; combo++) {
    int sel = combo & 1, a = (combo >> 1) & 1, b = (combo >> 2) & 1;
    digitalWrite(SEL_PIN, sel);
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    delay(5);
    int expected = sel ? b : a;
    int y = digitalRead(Y_PIN);
    Serial.print("sel="); Serial.print(sel);
    Serial.print(" A="); Serial.print(a);
    Serial.print(" B="); Serial.print(b);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
''',
    title="Pick A or B with a select line", used_for="pin drawing (Pinout, top view), function table (A/B-bar, G, A, B, Y)")

add(cid="74hct259", name="74HCT259 8-bit addressable latch (DIP-16)", label="74HCT259", sub="TI CD74HCT259", pdf="cd74hct259.pdf",
    tokens="S0:in S1:in S2:in Q0:out Q1:out Q2:out Q3:out GND:gnd Q4:out Q5:out Q6:out Q7:out D:in G:in CLR:in VCC:vcc",
    used={"S0": "D2", "S1": "D3", "S2": "D4", "D": "D5", "Q0": "D6", "Q1": "D7", "Q2": "D8", "Q3": "D9", "CLR": "D10"},
    ties={"G": "L"},
    texts={"S0": "Address bit 0 (least significant). Selects which latch the D input writes to.",
           "CLR": "Clear, active LOW. LOW clears all eight outputs. Driven from D10 in this wiring.",
           "G": "Enable, active LOW. LOW lets the addressed latch follow D.", "D": "Data input. Written into the addressed latch while G is LOW."},
    summary="Eight latches with one data input and a 3-bit address. Only the addressed latch changes; the others keep their values. A LOW clear resets all eight.",
    specs=[["Address", "S2 S1 S0 choose the latch"], ["Clear", "CLR active LOW"]],
    gotchas=["Only the addressed latch follows D; the other seven hold. This is not a decoder: all outputs are visible at once.",
             "Pin 15 is the active-LOW clear. In this wiring it is driven from D10, so the sketch can clear the latches first.",
             "Pin 14 is the active-LOW enable, tied LOW here. Pins 4 to 7 are Q0 to Q3 and pins 9 to 12 are Q4 to Q7."],
    inside="Eight D latches with an address decoder and a common clear.",
    sketch_name="test_74hct259", sketch='''// 74HCT259 addressable latch. S0..S2 on D2..D4, D on D5, Q0..Q3 on D6..D9, CLR on D10 (driven). G is tied LOW.
// The sketch clears all latches, then writes a 1 to each of latches 0..3 in turn and prints the outputs.
const int S_PIN[3] = {2, 3, 4};
const int D_PIN = 5;
const int Q_PIN[4] = {6, 7, 8, 9};
const int CLR_PIN = 10;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(S_PIN[i], OUTPUT);
  pinMode(D_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CLR_PIN, OUTPUT);
  digitalWrite(CLR_PIN, HIGH);
}

void loop() {
  digitalWrite(CLR_PIN, LOW);                  // clear all latches
  delay(2);
  digitalWrite(CLR_PIN, HIGH);
  for (int addr = 0; addr < 4; addr++) {
    for (int i = 0; i < 3; i++) digitalWrite(S_PIN[i], (addr >> i) & 1);
    digitalWrite(D_PIN, HIGH);                 // write a 1 into the addressed latch
    delay(5);
    Serial.print("after writing latch "); Serial.print(addr); Serial.print(": Q0..Q3 = ");
    for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
    Serial.println();
    digitalWrite(D_PIN, LOW);
  }
  Serial.println();
  delay(3000);
}
''',
    title="Write one latch at a time", used_for="pin drawing (Pinout, top view), function table (CLR, G, address, D)")

add(cid="74hct151", name="74HCT151 8-to-1 data selector/multiplexer (DIP-16)", label="74HCT151", sub="TI CD74HCT151", pdf="cd74hct151.pdf",
    tokens="D3:in D2:in D1:in D0:in Y:out W:out G:in GND:gnd C:in B:in A:in D7:in D6:in D5:in D4:in VCC:vcc",
    used={"A": "D2", "B": "D3", "C": "D4", "D0": "D5", "D1": "D6", "D2": "D7", "D3": "D8", "Y": "D9"},
    ties={"G": "L", "D4": "L", "D5": "L", "D6": "L", "D7": "L"},
    texts={"A": "Select bit A (least significant). Chooses one of the eight data inputs with B and C.", "G": "Strobe, active LOW. HIGH forces Y LOW and W HIGH.",
           "W": "Inverted output (W = NOT Y). Not used here.", "Y": "Output Y: the selected data input."},
    summary="Selects one of eight data inputs with three select bits (A, B, C). Gives a true output Y and an inverted output W.",
    specs=[["Select", "C B A choose D0 (000) to D7 (111)"], ["Strobe", "G active LOW"]],
    gotchas=["Pin order is not the data order: pin 4 is D0 and pin 1 is D3. The wiring follows the pin names.",
             "Pin 7 is the active-LOW strobe G. Tie it LOW to enable the output.",
             "Inputs D4 to D7 are tied LOW so they do not float; the sketch only uses D0 to D3."],
    inside="A tree of multiplexer stages with a 3-bit address decoder.",
    sketch_name="test_74hct151", sketch='''// 74HCT151 8-to-1 multiplexer. A, B, C on D2, D3, D4 (A is the least significant select bit).
// D0..D3 on D5..D8, Y on D9. D4..D7 and G are tied LOW. The sketch checks all eight selections.
const int SEL_PIN[3] = {2, 3, 4};
const int D_PIN[4] = {5, 6, 7, 8};
const int Y_PIN = 9;
const int PATTERN[4] = {1, 0, 1, 1};     // D0..D3

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(SEL_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int sel = 0; sel < 8; sel++) {
    for (int i = 0; i < 3; i++) digitalWrite(SEL_PIN[i], (sel >> i) & 1);
    for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], PATTERN[i]);
    delay(5);
    int expected = (sel < 4) ? PATTERN[sel] : 0;     // D4..D7 are tied LOW
    int y = digitalRead(Y_PIN);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
''',
    title="Select one of eight inputs", used_for="pin drawing (Pinout, top view), function table (G, C, B, A, Y, W)")


# ---------------------------------------------------------------- emit
if __name__ == "__main__":
    for c in PARTS:
        make_hct(c)
    print("emitted", len(PARTS))
