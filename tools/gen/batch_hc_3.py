"""Batch hc_3 (logic-finish): 74HC / 74HCT parts left over from the hc2 list.

Pin numbers and names come from the TI datasheets (https://www.ti.com/lit/ds/symlink/<part>.pdf, downloaded and read):
the top-view pinout drawings, rendered with PyMuPDF and read by eye, and the function / truth tables from the datasheet
text or the rendered table. Where a drawing and the text disagreed, the text is used and the disagreement is noted.
Left out (see the report): 74HC534 (the drawing puts an overbar on CP, the text says positive-edge), 74HC4351 (latch
enable behaviour not confirmed), 74HCT4053 (single-supply VEE condition not stated in the scan), 74HCT161 and 74HCT163
(only the 74HC161 datasheet was available). 74HC4094 already exists.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm rows) via dip_build.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
HC_V = (2.0, 6.0)
HCT_V = (4.5, 5.5)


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
            p = pin(pid, name, "power",
                    f"Positive supply, {lo:g} V to {hi:g} V. Put a 100 nF capacitor between this pin and GND, close to the chip.",
                    tags, accepts=[lo, hi])
        elif kind == "gnd":
            p = pin(pid, name, "gnd", "Ground.", tags)
        elif kind == "in":
            extra = {"min_high_v": 2.0} if family == "HCT" else {}
            p = pin(pid, name, "sig_in", text, tags, **extra)
        elif kind == "out":
            p = pin(pid, name, "sig_out", text, tags, drives_v="vcc")
        elif kind == "io":
            p = pin(pid, name, "io", text, tags, drives_v="vcc")
        elif kind == "nc":
            p = pin(pid, name, "nc", text or "No connection. Leave it open.", tags)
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
    vr = HCT_V if family == "HCT" else HC_V
    pins = build_pins(spec, vr, family)
    ids = [s[0] for s in spec]
    sup = f"{vr[0]:g} V to {vr[1]:g} V ({family})"
    specs = [["Supply", sup]] + c["specs"] + [["Package", f"DIP-{n}"]]
    data = dict(
        name=c["name"], category="ic", summary=c["summary"], interfaces=["Logic"], camera=[14, 26, 30],
        specs=specs, pins=pins, parts=dip_parts(c["inside"]), gotchas=c["gotchas"],
        model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                     f"Pin names and numbers follow the {c['sub']} datasheet (pin drawing). {c.get('notes', '')}").strip(),
        sources=[S(c["label"] + " datasheet (PDF)", TI + c["pdf"], c["used_for"]),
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


# ---------------------------------------------------------------- 74HC564 octal D flip-flop, inverting 3-state outputs
dip_part(dict(
    cid="74hc564", name="74HC564 octal D flip-flop, inverting 3-state outputs", family="HC",
    label="CD74HC564", sub="TI CD74HC564", pdf="cd74hc564.pdf",
    used_for="pin configuration (page 3 drawing, HC/HCT564 DW package), truth table and clock description (section 7, page 10)",
    summary="Eight D flip-flops sharing one clock. Each captures its D input on the rising edge of CP and drives an inverted output through a 3-state buffer.",
    inside="Eight D-type flip-flops with a common clock, and eight inverting 3-state output buffers with a shared active-LOW output enable.",
    spec=[
        ("OE", "OE (active LOW)", "in", "Output enable, active LOW (overbar). LOW: the Q-bar outputs are driven. HIGH: outputs go to high impedance whatever the other inputs are."),
        ("D0", "D0", "in", "Data input 0. Captured on the rising edge of CP."),
        ("D1", "D1", "in", "Data input 1."),
        ("D2", "D2", "in", "Data input 2."),
        ("D3", "D3", "in", "Data input 3."),
        ("D4", "D4", "in", "Data input 4."),
        ("D5", "D5", "in", "Data input 5."),
        ("D6", "D6", "in", "Data input 6."),
        ("D7", "D7", "in", "Data input 7."),
        ("GND", "GND", "gnd", ""),
        ("CP", "CP", "in", "Clock. Data is captured on the positive-going (LOW to HIGH) transition."),
        ("QN7", "Q7 (inverted)", "out", "Inverted output of flip-flop 7. Shows NOT D7 captured at the last rising CP."),
        ("QN6", "Q6 (inverted)", "out", "Inverted output of flip-flop 6."),
        ("QN5", "Q5 (inverted)", "out", "Inverted output of flip-flop 5."),
        ("QN4", "Q4 (inverted)", "out", "Inverted output of flip-flop 4."),
        ("QN3", "Q3 (inverted)", "out", "Inverted output of flip-flop 3."),
        ("QN2", "Q2 (inverted)", "out", "Inverted output of flip-flop 2."),
        ("QN1", "Q1 (inverted)", "out", "Inverted output of flip-flop 1."),
        ("QN0", "Q0 (inverted)", "out", "Inverted output of flip-flop 0."),
        ("VCC", "VCC", "vcc", ""),
    ],
    specs=[["Clock", "Positive edge (LOW to HIGH)"], ["Output", "Inverting, 3-state (Q-bar outputs)"]],
    gotchas=[
        "The outputs are inverted: a stored 1 reads as LOW. Invert the reading in software, as the sketch does.",
        "OE is active LOW. Tie it LOW to drive the outputs. A HIGH on OE puts all eight outputs in high impedance, so a LED on an output will go dark.",
        "The datasheet drawing marks CP without an overbar, and the function table uses the positive-going edge. Keep the clock on the rising edge.",
    ],
    ties={"OE": "L"},
    used={"D0": "D2", "D1": "D3", "D2": "D4", "D3": "D5", "D4": "D6", "D5": "D7", "D6": "D8", "D7": "D9",
          "CP": "D10", "QN7": "D11", "QN6": "D12", "QN5": "D13", "QN4": "A0", "QN3": "A1", "QN2": "A2",
          "QN1": "A3", "QN0": "A4"},
    title="Store a byte and read it back", sketch_name="store_hc564", sketch="""
// 74HC564 octal D flip-flop with inverted 3-state outputs.
// D0..D7 on D2..D9, clock CP on D10. Outputs QN0..QN4 on A4, A3, A2, A1, A0; QN5, QN6, QN7 on D13, D12, D11.
// OE tied LOW (outputs enabled). The outputs are the inverse of the stored byte, so the sketch inverts them.

const int DATA_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};        // D0..D7
const int CP_PIN = 10;
const int QN_PIN[8] = {A4, A3, A2, A1, A0, 13, 12, 11};  // QN0..QN7

void setup() {
  for (int i = 0; i < 8; i++) {
    pinMode(DATA_PIN[i], OUTPUT);
    pinMode(QN_PIN[i], INPUT);
  }
  pinMode(CP_PIN, OUTPUT);
  digitalWrite(CP_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  const byte patterns[4] = {0xA5, 0x3C, 0xFF, 0x00};
  for (int p = 0; p < 4; p++) {
    byte value = patterns[p];
    for (int i = 0; i < 8; i++) digitalWrite(DATA_PIN[i], (value >> i) & 1);
    digitalWrite(CP_PIN, HIGH);          // rising edge stores D
    delay(5);
    digitalWrite(CP_PIN, LOW);
    delay(5);
    byte readback = 0;
    for (int i = 0; i < 8; i++) {
      if (digitalRead(QN_PIN[i]) == LOW) readback |= (1 << i);   // QN is inverted
    }
    Serial.print("stored 0x");
    Serial.print(value, HEX);
    Serial.print("  read back 0x");
    Serial.println(readback, HEX);
    delay(1000);
  }
}
""",
))

# ---------------------------------------------------------------- 74HC4543 BCD to 7-segment latch/decoder/driver
dip_part(dict(
    cid="74hc4543", name="74HC4543 BCD to 7-segment latch/decoder/driver (LCD and LED)", family="HC",
    label="CD74HC4543", sub="TI CD74HC4543", pdf="cd74hc4543.pdf",
    used_for="pinout drawing (page 1), function table (page 2), description of the LD, BI and PH inputs (page 1)",
    summary="Takes a 4-bit BCD number, stores it in input latches, and drives a 7-segment display. Blanking and a phase input suit liquid-crystal displays. LED displays work too, with the phase input held low.",
    inside="Four BCD input latches, a BCD-to-seven-segment decoder, a blanking gate, a phase (complement) gate and segment output drivers.",
    spec=[
        ("LD", "LD (latch disable)", "in", "Latch disable, active HIGH (per the datasheet description). HIGH: the BCD inputs pass straight through to the decoder. LOW: the latches hold the value they stored."),
        ("D2", "D2", "in", "BCD input bit 2 (the datasheet labels this input D2)."),
        ("D1", "D1", "in", "BCD input bit 1."),
        ("D3", "D3", "in", "BCD input bit 3 (most significant)."),
        ("D0", "D0", "in", "BCD input bit 0 (least significant)."),
        ("PH", "PH (phase)", "in", "Phase input. With PH LOW the segment outputs are active HIGH (LED use). A square wave here drives an LCD backplane."),
        ("BI", "BI (blanking, active HIGH)", "in", "Blanking. HIGH turns all segment outputs off, whatever the BCD inputs are."),
        ("GND", "GND", "gnd", ""),
        ("SEG_A", "a", "out", "Segment a output."),
        ("SEG_B", "b", "out", "Segment b output."),
        ("SEG_C", "c", "out", "Segment c output."),
        ("SEG_D", "d", "out", "Segment d output."),
        ("SEG_E", "e", "out", "Segment e output."),
        ("SEG_G", "g", "out", "Segment g output."),
        ("SEG_F", "f", "out", "Segment f output."),
        ("VCC", "VCC", "vcc", ""),
    ],
    specs=[["Inputs", "BCD (D0 to D3), LD, BI, PH"], ["Outputs", "7 segment outputs, a to g"],
           ["Drive", "10 LSTTL loads (standard outputs, datasheet)"]],
    gotchas=[
        "Tie LD HIGH to follow the BCD inputs. With LD LOW the chip shows whatever it latched last, which can be nothing useful after power-on.",
        "Tie BI LOW. A HIGH blanks the display.",
        "The datasheet says LEDs are driven 'in conjunction with current amplifying devices'. Put a series resistor on every segment (220 Ohm or more) and keep the LED current small. Do not drive a LED straight from a segment pin at full brightness.",
        "Pin 2 is D2 and pin 3 is D1 (the order on the package is not bit order). The wiring here follows the pin names.",
    ],
    ties={"LD": "H", "BI": "L", "PH": "L"},
    used={"D0": "D2", "D1": "D3", "D2": "D4", "D3": "D5"},
    title="Count 0 to 9 on the BCD inputs", sketch_name="bcd_4543", sketch="""
// 74HC4543 BCD to 7-segment decoder. BCD bit 0 on D2, bit 1 on D3, bit 2 on D4, bit 3 on D5.
// LD tied HIGH (inputs pass through), BI tied LOW (not blanked), PH tied LOW (active-high segments).
// Connect a..g through 220 Ohm resistors to a common-cathode 7-segment LED to see the digits.

const int BCD_PIN[4] = {2, 3, 4, 5};   // bit 0 .. bit 3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    for (int i = 0; i < 4; i++) digitalWrite(BCD_PIN[i], (digit >> i) & 1);
    Serial.print("BCD value ");
    Serial.println(digit);
    delay(1000);
  }
  delay(1000);
}
""",
))

# ---------------------------------------------------------------- 74HC4518 / 74HC4520 dual counters
DUAL_COUNTER_SPEC = [
    ("C1", "1CP (clock 1)", "in", "Clock input for counter 1. With 1E HIGH, the count advances on the positive-going edge of 1CP. The datasheet says CLOCK and ENABLE can be swapped for the other edge."),
    ("E1", "1E (enable 1)", "in", "Enable for counter 1. Tie HIGH to count on the clock edge."),
    ("Q1_0", "1Q0", "out", "Counter 1, output bit 0 (least significant)."),
    ("Q1_1", "1Q1", "out", "Counter 1, output bit 1."),
    ("Q1_2", "1Q2", "out", "Counter 1, output bit 2."),
    ("Q1_3", "1Q3", "out", "Counter 1, output bit 3 (most significant). Also used to cascade into counter 2."),
    ("MR1", "1MR (master reset 1)", "in", "Master reset, counter 1, active HIGH. HIGH clears the count to 0. Tie LOW to count."),
    ("GND", "GND", "gnd", ""),
    ("C2", "2CP (clock 2)", "in", "Clock input for counter 2."),
    ("E2", "2E (enable 2)", "in", "Enable for counter 2."),
    ("Q2_0", "2Q0", "out", "Counter 2, output bit 0."),
    ("Q2_1", "2Q1", "out", "Counter 2, output bit 1."),
    ("Q2_2", "2Q2", "out", "Counter 2, output bit 2."),
    ("Q2_3", "2Q3", "out", "Counter 2, output bit 3."),
    ("MR2", "2MR (master reset 2)", "in", "Master reset, counter 2, active HIGH."),
    ("VCC", "VCC", "vcc", ""),
]
DUAL_COUNTER_USED = {"C1": "D2", "Q1_0": "A0", "Q1_1": "A1", "Q1_2": "A2", "Q1_3": "A3"}
DUAL_COUNTER_TIES = {"E1": "H", "MR1": "L", "C2": "L", "E2": "L", "MR2": "L"}

dip_part(dict(
    cid="74hc4518", name="74HC4518 dual BCD up-counter", family="HC",
    label="CD74HC4518", sub="TI CD74HC4518 / CD74HC4520", pdf="cd74hc4518.pdf",
    used_for="pinout drawing (page 1, shared with the 4520), counter description and clock/enable rules (page 1)",
    summary="Two independent decade (BCD) up-counters in one package. Each counts 0 to 9 and wraps, and each has an enable and a master reset.",
    inside="Two independent 4-stage synchronous counters of D-type flip-flops, with interchangeable clock and enable inputs.",
    spec=DUAL_COUNTER_SPEC,
    specs=[["Count", "BCD (0 to 9, then wraps)"], ["Reset", "1MR and 2MR, active HIGH"],
           ["Clock edge", "Positive-going on the clock with the enable HIGH (the datasheet allows the other edge too)"]],
    gotchas=[
        "The count wraps at 9 on this BCD version. The binary sister part (74HC4520) counts 0 to 15 with the same pinout.",
        "Tie MR HIGH to clear. Tie it LOW (as here) to count. A floating reset input will randomly clear or hold the count.",
        "Counter 2 is idle in the sketch: its clock, enable and reset are all tied LOW, so no edges reach it and it never counts.",
    ],
    ties=DUAL_COUNTER_TIES, used=DUAL_COUNTER_USED,
    title="Count with a BCD counter", sketch_name="count_hc4518", sketch="""
// 74HC4518 dual BCD counter, counter 1 used.
// 1CP on D2, 1E tied HIGH (count on the rising clock edge), 1MR tied LOW (no reset).
// Outputs 1Q0..1Q3 read on A0..A3 (1Q0 is bit 0). Counter 2 is idle: its clock, enable and reset tied LOW.

const int CLK = 2;
const int Q_PIN[4] = {A0, A1, A2, A3};

int readCount() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 12; n++) {
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("count ");
    Serial.println(readCount());        // expect 1..9, 0, 1, 2 ...
  }
  delay(2000);
}
""",
))

dip_part(dict(
    cid="74hc4520", name="74HC4520 dual binary up-counter", family="HC",
    label="CD74HC4520", sub="TI CD74HC4520 / CD74HC4518", pdf="cd74hc4520.pdf",
    used_for="pinout drawing (page 1, shared with the 4518), counter description and clock/enable rules (page 1)",
    summary="Two independent 4-bit binary up-counters in one package. Each counts 0 to 15 and wraps, and each has an enable and a master reset.",
    inside="Two independent 4-stage synchronous counters of D-type flip-flops, with interchangeable clock and enable inputs.",
    spec=DUAL_COUNTER_SPEC,
    specs=[["Count", "Binary (0 to 15, then wraps)"], ["Reset", "1MR and 2MR, active HIGH"],
           ["Clock edge", "Positive-going on the clock with the enable HIGH (the datasheet allows the other edge too)"]],
    gotchas=[
        "The pinout is the same as the 74HC4518 (BCD). Only the count sequence differs: this part goes to 15.",
        "Tie MR LOW to count. A HIGH clears the counter to 0 at once.",
        "Cascading: the datasheet connects Q3 to the enable of the next counter with that counter's clock held LOW. The sketch does not cascade.",
    ],
    ties=DUAL_COUNTER_TIES, used=DUAL_COUNTER_USED,
    title="Count to 15 in binary", sketch_name="count_hc4520", sketch="""
// 74HC4520 dual binary counter, counter 1 used.
// 1CP on D2, 1E tied HIGH, 1MR tied LOW. Outputs 1Q0..1Q3 read on A0..A3 (1Q0 is bit 0).
// Counter 2 is idle: clock, enable and reset tied LOW.

const int CLK = 2;
const int Q_PIN[4] = {A0, A1, A2, A3};

int readCount() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 18; n++) {
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("count ");
    Serial.println(readCount());        // expect 1..15, 0, 1, 2
  }
  delay(2000);
}
""",
))

# ---------------------------------------------------------------- 74HC137 3-to-8 decoder with address latch
dip_part(dict(
    cid="74hc137", name="74HC137 3-to-8 line decoder with address latches (active-LOW outputs)", family="HC",
    label="CD74HC137", sub="TI CD74HC137 / CD74HC237", pdf="cd74hc137.pdf",
    used_for="pinout drawing and functional diagram (page 2), 'HC137 truth table (page 2)",
    summary="Decodes a 3-bit address to one of eight outputs. Outputs are active LOW (the selected one goes LOW). Two enable inputs and an address latch.",
    inside="Three-bit address latch, a 1-of-8 decoder with active-LOW outputs, and an enable gate on OE0 and OE1.",
    spec=[
        ("A0", "A0", "in", "Address bit 0 (least significant)."),
        ("A1", "A1", "in", "Address bit 1."),
        ("A2", "A2", "in", "Address bit 2. The pinout drawing labels pin 3 'A3', but the functional diagram and the truth table use A2 for this pin."),
        ("LE", "LE (latch enable)", "in", "Latch enable. LOW: the address passes straight to the decoder. HIGH: the address is held as it was while LE was LOW."),
        ("OE1", "OE1 (active LOW)", "in", "Output enable 1, active LOW (overbar). Must be LOW for the outputs to be active."),
        ("OE0", "OE0 (active HIGH)", "in", "Output enable 0, active HIGH. Must be HIGH for the outputs to be active."),
        ("Y7", "Y7 (active LOW)", "out", "Output 7, active LOW. Selected output goes LOW, others stay HIGH."),
        ("GND", "GND", "gnd", ""),
        ("Y6", "Y6 (active LOW)", "out", "Output 6, active LOW."),
        ("Y5", "Y5 (active LOW)", "out", "Output 5, active LOW."),
        ("Y4", "Y4 (active LOW)", "out", "Output 4, active LOW."),
        ("Y3", "Y3 (active LOW)", "out", "Output 3, active LOW."),
        ("Y2", "Y2 (active LOW)", "out", "Output 2, active LOW."),
        ("Y1", "Y1 (active LOW)", "out", "Output 1, active LOW."),
        ("Y0", "Y0 (active LOW)", "out", "Output 0, active LOW."),
        ("VCC", "VCC", "vcc", ""),
    ],
    specs=[["Outputs", "Eight, active LOW (the 74HC237 is the active-HIGH sister part)"],
           ["Enables", "OE1 active LOW, OE0 active HIGH; all outputs HIGH when disabled"]],
    gotchas=[
        "Pin 3 is drawn as 'A3' in the pinout, but this is a 3-input decoder: pin 3 is A2 in the functional diagram and in the truth table. Wire pin 3 to the bit-2 address.",
        "The outputs are active LOW. A LED from VCC through a resistor to an output lights when that output is selected.",
        "Output enable: OE0 must be HIGH and OE1 LOW to decode. Otherwise every output stays HIGH.",
    ],
    ties={"LE": "L", "OE1": "L", "OE0": "H"},
    used={"A0": "D2", "A1": "D3", "A2": "D4", "Y0": "A0", "Y1": "A1", "Y2": "A2", "Y3": "A3"},
    title="Decode a 2-bit address", sketch_name="decode_hc137", sketch="""
// 74HC137 3-to-8 decoder. Address bits A0, A1, A2 on D2, D3, D4 (A2 is the pin labelled A3 on the drawing).
// LE tied LOW (transparent), OE1 tied LOW, OE0 tied HIGH (outputs enabled).
// Y0..Y3 (active LOW) read on A0..A3. Y4..Y7 are not wired.

const int ADDR_PIN[3] = {2, 3, 4};
const int Y_PIN[4] = {A0, A1, A2, A3};

void setup() {
  for (int i = 0; i < 3; i++) pinMode(ADDR_PIN[i], OUTPUT);
  for (int y = 0; y < 4; y++) pinMode(Y_PIN[y], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int a = 0; a < 4; a++) {
    for (int i = 0; i < 3; i++) digitalWrite(ADDR_PIN[i], (a >> i) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(a);
    Serial.print("  Y0..Y3 (1 = selected): ");
    for (int y = 0; y < 4; y++) {
      Serial.print(digitalRead(Y_PIN[y]) == LOW ? '1' : '0');
    }
    Serial.println();
    delay(1000);
  }
  delay(1000);
}
""",
))

# ---------------------------------------------------------------- 74HC423 dual retriggerable monostable with reset
dip_part(dict(
    cid="74hc423", name="74HC423 dual retriggerable monostable multivibrator with reset", family="HC",
    label="CD74HC423", sub="TI CD74HC423 / CD74HC123", pdf="cd74hc423.pdf",
    used_for="pinout drawing and functional diagram (page 2), truth table (page 2), pulse width formula and trigger notes (page 1 text)",
    summary="Two one-shot timers with reset. Each output pulse width is set by an external resistor and capacitor, and a new trigger during the pulse extends it.",
    inside="Two monostable cores (MONO 1 and MONO 2), each with A and B trigger inputs, an active-LOW reset and Q and Q-bar outputs.",
    spec=[
        ("A1N", "1A (active LOW, trailing edge)", "in", "Trigger input A for monostable 1, active LOW (overbar). A falling edge triggers while 1B is HIGH and reset is HIGH."),
        ("B1", "1B (leading edge)", "in", "Trigger input B for monostable 1. A rising edge triggers while 1A is LOW."),
        ("R1N", "1R (active LOW reset)", "in", "Reset for monostable 1, active LOW. A LOW ends the output pulse."),
        ("Q1N", "1Q-bar", "out", "Inverted output 1."),
        ("Q2", "2Q", "out", "Output 2 (true)."),
        ("CX2", "2Cx", "an", "Timing capacitor 2, one end. The other end goes to 2RxCx."),
        ("RXCX2", "2RxCx", "an", "Timing node 2. Rx from here to VCC, Cx2 from here to 2Cx."),
        ("GND", "GND", "gnd", ""),
        ("A2N", "2A (active LOW, trailing edge)", "in", "Trigger input A for monostable 2, active LOW."),
        ("B2", "2B (leading edge)", "in", "Trigger input B for monostable 2."),
        ("R2N", "2R (active LOW reset)", "in", "Reset for monostable 2, active LOW."),
        ("Q2N", "2Q-bar", "out", "Inverted output 2."),
        ("Q1", "1Q", "out", "Output 1 (true)."),
        ("CX1", "1Cx", "an", "Timing capacitor 1, one end."),
        ("RXCX1", "1RxCx", "an", "Timing node 1. Rx from here to VCC, Cx1 from here to 1Cx."),
        ("VCC", "VCC", "vcc", ""),
    ],
    specs=[["Pulse width", "tW = 0.45 x Rx x Cx (datasheet)"], ["Rx", "Typically 5 kOhm minimum (datasheet)"],
           ["Retriggerable", "Yes (the 423 has no reset-triggering, unlike the 123)"]],
    gotchas=[
        "Unlike the 74HC123, the 74HC423 cannot be triggered by a reset pulse. Only the A and B inputs start a pulse.",
        "Monostable 1 triggers on a rising edge of 1B only while 1A is LOW. Tie the unused inputs HIGH or LOW (the datasheet says unused inputs must be tied, not left open).",
        "Timing parts are off-board: Rx from 1RxCx to VCC, Cx1 between 1Cx and 1RxCx. Use a non-polarised capacitor.",
    ],
    ties={"A1N": "L", "R1N": "H", "A2N": "H", "B2": "L", "R2N": "H"},
    used={"B1": "D2", "Q1": "D3"},
    title="Time a one-shot pulse", sketch_name="oneshot_hc423", sketch="""
// 74HC423 dual retriggerable monostable, monostable 1 used.
// 1B (pin 2) driven from D2 (rising edge triggers). 1A tied LOW, 1R tied HIGH (reset off).
// Rx = 100 kOhm from 1RxCx to 5 V, Cx = 1 uF film capacitor from 1Cx to 1RxCx.
// Expected pulse width: 0.45 x 100k x 1u = 45 ms. Output 1Q (pin 13) read on D3.

const int TRIG = 2;
const int Q1_PIN = 3;

void setup() {
  pinMode(TRIG, OUTPUT);
  digitalWrite(TRIG, LOW);
  pinMode(Q1_PIN, INPUT);
  Serial.begin(9600);
  Serial.println("expected pulse width 45 ms");
}

void loop() {
  digitalWrite(TRIG, LOW);
  delay(200);
  unsigned long t0 = micros();
  digitalWrite(TRIG, HIGH);                 // rising edge on 1B
  while (digitalRead(Q1_PIN) == LOW && micros() - t0 < 500000UL) {}
  unsigned long rise = micros();
  while (digitalRead(Q1_PIN) == HIGH && micros() - rise < 500000UL) {}
  unsigned long width = micros() - rise;
  Serial.print("1Q high time (ms): ");
  Serial.println(width / 1000.0);
}
""",
))

# ---------------------------------------------------------------- 74HC670 4x4 register file
dip_part(dict(
    cid="74hc670", name="74HC670 4x4 register file (16-bit, 3-state)", family="HC",
    label="CD74HC670", sub="TI CD74HC670", pdf="cd74hc670.pdf",
    used_for="pinout drawing (page 1), description of the write and read operations (page 1)",
    summary="Sixteen bits stored as four words of four bits. Separate write and read addresses let it write one word while reading another.",
    inside="Four 4-bit registers with a write decoder (WA0, WA1), a read multiplexer (RA0, RA1) and 3-state output buffers.",
    spec=[
        ("D1", "D1", "in", "Data input, bit 1 of the word being written."),
        ("D2", "D2", "in", "Data input, bit 2."),
        ("D3", "D3", "in", "Data input, bit 3."),
        ("RA1", "RA1", "in", "Read address bit 1 (selects which word appears on the outputs)."),
        ("RA0", "RA0", "in", "Read address bit 0."),
        ("Q3", "Q3", "out", "Output bit 3 of the addressed word (3-state; high impedance when RE is HIGH)."),
        ("Q2", "Q2", "out", "Output bit 2 of the addressed word."),
        ("GND", "GND", "gnd", ""),
        ("Q1", "Q1", "out", "Output bit 1 of the addressed word."),
        ("Q0", "Q0", "out", "Output bit 0 of the addressed word."),
        ("RE", "RE (read enable, active LOW)", "in", "Read enable, active LOW (overbar). LOW: the addressed word appears on Q0..Q3. HIGH: outputs are high impedance."),
        ("WE", "WE (write enable, active LOW)", "in", "Write enable, active LOW (overbar). While LOW, the word at WA0/WA1 follows D0..D3. HIGH: the stored word is kept and the write address and data are ignored."),
        ("WA1", "WA1", "in", "Write address bit 1."),
        ("WA0", "WA0", "in", "Write address bit 0."),
        ("D0", "D0", "in", "Data input, bit 0 (least significant)."),
        ("VCC", "VCC", "vcc", ""),
    ],
    specs=[["Organisation", "4 words x 4 bits"], ["Read", "Outputs enabled while RE is LOW"],
           ["Write", "Data stored while WE is LOW; hold WE HIGH otherwise"]],
    gotchas=[
        "The word is written while WE is LOW and kept after WE goes HIGH. Set the write address and data first, pulse WE LOW, then return it HIGH. Do not change the write address during the pulse.",
        "While WE is LOW the outputs follow the data being written (the datasheet says the register is transparent then). Read back only after WE returns HIGH.",
        "RE and WE are both active LOW. Tying RE LOW keeps the outputs enabled, so the read address alone chooses the word.",
    ],
    ties={"RE": "L"},
    used={"D0": "D2", "D1": "D3", "D2": "D4", "D3": "D5", "WA0": "D6", "WA1": "D7", "WE": "D8",
          "RA0": "D9", "RA1": "D10", "Q0": "A0", "Q1": "A1", "Q2": "A2", "Q3": "A3"},
    title="Write and read four words", sketch_name="regfile_hc670", sketch="""
// 74HC670 4x4 register file.
// Data D0..D3 on D2..D5 (D0 = bit 0). Write address WA0, WA1 on D6, D7. WE (active LOW) on D8.
// Read address RA0, RA1 on D9, D10. RE tied LOW (outputs always enabled). Read data Q0..Q3 on A0..A3.

const int D_PIN[4] = {2, 3, 4, 5};
const int WA_PIN[2] = {6, 7};
const int WE_PIN = 8;
const int RA_PIN[2] = {9, 10};
const int Q_PIN[4] = {A0, A1, A2, A3};

void writeWord(int addr, int nibble) {
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (nibble >> i) & 1);
  digitalWrite(WA_PIN[0], addr & 1);
  digitalWrite(WA_PIN[1], (addr >> 1) & 1);
  digitalWrite(WE_PIN, LOW);      // write strobe, active LOW
  delay(2);
  digitalWrite(WE_PIN, HIGH);     // keep the stored word
  delay(2);
}

int readWord(int addr) {
  digitalWrite(RA_PIN[0], addr & 1);
  digitalWrite(RA_PIN[1], (addr >> 1) & 1);
  delay(2);
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}

void setup() {
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 2; i++) {
    pinMode(WA_PIN[i], OUTPUT);
    pinMode(RA_PIN[i], OUTPUT);
  }
  pinMode(WE_PIN, OUTPUT);
  digitalWrite(WE_PIN, HIGH);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  const int values[4] = {3, 9, 14, 6};
  for (int a = 0; a < 4; a++) writeWord(a, values[a]);
  for (int a = 0; a < 4; a++) {
    int got = readWord(a);
    Serial.print("word ");
    Serial.print(a);
    Serial.print(" wrote ");
    Serial.print(values[a]);
    Serial.print(" read ");
    Serial.println(got);
  }
  Serial.println("---");
  delay(3000);
}
""",
))

# ---------------------------------------------------------------- 74HC646 octal bus transceiver and register
dip_part(dict(
    cid="74hc646", name="74HC646 octal bus transceiver and register, 3-state", family="HC",
    label="SN74HC646", sub="TI SN74HC646", pdf="sn74hc646.pdf",
    used_for="pinout drawing (page 1), description of the DIR, SAB and SBA controls (page 1), function table (page 2 text)",
    summary="Two 8-bit buses (A and B) with registers in both directions. A direction input and select inputs choose real-time or stored data.",
    inside="Eight A-bus and eight B-bus 3-state transceivers, two 8-bit D registers clocked on the rising edge, and select logic for real-time or stored data.",
    spec=[
        ("CLKAB", "CLKAB", "in", "Clock for the A-to-B register. Data on the A bus is stored on the LOW-to-HIGH transition."),
        ("SAB", "SAB", "in", "Select for the A-to-B path: real-time or stored data (see the function table). Not used in the real-time mode."),
        ("DIR", "DIR", "in", "Direction, used when OE is LOW. HIGH: A bus to B bus. LOW: B bus to A bus."),
        ("A1", "A1", "io", "A bus bit 1 (3-state)."),
        ("A2", "A2", "io", "A bus bit 2."),
        ("A3", "A3", "io", "A bus bit 3."),
        ("A4", "A4", "io", "A bus bit 4."),
        ("A5", "A5", "io", "A bus bit 5."),
        ("A6", "A6", "io", "A bus bit 6."),
        ("A7", "A7", "io", "A bus bit 7."),
        ("A8", "A8", "io", "A bus bit 8."),
        ("GND", "GND", "gnd", ""),
        ("B8", "B8", "io", "B bus bit 8."),
        ("B7", "B7", "io", "B bus bit 7."),
        ("B6", "B6", "io", "B bus bit 6."),
        ("B5", "B5", "io", "B bus bit 5."),
        ("B4", "B4", "io", "B bus bit 4."),
        ("B3", "B3", "io", "B bus bit 3."),
        ("B2", "B2", "io", "B bus bit 2."),
        ("B1", "B1", "io", "B bus bit 1."),
        ("OE", "OE (active LOW)", "in", "Output enable, active LOW. HIGH: both buses are high impedance."),
        ("SBA", "SBA", "in", "Select for the B-to-A path. LOW with OE LOW and DIR HIGH gives real-time A data on the B bus."),
        ("CLKBA", "CLKBA", "in", "Clock for the B-to-A register. Data on the B bus is stored on the LOW-to-HIGH transition."),
        ("VCC", "VCC", "vcc", ""),
    ],
    specs=[["Buses", "Two 8-bit, 3-state, bidirectional"], ["Registers", "Two D registers, rising-edge clocks"],
           ["Drive", "15 LSTTL loads on the bus outputs (datasheet)"]],
    gotchas=[
        "With DIR HIGH the A bus pins are inputs. A5 to A8 are not wired in the sketch. On a real board tie them to GND, because an input left floating will oscillate.",
        "DIR HIGH sends A to B. DIR LOW sends B to A, and only while OE is LOW. Setting OE HIGH disconnects both buses.",
        "The register clocks are not used in real-time mode. The sketch ties CLKAB, CLKBA, SAB and SBA LOW: SBA LOW selects real-time data, as in the datasheet function table.",
    ],
    ties={"OE": "L", "SAB": "L", "SBA": "L", "CLKAB": "L", "CLKBA": "L", "DIR": "H"},
    used={"A1": "D2", "A2": "D3", "A3": "D4", "A4": "D5", "B1": "A0", "B2": "A1", "B3": "A2", "B4": "A3"},
    title="Pass a nibble across the bus", sketch_name="bus_hc646", sketch="""
// 74HC646 octal bus transceiver, real-time A-to-B path.
// DIR tied HIGH (A to B), OE tied LOW (enabled), SAB, SBA and both clocks tied LOW (real-time mode).
// A1..A4 driven from D2..D5 (A1 is bit 0). B1..B4 read on A0..A3. A5..A8 are not wired here (tie them to GND on a real board).

const int A_PIN[4] = {2, 3, 4, 5};
const int B_PIN[4] = {A0, A1, A2, A3};

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(B_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 16; v++) {
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (v >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(B_PIN[i]) << i;
    Serial.print("sent ");
    Serial.print(v);
    Serial.print("  B bus read ");
    Serial.println(got);
    delay(500);
  }
  delay(2000);
}
""",
))

# ---------------------------------------------------------------- 74HCT157 quad 2-to-1 data selector
dip_part(dict(
    cid="74hct157", name="74HCT157 quad 2-to-1 data selector/multiplexer", family="HCT",
    label="SN74HCT157", sub="TI SN74HCT157", pdf="sn74hct157.pdf",
    used_for="pinout drawing (page 1), function table and logic diagram (page 2)",
    summary="Four 2-input multiplexers sharing one select line. A common strobe forces all four outputs LOW.",
    inside="Four 2-to-1 multiplexers with a shared select inverter and a shared active-LOW strobe.",
    spec=[
        ("SEL", "A/B (select, overbar on the datasheet)", "in", "Select input. LOW selects the A inputs, HIGH selects the B inputs (function table)."),
        ("1A", "1A", "in", "Channel 1, input A."),
        ("1B", "1B", "in", "Channel 1, input B."),
        ("1Y", "1Y", "out", "Channel 1 output. Follows the selected input while the strobe is LOW."),
        ("2A", "2A", "in", "Channel 2, input A."),
        ("2B", "2B", "in", "Channel 2, input B."),
        ("2Y", "2Y", "out", "Channel 2 output."),
        ("GND", "GND", "gnd", ""),
        ("3Y", "3Y", "out", "Channel 3 output."),
        ("3B", "3B", "in", "Channel 3, input B."),
        ("3A", "3A", "in", "Channel 3, input A."),
        ("4Y", "4Y", "out", "Channel 4 output."),
        ("4B", "4B", "in", "Channel 4, input B."),
        ("4A", "4A", "in", "Channel 4, input A."),
        ("G", "G (strobe, active LOW)", "in", "Strobe, active LOW (overbar). HIGH forces all four outputs LOW, whatever the select."),
        ("VCC", "VCC", "vcc", ""),
    ],
    specs=[["Channels", "4 x 2-to-1, one shared select and strobe"], ["Output drive", "Up to 15 LSTTL loads (datasheet)"]],
    gotchas=[
        "The select pin is labelled A/B with an overbar. Its function table says LOW picks A and HIGH picks B. The sketch uses that.",
        "Tie the strobe G LOW to enable the outputs. A HIGH forces every Y output LOW.",
        "Tie the unused inputs (2A, 2B, 3A, 3B, 4A, 4B) to a fixed level. The sketch ties them LOW.",
    ],
    ties={"G": "L", "2A": "L", "2B": "L", "3A": "L", "3B": "L", "4A": "L", "4B": "L"},
    used={"SEL": "D2", "1A": "D3", "1B": "D4", "1Y": "A0"},
    title="Pick A or B with the select pin", sketch_name="mux_hct157", sketch="""
// 74HCT157 quad 2-to-1 selector, channel 1 used.
// SEL (A/B) on D2 (LOW picks 1A, HIGH picks 1B). 1A on D3, 1B on D4, output 1Y read on A0.
// Strobe G tied LOW (enabled). Other channels' inputs tied LOW.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(A0, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    for (int a = 0; a < 2; a++) {
      for (int b = 0; b < 2; b++) {
        digitalWrite(2, sel);
        digitalWrite(3, a);
        digitalWrite(4, b);
        delay(5);
        int y = digitalRead(A0);
        Serial.print("SEL ");
        Serial.print(sel);
        Serial.print("  1A ");
        Serial.print(a);
        Serial.print("  1B ");
        Serial.print(b);
        Serial.print("  -> 1Y ");
        Serial.println(y);
        delay(200);
      }
    }
  }
  delay(2000);
}
""",
))
