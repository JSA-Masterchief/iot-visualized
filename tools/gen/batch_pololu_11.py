"""Batch: Pololu parts (part 11): D24V90F5 step-down (2866), U3V50ALV / U3V50AHV adjustable step-up (2570, 2571),
isolated step-up U5Z6F12 (5759), U5Z9F12 (5767), U5Z9F24 (5770), FPF1320 (2594) and TPS2113A (2596) power multiplexer carriers.

Facts from the Pololu product pages; pin names and positions from Pololu's labelled pictures (ids in each entry's sources).
Chips are placed by eye (approximate).

    python tools/gen/batch_pololu_11.py      (from the repo root; writes components/<id>/)
"""
from batch_pololu_9 import *

VOUT_SKETCH = """
// Measure the regulator output on A0 and print it. The Uno's ADC reads 0 to 5 V, so a divider is used when the output is above 5 V.
// Wiring: regulator GND -> Uno GND, VOUT -> A0 (through the divider below if the output is above 5 V).
// Divider: VOUT -- R1 -- A0 -- 10 kOhm -- GND, with R1 = __R1__ kOhm (ratio __RATIO__).
// The regulator input comes from your own supply (__VIN__); share its ground with the Uno only on the output side.

const float RATIO = __RATIO__;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * RATIO;
  Serial.print("VOUT = ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
"""


def vout_sketch(ratio, vin_text):
    return VOUT_SKETCH.replace("__RATIO__", str(ratio)).replace("__R1__", str((ratio - 1) * 10)).replace("__VIN__", vin_text)


# ================================================================ D24V90F5
D90_PINS = [
    P_("ENABLE", "ENABLE", "sig_in", "Enable, pulled up to the reverse-protected VIN through 100 kOhm. Drive it below 0.6 V to put the board in a low-power state; leave it open if you do not need the feature (product page)."),
    P_("PG", "PG", "io", "Power good: open-drain output that goes low when VOUT falls below 90% of its set value (4.5 V at the default 5 V). Needs an external pull-up resistor (product page)."),
    P_("FB", "FB", "analog", "Feedback node. A resistor from FB to VOUT lowers the output voltage below 5 V (product page, 'Decreasing the output voltage'). Leave open for 5 V."),
    P_("VOUT_T", "VOUT", "power", "VOUT on the small 0.1 in header strip (top edge). Same net as the VOUT terminal pad; fixed 5 V with 4% accuracy.", volts=5.0),
    P_("GND_L", "GND", "gnd", "Ground at the VIN end (large terminal-block hole). All GND pads are one net."),
    P_("VIN", "VIN", "power", "Input, 5 V to 38 V. The practical minimum is VOUT plus the dropout voltage, about 0.5 V to 1.5 V rising with load. Has reverse-voltage protection (product page).", accepts=[5, 38]),
    P_("GND_R", "GND", "gnd", "Ground at the VOUT end (large terminal-block hole)."),
    P_("VOUT", "VOUT", "power", "Regulated 5 V output with 4% accuracy, typically 4 A to 8 A continuous depending on input voltage (product page).", volts=5.0),
]
d90 = dict(
    name="5V, 9A Step-Down Voltage Regulator D24V90F5 (Pololu 2866)", category="power",
    summary="High-current buck regulator: 5 V to 38 V in, fixed 5 V out, with enable, power-good and feedback pins and reverse-voltage protection.",
    interfaces=[], camera=[30, 30, 50],
    specs=[["Input", "5 V to 38 V (product page)"],
           ["Output", "fixed 5 V with 4% accuracy (product page)"],
           ["Output current", "typically 4 A to 8 A continuous depending on input voltage (product page)"],
           ["Efficiency", "typically 80% to 95% (product page)"],
           ["Quiescent current", "800 uA typical with no load; 10 uA to 20 uA per volt on VIN when disabled (product page)"],
           ["Protections", "reverse voltage, over-current, short circuit, thermal shutdown (about 160 C), under-voltage lockout (4.2 V typical) (product page)"],
           ["Size", "1.6 x 0.8 x 0.3 in, 40.6 x 20.3 x 7.6 mm (product page)"]],
    parts=[part("buck", "Buck regulator IC", "The switching regulator. Its switching frequency drops at light loads to keep efficiency high."),
           part("coil", "Inductor", "The large power inductor (marked 1R5) that carries the output current."),
           part("holes", "Mounting holes", "Four 0.086 in holes for #2 or M2 screws, 1.4 in apart horizontally and 0.6 in vertically (product page).")],
    gotchas=["The page lists 9 A as the best case. Real continuous output is 4 A to 8 A depending on input voltage, so check the output-current graph before you load it hard.",
             "PG is open-drain: it reads low or floating, never high, until you add a pull-up resistor.",
             "The two VOUT points and the GND points are the same nets. Use the large pads for heavy current and the small header holes for light signals.",
             "A resistor from FB to VOUT only lowers the output; it cannot raise it above 5 V."],
    model_notes="Pin names and positions from Pololu's labelled top-view picture 0J5587: GND and VIN as large holes at the left end, GND and VOUT at the right end, and ENABLE, PG, FB, VOUT as four small holes on a 0.1 in pitch along the top edge. Hole positions were scaled by eye against the 1.6 x 0.8 in board size, so they are within about 1 mm. The coil and chip are placed by eye: approximate.",
    sources=[S("Pololu product 2866: D24V90F5", PRODUCT + "2866", "input, output, efficiency, protections, size, connections"),
             S("Pololu D24V90F5 top view with labeled pinout (picture 0J5587)", IMG + "0J5587.1200.jpg", "pin names and positions")],
    code=dict(title="Print the output voltage", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_L", "GND_1"), UNO_W("VOUT", "A0")],
)
d90_pads = [("ENABLE", -8.6, 8.0, -8.6, 11.0, True), ("PG", -6.06, 8.0, -6.06, 11.0, True), ("FB", -3.52, 8.0, -3.52, 11.0, True), ("VOUT_T", -0.98, 8.0, -0.98, 11.0, True),
            ("GND_L", -18.0, 2.0, -21.0, 2.0, False), ("VIN", -18.0, -2.9, -21.0, -2.9, False),
            ("GND_R", 18.1, 2.0, 21.0, 2.0, False), ("VOUT", 18.1, -2.9, 21.0, -2.9, False)]
run("pololu-d24v90f5", 40.6, 20.3, d90_pads, [("buck", 4.0, 4.0, 1.0, -4.0, -3.0, ""), ("coil", 8.5, 7.5, 5.0, 6.0, -4.0, "")], [],
    [("buck", -4.0, -3.0, BT + 1.0), ("coil", 6.0, -4.0, BT + 5.0), ("holes", -19.0, -8.0, BT)],
    "D24V90F5 step-down regulator (Pololu 2866).", d90, D90_PINS, "read_vout", vout_sketch(1, "5 V to 38 V"))


# ================================================================ U3V50ALV / U3V50AHV
def u3v50(cid, num, tag, rng, lo, hi, bad, ratio, r1):
    pins = [
        P_("GND_L", "GND", "gnd", "Ground at the VIN end (large terminal-block hole with two small 0.1 in holes). Same net as the other GND."),
        P_("VIN", "VIN", "power", f"Input, at least 2.9 V and not above VOUT. Reverse-voltage protected (product page).", accepts=[2.9, hi]),
        P_("ENABLE", "ENABLE", "sig_in", "Enable, pulled up to reverse-protected VIN through 100 kOhm. Drive it below 0.7 V for a low-power state (product page)."),
        P_("GND_R", "GND", "gnd", "Ground at the VOUT end (square pad). Same net as the other GND."),
        P_("VOUT", "VOUT", "power", f"Adjustable output, {rng}, set with the potentiometer (product page).", volts=hi),
    ]
    data = dict(
        name=f"Adjustable {rng} Step-Up Voltage Regulator U3V50{tag} (Pololu {num})", category="power",
        summary=f"Boost regulator with a trimmer: 2.9 V in, output set anywhere from {rng}, 5 A switch, reverse-voltage protection.",
        interfaces=[], camera=[30, 30, 56],
        specs=[["Input", "2.9 V up to the output voltage (product page)"],
               ["Output", f"adjustable {rng} (product page)"],
               ["Switch current", "5 A allows input currents up to 5 A (product page)"],
               ["Efficiency", "typically 80% to 95% (product page)"],
               ["Protections", "reverse voltage, over-current, over-temperature, under-voltage lockout (product page)"],
               ["Size", "1.9 x 0.6 x 0.41 in, 48 x 15 x 10.5 mm (product page)"]],
        parts=[part("boost", "Boost converter IC", "The switching regulator."),
               part("coil", "Inductor", "The large power inductor."),
               part("pot", "Voltage adjustment potentiometer", "Turn clockwise to raise the output. It has no end stops (product page).")],
        gotchas=[f"The potentiometer has no end stops: turned into the invalid region it sets about {bad} V (product page). Set the output with an input voltage below your lowest wanted output.",
                 "VIN must not exceed the output setting; a higher input shows up on the output and can damage the load (product page).",
                 "Boards ship with no particular voltage set. Adjust it under a light load and a multimeter before connecting your project.",
                 "A touch of a screwdriver or a finger changes the output reading, so measure with nothing touching the potentiometer."],
        model_notes="Pin names from Pololu's labelled top view (picture 0J4892): GND and VIN at the left end, ENABLE as a small hole near the bottom edge, GND and VOUT at the right end. Positions scaled by eye against the 1.9 x 0.6 in size, so within about 1 mm. The small 0.1 in holes beside each terminal hole are not modelled. The coil, chip and potentiometer are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: U3V50{tag}", PRODUCT + str(num), "input, output range, protections, size, enable, potentiometer"),
                 S("Pololu U3V50Ax labeled top view (picture 0J4892)", IMG + "0J4892.1200.jpg", "pin names and positions")],
        code=dict(title="Print the output voltage", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[UNO_W("GND_L", "GND_1")],
    )
    pads = [("GND_L", -21.0, 4.7, -23.5, 4.7, False), ("VIN", -21.0, -0.3, -23.5, -0.3, False), ("ENABLE", -15.7, -6.0, -15.7, -8.5, False),
            ("GND_R", 21.3, 0.2, 23.8, 0.2, False), ("VOUT", 21.3, -4.5, 23.8, -4.5, False)]
    run(cid, 48.0, 15.0, pads, [("boost", 4.0, 4.0, 0.9, 4.0, 0.0, ""), ("coil", 14.0, 11.0, 7.0, -9.0, 0.0, "")], [],
        [("boost", 4.0, 0.0, BT + 0.9), ("coil", -9.0, 0.0, BT + 7.0), ("pot", 7.0, -5.0, BT + 2.0)],
        f"U3V50{tag} adjustable step-up regulator (Pololu {num}).", data, pins, "read_vout", vout_sketch(ratio, "2.9 V up to the output setting"))


u3v50("pololu-u3v50alv", 2570, "ALV", "4 V to 12 V", 4, 12, "3.9", 3, 20)
u3v50("pololu-u3v50ahv", 2571, "AHV", "9 V to 30 V", 9, 30, "8.3", 8, 70)


# ================================================================ isolated step-up U5Z
ISO_SKETCH = """
// Read the isolated 5 V (out) pin of the Pololu U5Z isolated step-up regulator and print it.
// Wiring: Uno GND -> GNDO (the OUTPUT ground; GNDI stays on the input supply, separate from the Uno), 5V (out) -> A0.
// The regulator input VIN (4.5 V to 5.5 V) comes from its own 5 V supply: that keeps the isolation barrier intact.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("5V (out) = ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
"""


def u5z(cid, num, tag, vout, iout, quiet, eff, iin, size, nboards, pic, has10, w_in):
    pins = [
        P_("EN_FLT", "EN/FLT", "io", "Enable input and fault output, pulled up to VIN through 100 kOhm. Low disables the regulator (under 230 uA); the UCC33420 also pulls it low for 200 us on an under-voltage or thermal fault (product page pin table)."),
        P_("VIN", "VIN", "power", f"5 V input supply, 4.5 V to 5.5 V. Input current is about {iin} mA to get {iout} mA at {vout} V out. No reverse-voltage protection (product page).", accepts=[4.5, 5.5]),
        P_("GNDI", "GNDI", "gnd", "Ground for VIN and EN/FLT. Not connected to GNDO (product page)."),
    ]
    right = []
    if has10:
        right.append(P_("V10", "10V (out)", "power", "Isolated 10 V output from the two stacked UCC33420 modules, up to 175 mA when the other outputs are unused (product page).", volts=10.0))
    right += [P_("V5", "5V (out)", "power", "Isolated 5 V output straight from the UCC33420, up to 300 mA when the other outputs are unused. Using it cuts the current available at VOUT (product page).", volts=5.0),
              P_("VOUT", "VOUT", "power", f"Regulated and isolated {vout} V output with 4% accuracy, up to {iout} mA (product page).", volts=float(vout)),
              P_("GNDO", "GNDO", "gnd", "Ground for VOUT and the other outputs. Not connected to GNDI (product page).")]
    pins += right
    data = dict(
        name=f"{vout}V, {iout}mA Isolated Step-Up Voltage Regulator U5Z{tag} (Pololu {num})", category="power",
        summary=f"Galvanically isolated 5 V to {vout} V converter: {iout} mA at {vout} V, with the isolated 5 V{' and 10 V' if has10 else ''} rails also brought out.",
        interfaces=[], camera=[20, 22, 34],
        specs=[["Input", "4.5 V to 5.5 V (product page)"],
               ["Output", f"{vout} V with 4% accuracy, up to {iout} mA continuous when the other outputs are unused (product page)"],
               ["Isolated 5 V output", "up to 300 mA continuous when the other outputs are unused (product page)"]]
              + ([["Isolated 10 V output", "up to 175 mA continuous when the other outputs are unused (product page)"]] if has10 else [])
              + [["Isolation", "3000 V RMS basic isolation rating, 820 V RMS maximum working isolation voltage (UCC33420, product page)"],
                 ["No-load quiescent current", f"typically {quiet} mA (product page)"],
                 ["Efficiency", f"typically {eff}% (product page)"],
                 ["Boost switching frequency", "about 1.6 MHz under heavy loads (product page)"],
                 ["Size", f"{size} in, breadboard-compatible 0.1 in pitch holes (product page)"]],
        parts=[part("iso", "UCC33420 isolated DC-DC module" + ("s" if nboards == 2 else ""), "Texas Instruments isolated power module" + (", two stacked in series," if nboards == 2 else "") + " that crosses the isolation barrier (product page)."),
               part("boost", "Boost regulator", "Raises the isolated rail to the output voltage on the output side.")],
        gotchas=["GNDI and GNDO are not connected. That is the point: do not tie them together if you need the isolation, and tie GNDO to the ground of what you power.",
                 "It has no reverse-voltage protection. A reversed 5 V input can destroy it (product page).",
                 f"Efficiency is only about {eff}%, so it draws far more input current than output (about {iin} mA in for {iout} mA out).",
                 "Output currents are shared: the maximum for one output assumes the others are unused."],
        model_notes=f"Pin names and order from Pololu's pinout picture {pic} (left EN/FLT, VIN, GNDI; right " + ("10V (out), " if has10 else "") + "5V (out), VOUT, GNDO) on a 0.1 in pitch. Board size is from the product page; the rows are placed by eye from the picture so they may be shifted up to 1 mm. The modules and boost IC are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: U5Z{tag}", PRODUCT + str(num), "input, outputs, isolation, quiescent current, pin table, size"),
                 S(f"Pololu U5Z pinout (picture {pic})", IMG + pic + ".1200.jpg", "pin names and positions")],
        code=dict(title="Read the isolated 5 V output", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[UNO_W("GNDO", "GND_1"), UNO_W("V5", "A0")],
    )
    ly = [1.27, -1.27, -3.81]
    pads = [("EN_FLT", -11.4, ly[0], -14.4, ly[0], True), ("VIN", -11.4, ly[1], -14.4, ly[1], True), ("GNDI", -11.4, ly[2], -14.4, ly[2], True)]
    ry = [3.81, 1.27, -1.27, -3.81] if has10 else [1.27, -1.27, -3.81]
    for p, y in zip(right, ry):
        pads.append((p["id"], 11.4, y, 14.4, y, True))
    H = 11.43 if has10 else 10.16
    chips = [("iso", 6.5, 3.4, 1.3, -3.0, 2.0, "")] if nboards == 1 else [("iso", 6.5, 3.4, 1.3, -3.0, 3.0, ""), ("iso2", 6.5, 3.4, 1.3, -3.0, -1.2, "")]
    run(cid, 25.4, H, pads, chips + [("boost", 2.2, 2.8, 1.0, 3.0, 0.0, "")], [], [("iso", -3.0, 2.0, BT + 1.3), ("boost", 3.0, 0.0, BT + 1.0)],
        f"U5Z{tag} isolated step-up regulator (Pololu {num}).", data, pins, "read_5v_out", ISO_SKETCH)


u5z("pololu-u5z6f12", 5759, "6F12", 12, 100, 5, 50, 500, "0.4 x 1.0", 1, "0J14177", False, None)
u5z("pololu-u5z9f12", 5767, "9F12", 12, 125, 10, 50, 600, "0.45 x 1.0", 2, "0J14254", True, None)
u5z("pololu-u5z9f24", 5770, "9F24", 24, 50, 10, 45, 550, "0.45 x 1.0", 2, "0J14254", True, None)

# ================================================================ power multiplexer carriers
MUX1_SKETCH = """
// FPF1320 power multiplexer: choose the source with SEL and read VOUT.
// Wiring: GND -> Uno GND, SEL -> D2, VOUT -> A0. Put one 1.5 V to 5.5 V supply on VINA and the other on VINB
// (leave USB unplugged if VINB is used: it is tied to VBUS by default).
// Driving SEL low selects VINA, high selects VINB (product page).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
}

void loop() {
  digitalWrite(2, LOW);                 // VINA
  delay(1000);
  Serial.print("VINA selected, VOUT = ");
  Serial.println(analogRead(A0) * 5.0 / 1023.0, 2);
  digitalWrite(2, HIGH);                // VINB
  delay(1000);
  Serial.print("VINB selected, VOUT = ");
  Serial.println(analogRead(A0) * 5.0 / 1023.0, 2);
}
"""

MUX2_SKETCH = """
// TPS2113A power multiplexer: report which input feeds OUT.
// Wiring: GND -> Uno GND, STAT -> D2 (open-drain, pulled up to OUT on the board), OUT -> A0.
// STAT drives low when IN1 is selected and is pulled up to OUT when IN2 is selected (product page).
// Power IN1 and IN2 from supplies between 2.8 V and 5.5 V.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT);
}

void loop() {
  Serial.print(digitalRead(2) ? "IN2 selected, OUT = " : "IN1 selected, OUT = ");
  Serial.println(analogRead(A0) * 5.0 / 1023.0, 2);
  delay(500);
}
"""

FPF_PINS = [
    P_("GND_L1", "GND", "gnd", "Ground (left side, top). All GND pins, the USB shield and the USB ground are one net."),
    P_("VINA", "VINA", "power", "Power supply input A, 1.5 V to 5.5 V (product page pinout).", accepts=[1.5, 5.5]),
    P_("VINB", "VINB", "power", "Power supply input B, 1.5 V to 5.5 V. Tied to VBUS by default through a solder jumper, and this rail is the preferred one (product page).", accepts=[1.5, 5.5]),
    P_("GND_L2", "GND", "gnd", "Ground (left side, bottom)."),
    P_("EN", "EN", "sig_in", "Enable: driven low it disconnects VOUT from both inputs. Pulled up through 100 kOhm and diodes to both inputs, so it is on whenever either supply is present (product page)."),
    P_("GND_R1", "GND", "gnd", "Ground (right side, top)."),
    P_("VOUT", "VOUT", "lead", "Multiplexed power output, up to 1.5 A (product page)."),
    P_("DM", "D-", "io", "USB D- line, broken out from the Micro-B connector (product page)."),
    P_("DP", "D+", "io", "USB D+ line, broken out from the Micro-B connector."),
    P_("ID", "ID", "io", "USB ID line, broken out from the Micro-B connector."),
    P_("GND_R2", "GND", "gnd", "Ground (right side, lower)."),
    P_("SEL", "SEL", "sig_in", "Source select: below 0.65 V selects VINA, above 1.15 V selects VINB. Pulled up to VINB through 100 kOhm, so VINB is chosen whenever it is present (product page)."),
]
fpf = dict(
    name="FPF1320 Power Multiplexer Carrier with USB Micro-B Connector (Pololu 2594)", category="module",
    summary="Switches a load between two 1.5 V to 5.5 V sources, up to 1.5 A, with USB as the preferred source and a Micro-B breakout.",
    interfaces=[], camera=[16, 24, 36],
    specs=[["Input voltage", "1.5 V to 5.5 V on VINA and VINB (product page)"],
           ["Maximum output current", "1.5 A (product page)"],
           ["Select thresholds", "SEL below 0.65 V selects VINA, above 1.15 V selects VINB (product page)"],
           ["Size", "0.8 x 0.55 x 0.15 in, weight 0.8 g (specs page)"]],
    parts=[part("chip", "FPF1320 power switch", "Fairchild dual-input single-output power switch in a 1 mm x 1.5 mm BGA package (product page)."),
           part("usb", "USB Micro-B connector", "Supplies VBUS, which is tied to VINB by default; D-, D+ and ID are broken out.")],
    gotchas=["By default VBUS is tied to VINB, so any external supply must go on VINA. Putting one on VINB shorts it to USB power when USB is plugged in (product page warning).",
             "The output briefly drops to about 1 V when VINB disappears and the mux changes to VINA, because SEL is pulled up to VINB. A resistor from SEL to GND lowers the switch-over point (product page).",
             "There are only two independent inputs: VINA and VINB/VBUS share the same rail unless you cut the solder jumper.",
             "The page marks this board as not recommended for new designs."],
    model_notes="Pin names and positions from Pololu's pinout picture 0J5107 (left: GND, VINA, VINB, GND around the USB connector; right: EN, GND, VOUT, D-, D+, ID, GND, SEL) on a 0.1 in pitch; board size 0.8 x 0.55 in is from the specs page. The VBUS/VINA/VINB solder-jumper pads are not modelled. The chip and USB connector are placed by eye: approximate.",
    sources=[S("Pololu product 2594: FPF1320 power multiplexer carrier", PRODUCT + "2594", "pin table, voltage and current, SEL and EN behaviour"),
             S("Pololu product 2594: specs page", PRODUCT + "2594/specs", "board size and weight"),
             S("Pololu FPF1320 carrier pinout (picture 0J5107)", IMG + "0J5107.1200.jpg", "pin names and positions")],
    code=dict(title="Pick a source with SEL", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_L1", "GND_1"), UNO_W("SEL", "D2"), UNO_W("VOUT", "A0")],
)
fl = ["GND_L1", "VINA", None, None, None, None, "VINB", "GND_L2"]
fr = ["EN", "GND_R1", "VOUT", "DM", "DP", "ID", "GND_R2", "SEL"]
fpf_pads = cols(fl, fr, -5.08, 5.08, 8.89)
run("pololu-fpf1320-mux", 14.0, 20.3, fpf_pads, [("chip", 2.0, 2.0, 0.5, 2.0, 0.0, ""), ("usbc", 5.6, 6.5, 2.7, -2.2, -1.0, "")], [],
    [("chip", 2.0, 0.0, BT + 0.5), ("usb", -2.2, -1.0, BT + 2.7)], "FPF1320 power multiplexer carrier (Pololu 2594).", fpf, FPF_PINS, "mux_select", MUX1_SKETCH)

TPS_PINS = [
    P_("GND_L1", "GND", "gnd", "Ground (left side, top). All GND pins, the USB shield and the USB ground are one net."),
    P_("IN2", "IN2", "power", "Secondary power switch input, 2.8 V to 5.5 V (product page).", accepts=[2.8, 5.5]),
    P_("IN1_A", "IN1", "power", "Primary power switch input, 2.8 V to 5.5 V (works down to 1.5 V if IN2 is above 2.8 V). Tied to VBUS by default through a solder jumper (product page).", accepts=[1.5, 5.5]),
    P_("IN1_B", "IN1", "power", "Second IN1 pin, same net: a convenient place for the VSNS threshold resistor (product page).", accepts=[1.5, 5.5]),
    P_("GND_L2", "GND", "gnd", "Ground (left side, bottom)."),
    P_("STAT", "STAT", "io", "Status output: drives low when IN1 is selected and is pulled up to OUT through 100 kOhm when IN2 is selected (product page)."),
    P_("GND_R1", "GND", "gnd", "Ground (right side, top)."),
    P_("OUT", "OUT", "lead", "Multiplexed power output, up to 2 A (product page)."),
    P_("DM", "D-", "io", "USB D- line, broken out from the Micro-B connector."),
    P_("DP", "D+", "io", "USB D+ line, broken out from the Micro-B connector."),
    P_("ID", "ID", "io", "USB ID line, broken out from the Micro-B connector."),
    P_("GND_R2", "GND", "gnd", "Ground (right side, lower)."),
    P_("ILIM", "ILIM", "analog", "Current-limit input: the on-board 1 kOhm to GND sets 0.5 A; an external resistor to GND raises the limit up to 2 A (product page)."),
    P_("EN", "EN", "sig_in", "Enable, active low: driven high it disconnects OUT from both inputs. Pulled low through 100 kOhm, so on by default (product page)."),
    P_("VSNS", "VSNS", "sig_in", "Switching control: above 0.8 V it holds IN1 selected; otherwise OUT follows the higher of IN1 and IN2. Pulled low through 20 kOhm (autoswitching by default) (product page)."),
]
tps = dict(
    name="TPS2113A Power Multiplexer Carrier with USB Micro-B Connector (Pololu 2596)", category="module",
    summary="Autoswitching power mux for two 2.8 V to 5.5 V sources, adjustable current limit up to 2 A, switching threshold and status output; USB Micro-B breakout.",
    interfaces=[], camera=[18, 28, 40],
    specs=[["Input voltage", "2.8 V to 5.5 V on IN1 and IN2 (product page)"],
           ["Maximum output current", "2 A, default current limit 0.5 A (product page)"],
           ["Autoswitching", "selects the higher input; VSNS above 0.8 V holds IN1 (product page)"],
           ["Size", "1 x 0.55 x 0.15 in, weight 0.9 g (specs page)"]],
    parts=[part("chip", "TPS2113A power multiplexer", "Texas Instruments autoswitching power mux with adjustable current limit and switching threshold (product page)."),
           part("usb", "USB Micro-B connector", "Supplies VBUS, tied to IN1 by default; D-, D+ and ID are broken out.")],
    gotchas=["By default VBUS is tied to IN1, so an external supply must go on IN2. Connecting one to IN1 shorts it to USB power (product page warning).",
             "The default current limit is only 0.5 A (1 kOhm on ILIM). Add a resistor from ILIM to GND, 330 ohm for 2 A, if the load needs more (product page).",
             "STAT is open-drain style: low means IN1 is selected, and it is pulled up to OUT, so OUT can be above a 3.3 V board's limit.",
             "There are only two independent inputs: IN1 and VBUS share a rail unless you cut the solder jumper."],
    model_notes="Pin names and positions from Pololu's pinout picture 0J5496 (left: GND, IN2, IN1, IN1, GND; right: STAT, GND, OUT, D-, D+, ID, GND, ILIM, EN, VSNS) on a 0.1 in pitch; board size 1 x 0.55 in is from the specs page. The VBUS/IN1/IN2 solder-jumper pads are not modelled. The chip and USB connector are placed by eye: approximate.",
    sources=[S("Pololu product 2596: TPS2113A power multiplexer carrier", PRODUCT + "2596", "pin table, voltage and current, VSNS, ILIM, EN, STAT behaviour"),
             S("Pololu product 2596: specs page", PRODUCT + "2596/specs", "board size and weight"),
             S("Pololu TPS2113A carrier pinout (picture 0J5496)", IMG + "0J5496.1200.jpg", "pin names and positions")],
    code=dict(title="Report the selected input", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_L1", "GND_1"), UNO_W("STAT", "D2")],
)
tl = ["GND_L1", "IN2", None, None, None, None, None, "IN1_A", "IN1_B", "GND_L2"]
tl = ["GND_L1", "IN2", None, None, None, None, "IN1_A", "IN1_B", "GND_L2"]
tr = ["STAT", "GND_R1", "OUT", "DM", "DP", "ID", "GND_R2", "ILIM", "EN", "VSNS"]
# left column rows (pitch 2.54 from y0 = 11.43): GND 11.43, IN2 8.89, IN1 -6.35, IN1 -8.89, GND -11.43
tps_pads = cols(tr[:0], tr, -5.08, 5.08, 11.43)
tps_pads += [("GND_L1", -5.08, 11.43, -8.08, 11.43, True), ("IN2", -5.08, 8.89, -8.08, 8.89, True), ("IN1_A", -5.08, -6.35, -8.08, -6.35, True),
             ("IN1_B", -5.08, -8.89, -8.08, -8.89, True), ("GND_L2", -5.08, -11.43, -8.08, -11.43, True)]
run("pololu-tps2113a-mux", 14.0, 25.4, tps_pads, [("chip", 4.0, 3.2, 1.1, 2.0, -3.0, ""), ("usbc", 5.6, 6.5, 2.7, -2.2, 0.5, "")], [],
    [("chip", 2.0, -3.0, BT + 1.1), ("usb", -2.2, 0.5, BT + 2.7)], "TPS2113A power multiplexer carrier (Pololu 2596).", tps, TPS_PINS, "mux_status", MUX2_SKETCH)
