"""Batch lvc_2: 74LVC logic in SOIC packages: 14-pin gates and buffers (SOIC-14, D), 16-pin 138 / 157 / 595
(SOIC-16, D) and 20-pin 244 / 245 / 541 / 573 / 574 (SOIC-20 wide, DW).
Pin numbers: the Pin Functions table of each TI SN74LVC datasheet (https://www.ti.com/lit/ds/symlink/<part>.pdf).
Supply: the Recommended Operating Conditions table. Unused gates: inputs tied to GND, OE pins to their disabled level.
"""
import re
from batch_lvc_1 import PARTS, make_part, pins_from_names, sk_gates, sk_gates1, _with_ids  # noqa: F401
from common import pin  # noqa: F401

PARTS2 = []
OUT_RE = re.compile(r"^(QH'|Q\d?|QA|QB|QC|QD|QE|QF|QG|QH|[1-6]?Y\d?)$")
V36 = (1.65, 3.6)


def add(cid, name, pdf, label, pkg, names, wires, sketch, summary, gotchas, title, vcc=V36,
        kinds=None, texts=None, extra=None, inside="", label_size=0.34, drop_specs=()):
    kinds = dict(kinds or {})
    for n in names:
        if n not in kinds and OUT_RE.match(n):
            kinds[n] = "out"
    pins = pins_from_names(names, kinds=kinds, texts=texts or {}, extra=extra or {})
    PARTS2.append(dict(
        cid=cid, name=name, pkg=pkg, pdf=pdf, label=label, label_size=label_size, vcc=vcc, logic_v=3.3,
        pins=pins, wires=wires, summary=summary,
        specs=[["Logic family", "LVC (low-voltage CMOS, inputs accept up to 5.5 V on this part)"]],
        gotchas=gotchas, inside=inside or "CMOS logic: push-pull outputs, high-impedance inputs.",
        sketch_name="test_" + cid, sketch=sketch, title=title,
        used_for="pin table (Pin Functions, package column for " + pkg + "), Recommended Operating Conditions (supply range), input voltage range",
        notes=""))


def ties(pins, level):
    return [(p, "GND_2", True) if level == "GND" else (p, "3V3", True) for p in pins]


def gate_wires(a, b, y, unused):
    w = [("VCC", "3V3"), ("GND", "GND_1")]
    if b is None:
        w += [(a, "D2"), (y, "D3")]
    else:
        w += [(a, "D2"), (b, "D3"), (y, "D4")]
    return w + ties(unused, "GND")


NAMES_00 = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"]
NAMES_02 = ["1Y", "1A", "1B", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4A", "4B", "4Y", "VCC"]
NAMES_04 = ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"]
NAMES_125 = ["1OE", "1A", "1Y", "2OE", "2A", "2Y", "GND", "3Y", "3A", "3OE", "4Y", "4A", "4OE", "VCC"]
UN_2IN = ["2A", "2B", "3A", "3B", "4A", "4B"]

# ---- 14-pin two-input gates (gate 1 wired; the other three gates' inputs tied low)
for cid, func, expr, pdf, label, names, label_note in [
    ("74lvc00", "NAND", "!(a && b)", "sn74lvc00a.pdf", "SN74LVC00A", NAMES_00, "NAND"),
    ("74lvc02", "NOR", "!(a || b)", "sn74lvc02a.pdf", "SN74LVC02A", NAMES_02, "NOR"),
    ("74lvc08", "AND", "a && b", "sn74lvc08a.pdf", "SN74LVC08A", NAMES_00, "AND"),
    ("74lvc32", "OR", "a || b", "sn74lvc32a.pdf", "SN74LVC32A", NAMES_00, "OR"),
    ("74lvc86", "XOR", "a ^ b", "sn74lvc86a.pdf", "SN74LVC86A", NAMES_00, "XOR"),
]:
    un = UN_2IN
    sk = sk_gates(f"SN74LVC {label_note} gate 1", "Gate 1 only: A on D2, B on D3, Y on D4.", expr, [(2, 3, 4)],
                  notes="The other three gates are tied off: their inputs are at GND.")
    add(cid, f"{label} quad 2-input {label_note} gate (SOIC-14, D)", pdf, label, "SOIC-14", names,
        gate_wires("1A", "1B", "1Y", un), sk,
        f"Four 2-input {label_note} gates in a 14-pin SOIC. This wiring tests gate 1.",
        ["Pin order: 1A 1, 1B 2, 1Y 3 for gate 1, GND 7, VCC 14. Gate 2 uses pins 4 to 6, gate 3 pins 8 to 10, gate 4 pins 11 to 13.",
         "Unused gate inputs are tied to GND. A floating CMOS input can draw extra current and oscillate."],
        f"SN74LVC {label_note} test", inside="Four 2-input CMOS gates.", label_size=0.3)

# ---- 14-pin inverters and Schmitt inverters
for cid, func, pdf, label, summ, gots, expr in [
    ("74lvc04", "hex inverter", "sn74lvc04a.pdf", "SN74LVC04A",
     "Six inverters in a 14-pin SOIC. This wiring tests gate 1: A on D2, Y on D3.",
     ["Pin order: 1A 1, 1Y 2, 2A 3, 2Y 4, 3A 5, 3Y 6, GND 7, 4Y 8, 4A 9, 5Y 10, 5A 11, 6Y 12, 6A 13, VCC 14.",
      "Unused inputs (2A, 3A, 4A, 5A, 6A) are tied to GND."], "!a"),
    ("74lvc14", "hex Schmitt-trigger inverter", "sn74lvc14a.pdf", "SN74LVC14A",
     "Six Schmitt-trigger inverters in a 14-pin SOIC. The hysteresis makes slow edges clean.",
     ["Same pin order as the 74LVC04: gate 1 is 1A 1 and 1Y 2, GND 7, VCC 14.",
      "The output is the inverse of the input. Hysteresis is not a delay; the output still follows the input."], "!a"),
]:
    un = ["2A", "3A", "4A", "5A", "6A"]
    sk = sk_gates1(f"SN74LVC{cid[-2:]} {func}", "Gate 1 only: A on D2, Y on D3.", expr, [(2, 3)],
                   notes="Unused inputs are tied to GND.")
    add(cid, f"{label} {func} (SOIC-14, D)", pdf, label, "SOIC-14", NAMES_04,
        [("VCC", "3V3"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3")] + ties(un, "GND"), sk, summ, gots,
        f"Test a {func}", inside="Six CMOS inverters.", label_size=0.3)

# ---- 14-pin buffers with 3-state outputs
for cid, pdf, label, active_low, title in [
    ("74lvc125", "sn74lvc125a.pdf", "SN74LVC125A", True, "Quad bus buffer, 3-state (OE active LOW)"),
    ("74lvc126", "sn74lvc126a.pdf", "SN74LVC126A", False, "Quad bus buffer, 3-state (OE active HIGH)"),
]:
    en = "GND_2" if active_low else "3V3"
    dis = "3V3" if active_low else "GND_2"
    en_txt = "LOW" if active_low else "HIGH"
    ties_list = [("2OE", dis, True), ("3OE", dis, True), ("4OE", dis, True), ("2A", "GND_2", True), ("3A", "GND_2", True), ("4A", "GND_2", True)]
    wires = [("VCC", "3V3"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3"), ("1OE", en, True)] + ties_list
    sk = sk_gates1(f"SN74LVC{cid[-3:]} buffer", f"Buffer 1 only: A on D2, Y on D3, OE tied {en_txt} (enabled).", "a", [(2, 3)],
                   notes=f"Unused buffers have OE tied to the disabled level ({dis.replace('_2', '')}).")
    texts = {"1OE": f"Output enable 1, active {'LOW' if active_low else 'HIGH'}. Tie it to {'GND' if active_low else 'VCC'} to enable buffer 1."}
    add(cid, f"{label} {title} (SOIC-14, D)", pdf, label, "SOIC-14", NAMES_125, wires, sk,
        f"Four buffers with 3-state outputs in a 14-pin SOIC. OE is active {'LOW' if active_low else 'HIGH'} for each buffer.",
        [f"OE is active {'LOW' if active_low else 'HIGH'} here: a {'HIGH' if active_low else 'LOW'} on OE puts that output in high impedance.",
         "Pin order: 1OE 1, 1A 2, 1Y 3, 2OE 4, 2A 5, 2Y 6, GND 7, 3Y 8, 3A 9, 3OE 10, 4Y 11, 4A 12, 4OE 13, VCC 14."],
        title, texts=texts, inside="Four 3-state buffer stages.", label_size=0.3)

# ---- 16-pin 138 decoder
NAMES_138 = ["A0", "A1", "A2", "G0", "G1", "G2", "Y7", "GND", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "Y0", "VCC"]
add("74lvc138", "SN74LVC138A 3-to-8 line decoder (SOIC-16, D)", "sn74lvc138a.pdf", "SN74LVC138A", "SOIC-16", NAMES_138,
    [("VCC", "3V3"), ("GND", "GND_1"), ("A0", "D2"), ("A1", "D3"), ("A2", "D4"), ("G0", "GND_2", True), ("G1", "GND_2", True), ("G2", "3V3", True),
     ("Y0", "D5"), ("Y1", "D6"), ("Y2", "D7"), ("Y3", "D8"), ("Y4", "D9"), ("Y5", "D10"), ("Y6", "D11"), ("Y7", "D12")],
    f'''// SN74LVC138A 3-to-8 decoder. Select A0..A2 on D2..D4 (A0 is D2), outputs Y0..Y7 on D5..D12.
// Strobes: G0 and G1 are active LOW and tied LOW; G2 is active HIGH and tied HIGH, so the decoder is enabled.
// A selected output goes LOW; all others stay HIGH.
const int A_PIN[3] = {{2, 3, 4}};
const int Y_PIN[8] = {{5, 6, 7, 8, 9, 10, 11, 12}};

void setup() {{
  Serial.begin(9600);
  for (int b = 0; b < 3; b++) pinMode(A_PIN[b], OUTPUT);
  for (int k = 0; k < 8; k++) pinMode(Y_PIN[k], INPUT);
}}

void loop() {{
  for (int sel = 0; sel < 8; sel++) {{
    for (int b = 0; b < 3; b++) digitalWrite(A_PIN[b], (sel >> b) & 1);
    delay(5);
    int lows = 0, which = -1;
    for (int k = 0; k < 8; k++) {{
      if (digitalRead(Y_PIN[k]) == LOW) {{ lows++; which = k; }}
    }}
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> Y"); Serial.print(which);
    Serial.println(lows == 1 && which == sel ? "  ok" : "  MISMATCH");
  }}
  delay(2000);
}}
''',
    "Eight-output decoder in a 16-pin SOIC. The selected output goes LOW.",
    ["The outputs are active LOW: the selected line is LOW and the other seven are HIGH.",
     "The strobes have mixed polarity: G0 and G1 are active LOW, G2 is active HIGH. Tie each one to its enable level."],
    "Decode a 3-bit number", texts={"G0": "Strobe G0, active LOW. Tie LOW to enable the decoder.", "G1": "Strobe G1, active LOW. Tie LOW to enable the decoder.", "G2": "Strobe G2, active HIGH. Tie HIGH to enable the decoder."},
    inside="Three-to-eight decoder with a 3-input enable.", label_size=0.3)

# ---- 16-pin 157 data selector
NAMES_157 = ["A/B", "1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3B", "3A", "4Y", "4B", "4A", "G", "VCC"]
add("74lvc157", "SN74LVC157A quad 2-to-1 data selector (SOIC-16, D)", "sn74lvc157a.pdf", "SN74LVC157A", "SOIC-16", NAMES_157,
    [("VCC", "3V3"), ("GND", "GND_1"), ("A/B", "D2"), ("1A", "D3"), ("1B", "D4"), ("1Y", "D5"), ("G", "GND_2", True),
     ("2A", "GND_2", True), ("2B", "GND_2", True), ("3A", "GND_2", True), ("3B", "GND_2", True), ("4A", "GND_2", True), ("4B", "GND_2", True)],
    f'''// SN74LVC157A quad 2-to-1 selector. Select (A/B, pin 1) on D2. Channel 1: input A on D3, input B on D4, output 1Y on D5.
// G (pin 15) is active LOW and tied LOW (enabled). The other three channels are tied off.
const int SEL_PIN = 2, A_PIN = 3, B_PIN = 4, Y_PIN = 5;

void setup() {{
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}}

void loop() {{
  for (int sel = 0; sel <= 1; sel++) {{
    for (int combo = 0; combo < 4; combo++) {{
      int a = (combo >> 1) & 1, b = combo & 1;
      digitalWrite(SEL_PIN, sel);
      digitalWrite(A_PIN, a);
      digitalWrite(B_PIN, b);
      delay(5);
      int y = digitalRead(Y_PIN);
      int expected = sel ? b : a;
      Serial.print("sel="); Serial.print(sel);
      Serial.print(" A="); Serial.print(a);
      Serial.print(" B="); Serial.print(b);
      Serial.print(" -> Y="); Serial.println(y == expected ? String(y) + " ok" : String(y) + " MISMATCH");
    }}
  }}
  delay(2000);
}}
''',
    "Quad 2-to-1 data selector. A/B picks input A (LOW) or B (HIGH); G must be LOW to enable it.",
    ["G is active LOW: a HIGH on G forces every output LOW regardless of the select.",
     "Pin 1 is the select (A/B), not a data input. Pin 2 is 1A and pin 3 is 1B."],
    "Pick one of two inputs", texts={"G": "Output strobe, active LOW. Tie LOW to enable the outputs."},
    inside="Four 2-to-1 multiplexers that share a select and a strobe.", label_size=0.3)

# ---- 16-pin 595 shift register
NAMES_595 = ["QB", "QC", "QD", "QE", "QF", "QG", "QH", "GND", "QH'", "SRCLR", "SRCLK", "RCLK", "OE", "SER", "QA", "VCC"]
add("74lvc595", "SN74LVC595A 8-bit shift register with output latches (SOIC-16, D)", "sn74lvc595a.pdf", "SN74LVC595A", "SOIC-16", NAMES_595,
    [("VCC", "3V3"), ("GND", "GND_1"), ("SER", "D2"), ("SRCLK", "D3"), ("RCLK", "D4"), ("SRCLR", "3V3", True), ("OE", "GND_2", True),
     ("QA", "D5"), ("QB", "D6"), ("QC", "D7"), ("QD", "D8"), ("QE", "D9"), ("QF", "D10"), ("QG", "D11"), ("QH", "D12")],
    f'''// SN74LVC595A: serial data on SER (D2), shift clock SRCLK (D3), latch clock RCLK (D4). SRCLR tied HIGH (not cleared),
// OE tied LOW (outputs on). Outputs QA..QH on D5..D12; bit 0 is QA.
const int SER = 2, SRCLK = 3, RCLK = 4;
const int Q_PIN[8] = {{5, 6, 7, 8, 9, 10, 11, 12}};

void shiftByte(byte v) {{
  for (int i = 7; i >= 0; i--) {{            // most significant bit goes in first
    digitalWrite(SER, (v >> i) & 1);
    digitalWrite(SRCLK, HIGH);
    digitalWrite(SRCLK, LOW);
  }}
  digitalWrite(RCLK, HIGH);                  // copy the shift register to the outputs
  digitalWrite(RCLK, LOW);
}}

void setup() {{
  pinMode(SER, OUTPUT);
  pinMode(SRCLK, OUTPUT);
  pinMode(RCLK, OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}}

void loop() {{
  byte patterns[3] = {{0xA5, 0x0F, 0x80}};
  for (int p = 0; p < 3; p++) {{
    shiftByte(patterns[p]);
    delay(5);
    byte readback = 0;
    for (int i = 0; i < 8; i++) {{
      if (digitalRead(Q_PIN[i]) == HIGH) readback |= (1 << i);
    }}
    Serial.print("sent 0x"); Serial.print(patterns[p], HEX);
    Serial.print("  read 0x"); Serial.println(readback, HEX);
  }}
  delay(2000);
}}
''',
    "Eight-bit serial-in, parallel-out shift register with a latch. SER is read on each SRCLK rising edge.",
    ["The datasheet lists its supply minimum as 1.1 V in the Recommended Operating Conditions; this model uses the 1.65 V minimum of the rest of the LVC family.",
     "QH' (pin 9) is the serial output for daisy chaining; it is not one of the eight parallel outputs. Leave it open here."],
    "Shift a byte out", texts={"SRCLR": "Shift register clear, active LOW. Tie HIGH to keep the register.", "OE": "Output enable, active LOW. Tie LOW to enable the outputs.", "QH'": "Serial output for daisy chaining. Not a parallel output."},
    vcc=(1.1, 3.6), inside="Eight-bit shift register with a storage latch and 3-state outputs.", label_size=0.3)

# ---- 20-pin octal parts (SOIC-20 wide, DW)
NAMES_244 = ["1OE", "1A1", "2Y4", "1A2", "2Y3", "1A3", "2Y2", "1A4", "2Y1", "GND", "2A1", "1Y4", "2A2", "1Y3", "2A3", "1Y2", "2A4", "1Y1", "2OE", "VCC"]
add("74lvc244", "SN74LVC244A octal buffer, 3-state (SOIC-20 wide, DW)", "sn74lvc244a.pdf", "SN74LVC244A", "SOIC-20W", NAMES_244,
    [("VCC", "3V3"), ("GND", "GND_1"), ("1OE", "GND_2", True), ("2OE", "3V3", True),
     ("1A1", "D2"), ("1A2", "D3"), ("1A3", "D4"), ("1A4", "D5"), ("1Y1", "D6"), ("1Y2", "D7"), ("1Y3", "D8"), ("1Y4", "D9")] + ties(["2A1", "2A2", "2A3", "2A4"], "GND"),
    sk_gates1("SN74LVC244A buffer bank 1", "Four buffers of bank 1: A on D2..D5, Y on D6..D9. OE 1 tied LOW (enabled); bank 2 is disabled (2OE HIGH).",
              "a", [(2, 6), (3, 7), (4, 8), (5, 9)], notes="Bank 2 is disabled: 2OE is HIGH and its inputs are at GND."),
    "Octal buffer in a 20-pin SOIC. Two banks of four buffers with separate active-LOW output enables.",
    ["Pin order is not in bank order: 1A1 is pin 2, 1A2 is pin 4, 1Y1 is pin 18, 1Y4 is pin 12. Read the pin number, not the bank.",
     "1OE and 2OE are active LOW: a HIGH disables the outputs of that bank."],
    "Buffer four signals", texts={"1OE": "Output enable for bank 1, active LOW.", "2OE": "Output enable for bank 2, active LOW."},
    inside="Eight non-inverting buffers in two 3-state banks of four.", label_size=0.34)

NAMES_245 = ["DIR", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND", "B8", "B7", "B6", "B5", "B4", "B3", "B2", "B1", "OE", "VCC"]
io = {n: {"drives": "vcc"} for n in NAMES_245 if n[0] in "AB" and n[1:].isdigit()}
add("74lvc245", "SN74LVC245A octal bus transceiver, 3-state (SOIC-20 wide, DW)", "sn74lvc245a.pdf", "SN74LVC245A", "SOIC-20W", NAMES_245,
    [("VCC", "3V3"), ("GND", "GND_1"), ("DIR", "GND_2", True), ("OE", "GND_2", True),
     ("B1", "D2"), ("B2", "D3"), ("B3", "D4"), ("B4", "D5"), ("A1", "D6"), ("A2", "D7"), ("A3", "D8"), ("A4", "D9")],
    sk_gates1("SN74LVC245A transceiver, B to A", "DIR LOW sends B to A. B1..B4 are driven from D2..D5; A1..A4 are read on D6..D9. OE is tied LOW (enabled).",
              "a", [(2, 6), (3, 7), (4, 8), (5, 9)], notes="Channels 5 to 8 are not wired; their pins are left open."),
    "Octal bus transceiver in a 20-pin SOIC. DIR sets the direction for all eight bits.",
    ["DIR LOW: B drives A. DIR HIGH: A drives B. The direction applies to all eight channels.",
     "Channels 5 to 8 are not wired in this example. Do not leave an I/O pin floating in a real circuit; add a pull-up or pull-down."],
    "Send a byte B to A", kinds=None, extra=io,
    texts={"DIR": "Direction. LOW: B to A. HIGH: A to B.", "OE": "Output enable, active LOW. Tie LOW to enable the transceiver."},
    inside="Eight bidirectional buffers with a shared direction input.", label_size=0.34)

NAMES_541 = ["OE1", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND", "Y8", "Y7", "Y6", "Y5", "Y4", "Y3", "Y2", "Y1", "OE2", "VCC"]
add("74lvc541", "SN74LVC541A octal buffer/line driver, 3-state (SOIC-20 wide, DW)", "sn74lvc541a.pdf", "SN74LVC541A", "SOIC-20W", NAMES_541,
    [("VCC", "3V3"), ("GND", "GND_1"), ("OE1", "GND_2", True), ("OE2", "GND_2", True),
     ("A1", "D2"), ("A2", "D3"), ("A3", "D4"), ("A4", "D5"), ("Y1", "D6"), ("Y2", "D7"), ("Y3", "D8"), ("Y4", "D9")] + ties(["A5", "A6", "A7", "A8"], "GND"),
    sk_gates1("SN74LVC541A buffer, four channels", "A1..A4 on D2..D5 drive Y1..Y4 on D6..D9. Both OE pins are tied LOW (enabled).",
              "a", [(2, 6), (3, 7), (4, 8), (5, 9)], notes="Channels 5 to 8 have their inputs tied to GND."),
    "Octal buffer for line driving, in a 20-pin SOIC. Output-enable pins are active LOW.",
    ["The outputs are not in input order: Y1 is pin 18 and Y8 is pin 11. Read the pin number.",
     "OE1 and OE2 are both active LOW; each one controls four channels."],
    "Buffer four lines", texts={"OE1": "Output enable 1, active LOW (channels 1 to 4).", "OE2": "Output enable 2, active LOW (channels 5 to 8)."},
    inside="Eight non-inverting buffers in two 3-state banks of four.", label_size=0.34)

NAMES_573 = ["OE", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "GND", "LE", "Q8", "Q7", "Q6", "Q5", "Q4", "Q3", "Q2", "Q1", "VCC"]
add("74lvc573", "SN74LVC573A octal transparent D latch, 3-state (SOIC-20 wide, DW)", "sn74lvc573a.pdf", "SN74LVC573A", "SOIC-20W", NAMES_573,
    [("VCC", "3V3"), ("GND", "GND_1"), ("OE", "GND_2", True), ("LE", "D2"),
     ("D1", "D3"), ("D2", "D4"), ("D3", "D5"), ("D4", "D6"), ("Q1", "D7"), ("Q2", "D8"), ("Q3", "D9"), ("Q4", "D10")] + ties(["D5", "D6", "D7", "D8"], "GND"),
    f'''// SN74LVC573A octal transparent latch. LE on D2 (HIGH = transparent). D1..D4 on D3..D6, Q1..Q4 read on D7..D10.
// OE tied LOW (outputs on). While LE is HIGH the outputs follow D; when LE goes LOW they hold the last value.
const int LE = 2;
const int D_PIN[4] = {{3, 4, 5, 6}};
const int Q_PIN[4] = {{7, 8, 9, 10}};

void writeBits(int v) {{
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (v >> i) & 1);
}}

int readBits() {{
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}}

void setup() {{
  pinMode(LE, OUTPUT);
  for (int i = 0; i < 4; i++) {{ pinMode(D_PIN[i], OUTPUT); pinMode(Q_PIN[i], INPUT); }}
  digitalWrite(LE, LOW);
  Serial.begin(9600);
}}

void loop() {{
  int tests[4] = {{0, 5, 10, 15}};
  for (int t = 0; t < 4; t++) {{
    int v = tests[t];
    digitalWrite(LE, HIGH);            // transparent: Q follows D
    writeBits(v);
    delay(5);
    int followed = readBits();
    digitalWrite(LE, LOW);             // latched: Q holds v
    writeBits(~v & 15);                // change D while latched
    delay(5);
    int held = readBits();
    Serial.print("D="); Serial.print(v);
    Serial.print(" transparent Q="); Serial.print(followed);
    Serial.print(" latched Q="); Serial.println(held);
  }}
  delay(2000);
}}
''',
    "Octal transparent latch in a 20-pin SOIC. While LE is HIGH the outputs follow the inputs; when LE goes LOW they hold.",
    ["LE HIGH is transparent and LE LOW holds the value. The datasheet's function table uses the LE level, not an edge.",
     "Pin 11 is LE and pin 1 is OE. Data outputs run from pin 19 (Q1) down to pin 12 (Q8)."],
    "Latch four bits", texts={"OE": "Output enable, active LOW. Tie LOW to enable outputs.", "LE": "Latch enable. HIGH: transparent. LOW: holds the value."},
    inside="Eight D latches with a common enable and 3-state outputs.", label_size=0.34)

NAMES_574 = ["OE", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "GND", "CLK", "Q8", "Q7", "Q6", "Q5", "Q4", "Q3", "Q2", "Q1", "VCC"]
add("74lvc574", "SN74LVC574A octal D flip-flop, 3-state (SOIC-20 wide, DW)", "sn74lvc574a.pdf", "SN74LVC574A", "SOIC-20W", NAMES_574,
    [("VCC", "3V3"), ("GND", "GND_1"), ("OE", "GND_2", True), ("CLK", "D2"),
     ("D1", "D3"), ("D2", "D4"), ("D3", "D5"), ("D4", "D6"), ("Q1", "D7"), ("Q2", "D8"), ("Q3", "D9"), ("Q4", "D10")] + ties(["D5", "D6", "D7", "D8"], "GND"),
    f'''// SN74LVC574A octal D flip-flop. CLK on D2 (rising edge captures D). D1..D4 on D3..D6, Q1..Q4 read on D7..D10.
// OE tied LOW (outputs on).
const int CLK = 2;
const int D_PIN[4] = {{3, 4, 5, 6}};
const int Q_PIN[4] = {{7, 8, 9, 10}};

void writeBits(int v) {{
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (v >> i) & 1);
}}

int readBits() {{
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}}

void setup() {{
  pinMode(CLK, OUTPUT);
  for (int i = 0; i < 4; i++) {{ pinMode(D_PIN[i], OUTPUT); pinMode(Q_PIN[i], INPUT); }}
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}}

void loop() {{
  int values[4] = {{3, 9, 12, 6}};
  for (int t = 0; t < 4; t++) {{
    writeBits(values[t]);
    digitalWrite(CLK, HIGH);           // rising edge stores D
    delay(2);
    digitalWrite(CLK, LOW);
    delay(2);
    Serial.print("stored "); Serial.print(values[t]);
    Serial.print(" read "); Serial.println(readBits());
  }}
  delay(2000);
}}
''',
    "Octal D flip-flop with 3-state outputs in a 20-pin SOIC. On each rising edge of CLK the eight Q outputs take the D inputs.",
    ["Supply: the SN54 column of this datasheet lists 2 V to 3.6 V and no lower value is printed for the SN74 part, so this model uses 2 V to 3.6 V.",
     "The clock is edge triggered (LOW to HIGH). A level on D does nothing until the edge."],
    "Store four bits on the clock", texts={"OE": "Output enable, active LOW. Tie LOW to enable the outputs.", "CLK": "Clock. Stores D on the rising edge."},
    vcc=(2.0, 3.6), inside="Eight D flip-flops sharing a clock, with 3-state outputs.", label_size=0.34)


# ------------------------------------------------------------------ emit
if __name__ == "__main__":
    for c in PARTS2:
        make_part(c)
    print("emitted", len(PARTS2))
