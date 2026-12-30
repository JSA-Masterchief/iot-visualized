"""Batch power_1: fixed TO-220 linear regulators from the onsemi MC7800 and MC7900 datasheets.

78xx (positive): pins 1 Input, 2 Ground (tab), 3 Output. Output voltage is set by the part number.
79xx (negative): pins 1 Ground (tab), 2 Input, 3 Output. The output is NEGATIVE with respect to ground.
Pin order: "Pin 1." lines on page 1 of mc7800-d.pdf and mc7900-d.pdf (onsemi).
Input windows: the "Output Voltage (5.0 mA <= IO <= 1.0 A, PD <= 15 W)" row of the 1.0 A electrical table (its Vin condition).
78xx grade B and grade C rows are both printed; the modeled window is the narrower one. Package: KiCad TO-220-3_Vertical.
"""
from common import S, pin, part, kicad, emit

ON78 = "https://www.onsemi.com/pdf/datasheet/mc7800-d.pdf"
ON79 = "https://www.onsemi.com/pdf/datasheet/mc7900-d.pdf"
CAP = "A 0.1 uF capacitor here improves response to sudden load changes. The datasheet calls it optional; values below 0.1 uF can cause instability."
TO220_FP = "Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod"


def to220_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({pins!r}, {label!r})
    kit.export()
    '''


def make78(volts, vin_lo, vin_hi, summary, gotchas, divider, sketch_name, sketch_text, title, cap_note):
    cid = f"lm78{int(volts):02d}"
    label = f"LM78{int(volts):02d}"
    v = f"{volts:g}"
    pins = [
        pin("IN", "Input", "power",
            f"Unregulated input, {vin_lo:g} V to {vin_hi:g} V (MC7800 datasheet, output voltage row). Add a 0.33 uF "
            "capacitor here if the supply is far away.", ["pin 1"], accepts=[vin_lo, vin_hi]),
        pin("GND", "Ground", "gnd", "Common ground for input and output. The metal tab is connected to it.", ["pin 2", "tab"]),
        pin("OUT", "Output", "power", f"Regulated {v} V output. {cap_note}", ["pin 3"], volts=volts),
    ]
    data = dict(
        name=f"{label} {v} V regulator", category="power", summary=summary, interfaces=[],
        camera=[30, 26, 44],
        specs=[["Output", f"{v} V (fixed)"], ["Output current", "1.0 A (datasheet features; more with a heatsink)"],
               ["Input", f"{vin_lo:g} V to {vin_hi:g} V (MC7800 datasheet, output voltage row)"], ["Dropout", "2.0 V at 1.0 A (datasheet electrical table)"],
               ["Package", "TO-220"]],
        pins=pins,
        parts=[part("tab", "Metal tab", "Connected to GND. It bolts to a heatsink and is at ground potential."),
               part("die", "Regulator chip", "A reference, an error amplifier and a pass transistor that drops the extra voltage as heat.")],
        gotchas=gotchas,
        model_notes=("Lead spacing and body outline follow KiCad's TO-220-3_Vertical footprint. The pinout (Input 1, Ground 2, "
                     "Output 3) follows the onsemi MC7800 datasheet's pin list. Tab height and the hole are approximate."),
        sources=[S("onsemi MC7800 / MC7800A datasheet (PDF)", ON78,
                   f"pin list (1 Input, 2 Ground, 3 Output), {v} V output, input window {vin_lo:g} to {vin_hi:g} V, 2.0 V dropout"),
                 kicad(TO220_FP, "lead spacing, body outline")],
        code=dict(title=title, fqbn="arduino:avr:uno", libraries=[]),
    )
    emit(cid, to220_build(f"{label} {v} V fixed positive regulator, TO-220.", ["IN", "GND", "OUT"], label),
         data, sketch_name, sketch_text)


def make79(volts, vin_hi, vin_lo, summary, gotchas, sketch_name, sketch_text, title):
    """vin_hi is the less negative end (e.g. -7 V), vin_lo the more negative end (e.g. -20 V)."""
    cid = f"lm79{int(abs(volts)):02d}"
    label = f"LM79{int(abs(volts)):02d}"
    v = f"{abs(volts):g}"
    pins = [
        pin("GND", "Ground", "gnd", "Common ground. The metal tab is connected to it. It goes to the board's GND, not to a positive rail.",
            ["pin 1", "tab"]),
        pin("IN", "Input", "power",
            f"Negative input, {vin_hi:g} V to {vin_lo:g} V relative to GND (MC7900 datasheet, output voltage row).",
            ["pin 2"], accepts=[vin_lo, vin_hi]),
        pin("OUT", "Output", "power",
            f"Regulated -{v} V output, measured against GND. An Uno analog pin reads only 0 V to 5 V, so it cannot read this rail directly.",
            ["pin 3"], volts=volts),
    ]
    data = dict(
        name=f"{label} -{v} V regulator", category="power", summary=summary, interfaces=[],
        camera=[30, 26, 44],
        specs=[["Output", f"-{v} V (fixed, negative)"], ["Output current", "1.0 A (datasheet features)"],
               ["Input", f"{vin_hi:g} V to {vin_lo:g} V (negative, relative to GND; MC7900 datasheet, output voltage row)"], ["Package", "TO-220"]],
        pins=pins,
        parts=[part("tab", "Metal tab", "Connected to GND. Bolt it to a heatsink; it is at ground potential."),
               part("die", "Regulator chip", "A reference, an error amplifier and a pass transistor. It regulates the negative output against GND.")],
        gotchas=gotchas,
        model_notes=("Lead spacing and body outline follow KiCad's TO-220-3_Vertical footprint. The pinout (Ground 1, Input 2, "
                     "Output 3) follows the onsemi MC7900 datasheet's pin list, which is the reverse of the 78xx order. "
                     "Tab height and the hole are approximate."),
        sources=[S("onsemi MC7900 datasheet (PDF)", ON79,
                   f"pin list (1 Ground, 2 Input, 3 Output), -{v} V output, input window {vin_hi:g} to {vin_lo:g} V"),
                 kicad(TO220_FP, "lead spacing, body outline")],
        code=dict(title=title, fqbn="arduino:avr:uno", libraries=[]),
    )
    emit(cid, to220_build(f"{label} -{v} V fixed negative regulator, TO-220.", ["GND", "IN", "OUT"], label),
         data, sketch_name, sketch_text)


def divider_sketch(ratio, top, bottom, volts_max, name):
    return f"""// Measure the output through a divider: {top} from OUT to A0, {bottom} from A0 to GND.
// Ratio {bottom} / ({top} + {bottom}) = {ratio:.4f}, so a {volts_max} V output reads about {volts_max * ratio:.1f} V on A0.
// Wiring: input supply -> IN (pin 1), GND (pin 2) -> GND, OUT (pin 3) -> {top} -> A0, A0 -> {bottom} -> GND.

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


SK79 = """// The output of a 79xx is NEGATIVE, so an Uno analog pin cannot read it (analog pins take 0 V to 5 V).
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

# ---------------------------------------------------------------- 78xx
make78(
    8.0, 10.6, 23.0,
    "Turns a 10.6 V to 23 V supply into a steady 8 V, for 8 V parts and small motors.",
    ["The 10.6 V minimum input is the output voltage row of the 1.0 A table (MC7800 datasheet). Below it the output sags under 8 V. Dropout is 2.0 V at 1.0 A (datasheet electrical table).",
     "Heat: (input - 8 V) x current. 12 V in at 0.5 A burns (12 - 8) x 0.5 = 2 W, so it needs a heatsink.",
     "The fixed output is set by the part number: an LM7805 in the same socket gives 5 V, so check the marking before you power the board."],
    None, "check_8v_rail", divider_sketch(4.7 / 14.7, "10 kOhm", "4.7 kOhm", 8.0, "8 V rail"),
    "Check the 8 V rail", "The output is 8.0 V, with a 2.0 V dropout (datasheet electrical table).")

make78(
    9.0, 11.5, 24.0,
    "Turns a 11.5 V to 24 V supply into a steady 9 V.",
    ["The 11.5 V minimum input is the output voltage row of the 1.0 A table (MC7800 datasheet). Keep 2 V above 9 V.",
     "Heat: (input - 9 V) x current. 15 V in at 0.5 A burns (15 - 9) x 0.5 = 3 W, so it needs a heatsink.",
     "The 9 V output is fixed by the part number. It is not adjustable."],
    None, "check_9v_rail", divider_sketch(4.7 / 14.7, "10 kOhm", "4.7 kOhm", 9.0, "9 V rail"),
    "Check the 9 V rail", CAP)

make78(
    15.0, 17.9, 30.0,
    "Turns a 17.9 V to 30 V supply into a steady 15 V.",
    ["The 17.9 V minimum input is the output voltage row of the 1.0 A table (MC7800 datasheet). Below it the 15 V output sags.",
     "Heat: (input - 15 V) x current. 24 V in at 0.5 A burns (24 - 15) x 0.5 = 4.5 W, so it needs a heatsink.",
     "A 9 V or 12 V supply cannot make 15 V: the regulator only steps the voltage down."],
    None, "check_15v_rail", divider_sketch(3.3 / 18.3, "15 kOhm", "3.3 kOhm", 15.0, "15 V rail"),
    "Check the 15 V rail", CAP)

make78(
    18.0, 21.0, 33.0,
    "Turns a 21 V to 33 V supply into a steady 18 V.",
    ["The 21 V minimum input is the output voltage row of the 1.0 A table (MC7800 datasheet). The part only makes 18 V from a supply of at least 21 V.",
     "Heat: (input - 18 V) x current. 28 V in at 0.5 A burns (28 - 18) x 0.5 = 5 W: that needs a large heatsink.",
     "Keep the input below 33 V. The datasheet's input window tops out there."],
    None, "check_18v_rail", divider_sketch(3.3 / 18.3, "15 kOhm", "3.3 kOhm", 18.0, "18 V rail"),
    "Check the 18 V rail", CAP)

make78(
    24.0, 27.3, 38.0,
    "Turns a 27.3 V to 38 V supply into a steady 24 V.",
    ["The 27.3 V minimum input is the output voltage row of the 1.0 A table (MC7800 datasheet). Input above 38 V is out of the datasheet's window.",
     "Heat: (input - 24 V) x current. 30 V in at 0.5 A burns (30 - 24) x 0.5 = 3 W, so it needs a heatsink.",
     "A 12 V or 18 V supply cannot make 24 V: the regulator only steps the voltage down."],
    None, "check_24v_rail", divider_sketch(3.3 / 18.3, "15 kOhm", "3.3 kOhm", 24.0, "24 V rail"),
    "Check the 24 V rail", CAP)

# ---------------------------------------------------------------- 79xx (negative)
make79(
    -5.0, -7.5, -20.0,
    "Makes a steady -5 V from a negative supply. The output is below ground, so it is the mirror image of the 7805.",
    ["Pin order is reversed from the 78xx: pin 1 is GND, pin 2 is IN, pin 3 is OUT. Wiring a 78xx pin list onto a 79xx swaps the input and the output.",
     "The input is negative with respect to GND: from -7.5 V to -20 V (MC7900 datasheet, output voltage row of the 1.0 A table).",
     "Its output cannot be read by an Uno analog pin, which only takes 0 V to 5 V. Use a multimeter."],
    "blink_79xx", SK79, "Negative rail is powered")

make79(
    -12.0, -14.8, -27.0,
    "Makes a steady -12 V from a negative supply, for op-amp and bipolar rails.",
    ["Pin order is reversed from the 78xx: pin 1 is GND, pin 2 is IN, pin 3 is OUT.",
     "The input window is -14.8 V to -27 V (MC7900 datasheet, output voltage row of the 1.0 A table). Below -14.8 V in, the -12 V output sags.",
     "Its output is negative with respect to GND, so an Uno analog pin cannot read it directly."],
    "blink_79xx_12", SK79, "Negative rail is powered")

make79(
    -15.0, -17.9, -30.0,
    "Makes a steady -15 V from a negative supply.",
    ["Pin order is reversed from the 78xx: pin 1 is GND, pin 2 is IN, pin 3 is OUT.",
     "The input window is -17.9 V to -30 V (MC7900 datasheet, output voltage row of the 1.0 A table). Keep 2 V more negative than -15 V.",
     "Its output is negative with respect to GND, so an Uno analog pin cannot read it directly."],
    "blink_79xx_15", SK79, "Negative rail is powered")
