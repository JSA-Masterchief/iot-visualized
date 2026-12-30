"""Batch power_2: 100 mA TO-92 regulators from the onsemi MC78L00A and MC79L00A datasheets.

78L (positive, TO-92 P suffix, drawing on page 1 of mc78l00a-d.pdf): pins 1 Output, 2 Ground, 3 Input.
79L (negative, TO-92 P suffix, drawing on page 1 of mc79l00-d.pdf): pins 1 Ground, 2 Input, 3 Output.
Input windows: the first "Input Regulation" / "Output Voltage" row of each voltage's electrical table
(78L: MC78L09AC/AB p.4, MC78L15AC/AB p.5; 79L: MC79L12AC/AB p.3, MC79L15AC/AB p.3, MC79L18AC p.4, MC79L24AC p.4).
Package outline: KiCad TO-92_Inline (lead spacing).
"""
from common import S, pin, part, kicad, emit

ON78L = "https://www.onsemi.com/pdf/datasheet/mc78l00a-d.pdf"
ON79L = "https://www.onsemi.com/pdf/datasheet/mc79l00-d.pdf"
TO92_FP = "Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod"


def to92_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92({pins!r}, {label!r})
    kit.export()
    '''


def make78l(volts, vin_lo, vin_hi, summary, gotchas, sketch_name, sketch_text, title):
    cid = f"lm78l{int(volts):02d}"
    label = f"LM78L{int(volts):02d}"
    v = f"{volts:g}"
    pins = [
        pin("OUT", "Output", "power", f"Regulated {v} V output, 100 mA maximum. The datasheet asks for an output capacitor of 0.1 uF for stability with the 0.33 uF input capacitor.",
            ["pin 1"], volts=volts),
        pin("GND", "Ground", "gnd", "Common ground for input and output.", ["pin 2"]),
        pin("IN", "Input", "power",
            f"Unregulated input, {vin_lo:g} V to {vin_hi:g} V (datasheet electrical table, output voltage row). Add a 0.33 uF capacitor here if the supply is far away.",
            ["pin 3"], accepts=[vin_lo, vin_hi]),
    ]
    data = dict(
        name=f"{label} {v} V regulator (100 mA)", category="power",
        summary=summary, interfaces=[], camera=[30, 26, 44],
        specs=[["Output", f"{v} V (fixed)"], ["Output current", "100 mA"],
               ["Input", f"{vin_lo:g} V to {vin_hi:g} V"], ["Dropout", "1.7 V (datasheet electrical table, 5 V version)"],
               ["Package", "TO-92"]],
        pins=pins,
        parts=[part("die", "Regulator chip", "A regulator with internal current limiting and thermal shutdown. It needs no external parts for basic use."),
               part("case", "Plastic body", "The flat face of the TO-92 case marks the front; the three leads come out of the bottom.")],
        gotchas=gotchas,
        model_notes=("Lead spacing follows KiCad's TO-92_Inline footprint (exact for the pads). The pin order (Output 1, Ground 2, Input 3) "
                     "follows the drawing on page 1 of the onsemi MC78L00A datasheet. The body outline is approximate."),
        sources=[S("onsemi MC78L00A / NCV78L00A datasheet (PDF)", ON78L,
                   f"TO-92 pin drawing (1 Output, 2 Ground, 3 Input), {v} V output, input window {vin_lo:g} to {vin_hi:g} V"),
                 kicad(TO92_FP, "lead spacing")],
        code=dict(title=title, fqbn="arduino:avr:uno", libraries=[]),
    )
    emit(cid, to92_build(f"{label} {v} V fixed 100 mA regulator, TO-92.", ["OUT", "GND", "IN"], label),
         data, sketch_name, sketch_text)


def make79l(volts, vin_hi, vin_lo, summary, gotchas):
    """vin_hi is the less negative end (e.g. -14.5 V), vin_lo the more negative end (e.g. -27 V)."""
    cid = f"lm79l{int(abs(volts)):02d}"
    label = f"LM79L{int(abs(volts)):02d}"
    v = f"{abs(volts):g}"
    pins = [
        pin("GND", "Ground", "gnd", "Common ground. It goes to the board's GND, not to a positive rail.", ["pin 1"]),
        pin("IN", "Input", "power",
            f"Negative input, {vin_hi:g} V to {vin_lo:g} V relative to GND (datasheet input regulation row).",
            ["pin 2"], accepts=[vin_lo, vin_hi]),
        pin("OUT", "Output", "power",
            f"Regulated -{v} V output, 100 mA maximum, measured against GND. An Uno analog pin reads only 0 V to 5 V, so it cannot read this rail directly.",
            ["pin 3"], volts=volts),
    ]
    data = dict(
        name=f"{label} -{v} V regulator (100 mA)", category="power", summary=summary, interfaces=[], camera=[30, 26, 44],
        specs=[["Output", f"-{v} V (fixed, negative)"], ["Output current", "100 mA"],
               ["Input", f"{vin_hi:g} V to {vin_lo:g} V (negative, relative to GND)"], ["Package", "TO-92"]],
        pins=pins,
        parts=[part("die", "Regulator chip", "A negative regulator with internal current limiting and thermal shutdown."),
               part("case", "Plastic body", "The flat face of the TO-92 case marks the front; the three leads come out of the bottom.")],
        gotchas=gotchas,
        model_notes=("Lead spacing follows KiCad's TO-92_Inline footprint (exact for the pads). The pin order (Ground 1, Input 2, Output 3) "
                     "follows the drawing on page 1 of the onsemi MC79L00A datasheet. The body outline is approximate."),
        sources=[S("onsemi MC79L00A datasheet (PDF)", ON79L,
                   f"TO-92 pin drawing (1 Ground, 2 Input, 3 Output), -{v} V output, input window {vin_hi:g} to {vin_lo:g} V"),
                 kicad(TO92_FP, "lead spacing")],
        code=dict(title="Negative rail is powered", fqbn="arduino:avr:uno", libraries=[]),
    )
    emit(cid, to92_build(f"{label} -{v} V fixed 100 mA negative regulator, TO-92.", ["GND", "IN", "OUT"], label),
         data, "blink_79l", SK79L)


SK79L = """// The output of a 79L is NEGATIVE, so an Uno analog pin cannot read it (analog pins take 0 V to 5 V).
// Use a multimeter on the output. This sketch only blinks the built-in LED to show the board is running.
// Wiring: negative supply -> IN (pin 2), GND (pin 1) -> GND, OUT (pin 3) -> load.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
"""


def divider_sketch(top, bottom, volts_max, name):
    ratio = bottom / (top + bottom)
    tl, bl = f"{top / 1000:g} kOhm", f"{bottom / 1000:g} kOhm"
    return f"""// Measure the output through a divider: {tl} from OUT to A0, {bl} from A0 to GND.
// Ratio {bottom} / ({top} + {bottom}) = {ratio:.4f}, so a {volts_max} V output reads about {volts_max * ratio:.1f} V on A0.
// Wiring: input supply -> IN (pin 3), GND (pin 2) -> GND, OUT (pin 1) -> {tl} -> A0, A0 -> {bl} -> GND.

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / {ratio:.4f};
  Serial.print("{name} output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}}
"""


# ---------------------------------------------------------------- 78L (positive, TO-92)
make78l(
    9.0, 11.5, 24.0,
    "A 100 mA regulator that makes 9 V from 11.5 V to 24 V, for small sensors and relays.",
    ["Pin order on the TO-92 is Output 1, Ground 2, Input 3. It is the reverse of the 79L order: check the flat face and numbers before wiring.",
     "Heat: (input - 9 V) x 0.1 A burns (12 - 9) x 0.1 = 0.3 W at 12 V in. It is fine without a heatsink at 100 mA, but a 24 V input at 100 mA burns 1.5 W.",
     "The input must stay at least 11.5 V (datasheet 9 V row) for the output to stay at 9 V."],
    "check_78l09_rail", divider_sketch(10000, 4700, 9.0, "9 V rail"),
    "Check the 9 V rail")

make78l(
    15.0, 17.5, 30.0,
    "A 100 mA regulator that makes 15 V from 17.5 V to 30 V.",
    ["Pin order on the TO-92 is Output 1, Ground 2, Input 3.",
     "Heat: (input - 15 V) x 0.1 A. A 24 V input at 100 mA burns (24 - 15) x 0.1 = 0.9 W, so keep the input low if the board is enclosed.",
     "The 17.5 V minimum input is the datasheet's 15 V row. A 12 V supply cannot make 15 V."],
    "check_78l15_rail", divider_sketch(15000, 3300, 15.0, "15 V rail"),
    "Check the 15 V rail")

# ---------------------------------------------------------------- 79L (negative, TO-92)
make79l(
    -12.0, -14.5, -27.0,
    "A 100 mA regulator that makes -12 V from a negative supply, for op-amp and bipolar rails.",
    ["Pin order on the TO-92 is Ground 1, Input 2, Output 3. It is the reverse of the 78L order.",
     "The negative input must be between -14.5 V and -27 V (datasheet input regulation row, first grade).",
     "Its output is negative with respect to GND, so an Uno analog pin cannot read it directly."])

make79l(
    -15.0, -17.5, -30.0,
    "A 100 mA regulator that makes -15 V from a negative supply.",
    ["Pin order on the TO-92 is Ground 1, Input 2, Output 3.",
     "The negative input must be between -17.5 V and -30 V (datasheet input regulation row, first grade).",
     "Its output is negative with respect to GND. Measure it with a multimeter."])

make79l(
    -18.0, -20.7, -33.0,
    "A 100 mA regulator that makes -18 V from a negative supply.",
    ["Pin order on the TO-92 is Ground 1, Input 2, Output 3.",
     "The negative input must be between -20.7 V and -33 V (datasheet input regulation row, first grade). A 24 V supply cannot make -18 V.",
     "Its output is negative with respect to GND, so an Uno analog pin cannot read it directly."])

make79l(
    -24.0, -27.0, -38.0,
    "A 100 mA regulator that makes -24 V from a negative supply.",
    ["Pin order on the TO-92 is Ground 1, Input 2, Output 3.",
     "The negative input must be between -27 V and -38 V (datasheet input regulation row, first grade).",
     "The output is negative with respect to GND. Measure it with a multimeter."])
