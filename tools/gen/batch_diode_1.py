"""Batch (diode_1): rectifiers, ultrafast and Schottky diodes, zeners, SOT-23 diode pairs, 1N914 and Kingbright LEDs.
Every rating and pin order comes from the datasheet named in the part's sources (text table or drawing read by eye).
Geometry: DO-41 / DO-201AD body sizes from the Vishay and onsemi drawings; lead spacing and LED lens shape are approximate
(the sheets give none or only a lead spacing for LEDs). Pin letters follow each datasheet's own pin names."""
from common import S, pin, part, emit, UNO

VI_1N4001 = "https://www.vishay.com/docs/88503/1n4001.pdf"
VI_1N5400 = "https://www.vishay.com/docs/88516/1n5400.pdf"
VI_UF = "https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2607/UF4001%20thru%20UF4007.pdf"
VI_ZEN = "https://www.vishay.com/docs/85816/1n4728a.pdf"
ON_1N5817 = "https://www.onsemi.com/download/data-sheet/pdf/1n5817-d.pdf"
ON_1N5820 = "https://www.onsemi.com/download/data-sheet/pdf/1n5820-d.pdf"
ON_1N914 = "https://www.onsemi.com/download/data-sheet/pdf/1n914-d.pdf"
ON_BAV99 = "https://www.onsemi.com/download/data-sheet/pdf/bav99lt1-d.pdf"
DI_BAT54 = "https://www.diodes.com/assets/Datasheets/ds11005.pdf"
KB = "https://www.kingbrightusa.com/images/catalog/SPEC/"

DO41_BODY = (5.2, 1.35)     # DO-41 (Vishay 88503 outline: 5.2 mm long, 2.7 mm dia)
DO201_BODY = (9.5, 2.65)    # DO-201AD (Vishay 88516 outline: 9.5 mm long, 5.3 mm dia)
ZEN_BODY = (4.1, 1.3)       # DO-41 glass zener (Vishay 85816 outline: 4.1 max long, 2.6 max dia)


def cathode_band_axial(doc, body, band_w, colour, band_colour):
    L, R = body
    return f'''
    """{doc} Units: mm. Body from the datasheet outline. Lead spacing (10.16 mm) and lead diameter are approximate."""
    import kit
    kit.start()
    P = kit.palette()
    Z = 1.8
    kit.axial("body", {L}, {R}, 10.16, Z, kit.mat("body", {colour}, 0, .45), P["tin"], 0.43)
    kit.band("band", {L / 2 - band_w}, {R + 0.02}, {band_w}, Z, kit.mat("band", {band_colour}, 0.3, .45))
    kit.part_anchor("band", {L / 2 - band_w}, 0, Z + 2.2)
    kit.part_anchor("die", -0.6, 0, Z + 2.2)
    kit.pin_anchor("A", -5.08, 0, -10.0)
    kit.pin_anchor("K", 5.08, 0, -10.0)
    kit.export()
    '''


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=[], camera=list(camera), specs=specs,
                pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=list(wiring or []))
    emit(cid, build, data, sketch_name, sketch)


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

ZENER_READ = """
// Read a zener's breakdown voltage on A0.
// Wiring: 5V -> 1 kOhm -> zener cathode (band) and A0; zener anode -> GND.
// The reading is only roughly the nominal VZ: at 1 kOhm from 5 V the zener carries about 3 mA to 4 mA,
// which is below the sheet's test current, so the knee is soft.

const float VZ_NOMINAL = 0.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("node volts: ");
  Serial.println(v, 2);
  delay(500);
}
"""

LED_READ = """
// Blink an LED on D9 through its series resistor: on for half a second, off for half a second.
// Wiring: D9 -> 220 Ohm -> LED anode (A); LED cathode (K) -> GND.
// Keep the forward current at 20 mA or less (the sheet's DC rating is 25 to 30 mA).

const int LED_PIN = 9;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}
"""

# ------------------------------------------------------------------ 1N4002..1N4006 (DO-41, Vishay 88503)
RECT_41 = [
    ("1n4002", "1N4002 rectifier diode (1 A, 100 V)", 100),
    ("1n4003", "1N4003 rectifier diode (1 A, 200 V)", 200),
    ("1n4004", "1N4004 rectifier diode (1 A, 400 V)", 400),
    ("1n4005", "1N4005 rectifier diode (1 A, 600 V)", 600),
    ("1n4006", "1N4006 rectifier diode (1 A, 800 V)", 800),
]
for cid, name, vrrm in RECT_41:
    mk(cid, name, "basic",
       f"A {vrrm} V, 1 A general-purpose rectifier in a DO-41 glass-passivated body. Used in mains-frequency supplies and as a flyback diode.",
       cathode_band_axial(f"Vishay 1N4001-1N4007 (doc 88503), DO-41.", DO41_BODY, 1.9, (0.03, 0.03, 0.03), (0.9, 0.9, 0.9)),
       [pin("A", "Anode", "anode", "The end without the band. Current flows from here to the cathode.", ["no band"]),
        pin("K", "Cathode", "cathode", "The end with the band. The band marks the cathode.", ["band"])],
       [part("band", "Cathode band", "Marks the cathode end."), part("die", "Silicon junction", "A single rectifying junction.")],
       [["Repetitive peak reverse voltage (VRRM)", f"{vrrm} V (table, Vishay 88503)"],
        ["Average forward current (IF(AV))", "1.0 A at 75 C lead temperature, 0.375 in leads (table)"],
        ["Peak forward surge (IFSM)", "30 A, 8.3 ms half sine (table)"],
        ["Forward voltage (VF)", "1.1 V max at 1.0 A (table)"], ["Reverse current (IR)", "5.0 uA max at 25 C (table)"],
        ["Package", "DO-41 (DO-204AL)"]],
       ["This is a slow rectifier (not a fast one): fine for 50/60 Hz, not for a switching converter above a few kHz.",
        "Band is the cathode. A reversed diode in a supply can short the source or smoke.",
        "Pick the voltage by the reverse peak you expect, with margin. The 1N4001-1N4007 family differs only in VRRM."],
       [S("Vishay 1N4001 - 1N4007 datasheet (doc 88503, PDF)", VI_1N4001,
          f"VRRM {vrrm} V, IF(AV) 1.0 A, IFSM 30 A, VF 1.1 V, IR 5 uA, DO-41 outline 5.2 x 2.7 mm, cathode band")],
       "Body size from the Vishay DO-41 outline; lead spacing and lead diameter are approximate (not in the datasheet).",
       "Flyback diode", f"flyback_{cid}", NOT_WIRED)

# ------------------------------------------------------------------ 1N5400..1N5407 (DO-201AD, Vishay 88516)
RECT_201 = [("1n5400", 50), ("1n5401", 100), ("1n5402", 200), ("1n5403", 300), ("1n5404", 400), ("1n5405", 500),
            ("1n5406", 600), ("1n5407", 800)]
for cid, vrrm in RECT_201:
    mk(cid, f"{cid.upper().replace('N', 'N', 1)} rectifier diode (3 A, {vrrm} V)", "basic",
       f"A {vrrm} V, 3 A rectifier in a DO-201AD body: a bigger general-purpose diode for mains-frequency supplies and flyback duty.",
       cathode_band_axial("Vishay 1N5400-1N5408 (doc 88516), DO-201AD.", DO201_BODY, 3.2, (0.03, 0.03, 0.03), (0.9, 0.9, 0.9)),
       [pin("A", "Anode", "anode", "The end without the band.", ["no band"]),
        pin("K", "Cathode", "cathode", "The end with the band. The band marks the cathode.", ["band"])],
       [part("band", "Cathode band", "Marks the cathode end."), part("die", "Silicon junction", "A single rectifying junction.")],
       [["Repetitive peak reverse voltage (VRRM)", f"{vrrm} V (table, Vishay 88516)"],
        ["Average forward current (IF(AV))", "3.0 A at 105 C lead temperature, 0.5 in leads (table)"],
        ["Peak forward surge (IFSM)", "200 A, 8.3 ms half sine (table)"],
        ["Forward voltage (VF)", "1.2 V max at 3.0 A (table)"], ["Reverse current (IR)", "5.0 uA max at 25 C (table)"],
        ["Package", "DO-201AD"]],
       ["Slow rectifier: fine for 50/60 Hz and flyback, not for a switching supply.",
        "The big body gets warm at full current: give it a little space from plastic parts.",
        "Band is the cathode. Reversed polarity puts the full supply across the diode in reverse."],
       [S("Vishay 1N5400 - 1N5408 datasheet (doc 88516, PDF)", VI_1N5400,
          f"VRRM {vrrm} V, IF(AV) 3.0 A, IFSM 200 A, VF 1.2 V at 3 A, IR 5 uA, DO-201AD outline 9.5 x 5.3 mm")],
       "Body size from the Vishay DO-201AD outline (9.5 x 5.3 mm); lead spacing and lead diameter are approximate.",
       "Flyback diode", f"flyback_{cid}", NOT_WIRED)

# ------------------------------------------------------------------ UF4001..UF4007 (DO-41, Vishay 88755)
UF = [("uf4001", 50, 1.0, 50), ("uf4002", 100, 1.0, 50), ("uf4003", 200, 1.0, 50), ("uf4004", 400, 1.0, 50),
      ("uf4005", 600, 1.7, 75), ("uf4006", 800, 1.7, 75), ("uf4007", 1000, 1.7, 75)]
for cid, vrrm, vf, trr in UF:
    mk(cid, f"{cid.upper()} ultrafast rectifier (1 A, {vrrm} V)", "basic",
       f"A {vrrm} V, 1 A ultrafast rectifier in a DO-41 body (reverse recovery about {trr} ns). For switching power supplies and inverters.",
       cathode_band_axial("Vishay UF4001-UF4007 (doc 88755), DO-41.", DO41_BODY, 1.9, (0.03, 0.03, 0.03), (0.9, 0.9, 0.9)),
       [pin("A", "Anode", "anode", "The end without the band.", ["no band"]),
        pin("K", "Cathode", "cathode", "The end with the band. The band marks the cathode.", ["band"])],
       [part("band", "Cathode band", "Marks the cathode end."), part("die", "Silicon junction", "A fast-recovery junction.")],
       [["Repetitive peak reverse voltage (VRRM)", f"{vrrm} V (table, Vishay 88755)"],
        ["Average forward current (IF(AV))", "1.0 A at 55 C, 0.375 in leads (table)"],
        ["Peak forward surge (IFSM)", "30 A, 8.3 ms half sine (table)"],
        ["Forward voltage (VF)", f"{vf} V at 1.0 A (table: 1.0 V for UF4001-4004, 1.7 V for UF4005-4007)"],
        ["Reverse recovery time (trr)", f"{trr} ns, IF 0.5 A, IR 1.0 A (table: 50 ns for UF4001-4004, 75 ns for UF4005-4007)"],
        ["Package", "DO-41 (DO-204AL)"]],
       ["Ultrafast means a short reverse recovery, which matters in a switching supply. A slow 1N400x in the same place will run hot.",
        "The forward drop is higher than a Schottky (1.0 to 1.7 V vs about 0.4 V).",
        "Band is the cathode. The datasheet's trr test is at 0.5 A forward and 1.0 A reverse."],
       [S("Vishay UF4001 - UF4007 datasheet (doc 88755, PDF; mirror)", VI_UF,
          f"VRRM {vrrm} V, IF(AV) 1.0 A, IFSM 30 A, VF {vf} V, trr {trr} ns, DO-204AL (DO-41) case, cathode band")],
       "Body size from the DO-41 outline on the rectifier sheet; lead spacing approximate.",
       "Flyback diode", f"flyback_{cid}", NOT_WIRED)

# ------------------------------------------------------------------ Zeners, DO-41 (Vishay 85816 table)
ZEN = [  # id, VZ nominal, IZT mA, ZZT ohm, IR uA, VR V, IZM mA
    ("1n4729a", 3.6, 69, 10, 100, 1, 252), ("1n4730a", 3.9, 64, 9, 50, 1, 234), ("1n4731a", 4.3, 58, 9, 10, 1, 217),
    ("1n4735a", 6.2, 41, 2, 10, 3, 146), ("1n4737a", 7.5, 34, 4, 10, 5, 121), ("1n4738a", 8.2, 31, 4.5, 10, 6, 110),
    ("1n4739a", 9.1, 28, 5, 10, 7, 100), ("1n4741a", 11, 23, 8, 5, 8.4, 83), ("1n4743a", 13, 19, 10, 5, 9.9, 69),
    ("1n4745a", 16, 15.5, 16, 5, 12.2, 57), ("1n4747a", 20, 12.5, 22, 5, 15.2, 45), ("1n4748a", 22, 11.5, 23, 5, 16.7, 41),
    ("1n4749a", 24, 10.5, 25, 5, 18.2, 38), ("1n4751a", 30, 8.5, 40, 5, 22.8, 30), ("1n4752a", 33, 7.5, 45, 5, 25.1, 27),
    ("1n4753a", 36, 7, 50, 5, 27.4, 25), ("1n4754a", 39, 6.5, 60, 5, 29.7, 23), ("1n4755a", 43, 6, 70, 5, 32.7, 22),
    ("1n4756a", 47, 5.5, 80, 5, 35.8, 19), ("1n4757a", 51, 5, 95, 5, 38.8, 18), ("1n4758a", 56, 4.5, 110, 5, 42.6, 16),
    ("1n4759a", 62, 4, 125, 5, 47.1, 14), ("1n4760a", 68, 3.7, 150, 5, 51.7, 13), ("1n4761a", 75, 3.3, 175, 5, 56, 12),
]
for cid, vz, izt, zzt, ir, vr, izm in ZEN:
    label = cid.upper()[:-1] + "A"
    readable = vz <= 4.5
    sketch = ZENER_READ.replace("0.0;", f"{vz};") if readable else NOT_WIRED
    mk(cid, f"{label} {vz:g} V zener diode", "basic",
       f"A {vz:g} V zener in a DO-41 glass case (1.3 W family). Holds a fixed voltage in reverse breakdown when a series resistor limits the current.",
       cathode_band_axial("Vishay 1N4728A-1N4761A (doc 85816), DO-41 glass zener.", ZEN_BODY, 1.6, (0.02, 0.02, 0.025), (0.8, 0.8, 0.8)),
       [pin("A", "Anode", "anode", "The end without the band. Connect it to the lower voltage (ground side).", ["no band"]),
        pin("K", "Cathode", "cathode", "The end with the band. It is the end that is held at the zener voltage.", ["band"])],
       [part("band", "Cathode band", "Marks the cathode end."),
        part("die", "Zener junction", "A reverse-breakdown junction that holds about %g V." % vz)],
       [["Nominal zener voltage (VZ)", f"{vz:g} V, 5 % tolerance (table, 'A' suffix)"],
        ["Test current (IZT)", f"{izt:g} mA (table)"],
        ["Zener impedance (ZZT)", f"{zzt:g} Ohm at IZT (table)"],
        ["Reverse leakage (IR)", f"{ir} uA at {vr:g} V (table)"],
        ["Maximum zener current (IZM)", f"{izm} mA (table)"],
        ["Package / power", "DO-41, 1.3 W (Vishay Ptot rating)"]],
       ["Always use a series resistor. Without it the zener takes whatever current the supply can give and overheats.",
        f"The sheet's test current is {izt:g} mA; at a few mA the zener is in its soft knee and VZ is only approximate.",
        "Band is the cathode. Reversed, the zener acts like an ordinary diode forward-biased at about 0.7 V."],
       [S("Vishay 1N4728A - 1N4761A datasheet (doc 85816, PDF)", VI_ZEN,
          f"VZ {vz:g} V nominal, IZT {izt:g} mA, ZZT {zzt:g} Ohm, IR {ir} uA at {vr:g} V, IZM {izm} mA; DO-41 outline 4.1 x 2.6 mm")],
       "Body size from the Vishay DO-41 zener outline (4.1 mm long, 2.6 mm dia); lead spacing approximate.",
       "Zener reference", f"zener_{cid}", sketch,
       wiring=[])

# ------------------------------------------------------------------ 1N5818 (1 A Schottky, onsemi 1N5817/D, DO-41)
mk("1n5818", "1N5818 Schottky rectifier (1 A, 30 V)", "basic",
   "A 1 A, 30 V Schottky rectifier in an axial glass-epoxy body. Low forward drop for a battery or solar blocking diode.",
   cathode_band_axial("onsemi 1N5817-1N5819 (1N5817/D), CASE 59 (DO-41).", DO41_BODY, 1.9, (0.03, 0.03, 0.03), (0.9, 0.9, 0.9)),
   [pin("A", "Anode", "anode", "The end without the band.", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. The band marks the cathode.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."), part("die", "Schottky junction", "A metal-to-silicon barrier: low forward drop, more leakage than a PN diode.")],
   [["Repetitive peak reverse voltage (VRRM)", "30 V (table)"], ["Average forward current (IO)", "1.0 A (table)"],
    ["Peak surge (IFSM)", "25 A, one cycle (table)"],
    ["Forward voltage (vF)", "0.33 V at 0.1 A, 0.55 V at 1.0 A, 0.875 V at 3.0 A (table, 1N5818 column)"],
    ["Reverse current (IR)", "1.0 mA at 25 C, 10 mA at 100 C (table, rated DC voltage)"], ["Case", "CASE 59 (DO-41)"]],
   ["Schottky: low forward drop but high leakage when hot. At 100 C the reverse current is ten times the 25 C value.",
    "Keep the junction at or below 125 C (datasheet maximum operating junction).",
    "Band is the cathode. Reversed in a battery circuit it shorts the battery through the diode."],
   [S("onsemi 1N5817/D (1N5817, 1N5818, 1N5819) datasheet (PDF)", ON_1N5817,
      "VRRM 30 V, IO 1.0 A, IFSM 25 A, vF 0.55 V at 1 A, IR 1.0 mA at 25 C, CASE 59, cathode band")],
   "Body size from the DO-41 outline (CASE 59); lead spacing approximate.",
   "Schottky blocking diode", "schottky_1n5818", NOT_WIRED)

# ------------------------------------------------------------------ 1N5821 (3 A Schottky, onsemi 1N5820/D, DO-201AD)
mk("1n5821", "1N5821 Schottky rectifier (3 A, 30 V)", "basic",
   "A 3 A, 30 V Schottky rectifier in a DO-201AD body. The middle of the 1N5820-1N5822 family: a low-drop diode for a 3 A supply or a battery blocking diode.",
   cathode_band_axial("onsemi 1N5820-1N5822 (1N5820/D), CASE 267 (DO-201AD).", DO201_BODY, 3.2, (0.03, 0.03, 0.03), (0.9, 0.9, 0.9)),
   [pin("A", "Anode", "anode", "The end without the band.", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the band. The band marks the cathode.", ["band"])],
   [part("band", "Cathode band", "Marks the cathode end."), part("die", "Schottky junction", "A metal-to-silicon barrier with a low forward drop.")],
   [["Repetitive peak reverse voltage (VRRM)", "30 V (table)"], ["Average forward current (IO)", "3.0 A (table)"],
    ["Peak surge (IFSM)", "80 A, one cycle (table)"],
    ["Forward voltage (vF)", "0.38 V at 1.0 A, 0.50 V at 3.0 A, 0.90 V at 9.4 A (table, 1N5821 column)"],
    ["Reverse current (IR)", "2.0 mA at 25 C, 20 mA at 100 C (table, rated DC voltage)"], ["Case", "CASE 267 (DO-201AD)"]],
   ["Schottky: low drop at 3 A, but leakage rises steeply with temperature. Give it a heatsink or a derated current at high ambient.",
    "Reversed in a battery circuit it shorts the battery through the diode.",
    "Band is the cathode, as on all the 1N582x diodes."],
   [S("onsemi 1N5820/D (1N5820, 1N5821, 1N5822) datasheet (PDF)", ON_1N5820,
      "VRRM 30 V, IO 3.0 A, IFSM 80 A, vF 0.50 V at 3 A, IR 2.0 mA at 25 C, CASE 267, cathode band")],
   "Body size from the DO-201AD outline (CASE 267); lead spacing approximate.",
   "Schottky blocking diode", "schottky_1n5821", NOT_WIRED)

# ------------------------------------------------------------------ 1N914 (DO-35 glass, onsemi 1N914/D)
mk("1n914", "1N914 small-signal diode (100 V, 200 mA)", "basic",
   "A small glass signal diode, the classic 1N914: fast, 100 V reverse, 200 mA average. For logic clamps, switching and small rectifiers.",
   f'''
   """onsemi 1N914 small-signal diode, DO-35 glass body (DO-204AH). Units: mm. Body about 4 x 2 mm, lead spacing 10 mm:
   outline approximate (the sheet gives the package code, not the drawing)."""
   import kit
   kit.start()
   P = kit.palette()
   Z = 1.2
   kit.axial("body", 4.0, 1.0, 10.0, Z, kit.mat("body", (0.85, 0.88, 0.9), 0, .2), P["tin"], 0.25)
   kit.band("band", 1.6, 1.02, 0.6, Z, kit.mat("band", (0.02, 0.02, 0.02), 0.3, .45))
   kit.part_anchor("band", 1.6, 0, Z + 1.6)
   kit.part_anchor("die", -0.4, 0, Z + 1.6)
   kit.pin_anchor("A", -5.0, 0, -6.0)
   kit.pin_anchor("K", 5.0, 0, -6.0)
   kit.export()
   ''',
   [pin("A", "Anode", "anode", "The end without the black band.", ["no band"]),
    pin("K", "Cathode", "cathode", "The end with the black band.", ["band"])],
   [part("band", "Cathode band", "Black band marks the cathode."), part("die", "Silicon junction", "A small-signal PN junction.")],
   [["Maximum repetitive reverse voltage (VRRM)", "100 V (absolute maximum table)"], ["Average rectified current (IO)", "200 mA (table)"],
    ["DC forward current (IF)", "300 mA (table)"], ["Surge (IFSM)", "1.0 A (table)"],
    ["Forward voltage (VF)", "1.0 V max at 10 mA (electrical table, 914/916/4148 row)"], ["Power dissipation", "500 mW (table)"]],
   ["This is a signal diode, not a rectifier. Do not use it on mains or for a supply: 200 mA is its limit.",
    "A 1N914 and a 1N4148 are close relatives: check the datasheet of the one you bought.",
    "Band is the cathode."],
   [S("onsemi 1N914/D (1N914, 1N916, 1N4148) datasheet (PDF)", ON_1N914,
      "VRRM 100 V, IO 200 mA, IF 300 mA, IFSM 1.0 A, VF 1.0 V at 10 mA, PD 500 mW, DO-204AH (DO-35), cathode band")],
   "Glass body size approximate (DO-35); the sheet gives the package code only.",
   "Signal diode", "signal_1n914", NOT_WIRED)

# ------------------------------------------------------------------ SS14 is left for a later batch: its table needs a render.

# ------------------------------------------------------------------ BAT54 family (SOT-23, Diodes DS11005)
def sot23_build(doc, pins_xy, body=(2.0, 2.6)):
    return f'''
    """{doc} Units: mm. SOT-23 body and pad positions are simplified: outline from the Diodes DS11005 drawing
    (body about 2.9 x 2.4 mm, pins 1 and 2 at the bottom, pin 3 at the top centre). Pad spacing is approximate."""
    import kit
    kit.start()
    P = kit.palette()
    kit.box("body", {body[0]}, {body[1]}, 1.0, 0, 0, 0.4, kit.mat("body", (0.05, 0.05, 0.06), 0, .45), 0.1)
    kit.box("mark", 0.8, 0.5, 0.05, -0.3, 0.4, 1.42, kit.mat("mark", (0.9, 0.9, 0.9), 0, .4))
    kit.part_anchor("die", 0, 0, 1.9)
    for pid, x, y in {pins_xy!r}:
        kit.box("lead_" + pid, 0.5, 0.6, 0.2, x, y, 0.1, P["tin"], 0.05)
        kit.pin_anchor(pid, x, y, -0.5)
    kit.export()
    '''


SOT_PINS = [("P1", -0.95, -1.1), ("P2", 0.95, -1.1), ("P3", 0.0, 1.1)]
BAT_VARIANTS = [
    ("bat54", "BAT54", "single Schottky diode",
     [pin("P1", "Anode", "anode", "Pin 1 (bottom left). The anode of the single diode.", ["pin 1"]),
      pin("P2", "No connection", "nc", "Pin 2 (bottom right). Not connected inside the package.", ["pin 2"]),
      pin("P3", "Cathode", "cathode", "Pin 3 (top). The cathode of the single diode.", ["pin 3"])],
     "Single Schottky diode in SOT-23. Pin 2 has no internal connection. Pin 3 is the cathode.",
     ["Pin 2 is NOT connected. Do not rely on it for a signal path: it is a spare pad.",
      "Pin 3 is the cathode and the top pad: a reversed part reverses the whole circuit.",
      "Low forward drop (0.8 V max in the product summary) but a low reverse rating (30 V) and small current (200 mA)."],
     "Diode in a logic clamp"),
    ("bat54a", "BAT54A", "common-anode Schottky pair",
     [pin("P1", "Cathode 1", "cathode", "Pin 1 (bottom left). Cathode of the first diode.", ["pin 1"]),
      pin("P2", "Cathode 2", "cathode", "Pin 2 (bottom right). Cathode of the second diode.", ["pin 2"]),
      pin("P3", "Common anode", "anode", "Pin 3 (top). The two diodes share this anode.", ["pin 3"])],
     "Two Schottky diodes with a common anode at pin 3, in SOT-23.",
     ["Common anode on pin 3 (top): both diodes conduct from pin 3 to their own cathode pads.",
      "Each diode is rated 200 mA average (product summary).",
      "Do not mix this up with BAT54C, which has the common node on the cathode side."],
     "Dual diode OR"),
    ("bat54c", "BAT54C", "common-cathode Schottky pair",
     [pin("P1", "Anode 1", "anode", "Pin 1 (bottom left). Anode of the first diode.", ["pin 1"]),
      pin("P2", "Anode 2", "anode", "Pin 2 (bottom right). Anode of the second diode.", ["pin 2"]),
      pin("P3", "Common cathode", "cathode", "Pin 3 (top). The two diodes share this cathode.", ["pin 3"])],
     "Two Schottky diodes with a common cathode at pin 3, in SOT-23.",
     ["Common cathode on pin 3 (top): both diodes conduct from their own anode pads into pin 3.",
      "Each diode is rated 200 mA average (product summary).",
      "Reversed on one pad only, one diode stays off: check the drawing before wiring a pair."],
     "Dual diode OR"),
    ("bat54s", "BAT54S", "series Schottky pair",
     [pin("P1", "Anode 1", "anode", "Pin 1 (bottom left). Anode of the first diode in series.", ["pin 1"]),
      pin("P2", "Cathode 2", "cathode", "Pin 2 (bottom right). Cathode of the second diode in series.", ["pin 2"]),
      pin("P3", "Middle node", "lead", "Pin 3 (top). The junction between the first cathode and the second anode.", ["pin 3"])],
     "Two Schottky diodes in series in SOT-23: pin 1 to pin 2 through both diodes, with the middle node on pin 3.",
     ["Pin 3 is the middle node, not a common supply: use it only as the tap between the two diodes.",
      "Series pair: the reverse rating is shared; the forward drop of two diodes adds up.",
      "Diagram read from the Diodes top view: pin 1 anode, pin 2 cathode, pin 3 between."],
     "Series diode clamp"),
]
for cid, name, what, pins, summ, gotchas, title in BAT_VARIANTS:
    mk(cid, f"{name} Schottky diode ({what})", "basic",
       f"{name} in SOT-23: a {what} for signal switching and clamping, 200 mA average, 30 V reverse.",
       sot23_build(f"Diodes Inc. BAT54 / A / C / S (DS11005), SOT-23 {name}.", SOT_PINS),
       pins,
       [part("die", "Schottky junctions", summ)],
       [["Repetitive peak reverse voltage (VRRM)", "30 V (product summary and table)"],
        ["Average rectified current (IO)", "200 mA (table)"], ["Repetitive peak forward current (IFRM)", "300 mA (table)"],
        ["Forward surge (IFSM)", "600 mA, 1 s (table)"], ["Forward voltage (VFmax)", "0.8 V (product summary)"],
        ["Reverse current (IRmax)", "2 uA (product summary)"], ["Package", "SOT-23"]],
       gotchas,
       [S("Diodes Inc. BAT54 / BAT54A / BAT54C / BAT54S datasheet (DS11005, PDF)", DI_BAT54,
          "VRRM 30 V, IO 200 mA, IFRM 300 mA, IFSM 600 mA, VFmax 0.8 V, IRmax 2 uA; pin diagrams for the four variants (top view)")],
       "SOT-23 body and pad positions simplified from the Diodes outline (approximate pad spacing).",
       title, f"{cid}_clamp", NOT_WIRED)

# ------------------------------------------------------------------ BAV99 (SOT-23, onsemi dual series)
mk("bav99", "BAV99 dual series switching diode", "basic",
   "Two small switching diodes in series in one SOT-23 package, from pin 1 to pin 2 with the middle node on pin 3. For fast signal switching.",
   sot23_build("onsemi BAV99LT1 (BAV99LT1/D), SOT-23, dual series switching diode.", SOT_PINS),
   [pin("P1", "Anode", "anode", "Pin 1 (bottom left). Anode of the first diode.", ["pin 1"]),
    pin("P2", "Cathode", "cathode", "Pin 2 (bottom right). Cathode of the second diode.", ["pin 2"]),
    pin("P3", "Cathode/anode node", "lead", "Pin 3 (top). The middle node: the first diode's cathode and the second's anode.", ["pin 3"])],
   [part("die", "Two switching junctions", "Two PN diodes in series; the middle node is pin 3.")],
   [["Reverse voltage (VR)", "100 V (table)"], ["Forward current (IF)", "215 mA (table)"],
    ["Peak forward surge (IFM(surge))", "500 mA (table)"], ["Repetitive peak reverse voltage (VRRM)", "100 V (table)"],
    ["Average rectified current (IF(AV))", "715 mA (table, 20 ms period)"], ["Total device dissipation", "225 mW at 25 C, FR-5 board (table)"]],
   ["Pin 3 is the middle node, not a common supply: it sits between the two diodes.",
    "Series pair: forward drops add up (about 1 V or more at 10 mA).",
    "Diagram from the onsemi datasheet: pin 1 ANODE, pin 2 CATHODE, pin 3 CATHODE/ANODE."],
   [S("onsemi BAV99LT1 datasheet (BAV99LT1/D, PDF)", ON_BAV99,
      "VR 100 V, IF 215 mA, IFM(surge) 500 mA, VRRM 100 V, PD 225 mW; pin diagram: 1 anode, 2 cathode, 3 middle node")],
   "SOT-23 body and pad positions simplified from the outline; pad spacing approximate.",
   "Signal switch", "signal_bav99", NOT_WIRED)

# ------------------------------------------------------------------ Kingbright 5 mm and 3 mm LEDs
LED_5 = [
    # id, name, colour rgb, Iv typ, angle, lambda_pk, lambda_d, VF typ/max, PD, IF DC, IFP, datasheet pdf, sentence
    ("wp7113sec", "WP7113SEC 5 mm super bright orange LED", (1.0, 0.42, 0.05), "2700 mcd min, 4200 typ at 20 mA", "20 deg",
     610, 605, "2.0 V typ, 2.5 V max at 20 mA", 75, 30, 195, KB + "WP7113SEC.pdf", "AlGaInP, water clear lens", "Orange (AlGaInP)"),
    ("wp7113syd", "WP7113SYD 5 mm super bright yellow LED", (1.0, 0.85, 0.1), "650 mcd min, 1200 typ at 20 mA", "30 deg",
     590, 590, "2.0 V typ, 2.5 V max at 20 mA", 75, 30, 150, KB + "WP7113SYD.pdf", "AlGaInP, yellow diffused lens", "Yellow (AlGaInP)"),
    ("wp7113sgd", "WP7113SGD 5 mm super bright green LED", (0.1, 0.85, 0.25), "18 mcd min, 40 typ at 20 mA", "30 deg",
     565, 568, "2.2 V typ, 2.5 V max at 20 mA", 62.5, 25, 140, KB + "WP7113SGD.pdf", "GaP, green diffused lens", "Green (GaP)"),
    ("wp7113qbc", "WP7113QBC 5 mm super bright blue LED", (0.15, 0.35, 1.0), "3100 mcd min, 4500 typ at 20 mA", "20 deg",
     460, 465, "3.3 V typ, 4.0 V max at 20 mA", 120, 30, 150, KB + "WP7113QBC-D.pdf", "InGaN, water clear lens", "Blue (InGaN)"),
    ("wp7113qwc", "WP7113QWC 5 mm white LED", (0.95, 0.95, 0.92), "2000 mcd min, 3600 typ at 20 mA", "20 deg",
     None, None, "3.3 V typ, 4.0 V max at 20 mA", 120, 30, 150, KB + "WP7113QWC-D.pdf", "InGaN, water clear lens; chromaticity x 0.31, y 0.31 typ", "White (InGaN)"),
    ("wp7113f3c", "WP7113F3C 5 mm infrared LED (940 nm)", (0.35, 0.03, 0.03), "radiant 15 mW/sr min, 30 typ at 20 mA", "20 deg",
     940, None, "1.2 V typ, 1.6 V max at 20 mA", 90, 50, 1200, KB + "WP7113F3C.pdf", "GaAs infrared, water clear lens", "Infrared (GaAs)"),
]
# wp7113qbc, wp7113qwc and wp7104srd are already on the site (wp7113qbc-blue-5mm, wp7113qwc-white-5mm, wp7104srd-3mm-red)
DUPES = {"wp7113qbc", "wp7113qwc", "wp7104srd"}
LED_3 = [
    ("wp7104srd", "WP7104SRD 3 mm super bright red LED", (0.95, 0.08, 0.05), 660, 640, "1.85 V typ, 2.5 V max at 20 mA", 75, 30, 155,
     KB + "WP7104SRD-D.pdf", "AlGaAs red"),
    ("wp7104gd", "WP7104GD 3 mm green LED", (0.1, 0.8, 0.25), 565, 568, "2.2 V typ, 2.5 V max at 20 mA", 62.5, 25, 140,
     KB + "WP7104GD.pdf", "GaP green"),
]


def led_build(doc, rgb, d, r_body, r_flange, h_lens):
    return f'''
    """{doc} Units: mm. Lead spacing 2.54 mm (datasheet drawing). The lens, flange and internal die are approximate:
    the drawing gives the outer dimensions only. Both leads are drawn at equal length (the drawing shows equal leads)."""
    import kit
    kit.start()
    P = kit.palette()
    lens = kit.glass("epoxy", {rgb!r}, 0.5)
    kit.cyl("flange", {r_flange}, 1.0, 0, 0, 0, lens, 48)
    kit.cyl("body", {r_body}, {d}, 0, 0, 1.0, lens, 48)
    kit.dome("tip", {r_body}, 0, 0, 1.0 + {d}, lens)
    kit.box("anvil", 1.4, 0.5, 3.6, -0.9, 0, 0.4, P["steel"])
    kit.box("die", 0.35, 0.35, 0.2, -0.9, 0, 4.2, kit.mat("die", (1, 0.3, 0.2), 0, .3))
    kit.box("post", 0.8, 0.5, 3.6, 0.95, 0, 0.4, P["steel"])
    kit.part_anchor("die", -0.9, 0, 4.4)
    kit.part_anchor("lens", 0.0, 0, 1.0 + {d} + {h_lens})
    for x, nm, ln in ((-1.27, "K", 17.0), (1.27, "A", 17.0)):
        kit.box(f"lead_{{nm}}", 0.5, 0.5, ln, x, 0, -ln + 0.6, P["tin"])
        kit.pin_anchor(nm, x, 0, -ln - 1.5)
    kit.export()
    '''


for cid, name, rgb, ivtxt, ang, lpk, ld, vftxt, pd, ifdc, ifp, pdf, lens_txt, colour_name in [r for r in LED_5 if r[0] not in DUPES]:
    lam = f"peak {lpk} nm" if lpk else "chromaticity (white)"
    lam_d = f", dominant {ld} nm" if ld else ""
    specs = [["Chip / colour", colour_name],
             ["Luminous intensity (Iv)", f"{ivtxt} (selection guide)"],
             ["Viewing angle", f"{ang} (selection guide)"],
             ["Wavelength", lam + lam_d + " (electrical table)"],
             ["Forward voltage (VF)", f"{vftxt} (electrical table)"],
             ["Power dissipation", f"{pd} mW (absolute maximum table)"],
             ["DC forward current", f"{ifdc} mA (absolute maximum table)"],
             ["Peak forward current", f"{ifp} mA (absolute maximum table; 1/10 duty, 0.1 ms)"],
             ["Reverse voltage", "5 V (absolute maximum table)"],
             ["Package", "T-1 3/4 (5 mm)"]]
    gotchas = ["Keep the forward current at or below the DC rating; the sheet's peak rating is for short pulses only.",
               "The drawing labels the cathode but shows both leads the same length: check the polarity with a multimeter diode test before you power it.",
               "Reverse voltage is only 5 V: do not put it straight across a 5 V supply the wrong way."]
    if cid == "wp7113f3c":
        gotchas = ["This is invisible infrared: a camera or a phone camera shows it as a faint purple glow, but your eyes will not see it.",
                   "Forward voltage is only 1.2 V typ, so a 3.3 V pin needs a series resistor sized for about 20 mA.",
                   "The sheet gives radiant intensity (mW/sr), not luminous intensity: this part has no mcd rating."]
    mk(cid, name, "output",
       f"A 5 mm {colour_name.split(' (')[0].lower()} LED. Each colour has its own forward voltage and brightness, so check the datasheet numbers for the one you use.",
       led_build(f"Kingbright {name.split()[0]} datasheet, T-1 3/4 (5 mm) lamp.", rgb, 5.2, 2.5, 2.9, 0.0),
       [pin("A", "Anode (+)", "anode", "The lead on the positive side. Connect through a series resistor.", ["lead"]),
        pin("K", "Cathode (-)", "cathode", "The lead marked 'Cathode' on the drawing. Connect toward ground.", ["lead"], warn=True)],
       [part("die", "LED chip", lens_txt), part("lens", "Lens", "Epoxy lens: the colour and beam angle come from the lens and chip.")],
       specs, gotchas,
       [S(f"Kingbright {name.split()[0]} datasheet (PDF)", pdf,
          f"{ivtxt}, {ang}, wavelength, VF, PD, IF/IFP and VR from the electrical and absolute maximum tables; T-1 3/4 drawing")],
       "Outer lamp dimensions from the Kingbright drawing (5 mm lens, 2.54 mm lead spacing). Internal die, flange and lens tip are approximate.",
       "Blink an LED", f"led_{cid}", LED_READ, wiring=[])

for cid, name, rgb, lpk, ld, vftxt, pd, ifdc, ifp, pdf, mat in [r for r in LED_3 if r[0] not in DUPES]:
    specs = [["Chip / colour", mat],
             ["Wavelength", f"peak {lpk} nm, dominant {ld} nm (electrical table)"],
             ["Forward voltage (VF)", f"{vftxt} (electrical table)"],
             ["Power dissipation", f"{pd} mW (absolute maximum table)"],
             ["DC forward current", f"{ifdc} mA (absolute maximum table)"],
             ["Peak forward current", f"{ifp} mA (absolute maximum table)"],
             ["Reverse voltage", "5 V (absolute maximum table)"],
             ["Package", "T-1 (3 mm)"]]
    mk(cid, name, "output",
       f"A 3 mm {mat.split()[0].lower()} LED, the small T-1 size used on breadboards and panels.",
       led_build(f"Kingbright {name.split()[0]} datasheet, T-1 (3 mm) lamp.", rgb, 3.0, 1.6, 2.0, 0.0),
       [pin("A", "Anode (+)", "anode", "The lead on the positive side. Connect through a series resistor.", ["lead"]),
        pin("K", "Cathode (-)", "cathode", "The lead marked 'CATHODE' on the drawing. Connect toward ground.", ["lead"], warn=True)],
       [part("die", "LED chip", mat), part("lens", "Lens", "Diffused or water-clear 3 mm lens.")],
       specs,
       ["Keep the forward current at or below the DC rating (25 to 30 mA on this family).",
        "The drawing labels the cathode but shows both leads the same length: check polarity with a multimeter diode test.",
        "Reverse voltage is only 5 V."],
       [S(f"Kingbright {name.split()[0]} datasheet (PDF)", pdf,
          f"wavelength, VF, PD, IF/IFM, VR from the electrical and absolute maximum tables; T-1 3 mm drawing")],
       "Outer lamp dimensions from the Kingbright T-1 3 mm drawing (2.54 mm lead spacing). Internal die and lens tip are approximate.",
       "Blink an LED", f"led_{cid}", LED_READ, wiring=[])
