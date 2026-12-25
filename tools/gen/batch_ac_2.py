"""Batch ac_2 (ti-ac): second 74AC/74ACT batch, 10 parts.

Sources: TI datasheets from https://www.ti.com/lit/ds/symlink/<name>.pdf, downloaded and read in the group's scratchpad.
Pin numbers come from the rendered top-view drawing of each datasheet, checked against its pin table where the table
has NO. values. Behaviour comes from the function tables (rendered where the text was scrambled).

Parts and what was checked:
  74AC125, 74ACT125   SN74AC125 / SN74ACT125 PW drawing (same layout as BQA). OE active LOW. Table read.
  74AC126, 74ACT126   SN74AC126 / SN74ACT126 PW drawing. OE active HIGH (no bar). Table read.
  74AC157             CD74AC157 J drawing + pin table + function table (page 11). The datasheet's TYPE column is
                      wrong for 1Y/2Y/3Y/4Y (marked I); outputs are typed from the function table.
  74AC163             CD74AC163 DIP drawing (page 1) + function table (page 2).
  74AC175             CD74AC175 D package (16-pin SOIC) drawing + pin table; the 175 is the same layout as its DIP.
  74AC109             CD74AC109 DIP drawing + pin table + toggle/preset note in the detailed description.
  74AC240, 74ACT240   CD74AC240 datasheet (SCHS287C, which covers 240, 244 and ACT241/244): Figure 3-1 drawing and
                      truth table (inverting).

Left out (not verified in this round): 74ACT163 (drawing shows pins 1-7 and 10-16 only), 74ACT109 (the ACT drawing's
2Q / 2Q-bar labels disagree with the AC pin table), 74AC241 / 74ACT241 (drawing too small to read reliably), and
74AC251, 257, 273, 280, 283, 299, 323, 374, 540, 541, 563, 564, 573, 646, 652 (not reached).

Families:
  SN74AC...   2 V to 6 V supply, CMOS input levels.
  SN74ACT...  4.5 V to 5.5 V supply, TTL input levels.
  CD74AC...   1.5 V to 5.5 V supply (datasheet features), noise immunity balanced at 30% of VCC.
  CD74ACT...  4.5 V to 5.5 V supply, TTL-voltage compatible inputs.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm rows; DIP-20 for the 240).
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
                     f"follow the {c['sub']} datasheet's pin table and drawing. {c.get('notes', '')} Body length and width are "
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


# ------------------------------------------------------------------ 125 / 126 quad buffers (14-pin)
SPEC125 = [
    ("1OE", "1OE (active low)", "in", "Output enable for buffer 1, active LOW. Tied LOW in this example (enabled)."),
    ("1A", "1A", "in", "Data input for buffer 1."),
    ("1Y", "1Y", "out", "Output of buffer 1. Read by the Uno in this example."),
    ("2OE", "2OE (active low)", "in", "Output enable for buffer 2, active LOW. Tied HIGH here (disabled)."),
    ("2A", "2A", "in", "Data input for buffer 2. Tied LOW here."),
    ("2Y", "2Y", "out", "Output of buffer 2. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("3Y", "3Y", "out", "Output of buffer 3. Not wired."),
    ("3A", "3A", "in", "Data input for buffer 3. Tied LOW here."),
    ("3OE", "3OE (active low)", "in", "Output enable for buffer 3, active LOW. Tied HIGH here (disabled)."),
    ("4Y", "4Y", "out", "Output of buffer 4. Not wired."),
    ("4A", "4A", "in", "Data input for buffer 4. Tied LOW here."),
    ("4OE", "4OE (active low)", "in", "Output enable for buffer 4, active LOW. Tied HIGH here (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
SPEC126 = [
    ("1OE", "1OE (active high)", "in", "Output enable for buffer 1, active HIGH. Tied HIGH in this example (enabled)."),
    ("1A", "1A", "in", "Data input for buffer 1."),
    ("1Y", "1Y", "out", "Output of buffer 1. Read by the Uno in this example."),
    ("2OE", "2OE (active high)", "in", "Output enable for buffer 2, active HIGH. Tied LOW here (disabled)."),
    ("2A", "2A", "in", "Data input for buffer 2. Tied LOW here."),
    ("2Y", "2Y", "out", "Output of buffer 2. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("3Y", "3Y", "out", "Output of buffer 3. Not wired."),
    ("3A", "3A", "in", "Data input for buffer 3. Tied LOW here."),
    ("3OE", "3OE (active high)", "in", "Output enable for buffer 3, active HIGH. Tied LOW here (disabled)."),
    ("4Y", "4Y", "out", "Output of buffer 4. Not wired."),
    ("4A", "4A", "in", "Data input for buffer 4. Tied LOW here."),
    ("4OE", "4OE (active high)", "in", "Output enable for buffer 4, active HIGH. Tied LOW here (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
USED125 = [("1A", "D2"), ("1Y", "D3")]
USED126 = USED125
TIES125 = [("1OE", "L"), ("2OE", "H"), ("3OE", "H"), ("4OE", "H"), ("2A", "L"), ("3A", "L"), ("4A", "L")]
TIES126 = [("1OE", "H"), ("2OE", "L"), ("3OE", "L"), ("4OE", "L"), ("2A", "L"), ("3A", "L"), ("4A", "L")]
SK125 = sk("SN74AC125 / SN74ACT125: quad buffer, 3-state, channel 1 used", r"""
// 1OE (pin 1) is active LOW and tied LOW here, so buffer 1 is always enabled.
// Input 1A (pin 2) is driven from D2. Output 1Y (pin 3) is read on D3.
// Buffers 2 to 4 are disabled (their OE pins are tied HIGH) and their inputs are tied LOW.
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
    Serial.print("1A=");
    Serial.print(level);
    Serial.print("  1Y=");
    Serial.print(y);
    Serial.println(y == level ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
SK126 = sk("SN74AC126 / SN74ACT126: quad buffer, 3-state, channel 1 used", r"""
// 1OE (pin 1) is active HIGH and tied HIGH here, so buffer 1 is enabled.
// Input 1A (pin 2) is driven from D2. Output 1Y (pin 3) is read on D3.
// Buffers 2 to 4 are disabled (their OE pins are tied LOW) and their inputs are tied LOW.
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
    Serial.print("1A=");
    Serial.print(level);
    Serial.print("  1Y=");
    Serial.print(y);
    Serial.println(y == level ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
for fam in ("AC", "ACT"):
    lab = f"SN74{fam}125"
    add(cid=f"74{fam.lower()}125", src="SN", fam=fam, label=lab, pdf=f"sn74{fam.lower()}125.pdf",
        family_name=f"74{fam} quad bus buffer, 3-state", name=f"{lab} quad bus buffer with 3-state outputs",
        summary="Four buffers, each with its own active-LOW output enable. Enabled, a buffer passes its input; disabled, "
                "its output floats (high impedance).",
        inside="Four non-inverting buffers, each with a 3-state output and an active-LOW enable (1OE to 4OE).",
        spec=SPEC125, specs=[["Output enable", "OE, active LOW"], ["Outputs", "3-state"]],
        gotchas=["OE is active LOW. Tied HIGH, the output floats (Z) and an LED on it stays dark; it is not a LOW output.",
                 "Two enabled buffers on one net fight each other. Enable only one buffer per net, or wait for a clean hand-over."],
        used=USED125, ties=TIES125, sketch=SK125, sketch_name=f"buffer125_{fam.lower()}",
        used_for="pin table and drawing (PW Figure 4-2), function table (Table 7-1)")
    lab = f"SN74{fam}126"
    add(cid=f"74{fam.lower()}126", src="SN", fam=fam, label=lab, pdf=f"sn74{fam.lower()}126.pdf",
        family_name=f"74{fam} quad bus buffer, 3-state", name=f"{lab} quad bus buffer with 3-state outputs",
        summary="Four buffers, each with its own active-HIGH output enable. Enabled, a buffer passes its input; disabled, "
                "its output floats (high impedance).",
        inside="Four non-inverting buffers, each with a 3-state output and an active-HIGH enable (1OE to 4OE).",
        spec=SPEC126, specs=[["Output enable", "OE, active HIGH"], ["Outputs", "3-state"]],
        gotchas=["OE is active HIGH here, the opposite of the 74125. Tie it LOW to disable the buffer, HIGH to enable it.",
                 "Two enabled buffers on one net fight each other. Enable only one buffer per net."],
        used=USED126, ties=TIES126, sketch=SK126, sketch_name=f"buffer126_{fam.lower()}",
        used_for="pin table and drawing (PW Figure 4-2), function table (Table 7-1)")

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
SK157 = sk("CD74AC157 / CD74ACT157: quad 2-to-1 mux, channel 1 used", r"""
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
add(cid="74ac157", src="CD", fam="AC", label="CD74AC157", pdf="cd74ac157.pdf", family_name="74AC quad 2-to-1 multiplexer",
    name="CD74AC157 quad 2-to-1 data selector/multiplexer",
    summary="Four 2-to-1 selectors sharing one select line. The select line picks the A or the B input for all four channels "
            "at once, and the strobe forces every output LOW.",
    inside="Four 2-input multiplexers sharing one select input (A/B) and one active-LOW strobe (G).",
    spec=SPEC157, specs=[["Select", "A/B: LOW = A inputs, HIGH = B inputs"], ["Strobe", "G, active LOW"]],
    gotchas=["The strobe is active LOW. G HIGH forces every output LOW (it is not high impedance); G LOW enables the mux.",
             "The datasheet's TYPE column lists 1Y to 4Y as inputs (I). They are outputs, as the function table shows."],
    used=USED157, ties=TIES157, sketch=SK157, sketch_name="mux157_ac",
    used_for="pin table and drawing (CD54AC157 J package, Figure 4-1), function table (Table 7-1, page 11)",
    notes="The datasheet TYPE column marks the outputs 1Y to 4Y as I (input); this entry types them as outputs, which the "
          "function table requires.")

# ------------------------------------------------------------------ 163 4-bit synchronous counter (16-pin)
SPEC163 = [
    ("CLR", "CLR (active low)", "in", "Synchronous clear, active LOW. Takes effect on the next rising CLK edge, regardless of ENP and ENT."),
    ("CLK", "CLK", "in", "Clock. The counter changes on the rising edge."),
    ("A", "A", "in", "Parallel data input A (least significant bit). Loaded on the clock when LOAD is LOW."),
    ("B", "B", "in", "Parallel data input B."),
    ("C", "C", "in", "Parallel data input C."),
    ("D", "D", "in", "Parallel data input D (most significant bit)."),
    ("ENP", "ENP", "in", "Count enable (parallel). Must be HIGH, together with ENT, for the counter to count."),
    ("GND", "GND", "gnd", ""),
    ("LOAD", "LOAD (active low)", "in", "Synchronous parallel load, active LOW. Loads A to D on the next rising CLK edge."),
    ("ENT", "ENT", "in", "Count enable (trickle). Must be HIGH, together with ENP, for the counter to count. Also feeds RCO."),
    ("QD", "QD", "out", "Counter output, bit 3 (most significant)."),
    ("QC", "QC", "out", "Counter output, bit 2."),
    ("QB", "QB", "out", "Counter output, bit 1."),
    ("QA", "QA", "out", "Counter output, bit 0 (least significant)."),
    ("RCO", "RCO", "out", "Ripple carry output. HIGH when ENT is HIGH and the count is 15 (terminal count)."),
    ("VCC", "VCC", "vcc", ""),
]
USED163 = [("CLR", "D7"), ("CLK", "D2"), ("QA", "D3"), ("QB", "D4"), ("QC", "D5"), ("QD", "D6")]
TIES163 = [("A", "L"), ("B", "L"), ("C", "L"), ("D", "L"), ("ENP", "H"), ("ENT", "H"), ("LOAD", "H")]
SK163 = sk("CD74AC163: 4-bit synchronous binary counter, counting from a cleared state", r"""
// CLR (pin 1) on D7 (active LOW), CLK (pin 2) on D2. Outputs QA (pin 14), QB (13), QC (12), QD (11) on D3, D4, D5, D6.
// Parallel data A to D is tied LOW, LOAD is tied HIGH (no load), ENP and ENT are tied HIGH (count enabled).
const int CLR_PIN = 7;
const int CLK_PIN = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // Q_PIN[0] is QA (bit 0)

int readCount() {
  int v = 0;
  for (int bit = 0; bit < 4; bit++) {
    v |= (digitalRead(Q_PIN[bit]) << bit);
  }
  return v;
}

void setup() {
  pinMode(CLR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  for (int bit = 0; bit < 4; bit++) {
    pinMode(Q_PIN[bit], INPUT);
  }
  digitalWrite(CLR_PIN, HIGH);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  // Clear: CLR goes LOW, then one rising clock edge is needed to clear the counter.
  digitalWrite(CLR_PIN, LOW);
  digitalWrite(CLK_PIN, HIGH);
  delay(5);
  digitalWrite(CLK_PIN, LOW);
  delay(5);
  digitalWrite(CLR_PIN, HIGH);

  int expected = 0;
  int bad = 0;
  for (int n = 0; n < 20; n++) {
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    expected = (expected + 1) & 15;
    int got = readCount();
    if (got != expected) bad++;
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.print("20 clocks after clear, count mismatches: ");
  Serial.println(bad);
  delay(3000);
}
""")
add(cid="74ac163", src="CD", fam="AC", label="CD74AC163", pdf="cd74ac163.pdf", family_name="74AC 4-bit synchronous binary counter",
    name="CD74AC163 4-bit synchronous binary counter",
    summary="A 4-bit binary counter that changes on the rising clock edge. It can be cleared, preset in parallel and cascaded "
            "with its carry output.",
    inside="Four synchronous flip-flops with carry look-ahead logic, a synchronous clear, a synchronous parallel load and two "
            "count enables (ENP and ENT).",
    spec=SPEC163, specs=[["Clock", "Rising edge"], ["Clear", "CLR, active LOW, synchronous"], ["Load", "LOAD, active LOW, synchronous"]],
    gotchas=["CLR is synchronous: it clears the counter on the next rising clock edge, not at once. Pulse CLR and clock once.",
             "Count needs both ENP and ENT HIGH. Tying one of them LOW freezes the count but still lets a load take effect.",
             "RCO is HIGH only at terminal count (1111) with ENT HIGH. Use it to chain counters; do not read it as a clock."],
    used=USED163, ties=TIES163, sketch=SK163, sketch_name="counter163_ac",
    used_for="pin table and DIP drawing (Figure page 1), function table (page 2)")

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
SK175 = sk("CD74AC175 / CD74ACT175: quad D flip-flop, flip-flop 1 used", r"""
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
add(cid="74ac175", src="CD", fam="AC", label="CD74AC175", pdf="cd74ac175.pdf", family_name="74AC quad D flip-flop",
    name="CD74AC175 quad D-type flip-flop with clear",
    summary="Four D flip-flops sharing one clock and one active-LOW clear. Each rising clock edge loads the four D inputs; each "
            "flip-flop has true and complementary outputs.",
    inside="Four D-type edge-triggered flip-flops with a common clock, a common asynchronous active-LOW clear, and complementary outputs.",
    spec=SPEC175, specs=[["Clock", "Rising edge"], ["Clear", "CLR, active LOW, asynchronous"], ["Outputs", "Q and Q-bar per flip-flop"]],
    gotchas=["CLR is asynchronous: while it is LOW, all Q outputs are LOW without any clock edge.",
             "Data is loaded only on the rising edge of CLK. A D input that changes between edges does not reach Q.",
             "Each flip-flop has an inverted output (the overbar pins). Do not wire it as a true output by mistake."],
    used=USED175, ties=TIES175, sketch=SK175, sketch_name="ff175_ac",
    used_for="pin table (Table 4-1) and D package drawing (Figure 4-1), function table (Table 7-1)")

# ------------------------------------------------------------------ 109 dual JK flip-flop (16-pin)
SPEC109 = [
    ("CLR1", "1CLR (active low)", "in", "Asynchronous clear for flip-flop 1, active LOW. Forces 1Q LOW while held LOW."),
    ("J1", "1J", "in", "J input for flip-flop 1. Sampled on the falling edge of CLK."),
    ("K1", "1K (active low)", "in", "Active-LOW K input for flip-flop 1. K-bar LOW means K is active."),
    ("CLK1", "1CLK", "in", "Clock for flip-flop 1."),
    ("PRE1", "1PRE (active low)", "in", "Asynchronous preset for flip-flop 1, active LOW. Forces 1Q HIGH while held LOW."),
    ("Q1", "1Q", "out", "True output of flip-flop 1."),
    ("QN1", "1Q (inverted)", "out", "Complementary output of flip-flop 1."),
    ("GND", "GND", "gnd", ""),
    ("QN2", "2Q (inverted)", "out", "Complementary output of flip-flop 2."),
    ("Q2", "2Q", "out", "True output of flip-flop 2."),
    ("PRE2", "2PRE (active low)", "in", "Asynchronous preset for flip-flop 2, active LOW."),
    ("CLK2", "2CLK", "in", "Clock for flip-flop 2."),
    ("K2", "2K (active low)", "in", "Active-LOW K input for flip-flop 2."),
    ("J2", "2J", "in", "J input for flip-flop 2."),
    ("CLR2", "2CLR (active low)", "in", "Asynchronous clear for flip-flop 2, active LOW."),
    ("VCC", "VCC", "vcc", ""),
]
USED109 = [("CLK1", "D2"), ("Q1", "D3")]
TIES109 = [("J1", "H"), ("K1", "L"), ("PRE1", "H"), ("CLR1", "H"), ("J2", "L"), ("K2", "H"), ("PRE2", "H"), ("CLR2", "H")]
SK109 = sk("CD74AC109 / CD74ACT109: dual JK flip-flop, toggle mode on flip-flop 1", r"""
// Flip-flop 1 is a toggle flip-flop: J (pin 2) tied HIGH, K-bar (pin 3) tied LOW (so K is active), clear and preset
// tied HIGH (inactive). CLK (pin 4) on D2, output 1Q (pin 6) read on D3.
// Each falling edge of CLK toggles 1Q. The sketch makes CLK edges and prints the output.
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, HIGH);
  Serial.begin(9600);
}

void loop() {
  int last = digitalRead(Q_PIN);
  for (int n = 0; n < 4; n++) {
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    int q = digitalRead(Q_PIN);
    Serial.print("clock edge ");
    Serial.print(n);
    Serial.print("  1Q=");
    Serial.println(q);
    last = q;
  }
  Serial.println("---");
  delay(2000);
}
""")
add(cid="74ac109", src="CD", fam="AC", label="CD74AC109", pdf="cd74ac109.pdf", family_name="74AC dual JK flip-flop",
    name="CD74AC109 dual JK flip-flop with set and clear",
    summary="Two JK flip-flops, each with an asynchronous active-LOW preset and clear. With J high and K-bar low, each clock "
            "edge toggles the output.",
    inside="Two JK edge-triggered flip-flops, each with an active-LOW asynchronous preset and an active-LOW asynchronous clear.",
    spec=SPEC109, specs=[["Clock", "Falling edge of CLK for data sampling; the datasheet's toggle mode is per CLK edge"],
                         ["Preset and clear", "active LOW, asynchronous"]],
    gotchas=["The K input here is active LOW (K-bar). Tying K-bar LOW makes K active, which is how the toggle example is wired.",
             "Preset and clear are asynchronous and override the clock: a LOW on either forces the output, whatever J and K are doing.",
             "The datasheet's detailed description says J high with K-bar grounded gives toggle operation; a D flip-flop needs J and K-bar tied together."],
    used=USED109, ties=TIES109, sketch=SK109, sketch_name="jk109_ac",
    used_for="pin table and drawing (Figure 3-1), detailed description (block diagram text: toggle with K-bar grounded, J high)",
    notes="The sketch uses the datasheet's toggle wiring. The 74ACT109 variant is left out because its drawing's 2Q / 2Q-bar "
          "labels disagree with the AC pin table.")

# ------------------------------------------------------------------ 240 / ACT240 octal inverting buffer (DIP-20)
SPEC240 = [
    ("1OE", "1OE (active low)", "in", "Output enable for bank 1 (channels 1 to 4), active LOW. Tied LOW here (enabled)."),
    ("1A0", "1A0", "in", "Bank 1 input, channel 1."),
    ("2Y3", "2Y3", "out", "Bank 2 output, channel 4. Not wired."),
    ("1A1", "1A1", "in", "Bank 1 input, channel 2."),
    ("2Y2", "2Y2", "out", "Bank 2 output, channel 3. Not wired."),
    ("1A2", "1A2", "in", "Bank 1 input, channel 3."),
    ("2Y1", "2Y1", "out", "Bank 2 output, channel 2. Not wired."),
    ("1A3", "1A3", "in", "Bank 1 input, channel 4."),
    ("2Y0", "2Y0", "out", "Bank 2 output, channel 1. Not wired."),
    ("GND", "GND", "gnd", ""),
    ("2A0", "2A0", "in", "Bank 2 input, channel 1. Tied LOW here."),
    ("1Y3", "1Y3", "out", "Bank 1 output, channel 4. Not wired."),
    ("2A1", "2A1", "in", "Bank 2 input, channel 2. Tied LOW here."),
    ("1Y2", "1Y2", "out", "Bank 1 output, channel 3. Not wired."),
    ("2A2", "2A2", "in", "Bank 2 input, channel 3. Tied LOW here."),
    ("1Y1", "1Y1", "out", "Bank 1 output, channel 2. Not wired."),
    ("2A3", "2A3", "in", "Bank 2 input, channel 4. Tied LOW here."),
    ("1Y0", "1Y0", "out", "Bank 1 output, channel 1. Read by the Uno in this example."),
    ("2OE", "2OE (active low)", "in", "Output enable for bank 2, active LOW. Tied HIGH here (disabled)."),
    ("VCC", "VCC", "vcc", ""),
]
USED240 = [("1A0", "D2"), ("1Y0", "D3")]
TIES240 = [("1OE", "L"), ("2OE", "H"), ("2A0", "L"), ("2A1", "L"), ("2A2", "L"), ("2A3", "L")]
SK240 = sk("CD74AC240 / CD74ACT240: octal inverting buffer, channel 1 used", r"""
// Bank 1 output enable 1OE (pin 1) is active LOW and tied LOW here, so bank 1 is enabled.
// Input 1A0 (pin 2) is driven from D2. Output 1Y0 (pin 18) is read on D3. The output is INVERTED.
// Bank 2 is disabled (2OE, pin 19, tied HIGH).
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
    Serial.print("1A0=");
    Serial.print(level);
    Serial.print("  1Y0=");
    Serial.print(y);
    Serial.println(y == !level ? "  ok (inverted)" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
""")
for fam in ("AC", "ACT"):
    if fam == "AC":
        fname, lab, cid_sum = "74AC octal inverting buffer, 3-state", "CD74AC240", "inverting"
    else:
        fname, lab, cid_sum = "74ACT octal inverting buffer, 3-state", "CD74ACT240", "inverting"
    add(cid=f"74{fam.lower()}240", src="CD", fam=fam, label=lab, pdf="cd74ac240.pdf", family_name=fname,
        name=f"{lab} octal buffer/line driver, inverting, 3-state outputs",
        summary="Eight inverting buffers in two banks of four, each bank with its own active-LOW output enable. A HIGH input "
                "gives a LOW output; a disabled bank's outputs float.",
        inside="Eight inverting buffers split into two banks of four. Each bank has an active-LOW enable and 3-state outputs.",
        spec=SPEC240, specs=[["Output enable", "1OE and 2OE, active LOW"], ["Logic", "Inverting"], ["Outputs", "3-state"]],
        gotchas=["These buffers INVERT. A HIGH input gives a LOW output. Use the 74244 (non-inverting) if you want the same polarity.",
                 "Each bank has its own active-LOW enable. Tied HIGH, the bank's outputs float (Z), they do not go HIGH or LOW.",
                 "Do not enable two banks onto one bus with opposite data; the outputs fight each other."],
        used=USED240, ties=TIES240, sketch=SK240, sketch_name=f"buffer240_{fam.lower()}",
        used_for="pin layout (Figure 3-1, DIP-20) and truth table (Table 6-1, AC/ACT240 section) of the CD74AC240 datasheet, which covers the ACT240 too",
        notes="The CD74AC240 datasheet (SCHS287C) covers the 240, 244 and ACT241/244 and lists the ACT240 pin layout in the same figure.")

for c in PARTS:
    emit_part(c)
print("emitted", len(PARTS), "parts")
