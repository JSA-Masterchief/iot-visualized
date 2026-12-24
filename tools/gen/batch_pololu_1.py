"""Batch: Pololu carrier boards and regulators (part 1).

Facts (pins, ratings, behaviour) come from the Pololu product page text, read before writing each entry.
Geometry comes from Pololu's own dimensioned or labelled product photos (picture ids are in each entry's sources):
the board size is the printed dimension, pin rows sit on the 0.1 in grid and their positions are read from the
photo by eye (within about 0.5 mm). Chips, trimmers, coils and capacitors are placed by eye: approximate.

    python tools/gen/batch_pololu_1.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PRODUCT = "https://www.pololu.com/product/"
IMG = "https://a.pololu-files.com/picture/"
TI = "https://www.ti.com/lit/ds/symlink/"
BT = 1.6                                   # board thickness, mm
PCB = {"green": (0.04, 0.32, 0.10), "purple": (0.30, 0.06, 0.40), "red": (0.42, 0.05, 0.06)}
UNO = "arduino-uno-r3"


def col(names, x, pitch=2.54):
    """(id, x, y) for a column of pins, first name on top, centred on y = 0."""
    n = len(names)
    return [(nm, x, (n - 1) / 2 * pitch - i * pitch) for i, nm in enumerate(names)]


def row(names, y, x0, pitch=2.54):
    """(id, x, y) for a row of pins, first name on the left, starting at x0."""
    return [(nm, x0 + i * pitch, y) for i, nm in enumerate(names)]


def build(W, H, colour, pins=(), chips=(), labels=(), extras=(), parts_at=(), male=True, doc=""):
    """Build code for one carrier. pins: (id, x, y, anchor_dx). chips: (name, w, h, d, x, y, label).
    labels: (text, size, x, y). parts_at: (part id, x, y, z). male=False draws only the pads."""
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb_{colour}", {PCB[colour]}, 0, .5), 0.0)']
    for k, (pid, x, y, dx) in enumerate(pins):
        L.append(f'kit.cyl("pad", 0.85, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        if male:
            L.append(f'kit.male_pin("h{k}", {x:.3f}, {y:.3f}, BT, P["gold"], P["plastic"])')
        L.append(f'kit.pin_anchor("{pid}", {x + dx:.3f}, {y:.3f}, BT + 0.8)')
    for nm, w, h, d, x, y, label in chips:
        L.append(f'kit.box("{nm}", {w}, {h}, {d}, {x}, {y}, BT, P["ic"], 0.05)')
        if label:
            L.append(f'fam.chip_text("{label}", {min(w, h) * 0.2:.2f}, {x}, {y}, BT + {d} + 0.01)')
    for text, size, x, y in labels:
        L.append(f'kit.text("{text}", {size}, {x}, {y}, BT + 0.02, P["silk"])')
    L += list(extras)
    for pid, x, y, z in parts_at:
        L.append(f'kit.part_anchor("{pid}", {x}, {y}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def hdr(layout, left_dx=-3.0, right_dx=3.0, split=0.0):
    """Header tuples from (id, x, y) layout; anchors sit outward from the board edge."""
    return [(pid, x, y, left_dx if x < split else right_dx) for pid, x, y in layout]


def entry(cid, name, category, summary, specs, parts, gotchas, notes, sources, code_title, sketch_name, sketch,
          build_text, pin_list, wiring=None, interfaces=(), camera=(16, 22, 34)):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pin_list, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]))
    if wiring:
        data["wiring"] = wiring
    emit(cid, build_text, data, sketch_name, sketch)


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


UNO_W = lambda pid, to, tie=False: dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))

# ---------------------------------------------------------------- shared step-and-direction sketch
STEP_SKETCH = """
// Stepper driver test: 200 full steps (one turn of a 1.8 degree motor), then reverse.
// Wiring: STEP -> D3, DIR -> D4, EN -> GND, RST and SLP -> 5V, GND -> GND,
//         VDD -> 5V (A4988 only). MS1, MS2 and MS3 are left open for full steps.
// The motor needs its own supply on VMOT. Switch that supply off before you plug or unplug the motor.

const int STEP_PIN = 3;
const int DIR_PIN = 4;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  digitalWrite(DIR_PIN, HIGH);
}

void loop() {
  for (int i = 0; i < 200; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(1000);     // the driver needs at least 1 us high and 1 us low
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(1000);
  }
  delay(1000);
  digitalWrite(DIR_PIN, !digitalRead(DIR_PIN));   // reverse for the next turn
}
"""

# ---------------------------------------------------------------- 1. A4988
A4988_PINS = [
    P_("VMOT", "VMOT", "power", "Motor supply, 8 to 35 V (product page). Put a large electrolytic capacitor across VMOT and GND close to the board. Do not plug or unplug the motor while this is powered.", accepts=[8, 35]),
    P_("GND_1", "GND", "gnd", "Ground. Both GND pins are the same net."),
    P_("2B", "2B", "lead", "Motor coil 2, end B. Coil 2 runs between 2A and 2B."),
    P_("2A", "2A", "lead", "Motor coil 2, end A."),
    P_("1A", "1A", "lead", "Motor coil 1, end A. Coil 1 runs between 1A and 1B."),
    P_("1B", "1B", "lead", "Motor coil 1, end B."),
    P_("VDD", "VDD", "power", "Logic supply, 3 to 5.5 V (product page). Use 5 V with an Uno. Separate from VMOT.", accepts=[3.0, 5.5]),
    P_("GND_2", "GND", "gnd", "Ground (second GND pin)."),
    P_("EN", "EN", "sig_in", "Enable, active low (overbar on the silkscreen). Low runs the outputs; high turns them off. Tie it to GND to keep the driver on."),
    P_("MS1", "MS1", "sig_in", "Microstep select 1, internal pull-down (100k). Leave MS1 to MS3 open for full steps."),
    P_("MS2", "MS2", "sig_in", "Microstep select 2, internal pull-down (50k). MS1 to MS3 together pick half, quarter, eighth or sixteenth steps (table on the product page)."),
    P_("MS3", "MS3", "sig_in", "Microstep select 3, internal pull-down (100k). The product page's table lists all five modes."),
    P_("RST", "RST", "sig_in", "Reset, active low. The product page says it floats: tie it to SLP (next to it) so the driver is enabled."),
    P_("SLP", "SLP", "sig_in", "Sleep, active low. Drive it high to run the driver. Tie it to RST, or to 5 V."),
    P_("STEP", "STEP", "sig_in", "Each rising edge moves the motor one microstep. The product page says STEP has no internal pull, so never leave it floating."),
    P_("DIR", "DIR", "sig_in", "Direction: a high or low level picks the turn direction. Not pulled to a level internally either."),
]
# Columns seen from the TOP (component side, picture 0J10063). The labels were read from the back-side photo,
# so the two columns are swapped relative to that photo; order top to bottom is unchanged.
A4988_LAY = col(["EN", "MS1", "MS2", "MS3", "RST", "SLP", "STEP", "DIR"], -6.35) + col(["VMOT", "GND_1", "2B", "2A", "1A", "1B", "VDD", "GND_2"], 6.35)
A4988_BUILD = build(15.24, 20.32, "green", hdr(A4988_LAY, split=0.0),
                    chips=[("driver", 8.0, 8.0, 0.9, 0.0, 1.5, "A4988"), ("pot", 2.2, 2.2, 1.6, 0.0, -6.0, "")],
                    labels=[("A4988", 1.1, 0.0, -2.0)],
                    parts_at=[("chip", 0.0, 1.5, BT + 3.0), ("pot", 0.0, -6.0, BT + 2.4)],
                    doc="A4988 carrier (Pololu 1182).")
entry(
    "pololu-a4988", "A4988 stepper motor driver carrier (Pololu)", "output",
    "Drives one bipolar stepper motor with STEP and DIR pins, in five microstep modes, on a 0.6 by 0.8 inch board.",
    [["Motor supply (VMOT)", "8 to 35 V (product page)"], ["Logic supply (VDD)", "3 to 5.5 V"],
     ["Output current", "about 1 A per coil without a heat sink (rated 2 A with cooling)"],
     ["Microsteps", "full, 1/2, 1/4, 1/8, 1/16"],
     ["Current limit", "set with the trimmer; VREF = 8 x I x 0.068 ohm (product page)"],
     ["Board", "0.6 x 0.8 in (15.2 x 20.3 mm), 16 pins on two rows of 8"]],
    [part("chip", "A4988 driver IC", "Allegro's microstepping driver. It turns each STEP pulse into the right current in the coils, with current limiting and over-temperature protection."),
     part("pot", "Current trimmer", "Sets the maximum coil current. Turn it while measuring the coil current or the VREF test point.")],
    ["Plugging or unplugging the motor while the driver is powered can destroy it (product page).",
     "The board uses low-ESR ceramic capacitors, so long supply wires can cause voltage spikes above the 35 V limit. Put a large electrolytic capacitor across VMOT and GND.",
     "RST floats on the board, so tie it to SLP or the driver stays off. EN is active low: tie it to GND to keep the driver on.",
     "Full steps need MS1, MS2 and MS3 left open. Microstepping needs the current limit set low enough, or the motor skips steps (product page)."],
    "Board size (0.6 x 0.8 in) and the two 1x8 header rows (0.5 in apart, 0.1 in pitch) follow Pololu's dimensioned photo. Pin names are the ones printed on the back of the board, and the columns are mirrored to match the top view (picture 0J10063, which shows the driver IC and trimmer). The driver IC, trimmer and capacitors are placed by eye.",
    [S("Pololu product 1182: A4988 Stepper Motor Driver Carrier", PRODUCT + "1182", "specs, pins, supply ranges, microstep table, current-limit formula, warnings"),
     S("Pololu A4988 carrier photo with dimensions (picture 0J10061)", IMG + "0J10061.1200.jpg", "board size 0.6 x 0.8 in and the pin names in order (back side)"),
     S("Pololu A4988 carrier top view (picture 0J10063)", IMG + "0J10063.1200.jpg", "component side, confirms the mirrored column order")],
    "Full-step test: one turn, then reverse", "step_one_turn", STEP_SKETCH, A4988_BUILD, A4988_PINS,
    wiring=[UNO_W("VDD", "5V"), UNO_W("GND_1", "GND_1"), UNO_W("STEP", "D3"), UNO_W("DIR", "D4"),
            UNO_W("EN", "GND_1", True), UNO_W("RST", "5V", True), UNO_W("SLP", "5V", True)],
    interfaces=("step and direction",))

# ---------------------------------------------------------------- 2. DRV8825
DRV_PINS = [
    P_("VMOT", "VMOT", "power", "Motor supply, 8.2 to 45 V (product page). The board has a built-in logic regulator, so VMOT is the only supply it needs. Add a 47 uF or larger electrolytic across VMOT and GND (page).", accepts=[8.2, 45]),
    P_("GND_1", "GND", "gnd", "Ground."),
    P_("B2", "B2", "lead", "Motor coil B, end 2. Coil B runs between B1 and B2."),
    P_("B1", "B1", "lead", "Motor coil B, end 1."),
    P_("A1", "A1", "lead", "Motor coil A, end 1. Coil A runs between A1 and A2."),
    P_("A2", "A2", "lead", "Motor coil A, end 2."),
    P_("FLT", "FLT", "sig_out", "Fault output, active low (overbar). It goes low on over-current or over-temperature. A 1.5 kOhm series resistor protects it, so it is safe on a logic supply (page). The board's 10k pull-up to SLP means no external pull-up is needed while SLP is high.", drives_v=5.0),
    P_("GND_2", "GND", "gnd", "Ground (second GND pin)."),
    P_("EN", "EN", "sig_in", "Enable, active low (overbar). Low enables the driver, and it is enabled by default if left open (page)."),
    P_("M0", "M0", "sig_in", "Microstep select 0. Internal 100k pull-down: open means full steps. Six modes down to 1/32 step, with the table on the product page."),
    P_("M1", "M1", "sig_in", "Microstep select 1. Internal 100k pull-down."),
    P_("M2", "M2", "sig_in", "Microstep select 2. Internal 100k pull-down."),
    P_("RST", "RST", "sig_in", "Reset, active low. Both RST and SLP must be high (2.2 to 5.25 V, page) for the driver to run. Tie them together."),
    P_("SLP", "SLP", "sig_in", "Sleep, active low. The board pulls it low through 1M by default, so the driver stays off until SLP is high."),
    P_("STEP", "STEP", "sig_in", "Each rising edge moves the motor one microstep (at least 1.9 us high and 1.9 us low, page)."),
    P_("DIR", "DIR", "sig_in", "Direction. Pulled low internally. Leave it open if you only turn one way."),
]
# Labels were read from the back-side photo (picture 0J4231, which shows the thermal pad, not the IC); mirrored to the top.
DRV_LAY = col(["EN", "M0", "M1", "M2", "RST", "SLP", "STEP", "DIR"], -6.35) + col(["VMOT", "GND_1", "B2", "B1", "A1", "A2", "FLT", "GND_2"], 6.35)
DRV_BUILD = build(15.24, 20.32, "purple", hdr(DRV_LAY),
                  chips=[("driver", 8.0, 8.0, 0.9, 0.0, 1.5, "DRV8825"), ("pot", 2.2, 2.2, 1.6, 0.0, -6.0, "")],
                  labels=[("DRV8825", 1.0, 0.0, -2.0)],
                  parts_at=[("chip", 0.0, 1.5, BT + 3.0), ("pot", 0.0, -6.0, BT + 2.4)],
                  doc="DRV8825 carrier (Pololu 2133).")
entry(
    "pololu-drv8825", "DRV8825 stepper motor driver carrier (Pololu)", "output",
    "A high-current stepper driver with down to 1/32 microstepping, on the same 0.6 by 0.8 inch layout as the A4988, with no separate logic supply.",
    [["Motor supply (VMOT)", "8.2 to 45 V (product page)"], ["Logic", "built-in regulator, logic high 2.2 to 5.25 V"],
     ["Output current", "about 1.5 A per coil without a heat sink (2.2 A rated with cooling)"],
     ["Microsteps", "six modes, down to 1/32 step"],
     ["Current limit", "I = 2 x VREF (page): VREF of 0.5 V for 1 A"],
     ["Board", "0.6 x 0.8 in (15.2 x 20.3 mm), 16 pins"]],
    [part("chip", "DRV8825 driver IC", "TI's microstepping driver. It has 1/32 microstepping, adjustable current limiting and over-current and over-temperature shutdown."),
     part("pot", "Current trimmer", "Sets the current limit. The page says the current limit is twice VREF; VREF is on a via next to the trimmer's test point.")],
    ["The page warns that the board's low-ESR capacitors can make LC spikes above the 45 V limit, even at 12 V supply, on long leads. Add a 47 uF or larger electrolytic across VMOT and GND.",
     "Measure the coil current, not the supply current, to set the limit (page). The supply current reads much lower.",
     "Its pinout matches the A4988, but there is no VDD: the pin in that spot is FLT, the fault output, and the board does not need a logic supply.",
     "Microstepping only works when the current limit is set low enough that current limiting is active (page)."],
    "Board size and the two 1x8 header rows (0.6 x 0.8 in, 0.5 in apart, 0.1 in pitch) follow Pololu's dimensioned photo, which is the back of the board. Pin names come from that photo and the columns are mirrored to the top view, where the chip and trimmer are. The driver IC and trimmer are placed by eye.",
    [S("Pololu product 2133: DRV8825 Stepper Motor Driver Carrier, High Current", PRODUCT + "2133", "specs, supply range, pins, microstep and current-limit facts, A4988 differences"),
     S("Pololu DRV8825 carrier photo with pin labels (picture 0J4231)", IMG + "0J4231.1200.jpg", "board size 0.6 x 0.8 in and the pin labels in order"),
     S("TI DRV8825 datasheet", TI + "drv8825.pdf", "driver IC reference for the pin names")],
    "Full-step test: one turn, then reverse", "step_one_turn", STEP_SKETCH, DRV_BUILD, DRV_PINS,
    wiring=[UNO_W("GND_1", "GND_1"), UNO_W("EN", "GND_1", True), UNO_W("RST", "5V", True), UNO_W("SLP", "5V", True),
            UNO_W("STEP", "D3"), UNO_W("DIR", "D4")],
    interfaces=("step and direction",))

# ---------------------------------------------------------------- 3. DRV8833 dual motor driver
DRV33_PINS = [
    P_("GND_1", "GND", "gnd", "Ground for the motor and the logic."),
    P_("VIN", "VIN", "power", "Motor supply, reverse-protected, 2.7 to 10.8 V (page). Below 5 V the maximum output current drops a little.", accepts=[2.7, 10.8]),
    P_("BOUT1", "BOUT1", "lead", "Motor B output 1. Motor B is wired between BOUT1 and BOUT2."),
    P_("BOUT2", "BOUT2", "lead", "Motor B output 2."),
    P_("AOUT2", "AOUT2", "lead", "Motor A output 2. Motor A is wired between AOUT1 and AOUT2."),
    P_("AOUT1", "AOUT1", "lead", "Motor A output 1."),
    P_("AISEN", "AISEN", "nc", "Current sense for motor A. The board ties it to GND, which turns current limiting off. Leave it alone unless you cut the break points and add sense resistors (page)."),
    P_("BISEN", "BISEN", "nc", "Current sense for motor B. Same as AISEN: tied to GND by default, so current limiting is off."),
    P_("GND_2", "GND", "gnd", "Ground (second GND pin)."),
    P_("VMM", "VMM", "power", "The motor supply after the reverse-protection MOSFET (page). It is meant as an output for powering other parts; do not feed it a second supply.", accepts=[2.7, 10.8]),
    P_("BIN1", "BIN1", "sig_in", "Input 1 for motor B. PWM can go here. The inputs are pulled low inside, so motor B stays off until driven (page)."),
    P_("BIN2", "BIN2", "sig_in", "Input 2 for motor B."),
    P_("AIN2", "AIN2", "sig_in", "Input 2 for motor A."),
    P_("AIN1", "AIN1", "sig_in", "Input 1 for motor A. PWM can go here for speed control."),
    P_("SLP", "SLP", "sig_in", "nSLEEP (labelled SLP): low puts the chip in a low-power sleep. Pulled high on the board, so you can leave it open."),
    P_("FLT", "FLT", "sig_out", "nFAULT (labelled FLT): open-drain output, low on over-current, over-temperature or under-voltage. Floats otherwise, so it needs a pull-up if you read it (page)."),
]
# Columns from Pololu's labelled TOP view (picture 0J3866), top pin first.
DRV33_LAY = col(["GND_1", "VMM", "BIN1", "BIN2", "AIN2", "AIN1", "SLP", "FLT"], -5.08) + col(["GND_2", "VIN", "BOUT1", "BOUT2", "AOUT2", "AOUT1", "AISEN", "BISEN"], 5.08)
DRV33_BUILD = build(12.7, 20.32, "red", hdr(DRV33_LAY),
                    chips=[("driver", 7.0, 7.0, 0.9, 0.0, 0.0, "DRV8833")],
                    labels=[("DRV8833", 1.0, 0.0, -6.5)],
                    parts_at=[("chip", 0.0, 0.0, BT + 2.8)],
                    doc="DRV8833 dual motor driver carrier (Pololu 2130).")
DRV33_SKETCH = """
// DRV8833 test: motor A forward at 60 percent, stop, reverse at 60 percent, stop.
// Wiring: AIN1 -> D5 (PWM), AIN2 -> D6 (PWM), GND -> GND, SLP -> 5V.
// Motor A goes across AOUT1 and AOUT2. The motor supply goes on VIN (2.7 to 10.8 V), not to the Uno.
// Both inputs low disables the outputs (the page: inputs are pulled low, so the outputs are off by default).

const int AIN1 = 5;
const int AIN2 = 6;

void setup() {
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
}

void loop() {
  analogWrite(AIN2, 0);
  analogWrite(AIN1, 153);      // 60 percent of 255
  delay(2000);
  analogWrite(AIN1, 0);        // both low: outputs off, the motor coasts
  delay(1000);
  analogWrite(AIN1, 0);
  analogWrite(AIN2, 153);
  delay(2000);
  analogWrite(AIN2, 0);
  delay(1000);
}
"""
entry(
    "pololu-drv8833", "DRV8833 dual motor driver carrier (Pololu)", "output",
    "Drives two brushed DC motors, or one stepper coil pair, both ways, from 2.7 to 10.8 V in a narrow 0.5 by 0.8 inch board.",
    [["Motor supply (VIN)", "2.7 to 10.8 V, reverse protected (product page)"],
     ["Output current", "1.2 A continuous per channel, 2 A peak (product page)"],
     ["Control", "two PWM-capable inputs per motor; both low disables the outputs"],
     ["Board", "0.5 x 0.8 in (12.7 x 20.3 mm), 16 pins on two rows of 8"]],
    [part("chip", "DRV8833 driver IC", "TI's dual H-bridge motor driver. It has protection against under-voltage, over-current and over-temperature.")],
    ["Over-temperature shutdown comes before the rated current: the page's tests show 1.2 to 1.3 A per channel is sustainable for minutes, and 1.5 A for about a minute.",
     "VIN below 5 V reduces the maximum output current a little (page).",
     "nFAULT is open drain. Read it only with a pull-up on the input, or the pin floats.",
     "Current limiting is off by default because AISEN and BISEN are tied to GND. Adding limiting means cutting the break points and soldering sense resistors (page)."],
    "Board outline (0.5 x 0.8 in) and the two 1x8 header rows (0.4 in apart, 0.1 in pitch) follow Pololu's dimensioned photo; the pin columns are taken from Pololu's labelled top view, so the left and right columns match the silkscreen. The IC is placed by eye.",
    [S("Pololu product 2130: DRV8833 Dual Motor Driver Carrier", PRODUCT + "2130", "specs, pinout table, current ratings, sense-resistor and fault notes"),
     S("Pololu DRV8833 carrier labelled top view (picture 0J3866)", IMG + "0J3866.1200.png", "pin label order, left and right columns as printed on the top"),
     S("Pololu DRV8833 carrier bottom view with dimensions (picture 0J3865)", IMG + "0J3865.1200.jpg", "board size 0.5 x 0.8 in"),
     S("TI DRV8833 datasheet", TI + "drv8833.pdf", "driver IC reference for the pin names")],
    "Motor A forward and back", "motor_a_pwm", DRV33_SKETCH, DRV33_BUILD, DRV33_PINS,
    wiring=[UNO_W("AIN1", "D5"), UNO_W("AIN2", "D6"), UNO_W("GND_1", "GND_1"), UNO_W("SLP", "5V", True)],
    interfaces=("PWM", "digital direction"))

# ---------------------------------------------------------------- 4. DRV8838 single brushed motor driver
DRV38_PINS = [
    P_("GND_1", "GND", "gnd", "Ground for the motor and the logic supplies."),
    P_("VIN", "VIN", "power", "Reverse-protected motor supply, 0 to 11 V. The protection starts to cost performance below a few volts, and 1.5 V is the lowest usable input (page).", accepts=[1.5, 11]),
    P_("OUT2", "OUT2", "lead", "H-bridge output 2. The motor goes between OUT1 and OUT2."),
    P_("OUT1", "OUT1", "lead", "H-bridge output 1."),
    P_("VM", "VM", "power", "The motor supply after the reverse-protection MOSFET (page). Intended as an output; it can power other parts, not a second source.", accepts=[1.5, 11]),
    P_("GND_2", "GND", "gnd", "Ground (second GND pin)."),
    P_("VCC", "VCC", "power", "Logic supply, 1.8 to 7 V (page). Typically a few mA, so a microcontroller pin can also power it dynamically.", accepts=[1.8, 7]),
    P_("ENABLE", "ENABLE", "sig_in", "Speed input (labelled EN on the board). A high level drives the motor. PWM here sets the speed; the page says logic low is the default."),
    P_("PHASE", "PHASE", "sig_in", "Direction input (labelled PH). Low is the default. Flip it to reverse the motor."),
    P_("SLEEP", "SLEEP", "sig_in", "Sleep and coast input (labelled SLP). High is normal operation. The board pulls it high through 10k, so it is awake by default."),
]
# Columns from Pololu's labelled TOP view (picture 0J5752), top pin first.
DRV38_LAY = col(["GND_1", "VCC", "ENABLE", "PHASE", "SLEEP"], -3.81) + col(["GND_2", "VIN", "OUT2", "OUT1", "VM"], 3.81)
DRV38_BUILD = build(10.16, 12.7, "green", hdr(DRV38_LAY, left_dx=-2.6, right_dx=2.6),
                    chips=[("driver", 4.5, 4.5, 0.9, 0.0, 0.0, "DRV8838")],
                    labels=[("DRV8838", 0.8, 0.0, -4.4)],
                    parts_at=[("chip", 0.0, 0.0, BT + 2.0)],
                    doc="DRV8838 single motor driver carrier (Pololu 2990).")
DRV38_SKETCH = """
// DRV8838 test: the motor ramps up forward, stops, then ramps up in reverse.
// Wiring: ENABLE -> D9 (PWM), PHASE -> D8, GND -> GND, VCC -> 5V, SLEEP -> 5V.
// The motor supply goes on VIN (0 to 11 V), not to the Uno.

const int PHASE_PIN = 8;
const int ENABLE_PIN = 9;

void setup() {
  pinMode(PHASE_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
}

void ramp(bool reverse) {
  digitalWrite(PHASE_PIN, reverse ? HIGH : LOW);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(ENABLE_PIN, s);
    delay(20);
  }
  analogWrite(ENABLE_PIN, 0);
  delay(1000);
}

void loop() {
  ramp(false);
  ramp(true);
}
"""
entry(
    "pololu-drv8838", "DRV8838 single brushed motor driver carrier (Pololu)", "output",
    "Drives one small brushed DC motor both ways, with PWM speed, from a 0.4 by 0.5 inch board with 10 pins.",
    [["Motor supply (VIN)", "0 to 11 V, reverse protected (product page)"],
     ["Output current", "1.7 A continuous (1.8 A peak) (product page)"],
     ["Logic supply (VCC)", "1.8 to 7 V"],
     ["Board", "0.4 x 0.5 in (10.2 x 12.7 mm), 10 pins on two rows of 5"]],
    [part("chip", "DRV8838 driver IC", "TI's single H-bridge motor driver with PHASE/ENABLE control, under-voltage, over-current and over-temperature protection.")],
    ["The page's tests show the chip overheats at lower currents than the rating: 1.8 A runs for 30 seconds to a few minutes before shutdown.",
     "When both VIN and VCC are at a few volts, the chip overheats sooner and the maximum output current drops (page).",
     "VIN has reverse-voltage protection, which hurts performance below a few volts. Feed VM directly to bypass it (page).",
     "It drives one motor only. For two motors, use the DRV8833 or DRV8835 carriers."],
    "Board outline (0.4 x 0.5 in) and the two 1x5 header rows (0.3 in apart, 0.1 in pitch) follow Pololu's dimensioned bottom-view photo; the pin columns are taken from Pololu's labelled top view, so the left and right columns match the silkscreen. The IC is placed by eye.",
    [S("Pololu product 2990: DRV8838 Single Brushed DC Motor Driver Carrier", PRODUCT + "2990", "specs, pinout table, supply ranges, thermal notes"),
     S("Pololu DRV8838 carrier labelled top view (picture 0J5752)", IMG + "0J5752.1200.jpg", "pin label order, left and right columns as printed on the top"),
     S("Pololu DRV8838 carrier bottom view with dimensions (picture 0J5751)", IMG + "0J5751.1200.jpg", "board size 0.4 x 0.5 in")],
    "Ramp a motor forward and back", "ramp_both_ways", DRV38_SKETCH, DRV38_BUILD, DRV38_PINS,
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND_1", "GND_1"), UNO_W("ENABLE", "D9"), UNO_W("PHASE", "D8"),
            UNO_W("SLEEP", "5V", True)],
    interfaces=("PWM", "digital direction"))

# ---------------------------------------------------------------- 5. QTR-8RC reflectance array
QTR_PINS = [P_(f"OUT{k}", f"OUT{k}", "io", f"Sensor {k} output. Drive it high to charge the line, release it, and time how long it takes to fall. Bright surfaces give a short time, dark ones a long time (page: tens of microseconds to a few milliseconds).") for k in range(8, 0, -1)]
QTR_PINS += [
    P_("LEDON", "LEDON", "sig_in", "Switches the IR emitters. The page says the MOSFET gate is pulled high by default (LEDs on) and that a low level turns the LEDs off, which saves power."),
    P_("VCC", "VCC", "power", "Supply, 3.3 to 5.0 V (product page). For 3.3 V, short the two 3.3V BYPASS pads on the board (silkscreen).", accepts=[3.3, 5.0]),
    P_("GND", "GND", "gnd", "Ground."),
]
QTR_LAY = row([f"OUT{k}" for k in range(8, 0, -1)] + ["LEDON", "VCC", "GND"], -3.0, 3.0 - 12.7)
QTR_EXTRAS = []
for k in range(8):
    x = round((k - 3.5) * 9.525, 3)
    QTR_EXTRAS.append(f'kit.cyl("ir_emitter_{k + 1}", 1.3, 0.8, {x - 1.6:.3f}, 1.5, BT, P["ic"], 24)')
    QTR_EXTRAS.append(f'kit.cyl("ir_receiver_{k + 1}", 1.3, 0.8, {x + 1.6:.3f}, 1.5, BT, kit.mat("ir_dark", (0.05, 0.02, 0.02), 0, .3), 24)')
QTR_BUILD = build(74.93, 12.7, "red", hdr(QTR_LAY, left_dx=0.0, right_dx=0.0), extras=QTR_EXTRAS,
                  labels=[("IRS02A", 1.2, -12.0, 4.0)], parts_at=[("pairs", 0.0, 1.5, BT + 1.5)],
                  doc="QTR-8RC reflectance sensor array (Pololu 961).")
QTR_SKETCH = """
// QTR-8RC reflectance array: charge each sensor line, let it decay, time the decay (the RC method).
// Wiring: OUT1 -> D2, OUT2 -> D3, ... OUT8 -> D9, LEDON -> D10, VCC -> 5V, GND -> GND.

const uint8_t SENSOR_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};   // OUT1 .. OUT8
const int LED_ON_PIN = 10;
const unsigned long TIMEOUT_US = 3000;

unsigned long readSensor(uint8_t pin) {
  pinMode(pin, OUTPUT);
  digitalWrite(pin, HIGH);          // charge the line
  delayMicroseconds(10);
  pinMode(pin, INPUT);              // let it decay through the phototransistor
  unsigned long start = micros();
  while (digitalRead(pin) == HIGH && micros() - start < TIMEOUT_US) {
  }
  return micros() - start;          // short = bright surface, long = dark
}

void setup() {
  Serial.begin(9600);
  pinMode(LED_ON_PIN, OUTPUT);
  digitalWrite(LED_ON_PIN, HIGH);   // IR emitters on
}

void loop() {
  for (int i = 0; i < 8; i++) {
    Serial.print(readSensor(SENSOR_PIN[i]));
    Serial.print(i < 7 ? " " : "\\n");
  }
  delay(200);
}
"""
entry(
    "pololu-qtr-8rc", "QTR-8RC reflectance sensor array (Pololu)", "sensor",
    "A row of eight infrared reflectance sensors for line following. Each one is read as a timed digital pulse, with no analog circuit.",
    [["Supply", "3.3 to 5.0 V; about 100 mA with the emitters on (product page)"],
     ["Outputs", "8 digital I/O lines, read by the RC decay time"],
     ["Spacing", "0.375 in (9.5 mm) between sensors"],
     ["Sensing distance", "best at 0.125 in (3 mm), up to 0.375 in (9.5 mm)"],
     ["Board", "2.95 x 0.5 in (75 x 12.7 mm), 11-pin header strip"]],
    [part("pairs", "Eight IR emitter and receiver pairs", "Each pair is an infrared LED (emitter) and a phototransistor (receiver). The emitters are switched on two at a time, through a shared MOSFET driven by LEDON.")],
    ["Reading one sensor takes time: charge, release and wait for the decay. Read the eight sensors one after another, not in parallel.",
     "The IR emitters draw most of the 100 mA. Pull LEDON low to switch them off when you do not need them (page).",
     "The header strip is 25 pins. Break off an 11x1 row (as this entry wires it) or solder wires straight to the board (page).",
     "The 100 ohm resistor in the kit is needed only after you cut the board into two pieces (page)."],
    "Board outline and the 11x1 header row follow Pololu's dimensioned photo and its labelled 11x1 pin picture (0.5 in board width, 0.1 in pitch). The sensor pairs are drawn at their 0.375 in spacing, but their size is approximate.",
    [S("Pololu product 961: QTR-8RC Reflectance Sensor Array", PRODUCT + "961", "specs, RC read method, LEDON and 3.3 V notes, header-strip notes"),
     S("Pololu QTR-8x labelled 11x1 pin photo (picture 0J621)", IMG + "0J621.1200.jpg", "pin order: OUT8 to OUT1, LEDON, VCC, GND"),
     S("Pololu QTR-8A and QTR-8RC dimensions photo (picture 0J623)", IMG + "0J623.1200.jpg", "board size 2.95 x 0.5 in")],
    "Read eight line sensors", "read_eight", QTR_SKETCH, QTR_BUILD, QTR_PINS,
    wiring=[UNO_W("OUT1", "D2"), UNO_W("OUT2", "D3"), UNO_W("OUT3", "D4"), UNO_W("OUT4", "D5"),
            UNO_W("OUT5", "D6"), UNO_W("OUT6", "D7"), UNO_W("OUT7", "D8"), UNO_W("OUT8", "D9"),
            UNO_W("LEDON", "D10"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    interfaces=("RC decay timing",))

# ---------------------------------------------------------------- 6. D24V5F5 5 V step-down regulator
REG_SKETCH_5V = """
// Read the 5 V output of a D24V5F5 step-down regulator on A0.
// Wiring: VOUT -> A0 (5 V is inside the Uno's 0 to 5 V input range), GND -> GND.
// VIN takes 5.1 to 36 V from a separate supply. The Uno's 5 V pin is too low for it.

const float EXPECTED = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("output ");
  Serial.print(v, 2);
  Serial.print(" V (expected ");
  Serial.print(EXPECTED, 2);
  Serial.println(" V)");
  delay(500);
}
"""
D5_PINS = [
    P_("VOUT", "VOUT", "power", "Regulated 5 V output, up to about 500 mA typical (product page).", volts=5.0),
    P_("GND", "GND", "gnd", "Ground."),
    P_("VIN", "VIN", "power", "Input, 5.1 to 36 V (product page table). The input must stay above 5 V plus the dropout voltage. There is no reverse-voltage protection.", accepts=[5.1, 36]),
    P_("SHDN", "SHDN", "sig_in", "Shutdown. Drive it below 0.4 V to turn the output off. A 100k pull-up to VIN keeps the board on when the pin is open (page)."),
]
# The page says the four connections are labelled on the BACK of the board: the order is mirrored to the top view.
D5_BUILD = build(10.16, 12.7, "green", hdr(row(["SHDN", "VIN", "GND", "VOUT"], -5.08, -3.81), 0.0, 0.0),
                 chips=[("buck", 3.5, 3.5, 1.0, 0.0, 2.0, "")],
                 extras=['kit.box("coil", 3.0, 3.0, 2.0, 0.0, 4.5, BT, P["plastic"], 0.3)',
                         'kit.box("cap", 2.0, 2.0, 2.5, -3.0, 1.0, BT, kit.mat("cap_blue", (0.1, 0.3, 0.6), 0, .5), 0.2)'],
                 parts_at=[("buck", 0.0, 0.0, BT + 3.2), ("coil", 0.0, 4.5, BT + 4.4)],
                 doc="D24V5F5 step-down regulator (Pololu 2843).")
entry(
    "pololu-d24v5f5", "D24V5F5 5 V step-down regulator, 500 mA (Pololu)", "power",
    "A small switching regulator that turns 5.1 to 36 V into a steady 5 V at up to 500 mA. It is more efficient than a linear regulator, so it runs cooler.",
    [["Output", "5 V, 500 mA typical maximum (product page)"],
     ["Input", "5.1 to 36 V (product page)"],
     ["Efficiency", "80 to 95 percent (product page)"],
     ["Board", "0.5 x 0.4 in (13 x 10 x 3 mm), four 0.1 in pins"]],
    [part("buck", "Buck regulator IC", "The switching controller and power switch. It switches the input on and off so the output is 5 V on average."),
     part("coil", "Inductor", "Stores energy each switching cycle, smoothing the switched pulses into a steady output.")],
    ["Keep VIN above the 5.1 V minimum in the page's table. The page says the real floor is 5 V plus the dropout voltage, which its dropout graph shows against current.",
     "Long leads can make VIN spike above 36 V when you connect power, and the regulator is destroyed above that. Add a bulk electrolytic capacitor near the board (the page's LC spike notes).",
     "No reverse-voltage protection: a reversed supply destroys it (product page).",
     "500 mA is the typical maximum. The output limit falls with temperature and input voltage (page note 1)."],
    "Outline and the four-pin row follow Pololu's dimensioned bottom-view photo (0.4 x 0.5 in, 0.1 in pins). The page says the pin labels are on the back, so the pin order is mirrored to the top view. The IC, coil and capacitor are placed by eye and are approximate.",
    [S("Pololu product 2843: 5V, 500mA Step-Down Voltage Regulator D24V5F5", PRODUCT + "2843", "specs, input range table, SHDN and LC-spike notes"),
     S("Pololu D24V5Fx dimensions photo (picture 0J5237)", IMG + "0J5237.1200.jpg", "board size 0.4 x 0.5 in and the pin order VOUT, GND, VIN, SHDN")],
    "Check the 5 V output", "check_5v_out", REG_SKETCH_5V, D5_BUILD, D5_PINS)

# ---------------------------------------------------------------- 7. D24V50F5 5 V, 5 A step-down regulator
REG_SKETCH_5A = REG_SKETCH_5V.replace("D24V5F5", "D24V50F5").replace("500 mA", "5 A").replace(
    "VIN takes 5.1 to 36 V from a separate supply. The Uno's 5 V pin is too low for it.",
    "VIN takes 6 to 38 V from a separate supply. The Uno's 5 V pin is too low for it.")
D50_PINS = [
    P_("EN", "ENABLE", "sig_in", "Enable. Pulled up to VIN through 100k, so the board runs when this pin is open. Drive it below 0.6 V to put the board in its low-power state (page)."),
    P_("VIN", "VIN", "power", "Input, 6 to 38 V (product page). The effective minimum is 5 V plus the dropout voltage, about 0.7 to 1.5 V depending on load (page).", accepts=[6, 38]),
    P_("GND_1", "GND", "gnd", "Ground. Two GND pins are the same net."),
    P_("GND_2", "GND", "gnd", "Ground (second GND pin)."),
    P_("VOUT", "VOUT", "power", "Regulated 5 V output, 5 A typical maximum (product page).", volts=5.0),
]
D50_BUILD = build(17.78, 20.32, "green", hdr(row(["EN", "VIN", "GND_1", "GND_2", "VOUT"], -8.0, -5.08), 0.0, 0.0),
                  chips=[("buck", 6.0, 6.0, 1.0, 0.0, 2.5, "")],
                  extras=['kit.box("coil", 7.0, 6.0, 4.0, 0.0, 6.0, BT, P["plastic"], 0.4)',
                          'kit.box("cap", 5.5, 5.5, 4.0, 4.5, 2.0, BT, kit.mat("cap_blue2", (0.1, 0.3, 0.6), 0, .5), 0.2)'],
                  parts_at=[("buck", 0.0, 0.0, BT + 3.5), ("coil", 0.0, 6.0, BT + 4.4)],
                  doc="D24V50F5 5 A step-down regulator (Pololu 2851).")
entry(
    "pololu-d24v50f5", "D24V50F5 5 V step-down regulator, 5 A (Pololu)", "power",
    "A 5 A switching regulator that turns 6 to 38 V into 5 V. It has an enable pin and runs cool compared with a linear regulator of the same output.",
    [["Output", "5 V, 5 A typical maximum (product page)"],
     ["Input", "6 to 38 V (product page)"],
     ["Efficiency", "85 to 95 percent (product page)"],
     ["Quiescent current", "under 1 mA (product page)"],
     ["Board", "0.7 x 0.8 x 0.35 in (17.8 x 20.3 x 8.8 mm), five 0.1 in pins"]],
    [part("buck", "Buck regulator IC", "The switching regulator. It runs at a frequency that changes with load to keep the efficiency high."),
     part("coil", "Power inductor", "A large inductor that stores energy each switching cycle, so the output stays smooth at high current.")],
    ["The page's input range starts at 6 V. The dropout voltage (0.7 to 1.5 V) sets the real floor, so keep VIN at least 1.5 V above 5 V.",
     "Long leads can make the input spike above the 38 V maximum; the page's LC spike note applies here too.",
     "The current limit falls as the regulator heats up (page note). A 5 A load needs cooling.",
     "Driving ENABLE below 0.6 V switches the output off, but the board still draws a small current through its pull-up (page)."],
    "Pin row and board outline follow Pololu's labelled top-view photo and its dimensions (0.7 x 0.8 in, five pins on 0.1 in). The IC, inductor and capacitor are placed by eye and are approximate.",
    [S("Pololu product 2851: 5V, 5A Step-Down Voltage Regulator D24V50F5", PRODUCT + "2851", "specs, input range, dropout, ENABLE notes, board size 0.7 x 0.8 in"),
     S("Pololu D24V50F5 top view with labelled pinout (picture 0J5850)", IMG + "0J5850.1200.jpg", "pin order: ENABLE, VIN, GND, GND, VOUT")],
    "Check the 5 V output", "check_5v_out_5a", REG_SKETCH_5A, D50_BUILD, D50_PINS)
