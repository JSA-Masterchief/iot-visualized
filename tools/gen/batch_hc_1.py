"""Batch hc_1 (hc-rest): 74HC / CD74HC / 74HCT logic in DIP packages.

Pin numbers come from the TI datasheets (https://www.ti.com/lit/ds/symlink/<part>.pdf, downloaded and read):
the "Pin Functions" tables where the text layer has them, and the top-view drawings (rendered with PyMuPDF and read
by eye) where it does not. Function tables and supply ranges were read from each datasheet's text or rendered table.
Where a datasheet's own table disagrees with its drawing (SN74HCT574, Table 3-1 copies the 244 pins), the drawing is used
and model_notes says so. Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm rows) via dip_build.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
HC_V = (2.0, 6.0)
HCT_V = (4.5, 5.5)
CD4016_V = (2.0, 10.0)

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
        k = KIND[kind]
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
        elif kind == "od":
            p = pin(pid, name, "sig_out", text, tags)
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
        specs=specs, pins=pins, parts=dip_parts(c.get("inside", "The CMOS logic of this part: gates, flip-flops or switches, depending on the family, all on one silicon die.")), gotchas=c["gotchas"],
        model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                     f"Pin names and numbers follow the {c['sub']} datasheet (pin table and top-view drawing). {extra}").strip(),
        sources=[S(f"TI {c['label']} datasheet (PDF)", TI + c["pdf"], c["used_for"]),
                 kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=c["title"], fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    wiring = [W("VCC", "5V"), W("GND", "GND_1")]
    for pid, bp in c["used"].items():
        if bp == "GND":          # an enable held LOW on purpose
            wiring.append(W(pid, "GND_2", tie=True))
        else:
            wiring.append(W(pid, bp))
    for pid, lvl in c.get("ties", {}).items():
        wiring.append(W(pid, "5V" if lvl == "H" else "GND_2", tie=True))
    data["wiring"] = wiring
    emit(c["cid"], dip_build(f"{c['name']}, DIP-{n}.", ids, c["label"], c["sub"]), data, c["sketch_name"], c["sketch"])


SUB_TI = "TI"

# ---------------------------------------------------------------- 74HC03
dip_part(dict(
    cid="74hc03", name="74HC03 quad NAND gate, open-drain outputs", family="HC", label="SN74HC03", sub=SUB_TI,
    pdf="sn74hc03.pdf", used_for="pin table and top-view drawing, open-drain outputs, 2 V to 6 V supply, +-4 mA output at 5 V",
    summary="Four 2-input NAND gates whose outputs are open-drain. Each output can only pull LOW; a pull-up resistor (or the Arduino's internal pull-up) is needed for HIGH.",
    spec=[("1A", "1A", "in", "Gate 1 input A."), ("1B", "1B", "in", "Gate 1 input B."), ("1Y", "1Y", "od", "Gate 1 output, open-drain. Pulls LOW when both inputs are HIGH."),
          ("2A", "2A", "in", "Gate 2 input A."), ("2B", "2B", "in", "Gate 2 input B."), ("2Y", "2Y", "od", "Gate 2 output, open-drain."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "od", "Gate 3 output, open-drain."), ("3A", "3A", "in", "Gate 3 input A."),
          ("3B", "3B", "in", "Gate 3 input B."), ("4Y", "4Y", "od", "Gate 4 output, open-drain."), ("4A", "4A", "in", "Gate 4 input A."),
          ("4B", "4B", "in", "Gate 4 input B."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Y = A AND B, inverted (NAND), open-drain outputs"], ["Output drive", "+-4 mA at 5 V (datasheet features)"]],
    gotchas=["Open-drain means the output can only pull LOW. With no pull-up, the output floats when it should read HIGH.",
             "Use a pull-up to the level you want HIGH at: 10 kOhm to 5 V for a 5 V board. The sketch uses the Uno's INPUT_PULLUP instead.",
             "Two open-drain outputs can share one pull-up; this is the usual wired-AND trick (any LOW pulls the line LOW)."],
    used={"1A": "D2", "1B": "D3", "1Y": "D4"}, ties={"2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    title="Read gate 1 truth table", sketch_name="nand_od", sketch="""
// 74HC03: gate 1 is an open-drain NAND. The output can only pull LOW, so the Uno's internal pull-up
// on D4 supplies the HIGH level. Y reads LOW only when A and B are both HIGH.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, VCC -> 5V, GND -> GND.
// Unused gate inputs are tied LOW.
// Expected: A=0 B=0 Y=1, A=0 B=1 Y=1, A=1 B=0 Y=1, A=1 B=1 Y=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT_PULLUP);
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
"""))

# ---------------------------------------------------------------- 74HC30
dip_part(dict(
    cid="74hc30", name="74HC30 8-input NAND gate", family="HC", label="CD74HC30", sub=SUB_TI,
    pdf="cd74hc30.pdf", used_for="pin table, function (Y = A B C D E F G H, inverted), 2 V to 6 V supply",
    summary="One NAND gate with eight inputs (A to H). The output goes LOW only when all eight inputs are HIGH.",
    spec=[("A", "A", "in", "Input A."), ("B", "B", "in", "Input B."), ("C", "C", "in", "Input C."), ("D", "D", "in", "Input D."),
          ("E", "E", "in", "Input E."), ("F", "F", "in", "Input F."), ("GND", "GND", "gnd", "Ground."), ("Y", "Y", "out", "Output. LOW only when all inputs are HIGH."),
          ("NC1", "NC", "nc", "Not connected."), ("NC2", "NC", "nc", "Not connected."), ("G", "G", "in", "Input G."), ("H", "H", "in", "Input H."),
          ("NC3", "NC", "nc", "Not connected."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Y = NOT(A AND B AND ... AND H)"], ["Inputs", "8"]],
    gotchas=["An unused input must be tied to a level: tie it HIGH (VCC) for a NAND, so it does not change the result. A floating input is not a valid logic level.",
             "The output is LOW only when every input is HIGH, so one LOW input is enough to make it HIGH.",
             "Pins 9, 10 and 13 are not connected inside the chip. Leave them open."],
    used={"A": "D2", "B": "D3", "Y": "D4"}, ties={"C": "H", "D": "H", "E": "H", "F": "H", "G": "H", "H": "H"},
    title="Two-input test of an 8-input NAND", sketch_name="nand8", sketch="""
// 74HC30: an 8-input NAND. Only A and B are driven here; C to H are tied HIGH (to 5V), which does not change the output.
// Wiring: A (pin 1) -> D2, B (pin 2) -> D3, Y (pin 8) -> D4, C to H (pins 3 to 6, 11, 12) -> 5V, VCC -> 5V, GND -> GND.
// Expected: Y = NOT(A AND B) because the other six inputs are HIGH.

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
"""))

# ---------------------------------------------------------------- 74HC73
dip_part(dict(
    cid="74hc73", name="74HC73 dual J-K flip-flop with clear", family="HC", label="CD74HC73", sub=SUB_TI,
    pdf="cd74hc73.pdf", used_for="pin drawing (top view), 'negative-edge trigger' title, function, 2 V to 6 V supply",
    summary="Two J-K flip-flops with a clear input and a falling-edge clock. With J and K both HIGH, each one toggles on every falling clock edge.",
    spec=[("1CP", "1CP", "in", "Clock 1. The flip-flop changes on the falling edge (HIGH to LOW) of this input."),
          ("1R", "1R (active LOW)", "in", "Clear 1. LOW sets Q to 0 whatever the clock does. Keep HIGH to run."),
          ("1K", "1K", "in", "Flip-flop 1, K input."),
          ("VCC", "VCC", "vcc", ""),
          ("2CP", "2CP", "in", "Clock 2. Falling edge."),
          ("2R", "2R (active LOW)", "in", "Clear 2, active LOW."),
          ("2J", "2J", "in", "Flip-flop 2, J input."),
          ("2QN", "2Q (inverted)", "out", "Flip-flop 2, inverted output."),
          ("2Q", "2Q", "out", "Flip-flop 2 output."),
          ("2K", "2K", "in", "Flip-flop 2, K input."),
          ("GND", "GND", "gnd", "Ground."),
          ("1Q", "1Q", "out", "Flip-flop 1 output."),
          ("1QN", "1Q (inverted)", "out", "Flip-flop 1, inverted output."),
          ("1J", "1J", "in", "Flip-flop 1, J input.")],
    specs=[["Function", "Dual J-K flip-flop, clear, negative-edge clock"], ["Outputs", "Q and inverted Q, each flip-flop"]],
    gotchas=["It is the falling edge that counts, not the rising edge. A clock that idles LOW never clocks it.",
             "The clear (1R, 2R) is active LOW and works without the clock.",
             "The 74HC107 is functionally the same but its pins are in different places. Do not swap them without checking the pin numbers."],
    used={"1CP": "D2", "1R": "D3", "1Q": "D4"}, ties={"1K": "H", "1J": "H"},
    title="Toggle on falling edges", sketch_name="jk73_toggle", sketch="""
// 74HC73: flip-flop 1 with J and K tied HIGH toggles on each falling clock edge. Clear (1R) is LOW at reset, then HIGH.
// Wiring: 1CP (pin 1) -> D2, 1R (pin 2) -> D3, 1Q (pin 12) -> D4, 1K (pin 3) and 1J (pin 14) -> 5V, VCC -> 5V, GND -> GND.
// Expected after reset: Q = 1, 0, 1, 0 for falling edges 1 to 4.

const int CLK = 2;
const int CLR_N = 3;
const int Q = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(CLR_N, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(CLR_N, LOW);      // clear
  delay(2);
  digitalWrite(CLR_N, HIGH);
}

void loop() {
  for (int i = 1; i <= 4; i++) {
    digitalWrite(CLK, LOW);      // falling edge
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("falling edge "); Serial.print(i);
    Serial.print("  Q=");
    Serial.println(digitalRead(Q));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC107
dip_part(dict(
    cid="74hc107", name="74HC107 dual J-K flip-flop with clear", family="HC", label="CD74HC107", sub=SUB_TI,
    pdf="cd74hc107.pdf", used_for="pin table (top view), 'negative-edge trigger' title, 2 V to 6 V supply, 'functionally identical to HC73 but differs in terminal assignment'",
    summary="Two J-K flip-flops with clear and a falling-edge clock. The same job as the 74HC73, with the pins in different places.",
    spec=[("1J", "1J", "in", "Flip-flop 1, J input."), ("1QN", "1Q (inverted)", "out", "Flip-flop 1, inverted output."),
          ("1Q", "1Q", "out", "Flip-flop 1 output."), ("1K", "1K", "in", "Flip-flop 1, K input."),
          ("2Q", "2Q", "out", "Flip-flop 2 output."), ("2QN", "2Q (inverted)", "out", "Flip-flop 2, inverted output."),
          ("GND", "GND", "gnd", "Ground."), ("2J", "2J", "in", "Flip-flop 2, J input."),
          ("2CP", "2CP", "in", "Clock 2. Falling edge."), ("2R", "2R (active LOW)", "in", "Clear 2, active LOW."),
          ("2K", "2K", "in", "Flip-flop 2, K input."), ("1CP", "1CP", "in", "Clock 1. Falling edge."),
          ("1R", "1R (active LOW)", "in", "Clear 1, active LOW."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Dual J-K flip-flop, clear, negative-edge clock"], ["Outputs", "Q and inverted Q, each flip-flop"]],
    gotchas=["Same function as the 74HC73, different pin numbers. Pin 12 is 1CP here and pin 1 is 1CP on the 74HC73.",
             "The clock is the falling edge. The clear (1R, 2R) is active LOW and does not need the clock.",
             "The HCT version (CD74HCT107) has TTL-level inputs and a 4.5 V to 5.5 V supply."],
    used={"1CP": "D2", "1R": "D3", "1Q": "D4"}, ties={"1J": "H", "1K": "H"},
    title="Toggle on falling edges", sketch_name="jk107_toggle", sketch="""
// 74HC107: flip-flop 1 with J and K tied HIGH toggles on each falling clock edge.
// Wiring: 1CP (pin 12) -> D2, 1R (pin 13) -> D3, 1Q (pin 3) -> D4, 1J (pin 1) and 1K (pin 4) -> 5V, VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// Expected after reset: Q = 1, 0, 1, 0 for falling edges 1 to 4.

const int CLK = 2;
const int CLR_N = 3;
const int Q = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(CLR_N, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(CLR_N, LOW);      // clear
  delay(2);
  digitalWrite(CLR_N, HIGH);
}

void loop() {
  for (int i = 1; i <= 4; i++) {
    digitalWrite(CLK, LOW);      // falling edge
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("falling edge "); Serial.print(i);
    Serial.print("  Q=");
    Serial.println(digitalRead(Q));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC112
dip_part(dict(
    cid="74hc112", name="74HC112 dual J-K flip-flop, preset and clear", family="HC", label="SN74HC112", sub=SUB_TI,
    pdf="sn74hc112.pdf", used_for="pin drawing (top view), function table (falling-edge clock), 2 V to 6 V supply",
    summary="Two J-K flip-flops with asynchronous preset and clear, clocked on the falling edge. Each has its own Q and inverted Q outputs.",
    spec=[("1CLK", "1CLK", "in", "Clock 1. Changes on the falling edge (HIGH to LOW)."),
          ("1K", "1K", "in", "Flip-flop 1, K input."), ("1J", "1J", "in", "Flip-flop 1, J input."),
          ("1PRE", "1PRE (active LOW)", "in", "Preset 1. LOW sets Q to 1 at once."),
          ("1Q", "1Q", "out", "Flip-flop 1 output."), ("1QN", "1Q (inverted)", "out", "Flip-flop 1, inverted output."),
          ("2QN", "2Q (inverted)", "out", "Flip-flop 2, inverted output."), ("GND", "GND", "gnd", "Ground."),
          ("2Q", "2Q", "out", "Flip-flop 2 output."), ("2PRE", "2PRE (active LOW)", "in", "Preset 2, active LOW."),
          ("2J", "2J", "in", "Flip-flop 2, J input."), ("2K", "2K", "in", "Flip-flop 2, K input."),
          ("2CLK", "2CLK", "in", "Clock 2. Falling edge."), ("2CLR", "2CLR (active LOW)", "in", "Clear 2, active LOW."),
          ("1CLR", "1CLR (active LOW)", "in", "Clear 1, active LOW."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Dual J-K flip-flop, preset and clear, negative-edge clock"], ["Outputs", "Q and inverted Q"]],
    gotchas=["Preset and clear are asynchronous and active LOW. Holding both LOW at once gives both outputs HIGH; the datasheet calls this state unstable, so do not hold both LOW.",
             "The clock acts on the falling edge. J = K = HIGH toggles Q on each falling edge.",
             "Keep unused PRE and CLR inputs HIGH. A floating preset or clear can reset or set the flip-flop at random."],
    used={"1CLK": "D2", "1CLR": "D3", "1Q": "D4"}, ties={"1PRE": "H", "1J": "H", "1K": "H"},
    title="Toggle on falling edges", sketch_name="jk112_toggle", sketch="""
// 74HC112: flip-flop 1 with J and K tied HIGH toggles on each falling clock edge. Preset is held HIGH (inactive).
// Wiring: 1CLK (pin 1) -> D2, 1CLR (pin 15) -> D3, 1Q (pin 5) -> D4, 1PRE (pin 4) and 1J (pin 3) and 1K (pin 2) -> 5V,
// VCC (pin 16) -> 5V, GND (pin 8) -> GND.
// Expected after reset: Q = 1, 0, 1, 0 for falling edges 1 to 4.

const int CLK = 2;
const int CLR_N = 3;
const int Q = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(CLR_N, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(CLR_N, LOW);      // clear
  delay(2);
  digitalWrite(CLR_N, HIGH);
}

void loop() {
  for (int i = 1; i <= 4; i++) {
    digitalWrite(CLK, LOW);      // falling edge
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("falling edge "); Serial.print(i);
    Serial.print("  Q=");
    Serial.println(digitalRead(Q));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC166
dip_part(dict(
    cid="74hc166", name="74HC166 8-bit parallel-load shift register", family="HC", label="SN74HC166", sub=SUB_TI,
    pdf="sn74hc166.pdf", used_for="pin table, Table 7-1 (SH/LD, CLK INH active-HIGH inhibit), footnote (parallel load is synchronous with the clock), 2 V to 6 V supply",
    summary="An 8-bit shift register that can load 8 parallel inputs (A to H) or shift serial data in on SER. Only the last stage (QH) is an output.",
    spec=[("SER", "SER", "in", "Serial data input. Shifted into the first register on each clock edge when shifting is enabled."),
          ("A", "A", "in", "Parallel input A."), ("B", "B", "in", "Parallel input B."),
          ("C", "C", "in", "Parallel input C."), ("D", "D", "in", "Parallel input D."),
          ("CLKINH", "CLK INH", "in", "Clock inhibit. HIGH stops the clock; LOW lets the clock shift."),
          ("CLK", "CLK", "in", "Clock. Shifts on the rising edge when CLK INH is LOW."),
          ("GND", "GND", "gnd", "Ground."), ("CLR", "CLR (active LOW)", "in", "Clear. LOW clears all eight stages."),
          ("E", "E", "in", "Parallel input E."), ("F", "F", "in", "Parallel input F."), ("G", "G", "in", "Parallel input G."),
          ("QH", "QH", "out", "Serial output: the last stage."), ("H", "H", "in", "Parallel input H."),
          ("SHLD", "SH/LD (active LOW load)", "in", "HIGH: shift. LOW: load A to H on the next clock edge."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "8-bit parallel-in, serial-out shift register"], ["Outputs", "QH only"]],
    gotchas=["SH/LD HIGH shifts; SH/LD LOW loads A to H. Per the datasheet the parallel load happens with the clock (synchronous), so clock it while SH/LD is LOW.",
             "There is only one output (QH). To read all eight bits, shift them out one at a time.",
             "CLK INH HIGH stops the clock. Tie it LOW if you want the register to shift on every clock edge.",
             "CLR is active LOW. It clears the register, so keep it HIGH (inactive) while you run."],
    used={"SER": "D2", "CLK": "D3", "SHLD": "D4", "QH": "D5"},
    ties={"A": "L", "B": "L", "C": "L", "D": "L", "E": "L", "F": "L", "G": "L", "H": "L", "CLKINH": "L", "CLR": "H"},
    title="Shift a byte out of QH", sketch_name="shift166", sketch="""
// 74HC166: shift a byte in through SER and read QH after each clock. Parallel inputs A to H are tied LOW.
// Wiring: SER (pin 1) -> D2, CLK (pin 7) -> D3, SH/LD (pin 15) -> D4, QH (pin 13) -> D5,
// A to H (pins 2, 3, 4, 5, 10, 11, 12, 14) tied LOW, CLK INH (pin 6) tied LOW, CLR (pin 9) tied HIGH, VCC -> 5V, GND -> GND.
// SH/LD = HIGH (shift). After 8 clocks the bits sent on SER appear on QH, first bit sent first.

void clockPulse() {
  digitalWrite(3, LOW);
  delayMicroseconds(50);
  digitalWrite(3, HIGH);
  delayMicroseconds(50);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  digitalWrite(3, HIGH);
  digitalWrite(4, HIGH);        // shift mode
}

void loop() {
  const int bits[8] = {1, 0, 1, 1, 0, 0, 1, 0};
  for (int i = 0; i < 8; i++) {
    digitalWrite(2, bits[i]);
    clockPulse();
  }
  Serial.print("after 8 clocks QH = ");
  Serial.println(digitalRead(5));
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC194
dip_part(dict(
    cid="74hc194", name="74HC194 4-bit bidirectional universal shift register", family="HC", label="CD74HC194", sub=SUB_TI,
    pdf="cd74hc194.pdf", used_for="pin numbers (functional diagram), description (serial inputs DSL and DSR, S1/S0 modes), 2 V to 6 V supply",
    summary="A 4-bit register that can load in parallel, shift toward Q3, shift toward Q0, hold, or be cleared. S0 and S1 pick the mode.",
    spec=[("MR", "MR (active LOW)", "in", "Master reset. LOW clears all four outputs at once."),
          ("DSR", "DSR", "in", "Serial input for shift right: data enters Q0 and moves toward Q3."),
          ("D0", "D0", "in", "Parallel input 0."), ("D1", "D1", "in", "Parallel input 1."),
          ("D2", "D2", "in", "Parallel input 2."), ("D3", "D3", "in", "Parallel input 3."),
          ("DSL", "DSL", "in", "Serial input for shift left: data enters Q3 and moves toward Q0."), ("GND", "GND", "gnd", "Ground."),
          ("S0", "S0", "in", "Mode select 0."), ("S1", "S1", "in", "Mode select 1."),
          ("CP", "CP", "in", "Clock. The register changes on the rising edge."),
          ("Q3", "Q3", "out", "Output 3, the most significant bit."), ("Q2", "Q2", "out", "Output 2."),
          ("Q1", "Q1", "out", "Output 1."), ("Q0", "Q0", "out", "Output 0, the least significant bit."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "4-bit universal shift register, synchronous, master reset"], ["Modes", "hold, shift right, shift left, parallel load"]],
    gotchas=["Mode by S1 and S0 (truth table): S0 HIGH with S1 LOW shifts right (bits move toward Q3, serial in on DSR). S1 HIGH with S0 LOW shifts left (bits move toward Q0, serial in on DSL). Both HIGH loads D0 to D3.",
             "MR is asynchronous and active LOW. Keep it HIGH unless you want to clear the register.",
             "Serial data is read on the rising clock edge. Set DSR or DSL before the edge, not during it."],
    used={"CP": "D2", "DSR": "D5", "Q3": "D4", "MR": "D6"},
    ties={"S0": "H", "S1": "L", "DSL": "L", "D0": "L", "D1": "L", "D2": "L", "D3": "L"},
    title="Shift right, one bit", sketch_name="shift194", sketch="""
// 74HC194: shift right (S0 HIGH, S1 LOW). A 1 on DSR enters Q0 and reaches Q3 after four rising clock edges.
// Wiring: CP (pin 11) -> D2, DSR (pin 2) -> D5, Q3 (pin 12) -> D4, MR (pin 1) -> D6, S0 (pin 9) -> 5V,
// S1 (pin 10) -> GND, DSL (pin 7) and D0 to D3 (pins 3 to 6) -> GND, VCC -> 5V, GND -> GND.
// Expected: Q3 = 0, 0, 0, 1 after clocks 1 to 4 (the 1 starts in DSR, then moves one place per clock).

void pulse() {
  digitalWrite(2, HIGH);
  delayMicroseconds(50);
  digitalWrite(2, LOW);
  delayMicroseconds(50);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, OUTPUT);
  pinMode(6, OUTPUT);
  digitalWrite(2, LOW);
  digitalWrite(6, LOW);          // master reset: clear the register
  delay(1);
  digitalWrite(6, HIGH);
}

void loop() {
  digitalWrite(5, HIGH);         // serial 1 first
  for (int i = 1; i <= 4; i++) {
    if (i == 2) digitalWrite(5, LOW);   // then zeros
    pulse();
    Serial.print("clock "); Serial.print(i);
    Serial.print("  Q3="); Serial.println(digitalRead(4));
  }
  digitalWrite(6, LOW);          // clear before the next run
  delay(1);
  digitalWrite(6, HIGH);
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC221
dip_part(dict(
    cid="74hc221", name="74HC221 dual monostable multivibrator with reset", family="HC", label="CD74HC221", sub=SUB_TI,
    pdf="cd74hc221.pdf", used_for="pin table (top view), truth table, tW = 0.7 RX CX at VCC = 4.5 V, minimum RX typically 500 Ohm, 2 V to 6 V supply",
    summary="Two one-shot timers. A rising edge on B (with A-bar LOW), or a falling edge on A-bar (with B HIGH), starts an output pulse whose length is set by an external resistor RX and capacitor CX.",
    spec=[("1A", "1A (active LOW)", "in", "Trigger 1, active LOW input. A falling edge triggers the pulse when B is HIGH."),
          ("1B", "1B", "in", "Trigger 1, B input. A rising edge triggers the pulse when A is LOW."),
          ("1R", "1R (active LOW)", "in", "Reset 1. LOW ends the pulse at once."),
          ("1QN", "1Q (inverted)", "out", "Output 1, inverted: HIGH between pulses."),
          ("2Q", "2Q", "out", "Output 2: HIGH during its pulse."),
          ("2CX", "2CX", "an", "External capacitor CX, timing. Connect a capacitor from here to GND."),
          ("2RCX", "2RX/CX", "an", "External resistor RX. Connect RX from here to VCC."),
          ("GND", "GND", "gnd", "Ground."), ("2A", "2A (active LOW)", "in", "Trigger 2, active LOW input."),
          ("2B", "2B", "in", "Trigger 2, B input."), ("2R", "2R (active LOW)", "in", "Reset 2, active LOW."),
          ("2QN", "2Q (inverted)", "out", "Output 2, inverted."), ("1Q", "1Q", "out", "Output 1: HIGH during its pulse."),
          ("1CX", "1CX", "an", "External capacitor CX for monostable 1, to GND."),
          ("1RCX", "1RX/CX", "an", "External resistor RX for monostable 1, to VCC."), ("VCC", "VCC", "vcc", "")],
    specs=[["Pulse width", "tW = 0.7 x RX x CX at VCC = 4.5 V (datasheet)"], ["Function", "dual monostable; a pulse ends on timeout or on reset"]],
    gotchas=["Pulse width is set outside the chip: tW = 0.7 x RX x CX (at a 4.5 V supply). A 100 kOhm and 1 uF pair gives about 70 ms.",
             "The datasheet gives a typical minimum RX of 500 Ohm. Use a resistor from that value up.",
             "An unused monostable must have its inputs tied (B to GND or HIGH, A and R to the level that does not trigger it). Leaving them floating lets noise start pulses."],
    used={"1B": "D2", "1Q": "D4"}, ties={"1A": "L", "1R": "H", "2A": "H", "2B": "L", "2R": "H"},
    title="Pulse on a rising edge", sketch_name="mono221", sketch="""
// 74HC221: monostable 1 with an external RX of 100 kOhm (pin 15 to 5V) and CX of 1 uF (pin 14 to GND).
// Pulse width = 0.7 x 100k x 1uF = about 70 ms.
// Wiring: 1B (pin 2) -> D2 (trigger on a rising edge), 1Q (pin 13) -> D4, 1A (pin 1) -> GND (A-bar held LOW so the
// B input triggers, per the truth table), 1R (pin 3) -> 5V (not reset), 2A (pin 9) -> 5V, 2B (pin 10) -> GND,
// 2R (pin 11) -> 5V, VCC -> 5V, GND -> GND. RX (pin 15 to 5V) and CX (pin 14 to GND) are external parts (see above).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
}

void loop() {
  digitalWrite(2, LOW);
  delay(10);
  unsigned long t0 = millis();
  digitalWrite(2, HIGH);           // rising edge on B starts the pulse
  while (digitalRead(4) == LOW && millis() - t0 < 500) { }
  while (digitalRead(4) == HIGH && millis() - t0 < 500) { }
  Serial.print("pulse length about ");
  Serial.print(millis() - t0);
  Serial.println(" ms (expect about 70)");
  delay(1000);
}
"""))

# ---------------------------------------------------------------- 74HC75
dip_part(dict(
    cid="74hc75", name="74HC75 dual 2-bit transparent latch", family="HC", label="CD74HC75", sub=SUB_TI,
    pdf="cd74hc75.pdf", used_for="pin drawing (top view), truth table (enable HIGH = transparent), 2 V to 6 V supply",
    summary="Two independent 2-bit transparent latches. While the enable pin is at the transparent level, Q follows D; otherwise Q holds its last value.",
    spec=[("1Q0N", "1Q0 (inverted)", "out", "Latch 1, bit 0, inverted output."),
          ("1D0", "1D0", "in", "Latch 1, bit 0 data input."), ("1D1", "1D1", "in", "Latch 1, bit 1 data input."),
          ("2E", "2E", "in", "Enable for latch 2 (pin name carries a bar). HIGH: transparent. LOW: holds."),
          ("VCC", "VCC", "vcc", ""), ("2D0", "2D0", "in", "Latch 2, bit 0 data input."),
          ("2D1", "2D1", "in", "Latch 2, bit 1 data input."), ("2Q1N", "2Q1 (inverted)", "out", "Latch 2, bit 1, inverted."),
          ("2Q1", "2Q1", "out", "Latch 2, bit 1 output."), ("2Q0", "2Q0", "out", "Latch 2, bit 0 output."),
          ("2Q0N", "2Q0 (inverted)", "out", "Latch 2, bit 0, inverted."), ("GND", "GND", "gnd", "Ground."),
          ("1E", "1E", "in", "Enable for latch 1 (pin name carries a bar). HIGH: transparent. LOW: holds."),
          ("1Q1N", "1Q1 (inverted)", "out", "Latch 1, bit 1, inverted."), ("1Q1", "1Q1", "out", "Latch 1, bit 1 output."),
          ("1Q0", "1Q0", "out", "Latch 1, bit 0 output.")],
    specs=[["Function", "dual 2-bit transparent latch"], ["Outputs", "Q and inverted Q for each bit"]],
    gotchas=["The enable pins carry a bar in the name, but from the function table the latch is transparent when the pin is HIGH and holds when it is LOW. Read the table, not the name.",
             "Pin 5 is VCC and pin 12 is GND on this part. The pin layout differs from most 16-pin logic chips.",
             "Each latch holds its value only while its own enable is LOW. The other latch is not affected."],
    used={"1D0": "D2", "1E": "D3", "1Q0": "D4"}, ties={"1D1": "L", "2E": "H", "2D0": "L", "2D1": "L"},
    title="Latch one bit", sketch_name="latch75", sketch="""
// 74HC75: latch 1, bit 0. Enable HIGH: Q follows D. Enable LOW: Q holds.
// Wiring: 1D0 (pin 2) -> D2, 1E (pin 13) -> D3, 1Q0 (pin 16) -> D4, 1D1 (pin 3) -> GND, 2E (pin 4) -> 5V,
// 2D0 (pin 6) and 2D1 (pin 7) -> GND, VCC (pin 5) -> 5V, GND (pin 12) -> GND.
// Expected: D=1 with E=1 gives Q=1; E=0 then D=0 keeps Q=1; E=1 then gives Q=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, HIGH);
  digitalWrite(3, HIGH);        // transparent: Q = 1
  delay(5);
  Serial.print("E=1 D=1 Q="); Serial.println(digitalRead(4));
  digitalWrite(3, LOW);         // hold
  digitalWrite(2, LOW);         // D changes to 0, Q must not change
  delay(5);
  Serial.print("E=0 D=0 Q="); Serial.println(digitalRead(4));
  digitalWrite(3, HIGH);        // transparent again: Q = 0
  delay(5);
  Serial.print("E=1 D=0 Q="); Serial.println(digitalRead(4));
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HC238
dip_part(dict(
    cid="74hc238", name="74HC238 3-to-8 line decoder", family="HC", label="CD74HC238", sub=SUB_TI,
    pdf="cd74hc238.pdf", used_for="pin table, function (selected output HIGH, all LOW when disabled), enables G0/G1 active LOW, G2 active HIGH",
    summary="A 3-to-8 decoder. The three address bits pick one of eight outputs, which goes HIGH. The enables must be set for it to decode.",
    spec=[("A0", "A0", "in", "Address bit 0 (least significant)."), ("A1", "A1", "in", "Address bit 1."),
          ("A2", "A2", "in", "Address bit 2 (most significant)."),
          ("G0", "G0 (active LOW)", "in", "Enable strobe 0, active LOW."), ("G1", "G1 (active LOW)", "in", "Enable strobe 1, active LOW."),
          ("G2", "G2", "in", "Enable strobe 2, active HIGH."),
          ("Y7", "Y7", "out", "Output 7: HIGH when address = 7."), ("GND", "GND", "gnd", "Ground."),
          ("Y6", "Y6", "out", "Output 6."), ("Y5", "Y5", "out", "Output 5."), ("Y4", "Y4", "out", "Output 4."),
          ("Y3", "Y3", "out", "Output 3."), ("Y2", "Y2", "out", "Output 2."), ("Y1", "Y1", "out", "Output 1."),
          ("Y0", "Y0", "out", "Output 0: HIGH when address = 0."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "3-to-8 decoder, selected output HIGH"], ["Enables", "G0 and G1 LOW, G2 HIGH to decode"]],
    gotchas=["The selected output goes HIGH, not LOW. The 74HC138 is the one with active-LOW outputs.",
             "When the enables are not all active, every output is held LOW. A decoder that shows all zeros is usually not enabled.",
             "G0 and G1 are active LOW and G2 is active HIGH. Tie them to the level that enables the chip."],
    used={"A0": "D2", "A1": "D3", "A2": "D4", "Y0": "D5", "Y1": "D6", "Y2": "D7", "Y3": "D8", "Y4": "D9", "Y5": "D10", "Y6": "D11", "Y7": "D12"},
    ties={"G0": "L", "G1": "L", "G2": "H"},
    title="Walk the eight addresses", sketch_name="decode238", sketch="""
// 74HC238: walk addresses 0 to 7. The output for the address goes HIGH, all others stay LOW.
// Wiring: A0 (pin 1) -> D2, A1 (pin 2) -> D3, A2 (pin 3) -> D4, Y0 (pin 15) -> D5 ... Y7 (pin 7) -> D12,
// G0 (pin 4) and G1 (pin 5) -> GND, G2 (pin 6) -> 5V, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  for (int y = 5; y <= 12; y++) pinMode(y, INPUT);
}

void loop() {
  for (int addr = 0; addr < 8; addr++) {
    digitalWrite(2, addr & 1);
    digitalWrite(3, (addr >> 1) & 1);
    digitalWrite(4, (addr >> 2) & 1);
    delay(2);
    Serial.print("address "); Serial.print(addr); Serial.print(" -> HIGH output: ");
    for (int i = 0; i < 8; i++) {
      if (digitalRead(5 + i) == HIGH) { Serial.print("Y"); Serial.print(i); }
    }
    Serial.println();
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC241
dip_part(dict(
    cid="74hc241", name="74HC241 octal buffer, 3-state outputs", family="HC", label="SN74HC241", sub=SUB_TI,
    pdf="sn74hc241.pdf", used_for="pin drawing (top view), description (1OE active LOW, 2OE active HIGH, non-inverting), 2 V to 6 V supply",
    summary="Eight non-inverting buffers in two groups of four, each with its own enable. Used to drive a bus or to put outputs in a high-impedance state.",
    spec=[("1OE", "1OE (active LOW)", "in", "Output enable for buffers 1 to 4. LOW enables; HIGH puts Y outputs in high-impedance."),
          ("1A1", "1A1", "in", "Buffer 1 input."), ("2Y4", "2Y4", "out", "Buffer 8 output (group 2, bit 4)."),
          ("1A2", "1A2", "in", "Buffer 2 input."), ("2Y3", "2Y3", "out", "Buffer 7 output (group 2, bit 3)."),
          ("1A3", "1A3", "in", "Buffer 3 input."), ("2Y2", "2Y2", "out", "Buffer 6 output (group 2, bit 2)."),
          ("1A4", "1A4", "in", "Buffer 4 input."), ("2Y1", "2Y1", "out", "Buffer 5 output (group 2, bit 1)."),
          ("GND", "GND", "gnd", "Ground."), ("2A1", "2A1", "in", "Buffer 5 input."), ("1Y4", "1Y4", "io", "Buffer 4 output (group 1, bit 4)."),
          ("2A2", "2A2", "in", "Buffer 6 input."), ("1Y3", "1Y3", "io", "Buffer 3 output."),
          ("2A3", "2A3", "in", "Buffer 7 input."), ("1Y2", "1Y2", "io", "Buffer 2 output."),
          ("2A4", "2A4", "in", "Buffer 8 input."), ("1Y1", "1Y1", "io", "Buffer 1 output."),
          ("2OE", "2OE (active HIGH)", "in", "Output enable for buffers 5 to 8. HIGH enables; LOW puts Y outputs in high-impedance."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal non-inverting buffer, 3-state outputs"], ["Enables", "1OE active LOW, 2OE active HIGH"]],
    gotchas=["The two enables have opposite polarity: 1OE is active LOW and 2OE is active HIGH. Check which one you are driving.",
             "The 2Y outputs are numbered in reverse on the pins: 2Y4 is pin 3 and 2Y1 is pin 9.",
             "Disabled outputs are high-impedance, not LOW or HIGH. Do not drive a bus from two enabled buffers at once."],
    used={"1OE": "GND", "1A1": "D2", "1Y1": "D3"}, ties={"1A2": "L", "1A3": "L", "1A4": "L", "2A1": "L", "2A2": "L", "2A3": "L", "2A4": "L", "2OE": "L"},
    title="Buffer one line", sketch_name="buf241", sketch="""
// 74HC241: buffer 1 (1A1 to 1Y1). The output follows the input, not inverted.
// Wiring: 1A1 (pin 2) -> D2, 1Y1 (pin 18) -> D3, 1OE (pin 1) -> GND (enabled), 2OE (pin 19) -> GND (disabled),
// 1A2 to 1A4 and 2A1 to 2A4 tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D2 HIGH gives D3 HIGH; D2 LOW gives D3 LOW.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v);
    delay(5);
    Serial.print("1A1="); Serial.print(v);
    Serial.print(" -> 1Y1="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC251
dip_part(dict(
    cid="74hc251", name="74HC251 8-to-1 data selector, 3-state", family="HC", label="SN74HC251", sub=SUB_TI,
    pdf="sn74hc251.pdf", used_for="pin drawing, Table 7-1 (C is the most significant select bit, OE active LOW), 2 V to 6 V supply",
    summary="Picks one of eight data inputs (D0 to D7) with three select lines (A, B, C) and sends it to Y. W is the inverted copy. A strobe (OE) tri-states both outputs.",
    spec=[("D3", "D3", "in", "Data input 3."), ("D2", "D2", "in", "Data input 2."), ("D1", "D1", "in", "Data input 1."),
          ("D0", "D0", "in", "Data input 0."), ("Y", "Y", "out", "Output: the selected data input, true polarity."),
          ("W", "W", "out", "Output: the inverse of Y."), ("OE", "OE (active LOW)", "in", "Strobe, active LOW. HIGH puts Y and W in high-impedance."),
          ("GND", "GND", "gnd", "Ground."), ("C", "C", "in", "Select C, the most significant bit (selects D4 to D7 when HIGH)."),
          ("B", "B", "in", "Select B."), ("A", "A", "in", "Select A, the least significant bit."),
          ("D7", "D7", "in", "Data input 7."), ("D6", "D6", "in", "Data input 6."), ("D5", "D5", "in", "Data input 5."),
          ("D4", "D4", "in", "Data input 4."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "8-to-1 multiplexer, complementary outputs, 3-state"], ["Select", "A, B, C as a 3-bit binary number"]],
    gotchas=["C is the most significant select bit: C HIGH picks D4 to D7. A is the least significant.",
             "W is always the inverse of Y. Use whichever one your next stage needs; do not wire both to the same net.",
             "OE is active LOW. With OE HIGH both outputs are high-impedance and read as nothing."],
    used={"A": "D2", "B": "D3", "C": "D4", "Y": "D5", "D0": "D6", "D1": "D7", "D2": "D8", "D3": "D9", "D4": "D10", "D5": "D11", "D6": "D12", "D7": "D13"},
    ties={"OE": "L"},
    title="Read eight bits through one output", sketch_name="mux251", sketch="""
// 74HC251: pick each of the eight data bits with the 3-bit address A (LSB), B, C (MSB). Y should match the bit.
// Wiring: A (pin 11) -> D2, B (pin 10) -> D3, C (pin 9) -> D4, Y (pin 5) -> D5,
// D0 (pin 4) -> D6, D1 (pin 3) -> D7, D2 (pin 2) -> D8, D3 (pin 1) -> D9,
// D4 (pin 15) -> D10, D5 (pin 14) -> D11, D6 (pin 13) -> D12, D7 (pin 12) -> D13, OE (pin 7) -> GND, VCC -> 5V, GND -> GND.
// Data pattern below: bit 0 = 0, bit 1 = 1, bit 2 = 0, bit 3 = 1, bit 4 = 1, bit 5 = 0, bit 6 = 0, bit 7 = 1.

const int dataPin[8] = {6, 7, 8, 9, 10, 11, 12, 13};
const int dataBit[8] = {0, 1, 0, 1, 1, 0, 0, 1};

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  for (int i = 0; i < 8; i++) {
    pinMode(dataPin[i], OUTPUT);
    digitalWrite(dataPin[i], dataBit[i]);
  }
}

void loop() {
  for (int addr = 0; addr < 8; addr++) {
    digitalWrite(2, addr & 1);
    digitalWrite(3, (addr >> 1) & 1);
    digitalWrite(4, (addr >> 2) & 1);
    delay(3);
    Serial.print("address "); Serial.print(addr);
    Serial.print(" expect "); Serial.print(dataBit[addr]);
    Serial.print(" got "); Serial.println(digitalRead(5));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC253
dip_part(dict(
    cid="74hc253", name="74HC253 dual 4-to-1 data selector, 3-state", family="HC", label="SN74HC253", sub=SUB_TI,
    pdf="sn74hc253.pdf", used_for="pin drawing (top view), description (two 1-of-4 selectors, strobe OE 3-state), 2 V to 6 V supply",
    summary="Two independent 4-to-1 selectors that share the A and B select lines. Each has its own active-LOW output enable, and the outputs go to high-impedance when disabled.",
    spec=[("1OE", "1OE (active LOW)", "in", "Output enable for selector 1. LOW enables it."),
          ("B", "B", "in", "Select B, shared by both selectors (the most significant bit)."),
          ("1C3", "1C3", "in", "Selector 1, data input 3."), ("1C2", "1C2", "in", "Selector 1, data input 2."),
          ("1C1", "1C1", "in", "Selector 1, data input 1."), ("1C0", "1C0", "in", "Selector 1, data input 0."),
          ("1Y", "1Y", "io", "Selector 1 output (3-state)."), ("GND", "GND", "gnd", "Ground."),
          ("2Y", "2Y", "io", "Selector 2 output (3-state)."), ("2C0", "2C0", "in", "Selector 2, data input 0."),
          ("2C1", "2C1", "in", "Selector 2, data input 1."), ("2C2", "2C2", "in", "Selector 2, data input 2."),
          ("2C3", "2C3", "in", "Selector 2, data input 3."), ("A", "A", "in", "Select A, shared (the least significant bit)."),
          ("2OE", "2OE (active LOW)", "in", "Output enable for selector 2. LOW enables it."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "dual 4-to-1 multiplexer, 3-state outputs"], ["Select", "A (LSB) and B (MSB), shared"]],
    gotchas=["Both selectors share A and B: you cannot pick a different data input for each one.",
             "Each output is high-impedance while its enable is HIGH. Only one enabled output may drive a shared line at a time.",
             "The two enables are both active LOW and the outputs are 1Y and 2Y. Pin 2 is B and pin 14 is A, so the select pins are not next to each other."],
    used={"A": "D2", "B": "D3", "1C0": "D4", "1C1": "D5", "1C2": "D6", "1C3": "D7", "1Y": "D8"},
    ties={"1OE": "L", "2OE": "H", "2C0": "L", "2C1": "L", "2C2": "L", "2C3": "L"},
    title="Read selector 1", sketch_name="mux253", sketch="""
// 74HC253: selector 1 (1C0 to 1C3, output 1Y). A is the LSB and B the MSB of the address.
// Wiring: A (pin 14) -> D2, B (pin 2) -> D3, 1C0 (pin 6) -> D4, 1C1 (pin 5) -> D5, 1C2 (pin 4) -> D6, 1C3 (pin 3) -> D7,
// 1Y (pin 7) -> D8, 1OE (pin 1) -> GND (enabled), 2OE (pin 15) -> 5V (disabled), 2C0 to 2C3 tied LOW, VCC -> 5V, GND -> GND.
// Data pattern: 1C0 = 1, 1C1 = 0, 1C2 = 1, 1C3 = 0.

const int dataBit[4] = {1, 0, 1, 0};

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  for (int i = 0; i < 4; i++) {
    pinMode(4 + i, OUTPUT);
    digitalWrite(4 + i, dataBit[i]);
  }
  pinMode(8, INPUT);
}

void loop() {
  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(2, addr & 1);
    digitalWrite(3, (addr >> 1) & 1);
    delay(3);
    Serial.print("address "); Serial.print(addr);
    Serial.print(" expect "); Serial.print(dataBit[addr]);
    Serial.print(" got "); Serial.println(digitalRead(8));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC257
dip_part(dict(
    cid="74hc257", name="74HC257 quad 2-to-1 multiplexer, 3-state", family="HC", label="SN74HC257", sub=SUB_TI,
    pdf="sn74hc257.pdf", used_for="pin drawing (top view), function table (A/B select, G active LOW strobe), 2 V to 6 V supply",
    summary="Four 2-to-1 multiplexers sharing one select (A/B) and one active-LOW strobe (G). Non-inverted outputs; the 74HC258 is the inverted version.",
    spec=[("AB", "A/B (select)", "in", "Select for all four channels. LOW picks the A inputs; HIGH picks the B inputs."),
          ("1A", "1A", "in", "Channel 1, A input."), ("1B", "1B", "in", "Channel 1, B input."), ("1Y", "1Y", "out", "Channel 1 output."),
          ("2A", "2A", "in", "Channel 2, A input."), ("2B", "2B", "in", "Channel 2, B input."), ("2Y", "2Y", "out", "Channel 2 output."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "out", "Channel 3 output."), ("3B", "3B", "in", "Channel 3, B input."),
          ("3A", "3A", "in", "Channel 3, A input."), ("4Y", "4Y", "out", "Channel 4 output."), ("4B", "4B", "in", "Channel 4, B input."),
          ("4A", "4A", "in", "Channel 4, A input."), ("G", "G (active LOW)", "in", "Strobe, active LOW. HIGH forces all outputs to high-impedance."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad 2-to-1 multiplexer, non-inverting, 3-state"], ["Select", "A/B shared"]],
    gotchas=["Select LOW gives the A inputs, select HIGH gives the B inputs (function table, not the pin name).",
             "The strobe G is active LOW. Holding G HIGH makes all four outputs high-impedance.",
             "The outputs are non-inverting. The 74HC258 has the same pins with inverted outputs."],
    used={"AB": "D2", "1A": "D3", "1B": "D4", "1Y": "D5"}, ties={"G": "L", "2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    title="Pick A or B", sketch_name="mux257", sketch="""
// 74HC257: channel 1. Select LOW passes 1A, select HIGH passes 1B. Non-inverted.
// Wiring: A/B (pin 1) -> D2, 1A (pin 2) -> D3, 1B (pin 3) -> D4, 1Y (pin 4) -> D5, G (pin 15) -> GND (enabled),
// 2A to 4B tied LOW, VCC -> 5V, GND -> GND.
// Expected: select 0 gives 1Y = 1A; select 1 gives 1Y = 1B.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  digitalWrite(3, HIGH);    // 1A = 1
  digitalWrite(4, LOW);     // 1B = 0
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(2, sel);
    delay(5);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> 1Y = "); Serial.println(digitalRead(5));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC258
dip_part(dict(
    cid="74hc258", name="74HC258 quad 2-to-1 multiplexer, inverting, 3-state", family="HC", label="SN74HC258", sub=SUB_TI,
    pdf="sn74hc258.pdf", used_for="pin drawing (top view, shared with 74HC257), description ('258 has inverted outputs'), 2 V to 6 V supply",
    summary="The inverting version of the 74HC257: four 2-to-1 multiplexers with a shared select (A/B) and active-LOW strobe (G). The output is the inverse of the chosen input.",
    spec=[("AB", "A/B (select)", "in", "Select for all four channels. LOW picks the A inputs; HIGH picks the B inputs."),
          ("1A", "1A", "in", "Channel 1, A input."), ("1B", "1B", "in", "Channel 1, B input."), ("1Y", "1Y", "out", "Channel 1 output, inverted."),
          ("2A", "2A", "in", "Channel 2, A input."), ("2B", "2B", "in", "Channel 2, B input."), ("2Y", "2Y", "out", "Channel 2 output, inverted."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "out", "Channel 3 output, inverted."), ("3B", "3B", "in", "Channel 3, B input."),
          ("3A", "3A", "in", "Channel 3, A input."), ("4Y", "4Y", "out", "Channel 4 output, inverted."), ("4B", "4B", "in", "Channel 4, B input."),
          ("4A", "4A", "in", "Channel 4, A input."), ("G", "G (active LOW)", "in", "Strobe, active LOW. HIGH forces all outputs to high-impedance."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad 2-to-1 multiplexer, inverting, 3-state"], ["Select", "A/B shared"]],
    gotchas=["The output is inverted: with select LOW and 1A HIGH, 1Y is LOW. Use the 74HC257 if you want the true data.",
             "Same pins as the 74HC257. Check the part number on the package, because both look alike.",
             "G HIGH forces all four outputs to high-impedance, the same as the 74HC257."],
    used={"AB": "D2", "1A": "D3", "1B": "D4", "1Y": "D5"}, ties={"G": "L", "2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    title="Pick A or B, inverted", sketch_name="mux258", sketch="""
// 74HC258: channel 1, inverting. Select LOW passes NOT 1A, select HIGH passes NOT 1B.
// Wiring: A/B (pin 1) -> D2, 1A (pin 2) -> D3, 1B (pin 3) -> D4, 1Y (pin 4) -> D5, G (pin 15) -> GND (enabled),
// 2A to 4B tied LOW, VCC -> 5V, GND -> GND.
// Expected with 1A = 1 and 1B = 0: select 0 gives 1Y = 0; select 1 gives 1Y = 1.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  digitalWrite(3, HIGH);    // 1A = 1
  digitalWrite(4, LOW);     // 1B = 0
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(2, sel);
    delay(5);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> 1Y = "); Serial.println(digitalRead(5));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC266
dip_part(dict(
    cid="74hc266", name="74HC266 quad XNOR gate, open-drain", family="HC", label="SN74HC266", sub=SUB_TI,
    pdf="sn74hc266.pdf", used_for="pin table (Pin Functions), description ('2-input XNOR gates with open-drain outputs'), 2 V to 6 V supply",
    summary="Four 2-input XNOR gates with open-drain outputs. The output is HIGH when the two inputs are equal; it can only pull LOW, so it needs a pull-up for HIGH.",
    spec=[("1A", "1A", "in", "Gate 1 input A."), ("1B", "1B", "in", "Gate 1 input B."),
          ("1Y", "1Y", "od", "Gate 1 output, open-drain. Pulled LOW when the inputs differ."),
          ("2Y", "2Y", "od", "Gate 2 output, open-drain."), ("2A", "2A", "in", "Gate 2 input A."),
          ("2B", "2B", "in", "Gate 2 input B."), ("GND", "GND", "gnd", "Ground."),
          ("3A", "3A", "in", "Gate 3 input A."), ("3B", "3B", "in", "Gate 3 input B."), ("3Y", "3Y", "od", "Gate 3 output, open-drain."),
          ("4Y", "4Y", "od", "Gate 4 output, open-drain."), ("4A", "4A", "in", "Gate 4 input A."),
          ("4B", "4B", "in", "Gate 4 input B."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "Y = NOT(A XOR B), open-drain"], ["Outputs", "open-drain: LOW or high-impedance"]],
    gotchas=["Open-drain: the output only pulls LOW. Put a pull-up on each output that you read as a HIGH.",
             "XNOR is HIGH when the inputs are the same and LOW when they differ. A pin that reads LOW means the inputs differ.",
             "Unused gates: tie both inputs to one level so they do not float."],
    used={"1A": "D2", "1B": "D3", "1Y": "D4"}, ties={"2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    title="XNOR truth table on gate 1", sketch_name="xnor266", sketch="""
// 74HC266: gate 1 is an open-drain XNOR. The Uno's internal pull-up on D4 gives the HIGH level.
// Pin reads HIGH when the inputs are equal and LOW when they differ.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, 2A to 4B tied LOW, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT_PULLUP);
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
"""))

# ---------------------------------------------------------------- 74HC368
dip_part(dict(
    cid="74hc368", name="74HC368 hex buffer, inverting, 3-state (4-line and 2-line)", family="HC", label="SN74HC368", sub=SUB_TI,
    pdf="sn74hc368.pdf", used_for="pin drawing (top view), description (inverting, 4-line and 2-line groups, active-LOW enables), 2 V to 6 V supply",
    summary="Six inverting buffers with 3-state outputs in a 4-line group (enable 1OE) and a 2-line group (enable 2OE). Both enables are active LOW.",
    spec=[("1OE", "1OE (active LOW)", "in", "Output enable for the 4-line group. LOW enables; HIGH puts the 1Y outputs in high-impedance."),
          ("1A1", "1A1", "in", "Group 1 input 1."), ("1Y1", "1Y1", "io", "Group 1 output 1, inverted."),
          ("1A2", "1A2", "in", "Group 1 input 2."), ("1Y2", "1Y2", "io", "Group 1 output 2, inverted."),
          ("1A3", "1A3", "in", "Group 1 input 3."), ("1Y3", "1Y3", "io", "Group 1 output 3, inverted."),
          ("GND", "GND", "gnd", "Ground."), ("1Y4", "1Y4", "io", "Group 1 output 4, inverted."),
          ("1A4", "1A4", "in", "Group 1 input 4."), ("2Y1", "2Y1", "io", "Group 2 output 1, inverted."),
          ("2A1", "2A1", "in", "Group 2 input 1."), ("2Y2", "2Y2", "io", "Group 2 output 2, inverted."),
          ("2A2", "2A2", "in", "Group 2 input 2."), ("2OE", "2OE (active LOW)", "in", "Output enable for the 2-line group."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "hex inverting buffer, 3-state (4 + 2 lines)"], ["Enables", "1OE and 2OE, both active LOW"]],
    gotchas=["The outputs are inverted: an input HIGH gives an output LOW while enabled.",
             "Two groups with separate enables: 1OE controls four outputs and 2OE controls two.",
             "Disabled outputs are high-impedance. Do not drive a bus from two enabled buffers at once."],
    used={"1OE": "GND", "1A1": "D2", "1Y1": "D3"}, ties={"1A2": "L", "1A3": "L", "1A4": "L", "2A1": "L", "2A2": "L", "2OE": "H"},
    title="Invert one line", sketch_name="inv368", sketch="""
// 74HC368: buffer 1 is an inverter when enabled. 1OE is LOW (enabled); 2OE is HIGH (group 2 disabled).
// Wiring: 1A1 (pin 2) -> D2, 1Y1 (pin 3) -> D3, 1OE (pin 1) -> GND, 2OE (pin 15) -> 5V,
// 1A2 (pin 4), 1A3 (pin 6), 1A4 (pin 10), 2A1 (pin 12), 2A2 (pin 14) tied LOW, VCC -> 5V, GND -> GND.
// Expected: D2 HIGH gives D3 LOW; D2 LOW gives D3 HIGH.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v);
    delay(5);
    Serial.print("1A1="); Serial.print(v);
    Serial.print(" -> 1Y1="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC540
dip_part(dict(
    cid="74hc540", name="74HC540 octal inverting buffer, 3-state", family="HC", label="SN74HC540", sub=SUB_TI,
    pdf="sn74hc540.pdf", used_for="pin drawing (top view), description (inverted data, 2-input NOR enable), 2 V to 6 V supply",
    summary="Eight inverting buffers with 3-state outputs. The inputs are on one side of the package and the outputs on the other, which makes board layout easier.",
    spec=[("OE1", "OE1 (active LOW)", "in", "Output enable 1. Either enable HIGH puts all outputs high-impedance."),
          ("A1", "A1", "in", "Input 1."), ("A2", "A2", "in", "Input 2."), ("A3", "A3", "in", "Input 3."), ("A4", "A4", "in", "Input 4."),
          ("A5", "A5", "in", "Input 5."), ("A6", "A6", "in", "Input 6."), ("A7", "A7", "in", "Input 7."), ("A8", "A8", "in", "Input 8."),
          ("GND", "GND", "gnd", "Ground."), ("Y8", "Y8", "io", "Output 8, inverted."), ("Y7", "Y7", "io", "Output 7, inverted."),
          ("Y6", "Y6", "io", "Output 6, inverted."), ("Y5", "Y5", "io", "Output 5, inverted."), ("Y4", "Y4", "io", "Output 4, inverted."),
          ("Y3", "Y3", "io", "Output 3, inverted."), ("Y2", "Y2", "io", "Output 2, inverted."), ("Y1", "Y1", "io", "Output 1, inverted."),
          ("OE2", "OE2 (active LOW)", "in", "Output enable 2. Either enable HIGH puts all outputs high-impedance."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal inverting buffer, 3-state"], ["Enables", "OE1 and OE2, both active LOW (NOR of the two)"]],
    gotchas=["The output is inverted: input HIGH gives output LOW.",
             "The 3-state control is a NOR of OE1 and OE2. Both must be LOW for the outputs to be active.",
             "The 74HC541 is the non-inverting version with the same pins."],
    used={"OE1": "GND", "OE2": "GND", "A1": "D2", "Y1": "D3"}, ties={"A2": "L", "A3": "L", "A4": "L", "A5": "L", "A6": "L", "A7": "L", "A8": "L"},
    title="Invert one line", sketch_name="inv540", sketch="""
// 74HC540: buffer 1 is an inverter. Both enables are LOW, so the outputs are active.
// Wiring: A1 (pin 2) -> D2, Y1 (pin 18) -> D3, OE1 (pin 1) -> GND, OE2 (pin 19) -> GND,
// A2 to A8 (pins 3 to 9) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D2 HIGH gives D3 LOW; D2 LOW gives D3 HIGH.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v);
    delay(5);
    Serial.print("A1="); Serial.print(v);
    Serial.print(" -> Y1="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HC563
dip_part(dict(
    cid="74hc563", name="74HC563 octal transparent latch, inverted outputs, 3-state", family="HC", label="SN74HC563", sub=SUB_TI,
    pdf="sn74hc563.pdf", used_for="pin drawing (top view), description (outputs follow the complement of D while LE is HIGH), 2 V to 6 V supply",
    summary="Eight transparent D latches with inverted 3-state outputs. While LE is HIGH the outputs follow the inverse of D; when LE goes LOW they hold.",
    spec=[("OE", "OE (active LOW)", "in", "Output enable, active LOW. HIGH puts all outputs high-impedance."),
          ("1D", "1D", "in", "Latch 1 data input."), ("2D", "2D", "in", "Latch 2 data input."), ("3D", "3D", "in", "Latch 3 data input."),
          ("4D", "4D", "in", "Latch 4 data input."), ("5D", "5D", "in", "Latch 5 data input."), ("6D", "6D", "in", "Latch 6 data input."),
          ("7D", "7D", "in", "Latch 7 data input."), ("8D", "8D", "in", "Latch 8 data input."), ("GND", "GND", "gnd", "Ground."),
          ("LE", "LE", "in", "Latch enable. HIGH: transparent. LOW: outputs hold the level set up at D."),
          ("8QN", "8Q (inverted)", "io", "Latch 8 output, inverted."), ("7QN", "7Q (inverted)", "io", "Latch 7 output, inverted."),
          ("6QN", "6Q (inverted)", "io", "Latch 6 output, inverted."), ("5QN", "5Q (inverted)", "io", "Latch 5 output, inverted."),
          ("4QN", "4Q (inverted)", "io", "Latch 4 output, inverted."), ("3QN", "3Q (inverted)", "io", "Latch 3 output, inverted."),
          ("2QN", "2Q (inverted)", "io", "Latch 2 output, inverted."), ("1QN", "1Q (inverted)", "io", "Latch 1 output, inverted."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal transparent latch, inverted outputs, 3-state"], ["Latch enable", "LE HIGH = transparent"]],
    gotchas=["The outputs are inverted (Q bar). A D input HIGH gives an output LOW while the latch is open.",
             "LE HIGH is transparent. When LE goes LOW the current D value is held.",
             "OE HIGH makes the outputs high-impedance without changing the stored data."],
    used={"OE": "GND", "LE": "D2", "1D": "D3", "1QN": "D4"},
    ties={"2D": "L", "3D": "L", "4D": "L", "5D": "L", "6D": "L", "7D": "L", "8D": "L"},
    title="Latch one bit", sketch_name="latch563", sketch="""
// 74HC563: latch 1. While LE is HIGH, 1QN (inverted) follows NOT 1D. When LE goes LOW, it holds.
// Wiring: LE (pin 11) -> D2, 1D (pin 2) -> D3, 1QN (pin 19) -> D4, OE (pin 1) -> GND (enabled),
// 2D to 8D (pins 3 to 9) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: LE=1 with D=1 gives 1QN=0; LE=0 with D=0 keeps 1QN=0; LE=1 gives 1QN=1.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, HIGH);
  digitalWrite(2, HIGH);        // transparent: 1QN = 0
  delay(5);
  Serial.print("LE=1 D=1 1QN="); Serial.println(digitalRead(4));
  digitalWrite(2, LOW);         // hold
  digitalWrite(3, LOW);         // D changes to 0, 1QN must not change
  delay(5);
  Serial.print("LE=0 D=0 1QN="); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH);        // transparent: 1QN = 1
  delay(5);
  Serial.print("LE=1 D=0 1QN="); Serial.println(digitalRead(4));
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HC594
dip_part(dict(
    cid="74hc594", name="74HC594 8-bit shift register with output latch", family="HC", label="SN74HC594", sub=SUB_TI,
    pdf="sn74hc594.pdf", used_for="pin table (Pin Functions, 16 pins), block diagram, 2 V to 6 V supply",
    summary="An 8-bit shift register feeding an 8-bit storage register. Shifting and output updates use separate clocks, so the outputs stay steady while data shifts in.",
    spec=[("QB", "QB", "out", "Storage output B."), ("QC", "QC", "out", "Storage output C."),
          ("QD", "QD", "out", "Storage output D."), ("QE", "QE", "out", "Storage output E."),
          ("QF", "QF", "out", "Storage output F."), ("QG", "QG", "out", "Storage output G."),
          ("QH", "QH", "out", "Storage output H."), ("GND", "GND", "gnd", "Ground."),
          ("QHP", "QH' (cascade)", "out", "Serial output QH' for cascading to a second 74HC594 (datasheet: serial QH' output for cascading)."),
          ("SRCLR", "SRCLR (active LOW)", "in", "Shift register clear, active LOW."),
          ("SRCLK", "SRCLK", "in", "Shift register clock. Rising edge shifts SER in."),
          ("RCLK", "RCLK", "in", "Storage register clock. Rising edge copies the shift register to QA to QH."),
          ("RCLR", "RCLR (active LOW)", "in", "Storage register clear, active LOW."),
          ("SER", "SER", "in", "Serial data input."), ("QA", "QA", "out", "Storage output A."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "8-bit shift register and storage register (latch)"], ["Clocks", "SRCLK (shift) and RCLK (storage), both rising edge"]],
    gotchas=["Two clocks: SRCLK shifts data in and RCLK copies it to the outputs. The outputs do not change while you shift.",
             "The clears are active LOW: SRCLR clears the shift register, RCLR clears the storage register and the outputs.",
             "QH' is the serial output for cascading. Use it to chain a second 74HC594."],
    used={"SER": "D2", "SRCLK": "D3", "RCLK": "D4", "QA": "D5"}, ties={"SRCLR": "H", "RCLR": "H"},
    title="Shift a byte, then latch it", sketch_name="shift594", sketch="""
// 74HC594: shift a byte in on SER, then pulse RCLK to copy it to the outputs. Read QA.
// Wiring: SER (pin 14) -> D2, SRCLK (pin 11) -> D3, RCLK (pin 12) -> D4, QA (pin 15) -> D5,
// SRCLR (pin 10) and RCLR (pin 13) -> 5V (no clear), VCC (pin 16) -> 5V, GND (pin 8) -> GND.

void pulse(int pin) {
  digitalWrite(pin, LOW);
  delayMicroseconds(10);
  digitalWrite(pin, HIGH);
  delayMicroseconds(10);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  digitalWrite(3, LOW);
  digitalWrite(4, LOW);
}

void loop() {
  const int byteOut = 0b10100110;
  for (int i = 7; i >= 0; i--) {
    digitalWrite(2, (byteOut >> i) & 1);   // MSB first
    pulse(3);                               // SRCLK: shift
  }
  pulse(4);                                 // RCLK: copy to the outputs
  Serial.print("sent 10100110, QA now = ");
  Serial.println(digitalRead(5));
  delay(2000);
}
"""))

# ---------------------------------------------------------------- CD74HC4016
dip_part(dict(
    cid="cd74hc4016", name="CD74HC4016 quad bilateral switch", family="HC", label="CD74HC4016", sub=SUB_TI,
    pdf="cd74hc4016.pdf", used_for="pin table (top view), description (switches nY-nZ, active-high enable nE), analog input 0 V to 10 V, 2 V to 10 V supply",
    summary="Four digitally controlled analog switches. Each one connects its nY and nZ terminals when its enable (nE) is HIGH. Signals can go between 0 V and 10 V.",
    spec=[("1Y", "1Y", "an", "Switch 1, terminal Y (analog)."), ("1Z", "1Z", "an", "Switch 1, terminal Z (analog)."),
          ("2Z", "2Z", "an", "Switch 2, terminal Z (analog)."), ("2Y", "2Y", "an", "Switch 2, terminal Y (analog)."),
          ("2E", "2E", "in", "Enable for switch 2. HIGH closes the switch."), ("3E", "3E", "in", "Enable for switch 3. HIGH closes the switch."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "an", "Switch 3, terminal Y (analog)."), ("3Z", "3Z", "an", "Switch 3, terminal Z (analog)."),
          ("4Z", "4Z", "an", "Switch 4, terminal Z (analog)."), ("4Y", "4Y", "an", "Switch 4, terminal Y (analog)."),
          ("4E", "4E", "in", "Enable for switch 4. HIGH closes the switch."), ("1E", "1E", "in", "Enable for switch 1. HIGH closes the switch."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad bilateral switch (analog), enable HIGH = on"], ["Analog range", "0 V to 10 V (datasheet)"]],
    vcc_range=CD4016_V,
    gotchas=["The switches pass analog signals in both directions. Y and Z are interchangeable.",
             "The enables are active HIGH: the switch is on when nE is HIGH. Other quad switches in this library (for example the 74HC4066) have their own pin numbers; check each part's pins.",
             "Keep the analog voltage between GND and VCC on the switch terminals, and make sure VCC is at least as high as the signals you pass."],
    used={"1E": "D2", "1Y": "D3", "1Z": "D4"}, ties={"2E": "L", "3E": "L", "4E": "L"},
    title="Switch one channel", sketch_name="switch4016", sketch="""
// CD74HC4016: switch 1 connects 1Y and 1Z when 1E is HIGH. Switch 1 passes a digital level here.
// Wiring: 1E (pin 13) -> D2, 1Y (pin 1) -> D3, 1Z (pin 2) -> D4, 2E to 4E (pins 5, 6, 12) tied LOW,
// the other terminals (pins 3, 4, 8 to 11) left unconnected, VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// Driving 1Y from D3 as an output and reading 1Z on D4 is only a demonstration of the switch.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
}

void loop() {
  digitalWrite(3, HIGH);
  digitalWrite(2, LOW);        // switch open
  delay(5);
  Serial.print("switch open: 1Z="); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH);       // switch closed
  delay(5);
  Serial.print("switch closed: 1Z="); Serial.println(digitalRead(4));
  delay(2000);
}
"""))

# ================================================================ 74HCT parts (4.5 V to 5.5 V, TTL-level inputs)

# ---------------------------------------------------------------- 74HCT00
dip_part(dict(
    cid="74hct00", name="74HCT00 quad NAND gate", family="HCT", label="SN74HCT00", sub=SUB_TI,
    pdf="sn74hct00.pdf", used_for="pin drawing (top view), description (Y = A B NAND), 4.5 V to 5.5 V supply, VIH min 2 V, VIL max 0.8 V",
    summary="Four 2-input NAND gates in the HCT family: CMOS outputs, TTL-compatible inputs, 4.5 V to 5.5 V supply.",
    spec=[("1A", "1A", "in", "Gate 1 input A."), ("1B", "1B", "in", "Gate 1 input B."), ("1Y", "1Y", "out", "Gate 1 output."),
          ("2A", "2A", "in", "Gate 2 input A."), ("2B", "2B", "in", "Gate 2 input B."), ("2Y", "2Y", "out", "Gate 2 output."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "out", "Gate 3 output."), ("3A", "3A", "in", "Gate 3 input A."),
          ("3B", "3B", "in", "Gate 3 input B."), ("4Y", "4Y", "out", "Gate 4 output."), ("4A", "4A", "in", "Gate 4 input A."),
          ("4B", "4B", "in", "Gate 4 input B."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad 2-input NAND, Y = NOT(A AND B)"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"], ["Inputs", "8"]],
    gotchas=["HCT means the inputs use TTL thresholds (2 V high, 0.8 V low), so a 3.3 V logic output can drive them. The supply still has to be 4.5 V to 5.5 V.",
             "It is pin-compatible with the 74HC00 but the supply range is different: do not run a 74HCT on 3.3 V.",
             "Unused gate inputs must be tied HIGH or LOW, not left open."],
    used={"1A": "D2", "1B": "D3", "1Y": "D4"}, ties={"2A": "H", "2B": "H", "3A": "H", "3B": "H", "4A": "H", "4B": "H"},
    title="NAND truth table on gate 1", sketch_name="nand_hct00", sketch="""
// 74HCT00: gate 1 truth table. Unused gate inputs are tied HIGH.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, 2A to 4B tied HIGH, VCC -> 5V, GND -> GND.
// Expected: Y = 1, 1, 1, 0 for AB = 00, 01, 10, 11.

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
"""))

# ---------------------------------------------------------------- 74HCT02
dip_part(dict(
    cid="74hct02", name="74HCT02 quad NOR gate", family="HCT", label="SN74HCT02", sub=SUB_TI,
    pdf="sn74hct02.pdf", used_for="pin drawing (top view), description (NOR), 4.5 V to 5.5 V supply, TTL input levels",
    summary="Four 2-input NOR gates in the HCT family. The output is HIGH only when both inputs are LOW.",
    spec=[("1Y", "1Y", "out", "Gate 1 output."), ("1A", "1A", "in", "Gate 1 input A."), ("1B", "1B", "in", "Gate 1 input B."),
          ("2Y", "2Y", "out", "Gate 2 output."), ("2A", "2A", "in", "Gate 2 input A."), ("2B", "2B", "in", "Gate 2 input B."),
          ("GND", "GND", "gnd", "Ground."), ("3A", "3A", "in", "Gate 3 input A."), ("3B", "3B", "in", "Gate 3 input B."),
          ("3Y", "3Y", "out", "Gate 3 output."), ("4A", "4A", "in", "Gate 4 input A."), ("4B", "4B", "in", "Gate 4 input B."),
          ("4Y", "4Y", "out", "Gate 4 output."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad 2-input NOR, Y = NOT(A OR B)"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["Pin 1 is an output here (1Y), and pin 2 is 1A. The order differs from the 74HCT00.",
             "The output is HIGH only when both inputs are LOW.",
             "TTL input thresholds apply: 2 V is the minimum HIGH and 0.8 V the maximum LOW, so 3.3 V logic is accepted."],
    used={"1A": "D2", "1B": "D3", "1Y": "D4"}, ties={"2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    title="NOR truth table on gate 1", sketch_name="nor_hct02", sketch="""
// 74HCT02: gate 1 NOR truth table. Unused inputs are tied LOW.
// Wiring: 1A (pin 2) -> D2, 1B (pin 3) -> D3, 1Y (pin 1) -> D4, 2A to 4B tied LOW, VCC -> 5V, GND -> GND.
// Expected: Y = 1, 0, 0, 0 for AB = 00, 01, 10, 11.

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
"""))

# ---------------------------------------------------------------- 74HCT08
dip_part(dict(
    cid="74hct08", name="74HCT08 quad AND gate", family="HCT", label="SN74HCT08", sub=SUB_TI,
    pdf="sn74hct08.pdf", used_for="pin table (Table 3-1), description (Y = A B AND), 4.5 V to 5.5 V supply",
    summary="Four 2-input AND gates in the HCT family. The output is HIGH only when both inputs are HIGH.",
    spec=[("1A", "1A", "in", "Gate 1 input A."), ("1B", "1B", "in", "Gate 1 input B."), ("1Y", "1Y", "out", "Gate 1 output."),
          ("2A", "2A", "in", "Gate 2 input A."), ("2B", "2B", "in", "Gate 2 input B."), ("2Y", "2Y", "out", "Gate 2 output."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "out", "Gate 3 output."), ("3A", "3A", "in", "Gate 3 input A."),
          ("3B", "3B", "in", "Gate 3 input B."), ("4Y", "4Y", "out", "Gate 4 output."), ("4A", "4A", "in", "Gate 4 input A."),
          ("4B", "4B", "in", "Gate 4 input B."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad 2-input AND, Y = A AND B"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["The output is HIGH only when both inputs are HIGH. An unused input tied LOW forces the gate LOW.",
             "Tie unused inputs HIGH (for an AND gate, HIGH leaves the other input in control), not to a floating pin.",
             "The 74HC08 is the same pinout; the HCT version expects 4.5 V to 5.5 V."],
    used={"1A": "D2", "1B": "D3", "1Y": "D4"}, ties={"2A": "H", "2B": "H", "3A": "H", "3B": "H", "4A": "H", "4B": "H"},
    title="AND truth table on gate 1", sketch_name="and_hct08", sketch="""
// 74HCT08: gate 1 AND truth table. Unused inputs are tied HIGH.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, 2A to 4B tied HIGH, VCC -> 5V, GND -> GND.
// Expected: Y = 0, 0, 0, 1 for AB = 00, 01, 10, 11.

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
"""))

# ---------------------------------------------------------------- 74HCT14
dip_part(dict(
    cid="74hct14", name="74HCT14 hex Schmitt-trigger inverter", family="HCT", label="SN74HCT14", sub=SUB_TI,
    pdf="sn74hct14.pdf", used_for="pin table (Pin Functions), title (hex Schmitt-trigger inverters), 4.5 V to 5.5 V supply",
    summary="Six inverters with Schmitt-trigger inputs. They clean up slow or noisy edges, such as a switch or a slowly changing sensor signal.",
    spec=[("1A", "1A", "in", "Inverter 1 input."), ("1Y", "1Y", "out", "Inverter 1 output."),
          ("2A", "2A", "in", "Inverter 2 input."), ("2Y", "2Y", "out", "Inverter 2 output."),
          ("3A", "3A", "in", "Inverter 3 input."), ("3Y", "3Y", "out", "Inverter 3 output."),
          ("GND", "GND", "gnd", "Ground."), ("4Y", "4Y", "out", "Inverter 4 output."), ("4A", "4A", "in", "Inverter 4 input."),
          ("5Y", "5Y", "out", "Inverter 5 output."), ("5A", "5A", "in", "Inverter 5 input."),
          ("6Y", "6Y", "out", "Inverter 6 output."), ("6A", "6A", "in", "Inverter 6 input."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "hex inverter, Schmitt-trigger inputs"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["The Schmitt input has hysteresis, so a slowly rising signal switches cleanly. A plain inverter such as the 74HCT04 does not have this hysteresis.",
             "Y = NOT A: a HIGH input gives a LOW output.",
             "Unused inverter inputs must not float. Tie them to a level."],
    used={"1A": "D2", "1Y": "D3"}, ties={"2A": "L", "3A": "L", "4A": "L", "5A": "L", "6A": "L"},
    title="Invert through a Schmitt trigger", sketch_name="schmitt_hct14", sketch="""
// 74HCT14: inverter 1 is a Schmitt trigger. D2 drives the input, D3 reads the output.
// Wiring: 1A (pin 1) -> D2, 1Y (pin 2) -> D3, 2A (pin 3), 3A (pin 5), 4A (pin 9), 5A (pin 11), 6A (pin 13) tied LOW,
// VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// Expected: D2 HIGH gives D3 LOW; D2 LOW gives D3 HIGH.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v);
    delay(5);
    Serial.print("A="); Serial.print(v);
    Serial.print(" -> Y="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HCT32
dip_part(dict(
    cid="74hct32", name="74HCT32 quad OR gate", family="HCT", label="SN74HCT32", sub=SUB_TI,
    pdf="sn74hct32.pdf", used_for="pin drawing (top view), description (Y = A + B), 4.5 V to 5.5 V supply",
    summary="Four 2-input OR gates in the HCT family. The output is HIGH when either input is HIGH.",
    spec=[("1A", "1A", "in", "Gate 1 input A."), ("1B", "1B", "in", "Gate 1 input B."), ("1Y", "1Y", "out", "Gate 1 output."),
          ("2A", "2A", "in", "Gate 2 input A."), ("2B", "2B", "in", "Gate 2 input B."), ("2Y", "2Y", "out", "Gate 2 output."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "out", "Gate 3 output."), ("3A", "3A", "in", "Gate 3 input A."),
          ("3B", "3B", "in", "Gate 3 input B."), ("4Y", "4Y", "out", "Gate 4 output."), ("4A", "4A", "in", "Gate 4 input A."),
          ("4B", "4B", "in", "Gate 4 input B."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad 2-input OR, Y = A OR B"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["The output is HIGH when either input is HIGH. Tie an unused input LOW so it does not change the result.",
             "The 74HC32 has the same pinout with CMOS thresholds; the HCT version is the TTL-level one.",
             "A 4.5 V to 5.5 V supply is needed."],
    used={"1A": "D2", "1B": "D3", "1Y": "D4"}, ties={"2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    title="OR truth table on gate 1", sketch_name="or_hct32", sketch="""
// 74HCT32: gate 1 OR truth table. Unused inputs are tied LOW.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, 2A to 4B tied LOW, VCC -> 5V, GND -> GND.
// Expected: Y = 0, 1, 1, 1 for AB = 00, 01, 10, 11.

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
"""))

# ---------------------------------------------------------------- 74HCT74
dip_part(dict(
    cid="74hct74", name="74HCT74 dual D flip-flop with preset and clear", family="HCT", label="SN74HCT74", sub=SUB_TI,
    pdf="sn74hct74.pdf", used_for="pin drawing (top view), description (positive-edge D flip-flops, PRE and CLR set/reset), 4.5 V to 5.5 V supply",
    summary="Two D flip-flops with active-LOW preset and clear. D is copied to Q on the rising clock edge.",
    spec=[("1CLR", "1CLR (active LOW)", "in", "Clear 1. LOW resets Q to 0 at once."),
          ("1D", "1D", "in", "Flip-flop 1 data input."), ("1CLK", "1CLK", "in", "Clock 1. Rising edge copies D to Q."),
          ("1PRE", "1PRE (active LOW)", "in", "Preset 1. LOW sets Q to 1 at once."),
          ("1Q", "1Q", "out", "Flip-flop 1 output."), ("1QN", "1Q (inverted)", "out", "Flip-flop 1, inverted output."),
          ("GND", "GND", "gnd", "Ground."), ("2QN", "2Q (inverted)", "out", "Flip-flop 2, inverted output."),
          ("2Q", "2Q", "out", "Flip-flop 2 output."), ("2PRE", "2PRE (active LOW)", "in", "Preset 2, active LOW."),
          ("2CLK", "2CLK", "in", "Clock 2. Rising edge."), ("2D", "2D", "in", "Flip-flop 2 data input."),
          ("2CLR", "2CLR (active LOW)", "in", "Clear 2, active LOW."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "dual D flip-flop, rising-edge clock, preset and clear"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["Clocked on the rising edge: D is read at the moment CLK goes LOW to HIGH.",
             "PRE and CLR are active LOW and override the clock. Keep them HIGH for normal use.",
             "Unused PRE and CLR must be tied HIGH; a floating preset or clear can change the state at random."],
    used={"1CLK": "D2", "1D": "D3", "1Q": "D4"}, ties={"1CLR": "H", "1PRE": "H", "2CLR": "H", "2PRE": "H", "2D": "L", "2CLK": "L"},
    title="Copy D on the rising edge", sketch_name="dff_hct74", sketch="""
// 74HCT74: flip-flop 1 copies D on the rising clock edge. PRE and CLR are held HIGH (inactive).
// Wiring: 1CLK (pin 3) -> D2, 1D (pin 2) -> D3, 1Q (pin 5) -> D4, 1CLR (pin 1) and 1PRE (pin 4) -> 5V,
// 2D (pin 12) and 2CLK (pin 11) tied LOW, 2CLR (pin 13) and 2PRE (pin 10) -> 5V, VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// Expected: D=1 then a rising edge gives Q=1; D=0 with no clock edge keeps Q=1; the next rising edge gives Q=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  digitalWrite(3, LOW);
}

void risingEdge() {
  digitalWrite(2, LOW);
  delay(2);
  digitalWrite(2, HIGH);
  delay(2);
}

void loop() {
  digitalWrite(3, HIGH);
  risingEdge();
  Serial.print("D=1 clocked, Q="); Serial.println(digitalRead(4));
  digitalWrite(3, LOW);         // D changes but there is no clock edge
  delay(5);
  Serial.print("D=0 no clock, Q="); Serial.println(digitalRead(4));
  risingEdge();
  Serial.print("D=0 clocked, Q="); Serial.println(digitalRead(4));
  delay(2000);
}
"""))

# ---------------------------------------------------------------- CD74HCT86
dip_part(dict(
    cid="74hct86", name="CD74HCT86 quad XOR gate", family="HCT", label="CD74HCT86", sub=SUB_TI,
    pdf="cd74hct86.pdf", used_for="pin table (Figure 4-1 and Table 4-1), description (Y = A XOR B), 4.5 V to 5.5 V supply",
    summary="Four 2-input exclusive-OR gates in the HCT family. The output is HIGH when the two inputs are different.",
    spec=[("1A", "1A", "in", "Gate 1 input A."), ("1B", "1B", "in", "Gate 1 input B."), ("1Y", "1Y", "out", "Gate 1 output."),
          ("2A", "2A", "in", "Gate 2 input A."), ("2B", "2B", "in", "Gate 2 input B."), ("2Y", "2Y", "out", "Gate 2 output."),
          ("GND", "GND", "gnd", "Ground."), ("3Y", "3Y", "out", "Gate 3 output."), ("3A", "3A", "in", "Gate 3 input A."),
          ("3B", "3B", "in", "Gate 3 input B."), ("4Y", "4Y", "out", "Gate 4 output."), ("4A", "4A", "in", "Gate 4 input A."),
          ("4B", "4B", "in", "Gate 4 input B."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "quad 2-input XOR, Y = A XOR B"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["XOR is HIGH when the inputs differ: it is a one-bit adder's sum and a controlled inverter.",
             "Tie an unused input LOW (it passes the other input through) or HIGH (it inverts it). Do not leave it open.",
             "The 74HC86 has the same pinout with CMOS thresholds."],
    used={"1A": "D2", "1B": "D3", "1Y": "D4"}, ties={"2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    title="XOR truth table on gate 1", sketch_name="xor_hct86", sketch="""
// 74HCT86: gate 1 XOR truth table. Unused inputs are tied LOW.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, 2A to 4B tied LOW, VCC -> 5V, GND -> GND.
// Expected: Y = 0, 1, 1, 0 for AB = 00, 01, 10, 11.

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
"""))

# ---------------------------------------------------------------- 74HCT138
dip_part(dict(
    cid="74hct138", name="74HCT138 3-to-8 line decoder", family="HCT", label="SN74HCT138", sub=SUB_TI,
    pdf="sn74hct138.pdf", used_for="pin drawing (top view), function table (selected output LOW), 4.5 V to 5.5 V supply",
    summary="A 3-to-8 decoder in the HCT family. The address picks one active-LOW output; the others stay HIGH.",
    spec=[("A", "A", "in", "Address bit 0 (least significant)."), ("B", "B", "in", "Address bit 1."),
          ("C", "C", "in", "Address bit 2 (most significant)."),
          ("G2A", "G2A (active LOW)", "in", "Enable strobe 2A, active LOW."), ("G2B", "G2B (active LOW)", "in", "Enable strobe 2B, active LOW."),
          ("G1", "G1", "in", "Enable strobe 1, active HIGH."),
          ("Y7", "Y7", "out", "Output 7, active LOW."), ("GND", "GND", "gnd", "Ground."),
          ("Y6", "Y6", "out", "Output 6, active LOW."), ("Y5", "Y5", "out", "Output 5, active LOW."), ("Y4", "Y4", "out", "Output 4, active LOW."),
          ("Y3", "Y3", "out", "Output 3, active LOW."), ("Y2", "Y2", "out", "Output 2, active LOW."), ("Y1", "Y1", "out", "Output 1, active LOW."),
          ("Y0", "Y0", "out", "Output 0, active LOW."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "3-to-8 decoder, outputs active LOW"], ["Enables", "G2A and G2B LOW, G1 HIGH to decode"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["The selected output goes LOW; the other seven stay HIGH. The 74HC238 is the active-HIGH version.",
             "Enables: G2A and G2B must be LOW and G1 HIGH. If any one is wrong, all outputs stay HIGH.",
             "With all three enables inactive every output is HIGH, which looks like a dead chip."],
    used={"A": "D2", "B": "D3", "C": "D4", "Y0": "D5", "Y1": "D6", "Y2": "D7", "Y3": "D8", "Y4": "D9", "Y5": "D10", "Y6": "D11", "Y7": "D12"},
    ties={"G2A": "L", "G2B": "L", "G1": "H"},
    title="Walk the eight addresses", sketch_name="decode_hct138", sketch="""
// 74HCT138: walk addresses 0 to 7. The output for the address goes LOW; the others stay HIGH.
// Wiring: A (pin 1) -> D2, B (pin 2) -> D3, C (pin 3) -> D4, Y0 (pin 15) -> D5 ... Y7 (pin 7) -> D12,
// G2A (pin 4) and G2B (pin 5) -> GND, G1 (pin 6) -> 5V, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  for (int y = 5; y <= 12; y++) pinMode(y, INPUT);
}

void loop() {
  for (int addr = 0; addr < 8; addr++) {
    digitalWrite(2, addr & 1);
    digitalWrite(3, (addr >> 1) & 1);
    digitalWrite(4, (addr >> 2) & 1);
    delay(2);
    Serial.print("address "); Serial.print(addr); Serial.print(" -> LOW output: ");
    for (int i = 0; i < 8; i++) {
      if (digitalRead(5 + i) == LOW) { Serial.print("Y"); Serial.print(i); }
    }
    Serial.println();
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HCT165
dip_part(dict(
    cid="74hct165", name="74HCT165 8-bit parallel-in serial-out shift register", family="HCT", label="SN74HCT165", sub=SUB_TI,
    pdf="sn74hct165.pdf", used_for="pin drawing (top view), Table 8-1 (SH/LD, CLK INH active-HIGH inhibit), Table 5-1 pin functions, 4.5 V to 5.5 V supply",
    summary="Loads eight parallel inputs (A to H) and shifts them out one bit at a time on QH. Useful for reading many switches with few Arduino pins.",
    spec=[("SHLD", "SH/LD (active LOW load)", "in", "LOW: load the parallel inputs A to H. HIGH: shifting is enabled."),
          ("CLK", "CLK", "in", "Clock. Rising edge shifts when CLK INH is LOW."),
          ("E", "E", "in", "Parallel input E."), ("F", "F", "in", "Parallel input F."),
          ("G", "G", "in", "Parallel input G."), ("H", "H", "in", "Parallel input H."),
          ("QHN", "QH (inverted)", "out", "Serial output, inverted."), ("GND", "GND", "gnd", "Ground."),
          ("QH", "QH", "out", "Serial output: the last stage. After a load it shows H first, A last."),
          ("SER", "SER", "in", "Serial data input (for cascading)."), ("A", "A", "in", "Parallel input A (the last bit out)."),
          ("B", "B", "in", "Parallel input B."), ("C", "C", "in", "Parallel input C."), ("D", "D", "in", "Parallel input D."),
          ("CLKINH", "CLK INH", "in", "Clock inhibit. HIGH stops the clock; LOW lets it shift."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "8-bit parallel-in, serial-out shift register"], ["Outputs", "QH (true) and QH (inverted)"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["SH/LD LOW loads A to H; SH/LD HIGH shifts. Holding it LOW keeps the register loaded from the parallel inputs.",
             "CLK INH HIGH stops the clock. Tie it LOW for normal shifting.",
             "After a load the first bit out of QH is the one in stage H, and A comes out last. Count the bits in that order when you read them."],
    used={"SHLD": "D2", "CLK": "D3", "QH": "D4", "A": "D5"},
    ties={"B": "L", "C": "L", "D": "L", "E": "L", "F": "L", "G": "L", "H": "L", "SER": "L", "CLKINH": "L"},
    title="Read one bit at a time", sketch_name="read_hct165", sketch="""
// 74HCT165: A is wired to D5 with the Uno's internal pull-up, so A reads HIGH. The other inputs are LOW.
// Load, then clock out the eight bits on QH. The first bit printed is stage H (0), the last is A (1).
// Expected output: bits: 00000001
// Wiring: SH/LD (pin 1) -> D2, CLK (pin 2) -> D3, QH (pin 9) -> D4, A (pin 11) -> D5,
// B to H (pins 12, 13, 14, 3, 4, 5, 6), SER (pin 10) and CLK INH (pin 15) tied LOW,
// QH inverted (pin 7) unconnected, VCC (pin 16) -> 5V, GND (pin 8) -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT_PULLUP);
  digitalWrite(2, HIGH);
  digitalWrite(3, LOW);
}

void loop() {
  digitalWrite(2, LOW);          // load A to H
  delay(1);
  digitalWrite(2, HIGH);         // shift
  Serial.print("bits: ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(4));
    digitalWrite(3, HIGH);       // rising edge: next bit reaches QH
    delayMicroseconds(10);
    digitalWrite(3, LOW);
    delayMicroseconds(10);
  }
  Serial.println();
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HCT244
dip_part(dict(
    cid="74hct244", name="74HCT244 octal buffer, 3-state", family="HCT", label="SN74HCT244", sub=SUB_TI,
    pdf="sn74hct244.pdf", used_for="pin drawing (top view), description (non-inverting, OE active LOW), 4.5 V to 5.5 V supply",
    summary="Eight non-inverting buffers with 3-state outputs in two groups of four, each with an active-LOW output enable. The HCT version of the 74HC244.",
    spec=[("1OE", "1OE (active LOW)", "in", "Output enable for buffers 1 to 4. LOW enables; HIGH puts the 1Y outputs in high-impedance."),
          ("1A1", "1A1", "in", "Buffer 1 input."), ("2Y4", "2Y4", "out", "Buffer 8 output (group 2, bit 4)."),
          ("1A2", "1A2", "in", "Buffer 2 input."), ("2Y3", "2Y3", "out", "Buffer 7 output (group 2, bit 3)."),
          ("1A3", "1A3", "in", "Buffer 3 input."), ("2Y2", "2Y2", "out", "Buffer 6 output (group 2, bit 2)."),
          ("1A4", "1A4", "in", "Buffer 4 input."), ("2Y1", "2Y1", "out", "Buffer 5 output (group 2, bit 1)."),
          ("GND", "GND", "gnd", "Ground."), ("2A1", "2A1", "in", "Buffer 5 input."), ("1Y4", "1Y4", "out", "Buffer 4 output (group 1, bit 4)."),
          ("2A2", "2A2", "in", "Buffer 6 input."), ("1Y3", "1Y3", "out", "Buffer 3 output (group 1, bit 3)."),
          ("2A3", "2A3", "in", "Buffer 7 input."), ("1Y2", "1Y2", "out", "Buffer 2 output (group 1, bit 2)."),
          ("2A4", "2A4", "in", "Buffer 8 input."), ("1Y1", "1Y1", "out", "Buffer 1 output (group 1, bit 1)."),
          ("2OE", "2OE (active LOW)", "in", "Output enable for buffers 5 to 8. LOW enables; HIGH puts those outputs in high-impedance."),
          ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal non-inverting buffer, 3-state"], ["Enables", "1OE and 2OE, both active LOW"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["Both enables are active LOW: a LOW enable turns the buffers on. Tying an enable to GND turns that group on.",
             "The 2Y outputs are numbered in reverse on the pins: 2Y4 is pin 3 and 2Y1 is pin 9.",
             "Disabled outputs are high-impedance. Do not drive one bus from two enabled buffers."],
    used={"1OE": "GND", "1A1": "D2", "1Y1": "D3"}, ties={"1A2": "L", "1A3": "L", "1A4": "L", "2A1": "L", "2A2": "L", "2A3": "L", "2A4": "L", "2OE": "H"},
    title="Buffer one line", sketch_name="buf_hct244", sketch="""
// 74HCT244: buffer 1 (1A1 to 1Y1), non-inverting. 1OE is tied LOW (enabled), 2OE is tied HIGH (disabled).
// Wiring: 1A1 (pin 2) -> D2, 1Y1 (pin 18) -> D3, 1OE (pin 1) -> GND, 2OE (pin 19) -> 5V,
// 1A2 to 1A4 and 2A1 to 2A4 tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D2 HIGH gives D3 HIGH; D2 LOW gives D3 LOW.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v);
    delay(5);
    Serial.print("1A1="); Serial.print(v);
    Serial.print(" -> 1Y1="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HCT373
dip_part(dict(
    cid="74hct373", name="74HCT373 octal transparent latch, 3-state", family="HCT", label="SN74HCT373", sub=SUB_TI,
    pdf="sn74hct373.pdf", used_for="pin drawing (top view), description (LE HIGH transparent, LE LOW holds), 4.5 V to 5.5 V supply",
    summary="Eight transparent D latches with 3-state outputs. While LE is HIGH the Q outputs follow D; when LE goes LOW they hold the value.",
    spec=[("OE", "OE (active LOW)", "in", "Output enable, active LOW. HIGH puts the outputs in high-impedance."),
          ("1Q", "1Q", "io", "Latch 1 output."), ("1D", "1D", "in", "Latch 1 data input."),
          ("2D", "2D", "in", "Latch 2 data input."), ("2Q", "2Q", "io", "Latch 2 output."),
          ("3Q", "3Q", "io", "Latch 3 output."), ("3D", "3D", "in", "Latch 3 data input."),
          ("4D", "4D", "in", "Latch 4 data input."), ("4Q", "4Q", "io", "Latch 4 output."), ("GND", "GND", "gnd", "Ground."),
          ("LE", "LE", "in", "Latch enable. HIGH: transparent. LOW: holds."),
          ("5Q", "5Q", "io", "Latch 5 output."), ("5D", "5D", "in", "Latch 5 data input."),
          ("6D", "6D", "in", "Latch 6 data input."), ("6Q", "6Q", "io", "Latch 6 output."),
          ("7Q", "7Q", "io", "Latch 7 output."), ("7D", "7D", "in", "Latch 7 data input."),
          ("8D", "8D", "in", "Latch 8 data input."), ("8Q", "8Q", "io", "Latch 8 output."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal transparent latch, non-inverting, 3-state"], ["Latch enable", "LE HIGH = transparent"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["LE HIGH is transparent: Q follows D. LE LOW freezes Q at the value D had when LE fell.",
             "The 74HCT374 is the same kind of part but it captures on the clock edge instead of holding while LE is LOW.",
             "OE LOW enables the outputs; OE HIGH makes them high-impedance without changing what is stored."],
    used={"OE": "GND", "LE": "D2", "1D": "D3", "1Q": "D4"},
    ties={"2D": "L", "3D": "L", "4D": "L", "5D": "L", "6D": "L", "7D": "L", "8D": "L"},
    title="Latch one bit", sketch_name="latch_hct373", sketch="""
// 74HCT373: latch 1. While LE is HIGH, 1Q follows 1D. When LE goes LOW, 1Q holds.
// Wiring: LE (pin 11) -> D2, 1D (pin 3) -> D3, 1Q (pin 2) -> D4, OE (pin 1) -> GND (enabled),
// 2D to 8D (pins 4, 7, 8, 13, 14, 17, 18) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: LE=1 with D=1 gives Q=1; LE=0 with D=0 keeps Q=1; LE=1 gives Q=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, HIGH);
  digitalWrite(2, HIGH);        // transparent: Q = 1
  delay(5);
  Serial.print("LE=1 D=1 Q="); Serial.println(digitalRead(4));
  digitalWrite(2, LOW);         // hold
  digitalWrite(3, LOW);         // D changes to 0, Q must not change
  delay(5);
  Serial.print("LE=0 D=0 Q="); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH);        // transparent: Q = 0
  delay(5);
  Serial.print("LE=1 D=0 Q="); Serial.println(digitalRead(4));
}

void loop() {}
"""))

# ---------------------------------------------------------------- 74HCT374
dip_part(dict(
    cid="74hct374", name="74HCT374 octal D flip-flop, 3-state", family="HCT", label="SN74HCT374", sub=SUB_TI,
    pdf="sn74hct374.pdf", used_for="pin drawing (top view), description (edge-triggered, positive transition of CLK), 4.5 V to 5.5 V supply",
    summary="Eight D flip-flops with 3-state outputs. They copy D to Q on the rising edge of CLK. The HCT version of the 74HC374.",
    spec=[("OE", "OE (active LOW)", "in", "Output enable, active LOW. HIGH puts the outputs in high-impedance."),
          ("1Q", "1Q", "io", "Flip-flop 1 output."), ("1D", "1D", "in", "Flip-flop 1 data input."),
          ("2D", "2D", "in", "Flip-flop 2 data input."), ("2Q", "2Q", "io", "Flip-flop 2 output."),
          ("3Q", "3Q", "io", "Flip-flop 3 output."), ("3D", "3D", "in", "Flip-flop 3 data input."),
          ("4D", "4D", "in", "Flip-flop 4 data input."), ("4Q", "4Q", "io", "Flip-flop 4 output."), ("GND", "GND", "gnd", "Ground."),
          ("CLK", "CLK", "in", "Clock. Rising edge copies D to Q."),
          ("5Q", "5Q", "io", "Flip-flop 5 output."), ("5D", "5D", "in", "Flip-flop 5 data input."),
          ("6D", "6D", "in", "Flip-flop 6 data input."), ("6Q", "6Q", "io", "Flip-flop 6 output."),
          ("7Q", "7Q", "io", "Flip-flop 7 output."), ("7D", "7D", "in", "Flip-flop 7 data input."),
          ("8D", "8D", "in", "Flip-flop 8 data input."), ("8Q", "8Q", "io", "Flip-flop 8 output."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal edge-triggered D flip-flop, 3-state"], ["Clock", "rising edge"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["Only the rising edge of CLK loads the data. Changing D while CLK is HIGH or LOW does nothing.",
             "OE LOW enables the outputs. OE HIGH makes them high-impedance but keeps the stored data.",
             "Do not confuse with the 74HCT373 (latch): this part needs a clock edge, the 373 follows D while its enable is HIGH."],
    used={"OE": "GND", "CLK": "D2", "1D": "D3", "1Q": "D4"},
    ties={"2D": "L", "3D": "L", "4D": "L", "5D": "L", "6D": "L", "7D": "L", "8D": "L"},
    title="Copy D on the rising edge", sketch_name="dff_hct374", sketch="""
// 74HCT374: flip-flop 1 copies D on the rising edge of CLK.
// Wiring: CLK (pin 11) -> D2, 1D (pin 3) -> D3, 1Q (pin 2) -> D4, OE (pin 1) -> GND (enabled),
// 2D to 8D (pins 4, 7, 8, 13, 14, 17, 18) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D=1 then a rising edge gives Q=1; D=0 with no edge keeps Q=1; the next rising edge gives Q=0.

void risingEdge() {
  digitalWrite(2, LOW);
  delay(2);
  digitalWrite(2, HIGH);
  delay(2);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  digitalWrite(3, HIGH);
}

void loop() {
  digitalWrite(3, HIGH);
  risingEdge();
  Serial.print("D=1 clocked, Q="); Serial.println(digitalRead(4));
  digitalWrite(3, LOW);
  delay(5);
  Serial.print("D=0 no clock, Q="); Serial.println(digitalRead(4));
  risingEdge();
  Serial.print("D=0 clocked, Q="); Serial.println(digitalRead(4));
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HCT541
dip_part(dict(
    cid="74hct541", name="74HCT541 octal buffer, 3-state", family="HCT", label="SN74HCT541", sub=SUB_TI,
    pdf="sn74hct541.pdf", used_for="pin drawing (top view), function table (Y = A when enabled), 4.5 V to 5.5 V supply",
    summary="Eight non-inverting buffers with 3-state outputs. Inputs and outputs are on opposite sides of the package. The HCT version of the 74HC541.",
    spec=[("OE1", "OE1 (active LOW)", "in", "Output enable 1, active LOW."), ("A1", "A1", "in", "Input 1."),
          ("A2", "A2", "in", "Input 2."), ("A3", "A3", "in", "Input 3."), ("A4", "A4", "in", "Input 4."),
          ("A5", "A5", "in", "Input 5."), ("A6", "A6", "in", "Input 6."), ("A7", "A7", "in", "Input 7."), ("A8", "A8", "in", "Input 8."),
          ("GND", "GND", "gnd", "Ground."), ("Y8", "Y8", "io", "Output 8."), ("Y7", "Y7", "io", "Output 7."),
          ("Y6", "Y6", "io", "Output 6."), ("Y5", "Y5", "io", "Output 5."), ("Y4", "Y4", "io", "Output 4."),
          ("Y3", "Y3", "io", "Output 3."), ("Y2", "Y2", "io", "Output 2."), ("Y1", "Y1", "io", "Output 1."),
          ("OE2", "OE2 (active LOW)", "in", "Output enable 2, active LOW."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal non-inverting buffer, 3-state"], ["Enables", "OE1 and OE2, both active LOW"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    gotchas=["Non-inverting: a HIGH input gives a HIGH output while enabled. The 74HCT540 is the inverting version with the same pins.",
             "Both enables must be LOW for the outputs to be active.",
             "The pins are arranged inputs-one-side, outputs-other-side. Use the pin numbers, not the order of the labels."],
    used={"OE1": "GND", "OE2": "GND", "A1": "D2", "Y1": "D3"}, ties={"A2": "L", "A3": "L", "A4": "L", "A5": "L", "A6": "L", "A7": "L", "A8": "L"},
    title="Buffer one line", sketch_name="buf_hct541", sketch="""
// 74HCT541: buffer 1 (A1 to Y1), non-inverting. Both enables are tied LOW (outputs active).
// Wiring: A1 (pin 2) -> D2, Y1 (pin 18) -> D3, OE1 (pin 1) -> GND, OE2 (pin 19) -> GND,
// A2 to A8 (pins 3 to 9) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D2 HIGH gives D3 HIGH; D2 LOW gives D3 LOW.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v);
    delay(5);
    Serial.print("A1="); Serial.print(v);
    Serial.print(" -> Y1="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
"""))

# ---------------------------------------------------------------- 74HCT574
dip_part(dict(
    cid="74hct574", name="74HCT574 octal D flip-flop, 3-state", family="HCT", label="SN74HCT574", sub=SUB_TI,
    pdf="sn74hct574.pdf", used_for="pin drawing (top view, used for the pin numbers), description (edge-triggered D-type, 3-state, noninverting), 4.5 V to 5.5 V supply",
    summary="Eight D flip-flops with 3-state outputs that copy D to Q on the rising edge of CLK. The HCT version of the 74HC574.",
    spec=[("OE", "OE (active LOW)", "in", "Output enable, active LOW. HIGH puts the outputs in high-impedance."),
          ("1D", "1D", "in", "Flip-flop 1 data input."), ("2D", "2D", "in", "Flip-flop 2 data input."),
          ("3D", "3D", "in", "Flip-flop 3 data input."), ("4D", "4D", "in", "Flip-flop 4 data input."),
          ("5D", "5D", "in", "Flip-flop 5 data input."), ("6D", "6D", "in", "Flip-flop 6 data input."),
          ("7D", "7D", "in", "Flip-flop 7 data input."), ("8D", "8D", "in", "Flip-flop 8 data input."),
          ("GND", "GND", "gnd", "Ground."), ("CLK", "CLK", "in", "Clock. Rising edge copies D to Q."),
          ("8Q", "8Q", "io", "Flip-flop 8 output."), ("7Q", "7Q", "io", "Flip-flop 7 output."),
          ("6Q", "6Q", "io", "Flip-flop 6 output."), ("5Q", "5Q", "io", "Flip-flop 5 output."),
          ("4Q", "4Q", "io", "Flip-flop 4 output."), ("3Q", "3Q", "io", "Flip-flop 3 output."),
          ("2Q", "2Q", "io", "Flip-flop 2 output."), ("1Q", "1Q", "io", "Flip-flop 1 output."), ("VCC", "VCC", "vcc", "")],
    specs=[["Function", "octal edge-triggered D flip-flop, 3-state, noninverting"], ["Clock", "rising edge"], ["Input levels", "TTL: VIH min 2 V, VIL max 0.8 V"]],
    notes=("The SN74HCT574 datasheet's Table 3-1 lists the pin names and numbers of the 244 buffer, not the 574. "
           "Pin numbers here follow the datasheet's top-view drawing, which is the standard 574 layout (OE pin 1, CLK pin 11, VCC pin 20)."),
    gotchas=["Only the rising edge of CLK loads the data. Between edges D can change without affecting Q.",
             "OE LOW enables the outputs. OE HIGH makes them high-impedance but keeps the stored data.",
             "The datasheet's pin table is wrong for this part (it copies the 244 table). Use the drawing and check against the pin numbers in this file when you wire it."],
    used={"OE": "GND", "CLK": "D2", "1D": "D3", "1Q": "D4"},
    ties={"2D": "L", "3D": "L", "4D": "L", "5D": "L", "6D": "L", "7D": "L", "8D": "L"},
    title="Copy D on the rising edge", sketch_name="reg_hct574", sketch="""
// 74HCT574: flip-flop 1 copies D on the rising edge of CLK.
// Wiring: CLK (pin 11) -> D2, 1D (pin 2) -> D3, 1Q (pin 19) -> D4, OE (pin 1) -> GND (enabled),
// 2D to 8D (pins 3 to 9, except 1D) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D=1 then a rising edge gives Q=1; D=0 with no edge keeps Q=1; the next rising edge gives Q=0.

void risingEdge() {
  digitalWrite(2, LOW);
  delay(2);
  digitalWrite(2, HIGH);
  delay(2);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  digitalWrite(3, HIGH);
}

void loop() {
  digitalWrite(3, HIGH);
  risingEdge();
  Serial.print("D=1 clocked, Q="); Serial.println(digitalRead(4));
  digitalWrite(3, LOW);
  delay(5);
  Serial.print("D=0 no clock, Q="); Serial.println(digitalRead(4));
  risingEdge();
  Serial.print("D=0 clocked, Q="); Serial.println(digitalRead(4));
  delay(2000);
}
"""))
