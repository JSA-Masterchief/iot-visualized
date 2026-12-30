"""Batch analog_5: shared helpers for batches analog_5..analog_9, then LF356, MCP6001/6002/6004, MCP601/602,
MCP3004, MCP3201, MCP3204 and MCP4131.

Pin numbers: package drawing or pin table of each datasheet (named in each part's `sources`), PDF text extracted with
PyMuPDF and the Microchip drawings rendered and read. Supply ranges: each datasheet's features or recommended operating
conditions. Pad centres and sizes of SMD parts: the KiCad footprint files (read from the scratchpad copy at generation
time); DIP outlines: KiCad Package_DIP via fam.dip.
"""
import re
from pathlib import Path
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
MCH = "https://ww1.microchip.com/downloads/en/DeviceDoc/"
FQBN = "arduino:avr:uno"
KMOD = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/scratchpad/agents/analog/kicad")
ZL = 0.1

DIPFP = {8: "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod", 14: "Package_DIP.pretty/DIP-14_W7.62mm.kicad_mod",
         16: "Package_DIP.pretty/DIP-16_W7.62mm.kicad_mod", 18: "Package_DIP.pretty/DIP-18_W7.62mm.kicad_mod"}
# package -> (KiCad library path, nominal body across pins / along pins / height in mm)
SMDFP = {
    "SOT-23-5": ("Package_TO_SOT_SMD.pretty/SOT-23-5", (1.6, 2.9, 1.1)),
    "SOT-23-6": ("Package_TO_SOT_SMD.pretty/SOT-23-6", (1.6, 2.9, 1.1)),
    "SC-70-6": ("Package_TO_SOT_SMD.pretty/SOT-363_SC-70-6", (1.25, 2.0, 0.9)),
    "SOIC-8": ("Package_SO.pretty/SOIC-8_3.9x4.9mm_P1.27mm", (3.9, 4.9, 1.6)),
    "SOIC-14": ("Package_SO.pretty/SOIC-14_3.9x8.7mm_P1.27mm", (3.9, 8.65, 1.6)),
    "SOIC-16": ("Package_SO.pretty/SOIC-16_3.9x9.9mm_P1.27mm", (3.9, 9.9, 1.6)),
    "SOIC-24W": ("Package_SO.pretty/SOIC-24W_7.5x15.4mm_P1.27mm", (7.5, 15.4, 2.3)),
    "TSSOP-14": ("Package_SO.pretty/TSSOP-14_4.4x5mm_P0.65mm", (4.4, 5.0, 1.1)),
    "TSSOP-16": ("Package_SO.pretty/TSSOP-16_4.4x5mm_P0.65mm", (4.4, 5.0, 1.1)),
    "MSOP-8": ("Package_SO.pretty/MSOP-8_3x3mm_P0.65mm", (3.0, 3.0, 0.95)),
    "MSOP-8-EP": ("Package_SO.pretty/MSOP-8-1EP_3x3mm_P0.65mm_EP1.68x1.88mm", (3.0, 3.0, 0.95)),
    "MSOP-10": ("Package_SO.pretty/MSOP-10_3x3mm_P0.5mm", (3.0, 3.0, 0.95)),
    "HTSSOP-16": ("Package_SO.pretty/HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm_ThermalVias", (4.4, 5.0, 1.1)),
    "HTSSOP-28": ("Package_SO.pretty/HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP2.85x5.4mm", (4.4, 9.7, 1.1)),
    "QFN-28": ("Package_DFN_QFN.pretty/QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm", (5.0, 5.0, 0.8)),
    "SSOP-24": ("Package_SO.pretty/SSOP-24_5.3x8.2mm_P0.65mm", (5.3, 8.2, 1.9)),
}
TO220_5 = kicad("Package_TO_SOT_THT.pretty/TO-220-5_Vertical.kicad_mod", "5-lead spacing (1.7 mm pitch), body outline")


def P(n, pid, name, kind, text, tag=(), **kw):
    """One pin: n is the package pin number."""
    return pin(pid, name, kind, text, [f"pin {n}"] + list(tag), **kw)


def note_sketch(title, msg):
    return f'''// {title}: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {{
  Serial.begin(9600);
  Serial.println("{msg}");
}}

void loop() {{
  delay(1000);
}}
'''


def smd_pads(pkg):
    """(pin number, x, y, sx, sy) from the KiCad footprint, y flipped so pin 1 is top left. Also returns EP pads."""
    path = SMDFP[pkg][0]
    txt = (KMOD / (path.split("/")[-1] + ".kicad_mod")).read_text(encoding="utf-8")
    pads, ep = {}, []
    for m in re.finditer(r'\(pad "(\w*)" smd (\w+)\s*\(at ([-\d.]+) ([-\d.]+)(?: [-\d.]+)?\)\s*\(size ([\d.]+) ([\d.]+)\)', txt):
        name = m.group(1)
        if not name:
            continue
        rec = (name, float(m.group(3)), -float(m.group(4)), float(m.group(5)), float(m.group(6)))
        if name in pads:
            continue
        pads[name] = rec
    return pads


def _smd_build(name, pkg, ids, label):
    pads = smd_pads(pkg)
    w, l, h = SMDFP[pkg][1]
    nums = sorted(int(k) for k in pads)
    n = len(ids)
    leads = [k for k in nums if k <= n]
    assert nums[:n] == list(range(1, n + 1)) or set(nums) - set(range(1, n + 1)) <= {n + 1}, (name, nums, n)
    assert set(range(1, n + 1)) <= set(nums), (name, nums, n)
    plist = [(int(k), round(pads[str(k)][1], 4), round(pads[str(k)][2], 4), pads[str(k)][3], pads[str(k)][4]) for k in nums]
    size = round(min(w * 0.24, w / (0.75 * max(len(label), 1))), 2)
    return f'''
    """{name}. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
    {SMDFP[pkg][0]} (exact). The body box is the nominal {pkg} size (approximate); the marking is illustrative."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PIN_IDS = {ids!r}
    PADS = {plist!r}
    W, L, H = {w}, {l}, {h}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {ZL}, x, y, 0.0, P["tin"])
    kit.box("body", W, L, H, 0, 0, {ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
    kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, {ZL} + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, {size}, 0, 0, {ZL} + H + 0.01)
    for n, x, y, sx, sy in PADS:
        if n <= {n}:
            kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    kit.part_anchor("die", 0, 0, {ZL} + H + 1.0)
    kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, {ZL} + H + 0.2)
    kit.export()
    '''


def ic(cid, name, pkg, pins, label, vendor, summary, specs, gotchas, sources, code_title, sketch_name, sketch, inside,
       interfaces=("Analog",), wiring=None, note="", category="ic", logic_v=None, sub="", pkg_label=None):
    """pkg: 'DIP-8', 'DIP-14', ... or a key of SMDFP. specs: list of [name, value] rows (Package row is added)."""
    n = len(pins)
    ids = [p["id"] for p in pins]
    assert len(set(ids)) == n, cid
    if pkg.startswith("DIP-"):
        k = int(pkg.split("-")[1])
        assert k == n, (cid, k, n)
        data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                    specs=specs + [["Package", f"{pkg_label or pkg}"]], pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                    model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                                 "The body outline and marking text are derived from that footprint; the lead shape is approximate. "
                                 f"Pin names and numbers follow the {vendor} datasheet. " + note).strip(),
                    sources=sources + [kicad(DIPFP[n], "pin pitch, row spacing, package outline")],
                    code=dict(title=code_title, fqbn=FQBN, libraries=[]))
        build = dip_build(f"{name}, {pkg}.", ids, label, sub)
    else:
        fp = SMDFP[pkg][0] + ".kicad_mod"
        data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                    specs=specs + [["Package", f"{pkg_label or pkg}"]], pins=pins,
                    parts=[part("die", "Silicon die", inside),
                           part("notch", "Pin 1 marker", "The dot on the top left of the package marks pin 1. Pin numbers count from it.")],
                    gotchas=gotchas,
                    model_notes=(f"Pad centres and sizes follow KiCad's {SMDFP[pkg][0].split('/')[-1]} footprint (exact pad geometry). "
                                 f"The body is the nominal {pkg} outline; the marking is illustrative. Pin numbers and names follow the {vendor} datasheet. " + note).strip(),
                    sources=sources + [kicad(fp, "pad centres and sizes")],
                    code=dict(title=code_title, fqbn=FQBN, libraries=[]))
        build = _smd_build(f"{name}, {pkg}", pkg, ids, label)
    if logic_v:
        data["logic_v"] = logic_v
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def W(pid, board_pin, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


def MCP(num, title, anchor):
    return S(title, MCH + num, anchor)


# =====================================================================================
# parts of this batch
# =====================================================================================
def batch5():
    # ---------------------------------------------------------------- LF356
    ic("lf356", "LF356 JFET-input op amp", "DIP-8",
       [P(1, "BAL1", "BALANCE", "analog", "Offset balance input. A 25 kohm to 100 kohm pot between pins 1 and 5, with its wiper to V-, trims the input offset voltage (datasheet pin functions and offset adjust note)."),
        P(2, "INN", "-INPUT", "sig_in", "Inverting input (datasheet pin functions table)."),
        P(3, "INP", "+INPUT", "sig_in", "Non-inverting input (datasheet pin functions table)."),
        P(4, "VNEG", "V-", "power", "Negative supply. The datasheet lists supply voltages of +/-15 V nominal and +/-20 V maximum (recommended operating conditions 6.3).", ["-20 to -15 V"], accepts=[-20.0, -15.0]),
        P(5, "BAL2", "BALANCE", "analog", "Second offset balance pin (pin 5), used with pin 1."),
        P(6, "OUT", "OUTPUT", "analog", "Output. It stays well inside the supply rails; this is not a rail-to-rail op amp."),
        P(7, "VPOS", "V+", "power", "Positive supply. +/-15 V nominal, +/-20 V maximum (recommended operating conditions 6.3).", ["+15 to +20 V"], accepts=[15.0, 20.0]),
        P(8, "NC", "NC", "nc", "No connection (datasheet pin functions table).")],
       "LF356", "TI",
       "A fast JFET-input op amp with very low input bias current (30 pA) and a 5 MHz gain-bandwidth. It wants a split supply of +/-15 V.",
       [["Supply", "+/-15 V nominal, +/-20 V maximum (datasheet table 6.3)"], ["Gain bandwidth", "5 MHz for the LFx56 (datasheet features)"],
        ["Slew rate", "12 V/us for the LFx56 (datasheet features)"], ["Input bias current", "30 pA (datasheet features)"]],
       ["This is a split-supply part: the datasheet gives +/-15 V nominal. It is not meant for a single 5 V supply or a 5 V Arduino.",
        "Pins 1 and 5 are the offset-balance pair, not no-connect pins. Pin 8 is the only NC.",
        "The LF356 is stable at gain 1 but is a 'wideband' part: keep leads short and put 100 nF decoupling at each supply pin."],
       [S("TI LF155/LF156/LF256/LF257/LF355/LF356/LF357 datasheet SNOSBH0D (PDF)", TI + "lf356.pdf",
          "Pin Configuration and Functions (D/P package 8-pin: BALANCE 1 and 5, -INPUT 2, +INPUT 3, V- 4, OUTPUT 6, V+ 7, NC 8), table 6.3 supply voltage, features list")],
       "Op amp, not wired", "lf356_note", note_sketch("LF356 JFET op amp", "LF356: needs +/-15 V (max +/-20 V). Not for a 5 V supply."),
       "JFET-input op amp chip (TI datasheet).", sub="JFET op amp (LF356)",
       note="Pin order is from the TI pin functions table for the D and P packages.")

    # ---------------------------------------------------------------- MCP6001
    ic("mcp6001", "MCP6001 1 MHz rail-to-rail op amp (SOT-23-5)", "SOT-23-5",
       [P(1, "VOUT", "VOUT", "sig_out", "Op amp output. It swings to within a few millivolts of VSS and VDD (rail-to-rail output).", drives_v="vcc"),
        P(2, "VSS", "VSS", "gnd", "Negative supply. Ground for a single supply."),
        P(3, "INP", "VIN+", "sig_in", "Non-inverting input. The common-mode range reaches 300 mV beyond both supplies."),
        P(4, "INN", "VIN-", "sig_in", "Inverting input."),
        P(5, "VDD", "VDD", "power", "Positive supply, 1.8 V to 6.0 V (datasheet features). Put a 100 nF capacitor from VDD to VSS.", ["1.8-6.0 V"], accepts=[1.8, 6.0])],
       "MCP6001", "Microchip",
       "A general-purpose CMOS op amp with rail-to-rail input and output. It runs from 1.8 V to 6 V, so one 3.3 V or 5 V supply is enough.",
       [["Supply", "1.8 V to 6.0 V (datasheet features)"], ["Gain bandwidth", "1 MHz typical (datasheet features)"], ["Quiescent current", "100 uA typical (datasheet features)"]],
       ["Pin order in the SOT-23-5 / SC-70-5 package of the plain MCP6001 is VOUT, VSS, VIN+, VIN-, VDD. The MCP6001R and MCP6001U variants swap pins, so do not use another MCP6001 variant's drawing.",
        "Rail-to-rail does not mean it can drive heavy loads: use it with load resistors of a few kohm or more.",
        "VDD has no low-side check: the common-mode input may go 300 mV outside the rails, but a signal beyond that can latch up the input stage."],
       [MCP("MCP6001-1R-1U-2-4-1-MHz-Low-Power-Op-Amp-DS20001733L.pdf", "Microchip MCP6001/1R/1U/2/4 datasheet DS20001733L (PDF)",
            "Package Types drawing on page 1 (MCP6001, 5-lead SC70 and SOT-23: 1 VOUT, 2 VSS, 3 VIN+, 4 VIN-, 5 VDD) and the pin function table 3-1; supply range in the features list")],
       "Op amp, not wired", "mcp6001_note", note_sketch("MCP6001 op amp", "MCP6001: single supply 1.8 V to 6.0 V."),
       "Single CMOS op amp (Microchip datasheet).", note="Pin order is from the Package Types drawing (rendered and read); the MCP6001R and MCP6001U have different drawings.")

    # ---------------------------------------------------------------- MCP6002
    ic("mcp6002", "MCP6002 dual 1 MHz rail-to-rail op amp", "DIP-8",
       [P(1, "VOUTA", "VOUTA", "sig_out", "Output of op amp A.", drives_v="vcc"),
        P(2, "VINAN", "VINA-", "sig_in", "Inverting input of op amp A."),
        P(3, "VINAP", "VINA+", "sig_in", "Non-inverting input of op amp A."),
        P(4, "VSS", "VSS", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "VINBP", "VINB+", "sig_in", "Non-inverting input of op amp B."),
        P(6, "VINBN", "VINB-", "sig_in", "Inverting input of op amp B."),
        P(7, "VOUTB", "VOUTB", "sig_out", "Output of op amp B.", drives_v="vcc"),
        P(8, "VDD", "VDD", "power", "Positive supply, 1.8 V to 6.0 V (datasheet features).", ["1.8-6.0 V"], accepts=[1.8, 6.0])],
       "MCP6002", "Microchip",
       "Two general-purpose CMOS op amps in one 8-pin DIP. Rail-to-rail input and output, 1.8 V to 6 V single supply.",
       [["Supply", "1.8 V to 6.0 V (datasheet features)"], ["Gain bandwidth", "1 MHz typical (datasheet features)"], ["Quiescent current", "100 uA typical per amplifier (datasheet features)"]],
       ["Both amplifiers share VDD and VSS. Tie the inputs of an unused amplifier to a voltage inside the supply range, and its output to its inverting input, so it does not oscillate.",
        "The pin order has VSS on pin 4 and VDD on pin 8, the same as an LM358, so an LM358 footprint fits, but the MCP6002 maximum supply is only 6 V.",
        "Not a 12 V or 15 V part. 6.0 V is the top of the range in the datasheet."],
       [MCP("MCP6001-1R-1U-2-4-1-MHz-Low-Power-Op-Amp-DS20001733L.pdf", "Microchip MCP6001/1R/1U/2/4 datasheet DS20001733L (PDF)",
            "Package Types drawing on page 1 (MCP6002, 8-lead PDIP, SOIC, MSOP: 1 VOUTA, 2 VINA-, 3 VINA+, 4 VSS, 5 VINB+, 6 VINB-, 7 VOUTB, 8 VDD); supply range in the features list")],
       "Op amp, not wired", "mcp6002_note", note_sketch("MCP6002 dual op amp", "MCP6002: single supply 1.8 V to 6.0 V."),
       "Two CMOS op amps sharing one supply (Microchip datasheet).", sub="Dual CMOS op amp (MCP6002)")

    # ---------------------------------------------------------------- MCP6004
    ic("mcp6004", "MCP6004 quad 1 MHz rail-to-rail op amp", "DIP-14",
       [P(1, "VOUTA", "VOUTA", "sig_out", "Output of op amp A.", drives_v="vcc"),
        P(2, "VINAN", "VINA-", "sig_in", "Inverting input of op amp A."),
        P(3, "VINAP", "VINA+", "sig_in", "Non-inverting input of op amp A."),
        P(4, "VDD", "VDD", "power", "Positive supply, 1.8 V to 6.0 V (datasheet features). On the 14-pin part the supply is on pin 4, not pin 8.", ["1.8-6.0 V"], accepts=[1.8, 6.0]),
        P(5, "VINBP", "VINB+", "sig_in", "Non-inverting input of op amp B."),
        P(6, "VINBN", "VINB-", "sig_in", "Inverting input of op amp B."),
        P(7, "VOUTB", "VOUTB", "sig_out", "Output of op amp B.", drives_v="vcc"),
        P(8, "VOUTC", "VOUTC", "sig_out", "Output of op amp C.", drives_v="vcc"),
        P(9, "VINCN", "VINC-", "sig_in", "Inverting input of op amp C."),
        P(10, "VINCP", "VINC+", "sig_in", "Non-inverting input of op amp C."),
        P(11, "VSS", "VSS", "gnd", "Negative supply. Ground for a single supply."),
        P(12, "VINDP", "VIND+", "sig_in", "Non-inverting input of op amp D."),
        P(13, "VINDN", "VIND-", "sig_in", "Inverting input of op amp D."),
        P(14, "VOUTD", "VOUTD", "sig_out", "Output of op amp D.", drives_v="vcc")],
       "MCP6004", "Microchip",
       "Four general-purpose CMOS op amps in a 14-pin DIP. Rail-to-rail input and output, 1.8 V to 6 V single supply.",
       [["Supply", "1.8 V to 6.0 V (datasheet features)"], ["Gain bandwidth", "1 MHz typical (datasheet features)"], ["Quiescent current", "100 uA typical per amplifier (datasheet features)"]],
       ["VDD is pin 4 and VSS is pin 11 on the quad. On an LM324 pin 4 is also the positive supply, but the MCP6004 tops out at 6 V.",
        "Park unused amplifiers: wire the output to the inverting input and the non-inverting input to mid-supply.",
        "Outputs are not 5 V-tolerant when the supply is lower: do not pull an output above VDD."],
       [MCP("MCP6001-1R-1U-2-4-1-MHz-Low-Power-Op-Amp-DS20001733L.pdf", "Microchip MCP6001/1R/1U/2/4 datasheet DS20001733L (PDF)",
            "Package Types drawing on page 1 (MCP6004, 14-lead PDIP, SOIC, TSSOP: 1 VOUTA, 2 VINA-, 3 VINA+, 4 VDD, 5 VINB+, 6 VINB-, 7 VOUTB, 8 VOUTC, 9 VINC-, 10 VINC+, 11 VSS, 12 VIND+, 13 VIND-, 14 VOUTD); supply range in the features list")],
       "Op amp, not wired", "mcp6004_note", note_sketch("MCP6004 quad op amp", "MCP6004: VDD on pin 4, VSS on pin 11, 1.8 V to 6.0 V."),
       "Four CMOS op amps sharing one supply (Microchip datasheet).", sub="Quad CMOS op amp (MCP6004)")

    # ---------------------------------------------------------------- MCP601
    ic("mcp601", "MCP601 2.8 MHz CMOS op amp", "DIP-8",
       [P(1, "NC1", "NC", "nc", "No connection (datasheet pin function table)."),
        P(2, "VINN", "VIN-", "sig_in", "Inverting input."),
        P(3, "VINP", "VIN+", "sig_in", "Non-inverting input. The input range includes ground and goes 0.3 V below it."),
        P(4, "VSS", "VSS", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "NC2", "NC", "nc", "No connection (datasheet pin function table)."),
        P(6, "VOUT", "VOUT", "sig_out", "Output. Rail-to-rail output swing.", drives_v="vcc"),
        P(7, "VDD", "VDD", "power", "Positive supply, 2.7 V to 6.0 V (datasheet features).", ["2.7-6.0 V"], accepts=[2.7, 6.0]),
        P(8, "NC3", "NC", "nc", "No connection (datasheet pin function table).")],
       "MCP601", "Microchip",
       "A single low-power CMOS op amp with a 2.8 MHz gain-bandwidth, rail-to-rail output and an input range that includes ground.",
       [["Supply", "2.7 V to 6.0 V (datasheet features)"], ["Gain bandwidth", "2.8 MHz typical (datasheet features)"], ["Quiescent current", "230 uA per amplifier typical (datasheet features)"]],
       ["The input range includes ground but is not rail-to-rail at the top: keep the inputs below about VDD minus 1.2 V (see the common-mode specification) for full accuracy.",
        "Pins 1, 5 and 8 are NC. Do not use pin 8 as a supply pin: VDD is pin 7.",
        "Minimum supply is 2.7 V. It does not work from a single 1.8 V cell (use the MCP6001 for that)."],
       [MCP("21314g.pdf", "Microchip MCP601/1R/2/3/4 datasheet DS21314G (PDF)",
            "Package Types drawing on page 1 (MCP601 PDIP: 1 NC, 2 VIN-, 3 VIN+, 4 VSS, 5 NC, 6 VOUT, 7 VDD, 8 NC) and supply range in the features list")],
       "Op amp, not wired", "mcp601_note", note_sketch("MCP601 op amp", "MCP601: single supply 2.7 V to 6.0 V."),
       "Single CMOS op amp (Microchip datasheet).", sub="CMOS op amp (MCP601)")

    # ---------------------------------------------------------------- MCP602
    ic("mcp602", "MCP602 dual 2.8 MHz CMOS op amp", "DIP-8",
       [P(1, "VOUTA", "VOUTA", "sig_out", "Output of op amp A.", drives_v="vcc"),
        P(2, "VINAN", "VINA-", "sig_in", "Inverting input of op amp A."),
        P(3, "VINAP", "VINA+", "sig_in", "Non-inverting input of op amp A."),
        P(4, "VSS", "VSS", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "VINBP", "VINB+", "sig_in", "Non-inverting input of op amp B."),
        P(6, "VINBN", "VINB-", "sig_in", "Inverting input of op amp B."),
        P(7, "VOUTB", "VOUTB", "sig_out", "Output of op amp B.", drives_v="vcc"),
        P(8, "VDD", "VDD", "power", "Positive supply, 2.7 V to 6.0 V (datasheet features).", ["2.7-6.0 V"], accepts=[2.7, 6.0])],
       "MCP602", "Microchip",
       "Two low-power CMOS op amps with a 2.8 MHz gain-bandwidth, rail-to-rail output and an input range that includes ground.",
       [["Supply", "2.7 V to 6.0 V (datasheet features)"], ["Gain bandwidth", "2.8 MHz typical (datasheet features)"], ["Quiescent current", "230 uA per amplifier typical (datasheet features)"]],
       ["The two amplifiers share the supply. Tie unused inputs to a voltage inside the supply range.",
        "Compared with the MCP6002, the MCP602 has a higher gain-bandwidth (2.8 MHz) but needs at least 2.7 V.",
        "Input range includes ground but not the positive rail: keep the inputs lower than VDD for linear operation."],
       [MCP("21314g.pdf", "Microchip MCP601/1R/2/3/4 datasheet DS21314G (PDF)",
            "Package Types drawing on page 1 (MCP602 PDIP: 1 VOUTA, 2 VINA-, 3 VINA+, 4 VSS, 5 VINB+, 6 VINB-, 7 VOUTB, 8 VDD) and supply range in the features list")],
       "Op amp, not wired", "mcp602_note", note_sketch("MCP602 dual op amp", "MCP602: single supply 2.7 V to 6.0 V."),
       "Two CMOS op amps sharing one supply (Microchip datasheet).", sub="Dual CMOS op amp (MCP602)")

    # ---------------------------------------------------------------- MCP3004
    chans = "Analog input channel %d. Single-ended or pseudo-differential, set by the command bits (datasheet table 5-2)."
    ic("mcp3004", "MCP3004 4-channel 10-bit SPI ADC", "DIP-14",
       [P(1, "CH0", "CH0", "analog", chans % 0), P(2, "CH1", "CH1", "analog", chans % 1),
        P(3, "CH2", "CH2", "analog", chans % 2), P(4, "CH3", "CH3", "analog", chans % 3),
        P(5, "NC1", "NC", "nc", "No connection (datasheet package drawing)."), P(6, "NC2", "NC", "nc", "No connection (datasheet package drawing)."),
        P(7, "DGND", "DGND", "gnd", "Digital ground. Connect it with AGND to one ground."),
        P(8, "CS", "CS/SHDN", "sig_in", "Chip select, active low, also shutdown. Pull it low to start a conversion and high to end it (datasheet features and section 5)."),
        P(9, "DIN", "DIN", "sig_in", "SPI data in: the start bit and the channel-select bits are clocked in here."),
        P(10, "DOUT", "DOUT", "sig_out", "SPI data out: a null bit and then the 10-bit result, MSB first.", drives_v="vcc"),
        P(11, "CLK", "CLK", "sig_in", "SPI clock (modes 0,0 and 1,1)."),
        P(12, "AGND", "AGND", "gnd", "Analog ground. Tie it to DGND."),
        P(13, "VREF", "VREF", "power", "Reference voltage input; it sets full scale. Use a clean reference up to VDD; for a 5 V Uno, tie it to 5 V (datasheet features, VREF range).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(14, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V (datasheet features).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "MCP3004", "Microchip",
       "A 10-bit, 4-channel successive-approximation ADC with an SPI interface. It is the 4-channel sibling of the popular MCP3008.",
       [["Supply", "2.7 V to 5.5 V (datasheet features)"], ["Resolution", "10 bit"], ["Sampling rate", "200 ksps at VDD = 5 V; 75 ksps at 2.7 V (datasheet features)"], ["Interface", "SPI modes 0,0 and 1,1"]],
       ["Both grounds matter: DGND (pin 7) and AGND (pin 12) are separate pins. Connect both.",
        "VREF is an input, not an output. The ADC measures against whatever voltage you put on pin 13; a noisy VREF means noisy readings.",
        "Command is 3 bytes: start bit, then SGL/DIFF and channel bits. The reading comes back in the last 10 bits (see the sketch)."],
       [MCP("21295d.pdf", "Microchip MCP3004/3008 datasheet DS21295D (PDF)",
            "Package Types drawing on page 1 (MCP3004 PDIP/SOIC/TSSOP 14-pin: 1 CH0, 2 CH1, 3 CH2, 4 CH3, 5 NC, 6 NC, 7 DGND, 8 CS/SHDN, 9 DIN, 10 DOUT, 11 CLK, 12 AGND, 13 VREF, 14 VDD) and features list")],
       "Read CH0 over SPI", "mcp3004_read", """
// MCP3004 on the Uno hardware SPI bus. Reads channel 0 in single-ended mode.
// Command: byte 1 = 0x01 (start bit); byte 2 = 0x80 (SGL/DIFF = 1, D2 D1 D0 = channel 0) ; byte 3 = 0.
// The 10-bit result is in the low 2 bits of byte 2 and all of byte 3.
#include <SPI.h>

const int CS_PIN = 10;

int readChannel(int ch) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x01);
  uint8_t hi = SPI.transfer(0x80 | (ch << 4));
  uint8_t lo = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((hi & 0x03) << 8) | lo;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  Serial.print("CH0 = ");
  Serial.println(readChannel(0));
  delay(500);
}
""", "Successive-approximation ADC with an input multiplexer (Microchip datasheet).", interfaces=("SPI", "Analog"),
       wiring=[W("VDD", "5V"), W("VREF", "5V"), W("DGND", "GND_1"), W("AGND", "GND_2"), W("CS", "D10"), W("DIN", "D11"), W("DOUT", "D12"), W("CLK", "D13")],
       logic_v=5.0, sub="4-channel 10-bit SPI ADC (MCP3004)")

    # ---------------------------------------------------------------- MCP3201
    ic("mcp3201", "MCP3201 12-bit SPI ADC (single input)", "DIP-8",
       [P(1, "VREF", "VREF", "power", "Reference voltage input; it sets full scale (datasheet features and section 6).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(2, "INP", "IN+", "analog", "Positive input of the pseudo-differential pair."),
        P(3, "INN", "IN-", "sig_in", "Negative input. Tie it to ground for a single-ended reading."),
        P(4, "VSS", "VSS", "gnd", "Ground."),
        P(5, "CS", "CS/SHDN", "sig_in", "Chip select, active low, also shutdown. Pull it low to start a conversion."),
        P(6, "DOUT", "DOUT", "sig_out", "SPI data out: a null bit and then the 12-bit result, MSB first.", drives_v="vcc"),
        P(7, "CLK", "CLK", "sig_in", "SPI clock (modes 0,0 and 1,1)."),
        P(8, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V (datasheet features).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "MCP3201", "Microchip",
       "A 12-bit SPI ADC with one pseudo-differential input. It has no DIN pin: the chip starts converting when CS goes low and just clocks the result out.",
       [["Supply", "2.7 V to 5.5 V (datasheet features)"], ["Resolution", "12 bit"], ["Sampling rate", "100 ksps at VDD = 5 V; 50 ksps at 2.7 V (datasheet features)"], ["Interface", "SPI modes 0,0 and 1,1, read-only"]],
       ["There is no data-in pin and no channel select. You only clock the result out, so the Uno's MOSI line is not used.",
        "IN- must be tied to ground (or to a reference level) for single-ended use. Leaving it open gives random readings.",
        "VREF is both the reference and the full-scale input. The reading is IN+ minus IN- divided by VREF times 4096."],
       [MCP("21290F.pdf", "Microchip MCP3201 datasheet DS21290F (PDF)",
            "Package Types drawing on page 1 (MCP3201 MSOP, PDIP, SOIC, TSSOP: 1 VREF, 2 IN+, 3 IN-, 4 VSS, 5 CS/SHDN, 6 DOUT, 7 CLK, 8 VDD) and features list")],
       "Read the 12-bit result", "mcp3201_read", """
// MCP3201 on the Uno hardware SPI bus. The chip has no data-in pin: pulling CS low starts a conversion
// and the next 16 clocks return: two don't-care clocks, a null bit, then the 12 result bits MSB first.
#include <SPI.h>

const int CS_PIN = 10;

int readAdc() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  uint8_t hi = SPI.transfer(0x00);
  uint8_t lo = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((hi & 0x1F) << 7) | (lo >> 1);   // 12-bit result, 0..4095
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  Serial.print("raw = ");
  Serial.println(readAdc());
  delay(500);
}
""", "12-bit successive-approximation ADC with one differential input (Microchip datasheet).", interfaces=("SPI", "Analog"),
       wiring=[W("VDD", "5V"), W("VREF", "5V"), W("VSS", "GND_1"), W("INN", "GND_2", True), W("CS", "D10"), W("DOUT", "D12"), W("CLK", "D13")],
       logic_v=5.0, sub="12-bit SPI ADC (MCP3201)")

    # ---------------------------------------------------------------- MCP3204
    ic("mcp3204", "MCP3204 4-channel 12-bit SPI ADC", "DIP-14",
       [P(1, "CH0", "CH0", "analog", chans % 0), P(2, "CH1", "CH1", "analog", chans % 1),
        P(3, "CH2", "CH2", "analog", chans % 2), P(4, "CH3", "CH3", "analog", chans % 3),
        P(5, "NC1", "NC", "nc", "No connection (datasheet package drawing)."), P(6, "NC2", "NC", "nc", "No connection (datasheet package drawing)."),
        P(7, "DGND", "DGND", "gnd", "Digital ground. Connect it with AGND to one ground."),
        P(8, "CS", "CS/SHDN", "sig_in", "Chip select, active low, also shutdown."),
        P(9, "DIN", "DIN", "sig_in", "SPI data in: the start bit, SGL/DIFF and channel bits are clocked in here."),
        P(10, "DOUT", "DOUT", "sig_out", "SPI data out: a null bit and then the 12-bit result, MSB first.", drives_v="vcc"),
        P(11, "CLK", "CLK", "sig_in", "SPI clock (modes 0,0 and 1,1)."),
        P(12, "AGND", "AGND", "gnd", "Analog ground. Tie it to DGND."),
        P(13, "VREF", "VREF", "power", "Reference voltage input; it sets full scale (datasheet features).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(14, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V (datasheet features).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "MCP3204", "Microchip",
       "A 12-bit, 4-channel SPI ADC in a 14-pin DIP. The MCP3208 is the 8-channel sibling in 16 pins.",
       [["Supply", "2.7 V to 5.5 V (datasheet features)"], ["Resolution", "12 bit"], ["Sampling rate", "100 ksps at VDD = 5 V; 50 ksps at 2.7 V (datasheet features)"], ["Interface", "SPI modes 0,0 and 1,1"]],
       ["The MCP3204 command has 5 leading zero bits before the start bit, so it needs 3 bytes where the MCP3004 needs the start bit in byte 1 (see the sketch).",
        "DGND (pin 7) and AGND (pin 12) are separate pins. Connect both.",
        "VREF is an input. Full scale is VREF, so 4096 counts equal VREF."],
       [MCP("21298e.pdf", "Microchip MCP3204/3208 datasheet DS21298E (PDF)",
            "Package Types drawing on page 1 (MCP3204 PDIP/SOIC/TSSOP 14-pin: 1 CH0, 2 CH1, 3 CH2, 4 CH3, 5 NC, 6 NC, 7 DGND, 8 CS/SHDN, 9 DIN, 10 DOUT, 11 CLK, 12 AGND, 13 VREF, 14 VDD) and features list")],
       "Read CH0 over SPI", "mcp3204_read", """
// MCP3204 on the Uno hardware SPI bus. Reads channel 0 in single-ended mode.
// Command bits: 00000 START SGL/DIFF D2 | D1 D0 xxxxxx | all zero. The 12-bit result is in
// the low 4 bits of byte 2 and all of byte 3.
#include <SPI.h>

const int CS_PIN = 10;

int readChannel(int ch) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x06 | ((ch >> 2) & 0x01));
  uint8_t hi = SPI.transfer((ch & 0x03) << 6);
  uint8_t lo = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((hi & 0x0F) << 8) | lo;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  Serial.print("CH0 = ");
  Serial.println(readChannel(0));
  delay(500);
}
""", "12-bit successive-approximation ADC with an input multiplexer (Microchip datasheet).", interfaces=("SPI", "Analog"),
       wiring=[W("VDD", "5V"), W("VREF", "5V"), W("DGND", "GND_1"), W("AGND", "GND_2"), W("CS", "D10"), W("DIN", "D11"), W("DOUT", "D12"), W("CLK", "D13")],
       logic_v=5.0, sub="4-channel 12-bit SPI ADC (MCP3204)")

    # ---------------------------------------------------------------- MCP4131
    ic("mcp4131", "MCP4131 7-bit SPI digital potentiometer", "DIP-8",
       [P(1, "CS", "CS", "sig_in", "Chip select, active low. Pull it low for the duration of each command."),
        P(2, "SCK", "SCK", "sig_in", "SPI clock (modes 0,0 and 1,1, up to 10 MHz)."),
        P(3, "SDISDO", "SDI/SDO", "io", "Serial data in and out on one pin (the MCP41X1 multiplexes them). The Uno's MOSI drives it for writes; for reads the chip drives it too.", drives_v="vcc"),
        P(4, "VSS", "VSS", "gnd", "Ground."),
        P(5, "P0A", "P0A", "analog", "Terminal A of the potentiometer (one end of the resistor)."),
        P(6, "P0W", "P0W", "analog", "Wiper. Its position along the resistor is set by the 7-bit wiper register (0..128)."),
        P(7, "P0B", "P0B", "analog", "Terminal B of the potentiometer (the other end of the resistor)."),
        P(8, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V specified; the device operates down to 1.8 V (datasheet features).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "MCP4131", "Microchip",
       "A digital potentiometer with 128 resistors (129 steps) controlled over SPI. The resistance between A and B is 5, 10, 50 or 100 kohm depending on the part-number suffix.",
       [["Supply", "2.7 V to 5.5 V specified, 1.8 V to 5.5 V operation (datasheet features)"], ["Steps", "129 (7-bit, 128 resistors)"], ["Wiper resistance", "75 ohm typical (datasheet features)"], ["Interface", "SPI modes 0,0 and 1,1, up to 10 MHz"]],
       ["The wiper register is volatile: after power-up the wiper sits at mid-scale and your setting is lost. The MCP4131 is not a non-volatile potentiometer.",
        "The resistance is not fixed at 10 kohm: the suffix of the part number says which (-502 = 5k, -103 = 10k, -503 = 50k, -104 = 100k).",
        "SDI and SDO share pin 3 on the MCP41X1. A Uno wire from MOSI is enough to write, but reading the value back needs MISO wired through a resistor."],
       [MCP("22060b.pdf", "Microchip MCP413X/415X/423X/425X datasheet DS22060B (PDF)",
            "Package Types drawing on page 1 (MCP41X1 single potentiometer PDIP/SOIC/MSOP: 1 CS, 2 SCK, 3 SDI/SDO, 4 VSS, 5 P0A, 6 P0W, 7 P0B, 8 VDD) and features list")],
       "Set the wiper over SPI", "mcp4131_wiper", """
// MCP4131 7-bit digital pot on the Uno hardware SPI bus.
// Command: byte 1 = address (0x00 = wiper 0) in the high nibble and the write command (00) in bits 3..2, byte 2 = value 0..128.
#include <SPI.h>

const int CS_PIN = 10;

void setWiper(uint8_t value) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x00);        // address 0, write
  SPI.transfer(value);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  for (int v = 0; v <= 128; v += 16) {
    setWiper(v);
    Serial.print("wiper = ");
    Serial.println(v);
    delay(500);
  }
}
""", "Resistor ladder with a wiper switch network and an SPI register (Microchip datasheet).", interfaces=("SPI", "Analog"),
       wiring=[W("VDD", "5V"), W("VSS", "GND_1"), W("CS", "D10"), W("SCK", "D13"), W("SDISDO", "D11")],
       logic_v=5.0, sub="7-bit SPI digital pot (MCP4131)")


if __name__ == "__main__":
    batch5()
