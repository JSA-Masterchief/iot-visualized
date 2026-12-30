"""Batch power_3: LM1117-5.0 fixed 5 V regulator, TO-220 (NDE package).

Pins from TI LM1117 datasheet (SNOS412Q, 2023), Table 6-1 "Pin Functions", TO-220 column:
ADJ/GND = 1, VIN = 3, VOUT = 2 and TAB. Figure 6-2 (TO-220 top view) lists the leads as INPUT, OUTPUT, ADJ/GND
from top to bottom; the drawing has no pin numbers and matches the table when read in reverse.
Input window: the LM1117-5.0 "0 <= IOUT <= 800 mA, 6.5 V <= VIN <= 12 V" row of the electrical table (p.5).
"""
from common import S, pin, part, kicad, emit

TI_LM1117 = "https://www.ti.com/lit/ds/symlink/lm1117.pdf"
TO220_FP = "Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod"

SKETCH = """// Measure the 5 V output through a 10k / 10k divider on A0.
// Wiring: input supply (6.5 V to 12 V) -> VIN (pin 3), ADJ/GND (pin 1) -> GND, VOUT (pin 2) -> 10k -> A0, A0 -> 10k -> GND.
// Ratio 10 / (10 + 10) = 0.5, so 5 V gives 2.5 V on A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.5;
  Serial.print("LM1117-5.0 output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
"""

pins = [
    pin("GND", "ADJ/GND", "gnd",
        "Ground pin. On the fixed 5 V version this pin is GND (the ADJ function exists only on the adjustable part).",
        ["pin 1"]),
    pin("VOUT", "VOUT", "power",
        "Regulated 5 V output. The metal tab is connected to it, so insulate the tab from a grounded heatsink.",
        ["pin 2", "tab"], volts=5.0),
    pin("VIN", "VIN", "power",
        "Raw input, 6.5 V to 12 V for full 800 mA regulation (datasheet electrical table). Keep it at least a little above 5 V plus the dropout.",
        ["pin 3"], accepts=[6.5, 12.0]),
]

data = dict(
    name="LM1117-5.0 regulator (800 mA)", category="power",
    summary="A 5 V linear regulator for 800 mA, in a TO-220 package. Pin order differs from the LM7805: ADJ/GND, VOUT, VIN.",
    interfaces=[], camera=[30, 26, 44],
    specs=[["Output", "5.0 V (fixed)"], ["Output current", "800 mA"],
           ["Input", "6.5 V to 12 V for full regulation (datasheet electrical table, 0 to 800 mA row)"],
           ["Package", "TO-220"]],
    pins=pins,
    parts=[part("tab", "Metal tab (VOUT)", "The tab is the output, not ground. Insulate it from a grounded heatsink with a mica or silicone washer."),
           part("die", "Regulator chip", "A bandgap reference, an error amplifier and a pass transistor. It holds the output at 5 V relative to GND.")],
    gotchas=[
        "The pin order is GND/ADJ, VOUT, VIN. An LM7805 wired into the same holes has its input and output swapped, so check the number, not the look of the part.",
        "The tab is VOUT. Bolting it to a grounded heatsink shorts the output to ground: insulate it.",
        "The TI drawing lists the TO-220 leads as INPUT, OUTPUT, ADJ/GND from top to bottom, which reads in reverse of the pin table. The pin table (pin 1 ADJ/GND) is the one modeled.",
        "Heat: (VIN - 5 V) x current. 12 V in at 0.5 A burns (12 - 5) x 0.5 = 3.5 W, so it needs a heatsink.",
    ],
    model_notes=("Lead spacing and body outline follow KiCad's TO-220-3_Vertical footprint (exact for the pads). The pin order "
                 "(ADJ/GND 1, VOUT 2, VIN 3) follows the TI LM1117 pin table; the TO-220 drawing has no numbers. Tab height and hole are approximate."),
    sources=[S("TI LM1117 datasheet (PDF, SNOS412Q)", TI_LM1117,
               "pin table (TO-220: ADJ/GND 1, VIN 3, VOUT 2 + TAB), 5.0 V output, 6.5 V to 12 V input window at 800 mA"),
             kicad(TO220_FP, "lead spacing, body outline")],
    code=dict(title="Check the 5 V rail", fqbn="arduino:avr:uno", libraries=[]),
)

build = '''
"""LM1117-5.0 fixed 5 V regulator, TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical; pin order from TI LM1117 Table 6-1."""
import kit, fam
kit.start()
fam.to220(["GND", "VOUT", "VIN"], "LM1117-5.0")
kit.export()
'''

emit("lm1117-5-0", build, data, "check_lm1117_5v", SKETCH)
