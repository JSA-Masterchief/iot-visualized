"""Batch chips_12 (chips4): 74HC/HCT logic, an op amp, a MOSFET driver and an I2C EEPROM.
Pin numbers come from the TI "Pin Configuration and Functions" drawings and tables (rendered and read where the
text layer did not give the numbers), from the Microchip TC4420 pin diagram and from the Atmel AT24C01A/02/04/08A/16A
pin table. Geometry: KiCad DIP footprints via dip_build."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
MCHP = "https://ww1.microchip.com/downloads/en/DeviceDoc/"


def P(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def IN(pid, n, name, text):
    return P(pid, n, "sig_in", name, text)


def OUT(pid, n, name, text):
    return P(pid, n, "sig_out", name, text, drives_v="vcc")


def IO(pid, n, name, text):
    return P(pid, n, "io", name, text)


def AN(pid, n, name, text):
    return P(pid, n, "analog", name, text)


def VCC(n, lo, hi):
    return P("VCC", n, "power", "VCC", "Positive supply. Put a 100 nF capacitor between this pin and GND, close to the chip.",
             accepts=[lo, hi])


def GND(n, pid="GND"):
    return P(pid, n, "gnd", "GND", "Ground (0 V).")


def NC(n):
    return P(f"NC_{n}", n, "nc", "NC", "No internal connection. Leave it open.")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",), logic_v=5.0, extra_notes="", libs=(), fqbn="arduino:avr:uno"):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet. {extra_notes}").strip(),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), logic_v=logic_v)
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


# ------------------------------------------------------------------ 74HC151 (8-to-1 multiplexer)
dip_part("74hc151", "74HC151 8-to-1 data selector",
         "Picks one of eight data inputs (D0 to D7) with three select lines (C, B, A) and sends it to Y. W is the inverted copy.",
         [IN("D3", 1, "D3", "Data input 3."),
          IN("D2", 2, "D2", "Data input 2."),
          IN("D1", 3, "D1", "Data input 1."),
          IN("D0", 4, "D0", "Data input 0."),
          OUT("Y", 5, "Y", "Output: the selected data input, true polarity."),
          OUT("W", 6, "W (bar)", "Inverted output: the complement of Y."),
          IN("G", 7, "G (bar)", "Enable, active LOW. HIGH forces Y LOW and W HIGH."),
          GND(8),
          IN("C", 9, "C", "Select input, weight 4 (the most significant select bit)."),
          IN("B", 10, "B", "Select input, weight 2."),
          IN("A", 11, "A", "Select input, weight 1 (the least significant select bit)."),
          IN("D7", 12, "D7", "Data input 7."),
          IN("D6", 13, "D6", "Data input 6."),
          IN("D5", 14, "D5", "Data input 5."),
          IN("D4", 15, "D4", "Data input 4."),
          VCC(16, 2.0, 6.0)],
         "74HC151", "TI SN74HC151",
         "An 8-input multiplexer. Three select pins choose which of the eight data inputs reaches the output Y.",
         [["Supply", "2 V to 6 V (HC family, datasheet features)"],
          ["Inputs", "8 data (D0 to D7), 3 select (A, B, C), 1 enable (G, active LOW)"],
          ["Outputs", "Y and its inverse W"],
          ["Package", "DIP-16"]],
         ["Tie G LOW to enable the mux. A floating G makes the output unpredictable.",
          "Y follows the selected input but there is a delay after each select change. Do not read it on the same instant as the select pins change.",
          "Unused data inputs must be tied HIGH or LOW. A floating input can cause a wrong level on Y when it is selected."],
         S("TI SN74HC151 datasheet (PDF, SCLS110)", TI + "sn74hc151.pdf",
           "pin configuration (16-pin top view, drawing read as image), enable and select roles, supply range 2 V to 6 V"),
         "Read the mux", "mux_74hc151", """
// 74HC151: the data inputs are tied to a fixed pattern (D1, D2, D5, D7 HIGH; D0, D3, D4, D6 LOW).
// The sketch walks the select lines 0..7 and reads Y. Expected: 0 1 1 0 0 1 0 1.
// Wiring: A (11) <- D2, B (10) <- D3, C (9) <- D4, Y (5) -> D5, G (7) -> GND (enabled), VCC (16) -> 5V, GND (8) -> GND.

const int SEL_PIN[3] = {2, 3, 4};   // A (bit 0), B (bit 1), C (bit 2)
const int Y_PIN = 5;

void setup() {
  for (int i = 0; i < 3; i++) pinMode(SEL_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 8; sel++) {
    for (int b = 0; b < 3; b++) {
      digitalWrite(SEL_PIN[b], (sel >> b) & 1 ? HIGH : LOW);
    }
    delay(5);
    Serial.print("select ");
    Serial.print(sel);
    Serial.print(" -> Y = ");
    Serial.println(digitalRead(Y_PIN));
    delay(800);
  }
  delay(2000);
}
""", wiring=[W("A", "D2"), W("B", "D3"), W("C", "D4"), W("Y", "D5"), W("G", "GND_1", tie=True),
             W("D0", "GND_1", tie=True), W("D1", "5V", tie=True), W("D2", "5V", tie=True),
             W("D3", "GND_1", tie=True), W("D4", "GND_1", tie=True), W("D5", "5V", tie=True),
             W("D6", "GND_1", tie=True), W("D7", "5V", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC4514 (4-to-16 decoder with latches)
dip_part("74hc4514", "74HC4514 4-to-16 line decoder with input latches",
         "Decodes a 4-bit address into one of sixteen outputs. The selected output goes HIGH while the enable pin E is LOW. A latch enable holds the address.",
         [IN("LE", 1, "LE", "Latch enable. HIGH: the outputs follow the address inputs. LOW: the address is held at its last value (datasheet)."),
          IN("A0", 2, "A0", "Address bit 0 (weight 1)."),
          IN("A1", 3, "A1", "Address bit 1 (weight 2)."),
          OUT("Y7", 4, "Y7", "Output 7."),
          OUT("Y6", 5, "Y6", "Output 6."),
          OUT("Y5", 6, "Y5", "Output 5."),
          OUT("Y4", 7, "Y4", "Output 4."),
          OUT("Y3", 8, "Y3", "Output 3."),
          OUT("Y1", 9, "Y1", "Output 1."),
          OUT("Y2", 10, "Y2", "Output 2."),
          OUT("Y0", 11, "Y0", "Output 0."),
          GND(12),
          OUT("Y13", 13, "Y13", "Output 13."),
          OUT("Y12", 14, "Y12", "Output 12."),
          OUT("Y15", 15, "Y15", "Output 15."),
          OUT("Y14", 16, "Y14", "Output 14."),
          OUT("Y9", 17, "Y9", "Output 9."),
          OUT("Y8", 18, "Y8", "Output 8."),
          OUT("Y11", 19, "Y11", "Output 11."),
          OUT("Y10", 20, "Y10", "Output 10."),
          IN("A2", 21, "A2", "Address bit 2 (weight 4)."),
          IN("A3", 22, "A3", "Address bit 3 (weight 8)."),
          IN("E", 23, "E (bar)", "Enable, active LOW. The selected output is HIGH only while E is LOW. HIGH turns all outputs off."),
          VCC(24, 2.0, 6.0)],
         "74HC4514", "TI CD74HC4514",
         "A 4-to-16 decoder with an address latch. The output chosen by the four address bits goes HIGH while the enable is LOW.",
         [["Supply", "2 V to 6 V (HC family, datasheet features)"],
          ["Outputs", "16, active HIGH when selected, all LOW otherwise"],
          ["Package", "DIP-24"]],
         ["The enable E is active LOW. Tie it LOW to decode, or drive it as a chip-select when you cascade parts.",
          "The 74HC4515 is the same chip with active-LOW outputs. Check the part number before you wire it.",
          "With the latch enable LOW the outputs hold their last state, so a changing address does nothing until LE goes HIGH again."],
         S("TI CD74HC4514 datasheet (PDF, SCHS280)", TI + "cd74hc4514.pdf",
           "pinout (24-pin top view, read from the drawing), truth behaviour of LE and E (description text), 2 V to 6 V range"),
         "Show the selected output", "decode_74hc4514", """
// 74HC4514: step the address 0..15 and print which of outputs Y0..Y3 is HIGH.
// Y4..Y15 are not wired here. Expected: only the output whose number equals the address goes HIGH.
// Wiring: LE (1) -> 5V (transparent), A0 (2) <- D2, A1 (3) <- D3, A2 (21) <- D4, A3 (22) <- D5,
//         E (23) -> GND (enabled), Y0 (11) -> D6, Y1 (9) -> D7, Y2 (10) -> D8, Y3 (8) -> D9,
//         VCC (24) -> 5V, GND (12) -> GND.

const int ADDR_PIN[4] = {2, 3, 4, 5};   // A0 .. A3
const int OUT_PIN[4] = {6, 7, 8, 9};    // Y0 .. Y3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(ADDR_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int addr = 0; addr < 16; addr++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(ADDR_PIN[b], (addr >> b) & 1 ? HIGH : LOW);
    }
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(": Y0..Y3 = ");
    for (int o = 0; o < 4; o++) {
      Serial.print(digitalRead(OUT_PIN[o]));
    }
    Serial.println();
    delay(500);
  }
  delay(2000);
}
""", wiring=[W("LE", "5V", tie=True), W("A0", "D2"), W("A1", "D3"), W("A2", "D4"), W("A3", "D5"),
             W("E", "GND_1", tie=True), W("Y0", "D6"), W("Y1", "D7"), W("Y2", "D8"), W("Y3", "D9"),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC4075 (triple 3-input OR)
dip_part("74hc4075", "74HC4075 triple 3-input OR gate",
         "Three OR gates with three inputs each. Each output is HIGH when any of its three inputs is HIGH.",
         [IN("2A", 1, "2A", "Gate 2, input A."),
          IN("2B", 2, "2B", "Gate 2, input B."),
          IN("1A", 3, "1A", "Gate 1, input A."),
          IN("1B", 4, "1B", "Gate 1, input B."),
          IN("1C", 5, "1C", "Gate 1, input C."),
          OUT("1Y", 6, "1Y", "Gate 1 output: HIGH if 1A, 1B or 1C is HIGH."),
          GND(7),
          IN("2C", 8, "2C", "Gate 2, input C."),
          OUT("2Y", 9, "2Y", "Gate 2 output: HIGH if 2A, 2B or 2C is HIGH."),
          OUT("3Y", 10, "3Y", "Gate 3 output: HIGH if 3A, 3B or 3C is HIGH."),
          IN("3A", 11, "3A", "Gate 3, input A."),
          IN("3B", 12, "3B", "Gate 3, input B."),
          IN("3C", 13, "3C", "Gate 3, input C."),
          VCC(14, 2.0, 6.0)],
         "74HC4075", "TI CD74HC4075",
         "Three 3-input OR gates in one 14-pin package. Each output is HIGH when any one of its three inputs is HIGH.",
         [["Supply", "2 V to 6 V (HC family, datasheet features)"],
          ["Gates", "3 x OR, 3 inputs each"],
          ["Package", "DIP-14"]],
         ["Unused inputs must be tied LOW (for an OR gate, a HIGH tie forces the output HIGH). Never leave one floating.",
          "The 74HC4075 is an OR gate: its output is HIGH when any input is HIGH. Check the part number on the chip before you wire a NOR or AND design.",
          "Outputs can drive a few gate inputs. Use a buffer for LEDs or relays."],
         S("TI CD74HC4075 datasheet (PDF, SCHS210)", TI + "cd74hc4075.pdf",
           "pin functions table (inputs and outputs of the three gates, GND 7, VCC 14), 2 V to 6 V range"),
         "Test the OR gate", "or_74hc4075", """
// 74HC4075: gate 1 is tested with its inputs 1A, 1B, 1C driven by D2, D3, D4; the output 1Y goes to D5.
// Expected: 1Y is HIGH whenever any of the three inputs is HIGH.
// Wiring: 1A (3) <- D2, 1B (4) <- D3, 1C (5) <- D4, 1Y (6) -> D5, the other inputs tied to GND,
//         VCC (14) -> 5V, GND (7) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int pattern = 0; pattern < 8; pattern++) {
    digitalWrite(2, (pattern >> 0) & 1);
    digitalWrite(3, (pattern >> 1) & 1);
    digitalWrite(4, (pattern >> 2) & 1);
    delay(5);
    Serial.print("inputs ");
    Serial.print(pattern & 1);
    Serial.print((pattern >> 1) & 1);
    Serial.print((pattern >> 2) & 1);
    Serial.print(" -> 1Y = ");
    Serial.println(digitalRead(5));
    delay(800);
  }
  delay(2000);
}
""", wiring=[W("1A", "D2"), W("1B", "D3"), W("1C", "D4"), W("1Y", "D5"),
             W("2A", "GND_1", tie=True), W("2B", "GND_1", tie=True), W("2C", "GND_1", tie=True),
             W("3A", "GND_1", tie=True), W("3B", "GND_1", tie=True), W("3C", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HCT04 (hex inverter, TTL-level inputs)
dip_part("74hct04", "74HCT04 hex inverter",
         "Six inverters in one package. The HCT version has TTL-compatible inputs, so it accepts 3.3 V logic when run from 5 V.",
         [IN("1A", 1, "1A", "Inverter 1 input."),
          OUT("1Y", 2, "1Y", "Inverter 1 output: NOT 1A."),
          IN("2A", 3, "2A", "Inverter 2 input."),
          OUT("2Y", 4, "2Y", "Inverter 2 output: NOT 2A."),
          IN("3A", 5, "3A", "Inverter 3 input. Tie it when unused."),
          OUT("3Y", 6, "3Y", "Inverter 3 output: NOT 3A."),
          GND(7),
          OUT("4Y", 8, "4Y", "Inverter 4 output: NOT 4A."),
          IN("4A", 9, "4A", "Inverter 4 input."),
          OUT("5Y", 10, "5Y", "Inverter 5 output: NOT 5A."),
          IN("5A", 11, "5A", "Inverter 5 input."),
          OUT("6Y", 12, "6Y", "Inverter 6 output: NOT 6A."),
          IN("6A", 13, "6A", "Inverter 6 input."),
          VCC(14, 4.5, 5.5)],
         "74HCT04", "TI SN74HCT04",
         "Six inverters in one package, with TTL-compatible inputs. Run it from 5 V (4.5 V to 5.5 V).",
         [["Supply", "4.5 V to 5.5 V (HCT family, datasheet)"],
          ["Gates", "6 inverters"],
          ["Package", "DIP-14"]],
         ["Unused inputs must be tied (to GND or VCC). A floating CMOS input oscillates and wastes current.",
          "The supply range is 4.5 V to 5.5 V. Do not run it from 3.3 V: the HCT part is specified for 5 V.",
          "The 74HCT04 is an inverter. The 74HC04 in this library is the HC version with 2 V to 6 V."],
         S("TI SN74HCT04 datasheet (PDF, SCLS042F)", TI + "sn74hct04.pdf",
           "pin configuration (14-pin top view, read from the drawing), recommended VCC 4.5 V to 5.5 V"),
         "Invert two signals", "invert_74hct04", """
// 74HCT04: two of the six inverters. Input 1A (pin 1) <- D2, output 1Y (pin 2) -> D3.
// Input 2A (pin 3) <- D4, output 2Y (pin 4) -> D5. The unused inputs are tied LOW.
// Wiring: 1A (1) <- D2, 1Y (2) -> D3, 2A (3) <- D4, 2Y (4) -> D5, 3A, 4A, 5A, 6A -> GND,
//         VCC (14) -> 5V, GND (7) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    digitalWrite(4, !level);
    delay(10);
    Serial.print("1A = ");
    Serial.print(level);
    Serial.print(" -> 1Y = ");
    Serial.print(digitalRead(3));
    Serial.print("   2A = ");
    Serial.print(!level);
    Serial.print(" -> 2Y = ");
    Serial.println(digitalRead(5));
    delay(1000);
  }
}
""", wiring=[W("1A", "D2"), W("1Y", "D3"), W("2A", "D4"), W("2Y", "D5"),
             W("3A", "GND_1", tie=True), W("4A", "GND_1", tie=True), W("5A", "GND_1", tie=True),
             W("6A", "GND_1", tie=True), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC367 (hex buffer, 3-state, two enables)
dip_part("74hc367", "74HC367 hex buffer with 3-state outputs",
         "Six buffers in one package with 3-state outputs. Two active-LOW enables: 1OE controls four buffers, 2OE controls two.",
         [IN("1OE", 1, "1OE (bar)", "Output enable for buffers 1 to 4, active LOW. HIGH puts their outputs in high impedance."),
          IN("1A1", 2, "1A1", "Input of buffer 1."),
          OUT("1Y1", 3, "1Y1", "Output of buffer 1 (3-state)."),
          IN("1A2", 4, "1A2", "Input of buffer 2."),
          OUT("1Y2", 5, "1Y2", "Output of buffer 2 (3-state)."),
          IN("1A3", 6, "1A3", "Input of buffer 3."),
          OUT("1Y3", 7, "1Y3", "Output of buffer 3 (3-state)."),
          GND(8),
          OUT("1Y4", 9, "1Y4", "Output of buffer 4 (3-state)."),
          IN("1A4", 10, "1A4", "Input of buffer 4."),
          OUT("2Y1", 11, "2Y1", "Output of buffer 5 (3-state)."),
          IN("2A1", 12, "2A1", "Input of buffer 5."),
          OUT("2Y2", 13, "2Y2", "Output of buffer 6 (3-state)."),
          IN("2A2", 14, "2A2", "Input of buffer 6."),
          IN("2OE", 15, "2OE (bar)", "Output enable for buffers 5 and 6, active LOW."),
          VCC(16, 2.0, 6.0)],
         "74HC367", "TI SN74HC367",
         "Six non-inverting buffers with 3-state outputs. Two active-LOW enables let several chips share one bus.",
         [["Supply", "2 V to 6 V (HC family, datasheet features)"],
          ["Buffers", "6 non-inverting, 3-state"],
          ["Enables", "1OE for buffers 1 to 4, 2OE for buffers 5 and 6, both active LOW"],
          ["Package", "DIP-16"]],
         ["A disabled 3-state output is high impedance, not HIGH or LOW. Tie the enable of an unused group HIGH so nothing drives the bus by accident.",
          "Two chips driving one bus must never be enabled together, or the outputs fight each other.",
          "This is a buffer, not an inverter: Y follows A. The 74HC04 is the inverting part."],
         S("TI SN74HC367 datasheet (PDF, SCLS309E)", TI + "sn74hc367.pdf",
           "pin configuration (16-pin top view, read from the drawing), buffer and enable grouping, 2 V to 6 V range"),
         "Enable one buffer", "buffer_74hc367", """
// 74HC367: buffer 1 is enabled (1OE LOW). Its input 1A1 is driven by D3 and its output 1Y1 is read on D4.
// The other buffers are disabled (2OE HIGH), so their outputs are high impedance.
// Wiring: 1OE (1) -> GND (enabled), 1A1 (2) <- D3, 1Y1 (3) -> D4, 1A2 (4), 1A3 (6), 1A4 (10) -> GND,
//         2A1 (12), 2A2 (14) -> GND, 2OE (15) -> 5V (disabled), VCC (16) -> 5V, GND (8) -> GND.

void setup() {
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(3, level);
    delay(10);
    Serial.print("1A1 = ");
    Serial.print(level);
    Serial.print("  -> 1Y1 = ");
    Serial.println(digitalRead(4));
    delay(1000);
  }
}
""", wiring=[W("1OE", "GND_1", tie=True), W("1A1", "D3"), W("1Y1", "D4"),
             W("1A2", "GND_1", tie=True), W("1A3", "GND_1", tie=True), W("1A4", "GND_1", tie=True),
             W("2A1", "GND_1", tie=True), W("2A2", "GND_1", tie=True), W("2OE", "5V", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC4002 (dual 4-input NOR)
dip_part("74hc4002", "74HC4002 dual 4-input NOR gate",
         "Two NOR gates with four inputs each. The output is HIGH only when all four inputs are LOW.",
         [OUT("1Y", 1, "1Y", "Gate 1 output: HIGH only when 1A, 1B, 1C and 1D are all LOW."),
          IN("1A", 2, "1A", "Gate 1, input A."),
          IN("1B", 3, "1B", "Gate 1, input B."),
          IN("1C", 4, "1C", "Gate 1, input C."),
          IN("1D", 5, "1D", "Gate 1, input D."),
          NC(6),
          GND(7),
          NC(8),
          IN("2A", 9, "2A", "Gate 2, input A."),
          IN("2B", 10, "2B", "Gate 2, input B."),
          IN("2C", 11, "2C", "Gate 2, input C."),
          IN("2D", 12, "2D", "Gate 2, input D."),
          OUT("2Y", 13, "2Y", "Gate 2 output: HIGH only when 2A, 2B, 2C and 2D are all LOW."),
          VCC(14, 2.0, 6.0)],
         "74HC4002", "TI CD74HC4002",
         "Two 4-input NOR gates in one 14-pin package. Each output goes HIGH only when all four of its inputs are LOW.",
         [["Supply", "2 V to 6 V (HC family, datasheet features)"],
          ["Gates", "2 x NOR, 4 inputs each"],
          ["Package", "DIP-14"]],
         ["Unused NOR inputs must be tied LOW (a HIGH on any input forces the output LOW). Do not leave them open.",
          "Pins 6 and 8 are not connected: leave them open.",
          "The NOR output is the inverse of an OR: one HIGH input is enough to force it LOW."],
         S("TI CD74HC4002 datasheet (PDF, SCHS197)", TI + "cd74hc4002.pdf",
           "pin configuration (14-pin top view, read from the drawing), NC pins 6 and 8, 2 V to 6 V range"),
         "Test the NOR gate", "nor_74hc4002", """
// 74HC4002: gate 1 with input 1A on D2 and inputs 1B..1D tied LOW. Output 1Y is read on D3.
// Expected: 1Y is the inverse of 1A (HIGH when D2 is LOW).
// Gate 2: input 2A on D4, 2B..2D tied LOW, output 2Y read on D5.
// Wiring: 1A (2) <- D2, 1Y (1) -> D3, 1B (3), 1C (4), 1D (5) -> GND, 2A (9) <- D4, 2B (10), 2C (11), 2D (12) -> GND,
//         2Y (13) -> D5, VCC (14) -> 5V, GND (7) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    digitalWrite(4, level);
    delay(10);
    Serial.print("input ");
    Serial.print(level);
    Serial.print("  1Y = ");
    Serial.print(digitalRead(3));
    Serial.print("  2Y = ");
    Serial.println(digitalRead(5));
    delay(1000);
  }
}
""", wiring=[W("1A", "D2"), W("1Y", "D3"), W("1B", "GND_1", tie=True), W("1C", "GND_1", tie=True),
             W("1D", "GND_1", tie=True), W("2A", "D4"), W("2B", "GND_1", tie=True), W("2C", "GND_1", tie=True),
             W("2D", "GND_1", tie=True), W("2Y", "D5"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HCT245 (octal bus transceiver)
dip_part("74hct245", "74HCT245 octal bus transceiver",
         "Eight bidirectional buffers between the A and B buses. DIR picks the direction and OE turns both buses off when HIGH.",
         [IN("DIR", 1, "DIR", "Direction. HIGH sends A to B. LOW sends B to A."),
          IO("A1", 2, "A1", "Bus A, bit 1 (input or 3-state output)."),
          IO("A2", 3, "A2", "Bus A, bit 2."),
          IO("A3", 4, "A3", "Bus A, bit 3."),
          IO("A4", 5, "A4", "Bus A, bit 4."),
          IO("A5", 6, "A5", "Bus A, bit 5."),
          IO("A6", 7, "A6", "Bus A, bit 6."),
          IO("A7", 8, "A7", "Bus A, bit 7."),
          IO("A8", 9, "A8", "Bus A, bit 8."),
          GND(10),
          IO("B8", 11, "B8", "Bus B, bit 8."),
          IO("B7", 12, "B7", "Bus B, bit 7."),
          IO("B6", 13, "B6", "Bus B, bit 6."),
          IO("B5", 14, "B5", "Bus B, bit 5."),
          IO("B4", 15, "B4", "Bus B, bit 4."),
          IO("B3", 16, "B3", "Bus B, bit 3."),
          IO("B2", 17, "B2", "Bus B, bit 2."),
          IO("B1", 18, "B1", "Bus B, bit 1."),
          IN("OE", 19, "OE (bar)", "Output enable, active LOW. HIGH puts both buses in high impedance."),
          VCC(20, 4.5, 5.5)],
         "74HCT245", "TI SN74HCT245",
         "An octal bus transceiver. Eight lines pass data either way between bus A and bus B, set by DIR, and OE switches the whole bus off.",
         [["Supply", "4.5 V to 5.5 V (HCT family, datasheet)"],
          ["Lines", "8 bits, bidirectional, 3-state"],
          ["Package", "DIP-20"]],
         ["Pin 1 is DIR, not a bus pin. Pin 10 is ground and pin 20 is VCC.",
          "Keep OE HIGH while you change DIR. Changing direction with OE LOW can make two outputs fight.",
          "Tie OE and DIR to a level. A floating OE gives an undefined bus state."],
         S("TI SN74HCT245 datasheet (PDF)", TI + "sn74hct245.pdf",
           "pin functions table (DIR 1, A1..A8 2 to 9, GND 10, B8..B1 11 to 18, OE 19, VCC 20), 4.5 V to 5.5 V range"),
         "Send a byte A to B", "bus_74hct245", """
// 74HCT245: DIR HIGH (A to B), OE LOW (enabled). Bit 1 of bus A is driven from D2 and bit 1 of bus B
// is read on D3 (B1 follows A1).
// Wiring: DIR (1) -> 5V, A1 (2) <- D2, B1 (18) -> D3, OE (19) -> GND, VCC (20) -> 5V, GND (10) -> GND.
// The other bus pins are left open.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    delay(10);
    Serial.print("A1 = ");
    Serial.print(level);
    Serial.print("  B1 = ");
    Serial.println(digitalRead(3));
    delay(1000);
  }
}
""", wiring=[W("DIR", "5V", tie=True), W("A1", "D2"), W("B1", "D3"), W("OE", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HCT595 (8-bit shift register with latch)
dip_part("74hct595", "74HCT595 8-bit shift register with output latch",
         "Shifts in a byte serially and copies it to eight outputs on RCLK. The chain output QH' lets you cascade more of them.",
         [OUT("QB", 1, "QB", "Output B (bit 1 of the latched byte)."),
          OUT("QC", 2, "QC", "Output C (bit 2)."),
          OUT("QD", 3, "QD", "Output D (bit 3)."),
          OUT("QE", 4, "QE", "Output E (bit 4)."),
          OUT("QF", 5, "QF", "Output F (bit 5)."),
          OUT("QG", 6, "QG", "Output G (bit 6)."),
          OUT("QH", 7, "QH", "Output H (bit 7, the most significant bit of the latched byte)."),
          GND(8),
          OUT("QHS", 9, "QH' (serial out)", "Serial output: the last bit of the shift register. Feed it into SER of the next chip to cascade."),
          IN("SRCLR", 10, "SRCLR (bar)", "Shift register clear, active LOW. Clears the shift register only, not the output latch."),
          IN("SRCLK", 11, "SRCLK", "Shift clock. Shifts on each rising edge."),
          IN("RCLK", 12, "RCLK", "Latch clock. The outputs take the shift register contents on each rising edge."),
          IN("OE", 13, "OE (bar)", "Output enable, active LOW. HIGH puts the outputs in high impedance."),
          IN("SER", 14, "SER", "Serial data in. Sampled on each SRCLK rising edge."),
          OUT("QA", 15, "QA", "Output A (bit 0, the least significant bit of the latched byte)."),
          VCC(16, 4.5, 5.5)],
         "74HCT595", "TI SN74HCT595",
         "An 8-bit serial-in, parallel-out shift register with an output latch. Shift the byte in, pulse RCLK, and the eight outputs update together.",
         [["Supply", "4.5 V to 5.5 V (HCT family, datasheet)"],
          ["Outputs", "8 parallel, plus serial QH'"],
          ["Package", "DIP-16"]],
         ["The outputs change only on the RCLK pulse. Shifting alone does not move the outputs.",
          "Tie SRCLR HIGH and OE LOW for normal use. A LOW on SRCLR clears the shift register.",
          "The first bit shifted in ends up in QH and the last in QA, so send the most significant bit first to read QA as bit 0."],
         S("TI SN74HCT595 datasheet (PDF, SCLS880)", TI + "sn74hct595.pdf",
           "pin functions table (QB..QH 1 to 7, GND 8, QH' 9, SRCLR 10, SRCLK 11, RCLK 12, OE 13, SER 14, QA 15, VCC 16), 4.5 V to 5.5 V"),
         "Shift in a nibble", "shift_74hct595", """
// 74HCT595: shift in the byte 0xA5 MSB first, pulse RCLK, then read QA..QD (bits 0 to 3).
// 0xA5 has a low nibble of 0101, so QA = 1, QB = 0, QC = 1, QD = 0.
// Wiring: SER (14) <- D2, SRCLK (11) <- D3, RCLK (12) <- D4, QA (15) -> D5, QB (1) -> D6,
//         QC (2) -> D7, QD (3) -> D8, SRCLR (10) -> 5V, OE (13) -> GND, VCC (16) -> 5V, GND (8) -> GND.

const int SER = 2;
const int SRCLK = 3;
const int RCLK = 4;
const int Q_PIN[4] = {5, 6, 7, 8};   // QA .. QD

void shiftByte(byte value) {
  for (int bit = 7; bit >= 0; bit--) {
    digitalWrite(SER, (value >> bit) & 1);
    digitalWrite(SRCLK, HIGH);
    delayMicroseconds(5);
    digitalWrite(SRCLK, LOW);
    delayMicroseconds(5);
  }
}

void setup() {
  pinMode(SER, OUTPUT);
  pinMode(SRCLK, OUTPUT);
  pinMode(RCLK, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(SRCLK, LOW);
  digitalWrite(RCLK, LOW);
  Serial.begin(9600);
}

void loop() {
  shiftByte(0xA5);
  digitalWrite(RCLK, HIGH);     // latch the byte to the outputs
  delayMicroseconds(5);
  digitalWrite(RCLK, LOW);

  int low = 0;
  for (int i = 0; i < 4; i++) {
    low |= digitalRead(Q_PIN[i]) << i;
  }
  Serial.print("low nibble = ");
  Serial.print(low);
  Serial.println(" (expected 5)");
  delay(1000);
}
""", wiring=[W("SER", "D2"), W("SRCLK", "D3"), W("RCLK", "D4"), W("QA", "D5"), W("QB", "D6"),
             W("QC", "D7"), W("QD", "D8"), W("SRCLR", "5V", tie=True), W("OE", "GND_1", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ NE5534 (low-noise op amp, dual supply)
dip_part("ne5534", "NE5534 low-noise operational amplifier",
         "A low-noise audio op amp. It needs a positive and a negative supply (plus or minus 3 V to 20 V), so it does not run from an Arduino's 5 V alone.",
         [AN("BAL", 1, "BALANCE", "Offset-null / frequency-compensation pin (datasheet: external offset adjustment)."),
          AN("INN", 2, "IN-", "Inverting input."),
          AN("INP", 3, "IN+", "Non-inverting input."),
          P("VCCN", 4, "power", "VCC-", "Negative supply, between minus 20 V and minus 3 V.", accepts=[-20.0, -3.0]),
          AN("COMP", 5, "COMP", "External frequency compensation / offset adjustment. Connect as the datasheet shows."),
          AN("OUT", 6, "OUT", "Output. Swings close to the supply rails, so do not connect it straight to an Arduino pin."),
          P("VCCP", 7, "power", "VCC+", "Positive supply, between 3 V and 20 V.", accepts=[3.0, 20.0]),
          AN("COMPB", 8, "COMP/BAL", "Frequency compensation / balance pin (datasheet: external offset adjustment and compensation).")],
         "NE5534", "TI NE5534",
         "A low-noise op amp for audio and instrument stages. It needs a positive and a negative supply, and is 'dual supply' only.",
         [["Supply", "plus or minus 3 V to plus or minus 20 V (datasheet features)"],
          ["Inputs", "differential, IN+ and IN-"],
          ["Package", "DIP-8"]],
         ["It needs both supplies. Run VCC+ from a positive rail and VCC- from a negative rail, with a common ground.",
          "The output swings close to the rails. Divide the output down before it reaches any Arduino analog pin.",
          "Pins 1, 5 and 8 are the offset and frequency-compensation pins. Connect them only as the datasheet shows."],
         S("TI NE5534 datasheet (PDF, SLOS070)", TI + "ne5534.pdf",
           "pin configuration and functions (8 pins, BALANCE 1, COMP 5, COMP/BAL 8, VCC+ 7, VCC- 4), supply range plus or minus 3 V to 20 V"),
         "Read the output through a divider", "opamp_ne5534", """
// NE5534: the op amp needs a positive and a negative supply (not on the Arduino). This sketch only reads
// the output node through a voltage divider that you build: the divider must keep the node below 5 V.
// Suggested: output (pin 6) -> 10 kOhm -> A0, A0 -> 10 kOhm -> GND. A0 reads half the output voltage.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  float volts = raw * 5.0 / 1023.0 * 2.0;   // undo the divider
  Serial.print("op amp output ~ ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(500);
}
""", wiring=[], logic_v=5.0)

# ------------------------------------------------------------------ TC4420 (6 A MOSFET driver)
dip_part("tc4420", "TC4420 6 A MOSFET driver (non-inverting)",
         "A MOSFET driver that can source and sink up to 6 A, so it turns a power MOSFET on and off quickly. The TC4420 is the non-inverting version.",
         [P("VDD1", 1, "power", "VDD", "Supply, 4.5 V to 18 V. Bypass it with at least 1 uF close to the chip (datasheet suggests a minimum of 1.0 uF).", accepts=[4.5, 18.0]),
          IN("IN", 2, "INPUT", "Logic input, CMOS and TTL compatible. High impedance. It can take a negative swing down to -5 V."),
          NC(3),
          GND(4),
          GND(5, pid="GND2"),
          OUT("OUT1", 6, "OUTPUT", "Driver output. Connect to the gate of the MOSFET, through a small resistor if needed."),
          OUT("OUT2", 7, "OUTPUT", "Driver output. The datasheet's pin diagram labels pins 6 and 7 both OUTPUT; wire both to the gate."),
          P("VDD2", 8, "power", "VDD", "Supply, the same node as pin 1. Bypass it near the chip.", accepts=[4.5, 18.0])],
         "TC4420", "Microchip TC4420/TC4429",
         "A 6 A MOSFET driver. Its non-inverting input drives a power MOSFET gate hard and fast, from 4.5 V to 18 V.",
         [["Supply", "4.5 V to 18 V (datasheet features)"],
          ["Peak output", "6 A (datasheet features)"],
          ["Input", "CMOS and TTL compatible, up to 5 V negative swing"],
          ["Package", "DIP-8 (8-pin PDIP / SOIC / CERDIP)"]],
         ["Bypass VDD with at least 1 uF close to pins 1 and 8. A fast 6 A driver draws current spikes that a small cap cannot supply.",
          "This is the non-inverting TC4420. The TC4429 in the same datasheet is inverting: the same pins, the opposite sense.",
          "Pin 3 is not connected. Leave it open."],
         S("Microchip TC4420/TC4429 datasheet (PDF, DS21419D)", MCHP + "21419d.pdf",
           "8-pin pin diagram (PDIP/SOIC: 1 VDD, 2 INPUT, 3 NC, 4 GND, 5 GND, 6 and 7 OUTPUT, 8 VDD), VDD 4.5 V to 18 V, 6 A peak, 1.0 uF bypass note"),
         "Drive a MOSFET gate", "drive_tc4420", """
// TC4420: drive the input (pin 2) with a 1 kHz square wave from D2. The driver's output (pins 6 and 7)
// swings to VDD and back, so a MOSFET gate on the output follows the input.
// Wiring: INPUT (2) <- D2, VDD (1) and VDD (8) -> 5V, GND (4) and GND (5) -> GND, NC (3) open.
// Outputs 6 and 7 go to the gate of the external MOSFET (not in this wiring list).

const int IN_PIN = 2;

void setup() {
  pinMode(IN_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(IN_PIN, HIGH);
  delayMicroseconds(500);
  digitalWrite(IN_PIN, LOW);
  delayMicroseconds(500);
}
""", wiring=[W("IN", "D2"), W("VDD1", "5V"), W("VDD2", "5V"), W("GND", "GND_1"), W("GND2", "GND_2")])

# ------------------------------------------------------------------ AT24C02 (2 Kbit I2C EEPROM)
dip_part("at24c02", "AT24C02 2 Kbit I2C EEPROM",
         "A 2-kilobit (256 byte) serial EEPROM on an I2C bus. It keeps its data without power and writes with a self-timed 5 ms cycle.",
         [IN("A0", 1, "A0", "Device address bit 0. Tie to GND for address 0x50."),
          IN("A1", 2, "A1", "Device address bit 1."),
          IN("A2", 3, "A2", "Device address bit 2."),
          GND(4),
          IO("SDA", 5, "SDA", "Serial data. Open-drain, so it needs a pull-up resistor to the bus voltage. 4.7 kOhm is a typical choice (the datasheet gives no value); the example wiring adds it."),
          IN("SCL", 6, "SCL", "Serial clock. It needs its own pull-up to the bus voltage: 4.7 kOhm is a typical choice; the example wiring adds it."),
          IN("WP", 7, "WP", "Write protect. GND allows normal writes. VCC blocks writes (datasheet, Table 2)."),
          P("VCC", 8, "power", "VCC", "Supply, 1.8 V to 5.5 V (the 2.7 V and 1.8 V versions of the same part; check the suffix).", accepts=[1.8, 5.5])],
         "AT24C02", "Atmel AT24C01A/02/04/08A/16A",
         "A 2 Kbit (256 x 8) serial EEPROM on an I2C bus. Keeps its bytes without power, and each write takes up to 5 ms.",
         [["Memory", "2 Kbit, 256 x 8 (datasheet features)"],
          ["Bus", "two-wire I2C, 100 kHz and 400 kHz (datasheet features)"],
          ["Write", "self-timed write cycle, 5 ms max; 1 million write cycles (datasheet)"],
          ["Address", "device address 1010 A2 A1 A0 (datasheet); 0x50 with A2..A0 at GND"],
          ["Package", "DIP-8"]],
         ["Wait 5 ms after each write before you talk to the chip again. A read during a write cycle gets no answer.",
          "Pull-up resistors on SDA and SCL are needed. The Uno has none on its board, so the example wiring adds 4.7 kOhm on each line.",
          "The datasheet is the older Atmel AT24C01A/02/04/08A/16A family. Newer AT24C02B parts have different specs, so check the suffix on your chip."],
         S("Atmel AT24C01A/02/04/08A/16A datasheet (PDF, doc0180, rev 0180Z)", MCHP + "doc0180.pdf",
           "pin description (SCL, SDA, A0 to A2, WP), pin table (1 A0, 2 A1, 3 A2, 4 GND, 5 SDA, 6 SCL, 7 WP, 8 VCC), device address 1010, write protect, 5 ms write cycle"),
         "Write and read a byte", "eeprom_at24c02", """
// AT24C02: write 0x42 to address 0, wait for the write cycle, then read it back over I2C.
// The device address is 0x50 (1010 A2 A1 A0 with A2..A0 at GND).
// Wiring: A0, A1, A2 (1, 2, 3) -> GND, GND (4) -> GND, SDA (5) -> SDA, SCL (6) -> SCL,
//         WP (7) -> GND (writes allowed), VCC (8) -> 5V. The example wiring adds 4.7 kOhm pull-ups from SDA and SCL to 5V.
#include <Wire.h>

const byte EEPROM_ADDR = 0x50;

void writeByte(byte memAddr, byte value) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(memAddr);
  Wire.write(value);
  Wire.endTransmission();
  delay(5);                       // self-timed write cycle: 5 ms max
}

byte readByte(byte memAddr) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(memAddr);
  Wire.endTransmission(false);    // repeated start, then read
  Wire.requestFrom(EEPROM_ADDR, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

void setup() {
  Wire.begin();
  Serial.begin(9600);
  writeByte(0, 0x42);
  Serial.print("wrote 0x42 to address 0, read back 0x");
  Serial.println(readByte(0), HEX);
}

void loop() {
  delay(2000);
  Serial.print("address 0 = 0x");
  Serial.println(readByte(0), HEX);
}
""", wiring=[W("A0", "GND_1", tie=True), W("A1", "GND_1", tie=True), W("A2", "GND_1", tie=True),
             W("GND", "GND_2"), W("SDA", "SDA"), W("SCL", "SCL"), W("WP", "GND_1", tie=True), W("VCC", "5V"),
             W("SDA", "5V", via="4.7 kOhm"), W("SCL", "5V", via="4.7 kOhm")],
         logic_v=5.0)
