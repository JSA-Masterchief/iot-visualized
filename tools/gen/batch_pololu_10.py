"""Batch: Pololu parts (part 10): Mini Pushbutton Power Switches LV (2808) and SV (2809), Mini MOSFET Slide Switches LV (2810) and SV (2811).

Facts from the Pololu product pages (specs table, pin table, text); pin names and positions from Pololu's labelled pictures
0J6761 (pushbutton) and 0J6541 (slide). Chips, button and slide switch are placed by eye (approximate).

    python tools/gen/batch_pololu_10.py      (from the repo root; writes components/<id>/)
"""
from batch_pololu_9 import *

PB_SKETCH = """
// Turn the load on and off from the Uno through the CTRL pin of the Pololu pushbutton power switch.
// Wiring: switch GND -> Uno GND, CTRL -> D2. Power for the load goes to VIN, the switched supply leaves on VOUT.
// A high pulse on CTRL (above 1 V) turns the switch on, a low pulse turns it off. Leave the pin floating between pulses.

const int CTRL_PIN = 2;

void pulse(bool level) {
  pinMode(CTRL_PIN, OUTPUT);
  digitalWrite(CTRL_PIN, level);
  delay(50);
  pinMode(CTRL_PIN, INPUT);   // float again, as the product page asks
}

void setup() {
  pinMode(CTRL_PIN, INPUT);
}

void loop() {
  pulse(HIGH);    // switch on
  delay(5000);
  pulse(LOW);     // switch off
  delay(5000);
}
"""

SL_SKETCH = """
// Turn the load on and off from the Uno through the ON pin of the Pololu MOSFET slide switch.
// Wiring: switch GND -> Uno GND, ON -> D2. Set the on-board slide switch to OFF first: the ON pin only works then.
// Driving ON above about 1 V turns the switch on; low or disconnected leaves it off.

const int ON_PIN = 2;

void setup() {
  pinMode(ON_PIN, OUTPUT);
}

void loop() {
  digitalWrite(ON_PIN, HIGH);
  delay(5000);
  digitalWrite(ON_PIN, LOW);
  delay(5000);
}
"""

FETS = ("mosfets", 12.0, 3.6, 0.9, 0.0, 6.2, "")


def pushbutton(cid, num, tag, vlo, vhi, absmax, ron, c55, c150, cmax, idrain, ioff, led, vtxt):
    pins = [
        P_("VIN_1", "VIN", "power", f"Switch input, {vtxt} recommended (product page). Reverse-voltage protected. Same net as the other VIN pad.", accepts=[vlo, vhi]),
        P_("VIN_2", "VIN", "power", "Second VIN pad, same net; use both for high currents.", accepts=[vlo, vhi]),
        P_("GND_L1", "GND", "gnd", "Ground (left side). All GND pads are one net."),
        P_("GND_L2", "GND", "gnd", "Ground (left side, second pad)."),
        P_("ON", "ON", "sig_in", "A high pulse (above 1 V) on this pin turns the switch on (product page pin table)."),
        P_("OFF", "OFF", "sig_in", "A high pulse (above 1 V) turns the switch off, so the load can shut off its own power (product page pin table)."),
        P_("CTRL", "CTRL", "sig_in", "Sets the state directly: a high pulse (above 1 V) turns the switch on, a low pulse turns it off. Leave it floating when idle and never drive it high together with OFF (product page pin table)."),
        P_("VOUT_1", "VOUT", "lead", "Switched output: it follows VIN when the switch is on and is open when off. Power cannot flow from VOUT back to VIN (product page)."),
        P_("VOUT_2", "VOUT", "lead", "Second VOUT pad, same net."),
        P_("GND_R1", "GND", "gnd", "Ground (right side)."),
        P_("GND_R2", "GND", "gnd", "Ground (right side, second pad)."),
        P_("B", "B", "sig_in", "Pushbutton terminal B: connect through a momentary switch to A for normal push-on/push-off operation (product page pin table)."),
        P_("A", "A", "sig_in", "Pushbutton terminal A: through a momentary switch to B for push-on/push-off, or through a switch to ground for on-only operation (product page pin table)."),
    ]
    data = dict(
        name=f"Mini Pushbutton Power Switch with Reverse Voltage Protection, {tag} (Pololu {num})", category="module",
        summary=f"Latching solid-state power switch: one press of the button turns power on, the next turns it off. {tag} version for {vtxt}.",
        interfaces=[], camera=[16, 20, 32],
        specs=[["Recommended operating voltage", f"{vtxt} (product page)"],
               ["Absolute maximum voltage", f"{absmax} V (product page)"],
               ["MOSFET on resistance (max)", f"{ron} (product page)"],
               ["Continuous current", f"{c55} A at 55 C, {c150} A at 150 C; maximum {cmax} A (product page)"],
               ["On-state current", f"{idrain} (product page; dominated by the indicator LED)"],
               ["Off-state current", f"{ioff} (product page)"],
               ["Size", "0.6 x 0.7 x 0.12 in, weight 0.6 g (product page)"]],
        parts=[part("fets", "Power MOSFET pair", "Two MOSFETs in series, back to back, that carry the switched current and block reverse voltage (product page)."),
               part("button", "Pushbutton", "The small on-board momentary switch: one press turns the output on, the next turns it off."),
               part("led", f"{led} indicator LED", "Lights when the switch is on.")],
        gotchas=["The switch is one-way: power applied to VOUT cannot be switched to VIN (product page).",
                 "It loses its state when power is removed and usually starts off when power is applied, though near the top of the voltage range it can start on (product page).",
                 f"Do not use it as an emergency cut-off: the product page warns against safety use. Recommended range is {vtxt}; do not exceed {absmax} V.",
                 "Leave CTRL floating between pulses and do not pulse OFF and CTRL high together."],
        model_notes="Pin names and positions from Pololu's pinout picture 0J6761 (left column VIN, VIN, GND, GND, ON, OFF, CTRL; right column VOUT, VOUT, GND, GND, B, A) on a 0.1 in pitch, scaled against the 0.6 x 0.7 in size from the specs table. The MOSFETs, button and LED are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: Mini Pushbutton Power Switch {tag}", PRODUCT + str(num), "specs table, pin table, behaviour"),
                 specs_src(num, ""),
                 S("Pololu Mini Pushbutton Power Switch pinout (picture 0J6761)", IMG + "0J6761.1200.jpg", "pin names and positions")],
        code=dict(title="Switch the load from the Uno", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[UNO_W("GND_L1", "GND_1"), UNO_W("CTRL", "D2")],
    )
    L = ["VIN_1", "VIN_2", "GND_L1", "GND_L2", "ON", "OFF", "CTRL"]
    R = ["VOUT_1", "VOUT_2", "GND_R1", "GND_R2", "B", "A"]
    pads = cols(L, R, -6.35, 6.35, 7.62)
    run(cid, 15.24, 17.78, pads, [FETS, ("button", 4.5, 3.0, 1.8, 0.0, -6.8, "")], [], [("fets", 0.0, 6.2, BT + 0.9), ("button", 0.0, -6.8, BT + 1.8), ("led", 3.0, 0.5, BT + 0.4)],
        f"Mini Pushbutton Power Switch {tag} (Pololu {num}).", data, pins, "ctrl_pulse", PB_SKETCH)


def slide(cid, num, tag, vlo, vhi, absmax, ron, c55, c150, cmax, idrain, led, vtxt):
    pins = [
        P_("VIN_1", "VIN", "power", f"Switch input, {vtxt} recommended (product page). Reverse-voltage protected.", accepts=[vlo, vhi]),
        P_("VIN_2", "VIN", "power", "Second VIN pad, same net; use both above about 5 A (product page).", accepts=[vlo, vhi]),
        P_("GND_L1", "GND", "gnd", "Ground (left side). All GND pads are one net."),
        P_("GND_L2", "GND", "gnd", "Ground (left side, second pad)."),
        P_("ON", "ON", "sig_in", "Digital control: above about 1 V turns the switch on, low or open leaves it off. Only works with the on-board slide switch in the off position. Maximum 30 V on this pin, whatever VIN is (product page)."),
        P_("VOUT_1", "VOUT", "lead", "Switched output: follows VIN when the switch is on, open when off."),
        P_("VOUT_2", "VOUT", "lead", "Second VOUT pad, same net."),
        P_("GND_R1", "GND", "gnd", "Ground (right side)."),
        P_("GND_R2", "GND", "gnd", "Ground (right side, second pad)."),
        P_("GND_R3", "GND", "gnd", "Ground, the pad next to SW: connect an external SPST switch between this and SW (product page)."),
        P_("SW", "SW", "sig_in", "Switch control terminal: with the on-board slide switch set to off, an external switch between SW and ground controls the MOSFETs (product page)."),
    ]
    data = dict(
        name=f"Mini MOSFET Slide Switch with Reverse Voltage Protection, {tag} (Pololu {num})", category="module",
        summary=f"High-side MOSFET power switch operated by a small slide switch or a logic signal. {tag} version for {vtxt}.",
        interfaces=[], camera=[16, 20, 32],
        specs=[["Recommended operating voltage", f"{vtxt} (product page)"],
               ["Absolute maximum voltage", f"{absmax} V (product page)"],
               ["MOSFET on resistance (max)", f"{ron} (product page)"],
               ["Continuous current", f"{c55} A at 55 C, {c150} A at 150 C; maximum {cmax} A (product page)"],
               ["On-state current", f"{idrain} (product page; dominated by the indicator LED)"],
               ["ON pin", "above about 1 V turns on; maximum 30 V (product page)"],
               ["Size", "0.6 x 0.6 x 0.1 in, weight 0.6 g (product page)"]],
        parts=[part("fets", "Power MOSFET pair", "A pair of P-channel MOSFETs wired as a high-side switch with reverse-voltage protection (product page)."),
               part("slide", "Slide switch", "Small slide switch that sets the on/off state; the load current does not flow through it."),
               part("led", f"{led} indicator LED", "Lights when the switch is on.")],
        gotchas=["The state is set only by the physical switch or the ON pin, not by remembered state: it stays correct when power is interrupted (product page).",
                 "The ON pin only controls the switch while the on-board slide switch is in the off position.",
                 f"Recommended {vtxt}, never above {absmax} V. Use more than one pad per power node above 5 A (product page).",
                 "Power cannot be switched from VOUT back to VIN: the switch passes current one way only."],
        model_notes="Pin names and positions from Pololu's pinout picture 0J6541 (left VIN, VIN, GND, GND, ON; right VOUT, VOUT, GND, GND, GND, SW) on a 0.1 in pitch, scaled against the 0.6 x 0.6 in size. The three centre holes for an external switch are not modelled. The MOSFETs and slide switch are placed by eye: approximate.",
        sources=[S(f"Pololu product {num}: Mini MOSFET Slide Switch {tag}", PRODUCT + str(num), "specs table, usage text, ON pin"),
                 specs_src(num, ""),
                 S("Pololu Mini MOSFET Slide Switch pinout (picture 0J6541)", IMG + "0J6541.1200.jpg", "pin names and positions")],
        code=dict(title="Switch the load from the Uno", fqbn="arduino:avr:uno", libraries=[]),
        wiring=[UNO_W("GND_L1", "GND_1"), UNO_W("ON", "D2")],
    )
    L = ["VIN_1", "VIN_2", "GND_L1", "GND_L2", "ON"]
    R = ["VOUT_1", "VOUT_2", "GND_R1", "GND_R2", "GND_R3", "SW"]
    pads = cols(L, R, -6.35, 6.35, 6.35)
    run(cid, 15.24, 15.24, pads, [("mosfets", 12.0, 3.6, 0.9, 0.0, 4.8, ""), ("slide", 8.0, 3.2, 3.0, 0.0, -5.2, "")], [], [("fets", 0.0, 4.8, BT + 0.9), ("slide", 0.0, -5.2, BT + 3.0), ("led", 3.5, 0.5, BT + 0.4)],
        f"Mini MOSFET Slide Switch {tag} (Pololu {num}).", data, pins, "on_pin", SL_SKETCH)


if __name__ == "__main__":
    pushbutton("pololu-pushbutton-switch-lv", 2808, "LV", 2.2, 16, 20, "26 mOhm at 1.8 V and 16 mOhm at 4.5 V", "3.0", "6.0", "12", "about 210 uA per volt", "about 0.01 uA", "red", "2.2 V to 16 V")
    pushbutton("pololu-pushbutton-switch-sv", 2809, "SV", 4.5, 32, 40, "90 mOhm at 4.5 V and 50 mOhm at 10 V", "2.0", "4.3", "7.2", "about 120 uA per volt", "under 0.01 uA", "green", "4.5 V to 32 V")
    slide("pololu-slide-switch-lv", 2810, "LV", 1.8, 16, 20, "26 mOhm at 1.8 V and 16 mOhm at 4.5 V", "3.0", "6.0", "12", "about 210 uA per volt", "red", "1.8 V to 16 V")
    slide("pololu-slide-switch-sv", 2811, "SV", 4.5, 32, 40, "90 mOhm at 4.5 V and 50 mOhm at 10 V", "2.0", "4.3", "7.2", "about 65 uA per volt", "green", "4.5 V to 32 V")
