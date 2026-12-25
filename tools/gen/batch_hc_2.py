"""Batch hc_2 (hc2): more 74HC / 74HCT logic in DIP packages.

Pin numbers and names come from the TI datasheets (https://www.ti.com/lit/ds/symlink/<part>.pdf, downloaded and read):
the "Pin Functions" tables where the text layer has them, and the top-view drawings (rendered with PyMuPDF and read
by eye) where it does not. Function and truth tables were read from each datasheet's text or rendered table.
Parts whose drawing or table could not be confirmed were left out (74HC534 / 74HC564 pin 11 and polarity,
74HC4094 strobe behaviour, 74HCT4053 pin list, 74HC4543 pin figure, 74HCT161/163 mode table).
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm rows) via dip_build.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
HC_V = (2.0, 6.0)
HCT_V = (4.5, 5.5)

KIND = {"in": "sig_in", "out": "sig_out", "od": "sig_out", "io": "io", "gnd": "gnd", "vcc": "power", "nc": "nc", "an": "analog"}


def W(pin_id, board_pin, tie=False):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


def build_pins(spec, vcc_range, family):
    """spec: list of (pin_id, name, kind, text) in datasheet pin-number order."""
    lo, hi = vcc_range
    out = []
    for n, (pid, name, kind, text) in enumerate(spec, start=1):
        tags = [f"pin {n}"]
        if kind == "vcc":
            p = pin(pid, name, "power", f"Positive supply, {lo:g} V to {hi:g} V. Put a 100 nF capacitor between this pin and GND, close to the chip.",
                    tags, accepts=[lo, hi])
        elif kind == "gnd":
            p = pin(pid, name, "gnd", text, tags)
        elif kind == "in":
            extra = {"min_high_v": 2.0} if family == "HCT" else {}
            p = pin(pid, name, "sig_in", text, tags, **extra)
        elif kind == "out":
            p = pin(pid, name, "sig_out", text, tags, drives_v="vcc")
        elif kind == "io":
            p = pin(pid, name, "io", text, tags, drives_v="vcc")
        elif kind == "nc":
            p = pin(pid, name, "nc", text, tags)
        elif kind == "an":
            p = pin(pid, name, "analog", text, tags)
        else:
            raise ValueError(kind)
        out.append(p)
    return out


def dip_part(c):
    spec = c["spec"]
    n = len(spec)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    family = c["family"]
    vr = c.get("vcc_range", HCT_V if family == "HCT" else HC_V)
    pins = build_pins(spec, vr, family)
    ids = [s[0] for s in spec]
    sup = f"{vr[0]:g} V to {vr[1]:g} V ({'HCT' if family == 'HCT' else 'HC'})"
    specs = [["Supply", sup]] + c["specs"] + [["Package", f"DIP-{n}"]]
    extra = c.get("notes", "")
    data = dict(
        name=c["name"], category="ic", summary=c["summary"], interfaces=["Logic"], camera=[14, 26, 30],
        specs=specs, pins=pins, parts=dip_parts(c["inside"]), gotchas=c["gotchas"],
        model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                     f"Pin names and numbers follow the {c['sub']} datasheet (pin table and top-view drawing). {extra}").strip(),
        sources=[S(f"TI {c['label']} datasheet (PDF)", TI + c["pdf"], c["used_for"]),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=c["title"], fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    wiring = [W("VCC", "5V"), W("GND", "GND_1")]
    for pid, bp in c["used"].items():
        wiring.append(W(pid, bp))
    for pid, lvl in c.get("ties", {}).items():
        wiring.append(W(pid, "5V" if lvl == "H" else "GND_2", tie=True))
    data["wiring"] = wiring
    emit(c["cid"], dip_build(f"{c['name']}, DIP-{n}.", ids, c["label"], c["sub"]), data, c["sketch_name"], c["sketch"])


SUB_TI = "TI"

# ---------------------------------------------------------------- 74HC173
dip_part(dict(
    cid="74hc173", name="74HC173 quad D flip-flop, 3-state outputs", family="HC", label="CD74HC173", sub=SUB_TI,
    pdf="cd74hc173.pdf", used_for="pin configuration (top view, rendered) and Table 7-1 truth table (rendered); 2 V to 6 V supply",
    summary="Four D flip-flops that share one clock, one reset and two data enables, with 3-state outputs. Data loads on the rising clock edge only when both enables are LOW.",
    inside="Four D-type flip-flops on one clock line. The two output enables gate the Q pins to high impedance, and the two data enables decide whether a clock edge loads D or holds the old value.",
    spec=[("OE1", "OE1", "in", "Output enable 1, active LOW. A HIGH here puts all four Q outputs into high impedance. The flip-flops keep running."),
          ("OE2", "OE2", "in", "Output enable 2, active LOW. Same action as OE1; either HIGH disables the outputs."),
          ("Q0", "Q0", "out", "Flip-flop 0 output (3-state)."),
          ("Q1", "Q1", "out", "Flip-flop 1 output (3-state)."),
          ("Q2", "Q2", "out", "Flip-flop 2 output (3-state)."),
          ("Q3", "Q3", "out", "Flip-flop 3 output (3-state)."),
          ("CP", "CP", "in", "Clock. The flip-flops load D on the rising edge (LOW to HIGH)."),
          ("GND", "GND", "gnd", "Ground."),
          ("E1", "E1 (active LOW)", "in", "Data enable 1. Both E1 and E2 must be LOW for a clock edge to load D. If either is HIGH, the flip-flops hold."),
          ("E2", "E2 (active LOW)", "in", "Data enable 2. Same rule as E1."),
          ("D3", "D3", "in", "Data input, flip-flop 3."),
          ("D2", "D2", "in", "Data input, flip-flop 2."),
          ("D1", "D1", "in", "Data input, flip-flop 1."),
          ("D0", "D0", "in", "Data input, flip-flop 0."),
          ("MR", "MR (master reset)", "in", "Master reset, active HIGH. HIGH sets all Q outputs LOW at once, without a clock edge."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Quad D flip-flop, shared clock, master reset, two active-LOW data enables"], ["Outputs", "3-state, Q only (no inverted outputs)"]],
    gotchas=["The flip-flops load on the RISING clock edge. If E1 or E2 is HIGH at that edge, the old value stays.",
             "MR is active HIGH and does not wait for the clock. Tie it LOW when you do not use it, or the outputs stay at 0.",
             "OE1 and OE2 are active LOW. A HIGH disables the outputs but does not stop the flip-flops, so the data is still there when the outputs come back.",
             "Do not leave the D, E or OE inputs floating. Tie unused ones to GND or 5 V."],
    used={"CP": "D2", "D0": "D3", "Q0": "D4"}, ties={"OE1": "L", "OE2": "L", "E1": "L", "E2": "L", "MR": "L", "D1": "L", "D2": "L", "D3": "L"},
    title="Clock one bit into Q0", sketch_name="dflip173", sketch="""
// 74HC173: flip-flop 0 loads D0 on each rising clock edge. The enables (E1, E2) and outputs (OE1, OE2) are tied LOW, MR is tied LOW.
// Wiring: CP (pin 7) -> D2, D0 (pin 14) -> D3, Q0 (pin 3) -> D4, VCC -> 5V, GND -> GND.
// Expected: D0=0 gives Q0=0 after the clock; D0=1 gives Q0=1 after the clock.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  for (int v = 0; v < 2; v++) {
    digitalWrite(3, v);
    delay(2);
    digitalWrite(2, HIGH);   // rising edge loads D0
    delay(2);
    digitalWrite(2, LOW);
    delay(2);
    Serial.print("D0="); Serial.print(v);
    Serial.print("  Q0="); Serial.println(digitalRead(4));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HC366
dip_part(dict(
    cid="74hc366", name="74HC366 hex inverting buffer, 3-state", family="HC", label="CD74HC366", sub=SUB_TI,
    pdf="cd74hc366.pdf", used_for="pin table (Table 4-1) and Table 7-1 function table; 2 V to 6 V supply; the HC366 is the inverting part (the HC365 is not)",
    summary="Six inverting buffers in one package, with two active-LOW output enables that are NORed together. A LOW input gives a HIGH output, when the outputs are enabled.",
    inside="Six inverting 3-state buffers. OE1 and OE2 are combined so that both must be LOW for the outputs to drive.",
    spec=[("OE1", "OE1", "in", "Output enable 1, active LOW. Outputs are enabled only when OE1 and OE2 are both LOW."),
          ("A1", "1A", "in", "Buffer 1 input."),
          ("Y1", "1Y", "out", "Buffer 1 output. Inverted: LOW input gives HIGH output."),
          ("A2", "2A", "in", "Buffer 2 input."),
          ("Y2", "2Y", "out", "Buffer 2 output, inverted."),
          ("A3", "3A", "in", "Buffer 3 input."),
          ("Y3", "3Y", "out", "Buffer 3 output, inverted."),
          ("GND", "GND", "gnd", "Ground."),
          ("Y4", "4Y", "out", "Buffer 4 output, inverted."),
          ("A4", "4A", "in", "Buffer 4 input."),
          ("Y5", "5Y", "out", "Buffer 5 output, inverted."),
          ("A5", "5A", "in", "Buffer 5 input."),
          ("Y6", "6Y", "out", "Buffer 6 output, inverted."),
          ("A6", "6A", "in", "Buffer 6 input."),
          ("OE2", "OE2", "in", "Output enable 2, active LOW. Same rule as OE1."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Y = NOT A when OE1 and OE2 are LOW; Y is high impedance otherwise"], ["Buffers", "6, inverting"]],
    gotchas=["It is the inverting part. The HC365 has the same pins but does NOT invert, so read the part number before you wire it.",
             "Both enables must be LOW to drive. Either one HIGH puts all six outputs into high impedance (floating), not LOW.",
             "The six inputs must not float. Unused channels are tied to GND here."],
    used={"A1": "D2", "Y1": "D3"}, ties={"OE1": "L", "OE2": "L", "A2": "L", "A3": "L", "A4": "L", "A5": "L", "A6": "L"},
    title="Read one inverting buffer", sketch_name="inv366", sketch="""
// 74HC366: buffer 1 inverts. OE1 and OE2 are tied LOW (outputs enabled). Other inputs are tied LOW.
// Wiring: 1A (pin 2) -> D2, 1Y (pin 3) -> D3, VCC -> 5V, GND -> GND.
// Expected: A=0 gives Y=1, A=1 gives Y=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  for (int a = 0; a < 2; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  Y="); Serial.println(digitalRead(3));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HC109
dip_part(dict(
    cid="74hc109", name="74HC109 dual J-K flip-flop, preset and clear", family="HC", label="SN74HC109", sub=SUB_TI,
    pdf="sn74hc109.pdf", used_for="pin configuration (top view, rendered) and Table 7-1 function table (rising-edge clock); 2 V to 6 V supply",
    summary="Two J-K flip-flops with active-LOW preset and clear. Each one changes on the rising clock edge. The K input is active LOW (K-bar): with J HIGH and K-bar LOW the output toggles on every clock edge.",
    inside="Two J-K flip-flops. Each has an active-LOW preset and clear, and a rising-edge clock input.",
    spec=[("CLR1", "1CLR (active LOW)", "in", "Clear for flip-flop 1. LOW forces 1Q to LOW, without the clock."),
          ("J1", "1J", "in", "Flip-flop 1, J input. J and K together choose the action on the clock edge."),
          ("K1", "1K-bar (active LOW K)", "in", "Flip-flop 1, K input, active LOW (K-bar on the datasheet). K-bar LOW means K = 1. J HIGH with K-bar LOW toggles; J LOW with K-bar HIGH holds."),
          ("CLK1", "1CLK", "in", "Clock 1. Changes on the RISING edge (LOW to HIGH)."),
          ("PRE1", "1PRE (active LOW)", "in", "Preset for flip-flop 1. LOW forces 1Q to HIGH, without the clock."),
          ("Q1", "1Q", "out", "Flip-flop 1 output."),
          ("QN1", "1Q (inverted)", "out", "Flip-flop 1 inverted output."),
          ("GND", "GND", "gnd", "Ground."),
          ("QN2", "2Q (inverted)", "out", "Flip-flop 2 inverted output."),
          ("Q2", "2Q", "out", "Flip-flop 2 output."),
          ("PRE2", "2PRE (active LOW)", "in", "Preset for flip-flop 2."),
          ("CLK2", "2CLK", "in", "Clock 2. Rising edge."),
          ("K2", "2K-bar (active LOW K)", "in", "Flip-flop 2, K input, active LOW (K-bar on the datasheet)."),
          ("J2", "2J", "in", "Flip-flop 2, J input."),
          ("CLR2", "2CLR (active LOW)", "in", "Clear for flip-flop 2."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Dual J-K flip-flop, rising-edge clock, active-LOW preset and clear"], ["Outputs", "Q and inverted Q, each flip-flop"]],
    gotchas=["It clocks on the RISING edge. The 74HC73 in this collection clocks on the FALLING edge and has a different pinout.",
             "PRE and CLR are both active LOW. If both are LOW at the same time, both outputs go HIGH and the state is not stable when they are released.",
             "K-bar is active LOW, so tying it LOW means K = 1. To make a D flip-flop, tie J and K-bar together. Tie unused inputs to a level; a floating input can make the output glitch."],
    used={"CLR1": "D3", "CLK1": "D2", "Q1": "D4"}, ties={"J1": "H", "K1": "L", "PRE1": "H", "CLR2": "H", "PRE2": "H", "J2": "L", "K2": "H", "CLK2": "L"},
    title="Toggle flip-flop 1 on rising edges", sketch_name="jk109", sketch="""
// 74HC109: flip-flop 1 with J = HIGH and K-bar = LOW (K = 1) toggles on each rising clock edge. PRE1 and flip-flop 2 are tied off.
// Wiring: 1CLR (pin 1) -> D3, 1CLK (pin 4) -> D2, 1Q (pin 6) -> D4, 1J (pin 2) and 1PRE (pin 5) tied to 5V, 1K-bar (pin 3) tied to GND, VCC -> 5V, GND -> GND.
// Expected: after clear Q=0, then the clock gives Q=1, 0, 1, 0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  digitalWrite(3, LOW);    // clear (active LOW)
  delay(2);
  digitalWrite(3, HIGH);   // release clear
  delay(2);
  Serial.print("after clear Q="); Serial.println(digitalRead(4));
  for (int i = 1; i <= 4; i++) {
    digitalWrite(2, HIGH); // rising edge
    delay(2);
    digitalWrite(2, LOW);
    delay(2);
    Serial.print("clock "); Serial.print(i);
    Serial.print(" Q="); Serial.println(digitalRead(4));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HC640
dip_part(dict(
    cid="74hc640", name="74HC640 octal bus transceiver, inverting", family="HC", label="SN74HC640", sub=SUB_TI,
    pdf="sn74hc640.pdf", used_for="pin configuration (top view, rendered), Table 7-1 function table (DIR and OE), 'Inverting logic' feature; 2 V to 6 V supply",
    summary="Eight inverting bus transceivers. DIR picks the direction (A to B or B to A) and OE disconnects both buses. The data is inverted on the way through.",
    inside="Eight pairs of inverting 3-state buffers, one pair per bit, that point in opposite directions. DIR and OE steer them.",
    spec=[("DIR", "DIR", "in", "Direction. HIGH: A bus drives the B bus. LOW: B bus drives the A bus. Only matters when OE is LOW."),
          ("A1", "A1", "io", "A bus bit 1 (3-state, inverting)."),
          ("A2", "A2", "io", "A bus bit 2."),
          ("A3", "A3", "io", "A bus bit 3."),
          ("A4", "A4", "io", "A bus bit 4."),
          ("A5", "A5", "io", "A bus bit 5."),
          ("A6", "A6", "io", "A bus bit 6."),
          ("A7", "A7", "io", "A bus bit 7."),
          ("A8", "A8", "io", "A bus bit 8."),
          ("GND", "GND", "gnd", "Ground."),
          ("B8", "B8", "io", "B bus bit 8 (3-state, inverting)."),
          ("B7", "B7", "io", "B bus bit 7."),
          ("B6", "B6", "io", "B bus bit 6."),
          ("B5", "B5", "io", "B bus bit 5."),
          ("B4", "B4", "io", "B bus bit 4."),
          ("B3", "B3", "io", "B bus bit 3."),
          ("B2", "B2", "io", "B bus bit 2."),
          ("B1", "B1", "io", "B bus bit 1 (3-state, inverting)."),
          ("OE", "OE (active LOW)", "in", "Output enable, active LOW. HIGH isolates both buses (both sides high impedance)."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "8-bit bus transceiver, inverting, DIR chooses direction, OE isolates"], ["Channels", "8"]],
    gotchas=["It inverts: a HIGH on the driving side comes out LOW on the other side.",
             "Never drive both sides of one bit at once. With DIR and OE set wrongly, two outputs fight each other.",
             "Set OE HIGH before you change DIR when the bus is shared. The bus floats when OE is HIGH, so do not rely on it holding a level.",
             "In this demo B2 to B8 are left open. That is safe for bit 1 because each bit is independent, but in a real circuit tie unused B inputs to GND or 5 V."],
    used={"B1": "D2", "A1": "D3"}, ties={"DIR": "L", "OE": "L"},
    title="Invert one bit from B to A", sketch_name="bus640", sketch="""
// 74HC640: DIR LOW carries B to A. OE is LOW (enabled). Bit 1 is inverting.
// Wiring: B1 (pin 18) -> D2, A1 (pin 2) -> D3, DIR (pin 1) and OE (pin 19) tied LOW, B2 to B8 left open, VCC -> 5V, GND -> GND.
// Expected: B1=0 gives A1=1, B1=1 gives A1=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  for (int b = 0; b < 2; b++) {
    digitalWrite(2, b);
    delay(5);
    Serial.print("B1="); Serial.print(b);
    Serial.print("  A1="); Serial.println(digitalRead(3));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT125
dip_part(dict(
    cid="74hct125", name="74HCT125 quad bus buffer, 3-state, active-LOW enable", family="HCT", label="SN74HCT125", sub=SUB_TI,
    pdf="sn74hct125.pdf", used_for="pin configuration (top view, rendered; D/N package), Table 7-1 function table, 4.5 V to 5.5 V supply",
    summary="Four non-inverting buffers, each with its own active-LOW output enable. When the enable is HIGH the output is high impedance (floating).",
    inside="Four non-inverting 3-state buffers. Each one has its own output enable, and the output is high impedance when that enable is HIGH.",
    spec=[("OE1", "1OE (active LOW)", "in", "Output enable for buffer 1. LOW: Y follows A. HIGH: Y is high impedance (floating)."),
          ("A1", "1A", "in", "Buffer 1 input."),
          ("Y1", "1Y", "out", "Buffer 1 output (3-state, non-inverting)."),
          ("OE2", "2OE (active LOW)", "in", "Output enable for buffer 2."),
          ("A2", "2A", "in", "Buffer 2 input."),
          ("Y2", "2Y", "out", "Buffer 2 output."),
          ("GND", "GND", "gnd", "Ground."),
          ("Y3", "3Y", "out", "Buffer 3 output."),
          ("A3", "3A", "in", "Buffer 3 input."),
          ("OE3", "3OE (active LOW)", "in", "Output enable for buffer 3."),
          ("Y4", "4Y", "out", "Buffer 4 output."),
          ("A4", "4A", "in", "Buffer 4 input."),
          ("OE4", "4OE (active LOW)", "in", "Output enable for buffer 4."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Quad non-inverting buffer, active-LOW output enable"], ["Buffers", "4"]],
    gotchas=["OE is active LOW: LOW enables the output, HIGH makes it high impedance. The 74HCT126 in this collection is the opposite (active HIGH enable).",
             "Tie an unused OE to 5 V, so that output stays off. A floating enable can switch the output on and off at random.",
             "Two outputs tied to the same wire must never both be enabled. That is bus contention and can damage the outputs.",
             "HCT inputs need 4.5 V to 5.5 V supply. Do not run this part from a 3.3 V board."],
    used={"A1": "D2", "Y1": "D3"}, ties={"OE1": "L", "A2": "L", "OE2": "H", "A3": "L", "OE3": "H", "A4": "L", "OE4": "H"},
    title="Buffer one bit through 1OE", sketch_name="buf125", sketch="""
// 74HCT125: buffer 1 is enabled (1OE tied LOW). Buffers 2 to 4 are disabled (their OE tied HIGH), with their inputs tied LOW.
// Wiring: 1A (pin 2) -> D2, 1Y (pin 3) -> D3, 1OE (pin 1) -> GND, VCC -> 5V, GND -> GND.
// Expected: A=0 gives Y=0, A=1 gives Y=1 (non-inverting).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  for (int a = 0; a < 2; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  Y="); Serial.println(digitalRead(3));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT126
dip_part(dict(
    cid="74hct126", name="74HCT126 quad bus buffer, 3-state, active-HIGH enable", family="HCT", label="CD74HCT126", sub=SUB_TI,
    pdf="cd74hct126.pdf", used_for="pin table (Pin Functions, with pin numbers) and Table 8-1 function table; 4.5 V to 5.5 V supply",
    summary="Four non-inverting buffers, each with its own active-HIGH output enable. When the enable is LOW the output is high impedance (floating).",
    inside="Four non-inverting 3-state buffers. Each one has its own output enable, which is active HIGH here.",
    spec=[("OE1", "1OE (active HIGH)", "in", "Output enable for buffer 1. HIGH: Y follows A. LOW: Y is high impedance (floating)."),
          ("A1", "1A", "in", "Buffer 1 input."),
          ("Y1", "1Y", "out", "Buffer 1 output (3-state, non-inverting)."),
          ("OE2", "2OE (active HIGH)", "in", "Output enable for buffer 2."),
          ("A2", "2A", "in", "Buffer 2 input."),
          ("Y2", "2Y", "out", "Buffer 2 output."),
          ("GND", "GND", "gnd", "Ground."),
          ("Y3", "3Y", "out", "Buffer 3 output."),
          ("A3", "3A", "in", "Buffer 3 input."),
          ("OE3", "3OE (active HIGH)", "in", "Output enable for buffer 3."),
          ("Y4", "4Y", "out", "Buffer 4 output."),
          ("A4", "4A", "in", "Buffer 4 input."),
          ("OE4", "4OE (active HIGH)", "in", "Output enable for buffer 4."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Quad non-inverting buffer, active-HIGH output enable"], ["Buffers", "4"]],
    gotchas=["OE is active HIGH here: HIGH enables the output. The 74HCT125 has the opposite polarity, so the two parts are not interchangeable without changing the enable wiring.",
             "When disabled the output is high impedance, not LOW. Tie unused enables to GND so the outputs stay off.",
             "Two enabled outputs on one wire is bus contention. Enable only one driver per wire at a time.",
             "HCT inputs need 4.5 V to 5.5 V supply."],
    used={"OE1": "D5", "A1": "D2", "Y1": "D3"}, ties={"OE2": "L", "A2": "L", "OE3": "L", "A3": "L", "OE4": "L", "A4": "L"},
    title="Enable buffer 1 with D5", sketch_name="buf126", sketch="""
// 74HCT126: buffer 1 is enabled by D5 (OE1 HIGH). Buffers 2 to 4 are disabled (OE tied LOW), with inputs tied LOW.
// Wiring: 1OE (pin 1) -> D5, 1A (pin 2) -> D2, 1Y (pin 3) -> D3, VCC -> 5V, GND -> GND.
// Expected: with the enable HIGH, A=0 gives Y=0 and A=1 gives Y=1. With the enable LOW, Y is high impedance.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(5, OUTPUT);
  for (int en = 0; en < 2; en++) {
    digitalWrite(5, en);
    digitalWrite(2, HIGH);
    delay(5);
    Serial.print("OE="); Serial.print(en);
    Serial.print("  A=1  Y="); Serial.println(digitalRead(3));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT139
dip_part(dict(
    cid="74hct139", name="74HCT139 dual 2-to-4 line decoder", family="HCT", label="SN74HCT139", sub=SUB_TI,
    pdf="sn74hct139.pdf", used_for="pin configuration (top view, rendered) and Table 8-1 function table (active-LOW outputs); 4.5 V to 5.5 V supply",
    summary="Two independent 2-to-4 decoders. A two-bit address picks one of four outputs, which goes LOW. The enable (G) must be LOW for the decoder to work.",
    inside="Two 2-to-4 decoders: each has two address inputs and an active-LOW enable, and four active-LOW outputs.",
    spec=[("G1", "1G (active LOW)", "in", "Enable for decoder 1. LOW: decoder works. HIGH: all four 1Y outputs are HIGH."),
          ("A1", "1A (address bit 0)", "in", "Address for decoder 1, the low bit. A = 1 selects an output one step higher."),
          ("B1", "1B (address bit 1)", "in", "Address for decoder 1, the high bit."),
          ("Y1_0", "1Y0", "out", "Decoder 1 output 0, active LOW. Pulls LOW when B=0, A=0."),
          ("Y1_1", "1Y1", "out", "Decoder 1 output 1, active LOW. Pulls LOW when B=0, A=1."),
          ("Y1_2", "1Y2", "out", "Decoder 1 output 2, active LOW. Pulls LOW when B=1, A=0."),
          ("Y1_3", "1Y3", "out", "Decoder 1 output 3, active LOW. Pulls LOW when B=1, A=1."),
          ("GND", "GND", "gnd", "Ground."),
          ("Y2_3", "2Y3", "out", "Decoder 2 output 3, active LOW."),
          ("Y2_2", "2Y2", "out", "Decoder 2 output 2, active LOW."),
          ("Y2_1", "2Y1", "out", "Decoder 2 output 1, active LOW."),
          ("Y2_0", "2Y0", "out", "Decoder 2 output 0, active LOW."),
          ("B2", "2B (address bit 1)", "in", "Address for decoder 2, high bit."),
          ("A2", "2A (address bit 0)", "in", "Address for decoder 2, low bit."),
          ("G2", "2G (active LOW)", "in", "Enable for decoder 2."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Two 2-to-4 decoders, active-LOW outputs, active-LOW enable"], ["Outputs", "8 (4 per decoder)"]],
    gotchas=["The outputs are active LOW. The chosen line goes LOW and the other three stay HIGH. Read the LOW one.",
             "B is the high address bit. Swapping A and B picks outputs 1 and 2 the wrong way round.",
             "The enable G is active LOW. Holding it HIGH makes every output HIGH, so the decoder looks dead.",
             "Tie the unused decoder's enable HIGH and its address inputs LOW, so its outputs stay HIGH and nothing floats."],
    used={"A1": "D2", "B1": "D3", "Y1_0": "D4", "Y1_1": "D5", "Y1_2": "D6", "Y1_3": "D7"}, ties={"G1": "L", "G2": "H", "A2": "L", "B2": "L"},
    title="Decode a 2-bit address", sketch_name="dec139", sketch="""
// 74HCT139: decoder 1 is enabled (1G tied LOW). Outputs are active LOW; the chosen one reads LOW.
// Wiring: 1A (pin 2) -> D2, 1B (pin 3) -> D3, 1Y0 (pin 4) -> D4, 1Y1 (pin 5) -> D5, 1Y2 (pin 6) -> D6, 1Y3 (pin 7) -> D7,
// 1G (pin 1) -> GND, decoder 2 tied off (2G to 5V, 2A and 2B to GND), VCC -> 5V, GND -> GND.
// Expected: address 0 makes 1Y0 LOW, address 1 makes 1Y1 LOW, address 2 makes 1Y2 LOW, address 3 makes 1Y3 LOW.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(2, addr & 1);        // A (low bit)
    digitalWrite(3, (addr >> 1) & 1); // B (high bit)
    delay(5);
    Serial.print("addr "); Serial.print(addr);
    Serial.print("  Y0="); Serial.print(digitalRead(4));
    Serial.print(" Y1="); Serial.print(digitalRead(5));
    Serial.print(" Y2="); Serial.print(digitalRead(6));
    Serial.print(" Y3="); Serial.println(digitalRead(7));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT164
dip_part(dict(
    cid="74hct164", name="74HCT164 8-bit serial-in parallel-out shift register", family="HCT", label="CD74HCT164", sub=SUB_TI,
    pdf="cd74hct164.pdf", used_for="pin configuration (top view, rendered), truth table (Operating Mode table), 4.5 V to 5.5 V supply for HCT",
    summary="Eight-bit shift register. Data goes in serially on A and B, and each rising clock edge moves it one place along QA to QH. CLR is active LOW and clears all eight outputs.",
    inside="Eight D-type flip-flops in a chain. QA takes the AND of the two serial inputs on each clock edge, and each later stage takes the output of the one before it.",
    spec=[("A", "A", "in", "Serial data input A. QA takes A AND B on each rising clock edge."),
          ("B", "B", "in", "Serial data input B. Tie it HIGH to use A alone."),
          ("QA", "QA", "out", "Output of stage 1 (first bit out)."),
          ("QB", "QB", "out", "Output of stage 2."),
          ("QC", "QC", "out", "Output of stage 3."),
          ("QD", "QD", "out", "Output of stage 4."),
          ("GND", "GND", "gnd", "Ground."),
          ("CLK", "CLK", "in", "Clock. Data shifts on the RISING edge (LOW to HIGH)."),
          ("CLR", "CLR (active LOW)", "in", "Clear, active LOW. LOW forces all eight outputs LOW, with or without the clock."),
          ("QE", "QE", "out", "Output of stage 5."),
          ("QF", "QF", "out", "Output of stage 6."),
          ("QG", "QG", "out", "Output of stage 7."),
          ("QH", "QH", "out", "Output of stage 8 (last bit out)."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "8-bit serial-in, parallel-out shift register with active-LOW clear"], ["Serial inputs", "2 (A AND B)"]],
    gotchas=["Both serial inputs feed one AND gate. If B is left floating or LOW, QA stays LOW no matter what A is doing.",
             "QA is pin 3 and QH is pin 13. Pin 8 is the clock, not an output.",
             "Data moves on the rising clock edge. Changing A between clock edges has no effect on the outputs.",
             "CLR is active LOW. Tie it HIGH when you do not need to clear."],
    used={"A": "D2", "QA": "D3", "CLK": "D4"}, ties={"B": "H", "CLR": "H"},
    title="Shift a bit through QA", sketch_name="shift164", sketch="""
// 74HCT164: serial bit on A (B tied HIGH so QA = A on each clock edge). The bit appears on QA one clock later.
// Wiring: A (pin 1) -> D2, QA (pin 3) -> D3, CLK (pin 8) -> D4, B (pin 2) and CLR (pin 9) -> 5V, VCC -> 5V, GND -> GND.
// Expected: sending 1 then 0 gives QA=1 then QA=0 after each clock pulse.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  digitalWrite(4, LOW);
  int bits[4] = {1, 0, 1, 1};
  for (int i = 0; i < 4; i++) {
    digitalWrite(2, bits[i]);
    digitalWrite(4, HIGH);      // rising edge shifts the bit in
    delay(2);
    digitalWrite(4, LOW);
    delay(2);
    Serial.print("sent "); Serial.print(bits[i]);
    Serial.print("  QA="); Serial.println(digitalRead(3));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT240
dip_part(dict(
    cid="74hct240", name="74HCT240 octal inverting buffer, 3-state", family="HCT", label="SN74HCT240", sub=SUB_TI,
    pdf="sn74hct240.pdf", used_for="pin table (Table 4-1 with pin numbers), Table 6-1 function table, 'inverting' function; 4.5 V to 5.5 V supply",
    summary="Eight inverting buffers in two groups of four, each group with its own active-LOW output enable. A LOW input gives a HIGH output, when the group is enabled.",
    inside="Two groups of four inverting 3-state buffers. Each group has one active-LOW output enable.",
    spec=[("G1OE", "1OE (active LOW)", "in", "Output enable for buffers 1A1 to 1A4. LOW: enabled. HIGH: outputs 1Y1 to 1Y4 are high impedance."),
          ("G1A1", "1A1", "in", "Group 1 input 1. Inverted to 1Y1."),
          ("G2Y4", "2Y4", "out", "Group 2 output 4 (inverted from 2A4)."),
          ("G1A2", "1A2", "in", "Group 1 input 2."),
          ("G2Y3", "2Y3", "out", "Group 2 output 3 (inverted from 2A3)."),
          ("G1A3", "1A3", "in", "Group 1 input 3."),
          ("G2Y2", "2Y2", "out", "Group 2 output 2 (inverted from 2A2)."),
          ("G1A4", "1A4", "in", "Group 1 input 4."),
          ("G2Y1", "2Y1", "out", "Group 2 output 1 (inverted from 2A1)."),
          ("GND", "GND", "gnd", "Ground."),
          ("G2A1", "2A1", "in", "Group 2 input 1."),
          ("G1Y4", "1Y4", "out", "Group 1 output 4 (inverted from 1A4)."),
          ("G2A2", "2A2", "in", "Group 2 input 2."),
          ("G1Y3", "1Y3", "out", "Group 1 output 3 (inverted)."),
          ("G2A3", "2A3", "in", "Group 2 input 3."),
          ("G1Y2", "1Y2", "out", "Group 1 output 2 (inverted)."),
          ("G2A4", "2A4", "in", "Group 2 input 4."),
          ("G1Y1", "1Y1", "out", "Group 1 output 1 (inverted from 1A1)."),
          ("G2OE", "2OE (active LOW)", "in", "Output enable for group 2."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Octal inverting buffer, two groups of 4 with active-LOW enables"], ["Buffers", "8, inverting"]],
    gotchas=["It inverts: a HIGH input becomes a LOW output. The non-inverting version of this pinout is a different part (the 74HCT244 in this collection), so do not swap them blindly.",
             "Each group has its own enable, and both are active LOW. Tie an unused group's enable HIGH, not open.",
             "When disabled the outputs are high impedance (floating), not LOW.",
             "The pin numbers are not in order: group 1 inputs are pins 2, 4, 6, 8 and group 1 outputs are pins 18, 16, 14, 12. Check the table before you wire."],
    used={"G1A1": "D2", "G1Y1": "D3"}, ties={"G1OE": "L", "G1A2": "L", "G1A3": "L", "G1A4": "L", "G2OE": "H", "G2A1": "L", "G2A2": "L", "G2A3": "L", "G2A4": "L"},
    title="Invert one bit through group 1", sketch_name="inv240", sketch="""
// 74HCT240: group 1 is enabled (1OE tied LOW). 1A1 is inverted to 1Y1. Group 2 is disabled (2OE tied HIGH).
// Wiring: 1A1 (pin 2) -> D2, 1Y1 (pin 18) -> D3, 1OE (pin 1) -> GND, 2OE (pin 19) -> 5V, other inputs tied LOW, VCC -> 5V, GND -> GND.
// Expected: A=0 gives Y=1, A=1 gives Y=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  for (int a = 0; a < 2; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  Y="); Serial.println(digitalRead(3));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT273
dip_part(dict(
    cid="74hct273", name="74HCT273 octal D flip-flop with clear", family="HCT", label="SN74HCT273", sub=SUB_TI,
    pdf="sn74hct273.pdf", used_for="pin table (Table 4-1 with pin numbers), Table 7-1 function table (each flip-flop); 4.5 V to 5.5 V supply",
    summary="Eight D flip-flops that share one rising-edge clock and one active-LOW clear. Each output copies its D input on the clock edge. There is no output enable.",
    inside="Eight D-type flip-flops on one clock line with a shared active-LOW clear. The outputs are always driven (no 3-state).",
    spec=[("CLR", "CLR (active LOW)", "in", "Clear for all eight flip-flops. LOW forces every Q to LOW, without the clock."),
          ("Q1", "1Q", "out", "Output of flip-flop 1."),
          ("D1", "1D", "in", "Data input of flip-flop 1. Copied to 1Q on the rising clock edge."),
          ("D2", "2D", "in", "Data input of flip-flop 2."),
          ("Q2", "2Q", "out", "Output of flip-flop 2."),
          ("Q3", "3Q", "out", "Output of flip-flop 3."),
          ("D3", "3D", "in", "Data input of flip-flop 3."),
          ("D4", "4D", "in", "Data input of flip-flop 4."),
          ("Q4", "4Q", "out", "Output of flip-flop 4."),
          ("GND", "GND", "gnd", "Ground."),
          ("CLK", "CLK", "in", "Clock for all eight. Rising edge (LOW to HIGH)."),
          ("Q5", "5Q", "out", "Output of flip-flop 5."),
          ("D5", "5D", "in", "Data input of flip-flop 5."),
          ("D6", "6D", "in", "Data input of flip-flop 6."),
          ("Q6", "6Q", "out", "Output of flip-flop 6."),
          ("Q7", "7Q", "out", "Output of flip-flop 7."),
          ("D7", "7D", "in", "Data input of flip-flop 7."),
          ("D8", "8D", "in", "Data input of flip-flop 8."),
          ("Q8", "8Q", "out", "Output of flip-flop 8."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Octal D flip-flop, rising-edge clock, active-LOW clear, no output enable"], ["Outputs", "8, non-inverting, always driven"]],
    gotchas=["The outputs are never high impedance. Unlike the 74HCT374 there is no output enable, so the Q pins always drive a level.",
             "Data is copied only on the RISING clock edge. The D pins can change at any other time with no effect.",
             "CLR is active LOW and clears all eight at once. Tie it HIGH when not clearing; a floating clear can wipe the register.",
             "Unused D inputs must be tied to a level (done here for D2 to D8, except the one in use)."],
    used={"D1": "D2", "Q1": "D3", "CLK": "D4"}, ties={"CLR": "H", "D2": "L", "D3": "L", "D4": "L", "D5": "L", "D6": "L", "D7": "L", "D8": "L"},
    title="Store one bit on the clock edge", sketch_name="reg273", sketch="""
// 74HCT273: flip-flop 1 copies 1D on each rising clock edge. CLR is tied HIGH (no clear).
// Wiring: 1D (pin 3) -> D2, 1Q (pin 2) -> D3, CLK (pin 11) -> D4, CLR (pin 1) -> 5V, unused D inputs tied LOW, VCC -> 5V, GND -> GND.
// Expected: sending 1 then 0 gives 1Q=1 then 1Q=0 after the clock pulse.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  digitalWrite(4, LOW);
  int values[2] = {1, 0};
  for (int i = 0; i < 2; i++) {
    digitalWrite(2, values[i]);
    digitalWrite(4, HIGH);     // rising edge
    delay(2);
    digitalWrite(4, LOW);
    delay(2);
    Serial.print("D="); Serial.print(values[i]);
    Serial.print("  1Q="); Serial.println(digitalRead(3));
  }
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT4051
dip_part(dict(
    cid="74hct4051", name="74HCT4051 8-channel analog multiplexer", family="HCT", label="CD74HCT4051", sub=SUB_TI,
    pdf="cd74hct4051.pdf", used_for="pin figure (Figure 4-1, 4051 package, rendered), Table 7-1 function table, HCT supply 4.5 V to 5.5 V; the PDF also covers the 4052 and 4053",
    summary="One analog switch that connects one of eight channels to a common pin. Three address bits pick the channel, and an active-LOW enable turns the whole switch off.",
    inside="Eight analog switches on a shared common line, with a 3-bit address decoder and an active-LOW enable. The switches are bidirectional.",
    spec=[("CH4", "CH A4 (channel 4)", "an", "Analog channel 4. Passes the signal to COM when selected."),
          ("CH6", "CH A6 (channel 6)", "an", "Analog channel 6."),
          ("COM", "COM OUT/IN (common)", "an", "Common analog pin. Connects to whichever channel is selected."),
          ("CH7", "CH A7 (channel 7)", "an", "Analog channel 7."),
          ("CH5", "CH A5 (channel 5)", "an", "Analog channel 5."),
          ("E", "E (enable, active LOW)", "in", "Enable, active LOW. LOW: the selected channel is connected. HIGH: all channels are off."),
          ("VEE", "VEE (negative supply)", "gnd", "Negative supply for the switches. For a 0 V to 5 V single supply, tie it to GND (not to a negative voltage)."),
          ("GND", "GND", "gnd", "Ground."),
          ("S2", "S2 (select, high bit)", "in", "Channel select, high bit (S2 S1 S0 = 100 selects channel 4)."),
          ("S1", "S1 (select)", "in", "Channel select, middle bit."),
          ("S0", "S0 (select, low bit)", "in", "Channel select, low bit."),
          ("CH3", "CH A3 (channel 3)", "an", "Analog channel 3."),
          ("CH0", "CH A0 (channel 0)", "an", "Analog channel 0."),
          ("CH1", "CH A1 (channel 1)", "an", "Analog channel 1."),
          ("CH2", "CH A2 (channel 2)", "an", "Analog channel 2."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "8-channel analog multiplexer with 3-bit select and active-LOW enable"], ["Channels", "8 to 1 (one common pin)"]],
    gotchas=["Keep every analog signal between VEE and VCC. With VEE at GND, that means 0 V to 5 V; a signal outside that range can damage the switch.",
             "Tie VEE to GND for a single supply. Leaving it open is not a valid state.",
             "Only channels 0 and 1 are wired in this demo; the other six are left open. Unconnected analog channels do not affect the others.",
             "E is active LOW. Holding it HIGH disconnects every channel, so COM reads nothing useful.",
             "This is the HCT version of the 74HC4051. The inputs switch at TTL levels, so it suits 5 V logic."],
    used={"S0": "D2", "S1": "D3", "S2": "D4", "COM": "A0", "CH0": "D9", "CH1": "D10", "VEE": "GND_2"}, ties={"E": "L"},
    title="Read one of eight channels", sketch_name="mux4051", sketch="""
// 74HCT4051: S0, S1, S2 pick the channel; E is LOW (enabled); VEE is GND. Channel 0 is driven HIGH by D9 and channel 1 LOW by D10.
// Wiring: S0 (pin 11) -> D2, S1 (pin 10) -> D3, S2 (pin 9) -> D4, COM (pin 3) -> A0, CH0 (pin 13) -> D9, CH1 (pin 14) -> D10,
// E (pin 6) -> GND, VEE (pin 7) -> GND, VCC -> 5V, GND -> GND. Channels 2 to 7 are left open.
// Expected: channel 0 reads near 1023 (D9 is HIGH). Channel 1 reads near 0 (D10 is LOW).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(9, OUTPUT);
  pinMode(10, OUTPUT);
  digitalWrite(9, HIGH);
  digitalWrite(10, LOW);
  for (int ch = 0; ch < 2; ch++) {
    digitalWrite(2, ch & 1);
    digitalWrite(3, (ch >> 1) & 1);
    digitalWrite(4, (ch >> 2) & 1);
    delay(5);
    Serial.print("channel "); Serial.print(ch);
    Serial.print(" reads "); Serial.println(analogRead(A0));
  }
}

void loop() {}
"""))
