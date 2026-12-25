"""Batch timore_1 (ti-more): TI through-hole op-amps, a comparator, a Norton amp, a 556 timer and a CD4000B buffer.

Pin numbers and names were read from the TI datasheet figures (rendered with PyMuPDF and read by eye) or from
pin-function tables in the same datasheet (https://www.ti.com/lit/ds/symlink/<part>.pdf). Supply ranges come from
each datasheet's recommended operating conditions table, features list or related-products table, as noted per part.
Package geometry: KiCad Package_DIP footprints (2.54 mm pitch, 7.62 mm row spacing)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
DIPF = {8: "DIP-8_W7.62mm", 14: "DIP-14_W7.62mm"}
UNO_WIRE = lambda p, to, tie=False: dict(dict(pin=p, to=f"{UNO}:{to}"), **({"tie": True} if tie else {}))


def P(pid, name, kind, text, n, **kw):
    """One DIP pin. n is the pin number in the datasheet's top-view figure."""
    if kind == "sig_out":
        return pin(pid, name, "sig_out", text, [f"pin {n}"], drives_v="vcc")
    if kind == "sig_in":
        return pin(pid, name, "sig_in", text, [f"pin {n}"])
    if kind == "lead":
        return pin(pid, name, "lead", text, [f"pin {n}"])
    if kind == "gnd":
        return pin(pid, name, "gnd", text, [f"pin {n}"])
    if kind == "power":
        return pin(pid, name, "power", text, [f"pin {n}", kw["range_tag"]], accepts=kw["accepts"])
    if kind == "nc":
        return pin(pid, name, "nc", text, [f"pin {n}"])
    raise ValueError(kind)


def chip(cid, name, summary, pins, label, sub, inside, specs, gotchas, ti_pdf, code_title, sketch_name, sketch,
         wiring=None, interfaces=("Analog",), model_extra=""):
    n = len(pins)
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30], specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's {DIPF[n]} footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and marking are approximate. "
                             "Pin names and numbering follow the TI datasheet's top-view figure (pin 1 at the notch)." + model_extra),
                sources=[S(f"TI {label} datasheet (PDF)", TI + ti_pdf, "pin numbers and names, supply range, function"),
                         kicad(f"Package_DIP.pretty/{DIPF[n]}.kicad_mod", "package outline, pin spacing")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


OPAMP_SKETCH = """
// Read the output of an op-amp stage on A0 and print it in volts.
// Wiring: OUT1 -> A0, V+ -> 5V, V- -> GND. Build the amplifier circuit from the datasheet's application section first.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(500);
}
"""

# ---------------------------------------------------------------- OPA2227 (dual, DIP-8)
chip("opa2227", "OPA2227 dual precision op-amp",
     "Two precision op-amps in one 8-pin package. Very low offset and drift, so a small signal read through it stays accurate.",
     [P("OUTA", "OUT A", "sig_out", "Output of amplifier A.", 1),
      P("INAM", "-IN A", "sig_in", "Inverting input of amplifier A.", 2),
      P("INAP", "+IN A", "sig_in", "Non-inverting input of amplifier A.", 3),
      P("VM", "V-", "gnd", "Negative supply. Ground for single-supply use.", 4),
      P("INBP", "+IN B", "sig_in", "Non-inverting input of amplifier B.", 5),
      P("INBM", "-IN B", "sig_in", "Inverting input of amplifier B.", 6),
      P("OUTB", "OUT B", "sig_out", "Output of amplifier B.", 7),
      P("VP", "V+", "power", "Positive supply. 4.5 to 36 V single supply (datasheet).", 8,
        range_tag="4.5-36 V", accepts=[4.5, 36.0])],
     "OPA2227P", "TI", "Two precision op-amps in the same package as the OPA227 single.",
     [["Supply", "4.5 to 36 V single, +-2.25 to +-18 V dual (datasheet)"], ["Amplifiers", "2"], ["Package", "DIP-8 (PDIP, P)"]],
     ["Pin order: OUT A is pin 1, V- is pin 4 and V+ is pin 8. Count from the notch: it is easy to swap the two outputs.",
      "Pin 4 is V-. On a single supply it goes to GND, not to the 5 V pin.",
      "Output and input ranges are not rail-to-rail at 5 V: check the datasheet's output voltage limits before you rely on the output near 0 V or 5 V.",
      "Tie the input of an unused amplifier to a fixed voltage. Do not leave it floating."],
     "opa2227.pdf", "Read an op-amp output", "ti_opa2227", OPAMP_SKETCH,
     wiring=[UNO_WIRE("OUTA", "A0"), UNO_WIRE("VP", "5V"), UNO_WIRE("VM", "GND_1")])

# ---------------------------------------------------------------- TLC2272 (dual, DIP-8)
chip("tlc2272", "TLC2272 dual low-power CMOS op-amp",
     "Two low-power op-amps that run from a single supply. Good for battery sensors and small signal conditioning.",
     [P("OUTA", "1OUT", "sig_out", "Output of amplifier 1.", 1),
      P("INAM", "1IN-", "sig_in", "Inverting input of amplifier 1.", 2),
      P("INAP", "1IN+", "sig_in", "Non-inverting input of amplifier 1.", 3),
      P("VM", "VDD-/GND", "gnd", "Negative supply. Ground for single-supply use.", 4),
      P("INBP", "2IN+", "sig_in", "Non-inverting input of amplifier 2.", 5),
      P("INBM", "2IN-", "sig_in", "Inverting input of amplifier 2.", 6),
      P("OUTB", "2OUT", "sig_out", "Output of amplifier 2.", 7),
      P("VP", "VDD+", "power", "Positive supply. 4.4 to 16 V single supply (datasheet).", 8,
        range_tag="4.4-16 V", accepts=[4.4, 16.0])],
     "TLC2272", "TI", "Two CMOS op-amps with low quiescent current.",
     [["Supply", "4.4 to 16 V single, +-2.2 to +-8 V dual (datasheet)"], ["Amplifiers", "2"], ["Package", "DIP-8"]],
     ["Minimum supply is 4.4 V: fine on a 5 V Uno, out of range on a 3.3 V board.",
      "Pin 4 is VDD- (GND on a single supply). Pin 8 is VDD+. Do not swap them.",
      "Tie the inputs of an unused amplifier to a fixed voltage instead of leaving them open."],
     "tlc2272.pdf", "Read an op-amp output", "ti_tlc2272", OPAMP_SKETCH,
     wiring=[UNO_WIRE("OUTA", "A0"), UNO_WIRE("VP", "5V"), UNO_WIRE("VM", "GND_1")])

# ---------------------------------------------------------------- TLC2274 (quad, DIP-14)
chip("tlc2274", "TLC2274 quad low-power CMOS op-amp",
     "Four low-power op-amps in one 14-pin package. Same family as the TLC2272, with four amplifiers.",
     [P("OUTA", "1OUT", "sig_out", "Output of amplifier 1.", 1),
      P("INAM", "1IN-", "sig_in", "Inverting input of amplifier 1.", 2),
      P("INAP", "1IN+", "sig_in", "Non-inverting input of amplifier 1.", 3),
      P("VP", "VDD+", "power", "Positive supply. 4.4 to 16 V single supply (datasheet).", 4,
        range_tag="4.4-16 V", accepts=[4.4, 16.0]),
      P("INBP", "2IN+", "sig_in", "Non-inverting input of amplifier 2.", 5),
      P("INBM", "2IN-", "sig_in", "Inverting input of amplifier 2.", 6),
      P("OUTB", "2OUT", "sig_out", "Output of amplifier 2.", 7),
      P("OUTC", "3OUT", "sig_out", "Output of amplifier 3.", 8),
      P("INCM", "3IN-", "sig_in", "Inverting input of amplifier 3.", 9),
      P("INCP", "3IN+", "sig_in", "Non-inverting input of amplifier 3.", 10),
      P("VM", "VDD-", "gnd", "Negative supply. Ground for single-supply use.", 11),
      P("INDP", "4IN+", "sig_in", "Non-inverting input of amplifier 4.", 12),
      P("INDM", "4IN-", "sig_in", "Inverting input of amplifier 4.", 13),
      P("OUTD", "4OUT", "sig_out", "Output of amplifier 4.", 14)],
     "TLC2274", "TI", "Four CMOS op-amps with low quiescent current.",
     [["Supply", "4.4 to 16 V single, +-2.2 to +-8 V dual (datasheet)"], ["Amplifiers", "4"], ["Package", "DIP-14"]],
     ["Pin 4 is VDD+ and pin 11 is VDD-: the supply pins are not at the ends of the chip.",
      "Pin 11 is GND on a single supply. Four amplifiers share one supply pin pair, so one bad wire affects all four.",
      "Minimum supply is 4.4 V: fine on a 5 V Uno, out of range on a 3.3 V board."],
     "tlc2274.pdf", "Read an op-amp output", "ti_tlc2274", OPAMP_SKETCH,
     wiring=[UNO_WIRE("OUTA", "A0"), UNO_WIRE("VP", "5V"), UNO_WIRE("VM", "GND_1")])

# ---------------------------------------------------------------- TL062 (dual JFET, DIP-8)
chip("tl062", "TL062 dual JFET op-amp",
     "Two JFET-input op-amps that draw almost no input current. Used where the source has a high impedance.",
     [P("OUTA", "1OUT", "sig_out", "Output of amplifier 1.", 1),
      P("INAM", "1IN-", "sig_in", "Inverting input of amplifier 1.", 2),
      P("INAP", "1IN+", "sig_in", "Non-inverting input of amplifier 1.", 3),
      P("VM", "VCC-", "gnd", "Negative supply, -5 to -15 V (datasheet). Not GND on a 5 V Uno.", 4),
      P("INBP", "2IN+", "sig_in", "Non-inverting input of amplifier 2.", 5),
      P("INBM", "2IN-", "sig_in", "Inverting input of amplifier 2.", 6),
      P("OUTB", "2OUT", "sig_out", "Output of amplifier 2.", 7),
      P("VP", "VCC+", "power", "Positive supply, +5 to +15 V (datasheet).", 8,
        range_tag="+5 to +15 V", accepts=[5.0, 15.0])],
     "TL062", "TI", "Two JFET-input op-amps.",
     [["Supply", "+5 to +15 V and -5 to -15 V (dual supply, datasheet recommended range)"], ["Amplifiers", "2"], ["Package", "DIP-8"]],
     ["This is a dual-supply part: its recommended range needs a positive and a negative rail. A single 5 V pin cannot power it.",
      "Never connect its output straight to an Arduino pin: on a +-15 V supply the output can swing well below 0 V and above 5 V. Scale it with a divider and clamp it first.",
      "Pin 4 is VCC- and pin 8 is VCC+. The negative rail is not GND.",
      "The inputs are JFET: keep them away from the rails, and leave the inputs of an unused amplifier tied to a fixed voltage."],
     "tl062.pdf", "Read an op-amp output", "ti_tl062", OPAMP_SKETCH,
     wiring=[], model_extra=" No wiring example: on its +-5 to +-15 V bench supply the output can swing far outside the Uno's 0-5 V input range.")

# ---------------------------------------------------------------- TL064 (quad JFET, DIP-14)
chip("tl064", "TL064 quad JFET op-amp",
     "Four JFET-input op-amps in one 14-pin package. The quad version of the TL062.",
     [P("OUTA", "1OUT", "sig_out", "Output of amplifier 1.", 1),
      P("INAM", "1IN-", "sig_in", "Inverting input of amplifier 1.", 2),
      P("INAP", "1IN+", "sig_in", "Non-inverting input of amplifier 1.", 3),
      P("VP", "VCC+", "power", "Positive supply, +5 to +15 V (datasheet).", 4,
        range_tag="+5 to +15 V", accepts=[5.0, 15.0]),
      P("INBP", "2IN+", "sig_in", "Non-inverting input of amplifier 2.", 5),
      P("INBM", "2IN-", "sig_in", "Inverting input of amplifier 2.", 6),
      P("OUTB", "2OUT", "sig_out", "Output of amplifier 2.", 7),
      P("OUTC", "3OUT", "sig_out", "Output of amplifier 3.", 8),
      P("INCM", "3IN-", "sig_in", "Inverting input of amplifier 3.", 9),
      P("INCP", "3IN+", "sig_in", "Non-inverting input of amplifier 3.", 10),
      P("VM", "VCC-", "gnd", "Negative supply, -5 to -15 V (datasheet). Not GND on a 5 V Uno.", 11),
      P("INDP", "4IN+", "sig_in", "Non-inverting input of amplifier 4.", 12),
      P("INDM", "4IN-", "sig_in", "Inverting input of amplifier 4.", 13),
      P("OUTD", "4OUT", "sig_out", "Output of amplifier 4.", 14)],
     "TL064", "TI", "Four JFET-input op-amps.",
     [["Supply", "+5 to +15 V and -5 to -15 V (dual supply, datasheet recommended range)"], ["Amplifiers", "4"], ["Package", "DIP-14"]],
     ["Dual-supply part: it needs a positive and a negative rail. Pin 11 is VCC-, not GND.",
      "Never connect its output straight to an Arduino pin: on a +-15 V supply the output can swing well below 0 V and above 5 V. Scale it with a divider and clamp it first.",
      "Pin 4 is VCC+ and pin 11 is VCC-. Check the notch before wiring the rails.",
      "Keep the JFET inputs away from the rails. Tie the inputs of unused amplifiers to a fixed voltage."],
     "tl064.pdf", "Read an op-amp output", "ti_tl064", OPAMP_SKETCH,
     wiring=[], model_extra=" No wiring example: on its +-5 to +-15 V bench supply the output can swing far outside the Uno's 0-5 V input range.")

# ---------------------------------------------------------------- LM6142 (dual rail-to-rail, DIP-8)
chip("lm6142", "LM6142 dual rail-to-rail op-amp",
     "Two op-amps that swing close to both supply rails. Good for reading a sensor on a single 5 V supply.",
     [P("OUTA", "OUT A", "sig_out", "Output of amplifier A. Rail-to-rail output.", 1),
      P("INAM", "-IN A", "sig_in", "Inverting input of amplifier A.", 2),
      P("INAP", "+IN A", "sig_in", "Non-inverting input of amplifier A.", 3),
      P("VM", "V-", "gnd", "Negative supply. Ground for single-supply use.", 4),
      P("INBP", "+IN B", "sig_in", "Non-inverting input of amplifier B.", 5),
      P("INBM", "-IN B", "sig_in", "Inverting input of amplifier B.", 6),
      P("OUTB", "OUT B", "sig_out", "Output of amplifier B.", 7),
      P("VP", "V+", "power", "Positive supply. 2.7 to 32 V (datasheet).", 8,
        range_tag="2.7-32 V", accepts=[2.7, 32.0])],
     "LM6142", "TI", "Two rail-to-rail input and output op-amps, 2.7 to 32 V.",
     [["Supply", "2.7 to 32 V (datasheet recommended range)"], ["Inputs", "rail-to-rail"], ["Output", "rail-to-rail"], ["Package", "DIP-8 (PDIP)"]],
     ["Rail-to-rail means the output can get close to 0 V and to the supply, but it is not exactly at the rail: read the output swing spec for the load you use.",
      "Pin 4 is V- and goes to GND on a single supply, not to a 5 V pin.",
      "Tie the inputs of an unused amplifier to a fixed voltage. Do not leave them floating."],
     "lm6142.pdf", "Read an op-amp output", "ti_lm6142", OPAMP_SKETCH,
     wiring=[UNO_WIRE("OUTA", "A0"), UNO_WIRE("VP", "5V"), UNO_WIRE("VM", "GND_1")])

# ---------------------------------------------------------------- LM392 (op-amp + comparator, DIP-8)
COMP_SKETCH = """
// Read the LM392 comparator output on D2 and print whether the input on A1 is above ground.
// Wiring: OUTPUT A (pin 1) -> D2, IN A+ (pin 3) -> A1, IN A- (pin 2) tied to GND, V+ -> 5V, GND -> GND.
// Pin 7 (the op-amp output) is not used in this sketch.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT);
}

void loop() {
  int level = digitalRead(2);
  Serial.println(level ? "A1 above ground (output high)" : "A1 below ground (output low)");
  delay(500);
}
"""
chip("lm392", "LM392 op-amp and comparator",
     "One op-amp and one voltage comparator in the same 8-pin package. The comparator gives a digital yes/no from an analog input.",
     [P("OUTA", "OUTPUT A (comparator)", "sig_out", "Output of the comparator. Goes high or low depending on the two inputs.", 1),
      P("INAM", "INVERTING INPUT A", "sig_in", "Inverting input of the comparator.", 2),
      P("INAP", "NONINVERTING INPUT A", "sig_in", "Non-inverting input of the comparator.", 3),
      P("GND", "GND", "gnd", "Ground.", 4),
      P("INBP", "NONINVERTING INPUT B", "sig_in", "Non-inverting input of the op-amp.", 5),
      P("INBM", "INVERTING INPUT B", "sig_in", "Inverting input of the op-amp.", 6),
      P("OUTB", "OUTPUT B (op-amp)", "sig_out", "Output of the op-amp.", 7),
      P("VP", "V+", "power", "Positive supply. 3 to 32 V single supply (datasheet features).", 8,
        range_tag="3-32 V", accepts=[3.0, 32.0])],
     "LM392", "TI", "One comparator and one op-amp in one package.",
     [["Supply", "3 to 32 V single, +-1.5 to +-16 V dual (datasheet features)"], ["Sections", "1 comparator + 1 op-amp"], ["Package", "DIP-8"]],
     ["Pin 1 is the comparator and pin 7 is the op-amp: the two halves are separate circuits in one package. Pin 1 is the one to read for a yes/no answer.",
      "Pin 4 is GND and pin 8 is V+. The op-amp side is not used by the comparator wiring.",
      "A comparator compares two voltages. With its - input tied to GND, the output shows only whether the + input is above or below zero volts."],
     "lm392.pdf", "Read a comparator", "ti_lm392", COMP_SKETCH,
     wiring=[UNO_WIRE("OUTA", "D2"), UNO_WIRE("INAP", "A1"), UNO_WIRE("INAM", "GND_1", True),
             UNO_WIRE("VP", "5V"), UNO_WIRE("GND", "GND_1")])

# ---------------------------------------------------------------- LM359 (dual Norton, DIP-14)
NORTON_SKETCH = """
// Read one LM359 Norton amplifier output (VOUT A, pin 2) on A0 and print it in volts.
// Wiring: VOUT A -> A0, V+ (pin 12) -> 5V, GND A and GND B -> GND.
// The inputs are current inputs (IIN pins): feed them a current through the network from the datasheet, not a voltage.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("VOUT A = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(500);
}
"""
chip("lm359", "LM359 dual Norton amplifier",
     "Two Norton (current-differencing) amplifiers in one chip. Their inputs take a current, not a voltage. Used for high-speed filters and waveform circuits.",
     [P("ISETOUT", "ISET(OUT)", "lead", "Bias-current programming pin on the output side. Set with an external resistor (datasheet).", 1),
      P("VOUTA", "VOUT A", "sig_out", "Output of amplifier A.", 2),
      P("COMPA", "COMP A", "lead", "Frequency compensation pin for amplifier A. Use it only with the compensation network from the datasheet.", 3),
      P("GNDA", "GND A", "gnd", "Ground for amplifier A.", 4),
      P("NC", "NC", "nc", "Not connected.", 5),
      P("IINMA", "IIN(-) A", "lead", "Inverting current input of amplifier A. It takes a current, not a voltage.", 6),
      P("IINPA", "IIN(+) A", "lead", "Non-inverting current input of amplifier A.", 7),
      P("ISETIN", "ISET(IN)", "lead", "Bias-current programming pin on the input side. Pairs with pin 1.", 8),
      P("IINPB", "IIN(+) B", "lead", "Non-inverting current input of amplifier B.", 9),
      P("IINMB", "IIN(-) B", "lead", "Inverting current input of amplifier B.", 10),
      P("GNDB", "GND B", "gnd", "Ground for amplifier B.", 11),
      P("VP", "V+", "power", "Positive supply. 5 to 22 V single supply (datasheet features).", 12,
        range_tag="5-22 V", accepts=[5.0, 22.0]),
      P("COMPB", "COMP B", "lead", "Frequency compensation pin for amplifier B.", 13),
      P("VOUTB", "VOUT B", "sig_out", "Output of amplifier B.", 14)],
     "LM359", "TI", "Two Norton (current-differencing) amplifiers.",
     [["Supply", "5 to 22 V single (datasheet features)"], ["Amplifiers", "2 Norton (current-mode)"], ["Package", "DIP-14 (PDIP)"]],
     ["The inputs are current inputs. Feeding them a voltage directly does nothing useful: the input network sets a current.",
      "Pins 1 and 8 (ISET) and pins 3 and 13 (COMP) set bias and compensation. Leave them alone unless you follow the datasheet's network.",
      "Pin 5 is not connected. Pins 4 and 11 are two separate ground pins, one for each amplifier."],
     "lm359.pdf", "Read a Norton amplifier output", "ti_lm359", NORTON_SKETCH,
     wiring=[UNO_WIRE("VOUTA", "A0"), UNO_WIRE("VP", "5V"), UNO_WIRE("GNDA", "GND_1"), UNO_WIRE("GNDB", "GND_1")],
     model_extra=" Pin 1 is ISET(OUT) and pin 8 is ISET(IN): both are programming pins for the bias current.")

# ---------------------------------------------------------------- LM3900 (quad Norton, DIP-14)
LM3900_SKETCH = """
// Read amplifier 1 output (1OUT, pin 5) on A0 and print it in volts.
// Wiring: 1OUT -> A0, VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// The inputs are current inputs: build the input network from the datasheet so that the input carries a current.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("1OUT = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(500);
}
"""
chip("lm3900", "LM3900 quad Norton amplifier",
     "Four Norton (current-differencing) amplifiers in one 14-pin package. They run from a single supply and take current inputs.",
     [P("IN1P", "1IN+", "lead", "Non-inverting current input of amplifier 1.", 1),
      P("IN2P", "2IN+", "lead", "Non-inverting current input of amplifier 2.", 2),
      P("IN2M", "2IN-", "lead", "Inverting current input of amplifier 2.", 3),
      P("OUT2", "2OUT", "sig_out", "Output of amplifier 2.", 4),
      P("OUT1", "1OUT", "sig_out", "Output of amplifier 1.", 5),
      P("IN1M", "1IN-", "lead", "Inverting current input of amplifier 1.", 6),
      P("GND", "GND", "gnd", "Ground.", 7),
      P("IN3M", "3IN-", "lead", "Inverting current input of amplifier 3.", 8),
      P("OUT3", "3OUT", "sig_out", "Output of amplifier 3.", 9),
      P("OUT4", "4OUT", "sig_out", "Output of amplifier 4.", 10),
      P("IN4M", "4IN-", "lead", "Inverting current input of amplifier 4.", 11),
      P("IN4P", "4IN+", "lead", "Non-inverting current input of amplifier 4.", 12),
      P("IN3P", "3IN+", "lead", "Non-inverting current input of amplifier 3.", 13),
      P("VCC", "VCC", "power", "Positive supply. 4.5 to 32 V single supply (datasheet).", 14,
        range_tag="4.5-32 V", accepts=[4.5, 32.0])],
     "LM3900", "TI", "Four Norton amplifiers (current-mode inputs), from a single supply.",
     [["Supply", "4.5 to 32 V single, 2.2 to 16 V dual (datasheet recommended)"], ["Amplifiers", "4 Norton"], ["Package", "DIP-14 (N)"]],
     ["The inputs take a current. A Norton amp is not a voltage op-amp: the input must be fed through a resistor or a current source.",
      "Pin 7 is GND and pin 14 is VCC. Pin 1 is an input, not a supply.",
      "Pin order is not in sequence: 1IN+ is pin 1 but 3IN+ is pin 13. Check each pin against the notch."],
     "lm3900.pdf", "Read a Norton amplifier output", "ti_lm3900", LM3900_SKETCH,
     wiring=[UNO_WIRE("OUT1", "A0"), UNO_WIRE("VCC", "5V"), UNO_WIRE("GND", "GND_1")])

# ---------------------------------------------------------------- LM2902 (quad, DIP-14, LM324 pinout)
chip("lm2902", "LM2902 quad op-amp (26 V)",
     "Four general-purpose op-amps on one supply. Same pins as the LM324, rated to a lower supply voltage.",
     [P("OUT1", "1OUT", "sig_out", "Output of amplifier 1.", 1),
      P("IN1M", "1IN-", "sig_in", "Inverting input of amplifier 1.", 2),
      P("IN1P", "1IN+", "sig_in", "Non-inverting input of amplifier 1.", 3),
      P("VP", "VCC+", "power", "Positive supply. 3 to 26 V recommended (datasheet).", 4,
        range_tag="3-26 V", accepts=[3.0, 26.0]),
      P("IN2P", "2IN+", "sig_in", "Non-inverting input of amplifier 2.", 5),
      P("IN2M", "2IN-", "sig_in", "Inverting input of amplifier 2.", 6),
      P("OUT2", "2OUT", "sig_out", "Output of amplifier 2.", 7),
      P("OUT3", "3OUT", "sig_out", "Output of amplifier 3.", 8),
      P("IN3M", "3IN-", "sig_in", "Inverting input of amplifier 3.", 9),
      P("IN3P", "3IN+", "sig_in", "Non-inverting input of amplifier 3.", 10),
      P("VM", "VCC-", "gnd", "Negative supply. Ground for single-supply use.", 11),
      P("IN4P", "4IN+", "sig_in", "Non-inverting input of amplifier 4.", 12),
      P("IN4M", "4IN-", "sig_in", "Inverting input of amplifier 4.", 13),
      P("OUT4", "4OUT", "sig_out", "Output of amplifier 4.", 14)],
     "LM2902", "TI", "Four op-amps with the LM324 pinout, rated to 26 V.",
     [["Supply", "3 to 26 V single (datasheet recommended operating conditions; absolute maximum 26 V)"], ["Amplifiers", "4"], ["Package", "DIP-14"]],
     ["Same pinout as the LM324, so the chips swap in a socket. The LM2902 is rated to 26 V, the LM324 to 30 V.",
      "Pin 4 is VCC+ and pin 11 is VCC- (GND on a single supply).",
      "Check the slew rate and bandwidth in the datasheet before you use it on fast signals."],
     "lm2902.pdf", "Read an op-amp output", "ti_lm2902", OPAMP_SKETCH,
     wiring=[UNO_WIRE("OUT1", "A0"), UNO_WIRE("VP", "5V"), UNO_WIRE("VM", "GND_1")])

# ---------------------------------------------------------------- TLC556 (CMOS dual timer, DIP-14)
TLC556_SKETCH = """
// Print the TLC556 output (1OUT, pin 5) on D2 every 300 ms.
// Wiring: VDD (pin 14) -> 5V, GND (pin 7) -> GND, 1OUT (pin 5) -> D2, 1RESET (pin 4) tied to VDD.
// The timing network (resistors and a capacitor on THRES, TRIG, CONT and DISCH) is not on the board.
// Without it the output stays at one level, so this sketch shows a steady level until you add the RC parts.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT);
}

void loop() {
  Serial.println(digitalRead(2) ? "1OUT high" : "1OUT low");
  delay(300);
}
"""
chip("tlc556", "TLC556 CMOS dual timer",
     "Two timers in one 14-pin CMOS package, the low-power version of the 556. Makes a square wave or a one-shot pulse with a resistor and a capacitor.",
     [P("DISCH1", "1DISCH", "lead", "Discharge output for timer 1. Open-collector (datasheet): it pulls low, it does not drive high.", 1),
      P("THRES1", "1THRES", "sig_in", "End-of-timing input for timer 1. Connects to the timing network.", 2),
      P("CONT1", "1CONT", "lead", "Controls the comparator thresholds. Outputs 2/3 VDD. A bypass capacitor to GND is allowed (datasheet).", 3),
      P("RESET1", "1RESET", "sig_in", "Active-low reset for timer 1. Tie it to VDD to keep it running.", 4),
      P("OUT1", "1OUT", "sig_out", "High-current output of timer 1.", 5),
      P("TRIG1", "1TRIG", "sig_in", "Start-of-timing input for timer 1. Connects to the timing network.", 6),
      P("GND", "GND", "gnd", "Ground.", 7),
      P("TRIG2", "2TRIG", "sig_in", "Start-of-timing input for timer 2.", 8),
      P("OUT2", "2OUT", "sig_out", "High-current output of timer 2.", 9),
      P("RESET2", "2RESET", "sig_in", "Active-low reset for timer 2.", 10),
      P("CONT2", "2CONT", "lead", "Control voltage input for timer 2.", 11),
      P("THRES2", "2THRES", "sig_in", "End-of-timing input for timer 2.", 12),
      P("DISCH2", "2DISCH", "lead", "Discharge output for timer 2. Open-collector.", 13),
      P("VDD", "VDD", "power", "Supply, 2 to 15 V (datasheet recommended range).", 14,
        range_tag="2-15 V", accepts=[2.0, 15.0])],
     "TLC556", "TI", "Two CMOS timers in one package.",
     [["Supply", "2 to 15 V (datasheet recommended range)"], ["Timers", "2"], ["Package", "DIP-14"]],
     ["This is the CMOS version of the 556 dual timer. The NE556 in this library is a separate chip with its own supply and output ratings.",
      "THRES and TRIG must be connected to the timing network. Left open they float and the timer does not behave.",
      "RESET is active low. Tie it to VDD for normal running; a low level holds the output low and discharges the timer."],
     "tlc556.pdf", "Watch a timer output", "ti_tlc556", TLC556_SKETCH,
     wiring=[UNO_WIRE("VDD", "5V"), UNO_WIRE("GND", "GND_1"), UNO_WIRE("OUT1", "D2"), UNO_WIRE("RESET1", "5V", True)],
     model_extra=" Only the supply, output and reset are wired: the RC timing network is not part of the wiring list.")

# ---------------------------------------------------------------- CD4041UB (quad true/complement buffer, DIP-14)
BUF_SKETCH = """
// Drive input A of a CD4041UB from D2 and read its true output (E, pin 1) on D3 and its complement output (F, pin 2) on D4.
// Wiring: A (pin 3) -> D2, E (pin 1) -> D3, F (pin 2) -> D4, VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// Unused inputs B (pin 6), C (pin 10) and D (pin 13) are tied to GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  E (true)="); Serial.print(digitalRead(3));
    Serial.print("  F (complement)="); Serial.println(digitalRead(4));
  }
  delay(1000);
}
"""
chip("cd4041ub", "CD4041UB quad true/complement buffer",
     "Four buffers. Each one gives a true output and a complement output from the same input: one pin follows the input, the other is its opposite.",
     [P("E", "E", "sig_out", "True output of buffer A. Follows input A.", 1),
      P("F", "F", "sig_out", "Complement output of buffer A. The opposite of input A.", 2),
      P("A", "A", "sig_in", "Input of buffer A.", 3),
      P("G", "G", "sig_out", "True output of buffer B. Follows input B.", 4),
      P("H", "H", "sig_out", "Complement output of buffer B. The opposite of input B.", 5),
      P("B", "B", "sig_in", "Input of buffer B.", 6),
      P("VSS", "VSS", "gnd", "Ground.", 7),
      P("K", "K", "sig_out", "True output of buffer C. Follows input C.", 8),
      P("L", "L", "sig_out", "Complement output of buffer C. The opposite of input C.", 9),
      P("C", "C", "sig_in", "Input of buffer C.", 10),
      P("M", "M", "sig_out", "True output of buffer D. Follows input D.", 11),
      P("N", "N", "sig_out", "Complement output of buffer D. The opposite of input D.", 12),
      P("D", "D", "sig_in", "Input of buffer D.", 13),
      P("VDD", "VDD", "power", "Supply, 3 to 18 V (datasheet recommended range).", 14,
        range_tag="3-18 V", accepts=[3.0, 18.0])],
     "CD4041UB", "TI", "Quad true/complement CMOS buffer, 3 to 18 V.",
     [["Supply", "3 to 18 V (datasheet recommended range)"], ["Buffers", "4 (true + complement each)"], ["Package", "DIP-14"]],
     ["The true and complement outputs are separate pins: E follows A and F is its opposite. Do not wire two outputs together.",
      "CMOS inputs float high or low at random when left open. Tie every unused input (B, C, D here) to VSS or VDD.",
      "Pin 7 is VSS (GND) and pin 14 is VDD. The recommended range is 3 to 18 V, so a 5 V supply is inside it."],
     "cd4041ub.pdf", "Read true and complement outputs", "ti_cd4041ub", BUF_SKETCH,
     wiring=[UNO_WIRE("A", "D2"), UNO_WIRE("E", "D3"), UNO_WIRE("F", "D4"), UNO_WIRE("VDD", "5V"), UNO_WIRE("VSS", "GND_1"),
             UNO_WIRE("B", "GND_1", True), UNO_WIRE("C", "GND_1", True), UNO_WIRE("D", "GND_1", True)],
     interfaces=("Logic",))

print("timore_1 written")
