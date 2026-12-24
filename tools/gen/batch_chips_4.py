"""Batch chips_4 (chips2 round): linear ICs, comparators, timers, a 3.3 V regulator and a shunt reference.
Pin numbers and names come from each TI datasheet's Pin Functions table (text extracted from the PDFs).
Supply and current limits come from the datasheet text they are quoted from. Package geometry: KiCad DIP-8/14,
TO-220-3 and TO-92 footprints. Op amps are described for a single supply or a split supply, as the datasheet allows."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")


def chip(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
         wiring=None, interfaces=("Analog",), logic_v=None):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-{n}_W7.62mm footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet's Pin Functions table."),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    if logic_v is not None:
        data["logic_v"] = logic_v
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def pn(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def GND(n, pid="GND", name="GND", text="Ground."):
    return pn(pid, n, "gnd", name, text)


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


# ------------------------------------------------------------------ LM339
chip("lm339", "LM339 quad comparator", "Four comparators in one chip. Each output says whether its + input is above its - input.",
     [pn("OUT1", 1, "sig_out", "OUT1", "Output for inputs IN1- and IN1+ (pins 6 and 7, not pins 2 and 3). Open collector: it can only pull LOW, so add a pull-up resistor to the supply.", drives_v="vcc"),
      pn("OUT2", 2, "sig_out", "OUT2", "Output for inputs IN2- and IN2+ (pins 4 and 5). Open collector; needs a pull-up.", drives_v="vcc"),
      pn("VCC", 3, "power", "VCC", "Supply, 2 to 36 V (single supply). Put a 100 nF capacitor from here to GND, close to the chip.", accepts=[2.0, 36.0]),
      pn("IN2M", 4, "sig_in", "IN2-", "Inverting input of the comparator whose output is OUT2 (pin 2)."),
      pn("IN2P", 5, "sig_in", "IN2+", "Non-inverting input of the comparator whose output is OUT2 (pin 2)."),
      pn("IN1M", 6, "sig_in", "IN1-", "Inverting input of the comparator whose output is OUT1 (pin 1)."),
      pn("IN1P", 7, "sig_in", "IN1+", "Non-inverting input of the comparator whose output is OUT1 (pin 1)."),
      pn("IN3M", 8, "sig_in", "IN3-", "Inverting input of the comparator whose output is OUT3 (pin 14)."),
      pn("IN3P", 9, "sig_in", "IN3+", "Non-inverting input of the comparator whose output is OUT3 (pin 14)."),
      pn("IN4M", 10, "sig_in", "IN4-", "Inverting input of the comparator whose output is OUT4 (pin 13)."),
      pn("IN4P", 11, "sig_in", "IN4+", "Non-inverting input of the comparator whose output is OUT4 (pin 13)."),
      GND(12, "GND", "GND", "Ground (negative supply in a single-supply circuit)."),
      pn("OUT4", 13, "sig_out", "OUT4", "Output for inputs IN4- and IN4+ (pins 10 and 11). Open collector; needs a pull-up.", drives_v="vcc"),
      pn("OUT3", 14, "sig_out", "OUT3", "Output for inputs IN3- and IN3+ (pins 8 and 9). Open collector; needs a pull-up.", drives_v="vcc")],
     "LM339", "TI", "Four comparators with open-collector outputs. They run from one supply and need no split rails.",
     [["Supply", "2 to 36 V (single supply)"], ["Outputs", "open-collector, pull-up required"], ["Package", "DIP-14"]],
     ["Open-collector means the output cannot drive HIGH by itself. Without a pull-up resistor the pin floats and reads random values.",
      "Unused inputs should be tied to a defined level, not left floating; an unused comparator's output can be left unconnected.",
      "Comparators switch noisily near the threshold. Add hysteresis with a resistor from the output to the + input if the output chatters.",
      "It is not an op amp: the output is a digital-style switch, not an amplifier.",
      "The outputs do not sit next to their inputs: OUT1 (pin 1) belongs to the inputs on pins 6 and 7. Check the pairing before you wire, because TI itself numbers the comparators differently in the table and the drawing."],
     S("TI LM339 datasheet (PDF)", TI + "lm339.pdf", "pin table, supply range, open-collector outputs"),
     "Read a threshold", "compare_lm339", """
// LM339 comparator 1 as a light-level switch.
// Wiring: IN1+ (pin 7) -> LDR divider midpoint (or a potentiometer wiper on A0 for a test),
//         IN1- (pin 6) -> 2.5 V from a divider between 5V and GND (two 10 kOhm resistors),
//         OUT1 (pin 1) -> D2 with a 10 kOhm pull-up to 5V,
//         VCC (pin 3) -> 5V, GND (pin 12) -> GND.
// The sketch reads the output. Without the pull-up the input reads floating values.

const int OUT_PIN = 2;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  bool above = digitalRead(OUT_PIN);
  Serial.print("comparator output: ");
  Serial.println(above ? "HIGH (IN1+ above IN1-)" : "LOW (IN1+ below IN1-)");
  delay(500);
}
""", wiring=[W("OUT1", "D2"), W("GND", "GND_2"), W("VCC", "5V")],
     interfaces=("Analog",))

# ------------------------------------------------------------------ NE556
chip("ne556", "NE556 dual timer", "Two 555 timers in one 14-pin chip. Each one can make one pulse or a steady square wave.",
     [pn("DISCH1", 1, "io", "DISCH (A)", "Discharge output of timer A: open collector, pulls the timing capacitor to GND."),
      pn("THRES1", 2, "sig_in", "THRES (A)", "Threshold input of timer A. Above 2/3 VCC it ends the timing pulse."),
      pn("CONT1", 3, "sig_in", "CONT (A)", "Control voltage of timer A. Leave open or put a 10 nF capacitor to GND."),
      pn("RST1", 4, "sig_in", "RESET (A)", "Reset of timer A. LOW forces its output LOW. Tie to VCC when not used."),
      pn("OUT1", 5, "sig_out", "OUT (A)", "Output of timer A. Can source or sink about 200 mA (datasheet current limit).", drives_v="vcc"),
      pn("TRIG1", 6, "sig_in", "TRIG (A)", "Trigger of timer A. Pulling it below 1/3 VCC starts the pulse."),
      GND(7),
      pn("TRIG2", 8, "sig_in", "TRIG (B)", "Trigger of timer B."),
      pn("OUT2", 9, "sig_out", "OUT (B)", "Output of timer B.", drives_v="vcc"),
      pn("RST2", 10, "sig_in", "RESET (B)", "Reset of timer B. LOW forces its output LOW."),
      pn("CONT2", 11, "sig_in", "CONT (B)", "Control voltage of timer B."),
      pn("THRES2", 12, "sig_in", "THRES (B)", "Threshold input of timer B."),
      pn("DISCH2", 13, "io", "DISCH (B)", "Discharge output of timer B: open collector."),
      pn("VCC", 14, "power", "VCC", "Supply, 4.5 to 16 V. Put a 100 nF capacitor from here to GND, close to the chip.", accepts=[4.5, 16.0])],
     "NE556", "TI", "Two 555 timers sharing one supply. Each timer has its own threshold, trigger, discharge and output pins.",
     [["Supply", "4.5 to 16 V (NE556)"], ["Timers", "2, separate pins"], ["Output", "about 200 mA sourced or sunk"], ["Package", "DIP-14"]],
     ["Pin 1 and pin 13 are the discharge pins of the two timers; the 556 is two 555s with the pins numbered 1 to 7 and 8 to 14.",
      "Monostable pulse width is tw = 1.1 x R x C (datasheet formula). With 10 kOhm and 10 uF it is about 0.11 s.",
      "Tie unused RESET pins to VCC so the timer does not stop by accident.",
      "The NE556 is not the NE555: it has two timers and a different pinout, so do not swap one for the other."],
     S("TI NE556 datasheet (PDF)", TI + "ne556.pdf", "pin table, supply range, pulse width formula"),
     "Make a one-shot pulse", "oneshot_ne556", """
// NE556 timer A as a one-shot: a LOW pulse from D2 starts a timed output pulse on OUT (A).
// Wiring: TRIG (A) pin 6 <- D2 through a 10 kOhm pull-up to 5V (idle HIGH),
//         OUT (A) pin 5 -> D3 (read), RESET (A) pin 4 -> 5V, CONT (A) pin 3 -> nothing (or 10 nF to GND),
//         THRES (A) pin 2 and DISCH (A) pin 1 -> timing RC (R = 10 kOhm from 5V to pin 2, C = 10 uF from pin 2 to GND).
//         Timer B pins 8 to 13 are not used: tie RESET (B) pin 10 to 5V and leave the rest open.
//         VCC pin 14 -> 5V, GND pin 7 -> GND.
// Pulse width = 1.1 x 10 kOhm x 10 uF, about 0.11 s.

const int TRIG_PIN = 2;
const int OUT_PIN = 3;

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, HIGH);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(TRIG_PIN, LOW);      // falling edge starts the pulse
  delay(5);
  digitalWrite(TRIG_PIN, HIGH);
  unsigned long start = millis();
  while (digitalRead(OUT_PIN) == LOW && millis() - start < 50) { }
  while (digitalRead(OUT_PIN) == HIGH) { }
  Serial.print("pulse length ms: ");
  Serial.println(millis() - start);
  delay(1000);
}
""", wiring=[W("TRIG1", "D2", via="10 kOhm"), W("OUT1", "D3"), W("RST1", "5V", tie=True), W("RST2", "5V", tie=True),
             W("VCC", "5V"), W("GND", "GND_1")],
     interfaces=("Timer",))

# ------------------------------------------------------------------ OPA2134
chip("opa2134", "OPA2134 audio op-amp", "Two low-noise audio op amps in one chip, for preamps and active filters.",
     [pn("OUTA", 1, "sig_out", "OUT A", "Output of amplifier A.", drives_v="vcc"),
      pn("INAM", 2, "lead", "-IN A", "Inverting input of amplifier A. Feedback resistor goes from here to OUT A."),
      pn("INAP", 3, "lead", "+IN A", "Non-inverting input of amplifier A."),
      GND(4, "VN", "V-", "Negative supply. Ground it for a single-supply circuit."),
      pn("INBP", 5, "lead", "+IN B", "Non-inverting input of amplifier B."),
      pn("INBM", 6, "lead", "-IN B", "Inverting input of amplifier B."),
      pn("OUTB", 7, "sig_out", "OUT B", "Output of amplifier B.", drives_v="vcc"),
      pn("VP", 8, "power", "V+", "Positive supply. The datasheet's absolute maximum for the total supply (V+ to V-) is 36 V.", accepts=[5.0, 36.0])],
     "OPA2134", "TI", "A dual, low-distortion op amp with a high slew rate; designed for audio signal paths.",
     [["Supply", "up to 36 V total (absolute maximum)"], ["Amplifiers", "2"], ["Package", "DIP-8"]],
     ["Its input pins are clamped to the supply rails. A signal more than 0.5 V beyond a rail needs a series resistor.",
      "On a single supply, V- must be at GND, and the inputs must stay between V- and V+. Check the datasheet's input range before biasing it mid-rail.",
      "It is a precision audio part: it costs more than a TL072, so use it where noise matters."],
     S("TI OPA2134 datasheet (PDF)", TI + "opa2134.pdf", "pin table, supply limit, input clamp note"),
     "Read an amplifier output", "amp_opa2134", """
// OPA2134 amplifier A as a non-inverting amplifier with gain 11 (1 + 10k / 1k).
// Wiring: V+ (pin 8) -> 9V (or 5V for a single 5 V supply), V- (pin 4) -> GND,
//         +IN A (pin 3) -> the signal, -IN A (pin 2) -> 1 kOhm to GND and 10 kOhm to OUT A (pin 1),
//         OUT A (pin 1) -> A0 through a 10 kOhm resistor (the Uno reads 0 to 5 V).
// Only apply a 9 V supply if the Uno's A0 is protected by the resistor and the signal stays within 0 to 5 V.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("output V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
""", wiring=[W("OUTA", "A0", via="10 kOhm"), W("VN", "GND_2"), W("VP", "5V")],
     interfaces=("Analog",))

# ------------------------------------------------------------------ TL074
chip("tl074", "TL074 quad JFET op-amp", "Four JFET-input op amps in one 14-pin chip. Very high input resistance, good for sensors that give tiny currents.",
     [pn("OUT1", 1, "sig_out", "1OUT", "Output of amplifier 1.", drives_v="vcc"),
      pn("IN1M", 2, "lead", "1IN-", "Inverting input of amplifier 1."),
      pn("IN1P", 3, "lead", "1IN+", "Non-inverting input of amplifier 1."),
      pn("VCCP", 4, "power", "VCC+", "Positive supply. The datasheet's absolute maximum for the total supply is 36 V.", accepts=[5.0, 36.0]),
      pn("IN2P", 5, "lead", "2IN+", "Non-inverting input of amplifier 2."),
      pn("IN2M", 6, "lead", "2IN-", "Inverting input of amplifier 2."),
      pn("OUT2", 7, "sig_out", "2OUT", "Output of amplifier 2.", drives_v="vcc"),
      pn("OUT3", 8, "sig_out", "3OUT", "Output of amplifier 3.", drives_v="vcc"),
      pn("IN3M", 9, "lead", "3IN-", "Inverting input of amplifier 3."),
      pn("IN3P", 10, "lead", "3IN+", "Non-inverting input of amplifier 3."),
      GND(11, "VCCM", "VCC-", "Negative supply. Ground it for a single-supply circuit."),
      pn("IN4P", 12, "lead", "4IN+", "Non-inverting input of amplifier 4."),
      pn("IN4M", 13, "lead", "4IN-", "Inverting input of amplifier 4."),
      pn("OUT4", 14, "sig_out", "4OUT", "Output of amplifier 4.", drives_v="vcc")],
     "TL074", "TI", "Four JFET-input op amps. The inputs draw almost no current, so they suit high-impedance sensors.",
     [["Supply", "up to 36 V total (absolute maximum)"], ["Amplifiers", "4"], ["Inputs", "JFET"], ["Package", "DIP-14"]],
     ["A JFET input is not a rail-to-rail input: keep the input voltages a few volts away from the supply rails.",
      "Check the Recommended Operating Conditions for the minimum supply before running it from 5 V; the 5 V rail is often too low for a TL07x.",
      "Unused amplifiers: tie the inputs to a defined voltage and leave the output open, or follow the datasheet's unused-amplifier note.",
      "It is a general-purpose part. For a precision or low-noise signal path, a dedicated part is a better choice."],
     S("TI TL074 datasheet (PDF)", TI + "tl074.pdf", "pin table, absolute maximum supply"),
     "Read an amplifier output", "amp_tl074", """
// TL074 amplifier 1 as a voltage follower (output = input).
// Wiring: VCC+ (pin 4) -> +9 V, VCC- (pin 11) -> GND (a 9 V battery, or a split supply as the datasheet allows),
//         1IN+ (pin 3) -> sensor signal (0 to 5 V), 1IN- (pin 2) -> 1OUT (pin 1) (feedback),
//         1OUT (pin 1) -> A0 through 10 kOhm (the Uno reads 0 to 5 V).
// The Uno's 5 V pin is not used for VCC+ here: check the datasheet's minimum supply before you choose one.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("follower output V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
""", wiring=[W("OUT1", "A0", via="10 kOhm"), W("VCCM", "GND_1")],
     interfaces=("Analog",))

# ------------------------------------------------------------------ TL082
chip("tl082", "TL082 dual JFET op-amp", "Two JFET-input op amps in one 8-pin chip: a cheaper, dual sibling of the TL072 family.",
     [pn("OUT1", 1, "sig_out", "1OUT", "Output of amplifier 1.", drives_v="vcc"),
      pn("IN1M", 2, "lead", "1IN-", "Inverting input of amplifier 1."),
      pn("IN1P", 3, "lead", "1IN+", "Non-inverting input of amplifier 1."),
      GND(4, "VCCM", "VCC-", "Negative supply. Ground it for a single-supply circuit."),
      pn("IN2P", 5, "lead", "2IN+", "Non-inverting input of amplifier 2."),
      pn("IN2M", 6, "lead", "2IN-", "Inverting input of amplifier 2."),
      pn("OUT2", 7, "sig_out", "2OUT", "Output of amplifier 2.", drives_v="vcc"),
      pn("VCCP", 8, "power", "VCC+", "Positive supply. The datasheet's absolute maximum for the total supply is 36 V.", accepts=[5.0, 36.0])],
     "TL082", "TI", "Two JFET-input op amps in one DIP-8 package. Same pinout as the TL072.",
     [["Supply", "up to 36 V total (absolute maximum)"], ["Amplifiers", "2"], ["Inputs", "JFET"], ["Package", "DIP-8"]],
     ["Same 8-pin layout as the TL072, so a TL072 socket can take a TL082; the datasheet's specs for each part differ, so check them before swapping.",
      "JFET inputs are not rail-to-rail: keep the input voltages a few volts away from the rails.",
      "Check the minimum supply in the Recommended Operating Conditions before you run it from 5 V.",
      "Its unused input must be tied to a defined voltage, not left floating."],
     S("TI TL082 datasheet (PDF)", TI + "tl082.pdf", "pin table, absolute maximum supply"),
     "Read an amplifier output", "amp_tl082", """
// TL082 amplifier 1 as a voltage follower.
// Wiring: VCC+ (pin 8) -> +9 V, VCC- (pin 4) -> GND, 1IN+ (pin 3) -> the signal,
//         1IN- (pin 2) -> 1OUT (pin 1) (feedback), 1OUT (pin 1) -> A0 through 10 kOhm.
// Check the datasheet's minimum supply before choosing the rail.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("follower output V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
""", wiring=[W("OUT1", "A0", via="10 kOhm"), W("VCCM", "GND_1")],
     interfaces=("Analog",))

# ------------------------------------------------------------------ TL084
chip("tl084", "TL084 quad JFET op-amp", "Four JFET-input op amps in one 14-pin chip. Same pinout as the TL074.",
     [pn("OUT1", 1, "sig_out", "1OUT", "Output of amplifier 1.", drives_v="vcc"),
      pn("IN1M", 2, "lead", "1IN-", "Inverting input of amplifier 1."),
      pn("IN1P", 3, "lead", "1IN+", "Non-inverting input of amplifier 1."),
      pn("VCCP", 4, "power", "VCC+", "Positive supply. The datasheet's absolute maximum for the total supply is 36 V.", accepts=[5.0, 36.0]),
      pn("IN2P", 5, "lead", "2IN+", "Non-inverting input of amplifier 2."),
      pn("IN2M", 6, "lead", "2IN-", "Inverting input of amplifier 2."),
      pn("OUT2", 7, "sig_out", "2OUT", "Output of amplifier 2.", drives_v="vcc"),
      pn("OUT3", 8, "sig_out", "3OUT", "Output of amplifier 3.", drives_v="vcc"),
      pn("IN3M", 9, "lead", "3IN-", "Inverting input of amplifier 3."),
      pn("IN3P", 10, "lead", "3IN+", "Non-inverting input of amplifier 3."),
      GND(11, "VCCM", "VCC-", "Negative supply. Ground it for a single-supply circuit."),
      pn("IN4P", 12, "lead", "4IN+", "Non-inverting input of amplifier 4."),
      pn("IN4M", 13, "lead", "4IN-", "Inverting input of amplifier 4."),
      pn("OUT4", 14, "sig_out", "4OUT", "Output of amplifier 4.", drives_v="vcc")],
     "TL084", "TI", "Four JFET-input op amps with the same pinout as the TL074.",
     [["Supply", "up to 36 V total (absolute maximum)"], ["Amplifiers", "4"], ["Inputs", "JFET"], ["Package", "DIP-14"]],
     ["Same 14-pin layout as the TL074, so the two can be swapped in a board; their datasheet limits should still be checked.",
      "JFET inputs are not rail-to-rail: keep the input voltages a few volts away from the rails.",
      "Check the minimum supply in the Recommended Operating Conditions before you run it from 5 V.",
      "Unused amplifiers: tie the inputs to a defined voltage and leave the output open."],
     S("TI TL084 datasheet (PDF)", TI + "tl084.pdf", "pin table, absolute maximum supply"),
     "Read an amplifier output", "amp_tl084", """
// TL084 amplifier 1 as a voltage follower.
// Wiring: VCC+ (pin 4) -> +9 V, VCC- (pin 11) -> GND, 1IN+ (pin 3) -> the signal,
//         1IN- (pin 2) -> 1OUT (pin 1) (feedback), 1OUT (pin 1) -> A0 through 10 kOhm.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("follower output V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
""", wiring=[W("OUT1", "A0", via="10 kOhm"), W("VCCM", "GND_1")],
     interfaces=("Analog",))
