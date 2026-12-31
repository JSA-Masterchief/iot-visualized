"""Batch (disc2_1): Vishay SS14/SS16 (SMA) and SS34/SS36 (SMC) Schottky diodes, Taiwan Semiconductor BZX55C and onsemi BZX79C
DO-35 zener series (each voltage is its own part). Values are copied from the tables named in each part's sources.
Geometry: SMA / SMC bodies from the Vishay package outline dimensions; DO-35 body from the onsemi CASE 299 table (3.05-5.08 mm
long), lead spacing and lead diameter are approximate."""
from common import S, pin, part, emit

VI_SS12 = "https://www.vishay.com/docs/88746/ss12.pdf"
VI_SS32 = "https://www.vishay.com/docs/88751/ss32.pdf"
TSC_BZX55 = "https://mouser.com/datasheet/2/395/BZX55C%20SERIES_A07-223633.pdf"
ON_BZX79 = "https://www.tel.uva.es/personales/tri/BZX79C2V4RL-D.pdf"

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

ZENER_SKETCH = """
// Read the voltage across a zener on A0.
// Wiring: 5V -> 1 kOhm -> zener cathode (band) and A0; zener anode -> GND.
// A zener above about 4.7 V barely conducts from a 5 V supply, so the reading sits below its nominal voltage.
// Zeners of 5.1 V and above are only useful here as a way to see the knee; use a higher supply for a real test.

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


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=[], camera=list(camera), specs=specs,
                pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)), wiring=list(wiring or []))
    emit(cid, build, data, sketch_name, sketch)


def smd_diode_build(doc, w, h, t, foot):
    return f'''
    """{doc} Units: mm. Body {w} x {h} x {t} mm and overall length {foot} mm from the Vishay package outline (mid-range of the
    dimension tolerances). The cathode end carries a pale stripe like the drawing's 'Cathode Band'."""
    import kit
    kit.start()
    P = kit.palette()
    kit.box("body", {w}, {h}, {t}, 0, 0, 0.25, P["ic"], 0.08)
    kit.box("band", 0.6, {h} + 0.02, 0.06, {w} / 2 - 0.55, 0, 0.25 + {t} - 0.01, P["silk"])
    for s in (-1, 1):
        kit.box("foot", {(foot - w) / 2 + 0.7}, {h * 0.8}, 0.2, s * ({w} / 2 + {(foot - w) / 4 - 0.35}), 0, 0.0, P["tin"])
    kit.part_anchor("band", {w} / 2 - 0.55, 0, 0.25 + {t} + 0.4)
    kit.part_anchor("die", -0.6, 0, 0.25 + {t} + 0.4)
    kit.pin_anchor("A", -{foot} / 2, 0, -0.6)
    kit.pin_anchor("K", {foot} / 2, 0, -0.6)
    kit.export()
    '''


def do35_build(doc, rgb):
    return f'''
    """{doc} Units: mm. DO-35 glass body about 4 x 2 mm (onsemi CASE 299: 3.05-5.08 mm long); lead spacing 10 mm and lead
    diameter are approximate. Glass colour is a stylised amber."""
    import kit
    kit.start()
    P = kit.palette()
    Z = 1.2
    kit.axial("body", 4.0, 1.0, 10.0, Z, kit.mat("glass", {rgb!r}, 0, .2), P["tin"], 0.25)
    kit.band("band", 1.5, 1.02, 0.55, Z, kit.mat("band", (0.02, 0.02, 0.02), 0.3, .45))
    kit.part_anchor("band", 1.5, 0, Z + 1.6)
    kit.part_anchor("die", -0.4, 0, Z + 1.6)
    kit.pin_anchor("A", -5.0, 0, -6.0)
    kit.pin_anchor("K", 5.0, 0, -6.0)
    kit.export()
    '''


A_PIN = pin("A", "Anode", "anode", "The end without the colour band.", ["no band"])
K_PIN = pin("K", "Cathode", "cathode", "The end with the colour band. Current flows from anode to cathode.", ["band"])

# ------------------------------------------------------------------ SS14 / SS16 (SMA) and SS34 / SS36 (SMC), Vishay
SCH = [
    # id, name, vrrm, pkg doc, I, vf, ir25, ir100, ifsm, marking, url, doc#, body(w,h,t,foot), vendor tables
    ("ss14", "SS14", 40, "SMA (DO-214AC)", 1.0, "0.50 V", "0.2 mA", "6.0 mA", 40, "S4", VI_SS12, "88746", (4.3, 2.65, 2.1, 5.1)),
    ("ss16", "SS16", 60, "SMA (DO-214AC)", 1.0, "0.75 V", "0.2 mA", "5.0 mA", 40, "S6", VI_SS12, "88746", (4.3, 2.65, 2.1, 5.1)),
    ("ss34", "SS34", 40, "SMC (DO-214AB)", 3.0, "0.5 V", "0.5 mA", "20 mA", 100, "S4", VI_SS32, "88751", (6.6, 6.0, 2.4, 8.0)),
    ("ss36", "SS36", 60, "SMC (DO-214AB)", 3.0, "0.75 V", "0.5 mA", "10 mA", 100, "S6", VI_SS32, "88751", (6.6, 6.0, 2.4, 8.0)),
]
for cid, nm, vr, pkg, ia, vf, ir25, ir100, ifsm, mark, url, doc, (w, h, t, foot) in SCH:
    fam_rng = "SS12-SS16" if ia == 1.0 else "SS32-SS36"
    mk(cid, f"{nm} Schottky rectifier ({ia:g} A, {vr} V, {pkg.split()[0]})", "basic",
       f"A {vr} V, {ia:g} A surface-mount Schottky rectifier in an {pkg.split()[0]} package. Low forward drop for reverse-polarity protection and DC/DC freewheeling.",
       smd_diode_build(f"Vishay {fam_rng} (doc {doc}), {pkg}.", w, h, t, foot),
       [A_PIN, K_PIN],
       [part("band", "Cathode band", "The stripe on the package marks the cathode end."),
        part("die", "Schottky junction", "A metal-silicon barrier with a low forward drop and more leakage than a PN diode.")],
       [["Repetitive peak reverse voltage (VRRM)", f"{vr} V (table, Vishay {doc})"],
        ["Average forward current (IF(AV))", f"{ia:.1f} A (table)"],
        ["Peak forward surge (IFSM)", f"{ifsm} A, 8.3 ms half sine (table)"],
        ["Forward voltage (VF)", f"{vf} max at {ia:.1f} A (electrical table)"],
        ["Reverse current (IR)", f"{ir25} at 25 C, {ir100} at 100 C, rated blocking voltage (electrical table)"],
        ["Device marking code", f"{mark} (table)"], ["Package", pkg]],
       ["The stripe is the cathode (the sheet says 'color band denotes the cathode end'). A reversed diode in a protection circuit blocks nothing.",
        "Leakage rises about 30 times from 25 C to 100 C: a Schottky is a poor choice for a hot, high-voltage, low-current node.",
        f"The {fam_rng} family shares one datasheet: the {vr} V parts have a different forward drop from the lower-voltage ones. Check the column for your part."],
       [S(f"Vishay {fam_rng} datasheet (doc {doc}, PDF)", url,
          f"VRRM {vr} V, IF(AV) {ia:.1f} A, IFSM {ifsm} A, VF {vf}, IR, marking {mark}, {pkg} outline, cathode band")],
       f"Body and overall length from the Vishay {pkg.split()[0]} outline (mid-range of the dimension tolerances); the foot shape is simplified.",
       "Polarity protection", f"schottky_{cid}", NOT_WIRED)

# ------------------------------------------------------------------ BZX55C (Taiwan Semiconductor, DO-35)
# value: (VZ min, VZ max, ZZT ohm, ZZK ohm, IR uA, VR V); IZT 5 mA, IZK 1 mA (0.5 mA above 36 V) for every row used
Z55 = {
    "2V7": (2.51, 2.89, 85, 600, 10, 1.0), "3V3": (3.1, 3.5, 85, 600, 2.0, 1.0), "4V7": (4.4, 5.0, 60, 600, 0.5, 1.0),
    "5V1": (4.8, 5.4, 35, 550, 0.1, 1.0), "6V2": (5.8, 6.6, 10, 200, 0.1, 2.0), "6V8": (6.4, 7.2, 8, 150, 0.1, 3.0),
    "9V1": (8.5, 9.6, 10, 50, 0.1, 6.8), "12": (11.4, 12.7, 20, 90, 0.1, 9.1), "15": (13.8, 15.6, 30, 110, 0.1, 11),
    "24": (22.8, 25.6, 80, 220, 0.1, 18),
}
for v, (lo, hi, zzt, zzk, ir, vr) in Z55.items():
    nom = v.replace("V", ".")
    cid = "bzx55c" + v.lower()
    nm = "BZX55C" + v
    mk(cid, f"{nm} zener diode ({nom} V, 500 mW, DO-35)", "basic",
       f"A {nom} V, 500 mW glass zener in a DO-35 package (Taiwan Semiconductor BZX55C series). Holds a fixed voltage in reverse breakdown when a series resistor limits the current.",
       do35_build("Taiwan Semiconductor BZX55C series (version A07), DO-35.", (0.8, 0.5, 0.2)),
       [A_PIN, K_PIN],
       [part("band", "Cathode band", "The dark band marks the cathode end."),
        part("die", "Zener junction", f"A reverse-breakdown junction that holds about {nom} V at 5 mA.")],
       [["Zener voltage (VZ) at IZT", f"{lo:g} V min to {hi:g} V max at 5 mA (electrical table, {nm} row)"],
        ["Zener impedance (ZZT)", f"{zzt} Ohm max at 5 mA (table)"],
        ["Knee impedance (ZZK)", f"{zzk} Ohm max at 1 mA (table)"],
        ["Reverse leakage (IR)", f"{ir:g} uA max at {vr:g} V (table)"],
        ["Power dissipation (Pd)", "500 mW (maximum ratings)"], ["Forward voltage (VF)", "1.0 V max at 100 mA (maximum ratings)"],
        ["Package", "DO-35 (JEDEC), cathode indicated by polarity band"]],
       ["Always use a series resistor. Without it the zener takes whatever current the supply can give and overheats (500 mW limit).",
        "The sheet tolerance is wide (the voltage can be anywhere between the min and max shown), not 1 or 2 percent. Measure it if the exact voltage matters.",
        "The band is the cathode. Reversed, the zener is just a normal diode with about 0.7 V forward drop."],
       [S("Taiwan Semiconductor BZX55C series datasheet (version A07, PDF; Mouser copy)", TSC_BZX55,
          f"{nm} row: VZ {lo:g}-{hi:g} V at IZT 5 mA, ZZT {zzt} Ohm, ZZK {zzk} Ohm, IR {ir:g} uA at {vr:g} V; Pd 500 mW; VF 1.0 V; DO-35 cathode band")],
       "DO-35 glass body size approximate (about 4 x 2 mm; the sheet drawing gives inches, JEDEC DO-35); lead spacing approximate; glass colour stylised.",
       "Zener reference", f"zener_{cid}", ZENER_SKETCH if hi < 5.2 else NOT_WIRED)

# ------------------------------------------------------------------ BZX79C (onsemi BZX79C2V4RL/D, DO-35)
# value: (min, nom, max, ZZT ohm, IR uA, VR V)
Z79 = {
    "3V3": (3.14, 3.3, 3.47, 95, 25, 1), "3V9": (3.71, 3.9, 4.10, 90, 10, 1), "5V1": (4.85, 5.1, 5.36, 60, 2, 2),
    "5V6": (5.32, 5.6, 5.88, 40, 1, 2), "6V8": (6.46, 6.8, 7.19, 15, 2, 4), "8V2": (7.79, 8.2, 8.61, 15, 0.7, 5),
    "10": (9.5, 10, 10.5, 20, 0.2, 7), "15": (14.25, 15, 15.75, 30, 0.05, 10.5), "18": (17.1, 18, 18.9, 45, 0.05, 12.6),
    "24": (22.8, 24, 25.2, 70, 0.05, 16.8),
}
for v, (lo, nom_v, hi, zzt, ir, vr) in Z79.items():
    nom = v.replace("V", ".")
    cid = "bzx79c" + v.lower()
    nm = "BZX79C" + v
    mk(cid, f"{nm} zener diode ({nom} V, 500 mW, DO-35)", "basic",
       f"A {nom} V, 500 mW glass zener in a DO-35 package (onsemi BZX79C series, 2.4-33 V). Holds a fixed voltage in reverse breakdown when a series resistor limits the current.",
       do35_build("onsemi BZX79C2V4RL series (BZX79C2V4RL/D), CASE 299 DO-35.", (0.8, 0.5, 0.2)),
       [A_PIN, K_PIN],
       [part("band", "Cathode band", "The dark band marks the cathode end."),
        part("die", "Zener junction", f"A reverse-breakdown junction that holds about {nom} V at 5 mA.")],
       [["Zener voltage (VZ) at IZT", f"{lo:g} V min, {nom_v:g} V nominal, {hi:g} V max at 5 mA (electrical table, {nm}RL row)"],
        ["Zener impedance (ZZT)", f"{zzt} Ohm max at 5 mA (table)"],
        ["Reverse leakage (IR)", f"{ir:g} uA at {vr:g} V (table)"],
        ["Power dissipation (PD)", "500 mW at TL 75 C, 3/8 in leads (maximum ratings)"],
        ["Forward voltage (VF)", "1.5 V max at 100 mA (electrical table header)"],
        ["Package", "DO-204AH (DO-35), CASE 299, cathode indicated by polarity band"]],
       ["Always use a series resistor. Without it the zener takes whatever current the supply can give and overheats (500 mW limit).",
        "The zener voltage is only specified at 5 mA: at a few hundred uA the knee is soft and the voltage is lower, especially under 5 V.",
        "The band is the cathode. Reversed, the zener is just a normal diode with about 0.7 V forward drop."],
       [S("onsemi BZX79C2V4RL series datasheet (BZX79C2V4RL/D Rev 1, PDF; copy hosted at tel.uva.es)", ON_BZX79,
          f"{nm}RL row: VZ {lo:g}/{nom_v:g}/{hi:g} V at IZT 5 mA, ZZT {zzt} Ohm, IR {ir:g} uA at {vr:g} V; PD 500 mW; CASE 299 DO-35; polarity cathode band")],
       "DO-35 glass body size approximate (about 4 x 2 mm; CASE 299 gives 3.05-5.08 mm long); lead spacing approximate; glass colour stylised.",
       "Zener reference", f"zener_{cid}", ZENER_SKETCH if hi < 5.2 else NOT_WIRED)
