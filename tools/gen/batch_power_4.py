"""Batch power_4: SOT-223 surface-mount LDO regulators (AMS1117-5.0, LD1117S33).

Pads: KiCad Package_TO_SOT_SMD/SOT-223-3_TabPin2.kicad_mod (pin 1 at (-3.15, -2.3), pin 2 at (-3.15, 0),
pin 3 at (-3.15, 2.3), tab pad 2.0 x 3.8 at (3.15, 0)). KiCad y is down; the model is y up, so y is flipped here.
Pins and input windows: each datasheet's pin drawing and electrical table (see verified.txt for page numbers).
"""
from common import S, pin, part, kicad, emit

SOT223_FP = "Package_TO_SOT_SMD.pretty/SOT-223-3_TabPin2.kicad_mod"
ZL = 0.1  # lead thickness, mm
BODY = (3.5, 6.5, 1.6)  # width (across pins), length, height; nominal SOT-223 body
PADS = [(1, -3.15, 2.3, 2.0, 1.5), (2, -3.15, 0.0, 2.0, 1.5), (3, -3.15, -2.3, 2.0, 1.5)]
TAB = (3.15, 0.0, 2.0, 3.8)  # tab pad: connected to pin 2 (VOUT) on these parts


def sot223_build(doc, label, pin_ids):
    """SOT-223 model: three lead pads, the tab pad, a body box, a pin-1 dot and pin anchors at the pad centres."""
    pads_r = [(n, x, y, sx, sy) for (n, x, y, sx, sy) in PADS]
    w, l, h = BODY
    tx, ty, tsx, tsy = TAB
    return f'''
    """{doc}
    Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
    {SOT223_FP} (exact); the body box is the nominal SOT-223 size (approximate); the marking is illustrative."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PIN_IDS = {pin_ids!r}
    PADS = {pads_r!r}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {ZL}, x, y, 0.0, P["tin"])
    kit.box("tab", {tsx}, {tsy}, {ZL}, {tx}, {ty}, 0.0, P["tin"])
    kit.box("body", {w}, {l}, {h}, 0, 0, {ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
    kit.cyl("pin1_dot", 0.2, 0.03, -{w}/2 + 0.2, {l}/2 - 0.3, {ZL} + {h}, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, 0.9, 0, 0, {ZL} + {h} + 0.01)
    for n, x, y, sx, sy in PADS:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    kit.part_anchor("die", 0, 0, {ZL} + {h} + 1.0)
    kit.part_anchor("notch", -{w}/2 + 0.2, {l}/2 - 0.3, {ZL} + {h} + 0.2)
    kit.part_anchor("tab", {tx}, {ty}, {ZL} + 0.3)
    kit.export()
    '''


def pins3(names_kinds):
    return [pin(pid, nm, kind, text, tags, **kw) for (pid, nm, kind, text, tags, kw) in names_kinds]


GENERIC_TAB = ("Tab (metal, wide pad)", "Connected to the VOUT pin, not to GND. On a grounded heatsink it would short the output: insulate it.")


def make_sot223_ldo(cid, title, label, volts, vin_lo, vin_hi, vin_src, summary, specs_extra, gotchas,
                    sources, datasheet_note, sketch_name, sketch_text, pin_block, model_note):
    pin_ids = ["GND", "VOUT", "VIN"]
    data = dict(
        name=title, category="power", summary=summary, interfaces=[], camera=[30, 26, 44],
        specs=[["Output", f"{volts} V (fixed)"], ["Input", vin_src],
               ["Package", "SOT-223"]] + specs_extra,
        pins=pin_block,
        parts=[part("tab", GENERIC_TAB[0], GENERIC_TAB[1]),
               part("die", "Regulator chip", "A bandgap reference, an error amplifier and a pass transistor. It holds VOUT at the fixed voltage relative to GND."),
               part("notch", "Pin 1 mark", "The bevel or dot on the body marks pin 1; count the other pins from it.")],
        gotchas=gotchas,
        model_notes=model_note,
        sources=sources + [kicad(SOT223_FP, "pad centres and sizes")],
        code=dict(title=title.split(" (")[0] if False else label + " check", fqbn="arduino:avr:uno", libraries=[]),
    )
    emit(cid, sot223_build(f"{label} {volts} V fixed LDO, SOT-223 (SMD).", label, pin_ids),
         data, sketch_name, sketch_text)


DIVIDER = """// Measure the output with a 10k / 10k divider from VOUT to A0 and from A0 to GND.
// Ratio 10 / (10 + 10) = 0.5, so the {v} V output reads {half} V on A0.
// Wiring: input supply -> VIN (pin 3), ADJ/GND (pin 1) -> GND, VOUT (pin 2) -> 10k -> A0, A0 -> 10k -> GND.

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.5;
  Serial.print("{name} output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}}
"""


# ------------------------------------------------------------------ AMS1117-5.0 (SOT-223)
AMS_SRC = [   # Advanced Monolithic Systems' own datasheet (the first run used a Slkor clone sheet; replaced)
    S("AMS1117 datasheet (Advanced Monolithic Systems)", "http://www.advanced-monolithic.com/pdf/ds1117.pdf",
      "pin connections (SOT-223: 1 GND/ADJ, 2 VOUT, 3 VIN), absolute maximum input 15 V, dropout 1.3 V max at 0.8 A (1.1 V typ), line regulation condition 1.5 V <= VIN - VOUT <= 12 V, 1 A output"),
]

make_sot223_ldo(
    "ams1117-5-0", "AMS1117-5.0 5 V regulator (SOT-223)", "AMS1117-5.0", 5.0, 6.5, 15.0,
    "6.5 V to 15 V (AMS1117 datasheet: specified for VIN - VOUT of 1.5 V to 12 V; 15 V absolute maximum)",
    "A 5 V, 1 A low-dropout regulator in SOT-223, for a 5 V rail from a 6.5 V to 15 V supply. Pin order is ADJ/GND, VOUT, VIN.",
    [["Output current", "1.0 A (datasheet features)"], ["Dropout", "1.3 V max, 1.1 V typ at 0.8 A (electrical table)"], ["Line regulation", "0.2 % max for 1.5 V <= VIN - VOUT <= 12 V (electrical table)"]],
    ["Give it at least 6.5 V in: the datasheet specifies regulation from 1.5 V above the output, and the dropout is up to 1.3 V at 0.8 A. Feeding 5 V from a USB port gives about 3.9 V out, not 5 V.",
     "The input maximum is 15 V (datasheet absolute maximum). Heat is (VIN - 5 V) x current: 12 V in at 0.5 A burns 3.5 W, which needs a copper pad or heatsink.",
     "The pin order is ADJ/GND, VOUT, VIN. It is the reverse of the 78xx TO-220 order: check pin 3 is VIN before you solder."],
    AMS_SRC, "", "check_ams5v", DIVIDER.replace("{v}", "5.0").replace("{half}", "2.5").replace("{name}", "AMS1117-5.0"),
    [pin("GND", "ADJ/GND", "gnd", "Ground on the fixed 5 V part (the ADJ function exists only on the adjustable version).", ["pin 1"]),
     pin("VOUT", "VOUT", "power", "Regulated 5.0 V output. The tab is connected to it: insulate the tab from a grounded heatsink.", ["pin 2", "tab"], volts=5.0),
     pin("VIN", "VIN", "power", "Raw input, 6.5 V to 15 V. Add a 10 uF tantalum or ceramic capacitor at the input if the supply is long.", ["pin 3"], accepts=[6.5, 15.0])],
    "The pad centres and sizes come from the KiCad SOT-223 footprint; the tab pad is on pin 2 (VOUT). The body size is nominal.",
)

# ------------------------------------------------------------------ LD1117S33 (SOT-223, ST)
LD_SRC = [
    S("ST LD1117 datasheet (PDF, DocID2572 Rev 38)", "https://st.com/resource/en/datasheet/ld1117.pdf",
      "pin connections fig. 2 p.6 (ADJ/GND 1, VOUT 2, VIN 3; TAB connected to VOUT); 3.3 V electrical table p.13: input 6.5 V to 15 V; dropout typ 1 V (p.1)"),
]

make_sot223_ldo(
    "ld1117s33", "LD1117S33 3.3 V regulator (SOT-223, ST)", "LD1117S33", 3.3, 6.5, 15.0,
    "6.5 V to 15 V (ST LD1117 datasheet, 3.3 V section: 0 to 800 mA, Vin 6.5 V to 15 V)",
    "A 3.3 V, 800 mA low-dropout regulator in SOT-223 from STMicroelectronics. Pin order is ADJ/GND, VOUT, VIN, the same as AMS1117.",
    [["Output current", "800 mA (datasheet, 0 to 800 mA row)"], ["Dropout", "1.0 V typ (datasheet p.1)"]],
    ["Input is 6.5 V to 15 V for the 3.3 V version (datasheet p.13). Below 6.5 V the output drops out.",
     "The datasheet puts the tab on VOUT (note under fig. 2). Bolting the tab to a grounded heatsink shorts VOUT to ground.",
     "LD1117 is a family: the S33 suffix is the 3.3 V SOT-223 version. The 1.2 V, 1.8 V and ADJ variants share the drawing but not the output voltage."],
    LD_SRC, "", "check_ld1117_3v3", DIVIDER.replace("{v}", "3.3").replace("{half}", "1.65").replace("{name}", "LD1117S33"),
    [pin("GND", "ADJ/GND", "gnd", "Ground pin on the fixed version (ADJ on the adjustable part).", ["pin 1"]),
     pin("VOUT", "VOUT", "power", "Regulated 3.3 V output. The tab is connected to it.", ["pin 2", "tab"], volts=3.3),
     pin("VIN", "VIN", "power", "Raw input, 6.5 V to 15 V for the 3.3 V version (datasheet p.13).", ["pin 3"], accepts=[6.5, 15.0])],
    "The pad centres and sizes come from the KiCad SOT-223 footprint; the tab pad is on pin 2 (VOUT). The body size is nominal.",
)
