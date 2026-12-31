"""Batch: Pololu parts (part 8): Tic T500 (3135), T825 (3131), T834 (3133) stepper controllers; ACS724 current sensor
carriers (4040, 4041, 4042, 4043, 4047); ACS711 current sensor carriers (2452, 2453).

Facts from the Pololu product pages and the Tic user's guide (pololu.com/docs/0J71); pin names and positions from
Pololu's labelled pictures (ids named per part). Chips are placed by eye (approximate).

    python tools/gen/batch_pololu_8.py      (from the repo root; writes components/<id>/)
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
CAM = [16, 22, 34]

# ================================================================ Tic T500 / T825 / T834
TIC_SKETCH = """
// Tic stepper controller over TTL serial: move to position 200, wait, then back to 0. Repeats.
// Wiring: Uno D10 (RX) <- Tic TX, Uno D11 (TX) -> Tic RX, Uno GND -> Tic GND. The Tic is powered on VIN and USB.
// Needs the Pololu Tic library (Library Manager name: Tic). The motor must be wired to A1/A2/B1/B2 before VIN is powered.

#include <SoftwareSerial.h>
#include <Tic.h>

SoftwareSerial ticSerial(10, 11);
TicSerial tic(ticSerial);

void waitForPosition(int32_t target) {
  do {
    tic.resetCommandTimeout();
    delay(20);
  } while (tic.getCurrentPosition() != target);
}

void setup() {
  ticSerial.begin(9600);
  delay(20);
  tic.exitSafeStart();
}

void loop() {
  tic.setTargetPosition(200);
  waitForPosition(200);
  tic.setTargetPosition(0);
  waitForPosition(0);
}
"""


def tic_pins(vin, motor_order):
    p = [
        P_("ERR", "ERR", "sig_out", "Error output: normally pulled low, driven high when an error is stopping the motor. Connect to a 5 V-tolerant microcontroller input (Tic user's guide 4.5).", drives_v=5.0),
        P_("RST", "RST", "sig_in", "Active-low reset, wired straight to the microcontroller reset with a 10 kOhm pull-up to 5 V. Drive low for a hard reset that also de-energizes the motor (Tic user's guide 4.5)."),
        P_("SCL", "SCL", "io", "I2C clock; also pin-configurable as user input or potentiometer power. Pull-up enabled by default for serial/I2C control modes (user's guide 5.5)."),
        P_("SDA_AN", "SDA/AN", "io", "I2C data; also the analog input in analog control modes (user's guide 5.5)."),
        P_("GND_1", "GND", "gnd", "Ground on the logic side (left edge)."),
        P_("TX", "TX", "sig_out", "TTL serial output, non-inverted 0 V / 5 V. Integrated 100 kOhm pull-up to 5 V and a series resistor (user's guide 4.5).", drives_v=5.0),
        P_("RX", "RX", "sig_in", "TTL serial input, 5 V logic with a 100 kOhm pull-up to 5 V. At least 4 V is guaranteed high; 3.3 V signals typically work (user's guide 4.5)."),
        P_("RC", "RC", "sig_in", "RC hobby servo pulse input; always pulled down (user's guide 5.5)."),
        P_("V5", "5V", "power", "Regulated 5 V logic output, from the USB bus or from a regulator on VIN (whichever is connected). Limited current: see the user's guide 5.8 table (about 70 mA at best).", volts=5.0),
        P_("GND_2", "GND", "gnd", "Ground on the logic side (left edge, bottom)."),
        P_("STEP", "STEP", "sig_in", "Direct driver access: STEP input of the stepper driver IC, for use when the Tic is not controlling motion (product page pinout picture)."),
        P_("DIR", "DIR", "sig_in", "Direct driver access: DIR input of the stepper driver IC (product page pinout picture)."),
        P_("GND_3", "GND", "gnd", "Ground (top-edge pad, next to VM)."),
        P_("VM", "VM", "lead", "Reverse-protected VIN access: motor power after the reverse-voltage protection (product page pinout picture)."),
        P_("VIN", "VIN", "power", f"Motor power supply input, {vin[0]:g} V to {vin[1]:g} V (product page).", accepts=list(vin)),
        P_("GND_4", "GND", "gnd", "Ground on the motor-power side (next to VIN)."),
    ]
    for m in motor_order:
        p.append(P_(m, m, "lead", f"Stepper motor terminal {m}: one coil is A1/A2 and the other B1/B2 (user's guide 4.2). Never connect or disconnect the motor while VIN is powered."))
    return p


def tic(cid, num, name, drv, pic, color, vin, amps, steps, motor_order, extra_spec, notes):
    data = dict(
        name=f"Tic {name} USB multi-interface stepper motor controller (Pololu)", category="module",
        summary=f"Stepper controller with USB, TTL serial, I2C, RC, analog and encoder inputs, built on the {drv}; {vin[0]:g} to {vin[1]:g} V, about 1.5 A per phase.",
        interfaces=["USB", "UART", "I2C", "PWM", "analog"], camera=[28, 36, 56],
        specs=[["Motor supply (VIN)", f"{vin[0]:g} V to {vin[1]:g} V (product page)"],
               ["Continuous current", f"about 1.5 A per phase without cooling; peak {amps} A per phase with extra cooling (product page)"],
               ["Driver IC", f"{drv} (product page)"],
               ["Microstepping", steps + " (product page)"],
               ["Control interfaces", "USB, TTL serial, I2C, RC pulses, analog voltage, quadrature encoder, STEP/DIR (product page)"],
               ["Maximum speed", "50,000 steps per second (product page)"],
               ["Board", "1.50 in x 1.05 in x 0.42 in (specs page)"]] + extra_spec,
        parts=[part("driver", f"{drv} stepper driver", "The stepper motor driver IC under the large heat-spreading copper pad (product page)."),
               part("usb", "USB micro-B connector", "USB connector for the free Tic Control Center software; USB alone powers the logic but not the motor (user's guide).")],
        gotchas=["Connecting or disconnecting the stepper motor while VIN is powered can destroy the driver (user's guide 4.2).",
                 "Powering it from USB only runs the logic; the motor needs VIN. When both are connected the Tic uses VIN (user's guide 5.8).",
                 "The serial pins are 5 V TTL with pull-ups; the ERR pin drives 5 V, so use a level shifter with 3.3 V microcontrollers that are not 5 V tolerant.",
                 "The 5V (out) pin is current-limited by a linear regulator that heats with VIN and the motor current; see the table in the user's guide 5.8."],
        model_notes=f"Pin names and positions come from Pololu's basic pinout diagram ({pic}): ten holes on the left edge, STEP/DIR/GND/VM along the top (the second top GND hole is drawn once), and six large pads on the right (3.5 mm pitch). Board size 1.50 x 1.05 in is from the specs page. {notes} The USB connector and driver are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: Tic {name}", PRODUCT + str(num), "voltage range, current, driver IC, interfaces"),
                 specs_src(num, ""),
                 S("Tic user's guide, 4.5 Setting up serial control", "https://www.pololu.com/docs/0J71/4.5", "ERR, RST, RX, TX pin behaviour"),
                 S("Tic user's guide, 5.5 Pin configuration", "https://www.pololu.com/docs/0J71/5.5", "SCL, SDA/AN, TX, RX, RC functions"),
                 S("Tic user's guide, 5.8 Logic power output (5V)", "https://www.pololu.com/docs/0J71/5.8", "5V (out) current"),
                 S(f"Pololu Tic {name} basic pinout diagram ({pic})", IMG + pic + ".1200.jpg", "pin names and positions")],
        code=dict(title="Move to position 200 and back over serial", fqbn="arduino:avr:uno", libraries=["Tic"]),
        wiring=[UNO_W("GND_1", "GND_1"), UNO_W("TX", "D10"), UNO_W("RX", "D11")],
    )
    L = ["ERR", "RST", "SCL", "SDA_AN", "GND_1", "TX", "RX", "RC", "V5", "GND_2"]
    pads = cols(L, [], -17.8, 17.8, 12.0)
    pads += [("STEP", -5.08, 12.6, -5.08, 15.5, True), ("DIR", -2.54, 12.6, -2.54, 15.5, True), ("GND_3", 0.0, 12.6, 0.0, 15.5, True), ("VM", 5.08, 12.6, 5.08, 15.5, True)]
    ys = [5.9, 2.4, -1.1, -4.6, -8.1, -11.6]
    for nm, y in zip(["VIN", "GND_4"] + motor_order, ys):
        pads.append((nm, 15.3, y, 18.3, y, False))
    run(cid, 38.1, 26.67, pads, [("driver", 9.0, 7.0, 0.9, 6.0, -3.0, ""), ("usbc", 7.5, 5.6, 2.6, -8.0, 11.0, "")], [("Tic", 2.2, 3.0, -9.0)],
        [("driver", 6.0, -3.0, BT + 1.5), ("usb", -8.0, 11.0, BT + 3.0)], f"Tic {name} (Pololu {num}). Pad positions from Pololu's basic pinout diagram ({pic}).",
        data, tic_pins(vin, motor_order), "serial_position", TIC_SKETCH, color=color)


tic("pololu-tic-t500", 3135, "T500", "MP6500", "0J9773", (0.55, 0.05, 0.05), (4.5, 35.0), "2.5", "full-step to 1/8-step",
    ["A2", "A1", "B1", "B2"], [["Low-voltage note", "supplies between 4.5 V and 5.5 V can lower the logic voltage and affect operation (product page)"]],
    "Motor pad order (A2, A1, B1, B2 top to bottom) is as drawn in that picture; the T825 and T834 use A1, A2, B2, B1.")
tic("pololu-tic-t825", 3131, "T825", "DRV8825", "0J7828", (0.05, 0.15, 0.55), (8.5, 45.0), "2.5", "full-step to 1/32-step",
    ["A1", "A2", "B2", "B1"], [["Reverse protection", "motor power supplies up to 40 V (product page)"]],
    "Motor pad order (A1, A2, B2, B1 top to bottom) is as drawn in that picture.")
tic("pololu-tic-t834", 3133, "T834", "DRV8834", "0J8077", (0.9, 0.9, 0.92), (2.5, 10.8), "2", "full-step to 1/32-step",
    ["A1", "A2", "B2", "B1"], [],
    "Motor pad order (A1, A2, B2, B1 top to bottom) is as drawn in that picture. Never use more than 10.8 V on VIN: it is a low-voltage controller.")

# ================================================================ ACS724 and ACS711 current sensor carriers
CS_SKETCH = """
// Read the current sensor output on A0 and print the current in amps.
// Wiring: VCC -> 5V, GND -> GND, OUT -> A0. The load current flows through IP+ and IP- (not through the Uno).
// Zero point and sensitivity are set below from the product page (Vcc = 5 V).

const float VCC = 5.0;
const float ZERO_POINT = __ZERO__;    // volts at 0 A
const float SENSITIVITY = __SENS__;   // volts per amp

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * VCC / 1023.0;
  float amps = (v - ZERO_POINT) / SENSITIVITY;
  Serial.print(v, 3);
  Serial.print(" V  ");
  Serial.print(amps, 2);
  Serial.println(" A");
  delay(500);
}
"""


def acs724(cid, num, suffix, rng, sens, zero, bidir, nameline):
    pins = [
        P_("IP_PLUS", "IP+", "lead", "Current path in (positive current flows from IP+ to IP-, the +i arrow on the silkscreen). Electrically isolated from the logic pins (product page). Intended for use below 30 V (product page)."),
        P_("IP_MINUS", "IP-", "lead", "Current path out. Large through-holes take 8 AWG wires, the next size 12 AWG (product page)."),
        P_("OUT", "OUT", "analog", f"Analog output (VIOUT): zero point {zero[0]} at Vcc = 5 V, {sens} per amp (product page). Output follows Vcc, so keep Vcc at 5 V when using an Uno ADC with a 5 V reference."),
        P_("VCC", "VCC", "power", "Sensor supply, 4.5 V to 5.5 V (product page).", accepts=[4.5, 5.5]),
        P_("GND", "GND", "gnd", "Ground. Share it with your microcontroller."),
    ]
    data = dict(
        name=f"ACS724LLCTR-{suffix} current sensor carrier {nameline} (Pololu)", category="sensor",
        summary=f"Hall-effect current sensor, {rng}, analog output, 4.5 to 5.5 V supply; the current path is isolated from the electronics.",
        interfaces=["analog"], camera=CAM,
        specs=[["Range", f"{rng} ({'bidirectional' if bidir else 'unidirectional'}) (product page)"],
               ["Sensitivity", f"{sens} per amp at Vcc = 5 V (product page)"],
               ["Zero point", f"{zero[0]} at Vcc = 5 V (Vcc / {zero[1]}) (product page)"],
               ["Supply (VCC)", "4.5 V to 5.5 V (product page)"],
               ["Bandwidth", "120 kHz, about 90 kHz on this board without extra filter capacitor (product page)"],
               ["Internal resistance", "typically 1.2 mOhm (product page)"],
               ["Board", "0.7 in x 0.8 in (specs page)"]],
        parts=[part("sensor", f"ACS724LLCTR-{suffix}", "Allegro's Hall-effect current sensor in an SOIC-8 package with an isolated current path (product page).")],
        gotchas=["Intended for use below 30 V. Do not treat it as a mains-rated current probe (product page warning).",
                 "The output and sensitivity scale with Vcc: sensitivity changes by the formula on the product page, so use a stable 5 V supply.",
                 "Only five pads matter here: IP+ and IP- (current path) and VCC, GND, OUT. A separate FILTER pad (with a ground pad next to it) lets you add a capacitor to lower the bandwidth.",
                 "Positive current is the direction of the +i arrow on the bottom silkscreen, from IP+ to IP-."],
        model_notes="Pin names come from Pololu's ACS724 pinout picture (0J10117): OUT, VCC, GND on a 0.1 in pitch strip at the right edge, IP+ and IP- on the large through-holes at the left. Size 0.7 x 0.8 in is from the specs page. The SOIC-8 chip is placed by eye: approximate. The FILTER pad is not modelled.",
        sources=[S(f"Pololu product {num}: ACS724LLCTR-{suffix} current sensor carrier", PRODUCT + str(num), "range, sensitivity, zero point, pins"),
                 specs_src(num, ""),
                 S("Pololu ACS724 current sensor carrier pinout (picture 0J10117)", IMG + "0J10117.1200.jpg", "pin names and positions")],
        code=dict(title="Print the current in amps", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("OUT", "A0")],
    )
    sk = CS_SKETCH.replace("__ZERO__", zero[0].replace(" V", "")).replace("__SENS__", str(float(sens.split()[0]) / 1000))
    pads = [("OUT", 8.89, 2.54, 11.9, 2.54, True), ("VCC", 8.89, 0.0, 11.9, 0.0, True), ("GND", 8.89, -2.54, 11.9, -2.54, True),
            ("IP_PLUS", -6.7, 5.3, -9.7, 5.3, False), ("IP_MINUS", -6.7, -5.1, -9.7, -5.1, False)]
    run(cid, 20.32, 17.78, pads, [("sensor", 5.0, 4.0, 1.5, 0.0, 0.0, f"{suffix}")], [], [("sensor", 0.0, 0.0, BT + 2.2)],
        f"ACS724LLCTR-{suffix} current sensor carrier (Pololu {num}).", data, pins, "read_current", sk)


acs724("pololu-acs724-2p5ab", 4040, "2P5AB", "-2.5 A to +2.5 A", "800 mV", ("2.5 V", 2), True, "-2.5A to +2.5A")
acs724("pololu-acs724-05ab", 4041, "05AB", "-5 A to +5 A", "400 mV", ("2.5 V", 2), True, "-5A to +5A")
acs724("pololu-acs724-10au", 4042, "10AU", "0 A to 10 A", "400 mV", ("0.5 V", 10), False, "0A to 10A")
acs724("pololu-acs724-10ab", 4043, "10AB", "-10 A to +10 A", "200 mV", ("2.5 V", 2), True, "-10A to +10A")
acs724("pololu-acs724-30ab", 4047, "30AB", "-30 A to +30 A", "66 mV", ("2.5 V", 2), True, "-30A to +30A")


def acs711(cid, num, amps, mv33, mv5, mark):
    pins = [
        P_("FAULT", "FAULT", "sig_out", "Over-current fault output (active low): normally high, latches low when the current exceeds the rated range; reset only by cycling power on Vcc (product page).", drives_v="vcc"),
        P_("OUT", "OUT", "analog", f"Analog output: Vcc/2 at 0 A, changing by {mv33} mV per amp at Vcc = 3.3 V or {mv5} mV per amp at 5 V (product page)."),
        P_("VCC", "VCC", "power", "Sensor supply, 3 V to 5.5 V (product page).", accepts=[3.0, 5.5]),
        P_("GND_1", "GND", "gnd", "Ground. Both GND pads are the same net."),
        P_("GND_2", "GND", "gnd", "Ground (second pad)."),
        P_("IP_PLUS", "IP+", "lead", "Current path in (positive current flows IP+ to IP-). Intended for use below 30 V (product page)."),
        P_("IP_MINUS", "IP-", "lead", "Current path out."),
    ]
    data = dict(
        name=f"ACS711 current sensor carrier -{amps} A to +{amps} A (Pololu)", category="sensor",
        summary=f"Hall-effect current sensor for -{amps} A to +{amps} A with an over-current FAULT output and a 3 to 5.5 V supply.",
        interfaces=["analog"], camera=CAM,
        specs=[["Range", f"-{amps} A to +{amps} A bidirectional (product page)"],
               ["Sensitivity", f"{mv33} mV/A at Vcc = 3.3 V, {mv5} mV/A at Vcc = 5 V (product page)"],
               ["Supply (VCC)", "3 V to 5.5 V (product page)"],
               ["Bandwidth", "100 kHz (product page)"],
               ["Internal resistance", "typically 0.6 mOhm (product page)"],
               ["Board", "0.7 in x 0.8 in (specs page)"]],
        parts=[part("sensor", "ACS711KEXLT", "Allegro's Hall-effect current sensor with an isolated current path and an over-current FAULT output (product page).")],
        gotchas=["Once FAULT latches low, the only way to reset it is to remove and re-apply power on Vcc (product page).",
                 "Intended for use below 30 V (product page warning).",
                 f"The output sits at Vcc/2 with no current, so a 3.3 V board sees 1.65 V at 0 A; the {amps} A and {'15.5' if amps == '31' else '31'} A boards use the same PCB: tell them apart by the text on the IC or the {mark} X on the silkscreen (product page).",
                 "Positive current is the +i arrow on the bottom silkscreen."],
        model_notes="Pin names come from Pololu's ACS711 pinout picture (0J4599): FAULT, OUT, Vcc, GND, GND on a 0.1 in strip at the right edge, IP+ and IP- on the big through-holes at the left. Size 0.7 x 0.8 in is from the specs page. The chip is placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: ACS711 current sensor carrier", PRODUCT + str(num), "range, sensitivity, supply, pins"),
                 specs_src(num, ""),
                 S("Pololu ACS711 current sensor carrier pinout (picture 0J4599)", IMG + "0J4599.1200.jpg", "pin names and positions")],
        code=dict(title="Print the current in amps", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[UNO_W("VCC", "5V"), UNO_W("GND_1", "GND_1"), UNO_W("OUT", "A0")],
    )
    sk = CS_SKETCH.replace("__ZERO__", "2.5").replace("__SENS__", str(mv5 / 1000.0)).replace("from the product page", "from the product page: Vcc/2 at 0 A")
    pads = [("FAULT", 8.89, 5.08, 11.9, 5.08, True), ("OUT", 8.89, 2.54, 11.9, 2.54, True), ("VCC", 8.89, 0.0, 11.9, 0.0, True),
            ("GND_1", 8.89, -2.54, 11.9, -2.54, True), ("GND_2", 8.89, -5.08, 11.9, -5.08, True),
            ("IP_PLUS", -6.9, 5.0, -9.9, 5.0, False), ("IP_MINUS", -6.9, -4.8, -9.9, -4.8, False)]
    run(cid, 20.32, 17.78, pads, [("sensor", 3.0, 3.0, 1.2, 0.0, 0.0, "711")], [], [("sensor", 0.0, 0.0, BT + 1.8)],
        f"ACS711 current sensor carrier -{amps} A to +{amps} A (Pololu {num}).", data, pins, "read_current", sk)


acs711("pololu-acs711-15a", 2452, "15.5", 90, 136, "black")
acs711("pololu-acs711-31a", 2453, "31", 45, 68, "green")
