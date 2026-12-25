"""Batch chips_13 (chips4): two counters whose pin figures were rendered and read from the TI datasheets
(SN74HC163 top view, CD4518B/CD4520B functional drawing and terminal assignment). Geometry: KiCad DIP-16."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def P(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def IN(pid, n, name, text):
    return P(pid, n, "sig_in", name, text)


def OUT(pid, n, name, text):
    return P(pid, n, "sig_out", name, text, drives_v="vcc")


def VCC(n, lo, hi):
    return P("VCC", n, "power", "VCC", "Positive supply. Put a 100 nF capacitor between this pin and GND, close to the chip.",
             accepts=[lo, hi])


def VDD(n, lo, hi):
    return P("VDD", n, "power", "VDD", "Positive supply. Put a 100 nF capacitor between this pin and VSS, close to the chip.",
             accepts=[lo, hi])


def GND(n, pid="GND"):
    return P(pid, n, "gnd", "GND", "Ground (0 V).")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",), logic_v=5.0, extra_notes=""):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet. {extra_notes}").strip(),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=logic_v)
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


# ------------------------------------------------------------------ 74HC163 (4-bit synchronous binary counter)
dip_part("74hc163", "74HC163 4-bit synchronous binary counter",
         "A 4-bit binary counter. All four flip-flops change together on the rising clock edge, with carry look-ahead for fast counting.",
         [IN("CLR", 1, "CLR (bar)", "Clear, active LOW. Tie it HIGH for normal counting."),
          IN("CLK", 2, "CLK", "Clock. The counter changes on each rising edge."),
          IN("A", 3, "A", "Parallel data input, bit 0 (used only when LOAD is LOW)."),
          IN("B", 4, "B", "Parallel data input, bit 1."),
          IN("C", 5, "C", "Parallel data input, bit 2."),
          IN("D", 6, "D", "Parallel data input, bit 3."),
          IN("ENP", 7, "ENP", "Count enable (parallel). Must be HIGH with ENT to count."),
          GND(8),
          IN("LOAD", 9, "LOAD (bar)", "Parallel load, active LOW. Loads A to D on the next clock edge."),
          IN("ENT", 10, "ENT", "Count enable (trickle). Must be HIGH with ENP to count."),
          OUT("QD", 11, "QD", "Count bit 3 (weight 8)."),
          OUT("QC", 12, "QC", "Count bit 2 (weight 4)."),
          OUT("QB", 13, "QB", "Count bit 1 (weight 2)."),
          OUT("QA", 14, "QA", "Count bit 0 (weight 1)."),
          OUT("RCO", 15, "RCO", "Carry output, for n-bit cascading (datasheet). Use it to chain the next counter's enable."),
          VCC(16, 2.0, 6.0)],
         "74HC163", "TI SN74HC163",
         "A 4-bit synchronous binary counter. Each output changes on the same clock edge, so there are no ripple spikes; it can be preset and chained.",
         [["Supply", "2 V to 6 V (HC family, datasheet features)"],
          ["Count", "4-bit binary, 0 to 15, synchronous"],
          ["Outputs", "QA to QD and carry RCO"],
          ["Package", "DIP-16"]],
         ["Both ENP and ENT must be HIGH for the count to run. Tying one LOW freezes the count.",
          "74HC163 and 74HC161 look alike but differ in how CLR works. Read the function table of the part you have before you rely on clear timing.",
          "Keep LOAD HIGH unless you are presetting the count. A LOW on LOAD with a changing A to D changes the count."],
         S("TI SN74HC163 datasheet (PDF, SCLS298D)", TI + "sn74hc163.pdf",
           "pin configuration (16-pin top view, read from the drawing), synchronous counting, 2 V to 6 V range"),
         "Count on the clock", "count_74hc163", """
// 74HC163: count 20 rising edges on CLK and print the 4-bit count after each one.
// Each line should be one more than the last, modulo 16 (the count may start at any value).
// Wiring: CLK (2) <- D2, QA (14) -> D3, QB (13) -> D4, QC (12) -> D5, QD (11) -> D6,
//         CLR (1), ENP (7), ENT (10), LOAD (9) -> 5V, A..D (3..6) -> GND, GND (8) -> GND, VCC (16) -> 5V.

const int CLK = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // QA (bit 0) .. QD (bit 3)

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int pulse = 1; pulse <= 20; pulse++) {
    digitalWrite(CLK, LOW);
    delayMicroseconds(50);
    digitalWrite(CLK, HIGH);     // rising edge: one count
    delayMicroseconds(50);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(": count ");
    Serial.println(readCount());
    delay(200);
  }
  delay(2000);
}
""", wiring=[W("CLR", "5V", tie=True), W("CLK", "D2"), W("QA", "D3"), W("QB", "D4"), W("QC", "D5"),
             W("QD", "D6"), W("A", "GND_1", tie=True), W("B", "GND_1", tie=True), W("C", "GND_1", tie=True),
             W("D", "GND_1", tie=True), W("ENP", "5V", tie=True), W("LOAD", "5V", tie=True),
             W("ENT", "5V", tie=True), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ CD4518B (dual BCD up-counter)
dip_part("cd4518b", "CD4518B dual BCD up-counter",
         "Two BCD (decade, 0 to 9) up-counters in one package. Each counter has its own clock, enable and reset.",
         [IN("CLKA", 1, "CLOCK A", "Clock A. Counter A advances on the positive edge while ENABLE A is HIGH."),
          IN("ENA", 2, "ENABLE A", "Enable A. HIGH with a positive CLOCK A edge counts. Holding it HIGH gives single-clock operation."),
          OUT("Q1A", 3, "Q1A", "Counter A bit 0 (weight 1)."),
          OUT("Q2A", 4, "Q2A", "Counter A bit 1 (weight 2)."),
          OUT("Q3A", 5, "Q3A", "Counter A bit 2 (weight 4)."),
          OUT("Q4A", 6, "Q4A", "Counter A bit 3 (weight 8)."),
          IN("RSTA", 7, "RESET A", "Reset A. HIGH clears counter A to zero."),
          GND(8, pid="VSS"),
          IN("CLKB", 9, "CLOCK B", "Clock B for counter B."),
          IN("ENB", 10, "ENABLE B", "Enable B for counter B."),
          OUT("Q1B", 11, "Q1B", "Counter B bit 0 (weight 1)."),
          OUT("Q2B", 12, "Q2B", "Counter B bit 1 (weight 2)."),
          OUT("Q3B", 13, "Q3B", "Counter B bit 2 (weight 4)."),
          OUT("Q4B", 14, "Q4B", "Counter B bit 3 (weight 8)."),
          IN("RSTB", 15, "RESET B", "Reset B. HIGH clears counter B to zero."),
          VDD(16, 3.0, 18.0)],
         "CD4518B", "TI CD4518B and CD4520B",
         "Two decade (BCD) up-counters in one 16-pin package. Each one has its own clock, enable and reset, and can run on either clock edge.",
         [["Supply", "3 V to 18 V recommended; parametric ratings at 5 V, 10 V and 15 V; absolute maximum VDD 20 V (datasheet)"],
          ["Speed", "6 MHz typical clock at 10 V (datasheet features)"],
          ["Count", "two BCD counters, 0 to 9 each"],
          ["Package", "DIP-16"]],
         ["The datasheet pin figure is shared with the CD4520B (binary, 0 to 15). The CD4518B is the decade one: check the part number.",
          "Tie the unused counter's CLOCK, ENABLE and RESET to GND so it cannot count or pick up noise.",
          "For ripple cascading (datasheet): Q4 goes to the ENABLE of the next counter, and that counter's CLOCK input is held LOW."],
         S("TI CD4518B and CD4520B datasheet (PDF, SCHS076D)", TI + "cd4518b.pdf",
           "functional diagram and terminal assignment (16-lead, top view), truth table for clock and enable, parametric ratings"),
         "Count 0 to 9 on counter A", "count_cd4518b", """
// CD4518B: counter A counts on the positive CLOCK A edge while ENABLE A is HIGH. Read Q1A..Q4A (the BCD digit).
// Give 12 pulses: the digit runs 1..9, rolls over to 0, then 1 and 2.
// Wiring: CLOCK A (1) <- D2, ENABLE A (2) -> 5V, Q1A (3) -> D3, Q2A (4) -> D4, Q3A (5) -> D5, Q4A (6) -> D6,
//         RESET A (7) -> GND, CLOCK B (9) -> GND, ENABLE B (10) -> GND, RESET B (15) -> GND,
//         VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // Q1A (1s) .. Q4A (8s)

int readDigit() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int pulse = 1; pulse <= 12; pulse++) {
    digitalWrite(CLK, LOW);
    delay(2);
    digitalWrite(CLK, HIGH);     // positive-going edge: one count
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(": BCD digit ");
    Serial.println(readDigit());
    delay(300);
  }
  delay(2000);
}
""", wiring=[W("CLKA", "D2"), W("ENA", "5V", tie=True), W("Q1A", "D3"), W("Q2A", "D4"),
             W("Q3A", "D5"), W("Q4A", "D6"), W("RSTA", "GND_1", tie=True), W("CLKB", "GND_1", tie=True),
             W("ENB", "GND_1", tie=True), W("RSTB", "GND_1", tie=True), W("VDD", "5V"), W("VSS", "GND_2")])
