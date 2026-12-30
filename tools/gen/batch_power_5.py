"""Batch power_5: SOT-23-3 LDO regulators (MCP1700 1.8/2.5/5.0 V; the 3.3 V part exists as mcp1700 in TO-92).

Pads: KiCad Package_TO_SOT_SMD/SOT-23-3.kicad_mod: pin 1 at (-1.1375, -0.95), pin 2 at (-1.1375, 0.95),
pin 3 at (1.1375, 0). Model y is up, so y is flipped here. Pin order is the MCP1700 SOT-23 drawing (p.1 of DS20001826C):
1 GND, 2 VOUT, 3 VIN. (The SOT-89 and TO-92 orders are different; see the datasheet package figure.)
"""
from common import S, pin, part, kicad, emit

FP = "Package_TO_SOT_SMD.pretty/SOT-23-3.kicad_mod"
ZL = 0.1
BODY = (1.6, 2.9, 1.1)  # width, length, height: nominal SOT-23
PADS = [(1, -1.1375, 0.95, 1.325, 0.6), (2, -1.1375, -0.95, 1.325, 0.6), (3, 1.1375, 0.0, 1.325, 0.6)]
PIN_IDS = ["GND", "VOUT", "VIN"]
MC_SRC = S("Microchip MCP1700 datasheet (DS20001826C, Farnell copy)", "https://www.farnell.com/datasheets/1784514.pdf",
           "package figure p.1 (SOT-23: GND 1, VOUT 2, VIN 3); input 2.3 V to 6.0 V (p.1 features); 250 mA, 1.6 uA quiescent (p.1)")


def sot23_3_build(doc, label):
    w, l, h = BODY
    pads_r = [(n, x, y, sx, sy) for (n, x, y, sx, sy) in PADS]
    return f'''
    """{doc}
    Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
    {FP} (exact); the body box is the nominal SOT-23 size (approximate); the marking is illustrative."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PIN_IDS = {PIN_IDS!r}
    PADS = {pads_r!r}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {ZL}, x, y, 0.0, P["tin"])
    kit.box("body", {w}, {l}, {h}, 0, 0, {ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
    kit.cyl("pin1_dot", 0.15, 0.03, -{w}/2 + 0.2, {l}/2 - 0.2, {ZL} + {h}, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, 0.35, 0, 0, {ZL} + {h} + 0.01)
    for n, x, y, sx, sy in PADS:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    kit.part_anchor("die", 0, 0, {ZL} + {h} + 1.0)
    kit.part_anchor("notch", -{w}/2 + 0.2, {l}/2 - 0.2, {ZL} + {h} + 0.2)
    kit.export()
    '''


PIN_TAB = [
    pin("GND", "GND", "gnd", "Regulator ground. Tie it to the negative side of the input and the load.", ["pin 1"]),
    pin("VOUT", "VOUT", "power", "Regulated output. Use a 1.0 uF ceramic capacitor here: the datasheet says 1.0 uF is what the LDO is stable with.", ["pin 2"]),
    pin("VIN", "VIN", "power", "Unregulated input, 2.3 V to 6.0 V (datasheet p.1). Add a 1.0 uF capacitor here if the supply is far away.", ["pin 3"], accepts=[2.3, 6.0]),
]


def make_mcp1700(volts, cid_suffix):
    v = f"{volts:.1f}"
    cid = f"mcp1700-{cid_suffix}"
    label = f"MCP1700-{v}"
    pins = [dict(p) for p in PIN_TAB]
    pins[1] = dict(pins[1], volts=volts)
    data = dict(
        name=f"MCP1700 {v} V LDO (SOT-23)", category="power",
        summary=f"A {v} V, 250 mA low-quiescent LDO in SOT-23. Pin order: GND 1, VOUT 2, VIN 3, which is not the same as its SOT-89 order.",
        interfaces=[], camera=[30, 26, 44],
        specs=[["Output", f"{v} V (fixed)"], ["Output current", "250 mA (datasheet p.1, for VOUT >= 2.5 V)"],
               ["Input", "2.3 V to 6.0 V (datasheet p.1)"], ["Quiescent current", "1.6 uA typ (datasheet p.1)"],
               ["Dropout", "178 mV typ at 250 mA, VOUT = 2.8 V (datasheet p.1)"], ["Package", "SOT-23"]],
        pins=pins,
        parts=[part("die", "Regulator chip", "A reference, an error amplifier and a pass transistor with very low quiescent current (1.6 uA typ)."),
               part("notch", "Pin 1 mark", "The bevel or dot on the body marks pin 1; count the other pins from it.")],
        gotchas=[
            "SOT-23 pin order is GND, VOUT, VIN (pins 1, 2, 3). The SOT-89 is GND, VIN, VOUT and the TO-92 is GND, VIN, VOUT: swapping input and output is an easy mistake.",
            "Stable with 1.0 uF ceramic on VOUT (datasheet p.1). The input needs bypassing too if the supply is long.",
            "Input must be 2.3 V or more: the part drops out below that. Maximum input is 6.0 V.",
        ],
        model_notes=("Pads are from the KiCad SOT-23-3 footprint (exact). The body is the nominal SOT-23 size (approximate). "
                     "The pin order follows the MCP1700 package figure (SOT-23: 1 GND, 2 VOUT, 3 VIN)."),
        sources=[MC_SRC, kicad(FP, "pad centres and sizes")],
        code=dict(title=f"Check the {v} V rail", fqbn="arduino:avr:uno", libraries=[]),
    )
    sketch = f"""// Measure the {v} V output through a 10k / 10k divider on A0.
// Wiring: input 2.3 V to 6.0 V -> VIN (pin 3), GND (pin 1) -> GND, VOUT (pin 2) -> 10k -> A0, A0 -> 10k -> GND.
// Ratio 0.5, so {v} V reads {volts/2:.2f} V on A0.

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.5;
  Serial.print("MCP1700 {v} V output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}}
"""
    emit(cid, sot23_3_build(f"MCP1700 {v} V LDO, SOT-23-3 (SMD). Units: mm.", label), data, f"check_mcp1700_{cid_suffix}", sketch)


for volts, suf in [(1.8, "1802"), (2.5, "2502"), (5.0, "5002")]:
    make_mcp1700(volts, suf)
