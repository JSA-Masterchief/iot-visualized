"""Batch: small-signal diode and transistors, and classic analog/logic chips. Checked against each datasheet."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
ON = "https://www.onsemi.com/download/data-sheet/pdf/"
TO92 = kicad("Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod", "lead spacing")
G = lambda pid="GND", name="GND", tags=(): pin(pid, name, "gnd", "Ground.", list(tags))


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       wiring=None, interfaces=(), camera=(16, 22, 34), libs=()):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=list(libs)))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch)


def dipchip(cid, name, summary, pins, label, inside, specs, gotchas, source, code_title, sketch_name, sketch, wiring=None, interfaces=()):
    n = len(pins)
    mk(cid, name, "ic", summary, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, "TI"), pins, dip_parts(inside), specs, gotchas,
       [source, kicad(f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod", "package outline, pin spacing")],
       f"Package outline and pin spacing follow KiCad's DIP-{n} footprint; pin names follow the datasheet. Marking text is illustrative.",
       code_title, sketch_name, sketch, wiring, interfaces, camera=(14, 26, 30))


SWITCH = """
// Switch a small load from pin 7 through the transistor, once a second.
// Wiring: see this part's wiring list.

void setup() {
  pinMode(7, OUTPUT);
}

void loop() {
  digitalWrite(7, HIGH); delay(1000);
  digitalWrite(7, LOW);  delay(1000);
}
"""

mk("1n4148", "1N4148 signal diode", "basic",
   "The small, fast diode: for logic, signal clamping and protecting inputs, where the big 1N4007 would be too slow.",
   '''
   """1N4148 small-signal diode, DO-35. Units: mm. Body size and lead spacing approximate (DO-35 glass package)."""
   import kit
   kit.start()
   P = kit.palette()
   Z = 1.2
   kit.axial("body", 3.8, 0.9, 7.62, Z, kit.glass("glass_orange", (0.95, 0.45, 0.15), 0.55), P["tin"], 0.25)
   kit.band("band", 1.3, 0.92, 0.5, Z, kit.mat("band_black", (0.02, 0.02, 0.02), 0, .5))
   kit.part_anchor("band", 1.3, 0, Z + 1.8)
   kit.part_anchor("junction", -0.3, 0, Z + 1.8)
   kit.pin_anchor("A", -3.81, 0, -9.0)
   kit.pin_anchor("K", 3.81, 0, -9.0)
   kit.export()
   ''',
   [pin("A", "Anode", "lead", "Current flows in here.", ["no band"]), pin("K", "Cathode", "lead", "Current flows out. Marked by the black band.", ["band"])],
   [part("band", "Cathode band", "The black band marks the cathode."), part("junction", "Silicon junction", "Visible through the glass: a tiny chip between two metal plugs.")],
   [["Reverse voltage", "75 V (100 V peak repetitive)"], ["Forward current", "300 mA continuous, 150 mA average"], ["Switching", "4 ns reverse recovery"], ["Package", "DO-35 glass"]],
   ["300 mA is its limit: use a 1N4007 or a Schottky for power.",
    "The glass body cracks if the leads are bent right at the body.",
    "Used across small relay coils it is fine; for motors use a bigger diode."],
   [S("Vishay 1N4148 datasheet (PDF)", "https://www.vishay.com/docs/81857/1n4148.pdf", "voltage, current, recovery time")],
   "Body size and lead spacing are approximate (DO-35).", "Diode-OR two buttons", "diode_or", """
// Two buttons, one interrupt pin: each button pulls D2 low through a 1N4148 (cathode toward the button).
// Wiring: D2 (INPUT_PULLUP) -> anode of two 1N4148s; each cathode -> a button -> GND

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(2) == LOW) { Serial.println("a button is pressed"); delay(200); }
}
""", camera=(10, 22, 30))

mk("2n3904", "2N3904 NPN transistor", "basic",
   "The American standard small NPN: switches or amplifies up to 200 mA, with the same E-B-C order as the PN2222A.",
   '''
   """2N3904 NPN transistor, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
   import kit, fam
   kit.start()
   fam.to92(["E", "B", "C"], "3904")
   kit.export()
   ''',
   [pin("E", "Emitter", "lead", "To ground in a low-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Control input, through a resistor (about 1-4.7 kOhm from a logic pin).", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "To the low side of the load.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: E, B, C.")],
   [["Type", "NPN"], ["Collector current", "200 mA continuous"], ["Collector-emitter voltage", "40 V"], ["Package", "TO-92"]],
   ["The 2N3906 looks identical but is PNP. Check the marking.", "Always a base resistor.", "200 mA maximum: for more, use a MOSFET."],
   [S("onsemi 2N3903/2N3904 datasheet (PDF)", ON + "2n3903-d.pdf", "pin order E-B-C, current and voltage ratings"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; pin order follows the datasheet.", "Switch a small load", "switch_3904", SWITCH,
   wiring=[dict(pin="B", to=f"{UNO}:D7", via="1 kOhm"), dict(pin="E", to=f"{UNO}:GND_1")])

mk("2n3906", "2N3906 PNP transistor", "basic",
   "The PNP partner of the 2N3904: it switches the high side, connecting a load to the positive supply when its base is pulled low.",
   '''
   """2N3906 PNP transistor, TO-92. Units: mm. Lead spacing from KiCad TO-92_Inline."""
   import kit, fam
   kit.start()
   fam.to92(["E", "B", "C"], "3906")
   kit.export()
   ''',
   [pin("E", "Emitter", "lead", "To the positive supply in a high-side switch.", ["pin 1"]),
    pin("B", "Base", "lead", "Control input through a resistor. Pulling it low (below the emitter) turns the transistor on.", ["pin 2"], warn=True),
    pin("C", "Collector", "lead", "To the high side of the load.", ["pin 3"])],
   [part("die", "Die", "Flat face toward you, legs down: E, B, C.")],
   [["Type", "PNP"], ["Collector current", "-200 mA continuous"], ["Collector-emitter voltage", "-40 V"], ["Package", "TO-92"]],
   ["A PNP turns on with a LOW base, the opposite of an NPN.",
    "To switch a supply higher than the logic voltage, you need an NPN to pull its base down; a logic pin alone cannot turn it off.",
    "Same E-B-C pinout as the 2N3904: easy to mix up."],
   [S("onsemi 2N3906 datasheet (PDF)", ON + "2n3906-d.pdf", "pin order E-B-C, current and voltage ratings"), TO92],
   "Lead spacing follows KiCad's TO-92 footprint; pin order follows the datasheet.", "High-side switch", "switch_3906", """
// High-side switch with a PNP: LOW on pin 7 turns the load on.
// Wiring: emitter -> 5V; collector -> load -> GND; base -> 1 kOhm -> D7

void setup() {
  pinMode(7, OUTPUT);
}

void loop() {
  digitalWrite(7, LOW);  delay(1000);    // on
  digitalWrite(7, HIGH); delay(1000);    // off
}
""", wiring=[dict(pin="B", to=f"{UNO}:D7", via="1 kOhm")])

dipchip("max232", "MAX232 RS-232 transceiver", "Converts 5 V logic serial into real RS-232 levels (about +-7 V) using four capacitors to make the extra voltages. For old PCs, GPS units and lab gear.",
        [pin("C1P", "C1+", "lead", "Charge-pump capacitor C1, positive side (1 uF to C1-).", ["pin 1"]),
         pin("VSP", "VS+", "lead", "Positive pump output (about +8.5 V): a 1 uF storage capacitor to VCC or GND, nothing else.", ["pin 2"]),
         pin("C1M", "C1-", "lead", "Charge-pump capacitor C1, negative side.", ["pin 3"]),
         pin("C2P", "C2+", "lead", "Charge-pump capacitor C2, positive side.", ["pin 4"]),
         pin("C2M", "C2-", "lead", "Charge-pump capacitor C2, negative side.", ["pin 5"]),
         pin("VSM", "VS-", "lead", "Negative pump output (about -8.5 V): a storage capacitor to GND.", ["pin 6"]),
         pin("T2OUT", "T2OUT", "lead", "RS-232 output 2, to the remote device.", ["pin 7"]),
         pin("R2IN", "R2IN", "lead", "RS-232 input 2 (accepts +-30 V).", ["pin 8"]),
         pin("R2OUT", "R2OUT", "sig_out", "Logic output of receiver 2, to your board's RX.", ["pin 9"], drives_v="vcc"),
         pin("T2IN", "T2IN", "sig_in", "Logic input of driver 2, from your board's TX.", ["pin 10"]),
         pin("T1IN", "T1IN", "sig_in", "Logic input of driver 1, from your board's TX.", ["pin 11"]),
         pin("R1OUT", "R1OUT", "sig_out", "Logic output of receiver 1, to your board's RX.", ["pin 12"], drives_v="vcc"),
         pin("R1IN", "R1IN", "lead", "RS-232 input 1.", ["pin 13"]),
         pin("T1OUT", "T1OUT", "lead", "RS-232 output 1.", ["pin 14"]),
         G("GND", "GND", ["pin 15"]),
         pin("VCC", "VCC", "power", "Supply, 5 V.", ["pin 16"], accepts=[4.5, 5.5])],
        "MAX232", "Two charge pumps that double and invert 5 V, plus two line drivers and two receivers.",
        [["Supply", "5 V single"], ["Data rate", "up to 120 kbit/s"], ["Inputs", "+-30 V tolerant"], ["Supply current", "8 mA typical"], ["Package", "DIP-16"]],
        ["Its four capacitors are mandatory; without them there is no RS-232 voltage.",
         "RS-232 voltages destroy logic pins. Never connect a PC's serial port straight to a microcontroller.",
         "For 3.3 V boards use the MAX3232, which runs from 3 V."],
        S("TI MAX232 datasheet (PDF)", TI + "max232.pdf", "pinout, supply, data rate, input range, current"),
        "Talk to an RS-232 device", "rs232", """
// MAX232 on SoftwareSerial: echo between the USB serial monitor and an RS-232 device.
// Wiring: T1IN <- D3, R1OUT -> D2, VCC -> 5V, GND -> GND, four 1 uF capacitors per the datasheet,
//         T1OUT/R1IN -> the DB9 connector

#include <SoftwareSerial.h>

SoftwareSerial rs232(2, 3);    // RX, TX

void setup() {
  Serial.begin(9600);
  rs232.begin(9600);
}

void loop() {
  if (rs232.available()) Serial.write(rs232.read());
  if (Serial.available()) rs232.write(Serial.read());
}
""", wiring=[dict(pin="T1IN", to=f"{UNO}:D3"), dict(pin="R1OUT", to=f"{UNO}:D2"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")],
        interfaces=["RS-232"])

OUT = lambda k, n: pin(f"OUT{k}", f"{k}OUT", "sig_out", f"Output of amplifier {k}.", [f"pin {n}"], drives_v="vcc")
INM = lambda k, n: pin(f"IN{k}M", f"{k}IN-", "lead", f"Inverting input of amplifier {k}.", [f"pin {n}"])
INP = lambda k, n: pin(f"IN{k}P", f"{k}IN+", "lead", f"Non-inverting input of amplifier {k}.", [f"pin {n}"])
dipchip("lm324", "LM324 quad op-amp", "Four LM358-style amplifiers in one chip, running from a single supply: for sensor conditioning, filters and comparators on a budget.",
        [OUT(1, 1), INM(1, 2), INP(1, 3), pin("VCC", "VCC", "power", "Supply, 3 to 30 V recommended (absolute maximum 32 V).", ["pin 4"], accepts=[3.0, 30.0]), INP(2, 5), INM(2, 6), OUT(2, 7),
         OUT(3, 8), INM(3, 9), INP(3, 10), G("GND", "GND", ["pin 11"]), INP(4, 12), INM(4, 13), OUT(4, 14)],
        "LM324N", "Four op-amps sharing one supply, with inputs that work down to ground.",
        [["Supply", "3 to 30 V recommended; absolute maximum 32 V (datasheet)"], ["Amplifiers", "4"], ["Package", "DIP-14"]],
        ["Supply is pin 4 and ground pin 11, unlike most 14-pin chips.", "Outputs cannot reach the positive rail (about 1.5 V short).", "Tie off unused amplifiers."],
        S("TI LM324 datasheet (PDF)", TI + "lm324.pdf", "pinout (N package), supply limit"),
        "Read four amplified channels", "quad_amp", """
// Read the four LM324 outputs on A0-A3.
// Wiring: 1OUT..4OUT -> A0..A3, VCC -> 5V, GND -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 4; i++) { Serial.print(analogRead(A0 + i)); Serial.print(i < 3 ? '\\t' : '\\n'); }
  delay(250);
}
""", wiring=[dict(pin="OUT1", to=f"{UNO}:A0"), dict(pin="OUT2", to=f"{UNO}:A1"), dict(pin="OUT3", to=f"{UNO}:A2"), dict(pin="OUT4", to=f"{UNO}:A3"),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")], interfaces=["Analog"])

dipchip("tlc555", "TLC555 CMOS timer", "A low-power, low-voltage version of the 555: same pins and circuits, but it runs from 2 V and draws a fraction of the current.",
        [G("GND", "GND", ["pin 1"]), pin("TRIG", "TRIG", "sig_in", "Trigger: below 1/3 VDD starts a timing cycle.", ["pin 2"]),
         pin("OUT", "OUT", "sig_out", "Output.", ["pin 3"], drives_v="vcc"), pin("RESET", "RESET", "sig_in", "Reset, active low. Tie to VDD.", ["pin 4"]),
         pin("CONT", "CONT", "lead", "Control voltage (2/3 VDD).", ["pin 5"]), pin("THRES", "THRES", "sig_in", "Threshold: above 2/3 VDD ends the cycle.", ["pin 6"]),
         pin("DISCH", "DISCH", "lead", "Discharge, open drain.", ["pin 7"]), pin("VDD", "VDD", "power", "Supply, 2 to 15 V (TLC555C).", ["pin 8"], accepts=[2.0, 15.0])],
        "TLC555", "A CMOS 555: the same comparators and flip-flop, built in low-power CMOS.",
        [["Supply", "2 to 15 V (TLC555C)"], ["Pinout", "same as the NE555"], ["Package", "DIP-8"]],
        ["It cannot source as much output current as the NE555; buffer heavy loads.", "Works from 3.3 V, which the NE555 cannot."],
        S("TI TLC555 datasheet (PDF)", TI + "tlc555.pdf", "supply range, pin functions"),
        "Measure its frequency", "measure_tlc555", """
// Measure a TLC555 astable's frequency on D2.
// Wiring: OUT -> D2, VDD -> 5V (or 3.3V), GND -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  unsigned long h = pulseIn(2, HIGH, 1000000UL), l = pulseIn(2, LOW, 1000000UL);
  if (h && l) { Serial.print(1e6 / (h + l), 1); Serial.println(" Hz"); } else Serial.println("no signal");
  delay(500);
}
""", wiring=[dict(pin="OUT", to=f"{UNO}:D2"), dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")], interfaces=["Timing"])

dipchip("74hc74", "74HC74 dual D flip-flop", "Two one-bit memories: on each rising clock edge, the output copies the D input and holds it. Building blocks of counters and dividers.",
        [pin("CLR1", "1CLR", "sig_in", "Clear 1, active low: forces Q low. Tie high normally.", ["pin 1"]),
         pin("D1", "1D", "sig_in", "Data in 1.", ["pin 2"]), pin("CLK1", "1CLK", "sig_in", "Clock 1: Q takes D on the rising edge.", ["pin 3"]),
         pin("PRE1", "1PRE", "sig_in", "Preset 1, active low: forces Q high. Tie high normally.", ["pin 4"]),
         pin("Q1", "1Q", "sig_out", "Output 1.", ["pin 5"], drives_v="vcc"), pin("Q1N", "1Q (inverted)", "sig_out", "Inverted output 1.", ["pin 6"], drives_v="vcc"),
         G("GND", "GND", ["pin 7"]),
         pin("Q2N", "2Q (inverted)", "sig_out", "Inverted output 2.", ["pin 8"], drives_v="vcc"), pin("Q2", "2Q", "sig_out", "Output 2.", ["pin 9"], drives_v="vcc"),
         pin("PRE2", "2PRE", "sig_in", "Preset 2, active low.", ["pin 10"]), pin("CLK2", "2CLK", "sig_in", "Clock 2.", ["pin 11"]),
         pin("D2", "2D", "sig_in", "Data in 2.", ["pin 12"]), pin("CLR2", "2CLR", "sig_in", "Clear 2, active low.", ["pin 13"]),
         pin("VCC", "VCC", "power", "Supply, 2 to 6 V.", ["pin 14"], accepts=[2.0, 6.0])],
        "74HC74", "Two positive-edge-triggered D flip-flops with preset and clear.",
        [["Supply", "2 to 6 V"], ["Flip-flops", "2"], ["Package", "DIP-14"]],
        ["Wiring the inverted output back to D makes a divide-by-two: the classic frequency halver.", "Never leave PRE or CLR floating."],
        S("TI SN74HC74 datasheet (PDF)", TI + "sn74hc74.pdf", "pinout, supply range"),
        "Divide a clock by two", "divide2", """
// 74HC74 as a divide-by-two: Q toggles on every clock pulse from pin 7.
// Wiring: 1CLK <- D7, 1D <- 1Q(inverted), 1PRE and 1CLR -> 5V, 1Q -> D2, VCC -> 5V, GND -> GND

void setup() {
  pinMode(7, OUTPUT); pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(7, HIGH); delay(1); digitalWrite(7, LOW);
  Serial.print("Q = "); Serial.println(digitalRead(2));   // alternates 0, 1, 0, 1 ...
  delay(400);
}
""", wiring=[dict(pin="CLK1", to=f"{UNO}:D7"), dict(pin="Q1", to=f"{UNO}:D2"), dict(pin="PRE1", to=f"{UNO}:5V", tie=True), dict(pin="CLR1", to=f"{UNO}:5V", tie=True),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")], interfaces=["Logic"])

dipchip("lm311", "LM311 comparator", "A fast comparator whose output transistor can switch loads up to 50 V and 50 mA, with both ends of it available.",
        [pin("EMIT", "EMIT OUT", "lead", "Emitter of the output transistor: usually to ground.", ["pin 1"]),
         pin("INP", "IN+", "lead", "Non-inverting input.", ["pin 2"]), pin("INM", "IN-", "lead", "Inverting input.", ["pin 3"]),
         pin("VCCM", "VCC-", "gnd", "Negative supply (ground in single-supply use).", ["pin 4"]),
         pin("BAL", "BALANCE", "lead", "Offset balance; usually unconnected.", ["pin 5"]),
         pin("STRB", "BAL/STRB", "lead", "Balance / strobe: pulling it low turns the output off.", ["pin 6"]),
         pin("COL", "COL OUT", "sig_out", "Output collector: needs a pull-up to VCC+, which sets the output high level. The sketch turns on the board's internal pull-up (INPUT_PULLUP); an external resistor is only needed for long wires. The datasheet's output leakage is at most 0.5 uA over the full temperature range (at 35 V), so the internal pull-up holds the high level.", ["pin 7"], drives_v=0),
         pin("VCCP", "VCC+", "power", "Positive supply (5 V up to +-15 V).", ["pin 8"], accepts=[3.5, 36.0])],
        "LM311P", "A comparator with an output transistor whose collector and emitter are both brought out.",
        [["Output", "switches up to 50 V at 50 mA"], ["Supply", "5 V to +-15 V"], ["Package", "DIP-8"]],
        ["Its pinout is unusual (not the LM393's). Check pin 1 is the emitter.", "Add a little hysteresis or the output oscillates on slow inputs."],
        S("TI LM311 datasheet (PDF)", TI + "lm311.pdf", "pinout, output rating, supply"),
        "Read the comparator", "lm311_read", """
// LM311 output read on D2 (internal pull-up), emitter to ground.
// Wiring: COL OUT -> D2, EMIT OUT -> GND, VCC+ -> 5V, VCC- -> GND

void setup() {
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "IN+ below IN-" : "IN+ above IN-");
  delay(300);
}
""", wiring=[dict(pin="COL", to=f"{UNO}:D2"), dict(pin="EMIT", to=f"{UNO}:GND_1"), dict(pin="VCCP", to=f"{UNO}:5V"), dict(pin="VCCM", to=f"{UNO}:GND_2")],
        interfaces=["Analog"])
print("quick batch written")
