"""Batch: more 74HC logic, an audio op-amp and two regulators. Pinouts and numbers checked against TI datasheets."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
G = lambda pid="GND", name="GND", tags=(): pin(pid, name, "gnd", "Ground.", list(tags))
VCC = lambda n, lo=2.0, hi=6.0: pin("VCC", "VCC", "power", f"Supply, {lo:g} to {hi:g} V.", [f"pin {n}"], accepts=[lo, hi])


def chip(cid, name, summary, pins, label, inside, specs, gotchas, src, code_title, sketch_name, sketch, wiring=None, interfaces=("Logic",)):
    n = len(pins)
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30] if n <= 16 else [20, 40, 40],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=f"Package outline and pin spacing follow KiCad's DIP-{n} footprint; pin names follow the datasheet. Marking text is illustrative.",
                sources=[src, kicad(f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod", "package outline, pin spacing")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, "TI"), data, sketch_name, sketch)


def gates(layout, what="input"):
    out = []
    for k, (pid, role) in enumerate(layout, start=1):
        if role == "gnd":
            out.append(G("GND", "GND", [f"pin {k}"]))
        elif role == "vcc":
            out.append(VCC(k))
        elif role == "i":
            out.append(pin(pid, pid, "sig_in", f"Gate {pid[0]} {what}. Tie unused inputs to GND or VCC.", [f"pin {k}"]))
        else:
            out.append(pin(pid, pid, "sig_out", f"Gate {pid[0]} output.", [f"pin {k}"], drives_v="vcc"))
    return out


QUAD2 = [("1A", "i"), ("1B", "i"), ("1Y", "o"), ("2A", "i"), ("2B", "i"), ("2Y", "o"), ("GND", "gnd"),
         ("3Y", "o"), ("3A", "i"), ("3B", "i"), ("4Y", "o"), ("4A", "i"), ("4B", "i"), ("VCC", "vcc")]
HEX = [("1A", "i"), ("1Y", "o"), ("2A", "i"), ("2Y", "o"), ("3A", "i"), ("3Y", "o"), ("GND", "gnd"),
       ("4Y", "o"), ("4A", "i"), ("5Y", "o"), ("5A", "i"), ("6Y", "o"), ("6A", "i"), ("VCC", "vcc")]
TRUTH = """
// Print a gate's truth table: inputs from D2/D3, output read on D4.
// Wiring: 1A -> D2, 1B -> D3, 1Y -> D4, VCC -> 5V, GND -> GND (tie unused inputs to GND)

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
  for (int a = 0; a < 2; a++)
    for (int b = 0; b < 2; b++) {
      digitalWrite(2, a); digitalWrite(3, b); delay(5);
      Serial.print(a); Serial.print(' '); Serial.print(b); Serial.print(" -> "); Serial.println(digitalRead(4));
    }
}

void loop() {}
"""
TW = [dict(pin="1A", to=f"{UNO}:D2"), dict(pin="1B", to=f"{UNO}:D3"), dict(pin="1Y", to=f"{UNO}:D4"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")]

chip("74hc04", "74HC04 hex inverter", "Six NOT gates: each output is the opposite of its input. Also the core of simple crystal and RC oscillators.",
     gates(HEX), "74HC04", "Six CMOS inverters.", [["Supply", "2 to 6 V"], ["Gates", "6 inverters"], ["Package", "DIP-14"]],
     ["Same pinout as the 74HC14 but without hysteresis: slow or noisy inputs make it oscillate. Use the 74HC14 for those.", "Tie unused inputs to GND."],
     S("TI SN74HC04 datasheet (PDF)", TI + "sn74hc04.pdf", "pinout, supply range"), "Invert a signal", "invert", """
// 74HC04: drive 1A from D2 and read the inverted 1Y on D4.
// Wiring: 1A -> D2, 1Y -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v); delay(5);
    Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4));
  }
  delay(1000);
}
""", wiring=[dict(pin="1A", to=f"{UNO}:D2"), dict(pin="1Y", to=f"{UNO}:D4"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])
chip("74hc32", "74HC32 quad OR gate", "Four 2-input OR gates: the output is high when either input is high.",
     gates(QUAD2), "74HC32", "Four CMOS OR gates.", [["Supply", "2 to 6 V"], ["Gates", "4 x 2-input OR"], ["Package", "DIP-14"]],
     ["Same pinout as the 74HC00 and 74HC08: read the marking before swapping.", "Tie unused inputs to GND."],
     S("TI SN74HC32 datasheet (PDF)", TI + "sn74hc32.pdf", "pinout, supply range"), "Print the truth table", "truth_or", TRUTH, wiring=TW)
chip("74hc86", "74HC86 quad XOR gate", "Four exclusive-OR gates: high when the inputs differ. Used for adders, parity checks and controllable inverters.",
     gates(QUAD2), "74HC86", "Four CMOS XOR gates.", [["Supply", "2 to 6 V"], ["Gates", "4 x 2-input XOR"], ["Package", "DIP-14"]],
     ["With one input tied high it becomes an inverter; tied low, a buffer.", "Tie unused inputs to GND."],
     S("TI SN74HC86 datasheet (PDF)", TI + "sn74hc86.pdf", "pinout, supply range"), "Print the truth table", "truth_xor", TRUTH, wiring=TW)

Qo = lambda q, n: pin(f"Q{q}", f"Q{q}", "sig_out", f"Parallel output {q}.", [f"pin {n}"], drives_v="vcc")
chip("74hc164", "74HC164 shift register", "An 8-bit serial-in, parallel-out shift register. Simpler than the 74HC595 (no latch), so outputs ripple while you shift.",
     [pin("A", "A", "sig_in", "Serial input A; the data shifted in is A AND B.", ["pin 1"]), pin("B", "B", "sig_in", "Serial input B; tie it high to use A alone.", ["pin 2"]),
      Qo("A", 3), Qo("B", 4), Qo("C", 5), Qo("D", 6), G("GND", "GND", ["pin 7"]),
      pin("CLK", "CLK", "sig_in", "Clock: shifts on the rising edge.", ["pin 8"]), pin("CLR", "CLR", "sig_in", "Clear, active low. Tie high normally.", ["pin 9"]),
      Qo("E", 10), Qo("F", 11), Qo("G", 12), Qo("H", 13), VCC(14)],
     "74HC164", "Eight D flip-flops in a chain with an AND-gated serial input.",
     [["Supply", "2 to 6 V"], ["Outputs", "8, no latch"], ["Package", "DIP-14"]],
     ["Without a latch, the outputs visibly ripple during shifting; use the 74HC595 for flicker-free displays.", "B must be high (or A and B joined) or nothing shifts in."],
     S("TI SN74HC164 datasheet (PDF)", TI + "sn74hc164.pdf", "pinout, supply range"), "Shift a pattern out", "shift164", """
// 74HC164: shift a byte out with shiftOut (outputs ripple while shifting; there is no latch).
// Wiring: A -> D11, B -> 5V, CLK -> D12, CLR -> 5V, VCC -> 5V, GND -> GND

void setup() {
  pinMode(11, OUTPUT); pinMode(12, OUTPUT);
}

void loop() {
  static byte v = 1;
  shiftOut(11, 12, MSBFIRST, v);
  v = (v << 1) | (v >> 7);
  delay(150);
}
""", wiring=[dict(pin="A", to=f"{UNO}:D11"), dict(pin="B", to=f"{UNO}:5V", tie=True), dict(pin="CLK", to=f"{UNO}:D12"),
             dict(pin="CLR", to=f"{UNO}:5V", tie=True), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])

AB = lambda side, k, n: pin(f"{side}{k}", f"{side}{k}", "io", f"Bus {side} line {k}: input or output depending on DIR.", [f"pin {n}"], drives_v="vcc")
chip("74hc245", "74HC245 bus transceiver", "Eight two-way buffers: passes a whole byte from side A to B or B to A, chosen by one pin. For driving buses and isolating parts of a circuit.",
     [pin("DIR", "DIR", "sig_in", "Direction: high = A to B, low = B to A.", ["pin 1"])] + [AB("A", k, k + 1) for k in range(1, 9)] +
     [G("GND", "GND", ["pin 10"])] + [AB("B", k, 19 - k) for k in range(8, 0, -1)] +
     [pin("OE", "OE", "sig_in", "Output enable, active low. High disconnects both sides.", ["pin 19"]), VCC(20)],
     "74HC245", "Eight bidirectional buffers with a shared direction and enable.",
     [["Supply", "2 to 6 V"], ["Channels", "8, bidirectional"], ["Package", "DIP-20"]],
     ["It does not translate voltages: both sides run at the same VCC.", "B pins run backwards up the right side (B8 is pin 11, B1 is pin 18)."],
     S("TI SN74HC245 datasheet (PDF)", TI + "sn74hc245.pdf", "pinout, supply range"), "Pass a byte through", "pass245", """
// 74HC245 with DIR high: whatever is on A1 appears on B1.
// Wiring: DIR -> 5V, OE -> GND, A1 -> D2, B1 -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) { digitalWrite(2, v); delay(5); Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4)); }
  delay(1000);
}
""", wiring=[dict(pin="DIR", to=f"{UNO}:5V", tie=True), dict(pin="OE", to=f"{UNO}:GND_1", tie=True), dict(pin="A1", to=f"{UNO}:D2"), dict(pin="B1", to=f"{UNO}:D4"),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

Dq = lambda k, n: pin(f"D{k}", f"{k}D", "sig_in", f"Data input {k}.", [f"pin {n}"])
Qq = lambda k, n: pin(f"Q{k}", f"{k}Q", "sig_out", f"Latched output {k}.", [f"pin {n}"], drives_v="vcc")
chip("74hc373", "74HC373 octal latch", "Eight latches: while LE is high the outputs follow the inputs; when it drops they freeze. Used to hold a byte steady on a bus.",
     [pin("OE", "OE", "sig_in", "Output enable, active low.", ["pin 1"]), Qq(1, 2), Dq(1, 3), Dq(2, 4), Qq(2, 5), Qq(3, 6), Dq(3, 7), Dq(4, 8), Qq(4, 9),
      G("GND", "GND", ["pin 10"]), pin("LE", "LE", "sig_in", "Latch enable: high = transparent, falling edge = hold.", ["pin 11"]),
      Qq(5, 12), Dq(5, 13), Dq(6, 14), Qq(6, 15), Qq(7, 16), Dq(7, 17), Dq(8, 18), Qq(8, 19), VCC(20)],
     "74HC373", "Eight transparent D latches with three-state outputs.",
     [["Supply", "2 to 6 V"], ["Latches", "8, transparent"], ["Package", "DIP-20"]],
     ["A latch is transparent while enabled, unlike an edge-triggered flip-flop (the 74HC374 is the flip-flop version).", "The D and Q pins zig-zag; follow the pin map."],
     S("TI SN74HC373 datasheet (PDF)", TI + "sn74hc373.pdf", "pinout, supply range"), "Latch a value", "latch373", """
// 74HC373: latch the state of D2 into 1Q, then show it holds after the input changes.
// Wiring: 1D <- D2, LE <- D3, 1Q -> D4, OE -> GND, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
  digitalWrite(2, HIGH); digitalWrite(3, HIGH); delay(1); digitalWrite(3, LOW);   // capture a 1
  digitalWrite(2, LOW);                                                          // input changes...
  Serial.print("1Q holds: "); Serial.println(digitalRead(4));                    // ...but 1Q stays 1
}

void loop() {}
""", wiring=[dict(pin="D1", to=f"{UNO}:D2"), dict(pin="LE", to=f"{UNO}:D3"), dict(pin="Q1", to=f"{UNO}:D4"), dict(pin="OE", to=f"{UNO}:GND_1", tie=True),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

chip("74hc541", "74HC541 octal buffer", "Eight one-way buffers with all inputs on one side and all outputs on the other: the tidy way to boost or gate a byte.",
     [pin("OE1", "OE1", "sig_in", "Output enable 1, active low. Both OEs must be low.", ["pin 1"])] +
     [pin(f"A{k}", f"A{k}", "sig_in", f"Input {k}.", [f"pin {k + 1}"]) for k in range(1, 9)] + [G("GND", "GND", ["pin 10"])] +
     [pin(f"Y{k}", f"Y{k}", "sig_out", f"Output {k}.", [f"pin {19 - k}"], drives_v="vcc") for k in range(8, 0, -1)] +
     [pin("OE2", "OE2", "sig_in", "Output enable 2, active low.", ["pin 19"]), VCC(20)],
     "74HC541", "Eight buffers with three-state outputs and two enables.",
     [["Supply", "2 to 6 V"], ["Buffers", "8, non-inverting"], ["Package", "DIP-20"]],
     ["Y outputs run backwards (Y1 is pin 18, Y8 is pin 11).", "Both OE1 and OE2 must be low for the outputs to drive."],
     S("TI SN74HC541 datasheet (PDF)", TI + "sn74hc541.pdf", "pinout, supply range"), "Buffer a signal", "buffer541", """
// 74HC541: A1 in from D2, Y1 out to D4.
// Wiring: OE1, OE2 -> GND, A1 <- D2, Y1 -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) { digitalWrite(2, v); delay(5); Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4)); }
  delay(1000);
}
""", wiring=[dict(pin="OE1", to=f"{UNO}:GND_1", tie=True), dict(pin="OE2", to=f"{UNO}:GND_1", tie=True), dict(pin="A1", to=f"{UNO}:D2"), dict(pin="Y1", to=f"{UNO}:D4"),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

BA = lambda nm, n: pin(nm, nm, "sig_in", f"Input {nm[1:]}.", [f"pin {n}"])
BY = lambda nm, n: pin(nm, nm, "sig_out", f"Output {nm[1:]}.", [f"pin {n}"], drives_v="vcc")
chip("74hc244", "74HC244 octal buffer", "Eight buffers in two groups of four, each group with its own enable. A classic for driving LEDs and buses.",
     [pin("OE1", "1OE", "sig_in", "Enable for group 1, active low.", ["pin 1"]), BA("1A1", 2), BY("2Y4", 3), BA("1A2", 4), BY("2Y3", 5), BA("1A3", 6), BY("2Y2", 7),
      BA("1A4", 8), BY("2Y1", 9), G("GND", "GND", ["pin 10"]), BA("2A1", 11), BY("1Y4", 12), BA("2A2", 13), BY("1Y3", 14), BA("2A3", 15), BY("1Y2", 16),
      BA("2A4", 17), BY("1Y1", 18), pin("OE2", "2OE", "sig_in", "Enable for group 2, active low.", ["pin 19"]), VCC(20)],
     "74HC244", "Two groups of four three-state buffers.",
     [["Supply", "2 to 6 V"], ["Buffers", "2 x 4, non-inverting"], ["Package", "DIP-20"]],
     ["Inputs and outputs interleave between the two groups; follow the pin map carefully.", "The 74HC541 has the same function with a neater pinout."],
     S("TI SN74HC244 datasheet (PDF)", TI + "sn74hc244.pdf", "pinout, supply range"), "Buffer a signal", "buffer244", """
// 74HC244: 1A1 in from D2, 1Y1 out to D4.
// Wiring: 1OE -> GND, 1A1 <- D2, 1Y1 -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) { digitalWrite(2, v); delay(5); Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4)); }
  delay(1000);
}
""", wiring=[dict(pin="OE1", to=f"{UNO}:GND_1", tie=True), dict(pin="1A1", to=f"{UNO}:D2"), dict(pin="1Y1", to=f"{UNO}:D4"),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

Qn = lambda name, stage, n: pin(name, f"Q{stage}", "sig_out", f"Divider output: the clock divided by 2^{stage} ({2 ** stage}).", [f"pin {n}"], drives_v="vcc")
chip("74hc4060", "74HC4060 oscillator and divider", "A 14-stage counter with a built-in oscillator: add a crystal or an RC and it gives you slow, accurate clocks (a 32.768 kHz crystal gives exactly 2 Hz on Q14).",
     [Qn("Q12", 12, 1), Qn("Q13", 13, 2), Qn("Q14", 14, 3), Qn("Q6", 6, 4), Qn("Q5", 5, 5), Qn("Q7", 7, 6), Qn("Q4", 4, 7), G("GND", "GND", ["pin 8"]),
      pin("CLKO", "CLKO", "lead", "Oscillator output (to the crystal or RC network).", ["pin 9"]),
      pin("CLKO_N", "CLKO (inverted)", "lead", "Inverted oscillator output (to the crystal or RC network).", ["pin 10"]),
      pin("CLKI", "CLKI", "sig_in", "Clock input / oscillator input.", ["pin 11"]),
      pin("CLR", "CLR", "sig_in", "Clear, active high: resets the counter. Tie low normally.", ["pin 12"]),
      Qn("Q9", 9, 13), Qn("Q8", 8, 14), Qn("Q10", 10, 15), VCC(16)],
     "74HC4060", "An inverter-based oscillator stage feeding a 14-bit ripple counter (stages 1-3 and 11 are not brought out).",
     [["Supply", "2 to 6 V"], ["Stages", "14 (Q4-Q10, Q12-Q14 brought out)"], ["Output drive", "+-4 mA at 5 V"], ["Package", "DIP-16"]],
     ["Q1-Q3 and Q11 are not available on pins.", "The outputs ripple, so they change a few nanoseconds apart; do not decode them combinationally at high speed.", "CLR is active high: tie it to GND."],
     S("TI SN74HC4060 datasheet (PDF)", TI + "sn74hc4060.pdf", "pinout, supply range, output drive"), "Measure a divided clock", "div4060", """
// Measure the frequency on one 74HC4060 output (for example Q14 with a 32.768 kHz crystal -> 2 Hz).
// Wiring: Q14 -> D2, CLR -> GND, VCC -> 5V, GND -> GND, crystal network on CLKI/CLKO/CLKO(inverted)

void setup() {
  Serial.begin(9600);
}

void loop() {
  unsigned long h = pulseIn(2, HIGH, 3000000UL), l = pulseIn(2, LOW, 3000000UL);
  if (h && l) { Serial.print(1e6 / (h + l), 3); Serial.println(" Hz"); } else Serial.println("no signal");
}
""", wiring=[dict(pin="Q14", to=f"{UNO}:D2"), dict(pin="CLR", to=f"{UNO}:GND_1", tie=True), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

chip("ne5532", "NE5532 dual low-noise op-amp", "A classic audio op-amp: very low noise and strong enough to drive long cables and headphones-level loads.",
     [pin("OUT1", "1OUT", "sig_out", "Output of amplifier 1.", ["pin 1"], drives_v="vcc"), pin("IN1M", "1IN-", "lead", "Inverting input 1.", ["pin 2"]),
      pin("IN1P", "1IN+", "lead", "Non-inverting input 1.", ["pin 3"]), pin("VCCM", "VCC-", "gnd", "Negative supply.", ["pin 4"]),
      pin("IN2P", "2IN+", "lead", "Non-inverting input 2.", ["pin 5"]), pin("IN2M", "2IN-", "lead", "Inverting input 2.", ["pin 6"]),
      pin("OUT2", "2OUT", "sig_out", "Output of amplifier 2.", ["pin 7"], drives_v="vcc"),
      pin("VCCP", "VCC+", "power", "Positive supply (up to +18 V; -18 V on VCC-).", ["pin 8"], accepts=[5.0, 18.0])],
     "NE5532P", "Two bipolar op-amps optimised for low noise.",
     [["Noise", "5 nV/rtHz typical at 1 kHz"], ["Bandwidth", "12 MHz unity gain"], ["Supply", "up to +-18 V"], ["Package", "DIP-8"]],
     ["It is meant for split supplies; on a single 5 V supply its output swing is very limited.", "Bipolar inputs draw bias current; keep source resistances low."],
     S("TI NE5532 datasheet (PDF)", TI + "ne5532.pdf", "pinout, noise, bandwidth, supply limits"), "Read an audio level", "level5532", """
// Read the peak level of an NE5532 audio stage (biased to mid-supply) on A0.

void setup() {
  Serial.begin(115200);
}

void loop() {
  int lo = 1023, hi = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 50) { int v = analogRead(A0); lo = min(lo, v); hi = max(hi, v); }
  Serial.println(hi - lo);
}
""", interfaces=("Analog audio",))

# ------------------------------------------------------------------ regulators in TO-220
def to220(cid, name, summary, pins, label, specs, gotchas, src, code_title, sketch_name, sketch, notes):
    data = dict(name=name, category="power", summary=summary, interfaces=[], camera=[30, 26, 44], specs=specs, pins=pins,
                parts=[part("tab", "Tab", "Bolts to a heatsink. It is connected to ground on this part."),
                       part("die", "Regulator die", "Flat face toward you, legs down: pin 1 is on the left.")],
                gotchas=gotchas, model_notes=notes, sources=[src, kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead pitch, body outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    emit(cid, f'''
    """{name}, TO-220. Units: mm. Outline and lead pitch from KiCad's TO-220 footprints."""
    import kit, fam
    kit.start()
    fam.to220({[p["id"] for p in pins]!r}, {label!r})
    kit.export()
    ''', data, sketch_name, sketch)


RAIL = """
// Measure a regulator's output on A0 (through a divider if above 5 V).
// Wiring: OUT -> 10 kOhm -> A0 -> 10 kOhm -> GND (halves the voltage); regulator GND -> Arduino GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * 2.0;
  Serial.print(v, 2); Serial.println(" V");
  delay(500);
}
"""
to220("lm2596", "LM2596 buck regulator", "A switching step-down regulator: up to 3 A, at much higher efficiency than a 7805, so it runs cool. The chip on countless blue buck modules.",
      [pin("VIN", "VIN", "power", "Input, up to 40 V. Needs a large input capacitor right at the pin.", ["pin 1"], accepts=[4.5, 40.0]),
       pin("OUT", "Output (switch)", "lead", "The internal switch: connect it to the inductor and the catch diode, not directly to your load.", ["pin 2"]),
       pin("GND", "GND", "gnd", "Ground.", ["pin 3"]),
       pin("FB", "Feedback", "lead", "Senses the output through a divider; it regulates to 1.23 V here on the adjustable version.", ["pin 4"]),
       pin("ON_OFF", "ON/OFF", "sig_in", "Pull high to shut the regulator down (about 80 uA). Tie to GND to run.", ["pin 5"])],
      "LM2596", [["Output current", "3 A"], ["Input", "up to 40 V"], ["Switching", "150 kHz"], ["Feedback reference", "1.23 V (adjustable version)"], ["Package", "TO-220, 5 leads"]],
      ["It needs an inductor, a Schottky catch diode and capacitors: four external parts, laid out tightly.",
       "Cheap 'LM2596 modules' often carry counterfeit chips that cannot really do 3 A.",
       "Keep the switching node (pin 2) trace short; it is noisy."],
      S("TI LM2596 datasheet (PDF)", TI + "lm2596.pdf", "pinout, current, input range, frequency, feedback voltage"),
      "Check the output", "rail_lm2596", RAIL, "Outline and lead pitch follow KiCad's TO-220 footprints (5-lead version); pin functions follow the TI datasheet.")
to220("lm2940", "LM2940 low-dropout 5 V regulator", "A 5 V, 1 A regulator that keeps working with only about 0.5 V of headroom, unlike the 7805's 2 V. Survives reversed and high input voltages, so it is common in cars.",
      [pin("IN", "IN", "power", "Input, 6 to 26 V.", ["pin 1"], accepts=[6.0, 26.0]),
       pin("GND", "GND", "gnd", "Ground (also the tab).", ["pin 2", "tab"]),
       pin("OUT", "OUT", "power", "Regulated 5 V. Needs an output capacitor (see the datasheet) to stay stable.", ["pin 3"], volts=5.0)],
      "LM2940", [["Output", "5 V, 1 A"], ["Dropout", "0.5 V typical at 1 A"], ["Input", "6 to 26 V"], ["Package", "TO-220"]],
      ["The output capacitor is not optional: a low-ESR or too-small capacitor makes it oscillate.",
       "Same pin order as the 7805 (IN, GND, OUT), so it is a drop-in upgrade.",
       "Like any linear regulator, it burns (Vin - 5 V) x current as heat."],
      S("TI LM2940 datasheet (PDF)", TI + "lm2940-n.pdf", "pinout, 1 A, dropout, input range"),
      "Check the 5 V rail", "rail_lm2940", RAIL, "Outline and lead pitch follow KiCad's TO-220 footprint; pin order follows the TI datasheet.")
print("final batch written")
