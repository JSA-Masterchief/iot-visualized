"""Batch: Pololu parts (part 9): U3V16Fx (7), U3V40Fx (5) and U3V70Fx (6) fixed step-up regulators.
Also holds the helpers (build, pxpads, P_, run ...) that batch_pololu_10 and later import; the parts are only written when this file is run.

Facts from the Pololu product pages; pin names and positions from
Pololu's labelled pictures (ids named per part). Chips are placed by eye (approximate).

    python tools/gen/batch_pololu_9.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PRODUCT = "https://www.pololu.com/product/"
IMG = "https://a.pololu-files.com/picture/"
BT = 1.6
PCB_GREEN = (0.04, 0.32, 0.10)
UNO = "arduino-uno-r3"


def build(W, H, pads, chips=(), labels=(), parts_at=(), doc="", color=PCB_GREEN):
    """pads: (pid, x, y, ax, ay, male). chips: (name, w, h, d, x, y, label). labels: (text, size, x, y)."""
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb", {color}, 0, .5), 0.0)']
    for k, (pid, x, y, ax, ay, male) in enumerate(pads):
        L.append(f'kit.cyl("pad", 0.85, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        if male:
            L.append(f'kit.male_pin("h{k}", {x:.3f}, {y:.3f}, BT, P["gold"], P["plastic"])')
        L.append(f'kit.pin_anchor("{pid}", {ax:.3f}, {ay:.3f}, BT + 0.8)')
    for nm, w, h, d, x, y, label in chips:
        L.append(f'kit.box("{nm}", {w}, {h}, {d}, {x}, {y}, BT, P["ic"], 0.05)')
        if label:
            L.append(f'fam.chip_text("{label}", {min(w, h) * 0.2:.2f}, {x}, {y}, BT + {d} + 0.01)')
    for text, size, x, y in labels:
        L.append(f'kit.text("{text}", {size}, {x}, {y}, BT + 0.02, P["silk"])')
    for pid, x, y, z in parts_at:
        L.append(f'kit.part_anchor("{pid}", {x}, {y}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def cols(left, right, xl, xr, y0, pitch=2.54, d=3.0):
    """Two-column pads; names top to bottom (None skips a row)."""
    out = []
    for i, nm in enumerate(left):
        if nm:
            y = y0 - i * pitch
            out.append((nm, xl, y, xl - d, y, True))
    for i, nm in enumerate(right):
        if nm:
            y = y0 - i * pitch
            out.append((nm, xr, y, xr + d, y, True))
    return out


def pxpads(items, cx, cy, s, d=3.0, male=True):
    """items: (pid, px, py[, (dx, dy)]) in picture pixels; (cx, cy) = board centre pixel; s = pixels per mm."""
    out = []
    for it in items:
        pid, px, py = it[:3]
        x, y = (px - cx) / s, (cy - py) / s
        if len(it) > 3:
            ax, ay = x + it[3][0], y + it[3][1]
        else:
            ax, ay = x + (d if x > 0 else -d), y
        out.append((pid, round(x, 2), round(y, 2), round(ax, 2), round(ay, 2), male))
    return out


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def specs_src(n, label):
    return S(f"Pololu product {n}: specs page", PRODUCT + f"{n}/specs", "board size, weight, key specs table")


def run(cid, W, H, pads, chips, labels, parts_at, doc, data, pins, sketch_name, sketch, color=PCB_GREEN):
    assert sorted(p[0] for p in pads) == sorted(p["id"] for p in pins), cid
    b = build(W, H, pads, chips, labels, parts_at, doc, color)
    emit(cid, b, dict(data, pins=pins, parts=data["parts"]), sketch_name, sketch)

BOOST_SKETCH = """
// Measure the regulator output on A0 and print it. The Uno's ADC reads 0 to 5 V, so a divider is used when VOUT is above 5 V.
// Wiring: regulator GND -> Uno GND, VOUT -> A0 (through the divider below if the output is above 5 V).
// Divider: VOUT -- R1 -- A0 -- 10 kOhm -- GND, with R1 = __R1__ kOhm (ratio __RATIO__).
// The regulator input comes from your own source (__VIN__); never feed it from the Uno's 5 V pin if that would put VIN above VOUT.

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


def boost_sketch(vout, vin_text):
    r = 1 if vout <= 5 else {6: 2, 7.5: 2, 9: 3, 12: 4, 15: 5}[vout]
    return BOOST_SKETCH.replace("__RATIO__", str(r)).replace("__R1__", str((r - 1) * 10)).replace("__VIN__", vin_text)


def boost_wiring(vout, gnd):
    w = [UNO_W(gnd, "GND_1")]
    if vout <= 5:
        w.append(UNO_W("VOUT", "A0"))
    return w


def fmt(v):
    return f"{v:g}"


def u3v16(cid, num, tag, vout, cur):
    pins = [
        P_("VIN", "VIN", "power", "Input voltage. It must be at least 2.7 V to start; once running it can fall to 1.3 V. Keep it at or below 16 V, and below VOUT if you do not want the input to show up on the output (product page, connections).", accepts=[1.3, 16]),
        P_("GND", "GND", "gnd", "Ground for input and output. This pad is square on the board."),
        P_("VOUT", "VOUT", "power", f"Regulated {fmt(vout)} V output with 4% accuracy. Soft start; no short-circuit protection (product page).", volts=vout),
    ]
    data = dict(
        name=f"{fmt(vout)}V Step-Up Voltage Regulator U3V16{tag} (Pololu {num})", category="power",
        summary=f"Tiny boost regulator: 1.3 V to 16 V in (2.7 V to start), {fmt(vout)} V out, about {cur} A of input current.",
        interfaces=[], camera=[8, 12, 20],
        specs=[["Output", f"{fmt(vout)} V with 4% accuracy (product page)"],
               ["Input", "1.3 V to 16 V, minimum start-up voltage 2.7 V (product page)"],
               ["Continuous input current", f"typically up to around {cur} A, 2 A switch current limit (product page)"],
               ["Efficiency", "typically 85% to 95% (product page)"],
               ["Switching frequency", "about 1.2 MHz under heavy loads (product page)"],
               ["No-load quiescent current", "typically under 1 mA (product page)"],
               ["Size", "0.52 x 0.32 x 0.1 in, 13.1 x 8.1 x 3 mm, weight 0.4 g (product page)"]],
        parts=[part("boost", "Boost converter IC", "The small switching regulator IC (product page: 2 A switch current limit)."),
               part("coil", "Inductor", "Stores energy each cycle and releases it at the higher output voltage.")],
        gotchas=["There is no reverse-voltage protection and no short-circuit protection. A reversed battery or an output short can destroy it (product page).",
                 "It cannot disconnect the load: if VIN is above the set VOUT, the input voltage passes straight through to the output (product page, connections).",
                 "All seven U3V16Fx versions look the same: only the markings differ. Label the one you use.",
                 f"Labels are on the back of the board; the pin order seen from the component side is VIN, GND, VOUT. The output is {fmt(vout)} V: check the load can take it."],
        model_notes=f"Pin order from Pololu's U3V16Fx pinout picture (0J11848) and the board size 0.515 x 0.32 in from its dimension picture (0J11844). The pads sit on a 0.1 in pitch read from the photo; the coil and chip are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: U3V16{tag}", PRODUCT + str(num), "voltage, current, efficiency, size, connections"),
                 S("Pololu U3V16Fx pinout (picture 0J11848)", IMG + "0J11848.1200.jpg", "pin names VIN, GND, VOUT"),
                 S("Pololu U3V16Fx bottom view with dimensions (picture 0J11844)", IMG + "0J11844.1200.jpg", "board size 0.515 x 0.32 in")],
        code=dict(title="Print the output voltage", fqbn="arduino:avr:uno", libraries=[]),
        wiring=boost_wiring(vout, "GND"),
    )
    pads = [("VIN", 5.0, 2.54, 8.0, 2.54, True), ("GND", 5.0, 0.0, 8.0, 0.0, True), ("VOUT", 5.0, -2.54, 8.0, -2.54, True)]
    run(cid, 13.1, 8.1, pads, [("boost", 3.0, 2.2, 1.0, 0.8, -0.5, "")], [], [("boost", 0.8, -0.5, BT + 0.8), ("coil", -3.0, 0.5, BT + 1.5)],
        f"U3V16{tag} step-up regulator (Pololu {num}).", data, pins, "read_vout", boost_sketch(vout, "1.3 V to 16 V"))


def u3v40(cid, num, tag, vout, c1, c2, eff):
    pins = [
        P_("EN", "EN", "sig_in", "Enable, pulled up to VIN through 30 kOhm on the board. Drive it below 0.4 V to disable the regulator; the input still passes to the output (product page)."),
        P_("VIN_1", "VIN", "power", f"Input, at least 2.7 V to start, down to 0.8 V once running; keep it at or below VOUT ({fmt(vout)} V) (product page). Same net as the other VIN pin.", accepts=[1.3, vout]),
        P_("VIN_2", "VIN", "power", "Second VIN pin, same net. Each header pin is rated for 3 A, so use both for a heavy load (product page).", accepts=[1.3, vout]),
        P_("GND_1", "GND", "gnd", "Ground. Same net as the other GND pin."),
        P_("GND_2", "GND", "gnd", "Second GND pin, same net, for current sharing (product page)."),
        P_("VOUT", "VOUT", "power", f"Regulated {fmt(vout)} V output, 4% accuracy, with soft start and no short-circuit protection (product page).", volts=vout),
    ]
    data = dict(
        name=f"{fmt(vout)}V Step-Up Voltage Regulator U3V40{tag} (Pololu {num})", category="power",
        summary=f"High-current boost regulator: 1.3 V to {fmt(vout)} V in, {fmt(vout)} V out, 9.5 A switch, with an enable pin.",
        interfaces=[], camera=[14, 20, 32],
        specs=[["Output", f"{fmt(vout)} V with 4% accuracy (product page)"],
               ["Input", f"1.3 V to {fmt(vout)} V, minimum start-up voltage 2.7 V (product page)"],
               ["Input current", f"instantaneous up to 9.5 A, up to {c1} A for several seconds, up to {c2} A for prolonged durations (product page)"],
               ["Efficiency", f"typically {eff} (product page)"],
               ["Switching frequency", "about 600 kHz under heavy loads (product page)"],
               ["No-load quiescent current", "typically under 2 mA (product page)"],
               ["Size", "0.6 x 0.6 x 0.22 in, 15.2 x 15.2 x 5.6 mm, weight 1.5 g (product page)"]],
        parts=[part("boost", "Boost converter IC", "The switching regulator with a 9.5 A switch (product page)."),
               part("coil", "Inductor", "The 1.8 uH inductor (marked 1R8) that carries the input current.")],
        gotchas=["VIN must stay at or below VOUT: a higher input shows up on the output, which can damage the load and the regulator (product page).",
                 "EN low switches the regulator off, but the input still passes straight through to VOUT: it cannot disconnect the load (product page).",
                 "No reverse-voltage and no short-circuit protection. Each header pin is rated for 3 A, so use both VIN pins and both GND pins above that.",
                 "Below 1.3 V on VIN an external source must keep the controller supplied (product page, connections); start it from at least 2.7 V."],
        model_notes="Pin order from Pololu's U3V40Fx pinout picture (0J11525), read as seen from the component side with the pins on the left: EN, VIN, VIN, GND, GND, VOUT on a 0.1 in pitch. Board size 15.2 x 15.2 mm is from the product page. The coil and chip are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: U3V40{tag}", PRODUCT + str(num), "voltage, current, efficiency, size, enable and connections"),
                 S("Pololu U3V40Fx pinout diagram (picture 0J11525)", IMG + "0J11525.1200.jpg", "pin names EN, VIN, VIN, GND, GND, VOUT")],
        code=dict(title="Print the output voltage", fqbn="arduino:avr:uno", libraries=[]),
        wiring=boost_wiring(vout, "GND_1"),
    )
    pads = [("EN", -6.3, 6.35, -9.3, 6.35, True), ("VIN_1", -6.3, 3.81, -9.3, 3.81, True), ("VIN_2", -6.3, 1.27, -9.3, 1.27, True),
            ("GND_1", -6.3, -1.27, -9.3, -1.27, True), ("GND_2", -6.3, -3.81, -9.3, -3.81, True), ("VOUT", -6.3, -6.35, -9.3, -6.35, True)]
    run(cid, 15.2, 15.2, pads, [("boost", 3.2, 3.2, 0.9, 1.0, -2.0, ""), ("coil", 5.2, 5.2, 2.5, 3.8, 4.8, "")],
        [], [("boost", 1.0, -2.0, BT + 0.9), ("coil", 3.8, 4.8, BT + 2.5)],
        f"U3V40{tag} step-up regulator (Pololu {num}).", data, pins, "read_vout", boost_sketch(vout, f"1.3 V to {fmt(vout)} V"))


def u3v70(cid, num, tag, vout, pic, c1, c2):
    pins = [
        P_("ENABLE", "ENABLE", "sig_in", "Enable input, pulled up to the reverse-protected VIN through 100 kOhm. Drive it below 0.4 V to turn off the power to the load (true shutdown) (product page)."),
        P_("GND_L", "GND", "gnd", "Ground at the VIN end (large terminal-block hole with two small 0.1 in holes). Same net as the other GND."),
        P_("VIN", "VIN", "power", f"Input, 2.9 V to {fmt(vout)} V. It must stay at or below VOUT; the board has reverse-voltage protection (product page).", accepts=[2.9, vout]),
        P_("GND_R", "GND", "gnd", "Ground at the VOUT end (square pad). Same net as the other GND."),
        P_("VOUT", "VOUT", "power", f"Regulated {fmt(vout)} V output with 4% accuracy; short-circuit protection with hiccup recovery (product page).", volts=vout),
    ]
    data = dict(
        name=f"{fmt(vout)}V Step-Up Voltage Regulator U3V70{tag} (Pololu {num})", category="power",
        summary=f"10 A switch boost regulator with true shutdown and reverse-voltage protection: 2.9 V to {fmt(vout)} V in, {fmt(vout)} V out.",
        interfaces=[], camera=[30, 30, 50],
        specs=[["Output", f"{fmt(vout)} V with 4% accuracy (product page)"],
               ["Input", f"2.9 V to {fmt(vout)} V (product page)"],
               ["Input current", f"instantaneous up to 10 A, up to {c1} A for several seconds, up to {c2} A for prolonged durations (product page)"],
               ["Efficiency", "typically 80% to 95% (product page)"],
               ["Protections", "reverse voltage, short circuit with hiccup recovery, over-temperature, under-voltage lockout 2.4 V falling and 2.8 V rising (product page)"],
               ["Size", "1.6 x 0.6 x 0.18 in, 40.6 x 15.2 x 4.6 mm, weight 3.5 g (product page)"]],
        parts=[part("boost", "Boost converter IC", "The switching controller, with a 10 A cycle-by-cycle current limit (product page)."),
               part("coil", "Inductor", "The 2.2 uH power inductor (marked 2R2)."),
               part("holes", "Mounting holes", "Two holes for #2 or M2 screws (product page).")],
        gotchas=["VIN must not exceed VOUT: a higher input shows up on the output (product page).",
                 "ENABLE low truly disconnects the load, unlike the smaller U3V16 and U3V40 boosts (product page).",
                 "Each connection has one large terminal-block hole and two small 0.1 in holes; the two GND holes on one end are the same net as the one on the other end.",
                 "The input must reach at least 2.9 V for the regulator to run; the under-voltage lockout is 2.4 V falling and 2.8 V rising."],
        model_notes=f"Pin names from Pololu's pinout picture {pic} for this version; the layout is the same for every U3V70Fx. Positions of the large holes were scaled by eye from that picture against the 1.6 x 0.6 in board size (dimension picture 0J9082), so they are within about 1 mm. Only the large holes are modelled: the small 0.1 in holes are not. The coil and chips are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: U3V70{tag}", PRODUCT + str(num), "voltage, current, efficiency, protections, size, enable"),
                 S(f"Pololu U3V70{tag} pinout diagram (picture {pic})", IMG + pic + ".1200.jpg", "pin names ENABLE, GND, VIN, GND, VOUT"),
                 S("Pololu U3V70x bottom view with dimensions (picture 0J9082)", IMG + "0J9082.1200.jpg", "board size 1.6 x 0.6 in")],
        code=dict(title="Print the output voltage", fqbn="arduino:avr:uno", libraries=[]),
        wiring=boost_wiring(vout, "GND_L"),
    )
    pads = [("ENABLE", -15.1, 4.0, -15.1, 7.3, False), ("GND_L", -17.9, -0.2, -20.5, -0.2, False), ("VIN", -17.9, -4.6, -20.5, -4.6, False),
            ("GND_R", 17.5, 5.1, 20.5, 5.1, False), ("VOUT", 17.5, 0.4, 20.5, 0.4, False)]
    run(cid, 40.6, 15.2, pads, [("boost", 4.0, 4.0, 0.9, 0.5, 0.0, ""), ("coil", 7.5, 7.0, 3.0, -7.0, 1.0, "")],
        [], [("boost", 0.5, 0.0, BT + 0.9), ("coil", -7.0, 1.0, BT + 3.0), ("holes", -17.9, 5.8, BT)],
        f"U3V70{tag} step-up regulator (Pololu {num}).", data, pins, "read_vout", boost_sketch(vout, f"2.9 V to {fmt(vout)} V"))


if __name__ == "__main__":
    for num, tag, v, cur in [(4940, "F3", 3.3, "1.6"), (4941, "F5", 5, "1.6"), (4942, "F6", 6, "1.6"), (4943, "F7", 7.5, "1.6"),
                             (4944, "F9", 9, "1.6"), (4945, "F12", 12, "1.5"), (4946, "F15", 15, "1.4")]:
        u3v16(f"pololu-u3v16{tag.lower()}", num, tag, v, cur)
    for num, tag, v, c1, c2, eff in [(4012, "F5", 5, "4.5", "4", "90% to 95%"), (4013, "F6", 6, "4.5", "4", "90% to 95%"),
                                     (4014, "F7", 7.5, "4.5", "4", "90% to 95%"), (4015, "F9", 9, "4", "3.5", "90% to 95%"),
                                     (4016, "F12", 12, "4", "3.5", "85% to 95%")]:
        u3v40(f"pololu-u3v40{tag.lower()}", num, tag, v, c1, c2, eff)
    for num, tag, v, pic, c1, c2 in [(2891, "F5", 5, "0J9098", "8", "7"), (2892, "F6", 6, "0J9100", "8", "7"), (2893, "F7", 7.5, "0J9102", "8", "7"),
                                     (2894, "F9", 9, "0J9104", "8", "7"), (2895, "F12", 12, "0J9106", "7", "6"), (2896, "F15", 15, "0J9108", "7", "6")]:
        u3v70(f"pololu-u3v70{tag.lower()}", num, tag, v, pic, c1, c2)
