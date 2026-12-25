"""Batch tipower_1: TI power, PWM and timing ICs in DIP, TO-220 and TO-92 packages (ti-power group).

Pin numbers come from each TI datasheet's pin table, or from the pin drawing rendered and read by eye where the
extracted text was scrambled (UC3825, TL598, LM2577, LM79L05, LM2675 and LP2951 drawings). Ratings come from the
datasheet's absolute-maximum, recommended-operating-conditions and feature tables. Package geometry: KiCad
Package_DIP / Package_TO_SOT_THT footprints through the fam.dip / fam.to220 / fam.to92 helpers.

Left out (see the agent report): UC3524 (same pinout as SG3524, a near copy), LM350 (the TO-220 pin drawing is not
clear in the extracted datasheet), LM385 (no TI PDF URL answered), LM2585 (drawing not readable), LM2676 and LM2678
(7-lead packages, not supported by the footprint helpers), TL432 (pin table not readable in the extract), UA7905
(no TI PDF URL answered), UCC2813 (no TI PDF URL answered), LM2575 (its 5-lead drawing was not extracted)."""
from common import S, pin, part, kicad, emit, dip_parts

TI = "https://www.ti.com/lit/ds/symlink/"
FQBN = "arduino:avr:uno"
DIP8 = "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod"
DIP16 = "Package_DIP.pretty/DIP-16_W7.62mm.kicad_mod"
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
TO220_5 = kicad("Package_TO_SOT_THT.pretty/TO-220-5_Vertical.kicad_mod", "5-lead spacing (1.7 mm pitch), body outline")
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")


def src(file, label, used):
    return S(label, TI + file, used)


# ------------------------------------------------------------------ pin shorthands
def G(pid, name, text, tags):
    return pin(pid, name, "gnd", text, list(tags))


def ana(pid, name, text, tags):
    return pin(pid, name, "analog", text, list(tags))


def sin(pid, name, text, tags):
    return pin(pid, name, "sig_in", text, list(tags))


def sout(pid, name, text, tags):
    return pin(pid, name, "sig_out", text, list(tags), drives_v="vcc")


def ctl(pid, name, text, tags):
    return pin(pid, name, "ctl", text, list(tags))


def lead(pid, name, text, tags):
    return pin(pid, name, "lead", text, list(tags))


def nc(pid, text, tags):
    return pin(pid, "NC", "nc", text, list(tags))


def pw_in(pid, name, text, tags, lo, hi):
    return pin(pid, name, "power", text, list(tags), accepts=[lo, hi])


def pw_out(pid, name, text, tags, volts):
    return pin(pid, name, "power", text, list(tags), volts=volts)


def anode(pid, name, text, tags):
    return pin(pid, name, "anode", text, list(tags))


def cathode(pid, name, text, tags):
    return pin(pid, name, "cathode", text, list(tags))


# ------------------------------------------------------------------ sketches
PWM_SKETCH = r"""
// PWM controller check: count the rising edges on D2 for one second and print the switching frequency.
// D2 must see the gate-drive OUTPUT pin through a resistive divider, because the output swings
// up to the chip's supply (about 13 V on a 15 V supply). Keep the signal under 5 V at D2.
// The expected frequency is 1.72 / (RT x CT) (datasheet); some parts halve it (see the part text).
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

TIMER_SKETCH = r"""
// Timer check: count the rising edges on D2 for one second and print the output frequency.
// Wire the timer OUT pin to D2 through a 1 kOhm resistor. The timer needs its own supply and timing parts
// (see the part text); the Uno only reads the output.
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
  Serial.print("Output frequency = ");
  Serial.print(n);
  Serial.println(" Hz");
  delay(1000);
}
"""


def volt_sketch(title, ratio, wiring_line):
    """A0 reads a regulator output through a divider. ratio = (R_top + R_bottom) / R_bottom."""
    return ("\n// " + title + "\n"
            "// " + wiring_line + "\n"
            "// The divider ratio is " + str(ratio) + ". A0 reads 0 to 5 V, so keep the divided voltage under 5 V.\n"
            "const float DIVIDER_RATIO = " + str(float(ratio)) + ";\n"
            "const float ADC_REF = 5.0;\n\n"
            "void setup() {\n"
            "  Serial.begin(9600);\n"
            "}\n\n"
            "void loop() {\n"
            "  int raw = analogRead(A0);\n"
            "  float volts = raw * ADC_REF / 1023.0 * DIVIDER_RATIO;\n"
            "  Serial.print(\"Output = \");\n"
            "  Serial.print(volts, 2);\n"
            "  Serial.println(\" V\");\n"
            "  delay(500);\n"
            "}\n")


# ------------------------------------------------------------------ generators
def dip(cid, name, summary, pins, label, sub, inside, specs, gotchas, sources, code_title, sketch_name, sketch,
        interfaces=(), wide=False, note=""):
    n = len(pins)
    fp = DIP8 if n == 8 else DIP16
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30] if n <= 8 else [18, 34, 36], specs=specs, pins=pins,
                parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                             "Body size and marking text are derived from that footprint; the lead shape is approximate. "
                             "Pin numbers and names follow the TI datasheet, top view with pin 1 at the notch. " + note).strip(),
                sources=sources + [kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn=FQBN, libraries=[]), wiring=[])
    text = f'''
    """{name}, DIP-{n}. Units: mm. Pitch and row spacing from KiCad DIP-{n} W7.62mm footprint."""
    import kit, fam
    kit.start()
    fam.dip({[p["id"] for p in pins]!r}, {label!r}, {sub!r}, wide={wide})
    kit.export()
    '''
    emit(cid, text, data, sketch_name, sketch)


def to220(cid, name, summary, pins, label, tab_text, die_text, specs, gotchas, sources, code_title, sketch_name,
          sketch, interfaces=(), note=""):
    five = len(pins) == 5
    fp = "TO-220-5" if five else "TO-220-3"
    data = dict(name=name, category="power", summary=summary, interfaces=list(interfaces), camera=[30, 26, 44],
                specs=specs, pins=pins,
                parts=[part("tab", "Metal tab", tab_text), part("die", "Regulator chip", die_text)],
                gotchas=gotchas,
                model_notes=(f"Lead spacing and body outline follow KiCad's {fp} footprint; pin order follows the TI datasheet "
                             "(front view, tab at the back). Tab height and the mounting hole are approximate. " + note).strip(),
                sources=sources + [TO220_5 if five else TO220], code=dict(title=code_title, fqbn=FQBN, libraries=[]),
                wiring=[])
    text = f'''
    """{name}, TO-220. Units: mm. Lead spacing from KiCad {fp}_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({[p["id"] for p in pins]!r}, {label!r}, pitch={1.7 if five else 2.54})
    kit.export()
    '''
    emit(cid, text, data, sketch_name, sketch)


def to92(cid, name, summary, pins, label, category, die_text, specs, gotchas, sources, code_title, sketch_name,
         sketch, interfaces=("Analog",), note=""):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=[18, 30, 32],
                specs=specs, pins=pins, parts=[part("die", "Chip", die_text)], gotchas=gotchas,
                model_notes=("Lead spacing (1.27 mm) follows KiCad's TO-92 footprint. Pins are listed in the order of the "
                             "datasheet's pin table, pin 1 first. The body shape is approximate. " + note).strip(),
                sources=sources + [TO92], code=dict(title=code_title, fqbn=FQBN, libraries=[]), wiring=[])
    text = f'''
    """{name}, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92({[p["id"] for p in pins]!r}, {label!r})
    kit.export()
    '''
    emit(cid, text, data, sketch_name, sketch)


# ================================================================== UCx84x current-mode PWM (DIP-8)
def uc84x_pins(vcc_text):
    return [
        ana("COMP", "COMP", "Error amplifier output and compensation pin. A network here sets the loop response. "
                            "Forcing it to ground gives zero duty cycle (datasheet).", ["pin 1"]),
        sin("VFB", "VFB", "Inverting input of the error amplifier, from the output feedback divider. The internal "
                          "reference is 2.5 V (datasheet).", ["pin 2"]),
        sin("ISENSE", "ISENSE", "Current-sense input. The PWM ends the on-time when this reaches about 1 V "
                                "(datasheet, 0.9 to 1.1 V). Put the switch-current sense resistor here.", ["pin 3"]),
        ana("RT_CT", "RT/CT", "Oscillator. RT goes to VREF and CT to GND. f = 1.72 / (RT x CT). RT must not be below "
                              "5 kOhm (datasheet).", ["pin 4"]),
        G("GND", "GND", "Ground. On the 8-pin package this is both the power and the analog ground.", ["pin 5"]),
        sout("OUTPUT", "OUTPUT", "Gate drive for the power MOSFET. It sources and sinks up to 1 A peak (datasheet). "
                                 "It is held low while VCC is below the turn-on threshold.", ["pin 6", "1 A peak"]),
        pw_in("VCC", "VCC", vcc_text, ["pin 7"], 12.0, 28.0),
        ana("VREF", "VREF", "5 V reference (datasheet). Bypass it with at least 0.1 uF of ceramic, close to the pin. "
                            "It supplies the timing resistor.", ["pin 8"]),
    ]


UC_SRC = [src("uc2842.pdf", "TI UC1842/2842/3842, UC1843/2843/3843, UC1844/2844/3844, UC1845/2845/3845 datasheet (PDF)",
              "pin functions (top view), UVLO thresholds, max duty cycle, VCC and OUTPUT limits, timing formula")]
UC_FAMILY_NOTE = ("Pinout and timing formula come from the combined UC1842 to UC3845 datasheet, which covers all six parts; "
                  "the UVLO and duty-cycle values for this part come from its electrical table.")


def uc84x_specs(uvlo, duty, fsw):
    return [
        ["Supply (VCC)", "12 to 28 V recommended (datasheet)"],
        ["UVLO", uvlo],
        ["Max duty cycle", duty],
        ["Switching frequency", fsw],
        ["Output", "1 A peak totem pole (gate drive)"],
        ["Reference", "5 V (4.9 to 5.1 V over temperature for the UC384x)"],
        ["Package", "DIP-8"],
    ]


UC_VCC_16 = "Supply. Start-up needs VCC above about 16 V (UVLO turn-on); the chip stops below about 10 V. The clamp is about 30 V."
UC_VCC_84 = "Supply. Start-up needs VCC above about 8.4 V (UVLO turn-on); the chip stops below about 7.6 V. The clamp is about 30 V."

dip("uc2842", "UC2842 current-mode PWM controller",
    "Current-mode PWM controller for off-line and DC-DC switchers. It turns on at 16 V and off at 10 V, and it can run close to 100 % duty.",
    uc84x_pins(UC_VCC_16), "UC2842", "UC2842 PWM",
    "Current-mode PWM controller die. It has an error amplifier, a current-sense comparator, a 5 V reference and a totem-pole gate driver.",
    uc84x_specs("On at 16 V, off at 10 V (UC2842 range 15 to 17 V / 9 to 11 V)", "97 % typical (92 to 100 %)",
                "Same as the oscillator frequency, 1.72 / (RT x CT)"),
    ["Start-up is at 16 V and shutdown at 10 V, so a 12 V supply will not start it. The UC2843 is the 8.4 V version.",
     "RT must not be below 5 kOhm (datasheet). A low RT breaks the oscillator.",
     "The output can reach nearly 100 % duty cycle. Design the converter with a current limit and a duty-cycle limit in mind."],
    UC_SRC, "Count the switching frequency", "uc2842_freq", PWM_SKETCH,
    interfaces=("PWM",), note=UC_FAMILY_NOTE)

dip("uc2843", "UC2843 current-mode PWM controller",
    "The 8.4 V turn-on version of the UC2842, with the same pins and up to 100 % duty cycle, for DC-DC work.",
    uc84x_pins(UC_VCC_84), "UC2843", "UC2843 PWM",
    "Current-mode PWM controller die. It has an error amplifier, a current-sense comparator, a 5 V reference and a totem-pole gate driver.",
    uc84x_specs("On at 8.4 V, off at 7.6 V (UC2843 range 7.8 to 9 V / 7 to 8.2 V)", "97 % typical (92 to 100 %)",
                "Same as the oscillator frequency, 1.72 / (RT x CT)"),
    ["UC2843 starts at 8.4 V and stops at 7.6 V. Use the UC2842 for off-line supplies (16 V start).",
     "Timing resistor must not be less than 5 kOhm, and the frequency is about 1.72 / (RT x CT).",
     "Same pin layout as the UC2842. The UVLO thresholds are the main difference."],
    UC_SRC, "Count the switching frequency", "uc2843_freq", PWM_SKETCH,
    interfaces=("PWM",), note=UC_FAMILY_NOTE)

dip("uc2844", "UC2844 current-mode PWM controller",
    "A UC2842 with a 50 % maximum duty cycle, for converters that must never run near full on-time.",
    uc84x_pins(UC_VCC_16), "UC2844", "UC2844 PWM",
    "Current-mode PWM controller die. The output is divided by two, so the gate drive runs at half the oscillator frequency.",
    uc84x_specs("On at 16 V, off at 10 V (UC2844 range 15 to 17 V / 9 to 11 V)", "48 % typical (46 to 50 %)",
                "Half the oscillator frequency (1.72 / (RT x CT) / 2)"),
    ["The gate-drive frequency is half the oscillator frequency on the UC2844, so a 100 kHz RT/CT setting gives 50 kHz at the MOSFET.",
     "The duty cycle is capped near 50 %, so it cannot be used where a 100 % duty cycle is needed.",
     "Start-up at 16 V: a 12 V supply will not start it."],
    UC_SRC, "Count the switching frequency", "uc2844_freq", PWM_SKETCH,
    interfaces=("PWM",), note=UC_FAMILY_NOTE)

dip("uc2845", "UC2845 current-mode PWM controller",
    "The 8.4 V turn-on version of the UC2844, with a 50 % maximum duty cycle, for 12 V DC-DC converters.",
    uc84x_pins(UC_VCC_84), "UC2845", "UC2845 PWM",
    "Current-mode PWM controller die. The output is divided by two, so the gate drive runs at half the oscillator frequency.",
    uc84x_specs("On at 8.4 V, off at 7.6 V (UC2845 range 7.8 to 9 V / 7 to 8.2 V)", "48 % typical (46 to 50 %)",
                "Half the oscillator frequency (1.72 / (RT x CT) / 2)"),
    ["The gate-drive frequency is half the oscillator frequency (datasheet), so the RT/CT setting is not the MOSFET frequency.",
     "The duty cycle is capped near 50 %.",
     "It starts at 8.4 V, which suits 12 V DC-DC work. The UC2844 is the 16 V version."],
    UC_SRC, "Count the switching frequency", "uc2845_freq", PWM_SKETCH,
    interfaces=("PWM",), note=UC_FAMILY_NOTE)

dip("uc3844", "UC3844 current-mode PWM controller",
    "The 0 to 70 C version of the UC2844 for off-line and DC-DC switchers, with a 50 % maximum duty cycle.",
    uc84x_pins("Supply. Start-up needs VCC above about 16 V (UVLO turn-on; 14.5 to 17.5 V over the UC3844 range); the chip stops near 10 V. The clamp is about 30 V."),
    "UC3844", "UC3844 PWM",
    "Current-mode PWM controller die. The output is divided by two, so the gate drive runs at half the oscillator frequency.",
    uc84x_specs("On at 16 V, off at 10 V (UC3844: 14.5 to 17.5 V / 8.5 to 11.5 V)", "48 % typical (47 to 50 %)",
                "Half the oscillator frequency (1.72 / (RT x CT) / 2)"),
    ["UC3844 is rated 0 to 70 C. The UC2844 is the -40 to 85 C version with the same pins.",
     "The gate-drive frequency is half the oscillator frequency, and the duty cycle is capped near 50 %.",
     "Start-up at about 16 V: a 12 V supply will not start it. The UC3845 is the 8.4 V version."],
    UC_SRC, "Count the switching frequency", "uc3844_freq", PWM_SKETCH,
    interfaces=("PWM",), note=UC_FAMILY_NOTE)

dip("uc3845", "UC3845 current-mode PWM controller",
    "The 0 to 70 C, 8.4 V turn-on version of the UC3844, for 12 V DC-DC converters with a 50 % maximum duty cycle.",
    uc84x_pins(UC_VCC_84), "UC3845", "UC3845 PWM",
    "Current-mode PWM controller die. The output is divided by two, so the gate drive runs at half the oscillator frequency.",
    uc84x_specs("On at 8.4 V, off at 7.6 V (UC3845: 7.8 to 9 V / 7 to 8.2 V)", "48 % typical (47 to 50 %)",
                "Half the oscillator frequency (1.72 / (RT x CT) / 2)"),
    ["UC3845 starts at 8.4 V and stops at 7.6 V, and its duty cycle is capped near 50 %.",
     "The gate-drive frequency is half the oscillator frequency (datasheet).",
     "Timing resistor must not be less than 5 kOhm."],
    UC_SRC, "Count the switching frequency", "uc3845_freq", PWM_SKETCH,
    interfaces=("PWM",), note=UC_FAMILY_NOTE)

# ================================================================== UC3825 high-speed PWM (DIP-16)
dip("uc3825", "UC3825 high-speed PWM controller",
    "A high-speed PWM controller with two output drivers (0.5 A DC, 2 A pulse), a 5.1 V reference and soft start, for DC-DC converters.",
    [
        sin("INV", "INV", "Error amplifier inverting input (pin 1). Feedback from the output divider.", ["pin 1"]),
        sin("NI", "NI", "Error amplifier non-inverting input (pin 2). Reference divider or set point.", ["pin 2"]),
        ana("EA_OUT", "E/A OUT", "Error amplifier output (pin 3). The datasheet limits its output current to 5 mA.", ["pin 3"]),
        ana("CLOCK", "CLOCK", "Clock output (pin 4). The datasheet limits its current to 5 mA; use it to sync a second chip.", ["pin 4"]),
        ana("RT", "RT", "Oscillator timing resistor (pin 5). The frequency is set by RT and CT.", ["pin 5"]),
        ana("CT", "CT", "Oscillator timing capacitor (pin 6).", ["pin 6"]),
        ana("RAMP", "RAMP", "Ramp input to the PWM comparator (pin 7).", ["pin 7"]),
        ana("SOFT_START", "SOFT START", "Soft-start capacitor (pin 8). The datasheet gives a 20 mA sink limit on this pin.", ["pin 8"]),
        ctl("ILIM_SD", "ILIM/SD", "Current limit and shutdown input (pin 9). It sets the cycle-by-cycle current limit and shuts the outputs down (datasheet).", ["pin 9"]),
        G("GND", "GND", "Ground for the logic and reference (pin 10). Use one clean ground for the controller's small signals.", ["pin 10"]),
        sout("OUT_A", "OUT A", "Output A (pin 11). Drives a MOSFET gate. Datasheet limits: 0.5 A DC, 2.0 A for 0.5 s pulses.", ["pin 11", "2 A pulse"]),
        G("PWR_GND", "PWR GND", "Power ground (pin 12) for the output drivers. Keep its return path short.", ["pin 12"]),
        pin("VC", "VC", "power", "Output stage supply (pin 13). Datasheet absolute maximum is 30 V, the same as VCC.", ["pin 13"], accepts=[0.0, 30.0]),
        sout("OUT_B", "OUT B", "Output B (pin 14). Same drive as OUT A. In push-pull operation the two outputs alternate.", ["pin 14", "2 A pulse"]),
        pw_in("VCC", "VCC", "Supply (pin 15). The UVLO start threshold is 8.8 to 9.6 V (typical 9.2 V) with 0.8 V hysteresis (datasheet). Absolute maximum 30 V.", ["pin 15"], 9.6, 30.0),
        pw_out("VREF", "VREF", "5.1 V reference output (pin 16). Bypass it with a ceramic capacitor close to the pin.", ["pin 16"], 5.1),
    ],
    "UC3825", "UC3825 PWM",
    "PWM controller die with a 5.1 V reference, an oscillator, a soft-start block, two output drivers and a current-limit comparator.",
    [["Supply (VCC, VC)", "30 V absolute maximum (datasheet)"],
     ["UVLO start", "8.8 to 9.6 V (typical 9.2 V), 0.8 V hysteresis"],
     ["Outputs", "0.5 A DC, 2.0 A pulse for 0.5 s (datasheet)"],
     ["Reference", "5.1 V"],
     ["Package", "DIP-16"]],
    ["The datasheet's absolute maximum for VCC is 30 V. Above that the chip is damaged; use a regulator for the 12 V or 24 V rail.",
     "Outputs are 0.5 A DC. Gate drive for a large MOSFET needs the 2 A pulse rating, and a series gate resistor controls ringing.",
     "The UVLO start threshold is about 9.2 V, so the chip does not start from a 5 V or 9 V rail that sags below it."],
    [src("uc3825.pdf", "TI UC1825 / UC2825 / UC3825 high-speed PWM datasheet (PDF)",
         "pin numbers (DIL-16 and SOIC-16 drawing read by eye), absolute maximum ratings, UVLO thresholds, output limits")],
    "Count the switching frequency", "uc3825_freq", PWM_SKETCH,
    interfaces=("PWM",), wide=False,
    note="Pin numbers were read from the SOIC-16 pin drawing, which uses the same numbering as the DIL-16 package.")

# ================================================================== SG3524 regulating PWM (DIP-16)
dip("sg3524", "SG3524 regulating PWM controller",
    "The classic 16-pin PWM power-supply controller: an error amplifier, an oscillator, a 5 V reference and two 100 mA output transistors.",
    [
        sin("IN_N", "IN-", "Error amplifier inverting input (pin 1). Feedback from the output divider.", ["pin 1"]),
        sin("IN_P", "IN+", "Error amplifier non-inverting input (pin 2). Its common-mode range is 1.8 to 3.4 V with the internal reference divider (datasheet).", ["pin 2"]),
        ana("OSC_OUT", "OSC OUT", "Oscillator output (pin 3), the datasheet's oscillator output terminal.", ["pin 3"]),
        sin("CL_P", "CURR LIM+", "Positive input of the current-limit amplifier (pin 4).", ["pin 4"]),
        sin("CL_N", "CURR LIM-", "Negative input of the current-limit amplifier (pin 5).", ["pin 5"]),
        ana("RT", "RT", "Timing resistor (pin 6). The datasheet gives 1.8 kOhm to 100 kOhm as practical values.", ["pin 6"]),
        ana("CT", "CT", "Timing capacitor (pin 7). The datasheet gives 0.001 uF to 0.1 uF as practical values.", ["pin 7"]),
        G("GND", "GND", "Ground (pin 8).", ["pin 8"]),
        ana("COMP", "COMP", "Compensation pin (pin 9). The error amplifier output; a network here sets the loop.", ["pin 9"]),
        ctl("SHUTDOWN", "SHUTDOWN", "Device shutdown input (pin 10). Used to turn the outputs off (datasheet shutdown function).", ["pin 10"]),
        lead("EMIT1", "EMIT 1", "Emitter of output transistor 1 (pin 11).", ["pin 11"]),
        lead("COL1", "COL 1", "Collector of output transistor 1 (pin 12). The datasheet collector output current is 100 mA.", ["pin 12", "100 mA"]),
        lead("COL2", "COL 2", "Collector of output transistor 2 (pin 13). Same 100 mA limit as output 1.", ["pin 13", "100 mA"]),
        lead("EMIT2", "EMIT 2", "Emitter of output transistor 2 (pin 14).", ["pin 14"]),
        pw_in("VCC", "VCC", "Supply (pin 15), 8 V to 40 V recommended (datasheet). Absolute maximum 40 V.", ["pin 15"], 8.0, 40.0),
        pw_out("REF_OUT", "REF OUT", "5 V reference output (pin 16). Reference current limit is 50 mA (datasheet).", ["pin 16"], 5.0),
    ],
    "SG3524", "SG3524 PWM",
    "PWM controller die: a 5 V reference, an error amplifier, a programmable oscillator, a pulse-steering flip-flop and two uncommitted transistors.",
    [["Supply (VCC)", "8 V to 40 V recommended; 40 V absolute maximum"],
     ["Outputs", "two uncommitted NPN transistors, 100 mA collector current"],
     ["Reference", "5 V, 50 mA"],
     ["Oscillator", "about 130 Hz to 722 kHz typical (datasheet)"],
     ["Package", "DIP-16"]],
    ["Both outputs are open-collector NPN transistors. They need a pull-up or a load to make a voltage, and they can only sink.",
     "The datasheet's push-pull output runs at half the oscillator frequency; single-ended runs at the oscillator frequency.",
     "Supply must stay at 8 V or more to run the chip. A 5 V Uno rail cannot power it."],
    [src("sg3524.pdf", "TI SG2524 / SG3524 regulating PWM datasheet (PDF)",
         "pin table (pin numbers, names and functions), absolute maximum VCC, recommended VCC, output and reference limits, oscillator range")],
    "Count the switching frequency", "sg3524_freq", PWM_SKETCH,
    interfaces=("PWM",))

# ================================================================== TL598 PWM (DIP-16)
dip("tl598", "TL598 PWM control circuit",
    "A complete PWM power-control chip with two totem-pole outputs (200 mA), a 5 V reference trimmed to 1 %, and undervoltage lockout.",
    [
        sin("1IN_P", "1IN+", "Error amplifier 1 non-inverting input (pin 1). Common-mode range is 0 V to VCC - 2 V (datasheet).", ["pin 1"]),
        sin("1IN_N", "1IN-", "Error amplifier 1 inverting input (pin 2).", ["pin 2"]),
        sin("FEEDBACK", "FEEDBACK", "Feedback input to the PWM comparator (pin 3).", ["pin 3"]),
        sin("DTC", "DTC", "Dead-time control comparator input (pin 4). It sets the minimum off time, and a fixed offset stops the two outputs from overlapping (datasheet).", ["pin 4"]),
        ana("CT", "CT", "Timing capacitor (pin 5).", ["pin 5"]),
        ana("RT", "RT", "Timing resistor (pin 6). Push-pull frequency is 1 / (2 RT CT); single-ended is 1 / (RT CT) (datasheet).", ["pin 6"]),
        G("SIGNAL_GND", "SIGNAL GND", "Signal ground (pin 7) for the error amplifiers, oscillator and reference. Keep it separate from POWER GND (pin 10).", ["pin 7"]),
        sout("OUT1", "OUT1", "Output 1 totem pole (pin 8). Sinks or sources up to 200 mA (datasheet title).", ["pin 8", "200 mA"]),
        sout("OUT2", "OUT2", "Output 2 totem pole (pin 9). Sinks or sources up to 200 mA.", ["pin 9", "200 mA"]),
        G("POWER_GND", "POWER GND", "Power ground (pin 10) for the output stages. Return the gate current here.", ["pin 10"]),
        lead("VC", "VC", "Output-stage supply (pin 11). It powers the totem-pole outputs; see the datasheet absolute maximum table.", ["pin 11"]),
        pw_in("VCC", "VCC", "Supply (pin 12). Recommended 7 V to 40 V (datasheet). Absolute maximum 41 V.", ["pin 12"], 7.0, 40.0),
        ctl("OUTPUT_CTRL", "OUTPUT CTRL", "Output mode select (pin 13). Tie it to GND for single-ended or parallel output; tie it to REF for push-pull (datasheet function table).", ["pin 13"]),
        pw_out("REF", "REF", "5 V reference output (pin 14), trimmed to 1 %. Use it for the timing network and the feedback divider.", ["pin 14"], 5.0),
        sin("2IN_N", "2IN-", "Error amplifier 2 inverting input (pin 15).", ["pin 15"]),
        sin("2IN_P", "2IN+", "Error amplifier 2 non-inverting input (pin 16).", ["pin 16"]),
    ],
    "TL598", "TL598 PWM",
    "PWM control die with two error amplifiers, a dead-time comparator, a pulse-steering flip-flop, a 5 V reference and undervoltage lockout.",
    [["Supply (VCC)", "7 V to 40 V recommended; 41 V absolute maximum"],
     ["Outputs", "two totem-pole outputs, 200 mA sink or source"],
     ["Reference", "5 V, trimmed to 1 %"],
     ["Output modes", "push-pull (REF on OUTPUT CTRL) or parallel (GND)"],
     ["Package", "DIP-16 (N)"]],
    ["Output control: GND selects parallel (single-ended) output, REF selects push-pull. In push-pull, the switching frequency is half the oscillator frequency.",
     "Two grounds: keep SIGNAL GND and POWER GND separate and join them at one point, or the gate current noise shows up on the feedback.",
     "The outputs are totem-pole drivers for MOSFET gates. They are not meant to drive loads directly."],
    [src("tl598.pdf", "TI TL598 PWM control circuits datasheet (PDF)",
         "pin numbers and names (drawing read by eye, D or N package), VCC range, 200 mA output, output control function, timing formulas")],
    "Count the switching frequency", "tl598_freq", PWM_SKETCH,
    interfaces=("PWM",),
    note="Pin numbers were read from the D or N package drawing; the extracted text pin block was scrambled.")

# ================================================================== LM2574 buck (PDIP-8)
dip("lm2574", "LM2574 buck switching regulator",
    "A step-down (buck) switching regulator with an internal switch, rated for 0.5 A output. Fixed and adjustable versions.",
    [
        sin("FB", "FB", "Feedback input (pin 1). For the adjustable version, connect the midpoint of the divider here. For a fixed version, connect the output directly (datasheet).", ["pin 1"]),
        G("SIG_GND", "SIG GND", "Signal ground (pin 2), the reference for the internal circuits. Connect to the system ground.", ["pin 2"]),
        ctl("ON_OFF", "ON/OFF", "Enable (pin 3). Low turns the regulator on, high turns it off. Do not leave it floating (datasheet).", ["pin 3"]),
        G("PWR_GND", "PWR GND", "Power ground (pin 4). The return path for the input capacitor and the output switch; keep it short.", ["pin 4"]),
        pin("VIN", "VIN", "lead", "Input supply (pin 5), up to 40 V (datasheet recommended maximum; 60 V on the LM2574HV). The datasheet gives no minimum in its operating table; the input must sit above the output by the regulator's dropout. Bypass it with CIN close to the pin.", ["pin 5"]),
        nc("NC6", "No internal connection (pin 6). Solder it to the PCB for heat transfer (datasheet).", ["pin 6"]),
        ana("OUTPUT", "OUTPUT", "Switch output (pin 7), a switching node. Connect the inductor and the cathode of the catch diode here.", ["pin 7"]),
        nc("NC8", "No internal connection (pin 8). Solder it to the PCB for heat transfer (datasheet).", ["pin 8"]),
    ],
    "LM2574", "LM2574 buck",
    "Buck regulator die: an internal high-side switch, an oscillator, a comparator and a feedback amplifier with a soft-start.",
    [["Output current", "0.5 A (datasheet)"],
     ["Input", "up to 40 V (60 V for the LM2574HV)"],
     ["Switching frequency", "52 kHz typical"],
     ["Output versions", "fixed and adjustable"],
     ["Package", "PDIP-8"]],
    ["It switches the input through an inductor, so it needs a catch diode (a Schottky) from the switch node to ground and an inductor, not just a resistor.",
     "The output is limited to 0.5 A. A larger load needs a different regulator.",
     "The switch node swings from below ground to the input voltage. Keep the catch diode and the input capacitor loop short."],
    [src("lm2574.pdf", "TI LM2574 / LM2574HV simple switcher datasheet (PDF)",
         "pin table (PDIP numbering), 0.5 A output, 40 V and 60 V input limits, 52 kHz oscillator, catch-diode and layout notes")],
    "Read the regulator output", "lm2574_read",
    volt_sketch("Read the buck regulator output on A0.", 2.0,
                "Connect the regulator output to A0 through two 10 kOhm resistors (the output must not exceed 10 V)."),
    interfaces=("Analog",),
    note="The divider on the A0 input is an example; the ratio depends on the resistors you choose.")

# ================================================================== LM2675 buck (DIP-8)
dip("lm2675", "LM2675 buck switching regulator",
    "A step-down (buck) switching regulator rated for 1 A, with an internal high-side switch and fixed 3.3, 5 and 12 V or adjustable output.",
    [
        ana("CB", "CB", "Bootstrap capacitor connection (pin 1). Connect a 470 nF capacitor from CB to VSW (datasheet).", ["pin 1"]),
        nc("NC2", "No connect (pin 2).", ["pin 2"]),
        nc("NC3", "No connect (pin 3).", ["pin 3"]),
        sin("FB", "FB", "Feedback input (pin 4). Divider midpoint for the adjustable version; the output for a fixed version (datasheet).", ["pin 4"]),
        ctl("ON_OFF", "ON/OFF", "Enable (pin 5). High or floating turns the regulator on; low turns it off (datasheet).", ["pin 5"]),
        G("GND", "GND", "Power ground (pin 6). Ground of CIN and COUT; the path to CIN must be short.", ["pin 6"]),
        pw_in("VIN", "VIN", "Supply input (pin 7). 6.5 V to 40 V recommended (datasheet). Bypass it with CIN close to the pin.", ["pin 7"], 6.5, 40.0),
        ana("VSW", "VSW", "Switch node (pin 8). Connect the inductor and the catch diode cathode here.", ["pin 8"]),
    ],
    "LM2675", "LM2675 buck",
    "Buck regulator die: an internal high-side power switch, a bootstrap driver, an oscillator and a feedback comparator.",
    [["Output current", "1 A (datasheet)"],
     ["Input", "6.5 V to 40 V recommended (datasheet)"],
     ["Output versions", "3.3 V, 5 V, 12 V fixed; adjustable"],
     ["Package", "DIP-8 (N)"]],
    ["It needs a catch diode, an inductor and the 470 nF bootstrap capacitor from CB to VSW. Missing the bootstrap capacitor stops the high-side driver.",
     "The datasheet's current limit is for the chip's switch. Size the inductor so the peak current stays below it.",
     "The VSW node swings below ground during switching. Keep the catch-diode loop small."],
    [src("lm2675.pdf", "TI LM2675 simple switcher datasheet (PDF)",
         "pin table (D or P package drawing read by eye), 1 A output, 6.5 to 40 V input, bootstrap and catch-diode notes")],
    "Read the regulator output", "lm2675_read",
    volt_sketch("Read the buck regulator output on A0.", 2.0,
                "Connect the regulator output to A0 through two 10 kOhm resistors (the output must not exceed 10 V)."),
    interfaces=("Analog",),
    note="Pin numbers were read from the D or P package drawing, where the text table and the drawing agree.")

# ================================================================== LM2577 boost / flyback (TO-220-5)
to220("lm2577", "LM2577 boost and flyback switching regulator",
      "A step-up (boost), flyback or forward switching regulator. It takes 3.5 V to 40 V in and has an internal switch, in a 5-pin TO-220.",
      [
          ana("COMP", "COMP", "Error amplifier compensation (pin 1). A network here sets the loop response.", ["pin 1"]),
          sin("FB", "FEEDBACK", "Feedback input (pin 2). The fixed versions connect the output here; the adjustable version uses a divider.", ["pin 2"]),
          G("GND", "GND", "Ground (pin 3). The metal tab is ground too.", ["pin 3", "tab"]),
          ana("SWITCH", "SWITCH", "Switch output (pin 4), the internal power transistor's collector. It switches up to the output voltage and needs a diode and an inductor.", ["pin 4"]),
          pw_in("VIN", "VIN", "Input (pin 5), 3.5 V to 40 V (datasheet). Bypass it with an input capacitor close to the pin.", ["pin 5"], 3.5, 40.0),
      ],
      "LM2577", "The metal tab is connected to ground (the GND pin, pin 3 on the datasheet drawing).",
      "Switching regulator die: a 52 kHz oscillator, an error amplifier, a current-mode comparator and a power switch rated for 6 A.",
      [["Input", "3.5 V to 40 V (datasheet)"],
       ["Switching", "52 kHz internal oscillator"],
       ["Topologies", "step-up (boost), flyback, forward"],
       ["Switch rating", "6 A and 65 V absolute maximum (datasheet)"],
       ["Package", "5-lead TO-220 (T)"]],
      ["It is a boost-type regulator: the output is above the input. A boost cannot drop the voltage below the input, so do not use it as a buck.",
       "The switch node carries the inductor current. Put a fast catch diode (Schottky) between the switch and the output.",
       "Feedback sets the output voltage: the datasheet's fixed versions connect FEEDBACK to the output directly."],
      [src("lm2577.pdf", "TI LM2577 simple switcher step-up regulator datasheet (PDF)",
           "5-lead TO-220 pin figure (pin numbers and names), input range, 52 kHz oscillator, 6 A switch rating, topologies")],
      "Read the converter output", "lm2577_read",
      volt_sketch("Read the boost converter output on A0.", 2.0,
                  "Connect the converter output to A0 through two 10 kOhm resistors (keep the output under 10 V)."),
      interfaces=("Analog",))

# ================================================================== TLV431 shunt reference (TO-92)
to92("tlv431", "TLV431 adjustable shunt reference",
     "A programmable shunt reference: it sets a voltage from its 1.24 V reference up to 6 V with two resistors, in a 3-lead TO-92.",
     [cathode("CATHODE", "CATHODE", "Shunt current and voltage input (pin 1). This is the output voltage terminal; it sinks current to set the voltage.", ["pin 1"]),
      anode("ANODE", "ANODE", "Common pin (pin 2), normally connected to ground (datasheet).", ["pin 2"]),
      ana("REF", "REF", "Reference input (pin 3). It is 1.24 V relative to the anode (datasheet). Set the cathode voltage with a divider from the cathode.", ["pin 3"])],
     "TLV431", "power",
     "A bandgap reference and an op-amp-like comparator in one package. The reference input is compared with a 1.24 V internal reference.",
     [["Reference", "1.24 V (datasheet)"],
      ["Output voltage", "1.24 V to 6 V (datasheet)"],
      ["Tolerance", "1 % (TLV431A), 0.5 % (TLV431B), 1.5 % (TLV431)"],
      ["Absolute maximum", "cathode 7 V, 20 mA continuous"],
      ["Package", "TO-92 (LP)"]],
     ["Shunt references need a series resistor from the supply to the cathode. Without it the cathode runs away.",
      "Pin order in the TO-92 table is CATHODE 1, ANODE 2, REF 3. Check the marking and the table before you wire it, since other reference parts use different orders.",
      "The reference pin is a comparator input. Keep the divider's current well above the reference current."],
     [src("tlv431.pdf", "TI TLV431 / TLV431A / TLV431B low-voltage adjustable shunt reference datasheet (PDF)",
          "TO-92 pin table (CATHODE 1, ANODE 2, REF 3), 1.24 V reference, 6 V output range, absolute maximum ratings")],
     "Read the cathode voltage", "tlv431_read",
     volt_sketch("Read the cathode voltage on A0.", 1.0,
                 "Connect CATHODE to A0 directly only while the cathode stays below 5 V. Above 5 V, add a divider and set DIVIDER_RATIO to (R_top + R_bottom) / R_bottom."),
     interfaces=("Analog",))

# ================================================================== LP2950 / LP2951 (TO-92 and DIP-8)
to92("lp2950", "LP2950 low-dropout regulator (TO-92)",
     "A low-dropout 100 mA regulator in a 3-lead TO-92, for battery-powered designs that need a stable output with little headroom.",
     [lead("OUTPUT", "OUTPUT", "Regulated output (pin 1). Up to 100 mA (datasheet). The output needs a capacitor for stability.", ["pin 1", "100 mA"]),
      G("GND", "GND", "Ground (pin 2).", ["pin 2"]),
      pw_in("INPUT", "INPUT", "Supply input (pin 3). Operating range 2 V to 30 V (datasheet). The datasheet recommends a 1 uF or larger capacitor from here to ground.", ["pin 3"], 2.0, 30.0)],
     "LP2950", "power",
     "Low-dropout regulator die: a PNP pass device, a reference and an error amplifier.",
     [["Output current", "100 mA (datasheet)"],
      ["Input", "2 V to 30 V (datasheet)"],
      ["Package", "TO-92 (LP)"]],
     ["The TO-92 version has no error flag or shutdown pin; those are on the LP2951 DIP-8.",
      "Output voltage is set by the version you buy (the datasheet lists fixed and adjustable options); check the marking.",
      "It needs an output capacitor for stability, and the datasheet asks for a specific ESR range on the larger capacitors."],
     [src("lp2950.pdf", "TI LP2950 / LP2951 micropower low-dropout regulator datasheet (PDF)",
          "TO-92 pin table (OUTPUT 1, GND 2, INPUT 3), 100 mA output, 2 V to 30 V input, output capacitor notes")],
     "Read the regulator output", "lp2950_read",
     volt_sketch("Read the regulator output on A0 (fixed 5 V version assumed).", 1.0,
                 "Connect the regulator OUTPUT to A0 directly; the Uno reads 0 to 5 V."),
     interfaces=("Analog",),
     note="The TO-92 drawing in the datasheet is a bottom view; the pins are listed as the pin table numbers them.")

dip("lp2951", "LP2951 regulator with error flag and shutdown (DIP-8)",
    "A 100 mA low-dropout regulator in an 8-pin package, with an error flag that warns when the output drops, a shutdown input and an adjustable output.",
    [
        lead("OUTPUT", "OUTPUT", "Regulated output (pin 1). Up to 100 mA (datasheet).", ["pin 1"]),
        sin("SENSE", "SENSE", "Senses the output voltage (pin 2). For the fixed version, tie it to OUTPUT and tie FEEDBACK to VTAP (datasheet).", ["pin 2"]),
        ctl("SHUTDOWN", "SHUTDOWN", "Shutdown input (pin 3). Used for sequencing several supplies together (datasheet).", ["pin 3"]),
        G("GND", "GND", "Ground (pin 4).", ["pin 4"]),
        ctl("ERROR", "ERROR", "Active-low open-drain error output (pin 5). It goes low when the output drops 6 % below nominal (datasheet).", ["pin 5"]),
        ana("VTAP", "VTAP", "Tap of the internal resistor divider (pin 6). Tie it to FEEDBACK for the fixed-output option (datasheet).", ["pin 6"]),
        sin("FEEDBACK", "FEEDBACK", "Output voltage setting (pin 7). For the adjustable option, a resistor divider from OUTPUT sets the voltage (datasheet).", ["pin 7"]),
        pw_in("INPUT", "INPUT", "Supply input (pin 8). Operating range 2 V to 30 V (datasheet).", ["pin 8"], 2.0, 30.0),
    ],
    "LP2951", "LP2951", "Low-dropout regulator die with a reference, an error comparator for the flag, and a shutdown input.",
    [["Output current", "100 mA (datasheet)"],
     ["Input", "2 V to 30 V (datasheet)"],
     ["Error flag", "active-low, open drain"],
     ["Shutdown", "yes (shutdown input)"],
     ["Package", "DIP-8 (P or D)"]],
    ["The ERROR output is open drain: it needs a pull-up resistor to read high, and it only pulls low.",
     "The fixed version needs SENSE tied to OUTPUT and FEEDBACK tied to VTAP. Leaving them open gives the adjustable setting with no divider.",
     "Pin order from the datasheet table: 1 OUTPUT, 2 SENSE, 3 SHUTDOWN, 4 GND, 5 ERROR, 6 VTAP, 7 FEEDBACK, 8 INPUT."],
    [src("lp2951.pdf", "TI LP2950 / LP2951 micropower low-dropout regulator datasheet (PDF)",
         "D or P package drawing and pin table (pin numbers and functions), 100 mA output, error flag and shutdown behaviour")],
    "Read the regulator output", "lp2951_read",
    volt_sketch("Read the regulator output on A0 (fixed 5 V version assumed).", 1.0,
                "Connect the regulator OUTPUT to A0 directly; the Uno reads 0 to 5 V."),
    interfaces=("Analog", "Digital"),
    note="Pin numbers follow the datasheet's D or P package drawing and pin table, which agree.")

# ================================================================== LM78L (TO-92)
to92("lm78l05", "LM78L05 5 V regulator (TO-92)",
     "A 5 V, 100 mA positive regulator in a small TO-92 package, for low-current parts that need a quiet 5 V rail.",
     [lead("VOUT", "VOUT", "Regulated 5 V output (pin 1). 100 mA maximum (datasheet). The datasheet calls for a small output capacitor.", ["pin 1", "100 mA"]),
      G("GND", "GND", "Ground (pin 2).", ["pin 2"]),
      pw_in("VIN", "VIN", "Input (pin 3). Operating range 5.1 V to 30 V for the new chip (datasheet). Absolute maximum 45 V (new chip) or 35 V (legacy chip).", ["pin 3"], 5.1, 30.0)],
     "LM78L", "power",
     "Fixed-output linear regulator die: a bandgap reference, an error amplifier, a pass transistor and current and thermal limits.",
     [["Output", "5 V"],
      ["Current", "100 mA"],
      ["Input", "5.1 V to 30 V (new chip), 45 V absolute maximum"],
      ["Package", "TO-92"]],
     ["It drops the extra input voltage as heat: 12 V in, 5 V out at 100 mA is 0.7 W.",
      "Legacy and new chips differ: the legacy chip's absolute maximum input is 35 V. Check the marking before a high-voltage design.",
      "The datasheet gives a recommended input capacitor; use it close to the input pin."],
     [src("lm78l.pdf", "TI LM78L 100 mA fixed-output linear regulator datasheet (PDF)",
          "TO-92 pin table (VOUT 1, GND 2, VIN 3), 100 mA output, input range and absolute maximum ratings for the new and legacy chips")],
     "Read the 5 V rail", "lm78l05_rail",
     volt_sketch("Read the 5 V output on A0.", 1.0,
                 "Connect VOUT to A0 directly. The 5 V output is within the Uno's 0 to 5 V input range."),
     interfaces=("Analog",))

to92("lm78l12", "LM78L12 12 V regulator (TO-92)",
     "A 12 V, 100 mA positive regulator in a small TO-92 package, for low-current 12 V loads.",
     [lead("VOUT", "VOUT", "Regulated 12 V output (pin 1). 100 mA maximum (datasheet).", ["pin 1", "100 mA"]),
      G("GND", "GND", "Ground (pin 2).", ["pin 2"]),
      pw_in("VIN", "VIN", "Input (pin 3). Must stay above the output plus the dropout voltage (datasheet). Absolute maximum 45 V (new chip) or 35 V (legacy chip).", ["pin 3"], 14.5, 45.0)],
     "LM78L", "power",
     "Fixed-output linear regulator die, the 12 V version of the LM78L family, with a bandgap reference and current and thermal limits.",
     [["Output", "12 V"],
      ["Current", "100 mA"],
      ["Input", "above about 14.5 V for regulation; 45 V absolute maximum (new chip)"],
      ["Package", "TO-92"]],
     ["The input has to be above 12 V plus the dropout voltage. A 12 V battery cannot regulate 12 V.",
      "Legacy and new chips differ in absolute maximum input (35 V and 45 V); check the marking.",
      "The power dissipated in the chip is (VIN - 12 V) x current. 24 V in at 100 mA is 1.2 W."],
     [src("lm78l.pdf", "TI LM78L 100 mA fixed-output linear regulator datasheet (PDF)",
          "TO-92 pin table (VOUT 1, GND 2, VIN 3), 12 V version, 100 mA output, absolute maximum input for the new and legacy chips")],
     "Read the 12 V rail", "lm78l12_rail",
     volt_sketch("Read the 12 V output on A0 through a divider.", 2.0,
                 "Connect VOUT to A0 through two 10 kOhm resistors. The divider keeps 12 V at 6 V on the pin."),
     interfaces=("Analog",))

# ================================================================== UA78M05 and UA7812 (TO-220)
to220("ua78m05", "UA78M05 5 V regulator (TO-220)",
      "A 5 V, 500 mA positive regulator in a 3-lead TO-220 package, from Texas Instruments' own uA78M series.",
      [pw_in("INPUT", "INPUT", "Input (pin 1). Operating range 5.3 V to 30 V on the new chip, 5.3 V to 25 V on the legacy chip (datasheet). Absolute maximum 35 V (legacy chip) or 45 V (new chip).", ["pin 1"], 5.3, 30.0),
       G("COMMON", "COMMON", "Common ground (pin 2).", ["pin 2"]),
       pw_out("OUTPUT", "OUTPUT", "Regulated 5 V output (pin 3). 500 mA maximum (datasheet).", ["pin 3", "500 mA"], 5.0)],
      "UA78M05", "Metal tab. Bolt to a heatsink. The datasheet's package drawing shows the tab connection.",
      "Fixed 5 V regulator die: a reference, an error amplifier, a series pass transistor and current, thermal and safe-area protection.",
      [["Output", "5 V"],
       ["Current", "500 mA (datasheet)"],
       ["Input", "5.3 V to 30 V on the new chip, 5.3 V to 25 V on the legacy chip (datasheet)"],
       ["Package", "TO-220 (KC)"]],
      ["Input must stay 5.3 V or more; at 5 V in, the output drops out.",
       "Dissipation is (VIN - 5 V) x current. 12 V in at 500 mA is 3.5 W, which needs a heatsink.",
       "Legacy and new chips differ in absolute maximum input (35 V and 45 V); check the marking."],
      [src("ua78m.pdf", "TI UA78M00 series 500 mA positive regulator datasheet (PDF)",
           "pin table (INPUT 1, COMMON 2, OUTPUT 3), 500 mA output, 5.3 to 30 V recommended input, absolute maximum ratings")],
      "Read the 5 V rail", "ua78m05_rail",
      volt_sketch("Read the 5 V output on A0.", 1.0,
                  "Connect OUTPUT to A0 directly. The 5 V output is within the Uno's 0 to 5 V input range."),
      interfaces=("Analog",))

to220("ua7812", "UA7812 12 V regulator (TO-220)",
      "A 12 V, 1.5 A positive regulator in a 3-lead TO-220 package, from Texas Instruments' uA78 series.",
      [pw_in("INPUT", "INPUT", "Input (pin 1). Recommended range 14.5 V to 30 V (datasheet). Absolute maximum 35 V.", ["pin 1"], 14.5, 30.0),
       G("COMMON", "COMMON", "Common ground (pin 2).", ["pin 2"]),
       pw_out("OUTPUT", "OUTPUT", "Regulated 12 V output (pin 3). 1.5 A (datasheet).", ["pin 3", "1.5 A"], 12.0)],
      "UA7812", "Metal tab. Bolt to a heatsink. The datasheet's package drawing shows the tab connection.",
      "Fixed 12 V regulator die: a reference, an error amplifier, a series pass transistor and current, thermal and safe-area protection.",
      [["Output", "12 V"],
       ["Current", "1.5 A (datasheet)"],
       ["Input", "14.5 V to 30 V recommended; 35 V absolute maximum"],
       ["Package", "TO-220 (KC)"]],
      ["Input must stay at 14.5 V or more to hold 12 V. A 12 V battery cannot regulate 12 V.",
       "Dissipation is (VIN - 12 V) x current. 24 V in at 1 A is 12 W, which needs a large heatsink.",
       "This is the Texas Instruments uA7812; a 7812 from another maker may have different limits."],
      [src("ua78.pdf", "TI uA7805 / uA7808 / uA7810 / uA7812 / uA7815 / uA7824 positive regulator datasheet (PDF)",
           "pin table (INPUT 1, COMMON 2, OUTPUT 3), 1.5 A output, 14.5 to 30 V recommended input, 35 V absolute maximum")],
      "Read the 12 V rail", "ua7812_rail",
      volt_sketch("Read the 12 V output on A0 through a divider.", 2.0,
                  "Connect OUTPUT to A0 through two 10 kOhm resistors. The divider keeps 12 V at 6 V on the pin."),
      interfaces=("Analog",))

# ================================================================== adjustable regulators (TO-220, TO-92)
to220("lm338", "LM338 adjustable regulator (5 A, TO-220)",
      "An adjustable positive regulator rated for 5 A, from 1.2 V to 32 V set by two resistors.",
      [lead("ADJ", "ADJ", "Adjust pin (pin 1). The output is set by a resistor divider between OUTPUT and ADJ (datasheet).", ["pin 1"]),
       lead("VOUT", "VOUT", "Regulated output (pin 2). Rated for more than 5 A (datasheet).", ["pin 2"]),
       pw_in("VIN", "VIN", "Input (pin 3). The input-to-output difference must stay between 3 V and 35 V (datasheet conditions).", ["pin 3"], 3.0, 35.0)],
      "LM338", "Metal tab. Bolt to a heatsink. The datasheet's package drawing shows the tab connection.",
      "Adjustable regulator die with a 1.25 V reference, an error amplifier, a pass transistor and current, thermal and safe-area protection.",
      [["Output", "1.2 V to 32 V, adjustable"],
       ["Current", "5 A (datasheet)"],
       ["Input-output difference", "3 V to 35 V (datasheet)"],
       ["Package", "TO-220"]],
      ["Output = reference x (1 + R2 / R1) plus the adjust current. Keep the divider current well above the adjust pin's current.",
       "The input-to-output difference must stay under 35 V. Heat is (VIN - VOUT) x current.",
       "A 5 A part still needs a heatsink at a few watts of dissipation."],
      [src("lm338.pdf", "TI LM138 / LM338 adjustable 5 A regulator datasheet (PDF)",
           "pin table (ADJ 1, VOUT 2, VIN 3), 1.2 V to 32 V output range, 5 A output, input-output differential limit")],
      "Read the adjustable output", "lm338_read",
      volt_sketch("Read the adjustable output on A0 through a divider.", 2.0,
                  "Connect VOUT to A0 through two 10 kOhm resistors. Set the ratio to match your divider; the output must stay under 10 V."),
      interfaces=("Analog",))

to220("lm1086", "LM1086 1.5 A low-dropout regulator (TO-220)",
      "A 1.5 A low-dropout regulator with the LM317 pinout, available as an adjustable or a fixed 1.8, 2.5, 3.3 or 5 V part.",
      [lead("ADJ_GND", "ADJ/GND", "Adjust pin on the adjustable version (pin 1). Ground pin on the fixed versions (datasheet).", ["pin 1"]),
       lead("VOUT", "VOUT", "Regulated output (pin 2). The metal tab is also the output (datasheet pin table lists VOUT pin 2 and TAB).", ["pin 2"]),
       pw_in("VIN", "VIN", "Input (pin 3). Maximum input-to-output differential is 29 V for the adjustable version (datasheet). Needs about 1.5 V over the output at full current (dropout).", ["pin 3"], 6.5, 29.0)],
      "LM1086", "Metal tab, connected to the output (VOUT). Bolt to a heatsink.",
      "Low-dropout regulator die with a 1.25 V reference, a pass transistor and current, thermal and safe-area protection.",
      [["Output current", "1.5 A (datasheet)"],
       ["Dropout", "1.5 V at 1.5 A (datasheet)"],
       ["Max input-to-output", "29 V (adjustable)"],
       ["Output versions", "adjustable, 1.8, 2.5, 3.3, 5 V"],
       ["Package", "TO-220 (NDE)"]],
      ["It has the LM317 pinout (datasheet), and its tab is connected to VOUT (datasheet pin table). Check the pin before you swap it in.",
       "Dropout is 1.5 V at 1.5 A: a 5 V fixed part needs at least 6.5 V in at full load.",
       "The fixed versions connect pin 1 to ground, not to the adjust network."],
      [src("lm1086.pdf", "TI LM1086 1.5 A low-dropout positive regulator datasheet (PDF)",
           "pin table (ADJ/GND 1, VOUT 2 and tab, VIN 3), 1.5 A output, 1.5 V dropout, 29 V maximum differential")],
      "Read the regulator output", "lm1086_read",
      volt_sketch("Read the regulator output on A0 through a divider.", 2.0,
                  "Connect VOUT to A0 through two 10 kOhm resistors. Set the ratio to match your divider; the output must stay under 10 V."),
      interfaces=("Analog",))

to92("lm317l", "LM317L adjustable regulator (100 mA, TO-92)",
     "A small adjustable regulator for up to 100 mA, from 1.25 V to 37 V set by two resistors, in a TO-92 package.",
     [pw_in("INPUT", "INPUT", "Input (pin 1). Input-to-output difference must stay between 2.5 V and 37 V (datasheet).", ["pin 1"], 2.5, 37.0),
      lead("OUTPUT", "OUTPUT", "Regulated output (pin 2). Up to 100 mA (datasheet).", ["pin 2", "100 mA"]),
      lead("ADJ", "ADJUSTMENT", "Adjustment pin (pin 3). A divider from OUTPUT sets the voltage above the 1.25 V reference (datasheet).", ["pin 3"])],
     "LM317L", "power",
     "Adjustable regulator die with a 1.25 V reference, an error amplifier, a pass transistor and current and thermal limits.",
     [["Output", "1.25 V to 37 V, adjustable"],
      ["Current", "up to 100 mA"],
      ["Input-output difference", "2.5 V to 37 V (datasheet)"],
      ["Package", "TO-92 (LP)"]],
     ["The 1.25 V reference is across the top resistor R1 (from OUTPUT to ADJUSTMENT). Use a bleeder current of several milliamps for accuracy.",
      "Input-to-output difference must stay under 37 V. A 12 V-to-5 V drop at 100 mA is 0.7 W in a TO-92.",
      "Pin order is INPUT, OUTPUT, ADJUSTMENT, which is different from the LM317 TO-220 (ADJ, OUT, IN). Check the package."],
     [src("lm317l.pdf", "TI LM317L 100 mA adjustable regulator datasheet (PDF)",
          "TO-92 pin table (INPUT 1, OUTPUT 2, ADJUSTMENT 3), 1.25 V to 37 V output range, 100 mA output, input-output limits")],
     "Read the adjustable output", "lm317l_read",
     volt_sketch("Read the adjustable output on A0 through a divider.", 2.0,
                 "Connect OUTPUT to A0 through two 10 kOhm resistors. The output must stay under 10 V."),
     interfaces=("Analog",))

# ================================================================== LM79L05 (negative, TO-92)
to92("lm79l05", "LM79L05 -5 V regulator (TO-92)",
     "A negative 5 V, 100 mA regulator in a small TO-92 package, for negative rails in low-current analog circuits.",
     [G("GND", "GND", "Ground (pin 1). The reference for the negative output.", ["pin 1"]),
      pin("VIN", "-VIN", "power", "Negative input (pin 2). Absolute maximum is -35 V (datasheet). The datasheet's test input for the -5 V version is -10 V; the minimum input magnitude for regulation is about 7.3 V at 100 mA.", ["pin 2"], accepts=[-35.0, -7.3]),
      pw_out("VOUT", "-VOUT", "Negative regulated output (pin 3), -5 V, 100 mA (datasheet).", ["pin 3", "100 mA"], -5.0)],
     "LM79L", "power",
     "Negative fixed-output regulator die, the mirror of the 78L family, with current and thermal limits.",
     [["Output", "-5 V"],
      ["Current", "100 mA (datasheet)"],
      ["Input", "more negative than the output; -35 V absolute maximum"],
      ["Package", "TO-226 (TO-92 body)"]],
     ["The input is the most negative pin. Ground is the reference, so -VIN sits below ground and the output is below ground too.",
      "A negative regulator needs a negative supply to run. It cannot be fed from a positive rail.",
      "The datasheet draws the TO-226 package from the bottom: GND, -VIN, -VOUT from left to right, and pin numbers follow that order."],
     [src("lm79l.pdf", "TI LM79L05 / LM79L12 / LM79L15 negative 100 mA regulator datasheet (PDF)",
          "TO-226 pin figure (bottom view, GND 1, -VIN 2, -VOUT 3), -5 V output, 100 mA, -35 V absolute maximum input")],
     "Read the negative rail", "lm79l05_rail",
     "\n// Negative rail check: the LM79L05 output is below ground, so the Uno cannot read it directly.\n"
     "// Use a level shifter or an op amp before A0. This sketch only prints a reminder; no wiring is needed.\n"
     "void setup() {\n  Serial.begin(9600);\n}\n\n"
     "void loop() {\n  Serial.println(\"The LM79L05 output is below ground: measure it with a meter, not A0.\");\n  delay(2000);\n}\n",
     interfaces=())

# ================================================================== LM2936 5 V LDO (TO-92)
to92("lm2936", "LM2936 5 V low-dropout regulator (TO-92)",
     "A 5 V, 50 mA low-dropout regulator in a TO-92 package. Its input tolerates up to 40 V, so it can take a 12 V or 24 V supply.",
     [pw_out("OUT", "OUT", "Regulated 5 V output (pin 1). 50 mA maximum (datasheet). Needs an output capacitor with a specific ESR range.", ["pin 1", "50 mA"], 5.0),
      G("GND", "GND", "Ground (pin 2).", ["pin 2"]),
      pw_in("IN", "IN", "Unregulated input (pin 3). Operating range 5.5 V to 40 V (datasheet). Survives -50 V to 60 V.", ["pin 3"], 5.5, 40.0)],
     "LM2936", "power",
     "Low-dropout regulator die: a PNP pass device with low quiescent current, a reference, an error amplifier and protection.",
     [["Output", "5 V (this model; the datasheet also lists 3.0 V and 3.3 V fixed versions)"],
      ["Current", "50 mA (datasheet)"],
      ["Input", "5.5 V to 40 V (datasheet operating range)"],
      ["Package", "TO-92"]],
     ["Operating range starts at 5.5 V in, so a 5 V in does not regulate 5 V out.",
      "Dropout is about 200 mV at 50 mA (datasheet typical), so it is an efficient choice for 6 V to 12 V input.",
      "Output capacitor ESR matters for stability; check the datasheet's ESR range before you pick a part."],
     [src("lm2936.pdf", "TI LM2936 low-dropout 50 mA regulator datasheet (PDF)",
          "TO-92 pin table (OUT 1, GND 2, IN 3), 5 V fixed output, 50 mA, 5.5 to 40 V input, dropout typical")],
     "Read the 5 V rail", "lm2936_rail",
     volt_sketch("Read the 5 V output on A0.", 1.0,
                 "Connect OUT to A0 directly. The 5 V output is within the Uno's 0 to 5 V input range."),
     interfaces=("Analog",),
     note="Pin order follows the datasheet pin table: OUT 1, GND 2, IN 3.")

# ================================================================== LM555 and TLC551 timers (DIP-8)
dip("lm555", "LM555 timer",
    "The classic 555 timer from Texas Instruments: one resistor and one capacitor set the time for a one-shot or a blinking output.",
    [
        G("GND", "GND", "Ground (pin 1).", ["pin 1"]),
        sin("TRIG", "TRIG", "Trigger input (pin 2). A negative pulse below 1/3 of VCC starts the output (datasheet).", ["pin 2"]),
        sout("OUT", "OUT", "Output waveform (pin 3). Its high and low levels follow VCC (datasheet).", ["pin 3"]),
        ctl("RESET", "RESET", "Reset (pin 4). A low pulse resets the timer. Tie it to VCC when unused, to avoid false triggering (datasheet).", ["pin 4"]),
        ana("CONTROL", "CONTROL", "Control voltage (pin 5). Sets the threshold and trigger levels; a voltage here changes the pulse width (datasheet).", ["pin 5"]),
        sin("THRES", "THRES", "Threshold input (pin 6). The flip-flop resets when this reaches 2/3 of VCC (datasheet).", ["pin 6"]),
        ana("DISCH", "DISCH", "Discharge (pin 7). Open-collector output that discharges the timing capacitor in phase with the output (datasheet).", ["pin 7"]),
        pw_in("VCC", "VCC", "Supply (pin 8). 4.5 V to 16 V (datasheet recommended operating range).", ["pin 8"], 4.5, 16.0),
    ],
    "LM555", "LM555 timer",
    "Timing die: two comparators at 1/3 and 2/3 of VCC, a set-reset flip-flop, a discharge transistor and an output stage.",
    [["Supply", "4.5 V to 16 V (datasheet)"],
     ["Timing accuracy", "1 % initial accuracy in monostable mode (datasheet)"],
     ["Modes", "astable (free running) and monostable (one shot)"],
     ["Package", "DIP-8 (P)"]],
    ["The TRIG pin must be pulled below 1/3 VCC, and it has to stay low long enough to start the pulse. A floating trigger pin can make the timer restart.",
     "Leave RESET tied to VCC when you do not use it, or the timer can reset at random.",
     "The output and DISCH can sink current, but not both at full power. Use a driver for a relay or a motor."],
    [src("lm555.pdf", "TI LM555 timer datasheet (PDF)",
         "pin table (GND 1, TRIG 2, OUT 3, RESET 4, CONTROL 5, THRES 6, DISCH 7, VCC 8), supply range, trigger and threshold levels")],
    "Count the output pulses", "lm555_freq", TIMER_SKETCH,
    interfaces=("Timing", "Digital"))

dip("tlc551", "TLC551 CMOS timer",
    "A low-power CMOS version of the 555 timer. It runs from 1 V to 15 V and draws much less current, with the same pinout as the NE555.",
    [
        G("GND", "GND", "Ground (pin 1).", ["pin 1"]),
        sin("TRIG", "TRIG", "Trigger input (pin 2). A pulse below one third of the supply starts the output.", ["pin 2"]),
        sout("OUT", "OUT", "Output (pin 3). CMOS output that swings rail to rail (datasheet).", ["pin 3"]),
        ctl("RESET", "RESET", "Reset (pin 4). A low pulse resets the timer. Tie it to VDD when unused (datasheet).", ["pin 4"]),
        ana("CONT", "CONT", "Control voltage (pin 5). Sets the threshold and trigger levels.", ["pin 5"]),
        sin("THRES", "THRES", "Threshold input (pin 6). Compared with two-thirds of the supply.", ["pin 6"]),
        ana("DISCH", "DISCH", "Discharge (pin 7). Discharges the timing capacitor between pulses.", ["pin 7"]),
        pw_in("VDD", "VDD", "Supply (pin 8). 1 V to 15 V (datasheet). Draws about 1 mW at 5 V (datasheet).", ["pin 8"], 1.0, 15.0),
    ],
    "TLC551", "TLC551 CMOS timer",
    "CMOS timing die: low-power comparators, a flip-flop, a discharge switch and a CMOS output stage, with the NE555 pinout.",
    [["Supply", "1 V to 15 V (datasheet)"],
     ["Power", "about 1 mW at 5 V (datasheet)"],
     ["Output", "CMOS, rail to rail; sinks about 100 mA typical"],
     ["Maximum frequency", "about 2 MHz (datasheet)"],
     ["Package", "DIP-8 (P)"]],
    ["The CMOS output is not a 555 output: it swings close to the rails and can sink more than the bipolar 555's output.",
     "Smaller timing capacitors work than with the NE555 because the input impedance is high. A leaky or large capacitor changes the timing.",
     "The pinout matches the NE555. The TLC555 from TI is a different CMOS timer, so check the part number."],
    [src("tlc551.pdf", "TI TLC551 LinCMOS timer datasheet (PDF)",
         "pin table (D, P, PW package drawing: GND 1, TRIG 2, OUT 3, RESET 4, CONT 5, THRES 6, DISCH 7, VDD 8), 1 V to 15 V supply, power and output notes")],
    "Count the output pulses", "tlc551_freq", TIMER_SKETCH,
    interfaces=("Timing", "Digital"))
