"""Batch ac_3 (ti-ac): third 74AC/74ACT batch, 28 parts (14 functions, AC and ACT where a datasheet exists).

Sources: TI datasheets from https://www.ti.com/lit/ds/symlink/<name>.pdf, downloaded and read in the group's scratchpad.
Pin numbers and names come from each DIP drawing (rendered and read), checked against the datasheet's pin table.
Behaviour comes from the function tables (rendered where the text was scrambled).

Parts and what was checked:
  74ACT157            CD74ACT157 Figure 4-2 (D, N, PW drawing) + function table (Table 7-1).
  74ACT175            CD74ACT175 Figure 4-1 (D or N drawing) + function table (Table 7-1).
  74AC241, 74ACT241   SN74AC241 / SN74ACT241 Figure 3-1 and pin table; CD74ACT241 Figure 3-2 rendered larger, same pins.
                      Function table (Table 6-1): 1OE active LOW, 2OE active HIGH, non-inverting.
  74AC257, 74ACT257   CD74AC257 / CD74ACT257 Figure 3-1 (DIP) + pin table + truth table (Table 6-1). OE active LOW.
  74AC273, 74ACT273   CD74AC273 Figure 3-1 (DIP) + truth table (Table 6-1). MR active LOW, asynchronous.
  74AC374, 74ACT374   CD74AC374 Figure 3-1 (DIP) + pin table + truth table (Table 6-1). OE active LOW.
  74AC540, 74ACT540   CD74AC540 Figure 3-1 (DIP) rendered close-up. The datasheet's Table 3-1 is a copy of the 273 table;
                      it was NOT used. Truth table (Table 6-1): inverting, OE1 and OE2 both active LOW.
  74AC541, 74ACT541   CD74AC541 Figure 3-2 (DIP) rendered close-up. Truth table (Table 6-2): non-inverting.
  74AC563, 74ACT563   SN74AC563 / SN74ACT563 Figure (DIP) rendered from page 1 + FUNCTION TABLE. Inverting outputs.
  74AC564, 74ACT564   SN74AC564 / SN74ACT564 Figure 3-1 (DIP) + function table (Table 6-1). Inverting outputs.
  74AC573, 74ACT573   SN74AC573 / SN74ACT573 Figure 4-1 (DIP) + function table (Table 7-1). Non-inverting.
  74AC251             CD74AC251 Figure 3-1 (the datasheet only draws the D, SOIC-16 package; same pin numbers on the DIP)
                      + truth table (Table 6-1).
  74AC280, 74ACT280   CD74AC280 / CD74ACT280 pinout on page 1 (DIP-14), rendered and read.
  74AC283, 74ACT283   CD74AC283 / CD74ACT283 Figure 3-1 (DIP) + pin table. Behaviour from the description (4-bit adder).
  74AC299, 74ACT299   CD74AC299 Figure 3-1 (terminal assignment) + Table 6-1 (mode select, rendered) + I/O table.
  74AC323             Same datasheet as the 299 (CD74AC323 is named on it). Its MR is synchronous (text, section 2).

Left out (not reached or not readable): 74AC/ACT646 and 74AC/ACT652 (scanned Harris pages: the function tables are
complex and not confidently modelled this round), 74ACT251 (no TI datasheet reachable), 74AC563 DIP was included.

Families:
  SN74AC...   2 V to 6 V supply, CMOS input levels (VIH min 3.15 V and VIL max 1.35 V at VCC 4.5 V).
  SN74ACT...  4.5 V to 5.5 V supply, TTL input levels (VIH min 2 V, VIL max 0.8 V).
  CD74AC...   1.5 V to 5.5 V supply (datasheet features), noise immunity balanced at 30% of VCC.
  CD74ACT...  4.5 V to 5.5 V supply, TTL-voltage compatible inputs.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm rows; DIP-14 for the 280).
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
                     f"follow the {c['sub']} datasheet's drawing and pin table. {c.get('notes', '')} Body length and width are "
                     "derived from the pitch; body height, lead shape and the marking text are approximate.").strip(),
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


def sk(title, body):
    return f"// {title}\n" + body.lstrip("\n")


def add(cid, src, fam, label, pdf, family_name, name, summary, inside, spec, specs, gotchas, used, ties, sketch,
        sketch_name, used_for, sub=None, notes=""):
    PARTS.append(dict(cid=cid, src=src, fam=fam, label=label, sub=sub or f"TI {label}", pdf=pdf, family_name=family_name,
                      name=name, summary=summary, inside=inside, spec=spec, specs=specs, gotchas=gotchas, used=used,
                      ties=ties, title=sketch.split("\n", 1)[0][3:].strip(), sketch_name=sketch_name, sketch=sketch,
                      used_for=used_for, notes=notes))


# ------------------------------------------------------------------ 157 quad 2-to-1 mux (16-pin)
SPEC157 = [
    ("S", "A/B (select)", "in", "Select input. LOW chooses the A inputs (1A to 4A); HIGH chooses the B inputs (1B to 4B)."),
    ("1A", "1A", "in", "Channel 1, data input A."),
    ("1B", "1B", "in", "Channel 1, data input B."),
    ("1Y", "1Y", "out", "Channel 1, data output."),
    ("2A", "2A", "in", "Channel 2, data input A."),
    ("2B", "2B", "in", "Channel 2, data input B."),
    ("2Y", "2Y", "out", "Channel 2, data output."),
    ("GND", "GND", "gnd", ""),
    ("3Y", "3Y", "out", "Channel 3, data output."),
    ("3B", "3B", "in", "Channel 3, data input B."),
    ("3A", "3A", "in", "Channel 3, data input A."),
    ("4Y", "4Y", "out", "Channel 4, data output."),
    ("4B", "4B", "in", "Channel 4, data input B."),
    ("4A", "4A", "in", "Channel 4, data input A."),
    ("G", "G (output strobe, active low)", "in", "Output strobe, active LOW. HIGH forces all four outputs LOW. Tied LOW here (enabled)."),
    ("VCC", "VCC", "vcc", ""),
]
USED157 = [("S", "D2"), ("1A", "D3"), ("1B", "D4"), ("1Y", "D5")]
TIES157 = [("G", "L"), ("2A", "L"), ("2B", "L"), ("3A", "L"), ("3B", "L"), ("4A", "L"), ("4B", "L")]
SK157 = sk("CD74ACT157: quad 2-to-1 mux, channel 1 used", r"""
// Select A/B (pin 1) on D2. Channel 1 data A (pin 2) on D3, data B (pin 3) on D4, output 1Y (pin 4) read on D5.
// Strobe G (pin 15) is active LOW and tied LOW here, so the output is enabled.
// Channels 2 to 4 have their data inputs tied LOW.
const int S_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  pinMode(S_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    for (int a = 0; a < 2; a++) {
      for (int b = 0; b < 2; b++) {
        digitalWrite(S_PIN, sel);
        digitalWrite(A_PIN, a);
        digitalWrite(B_PIN, b);
        delay(5);
        int expected = sel ? b : a;
        int y = digitalRead(Y_PIN);
        Serial.print("S=");
        Serial.print(sel);
        Serial.print(" A=");
        Serial.print(a);
        Serial.print(" B=");
        Serial.print(b);
        Serial.print("  1Y=");
        Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }
    }
  }
  Serial.println("---");
  delay(3000);
}
""")
add(cid="74act157", src="CD", fam="ACT", label="CD74ACT157", pdf="cd74act157.pdf", family_name="74ACT quad 2-to-1 multiplexer",
    name="CD74ACT157 quad 2-to-1 data selector/multiplexer",
    summary="Four 2-to-1 selectors sharing one select line, in TTL-compatible ACT logic. The select line picks the A or the B "
            "input for all four channels at once, and the strobe forces every output LOW.",
    inside="Four 2-input multiplexers sharing one select input (A/B) and one active-LOW strobe (G).",
    spec=SPEC157, specs=[["Select", "A/B: LOW = A inputs, HIGH = B inputs"], ["Strobe", "G, active LOW"]],
    gotchas=["The strobe is active LOW. G HIGH forces every output LOW (it is not high impedance); G LOW enables the mux.",
             "The datasheet's TYPE column lists 1Y to 4Y as inputs (I). They are outputs, as the drawing and function table show.",
             "The datasheet also draws a BQB (WQFN) package with different pin numbers. This DIP uses the D, N, PW numbering."],
    used=USED157, ties=TIES157, sketch=SK157, sketch_name="mux157_act",
    used_for="DIP drawing (Figure 4-2, D, N, PW package), pin table and function table (Table 7-1)")

# ------------------------------------------------------------------ 175 quad D flip-flop (16-pin)
SPEC175 = [
    ("CLR", "CLR (active low)", "in", "Asynchronous clear, active LOW. Forces all Q outputs LOW while held LOW, regardless of CLK."),
    ("1Q", "1Q", "out", "Flip-flop 1 true output."),
    ("1QN", "1Q (inverted)", "out", "Flip-flop 1 complementary output (overbar Q)."),
    ("1D", "1D", "in", "Flip-flop 1 data input. Loaded on the rising edge of CLK."),
    ("2D", "2D", "in", "Flip-flop 2 data input. Loaded on the rising edge of CLK."),
    ("2QN", "2Q (inverted)", "out", "Flip-flop 2 complementary output."),
    ("2Q", "2Q", "out", "Flip-flop 2 true output."),
    ("GND", "GND", "gnd", ""),
    ("CLK", "CLK", "in", "Clock for all four flip-flops. Data is loaded on the rising edge."),
    ("3Q", "3Q", "out", "Flip-flop 3 true output."),
    ("3QN", "3Q (inverted)", "out", "Flip-flop 3 complementary output."),
    ("3D", "3D", "in", "Flip-flop 3 data input."),
    ("4D", "4D", "in", "Flip-flop 4 data input."),
    ("4QN", "4Q (inverted)", "out", "Flip-flop 4 complementary output."),
    ("4Q", "4Q", "out", "Flip-flop 4 true output."),
    ("VCC", "VCC", "vcc", ""),
]
USED175 = [("CLK", "D2"), ("1D", "D3"), ("1Q", "D4")]
TIES175 = [("CLR", "H"), ("2D", "L"), ("3D", "L"), ("4D", "L")]
SK175 = sk("CD74ACT175: quad D flip-flop, flip-flop 1 used", r"""
// CLK (pin 9) on D2, 1D (pin 4) on D3, 1Q (pin 2) read on D4. CLR (pin 1) is tied HIGH (not cleared).
// Each rising CLK edge copies 1D to 1Q. The loop drives 1D, pulses CLK and checks 1Q.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    int q = digitalRead(Q_PIN);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    Serial.print("1D=");
    Serial.print(d);
    Serial.print("  1Q after rising edge=");
    Serial.println(q == d ? "ok" : "MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
add(cid="74act175", src="CD", fam="ACT", label="CD74ACT175", pdf="cd74act175.pdf", family_name="74ACT quad D flip-flop",
    name="CD74ACT175 quad D-type flip-flop with clear",
    summary="Four D flip-flops sharing one clock and one active-LOW clear, in TTL-compatible ACT logic. Each rising clock edge "
            "loads the four D inputs; each flip-flop has true and complementary outputs.",
    inside="Four D-type edge-triggered flip-flops with a common clock, a common asynchronous active-LOW clear, and complementary outputs.",
    spec=SPEC175, specs=[["Clock", "Rising edge"], ["Clear", "CLR, active LOW, asynchronous"], ["Outputs", "Q and Q-bar per flip-flop"]],
    gotchas=["CLR is asynchronous: while it is LOW, all Q outputs are LOW without any clock edge.",
             "Data is loaded only on the rising edge of CLK. A D input that changes between edges does not reach Q.",
             "Each flip-flop has an inverted output (the overbar pins). Do not wire it as a true output by mistake."],
    used=USED175, ties=TIES175, sketch=SK175, sketch_name="ff175_act",
    used_for="DIP drawing (Figure 4-1, D or N package), pin table (Table 4-1), function table (Table 7-1)")

# ------------------------------------------------------------------ 241 octal buffer (20-pin), SN74AC241 / SN74ACT241
SPEC241 = [
    ("1OE", "1OE (active low)", "in", "Output enable for bank 1 (inputs 1A1 to 1A4). LOW enables the outputs; HIGH makes them high impedance. Tied LOW here (enabled)."),
    ("1A1", "1A1", "in", "Bank 1 data input, channel 1. Driven from the Uno in this example."),
    ("2Y4", "2Y4", "out", "Bank 2 output, channel 4. Not wired."),
    ("1A2", "1A2", "in", "Bank 1 data input, channel 2. Tied LOW here."),
    ("2Y3", "2Y3", "out", "Bank 2 output, channel 3. Not wired."),
    ("1A3", "1A3", "in", "Bank 1 data input, channel 3. Tied LOW here."),
    ("2Y2", "2Y2", "out", "Bank 2 output, channel 2. Not wired."),
    ("1A4", "1A4", "in", "Bank 1 data input, channel 4. Tied LOW here."),
    ("2Y1", "2Y1", "out", "Bank 2 output, channel 1. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("2A1", "2A1", "in", "Bank 2 data input, channel 1. Tied LOW here."),
    ("1Y4", "1Y4", "out", "Bank 1 output, channel 4. Not wired."),
    ("2A2", "2A2", "in", "Bank 2 data input, channel 2. Tied LOW here."),
    ("1Y3", "1Y3", "out", "Bank 1 output, channel 3. Not wired."),
    ("2A3", "2A3", "in", "Bank 2 data input, channel 3. Tied LOW here."),
    ("1Y2", "1Y2", "out", "Bank 1 output, channel 2. Not wired."),
    ("2A4", "2A4", "in", "Bank 2 data input, channel 4. Tied LOW here."),
    ("1Y1", "1Y1", "out", "Bank 1 output, channel 1. Read by the Uno in this example."),
    ("2OE", "2OE (active high)", "in", "Output enable for bank 2 (inputs 2A1 to 2A4). HIGH enables the outputs; LOW makes them high impedance. Tied LOW here (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
USED241 = [("1A1", "D2"), ("1Y1", "D3")]
TIES241 = [("1OE", "L"), ("1A2", "L"), ("1A3", "L"), ("1A4", "L"), ("2OE", "L"),
           ("2A1", "L"), ("2A2", "L"), ("2A3", "L"), ("2A4", "L")]
SK241 = sk("SN74AC241 / SN74ACT241: octal buffer, bank 1 channel 1 used", r"""
// 1OE (pin 1) is active LOW and tied LOW here, so bank 1 is enabled.
// Input 1A1 (pin 2) is driven from D2. Output 1Y1 (pin 18) is read on D3.
// Bank 2 is disabled: its enable 2OE (pin 19) is active HIGH and tied LOW.
const int A_PIN = 2;
const int Y_PIN = 3;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(A_PIN, level);
    delay(10);
    int y = digitalRead(Y_PIN);
    Serial.print("1A1=");
    Serial.print(level);
    Serial.print("  1Y1=");
    Serial.print(y);
    Serial.println(y == level ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
for fam in ("AC", "ACT"):
    lab = f"SN74{fam}241"
    add(cid=f"74{fam.lower()}241", src="SN", fam=fam, label=lab, pdf=f"sn74{fam.lower()}241.pdf",
        family_name=f"74{fam} octal buffer/line driver, 3-state",
        name=f"{lab} octal buffer/line driver, non-inverting, 3-state outputs",
        summary="Two banks of four non-inverting buffers, each with 3-state outputs. Bank 1 is enabled by a LOW on 1OE, bank 2 "
                "by a HIGH on 2OE. A disabled bank's outputs float (high impedance).",
        inside="Eight non-inverting buffers in two banks of four. Bank 1 has an active-LOW enable (1OE); bank 2 has an active-HIGH enable (2OE).",
        spec=SPEC241, specs=[["Output enable", "1OE active LOW, 2OE active HIGH"], ["Logic", "Non-inverting"], ["Outputs", "3-state"]],
        gotchas=["The two enables have opposite polarity: 1OE is active LOW and 2OE is active HIGH. Check each one before you tie it.",
                 "A disabled bank's outputs are high impedance (Z), not LOW. An LED on a Z output stays dark only because nothing drives it.",
                 "Do not enable two banks onto one bus with opposite data; the outputs fight each other.",
                 "Unlike the 240, these buffers do NOT invert: an input HIGH gives an output HIGH."],
        used=USED241, ties=TIES241, sketch=SK241, sketch_name=f"buffer241_{fam.lower()}",
        used_for="pin layout (Figure 3-1 and Table 3-1) and function table (Table 6-1) of the SN74AC241 datasheet; "
                 "SN74ACT241 datasheet for the ACT version (same pin table and function table)",
        notes="The CD74ACT241 datasheet's Figure 3-2 (larger render) shows the same pin positions.")

# ------------------------------------------------------------------ 257 quad 2-to-1 mux with OE (16-pin), CD74AC257 / ACT257
SPEC257 = [
    ("S", "S (select)", "in", "Select input. LOW chooses the 0 inputs (1I0 to 4I0); HIGH chooses the 1 inputs (1I1 to 4I1)."),
    ("1I0", "1I0", "in", "Channel 1, input 0."),
    ("1I1", "1I1", "in", "Channel 1, input 1."),
    ("1Y", "1Y", "out", "Channel 1 output (true, not inverted)."),
    ("2I0", "2I0", "in", "Channel 2, input 0."),
    ("2I1", "2I1", "in", "Channel 2, input 1."),
    ("2Y", "2Y", "out", "Channel 2 output."),
    ("GND", "GND", "gnd", ""),
    ("3Y", "3Y", "out", "Channel 3 output."),
    ("3I1", "3I1", "in", "Channel 3, input 1."),
    ("3I0", "3I0", "in", "Channel 3, input 0."),
    ("4Y", "4Y", "out", "Channel 4 output."),
    ("4I1", "4I1", "in", "Channel 4, input 1."),
    ("4I0", "4I0", "in", "Channel 4, input 0."),
    ("OE", "OE (active low)", "in", "Output enable, active LOW. HIGH forces all four outputs to high impedance. Tied LOW here (enabled)."),
    ("VCC", "VCC", "vcc", ""),
]
USED257 = [("S", "D2"), ("1I0", "D3"), ("1I1", "D4"), ("1Y", "D5")]
TIES257 = [("OE", "L"), ("2I0", "L"), ("2I1", "L"), ("3I0", "L"), ("3I1", "L"), ("4I0", "L"), ("4I1", "L")]
SK257 = sk("CD74AC257 / CD74ACT257: quad 2-to-1 mux with OE, channel 1 used", r"""
// Select S (pin 1) on D2. Channel 1 input 0 (pin 2) on D3, input 1 (pin 3) on D4, output 1Y (pin 4) read on D5.
// OE (pin 15) is active LOW and tied LOW here, so the outputs are enabled.
// Channels 2 to 4 have their inputs tied LOW.
const int S_PIN = 2;
const int I0_PIN = 3;
const int I1_PIN = 4;
const int Y_PIN = 5;

void setup() {
  pinMode(S_PIN, OUTPUT);
  pinMode(I0_PIN, OUTPUT);
  pinMode(I1_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    for (int i0 = 0; i0 < 2; i0++) {
      for (int i1 = 0; i1 < 2; i1++) {
        digitalWrite(S_PIN, sel);
        digitalWrite(I0_PIN, i0);
        digitalWrite(I1_PIN, i1);
        delay(5);
        int expected = sel ? i1 : i0;
        int y = digitalRead(Y_PIN);
        Serial.print("S=");
        Serial.print(sel);
        Serial.print(" 1I0=");
        Serial.print(i0);
        Serial.print(" 1I1=");
        Serial.print(i1);
        Serial.print("  1Y=");
        Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }
    }
  }
  Serial.println("---");
  delay(3000);
}
""")
for fam in ("AC", "ACT"):
    add(cid=f"74{fam.lower()}257", src="CD", fam=fam, label=f"CD74{fam}257", pdf=f"cd74{fam.lower()}257.pdf",
        family_name=f"74{fam} quad 2-to-1 multiplexer with 3-state outputs",
        name=f"CD74{fam}257 quad 2-to-1 data selector/multiplexer, 3-state outputs",
        summary="Four 2-to-1 selectors sharing one select line and one active-LOW output enable. Select picks input 0 or input 1 "
                "for all four channels; OE HIGH puts every output in high impedance.",
        inside="Four 2-input multiplexers sharing one select input (S) and one active-LOW output enable (OE). Outputs are 3-state.",
        spec=SPEC257, specs=[["Select", "S: LOW = input 0, HIGH = input 1"], ["Output enable", "OE, active LOW"], ["Outputs", "3-state, true (not inverted)"]],
        gotchas=["OE is active LOW. OE HIGH makes all outputs high impedance (Z), not LOW.",
                 "The datasheet also covers the CD74ACT258, which has INVERTED outputs. The 257 does not invert.",
                 "The datasheet's TYPE column lists the outputs as inputs for some channels. The drawing and truth table show them as outputs."],
        used=USED257, ties=TIES257, sketch=SK257, sketch_name=f"mux257_{fam.lower()}",
        used_for="DIP drawing (Figure 3-1, D, N, PW package), pin table (Table 3-1), truth table (Table 6-1)")

# ------------------------------------------------------------------ 273 octal D flip-flop with reset (20-pin)
SPEC273 = [
    ("MR", "MR (active low)", "in", "Master reset, active LOW. Clears all Q outputs to LOW while held LOW, independent of the clock. Tied HIGH here (not reset)."),
    ("Q0", "Q0", "out", "Output Q0."),
    ("D0", "D0", "in", "Data input D0. Loaded on the rising edge of CP."),
    ("D1", "D1", "in", "Data input D1. Tied LOW here."),
    ("Q1", "Q1", "out", "Output Q1. Not wired."),
    ("Q2", "Q2", "out", "Output Q2. Not wired."),
    ("D2", "D2", "in", "Data input D2. Tied LOW here."),
    ("D3", "D3", "in", "Data input D3. Tied LOW here."),
    ("Q3", "Q3", "out", "Output Q3. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("CP", "CP (clock)", "in", "Clock. Each rising edge loads the D inputs into the Q outputs."),
    ("Q4", "Q4", "out", "Output Q4. Not wired."),
    ("D4", "D4", "in", "Data input D4. Tied LOW here."),
    ("D5", "D5", "in", "Data input D5. Tied LOW here."),
    ("Q5", "Q5", "out", "Output Q5. Not wired."),
    ("Q6", "Q6", "out", "Output Q6. Not wired."),
    ("D6", "D6", "in", "Data input D6. Tied LOW here."),
    ("D7", "D7", "in", "Data input D7. Tied LOW here."),
    ("Q7", "Q7", "out", "Output Q7. Not wired."),
    ("VCC", "VCC", "vcc", ""),
]
USED273 = [("CP", "D2"), ("D0", "D3"), ("Q0", "D4")]
TIES273 = [("MR", "H"), ("D1", "L"), ("D2", "L"), ("D3", "L"), ("D4", "L"), ("D5", "L"), ("D6", "L"), ("D7", "L")]
SK273 = sk("CD74AC273 / CD74ACT273: octal D flip-flop, flip-flop 0 used", r"""
// Clock CP (pin 11) on D2. Data D0 (pin 3) on D3. Output Q0 (pin 2) read on D4.
// MR (pin 1) is tied HIGH, so the reset is not active. Other data inputs are tied LOW.
const int CP_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(CP_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CP_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CP_PIN, HIGH);
    delay(5);
    int q = digitalRead(Q_PIN);
    digitalWrite(CP_PIN, LOW);
    delay(5);
    Serial.print("D0=");
    Serial.print(d);
    Serial.print("  Q0 after rising edge=");
    Serial.println(q == d ? "ok" : "MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
for fam in ("AC", "ACT"):
    add(cid=f"74{fam.lower()}273", src="CD", fam=fam, label=f"CD74{fam}273", pdf=f"cd74{fam.lower()}273.pdf",
        family_name=f"74{fam} octal D flip-flop with reset",
        name=f"CD74{fam}273 octal D-type flip-flop with reset",
        summary="Eight D flip-flops sharing one rising-edge clock and one active-LOW master reset. Each clock edge copies the D "
                "inputs to the Q outputs; a LOW on MR clears them at any time.",
        inside="Eight D-type flip-flops with a common rising-edge clock (CP) and a common asynchronous active-LOW master reset (MR).",
        spec=SPEC273, specs=[["Clock", "CP, rising edge"], ["Reset", "MR, active LOW, asynchronous"], ["Outputs", "Q, true, not 3-state"]],
        gotchas=["MR is asynchronous: a LOW clears all Q outputs at once, without a clock edge. Tie it HIGH when you do not want a reset.",
                 "Data is copied on the rising edge of CP only. A D input that changes between edges does not reach Q.",
                 "All eight D inputs must be tied to a level or driven. A floating D input is not a valid logic level."],
        used=USED273, ties=TIES273, sketch=SK273, sketch_name=f"ff273_{fam.lower()}",
        used_for="DIP drawing (Figure 3-1, PDIP and SOIC) and pin table (Table 3-1, pin names), truth table (Table 6-1)")

# ------------------------------------------------------------------ 374 octal D flip-flop, 3-state (20-pin)
SPEC374 = [
    ("OE", "OE (active low)", "in", "Output enable, active LOW. LOW lets the Q outputs drive; HIGH makes them high impedance. Tied LOW here (enabled)."),
    ("1Q", "1Q", "out", "Output 1. Read by the Uno in this example."),
    ("1D", "1D", "in", "Data input 1. Loaded on the rising edge of CLK."),
    ("2D", "2D", "in", "Data input 2. Tied LOW here."),
    ("2Q", "2Q", "out", "Output 2. Not wired."),
    ("3Q", "3Q", "out", "Output 3. Not wired."),
    ("3D", "3D", "in", "Data input 3. Tied LOW here."),
    ("4D", "4D", "in", "Data input 4. Tied LOW here."),
    ("4Q", "4Q", "out", "Output 4. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("CLK", "CLK (clock)", "in", "Clock. The eight D inputs are copied to the Q outputs on each rising edge."),
    ("5Q", "5Q", "out", "Output 5. Not wired."),
    ("5D", "5D", "in", "Data input 5. Tied LOW here."),
    ("6D", "6D", "in", "Data input 6. Tied LOW here."),
    ("6Q", "6Q", "out", "Output 6. Not wired."),
    ("7Q", "7Q", "out", "Output 7. Not wired."),
    ("7D", "7D", "in", "Data input 7. Tied LOW here."),
    ("8D", "8D", "in", "Data input 8. Tied LOW here."),
    ("8Q", "8Q", "out", "Output 8. Not wired."),
    ("VCC", "VCC", "vcc", ""),
]
USED374 = [("CLK", "D2"), ("1D", "D3"), ("1Q", "D4")]
TIES374 = [("OE", "L"), ("2D", "L"), ("3D", "L"), ("4D", "L"), ("5D", "L"), ("6D", "L"), ("7D", "L"), ("8D", "L")]
SK374 = sk("CD74AC374 / CD74ACT374: octal D flip-flop, flip-flop 1 used", r"""
// CLK (pin 11) on D2. Data 1D (pin 3) on D3. Output 1Q (pin 2) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// The loop changes D while CLK is LOW: Q must not follow until the next rising edge.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    int q = digitalRead(Q_PIN);
    digitalWrite(CLK_PIN, LOW);
    digitalWrite(D_PIN, !d);
    delay(5);
    int held = digitalRead(Q_PIN);
    Serial.print("1D=");
    Serial.print(d);
    Serial.print("  1Q after edge=");
    Serial.print(q);
    Serial.print("  1Q with D changed and CLK low=");
    Serial.println(held == q ? "held (ok)" : "CHANGED (MISMATCH)");
  }
  Serial.println("---");
  delay(2000);
}
""")
for fam in ("AC", "ACT"):
    add(cid=f"74{fam.lower()}374", src="CD", fam=fam, label=f"CD74{fam}374", pdf=f"cd74{fam.lower()}374.pdf",
        family_name=f"74{fam} octal D flip-flop, 3-state outputs",
        name=f"CD74{fam}374 octal D-type flip-flop with 3-state outputs",
        summary="Eight D flip-flops sharing one rising-edge clock and one active-LOW output enable. Each rising clock edge loads "
                "the D inputs; the enable only controls whether the outputs drive the pins.",
        inside="Eight D-type edge-triggered flip-flops with a common clock (CLK) and an active-LOW output enable (OE) on 3-state outputs.",
        spec=SPEC374, specs=[["Clock", "CLK, rising edge"], ["Output enable", "OE, active LOW"], ["Outputs", "Q, true, 3-state"]],
        gotchas=["OE is active LOW. OE HIGH puts the outputs in high impedance (Z); it does not clear the flip-flops.",
                 "The flip-flops keep clocking while the outputs are in Z. Data loaded while disabled appears when OE goes LOW.",
                 "Data is copied only on the rising edge of CLK. Changing D between edges has no effect on Q."],
        used=USED374, ties=TIES374, sketch=SK374, sketch_name=f"ff374_{fam.lower()}",
        used_for="DIP drawing (Figure 3-1, PDIP and SOIC), pin table (Table 3-1), truth table (Table 6-1)",
        notes="The datasheet's pin table has the pin names; they match the drawing.")

# ------------------------------------------------------------------ 540 / 541 octal buffers (20-pin)
SPEC540 = [
    ("OE1", "OE1 (active low)", "in", "Output enable 1, active LOW. Both OE1 and OE2 must be LOW for the outputs to drive. Tied LOW here."),
    ("A0", "A0", "in", "Data input A0. Driven from the Uno in this example."),
    ("A1", "A1", "in", "Data input A1. Tied LOW here."),
    ("A2", "A2", "in", "Data input A2. Tied LOW here."),
    ("A3", "A3", "in", "Data input A3. Tied LOW here."),
    ("A4", "A4", "in", "Data input A4. Tied LOW here."),
    ("A5", "A5", "in", "Data input A5. Tied LOW here."),
    ("A6", "A6", "in", "Data input A6. Tied LOW here."),
    ("A7", "A7", "in", "Data input A7. Tied LOW here."),
    ("GND", "GND", "gnd", ""),
    ("Y7", "Y7 (inverted)", "out", "Output Y7, inverted from A7. Not wired."),
    ("Y6", "Y6 (inverted)", "out", "Output Y6, inverted from A6. Not wired."),
    ("Y5", "Y5 (inverted)", "out", "Output Y5, inverted from A5. Not wired."),
    ("Y4", "Y4 (inverted)", "out", "Output Y4, inverted from A4. Not wired."),
    ("Y3", "Y3 (inverted)", "out", "Output Y3, inverted from A3. Not wired."),
    ("Y2", "Y2 (inverted)", "out", "Output Y2, inverted from A2. Not wired."),
    ("Y1", "Y1 (inverted)", "out", "Output Y1, inverted from A1. Not wired."),
    ("Y0", "Y0 (inverted)", "out", "Output Y0, inverted from A0. Read by the Uno in this example."),
    ("OE2", "OE2 (active low)", "in", "Output enable 2, active LOW. Both OE1 and OE2 must be LOW. Tied LOW here."),
    ("VCC", "VCC", "vcc", ""),
]
SPEC541 = [(pid, pid if pid.startswith("Y") else name, kind,
            text.replace(", inverted from ", ", same polarity as ") if pid.startswith("Y") else text)
           for (pid, name, kind, text) in SPEC540]
USED54X = [("A0", "D2"), ("Y0", "D3")]
TIES54X = [("OE1", "L"), ("OE2", "L"), ("A1", "L"), ("A2", "L"), ("A3", "L"), ("A4", "L"), ("A5", "L"), ("A6", "L"), ("A7", "L")]
SK540 = sk("CD74AC540 / CD74ACT540: octal inverting buffer, channel 0 used", r"""
// Both output enables (OE1 pin 1, OE2 pin 19) are active LOW and tied LOW here, so the outputs are enabled.
// Input A0 (pin 2) is driven from D2. Output Y0 (pin 18) is read on D3. The output is INVERTED.
// Inputs A1 to A7 are tied LOW and their outputs are not read.
const int A_PIN = 2;
const int Y_PIN = 3;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(A_PIN, level);
    delay(10);
    int y = digitalRead(Y_PIN);
    Serial.print("A0=");
    Serial.print(level);
    Serial.print("  Y0=");
    Serial.print(y);
    Serial.println(y == !level ? "  ok (inverted)" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
SK541 = sk("CD74AC541 / CD74ACT541: octal buffer, channel 0 used", r"""
// Both output enables (OE1 pin 1, OE2 pin 19) are active LOW and tied LOW here, so the outputs are enabled.
// Input A0 (pin 2) is driven from D2. Output Y0 (pin 18) is read on D3. The output is NOT inverted.
// Inputs A1 to A7 are tied LOW and their outputs are not read.
const int A_PIN = 2;
const int Y_PIN = 3;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(A_PIN, level);
    delay(10);
    int y = digitalRead(Y_PIN);
    Serial.print("A0=");
    Serial.print(level);
    Serial.print("  Y0=");
    Serial.print(y);
    Serial.println(y == level ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
for fam in ("AC", "ACT"):
    add(cid=f"74{fam.lower()}540", src="CD", fam=fam, label=f"CD74{fam}540", pdf=f"cd74{fam.lower()}540.pdf",
        family_name=f"74{fam} octal inverting buffer, 3-state",
        name=f"CD74{fam}540 octal buffer/line driver, inverting, 3-state outputs",
        summary="Eight inverting buffers in two banks of four, each bank with its own active-LOW enable. A HIGH input gives a "
                "LOW output; when either enable is HIGH the outputs float.",
        inside="Eight inverting buffers split into two banks of four. Each bank has an active-LOW enable and 3-state outputs.",
        spec=SPEC540, specs=[["Output enable", "OE1 and OE2, both active LOW"], ["Logic", "Inverting"], ["Outputs", "3-state"]],
        gotchas=["These buffers INVERT. A HIGH input gives a LOW output. Use the 541 if you want the same polarity.",
                 "Both enables must be LOW. If either OE1 or OE2 is HIGH, that output is high impedance (Z), not LOW.",
                 "Never drive two buffers onto one bus with opposite data; the outputs fight each other."],
        used=USED54X, ties=TIES54X, sketch=SK540, sketch_name=f"buffer540_{fam.lower()}",
        used_for="DIP drawing (Figure 3-1, close-up render), truth table (Table 6-1, both OE1 and OE2 active LOW)",
        notes="Pin names and numbers come from the drawing. The datasheet's Table 3-1 is a copy of the 273 table (flip-flop "
              "names) and was not used.")
    add(cid=f"74{fam.lower()}541", src="CD", fam=fam, label=f"CD74{fam}541", pdf=f"cd74{fam.lower()}541.pdf",
        family_name=f"74{fam} octal buffer, 3-state",
        name=f"CD74{fam}541 octal buffer/line driver, non-inverting, 3-state outputs",
        summary="Eight non-inverting buffers in two banks of four, each bank with its own active-LOW enable. The pin layout is the "
                "same as the 540; the difference is that the outputs are not inverted.",
        inside="Eight non-inverting buffers split into two banks of four. Each bank has an active-LOW enable and 3-state outputs.",
        spec=SPEC541, specs=[["Output enable", "OE1 and OE2, both active LOW"], ["Logic", "Non-inverting"], ["Outputs", "3-state"]],
        gotchas=["These buffers do NOT invert: an input HIGH gives an output HIGH. The 540 is the inverting part with the same pins.",
                 "Both enables must be LOW. If either OE1 or OE2 is HIGH, that output is high impedance (Z), not LOW.",
                 "Never drive two buffers onto one bus with opposite data; the outputs fight each other."],
        used=USED54X, ties=TIES54X, sketch=SK541, sketch_name=f"buffer541_{fam.lower()}",
        used_for="DIP drawing (Figure 3-2, close-up render), truth table (Table 6-2, both OE1 and OE2 active LOW)",
        notes="Pin names and numbers come from the drawing. The datasheet's Table 3-1 is a copy of the 273 table and was not used.")

# ------------------------------------------------------------------ 563 / 564 / 573 latches and flip-flops, SN parts
SPEC563 = [
    ("OE", "OE (active low)", "in", "Output enable, active LOW. HIGH forces all eight outputs to high impedance. Tied LOW here (enabled)."),
    ("1D", "1D", "in", "Data input 1. Read while LE is HIGH."),
    ("2D", "2D", "in", "Data input 2. Tied LOW here."),
    ("3D", "3D", "in", "Data input 3. Tied LOW here."),
    ("4D", "4D", "in", "Data input 4. Tied LOW here."),
    ("5D", "5D", "in", "Data input 5. Tied LOW here."),
    ("6D", "6D", "in", "Data input 6. Tied LOW here."),
    ("7D", "7D", "in", "Data input 7. Tied LOW here."),
    ("8D", "8D", "in", "Data input 8. Tied LOW here."),
    ("GND", "GND", "gnd", ""),
    ("LE", "LE (latch enable)", "in", "Latch enable. HIGH: the latch is transparent and the outputs follow D. LOW: the outputs hold the last value."),
    ("8QN", "8Q (inverted)", "out", "Output 8, inverted from D8. Not wired."),
    ("7QN", "7Q (inverted)", "out", "Output 7, inverted from D7. Not wired."),
    ("6QN", "6Q (inverted)", "out", "Output 6, inverted from D6. Not wired."),
    ("5QN", "5Q (inverted)", "out", "Output 5, inverted from D5. Not wired."),
    ("4QN", "4Q (inverted)", "out", "Output 4, inverted from D4. Not wired."),
    ("3QN", "3Q (inverted)", "out", "Output 3, inverted from D3. Not wired."),
    ("2QN", "2Q (inverted)", "out", "Output 2, inverted from D2. Not wired."),
    ("1QN", "1Q (inverted)", "out", "Output 1, inverted from D1. Read by the Uno in this example."),
    ("VCC", "VCC", "vcc", ""),
]
SPEC564 = [
    ("OE", "OE (active low)", "in", "Output enable for all channels, active LOW. HIGH forces all eight outputs to high impedance. Tied LOW here (enabled)."),
    ("1D", "1D", "in", "Data input 1. Sampled on the rising edge of CLK."),
    ("2D", "2D", "in", "Data input 2. Tied LOW here."),
    ("3D", "3D", "in", "Data input 3. Tied LOW here."),
    ("4D", "4D", "in", "Data input 4. Tied LOW here."),
    ("5D", "5D", "in", "Data input 5. Tied LOW here."),
    ("6D", "6D", "in", "Data input 6. Tied LOW here."),
    ("7D", "7D", "in", "Data input 7. Tied LOW here."),
    ("8D", "8D", "in", "Data input 8. Tied LOW here."),
    ("GND", "GND", "gnd", ""),
    ("CLK", "CLK (clock)", "in", "Clock. On each rising edge the outputs take the inverse of the D inputs."),
    ("8QN", "8Q (inverted)", "out", "Output 8, inverted from D8. Not wired."),
    ("7QN", "7Q (inverted)", "out", "Output 7, inverted from D7. Not wired."),
    ("6QN", "6Q (inverted)", "out", "Output 6, inverted from D6. Not wired."),
    ("5QN", "5Q (inverted)", "out", "Output 5, inverted from D5. Not wired."),
    ("4QN", "4Q (inverted)", "out", "Output 4, inverted from D4. Not wired."),
    ("3QN", "3Q (inverted)", "out", "Output 3, inverted from D3. Not wired."),
    ("2QN", "2Q (inverted)", "out", "Output 2, inverted from D2. Not wired."),
    ("1QN", "1Q (inverted)", "out", "Output 1, inverted from D1. Read by the Uno in this example."),
    ("VCC", "VCC", "vcc", ""),
]
SPEC573 = [
    ("OE", "OE (active low)", "in", "Output enable, active LOW. HIGH forces all eight outputs to high impedance. Tied LOW here (enabled)."),
    ("1D", "1D", "in", "Data input 1. Read while LE is HIGH."),
    ("2D", "2D", "in", "Data input 2. Tied LOW here."),
    ("3D", "3D", "in", "Data input 3. Tied LOW here."),
    ("4D", "4D", "in", "Data input 4. Tied LOW here."),
    ("5D", "5D", "in", "Data input 5. Tied LOW here."),
    ("6D", "6D", "in", "Data input 6. Tied LOW here."),
    ("7D", "7D", "in", "Data input 7. Tied LOW here."),
    ("8D", "8D", "in", "Data input 8. Tied LOW here."),
    ("GND", "GND", "gnd", ""),
    ("LE", "LE (latch enable)", "in", "Latch enable. HIGH: the latch is transparent and the Q outputs follow D. LOW: the Q outputs hold the last value."),
    ("8Q", "8Q", "out", "Output 8. Not wired."),
    ("7Q", "7Q", "out", "Output 7. Not wired."),
    ("6Q", "6Q", "out", "Output 6. Not wired."),
    ("5Q", "5Q", "out", "Output 5. Not wired."),
    ("4Q", "4Q", "out", "Output 4. Not wired."),
    ("3Q", "3Q", "out", "Output 3. Not wired."),
    ("2Q", "2Q", "out", "Output 2. Not wired."),
    ("1Q", "1Q", "out", "Output 1. Read by the Uno in this example."),
    ("VCC", "VCC", "vcc", ""),
]
TIES_LATCH = [("OE", "L"), ("2D", "L"), ("3D", "L"), ("4D", "L"), ("5D", "L"), ("6D", "L"), ("7D", "L"), ("8D", "L")]
SK563 = sk("SN74AC563 / SN74ACT563: octal transparent latch, latch 1 used (inverting)", r"""
// LE (pin 11) on D2, data 1D (pin 2) on D3, output 1Q-bar (pin 19) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// The outputs are INVERTED: while LE is HIGH, 1Q-bar is the complement of 1D.
// LE LOW holds the last value. The four steps check transparency and hold.
const int LE_PIN = 2;
const int D_PIN = 3;
const int QN_PIN = 4;

void setup() {
  pinMode(LE_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(QN_PIN, INPUT);
  Serial.begin(9600);
}

void step(int le, int d, int expectQn, const char *label) {
  digitalWrite(LE_PIN, le);
  digitalWrite(D_PIN, d);
  delay(10);
  int qn = digitalRead(QN_PIN);
  Serial.print(label);
  Serial.print("  LE=");
  Serial.print(le);
  Serial.print(" 1D=");
  Serial.print(d);
  Serial.print("  1Q-bar=");
  Serial.println(qn == expectQn ? "ok" : "MISMATCH");
}

void loop() {
  step(1, 1, 0, "transparent, D high");
  step(0, 0, 0, "latched, D changed to low (held)");
  step(1, 0, 1, "transparent, D low");
  step(0, 1, 1, "latched, D changed to high (held)");
  Serial.println("---");
  delay(2000);
}
""")
SK564 = sk("SN74AC564 / SN74ACT564: octal D flip-flop, flip-flop 1 used (inverting)", r"""
// CLK (pin 11) on D2, data 1D (pin 2) on D3, output 1Q-bar (pin 19) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// The outputs are INVERTED: after each rising CLK edge, 1Q-bar is the complement of 1D.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int QN_PIN = 4;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(QN_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    int qn = digitalRead(QN_PIN);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    Serial.print("1D=");
    Serial.print(d);
    Serial.print("  1Q-bar after rising edge=");
    Serial.println(qn == !d ? "ok (inverted)" : "MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
SK573 = sk("SN74AC573 / SN74ACT573: octal transparent latch, latch 1 used", r"""
// LE (pin 11) on D2, data 1D (pin 2) on D3, output 1Q (pin 19) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// While LE is HIGH, 1Q follows 1D. When LE goes LOW, 1Q holds its value.
const int LE_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(LE_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  Serial.begin(9600);
}

void step(int le, int d, int expectQ, const char *label) {
  digitalWrite(LE_PIN, le);
  digitalWrite(D_PIN, d);
  delay(10);
  int q = digitalRead(Q_PIN);
  Serial.print(label);
  Serial.print("  LE=");
  Serial.print(le);
  Serial.print(" 1D=");
  Serial.print(d);
  Serial.print("  1Q=");
  Serial.println(q == expectQ ? "ok" : "MISMATCH");
}

void loop() {
  step(1, 1, 1, "transparent, D high");
  step(0, 0, 1, "latched, D changed to low (held)");
  step(1, 0, 0, "transparent, D low");
  step(0, 1, 0, "latched, D changed to high (held)");
  Serial.println("---");
  delay(2000);
}
""")
add(cid="74ac563", src="SN", fam="AC", label="SN74AC563", pdf="sn74ac563.pdf", family_name="74AC octal transparent latch, 3-state",
    name="SN74AC563 octal D-type transparent latch, inverting 3-state outputs",
    summary="Eight D latches that pass their input while LE is HIGH and hold it when LE goes LOW. The outputs are inverted and "
            "3-state: OE HIGH puts them in high impedance.",
    inside="Eight D-type transparent latches with a common latch enable (LE, active HIGH) and an active-LOW output enable (OE). Outputs are inverted.",
    spec=SPEC563, specs=[["Latch enable", "LE, active HIGH (transparent)"], ["Output enable", "OE, active LOW"], ["Logic", "Inverting outputs"]],
    gotchas=["The outputs are INVERTED. While LE is HIGH, each Q-bar is the complement of its D input (D HIGH gives Q-bar LOW).",
             "LE HIGH is transparent; LE LOW holds the last value. Change D only while LE is HIGH if you want the new value.",
             "OE HIGH puts the outputs in high impedance (Z). It does not change the latched data."],
    used=[("LE", "D2"), ("1D", "D3"), ("1QN", "D4")], ties=TIES_LATCH, sketch=SK563, sketch_name="latch563_ac",
    used_for="DIP pin drawing (page 1, TOP VIEW, DW/N package) and FUNCTION TABLE (page 2)")
add(cid="74act563", src="SN", fam="ACT", label="SN74ACT563", pdf="sn74act563.pdf", family_name="74ACT octal transparent latch, 3-state",
    name="SN74ACT563 octal D-type transparent latch, inverting 3-state outputs",
    summary="Eight D latches that pass their input while LE is HIGH and hold it when LE goes LOW, in TTL-compatible ACT logic. "
            "The outputs are inverted and 3-state.",
    inside="Eight D-type transparent latches with a common latch enable (LE, active HIGH) and an active-LOW output enable (OE). Outputs are inverted.",
    spec=SPEC563, specs=[["Latch enable", "LE, active HIGH (transparent)"], ["Output enable", "OE, active LOW"], ["Logic", "Inverting outputs"]],
    gotchas=["The outputs are INVERTED. While LE is HIGH, each Q-bar is the complement of its D input (D HIGH gives Q-bar LOW).",
             "LE HIGH is transparent; LE LOW holds the last value. Change D only while LE is HIGH if you want the new value.",
             "OE HIGH puts the outputs in high impedance (Z). It does not change the latched data."],
    used=[("LE", "D2"), ("1D", "D3"), ("1QN", "D4")], ties=TIES_LATCH, sketch=SK563, sketch_name="latch563_act",
    used_for="DIP pin drawing (page 1, TOP VIEW) and FUNCTION TABLE (page 2)")
add(cid="74ac564", src="SN", fam="AC", label="SN74AC564", pdf="sn74ac564.pdf", family_name="74AC octal D flip-flop, inverting 3-state outputs",
    name="SN74AC564 octal D-type flip-flop, inverting 3-state outputs",
    summary="Eight D flip-flops sharing one rising-edge clock. Each rising edge loads the inverse of the D inputs; an active-LOW "
            "output enable turns the outputs into 3-state.",
    inside="Eight D-type edge-triggered flip-flops with a common clock (CLK) and an active-LOW output enable (OE). Outputs are inverted.",
    spec=SPEC564, specs=[["Clock", "CLK, rising edge"], ["Output enable", "OE, active LOW"], ["Logic", "Inverting outputs"]],
    gotchas=["The outputs are INVERTED: after a rising edge, Q-bar is the complement of D. The 574 is the non-inverting part.",
             "OE is active LOW. OE HIGH makes the outputs high impedance (Z); the flip-flops keep their data.",
             "Data is copied only on the rising edge of CLK."],
    used=[("CLK", "D2"), ("1D", "D3"), ("1QN", "D4")], ties=TIES_LATCH, sketch=SK564, sketch_name="ff564_ac",
    used_for="DIP drawing (Figure 3-1, DB/DW/N/NS/PW) and pin table (Table 3-1), function table (Table 6-1)")
add(cid="74act564", src="SN", fam="ACT", label="SN74ACT564", pdf="sn74act564.pdf", family_name="74ACT octal D flip-flop, inverting 3-state outputs",
    name="SN74ACT564 octal D-type flip-flop, inverting 3-state outputs",
    summary="Eight D flip-flops sharing one rising-edge clock, in TTL-compatible ACT logic. Each rising edge loads the inverse of the "
            "D inputs; an active-LOW output enable turns the outputs into 3-state.",
    inside="Eight D-type edge-triggered flip-flops with a common clock (CLK) and an active-LOW output enable (OE). Outputs are inverted.",
    spec=SPEC564, specs=[["Clock", "CLK, rising edge"], ["Output enable", "OE, active LOW"], ["Logic", "Inverting outputs"]],
    gotchas=["The outputs are INVERTED: after a rising edge, Q-bar is the complement of D. The 574 is the non-inverting part.",
             "OE is active LOW. OE HIGH makes the outputs high impedance (Z); the flip-flops keep their data.",
             "The datasheet's pin table calls pin 1 'Clear all channels', which contradicts its function table and its description. "
             "Pin 1 is the output enable; it does not clear the flip-flops."],
    used=[("CLK", "D2"), ("1D", "D3"), ("1QN", "D4")], ties=TIES_LATCH, sketch=SK564, sketch_name="ff564_act",
    used_for="DIP drawing (Figure 3-1) and function table (Table 6-1)")
add(cid="74ac573", src="SN", fam="AC", label="SN74AC573", pdf="sn74ac573.pdf", family_name="74AC octal transparent latch, 3-state",
    name="SN74AC573 octal D-type transparent latch, non-inverting 3-state outputs",
    summary="Eight D latches that pass their input while LE is HIGH and hold it when LE goes LOW. The outputs are not inverted and "
            "can be put in high impedance with an active-LOW enable.",
    inside="Eight D-type transparent latches with a common latch enable (LE, active HIGH) and an active-LOW output enable (OE). Outputs are not inverted.",
    spec=SPEC573, specs=[["Latch enable", "LE, active HIGH (transparent)"], ["Output enable", "OE, active LOW"], ["Logic", "Non-inverting outputs"]],
    gotchas=["LE HIGH is transparent (Q follows D); LE LOW holds the last value. This is the non-inverting version of the 563.",
             "OE HIGH puts the outputs in high impedance (Z). It does not change the latched data.",
             "Changing D while LE is LOW has no effect on Q until LE goes HIGH."],
    used=[("LE", "D2"), ("1D", "D3"), ("1Q", "D4")], ties=TIES_LATCH, sketch=SK573, sketch_name="latch573_ac",
    used_for="DIP drawing (Figure 4-1, DB/DGV/DW/N/NS/PW), pin table (Table 4-1), function table (Table 7-1)")
add(cid="74act573", src="SN", fam="ACT", label="SN74ACT573", pdf="sn74act573.pdf", family_name="74ACT octal transparent latch, 3-state",
    name="SN74ACT573 octal D-type transparent latch, non-inverting 3-state outputs",
    summary="Eight D latches that pass their input while LE is HIGH and hold it when LE goes LOW, in TTL-compatible ACT logic. The "
            "outputs are not inverted and can be put in high impedance.",
    inside="Eight D-type transparent latches with a common latch enable (LE, active HIGH) and an active-LOW output enable (OE). Outputs are not inverted.",
    spec=SPEC573, specs=[["Latch enable", "LE, active HIGH (transparent)"], ["Output enable", "OE, active LOW"], ["Logic", "Non-inverting outputs"]],
    gotchas=["LE HIGH is transparent (Q follows D); LE LOW holds the last value. This is the non-inverting version of the 563.",
             "OE HIGH puts the outputs in high impedance (Z). It does not change the latched data.",
             "Changing D while LE is LOW has no effect on Q until LE goes HIGH."],
    used=[("LE", "D2"), ("1D", "D3"), ("1Q", "D4")], ties=TIES_LATCH, sketch=SK573, sketch_name="latch573_act",
    used_for="DIP drawing (Figure 4-1) and function table (Table 7-1)")

# ------------------------------------------------------------------ 251 8-to-1 mux (16-pin)
SPEC251 = [
    ("I3", "I3", "in", "Data input 3."),
    ("I2", "I2", "in", "Data input 2. Tied LOW here."),
    ("I1", "I1", "in", "Data input 1. Read on the Uno in this example."),
    ("I0", "I0", "in", "Data input 0. Read on the Uno in this example."),
    ("Y", "Y", "out", "Output (true). Read by the Uno in this example."),
    ("YN", "Y (inverted)", "out", "Complementary output. It is the inverse of Y. Not wired."),
    ("OE", "OE (active low)", "in", "Output enable, active LOW. HIGH forces Y and Y-bar to high impedance. Tied LOW here (enabled)."),
    ("GND", "GND", "gnd", ""),
    ("S2", "S2", "in", "Select bit 2 (most significant). Tied LOW here."),
    ("S1", "S1", "in", "Select bit 1. Tied LOW here, so I0 or I1 is selected."),
    ("S0", "S0", "in", "Select bit 0 (least significant). Chooses between I0 (LOW) and I1 (HIGH)."),
    ("I7", "I7", "in", "Data input 7. Tied LOW here."),
    ("I6", "I6", "in", "Data input 6. Tied LOW here."),
    ("I5", "I5", "in", "Data input 5. Tied LOW here."),
    ("I4", "I4", "in", "Data input 4. Tied LOW here."),
    ("VCC", "VCC", "vcc", ""),
]
USED251 = [("S0", "D2"), ("I0", "D3"), ("I1", "D4"), ("Y", "D5")]
TIES251 = [("S1", "L"), ("S2", "L"), ("OE", "L"), ("I2", "L"), ("I3", "L"), ("I4", "L"), ("I5", "L"), ("I6", "L"), ("I7", "L")]
SK251 = sk("CD74AC251: 8-to-1 mux, inputs I0 and I1 used", r"""
// With S2 and S1 tied LOW, the mux picks I0 (S0 LOW) or I1 (S0 HIGH).
// S0 (pin 11) on D2, I0 (pin 4) on D3, I1 (pin 3) on D4. Output Y (pin 5) is read on D5.
// OE (pin 7) is active LOW and tied LOW, so the output is enabled.
const int S0_PIN = 2;
const int I0_PIN = 3;
const int I1_PIN = 4;
const int Y_PIN = 5;

void setup() {
  pinMode(S0_PIN, OUTPUT);
  pinMode(I0_PIN, OUTPUT);
  pinMode(I1_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int s = 0; s < 2; s++) {
    for (int i0 = 0; i0 < 2; i0++) {
      for (int i1 = 0; i1 < 2; i1++) {
        digitalWrite(S0_PIN, s);
        digitalWrite(I0_PIN, i0);
        digitalWrite(I1_PIN, i1);
        delay(5);
        int expected = s ? i1 : i0;
        int y = digitalRead(Y_PIN);
        Serial.print("S0=");
        Serial.print(s);
        Serial.print(" I0=");
        Serial.print(i0);
        Serial.print(" I1=");
        Serial.print(i1);
        Serial.print("  Y=");
        Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }
    }
  }
  Serial.println("---");
  delay(3000);
}
""")
add(cid="74ac251", src="CD", fam="AC", label="CD74AC251", pdf="cd74ac251.pdf", family_name="74AC 8-to-1 multiplexer, 3-state",
    name="CD74AC251 8-to-1 data selector/multiplexer with 3-state output",
    summary="Selects one of eight data inputs with three select bits and gives it on a true output Y and an inverted output Y-bar. "
            "An active-LOW output enable puts both outputs in high impedance.",
    inside="An 8-input multiplexer with three binary select inputs (S2, S1, S0), an active-LOW output enable (OE), and both true and inverted 3-state outputs.",
    spec=SPEC251, specs=[["Select", "S2 S1 S0 (binary), S0 least significant"], ["Output enable", "OE, active LOW"], ["Outputs", "Y and Y-bar, 3-state"]],
    gotchas=["The datasheet's pin table prints the types of Y, Y-bar and OE wrongly (as inputs and output). The drawing and the truth "
             "table make Y and Y-bar outputs and OE an input.",
             "OE HIGH makes both Y and Y-bar high impedance (Z). Do not wire Y and Y-bar to the same net.",
             "Select code 0 (all S bits LOW) picks I0. The select bits are binary: S0 is the least significant bit."],
    used=USED251, ties=TIES251, sketch=SK251, sketch_name="mux251_ac",
    used_for="drawing (Figure 3-1, D package, SOIC-16) and pin table (Table 3-1), truth table (Table 6-1)",
    notes="The datasheet draws only the D (SOIC-16) package; this DIP-16 uses the same pin numbers.")

# ------------------------------------------------------------------ 280 9-bit parity (14-pin)
SPEC280 = [
    ("I6", "I6", "in", "Data input 6. Tied LOW here."),
    ("I7", "I7", "in", "Data input 7. Tied LOW here."),
    ("NC", "NC", "nc", "No connection."),
    ("I8", "I8", "in", "Data input 8. Tied LOW here."),
    ("EVEN", "SUM EVEN", "out", "HIGH when an even number of the nine data inputs are HIGH (zero counts as even). Read by the Uno."),
    ("ODD", "SUM ODD", "out", "HIGH when an odd number of the nine data inputs are HIGH. Always the inverse of EVEN. Read by the Uno."),
    ("GND", "GND", "gnd", ""),
    ("I0", "I0", "in", "Data input 0. Driven from the Uno in this example."),
    ("I1", "I1", "in", "Data input 1. Driven from the Uno in this example."),
    ("I2", "I2", "in", "Data input 2. Tied LOW here."),
    ("I3", "I3", "in", "Data input 3. Tied LOW here."),
    ("I4", "I4", "in", "Data input 4. Tied LOW here."),
    ("I5", "I5", "in", "Data input 5. Tied LOW here."),
    ("VCC", "VCC", "vcc", ""),
]
USED280 = [("I0", "D2"), ("I1", "D3"), ("EVEN", "D4"), ("ODD", "D5")]
TIES280 = [("I2", "L"), ("I3", "L"), ("I4", "L"), ("I5", "L"), ("I6", "L"), ("I7", "L"), ("I8", "L")]
SK280 = sk("CD74AC280 / CD74ACT280: 9-bit odd/even parity, inputs I0 and I1 used", r"""
// Inputs I0 (pin 8) on D2 and I1 (pin 9) on D3. The other seven inputs are tied LOW.
// SUM EVEN (pin 5) is read on D4 and SUM ODD (pin 6) on D5.
// With only I0 and I1 varying, the count of HIGH inputs is 0, 1 or 2.
const int I0_PIN = 2;
const int I1_PIN = 3;
const int EVEN_PIN = 4;
const int ODD_PIN = 5;

void setup() {
  pinMode(I0_PIN, OUTPUT);
  pinMode(I1_PIN, OUTPUT);
  pinMode(EVEN_PIN, INPUT);
  pinMode(ODD_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int a = 0; a < 2; a++) {
    for (int b = 0; b < 2; b++) {
      digitalWrite(I0_PIN, a);
      digitalWrite(I1_PIN, b);
      delay(10);
      int even = digitalRead(EVEN_PIN);
      int odd = digitalRead(ODD_PIN);
      int expectEven = ((a + b) % 2 == 0) ? 1 : 0;
      Serial.print("I0=");
      Serial.print(a);
      Serial.print(" I1=");
      Serial.print(b);
      Serial.print("  EVEN=");
      Serial.print(even);
      Serial.print(" ODD=");
      Serial.print(odd);
      Serial.println((even == expectEven && odd == !expectEven) ? "  ok" : "  MISMATCH");
    }
  }
  Serial.println("---");
  delay(3000);
}
""")
for fam in ("AC", "ACT"):
    add(cid=f"74{fam.lower()}280", src="CD", fam=fam, label=f"CD74{fam}280", pdf=f"cd74{fam.lower()}280.pdf",
        family_name=f"74{fam} 9-bit odd/even parity generator/checker",
        name=f"CD74{fam}280 9-bit odd/even parity generator/checker",
        summary="Checks or generates parity for a nine-bit word. SUM EVEN is HIGH when an even number of the nine inputs are HIGH; "
                "SUM ODD is HIGH when an odd number are HIGH.",
        inside="Nine data inputs feed a parity tree. Two outputs give even parity (SUM EVEN) and odd parity (SUM ODD), always opposite.",
        spec=SPEC280, specs=[["Inputs", "9 data inputs (I0 to I8)"], ["Outputs", "SUM EVEN and SUM ODD, complementary"], ["Logic", "Non-inverting"]],
        gotchas=["All nine data inputs must be tied to a level or driven. A floating input makes the parity result meaningless.",
                 "Zero HIGH inputs counts as even: SUM EVEN is HIGH for an all-LOW word.",
                 "For words longer than nine bits, feed SUM EVEN into an input of a second parity part, as the datasheet describes."],
        used=USED280, ties=TIES280, sketch=SK280, sketch_name=f"parity280_{fam.lower()}",
        used_for="pinout (page 1, TOP VIEW, PDIP and SOIC) and description (page 1)")

# ------------------------------------------------------------------ 283 4-bit adder (16-pin)
SPEC283 = [
    ("S1", "S1", "out", "Sum output, bit 1. Not wired."),
    ("B1", "B1", "in", "Bit 1 of binary number B. Tied LOW here."),
    ("A1", "A1", "in", "Bit 1 of binary number A. Tied LOW here."),
    ("S0", "S0", "out", "Sum output, bit 0. Read by the Uno in this example."),
    ("A0", "A0", "in", "Bit 0 of binary number A. Driven from the Uno in this example."),
    ("B0", "B0", "in", "Bit 0 of binary number B. Driven from the Uno in this example."),
    ("CIN", "CIN (carry in)", "in", "Carry input. Tied LOW here (no carry in, the required setting for positive logic)."),
    ("GND", "GND", "gnd", ""),
    ("COUT", "COUT (carry out)", "out", "Carry output. HIGH when the sum exceeds 15. Not wired."),
    ("S3", "S3", "out", "Sum output, bit 3. Not wired."),
    ("B3", "B3", "in", "Bit 3 of binary number B. Tied LOW here."),
    ("A3", "A3", "in", "Bit 3 of binary number A. Tied LOW here."),
    ("S2", "S2", "out", "Sum output, bit 2. Not wired."),
    ("A2", "A2", "in", "Bit 2 of binary number A. Tied LOW here."),
    ("B2", "B2", "in", "Bit 2 of binary number B. Tied LOW here."),
    ("VCC", "VCC", "vcc", ""),
]
USED283 = [("A0", "D2"), ("B0", "D3"), ("S0", "D4")]
TIES283 = [("CIN", "L"), ("A1", "L"), ("B1", "L"), ("A2", "L"), ("B2", "L"), ("A3", "L"), ("B3", "L")]
SK283 = sk("CD74AC283 / CD74ACT283: 4-bit adder, bit 0 used", r"""
// Adds two 4-bit numbers. Here only bit 0 is driven: A0 (pin 5) on D2, B0 (pin 6) on D3.
// The sum bit S0 (pin 4) is read on D4. Carry in CIN (pin 7) is LOW, and A1 to A3, B1 to B3 are LOW.
// With these inputs S0 must equal A0 XOR B0.
const int A_PIN = 2;
const int B_PIN = 3;
const int S_PIN = 4;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(S_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int a = 0; a < 2; a++) {
    for (int b = 0; b < 2; b++) {
      digitalWrite(A_PIN, a);
      digitalWrite(B_PIN, b);
      delay(10);
      int s = digitalRead(S_PIN);
      Serial.print("A0=");
      Serial.print(a);
      Serial.print(" B0=");
      Serial.print(b);
      Serial.print("  S0=");
      Serial.print(s);
      Serial.println(s == (a ^ b) ? "  ok" : "  MISMATCH");
    }
  }
  Serial.println("---");
  delay(3000);
}
""")
for fam in ("AC", "ACT"):
    add(cid=f"74{fam.lower()}283", src="CD", fam=fam, label=f"CD74{fam}283", pdf=f"cd74{fam.lower()}283.pdf",
        family_name=f"74{fam} 4-bit binary full adder with fast carry",
        name=f"CD74{fam}283 4-bit binary full adder with fast carry",
        summary="Adds two 4-bit binary numbers and a carry in, giving a 4-bit sum and a carry out. Chain several for wider words by "
                "feeding each COUT into the next CIN.",
        inside="Four full-adder stages with a fast carry chain. Inputs A0 to A3 and B0 to B3, carry in CIN, sums S0 to S3, carry out COUT.",
        spec=SPEC283, specs=[["Inputs", "A0 to A3, B0 to B3, CIN"], ["Outputs", "S0 to S3, COUT"], ["Logic", "Non-inverting"]],
        gotchas=["The sum pins are not in order: S1 is pin 1, S0 is pin 4, S2 is pin 13 and S3 is pin 10. Check the pin number, not the name order.",
                 "With positive logic, CIN must be tied LOW when there is no carry in; a floating CIN gives wrong sums.",
                 "The datasheet's pin table prints VCC as pin 14. The drawing shows VCC on pin 16, and the Uno wiring uses pin 16."],
        used=USED283, ties=TIES283, sketch=SK283, sketch_name=f"adder283_{fam.lower()}",
        used_for="DIP pin drawing (Figure 3-1, D or N package) and pin table (Table 3-1), description (page 1)")

# ------------------------------------------------------------------ 299 / 323 8-bit universal shift register (20-pin)
SPEC299 = [
    ("S0", "S0 (mode select 0)", "in", "Mode select 0. With S1: HIGH/LOW = shift right; LOW/HIGH = shift left; LOW/LOW = hold; HIGH/HIGH = parallel load. HIGH here."),
    ("OE1", "OE1 (active low)", "in", "Output enable 1 for the I/O pins, active LOW. Tied HIGH here (I/O pins disabled)."),
    ("OE2", "OE2 (active low)", "in", "Output enable 2 for the I/O pins, active LOW. Tied HIGH here (I/O pins disabled)."),
    ("IO6", "I/O6", "io", "Parallel data input/output, bit 6. Not wired."),
    ("IO4", "I/O4", "io", "Parallel data input/output, bit 4. Not wired."),
    ("IO2", "I/O2", "io", "Parallel data input/output, bit 2. Not wired."),
    ("IO0", "I/O0", "io", "Parallel data input/output, bit 0. Not wired."),
    ("Q0", "Q0", "out", "Serial output of stage 0 (first stage). Not wired."),
    ("MR", "MR (active low)", "in", "Master reset, active LOW. In the 299 it clears the register at once, without a clock edge. Tied HIGH here (not reset)."),
    ("GND", "GND", "gnd", ""),
    ("DS0", "DS0 (serial in, right)", "in", "Serial data input for shift right. Enters Q0 on each rising CP edge. Driven from the Uno."),
    ("CP", "CP (clock)", "in", "Clock. Rising edge shifts or loads the register. Driven from the Uno."),
    ("IO1", "I/O1", "io", "Parallel data input/output, bit 1. Not wired."),
    ("IO3", "I/O3", "io", "Parallel data input/output, bit 3. Not wired."),
    ("IO5", "I/O5", "io", "Parallel data input/output, bit 5. Not wired."),
    ("IO7", "I/O7", "io", "Parallel data input/output, bit 7. Not wired."),
    ("Q7", "Q7", "out", "Serial output of stage 7 (last stage). Read by the Uno in this example."),
    ("DS7", "DS7 (serial in, left)", "in", "Serial data input for shift left. Tied LOW here (not used in shift right)."),
    ("S1", "S1 (mode select 1)", "in", "Mode select 1. Tied LOW here (shift right mode)."),
    ("VCC", "VCC", "vcc", ""),
]
USED299 = [("CP", "D2"), ("DS0", "D3"), ("Q7", "D4")]
TIES299 = [("S0", "H"), ("S1", "L"), ("OE1", "H"), ("OE2", "H"), ("MR", "H"), ("DS7", "L")]
SK299 = sk("CD74AC299 / CD74ACT299: 8-bit universal shift register, shift right", r"""
// Shift right: S0 HIGH, S1 LOW. Serial data DS0 (pin 11) on D3, clock CP (pin 12) on D2, output Q7 (pin 17) read on D4.
// MR (pin 9) is tied HIGH (no reset). OE1 and OE2 are tied HIGH, so the I/O pins are disabled.
// Eight zeros clear the register. A single 1 entered on the first clock reaches Q7 after seven more clocks.
const int CP_PIN = 2;
const int DS0_PIN = 3;
const int Q7_PIN = 4;

void clockOnce() {
  digitalWrite(CP_PIN, HIGH);
  delay(5);
  digitalWrite(CP_PIN, LOW);
  delay(5);
}

void setup() {
  pinMode(CP_PIN, OUTPUT);
  pinMode(DS0_PIN, OUTPUT);
  pinMode(Q7_PIN, INPUT);
  digitalWrite(CP_PIN, LOW);
  digitalWrite(DS0_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(DS0_PIN, LOW);
  for (int i = 0; i < 8; i++) {
    clockOnce();
  }

  digitalWrite(DS0_PIN, HIGH);
  clockOnce();
  digitalWrite(DS0_PIN, LOW);

  for (int n = 1; n <= 7; n++) {
    clockOnce();
    int q7 = digitalRead(Q7_PIN);
    int expect = (n == 7) ? 1 : 0;
    Serial.print("clocks after the 1: ");
    Serial.print(n);
    Serial.print("  Q7=");
    Serial.print(q7);
    Serial.println(q7 == expect ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
SK323 = sk("CD74AC323: 8-bit universal shift register, shift right", r"""
// Shift right: S0 HIGH, S1 LOW. Serial data DS0 (pin 11) on D3, clock CP (pin 12) on D2, output Q7 (pin 17) read on D4.
// MR (pin 9) is tied HIGH (no reset). OE1 and OE2 are tied HIGH, so the I/O pins are disabled.
// Eight zeros clear the register. A single 1 entered on the first clock reaches Q7 after seven more clocks.
// On the 323, MR would clear on the clock edge (synchronous); it is not used here.
const int CP_PIN = 2;
const int DS0_PIN = 3;
const int Q7_PIN = 4;

void clockOnce() {
  digitalWrite(CP_PIN, HIGH);
  delay(5);
  digitalWrite(CP_PIN, LOW);
  delay(5);
}

void setup() {
  pinMode(CP_PIN, OUTPUT);
  pinMode(DS0_PIN, OUTPUT);
  pinMode(Q7_PIN, INPUT);
  digitalWrite(CP_PIN, LOW);
  digitalWrite(DS0_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(DS0_PIN, LOW);
  for (int i = 0; i < 8; i++) {
    clockOnce();
  }

  digitalWrite(DS0_PIN, HIGH);
  clockOnce();
  digitalWrite(DS0_PIN, LOW);

  for (int n = 1; n <= 7; n++) {
    clockOnce();
    int q7 = digitalRead(Q7_PIN);
    int expect = (n == 7) ? 1 : 0;
    Serial.print("clocks after the 1: ");
    Serial.print(n);
    Serial.print("  Q7=");
    Serial.print(q7);
    Serial.println(q7 == expect ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
for fam in ("AC", "ACT"):
    add(cid=f"74{fam.lower()}299", src="CD", fam=fam, label=f"CD74{fam}299", pdf="cd74ac299.pdf" if fam == "AC" else "cd74act299.pdf",
        family_name=f"74{fam} 8-bit universal shift/storage register, 3-state I/O",
        name=f"CD74{fam}299 8-bit universal shift/storage register with common parallel I/O",
        summary="Shifts left or right, holds, or loads eight parallel bits, with a 3-state I/O port on the same eight pins. "
                "Mode is set by two select inputs; a LOW on MR clears the register at once.",
        inside="Eight-stage shift register with parallel I/O pins, two mode-select inputs, serial inputs for each direction, and two active-LOW output enables for the I/O pins.",
        spec=SPEC299, specs=[["Mode select", "S1 S0: HL right, LH left, LL hold, HH parallel load"], ["Clear", "MR, active LOW, asynchronous"], ["I/O", "8 bits, 3-state (OE1, OE2 active LOW)"]],
        gotchas=["S0 and S1 pick the mode: S0 HIGH with S1 LOW shifts right (DS0 enters Q0); S0 LOW with S1 HIGH shifts left (DS7 enters Q7).",
                 "OE1 and OE2 are both active LOW. Either one HIGH puts the eight I/O pins in high impedance.",
                 "MR is asynchronous here: a LOW clears all stages at once, without a clock edge."],
        used=USED299, ties=TIES299, sketch=SK299, sketch_name=f"shift299_{fam.lower()}",
        used_for="terminal assignment (Figure 3-1), mode select table (Table 6-1, rendered), I/O table (Table 6-1, lower part)")

add(cid="74ac323", src="CD", fam="AC", label="CD74AC323", pdf="cd74ac323.pdf", family_name="74AC 8-bit universal shift/storage register, sync reset",
    name="CD74AC323 8-bit universal shift/storage register with synchronous reset",
    summary="Same pinout and mode table as the 74AC299, but the master reset works in step with the clock. A LOW on MR clears the "
            "register on the next rising clock edge.",
    inside="Eight-stage shift register with parallel I/O pins, two mode-select inputs, serial inputs for each direction, and two active-LOW output enables for the I/O pins.",
    spec=SPEC299, specs=[["Mode select", "S1 S0: HL right, LH left, LL hold, HH parallel load"], ["Clear", "MR, active LOW, synchronous (on CP)"], ["I/O", "8 bits, 3-state (OE1, OE2 active LOW)"]],
    gotchas=["MR is synchronous on the 323: a LOW clears the register on a rising clock edge, not at once. The 299 clears at once.",
             "S0 and S1 pick the mode: S0 HIGH with S1 LOW shifts right (DS0 enters Q0); S0 LOW with S1 HIGH shifts left (DS7 enters Q7).",
             "OE1 and OE2 are both active LOW. Either one HIGH puts the eight I/O pins in high impedance."],
    used=USED299, ties=TIES299, sketch=SK323, sketch_name="shift323_ac",
    used_for="terminal assignment (Figure 3-1), mode select table (Table 6-1, rendered), synchronous MR (section 2 and section 6.3)",
    notes="The 323 and 299 share one datasheet and one pin table; the reset behaviour is the difference the text gives.")

for c in PARTS:
    emit_part(c)
print("emitted", len(PARTS), "parts")
