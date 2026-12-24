"""Batch: Pololu carrier boards (part 3): DRV8834 low-voltage stepper driver.

Facts come from the Pololu product page (pin behaviour, ratings, jumper notes). Board size and the 1x8 header rows
come from Pololu's dimensioned photo (picture 0J4347), which shows the BACK of the board (the exposed thermal pad and
vias, no driver IC). The pin names printed there are therefore mirrored to the top view before use, as the
pinout order of the component side. The driver IC and trimmer are placed by eye.

    python tools/gen/batch_pololu_3.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PRODUCT = "https://www.pololu.com/product/"
IMG = "https://a.pololu-files.com/picture/"
TI = "https://www.ti.com/lit/ds/symlink/"
BT = 1.6
PCB_GREEN = (0.04, 0.32, 0.10)
UNO = "arduino-uno-r3"


def col(names, x, pitch=2.54):
    n = len(names)
    return [(nm, x, (n - 1) / 2 * pitch - i * pitch) for i, nm in enumerate(names)]


def build(W, H, pins, chips=(), labels=(), parts_at=(), doc=""):
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb_green", {PCB_GREEN}, 0, .5), 0.0)']
    for k, (pid, x, y, dx) in enumerate(pins):
        L.append(f'kit.cyl("pad", 0.85, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        L.append(f'kit.male_pin("h{k}", {x:.3f}, {y:.3f}, BT, P["gold"], P["plastic"])')
        L.append(f'kit.pin_anchor("{pid}", {x + dx:.3f}, {y:.3f}, BT + 0.8)')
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


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


STEP_SKETCH = """
// Stepper driver test: 200 full steps (one turn of a 1.8 degree motor), then reverse.
// Wiring: STEP -> D3, DIR -> D4, GND -> GND, EN -> GND, SLP -> 5V.
// M0 and M1 are left open for full steps (M0 floats, M1 has a pull-down).
// The motor needs its own supply on VMOT (2.5 to 10.8 V). Switch it off before you plug or unplug the motor.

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
    delayMicroseconds(1000);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(1000);
  }
  delay(1000);
  digitalWrite(DIR_PIN, !digitalRead(DIR_PIN));
}
"""

# ---------------------------------------------------------------- DRV8834 (Pololu 2134), top-view pin columns
DRV34_PINS = [
    P_("EN", "ENBL", "sig_in", "Enable (overbar on the silkscreen). Pulled low by 200 kOhm inside, which enables the driver, so it can be left disconnected (page). Pull it high to disable the outputs."),
    P_("M0", "M0", "sig_in", "Microstep select 0. Floats by default (page). M0 and M1 together pick full, half, 1/4, 1/8, 1/16 or 1/32 steps (table on the page)."),
    P_("M1", "M1", "sig_in", "Microstep select 1. Internal 200 kOhm pull-down (page), so leaving M0 and M1 open gives full steps."),
    P_("CFG", "CONFIG", "sig_in", "Optional. Selects the indexer mode (default, for stepper motors) or a phase/enable mode for brushed DC motors. Not connected to a header by default; a jumper enables it (page)."),
    P_("REF", "VREF", "analog", "Optional. The reference voltage for the current limit: current limit = 2 x VREF (page). Not connected to a header by default; a jumper enables it."),
    P_("SLP", "SLP", "sig_in", "Sleep, active low on the chip (nSLEEP). Pulled low by 500 kOhm inside, so the driver is off until SLP is high (2.5 to 5.5 V logic, page)."),
    P_("STEP", "STEP", "sig_in", "Each rising edge moves the motor one microstep. Pulled low by 200 kOhm inside (page)."),
    P_("DIR", "DIR", "sig_in", "Direction. Pulled low by 200 kOhm inside (page)."),
]
DRV34_PINS_RIGHT = [
    P_("VMOT", "VMOT", "power", "Motor supply, 2.5 to 10.8 V (page). Put a large electrolytic capacitor across VMOT and GND close to the board.", accepts=[2.5, 10.8]),
    P_("GND_1", "GND", "gnd", "Ground."),
    P_("B2", "B2", "lead", "Motor coil B, end 2. Coil B runs between B1 and B2."),
    P_("B1", "B1", "lead", "Motor coil B, end 1."),
    P_("A1", "A1", "lead", "Motor coil A, end 1. Coil A runs between A1 and A2."),
    P_("A2", "A2", "lead", "Motor coil A, end 2."),
    P_("FLT", "FLT", "sig_out", "Fault output (overbar). Low on over-current, over-temperature or under-voltage. The board connects it to SLP through a 10k pull-up (page), so no external pull-up is needed while SLP is high.", drives_v=5.0),
    P_("GND_2", "GND", "gnd", "Ground (second GND pin)."),
]
# Left column (top view) then right column (top view). The photo's back-side labels are mirrored onto this order.
DRV34_LAY = col([p["id"] for p in DRV34_PINS], -6.35) + col([p["id"] for p in DRV34_PINS_RIGHT], 6.35)
DRV34_BUILD = build(15.24, 20.32, [(pid, x, y, -3.0 if x < 0 else 3.0) for pid, x, y in DRV34_LAY],
                    chips=[("driver", 8.0, 8.0, 0.9, 0.0, 1.5, "DRV8834"), ("pot", 2.2, 2.2, 1.6, 0.0, -6.0, "")],
                    labels=[("DRV8834", 1.0, 0.0, -2.0)],
                    parts_at=[("chip", 0.0, 1.5, BT + 3.0), ("pot", 0.0, -6.0, BT + 2.4)],
                    doc="DRV8834 low-voltage stepper driver carrier (Pololu 2134).")

data = dict(
    name="DRV8834 low-voltage stepper motor driver carrier (Pololu)", category="output",
    summary="A stepper driver for low motor voltages, from 2.5 to 10.8 V, with down to 1/32 microstepping and no separate logic supply.",
    interfaces=["step and direction"], camera=[16, 22, 34],
    specs=[["Motor supply (VMOT)", "2.5 to 10.8 V (product page)"],
           ["Output current", "1.5 A per phase continuously without a heat sink, 2 A peak (product page)"],
           ["Logic", "built-in regulator; SLEEP high at 2.5 to 5.5 V (product page)"],
           ["Microsteps", "full, 1/2, 1/4, 1/8, 1/16, 1/32"],
           ["Current limit", "I = 2 x VREF (product page)"],
           ["Board", "0.6 x 0.8 in (15.2 x 20.3 mm), 16 pins on two rows of 8"]],
    parts=[part("chip", "DRV8834 driver IC", "TI's low-voltage microstepping driver with current limiting and over-temperature protection."),
           part("pot", "Current trimmer", "Sets the current limit. The page explains the VREF test point and the current-limit equation.")],
    gotchas=["Long supply wires can cause LC spikes above the 11.8 V maximum that the page warns about, even at lower supply voltages. Add a large electrolytic capacitor across VMOT and GND.",
             "SLP must be high to run. The board pulls it low internally, so an unconnected SLP leaves the driver off.",
             "CONFIG and VREF are optional pins on jumpers, not on the header by default (page). Leave them alone unless you need them.",
             "Pinout and size are close to the A4988 carrier, so it can replace one in many designs (page), but M0 and M1 select modes differently."],
    model_notes="Board size (0.6 x 0.8 in) and the 1x8 header rows follow Pololu's dimensioned photo of the back of the board. The pin names come from that photo and are mirrored to the top view, the side with the chip and trimmer. The driver IC and trimmer are placed by eye.",
    sources=[S("Pololu product 2134: DRV8834 Low-Voltage Stepper Motor Driver Carrier", PRODUCT + "2134", "supply range, current, mode and pin behaviour, FAULT and CONFIG notes"),
             S("Pololu DRV8834 carrier photo with dimensions (picture 0J4347)", IMG + "0J4347.1200.jpg", "board size and the pin names (back side, mirrored here)"),
             S("TI DRV8834 datasheet", TI + "drv8834.pdf", "driver IC reference for the pin names")],
    code=dict(title="Full-step test: one turn, then reverse", fqbn="arduino:avr:uno", libraries=[]),
    wiring=[UNO_W("GND_1", "GND_1"), UNO_W("EN", "GND_1", True), UNO_W("SLP", "5V", True), UNO_W("STEP", "D3"), UNO_W("DIR", "D4")],
)
emit("pololu-drv8834", DRV34_BUILD, dict(data, pins=DRV34_PINS + DRV34_PINS_RIGHT,
                                         parts=data["parts"]), "step_one_turn", STEP_SKETCH)
