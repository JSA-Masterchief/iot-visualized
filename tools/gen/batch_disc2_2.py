"""Batch (disc2_2): SB540 (Diodes Inc.), BAT85 (Philips/NXP), BAV70 (Vishay), bridge rectifiers DB107 (Diodes Inc.), KBP206GL (Diodes Inc.),
GBU8K (Vishay) and ST P6KE TVS diodes (unidirectional, DO-15). Every rating and pin order comes from the datasheet in the part's sources.
Geometry: DO-15 body from ST's package table; KBP body/pitch from the Diodes outline table; GBU from the Vishay outline; DB-1 from the
Diodes DB-1 table (row spacing approximate); DO-201AD and DO-34 are approximate sizes."""
from common import S, pin, part, emit

NOT_WIRED = """
// This part is NOT wired to the Uno in this sketch.
// Use a multimeter (diode test) to check its polarity and forward drop before you build a circuit with it.
// The sketch only starts the serial port so the monitor stays quiet.

void setup() {
  Serial.begin(9600);
  Serial.println("Not wired to the Uno. Check polarity with a multimeter diode test.");
}

void loop() {
  delay(5000);
}
"""

DI_SB540 = "https://diodes.com/datasheet/download/SB540%28LS%29.pdf"
NXP_BAT85 = "https://www.komponenten.es.aau.dk/fileadmin/komponenten/Data_Sheet/Diode_og_Brokobling/BAT85.pdf"
VI_BAV70 = "https://www.vishay.com/docs/86376/bav70.pdf"
DI_KBP = "https://diodes.com/datasheet/download/KBP206GL.pdf"
VI_GBU = "https://www.farnell.com/datasheets/1921845.pdf"
DI_DB107 = "https://www.diodes.com/assets/Datasheets/ds21211.pdf"
ST_P6KE = "https://st.com/resource/en/datasheet/p6ke18a.pdf"


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=[], camera=list(camera), specs=specs,
                pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=list(wiring or []))
    emit(cid, build, data, sketch_name, sketch)


def axial_build(doc, L, R, band_w, rgb, band_rgb, pitch, lead_r, note):
    return f'''
    """{doc} Units: mm. {note}"""
    import kit
    kit.start()
    P = kit.palette()
    Z = {R} + 0.5
    kit.axial("body", {L}, {R}, {pitch}, Z, kit.mat("body", {rgb!r}, 0, .45), P["tin"], {lead_r})
    kit.band("band", {L / 2 - band_w}, {R + 0.02}, {band_w}, Z, kit.mat("band", {band_rgb!r}, 0.3, .45))
    kit.part_anchor("band", {L / 2 - band_w}, 0, Z + {R} + 1.0)
    kit.part_anchor("die", -0.6, 0, Z + {R} + 1.0)
    kit.pin_anchor("A", -{pitch / 2}, 0, -{8.0 - 1.5})
    kit.pin_anchor("K", {pitch / 2}, 0, -{8.0 - 1.5})
    kit.export()
    '''


A = pin("A", "Anode", "anode", "The end without the colour band.", ["no band"])
K = pin("K", "Cathode", "cathode", "The end with the colour band. Current flows from anode to cathode.", ["band"])
BAND_PARTS = [part("band", "Cathode band", "Marks the cathode end."), part("die", "Silicon junction", "The rectifying junction.")]

# ------------------------------------------------------------------ SB540 (Diodes Inc., DO-201AD)
mk("sb540", "SB540 Schottky rectifier (5 A, 40 V, DO-201AD)", "basic",
   "A 5 A, 40 V Schottky rectifier in a DO-201AD axial package. Low forward drop for supplies up to 5 A and reverse-polarity protection.",
   axial_build("Diodes Inc. SB540(LS) (DS43991), DO-201AD.", 9.5, 2.65, 3.2, (0.03, 0.03, 0.03), (0.9, 0.9, 0.9), 12.7, 0.5,
              "Body size is the generic DO-201AD size (9.5 x 5.3 mm); lead spacing and lead diameter approximate."),
   [A, K], BAND_PARTS,
   [["Repetitive peak reverse voltage (VRRM)", "40 V (table, Diodes DS43991)"],
    ["Average forward current (IAV)", "5.0 A at TC = 110 C (table)"], ["Peak forward surge (IFSM)", "150 A, 8.3 ms half sine (table)"],
    ["Forward voltage (VF)", "0.55 V at 5.0 A DC (table)"],
    ["Reverse current (IR)", "0.15 mA at 25 C, 20 mA at 100 C, rated DC blocking voltage (table)"],
    ["Junction capacitance (Cj)", "300 pF typical (table)"], ["Package", "JEDEC DO-201AD molded plastic, colour band denotes cathode"]],
   ["The sheet is marked 'not recommended for new design, use SB540-T': the same part under the -T ordering code. Check your distributor for the one in stock.",
    "Leakage jumps from 0.15 mA at 25 C to 20 mA at 100 C. At 5 A the diode gets hot; use a heatsinking pad or derate.",
    "The colour band is the cathode. Reversed in a battery or supply path it passes current the wrong way."],
   [S("Diodes Inc. SB540(LS) datasheet (DS43991 Rev 8-3, PDF)", DI_SB540,
      "VRRM 40 V, IAV 5.0 A, IFSM 150 A, VF 0.55 V at 5 A, IR 0.15 / 20 mA, Cj 300 pF, DO-201AD, colour band denotes cathode")],
   "Body size is the generic DO-201AD size (9.5 x 5.3 mm, from the Vishay DO-201AD outline; the Diodes sheet gives the package name only); lead spacing and diameter approximate.",
   "Schottky blocking diode", "schottky_sb540", NOT_WIRED)

# ------------------------------------------------------------------ BAT85 (NXP / Philips, SOD68 DO-34)
mk("bat85", "BAT85 Schottky diode (30 V, 200 mA, DO-34)", "basic",
   "A small glass Schottky diode in a DO-34 (SOD68) package: low forward drop, 4 ns reverse recovery. For fast switching, clamps and blocking diodes.",
   axial_build("Philips / NXP BAT85 (2000 May 25 product specification), SOD68 (DO-34).", 3.04, 0.8, 0.5, (0.85, 0.88, 0.9), (0.02, 0.02, 0.02), 7.62, 0.2,
              "Body size from the SOD68 table (3.04 mm max long, 1.6 mm max dia); lead spacing approximate (the sheet suggests 5.08 mm pitch mounting, drawn wider here for visibility)."),
   [A, K],
   [part("band", "Cathode band", "The marking band indicates the cathode (sheet note 1)."),
    part("die", "Schottky junction", "A guard-ring-protected Schottky barrier.")],
   [["Continuous reverse voltage (VR)", "30 V (limiting values)"], ["Continuous forward current (IF)", "200 mA (limiting values)"],
    ["Repetitive peak forward current (IFRM)", "300 mA (limiting values)"], ["Non-repetitive peak forward current (IFSM)", "5 A, tp 10 ms (limiting values)"],
    ["Forward voltage (VF)", "320 mV max at 1 mA; 400 mV at 10 mA; 800 mV at 100 mA (electrical characteristics)"],
    ["Reverse current (IR)", "2 uA max at VR = 25 V (electrical characteristics)"],
    ["Reverse recovery time (trr)", "4 ns max (electrical characteristics)"], ["Diode capacitance (Cd)", "10 pF max at 1 MHz, VR = 1 V"],
    ["Package", "SOD68 (DO-34), hermetically sealed glass, band marks cathode"]],
   ["The glass body is tiny (3 mm long): handle it carefully and do not bend the leads right at the glass.",
    "Maximum reverse voltage is only 30 V (25 V working): fine for logic and small-signal clamps, not for mains.",
    "The band is the cathode. Do not confuse it with the BAT85 in a different case: the Vishay BAT85S in DO-35 has its own sheet."],
   [S("Philips / NXP BAT85 Schottky barrier diode datasheet (product specification 2000 May 25, PDF; aau.dk copy)", NXP_BAT85,
      "VR 30 V, IF 200 mA, IFRM 300 mA, IFSM 5 A, VF, IR 2 uA, trr 4 ns, Cd 10 pF, SOD68 (DO-34) outline, marking band indicates the cathode")],
   "Glass body size from the SOD68 outline table (3.04 mm max long, 1.6 mm max dia, 0.55 mm max lead); lead spacing approximate.",
   "Signal Schottky", "schottky_bat85", NOT_WIRED)

# ------------------------------------------------------------------ TVS: ST P6KExxA (unidirectional, DO-15)
TVS = [  # id, name, IRM uA, VRM V, VBR min, typ, max, IBR mA, VCL V, IPP A
    ("p6ke6v8a", "P6KE6V8A", 10, 5.8, 6.45, 6.8, 7.14, 10, 10.5, 57), ("p6ke12a", "P6KE12A", 0.5, 10, 11.4, 12, 12.6, 1, 16.7, 36),
    ("p6ke15a", "P6KE15A", 0.5, 13, 14.3, 15, 15.8, 1, 21.2, 28), ("p6ke18a", "P6KE18A", 0.5, 15, 17.1, 18, 18.9, 1, 25.2, 24),
    ("p6ke27a", "P6KE27A", 0.5, 23, 25.7, 27, 28.4, 1, 37.5, 16), ("p6ke33a", "P6KE33A", 0.5, 28, 31.4, 33, 34.7, 1, 45.7, 13.1),
    ("p6ke39a", "P6KE39A", 0.5, 33, 37.1, 39, 41.0, 1, 53.9, 11.1),
]
for cid, nm, irm, vrm, vbl, vbt, vbh, ibr, vcl, ipp in TVS:
    mk(cid, f"{nm} TVS diode (600 W, {vrm:g} V stand-off, DO-15)", "basic",
       f"A unidirectional 600 W transient voltage suppressor (ST P6KE series) that clamps surges above about {vbt:g} V. Put it across a supply line, cathode to the positive side.",
       axial_build("STMicroelectronics P6KExxA / P6KExxCA (DS0681 Rev 9), DO-15 (JEDEC DO-204AC).", 6.4, 1.62, 1.5, (0.03, 0.03, 0.03), (0.75, 0.75, 0.75), 12.7, 0.4,
                  "Body 6.40 mm long and 3.24 mm dia, lead 0.80 mm dia (ST package table, typical values); lead spacing approximate."),
       [pin("A", "Anode", "anode", "The end without the band (white tape on reels). Connect to ground / the lower-voltage side.", ["no band"]),
        pin("K", "Cathode", "cathode", "The end with the band (red tape on reels). Connect to the line you protect; the diode conducts in reverse above the breakdown voltage.", ["band"])],
       [part("band", "Cathode band", "Marks the cathode end of the unidirectional part."),
        part("die", "TVS junction", "A large-area avalanche diode that clamps overvoltage.")],
       [["Peak pulse power (PPP)", "600 W, 10/1000 us (table 1)"],
        ["Stand-off voltage (VRM)", f"{vrm:g} V (table 2, {nm}/CA row)"],
        ["Leakage at stand-off (IRM)", f"{irm:g} uA max (table 2)"],
        ["Breakdown voltage (VBR)", f"{vbl:g} V min, {vbt:g} V typ, {vbh:g} V max at {ibr} mA (table 2)"],
        ["Clamping voltage (VCL)", f"{vcl:g} V at {ipp:g} A, 10/1000 us (table 2)"],
        ["Non-repetitive surge current (IFSM)", "100 A, 10 ms, unidirectional types (table 1)"],
        ["Package", "DO-15 (JEDEC DO-204AC)"]],
       ["Unidirectional: the cathode (band) goes to the positive line. Backwards it acts as a normal diode and conducts at 0.7 V.",
        f"It only starts conducting above its stand-off voltage ({vrm:g} V) and clamps at {vcl:g} V at the rated pulse, so the circuit it protects must tolerate that clamp voltage.",
        "A TVS absorbs short surges (the rating is for 10/1000 us), not a continuous overvoltage: a stuck supply will burn it out."],
       [S("STMicroelectronics P6KExxA, P6KExxCA datasheet (DS0681 Rev 9, PDF)", ST_P6KE,
          f"{nm}/CA row: VRM {vrm:g} V, VBR {vbl:g}-{vbh:g} V, VCL {vcl:g} V, IPP {ipp:g} A; PPP 600 W; DO-15 outline; red tape on the cathode")],
       "Body 6.40 x 3.24 mm and lead 0.80 mm from the ST DO-15 table (typical values); lead spacing and the band width approximate.",
       "Line protection", f"tvs_{cid}", NOT_WIRED)

# ------------------------------------------------------------------ BAV70 (Vishay, SOT-23 common cathode)
mk("bav70", "BAV70 dual common-cathode switching diode (SOT-23)", "basic",
   "Two fast silicon switching diodes in one SOT-23 with a shared cathode on pin 3. For steering and clamping small signals; 70 V, 350 mA.",
   '''
   """Vishay BAV70 (doc 86376), SOT-23. Units: mm. Simplified SOT-23: pins 1 and 2 at the bottom of the drawing, pin 3 at the top centre.
   Body about 2.9 x 1.3 mm outline; pad spacing approximate."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 2.0, 2.6, 1.0, 0, 0, 0.4, kit.mat("body", (0.05, 0.05, 0.06), 0, .45), 0.1)
   kit.box("mark", 0.8, 0.5, 0.05, -0.3, 0.4, 1.42, kit.mat("mark", (0.9, 0.9, 0.9), 0, .4))
   kit.part_anchor("die", 0, 0, 1.9)
   for pid, x, y in (("A1", -0.95, -1.1), ("A2", 0.95, -1.1), ("K", 0.0, 1.1)):
       kit.box("lead_" + pid, 0.5, 0.6, 0.2, x, y, 0.1, P["tin"], 0.05)
       kit.pin_anchor(pid, x, y, -0.5)
   kit.export()
   ''',
   [pin("A1", "Anode 1", "anode", "Pin 1 (bottom left of the drawing). Anode of the first diode.", ["pin 1"]),
    pin("A2", "Anode 2", "anode", "Pin 2 (bottom right). Anode of the second diode.", ["pin 2"]),
    pin("K", "Common cathode", "cathode", "Pin 3 (top). The two diodes share this cathode.", ["pin 3"])],
   [part("die", "Two switching junctions", "Two silicon diodes with their cathodes joined at pin 3.")],
   [["Peak reverse voltage (VRRM)", "70 V (absolute maximum ratings, Vishay 86376)"], ["Continuous forward current (IF)", "350 mA (absolute maximum ratings)"],
    ["Non-repetitive peak forward current (IFSM)", "2 A at tp = 1 us; 1 A at 1 ms; 0.5 A at 1 s"],
    ["Forward voltage (VF)", "0.715 V max at 1 mA; 0.855 V at 10 mA; 1 V at 50 mA; 1.25 V at 150 mA (electrical characteristics)"],
    ["Reverse current (IR)", "100 nA max at VR = 70 V (electrical characteristics)"],
    ["Power dissipation (Ptot)", "270 mW on FR-4 with the recommended footprint"], ["Package / marking", "SOT-23, marking JJG"]],
   ["Common cathode: current flows from pin 1 or pin 2 into pin 3. BAV99 (series pair) and BAW56 (common anode) look the same but wire differently.",
    "Marking is JJG on the Vishay part; other makers use other codes, so match the pin drawing, not the marking.",
    "Total package power is only 270 mW: do not run both diodes at 350 mA together."],
   [S("Vishay BAV70 datasheet (doc 86376, Rev 1.1, PDF)", VI_BAV70,
      "VRRM 70 V, IF 350 mA, IFSM, VF table, IR 100 nA, Ptot 270 mW; pin diagram: 1 and 2 anodes, 3 common cathode; SOT-23, marking JJG")],
   "SOT-23 body and pad positions simplified (pad spacing approximate); pin order from the Vishay drawing.",
   "Dual diode", "dual_bav70", NOT_WIRED)

# ------------------------------------------------------------------ Bridge rectifiers
BR_NOTE = "A single-phase bridge: the two AC pins take the AC input, PLUS and MINUS are the rectified DC output."
BR_PINS_SPEC = [
    pin("AC1", "AC input 1", "lead", "One of the two AC input pins (marked with a ~ on the body). Either AC pin can take either side of the AC source.", ["~"]),
    pin("AC2", "AC input 2", "lead", "The other AC input pin (~).", ["~"]),
    pin("PLUS", "DC plus (+)", "lead", "Positive rectified output. Marked + on the body.", ["+"]),
    pin("MINUS", "DC minus (-)", "lead", "Negative rectified output. Marked - on the body.", ["-"], warn=True),
]
BR_PARTS = [part("body", "Moulded body", "The plastic package that holds the four-diode bridge."),
            part("die", "Four diode junctions", "Four rectifier diodes wired as a full-wave bridge.")]

# DB107 (Diodes Inc. DB-1; pin numbers not printed on the drawing)
mk("db107", "DB107 bridge rectifier (1 A, 1000 V, DB-1)", "basic",
   "A 1 A, 1000 V glass-passivated bridge rectifier in a four-lead DB-1 package. Turns a transformer's AC into DC for small supplies.",
   '''
   """Diodes Inc. DB101-DB107 (DS21211), DB-1. Units: mm. Top view, +Y at the top of the drawing: ~ ~ on the top edge, + (left) and - (right)
   on the bottom edge. Body about 9.4 x 6.35 x 3.3 mm and lead pitch 5.15 mm (table typical M); row spacing 7.6 mm is the middle of the B range."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 9.4, 6.35, 3.3, 0, 0, 4.5, P["ic"], 0.1)
   kit.box("mark", 1.2, 0.3, 0.05, -2.575, -1.9, 7.78, P["silk"])
   kit.part_anchor("body", 0, 0, 8.6)
   kit.part_anchor("die", 0, 0, 5.5)
   for pid, x, y in (("AC1", -2.575, 3.8), ("AC2", 2.575, 3.8), ("PLUS", -2.575, -3.8), ("MINUS", 2.575, -3.8)):
       kit.box("lead_" + pid, 0.5, 0.4, 6.0, x, y, -1.5, P["tin"])
       kit.box("stub_" + pid, 0.5, 1.0, 0.4, x, y * 0.9, 5.2, P["tin"])
       kit.pin_anchor(pid, x, y, -3.2)
   kit.export()
   ''',
   BR_PINS_SPEC, BR_PARTS,
   [["Repetitive peak reverse voltage (VRRM)", "1000 V for DB107 (DB101-DB107 table, DS21211)"],
    ["Average rectified output current (I(AV))", "1.0 A at TA = 40 C, 60 Hz resistive load (table)"],
    ["Peak forward surge (IFSM)", "50 A, 8.3 ms half sine (table)"],
    ["Forward voltage drop (VF)", "1.1 V per element at 1.0 A (table)"],
    ["Reverse current (IR)", "10 uA at 25 C, 1.0 mA at 100 C (table)"],
    ["Package", "DB-1; polarity symbols marked on the body"]],
   ["The drawing shows the layout (~ ~ along one edge, + and - along the other) but prints no pin numbers: read the symbols on the body, not a pin count.",
    "The sheet says 'Not recommended for new designs, please use DF005M - DF10M'. The DB107 is still a very common stocked part.",
    "Keep + and - the right way round: a bridge feeds a capacitor, and a reversed electrolytic can burst."],
   [S("Diodes Inc. DB101 - DB107 datasheet (DS21211 Rev 5-3, PDF)", DI_DB107,
      "VRRM 1000 V (DB107), I(AV) 1.0 A, IFSM 50 A, VF 1.1 V, IR 10 uA / 1.0 mA, DB-1 outline table and ~ ~ / + - layout drawing")],
   "Body about 9.4 x 6.35 mm and lead pitch 5.15 mm from the DB-1 dimension table; lead row spacing and lead length approximate.",
   "Rectifier bridge", "bridge_db107", NOT_WIRED)

# KBP206GL (Diodes Inc., 4 A) : + ~ ~ - left to right in the front view
mk("kbp206gl", "KBP206GL bridge rectifier (4 A, 600 V, KBP)", "basic",
   "A 4 A, 600 V glass-passivated bridge rectifier in a flat four-lead KBP package (Diodes Inc. 'GL' green version of the KBP206). For supplies up to a few amps.",
   '''
   """Diodes Inc. KBP206GL-KBP210GL (DS43645), KBP package. Units: mm. Front view, leads down: + ~ ~ - from left to right.
   Body 14.5 x 3.5 x 10.4 mm, lead pitch 3.81 mm, lead length 14.5 mm (outline table mid values)."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 14.5, 3.5, 10.4, 0, 0, 0, P["ic"], 0.1)
   kit.box("mark", 5.0, 0.3, 1.0, 0, -1.75, 6.5, P["silk"])
   kit.part_anchor("body", 0, -1.8, 7.5)
   kit.part_anchor("die", 0, 0, 5.5)
   for pid, x in (("PLUS", -5.715), ("AC1", -1.905), ("AC2", 1.905), ("MINUS", 5.715)):
       kit.box("lead_" + pid, 0.8, 0.45, 14.5, x, 0, -14.5, P["tin"])
       kit.pin_anchor(pid, x, 0, -16.5)
   kit.export()
   ''',
   [BR_PINS_SPEC[2], BR_PINS_SPEC[0], BR_PINS_SPEC[1], BR_PINS_SPEC[3]], BR_PARTS,
   [["Repetitive peak reverse voltage (VRRM)", "600 V for KBP206GL (table, Diodes DS43645)"],
    ["Average rectified output current (IF(AV))", "4.0 A with heatsink, 2.0 A without, at TC = 105 C (table)"],
    ["Peak forward surge (IFSM)", "130 A at 8.3 ms, TJ = 25 C (table)"],
    ["Forward voltage (VF)", "1.1 V max at 4.0 A (table)"], ["Reverse current (IR)", "5.0 uA at 25 C, 500 uA at 125 C (table)"],
    ["Package", "KBP; polarity as marked on the body (+ ~ ~ - left to right on the drawing)"]],
   ["This is the 4 A 'GL' part of Diodes Inc., not the older 2 A KBP206 of other makers: check the rating of the bridge you actually hold.",
    "Pin order from the drawing, front view with leads down: + ~ ~ -. The + pin is on the left, next to the chamfered body corner.",
    "Without a heatsink the sheet allows only 2 A average."],
   [S("Diodes Inc. KBP206GL - KBP210GL datasheet (DS43645 Rev 3-2, PDF)", DI_KBP,
      "VRRM 600 V (KBP206GL), IF(AV) 4.0/2.0 A, IFSM 130 A, VF 1.1 V, IR 5.0/500 uA; package outline table (D 14.25-14.75, E 10.20-10.60, A 3.35-3.65, e 3.56-4.06, L 14.25-14.73); + ~ ~ - drawing")],
   "Body size and lead pitch from the KBP outline table (mid-range of the min and max columns); lead width approximate.",
   "Rectifier bridge", "bridge_kbp206gl", NOT_WIRED)

# GBU8K (Vishay 88616): - ~ ~ + in the front view, positive lead by the bevelled corner
mk("gbu8k", "GBU8K bridge rectifier (8 A, 800 V, GBU)", "basic",
   "An 8 A, 800 V glass-passivated bridge rectifier in a GBU package: a through-hole bridge with a bolt hole for a heatsink.",
   '''
   """Vishay GBU8A-GBU8M (doc 88616), case GBU. Units: mm. Front view, leads down: - ~ ~ + from left to right; the + lead is next to the
   bevelled corner. Body 22.1 wide x 18.5 tall x 3.4 thick, leads 17.8 mm long at 5.08 mm pitch (Vishay package outline, mid values)."""
   import kit
   kit.start()
   P = kit.palette()
   kit.box("body", 22.1, 3.4, 18.5, 0, 0, 0, P["ic"], 0.12)
   kit.box("mark", 8.0, 0.3, 1.2, 0, -1.7, 3.0, P["silk"])
   kit.part_anchor("body", 0, -1.8, 12.0)
   kit.part_anchor("die", 0, 0, 9.0)
   for pid, x in (("MINUS", -7.62), ("AC1", -2.54), ("AC2", 2.54), ("PLUS", 7.62)):
       kit.box("lead_" + pid, 1.1, 0.55, 17.8, x, 0, -17.8, P["tin"])
       kit.pin_anchor(pid, x, 0, -19.8)
   kit.export()
   ''',
   [BR_PINS_SPEC[3], BR_PINS_SPEC[0], BR_PINS_SPEC[1], BR_PINS_SPEC[2]], BR_PARTS,
   [["Repetitive peak reverse voltage (VRRM)", "800 V for GBU8K (table, Vishay 88616)"],
    ["Average forward output current (IF(AV))", "8.0 A at TC = 60 C on a heatsink; 3.9 A at TA = 40 C on a PCB (table)"],
    ["Peak forward surge (IFSM)", "200 A (table)"], ["Rating for fusing (I2t)", "166 A2s (table)"],
    ["Forward voltage drop (VF)", "1.0 V per diode at 8.0 A (table)"],
    ["Reverse current (IR)", "5.0 uA at 25 C, 500 uA at 125 C per diode (table)"],
    ["Package", "GBU; polarity shown on the front side of the case, positive lead by the beveled corner"]],
   ["Pin order from the drawing, front view with leads down: - ~ ~ +. The positive lead is next to the beveled corner.",
    "The 8 A rating needs a heatsink bolted to the case; on a bare PCB the sheet allows only 3.9 A.",
    "The case is rated 1500 V RMS isolation: it can be bolted to a chassis."],
   [S("Vishay GBU8A - GBU8M datasheet (doc 88616, PDF; Farnell copy)", VI_GBU,
      "VRRM 800 V (GBU8K), IF(AV) 8.0/3.9 A, IFSM 200 A, I2t 166, VF 1.0 V, IR 5.0/500 uA; GBU outline drawing and - ~ ~ + front view")],
   "Body size and lead spacing from the Vishay GBU outline drawing (mid values); the bolt hole is not modelled.",
   "Rectifier bridge", "bridge_gbu8k", NOT_WIRED)
