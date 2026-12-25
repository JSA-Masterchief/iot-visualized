"""Batch: Seeed Grove modules (part 4): actuators, relays, analog and digital sensors, and I2C modules.

Every pin name, voltage, current and address here comes from a Seeed wiki page that was downloaded and read
(scratchpad/agents/seeed2 and seeed3). Where a page gave a wiring table ("Seeeduino Grove - X 5V Red GND Black
... White ... Yellow ...") the Grove pin names come from that table. Where a page only gives a code comment with the
socket order ("# SIG,NC,VCC,GND") that order is used. Module outlines are approximate unless the wiki gives a size.
Grove socket order used for the model: black GND, red VCC, white (NC, SDA or the second signal), yellow (SIG, SCL).

    python tools/gen/batch_seeed_4.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.seeedstudio.com/"
BT = 1.6
UNO = "arduino-uno-r3"
PCB = {"blue": (0.03, 0.14, 0.42), "green": (0.04, 0.32, 0.10), "black": (0.02, 0.02, 0.025)}
CAMERA = [16, 22, 34]
FQBN = "arduino:avr:uno"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def src(slug, used):
    return S("Seeed wiki: " + slug.replace("_", " ").replace("-", " "), WIKI + slug + "/", used)


def grove_build(doc, W, H, colour, pins4, body=()):
    """Board W x H with a 4-pin Grove socket on the bottom edge. pins4 is in socket order: GND, VCC, white, yellow."""
    y = -H / 2 + 3.0
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""',
         "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb_grove_{colour}", {PCB[colour]}, 0, .5), 0.0)',
         f'kit.box("grove_housing", 8.4, 4.4, 4.2, 0, {y}, BT, P["white"], 0.2)']
    for i, pid in enumerate(pins4):
        x = -3.0 + 2.0 * i
        L.append(f'kit.box("grove_pin", 0.5, 0.5, 4.0, {x}, {y}, BT + 0.2, P["gold"], 0.05)')
        L.append(f'kit.pin_anchor("{pid}", {x}, {y - 3.6}, BT + 1.0)')
    L += list(body)
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def scan_sketch(title, expect, note):
    """A library-free I2C scan. expect is the wiki's address as text (e.g. '0x3E') or None."""
    head = [f"// I2C scan for the {title}. {note}",
            "// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL (the Uno's I2C pins).", "#include <Wire.h>", ""]
    if expect:
        head.append(f"const uint8_t WIKI_ADDR = {expect};   // the address the wiki gives")
        head.append("")
    body = """void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found a device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.print(addr, HEX);
      if (ADDR_MATCH) Serial.print("  (the address the wiki gives)");
      Serial.println();
      found++;
    }
  }
  if (found == 0) Serial.println("no devices: check VCC, GND, SDA and SCL");
  Serial.println("---");
  delay(3000);
}
"""
    body = body.replace("ADDR_MATCH", "addr == WIKI_ADDR" if expect else "false")
    return "\n".join(head) + "\n" + body


def sensor_entry(cid, *, name, category, summary, interfaces, specs, pins, parts_, gotchas, notes, sources,
                 build, code_title, libraries, wiring, sketch_name, sketch):
    data = dict(name=name, category=category, summary=summary, interfaces=interfaces, camera=CAMERA,
                specs=specs, pins=pins, parts=parts_, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=FQBN, libraries=libraries), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch)


# Shared pin texts for the I2C modules (the Grove wiring tables give SDA on the white lead, SCL on the yellow one).
def i2c_pins(vmin, vmax, vtext):
    return [P_("GND", "GND", "gnd", "Ground."),
            P_("VCC", "VCC", "power", vtext, accepts=[vmin, vmax]),
            P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's wiring table). Connect to the board's SDA pin."),
            P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's wiring table). Connect to the board's SCL pin.")]


I2C_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]


def digital_pins(sig_text, sig_kind="sig_out", drives="vcc", vmin=3.3, vmax=5.0, vtext="Supply, 3.3 V or 5 V (wiki).", nc=True):
    out = [P_("GND", "GND", "gnd", "Ground (black lead)."),
           P_("VCC", "VCC", "power", vtext, accepts=[vmin, vmax]),
           P_("NC", "NC", "nc", "Not connected, per the wiki's wiring table (white lead).")]
    sig = P_("SIG", "SIG", sig_kind, sig_text, **({"drives_v": drives} if drives else {}))
    out.append(sig)
    return out


# ---------------------------------------------------------------- 1. Grove vibration motor (output, digital)
sensor_entry(
    "seeed-grove-vibration-motor", name="Grove vibration motor", category="output",
    summary="A small non-audible vibration motor on a Grove module. It buzzes while its input is HIGH and stops when it is LOW.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.0 V to 5.5 V, 5.0 V typical (wiki table)"], ["Control", "logic level: ON when HIGH, OFF when LOW (wiki)"],
           ["Rated speed", "9000 rpm (wiki table)"], ["Driver", "transistor on the module, added in v1.2 for more current (wiki version tracker)"]],
    pins=[P_("SIG", "SIG", "sig_in", "Control input (yellow lead, wired to D2 in the wiki). HIGH turns the motor on (wiki)."),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's table)."),
          P_("VCC", "VCC", "power", "Supply, 3.0 to 5.5 V (wiki table). The wiki's table uses the Uno's 5 V pin (red lead).", accepts=[3.0, 5.5]),
          P_("GND", "GND", "gnd", "Ground (black lead).")],
    parts_=[part("motor", "Vibration motor", "A small eccentric-weight motor. The weight on its shaft makes the buzz when it spins.")],
    gotchas=["The motor runs whenever SIG is HIGH (wiki). It does not vibrate by itself at power-up unless the pin is driven.",
             "The wiki's table wires the module to the Uno's 5 V pin, so keep the motor's current small: this is a buzzer-sized load, not a drive motor.",
             "A vibration motor is a motor: a long run can heat the module, so use short pulses in long projects."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The motor can is a simplified cylinder placed by eye. The pin order is the Grove socket order from the wiki's wiring table.",
    sources=[src("Grove-Vibration_Motor", "3.0 to 5.5 V operating voltage, logic HIGH = ON, 9000 rpm, Seeeduino wiring table (red 5V, black GND, white not connected, yellow D2), D2 example, version tracker")],
    build=grove_build("Seeed Grove vibration motor.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("motor_can", 3.5, 4.5, 0, 2.5, BT, P["steel"], 32)',
                            'kit.box("eccentric_weight", 2.0, 1.0, 0.8, 0, 2.5, BT + 4.5, P["tin"], 0.1)',
                            'kit.part_anchor("motor", 0, 2.5, BT + 2.3)']),
    code_title="Buzz the vibration motor on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="buzz_d2",
    sketch="""
// Buzz the Grove vibration motor on D2: 1 s on, 1 s off. The wiki: the motor is ON while the input is HIGH.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int MOTOR_PIN = 2;

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
  digitalWrite(MOTOR_PIN, LOW);
}

void loop() {
  digitalWrite(MOTOR_PIN, HIGH);
  delay(1000);
  digitalWrite(MOTOR_PIN, LOW);
  delay(1000);
}
""")

# ---------------------------------------------------------------- 2. Grove MOSFET (output, PWM-capable, screw terminals)
sensor_entry(
    "seeed-grove-mosfet", name="Grove MOSFET (switch for higher-voltage loads)", category="output",
    summary="A MOSFET switch on a Grove module. A 5 V logic pin switches a load that runs from 5 to 15 V, so a small Uno can drive a motor or lamp.",
    interfaces=["Digital", "PWM"],
    specs=[["Working voltage", "5 V (wiki table)"], ["Vin", "5 to 15 V, current less than 2 A (wiki)"],
           ["MOSFET", "CJQ4435 (wiki table)"], ["Switching frequency", "up to 5 MHz (wiki)"],
           ["Load connection", "two screw terminals: Vin (source) and Vout (load) (wiki)"]],
    pins=[P_("SIG", "SIG", "sig_in", "Gate input (yellow lead, wired to D6 in the wiki's table). HIGH switches the load on; PWM sets the level."),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's table)."),
          P_("VCC", "VCC", "power", "Logic supply, 5 V (red lead, the wiki's table uses the Uno's 5 V pin).", accepts=[5.0, 5.0]),
          P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VIN", "Vin", "power", "Load supply terminal: 5 to 15 V, less than 2 A (wiki). It is a separate supply for the load.", accepts=[5.0, 15.0]),
          P_("VOUT", "Vout", "lead", "Load terminal: the actuator is wired between Vout and the Vin supply's other side (wiki).")],
    parts_=[part("mosfet", "MOSFET CJQ4435", "The power switch that carries the load current. Its gate is driven from the Grove signal pin."),
            part("terminals", "Screw terminals", "Two screw terminals: one for the outer supply (Vin) and one for the load (Vout).")],
    gotchas=["The Vin supply is separate from the Uno. The wiki says the Uno can power a load below 300 mA, but a motor or lamp needs its own supply for more.",
             "Use PWM on the signal pin for speed control. The wiki's demo uses D6, a PWM pin on the Uno.",
             "A motor across Vout needs a flyback diode for its coil spike. The wiki does not show one, so add it yourself for an inductive load.",
             "Vin accepts 5 to 15 V per the wiki. Do not connect a higher supply."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The two screw terminals are simplified blocks placed by eye on the bottom edge.",
    sources=[src("Grove-MOSFET", "5 V working voltage, Vin 5 to 15 V under 2 A, CJQ4435 MOSFET, 5 MHz switching, Vin and Vout terminals, Seeeduino wiring table (5V red, GND black, not connected white, D6 yellow), PWM demo on D6")],
    build=grove_build("Seeed Grove MOSFET, with two screw terminals (Vin and Vout).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("mosfet_body", 4.0, 4.0, 2.5, 0, 3.0, BT, P["ic"], 0.1)',
                            'kit.box("screw_vin", 6.0, 5.0, 4.5, -6.0, 2.5, BT, P["plastic"], 0.2)',
                            'kit.box("screw_vout", 6.0, 5.0, 4.5, 6.0, 2.5, BT, P["plastic"], 0.2)',
                            'kit.part_anchor("mosfet", 0, 3.0, BT + 2.5)',
                            'kit.part_anchor("terminals", 0, 2.5, BT + 4.5)',
                            'kit.pin_anchor("VIN", -6.0, 2.5, BT + 4.5)',
                            'kit.pin_anchor("VOUT", 6.0, 2.5, BT + 4.5)']),
    code_title="Fade a load on D6 with PWM", libraries=[],
    wiring=[UNO_W("SIG", "D6"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="fade_d6",
    sketch="""
// Fade a load through the Grove MOSFET on D6 with PWM, from off to full and back.
// D6 is a PWM pin on the Uno. Vin and Vout are wired to the load and its own supply, not to the Uno.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D6 (NC not used).

const int GATE_PIN = 6;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
}

void loop() {
  for (int duty = 0; duty <= 255; duty += 5) {
    analogWrite(GATE_PIN, duty);
    delay(30);
  }
  for (int duty = 255; duty >= 0; duty -= 5) {
    analogWrite(GATE_PIN, duty);
    delay(30);
  }
}
""")

# ---------------------------------------------------------------- 3. Grove electromagnet (output, digital)
sensor_entry(
    "seeed-grove-electromagnet", name="Grove electromagnet", category="output",
    summary="A small electromagnet on a Grove module. It pulls with about 1 kg of force while its input is HIGH and draws very little when idle.",
    interfaces=["Digital"],
    specs=[["Working voltage", "DC 5 V (wiki table)"], ["Working current", "400 mA (wiki table)"],
           ["Standby current", "200 uA (wiki table)"], ["Load weight", "1 kg peak suction (wiki table)"]],
    pins=digital_pins("Control input (yellow lead, wired to D2 in the wiki). HIGH energises the coil (wiki demo).",
                      sig_kind="sig_in", drives=None, vmin=5.0, vmax=5.0, vtext="Supply, DC 5 V (wiki table)."),
    parts_=[part("coil", "Electromagnet coil", "A coil around an iron core. It makes a magnetic field while current flows."),
            part("led", "Indicator LED", "An LED on the module. The wiki's demo lights it together with the magnet.")],
    gotchas=["The wiki's wiring table for this module is copied from the Ultrasonic Ranger page (its title reads 'Grove-Ultrasonic Ranger'). The pin colours shown are the ones the electromagnet page's demo uses.",
             "400 mA is a lot for a USB-powered Uno pin. Power the coil from its own 5 V supply if you hold a heavy load.",
             "The coil is inductive. Keep the input at LOW when you are not using it, and do not drive it from a pin without a suitable driver."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The coil and LED are simplified shapes placed by eye.",
    sources=[src("Grove-Electromagnet", "DC 5 V working voltage, 400 mA working and 200 uA standby current, 1 kg suction, Seeeduino wiring table (5V red, GND black, white not connected, D2 yellow), D2 demo, LED demo")],
    build=grove_build("Seeed Grove electromagnet.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("coil", 4.0, 6.0, 0, 2.5, BT, P["plastic"], 32)',
                            'kit.cyl("core", 1.5, 6.5, 0, 2.5, BT + 1.0, P["steel"], 24)',
                            'kit.part_anchor("coil", 0, 2.5, BT + 3.0)',
                            'kit.part_anchor("led", 6.5, 6.0, BT + 0.4)']),
    code_title="Pulse the electromagnet on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="pulse_d2",
    sketch="""
// Switch the Grove electromagnet on D2 on for 2 s and off for 2 s. The wiki: HIGH turns it on.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int MAGNET_PIN = 2;

void setup() {
  pinMode(MAGNET_PIN, OUTPUT);
  digitalWrite(MAGNET_PIN, LOW);
}

void loop() {
  digitalWrite(MAGNET_PIN, HIGH);
  delay(2000);
  digitalWrite(MAGNET_PIN, LOW);
  delay(2000);
}
""")

# ---------------------------------------------------------------- 4. Grove dry-reed relay (output, digital)
sensor_entry(
    "seeed-grove-dry-reed-relay", name="Grove dry-reed relay", category="output",
    summary="A relay on a Grove module with sealed reed contacts. A 5 V coil closes the contacts, and the contacts carry a small resistive load.",
    interfaces=["Digital"],
    specs=[["Coil voltage", "4.8 to 5.2 V, 5.0 V typical (wiki table)"], ["Coil resistance", "225 to 275 ohm (wiki table)"],
           ["Pick-up voltage", "3.75 V (wiki table)"], ["Switching voltage", "120 VAC or 60 VDC, max (wiki table)"],
           ["Switching current", "0.5 A max (wiki table)"], ["Carrying current", "1.0 A max (wiki table)"],
           ["Operate and release time", "1.0 ms and 0.5 ms max (wiki table)"], ["Mechanical life", "1 x 10^8 operations, no load (wiki table)"]],
    pins=[P_("SIG", "SIG", "sig_in", "Coil control input (yellow lead). HIGH closes the relay, LOW opens it (wiki demo)."),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's socket order)."),
          P_("VCC", "VCC", "power", "Coil supply, 4.8 to 5.2 V (wiki table). Use the Uno's 5 V pin.", accepts=[4.8, 5.2]),
          P_("GND", "GND", "gnd", "Ground (black lead).")],
    parts_=[part("reed", "Dry-reed contacts", "Reed switches sealed in glass inside a coil. The coil's field pulls the reeds together."),
            part("coil", "Coil", "The 250 ohm coil (wiki table, typical) that is energised from the Grove signal.")],
    gotchas=["The wiki says the relay is not for inductive loads such as motors. Use it for resistive loads only.",
             "Switching is limited to 0.5 A and 120 VAC or 60 VDC (wiki table). Do not exceed these limits.",
             "The socket order in the wiki's code comment is SIG, NC, VCC, GND. The relay contacts are not on the Grove socket, so the contact terminals are not modelled here."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The reed capsules and coil are simplified shapes placed by eye. Contact terminals are not in this model.",
    sources=[src("Grove-Dry-Reed_Relay", "coil 4.8 to 5.2 V, 225 to 275 ohm coil, 3.75 V pick-up, 0.5 A switching, 1.0 A carrying, operate and release times, 1e8 mechanical life, resistive loads only, SIG,NC,VCC,GND comment and HIGH/LOW demo")],
    build=grove_build("Seeed Grove dry-reed relay.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("relay_body", 12.0, 9.0, 8.0, 0, 1.0, BT, P["plastic"], 0.3)',
                            'kit.part_anchor("reed", 0, 1.0, BT + 8.0)',
                            'kit.part_anchor("coil", 0, 1.0, BT + 4.0)']),
    code_title="Toggle the relay on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="toggle_d2",
    sketch="""
// Toggle the Grove dry-reed relay on D2 every 2 s. The wiki: HIGH closes the relay, LOW opens it.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Use it for resistive loads only.

const int RELAY_PIN = 2;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  delay(2000);
}
""")

# ---------------------------------------------------------------- 5. Grove 2-coil latching relay (output, pulse)
sensor_entry(
    "seeed-grove-2-coil-latching-relay", name="Grove 2-coil latching relay", category="output",
    summary="A latching relay on a Grove module. A short pulse on SIG flips it to the other state, and it holds that state with no power.",
    interfaces=["Digital"],
    specs=[["Working voltage", "4.7 to 5.3 V, 5.0 V typical (wiki table)"], ["Set and reset voltage", "4.0 V max (wiki table)"],
           ["Coil resistance", "151 to 183 ohm (wiki table)"], ["Switching voltage", "35 VAC or 35 VDC max (wiki table)"],
           ["Switching current", "3 A max (wiki table)"], ["Set time", "4.5 ms max (wiki table)"], ["Reset time", "3.5 ms max (wiki table)"]],
    pins=[P_("SIG", "SIG", "sig_in", "Pulse input. A rising edge sets the relay to its reset state (COM to NC), and a falling edge sets it back (COM to NO), per the wiki."),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's socket order)."),
          P_("VCC", "VCC", "power", "Supply, 4.7 to 5.3 V (wiki table). Use the Uno's 5 V pin.", accepts=[4.7, 5.3]),
          P_("GND", "GND", "gnd", "Ground (black lead).")],
    parts_=[part("relay", "Latching relay", "A two-coil relay: one coil sets it and the other resets it, so it needs only a pulse to change state."),
            part("contacts", "Dual switch", "Two switch contacts that change over together when the relay flips.")],
    gotchas=["The state changes on an edge, not on a level. Holding SIG HIGH does not keep the relay switching.",
             "The wiki says the relay keeps its state with no power. Your sketch must know the state after a reset, because the Uno cannot read it back.",
             "Switching is limited to 35 V and 3 A (wiki table). Check your load against these."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The latching relay body is a simplified box placed by eye.",
    sources=[src("Grove-2-Coil_Latching_Relay", "working voltage 4.7 to 5.3 V, set and reset voltage, coil 151 to 183 ohm, 35 V and 3 A switching limits, set and reset times, edge behaviour on SIG, SIG,NC,VCC,GND comment")],
    build=grove_build("Seeed Grove 2-coil latching relay.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("latch_body", 12.0, 10.0, 9.0, 0, 1.0, BT, P["plastic"], 0.3)',
                            'kit.part_anchor("relay", 0, 1.0, BT + 9.0)',
                            'kit.part_anchor("contacts", 0, 1.0, BT + 5.0)']),
    code_title="Pulse the latching relay on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="pulse_d2",
    sketch="""
// Flip the Grove 2-coil latching relay on D2 with one pulse per second.
// The wiki: a rising edge on SIG switches it to reset (COM to NC), and a falling edge switches it back to set (COM to NO).
// The relay holds its state with no power, so the coil only needs these short edges.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int SIG_PIN = 2;

void setup() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
}

void loop() {
  digitalWrite(SIG_PIN, HIGH);   // rising edge
  delay(1000);
  digitalWrite(SIG_PIN, LOW);    // falling edge
  delay(1000);
}
""")

# ---------------------------------------------------------------- 6. Grove infrared emitter (output, digital)
sensor_entry(
    "seeed-grove-infrared-emitter", name="Grove infrared emitter (940 nm)", category="output",
    summary="An infrared LED on a Grove module, driven from a digital pin. Pair it with an IR receiver to send remote-control signals.",
    interfaces=["Digital", "PWM"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki table)"], ["Peak wavelength", "940 nm (wiki table)"],
           ["Half-intensity angle", "+/- 17 degrees (wiki table)"], ["Radiant intensity", "72 mW/sr (wiki table)"],
           ["Range", "10 m max (wiki)"], ["Operating temperature", "-40 to +80 C (wiki table)"], ["Size", "20 mm x 20 mm (wiki table)"]],
    pins=digital_pins("Drive input (yellow lead, wired to D3 in the wiki's table). The wiki's demo sends the IR signal from this pin.",
                      sig_kind="sig_in", drives=None, vmin=3.3, vmax=5.0, vtext="Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("ir_led", "IR LED", "An infrared LED with a 940 nm peak (wiki table). It is invisible, so check it with a phone camera.")],
    gotchas=["The IR LED is invisible. Point it at a phone camera to check it works (most phone cameras show it as a purple glow).",
             "The wiki says it reaches about 10 m. Beyond that a receiver may not pick the signal up.",
             "The wiki's demo uses the IRremote library. The sketch here sends a plain 38 kHz-like carrier by toggling the pin, with no library."],
    notes="Board size 20 x 20 mm from the wiki's table. The IR LED is a simplified cylinder placed by eye on the module, and the socket layout is the Grove order from the wiki's table.",
    sources=[src("Grove-Infrared_Emitter", "3.3 V or 5 V operating voltage, 940 nm peak, +/-17 degree angle, 72 mW/sr, 10 m range, 20 mm x 20 mm size, Seeeduino wiring table (5V red, GND black, not connected white, D3 yellow), D3 demo")],
    build=grove_build("Seeed Grove infrared emitter (940 nm).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("ir_led", 2.5, 3.0, 0, 4.0, BT, P["red"], 24)',
                            'kit.part_anchor("ir_led", 0, 4.0, BT + 3.0)']),
    code_title="Send a 38 kHz burst from D3", libraries=[],
    wiring=[UNO_W("SIG", "D3"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="burst_d3",
    sketch="""
// Send a burst of about 38 kHz from the Grove infrared emitter on D3, then pause. No library.
// The Uno toggles D3 by hand, so the carrier is close to 38 kHz, not exact.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D3 (NC not used). The IR light is invisible: test it with a phone camera.

const int IR_PIN = 3;

void setup() {
  pinMode(IR_PIN, OUTPUT);
  digitalWrite(IR_PIN, LOW);
}

void burst(unsigned long microseconds) {
  unsigned long start = micros();
  while (micros() - start < microseconds) {
    digitalWrite(IR_PIN, HIGH);
    delayMicroseconds(13);
    digitalWrite(IR_PIN, LOW);
    delayMicroseconds(13);
  }
}

void loop() {
  burst(500000);   // 0.5 s of carrier
  delay(1500);
}
""")

# ---------------------------------------------------------------- 7. Grove servo (output, PWM)
sensor_entry(
    "seeed-grove-servo", name="Grove servo (hobby servo)", category="output",
    summary="A hobby servo with a Grove plug. Its signal lead is PWM from D5, and it turns to an angle from 0 to 180 degrees.",
    interfaces=["PWM"],
    specs=[["Working voltage", "4.8 to 6.0 V, 5.0 V typical (wiki table)"], ["Torque", "1.5 / 1.8 kg.cm (wiki table)"],
           ["Speed", "0.12 / 0.16 s per 60 degrees (wiki table)"], ["Size", "32 x 11.5 x 24 mm (wiki table)"], ["Weight", "8.5 g (wiki table)"]],
    pins=[P_("SIG", "SIG", "sig_in", "PWM signal (yellow lead). The wiki's demo attaches it to D5."),
          P_("NC", "NC", "nc", "Not connected (white lead, per the socket order)."),
          P_("VCC", "VCC", "power", "Servo supply, 4.8 to 6.0 V (wiki table). The wiki's demo uses the Uno's 5 V pin.", accepts=[4.8, 6.0]),
          P_("GND", "GND", "gnd", "Ground (black lead).")],
    parts_=[part("motor", "Servo motor", "A small DC motor with a gear train and a feedback pot. The pot tells the control circuit the shaft angle."),
            part("horn", "Servo horn", "The plastic arm on the output shaft that the servo turns.")],
    gotchas=["The wiki warns that this direct wiring is not the proper way to run servos. For more than one servo, use a servo driver board with its own supply.",
             "Servos draw bursts of current when they move. A USB-powered Uno can brown out, so use an external 5 V supply for real loads.",
             "The Servo library uses timers on the Uno, which stops PWM on pins 9 and 10. D5 is not affected."],
    notes="The wiki gives the servo's size (32 x 11.5 x 24 mm), so the body is that size. The 40 x 24 mm board under it is approximate. The servo horn and gear case are simplified shapes.",
    sources=[src("Grove-Servo", "working voltage 4.8 to 6.0 V, torque, speed, 32 x 11.5 x 24 mm size, signal on yellow lead and D5 demo, warning about driving several servos from the Grove wiring")],
    build=grove_build("Seeed Grove servo, with the servo body on the module.", 40.0, 24.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("servo_body", 32.0, 11.5, 24.0, 0, 2.5, BT, P["plastic"], 0.3)',
                            'kit.cyl("horn", 4.0, 1.0, 0, 2.5, BT + 24.0, P["white"], 24)',
                            'kit.part_anchor("motor", 0, 2.5, BT + 12.0)',
                            'kit.part_anchor("horn", 0, 2.5, BT + 25.0)']),
    code_title="Sweep the servo on D5", libraries=["Servo"],
    wiring=[UNO_W("SIG", "D5"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="sweep_d5",
    sketch="""
// Sweep the Grove servo on D5 from 0 to 180 degrees and back. The Servo library ships with the AVR core.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5 (NC not used).
// Servos draw bursts of current. For real loads, use an external 5 V supply with a shared ground.

#include <Servo.h>

Servo grove;

void setup() {
  grove.attach(5);
}

void loop() {
  for (int angle = 0; angle <= 180; angle += 2) {
    grove.write(angle);
    delay(15);
  }
  for (int angle = 180; angle >= 0; angle -= 2) {
    grove.write(angle);
    delay(15);
  }
}
""")

# ---------------------------------------------------------------- 8. Grove haptic motor (I2C, DRV2605L)
sensor_entry(
    "seeed-grove-haptic-motor", name="Grove haptic motor (DRV2605L)", category="output",
    summary="A vibration motor driven by a DRV2605L haptic driver over I2C. It plays one of 123 built-in vibration effects.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 to 5.0 V (wiki table)"], ["Max power", "750 mW (wiki table)"],
           ["I2C speed", "100 kHz (wiki table)"], ["I2C address", "0x5A default (wiki table)"],
           ["Driver", "DRV2605L (wiki table)"], ["Vibration effects", "123 types (wiki table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 to 5.0 V (wiki table). The wiki's table wires the red lead to the Uno's 5 V pin."),
    parts_=[part("driver", "DRV2605L driver", "The haptic driver chip. It generates the motor drive waveforms for the effects."),
            part("motor", "Vibration motor", "The eccentric-weight motor the driver runs. Keep the driver chip untouched while it is powered (wiki warning).")],
    gotchas=["The wiki warns not to touch the DRV2605L while the module is powered.",
             "The wiki's example uses its own Grove_Haptic_Motor library from GitHub, which is not in the Library Manager. This sketch scans the bus with no library.",
             "The default address is 0x5A (wiki). Run the scan first to confirm the module answers there."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The driver chip and motor are simplified shapes placed by eye.",
    sources=[src("Grove-Haptic_Motor", "DRV2605L driver, 3.3 to 5.0 V operating voltage, 750 mW, I2C 100 kHz, default address 0x5A, 123 effects, Seeeduino wiring table (5V red, GND black, SDA white, SCL yellow)")],
    build=grove_build("Seeed Grove haptic motor (DRV2605L).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("drv2605l", 3.0, 3.0, 0.9, -4.0, 3.0, BT, P["ic"], 0.05)',
                            'kit.cyl("motor", 4.0, 3.5, 4.0, 4.0, BT, P["steel"], 32)',
                            'fam.chip_text("DRV2605L", 0.7, -4.0, 3.0, BT + 0.91)',
                            'kit.part_anchor("driver", -4.0, 3.0, BT + 1.5)',
                            'kit.part_anchor("motor", 4.0, 4.0, BT + 2.0)']),
    code_title="I2C scan for the haptic motor", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_haptic",
    sketch=scan_sketch("Grove haptic motor", "0x5A", "The wiki gives the default address as 0x5A."),
    )

# ---------------------------------------------------------------- 9. Grove variable color LED (output, digital and PWM)
sensor_entry(
    "seeed-grove-variable-color-led", name="Grove variable color LED (RGB, 8 mm)", category="output",
    summary="An 8 mm RGB LED on a Grove module with three trim resistors that set the mix of red, green and blue.",
    interfaces=["Digital", "PWM"],
    specs=[["Operating voltage", "5.0 V DC (wiki table)"], ["Working current", "20 mA (wiki table)"],
           ["Variable resistor", "under 1 kohm (wiki table)"], ["LED", "one 8 mm RGB LED (wiki)"]],
    pins=digital_pins("Control input (yellow lead). The wiki says the LED lights when SIG is HIGH, and its demo fades it with PWM on D9.",
                      sig_kind="sig_in", drives=None, vmin=5.0, vmax=5.0, vtext="Supply, 5.0 V DC (wiki table)."),
    parts_=[part("led", "RGB LED", "An 8 mm RGB LED. Each colour has its own trim resistor on the module."),
            part("trim", "Trim resistors", "Three adjustable resistors, one for each colour channel. Turn them gently (wiki caution).")],
    gotchas=["The wiki says to turn the three trim resistors gently to avoid over-turning them.",
             "The wiki's demo uses analogWrite on D9 to fade the LED, which needs a PWM pin.",
             "The wiki gives 5 V and 20 mA, so keep it on the Uno's 5 V pin."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The LED dome and three trim resistors are simplified shapes placed by eye. The wiki's pin table is not given, so the socket order is the standard one shown in the wiki's code comments.",
    sources=[src("Grove-Variable_Color_LED", "8 mm RGB LED, 5.0 V DC, 20 mA, under 1 kohm trim resistors, SIG HIGH lights the LED, D9 PWM fade demo")],
    build=grove_build("Seeed Grove variable color LED (8 mm RGB).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("led_dome", 4.0, 5.0, 0, 4.0, BT, P["white"], 32)',
                            'kit.cyl("trim_r", 1.5, 2.0, -6.0, -3.0, BT, P["gold"], 24)',
                            'kit.cyl("trim_g", 1.5, 2.0, 0.0, -3.0, BT, P["gold"], 24)',
                            'kit.cyl("trim_b", 1.5, 2.0, 6.0, -3.0, BT, P["gold"], 24)',
                            'kit.part_anchor("led", 0, 4.0, BT + 5.0)',
                            'kit.part_anchor("trim", 0, -3.0, BT + 2.0)']),
    code_title="Fade the RGB LED on D9", libraries=[],
    wiring=[UNO_W("SIG", "D9"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="fade_d9",
    sketch="""
// Fade the Grove variable color LED on D9 up and down, as in the wiki's demo (PWM).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D9 (NC not used). Turn the trim resistors on the module to change the colour.

const int LED_PIN = 9;   // D9 is a PWM pin on the Uno

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  for (int fade = 0; fade <= 255; fade += 5) {
    analogWrite(LED_PIN, fade);
    delay(30);
  }
  for (int fade = 255; fade >= 0; fade -= 5) {
    analogWrite(LED_PIN, fade);
    delay(30);
  }
}
""")

# ---------------------------------------------------------------- 10. Grove loudness sensor (analog)
sensor_entry(
    "seeed-grove-loudness-sensor", name="Grove loudness sensor (analog)", category="sensor",
    summary="A microphone and LM2904 amplifier on a Grove module. Its analog output rises with the sound level in the room.",
    interfaces=["Analog"],
    specs=[["Voltage", "3.5 to 10 V DC (wiki table)"], ["Working frequency", "5 to 2000 Hz (wiki table)"],
           ["Sensitivity", "-60 to -56 dBV/Pa (wiki table)"], ["Signal-to-noise ratio", "above 58 dB (wiki table)"],
           ["Output", "analog, 0 to 1023 on the Uno ADC (wiki)"]],
    pins=[P_("SIG", "A0", "sig_out", "Analog output (yellow lead, wired to A0 in the wiki's table). It rises with loudness.", drives_v="vcc"),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's table)."),
          P_("VCC", "VCC", "power", "Supply, 3.5 to 10 V (wiki table). The wiki's table uses the Uno's 5 V pin.", accepts=[3.5, 10.0]),
          P_("GND", "GND", "gnd", "Ground (black lead).")],
    parts_=[part("mic", "Microphone", "A small electret microphone that picks up the sound."),
            part("amp", "LM2904 amplifier", "The op-amp that amplifies and filters the microphone signal before the output.")],
    gotchas=["It reports how loud the room is, not what the sound is. Use it for a threshold, not for speech.",
             "The wiki's demo reads A0 and says the value changes when you blow on the sensor.",
             "The output sits near the midpoint in a quiet room. Set your threshold after you watch the readings."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The microphone and amplifier are simplified shapes placed by eye.",
    sources=[src("Grove-Loudness_Sensor", "3.5 to 10 V voltage, 5 to 2000 Hz working frequency, -60 to -56 dBV/Pa sensitivity, 58 dB SNR, LM2904 amplifier, analog output 0 to 1023, Seeeduino wiring table (5V red, GND black, NC white, A0 yellow)")],
    build=grove_build("Seeed Grove loudness sensor (analog).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("mic", 2.5, 3.5, -3.0, 4.0, BT, P["steel"], 24)',
                            'kit.box("lm2904", 3.5, 3.5, 1.0, 4.0, 4.0, BT, P["ic"], 0.05)',
                            'fam.chip_text("LM2904", 0.7, 4.0, 4.0, BT + 1.01)',
                            'kit.part_anchor("mic", -3.0, 4.0, BT + 3.5)',
                            'kit.part_anchor("amp", 4.0, 4.0, BT + 1.5)']),
    code_title="Print the loudness reading on A0", libraries=[],
    wiring=[UNO_W("SIG", "A0"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_a0",
    sketch="""
// Print the Grove loudness sensor's analog output from A0 (0 to 1023) about 5 times a second.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used). Clap or blow near it and the number rises.

const int LOUD_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(LOUD_PIN));
  delay(200);
}
""")

# ---------------------------------------------------------------- 11. Grove flame sensor (digital, IR)
sensor_entry(
    "seeed-grove-flame-sensor", name="Grove flame sensor (infrared)", category="sensor",
    summary="An infrared flame detector on a Grove module. Its digital output goes LOW when it sees the infrared light from a flame.",
    interfaces=["Digital"],
    specs=[["Voltage", "4.75 to 5.30 V, 5.0 V typical (wiki table)"], ["Current", "20 mA (wiki table)"],
           ["Spectral range", "760 to 1100 nm (wiki table)"], ["Detection range", "0 to 1 m (wiki table)"],
           ["Response time", "15 us (wiki table)"], ["Operating temperature", "-25 to 85 C (wiki table)"]],
    pins=[P_("SIG", "SIG", "sig_out", "Digital output (yellow lead, wired to D2 in the wiki's table). LOW when infrared is detected (wiki).", drives_v="vcc"),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's table)."),
          P_("VCC", "VCC", "power", "Supply, 4.75 to 5.30 V (wiki table). Use the Uno's 5 V pin.", accepts=[4.75, 5.3]),
          P_("GND", "GND", "gnd", "Ground (black lead).")],
    parts_=[part("ir_sensor", "Infrared sensor", "A photodiode that responds to 760 to 1100 nm light, which covers flame emission."),
            part("comparator", "Comparator", "A comparator with an adjustable threshold. The on-board potentiometer sets the sensitivity.")],
    gotchas=["The output is LOW when infrared is seen, the reverse of what many people expect (wiki).",
             "Sunlight and incandescent lamps also emit infrared, so the module can trip on them. Use the sensitivity pot.",
             "The wiki gives a 0 to 1 m detection range. A real flame at a distance will read lower than a close one."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The infrared sensor and comparator are simplified shapes placed by eye.",
    sources=[src("Grove-Flame_Sensor", "4.75 to 5.30 V, 20 mA, 760 to 1100 nm spectral range, 0 to 1 m detection, 15 us response, LOW when infrared detected, sensitivity pot, Seeeduino wiring table (5V red, GND black, NC white, D2 yellow)")],
    build=grove_build("Seeed Grove flame sensor (infrared).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("ir_sensor", 2.5, 2.5, -3.0, 4.5, BT, P["plastic"], 24)',
                            'kit.box("comparator", 3.5, 3.5, 1.0, 3.0, 0.0, BT, P["ic"], 0.05)',
                            'kit.cyl("pot", 1.5, 2.0, -6.0, -1.5, BT, P["gold"], 24)',
                            'kit.part_anchor("ir_sensor", -3.0, 4.5, BT + 2.5)',
                            'kit.part_anchor("comparator", 3.0, 0.0, BT + 1.0)']),
    code_title="Report flame on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_d2",
    sketch="""
// Report the Grove flame sensor on D2. The wiki: the output is LOW when infrared (flame) is detected.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Turn the sensitivity pot to set the threshold.

const int FLAME_PIN = 2;

void setup() {
  pinMode(FLAME_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(FLAME_PIN) == LOW) {
    Serial.println("infrared seen");
  } else {
    Serial.println("nothing");
  }
  delay(200);
}
""")

# ---------------------------------------------------------------- 12. Grove MQ2 gas sensor (analog)
sensor_entry(
    "seeed-grove-gas-mq2", name="Grove gas sensor MQ2 (analog)", category="sensor",
    summary="An MQ-2 semiconductor gas sensor on a Grove module. Its analog output rises as the concentration of combustible gas rises.",
    interfaces=["Analog"],
    specs=[["VCC working voltage", "4.9 to 5.1 V, 5 V typical (wiki table)"], ["Heater power", "0.5 to 800 mW (wiki table)"],
           ["Heater resistance", "33 ohm (wiki table)"], ["Sensing resistance Rs", "3 to 30 kohm (wiki table)"],
           ["Preheat", "above 24 hours for best results (wiki)"], ["Output", "analog, rises with gas concentration (wiki)"]],
    pins=[P_("SIG", "A0", "sig_out", "Analog output (yellow lead, wired to A0 in the wiki's table). Rises with gas concentration.", drives_v="vcc"),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's table)."),
          P_("VCC", "VCC", "power", "Heater and supply, 4.9 to 5.1 V (wiki table). Use the Uno's 5 V pin.", accepts=[4.9, 5.1]),
          P_("GND", "GND", "gnd", "Ground (black lead).")],
    parts_=[part("sensor", "MQ-2 sensing element", "A tin-oxide sensing element on a ceramic tube with a heater. Its resistance drops when gas is present."),
            part("pot", "Sensitivity potentiometer", "The on-board pot sets the load resistance and so the sensitivity (wiki: the sensitivity is adjustable by the pot).")],
    gotchas=["The wiki says the best preheat time is above 24 hours. Readings taken right after power-up drift.",
             "The sensor is not calibrated in ppm by this module. The wiki's demo reads a voltage, and that voltage is a relative indicator.",
             "The heater runs from the same 5 V. Keep the supply steady, because the heater power changes the readings."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The MQ-2 can and its heater are simplified shapes placed by eye.",
    sources=[src("Grove-Gas_Sensor-MQ2", "VCC 4.9 to 5.1 V, heater 33 ohm, heater power 0.5 to 800 mW, Rs 3 to 30 kohm, preheat above 24 hours, A0 wiring from the Seeeduino table (5V red, GND black, NC white, A0 yellow), voltage formula in the demo")],
    build=grove_build("Seeed Grove gas sensor MQ2 (analog).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("mq2_can", 4.0, 6.0, 0, 3.0, BT, P["steel"], 32)',
                            'kit.box("mq2_cap", 4.0, 4.0, 0.4, 0, 3.0, BT + 6.0, P["mesh"], 0.05)',
                            'kit.cyl("pot", 1.5, 2.0, 6.5, -1.5, BT, P["gold"], 24)',
                            'kit.part_anchor("sensor", 0, 3.0, BT + 3.0)',
                            'kit.part_anchor("pot", 6.5, -1.5, BT + 2.0)']),
    code_title="Print the MQ2 voltage on A0", libraries=[],
    wiring=[UNO_W("SIG", "A0"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_a0",
    sketch="""
// Print the Grove MQ2 gas sensor's voltage from A0 once a second.
// The wiki's formula: voltage = raw / 1024 * 5.0. The sensor needs a long preheat (wiki: above 24 hours).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int GAS_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(GAS_PIN);
  float volts = raw / 1024.0 * 5.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts);
  delay(1000);
}
""")

# ---------------------------------------------------------------- 13. Grove adjustable PIR motion sensor (digital)
sensor_entry(
    "seeed-grove-adjustable-pir", name="Grove adjustable PIR motion sensor", category="sensor",
    summary="A passive infrared motion sensor on a Grove module with a potentiometer that sets how long its output stays HIGH after a movement.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki table)"], ["Detection distance", "0 to 3 m (wiki table)"],
           ["Viewing angle", "80 degrees horizontal, 55 degrees vertical (wiki table)"], ["High-level on time", "up to 130 s (wiki)"],
           ["Output", "digital, HIGH on motion (wiki)"], ["Size", "40 x 20 x 15 mm (wiki table)"], ["Sensor chip", "L221D (wiki)"]],
    pins=digital_pins("Digital output (yellow lead). HIGH while the sensor holds a detection (wiki), for up to 130 s.",
                      sig_kind="sig_out", drives="vcc", vmin=3.3, vmax=5.0, vtext="Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("pyro", "Pyroelectric sensor", "The L221D infrared sensor (wiki). It reacts to a warm body moving across its view."),
            part("lens", "Fresnel lens", "The lens that splits the view into zones so movement is seen as a change."),
            part("pots", "Timer and sensitivity pots", "Two on-board pots: one sets the HIGH time, one sets the sensitivity (wiki).")],
    gotchas=["The output stays HIGH for the set time after each movement, so one movement can look like a long event.",
             "The wiki says the module runs from 3.3 V or 5 V through its regulator, so either supply works.",
             "A PIR reacts to change, not to a still warm body. Keep the sensor still and the output goes LOW again."],
    notes="The wiki gives the size (40 x 20 x 15 mm), so the board is that size. The lens dome and pots are simplified shapes placed by eye.",
    sources=[src("Grove-Adjustable_PIR_Motion_Sensor", "3.3 V or 5 V supply, 3 m detection, 80 by 55 degree view, HIGH on motion on SIG, up to 130 s HIGH time, 40 x 20 x 15 mm size, L221D chip, Seeeduino wiring table")],
    build=grove_build("Seeed Grove adjustable PIR motion sensor.", 40.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("lens", 7.0, 4.0, 0, 3.0, BT, P["white"], 40)',
                            'kit.cyl("pot_time", 1.5, 2.0, 11.0, -2.0, BT, P["gold"], 24)',
                            'kit.cyl("pot_sens", 1.5, 2.0, 15.0, -2.0, BT, P["gold"], 24)',
                            'kit.part_anchor("pyro", 0, 3.0, BT + 2.0)',
                            'kit.part_anchor("lens", 0, 3.0, BT + 4.0)',
                            'kit.part_anchor("pots", 13.0, -2.0, BT + 2.0)']),
    code_title="Report motion on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_d2",
    sketch="""
// Report motion from the Grove adjustable PIR sensor on D2. The wiki: SIG goes HIGH on movement.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). The HIGH time is set by the module's pot.

const int PIR_PIN = 2;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) {
    Serial.println("motion");
  } else {
    Serial.println("still");
  }
  delay(200);
}
""")

# ---------------------------------------------------------------- 14. Grove IR distance interrupter v1.2 (digital, reflective)
sensor_entry(
    "seeed-grove-ir-distance-interrupter", name="Grove IR distance interrupter v1.2", category="sensor",
    summary="An infrared reflective sensor on a Grove module with an LM393 comparator. Its SIG output goes HIGH when a surface 7.5 to 40 cm away reflects the light.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki table)"], ["Operating current", "20 mA max (wiki table)"],
           ["Effective detectable distance", "7.5 to 40 cm (wiki table)"], ["Comparator", "LM393 (wiki)"],
           ["Weight", "2.5 g for the module (wiki table)"]],
    pins=digital_pins("Digital output (yellow lead). HIGH when reflected light is detected, and LOW otherwise (wiki).",
                      sig_kind="sig_out", drives="vcc", vmin=3.3, vmax=5.0, vtext="Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("emitter", "IR emitter", "An infrared LED that lights the surface in front of the module."),
            part("receiver", "Photodiode receiver", "The receiver that sees the reflected light. The LM393 compares it with a threshold.")],
    gotchas=["SIG is HIGH on a reflection, and LOW when the surface is too far or absent (wiki). Check the logic in your sketch.",
             "The working range is 7.5 to 40 cm (wiki table). Closer or farther objects read LOW.",
             "Dark or matte surfaces reflect less light and give a shorter range."],
    notes="The wiki gives the voltage, current and distance table, but no board size, so the 20 x 20 mm outline is approximate. The emitter, receiver and LM393 are simplified shapes placed by eye.",
    sources=[src("Grove-IR_Distance_Interrupter_v1.2", "3.3 or 5 V operating voltage, 20 mA max, 7.5 to 40 cm effective distance, HIGH on SIG when reflected light is detected, LM393 comparator, 2.5 g weight, Seeeduino wiring table")],
    build=grove_build("Seeed Grove IR distance interrupter v1.2.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("emitter", 1.5, 2.5, -3.5, 4.5, BT, P["red"], 24)',
                            'kit.cyl("receiver", 1.5, 2.5, 3.5, 4.5, BT, P["plastic"], 24)',
                            'kit.box("lm393", 3.0, 3.0, 1.0, 0, 0.0, BT, P["ic"], 0.05)',
                            'fam.chip_text("LM393", 0.6, 0, 0.0, BT + 1.01)',
                            'kit.part_anchor("emitter", -3.5, 4.5, BT + 2.5)',
                            'kit.part_anchor("receiver", 3.5, 4.5, BT + 2.5)']),
    code_title="Report a reflection on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_d2",
    sketch="""
// Report reflections from the Grove IR distance interrupter v1.2 on D2.
// The wiki: SIG is HIGH when reflected light is detected (a surface 7.5 to 40 cm away).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int IR_PIN = 2;

void setup() {
  pinMode(IR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(IR_PIN) == HIGH) {
    Serial.println("reflection");
  } else {
    Serial.println("nothing in range");
  }
  delay(100);
}
""")

# ---------------------------------------------------------------- 15. Grove encoder (digital, two outputs)
sensor_entry(
    "seeed-grove-encoder", name="Grove rotary encoder (incremental)", category="basic",
    summary="An incremental rotary encoder on a Grove module. Turning the knob sends two pulse signals, one per detent, that a sketch can count.",
    interfaces=["Digital"],
    specs=[["Voltage", "4.5 to 5.5 V, 5 V typical (wiki table)"], ["Current", "10 to 30 mA (wiki table)"],
           ["Dimension", "20 x 20 mm (wiki table)"], ["Net weight", "12 g (wiki table)"],
           ["Outputs", "two digital pulse outputs (wiki); no push-button output on this module (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 4.5 to 5.5 V (wiki table). Use the Uno's 5 V pin.", accepts=[4.5, 5.5]),
          P_("S3", "Signal (D3, white)", "sig_out", "Pulse output on the white lead, wired to D3 in the wiki's table. Changes as the knob turns.", drives_v="vcc"),
          P_("S2", "Signal (D2, yellow)", "sig_out", "Pulse output on the yellow lead, wired to D2 in the wiki's table. Changes as the knob turns.", drives_v="vcc")],
    parts_=[part("disc", "Encoder disc", "A slotted disc on the knob shaft. Its slots open and close two optical or contact paths."),
            part("contacts", "Output contacts", "The two signal outputs that the rotation pulses.")],
    gotchas=["The wiki says this module has no push-button output (the lead is left out for the Grove cable count). A press cannot be read here.",
             "The wiki gives no direction convention. Work out which way is clockwise from your own readings before you rely on it.",
             "Mechanical encoders bounce. Count edges with an interrupt and expect a few extra pulses per turn in some cases."],
    notes="The board is 20 x 20 mm from the wiki's table. The knob, shaft and disc are simplified shapes placed by eye. The two signal pads follow the wiki's wiring table (white to D3, yellow to D2).",
    sources=[src("Grove-Encoder", "4.5 to 5.5 V voltage, 10 to 30 mA current, 20 x 20 mm dimension, incremental pulse output, no push-button output, Seeeduino wiring table (5V red, GND black, D3 white, D2 yellow)")],
    build=grove_build("Seeed Grove rotary encoder (incremental).", 20.0, 20.0, "blue", ["GND", "VCC", "S3", "S2"],
                      body=['kit.cyl("knob", 6.0, 6.0, 0, 3.0, BT, P["plastic"], 40)',
                            'kit.cyl("shaft", 1.5, 3.0, 0, 3.0, BT + 6.0, P["steel"], 24)',
                            'kit.cyl("disc", 4.0, 0.4, 0, 3.0, BT + 3.0, P["white"], 40)',
                            'kit.part_anchor("disc", 0, 3.0, BT + 3.2)',
                            'kit.part_anchor("contacts", 0, -4.0, BT + 0.5)']),
    code_title="Count encoder pulses on D2", libraries=[],
    wiring=[UNO_W("S2", "D2"), UNO_W("S3", "D3"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="count_d2",
    sketch="""
// Count pulses from the Grove rotary encoder. D2 (yellow lead) raises an interrupt on every change.
// The wiki gives no direction convention, so this sketch prints the count and the state of D3 (white lead).
// Wiring: VCC -> 5V, GND -> GND, D2 -> yellow, D3 -> white.

const int PULSE_PIN = 2;   // interrupt 0 on the Uno
const int OTHER_PIN = 3;

volatile long pulses = 0;

void onPulse() {
  pulses++;
}

void setup() {
  pinMode(PULSE_PIN, INPUT);
  pinMode(OTHER_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(PULSE_PIN), onPulse, CHANGE);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  long count = pulses;
  interrupts();
  Serial.print("pulses ");
  Serial.print(count);
  Serial.print("  D3 is ");
  Serial.println(digitalRead(OTHER_PIN) == HIGH ? "HIGH" : "LOW");
  delay(250);
}
""")

# ---------------------------------------------------------------- 16. Grove water level sensor (I2C)
sensor_entry(
    "seeed-grove-water-level-sensor", name="Grove water level sensor (I2C)", category="sensor",
    summary="A long strip sensor on a Grove module that reads the water level along its length over I2C.",
    interfaces=["I2C"],
    specs=[["Input voltage", "3.3 V or 5 V (wiki table)"], ["Measurement accuracy", "+/- 5 mm (wiki table)"],
           ["Working temperature", "-40 to 105 C (wiki table)"], ["I2C addresses", "0x78 and 0x77 (wiki table)"],
           ["Interface", "I2C (wiki table)"], ["Dimensions", "20 mm x 133 mm (wiki table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("strip", "Sensing strip", "A long strip with sensing pads along its length. The level is read from the pads that the water covers."),
            part("chip", "Controller chip", "The chip that reads the pads and answers on I2C.")],
    gotchas=["The wiki gives two addresses, 0x78 and 0x77. Run the scan to see which one your module uses.",
             "Keep the strip out of standing water beyond its rated area. The wiki's dimensions are the whole strip, not the wet part.",
             "The strip is 133 mm long, so mount it upright or along the tank wall."],
    notes="Outline 20 mm x 133 mm from the wiki's table. The strip is a simplified box along the outline and the chip is placed by eye.",
    sources=[src("Grove-Water-Level-Sensor", "I2C interface, 3.3 V or 5 V input, +/- 5 mm accuracy, -40 to 105 C, addresses 0x78 and 0x77, 20 mm x 133 mm size")],
    build=grove_build("Seeed Grove water level sensor (I2C, strip).", 20.0, 133.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("strip", 6.0, 110.0, 1.0, 0, 0.0, BT, P["gold"], 0.05)',
                            'kit.box("controller", 4.0, 4.0, 1.0, 0, -58.0, BT, P["ic"], 0.05)',
                            'kit.part_anchor("strip", 0, 0.0, BT + 0.5)',
                            'kit.part_anchor("chip", 0, -58.0, BT + 1.5)']),
    code_title="I2C scan for the water level sensor", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_water_level",
    sketch=scan_sketch("Grove water level sensor", None, "The wiki gives two addresses, 0x78 and 0x77, so look for either one."),
    )

# ---------------------------------------------------------------- 17. Grove 16x2 LCD (I2C)
sensor_entry(
    "seeed-grove-lcd-16x2", name="Grove 16 x 2 LCD (I2C)", category="display",
    summary="A 16 by 2 character LCD on a Grove module with an I2C backpack, so it needs only two signal wires from the board.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki table)"], ["Operating temperature", "0 to 50 C (wiki table)"],
           ["Storage temperature", "-10 to 60 C (wiki table)"], ["Driving method", "1/16 duty, 1/5 bias (wiki table)"],
           ["I2C address", "0x3E (wiki table)"], ["Character sets", "English and Japanese fonts (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (red lead in the wiki's table, wired to 5V in the example)."),
    parts_=[part("panel", "LCD panel", "A 16 by 2 character panel with a backlight."),
            part("backpack", "I2C backpack", "The chip on the back of the module that turns I2C into the LCD's parallel signals.")],
    gotchas=["The first version of this module has no pull-up resistors. The wiki says to add them on the bus if your board lacks them, and the newer version has them built in.",
             "The I2C address is 0x3E (wiki table). An LCD that does not answer there may be an old version.",
             "The backlight and the characters both need the 5 V or 3.3 V supply. Check the contrast before you blame the code."],
    notes="The wiki gives no board size for this module in the text, so the 60 x 40 mm outline is approximate. The panel and backpack are simplified shapes placed by eye.",
    sources=[src("Grove-16x2_LCD_Series", "3.3 V or 5 V operating voltage, I2C address 0x3E, 1/16 duty and 1/5 bias, English and Japanese fonts, pull-up resistor note for the first version, Seeeduino wiring table (GND black, VCC red, SDA white, SCL yellow)")],
    build=grove_build("Seeed Grove 16 x 2 LCD (I2C).", 60.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("panel", 50.0, 14.0, 4.0, 0, 6.0, BT, P["ic"], 0.2)',
                            'kit.box("lcd_glass", 44.0, 9.0, 0.3, 0, 6.0, BT + 4.0, kit.mat("lcd_glass", (0.12, 0.45, 0.25), 0, .15), 0.02)',
                            'kit.box("backpack", 6.0, 4.0, 1.0, 20.0, -8.0, BT, P["ic"], 0.05)',
                            'kit.part_anchor("panel", 0, 6.0, BT + 4.5)',
                            'kit.part_anchor("backpack", 20.0, -8.0, BT + 1.5)']),
    code_title="I2C scan for the 16x2 LCD", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_lcd16x2",
    sketch=scan_sketch("Grove 16 x 2 LCD", "0x3E", "The wiki gives the LCD's address as 0x3E."),
    )

# ---------------------------------------------------------------- 18. Grove OLED 1.12 inch (I2C, grayscale)
sensor_entry(
    "seeed-grove-oled-112", name="Grove OLED 1.12 inch (grayscale, I2C)", category="display",
    summary="A 1.12 inch grayscale OLED on a Grove module, driven over 4-wire I2C. The wiki lists two versions with different driver chips.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki table)"], ["Dot matrix", "96 x 96 (v1.0) or 128 x 128 (v2.0) (wiki)"],
           ["Gray levels", "16 grayscale (wiki)"], ["Driver chip", "SSD1327 (v1.0) or SH1107G (v2.1) (wiki)"],
           ["Operating temperature", "-40 to 70 C (wiki table)"], ["Panel diagonal", "1.12 inch (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("panel", "OLED panel", "A 1.12 inch organic LED panel with 16 grey levels. It emits its own light, so there is no backlight."),
            part("driver", "Driver chip", "SSD1327 on version 1.0 or SH1107G on version 2.1, per the wiki. It holds the screen memory.")],
    gotchas=["The wiki says the two versions use different driver chips (SSD1327 and SH1107G). Check the chip on your module before you copy an init sequence.",
             "The wiki gives no I2C address for this module, so run the scan first.",
             "The wiki's demos use an OLED library. This sketch is a plain I2C scan, so it needs no library."],
    notes="The wiki gives the driver and the pixel grid, not a board size, so the 30 x 30 mm outline is approximate. The panel is a simplified box sized from the 1.12 inch diagonal, and the driver chip is placed by eye.",
    sources=[src("Grove-OLED_Display_1.12inch", "1.12 inch 96 x 96 or 128 x 128 16-grey OLED, SSD1327 or SH1107G driver, 3.3 V or 5 V, I2C communication mode, -40 to 70 C, Seeeduino wiring table")],
    build=grove_build("Seeed Grove OLED 1.12 inch (grayscale, I2C).", 30.0, 30.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("oled_glass", 22.0, 22.0, 1.2, 0, 3.0, BT, kit.mat("oled_glass_112", (0.02, 0.05, 0.14), 0, .2), 0.05)',
                            'kit.box("driver", 4.0, 4.0, 1.0, -9.0, -3.0, BT, P["ic"], 0.05)',
                            'kit.part_anchor("panel", 0, 3.0, BT + 2.0)',
                            'kit.part_anchor("driver", -9.0, -3.0, BT + 2.0)']),
    code_title="I2C scan for the 1.12 inch OLED", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_oled112",
    sketch=scan_sketch("Grove OLED 1.12 inch", None, "The wiki gives no address for this module, so the scan lists what answers."),
    )

# ---------------------------------------------------------------- 19. Grove BME280 barometer (I2C, other vendor)
sensor_entry(
    "seeed-grove-barometer-bme280", name="Grove barometer BME280 (I2C)", category="sensor",
    summary="A BME280 pressure, temperature and humidity breakout on a Grove module, with the address set by solder pads.",
    interfaces=["I2C"],
    specs=[["Input voltage", "3.3 V or 5 V (wiki table)"], ["I/O voltage", "3.3 V or 5 V (wiki table)"],
           ["Operating current", "0.4 mA (wiki table)"], ["Operating temperature", "-40 to 85 C (wiki table)"],
           ["Pressure range", "300 to 1100 hPa, +/- 1.0 hPa accuracy (wiki table)"], ["I2C address", "0x76 by default, 0x77 with the pads changed (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("sensor", "BME280 sensor", "The Bosch BME280, which measures pressure, temperature and humidity in one package."),
            part("pads", "Address pads", "Solder pads that set the I2C address: 0x76 by default and 0x77 when the pads are changed (wiki).")],
    gotchas=["The default address is 0x76. To use 0x77, cut the wiki's solder bridge as described, and disconnect the right-hand pads.",
             "The module has SPI pads as well. Use I2C for the Grove connector.",
             "The pressure reading needs the module's calibration data, so use the chip's library or read its registers in full."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The BME280 package and the address pads are simplified shapes placed by eye. This is a Seeed Grove module, a different board from the other BME280 entries.",
    sources=[src("Grove-Barometer_Sensor-BME280", "3.3 V or 5 V input, 0.4 mA, -40 to 85 C, 300 to 1100 hPa with +/- 1.0 hPa accuracy, default address 0x76, 0x77 by solder pads, SPI pads, Grove I2C connector")],
    build=grove_build("Seeed Grove barometer BME280 (I2C).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("bme280", 3.0, 3.0, 1.0, -2.0, 2.0, BT, P["silk"], 0.05)',
                            'kit.box("addr_pads", 3.0, 1.5, 0.2, 4.0, 2.0, BT, P["gold"], 0.02)',
                            'kit.part_anchor("sensor", -2.0, 2.0, BT + 1.5)',
                            'kit.part_anchor("pads", 4.0, 2.0, BT + 0.5)']),
    code_title="I2C scan for the BME280 module", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_bme280",
    sketch=scan_sketch("Grove BME280 barometer", None, "The wiki gives 0x76 by default and 0x77 with the pads changed, so look for either."),
    )

# ---------------------------------------------------------------- 20. Grove digital infrared temperature (MLX90615, I2C)
sensor_entry(
    "seeed-grove-digital-ir-temperature", name="Grove digital infrared temperature sensor (MLX90615)", category="sensor",
    summary="A non-contact infrared thermometer on a Grove module. It reads the temperature of an object from a distance, over I2C.",
    interfaces=["I2C"],
    specs=[["Voltage", "2.6 to 5 V, 3 V typical (wiki table)"], ["Current", "1.4 to 1.5 mA (wiki table)"],
           ["Ambient temperature range", "-40 to 85 C (wiki table)"], ["Object temperature range", "-40 to 115 C (wiki table)"],
           ["Dimension", "20 x 40 x 9.6 mm (wiki table)"], ["Sensor", "MLX90615 (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Signal ground (pin 1 in the wiki's pin table)."),
          P_("VCC", "VCC", "power", "Positive supply input, 2.6 to 5 V (pin 2 in the wiki's table).", accepts=[2.6, 5.0]),
          P_("SDA", "SDA", "io", "I2C data (pin 3 in the wiki's table). Connect to the board's SDA pin."),
          P_("SCL", "SCL", "io", "I2C clock (pin 4 in the wiki's table). Connect to the board's SCL pin.")],
    parts_=[part("thermopile", "Thermopile detector", "An infrared-sensitive thermopile. It makes a voltage from the heat the object radiates."),
            part("asic", "Signal chip", "The chip that converts the thermopile and ambient readings and answers on I2C.")],
    gotchas=["The sensor reads the surface it faces, not the air. Keep it aimed at the object and close to it.",
             "The wiki's example uses a library for the MLX90615. This sketch scans the bus and needs no library.",
             "The wiki gives no I2C address in its text, so run the scan to find it."],
    notes="The board outline is the wiki's 20 x 40 mm dimension. The thermopile window and the chip are simplified shapes placed by eye. Pin order follows the wiki's pin table (GND, VCC, SDA, SCL).",
    sources=[src("Grove-Digital_Infrared_Temperature_Sensor", "MLX90615 sensor, 2.6 to 5 V voltage, 1.4 to 1.5 mA current, -40 to 85 C ambient and -40 to 115 C object ranges, 20 x 40 x 9.6 mm dimension, pin table (GND, VCC, SDA, SCL)")],
    build=grove_build("Seeed Grove digital infrared temperature sensor (MLX90615).", 20.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ir_window", 8.0, 6.0, 1.0, 0, 12.0, BT, P["silk"], 0.05)',
                            'kit.box("ir_can", 8.0, 8.0, 5.0, 0, 13.0, BT, P["steel"], 0.2)',
                            'kit.part_anchor("thermopile", 0, 13.0, BT + 5.0)',
                            'kit.part_anchor("asic", 0, -4.0, BT + 1.0)']),
    code_title="I2C scan for the MLX90615", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_mlx90615",
    sketch=scan_sketch("Grove digital infrared temperature sensor (MLX90615)", None, "The wiki gives no address in its text, so this sketch lists what answers."),
    )

# ---------------------------------------------------------------- 21. Grove MCP9808 (I2C temperature)
sensor_entry(
    "seeed-grove-mcp9808", name="Grove temperature sensor MCP9808 (I2C)", category="sensor",
    summary="A precision I2C temperature sensor on a Grove module, with a default address of 0x18 that the address pads can change.",
    interfaces=["I2C"],
    specs=[["Working voltage", "3.3 V or 5 V (wiki table)"], ["Operating range", "-40 to 125 C (wiki table)"],
           ["Digital interface", "I2C standard, 400 kHz (wiki table)"], ["I2C address", "0x18 default, 0x18 to 0x1F optional (wiki table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table). The wiki's table uses the Uno's 5 V pin."),
    parts_=[part("sensor", "MCP9808 sensor", "A digital temperature sensor with a programmable alert output on the chip."),
            part("pads", "Address pads", "Three sets of pads on the back, all tied low by default (wiki).")],
    gotchas=["The default address is 0x18 (wiki). The three address pads on the back can be cut and soldered high to change it.",
             "The wiki says the chip's alert output is a separate pin and is not on the Grove socket here.",
             "A temperature sensor in a board's enclosure reads the board's heat too. Mount it away from regulators."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The sensor package and address pads are simplified shapes placed by eye.",
    sources=[src("Grove-I2C_High_Accuracy_Temperature_Sensor-MCP9808", "3.3 V or 5 V working voltage, -40 to 125 C range, I2C 400 kHz, default address 0x18, address pads, Seeeduino wiring table (5V red, GND black, SDA white, SCL yellow)")],
    build=grove_build("Seeed Grove temperature sensor MCP9808 (I2C).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("mcp9808", 4.0, 4.0, 1.0, 0, 2.0, BT, P["ic"], 0.05)',
                            'fam.chip_text("MCP9808", 0.6, 0, 2.0, BT + 1.01)',
                            'kit.box("addr_pads", 4.0, 1.5, 0.2, 0, -4.0, BT, P["gold"], 0.02)',
                            'kit.part_anchor("sensor", 0, 2.0, BT + 1.5)',
                            'kit.part_anchor("pads", 0, -4.0, BT + 0.5)']),
    code_title="I2C scan for the MCP9808", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_mcp9808",
    sketch=scan_sketch("Grove MCP9808 temperature sensor", "0x18", "The wiki gives the default address as 0x18."),
    )

# ---------------------------------------------------------------- 22. Grove SCD30 CO2 (I2C)
sensor_entry(
    "seeed-grove-scd30", name="Grove CO2, temperature and humidity sensor SCD30", category="sensor",
    summary="A Sensirion SCD30 module on a Grove board: CO2 from 0 to 40000 ppm, plus temperature and humidity, over I2C.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V or 5 V (wiki table)"], ["I2C address", "0x61 (wiki table)"],
           ["CO2 range", "0 to 40000 ppm (wiki table)"], ["CO2 accuracy", "+/- (30 ppm + 3%) at 400 to 10000 ppm (wiki table)"],
           ["Temperature accuracy", "+/- 0.5 C, 0 to 50 C (wiki table)"], ["Humidity accuracy", "+/- 2 %RH, 0 to 50 C (wiki table)"],
           ["Average current", "19 mA at a 2 s interval, 75 mA peak (wiki table)"], ["Size", "61 x 42 x 19 mm (wiki table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("sensor", "SCD30 sensor", "The Sensirion SCD30 gas and climate sensor. It uses an NDIR optical CO2 measurement."),
            part("vent", "Gas inlet", "The open side of the module that lets air reach the sensor.")],
    gotchas=["Keep the vent open. A closed case gives high CO2 readings and slow changes.",
             "The wiki's accuracy is +/- (30 ppm + 3%) between 400 and 10000 ppm. Outside that range it is less certain.",
             "The module draws up to 75 mA in a measurement. Power it from a stable 5 V, not a weak pin."],
    notes="Board outline 61 x 42 mm from the wiki's module size (the module outline, not a PCB drawing). The sensor and vent are simplified shapes placed by eye.",
    sources=[src("Grove-CO2_Temperature_Humidity_Sensor-SCD30", "3.3 V or 5 V supply, I2C address 0x61, CO2 0 to 40000 ppm with its accuracy, temperature and humidity accuracy, 19 mA average and 75 mA peak current, 61 x 42 x 19 mm size")],
    build=grove_build("Seeed Grove CO2, temperature and humidity sensor (SCD30).", 61.0, 42.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("scd30_body", 30.0, 22.0, 12.0, 0, 6.0, BT, P["white"], 0.3)',
                            'kit.box("vent", 20.0, 10.0, 1.0, 0, 6.0, BT + 12.0, P["plastic"], 0.1)',
                            'kit.part_anchor("sensor", 0, 6.0, BT + 6.0)',
                            'kit.part_anchor("vent", 0, 6.0, BT + 12.5)']),
    code_title="I2C scan for the SCD30", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_scd30",
    sketch=scan_sketch("Grove SCD30 CO2 sensor", "0x61", "The wiki gives the address as 0x61."),
    )

# ---------------------------------------------------------------- 23. Grove SCD41 CO2 (I2C)
sensor_entry(
    "seeed-grove-scd41", name="Grove CO2, temperature and humidity sensor SCD41", category="sensor",
    summary="A Sensirion SCD41 CO2, temperature and humidity module on a Grove board, over I2C at address 0x62.",
    interfaces=["I2C"],
    specs=[["Working voltage", "2.4 to 5 V (wiki table)"], ["I2C address", "0x62 (wiki table)"],
           ["Operating range", "-10 to 60 C, 0 to 100 %RH, 0 to 40000 ppm (wiki table)"]],
    pins=i2c_pins(2.4, 5.0, "Supply, 2.4 to 5 V (wiki table)."),
    parts_=[part("sensor", "SCD41 sensor", "The Sensirion SCD41 gas and climate sensor, with an optical CO2 measurement."),
            part("vent", "Gas inlet", "The open side of the module that lets air reach the sensor.")],
    gotchas=["The wiki's wiring table for this module is copied from the BME680 page (it reads 'Grove-BME680'). The pin colours shown are SDA on white and SCL on yellow, the same I2C layout as the other Grove I2C modules.",
             "Keep the vent open. A closed case gives high CO2 readings.",
             "The SCD41 is not the SCD30. It has its own address (0x62, wiki) and a different measurement method."],
    notes="The wiki gives no board size, so the 30 x 30 mm outline is approximate. The sensor and vent are simplified shapes placed by eye.",
    sources=[src("Grove-CO2_&_Temperature_&_Humidity_Sensor-SCD41", "2.4 to 5 V working voltage, I2C address 0x62, -10 to 60 C, 0 to 100 %RH, 0 to 40000 ppm, I2C interface (wiring table text copied from a BME680 page)")],
    build=grove_build("Seeed Grove CO2, temperature and humidity sensor (SCD41).", 30.0, 30.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("scd41_body", 20.0, 20.0, 10.0, 0, 2.0, BT, P["white"], 0.3)',
                            'kit.box("vent", 14.0, 8.0, 1.0, 0, 2.0, BT + 10.0, P["plastic"], 0.1)',
                            'kit.part_anchor("sensor", 0, 2.0, BT + 5.0)',
                            'kit.part_anchor("vent", 0, 2.0, BT + 10.5)']),
    code_title="I2C scan for the SCD41", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_scd41",
    sketch=scan_sketch("Grove SCD41 CO2 sensor", "0x62", "The wiki gives the address as 0x62."),
    )

# ---------------------------------------------------------------- 24. Grove SGP30 VOC and eCO2 (I2C)
sensor_entry(
    "seeed-grove-sgp30", name="Grove VOC and eCO2 gas sensor SGP30", category="sensor",
    summary="A Sensirion SGP30 air-quality sensor on a Grove board. It reports total volatile organic compounds (TVOC) and an equivalent CO2 value over I2C.",
    interfaces=["I2C"],
    specs=[["Working voltage", "3.3 V or 5 V (wiki table)"], ["TVOC range", "0 to 60000 ppb (wiki table)"],
           ["CO2eq range", "400 to 60000 ppm (wiki table)"], ["Sampling rate", "1 Hz for both (wiki table)"],
           ["Interface", "I2C with TVOC and CO2eq outputs (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("sensor", "SGP30 chip", "The Sensirion SGP30, a multi-pixel metal-oxide gas sensor on one chip."),
            part("vent", "Gas inlet", "The open side of the module that lets air reach the sensor.")],
    gotchas=["CO2eq is an estimate from the VOC signal, not a measured CO2 level. The SCD30 and SCD41 entries measure CO2 directly.",
             "The sensor needs a warm-up before its readings settle, and the wiki's output table does not give the time.",
             "Keep the vent open. Solvents, cleaners and cooking can raise the TVOC reading quickly."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The chip and vent are simplified shapes placed by eye.",
    sources=[src("Grove-VOC_and_eCO2_Gas_Sensor-SGP30", "3.3 V or 5 V working voltage, I2C interface, TVOC 0 to 60000 ppb and CO2eq 400 to 60000 ppm output ranges, 1 Hz sampling rate")],
    build=grove_build("Seeed Grove VOC and eCO2 gas sensor (SGP30).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("sgp30", 4.0, 4.0, 1.2, 0, 2.0, BT, P["ic"], 0.05)',
                            'fam.chip_text("SGP30", 0.6, 0, 2.0, BT + 1.21)',
                            'kit.part_anchor("sensor", 0, 2.0, BT + 1.8)',
                            'kit.part_anchor("vent", 0, 2.0, BT + 2.5)']),
    code_title="I2C scan for the SGP30", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_sgp30",
    sketch=scan_sketch("Grove SGP30 VOC sensor", None, "The wiki gives no address for this module, so the scan lists what answers."),
    )

# ---------------------------------------------------------------- 25. Grove TMG39931 light, gesture and proximity (I2C)
sensor_entry(
    "seeed-grove-tmg39931", name="Grove light, gesture, color and proximity sensor (TMG39931)", category="sensor",
    summary="A multi-function sensor on a Grove module that reads light, colour, proximity and simple gestures over I2C, with address 0x39.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V or 5 V (wiki table)"], ["I2C address", "0x39 (wiki table)"],
           ["Max light level", "60 klx (wiki table)"], ["Operating temperature", "-30 to 85 C (wiki table)"],
           ["Storage temperature", "-40 to 85 C (wiki table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("sensor", "TMG39931 chip", "The ams TMG39931 combined light, colour, proximity and gesture sensor."),
            part("window", "Optical window", "The clear window the light and infrared sensors look through. The wiki says it works behind dark glass.")],
    gotchas=["The wiki says it works behind dark glass. Dark coatings still lower the readings.",
             "Keep the window clean. Dust reduces the light readings.",
             "The chip reports light level, colour and proximity, so the register map in its datasheet decides what each number means."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The chip and window are simplified shapes placed by eye.",
    sources=[src("Grove-Light-Gesture-Color-Proximity_Sensor-TMG39931", "3.3 V or 5 V supply, I2C address 0x39, 60 klx maximum light, -30 to 85 C operating range, -40 to 85 C storage range, behaviour behind dark glass")],
    build=grove_build("Seeed Grove light, gesture, colour and proximity sensor (TMG39931).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("tmg_chip", 4.0, 4.0, 1.2, 0, 2.0, BT, P["ic"], 0.05)',
                            'kit.box("window", 6.0, 3.0, 0.4, 0, 6.0, BT + 1.2, kit.mat("tmg_window", (0.25, 0.25, 0.28), 0, .1, .6), 0.02)',
                            'kit.part_anchor("sensor", 0, 2.0, BT + 1.8)',
                            'kit.part_anchor("window", 0, 6.0, BT + 1.4)']),
    code_title="I2C scan for the TMG39931", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_tmg39931",
    sketch=scan_sketch("Grove TMG39931 sensor", "0x39", "The wiki gives the address as 0x39."),
    )

# ---------------------------------------------------------------- 26. Grove gesture sensor PAJ7620U2 (I2C)
sensor_entry(
    "seeed-grove-gesture-paj7620", name="Grove gesture sensor v1.0 (PAJ7620U2)", category="sensor",
    summary="A PAJ7620U2 gesture sensor on a Grove module. It recognises nine hand gestures over I2C, such as moving the hand up or down.",
    interfaces=["I2C"],
    specs=[["Power supply", "5 V (wiki table)"], ["Sensor", "PAJ7620U2 (wiki table)"],
           ["Gestures", "9 basic gestures (wiki)"], ["Gesture speed", "60 to 600 degrees/s normal mode, 60 to 1200 degrees/s gaming mode (wiki table)"],
           ["I2C speed", "up to 400 kbit/s (wiki table)"], ["Ambient light immunity", "below 100 klx (wiki table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 5 V (wiki table: 5V on the Seeeduino row, VCC on the module).", accepts=[5.0, 5.0]),
          P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's table). Connect to the board's SDA pin."),
          P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's table). Connect to the board's SCL pin.")],
    parts_=[part("chip", "PAJ7620U2 chip", "A gesture recognition chip with an infrared sensing array and an I2C interface."),
            part("ir", "Infrared emitter and sensors", "The infrared light and sensing elements that see the hand moving across the module.")],
    gotchas=["The module needs 5 V (wiki table). Use the Uno's 5 V pin.",
             "The wiki's demo reads the up and down gestures and lights an LED. The register map is in the chip's datasheet, not in the wiki page.",
             "Keep the hand about a few centimetres from the module. Sunlight can disturb the readings (the wiki gives 100 klx immunity)."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The sensing window and chip are simplified shapes placed by eye. Pin order follows the wiki's table (5V/VCC, GND, SDA, SCL).",
    sources=[src("Grove-Gesture_v1.0", "PAJ7620U2 sensor, 5 V power supply, 9 gestures, 60 to 600 degrees/s speed, I2C up to 400 kbit/s, 100 klx ambient immunity, Seeeduino wiring table (5V VCC, GND, SDA, SCL)")],
    build=grove_build("Seeed Grove gesture sensor v1.0 (PAJ7620U2).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("paj_chip", 4.0, 4.0, 1.2, 0, 2.0, BT, P["ic"], 0.05)',
                            'kit.box("ir_window", 8.0, 4.0, 0.5, 0, 8.0, BT, kit.mat("ir_window_g", (0.2, 0.2, 0.22), 0, .1, .6), 0.02)',
                            'kit.part_anchor("chip", 0, 2.0, BT + 1.8)',
                            'kit.part_anchor("ir", 0, 8.0, BT + 0.8)']),
    code_title="I2C scan for the gesture sensor", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_paj7620",
    sketch=scan_sketch("Grove gesture sensor (PAJ7620U2)", None, "The wiki's text gives no address, so this sketch lists what answers."),
    )

# ---------------------------------------------------------------- 27. Grove 3-axis accelerometer +/-16 g (I2C)
sensor_entry(
    "seeed-grove-accelerometer-16g", name="Grove 3-axis accelerometer (+/-16 g, I2C)", category="sensor",
    summary="A 3-axis digital accelerometer on a Grove module with a +/-16 g range over I2C. The wiki's demo uses the ADXL345 chip.",
    interfaces=["I2C"],
    specs=[["Working voltage", "3.0 to 5.5 V (wiki)"], ["Range", "+/-16 g (wiki title)"], ["Chip", "ADXL345 (wiki demo name)"],
           ["I2C address", "0x53 default (the wiki's Python library)"], ["Output", "raw counts and acceleration in g (wiki)"]],
    pins=i2c_pins(3.0, 5.5, "Supply, 3.0 to 5.5 V (wiki)."),
    parts_=[part("chip", "Accelerometer chip", "A 3-axis accelerometer. It measures the force on a tiny internal mass in each axis."),
            part("axes", "Axes", "The module's X, Y and Z axes. The wiki's output is raw data and acceleration in g.")],
    gotchas=["The wiki's demo points to its ADXL345 demo code, so the chip is an ADXL345. Its register map is in that chip's datasheet.",
             "The default address is 0x53 in the wiki's Python library. Run the scan to confirm.",
             "Acceleration includes gravity. A still module reads about 1 g on the axis that points down."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The chip is a simplified box placed by eye. This is a Seeed Grove module, separate from the bare chip entries.",
    sources=[src("Grove-3-Axis_Digital_Accelerometer-16g", "3.0 to 5.5 V working voltage, +/-16 g range, raw data and g units, ADXL345 demo, default I2C address 0x53 from the Python library")],
    build=grove_build("Seeed Grove 3-axis accelerometer (+/-16 g).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("adxl", 5.0, 5.0, 1.4, 0, 2.0, BT, P["ic"], 0.05)',
                            'fam.chip_text("ADXL345", 0.6, 0, 2.0, BT + 1.41)',
                            'kit.part_anchor("chip", 0, 2.0, BT + 1.8)',
                            'kit.part_anchor("axes", 0, 2.0, BT + 3.0)']),
    code_title="I2C scan for the accelerometer", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_adxl",
    sketch=scan_sketch("Grove 3-axis accelerometer", "0x53", "The wiki's library uses 0x53 as its default address."),
    )

# ---------------------------------------------------------------- 28. Grove 6-position DIP switch (I2C)
sensor_entry(
    "seeed-grove-6-position-dip-switch", name="Grove 6-position DIP switch (I2C)", category="basic",
    summary="Six slide switches on a Grove module that report their positions over I2C, so six settings cost only two signal wires.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V or 5 V (wiki table)"], ["Interface", "I2C (wiki table)"],
           ["Default I2C address", "0x03 (wiki table)"], ["Size", "40 x 20 x 13 mm (wiki table)"], ["Weight", "5 g (wiki table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki table)."),
    parts_=[part("switches", "Six DIP switches", "Six individual switch positions. Each one is read by the module's I2C chip."),
            part("chip", "I2C chip", "The chip that reads the six positions and reports them over I2C.")],
    gotchas=["The default address is 0x03 (wiki table). That is in the I2C reserved range, so some scan sketches that start at 0x08 will not find it.",
             "The wiki's example shows the raw reading as LOW when a switch is ON. Read the raw bit with that in mind.",
             "Each switch is a mechanical contact. Debounce it in software if you use it as a button."],
    notes="The wiki gives the size (40 x 20 x 13 mm), so the board is that size. The six slide switches and chip are simplified shapes placed by eye.",
    sources=[src("Grove-6-Position_DIP_Switch", "3.3 V or 5 V supply, I2C interface, default address 0x03, 40 x 20 x 13 mm size, raw reading LOW when a switch is ON, example output")],
    build=grove_build("Seeed Grove 6-position DIP switch (I2C).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("dip_body", 14.0, 6.0, 5.0, -6.0, 2.0, BT, P["plastic"], 0.2)',
                            'kit.box("dip_chip", 4.0, 4.0, 1.0, 9.0, 2.0, BT, P["ic"], 0.05)',
                            'kit.part_anchor("switches", -6.0, 2.0, BT + 5.0)',
                            'kit.part_anchor("chip", 9.0, 2.0, BT + 1.5)']),
    code_title="I2C scan for the DIP switch", libraries=[],
    wiring=I2C_WIRING, sketch_name="scan_dip",
    sketch=scan_sketch("Grove 6-position DIP switch", "0x03", "The wiki gives the default address as 0x03, which is in the reserved range, so the scan starts at 1."),
    )

# ---------------------------------------------------------------- 29. Grove infrared receiver (digital)
sensor_entry(
    "seeed-grove-infrared-receiver", name="Grove infrared receiver", category="sensor",
    summary="An infrared receiver on a Grove module for remote-control signals. Pair it with the Grove infrared emitter to send and receive.",
    interfaces=["Digital"],
    specs=[["Voltage", "3.3 to 5 V (wiki)"], ["Pairing", "designed to receive the Grove infrared emitter's signals (wiki)"]],
    pins=digital_pins("Digital output (yellow lead, wired to D2 in the wiki's table).",
                      sig_kind="sig_out", drives="vcc", vmin=3.3, vmax=5.0, vtext="Supply, 3.3 to 5 V (wiki)."),
    parts_=[part("detector", "IR detector", "The infrared detector that picks up the light from the emitter (wiki: the detector gets the infrared light the emitter sends)."),
            part("indicator", "Indicator LED", "An LED on the module.")],
    gotchas=["The wiki's text gives no output polarity (which level is idle). Read the pin with a sketch to see what your module does before you decode anything.",
             "The wiki pairs it with the Grove infrared emitter. Test with the emitter first, then point the emitter at the receiver."],
    notes="The wiki gives the voltage and pin wiring, but no board size, so the 20 x 20 mm outline is approximate. The detector and LED are simplified shapes placed by eye.",
    sources=[src("Grove-Infrared_Receiver", "3.3 to 5 V voltage, receives the Grove infrared emitter's signal, Seeeduino wiring table (5V red, GND black, not connected white, D2 yellow)")],
    build=grove_build("Seeed Grove infrared receiver.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("detector", 2.5, 3.0, 0, 4.0, BT, P["plastic"], 24)',
                            'kit.cyl("indicator", 1.0, 1.0, 4.5, 6.5, BT, P["red"], 16)',
                            'kit.part_anchor("detector", 0, 4.0, BT + 3.0)',
                            'kit.part_anchor("indicator", 4.5, 6.5, BT + 1.0)']),
    code_title="Read the IR receiver on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="read_d2",
    sketch="""
// Print every change on the Grove infrared receiver's output (D2), with the time between changes.
// The wiki does not give the idle level, so this sketch shows what your module does.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Point the Grove infrared emitter at it on D3.

const int IR_PIN = 2;
int last = -1;
unsigned long lastChange = 0;

void setup() {
  pinMode(IR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level = digitalRead(IR_PIN);
  if (level != last) {
    unsigned long now = micros();
    Serial.print(level == HIGH ? "HIGH after " : "LOW after ");
    Serial.print(now - lastChange);
    Serial.println(" us");
    lastChange = now;
    last = level;
  }
}
""")

# ---------------------------------------------------------------- 30. Grove hall sensor (digital, interrupt)
sensor_entry(
    "seeed-grove-hall-sensor", name="Grove hall sensor (digital)", category="sensor",
    summary="A Hall-effect switch on a Grove module. Its digital output changes when a magnet comes near it, so an Uno can count those events.",
    interfaces=["Digital", "Interrupt"],
    specs=[["Supply voltage", "3.8 to 24 V, 5.0 V typical (wiki table)"], ["Supply current", "4.1 to 24 mA (wiki table)"],
           ["Operating temperature", "-40 to 85 C (wiki table)"], ["Interrupt in the wiki's demo", "interrupt 0 on D2 (wiki)"]],
    pins=digital_pins("Digital output (yellow lead, wired to D2 in the wiki's table, the demo's interrupt 0 pin). It changes with the magnet's field.",
                      sig_kind="sig_out", drives="vcc", vmin=3.8, vmax=24.0, vtext="Supply, 3.8 to 24 V, 5 V typical (wiki table). Use the Uno's 5 V pin."),
    parts_=[part("hall", "Hall element", "A Hall-effect sensing element. It makes a voltage when a magnetic field crosses it."),
            part("comparator", "Output comparator", "The comparator that turns the Hall voltage into a clean digital output.")],
    gotchas=["The wiki's demo expects a magnet with its south pole facing the sensor. The pole matters: check the level with a sketch before you rely on it.",
             "The wiki gives 3.8 to 24 V for the supply. Use the Uno's 5 V pin, not the battery.",
             "The wiki's demo uses interrupt 0 on D2, so the sketch uses a CHANGE interrupt on that pin."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The Hall element and comparator are simplified shapes placed by eye.",
    sources=[src("Grove-Hall_Sensor", "3.8 to 24 V supply, 5.0 V typical, 4.1 to 24 mA supply current, -40 to 85 C, interrupt 0 on D2 demo, Seeeduino wiring table (5V red, GND black, not connected white, D2 yellow), south-pole comment")],
    build=grove_build("Seeed Grove hall sensor (digital).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("hall_element", 2.5, 2.5, 0.8, -3.0, 4.0, BT, P["ic"], 0.05)',
                            'kit.box("comparator", 3.0, 3.0, 1.0, 3.0, 4.0, BT, P["ic"], 0.05)',
                            'kit.part_anchor("hall", -3.0, 4.0, BT + 1.2)',
                            'kit.part_anchor("comparator", 3.0, 4.0, BT + 1.5)']),
    code_title="Count hall events on D2", libraries=[],
    wiring=[UNO_W("SIG", "D2"), UNO_W("VCC", "5V"), UNO_W("GND", "GND_1")],
    sketch_name="count_d2",
    sketch="""
// Count changes on the Grove hall sensor's output (D2, interrupt 0). The wiki's demo uses interrupt 0 on D2.
// The wiki does not give the idle level or the pole that trips it, so this sketch prints the level after each change.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Pass a magnet close to the sensor to test it.

const int HALL_PIN = 2;
volatile long events = 0;

void onChange() {
  events++;
}

void setup() {
  pinMode(HALL_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(HALL_PIN), onChange, CHANGE);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  long count = events;
  interrupts();
  Serial.print("events ");
  Serial.print(count);
  Serial.print("  level ");
  Serial.println(digitalRead(HALL_PIN) == HIGH ? "HIGH" : "LOW");
  delay(250);
}
""")
