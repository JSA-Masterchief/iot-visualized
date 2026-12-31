"""Batch (disc2_3): BC549C, BC550C, BC556, BC558, BC559, BC560, BC337, BC337-25, 2N5551 (TO-92), MJE340 / MJE350 (TO-225, a TO-126 style case),
BS270 (TO-92 MOSFET), FQP13N06L and FQP50N06 (TO-220 MOSFETs), BCX56 / BCX56-16 (SOT-89).
Pin orders come from each datasheet's own drawing or pin list (named in sources). Geometry: TO-92 / TO-220 use the shared families;
TO-225 body from onsemi case 77-09 outline table, SOT-89 from the Nexperia 4.5 x 2.5 x 1.5 mm body statement (pad shape simplified)."""
from common import S, pin, part, emit, UNO

ONS = "https://www.onsemi.com/pdf/datasheet/"
SRC_BC550 = "https://mouser.com/datasheet/2/308/BC550C_D-1802686.pdf"
SRC_BC556 = ONS + "bc556bta-d.pdf"
SRC_BC337 = "https://www.farnell.com/datasheets/1789499.pdf"
SRC_2N5551 = ONS + "2n5551t-d.pdf"
SRC_MJE340 = ONS + "mje340-d.pdf"
SRC_MJE350 = "https://www.onsemi.com/download/data-sheet/pdf/mje350-d.pdf"
SRC_BS270 = ONS + "bs270-d.pdf"
SRC_13N06 = ONS + "fqp13n06l-d.pdf"
SRC_50N06 = ONS + "fqp50n06-d.pdf"
SRC_BCX56 = "https://store.comet.bg/download-file.php?id=15852"

TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order and ratings follow the datasheet named in sources. Body size and marking are approximate."


def W(pin_id, board_pin, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if via:
        d["via"] = via
    return d


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=[], camera=list(camera), specs=specs,
                pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=list(wiring or []))
    emit(cid, build, data, sketch_name, sketch)


def to92_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
    import kit, fam
    kit.start()
    fam.to92({pins!r}, {label!r})
    kit.export()
    '''


NPN_SKETCH = """
// Switch a load from pin D7: on for one second, off for one second.
// Wiring: base through a 1 kOhm resistor to D7; emitter to GND. The load sits between its supply and the collector.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, HIGH);
  delay(1000);
  digitalWrite(CTRL, LOW);
  delay(1000);
}
"""

PNP_SKETCH = """
// High-side switch: the emitter goes to the supply, the collector to the load.
// Pin D7 LOW pulls the base low through the resistor and turns it on; HIGH turns it off.
// Wiring: base through a 1 kOhm resistor to D7.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);
}

void loop() {
  digitalWrite(CTRL, LOW);
  delay(1000);
  digitalWrite(CTRL, HIGH);
  delay(1000);
}
"""

FET_SKETCH = """
// Switch a load with a logic-level N-channel MOSFET on pin D7: on for one second, off for one second.
// Wiring: gate through a 100 Ohm resistor to D7; source to GND. The load sits between its supply and the drain.

const int GATE_PIN = 7;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
}

void loop() {
  digitalWrite(GATE_PIN, HIGH);
  delay(1000);
  digitalWrite(GATE_PIN, LOW);
  delay(1000);
}
"""

FET_NOT_WIRED = """
// This MOSFET is NOT wired to the Uno: its on-resistance is specified at a 10 V gate drive, which an Uno pin (5 V) cannot give.
// Drive the gate from a 10 V to 12 V supply through a driver stage or gate-driver chip, then switch your load.
// The sketch only starts the serial port so the monitor stays quiet.

void setup() {
  Serial.begin(9600);
  Serial.println("Not wired to the Uno: needs a 10 V gate drive.");
}

void loop() {
  delay(5000);
}
"""

# ------------------------------------------------------------------ small-signal BJTs, TO-92, C-B-E (onsemi lists 1 Collector, 2 Base, 3 Emitter)
CBE = lambda kind: [
    pin("C", "Collector", "lead", "Pin 1. The low side of the load goes here (NPN) or the load's high side (PNP)." if kind == "npn" else "Pin 1. The load's high side goes here (PNP).", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor (1 kOhm from a 5 V pin is typical)." if kind == "npn" else "Pin 2. Pull it toward ground through a resistor to switch on.", ["pin 2"], warn=True),
    pin("E", "Emitter", "lead", "Pin 3. To GND in a low-side switch." if kind == "npn" else "Pin 3. To the positive supply in a high-side switch.", ["pin 3"]),
]
BJT_PARTS = [part("die", "Die", "Flat face toward you, legs down: pin 1 (collector) is on the left.")]
NPN_WIRING = [W("B", "D7", via="1 kOhm"), W("E", "GND_1")]
PNP_WIRING = [W("B", "D7", via="1 kOhm")]

# BC549C / BC550C (onsemi BC550C/D rev 2): low noise NPN
for cid, nm, vceo, vcbo in (("bc549c", "BC549C", 30, 30), ("bc550c", "BC550C", 45, 50)):
    mk(cid, f"{nm} low-noise NPN transistor (TO-92)", "basic",
       f"A low-noise NPN in a TO-92 case, {vceo} V and 100 mA, high gain (C grade). Made for audio preamplifier input stages. Pin order is C-B-E.",
       to92_build(f"onsemi {nm} (BC550C/D rev 2), TO-92 case 29 style 17.", ["C", "B", "E"], nm),
       CBE("npn"), BJT_PARTS,
       [["Type", "NPN low-noise, TO-92 (CASE 29, STYLE 17)"], ["Collector-emitter voltage (VCEO)", f"{vceo} V (maximum ratings)"],
        ["Collector-base voltage (VCBO)", f"{vcbo} V (maximum ratings)"], ["Emitter-base voltage (VEBO)", "5.0 V (maximum ratings)"],
        ["Collector current", "100 mA continuous (maximum ratings)"], ["Power dissipation (PD)", "625 mW at 25 C ambient (maximum ratings)"],
        ["DC current gain (hFE, C grade)", "420 min, 800 max at IC 2.0 mA, VCE 5.0 V (electrical table)"],
        ["Transition frequency (fT)", "250 MHz typical at 10 mA, 5 V (electrical table)"]],
       ["Pin order is C-B-E (1 Collector, 2 Base, 3 Emitter): the reverse of a 2N3904-style E-B-C TO-92. Check the drawing before wiring.",
        f"The {nm} is the C-grade (high gain) part: the sheet shows hFE 420-800. A plain 'BC{nm[2:5]}' without the grade letter can be a lower-gain part.",
        "Low-noise parts are for small signals: 100 mA is the limit and the noise figure is specified at tiny currents."],
       [S("onsemi BC549C / BC550C datasheet (BC550C/D Rev 2, PDF; Mouser copy)", SRC_BC550,
          f"pin drawing (COLLECTOR 1, BASE 2, EMITTER 3), VCEO {vceo} V, VCBO {vcbo} V, VEBO 5.0 V, IC 100 mA, PD 625 mW, hFE 420-800, fT 250 MHz")],
       TO92_NOTE, "Switch an LED", f"switch_{cid}", NPN_SKETCH, wiring=NPN_WIRING)

# BC556 / BC558 / BC559 / BC560 (onsemi BC556BTA/D rev 3): PNP
for cid, nm, vceo, vcbo, tag in (("bc556", "BC556", 65, 80, "high-voltage"), ("bc558", "BC558", 30, 30, "general-purpose"),
                                 ("bc559", "BC559", 30, 30, "low-noise"), ("bc560", "BC560", 45, 50, "low-noise")):
    mk(cid, f"{nm} PNP transistor (TO-92)", "basic",
       f"A {tag} PNP in a TO-92 case: -{vceo} V and -100 mA. The complement of the BC54x NPN series. Pin order is C-B-E.",
       to92_build(f"onsemi {nm} (BC556BTA/D rev 3), TO-92-3.", ["C", "B", "E"], nm),
       CBE("pnp"), BJT_PARTS,
       [["Type", "PNP epitaxial silicon, TO-92-3"], ["Collector-emitter voltage (VCEO)", f"-{vceo} V (absolute maximum ratings)"],
        ["Collector-base voltage (VCBO)", f"-{vcbo} V (absolute maximum ratings)"], ["Emitter-base voltage (VEBO)", "-5 V (absolute maximum ratings)"],
        ["Collector current (IC)", "-100 mA DC, -200 mA peak (absolute maximum ratings)"], ["Power dissipation (PD)", "500 mW (thermal characteristics)"],
        ["DC current gain (hFE)", "110 min, 800 max at IC -2 mA, VCE -5 V (A 110-220, B 200-450, C 420-800)"],
        ["Collector-emitter saturation (VCE(sat))", "-90 mV typ, -300 mV max at -10 mA / -0.5 mA (electrical table)"],
        ["Transition frequency (fT)", "150 MHz at -10 mA, -5 V (electrical table)"]],
       ["Pin order is C-B-E (1 Collector, 2 Base, 3 Emitter) in this onsemi sheet. Other makers' BC55x parts can be E-B-C: check the drawing of the one you hold.",
        "A PNP is a high-side switch: pull the base toward ground through a resistor to turn the load on; the emitter goes to the supply.",
        "The gain grade is a suffix on the part (A, B or C): the sheet covers several grades in one document."],
       [S("onsemi BC556 / BC557 / BC558 / BC559 / BC560 datasheet (BC556BTA/D Rev 3, PDF)", SRC_BC556,
          f"pin list (1 Collector, 2 Base, 3 Emitter), {nm}: VCEO -{vceo} V, VCBO -{vcbo} V, VEBO -5 V, IC -100 mA, PD 500 mW, hFE 110-800, VCE(sat), fT 150 MHz")],
       TO92_NOTE, "High-side switch", f"highside_{cid}", PNP_SKETCH, wiring=PNP_WIRING)

# BC337 and BC337-25 (onsemi BC337/D rev 8)
for cid, nm, hfe_lo, hfe_hi, note in (("bc337", "BC337", 100, 630, "any gain group"), ("bc337-25", "BC337-25", 160, 400, "gain group 25")):
    mk(cid, f"{nm} NPN transistor (TO-92, 800 mA)", "basic",
       f"A 45 V, 800 mA NPN in a TO-92 case: more current than a BC547, for LEDs, relays and small motors. Pin order is C-B-E ({note}).",
       to92_build(f"onsemi {nm} (BC337/D rev 8), TO-92 case 29 style 17.", ["C", "B", "E"], nm),
       CBE("npn"), BJT_PARTS,
       [["Type", "NPN amplifier transistor, TO-92 (CASE 29, STYLE 17)"], ["Collector-emitter voltage (VCEO)", "45 V (maximum ratings)"],
        ["Collector-base voltage (VCBO)", "50 V (maximum ratings)"], ["Emitter-base voltage (VEBO)", "5.0 V (maximum ratings)"],
        ["Collector current (IC)", "800 mA continuous (maximum ratings)"], ["Power dissipation (PD)", "625 mW at 25 C ambient (maximum ratings)"],
        ["DC current gain (hFE)", f"{hfe_lo} min, {hfe_hi} max at IC 100 mA, VCE 1.0 V; 60 min at IC 300 mA (electrical table)"],
        ["Collector-emitter saturation (VCE(sat))", "0.7 V max at IC 500 mA, IB 50 mA (electrical table)"],
        ["Base-emitter on voltage (VBE(on))", "1.2 V max at IC 300 mA, VCE 1.0 V (electrical table)"]],
       ["Pin order is C-B-E (1 Collector, 2 Base, 3 Emitter), the reverse of many small TO-92 transistors. A wrong guess can destroy it.",
        "At 500 mA the saturation voltage is up to 0.7 V and the part dissipates 0.35 W: close to its 625 mW limit when the ambient is warm.",
        "Always use a base resistor: 1 kOhm from a 5 V pin gives about 4 mA of base current."],
       [S("onsemi BC337 / BC337-25 / BC337-40 datasheet (BC337/D Rev 8, PDF; Farnell copy)", SRC_BC337,
          f"pin drawing (COLLECTOR 1, BASE 2, EMITTER 3), VCEO 45 V, VCBO 50 V, IC 800 mA, PD 625 mW, hFE {hfe_lo}-{hfe_hi}, VCE(sat) 0.7 V")],
       TO92_NOTE, "Switch an LED", f"switch_{cid.replace('-', '_')}", NPN_SKETCH, wiring=NPN_WIRING)

# 2N5551 (onsemi 2N5551T/D rev 7): E-B-C
mk("2n5551", "2N5551 NPN high-voltage transistor (TO-92)", "basic",
   "A 160 V, 600 mA NPN in a TO-92 case for high-voltage small-signal stages and gas-discharge or nixie-tube drivers. Pin order is E-B-C.",
   to92_build("onsemi 2N5551 (2N5551T/D rev 7), TO-92-3.", ["E", "B", "C"], "2N5551"),
   [pin("E", "Emitter", "lead", "Pin 1. To GND in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. The control input, through a resistor.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (emitter) is on the left.")],
   [["Type", "NPN general-purpose high-voltage, TO-92-3"], ["Collector-emitter voltage (VCEO)", "160 V (absolute maximum ratings)"],
    ["Collector-base voltage (VCBO)", "180 V (absolute maximum ratings)"], ["Emitter-base voltage (VEBO)", "6 V (absolute maximum ratings)"],
    ["Collector current (IC)", "600 mA continuous (absolute maximum ratings)"], ["Power dissipation (PD)", "625 mW (thermal characteristics)"],
    ["DC current gain (hFE)", "80 min at 1.0 mA; 80 min, 250 max at 10 mA; 30 min at 50 mA, VCE 5.0 V (electrical table)"],
    ["Collector-emitter saturation (VCE(sat))", "0.15 V max at 10 mA / 1.0 mA; 0.20 V max at 50 mA / 5.0 mA (electrical table)"],
    ["Transition frequency (fT)", "100 MHz min at 10 mA, 10 V (electrical table)"]],
   ["Pin order on this onsemi drawing is E-B-C (1 Emitter, 2 Base, 3 Collector). Some other makers' 2N5551 is also E-B-C, but the BC-series TO-92 is C-B-E.",
    "The 160 V rating applies to the collector-emitter voltage: keep the base drive a normal 0.7 V device and use a base resistor.",
    "Power limit is 625 mW: at 160 V that is only a few mA."],
   [S("onsemi 2N5551 datasheet (2N5551T/D Rev 7, PDF)", SRC_2N5551,
      "pin drawing (E, B, C along the leads), VCEO 160 V, VCBO 180 V, VEBO 6 V, IC 600 mA, PD 625 mW, hFE, VCE(sat), fT 100 MHz")],
   TO92_NOTE, "Switch an LED", "switch_2n5551", NPN_SKETCH, wiring=NPN_WIRING)

# ------------------------------------------------------------------ MJE340 / MJE350, TO-225 (TO-126 style): 1 Emitter, 2 Collector (and tab), 3 Base
def to225_build(doc, label):
    return f'''
    """{doc} Units: mm. Front view, leads down, pin 1 on the left. Body 7.6 wide x 2.7 thick x 10.85 tall and lead pitch 2.29 mm from the
    onsemi case 77-09 table (mid of min and max); lead length 15.5 mm. The tab is the collector, as pin 2."""
    import kit
    kit.start()
    P = kit.palette()
    body = kit.box("body", 7.6, 2.7, 10.85, 0, 0, 0, P["ic"], 0.12)
    kit.box("tab", 7.4, 0.3, 4.2, 0, 1.25, 6.6, P["steel"], 0.05)
    kit.text({label!r}, 0.9, 0, -1.4, 4.0, P["silk"], 0)
    kit.part_anchor("die", 0, -1.4, 7.5)
    kit.part_anchor("tab", 0, 1.45, 9.5)
    for pid, x in (("E", -2.29), ("C", 0.0), ("B", 2.29)):
        kit.box("lead_" + pid, 0.7, 0.45, 15.5, x, 0, -15.5, P["tin"])
        kit.pin_anchor(pid, x, 0, -17.5)
    kit.export()
    '''


for cid, nm, kind, src, doc_name, vcbo_txt in (("mje340", "MJE340", "NPN", SRC_MJE340, "MJE340/D Rev 15", None),
                                               ("mje350", "MJE350", "PNP", SRC_MJE350, "MJE350/D Rev 19", None)):
    npn = kind == "NPN"
    mk(cid, f"{nm} {kind} high-voltage transistor (TO-225, 300 V)", "basic",
       f"A 300 V, 500 mA {kind} in a TO-225 (TO-126 style) case with a 20 W rating on a heatsink. For line-operated linear stages. Pin order is E-C-B and the tab is the collector.",
       to225_build(f"onsemi {nm} ({doc_name}), TO-225 case 77-09 style 1.", nm),
       [pin("E", "Emitter", "lead", "Pin 1 (left, front view with leads down).", ["pin 1"]),
        pin("C", "Collector", "lead", "Pin 2 (middle) and the metal tab (pin 4). The tab is connected to the collector: keep it away from other metal.", ["pin 2", "tab"]),
        pin("B", "Base", "lead", "Pin 3 (right). The control input, through a resistor.", ["pin 3"], warn=True)],
       [part("die", "Die", "The silicon chip inside the plastic body."),
        part("tab", "Collector tab", "The metal tab at the back: it is electrically the collector (pin 4).")],
       [["Type", f"{kind} silicon plastic medium-power, TO-225 (CASE 77-09, STYLE 1)"],
        ["Collector-emitter voltage (VCEO)", "300 V (maximum ratings)"], ["Emitter-base voltage (VEB)", "3.0 V (maximum ratings)"],
        ["Collector current (IC)", "500 mA continuous (maximum ratings)"], ["Power dissipation (PD)", "20 W at TC = 25 C (maximum ratings)"],
        ["DC current gain (hFE)", "30 min, 240 max at IC 50 mA, VCE 10 V (electrical table)"],
        ["Thermal resistance junction to case (RthJC)", "6.25 C/W (thermal characteristics)"],
        ["Collector cutoff current (ICBO)", "100 uA max at VCB 300 V (electrical table)"]],
       ["Pin order is E-C-B (1 Emitter, 2 Collector, 3 Base) and the tab is the collector: not the same as the TO-220 B-C-E of a TIP31.",
        "The 20 W rating is at a case temperature of 25 C, which needs a heatsink; free-air dissipation is only about a watt.",
        f"Complement of the {'MJE350' if npn else 'MJE340'} ({'PNP' if npn else 'NPN'}): they form a matched pair for push-pull stages."],
       [S(f"onsemi {nm} datasheet ({doc_name}, PDF)", src,
          f"pin list (STYLE 1: 1 Emitter, 2 and 4 Collector, 3 Base), VCEO 300 V, VEB 3.0 V, IC 500 mA, PD 20 W, hFE 30-240, RthJC 6.25; case 77-09 outline table")],
       "Body width, height, thickness and lead pitch from the onsemi TO-225 outline table (mid of min and max); the tab hole is not modelled.",
       "Switch a load" if npn else "High-side switch", f"switch_{cid}", NPN_SKETCH if npn else PNP_SKETCH,
       wiring=NPN_WIRING if npn else PNP_WIRING)

# ------------------------------------------------------------------ BS270 (onsemi BS270/D rev 4): D G S, TO-92
mk("bs270", "BS270 N-channel MOSFET (TO-92, 60 V, 400 mA)", "basic",
   "A small N-channel MOSFET in a TO-92 case, 60 V and 400 mA, with an on-resistance specified at a 4.5 V gate: usable straight from a 5 V pin. Pin order is D-G-S.",
   to92_build("onsemi BS270 (BS270/D rev 4), TO-92 case 135AR / 135AN.", ["D", "G", "S"], "BS270"),
   [pin("D", "Drain", "lead", "Pin 1. The low side of the load goes here.", ["pin 1"]),
    pin("G", "Gate", "lead", "Pin 2. The control input, through a small series resistor.", ["pin 2"], warn=True),
    pin("S", "Source", "lead", "Pin 3. To GND in a low-side switch.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 (drain) is on the left.")],
   [["Type", "N-channel enhancement-mode MOSFET, TO-92"], ["Drain-source voltage (VDSS)", "60 V (absolute maximum ratings)"],
    ["Gate-source voltage (VGSS)", "+/-20 V continuous (absolute maximum ratings)"],
    ["Drain current (ID)", "400 mA continuous, 2000 mA pulsed (absolute maximum ratings)"],
    ["Power dissipation (PD)", "625 mW (absolute maximum ratings)"],
    ["Gate threshold voltage (VGS(th))", "1 V min, 2.1 V typ, 2.5 V max at ID 250 uA (electrical table)"],
    ["On-resistance (RDS(on))", "2 Ohm max at VGS 10 V, ID 500 mA; 3 Ohm max at VGS 4.5 V, ID 75 mA (electrical table)"]],
   ["Pin order is D-G-S (1 Drain, 2 Gate, 3 Source), unlike a BJT. The onsemi sheet draws D, G, S along the leads.",
    "onsemi marks this part 'last shipments' (end of life): the 2N7000 or BS170 are the usual alternatives, but their pin order is different (check each drawing).",
    "At 5 V the on-resistance is spec'd only at 75 mA; for 400 mA loads drive the gate from 10 V."],
   [S("onsemi BS270 datasheet (BS270/D Rev 4, PDF)", SRC_BS270,
      "pin drawing (D, G, S), VDSS 60 V, VGSS +/-20 V, ID 400 mA / 2000 mA pulsed, PD 625 mW, VGS(th) 1-2.5 V, RDS(on) 2 Ohm at 10 V / 3 Ohm at 4.5 V")],
   TO92_NOTE, "Switch a load", "switch_bs270", FET_SKETCH, wiring=[W("G", "D7", via="100 Ohm"), W("S", "GND_1")])

# ------------------------------------------------------------------ FQP13N06L / FQP50N06: TO-220 G D S
for cid, nm, src, doc, vdss, idc, pd, rds_txt, vth_txt, logic in (
    ("fqp13n06l", "FQP13N06L", SRC_13N06, "FQP13N06L Rev C1", 60, "13.6", 45,
     "0.088 Ohm typ, 0.110 Ohm max at VGS 10 V, ID 6.8 A; 0.11 Ohm typ, 0.14 Ohm max at VGS 5 V (electrical table)",
     "1.0 V min, 2.5 V max at ID 250 uA (electrical table)", True),
    ("fqp50n06", "FQP50N06", SRC_50N06, "FQP50N06 Rev A2", 60, "50", 120,
     "0.018 Ohm typ, 0.022 Ohm max at VGS 10 V, ID 25 A (electrical table)", "2.0 V min, 4.0 V max at ID 250 uA (electrical table)", False)):
    mk(cid, f"{nm} N-channel MOSFET (TO-220, 60 V, {idc} A)", "basic",
       f"A 60 V, {idc} A N-channel QFET power MOSFET in a TO-220 case. " + ("Logic-level: fully on from a 5 V gate. " if logic else "Standard gate: needs about 10 V of gate drive. ") + "Pin order is G-D-S and the tab is the drain.",
       f'''
       """onsemi / Fairchild {nm} ({doc}), TO-220. Units: mm. Pins left to right G D S (front view, leads down); the metal tab is the drain."""
       import kit, fam
       kit.start()
       fam.to220(["G", "D", "S"], {nm!r})
       kit.export()
       ''',
       [pin("G", "Gate", "lead", "Pin 1 (left, front view with leads down). The control input; use a small series resistor.", ["pin 1"], warn=True),
        pin("D", "Drain", "lead", "Pin 2 (middle) and the metal tab. The tab is connected to the drain.", ["pin 2", "tab"]),
        pin("S", "Source", "lead", "Pin 3 (right). To GND in a low-side switch.", ["pin 3"])],
       [part("die", "Die", "The silicon chip inside the plastic body."), part("tab", "Drain tab", "The metal tab is electrically the drain.")],
       [["Type", f"N-channel QFET MOSFET, TO-220 ({'logic level' if logic else 'standard gate'})"],
        ["Drain-source voltage (VDSS)", f"{vdss} V (absolute maximum ratings)"],
        ["Drain current (ID)", f"{idc} A continuous at TC 25 C (absolute maximum ratings)"],
        ["Gate-source voltage (VGSS)", "+/-20 V (absolute maximum ratings)" if logic else "+/-25 V (absolute maximum ratings)"],
        ["Power dissipation (PD)", f"{pd} W at TC 25 C (absolute maximum ratings)"],
        ["Gate threshold voltage (VGS(th))", vth_txt], ["On-resistance (RDS(on))", rds_txt]],
       ["Pin order is G-D-S (1 Gate, 2 Drain, 3 Source). The drain is also the tab, so the tab is live when the load is on.",
        ("This is a logic-level part: RDS(on) is specified at 5 V, so an Uno pin can drive it, but add a gate resistor." if logic else
         "This is NOT a logic-level part: RDS(on) is only specified at 10 V and the threshold is up to 4 V, so a 5 V pin gives a high on-resistance. Use a gate driver or 10 V."),
        "Always tie the gate to a defined level (a pull-down of 10 kOhm) so the load does not switch on while the pin floats."],
       [S(f"onsemi / Fairchild {nm} datasheet ({doc}, PDF)", src,
          f"package drawing (G D S), VDSS {vdss} V, ID {idc} A, PD {pd} W, VGS(th), RDS(on); TO-220")],
       "TO-220 body and lead pitch from the shared TO-220 family (KiCad TO-220-3_Vertical dimensions, 2.54 mm pitch); the tab hole is modelled.",
       "Switch a load", f"switch_{cid}", FET_SKETCH if logic else FET_NOT_WIRED,
       wiring=[W("G", "D7", via="100 Ohm"), W("S", "GND_1")] if logic else [])

# ------------------------------------------------------------------ BCX56 (Nexperia, SOT89): 1 E, 2 C (and tab), 3 B
def sot89_build(label):
    return f'''
    """Nexperia BCX56 series (Rev 13), SOT89 (SC-62). Units: mm. Body 4.5 x 2.5 x 1.5 mm and 1.5 mm lead pitch (ordering table);
    the drawing shows pins 3, 2, 1 left to right; the middle lead is the collector and joins the tab at the top. Pad shape simplified."""
    import kit
    kit.start()
    P = kit.palette()
    kit.box("body", 4.5, 2.5, 1.5, 0, 0.3, 0.2, P["ic"], 0.1)
    kit.box("tab", 1.8, 0.9, 0.25, 0, 1.85, 0.2, P["tin"])
    kit.text({label!r}, 0.6, 0, 0.3, 1.72, P["silk"], 0)
    kit.part_anchor("die", 0, 0.3, 2.4)
    kit.part_anchor("tab", 0, 2.0, 0.9)
    for pid, x in (("B", -1.5), ("C", 0.0), ("E", 1.5)):
        kit.box("lead_" + pid, 0.5 if pid != "C" else 0.9, 1.5, 0.2, x, -2.2, 0.0, P["tin"])
        kit.pin_anchor(pid, x, -2.8, 0.4)
    kit.export()
    '''


for cid, nm, hfe_txt, mark in (("bcx56", "BCX56", "63 min, 250 max at VCE 2 V, IC 150 mA", "BH"),
                               ("bcx56-16", "BCX56-16", "100 min, 250 max at VCE 2 V, IC 150 mA", "BL")):
    mk(cid, f"{nm} NPN medium-power transistor (SOT-89, 80 V, 1 A)", "basic",
       f"An 80 V, 1 A NPN medium-power transistor in a SOT-89 surface-mount package. For low-side switches, MOSFET drivers and linear regulators. Pin order is E-C-B; the middle lead and the tab are the collector.",
       sot89_build(mark),
       [pin("E", "Emitter", "lead", "Pin 1 (right in the sheet drawing, which is the underside view with pins 3 2 1 left to right). To GND in a low-side switch.", ["pin 1"]),
        pin("C", "Collector", "lead", "Pin 2 (the wide middle lead) and the metal tab. The tab is the collector.", ["pin 2", "tab"]),
        pin("B", "Base", "lead", "Pin 3. The control input, through a resistor.", ["pin 3"], warn=True)],
       [part("die", "Die", "The NPN chip in the SOT-89 body."), part("tab", "Collector tab", "The tab is connected to the collector and soldered to a copper pad that heatsinks the part.")],
       [["Type", "NPN medium power, SOT89 (SC-62)"], ["Collector-emitter voltage (VCEO)", "80 V (limiting values)"],
        ["Collector-base voltage (VCBO)", "100 V (limiting values)"], ["Emitter-base voltage (VEBO)", "5 V (limiting values)"],
        ["Collector current (IC)", "1 A continuous, 2 A peak at tp 1 ms (limiting values)"], ["Base current (IB)", "0.3 A (limiting values)"],
        ["Total power dissipation (Ptot)", "0.50 W, 0.95 W or 1.35 W depending on the PCB mounting conditions at Tamb 25 C (limiting values)"],
        ["DC current gain (hFE)", hfe_txt + " (characteristics)"], ["Collector-emitter saturation (VCEsat)", "0.5 V max at IC 500 mA, IB 50 mA"],
        ["Marking code", f"{mark} (marking table)"]],
       ["Pin order is E-C-B (1 Emitter, 2 Collector, 3 Base). The tab is the collector: solder it to a copper pad that can take the heat.",
        "Power depends heavily on the board: the sheet gives 0.5 W on a minimum footprint and up to 1.35 W on a larger copper area.",
        "The gain grade (-10 or -16) changes hFE: the plain BCX56 covers the whole 63 to 250 range."],
       [S("Nexperia BCX56 series datasheet (Rev 13, 25 October 2023, PDF; comet.bg copy)", SRC_BCX56,
          f"pin table (1 E, 2 C, 3 B), VCEO 80 V, IC 1 A, ICM 2 A, Ptot, hFE, VCEsat 0.5 V, marking {mark}, SOT89 4.5 x 2.5 x 1.5 mm body")],
       "Body size and lead pitch from the Nexperia ordering table (4.5 x 2.5 x 1.5 mm, 1.5 mm pitch); the pad shape and tab are simplified.",
       "Switch an LED", f"switch_{cid.replace('-', '_')}", NPN_SKETCH, wiring=NPN_WIRING)
