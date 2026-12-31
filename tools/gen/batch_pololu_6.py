"""Batch: Pololu parts (part 6): motor driver carriers. DRV8876 (4036), TB67H420FTG (2999), MAX14870 (2961),
DRV8801 (2136), A4990 (2137), DRV8434 (3762), DRV8434A (3764), MP6500 pot version (2966), A4988 Black Edition (2128).

Facts come from the Pololu product pages (text read with curl) and the pin names/positions from Pololu's labelled
pictures (ids named per part). Board sizes come from each product's specs page. Pin pitch 2.54 mm; chips are placed
by eye (approximate).

    python tools/gen/batch_pololu_6.py      (from the repo root; writes components/<id>/)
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
# ---------------------------------------------------------------- shared sketches
DIRPWM_SKETCH = """
// Ramp a brushed DC motor forward, stop, ramp it back. Two control lines: DIR sets the direction, PWM sets the speed.
// Wiring: GND -> GND, DIR -> D8, PWM -> D9. The motor runs from its own supply on the VIN pin, never from the Uno.

const int DIR_PIN = 8;
const int PWM_PIN = 9;

void ramp(bool forward) {
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(PWM_PIN, s);
    delay(40);
  }
  analogWrite(PWM_PIN, 0);
  delay(1000);
}

void setup() {
  pinMode(DIR_PIN, OUTPUT);
  pinMode(PWM_PIN, OUTPUT);
  analogWrite(PWM_PIN, 0);
}

void loop() {
  ramp(true);
  ramp(false);
}
"""

STEP_SKETCH = """
// Turn a stepper one revolution each way with STEP and DIR pulses (200 full steps per turn for a 1.8 degree motor).
// Wiring: GND -> GND, STEP -> D3, DIR -> D4. The motor runs from its own supply on VMOT, never from the Uno.

const int STEP_PIN = 3;
const int DIR_PIN = 4;

void turn(int steps, bool forward) {
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(1000);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(1000);
  }
}

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
}

void loop() {
  turn(200, true);
  delay(1000);
  turn(200, false);
  delay(1000);
}
"""

CAM = [16, 22, 34]

# ================================================================ DRV8876 (Pololu 4036)
PINS_8876 = [
    P_("VM", "VM", "lead", "Motor supply after the reverse-voltage protection MOSFET. Meant as an output for other parts (product page)."),
    P_("GND_1", "GND", "gnd", "Ground connection point for the motor and logic supplies (product page)."),
    P_("EN_IN1", "EN/IN1", "sig_in", "Motor control input 1: the enable input in PHASE/ENABLE mode (put PWM here for speed), input 1 in PWM (IN/IN) mode (product page). Default state LOW."),
    P_("PH_IN2", "PH/IN2", "sig_in", "Motor control input 2: the direction input in PHASE/ENABLE mode, input 2 in PWM (IN/IN) mode (product page). Default state LOW."),
    P_("PMODE", "PMODE", "sig_in", "Control interface select, latched when the driver is enabled through SLEEP. Low gives PHASE/ENABLE, high gives PWM (IN/IN), floating gives independent half-bridge mode (product page)."),
    P_("SLEEP", "SLEEP", "sig_in", "Sleep input (active-low name on the silkscreen). Low puts the driver to sleep with high-impedance (coast) outputs (product page). Needs 1.8 V to 5.5 V to wake the driver."),
    P_("VREF", "VREF", "analog", "Current-limit reference voltage. The carrier pulls it up to SLEEP through 10 kOhm (product page)."),
    P_("VIN", "VIN", "power", "Motor supply, 4.5 V to 37 V, reverse-protected (product page).", accepts=[4.5, 37.0]),
    P_("GND_2", "GND", "gnd", "Ground, the second GND pin (same net as GND_1)."),
    P_("OUT1", "OUT1", "lead", "Motor output 1. One motor terminal."),
    P_("OUT2", "OUT2", "lead", "Motor output 2. The other motor terminal."),
    P_("IMODE", "IMODE", "sig_in", "Four-state input for current regulation and over-current mode. The carrier pulls it to GND through 20 kOhm: cycle-by-cycle chopping, automatic retry (product page)."),
    P_("FAULT", "FAULT", "io", "Open-drain, active-low fault output: low on over-current, over-temperature or under-voltage. Needs an external pull-up (product page)."),
    P_("CS", "CS", "analog", "Current-sense output, about 2.5 V per amp on the DRV8876 by default (product page)."),
]
D8876 = dict(
    name="DRV8876 single brushed DC motor driver carrier (Pololu)", category="output",
    summary="Drives one brushed DC motor both ways from 4.5 to 37 V at up to about 1.3 A continuous, with a 2 A current limit and a current-sense output.",
    interfaces=["PWM", "digital direction", "analog"], camera=CAM,
    specs=[["Motor supply (VIN)", "4.5 V to 37 V (product page)"],
           ["Continuous current", "about 1.3 A on the Pololu carrier, no extra cooling (product page)"],
           ["Default current limit", "2 A with 5 V on SLEEP (product page)"],
           ["Current sense", "about 2.5 V/A (product page)"],
           ["Board", "0.6 in x 0.7 in (product page comparison table)"]],
    parts=[part("driver", "DRV8876 driver IC", "TI's brushed DC motor driver with current regulation and fault reporting; this is the DRV8876PWP carrier (product page). Pin-compatible with the DRV8874 carrier.")],
    gotchas=["The DRV8876 carrier has the same pinout as the DRV8874 carrier but a lower current: 2 A default limit instead of 4.4 A, and 2.5 V/A sense instead of 1.1 V/A (product page).",
             "PMODE is latched when SLEEP goes high. Tie it low before enabling for PHASE/ENABLE mode.",
             "FAULT is open-drain and needs an external pull-up before it reads high.",
             "Power the motor from VIN (4.5 V to 37 V), not from the Uno's 5V pin."],
    model_notes="Pin names and order come from Pololu's labelled top view of the DRV8876 board (picture 0J11428); the layout is the same as the DRV8874. Size 0.6 x 0.7 in is from the product page table. The driver chip is placed by eye: approximate. Passives are not modelled.",
    sources=[S("Pololu product 4036: DRV8876 Single Brushed DC Motor Driver Carrier", PRODUCT + "4036", "pin table, ratings, size"),
             S("Pololu DRV8876 carrier labelled top view (picture 0J11428)", IMG + "0J11428.1200.jpg", "pin names and positions")],
    code=dict(title="Ramp the motor both ways (PHASE/ENABLE mode)", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("PMODE", "GND_1", True), UNO_W("SLEEP", "5V", True), UNO_W("GND_1", "GND_1"), UNO_W("EN_IN1", "D9"), UNO_W("PH_IN2", "D8")],
)
SK_8876 = DIRPWM_SKETCH.replace("DIR -> D8, PWM -> D9.", "PH -> D8, EN -> D9. Also PMODE -> GND and SLEEP -> 5V.")
run("pololu-drv8876", 15.24, 17.78,
    cols(["VM", "GND_1", "EN_IN1", "PH_IN2", "PMODE", "SLEEP", "VREF"], ["VIN", "GND_2", "OUT1", "OUT2", "IMODE", "FAULT", "CS"], -6.35, 6.35, 7.62),
    [("driver", 5.0, 4.5, 0.9, 0.0, 0.0, "DRV8876")], [("DRV8876", 1.0, 0.0, -7.9)], [("driver", 0.0, 0.0, BT + 1.5)],
    "DRV8876 single brushed DC motor driver carrier (Pololu 4036).", D8876, PINS_8876, "ramp_both_ways", SK_8876)

# ================================================================ TB67H420FTG (Pololu 2999)
PINS_420 = [
    P_("VM", "VM", "lead", "Motor supply after the reverse-voltage protection MOSFET. Generally an output; it can also feed board power (product page)."),
    P_("GND_1", "GND", "gnd", "Ground connection point for the motor and logic supplies."),
    P_("VCC", "VCC", "power", "Regulated 5 V output (product page). Handy for tying HBMODE high or feeding logic. Not for heavy loads.", volts=5.0),
    P_("INA1", "INA1", "sig_in", "Channel A input 1: with INA2 sets the direction of motor A (product page)."),
    P_("INA2", "INA2", "sig_in", "Channel A input 2: with INA1 sets the direction of motor A."),
    P_("PWMA", "PWMA", "sig_in", "PWM input for channel A. Default state LOW (product page)."),
    P_("INB1", "INB1", "sig_in", "Channel B input 1 (not used in single-channel mode)."),
    P_("INB2", "INB2", "sig_in", "Channel B input 2 (not used in single-channel mode)."),
    P_("PWMB", "PWMB", "sig_in", "PWM input for channel B. Default state LOW; not used in single-channel mode."),
    P_("LO1", "LO1", "io", "Error output 1: driven low on over-current or over-temperature. Otherwise pulled up to VCC (5 V) by the board (product page)."),
    P_("LO2", "LO2", "io", "Error output 2: driven low on open-load or over-temperature. Otherwise pulled up to VCC (5 V) by the board (product page)."),
    P_("VREFA", "VREFA", "analog", "Current chopping threshold reference for channel A. The board sets it to about 3.6 V with dividers (product page)."),
    P_("VREFB", "VREFB", "analog", "Current chopping threshold reference for channel B (not used in single-channel mode)."),
    P_("TBLKAB", "TBLKAB", "sig_in", "Blanking time configuration input; default LOW. Do not change it while the board is powered (product page)."),
    P_("HBMODE", "HBMODE", "sig_in", "H-bridge mode: LOW (default) is dual-channel, HIGH is single-channel with paralleled outputs. Do not change it while powered (product page)."),
    P_("VIN", "VIN", "power", "Board power input, 10 V to 47 V, reverse-protected up to 40 V (product page).", accepts=[10.0, 47.0]),
    P_("GND_2", "GND", "gnd", "Ground, the second GND connection (same net)."),
    P_("B_PLUS", "B+", "lead", "Motor B output + (in single-channel mode connect B+ and B- together as one output)."),
    P_("B_MINUS", "B-", "lead", "Motor B output -."),
    P_("A_MINUS", "A-", "lead", "Motor A output -."),
    P_("A_PLUS", "A+", "lead", "Motor A output + (in single-channel mode connect A+ and A- together as one output)."),
]
D420 = dict(
    name="TB67H420FTG dual/single motor driver carrier (Pololu)", category="output",
    summary="Drives two brushed DC motors at up to 1.7 A each (or one at 3.4 A) from 10 to 47 V, with PWM current limiting and error outputs.",
    interfaces=["PWM", "digital direction"], camera=[24, 32, 48],
    specs=[["Motor supply (VIN)", "10 V to 47 V, reverse-protected up to 40 V (product page)"],
           ["Output current", "1.7 A continuous per channel (4.5 A peak), or 3.4 A continuous (9 A peak) in single-channel mode (product page)"],
           ["Current chopping default", "4.5 A per channel, 9 A single-channel (product page)"],
           ["Logic inputs", "3 V and 5 V compatible, no logic supply needed (product page)"],
           ["Board", "1.0 in x 1.2 in (product page)"]],
    parts=[part("driver", "TB67H420FTG driver IC", "Toshiba's dual H-bridge brushed DC motor driver.: the bottom of the board has an exposed solderable ground pad below the chip (product page).")],
    gotchas=["The board's motor capacitors are rated for 50 V, less margin than most Pololu drivers. Keep the supply well below 47 V (product page note).",
             "HBMODE and TBLKAB must not be changed while the board is powered (product page). The HBMODE pad sits next to a VCC pad for easy tying high.",
             "All six control inputs low puts the driver in standby and clears latched errors; LO1 and LO2 stay latched until you do that (product page).",
             "Power the motors from VIN, not from the Uno."],
    model_notes="Pin names and positions come from Pololu's pinout diagram (picture 0J8690): a 1x13 column of 0.1 in holes on the left, the 2x2 VCC/TBLKAB/HBMODE block at the bottom, and the right-hand column (the 3.5 mm terminal-block holes are modelled only by their small 0.1 in holes). Duplicate VM/GND/VCC holes are drawn once. Size 1.0 x 1.2 in is from the product page. The chip is placed by eye: approximate.",
    sources=[S("Pololu product 2999: TB67H420FTG Dual/Single Motor Driver Carrier", PRODUCT + "2999", "pin table, ratings, modes, size"),
             S("Pololu TB67H420FTG pinout diagram (picture 0J8690)", IMG + "0J8690.1200.jpg", "pin names and positions")],
    code=dict(title="Ramp motor A both ways", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_1", "GND_1"), UNO_W("PWMA", "D9"), UNO_W("INA1", "D8"), UNO_W("INA2", "D7")],
)
SK_420 = """
// TB67H420FTG test: ramp motor A forward then reverse. INA1/INA2 set direction, PWMA sets speed.
// Wiring: GND -> GND, INA1 -> D8, INA2 -> D7, PWMA -> D9. Motor supply (10 V to 47 V) goes on VIN, not on the Uno.

const int INA1 = 8;
const int INA2 = 7;
const int PWMA = 9;

void ramp(bool forward) {
  digitalWrite(INA1, forward ? HIGH : LOW);
  digitalWrite(INA2, forward ? LOW : HIGH);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(PWMA, s);
    delay(40);
  }
  analogWrite(PWMA, 0);
  delay(1000);
}

void setup() {
  pinMode(INA1, OUTPUT);
  pinMode(INA2, OUTPUT);
  pinMode(PWMA, OUTPUT);
  analogWrite(PWMA, 0);
}

void loop() {
  ramp(true);
  ramp(false);
}
"""
PADS_420 = pxpads(
    [("VM", 255, 55), ("GND_1", 255, 92.6), ("VCC", 255, 130.2), ("INA1", 255, 167.8), ("INA2", 255, 205.4), ("PWMA", 255, 243),
     ("INB1", 255, 280.6), ("INB2", 255, 318.2), ("PWMB", 255, 355.8), ("LO1", 255, 393.4), ("LO2", 255, 431), ("VREFA", 255, 468.6),
     ("VREFB", 293, 468.6, (0, -3)), ("TBLKAB", 370, 460, (0, -3)), ("HBMODE", 403, 460, (0, -3)),
     ("VIN", 582, 130), ("GND_2", 582, 181), ("B_PLUS", 582, 238), ("B_MINUS", 582, 275), ("A_MINUS", 582, 310), ("A_PLUS", 582, 348)],
    420, 259, 14.8)
run("pololu-tb67h420ftg", 25.4, 30.48, PADS_420, [("driver", 7.0, 7.0, 0.9, 0.0, -4.0, "H420FTG")],
    [("TB67H420", 1.4, 0.0, 12.0)], [("driver", 0.0, -4.0, BT + 1.5)],
    "TB67H420FTG dual/single motor driver carrier (Pololu 2999). Pad positions from Pololu's pinout diagram (picture 0J8690).",
    D420, PINS_420, "ramp_motor_a", SK_420)

# ================================================================ MAX14870 (Pololu 2961)
PINS_14870 = [
    P_("PWM", "PWM", "sig_in", "Speed control input: logic high drives the motor. Pulled low by 100 kOhm on the carrier (product page). With PWM low both motor outputs short to ground (dynamic braking)."),
    P_("DIR", "DIR", "sig_in", "Direction control input (product page)."),
    P_("FAULT", "FAULT", "io", "Open-drain, active-low fault output: low on over-current or over-temperature. Needs an external pull-up to read high (product page)."),
    P_("EN", "EN", "sig_in", "Active-low enable input. Drive it high to tri-state the outputs (coast). Pulled low through 100 kOhm, so the driver is enabled by default (product page)."),
    P_("GND_1", "GND", "gnd", "Ground connection point for the power supply and control signals (product page)."),
    P_("VM", "VM", "lead", "Motor supply after the reverse-voltage protection MOSFET (the MAX14870 datasheet calls this net VDD). It can power other parts (product page)."),
    P_("M1", "M1", "lead", "H-bridge output 1. One motor terminal."),
    P_("M2", "M2", "lead", "H-bridge output 2. The other motor terminal."),
    P_("VIN", "VIN", "power", "Reverse-protected power supply input, 4.5 V to 36 V (product page).", accepts=[4.5, 36.0]),
    P_("GND_2", "GND", "gnd", "Ground, the second GND point (same net)."),
]
D14870 = dict(
    name="MAX14870 single brushed DC motor driver carrier (Pololu)", category="output",
    summary="Drives one brushed DC motor from 4.5 to 36 V at up to 1.7 A with a plain DIR and PWM interface.",
    interfaces=["PWM", "digital direction"], camera=CAM,
    specs=[["Motor supply (VIN)", "4.5 V to 36 V (product page)"],
           ["Output current", "1.7 A continuous, 2.5 A peak (product page)"],
           ["PWM frequency", "up to 50 kHz (product page specs)"],
           ["Logic inputs", "3 V and 5 V compatible, no logic supply needed (product page)"],
           ["Board", "0.6 in x 0.5 in (product page)"]],
    parts=[part("driver", "MAX14870 driver IC", "Maxim's single H-bridge driver with shoot-through protection and built-in free-wheeling diodes (product page). Pin-compatible with the MAX14872 (different control interface).")],
    gotchas=["PWM low shorts both outputs to ground, so the motor brakes. To let it coast, drive EN high (product page).",
             "FAULT is open-drain: it needs an external pull-up (or a microcontroller input pull-up) before it can read high.",
             "The chip's SNS current limit is disabled by a ground trace on the carrier; enabling it means cutting that trace and adding a 1206 resistor (product page).",
             "The board can get hot enough to burn long before the chip overheats; the chip delivered 2.5 A for only a few seconds in Pololu's tests."],
    model_notes="Pin names and positions come from Pololu's labelled top view (picture 0J6504): two columns of five holes, 0.5 in apart, rows 0.1 in apart. Size 0.6 x 0.5 in is from the product page. The two chips are placed by eye: approximate.",
    sources=[S("Pololu product 2961: MAX14870 Single Brushed DC Motor Driver Carrier", PRODUCT + "2961", "pin table, ratings, EN and PWM behaviour, size"),
             specs_src(2961, ""),
             S("Pololu MAX14870 carrier labelled top view (picture 0J6504)", IMG + "0J6504.1200.jpg", "pin names and positions")],
    code=dict(title="Ramp the motor both ways with DIR and PWM", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_1", "GND_1"), UNO_W("DIR", "D8"), UNO_W("PWM", "D9")],
)
run("pololu-max14870", 15.24, 12.7,
    cols(["PWM", "DIR", "FAULT", "EN", "GND_1"], ["VM", "M1", "M2", None, None], -6.35, 6.35, 5.08)
    + [("VIN", 6.35, -2.54, 9.35, -2.54, True), ("GND_2", 6.35, -5.08, 9.35, -5.08, True)],
    [("driver", 3.0, 3.0, 0.9, -2.0, 1.3, "MAX14870")], [], [("driver", -2.0, 1.3, BT + 1.5)],
    "MAX14870 single brushed DC motor driver carrier (Pololu 2961).", D14870, PINS_14870, "ramp_both_ways", DIRPWM_SKETCH)

# ================================================================ DRV8801 (Pololu 2136)
PINS_8801 = [
    P_("VDD", "VDD", "power", "Logic supply, 3.3 V to 6.5 V. It only powers the FAULT, SLEEP and BRAKE pull-up resistors on the carrier; the chip has its own regulator (product page).", accepts=[3.3, 6.5]),
    P_("BRAKE", "BRAKE", "sig_in", "Brake/coast select (MODE1 in the datasheet), pulled HIGH: high brakes low when PWM is low, low lets the motor coast (product page)."),
    P_("SLEEP", "SLEEP", "sig_in", "Active-low sleep input, pulled high through 10 kOhm; can be left unconnected (product page)."),
    P_("DIR", "DIR", "sig_in", "Direction input (PHASE in the datasheet)."),
    P_("PWM", "PWM", "sig_in", "Enable / speed input (ENABLE in the datasheet); apply PWM here. Default state LOW (product page)."),
    P_("GND_1", "GND", "gnd", "Ground for the motor and logic supplies (product page)."),
    P_("FAULT", "FAULT", "io", "Active-low fault output; the carrier pulls it up to VDD. Low on over-current, over-temperature or under-voltage. It is status only and does not disable the outputs (product page)."),
    P_("CS", "CS", "analog", "Current-sense output, about 500 mV per amp (VPROPI in the datasheet). It reads 0 V in slow-decay (braking) mode (product page)."),
    P_("VMM", "VMM", "power", "Motor supply, 8 V to 36 V (VBB in the datasheet) (product page).", accepts=[8.0, 36.0]),
    P_("OUT_N", "OUT-", "lead", "H-bridge output -. One motor terminal."),
    P_("OUT_P", "OUT+", "lead", "H-bridge output +. The other motor terminal."),
    P_("GND_2", "GND", "gnd", "Ground, the second GND pin (same net)."),
]
D8801 = dict(
    name="DRV8801 single brushed DC motor driver carrier (Pololu)", category="output",
    summary="Drives one brushed DC motor from 8 to 36 V at 1 A continuous (2.8 A peak) with a current-sense output.",
    interfaces=["PWM", "digital direction", "analog"], camera=CAM,
    specs=[["Motor supply (VMM)", "8 V to 36 V (product page)"],
           ["Logic supply (VDD)", "3.3 V to 6.5 V, only for the carrier's pull-ups (product page)"],
           ["Output current", "1 A continuous, 2.8 A peak (product page)"],
           ["Current sense", "about 500 mV per A (product page)"],
           ["Board", "0.6 in x 0.6 in (product page specs)"]],
    parts=[part("driver", "DRV8801 driver IC", "TI's single H-bridge motor driver with an internal logic regulator (product page).")],
    gotchas=["FAULT can read low until the motor supply reaches about 12 V, even though the driver works from 8 V (product page).",
             "CS reads 0 V whenever BRAKE is high (slow-decay mode), so you only see motor current while coasting.",
             "The chip overheats well below its 2.8 A rating: in Pololu's tests it held 1.4 A for roughly 30 s at room temperature with no airflow.",
             "The motor supply goes on VMM, not on the Uno."],
    model_notes="Pin names and positions come from Pololu's labelled top view (picture 0J4247): two columns of six holes, 0.5 in apart, rows 0.1 in apart. Size 0.6 x 0.6 in is from the product specs page. The chip is placed by eye: approximate.",
    sources=[S("Pololu product 2136: DRV8801 Single Brushed DC Motor Driver Carrier", PRODUCT + "2136", "pin table, ratings, truth table"),
             specs_src(2136, ""),
             S("Pololu DRV8801 carrier labelled top view (picture 0J4247)", IMG + "0J4247.1200.jpg", "pin names and positions")],
    code=dict(title="Ramp the motor both ways with DIR and PWM", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_1", "GND_1"), UNO_W("DIR", "D8"), UNO_W("PWM", "D9"), UNO_W("VDD", "5V")],
)
run("pololu-drv8801", 15.24, 15.24,
    cols(["VDD", "BRAKE", "SLEEP", "DIR", "PWM", "GND_1"], ["FAULT", "CS", "VMM", "OUT_N", "OUT_P", "GND_2"], -6.35, 6.35, 6.35),
    [("driver", 3.0, 3.0, 0.9, 0.0, 0.0, "DRV8801")], [], [("driver", 0.0, 0.0, BT + 1.5)],
    "DRV8801 single brushed DC motor driver carrier (Pololu 2136).", D8801, PINS_8801, "ramp_both_ways", DIRPWM_SKETCH)

# ================================================================ A4990 (Pololu 2137)
PINS_4990 = [
    P_("EF1", "EF1", "io", "Error flag 1: open-drain, driven low on an active fault, floating otherwise. Needs an external pull-up or an input pull-up (product page)."),
    P_("EF2", "EF2", "io", "Error flag 2: open-drain, driven low on an active fault, floating otherwise (product page)."),
    P_("INH", "INH", "sig_in", "Inhibit input, pulled low: the A4990 is in low-power sleep until INH is driven high (2.0 V to 5.5 V) (product page)."),
    P_("IN1", "IN1", "sig_in", "Control input for OUT1; PWM can be applied. Default LOW (product page)."),
    P_("IN2", "IN2", "sig_in", "Inverted control input for OUT2; PWM can be applied. Default HIGH (product page)."),
    P_("IN3", "IN3", "sig_in", "Control input for OUT3; PWM can be applied. Default LOW (product page)."),
    P_("IN4", "IN4", "sig_in", "Inverted control input for OUT4; PWM can be applied. Default HIGH (product page)."),
    P_("GND_1", "GND", "gnd", "Ground for the motor and logic supplies (product page)."),
    P_("OUT1", "OUT1", "lead", "Motor A output +."),
    P_("OUT2", "OUT2", "lead", "Motor A output -."),
    P_("OUT3", "OUT3", "lead", "Motor B output +."),
    P_("OUT4", "OUT4", "lead", "Motor B output -."),
    P_("GND_2", "GND", "gnd", "Ground, second GND pin (same net)."),
    P_("VBB", "VBB", "lead", "Motor supply after the reverse-voltage protection MOSFET. Generally an output, it can also supply the board (product page)."),
    P_("VIN", "VIN", "power", "Reverse-protected motor supply, 6 V to 32 V (product page).", accepts=[6.0, 32.0]),
    P_("GND_3", "GND", "gnd", "Ground, third GND pin (same net)."),
]
D4990 = dict(
    name="A4990 dual motor driver carrier (Pololu)", category="output",
    summary="Drives two small brushed DC motors (or one bipolar stepper) from 6 to 32 V at 0.7 A each, with current limiting and fault flags.",
    interfaces=["PWM", "digital direction"], camera=CAM,
    specs=[["Motor supply (VIN)", "6 V to 32 V (product page)"],
           ["Output current", "0.7 A continuous per motor, current limit about 0.9 A (product page)"],
           ["Logic inputs", "3 V and 5 V compatible (product page)"],
           ["Survives", "input voltages up to 40 V (reverse-voltage MOSFET rated 40 V) (product page)"],
           ["Board", "0.6 in x 0.8 in (product page specs)"]],
    parts=[part("driver", "A4990 driver IC", "Allegro's dual H-bridge driver with protection against over-voltage, over-temperature and shorts (product page).")],
    gotchas=["INH is pulled low, so the driver is asleep by default. Drive it high or nothing moves.",
             "IN2 and IN4 are inverted inputs and default to HIGH; read the truth table in the A4990 datasheet before wiring a motor.",
             "EF1 and EF2 are open-drain and float when there is no fault, so use pull-ups.",
             "The chip overheats at lower currents than the 0.9 A limit: in tests it held 0.9 A per channel for about 20 s."],
    model_notes="Pin names and positions come from Pololu's labelled top view (picture 0J5014): two columns of eight holes, 0.5 in apart, rows 0.1 in apart. Size 0.6 x 0.8 in is from the product specs page. The TSSOP chip is placed by eye: approximate.",
    sources=[S("Pololu product 2137: A4990 Dual Motor Driver Carrier", PRODUCT + "2137", "pin table, ratings, INH and inputs"),
             specs_src(2137, ""),
             S("Pololu A4990 carrier labelled top view (picture 0J5014)", IMG + "0J5014.1200.jpg", "pin names and positions")],
    code=dict(title="Ramp motor A both ways", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_1", "GND_1"), UNO_W("INH", "5V", True), UNO_W("IN1", "D9"), UNO_W("IN2", "D8")],
)
SK_4990 = """
// A4990 test: drive motor A (OUT1/OUT2) forward with PWM on IN1 while IN2 (an inverted input) is held low.
// Wiring: GND -> GND, INH -> 5V (enables the chip), IN1 -> D9 (PWM), IN2 -> D8. Motor supply 6 V to 32 V goes on VIN.

const int IN1_PIN = 9;
const int IN2_PIN = 8;

void setup() {
  pinMode(IN1_PIN, OUTPUT);
  pinMode(IN2_PIN, OUTPUT);
  digitalWrite(IN2_PIN, LOW);
}

void loop() {
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(IN1_PIN, s);
    delay(40);
  }
  analogWrite(IN1_PIN, 0);
  delay(1000);
}
"""
run("pololu-a4990", 15.24, 20.32,
    cols(["EF1", "EF2", "INH", "IN1", "IN2", "IN3", "IN4", "GND_1"], ["OUT1", "OUT2", "OUT3", "OUT4", "GND_2", "VBB", "VIN", "GND_3"], -6.35, 6.35, 8.89),
    [("driver", 5.0, 8.0, 1.0, 0.0, 2.5, "A4990")], [], [("driver", 0.0, 2.5, BT + 1.6)],
    "A4990 dual motor driver carrier (Pololu 2137).", D4990, PINS_4990, "motor_a_ramp", SK_4990)

# ================================================================ DRV8434 and DRV8434A (Pololu 3762, 3764)
def drv8434_pins(a):
    p = [
        P_("ENABLE", "ENABLE", "sig_in", "Enable input: the driver is enabled when this pin is floating or high (the opposite of the A4988's ENABLE). Also selects latched or automatic-retry protection" + ("; on the A it also picks the torque-count and stall-threshold scaling" if a else "") + " (product page)."),
        P_("M0", "M0", "sig_in", "Microstep select, a tri-level pin (low, high, or floating Hi-Z). Must be above 2.7 V to read high (product page). Default is 1/128-step."),
        P_("M1", "M1", "sig_in", "Microstep select, a quad-level pin (low, high, Hi-Z, or 330 kOhm to GND). Together with M0 selects one of eleven step modes (product page)."),
    ]
    if a:
        p += [P_("STL_MODE", "STL_MODE", "sig_in", "Stall-detection mode pin (silkscreen SMD). The same pad sets decay mode on the plain DRV8434 (product page)."),
              P_("TRQ_CNT_STL_TH", "TRQ_CNT/STL_TH", "sig_in", "Torque-count / stall-threshold pin (silkscreen STH). The same pad sets decay mode on the plain DRV8434 (product page).")]
    else:
        p += [P_("DECAY0", "DECAY0", "sig_in", "Decay mode select, a tri-level pin; must be above 2.7 V for high. Default is smart tune dynamic decay (product page)."),
              P_("DECAY1", "DECAY1", "sig_in", "Decay mode select, a tri-level pin; must be above 2.7 V for high. With DECAY0 picks one of six decay modes (product page).")]
    p += [
        P_("SLEEP", "SLEEP", "sig_in", "Sleep input (active-low name), pulled low internally: it must be driven high (1.8 V to 5 V) to enable the driver. A 20 microsecond pulse clears latched faults (product page)."),
        P_("STEP", "STEP", "sig_in", "Each rising edge moves the motor one microstep. Pulled low by default (product page)."),
        P_("DIR", "DIR", "sig_in", "Direction input, pulled low by default (product page)."),
        P_("VMOT", "VMOT", "power", "Motor supply, 4.5 V to 48 V. Supplies below 6 V limit the maximum current setting (product page).", accepts=[4.5, 48.0]),
        P_("GND_1", "GND", "gnd", "Ground for the motor supply."),
        P_("B1", "B1", "lead", "Motor coil B, end 1."),
        P_("B2", "B2", "lead", "Motor coil B, end 2."),
        P_("A2", "A2", "lead", "Motor coil A, end 2."),
        P_("A1", "A1", "lead", "Motor coil A, end 1."),
        P_("FAULT", "FAULT", "io", "Open-drain, active-low fault output (under-voltage, over-current, open load, stall, thermal). The carrier ties it to SLEEP through 10 kOhm as a pull-up and adds a 1.5 kOhm series resistor, so it is safe to connect to a logic supply (product page)."),
        P_("GND_2", "GND", "gnd", "Ground, second GND pin."),
        P_("STL_REP" if a else "TOFF", "STL_REP" if a else "TOFF", "sig_in",
           ("Stall-report pin, on the extra hole at the bottom edge (product page). A header here can stop the board fitting A4988 sockets."
            if a else "Sets the fixed off time (or the allowed ripple in smart tune ripple mode). Extra hole on the bottom edge; a header here can stop the board fitting A4988 sockets (product page).")),
    ]
    return p


def drv8434_pads(a):
    L = ["ENABLE", "M0", "M1", "STL_MODE" if a else "DECAY0", "TRQ_CNT_STL_TH" if a else "DECAY1", "SLEEP", "STEP", "DIR"]
    R = ["VMOT", "GND_1", "B1", "B2", "A2", "A1", "FAULT", "GND_2"]
    pads = cols(L, R, -6.35, 6.35, 8.89)
    pads.append(("STL_REP" if a else "TOFF", -3.81, -8.89, -3.81, -11.9, True))
    return pads


def drv8434_data(a):
    n = "DRV8434A" if a else "DRV8434"
    num = 3764 if a else 3762
    pic = "0J12261" if not a else "0J11772"
    return dict(
        name=f"{n} stepper motor driver carrier (Pololu)", category="output",
        summary=("Microstepping bipolar stepper driver, 4.5 to 48 V, 1.2 A per phase, with built-in stall detection." if a
                 else "Microstepping bipolar stepper driver, 4.5 to 48 V, 1.2 A per phase, with six decay modes and an A4988-style pinout."),
        interfaces=["digital", "analog"], camera=CAM,
        specs=[["Motor supply (VMOT)", "4.5 V to 48 V (product page)"],
               ["Output current", "1.2 A continuous per phase without cooling, 2 A peak (product page)"],
               ["Microstepping", "full-step to 1/256-step, eleven resolutions; default 1/128 (product page)"],
               ["Current limit", "set with the on-board trimmer, current limit = VREF / 1.32 (product page)"],
               ["Board", "0.6 in x 0.8 in (product page specs)"]],
        parts=[part("driver", f"{n} driver IC", "TI's microstepping stepper driver with an internal logic regulator, so no logic supply is needed (product page).")],
        gotchas=["Never connect or disconnect the motor while the driver is powered: it can destroy the driver (product page).",
                 "SLEEP is pulled low on the DRV8434 carrier, so the driver stays off until you drive SLEEP high. The A4988's logic-supply pin is the FAULT pin here (product page).",
                 f"There is one extra hole ({'STL_REP' if a else 'TOFF'}) at the bottom edge; a header pin there can stop the board fitting an A4988 socket (product page).",
                 "Below 6 V the on-board trimmer cannot set the full current: at 4.5 V the maximum is 1.75 A (product page)."]
                + (["The A version's stall detection (STL_MODE, TRQ_CNT/STL_TH, STL_REP) shares pads with the decay pins of the plain DRV8434, so check the silkscreen: only the SMD, STH and SREP labels apply (product page)."] if a else []),
        model_notes=f"Pin names and positions come from Pololu's minimal wiring diagram for the {n} carrier (picture {pic}) and its top-view photo: 2 x 8 holes 0.6 in apart, plus the extra bottom hole one column in. Size 0.6 x 0.8 in is from the product specs page. The trimmer and chip are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: {n} Stepper Motor Driver Carrier", PRODUCT + str(num), "pin names, ratings, modes"),
                 specs_src(num, ""),
                 S(f"Pololu {n} minimal wiring diagram (picture {pic})", IMG + pic + ".1200.jpg", "pin names and positions")],
        code=dict(title="One revolution each way with STEP and DIR", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[UNO_W("GND_2", "GND_1"), UNO_W("SLEEP", "5V", True), UNO_W("STEP", "D3"), UNO_W("DIR", "D4")],
    )


for a in (False, True):
    run("pololu-drv8434a" if a else "pololu-drv8434", 15.24, 20.32, drv8434_pads(a),
        [("driver", 4.0, 4.0, 0.9, 0.0, 1.0, "DRV8434A" if a else "DRV8434")], [], [("driver", 0.0, 1.0, BT + 1.5)],
        f"{'DRV8434A' if a else 'DRV8434'} stepper motor driver carrier (Pololu).", drv8434_data(a), drv8434_pins(a), "step_dir_turn", STEP_SKETCH)

# ================================================================ MP6500 pot version (Pololu 2966)
PINS_6500 = [
    P_("ENBL", "ENBL", "sig_in", "Enable input (active-low name): the driver is enabled by default, so it can be left open. High disables the outputs but keeps the microstep position. Internal 500 kOhm pull-down (product page)."),
    P_("MS1", "MS1", "sig_in", "Microstep select 1, internal 500 kOhm pull-down; with MS2 picks full, 1/2, 1/4 or 1/8 step (product page)."),
    P_("MS2", "MS2", "sig_in", "Microstep select 2, internal 500 kOhm pull-down (product page)."),
    P_("I1", "I1", "sig_in", "Not used on this potentiometer version of the carrier; signals here have no effect (product page)."),
    P_("I2", "I2", "sig_in", "Not used on this potentiometer version of the carrier; signals here have no effect (product page)."),
    P_("SLEEP", "SLEEP", "sig_in", "Sleep input (active-low name), pulled low: must be driven high (2.5 V to 5 V) to enable the driver. Low disables and resets the driver, including the microstep position (product page)."),
    P_("STEP", "STEP", "sig_in", "Each pulse moves one microstep. Internal 500 kOhm pull-down (product page)."),
    P_("DIR", "DIR", "sig_in", "Direction input, internal 500 kOhm pull-down (product page)."),
    P_("VMOT", "VMOT", "power", "Motor supply, 4.5 V to 35 V (product page).", accepts=[4.5, 35.0]),
    P_("GND_1", "GND", "gnd", "Ground for the motor supply."),
    P_("B2", "B2", "lead", "Motor coil B, end 2."),
    P_("B1", "B1", "lead", "Motor coil B, end 1."),
    P_("A1", "A1", "lead", "Motor coil A, end 1."),
    P_("A2", "A2", "lead", "Motor coil A, end 2."),
    P_("FAULT", "FAULT", "io", "Open-drain, active-low fault output (over-current, over-voltage, thermal shutdown, under-voltage). Tied to SLEEP through 10 kOhm as a pull-up, with a 1.5 kOhm series resistor (product page)."),
    P_("GND_2", "GND", "gnd", "Ground, second GND pin."),
]
D6500 = dict(
    name="MP6500 stepper motor driver carrier, potentiometer (Pololu)", category="output",
    summary="Microstepping stepper driver, 4.5 to 35 V, about 1.5 A per phase, up to 1/8-step, A4988-compatible pinout.",
    interfaces=["digital", "analog"], camera=CAM,
    specs=[["Motor supply (VMOT)", "4.5 V to 35 V (product page)"],
           ["Output current", "about 1.5 A per phase continuous without a heat sink, 2.5 A peak (product page)"],
           ["Microstepping", "full, 1/2, 1/4 and 1/8 step (product page)"],
           ["Current limit", "set with the trimmer: current limit = VREF x 3.17 (product page)"],
           ["Board", "0.6 in x 0.8 in (product page specs)"]],
    parts=[part("driver", "MP6500 driver IC", "Monolithic Power Systems' microstepping bipolar stepper driver with an internal logic regulator (product page).")],
    gotchas=["SLEEP is pulled low and the driver will not run until you drive it high. FAULT is linked to SLEEP through 10 kOhm, so an active fault can pull SLEEP low; Pololu advises pull-ups of 4.7 kOhm or stronger (product page).",
             "Do not plug or unplug the motor while powered.",
             "The I1 and I2 pins do nothing on this potentiometer version; the digital-current version (item 2968) uses them.",
             "Set the current limit low enough for microstepping to work properly (product page)."],
    model_notes="Pin names and order come from Pololu's minimal wiring diagram (picture 0J8411) and the top view (0J8404): 2 x 8 holes 0.6 in apart, 0.1 in pitch. Size 0.6 x 0.8 in is from the product specs page. The chip and trimmer are placed by eye: approximate. The red PCB colour matches the photo.",
    sources=[S("Pololu product 2966: MP6500 Stepper Motor Driver Carrier, Potentiometer Current Control", PRODUCT + "2966", "pin names, ratings, modes"),
             specs_src(2966, ""),
             S("Pololu MP6500 minimal wiring diagram (picture 0J8411)", IMG + "0J8411.1200.jpg", "pin names and positions")],
    code=dict(title="One revolution each way with STEP and DIR", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_2", "GND_1"), UNO_W("SLEEP", "5V", True), UNO_W("STEP", "D3"), UNO_W("DIR", "D4")],
)
run("pololu-mp6500", 15.24, 20.32,
    cols(["ENBL", "MS1", "MS2", "I1", "I2", "SLEEP", "STEP", "DIR"], ["VMOT", "GND_1", "B2", "B1", "A1", "A2", "FAULT", "GND_2"], -6.35, 6.35, 8.89),
    [("driver", 4.0, 4.0, 0.9, 0.0, 1.0, "MP6500")], [], [("driver", 0.0, 1.0, BT + 1.5)],
    "MP6500 stepper motor driver carrier, potentiometer version (Pololu 2966).", D6500, PINS_6500, "step_dir_turn", STEP_SKETCH, color=(0.55, 0.05, 0.05))

# ================================================================ A4988 Black Edition (Pololu 2128)
PINS_4988 = [
    P_("ENABLE", "ENABLE", "sig_in", "Enable input, active low (overbar on the silkscreen): low runs the outputs, high turns them off. Tie it to GND to keep the driver on."),
    P_("MS1", "MS1", "sig_in", "Microstep select 1, internal 100 kOhm pull-down (product page)."),
    P_("MS2", "MS2", "sig_in", "Microstep select 2, internal 50 kOhm pull-down (product page)."),
    P_("MS3", "MS3", "sig_in", "Microstep select 3, internal 100 kOhm pull-down (product page). Leave MS1 to MS3 open for full steps."),
    P_("RESET", "RESET", "sig_in", "Reset input, active low. It floats, so tie it to SLEEP next to it (product page)."),
    P_("SLEEP", "SLEEP", "sig_in", "Sleep input, active low. Drive high to run, or tie it to RESET (product page)."),
    P_("STEP", "STEP", "sig_in", "Each pulse moves one microstep. No internal pull: never leave it floating (product page)."),
    P_("DIR", "DIR", "sig_in", "Direction input. No internal pull: never leave it floating (product page)."),
    P_("VMOT", "VMOT", "power", "Motor supply, 8 V to 35 V. Add at least 47 uF across VMOT and GND close to the board (product page).", accepts=[8.0, 35.0]),
    P_("GND_1", "GND", "gnd", "Ground for the motor supply."),
    P_("B2", "2B", "lead", "Motor coil 2, end B."),
    P_("A2", "2A", "lead", "Motor coil 2, end A."),
    P_("A1", "1A", "lead", "Motor coil 1, end A."),
    P_("B1", "1B", "lead", "Motor coil 1, end B."),
    P_("VDD", "VDD", "power", "Logic supply, 3 V to 5.5 V (product page). Use 5 V with an Uno.", accepts=[3.0, 5.5]),
    P_("GND_2", "GND", "gnd", "Ground for the logic supply (same net as GND_1)."),
]
D4988 = dict(
    name="A4988 stepper driver carrier, Black Edition (Pololu)", category="output",
    summary="The four-layer Black Edition of the popular A4988 microstepping driver: 8 to 35 V, about 1.2 A per phase without cooling, 2 A with cooling.",
    interfaces=["digital", "analog"], camera=CAM,
    specs=[["Motor supply (VMOT)", "8 V to 35 V (product page)"],
           ["Output current", "about 1.2 A per phase without a heat sink or airflow; up to 2 A per coil with extra cooling (product page)"],
           ["Microstepping", "full, 1/2, 1/4, 1/8 and 1/16 step (five resolutions) (product page)"],
           ["Current limit", "I = VREF / (8 x R_CS); units since 2017 have 0.068 ohm sense resistors, so 1 A needs VREF = 540 mV (product page)"],
           ["Board", "0.6 in x 0.8 in (product page specs)"]],
    parts=[part("driver", "A4988 driver IC", "Allegro's microstepping bipolar stepper driver (product page). The Black Edition uses a four-layer PCB to shed heat better than the green two-layer board.")],
    gotchas=["It is a drop-in replacement for the green A4988 carrier: same pinout, same layout, about 20% more current (product page).",
             "Do not plug or unplug the motor while powered: it can destroy the driver. Ceramic capacitors on the board can let supply spikes exceed 35 V, so add a 47 uF or larger electrolytic across VMOT and GND (product page).",
             "RESET floats, so tie it to SLEEP or the driver stays off. STEP and DIR must not float.",
             "Full-step mode limits each coil to about 70% of the set current, so the current you measure there is 0.7 x the limit (product page)."],
    model_notes="Pin names and order come from Pololu's minimal wiring diagram (picture 0J10074) and match the existing pololu-a4988 entry; size 0.6 x 0.8 in is from the product specs page. The chip is placed by eye: approximate. The board is black like the product.",
    sources=[S("Pololu product 2128: A4988 Stepper Motor Driver Carrier, Black Edition", PRODUCT + "2128", "pin table, ratings, microstepping, current limit"),
             specs_src(2128, ""),
             S("Pololu A4988 Black Edition minimal wiring diagram (picture 0J10074)", IMG + "0J10074.1200.jpg", "pin names and positions")],
    code=dict(title="One revolution each way with STEP and DIR", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("VDD", "5V"), UNO_W("GND_1", "GND_1"), UNO_W("STEP", "D3"), UNO_W("DIR", "D4"), UNO_W("ENABLE", "GND_1", True),
            UNO_W("RESET", "5V", True), UNO_W("SLEEP", "5V", True)],
)
run("pololu-a4988-black", 15.24, 20.32,
    cols(["ENABLE", "MS1", "MS2", "MS3", "RESET", "SLEEP", "STEP", "DIR"], ["VMOT", "GND_1", "B2", "A2", "A1", "B1", "VDD", "GND_2"], -6.35, 6.35, 8.89),
    [("driver", 4.0, 4.0, 0.9, 0.0, 1.0, "A4988")], [], [("driver", 0.0, 1.0, BT + 1.5)],
    "A4988 stepper driver carrier, Black Edition (Pololu 2128).", D4988, PINS_4988, "step_dir_turn", STEP_SKETCH, color=(0.04, 0.04, 0.05))
