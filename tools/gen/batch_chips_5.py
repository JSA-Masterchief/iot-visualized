"""Batch chips_5 (chips2 round): a split-supply op amp, a single-supply-less op amp, a 3.3 V regulator (TO-220)
and a shunt reference (TO-92). Pin numbers and names come from the TI datasheets' Pin Functions tables (text extracted
from the PDFs). Package geometry: KiCad DIP-8, TO-220-3 and TO-92 footprints."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
TO220 = kicad("Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod", "lead spacing, body outline")
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")


def build_to220(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({pins!r}, {label!r})
    kit.export()
    '''


def build_to92(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92({pins!r}, {label!r})
    kit.export()
    '''


def emit_part(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title,
              sketch_name, sketch, wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def dip(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


def dip8_build(name, pins, label, sub):
    return dip_build(f"{name}, DIP-8.", pins, label, sub)


# ------------------------------------------------------------------ LM833
emit("lm833", dip8_build("LM833 dual audio op-amp", ["OUT1", "IN1M", "IN1P", "VCCM", "IN2P", "IN2M", "OUT2", "VCCP"], "LM833", "TI"),
     dict(name="LM833 dual audio op-amp", category="ic",
          summary="Two low-noise audio op amps in one DIP-8: built for preamps and tone controls, and it needs a split supply.",
          interfaces=["Analog"], camera=[14, 26, 30],
          specs=[["Supply", "+-5 V to +-18 V (split supply; VCC+ 5 to 18 V, VCC- -5 to -18 V)"], ["Amplifiers", "2"], ["Package", "DIP-8"]],
          pins=[dip("OUT1", 1, "sig_out", "OUT1", "Output of amplifier 1.", drives_v="vcc"),
                dip("IN1M", 2, "lead", "IN1-", "Inverting input of amplifier 1."),
                dip("IN1P", 3, "lead", "IN1+", "Non-inverting input of amplifier 1."),
                dip("VCCM", 4, "gnd", "VCC-", "Negative supply, -5 to -18 V. It is not ground: a single 5 V supply cannot power this part."),
                dip("IN2P", 5, "lead", "IN2+", "Non-inverting input of amplifier 2."),
                dip("IN2M", 6, "lead", "IN2-", "Inverting input of amplifier 2."),
                dip("OUT2", 7, "sig_out", "OUT2", "Output of amplifier 2.", drives_v="vcc"),
                dip("VCCP", 8, "power", "VCC+", "Positive supply, 5 to 18 V.", accepts=[5.0, 18.0])],
          parts=dip_parts("Two op-amp cores with a common bias. Each core is a differential input stage feeding an output stage."),
          gotchas=["It needs a split supply: VCC- must be below ground (-5 V or more). A single 5 V supply does not work.",
                   "Inputs must stay within a couple of volts of the rails. Do not feed it the 0 to 5 V logic signal of a microcontroller without a bias network.",
                   "Unused amplifier: tie its inputs to a defined voltage and leave its output open.",
                   "It is for audio. For a single-supply sensor circuit, choose a rail-to-rail or single-supply op amp instead."],
          model_notes=("Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-8_W7.62mm footprint. "
                       "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                       "Pin names and numbers follow the TI datasheet's Pin Functions table."),
          sources=[S("TI LM833 datasheet (PDF)", TI + "lm833.pdf", "pin table, split-supply range (+-5 to +-18 V)"),
                   kicad("Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod", "pin pitch, row spacing, package outline")],
          code=dict(title="Buffer an audio signal", fqbn="arduino:avr:uno", libraries=[])),
     "buffer_lm833", """
// LM833 amplifier 1 as a voltage follower. The Uno cannot power this part (it needs a negative rail):
// power it from a +9 V / -9 V split supply (two 9 V batteries, or a bench supply) with the common point tied to GND.
// Wiring: VCC+ (pin 8) -> +9 V, VCC- (pin 4) -> -9 V, 1IN+ (pin 3) -> the signal (keep it within the rails),
//         1IN- (pin 2) -> 1OUT (pin 1) (feedback), 1OUT (pin 1) -> A0 through 10 kOhm and a divider
//         (the Uno reads 0 to 5 V; the output swings more than that, so scale it down first).
// The sketch reads the scaled output on A0.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("output (scaled) V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
""")


# ------------------------------------------------------------------ LM741
chip_dip8 = dip8_build("LM741 operational amplifier", ["NULL1", "IN_N", "IN_P", "VNEG", "NULL2", "OUT", "VPOS", "NC"], "LM741", "TI")
emit("lm741", chip_dip8, dict(
    name="LM741 op-amp", category="ic",
    summary="The classic single op amp. Slow and noisy by today's standards, but the part most schematics and textbooks use.",
    interfaces=["Analog"], camera=[14, 26, 30],
    specs=[["Supply", "+-10 V to +-22 V (LM741); the C version is +-10 to +-18 V"], ["Amplifiers", "1"], ["Package", "DIP-8"]],
    pins=[dip("NULL1", 1, "lead", "OFFSET NULL", "Offset null: used with a 10 kOhm trim pot to zero the output offset. Leave open if not needed."),
          dip("IN_N", 2, "lead", "IN-", "Inverting input."),
          dip("IN_P", 3, "lead", "IN+", "Non-inverting input."),
          dip("VNEG", 4, "gnd", "V-", "Negative supply, -10 to -22 V. It is not ground: it needs a negative rail."),
          dip("NULL2", 5, "lead", "OFFSET NULL 2", "Second offset null pin. Used with NULL1 for the trim pot."),
          dip("OUT", 6, "sig_out", "OUT", "Amplifier output.", drives_v="vcc"),
          dip("VPOS", 7, "power", "V+", "Positive supply, +10 to +22 V.", accepts=[10.0, 22.0]),
          dip("NC", 8, "nc", "NC", "No connection. Leave floating.")],
    parts=dip_parts("One op-amp core with a differential input and a class-AB output stage."),
    gotchas=["It needs a split supply (about +-15 V is typical). A single 5 V supply cannot run it.",
             "Its slew rate and bandwidth are low: it is fine for DC and slow signals, not for audio or fast pulses.",
             "Input offset means the output sits away from zero with both inputs at 0 V. Use the offset null pins with a 10 kOhm trim pot if needed.",
             "For new projects, a rail-to-rail op amp on a single supply is usually the better choice."],
    model_notes=("Pin pitch (2.54 mm), row spacing (7.62 mm) and pad positions follow KiCad's DIP-8_W7.62mm footprint. "
                 "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                 "Pin names and numbers follow the TI datasheet's Pin Functions table."),
    sources=[S("TI LM741 datasheet (PDF)", TI + "lm741.pdf", "pin table, supply range"),
             kicad("Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod", "pin pitch, row spacing, package outline")],
    code=dict(title="Read a slow amplifier", fqbn="arduino:avr:uno", libraries=[])),
    "read_lm741", """
// LM741 as a non-inverting amplifier with gain 11 (1 + 10k / 1k), read on A0.
// Wiring: V+ (pin 7) -> +15 V, V- (pin 4) -> -15 V (a split supply; the Uno cannot power this part alone),
//         IN+ (pin 3) -> the signal (0 to 0.4 V), IN- (pin 2) -> 1 kOhm to GND and 10 kOhm to OUT (pin 6),
//         OUT (pin 6) -> A0 through a divider so the Uno sees 0 to 5 V.
// The sketch reads the scaled output on A0 and prints it.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("output (scaled) V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(300);
}
""")

# ------------------------------------------------------------------ LM1117-3.3
emit_part("lm1117-3-3", "LM1117-3.3 3.3 V regulator", "power",
    "A 3.3 V regulator in a TO-220 package. It drops about 1.2 V at 800 mA, so the input needs to be at least 4.5 V.",
    build_to220("LM1117 3.3 V fixed linear regulator, TO-220.", ["GND", "VOUT", "VIN"], "LM1117"),
    [pin("GND", "ADJ/GND", "gnd", "Ground. On the fixed 3.3 V version this pin is GND.", ["pin 1"]),
     pin("VOUT", "Output", "power", "Regulated 3.3 V output. The tab is connected to it.", ["pin 2", "tab"], volts=3.3),
     pin("VIN", "Input", "power", "Raw input, 4.5 to 15 V. It must stay at least 1.2 V above the output at full load.", ["pin 3"], accepts=[4.5, 15.0])],
    [part("tab", "Tab (output)", "The tab is connected to the output. Insulate it from a grounded heatsink."),
     part("die", "Die", "Holds the output at 3.3 V relative to GND; a bandgap reference sets the voltage.")],
    [["Output", "3.3 V fixed"], ["Current", "800 mA"], ["Dropout", "1.2 V at 800 mA"], ["Input", "up to 15 V"], ["Package", "TO-220"]],
    ["Its pinout (GND, VOUT, VIN) differs from the 7805 and the LM317. Check the pin order before you wire it.",
     "The dropout is about 1.2 V at full load, so a 5 V input gives a little less than 3.3 V at high current.",
     "A load step needs output capacitance: the datasheet asks for a tantalum or a low-ESR capacitor on the output.",
     "It wastes (Vin - Vout) x current as heat. At 5 V in and 0.5 A out, that is about 0.85 W."],
    [S("TI LM1117 datasheet (PDF)", TI + "lm1117.pdf", "pin table, 3.3 V fixed version, dropout, input range"), TO220],
    "LM1117-3.3 model: TO-220 outline from KiCad. Pin order and the 3.3 V option are from the TI datasheet. Marking text is illustrative.", "Read the 3.3 V rail", "rail_lm1117_3v3", """
// LM1117-3.3: read the 3.3 V output on A0 through a divider (two 10 kOhm resistors), so the Uno sees about 1.65 V.
// Wiring: VIN (pin 3) -> 5V, GND (pin 1) -> GND, VOUT (pin 2) -> 10 kOhm -> A0, and A0 -> 10 kOhm -> GND.
// The sketch doubles the reading to get the rail voltage back.

const int SENSE_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SENSE_PIN);
  float rail = raw * 5.0 / 1023.0 * 2.0;   // divider halves the voltage
  Serial.print("3.3 V rail = ");
  Serial.print(rail, 2);
  Serial.println(" V");
  delay(500);
}
""", wiring=[W("VIN", "5V"), W("GND", "GND_1")], interfaces=("Power",), camera=(30, 26, 44))

# ------------------------------------------------------------------ LM4040
emit_part("lm4040", "LM4040 shunt voltage reference", "power",
    "A three-pin voltage reference in a TO-92 package. It acts like a zener: a resistor sets the current, and it holds a fixed voltage.",
    build_to92("LM4040 precision shunt voltage reference, TO-92.", ["NC", "CATHODE", "ANODE"], "LM4040"),
    [pin("NC", "Pin 1 (not used)", "nc", "TI's pin table names only the cathode (pin 2) and anode (pin 3) for the TO-92 package. Pin 1 is not described, so leave it unconnected.", ["pin 1"]),
     pin("CATHODE", "Cathode", "lead", "The reference voltage appears here, with respect to the anode. Feed it through a series resistor from the supply.", ["pin 2"]),
     pin("ANODE", "Anode", "gnd", "Common pin. Normally connected to ground.", ["pin 3"])],
    [part("die", "Die", "The reference circuit. Each LM4040 is made for one fixed voltage (2.048, 2.5, 3, 4.096, 5, 8.192 or 10 V); the letter grade only sets how accurate it is.")],
    [["Fixed voltages", "2.048, 2.5, 3, 4.096, 5, 8.192, 10 V"], ["Initial accuracy", "0.1 % (A grade) to 1.0 % (D grade)"], ["Cathode current", "up to 15 mA"], ["Package", "TO-92"]],
    ["It is a shunt reference: it needs a series resistor from the supply. Without it the cathode voltage is undefined and the part can be damaged.",
     "The voltage and the grade are separate parts of the part number: the voltage is a number (25 = 2.5 V, 41 = 4.096 V) and the grade letter (A to D) is only the accuracy. Read both before you assume a voltage.",
     "Do not connect the NC pin to a rail: leave it open or connect it to the anode.",
     "It is noisy near switching power supplies. Put a capacitor across the cathode and anode if the reading jitters."],
    [S("TI LM4040 datasheet (PDF)", TI + "lm4040.pdf", "pin table, cathode current limit, 2.5 V A-grade example"), TO92],
    "LM4040 model: TO-92 lead spacing from KiCad. Pin order follows the datasheet TO-92 column. Marking text is illustrative.", "Read a reference", "ref_lm4040", """
// LM4040 (2.5 V grade) as a stable reference: read the cathode voltage on A0.
// Wiring: CATHODE (pin 2) -> A0, ANODE (pin 3) -> GND. Add a 1 kOhm resistor from 5V to the CATHODE (pin 2)
// so the reference has a current to run on. Without that resistor the cathode floats.
// The Uno's reading should be close to 2.5 V (the reference voltage) plus the Uno's own error.

const int REF_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(REF_PIN);
  Serial.print("reference V = ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(500);
}
""", wiring=[W("CATHODE", "A0"), W("ANODE", "GND_1")], interfaces=("Reference",), camera=(16, 22, 34))
