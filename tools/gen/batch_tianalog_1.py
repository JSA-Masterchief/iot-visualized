"""Batch tianalog_1: TI analog, interface and power ICs in DIP, TO-220 and TO-92 packages.
Pin numbers come from the TI datasheet pin tables (text, or the pin drawing rendered and read).
Supply limits, output currents and other specs come from the same datasheets. Package geometry:
KiCad Package_DIP / Package_TO_SOT_THT footprints, with fam.dip / fam.to220 / fam.to92 helpers."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts

TI = "https://www.ti.com/lit/ds/symlink/"
FQBN = "arduino:avr:uno"
DIP = {8: "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod", 16: "Package_DIP.pretty/DIP-16_W7.62mm.kicad_mod",
       18: "Package_DIP.pretty/DIP-18_W7.62mm.kicad_mod", 20: "Package_DIP.pretty/DIP-20_W7.62mm.kicad_mod",
       28: "Package_DIP.pretty/DIP-28_W7.62mm.kicad_mod"}
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
TO220_5 = kicad("Package_TO_SOT_THT.pretty/TO-220-5_Vertical.kicad_mod", "5-lead spacing (1.7 mm pitch), body outline")
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")
G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def src(file, label, used):
    return S(label, TI + file, used)


def dip(cid, name, summary, pins, label, vendor, inside, specs, gotchas, sources, code_title, sketch_name, sketch,
        interfaces=(), sub="", note=""):
    n = len(pins)
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30] if n <= 16 else [18, 34, 36], specs=specs, pins=pins,
                parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                             "The body outline and marking text are derived from that footprint; the lead shape is approximate. "
                             f"Pin names and numbers follow the {vendor} datasheet. " + note).strip(),
                sources=sources + [kicad(DIP[n], "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def to220(cid, name, summary, pins, label, vendor, specs, gotchas, sources, code_title, sketch_name, sketch,
          tab_text, die_text, note=""):
    five = len(pins) == 5
    fp = "TO-220-5" if five else "TO-220-3"
    data = dict(name=name, category="power", summary=summary, interfaces=[], camera=[30, 26, 44],
                specs=specs, pins=pins,
                parts=[part("tab", "Metal tab", tab_text), part("die", "Regulator chip", die_text)],
                gotchas=gotchas,
                model_notes=(f"Lead spacing and body outline follow KiCad's {fp} footprint; pin order follows the "
                             f"{vendor} datasheet (front view, tab at the back). Tab height and the mounting hole are approximate. " + note).strip(),
                sources=sources + [TO220_5 if five else TO220], code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    text = f'''
    """{name}, TO-220. Units: mm. Lead spacing from KiCad {fp}_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({[p["id"] for p in pins]!r}, {label!r}, pitch={1.7 if five else 2.54})
    kit.export()
    '''
    emit(cid, text, data, sketch_name, sketch)


def to92(cid, name, summary, pins, label, vendor, category, specs, gotchas, sources, code_title, sketch_name, sketch,
         die_text, note=""):
    data = dict(name=name, category=category, summary=summary, interfaces=["Analog"], camera=[18, 30, 32],
                specs=specs, pins=pins, parts=[part("die", "Chip", die_text)], gotchas=gotchas,
                model_notes=("Lead spacing (1.27 mm) follows KiCad's TO-92 footprint. Pins are listed left to right in the order "
                             f"the {vendor} drawing gives, the same convention as the LM35 model. The body shape is approximate. " + note).strip(),
                sources=sources + [TO92], code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    text = f'''
    """{name}, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92({[p["id"] for p in pins]!r}, {label!r})
    kit.export()
    '''
    emit(cid, text, data, sketch_name, sketch)


# =====================================================================================
# LM2907 / LM2917 frequency-to-voltage converters (8-pin DIP)
# =====================================================================================
def fv_pins(supply_text):
    return [
        pin("TACH_P", "TACH+", "sig_in", "Tachometer input, positive side. Feed the pulse train here (from a Hall or variable-reluctance pickup). The input is protected against swings above VCC and below ground (datasheet).", ["pin 1"]),
        pin("CP1", "CP1", "analog", "Charge-pump capacitor pin 1. A capacitor here charges to VCC/2 by a 180 uA current source at the start of each positive half cycle (datasheet).", ["pin 2"]),
        pin("CP2_IN_P", "CP2 / IN+", "analog", "Charge-pump capacitor pin 2. On the 8-pin package this pin is also the op amp's + input (the two share the pin).", ["pin 3"]),
        pin("EMIT", "EMIT", "analog", "Emitter of the output transistor. The output is a floating transistor that can sink or source 50 mA (datasheet).", ["pin 4", "50 mA"]),
        pin("COL", "COL", "analog", "Collector of the output transistor. It needs a pull-up or a load before the voltage can be read.", ["pin 5"]),
        pin("VCC", "V+", "power", supply_text, ["pin 6", "up to 28 V"], accepts=[0.0, 28.0]),
        pin("IN_N", "IN-", "sig_in", "Inverting input of the high-gain op amp.", ["pin 7"]),
        pin("TACH_N", "TACH- / GND", "gnd", "Tachometer reference input. On the 8-pin package it is internally tied to ground, and the datasheet says to tie it to ground externally to set the reference.", ["pin 8"]),
    ]


FV_SPECS = [["Supply", "up to 28 V"], ["Output", "floating transistor, 50 mA sink or source"],
            ["Conversion", "Vout = fIN x VCC x R1 x C1 (datasheet)"], ["Linearity", "0.3 % typical"], ["Package", "DIP-8"]]
FV_SKETCH = r"""
// Frequency-to-voltage converter: read the converter output on A0 and print it.
// The output is a floating transistor (COL, pin 5), so it needs a pull-up or a load before the voltage
// can be read. The pulse train goes into TACH+ (pin 1). TACH- (pin 8) must be tied to ground.
const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("Vout = ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(500);
}
"""

dip("lm2907", "LM2907 frequency-to-voltage converter",
    "Turns a pulse train, such as the tooth signal of a speed sensor, into a DC voltage that rises with the frequency. Good for tachometers and speedometers.",
    fv_pins("Supply, up to 28 V. Put a 100 nF capacitor close to this pin. VCC is part of the conversion formula, so a stable supply gives a stable reading."),
    "LM2907", "TI", "Frequency-to-voltage converter: the output voltage rises in proportion to the input frequency.",
    FV_SPECS,
    ["On the 8-pin LM2907, pin 8 (TACH- / GND) must be wired to ground. The datasheet says so, and leaving it open breaks the reference.",
     "The output is a transistor, not a push-pull pin. It only pulls the line up or down, so add a pull-up resistor or a load.",
     "The output voltage depends on VCC (Vout = fIN x VCC x R1 x C1). A noisy supply shows up directly in the reading."],
    [src("lm2907-n.pdf", "TI LM2907-N / LM2917-N datasheet (PDF)", "pinout, supply limit, output stage, conversion formula")],
    "Read the converter output", "lm2907_read", FV_SKETCH, interfaces=("Analog", "Digital pulse"),
    sub="Frequency-to-voltage converter (LM2907)")

dip("lm2917", "LM2917 frequency-to-voltage converter",
    "The same pinout and idea as the LM2907, with an on-chip zener regulator for a more stable conversion.",
    fv_pins("Supply, up to 28 V. The LM2917 has an on-chip zener regulator, so keep the supply within the datasheet range and bypass it close to the pin."),
    "LM2917", "TI", "Frequency-to-voltage converter with an on-chip zener regulator.",
    [["Supply", "up to 28 V"], ["Regulator", "on-chip zener (LM2917 only)"], ["Output", "floating transistor, 50 mA sink or source"],
     ["Conversion", "Vout = fIN x VCC x R1 x C1 (datasheet)"], ["Package", "DIP-8"]],
    ["LM2907 and LM2917 share the 8-pin layout, but the LM2917 adds the zener regulator. Check which one you have before you size the resistor and capacitor.",
     "Pin 8 (TACH- / GND) must be wired to ground on the 8-pin package.",
     "The output stage is a floating transistor: it needs a pull-up or a load to show a voltage."],
    [src("lm2907-n.pdf", "TI LM2907-N / LM2917-N datasheet (PDF)", "pinout, zener regulator on LM2917, output stage, conversion formula")],
    "Read the converter output", "lm2917_read", FV_SKETCH, interfaces=("Analog", "Digital pulse"),
    sub="Frequency-to-voltage converter (LM2917)")

# =====================================================================================
# LM331 voltage-to-frequency converter
# =====================================================================================
dip("lm331", "LM331 voltage-to-frequency converter",
    "Turns a voltage into a train of pulses whose rate is proportional to it. Used for analog-to-digital conversion over long wires and low-cost measurement.",
    [pin("IOUT", "IOUT", "analog", "Current output. Used in the converter's current-output mode (datasheet).", ["pin 1"]),
     pin("IREF", "IREF", "analog", "Reference current input. A resistor sets the full-scale current (datasheet circuit).", ["pin 2"]),
     pin("FOUT", "FOUT", "sig_out", "Frequency output. This output is open collector, so it needs a pull-up resistor to the logic supply.", ["pin 3", "open collector"], drives_v="vcc"),
     G("GND", "GND", "Ground.", ["pin 4"]),
     pin("RC", "RC", "analog", "R-C filter input. The RC network on this pin averages the input.", ["pin 5"]),
     pin("THRESH", "THRESH", "analog", "Threshold input. Part of the one-shot timing network.", ["pin 6"]),
     pin("COMPIN", "COMP IN", "sig_in", "Comparator input.", ["pin 7"]),
     pin("VS", "VS", "power", "Supply, 4.0 V to 40 V (datasheet).", ["pin 8", "4-40 V"], accepts=[4.0, 40.0])],
    "LM331", "TI", "A single-chip voltage-to-frequency converter: the output frequency follows the input voltage.",
    [["Supply", "4.0 V to 40 V"], ["Linearity", "0.01 % maximum (datasheet)"], ["FOUT", "open collector, up to 40 V"],
     ["Package", "DIP-8"]],
    ["FOUT is open collector. Without a pull-up resistor the output never goes high, so nothing counts.",
     "The output is a frequency. Count the pulses over a fixed time (the sketch does one second) to read the value.",
     "The chip works well with a stable reference and a few resistors and capacitors. Follow the datasheet's circuit values."],
    [src("lm331.pdf", "TI LM331 datasheet (PDF)", "pinout, supply range, FOUT output type, linearity")],
    "Count the output pulses", "lm331_count", r"""
// LM331 voltage-to-frequency converter: count the FOUT pulses on D2 for one second and print the rate.
// FOUT (pin 3) is open collector. The Uno's internal pull-up is used here; a 10 kOhm pull-up to 5 V works too.
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(2), countPulse, FALLING);
}

void loop() {
  noInterrupts();
  unsigned long n = pulses;
  pulses = 0;
  interrupts();
  Serial.print("FOUT = ");
  Serial.print(n);
  Serial.println(" Hz");
  delay(1000);
}
""", interfaces=("Analog", "Digital pulse"), sub="Voltage-to-frequency converter")

# =====================================================================================
# LM13700 dual OTA
# =====================================================================================
dip("lm13700", "LM13700 dual operational transconductance amplifier",
    "Two current-controlled amplifiers in one chip. The gain is set by a bias current, not a resistor, so it is used for voltage-controlled amplifiers, filters and oscillators.",
    [pin("AMP_BIAS1", "Amp bias 1", "analog", "Amp bias input for amplifier 1. The bias current into this pin sets its transconductance (gm).", ["pin 1"]),
     pin("DIODE_BIAS1", "Diode bias 1", "analog", "Linearizing diode bias input for amplifier 1.", ["pin 2"]),
     pin("INP1", "IN+ 1", "sig_in", "Positive input of amplifier 1.", ["pin 3"]),
     pin("INN1", "IN- 1", "sig_in", "Negative input of amplifier 1.", ["pin 4"]),
     pin("OUT1", "OUT 1", "analog", "Unbuffered current output of amplifier 1. It needs a load resistor to turn into a voltage.", ["pin 5"]),
     pin("VM", "V-", "power", "Negative supply. The datasheet's absolute maximum is 36 V total, or +/-18 V.", ["pin 6", "-18 V max"], accepts=[-18.0, 0.0]),
     pin("BUF_IN1", "Buffer in 1", "analog", "Input of buffer amplifier 1.", ["pin 7"]),
     pin("BUF_OUT1", "Buffer out 1", "analog", "Output of buffer amplifier 1.", ["pin 8"]),
     pin("BUF_OUT2", "Buffer out 2", "analog", "Output of buffer amplifier 2.", ["pin 9"]),
     pin("BUF_IN2", "Buffer in 2", "analog", "Input of buffer amplifier 2.", ["pin 10"]),
     pin("VP", "V+", "power", "Positive supply. Up to +18 V with a -18 V negative supply (datasheet absolute maximum).", ["pin 11", "18 V max"], accepts=[0.0, 18.0]),
     pin("OUT2", "OUT 2", "analog", "Unbuffered current output of amplifier 2.", ["pin 12"]),
     pin("INN2", "IN- 2", "sig_in", "Negative input of amplifier 2.", ["pin 13"]),
     pin("INP2", "IN+ 2", "sig_in", "Positive input of amplifier 2.", ["pin 14"]),
     pin("DIODE_BIAS2", "Diode bias 2", "analog", "Linearizing diode bias input for amplifier 2.", ["pin 15"]),
     pin("AMP_BIAS2", "Amp bias 2", "analog", "Amp bias input for amplifier 2.", ["pin 16"])],
    "LM13700", "TI", "Two current-controlled amplifiers (OTA) in one chip. The gain comes from a bias current, so you can change it electronically.",
    [["Supply", "36 V total, or +/-18 V (abs max)"], ["Amplifiers", "2, each with a buffer"], ["Output", "current, push-pull"],
     ["Package", "DIP-16"]],
    ["The output is a current. A load resistor (or the buffer) is needed before you get a voltage.",
     "The bias current into the Amp Bias pins sets the gain. Each amplifier needs its own bias network.",
     "Diode bias pins (2 and 15) feed the linearizing diodes. Wire them as the application circuit shows, not to a random rail."],
    [src("lm13700.pdf", "TI LM13700 datasheet (PDF)", "pinout, supply limits, output type")],
    "Read the OTA output", "lm13700_read", r"""
// LM13700 test: read the OTA output (through its load resistor) on A0 and print the voltage.
// The gain is set by the bias current into an Amp Bias pin (datasheet circuit). This sketch only reads the result.
const int OTA_OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(OTA_OUT_PIN) * 5.0 / 1023.0;
  Serial.print("OTA output = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
""", interfaces=("Analog",), sub="Dual OTA")

# =====================================================================================
# LM3914 dot/bar display driver (18-pin)
# =====================================================================================
dip("lm3914", "LM3914 dot/bar LED driver",
    "Ten comparators on one chip. Each one lights an LED when the input passes its step, so a single analog voltage becomes a 10-LED bar or dot display.",
    [pin("LED1", "LED 1", "lead", "LED 1 driver: an open-collector current sink. The LED's anode goes to the supply through a resistor (datasheet).", ["pin 1", "current sink"]),
     pin("VM", "V-", "gnd", "Negative supply. Ground for single-supply use.", ["pin 2"]),
     pin("VP", "V+", "power", "Supply. Absolute maximum 25 V (datasheet). The datasheet's example bar graph runs from 3 V to 15 V.", ["pin 3", "25 V max"], accepts=[3.0, 25.0]),
     pin("DIV_LOW", "DIVIDER (LOW END)", "analog", "Low end of the internal 10-resistor divider. It sets the bottom of the display range (datasheet circuit).", ["pin 4"]),
     pin("SIG_IN", "SIGNAL INPUT", "sig_in", "The voltage to display. Its input operates down to ground (datasheet features). Do not exceed the input limit of +/-35 V.", ["pin 5"]),
     pin("DIV_HIGH", "DIVIDER (HIGH END)", "analog", "High end of the internal divider. It sets the top of the display range (datasheet circuit).", ["pin 6"]),
     pin("REF_OUT", "REFERENCE OUTPUT", "analog", "Internal reference output (datasheet). Use it for the top of the divider.", ["pin 7"]),
     pin("REF_ADJ", "REFERENCE ADJUST", "analog", "Reference adjust input. It sets the reference level (datasheet).", ["pin 8"]),
     pin("MODE", "MODE SELECT", "ctl", "Selects bar or dot display mode (datasheet).", ["pin 9", "bar or dot"]),
     pin("LED10", "LED 10", "lead", "LED 10 driver: open-collector current sink.", ["pin 10"]),
     pin("LED9", "LED 9", "lead", "LED 9 driver: open-collector current sink.", ["pin 11"]),
     pin("LED8", "LED 8", "lead", "LED 8 driver: open-collector current sink.", ["pin 12"]),
     pin("LED7", "LED 7", "lead", "LED 7 driver: open-collector current sink.", ["pin 13"]),
     pin("LED6", "LED 6", "lead", "LED 6 driver: open-collector current sink.", ["pin 14"]),
     pin("LED5", "LED 5", "lead", "LED 5 driver: open-collector current sink.", ["pin 15"]),
     pin("LED4", "LED 4", "lead", "LED 4 driver: open-collector current sink.", ["pin 16"]),
     pin("LED3", "LED 3", "lead", "LED 3 driver: open-collector current sink.", ["pin 17"]),
     pin("LED2", "LED 2", "lead", "LED 2 driver: open-collector current sink.", ["pin 18"])],
    "LM3914", "TI", "Ten-LED bar or dot display driver. Several chips can be chained for 20 to 100 steps.",
    [["LED output", "open-collector current sink, 2 mA to 30 mA (datasheet)"], ["Supply", "3 V to 25 V (absolute maximum 25 V)"],
     ["Chaining", "up to 100 steps"], ["Package", "DIP-18"]],
    ["Each LED needs its own series resistor. The LED current is set by that resistor, not by the chip.",
     "Pin 9 selects bar or dot mode. Do not leave it floating.",
     "Signal input is protected to +/-35 V, but more than 3 mA into pin 5 needs a series resistor (datasheet note)."],
    [src("lm3914.pdf", "TI LM3914 datasheet (PDF)", "pinout (PDIP figure 29), supply limit, LED output range, signal input limits")],
    "Show a voltage as a bar", "lm3914_bar", r"""
// LM3914 bar display check: read the signal (a pot wiper, 0 to 5 V) on A0 and print a 10-step bar.
// Wire the LED display as in the datasheet's 0 to 5 V bar-graph circuit (figure 1, page 2) for the divider and LED resistors.
const int SIG_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(SIG_PIN) * 5.0 / 1023.0;
  int steps = (int)(volts / 5.0 * 10.0 + 0.5);   // 0 to 10 LEDs
  Serial.print(volts, 2);
  Serial.print(" V  ");
  for (int i = 0; i < steps; i++) Serial.print('#');
  Serial.println();
  delay(200);
}
""", interfaces=("Analog",), sub="Dot/bar LED driver")

# =====================================================================================
# LM6132 and TLV2372 dual op amps
# =====================================================================================
dip("lm6132", "LM6132 dual rail-to-rail op amp",
    "Two low-power op amps that swing close to both rails. Good for battery sensors and single-supply circuits.",
    [pin("OUT_A", "OUT A", "sig_out", "Output of amplifier A.", ["pin 1"], drives_v="vcc"),
     pin("INN_A", "-IN A", "sig_in", "Inverting input of amplifier A.", ["pin 2"]),
     pin("INP_A", "+IN A", "sig_in", "Non-inverting input of amplifier A.", ["pin 3"]),
     pin("VM", "V-", "gnd", "Negative supply. Connect to ground for single-supply use.", ["pin 4"]),
     pin("INP_B", "+IN B", "sig_in", "Non-inverting input of amplifier B.", ["pin 5"]),
     pin("INN_B", "-IN B", "sig_in", "Inverting input of amplifier B.", ["pin 6"]),
     pin("OUT_B", "OUT B", "sig_out", "Output of amplifier B.", ["pin 7"], drives_v="vcc"),
     pin("VP", "V+", "power", "Positive supply, 2.7 V minimum and 33 V absolute maximum (datasheet).", ["pin 8", "2.7-33 V"], accepts=[2.7, 33.0])],
    "LM6132", "TI", "Two rail-to-rail op amps with low supply current, good for battery-powered sensor circuits.",
    [["Supply", "2.7 V to 33 V (abs max 33 V)"], ["Input range", "-0.25 V to 5.25 V at 5 V supply (datasheet)"],
     ["Gain-bandwidth", "10 MHz at 20 kHz"], ["Slew rate", "12 V/us"], ["Supply current", "360 uA per amplifier"], ["Package", "DIP-8"]],
    ["Rail-to-rail input means the inputs can go slightly beyond the rails (datasheet range -0.25 V to 5.25 V at 5 V). Keep signals inside that range.",
     "The minimum supply is 2.7 V. A 3.3 V board is fine; a single lithium cell running down to 2.5 V is not.",
     "The LM6134 is the quad version in the same family; its pinout is different."],
    [src("lm6132.pdf", "TI LM6132 / LM6134 datasheet (PDF)", "pinout, supply limits, input range, gain-bandwidth, slew rate, supply current")],
    "Read the op amp output", "lm6132_read", r"""
// LM6132 output check: read amplifier A's output on A0 and print the voltage.
// Wire it as a buffer (OUT A to -IN A) with the input signal on +IN A to test it.
const int OUT_A_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(OUT_A_PIN) * 5.0 / 1023.0;
  Serial.print("OUT A = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
""", interfaces=("Analog",), sub="Dual rail-to-rail op amp")

dip("tlv2372", "TLV2372 dual rail-to-rail op amp",
    "Two 3 MHz op amps that run from 2.7 V to 16 V with rail-to-rail input and output. Low current, good for battery-powered sensing.",
    [pin("OUT1", "1OUT", "sig_out", "Output of amplifier 1.", ["pin 1"], drives_v="vcc"),
     pin("IN1N", "1IN-", "sig_in", "Inverting input of amplifier 1.", ["pin 2"]),
     pin("IN1P", "1IN+", "sig_in", "Non-inverting input of amplifier 1.", ["pin 3"]),
     G("GND", "GND", "Ground.", ["pin 4"]),
     pin("IN2P", "2IN+", "sig_in", "Non-inverting input of amplifier 2.", ["pin 5"]),
     pin("IN2N", "2IN-", "sig_in", "Inverting input of amplifier 2.", ["pin 6"]),
     pin("OUT2", "2OUT", "sig_out", "Output of amplifier 2.", ["pin 7"], drives_v="vcc"),
     pin("VDD", "VDD", "power", "Positive supply, 2.7 V to 16 V (datasheet).", ["pin 8", "2.7-16 V"], accepts=[2.7, 16.0])],
    "TLV2372", "TI", "Two rail-to-rail op amps, 3 MHz, running from 2.7 V to 16 V with about 550 uA per channel.",
    [["Supply", "2.7 V to 16 V"], ["Bandwidth", "3 MHz"], ["Slew rate", "2.4 V/us"], ["Supply current", "550 uA per channel"], ["Package", "DIP-8"]],
    ["The dual TLV2372 has no shutdown pin. The TLV2370 (one channel) has one, so check the part number.",
     "Rail-to-rail output means the output can approach ground and VDD. Check the output swing for your load before you rely on a voltage near the rail.",
     "Unused amplifier: tie its + input to a fixed voltage and leave its output open, so it cannot oscillate."],
    [src("tlv2372.pdf", "TI TLV2370-TLV2375 datasheet (PDF)", "pinout (TLV2372 DIP-8 table), supply range, bandwidth, slew rate, supply current")],
    "Read the op amp output", "tlv2372_read", r"""
// TLV2372 output check: read amplifier 1's output on A0 and print the voltage.
// Wire it as a buffer (1OUT to 1IN-) with the input on 1IN+ to test it.
const int OUT1_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(OUT1_PIN) * 5.0 / 1023.0;
  Serial.print("1OUT = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
""", interfaces=("Analog",), sub="Dual rail-to-rail op amp")

# =====================================================================================
# UC3842 / UC3843 current-mode PWM controllers (8-pin DIP)
# =====================================================================================
def uc_pins(vcc_text, vcc_accepts):
    return [
        pin("COMP", "COMP", "analog", "Error amplifier output and compensation. Connect the compensation network here. Forcing it to ground gives zero duty cycle (datasheet).", ["pin 1"]),
        pin("VFB", "VFB", "sig_in", "Feedback input to the error amplifier. Connect the output-voltage divider here.", ["pin 2"]),
        pin("ISENSE", "ISENSE", "sig_in", "Current sense. Connect to the sense resistor in the MOSFET source. The output pulse ends when this voltage reaches the limit.", ["pin 3"]),
        pin("RT_CT", "RT/CT", "analog", "Oscillator. RT goes to VREF and CT to GND. The frequency is about 1.72 / (RT x CT) (datasheet).", ["pin 4"]),
        G("GND", "GND", "Ground. Power and analog ground share this pin on the 8-pin package.", ["pin 5"]),
        pin("OUT", "OUTPUT", "sig_out", "Gate drive for the power MOSFET. It sources and sinks up to 1 A peak (datasheet).", ["pin 6", "1 A peak"], drives_v="vcc"),
        pin("VCC", "VCC", "power", vcc_text, ["pin 7"], accepts=vcc_accepts),
        pin("VREF", "VREF", "analog", "Internal reference output (datasheet). Use it for the RT resistor and the feedback divider.", ["pin 8", "reference"]),
    ]


UC_SKETCH = r"""
// PWM controller check: count the rising edges on D2 (the OUTPUT pin, through a divider so it stays under 5 V)
// for one second. The switching frequency is about 1.72 / (RT x CT) (datasheet), so compare the printed number.
volatile unsigned long edges = 0;

void countEdge() {
  edges++;
}

void setup() {
  Serial.begin(9600);
  attachInterrupt(digitalPinToInterrupt(2), countEdge, RISING);
}

void loop() {
  noInterrupts();
  unsigned long n = edges;
  edges = 0;
  interrupts();
  Serial.print("Switching frequency = ");
  Serial.print(n / 1000.0, 2);
  Serial.println(" kHz");
  delay(1000);
}
"""

dip("uc3842", "UC3842 current-mode PWM controller",
    "The classic off-line and DC-DC switcher controller: it sets the MOSFET on-time from the output voltage and the current in the switch.",
    uc_pins("Supply. Start-up needs VCC above the 16 V turn-on threshold; the chip shuts off near 10 V. The datasheet's recommended VCC is 30 V or less from a low-impedance source; the clamp is 34 V typical.", [10.0, 30.0]),
    "UC3842", "TI", "Current-mode PWM controller for off-line and DC-DC switching supplies, up to 500 kHz.",
    [["Supply", "VCC on at 16 V, off at 10 V (UVLO)"], ["Max duty cycle", "up to 100 %"], ["Output", "1 A peak totem pole"],
     ["Frequency", "up to 500 kHz"], ["Package", "DIP-8"]],
    ["It has 16 V turn-on and 10 V turn-off, so a 12 V supply will not start it. The UC3843 is the 8.4 V version for DC-DC work.",
     "The timing resistor must not be less than 5 kOhm (datasheet). Lower values break the oscillator.",
     "The UC3842 and UC3843 pinouts are the same. Only the UVLO thresholds differ."],
    [src("uc3842.pdf", "TI UC1842 / UC2842 / UC3842 / UC1843 / UC3843 datasheet (PDF)", "pinout (SOIC/PDIP figure), UVLO thresholds, timing formula, output drive, maximum duty cycle")],
    "Count the switching frequency", "uc3842_freq", UC_SKETCH, interfaces=("PWM",), sub="Current-mode PWM controller")

dip("uc3843", "UC3843 current-mode PWM controller",
    "The DC-DC version of the UC3842: the same pinout, with lower start-up thresholds that suit a 12 V or 5 V input.",
    uc_pins("Supply. Start-up needs VCC above 8.4 V; the chip shuts off below 7.6 V. The datasheet's recommended VCC is 30 V or less from a low-impedance source.", [8.4, 30.0]),
    "UC3843", "TI", "Current-mode PWM controller for DC-DC switchers. Same pins as the UC3842, with an 8.4 V turn-on.",
    [["Supply", "VCC on at 8.4 V, off at 7.6 V (UVLO)"], ["Max duty cycle", "up to 100 %"], ["Output", "1 A peak totem pole"],
     ["Frequency", "up to 500 kHz"], ["Package", "DIP-8"]],
    ["UC3843 starts at 8.4 V, so it suits 12 V DC-DC work. Use the UC3842 for off-line supplies (16 V start).",
     "Timing resistor must not be less than 5 kOhm, and the frequency is about 1.72 / (RT x CT).",
     "Same pin layout as the UC3842: the chips swap on the board, but the UVLO thresholds change the design."],
    [src("uc3843.pdf", "TI UC1842 / UC2842 / UC3842 / UC1843 / UC3843 datasheet (PDF)", "pinout, UVLO thresholds (8.4 V / 7.6 V), timing formula, output drive")],
    "Count the switching frequency", "uc3843_freq", UC_SKETCH, interfaces=("PWM",), sub="Current-mode PWM controller")

# =====================================================================================
# TL494 PWM controller (16-pin)
# =====================================================================================
dip("tl494", "TL494 PWM controller",
    "A complete pulse-width modulator: two error amplifiers, a 5 V reference, a timer and two output transistors. Found in many older ATX and DC-DC power supplies.",
    [pin("IN1P", "1IN+", "sig_in", "Non-inverting input of error amplifier 1.", ["pin 1"]),
     pin("IN1N", "1IN-", "sig_in", "Inverting input of error amplifier 1.", ["pin 2"]),
     pin("FEEDBACK", "FEEDBACK", "sig_in", "Feedback input to the PWM comparator (datasheet).", ["pin 3"]),
     pin("DTC", "DTC", "sig_in", "Dead-time control comparator input. It sets the minimum off time between output pulses.", ["pin 4"]),
     pin("CT", "CT", "analog", "Timing capacitor. With RT it sets the oscillator frequency.", ["pin 5"]),
     pin("RT", "RT", "analog", "Timing resistor. With CT it sets the oscillator frequency.", ["pin 6"]),
     G("GND", "GND", "Ground.", ["pin 7"]),
     pin("C1", "C1", "analog", "Collector of output transistor 1. Each output sinks or sources up to 200 mA (datasheet).", ["pin 8", "200 mA"]),
     pin("E1", "E1", "analog", "Emitter of output transistor 1.", ["pin 9"]),
     pin("E2", "E2", "analog", "Emitter of output transistor 2.", ["pin 10"]),
     pin("C2", "C2", "analog", "Collector of output transistor 2.", ["pin 11"]),
     pin("VCC", "VCC", "power", "Supply, 7 V to 40 V (datasheet).", ["pin 12", "7-40 V"], accepts=[7.0, 40.0]),
     pin("OUT_CTRL", "OUTPUT CTRL", "ctl", "Output control. Ground it for parallel (single-ended) output. Tie it to REF for push-pull output (datasheet).", ["pin 13", "GND = parallel"]),
     pin("REF", "REF", "analog", "Internal 5 V reference, 5 % tolerance (datasheet). Use it for the feedback divider and the timing network.", ["pin 14", "5 V"]),
     pin("IN2N", "2IN-", "sig_in", "Inverting input of error amplifier 2.", ["pin 15"]),
     pin("IN2P", "2IN+", "sig_in", "Non-inverting input of error amplifier 2.", ["pin 16"])],
    "TL494", "TI", "A full PWM power controller: two error amplifiers, a 5 V reference, an oscillator and two 200 mA outputs.",
    [["Supply", "7 V to 40 V"], ["Outputs", "2 x 200 mA, parallel or push-pull"], ["Reference", "5 V, 5 % tolerance"],
     ["Output frequency", "one-half the oscillator in push-pull (datasheet)"], ["Package", "DIP-16"]],
    ["OUTPUT CTRL sets the mode: ground it for parallel output, tie it to REF for push-pull. Do not leave it floating; that is not a defined mode.",
     "In push-pull mode each output runs at half the oscillator frequency, so count it that way when you check a supply.",
     "Dead-time control (DTC) sets the minimum off time. Do not leave it floating."],
    [src("tl494.pdf", "TI TL494 datasheet (PDF)", "pinout (16-pin top view and table), supply range, output current, reference, output control, push-pull frequency")],
    "Count the output pulses", "tl494_count", r"""
// TL494 check: count the pulses on D2 (from C1, through a pull-up to 5 V) for one second.
// In push-pull mode (OUTPUT CTRL tied to REF) each output runs at half the oscillator frequency.
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(2), countPulse, FALLING);
}

void loop() {
  noInterrupts();
  unsigned long n = pulses;
  pulses = 0;
  interrupts();
  Serial.print("Output pulses per second = ");
  Serial.println(n);
  delay(1000);
}
""", interfaces=("PWM",), sub="PWM power controller")

# =====================================================================================
# TL7705A supply supervisor (8-pin)
# =====================================================================================
dip("tl7705a", "TL7705A supply supervisor",
    "Watches the 5 V supply and holds the microcontroller in reset while the supply is too low. It also gives a reset pulse after power-up.",
    [pin("REF", "REF", "analog", "Reference voltage output (datasheet).", ["pin 1"]),
     pin("RESIN", "RESIN", "sig_in", "Reset input (datasheet).", ["pin 2"]),
     pin("CT", "CT", "analog", "External timing capacitor. It sets the reset delay (datasheet).", ["pin 3"]),
     G("GND", "GND", "Device ground.", ["pin 4"]),
     pin("RESET_N", "RESET (inverted)", "sig_out", "Reset output, inverted. It is the opposite of pin 6 (datasheet).", ["pin 5"], drives_v="vcc"),
     pin("RESET", "RESET", "sig_out", "Reset output. It is low while the supply is below the threshold, and goes high after the delay.", ["pin 6"], drives_v="vcc"),
     pin("SENSE", "SENSE", "sig_in", "Sense input. The supply voltage is monitored here (datasheet).", ["pin 7"]),
     pin("VCC", "VCC", "power", "Supply. The TL7705A threshold is 4.55 V, so it fits 5 V systems. The absolute maximum is 20 V (datasheet).", ["pin 8", "4.55 V threshold"], accepts=[4.5, 20.0])],
    "TL7705A", "TI", "A supply supervisor: it resets a microcontroller when the 5 V rail sags below 4.55 V, and gives a clean reset when the rail returns.",
    [["Threshold", "4.55 V (TL7705A)"], ["Outputs", "RESET (active low) and RESET (inverted)"], ["Absolute max VCC", "20 V"],
     ["Package", "DIP-8"]],
    ["Pin 6 is RESET and pin 5 is the inverted RESET. Do not wire both to the same reset line.",
     "The 4.55 V threshold suits 5 V logic. A 3.3 V board needs a supervisor with a lower threshold.",
     "The reset delay is set by the timing capacitor on CT. Changing it changes how long the reset lasts."],
    [src("tl7705a.pdf", "TI TL7702A / TL7705A / TL7709A / TL77012A datasheet (PDF)", "pinout, 4.55 V threshold (TL7705A), absolute maximum VCC")],
    "Watch the reset line", "tl7705a_watch", r"""
// TL7705A reset watch: read RESET (pin 6, active low) on D2 and print each change.
// Low means the supply is below the 4.55 V threshold (or the reset delay is still running).
int last = -1;

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT_PULLUP);
}

void loop() {
  int r = digitalRead(2);
  if (r != last) {
    last = r;
    if (r == HIGH) {
      Serial.println("RESET high: supply OK");
    } else {
      Serial.println("RESET low: supply below threshold");
    }
  }
  delay(10);
}
""", interfaces=("Digital",), sub="Supply supervisor")

# =====================================================================================
# RS-485 transceivers: SN75179 (full duplex) and SN75LBC184 (half duplex)
# =====================================================================================
dip("sn75179", "SN75179 RS-485 full-duplex transceiver pair",
    "A differential driver and receiver pair for long-distance serial links. Full duplex: transmit and receive use separate wire pairs.",
    [pin("VCC", "VCC", "power", "Supply, 4.75 V to 5.25 V (datasheet). Bypass with 100 nF close to the pin.", ["pin 1", "4.75-5.25 V"], accepts=[4.75, 5.25]),
     pin("R", "R", "sig_out", "Receiver output. It follows the bus: A higher than B gives a high output.", ["pin 2"], drives_v="vcc"),
     pin("D", "D", "sig_in", "Driver input. The bus outputs follow this pin.", ["pin 3"]),
     G("GND", "GND", "Ground.", ["pin 4"]),
     pin("Y", "Y", "analog", "Non-inverting driver output (bus).", ["pin 5"]),
     pin("Z", "Z", "analog", "Inverting driver output (bus).", ["pin 6"]),
     pin("B", "B", "analog", "Inverting receiver input (bus). Connect to the B wire.", ["pin 7"]),
     pin("A", "A", "analog", "Non-inverting receiver input (bus). Connect to the A wire.", ["pin 8"])],
    "SN75179", "TI", "A full-duplex RS-485 (and RS-422) driver and receiver pair: four bus pins, so transmit and receive use separate pairs.",
    [["Supply", "4.75 V to 5.25 V"], ["Bus range", "-7 V to 12 V"], ["Driver output", "60 mA maximum"],
     ["Receiver sensitivity", "+/-200 mV"], ["Receiver hysteresis", "50 mV typical"], ["Package", "DIP-8"]],
    ["Full duplex means four bus pins (Y/Z to send, A/B to receive). For a two-wire bus, use a half-duplex part like the SN75176B.",
     "It has no enable pins: the driver is always on, so it cannot be switched off to listen on the same wires.",
     "RS-485 is differential: A and B carry opposite signals. Swapping them gives the wrong polarity, with no damage."],
    [src("sn75179b.pdf", "TI SN75179B datasheet (PDF)", "pinout, supply range, bus range, driver current, receiver sensitivity and hysteresis")],
    "Loopback test", "sn75179_loopback", r"""
// SN75179 loopback test. Wire Y to A and Z to B, then this sketch sends a 1 and a 0 and reads them back.
// D (pin 3) on D2, R (pin 2) on D3. VCC on 5 V, GND on GND.
const int DRV = 2;
const int RCV = 3;

void setup() {
  Serial.begin(9600);
  pinMode(DRV, OUTPUT);
  pinMode(RCV, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(DRV, v);
    delay(5);
    Serial.print("sent ");
    Serial.print(v);
    Serial.print(" -> received ");
    Serial.println(digitalRead(RCV));
  }
  delay(500);
}
""", interfaces=("RS-485",), sub="RS-485 transceiver pair")

dip("sn75lbc184", "SN75LBC184 half-duplex RS-485 transceiver",
    "A 5 V RS-485 transceiver for two-wire buses: one pair, with enable pins that decide who talks and who listens. Has built-in transient protection.",
    [pin("R", "R", "sig_out", "Receiver output (follows the bus).", ["pin 1"], drives_v="vcc"),
     pin("RE", "RE", "ctl", "Receiver enable, active low. Low turns the receiver on.", ["pin 2", "active low"]),
     pin("DE", "DE", "ctl", "Driver enable, active high. High turns the driver on.", ["pin 3", "active high"]),
     pin("D", "D", "sig_in", "Driver data input.", ["pin 4"]),
     G("GND", "GND", "Ground. The bus ground must be shared by every node on the link.", ["pin 5"]),
     pin("A", "A", "analog", "Bus pin A (non-inverting).", ["pin 6"]),
     pin("B", "B", "analog", "Bus pin B (inverting).", ["pin 7"]),
     pin("VCC", "VCC", "power", "Supply, 4.75 V to 5.25 V (datasheet).", ["pin 8", "4.75-5.25 V"], accepts=[4.75, 5.25])],
    "SN75LBC184", "TI", "A half-duplex RS-485 transceiver on one pair of wires. Its bus pins have +/-15 kV human-body-model ESD protection.",
    [["Supply", "4.75 V to 5.25 V (5 V part)"], ["Data rate", "250 kbps (datasheet)"], ["Bus ESD", "+/-15 kV human body model"],
     ["Duplex", "half"], ["Package", "DIP-8"]],
    ["Half duplex: only one side may drive the bus at a time. Leaving DE high on two nodes makes them fight.",
     "Keep DE low while listening and RE low to receive. Check the function table in the datasheet before wiring the enables to pins you cannot control.",
     "Bus ground is part of the link: connect GND between nodes, or the receiver reads noise.",
     "Put 120 Ohm termination at the two ends of a long cable, as RS-485 needs."],
    [src("sn75lbc184.pdf", "TI SN65LBC184 / SN75LBC184 datasheet (PDF)", "pinout (DIP figure), half-duplex operation, 5 V supply, 250 kbps, bus ESD")],
    "Half-duplex loopback", "sn75lbc184_loop", r"""
// SN75LBC184 loopback test: A to A and B to B on the same bench bus (or a loop-back cable).
// D (pin 4) on D2, R (pin 1) on D3, RE (pin 2) on D4 (active low), DE (pin 3) on D5 (active high).
const int D_PIN = 2;
const int R_PIN = 3;
const int RE_PIN = 4;
const int DE_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(D_PIN, OUTPUT);
  pinMode(R_PIN, INPUT);
  pinMode(RE_PIN, OUTPUT);
  pinMode(DE_PIN, OUTPUT);
  digitalWrite(RE_PIN, LOW);   // receiver on
  digitalWrite(DE_PIN, LOW);   // driver off
}

void loop() {
  digitalWrite(DE_PIN, HIGH);  // driver on, so the receiver sees its own output
  digitalWrite(D_PIN, HIGH);
  delay(5);
  int one = digitalRead(R_PIN);
  digitalWrite(D_PIN, LOW);
  delay(5);
  int zero = digitalRead(R_PIN);
  digitalWrite(DE_PIN, LOW);   // driver off again
  Serial.print("sent 1 -> ");
  Serial.print(one);
  Serial.print("   sent 0 -> ");
  Serial.println(zero);
  delay(500);
}
""", interfaces=("RS-485",), sub="Half-duplex RS-485 transceiver")

# =====================================================================================
# Converters: TLC5615 (DAC), ADC0804, ADC0832, TLC2543
# =====================================================================================
dip("tlc5615", "TLC5615 10-bit serial DAC",
    "A 10-bit digital-to-analog converter you control over three wires. The output is buffered by an op amp inside the chip.",
    [pin("DIN", "DIN", "sig_in", "Serial data in, MSB first. The frame is 12 bits: 10 data bits, then 2 extra sub-LSB bits (datasheet).", ["pin 1"]),
     pin("SCLK", "SCLK", "sig_in", "Serial clock input. Data is shifted in on the rising edge.", ["pin 2"]),
     pin("CS", "CS", "sig_in", "Chip select, active low. The word is latched on the rising edge of CS.", ["pin 3", "active low"]),
     pin("DOUT", "DOUT", "sig_out", "Serial data out, for daisy-chaining. The data comes out 16 clock cycles later (datasheet).", ["pin 4"], drives_v="vcc"),
     G("AGND", "AGND", "Analog ground for the DAC.", ["pin 5"]),
     pin("REFIN", "REFIN", "analog", "Reference input. The output is 2 x REFIN x code / 1024 (the output buffer has a gain of 2).", ["pin 6"]),
     pin("OUT", "OUT", "analog", "DAC analog output, buffered (op amp, fixed gain of 2).", ["pin 7"]),
     pin("VDD", "VDD", "power", "Supply, 4.5 V to 5.5 V (datasheet). Absolute maximum is 7 V.", ["pin 8", "4.5-5.5 V"], accepts=[4.5, 5.5])],
    "TLC5615", "TI", "A 10-bit voltage-output DAC with a three-wire serial interface. It works with SPI and Microwire ports.",
    [["Resolution", "10 bits"], ["Supply", "4.5 V to 5.5 V"], ["Interface", "3-wire serial, 12-bit frame"],
     ["Output", "buffered, gain of 2 from REFIN"], ["Package", "DIP-8"]],
    ["Output = 2 x REFIN x code / 1024. REFIN = 2.5 V gives a 0 to 5 V output, the range this sketch uses.",
     "Send 12 bits per frame: the 10 data bits go on top, with 2 extra bits at the bottom. Sending only 10 bits gives the wrong value.",
     "Make CS transitions while SCLK is low (datasheet). Changing CS during a clock pulse can corrupt the word."],
    [src("tlc5615.pdf", "TI TLC5615 datasheet (PDF)", "pinout, 12-bit frame, output gain of 2, supply range, serial timing")],
    "Sweep the DAC", "tlc5615_sweep", r"""
// TLC5615 10-bit DAC sweep. Bit-bangs the 12-bit frame (10 data bits, then 2 sub-LSB bits), MSB first.
// DIN (pin 1) on D11, SCLK (pin 2) on D13, CS (pin 3) on D10. REFIN at 2.5 V gives a 0 to 5 V output.
const int DIN_PIN = 11;
const int SCLK_PIN = 13;
const int CS_PIN = 10;

void writeDac(unsigned int code10) {
  unsigned int word12 = (code10 & 0x3FF) << 2;   // 10 data bits, then 2 sub-LSB bits
  digitalWrite(CS_PIN, LOW);
  for (int b = 11; b >= 0; b--) {
    digitalWrite(DIN_PIN, (word12 >> b) & 1);
    digitalWrite(SCLK_PIN, HIGH);
    digitalWrite(SCLK_PIN, LOW);
  }
  digitalWrite(CS_PIN, HIGH);                     // rising edge of CS latches the word
}

void setup() {
  Serial.begin(9600);
  pinMode(DIN_PIN, OUTPUT);
  pinMode(SCLK_PIN, OUTPUT);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  digitalWrite(SCLK_PIN, LOW);
}

void loop() {
  for (unsigned int c = 0; c < 1024; c += 64) {
    writeDac(c);
    float expected = 2.0 * 2.5 * c / 1024.0;      // Vout = 2 x REFIN x code / 1024
    Serial.print("code ");
    Serial.print(c);
    Serial.print(" -> expected ");
    Serial.print(expected, 2);
    Serial.println(" V");
    delay(500);
  }
}
""", interfaces=("DAC", "SPI"), sub="10-bit serial DAC")

dip("adc0804", "ADC0804 8-bit parallel ADC",
    "A classic 8-bit analog-to-digital converter with a parallel data bus. Fast (135 ns access in the datasheet) and runs from 5 V with a 0 to 5 V input.",
    [pin("CS", "CS", "sig_in", "Chip select, active low. Tie it to GND to keep the chip selected.", ["pin 1", "active low"]),
     pin("RD", "RD", "sig_in", "Read, active low. Brings the data out to DB0 to DB7.", ["pin 2", "active low"]),
     pin("WR", "WR", "sig_in", "Write, active low. A falling then rising edge starts a conversion.", ["pin 3", "active low"]),
     pin("CLK_IN", "CLK IN", "analog", "External clock input. Or use the internal clock with an RC network on CLK R (pin 19).", ["pin 4"]),
     pin("INTR", "INTR", "sig_out", "Interrupt request output, active low. It goes low when a conversion is finished.", ["pin 5", "active low"], drives_v="vcc"),
     pin("VIN_P", "VIN(+)", "analog", "Differential analog input, positive. For a 0 to 5 V input, connect the signal here and VIN(-) to ground.", ["pin 6"]),
     pin("VIN_N", "VIN(-)", "analog", "Differential analog input, negative. Usually tied to ground.", ["pin 7"]),
     G("AGND", "A GND", "Analog ground.", ["pin 8"]),
     pin("VREF2", "VREF/2", "analog", "Reference voltage input for full-scale adjustment. For 0 to 5 V with a 5 V supply, drive it with 2.5 V (datasheet table: VREF/2 = 2.500 V). Leaving it open is the ADC0805 behavior, not this chip.", ["pin 9", "2.5 V"]),
     G("DGND", "D GND", "Digital ground.", ["pin 10"]),
     pin("DB7", "DB7", "sig_out", "Data bit 7 (MSB). Read it only while RD is low.", ["pin 11"], drives_v="vcc"),
     pin("DB6", "DB6", "sig_out", "Data bit 6.", ["pin 12"], drives_v="vcc"),
     pin("DB5", "DB5", "sig_out", "Data bit 5.", ["pin 13"], drives_v="vcc"),
     pin("DB4", "DB4", "sig_out", "Data bit 4.", ["pin 14"], drives_v="vcc"),
     pin("DB3", "DB3", "sig_out", "Data bit 3.", ["pin 15"], drives_v="vcc"),
     pin("DB2", "DB2", "sig_out", "Data bit 2.", ["pin 16"], drives_v="vcc"),
     pin("DB1", "DB1", "sig_out", "Data bit 1.", ["pin 17"], drives_v="vcc"),
     pin("DB0", "DB0 (LSB)", "sig_out", "Data bit 0 (least significant).", ["pin 18"], drives_v="vcc"),
     pin("CLK_R", "CLK R", "analog", "RC timing resistor input for the internal clock generator.", ["pin 19"]),
     pin("VCC", "VCC / VREF", "power", "Supply, 4.5 V to 6.3 V (datasheet). It is also the upper reference of the ladder.", ["pin 20", "4.5-6.3 V"], accepts=[4.5, 6.3])],
    "ADC0804", "TI", "An 8-bit successive-approximation ADC with a parallel bus. Good for learning the parallel interface.",
    [["Resolution", "8 bits"], ["Supply", "4.5 V to 6.3 V"], ["Access time", "135 ns"], ["Input", "differential, 0 to 5 V with VREF/2 = 2.5 V"],
     ["Package", "DIP-20"]],
    ["It needs eight data pins plus control pins. A typical Uno wiring uses almost every digital pin.",
     "VREF/2 must be driven (2.5 V for a 0 to 5 V range). The ADC0805, a related chip, leaves that pin open, so the two are not interchangeable.",
     "The chip needs a clock: an external one on CLK IN, or an RC network on CLK R. No clock means no conversion."],
    [src("adc0804-n.pdf", "TI ADC0801 / ADC0802 / ADC0803 / ADC0804 / ADC0805 datasheet (PDF)", "pinout (20-pin PDIP table), supply range, access time, VREF/2 behavior")],
    "Read the ADC over a parallel bus", "adc0804_read", r"""
// ADC0804 parallel read. CS is tied to GND. DB0..DB7 on D2..D9 (DB0 on D2), WR on D10, RD on D11, INTR on D12.
// The chip needs a clock (external, or an RC network on CLK R). VREF/2 must be 2.5 V for a 0 to 5 V input.
const int DB[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int WR_PIN = 10;
const int RD_PIN = 11;
const int INTR_PIN = 12;

int readAdc() {
  digitalWrite(WR_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(WR_PIN, HIGH);                  // rising edge of WR starts the conversion
  unsigned long start = millis();
  while (digitalRead(INTR_PIN) == HIGH) {      // INTR goes low when the conversion is done
    if (millis() - start > 50) return -1;      // give up if there is no clock or wiring problem
  }
  digitalWrite(RD_PIN, LOW);
  delayMicroseconds(2);
  int value = 0;
  for (int i = 7; i >= 0; i--) {
    value |= digitalRead(DB[i]) << i;
  }
  digitalWrite(RD_PIN, HIGH);
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(WR_PIN, OUTPUT);
  pinMode(RD_PIN, OUTPUT);
  pinMode(INTR_PIN, INPUT_PULLUP);
  digitalWrite(WR_PIN, HIGH);
  digitalWrite(RD_PIN, HIGH);
  for (int i = 0; i < 8; i++) pinMode(DB[i], INPUT);
}

void loop() {
  int code = readAdc();
  if (code < 0) {
    Serial.println("no conversion: check the clock and INTR");
  } else {
    Serial.print("code ");
    Serial.print(code);
    Serial.print("  volts ");
    Serial.println(code * 5.0 / 256.0, 3);
  }
  delay(300);
}
""", interfaces=("ADC", "Parallel"), sub="8-bit parallel ADC")

dip("adc0832", "ADC0832 2-channel 8-bit ADC",
    "A two-channel 8-bit ADC with a three-wire serial interface. It runs from a 5 V supply, and the supply is also its reference.",
    [pin("CS", "CS", "sig_in", "Chip select, active low. A falling edge starts a conversion.", ["pin 1", "active low"]),
     pin("CH0", "CH0", "analog", "Analog input channel 0.", ["pin 2"]),
     pin("CH1", "CH1", "analog", "Analog input channel 1.", ["pin 3"]),
     G("GND", "GND", "Ground. COM is internally connected to GND on this package.", ["pin 4"]),
     pin("DI", "DI", "sig_in", "Data in. The start bit and the MUX address (SGL/DIF, ODD/SIGN) are clocked in here on rising edges.", ["pin 5"]),
     pin("DO", "DO", "sig_out", "Data out, MSB first. Valid on the falling clock edges.", ["pin 6"], drives_v="vcc"),
     pin("CLK", "CLK", "sig_in", "Clock input for the serial interface.", ["pin 7"]),
     pin("VCC", "VCC / VREF", "power", "Supply, 4.5 V to 6.3 V (datasheet operating range; 5 V typical). VREF is internally connected to VCC on the PDIP package (datasheet figure note).", ["pin 8", "5 V"], accepts=[4.5, 6.3])],
    "ADC0832", "TI", "An 8-bit ADC with two inputs, a multiplexer and a serial output. Uses the supply as its reference.",
    [["Resolution", "8 bits"], ["Inputs", "2 single-ended channels (MUX)"], ["Supply", "4.5 V to 6.3 V (5 V typical)"],
     ["Conversion", "about 32 us"], ["Package", "DIP-8"]],
    ["The reference is the supply. A noisy 5 V rail gives a noisy reading.",
     "The MUX address is sent first: start bit, then SGL/DIF and ODD/SIGN bits. Leaving those out gives the wrong channel.",
     "DO shows a leading zero during the settling clock. Read the 8 data bits after that clock, not before."],
    [src("adc0832-n.pdf", "TI ADC0831-N / ADC0832-N / ADC0834-N / ADC0838-N datasheet (PDF)", "pinout (8-pin PDIP figure), VREF tied to VCC, MUX and clock sequence, conversion time")],
    "Read channel 0", "adc0832_read", r"""
// ADC0832 channel 0, bit-banged. Wiring: CS (pin 1) on D10, DI (pin 5) on D11, DO (pin 6) on D12, CLK (pin 7) on D13.
// Sequence from the datasheet text: start bit, SGL/DIF = 1 (single-ended), ODD/SIGN = 0 (channel 0),
// one settling clock (DO shows a leading zero), then 8 data bits on DO, MSB first.
const int CS_PIN = 10;
const int DI_PIN = 11;
const int DO_PIN = 12;
const int CLK_PIN = 13;

void pulseClock() {
  digitalWrite(CLK_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(CLK_PIN, LOW);
  delayMicroseconds(5);
}

int readChannel0() {
  digitalWrite(CS_PIN, LOW);
  int mux[3] = {1, 1, 0};                      // start bit, SGL/DIF, ODD/SIGN
  for (int i = 0; i < 3; i++) {
    digitalWrite(DI_PIN, mux[i]);
    pulseClock();
  }
  pulseClock();                                // settling clock
  int value = 0;
  for (int i = 0; i < 8; i++) {
    digitalWrite(CLK_PIN, HIGH);
    value = (value << 1) | digitalRead(DO_PIN);
    digitalWrite(CLK_PIN, LOW);
  }
  digitalWrite(CS_PIN, HIGH);
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  pinMode(DI_PIN, OUTPUT);
  pinMode(DO_PIN, INPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  int code = readChannel0();
  Serial.print("CH0 code ");
  Serial.print(code);
  Serial.print("  volts ");
  Serial.println(code * 5.0 / 256.0, 3);
  delay(300);
}
""", interfaces=("ADC", "SPI"), sub="2-channel 8-bit ADC")

dip("tlc2543", "TLC2543 12-bit serial ADC",
    "A 12-bit ADC with 11 multiplexed inputs and a three-wire serial port. Conversions take about 10 us, and any microcontroller can read it.",
    [pin("AIN0", "AIN0", "analog", "Analog input 0. Source impedance should stay at or below 50 Ohm for the fast clock (datasheet).", ["pin 1"]),
     pin("AIN1", "AIN1", "analog", "Analog input 1.", ["pin 2"]),
     pin("AIN2", "AIN2", "analog", "Analog input 2.", ["pin 3"]),
     pin("AIN3", "AIN3", "analog", "Analog input 3.", ["pin 4"]),
     pin("AIN4", "AIN4", "analog", "Analog input 4.", ["pin 5"]),
     pin("AIN5", "AIN5", "analog", "Analog input 5.", ["pin 6"]),
     pin("AIN6", "AIN6", "analog", "Analog input 6.", ["pin 7"]),
     pin("AIN7", "AIN7", "analog", "Analog input 7.", ["pin 8"]),
     pin("AIN8", "AIN8", "analog", "Analog input 8.", ["pin 9"]),
     G("GND", "GND", "Ground for the internal circuits.", ["pin 10"]),
     pin("AIN9", "AIN9", "analog", "Analog input 9.", ["pin 11"]),
     pin("AIN10", "AIN10", "analog", "Analog input 10.", ["pin 12"]),
     pin("REF_N", "REF-", "analog", "Negative reference input.", ["pin 13"]),
     pin("REF_P", "REF+", "analog", "Positive reference input. The full scale is REF+ minus REF-.", ["pin 14"]),
     pin("CS", "CS", "sig_in", "Chip select, active low. A falling edge resets the counters and enables the serial port.", ["pin 15", "active low"]),
     pin("DOUT", "DATA OUT", "sig_out", "Three-state serial output for the result, MSB first. Valid when CS is low.", ["pin 16"], drives_v="vcc"),
     pin("DIN", "DATA INPUT", "sig_in", "Serial data in. The 4-bit channel address goes in MSB first on the first four rising edges of I/O CLOCK.", ["pin 17"]),
     pin("IOCLK", "I/O CLOCK", "sig_in", "Input/output clock, up to 4.1 MHz (datasheet). It clocks the address in and the result out.", ["pin 18", "4.1 MHz"]),
     pin("EOC", "EOC", "sig_out", "End of conversion. It goes low when the conversion is done.", ["pin 19"], drives_v="vcc"),
     pin("VCC", "VCC", "power", "Supply, 4.5 V to 5.5 V (datasheet).", ["pin 20", "4.5-5.5 V"], accepts=[4.5, 5.5])],
    "TLC2543", "TI", "A 12-bit successive-approximation ADC with 11 inputs and a serial port. A common choice when a Uno needs better resolution than its own 10-bit ADC.",
    [["Resolution", "12 bits"], ["Inputs", "11 analog (multiplexed)"], ["Supply", "4.5 V to 5.5 V"],
     ["Conversion", "10 us over temperature (datasheet)"], ["Clock", "up to 4.1 MHz"], ["Package", "DIP-20"]],
    ["Each transfer both selects the next channel and reads back the previous result. The first read after a channel change is for the old channel.",
     "The reference is REF+ minus REF-. Connecting REF- to ground and REF+ to 5 V gives a 0 to 5 V range.",
     "Source impedance on the inputs must be 50 Ohm or less for the fast clock. Use a buffer for high-impedance sensors."],
    [src("tlc2543.pdf", "TI TLC2543C / TLC2543I datasheet (PDF)", "pinout (DW/N package top view), supply range, 4.1 MHz I/O clock, 10 us conversion, source impedance")],
    "Read channel 0 (12 clocks)", "tlc2543_read", r"""
// TLC2543 12-bit read. Wiring: CS (15) on D10, DATA INPUT (17) on D11, DATA OUT (16) on D12, I/O CLOCK (18) on D13.
// One 12-clock transfer: the 4-bit channel address goes in on the first 4 clocks, and the previous result comes out.
const int CS_PIN = 10;
const int DIN_PIN = 11;
const int DOUT_PIN = 12;
const int CLK_PIN = 13;
const float VREF = 5.0;                         // REF+ = 5 V, REF- = GND

unsigned int transfer(uint8_t channel) {        // channel 0 to 10
  unsigned int result = 0;
  digitalWrite(CS_PIN, LOW);
  for (int i = 0; i < 12; i++) {
    if (i < 4) {
      digitalWrite(DIN_PIN, (channel >> (3 - i)) & 1);   // 4-bit address, MSB first
    }
    digitalWrite(CLK_PIN, HIGH);
    result = (result << 1) | digitalRead(DOUT_PIN);     // DATA OUT is stable while the clock is high
    digitalWrite(CLK_PIN, LOW);                          // the next bit appears on this falling edge
  }
  digitalWrite(CS_PIN, HIGH);
  return result;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  pinMode(DIN_PIN, OUTPUT);
  pinMode(DOUT_PIN, INPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  unsigned int code = transfer(0);               // the result shown is from the previous transfer
  Serial.print("AIN0 code ");
  Serial.print(code);
  Serial.print("  volts ");
  Serial.println(code * VREF / 4096.0, 3);
  delay(300);
}
""", interfaces=("ADC", "SPI"), sub="12-bit serial ADC")

# =====================================================================================
# TLC5940 16-channel LED driver (28-pin)
# =====================================================================================
dip("tlc5940", "TLC5940 16-channel LED driver",
    "Drives 16 LED outputs, each a constant-current sink with 12-bit (4096-step) brightness control. Serial data in, and it can be daisy-chained.",
    [pin("OUT1", "OUT1", "analog", "Constant-current output 1. Sinks the LED current set by IREF.", ["pin 1"]),
     pin("OUT2", "OUT2", "analog", "Constant-current output 2.", ["pin 2"]),
     pin("OUT3", "OUT3", "analog", "Constant-current output 3.", ["pin 3"]),
     pin("OUT4", "OUT4", "analog", "Constant-current output 4.", ["pin 4"]),
     pin("OUT5", "OUT5", "analog", "Constant-current output 5.", ["pin 5"]),
     pin("OUT6", "OUT6", "analog", "Constant-current output 6.", ["pin 6"]),
     pin("OUT7", "OUT7", "analog", "Constant-current output 7.", ["pin 7"]),
     pin("OUT8", "OUT8", "analog", "Constant-current output 8.", ["pin 8"]),
     pin("OUT9", "OUT9", "analog", "Constant-current output 9.", ["pin 9"]),
     pin("OUT10", "OUT10", "analog", "Constant-current output 10.", ["pin 10"]),
     pin("OUT11", "OUT11", "analog", "Constant-current output 11.", ["pin 11"]),
     pin("OUT12", "OUT12", "analog", "Constant-current output 12.", ["pin 12"]),
     pin("OUT13", "OUT13", "analog", "Constant-current output 13.", ["pin 13"]),
     pin("OUT14", "OUT14", "analog", "Constant-current output 14.", ["pin 14"]),
     pin("OUT15", "OUT15", "analog", "Constant-current output 15.", ["pin 15"]),
     pin("XERR", "XERR", "sig_out", "Error output, open drain. It goes low when an LED-open or thermal error is detected (datasheet).", ["pin 16", "open drain"], drives_v="vcc"),
     pin("SOUT", "SOUT", "sig_out", "Serial data out, for daisy-chaining the next driver's SIN.", ["pin 17"], drives_v="vcc"),
     pin("GSCLK", "GSCLK", "sig_in", "Grayscale clock. It runs the PWM that sets the brightness.", ["pin 18"]),
     pin("DCPRG", "DCPRG", "ctl", "Dot-correction data select: low connects the DC data to the EEPROM, high connects it to the DC register (datasheet).", ["pin 19"]),
     pin("IREF", "IREF", "analog", "Reference current terminal. A resistor from here to GND sets the output current: 1920 Ohm gives 20 mA per output (datasheet example).", ["pin 20", "1920 Ohm = 20 mA"]),
     pin("VCC", "VCC", "power", "Supply. The absolute maximum is 6 V (datasheet).", ["pin 21", "6 V max"], accepts=[0.0, 6.0]),
     G("GND", "GND", "Ground.", ["pin 22"]),
     pin("BLANK", "BLANK", "ctl", "Blank all outputs. High forces every output off (datasheet).", ["pin 23", "high = off"]),
     pin("XLAT", "XLAT", "sig_in", "Latch. A high pulse latches the shifted data into the registers (level-triggered).", ["pin 24"]),
     pin("SCLK", "SCLK", "sig_in", "Serial shift clock. Data is clocked in on the rising edge, MSB first.", ["pin 25"]),
     pin("SIN", "SIN", "sig_in", "Serial data in, MSB first. A full grayscale frame is 192 bits (16 x 12).", ["pin 26", "192 bits"]),
     pin("VPRG", "VPRG", "ctl", "Multifunction input. GND selects grayscale mode (datasheet).", ["pin 27"]),
     pin("OUT0", "OUT0", "analog", "Constant-current output 0.", ["pin 28"])],
    "TLC5940", "TI", "A 16-channel constant-current LED driver with 4096-step brightness per channel, controlled over a serial port.",
    [["Outputs", "16 constant-current sinks"], ["Grayscale", "12 bit (4096 steps)"], ["Frame", "192 bits (16 x 12), MSB first"],
     ["Supply", "6 V absolute maximum"], ["Output voltage", "17 V maximum"], ["Package", "DIP-28"]],
    ["IREF sets the current for every output: 1920 Ohm gives 20 mA per output (datasheet example). A wrong resistor means dim or over-driven LEDs.",
     "The LEDs need GSCLK running to show PWM brightness. Shifting data without GSCLK gives no visible change.",
     "Hold BLANK high while you shift a new frame, so the LEDs do not flicker with half-loaded data."],
    [src("tlc5940.pdf", "TI TLC5940 datasheet (PDF)", "full pin table (DIP-28), 192-bit frame, 4096-step grayscale, IREF example (1920 Ohm = 20 mA), absolute maximum VCC and output voltage")],
    "Shift one grayscale frame", "tlc5940_frame", r"""
// TLC5940 frame shift. Sends 16 channels x 12 bits = 192 bits, MSB first, then pulses XLAT.
// Wiring: SIN (26) on D11, SCLK (25) on D13, XLAT (24) on D10, BLANK (23) on D9.
// GSCLK (18) must get its own clock for the PWM to light the LEDs (see the datasheet timing figure).
// The channel order inside the frame comes from the datasheet timing figure; this sketch sends channel 15 first. Check that figure.
const int SIN_PIN = 11;
const int SCLK_PIN = 13;
const int XLAT_PIN = 10;
const int BLANK_PIN = 9;

void sendFrame(const unsigned int gs[16]) {
  digitalWrite(BLANK_PIN, HIGH);               // outputs off while loading
  for (int ch = 15; ch >= 0; ch--) {
    for (int b = 11; b >= 0; b--) {
      digitalWrite(SIN_PIN, (gs[ch] >> b) & 1);
      digitalWrite(SCLK_PIN, HIGH);
      digitalWrite(SCLK_PIN, LOW);
    }
  }
  digitalWrite(XLAT_PIN, HIGH);                // level-triggered latch pulse
  digitalWrite(XLAT_PIN, LOW);
  digitalWrite(BLANK_PIN, LOW);                // outputs follow the new data
}

void setup() {
  Serial.begin(9600);
  pinMode(SIN_PIN, OUTPUT);
  pinMode(SCLK_PIN, OUTPUT);
  pinMode(XLAT_PIN, OUTPUT);
  pinMode(BLANK_PIN, OUTPUT);
  digitalWrite(XLAT_PIN, LOW);
  digitalWrite(BLANK_PIN, HIGH);
}

void loop() {
  unsigned int gs[16];
  for (int i = 0; i < 16; i++) {
    gs[i] = (unsigned int)(i * 256) & 0xFFF;   // a brightness ramp
  }
  sendFrame(gs);
  Serial.println("frame sent");
  delay(1000);
}
""", interfaces=("SPI",), sub="16-channel LED driver")

# =====================================================================================
# Power: LM2576 switcher (TO-220-5), LM1084 and LM3940 regulators, LM337 negative regulator
# =====================================================================================
RAIL_SKETCH = r"""
// Rail monitor: read a rail through a 2:1 divider on A0 (use it for rails above 5 V) and print the voltage.
// The divider is two equal resistors (for example 10 kOhm each) from the rail to GND, with the midpoint on A0.
const int RAIL_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(RAIL_PIN) * 5.0 / 1023.0 * 2.0;
  Serial.print("rail = ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(500);
}
"""

to220("lm2576", "LM2576-5.0 step-down switcher",
    "A 3 A buck (step-down) switching regulator in a TO-220 package. Makes 5 V from up to 40 V with much less heat than a linear regulator.",
    [pin("VIN", "VIN", "power", "Input supply. The datasheet's test range for the 5 V version is 8 V to 40 V.", ["pin 1", "8-40 V"], accepts=[8.0, 40.0]),
     pin("OUTPUT", "OUTPUT", "power", "Switch output, the regulated 5 V. It is a switching node: the inductor and catch diode connect here. Fixed 5.0 V version.", ["pin 2"], volts=5.0),
     G("GND", "GND", "Ground. The switching return current runs here: keep the input capacitor close to VIN and GND.", ["pin 3"]),
     pin("FEEDBACK", "FEEDBACK", "analog", "Feedback input. For the fixed 5.0 V version, connect it straight to the output (datasheet).", ["pin 4"]),
     pin("ON_OFF", "ON/OFF", "ctl", "Enable, active low. Low turns the regulator on, high turns it off. Do not leave it floating.", ["pin 5", "active low"])],
    "LM2576-5.0", "TI",
    [["Output", "5 V fixed (LM2576-5.0)"], ["Output current", "3 A"], ["Input", "8 V to 40 V (test range, 5.0 V version)"], ["Package", "TO-220-5"]],
    ["The chip needs an inductor, a catch diode and capacitors around it, from the datasheet's table. Without them it does not regulate.",
     "ON/OFF is active low. Leaving it floating can turn the output off unpredictably.",
     "Keep the input capacitor close to VIN and GND, and the switching loop short. Long wires cause noise and ringing."],
    [src("lm2576.pdf", "TI LM2576 datasheet (PDF)", "pinout (TO-220 5-lead table), 3 A output, 5.0 V fixed version, input test range, ON/OFF polarity, FEEDBACK wiring")],
    "Check the 5 V rail", "lm2576_rail", RAIL_SKETCH,
    tab_text="Connected to GND (datasheet). Bolt it to a heatsink.",
    die_text="Switching regulator chip: a power switch, an error amplifier and a comparator. It switches the output on and off to hold the voltage.",
    note="The five leads use the 1.7 mm pitch of KiCad's TO-220-5 footprint; the real part also staggers the leads, which is not modelled.")

to220("lm1084", "LM1084-5.0 low-dropout regulator",
    "A 5 A linear regulator with 5 V out. It is a low-dropout part, so it can work with only a little headroom above 5 V.",
    [pin("ADJ_GND", "ADJ/GND", "gnd", "Ground pin for the fixed-voltage versions (the adjust pin on the adjustable version).", ["pin 1"]),
     pin("OUT", "OUTPUT", "power", "Regulated output, 5.0 V for this version.", ["pin 2"], volts=5.0),
     pin("IN", "INPUT", "power", "Input. Keep VIN - VOUT between 1.5 V and 25 V (datasheet test range): 6.5 V to 30 V in for a 5 V output.", ["pin 3", "6.5-30 V"], accepts=[6.5, 30.0])],
    "LM1084-5.0", "TI",
    [["Output", "5.0 V fixed (LM1084-5.0)"], ["Output current", "5 A"], ["Input-output", "1.5 V to 25 V difference (datasheet)"], ["Package", "TO-220-3"]],
    ["The input must stay at least 1.5 V above the output. Under that headroom the output sags.",
     "Heat: (VIN - 5 V) x current. At 3 V of headroom and 3 A the chip sheds 9 W, so it needs a real heatsink.",
     "The input-output difference is limited to 25 V in the datasheet test range. Check it before using a high input supply."],
    [src("lm1084.pdf", "TI LM1084 datasheet (PDF)", "pinout (3-pin table), 5 A, 5.0 V version, 1.5 V to 25 V input-output range")],
    "Check the 5 V rail", "lm1084_rail", RAIL_SKETCH,
    tab_text="Metal tab for the heatsink. The tab-to-pin connection is not drawn here, so check the package drawing before bolting it to a chassis.",
    die_text="Linear regulator: a pass transistor and an error amplifier that drop the extra voltage as heat.",
    note="Tab connection not checked against the drawing in this model.")

to220("lm3940", "LM3940-3.3 1 A regulator",
    "A low-dropout regulator that turns 5 V into 3.3 V at up to 1 A. Built for the 5 V to 3.3 V step.",
    [pin("IN", "IN", "power", "Input, 4.5 V to 5.5 V (datasheet). Add a 0.47 uF capacitor here if the supply is far away.", ["pin 1", "4.5-5.5 V"], accepts=[4.5, 5.5]),
     G("GND", "GND", "Common ground for input and output.", ["pin 2"]),
     pin("OUT", "OUT", "power", "Output, 3.3 V. Use a 33 uF low-ESR capacitor here (datasheet).", ["pin 3"], volts=3.3)],
    "LM3940-3.3", "TI",
    [["Output", "3.3 V"], ["Output current", "1 A"], ["Input", "4.5 V to 5.5 V"], ["Package", "TO-220-3"]],
    ["The input range is narrow (4.5 V to 5.5 V). A 12 V input needs a different regulator.",
     "The output needs the 33 uF low-ESR capacitor the datasheet specifies. Use that value, not a guess.",
     "Heat: (5 V - 3.3 V) x current. At 1 A that is 1.7 W, so use a heatsink for big loads."],
    [src("lm3940.pdf", "TI LM3940 datasheet (PDF)", "pinout (TO-220 table), 1 A output, 4.5-5.5 V input, capacitor values")],
    "Check the 3.3 V rail", "lm3940_rail", RAIL_SKETCH,
    tab_text="Connected to GND in the TO-220 package (datasheet). Bolt it to a heatsink for big loads.",
    die_text="Low-dropout regulator chip with a pass transistor, a reference and an error amplifier.")

to220("lm337", "LM337 negative adjustable regulator",
    "Makes a negative voltage from a negative input, adjustable from -1.2 V to -37 V with two resistors. The mirror image of the LM317.",
    [pin("ADJ", "ADJUSTMENT", "analog", "Adjust pin. Two resistors set the output: from OUT to ADJ, and from ADJ to ground (datasheet).", ["pin 1"]),
     pin("IN", "INPUT", "lead", "Negative input (VI). On the LM337 pin 2 is INPUT. On the LM317 pin 2 is OUTPUT.", ["pin 2", "negative"]),
     pin("OUT", "OUTPUT", "analog", "Negative regulated output (VO). The output is below ground.", ["pin 3"])],
    "LM337", "TI",
    [["Output", "-1.2 V to -37 V, adjustable"], ["Output current", "1.5 A"], ["Input-output", "40 V difference maximum"], ["Package", "TO-220-3"]],
    ["Pins 2 and 3 are swapped against the LM317 (LM337: INPUT then OUTPUT; LM317: OUTPUT then INPUT). Using one in the other's socket reverses the regulator.",
     "The input must be negative, and the input-output difference is limited to 40 V (datasheet).",
     "The output is below ground, so a microcontroller ADC cannot read it directly. Level-shift it first."],
    [src("lm337.pdf", "TI LM237 / LM337 datasheet (PDF)", "pinout (TO-220 table: ADJUSTMENT, INPUT, OUTPUT), -1.2 to -37 V range, 1.5 A, 40 V input-output limit")],
    "Negative rail note", "lm337_note", r"""
// The LM337 output is negative, so the Uno's ADC (0 to 5 V) cannot read it directly.
// Level-shift it first: a resistor divider from a positive reference, read on A0, then convert back by formula.
// This sketch only prints that note.
void setup() {
  Serial.begin(9600);
  Serial.println("LM337 output is negative: level-shift it before the ADC.");
}

void loop() {
  delay(1000);
}
""",
    tab_text="Metal tab. The tab connection is not checked against the drawing in this model: see the package drawing before mounting it.",
    die_text="Negative adjustable regulator chip: an error amplifier referenced to the adjust pin, and a pass transistor.",
    note="Tab connection not checked in this model.")

# =====================================================================================
# TO-92 parts: LM334 current source and LM4041 shunt reference
# =====================================================================================
to92("lm334", "LM334 adjustable current source",
    "A two-terminal adjustable current source. One resistor sets the current from 1 uA to 10 mA. The current is proportional to absolute temperature, which makes it a simple temperature sensor.",
    [pin("VPLUS", "V+", "power", "Positive terminal. Current flows into this pin. The circuit works from 1 V to 40 V (datasheet).", ["pin 1", "1-40 V"], accepts=[1.0, 40.0]),
     pin("SET", "R (SET)", "analog", "Set pin. A resistor from here to V- sets the current: ISET = 67.7 mV / RSET at 25 C (datasheet).", ["pin 2"]),
     pin("VMINUS", "V-", "lead", "Negative terminal, the other side of the current source. Often ground.", ["pin 3"])],
    "LM334", "TI", "ic",
    [["Current", "1 uA to 10 mA"], ["Voltage", "1 V to 40 V"], ["Set current", "67.7 mV / RSET at 25 C"],
     ["Accuracy", "+/-3 % initial"], ["Package", "TO-92"]],
    ["It is a current source, not a resistor. Put the load in series with V+, and the set resistor sets the current.",
     "The set current rises about 0.33 %/C with temperature. For a precise current, add a second resistor and diode (datasheet).",
     "Reverse voltages up to 20 V are tolerated, but then the current is only a few dozen microamps (datasheet)."],
    [src("lm334.pdf", "TI LM134 / LM234 / LM334 datasheet (PDF)", "pinout (TO-92 bottom view, figure 4), 1 V to 40 V range, 1 uA to 10 mA, ISET = 67.7 mV / RSET at 25 C, +/-3 % accuracy")],
    "Read the current", "lm334_current", r"""
// LM334 current check: the LM334 pushes current through a 1 kOhm sense resistor to ground.
// Read the voltage across it on A0 and print the current in mA (I = V / R).
const float R_SENSE = 1000.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  float milliamps = volts / R_SENSE * 1000.0;
  Serial.print("I = ");
  Serial.print(milliamps, 3);
  Serial.println(" mA");
  delay(500);
}
""",
    die_text="Current source: a transistor circuit whose current is set by the R pin, with a term that is proportional to absolute temperature.",
    note="Pins are listed in the order the TI bottom-view drawing gives.")

to92("lm4041", "LM4041 1.225 V precision shunt reference",
    "A 1.225 V shunt reference in a TO-92 package. It works like a Zener diode with much better accuracy: it holds about 1.225 V across itself as current flows through it.",
    [pin("NC", "NC", "nc", "Not connected. The datasheet says it must float or connect to the anode, and to the anode in high-noise places.", ["pin 1"]),
     pin("CATHODE", "Cathode", "cathode", "Cathode, the side that holds the voltage (shunt current and output voltage).", ["pin 2"]),
     pin("ANODE", "Anode", "anode", "Anode, normally at ground.", ["pin 3"])],
    "LM4041", "TI", "power",
    [["Reference", "1.225 V fixed (LM4041-N, fixed version)"], ["Accuracy", "+/-0.1 % (A grade, 25 C)"],
     ["Package", "TO-92 (LP)"]],
    ["Give it a series resistor from the supply: too little current and it is out of regulation, too much and it overheats.",
     "Pin 1 is NC: leave it floating or tie it to the anode. Do not tie it to the supply.",
     "This is the fixed 1.225 V version. The adjustable version uses a feedback pin (FB) and a different pinout."],
    [src("lm4041-n.pdf", "TI LM4041-N datasheet (PDF)", "pinout (TO-92 bottom view, fixed version), 1.225 V reference, A-grade accuracy, pin function table")],
    "Read the reference", "lm4041_ref", r"""
// LM4041 reference check: the cathode goes through a 1 kOhm resistor from 5 V, anode at GND.
// The reference holds about 1.225 V across itself. Read it on A0 and print the value.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("reference = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
""",
    die_text="Shunt reference: a voltage reference that regulates the voltage across the device by shunting current.",
    note="Pins are listed in the order the TI bottom-view drawing gives, with pin numbers from the pin function table.")

# =====================================================================================
# LMC6482 CMOS dual rail-to-rail op amp (8-pin)
# =====================================================================================
dip("lmc6482", "LMC6482 CMOS dual rail-to-rail op amp",
    "A low-current CMOS op amp pair with rail-to-rail input and output. Its input current is tiny, so it suits high-impedance sensors.",
    [pin("OUT_A", "OUT A", "sig_out", "Output of amplifier A.", ["pin 1"], drives_v="vcc"),
     pin("INN_A", "-IN A", "sig_in", "Inverting input of amplifier A.", ["pin 2"]),
     pin("INP_A", "+IN A", "sig_in", "Non-inverting input of amplifier A.", ["pin 3"]),
     pin("VM", "V-", "gnd", "Negative supply. Connect to ground for single-supply use.", ["pin 4"]),
     pin("INP_B", "+IN B", "sig_in", "Non-inverting input of amplifier B.", ["pin 5"]),
     pin("INN_B", "-IN B", "sig_in", "Inverting input of amplifier B.", ["pin 6"]),
     pin("OUT_B", "OUT B", "sig_out", "Output of amplifier B.", ["pin 7"], drives_v="vcc"),
     pin("VP", "V+", "power", "Positive supply. The datasheet specifies 3 V, 5 V and 15 V operation.", ["pin 8", "3-15 V"], accepts=[3.0, 15.0])],
    "LMC6482", "TI", "A CMOS dual op amp with rail-to-rail input and output and very low input current, specified at 3 V, 5 V and 15 V.",
    [["Supply", "specified at 3 V, 5 V and 15 V"], ["Input current", "20 fA typical (datasheet features)"],
     ["Output swing", "within 20 mV of each rail with a 100 kOhm load"], ["Package", "DIP-8"]],
    ["Very low input current helps with high-impedance sensors, but board leakage from dirt or flux can be far larger. Keep the input pins clean.",
     "The datasheet calls it an improved replacement for the TLC272 and TLC277. Check the pinout before you swap parts.",
     "The output swings close to both rails only at light load. Check the output at your load before relying on it near a rail."],
    [src("lmc6482.pdf", "TI LMC648x CMOS rail-to-rail op amp datasheet (PDF)", "pinout (8-pin table), supply conditions, input current, output swing")],
    "Read the op amp output", "lmc6482_read", r"""
// LMC6482 output check: read amplifier A's output on A0 and print the voltage.
// Wire it as a buffer (OUT A to -IN A) with the input on +IN A to test it.
const int OUT_A_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(OUT_A_PIN) * 5.0 / 1023.0;
  Serial.print("OUT A = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
""", interfaces=("Analog",), sub="Dual CMOS op amp")
