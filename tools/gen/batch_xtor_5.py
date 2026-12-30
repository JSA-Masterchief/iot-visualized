"""Batch (transistors 5): high-voltage SOT-23 transistors (MMBTA42, MMBTA92), a TO-92 PNP (PN2907A) and a DIP-6 phototransistor optocoupler (4N27).
Pin orders are read from the datasheet's pin drawings (rendered and checked). Model notes say which geometry is exact and which is approximate."""
from common import S, pin, part, emit, UNO

ONS = "https://www.onsemi.com/download/data-sheet/pdf/"
CERN4N = "https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/4N26_Optocoupler_Vishay%20Semiconductors.pdf"
TO92_NOTE = "Lead spacing follows KiCad's TO-92 footprint; pin order and ratings follow the datasheet named in sources. Body size and marking are approximate."
SOT23_NOTE = "Body and lead layout is a simplified SOT-23 (3 leads: two on one side, one on the other), not a KiCad footprint. Pin order follows the datasheet named in sources; the body size is approximate."
DIP6_NOTE = "Package geometry: KiCad Package_DIP DIP-6_W7.62mm (2.54 mm pitch, rows 7.62 mm apart). Pins 1 to 3 on the left (top to bottom), 4 to 6 on the right (bottom to top), as in the datasheet's pin numbering. Body size approximate."


def W(pin_id, board_pin, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if via:
        d["via"] = via
    return d


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(16, 22, 34)):
    if "fam.dip(" in build and not any(p["id"] == "notch" for p in parts):   # auto-notch: fam.dip anchors C__notch
        parts = list(parts) + [part("notch", "Pin 1 mark", "The dot or notch on the body marks pin 1; count the other pins from it.")]
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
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


def sot23_build(doc, pins, label):
    return f'''
    """{doc} Units: mm. Simplified SOT-23: pins 1 and 2 on the -Y side (left, right), pin 3 on the +Y side (centre).
    Body 2.9 x 1.3 x 1.0 mm; lead pitch 1.9 mm between pins 1 and 2 and to pin 3 offset by 0.95 mm, approximate."""
    import kit
    kit.start()
    P = kit.palette()
    kit.box("body", 2.9, 1.3, 1.0, 0, 0, 0.1, P["ic"], 0.1)
    kit.text({label!r}, 0.45, 0, 0, 1.12, P["silk"], 0)
    kit.part_anchor("die", 0, 0, 1.9)
    xs = [(-0.95, -1.5), (0.95, -1.5), (0.0, 1.5)]
    for i, (x, y) in enumerate(xs):
        kit.box("lead", 0.45, 0.9, 0.12, x, y, 0.0, P["tin"])
        kit.pin_anchor({pins!r}[i], x, y * 1.6, 0.4)
    kit.export()
    '''


def dip6_build(doc, pins, label):
    return f'''
    """{doc} {DIP6_NOTE}"""
    import kit, fam
    kit.start()
    fam.dip({pins!r}, {label!r}, "", wide=False)
    kit.export()
    '''


# ------------------------------------------------------------------ MMBTA42 (NPN high voltage, SOT-23, B-E-C)
mk("mmbta42", "MMBTA42 NPN high-voltage transistor (SOT-23)", "basic",
   "A 300 V NPN transistor in a SOT-23 package for high-voltage small-signal switching, with a 500 mA collector current rating. Pin order is B-E-C.",
   sot23_build("onsemi MMBTA42LT1 / MMBTA43LT1 high-voltage NPN transistor, SOT-23 (MMBTA42LT1/D).", ["B", "E", "C"], "A42"),
   [pin("B", "Base", "lead", "Pin 1. The control input, through a series resistor.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To GND in a low-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The low side of the load goes here.", ["pin 3"])],
   [part("die", "Die", "The NPN chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "NPN high-voltage, SOT-23 (TO-236)"], ["Collector-emitter voltage (VCEO)", "300 V for MMBTA42 (datasheet, maximum ratings)"],
    ["Collector current, continuous", "500 mA (datasheet, maximum ratings)"],
    ["Total device dissipation, FR-5 board", "225 mW at TA = 25 C (datasheet, thermal characteristics)"], ["Package", "SOT-23 (TO-236), case 318 style 6"]],
   ["Pin order is 1 Base, 2 Emitter, 3 Collector on the datasheet's pin drawing. The MMBTA43 has 200 V: check the part number.",
    "The collector-emitter voltage is 300 V: the rating is high, but the collector current and the power limit (225 mW) are small.",
    "Use a base resistor; a bare base pin can overdrive the base."],
   [S("onsemi MMBTA42LT1 datasheet (PDF, MMBTA42LT1/D)", ONS + "mmbta42lt1-d.pdf", "pin drawing (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO 300 V (MMBTA42), IC 500 mA, PD 225 mW")],
   SOT23_NOTE, "Switch an LED", "switch_mmbta42", """
// Switch an LED-sized load from pin D7: on for one second, off for one second.
// Wiring: base through a 1 kOhm resistor to D7; emitter to GND.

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
""", wiring=[W("B", "D7", via="1 kOhm"), W("E", "GND_1")])

# ------------------------------------------------------------------ MMBTA92 (PNP high voltage, SOT-23, B-E-C)
mk("mmbta92", "MMBTA92 PNP high-voltage transistor (SOT-23)", "basic",
   "A -300 V PNP transistor in a SOT-23 package for high-voltage small-signal use, with a -500 mA collector current rating. Pin order is B-E-C.",
   sot23_build("onsemi MMBTA92LT1 / MMBTA93LT1 high-voltage PNP transistor, SOT-23 (MMBTA92LT1/D).", ["B", "E", "C"], "A92"),
   [pin("B", "Base", "lead", "Pin 1. Pull it toward ground through a series resistor to switch on.", ["pin 1"], warn=True),
    pin("E", "Emitter", "lead", "Pin 2. To the positive supply in a high-side switch.", ["pin 2"]),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "The PNP chip in the SOT-23 body. Pin 1 is the base, at the lower left.")],
   [["Type", "PNP high-voltage, SOT-23 (TO-236AF)"], ["Collector-emitter voltage (VCEO)", "-300 V for MMBTA92 (datasheet, maximum ratings)"],
    ["Collector current, continuous", "-500 mA (datasheet, maximum ratings)"],
    ["Total device dissipation, FR-5 board", "225 mW at TA = 25 C (datasheet, thermal characteristics)"], ["Package", "SOT-23 (TO-236AF), case 318 style 6"]],
   ["Pin order is 1 Base, 2 Emitter, 3 Collector on the datasheet's pin drawing. The MMBTA93 has -200 V: check the part number.",
    "A PNP is a high-side switch: pull the base toward ground to turn the load on.",
    "Use a base resistor. Keep the load small: the power limit is 225 mW on FR-5."],
   [S("onsemi MMBTA92LT1 datasheet (PDF, MMBTA92LT1/D)", ONS + "mmbta92lt1-d.pdf", "pin drawing (1 BASE, 2 EMITTER, 3 COLLECTOR), VCEO -300 V (MMBTA92), IC -500 mA, PD 225 mW")],
   SOT23_NOTE, "High-side switch", "highside_mmbta92", """
// High-side switch: emitter to the supply, collector to the load.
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
""", wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ PN2907A (PNP, TO-92, E-B-C)
mk("pn2907a", "PN2907A PNP transistor (TO-92)", "basic",
   "A general-purpose PNP transistor in a TO-92 case: -60 V and -600 mA. Its TO-92 pin order is E-B-C, the reverse of the BC546's C-B-E.",
   to92_build("onsemi PN2907A general purpose PNP transistor, TO-92 CASE 29 STYLE 1 (PN2907A/D).", ["E", "B", "C"], "PN2907A"),
   [pin("E", "Emitter", "lead", "Pin 1. To the positive supply in a high-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Pin 2. Pull it toward ground through a resistor to switch on.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "Pin 3. The load's high side goes here.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: pin 1 is on the left.")],
   [["Type", "PNP, TO-92 (case 29, style 1)"], ["Collector-emitter voltage (VCEO)", "-60 V (datasheet, maximum ratings)"],
    ["Collector current, continuous", "-600 mA (datasheet, maximum ratings)"],
    ["Total device dissipation at TA = 25 C", "625 mW (datasheet, maximum ratings)"], ["Package", "TO-92"]],
   ["Pin order is E-B-C on this datasheet's figure (1 Emitter, 2 Base, 3 Collector). Do not copy a C-B-E wiring from the BC546.",
    "A PNP is a high-side switch: pull the base low to turn the load on.",
    "Always use a base resistor."],
   [S("onsemi PN2907A datasheet (PDF, PN2907A/D Rev 3)", ONS + "pn2907a-d.pdf", "figure (3 COLLECTOR, 2 BASE, 1 EMITTER), VCEO -60 V, IC -600 mA, PD 625 mW")],
   TO92_NOTE, "High-side switch", "highside_pn2907a", """
// High-side switch: emitter to the supply, collector to the load.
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
""", wiring=[W("B", "D7", via="1 kOhm")])

# ------------------------------------------------------------------ 4N27 (optocoupler, DIP-6, same figure as 4N26)
mk("4n27", "4N27 phototransistor optocoupler (DIP-6)", "basic",
   "A 6-pin optocoupler with a phototransistor output and a base connection, from the 4N25 to 4N28 family. The 4N27 has a CTR of more than 10 %. Same pin order as the 4N26.",
   dip6_build("Vishay 4N25 / 4N26 / 4N27 / 4N28 optocoupler with phototransistor output, DIP-6 (Rev A4, 1999).", ["A", "K", "NC", "E", "CL", "B"], "4N27"),
   [pin("A", "LED anode", "anode", "Pin 1. Input side. Through a series resistor from the control pin.", ["pin 1"]),
    pin("K", "LED cathode", "cathode", "Pin 2. Input side. To GND.", ["pin 2"]),
    pin("NC", "Not connected", "nc", "Pin 3. Leave it open.", ["pin 3"]),
    pin("E", "Phototransistor emitter", "lead", "Pin 4. Output side. To the output circuit's ground.", ["pin 4"]),
    pin("CL", "Phototransistor collector", "lead", "Pin 5. Output side. Pull up to the output supply through a resistor to read the output.", ["pin 5"]),
    pin("B", "Phototransistor base", "lead", "Pin 6. Base connection of the output phototransistor. Leave it open unless you need to adjust its speed or gain.", ["pin 6"])],
   [part("die", "LED and phototransistor", "A gallium arsenide LED and a silicon phototransistor face each other across the isolation gap.")],
   [["Package", "DIP-6"], ["Isolation test voltage (RMS)", "3.75 kV (datasheet, page 1 features, family)"],
    ["Current transfer ratio (CTR)", "more than 10 % for 4N27 (datasheet, order information)"]],
   ["The input and output sides share no electrical connection: the output needs its own supply and ground.",
    "Pin 3 is not connected inside the part: do not use it as a ground or supply pin.",
    "The output is a phototransistor with a small current rating: use it to drive a logic input, not a load."],
   [S("Vishay 4N25 / 4N26 / 4N27 / 4N28 datasheet (PDF, Rev A4 1999; CERN mirror)", CERN4N,
      "pin figure on page 1 shared by the family: 1 A(+), 2 C(-), 3 n.c., 4 E, 5 C, 6 B; CTR > 10 % for 4N27/4N28")],
   DIP6_NOTE, "Drive the LED", "drive_4n27", """
// Drive the 4N27's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a series resistor to the anode (pin 1); cathode (pin 2) to GND.
// The output side is not wired here: it needs its own supply and a pull-up resistor on pin 5.

const int LED_PIN = 7;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
""", wiring=[W("A", "D7", via="330 Ohm"), W("K", "GND_1")], camera=(30, 26, 44))
