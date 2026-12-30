"""Batch power_6: SMD/TH LDO regulators (AMS1117-3.3, AP2112K-3.3, XC6206P332, AP2210K-3.3, HT7333, HT7350,
TLV1117-33, LP2985-33, TPS73633, MCP1702-3302). Also holds helpers imported by batch_power_7..: run only as a script.

Pin numbers: each datasheet's pin table / package drawing (see sources and scratchpad verified.txt). Input windows:
recommended operating conditions or the row the output voltage is guaranteed over (named in each pin text).
Pad centres and sizes: KiCad footprints (read through batch_analog_5.smd_pads); bodies are nominal.
"""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_analog_5 as A
from batch_analog_5 import P, ic, S, W
from common import pin

A.SMDFP.update({
    "SOT-23-3": ("Package_TO_SOT_SMD.pretty/SOT-23-3", (1.6, 2.9, 1.1)),
    "SOT-89-3": ("Package_TO_SOT_SMD.pretty/SOT-89-3", (4.5, 2.5, 1.5)),
    "SOT-223": ("Package_TO_SOT_SMD.pretty/SOT-223-3_TabPin2", (3.5, 6.5, 1.6)),
    "TO-263-5": ("Package_TO_SOT_SMD.pretty/TO-263-5_TabPin3", (10.0, 9.8, 4.4)),
    "SOT-563": ("Package_TO_SOT_SMD.pretty/SOT-563", (1.2, 1.6, 0.55)),
    "SOIC-8-EP": ("Package_SO.pretty/SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.81mm", (3.9, 4.9, 1.6)),
    "SOP-8-EP": ("Package_SO.pretty/SOP-8-1EP_4.57x4.57mm_P1.27mm_EP4.57x4.45mm", (3.9, 4.9, 1.6)),
})
_orig_build = A._smd_build
# packages with a tab pad: key -> body centre x offset (the tab pad is the duplicate-named pad in the KiCad file)
TABBED = {"SOT-223": 0.0, "TO-263-5": 0.5}
_PADRE = re.compile(r'\(pad "(\w*)" smd (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: [-\d.]+)?\)\s*\(size ([\d.]+) ([\d.]+)\)')


def _build(name, pkg, ids, label):
    if pkg not in TABBED:
        return _orig_build(name, pkg, ids, label)
    txt = (A.KMOD / (A.SMDFP[pkg][0].split("/")[-1] + ".kicad_mod")).read_text(encoding="utf-8")
    leads, tabs = {}, []
    for m in _PADRE.finditer(txt):
        if not m.group(1):
            continue
        rec = (m.group(1), round(float(m.group(3)), 4), round(-float(m.group(4)), 4), float(m.group(5)), float(m.group(6)))
        if m.group(1) in leads:
            tabs.append(rec[1:])
        else:
            leads[m.group(1)] = rec
    plist = [(int(k), *v[1:]) for k, v in sorted(leads.items(), key=lambda kv: int(kv[0]))]
    nlead = len([1 for k in leads])
    w, l, h = A.SMDFP[pkg][1]
    cx = TABBED[pkg]
    return f'''
    """{name}. Units: mm, Z up. Lead pad centres and sizes and the tab pad are from KiCad {A.SMDFP[pkg][0]} (exact);
    the body box is nominal (approximate); the marking is illustrative."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PIN_IDS = {ids!r}
    PADS = {plist!r}
    TABS = {tabs!r}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {A.ZL}, x, y, 0.0, P["tin"])
    for x, y, sx, sy in TABS:
        kit.box("tab", sx, sy, {A.ZL}, x, y, 0.0, P["tin"])
    kit.box("body", {w}, {l}, {h}, {cx}, 0, {A.ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
    kit.cyl("pin1_dot", 0.3, 0.03, {cx} - {w}/2 + 0.5, {l}/2 - 0.6, {A.ZL} + {h}, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, {min(w, 8) * 0.13:.2f}, {cx}, 0, {A.ZL} + {h} + 0.01)
    for n, x, y, sx, sy in PADS:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    if len(PIN_IDS) > {nlead}:
        kit.pin_anchor(PIN_IDS[{nlead}], TABS[0][0], TABS[0][1], 0.3)
    kit.part_anchor("die", {cx}, 0, {A.ZL} + {h} + 1.0)
    kit.part_anchor("notch", {cx} - {w}/2 + 0.5, {l}/2 - 0.6, {A.ZL} + {h} + 0.2)
    kit.export()
    '''


A._smd_build = _build

TI = "https://www.ti.com/lit/ds/symlink/"


def meas(label, v, note=""):
    """Library-free sketch: read the regulator output through a 10k/10k divider on A0."""
    return f"""// Measure the {v} V output of the {label} through a 10k / 10k divider on A0.
// Wiring: supply -> IN, GND -> GND, OUT -> 10k -> A0, A0 -> 10k -> GND.{note}
// Ratio 0.5, so {v} V on OUT reads {v / 2:.2f} V on A0.

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float adc = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("{label} output: ");
  Serial.print(adc / 0.5, 2);
  Serial.println(" V");
  delay(500);
}}
"""


def ldo(cid, name, pkg, pins, label, vendor, summary, specs, gotchas, sources, sk, sketch, inside, note="", pkg_label=None):
    ic(cid, name, pkg, pins, label, vendor, summary, specs, gotchas, sources, "Check the output rail", sk, sketch,
       inside, interfaces=(), category="power", note=note, pkg_label=pkg_label)


GND_T = "Ground. Tie it to the negative side of the input, the output capacitor and the load."


def main():
    # ------------------------------------------------------------ AMS1117-3.3
    ldo("ams1117-3-3", "AMS1117-3.3 3.3 V LDO (SOT-223)", "SOT-223",
        [P(1, "GND", "GND/ADJ", "gnd", "Ground on the fixed 3.3 V part (the pin is ADJ only on the adjustable AMS1117).", ["pin 1"]),
         P(2, "OUT", "VOUT", "power", "Regulated 3.3 V output. The metal tab is this same net. The datasheet asks for a 22 uF solid tantalum capacitor here for stability.", ["pin 2", "tab"], volts=3.3),
         P(3, "IN", "VIN", "power", "Input. The AMS1117-3.3 output row is specified at VIN = 4.8 V (= 3.3 V + 1.5 V) and line regulation for 1.5 V <= VIN - VOUT <= 12 V; the datasheet absolute maximum for VIN is 15 V, so the usable window is 4.8 V to 15 V.", ["pin 3"], accepts=[4.8, 15.0])],
        "AMS1117-3.3", "Advanced Monolithic Systems",
        "A 3.3 V, 1 A low-dropout regulator in SOT-223 from the original maker (Advanced Monolithic Systems). Pins: GND/ADJ, VOUT, VIN.",
        [["Output", "3.3 V fixed (datasheet: 3.251 V to 3.349 V at 25 C, VIN = 4.8 V)"], ["Output current", "1 A (datasheet features)"],
         ["Input", "4.8 V (output row VIN) to 15 V (absolute maximum), datasheet p.2"], ["Dropout", "1.3 V max, 1.1 V typ at 0.8 A (electrical table)"],
         ["Minimum load", "10 mA guaranteed to regulate (electrical table note 5)"]],
        ["Feeding it 5 V gives well under 3.3 V at higher load: the dropout is up to 1.3 V at 0.8 A, so 5 V in works but 4 V in does not.",
         "The pin order is GND/ADJ, VOUT, VIN: not the 78xx order. The tab is VOUT, so a grounded heatsink shorts the output.",
         "Needs an output capacitor for stability (datasheet: 22 uF solid tantalum). Tiny ceramics alone can oscillate on some boards.",
         "It wastes (VIN - 3.3 V) x current as heat: 12 V in at 0.5 A is 4.35 W, far beyond what a SOT-223 can shed."],
        [S("AMS1117 datasheet (Advanced Monolithic Systems)", "http://www.advanced-monolithic.com/pdf/ds1117.pdf",
           "pin connections p.1 (3 pin: 1 Ground/Adjust, 2 VOUT, 3 VIN; SOT-223 top view), AMS1117-3.3 output row at VIN 4.8 V, dropout 1.3 V max, minimum load 10 mA, 22 uF tantalum, absolute maximum input 15 V p.2")],
        "check_ams1117_33", meas("AMS1117-3.3", 3.3),
        "Bandgap reference, error amplifier and a pass transistor that holds VOUT at 3.3 V.",
        note="The tab pad is modeled from the KiCad footprint.")

    # ------------------------------------------------------------ AP2112K-3.3
    ldo("ap2112k-3-3", "AP2112K-3.3 3.3 V LDO (SOT-23-5)", "SOT-23-5",
        [P(1, "IN", "VIN", "power", "Input. Recommended operating supply 2.5 V to 6.0 V (datasheet Recommended Operating Conditions). For a 3.3 V output keep VIN at 3.6 V or more (dropout 250 mV typ at 600 mA).", ["pin 1"], accepts=[2.5, 6.0]),
         P(2, "GND", "GND", "gnd", GND_T, ["pin 2"]),
         P(3, "EN", "EN", "sig_in", "Enable: high (1.5 V or more, up to 6.0 V) turns the output on, low (0.4 V or less) turns it off. There is a 3 MOhm pull-down inside, so a floating EN means off.", ["pin 3"]),
         P(4, "NC", "NC", "nc", "No connection (SOT25 pin table).", ["pin 4"]),
         P(5, "OUT", "VOUT", "power", "Regulated 3.3 V output, 600 mA minimum. Use 1.0 uF ceramic or larger. When disabled the output is pulled to ground through about 60 ohm.", ["pin 5"], volts=3.3)],
        "AP2112K-3.3", "Diodes Inc.",
        "A 600 mA, 3.3 V CMOS LDO with an enable pin in SOT-23-5, the regulator on many ESP8266/ESP32 boards.",
        [["Output", "3.3 V, +/-1.5% (datasheet AP2112-3.3 table)"], ["Output current", "600 mA min (datasheet features)"],
         ["Input", "2.5 V to 6.0 V (Recommended Operating Conditions)"], ["Dropout", "250 mV typ, 400 mV max at 600 mA (3.3 V table)"],
         ["Quiescent current", "55 uA typ (datasheet features)"], ["Enable", "VIH 1.5 V min, VIL 0.4 V max (3.3 V table)"]],
        ["Pin 3 is EN, not NC: the SOT25 order is VIN, GND, EN, NC, VOUT. The SOT-89-5 and SO-8 versions number the pins differently.",
         "EN has an internal pull-down (3 MOhm), so leave it floating and the output stays off. Tie EN to VIN to run always.",
         "VIN cannot exceed 6.0 V (recommended operating range): this is not a 9 V or 12 V regulator.",
         "Output current limit foldbacks to 50 mA on a short, so a load with big inrush can start badly."],
        [S("Diodes Inc. AP2112 datasheet DS39724 (PDF)", "https://www.diodes.com/assets/Datasheets/AP2112.pdf",
           "pin assignments and pin descriptions (SOT25: 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT), recommended operating conditions VIN 2.5 V to 6.0 V, AP2112-3.3 electrical table")],
        "check_ap2112k_33", meas("AP2112K-3.3", 3.3, "\n// Tie EN (pin 3) to IN."),
        "Reference, error amplifier, pass transistor and an enable switch with output discharge.")

    # ------------------------------------------------------------ XC6206P332
    ldo("xc6206p332", "XC6206P332 3.3 V LDO (SOT-23)", "SOT-23-3",
        [P(1, "GND", "VSS", "gnd", GND_T, ["pin 1"]),
         P(2, "OUT", "VOUT", "power", "Regulated 3.3 V output (2% accuracy: 3.234 V to 3.366 V). A ceramic capacitor works.", ["pin 2"], volts=3.3),
         P(3, "IN", "VIN", "power", "Input. Line regulation is specified for VOUT(T) + 1.0 V <= VIN <= 6.0 V, so 4.3 V to 6.0 V; the maximum operating voltage is 6.0 V.", ["pin 3"], accepts=[4.3, 6.0])],
        "XC6206P332", "Torex",
        "The common 3.3 V, 200 mA micro-power LDO (marking 662K) in SOT-23. Pin order is VSS, VOUT, VIN.",
        [["Output", "3.3 V, 3.234 V to 3.366 V (E-1 table, 2% grade)"], ["Maximum output current", "200 mA min (E-2 table)"],
         ["Input", "4.3 V to 6.0 V (line regulation row; 6.0 V maximum operating voltage)"], ["Dropout", "250 mV typ, 680 mV max at 100 mA (E-5)"],
         ["Supply current", "1.0 uA typ (electrical table)"]],
        ["The SOT-23 order is VSS, VOUT, VIN. The SOT-89 order is VSS, VIN, VOUT: the same chip, a different drawing.",
         "Input maximum is 6.0 V (it is a 6 V part): 9 V from a battery will destroy it.",
         "200 mA is the minimum guaranteed; the short-circuit current is only about 100 mA, so it cannot start a motor.",
         "A 3.3 V 'XC6206' from other makers is not always the same pin order; this model follows Torex's datasheet."],
        [S("Torex XC6206 datasheet ETR0305_004b (copy hosted by Seeed)", "https://files.seeedstudio.com/wiki/Grove-Infrared_Temperature_Sensor_Array-AMG8833/res/XC6206.pdf",
           "pin assignment table p.2 (SOT-23: 1 VSS, 2 VOUT, 3 VIN), electrical characteristics p.4 and E-1..E-6 table p.5 (3.3 V row), maximum operating voltage 6.0 V")],
        "check_xc6206p332", meas("XC6206P332", 3.3), "Reference, error amplifier, driver transistor and a current limiter.")

    # ------------------------------------------------------------ AP2210K-3.3
    ldo("ap2210k-3-3", "AP2210K-3.3 low-noise 3.3 V LDO (SOT-23-5)", "SOT-23-5",
        [P(1, "IN", "VIN", "power", "Input, 2.5 V to 13.2 V (datasheet Recommended Operating Conditions).", ["pin 1"], accepts=[2.5, 13.2]),
         P(2, "GND", "GND", "gnd", GND_T, ["pin 2"]),
         P(3, "EN", "EN", "sig_in", "Enable, CMOS or TTL compatible: high (2.0 V or more, to 13.2 V) enables, low (0.4 V or less) shuts down. Tie to VIN if unused.", ["pin 3"]),
         P(4, "BYP", "BYP/ADJ", "analog", "Bypass capacitor for low noise (100 pF to GND in the datasheet noise test). On the fixed 3.3 V part it is the bypass pin, not an adjust pin.", ["pin 4"]),
         P(5, "OUT", "VOUT", "power", "Regulated 3.3 V output. The datasheet circuit uses 2.2 uF.", ["pin 5"], volts=3.3)],
        "AP2210K-3.3", "Diodes Inc.",
        "A 300 mA ultra-low-dropout RF LDO in SOT-23-5 with an enable pin and a noise bypass pin.",
        [["Output", "3.3 V, +/-1% (datasheet 3.3 V table)"], ["Output current", "300 mA (datasheet features)"],
         ["Input", "2.5 V to 13.2 V (Recommended Operating Conditions)"], ["Dropout", "250 mV at 300 mA (datasheet description)"],
         ["Standby current", "1 uA max (datasheet description)"]],
        ["Pin 4 is BYP, not NC: leave it open or add a 100 pF capacitor to ground for lower noise. SOT-23-3 (AP2210N) has no EN or BYP.",
         "The input goes up to 13.2 V, but a 3.3 V output at 300 mA from 12 V burns 2.6 W: far too hot for a SOT-23.",
         "EN must be driven or tied to VIN: do not leave it floating.",
         "Needs about 2.2 uF on the output (typical circuit)."],
        [S("Diodes Inc. AP2210 datasheet DS37517 (PDF)", "https://www.diodes.com/assets/Datasheets/AP2210.pdf",
           "pin descriptions (SOT23-5: 1 VIN, 2 GND, 3 EN, 4 BYP/ADJ, 5 VOUT), recommended operating conditions 2.5 V to 13.2 V, AP2210-3.3 table, ordering AP2210K-3.3")],
        "check_ap2210k_33", meas("AP2210K-3.3", 3.3, "\n// Tie EN (pin 3) to IN."), "Reference, error amplifier and pass transistor with a low-noise bypass node.")

    # ------------------------------------------------------------ HT7333 / HT7350
    for cid, volts, vlo, vtxt, extra in [("ht7333", 3.3, 4.3, "4.3 V <= VIN <= 12 V", "HT7333 3.3 V output type, 3.201 V to 3.399 V"),
                                         ("ht7350", 5.0, 6.0, "6.0 V <= VIN <= 12.0 V", "HT7350 5.0 V output type, 4.850 V to 5.150 V")]:
        lab = cid.upper()
        ldo(cid, f"{lab} {volts} V low-power LDO (SOT-89)", "SOT-89-3",
            [P(1, "GND", "GND", "gnd", GND_T, ["pin 1"]),
             P(2, "IN", "VIN", "power", f"Input. The {lab} line regulation row is {vtxt}; the datasheet maximum is 12 V.", ["pin 2"], accepts=[vlo, 12.0]),
             P(3, "OUT", "VOUT", "power", f"Regulated {volts} V output, 250 mA max ({extra}).", ["pin 3"], volts=volts)],
            lab, "Holtek",
            f"A {volts} V, 250 mA ultra-low-quiescent (3.5 uA) CMOS LDO from Holtek in SOT-89. Pins: GND, VIN, VOUT.",
            [["Output", f"{volts} V, 3% tolerance ({extra}, datasheet electrical table)"], ["Output current", "250 mA max (datasheet features)"],
             ["Input", f"{vlo:g} V to 12 V ({vtxt}; 12 V input maximum)"], ["Quiescent current", "3.5 uA typ (datasheet features)"],
             ["Dropout", "90 mV typ at 40 mA" if volts == 3.3 else "60 mV typ at 40 mA"]],
            ["The SOT-89 order is GND, VIN, VOUT: the output is on the last pin and the middle pin (with the tab) is the input. Do not read it like a 78xx.",
             "The datasheet does not say what the SOT-89 tab is connected to; treat the tab as VIN and do not ground it.",
             f"Output is only guaranteed once VIN reaches {vlo:g} V (the electrical-table test condition).",
             "Output tolerance is 3%, looser than AP2112 or MCP1702."],
            [S("Holtek HT73xx datasheet Rev. 1.80 (PDF, stm32-base mirror of Holtek's file)", "https://stm32-base.org/assets/pdf/regulators/HT73xx.pdf",
               f"pin assignment SOT89 p.2 (1 GND, 2 VIN, 3 VOUT), {lab} electrical characteristics p.{4 if volts == 3.3 else 5}, 12 V input, 250 mA, 3.5 uA")],
            f"check_{cid}", meas(lab, volts), "Reference, error amplifier and current-limited output driver (CMOS).",
            note="The tab extension of the SOT-89 pad is drawn only as its anchor rectangle.")

    # ------------------------------------------------------------ TLV1117-33
    ldo("tlv1117-33", "TLV1117-33 3.3 V LDO (SOT-223, DCY)", "SOT-223",
        [P(1, "GND", "ADJ/GND", "gnd", "Ground on the fixed 3.3 V option (adjust pin on the adjustable TLV1117).", ["pin 1"]),
         P(2, "OUT", "OUTPUT", "power", "Regulated 3.3 V output. Output capacitor ESR 2 mOhm to 500 mOhm (recommended conditions, new chip).", ["pin 2"], volts=3.3),
         P(3, "IN", "INPUT", "power", "Input, 4.7 V to 15 V for the TLV1117-33 (Recommended Operating Conditions).", ["pin 3"], accepts=[4.7, 15.0]),
         P(4, "TAB", "TAB (OUTPUT)", "power", "Pin 4 is the metal tab and is the OUTPUT net (datasheet figure 4-1).", ["pin 4", "tab"], volts=3.3)],
        "TLV1117-33", "TI",
        "TI's 800 mA, 3.3 V LDO in the 4-pin SOT-223 (DCY). Same pin order as AMS1117: ADJ/GND, OUTPUT, INPUT.",
        [["Output", "3.3 V fixed, +/-1.0% at 25 C (new chip, datasheet features)"], ["Output current", "800 mA (datasheet)"],
         ["Input", "4.7 V to 15 V (Recommended Operating Conditions, TLV1117-33 row)"], ["Quiescent current", "60 uA typ (new chip, fixed)"],
         ["Package", "SOT-223 (DCY), 4-pin"]],
        ["Pin 4 is the tab and is tied to OUTPUT; a grounded heatsink shorts the rail.",
         "The 3.3 V version needs VIN of at least 4.7 V (recommended conditions). 4.5 V from a USB hub will droop.",
         "The new-chip fixed parts have no minimum load, unlike the AMS1117 (10 mA).",
         "Pin 1 is GND on this fixed part but ADJ on the adjustable one: check the suffix."],
        [S("TI TLV1117 datasheet SLVS561O (PDF)", TI + "tlv1117.pdf",
           "Figure 4-1 DCY package 4-pin SOT (1 ADJ/GND, 2 OUTPUT, 3 INPUT, 4 OUTPUT tab), Table 4-1, 5.3 Recommended Operating Conditions (TLV1117-33: 4.7 V to 15 V), features 800 mA")],
        "check_tlv1117_33", meas("TLV1117-33", 3.3), "Reference, error amplifier and a pass transistor (new fixed chip with soft start).",
        note="Tab modeled as pin 4.")

    # ------------------------------------------------------------ LP2985-33
    ldo("lp2985-33", "LP2985-33 3.3 V low-noise LDO (SOT-23-5)", "SOT-23-5",
        [P(1, "IN", "VIN", "power", "Input. Recommended: 2.5 V to 16 V for the new chip (2.2 V to 16 V for the legacy chip). Use 1 uF or more.", ["pin 1"], accepts=[2.5, 16.0]),
         P(2, "GND", "GND", "gnd", GND_T, ["pin 2"]),
         P(3, "ON_OFF", "ON/OFF", "sig_in", "Enable: high turns the LDO on, low turns it off. Tie to VIN if unused.", ["pin 3"]),
         P(4, "BYPASS", "BYPASS", "analog", "Bypass pin: a 10 nF capacitor to ground gives the low-noise figure (30 uVrms).", ["pin 4"]),
         P(5, "OUT", "VOUT", "power", "Regulated 3.3 V output. 2.2 uF or more to ground.", ["pin 5"], volts=3.3)],
        "LP2985-33", "TI",
        "A 150 mA, 3.3 V low-noise LDO in SOT-23-5 with shutdown and a noise-bypass pin.",
        [["Output", "3.3 V fixed (LP2985-33)"], ["Output current", "150 mA (datasheet features)"],
         ["Input", "2.5 V to 16 V new chip; 2.2 V legacy (Recommended Operating Conditions)"], ["Noise", "30 uVrms with 10 nF bypass (datasheet features)"],
         ["Quiescent current", "71 uA at no load, new chip (datasheet features)"]],
        ["ON/OFF is pin 3 and must not float: tie it to VIN to keep the part on.",
         "Pin 4 is BYPASS (a capacitor to ground), not NC.",
         "The output needs 2.2 uF or more (pin table); an output capacitor of 1 uF effective is the floor.",
         "Newer TI silicon and the legacy die differ in input minimum (2.5 V vs 2.2 V)."],
        [S("TI LP2985 datasheet (PDF)", TI + "lp2985.pdf",
           "Figure 4-1 / Table 4-1 DBV 5-pin SOT-23 (1 VIN, 2 GND, 3 ON/OFF, 4 BYPASS, 5 VOUT), 5.3 Recommended Operating Conditions, features")],
        "check_lp2985_33", meas("LP2985-33", 3.3, "\n// Tie ON/OFF (pin 3) to IN."), "Reference, error amplifier and pass transistor with a bypass node.")

    # ------------------------------------------------------------ TPS73633
    ldo("tps73633", "TPS73633 3.3 V 400 mA LDO (SOT-23-5, DBV)", "SOT-23-5",
        [P(1, "IN", "IN", "power", "Input, 1.7 V to 5.5 V (Recommended Operating Conditions). A 3.3 V output needs about 3.4 V in.", ["pin 1"], accepts=[1.7, 5.5]),
         P(2, "GND", "GND", "gnd", GND_T, ["pin 2"]),
         P(3, "EN", "EN", "sig_in", "Enable: high turns the regulator on, low shuts it down. Can be tied to IN.", ["pin 3"]),
         P(4, "NR", "NR/FB", "analog", "Noise-reduction pin on fixed versions (capacitor to ground); feedback input on the adjustable part.", ["pin 4"]),
         P(5, "OUT", "OUT", "power", "Regulated 3.3 V output. No output capacitor is required for stability (datasheet features).", ["pin 5"], volts=3.3)],
        "TPS73633", "TI",
        "A 400 mA NMOS LDO with 75 mV dropout and reverse-current protection, 3.3 V fixed, SOT-23-5.",
        [["Output", "3.3 V fixed, 1% over line/load/temperature (datasheet features)"], ["Output current", "400 mA (Recommended Operating Conditions)"],
         ["Input", "1.7 V to 5.5 V (Recommended Operating Conditions)"], ["Dropout", "75 mV typ (datasheet features)"]],
        ["Input maximum is 5.5 V: not for 9 V or 12 V rails.",
         "Pin 4 is NR/FB: on this fixed part it is a noise-reduction pin, leave open or add a capacitor.",
         "EN must be driven or tied to IN.",
         "Pin order is IN, GND, EN, NR, OUT on SOT-23: the DCQ SOT-223 and DRB VSON numbering differ."],
        [S("TI TPS736 datasheet (PDF)", TI + "tps736.pdf",
           "Figure 4-1 / Table 4-1 DBV 5-pin SOT-23 (IN 1, GND 2, EN 3, NR/FB 4, OUT 5), 5.3 Recommended Operating Conditions (1.7 V to 5.5 V, 400 mA), TPS73633DBVR order code")],
        "check_tps73633", meas("TPS73633", 3.3, "\n// Tie EN (pin 3) to IN."), "NMOS pass transistor, reference and error amplifier.")

    # ------------------------------------------------------------ MCP1702-3302
    ldo("mcp1702-3302", "MCP1702-3302 3.3 V LDO (SOT-23A)", "SOT-23-3",
        [P(1, "GND", "GND", "gnd", GND_T, ["pin 1"]),
         P(2, "OUT", "VOUT", "power", "Regulated 3.3 V output, 250 mA. Use 1 uF to 22 uF (datasheet features).", ["pin 2"], volts=3.3),
         P(3, "IN", "VIN", "power", "Input, 2.7 V to 13.2 V (Input Operating Voltage row of the DC characteristics).", ["pin 3"], accepts=[2.7, 13.2])],
        "MCP1702-3302", "Microchip",
        "A 250 mA, 2 uA quiescent LDO with a 13.2 V input range, 3.3 V, SOT-23A. Pins: GND, VOUT, VIN.",
        [["Output", "3.3 V fixed, 0.4% typ (datasheet features)"], ["Output current", "250 mA for VOUT >= 2.5 V"],
         ["Input", "2.7 V to 13.2 V (DC characteristics)"], ["Quiescent current", "2.0 uA typ"], ["Dropout", "625 mV typ at 250 mA (VOUT = 2.8 V)"]],
        ["SOT-23A order is GND, VOUT, VIN; the TO-92 order of the same chip is GND, VIN, VOUT. Check pin 3 is VIN.",
         "Input maximum is 13.2 V (14.5 V absolute): fine for 9 V batteries, not for 12 V car supplies.",
         "Ground-pin current is only 2 uA, so it suits battery nodes.",
         "Output is stable with 1.0 uF to 22 uF ceramic, tantalum or aluminium."],
        [S("Microchip MCP1702 datasheet DS22008E (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/22008E.pdf",
           "Package Types p.1 and Table 3-1 pin function table (SOT-23A: 1 GND, 2 VOUT, 3 VIN), DC characteristics p.3 (input 2.7 V to 13.2 V, 250 mA), features")],
        "check_mcp1702_3302", meas("MCP1702-3302", 3.3), "Reference, error amplifier and a P-channel pass transistor.")


if __name__ == "__main__":
    main()
