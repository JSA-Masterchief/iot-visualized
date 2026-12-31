"""Batch: Seeed Grove modules and XIAO boards not on the site yet (part 15, seeed4 round 3).

Every pin name, voltage, address and spec number here is quoted from a Seeed wiki page fetched with curl
(wiki.seeedstudio.com). The wiring tables are the wiki's own "Seeeduino Grove" tables (colour to board pin).
Where a wiki page gives no pin table or no colour map, the part is not in this file.

    python tools/gen/batch_seeed_15.py      (from the repo root; writes components/<id>/)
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
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""',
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
    """A library-free I2C scan. expect is the 7-bit address as text (e.g. '0x64') from the wiki."""
    head = [f"// I2C scan for the {title}. {note}",
            "// Wiring: VCC -> 5V (or 3.3V), GND -> GND, SDA -> SDA, SCL -> SCL (the Uno's I2C pins).", "#include <Wire.h>", "",
            f"const uint8_t WIKI_ADDR = {expect};   // the 7-bit address the wiki gives", ""]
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
      if (addr == WIKI_ADDR) Serial.print("  (the address the wiki gives)");
      Serial.println();
      found++;
    }
  }
  if (found == 0) Serial.println("no devices: check VCC, GND, SDA and SCL");
  Serial.println("---");
  delay(3000);
}
"""
    return "\n".join(head) + "\n" + body


def module_entry(cid, *, name, category, summary, interfaces, specs, pins, parts_, gotchas, notes, sources,
                 build, code_title, libraries, wiring, sketch_name, sketch, max_input_v=None, fqbn=None):
    if 'pin_anchor("NC"' in build and not any(p["id"] == "NC" for p in pins):
        pins = list(pins) + [P_("NC", "NC", "nc", "Not connected (the white lead of the Grove socket).")]
    for p in parts_:
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, BT + 2.0)\nkit.export()')
    data = dict(name=name, category=category, summary=summary, interfaces=interfaces, camera=CAMERA,
                specs=specs, pins=pins, parts=parts_, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn or FQBN, libraries=libraries), wiring=wiring)
    if max_input_v is not None:
        data["max_input_v"] = max_input_v
    emit(cid, build, data, sketch_name, sketch)


def i2c_pins(vmin, vmax, vtext):
    return [P_("GND", "GND", "gnd", "Ground (black lead)."),
            P_("VCC", "VCC", "power", vtext, accepts=[vmin, vmax]),
            P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's wiring table). Connect to the board's SDA pin."),
            P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's wiring table). Connect to the board's SCL pin.")]


I2C_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]


# ---------------------------------------------------------------- 1. Grove optical rotary encoder (TCUT1600X01)
module_entry(
    "seeed-grove-optical-rotary-encoder-tcut1600x01", name="Grove optical rotary encoder (TCUT1600X01)", category="sensor",
    summary="A slotted optical encoder: a light gap with two phototransistor outputs. The disc of a rotary knob passes through the gap, and the two outputs go low in turn as the slots and teeth pass.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3V / 5V (wiki Item table)"],
           ["Operating temperature", "-40°C to +105°C (wiki Item table)"],
           ["Emitter wavelength", "950 nm (wiki Item table)"],
           ["Gap", "3 mm (wiki Item table)"],
           ["Interface", "Digital (wiki Item table)"],
           ["Wiring (wiki table)", "5V red, GND black, D6 white, D5 yellow"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply 3.3 V or 5 V (wiki Item table). The wiki's table wires the red lead to 5V.", accepts=[3.3, 5.0]),
          P_("SIG1", "SIG1", "sig_out", "Phototransistor output, white lead. The wiki's wiring table puts it on D6. The wiki does not say which output (OUT1 or OUT2) is which colour.", drives_v="vcc"),
          P_("SIG2", "SIG2", "sig_out", "Phototransistor output, yellow lead. The wiki's wiring table puts it on D5. Both outputs go low when an obstacle blocks the light.", drives_v="vcc")],
    parts_=[part("encoder_slotted", "Slotted optical encoder", "TCUT1600X01 slotted optical switch (wiki name: Optical Rotary Encoder TCUT1600X01).")],
    gotchas=["The wiki says the leakage current means the output is never a clean 0 V when the light is not blocked. Read the outputs with a threshold, not as exact levels.",
             "The wiki's pin map and Arduino table do not state which phototransistor is OUT1 and which is OUT2. Read both outputs and use the order of the two edges to work out the direction.",
             "The wiki's sketch comment says only the first pin has interrupt capability (the wiki does not say which pin that is on the Uno). Poll the pins, as the sketch does."],
    notes="The wiki gives no board size, so the outline is approximate (20 x 20 mm, as the wiki's Grove size class). The slot is drawn as a simple block. Pin order is the Grove socket order (GND black, VCC red, white, yellow) from the wiki's wiring table.",
    sources=[src("Grove-Optical_Rotary_Encoder-TCUT1600X01",
                 "Operating voltage 3.3V / 5V; operating temperature -40°C to +105°C; emitter wavelength 950 nm; gap 3 mm; interface Digital; wiring table 5V red, GND black, D6 white, D5 yellow; phototransistor outputs OUT1 and OUT2 go low when blocked; leakage current means the output is not 0 V")],
    build=grove_build("Seeed Grove optical rotary encoder (TCUT1600X01).", 20.0, 20.0, "green", ["GND", "VCC", "SIG1", "SIG2"],
                      body=['kit.box("slot_housing", 14.0, 6.0, 6.0, 0, 3.0, BT, P["ic"], 0.2)',
                            'kit.box("slot_gap", 2.0, 2.0, 6.5, 0, 3.0, BT, P["ic"], 0.05)',
                            'kit.box("disc_slot", 1.2, 2.0, 7.0, 0, 3.0, BT, P["gold"], 0.1)',
                            'kit.part_anchor("encoder_slotted", 0, 3.0, BT + 2.0)']),
    code_title="Read both optical outputs on D5 and D6", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG1", "D6"), UNO_W("SIG2", "D5")],
    sketch_name="encoder_d5_d6",
    sketch="""
// Read the two phototransistor outputs of the Grove optical rotary encoder (TCUT1600X01).
// The wiki's wiring table: white lead -> D6 (SIG1), yellow lead -> D5 (SIG2). 5V red, GND black.
// Outputs go low when a slot passes the gap. The wiki warns that they are not a clean 0 V.
const int SIG1_PIN = 6;
const int SIG2_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SIG1_PIN, INPUT);
  pinMode(SIG2_PIN, INPUT);
}

void loop() {
  int a = digitalRead(SIG1_PIN);
  int b = digitalRead(SIG2_PIN);
  Serial.print("SIG1 (D6): ");
  Serial.print(a == LOW ? "blocked" : "open");
  Serial.print("   SIG2 (D5): ");
  Serial.println(b == LOW ? "blocked" : "open");
  delay(50);
}
""")


# ---------------------------------------------------------------- 2. Grove coulomb counter (LTC2941)
module_entry(
    "seeed-grove-coulomb-counter-ltc2941", name="Grove coulomb counter 3.3 V to 5 V (LTC2941)", category="sensor",
    summary="A battery coulomb counter on a Grove board. It measures charge in and out of a battery through an LTC2941 and reports it over I2C at address 0x64.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "2.7V to 5.5V (wiki Item table)"],
           ["Operating temperature", "0℃ to +70℃ (wiki Item table)"],
           ["Interface", "I2C (wiki Item table)"],
           ["I2C address", "0x64 (wiki Item table)"],
           ["Battery input", "3.7-4.2 V Li-PO, JST 2.0 (wiki Pin Out)"],
           ["Wiring (wiki table)", "GND black, 5V or 3.3V red VCC, SDA white, SCL yellow"]],
    pins=i2c_pins(2.7, 5.5, "Supply 3.3 V or 5 V (wiki pin out: connect to the 5V or 3.3V supply). The wiki's Item table gives the supply range 2.7V to 5.5V."),
    parts_=[part("ltc2941", "LTC2941 coulomb counter", "Linear Technology LTC2941 battery gas gauge (wiki: Coulomb Counter LTC2941).")],
    gotchas=["The wiki says do not use the two power inputs (the Grove VCC and the battery input) at the same time, and that the supply must not exceed 5 V.",
             "The wiki says the alarm pad connects to the LTC2941's AL/CC pin, but its software does not support the alert function. Do not rely on it without your own code.",
             "The wiki gives the I2C address 0x64. Use the scan sketch to confirm it before you write register code."],
    notes="The wiki gives no board size, so the outline is approximate (Grove standard board). The battery input and alarm pad are not drawn as separate pins. Pin order is the Grove socket order from the wiki's wiring table.",
    sources=[src("Grove-Coulomb_Counter_3.3V_to_5V-LTC2941",
                 "Operating Voltage 2.7V to 5.5V; operating temperature 0℃ to +70℃; interface I2C; I2C address 0x64; battery input 3.7-4.2v Li-PO Jst2.0; wiring table GND black, 5V or 3.3V red VCC, SDA white, SCL yellow; alert pin AL/CC not supported by the software")],
    build=grove_build("Seeed Grove coulomb counter (LTC2941).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ic_ltc2941", 5.0, 5.0, 1.0, 0, 3, BT, P["ic"], 0.1)',
                            'kit.part_anchor("ltc2941", 0, 3, BT + 2.0)']),
    code_title="Scan the I2C bus for the LTC2941 at 0x64", libraries=[],
    wiring=I2C_WIRING, sketch_name="ltc2941_scan",
    sketch=scan_sketch("Grove coulomb counter (LTC2941)", "0x64", "The wiki gives I2C address 0x64."))


# ---------------------------------------------------------------- 3. Grove I2C motor driver (TB6612FNG)
module_entry(
    "seeed-grove-i2c-motor-driver-tb6612fng", name="Grove I2C motor driver (TB6612FNG)", category="module",
    summary="A TB6612FNG dual motor driver on a Grove board, controlled over I2C. Motor power comes from its own supply and screw terminals; the Grove side only carries the logic and I2C.",
    interfaces=["I2C"],
    specs=[["MCU operating voltage", "3.3V / 5V (wiki Item table)"],
           ["Motor supply voltage", "2.5 ~ 13.5 (5V typical, 15V max) (wiki Item table)"],
           ["Output current", "1.2 A (average) / 3.2 A (peak) (wiki Item table)"],
           ["Switching frequency", "100kHz (wiki Item table)"],
           ["I2C address", "0x14 (default), range 0x01 ~ 0x7f configurable (wiki Item table)"],
           ["Size", "L 60 mm, W 40 mm, H 12 mm (wiki Item table)"],
           ["Wiring (wiki table)", "GND black, 5V or 3.3V red VCC, SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Logic supply 3.3 V or 5 V (wiki Item table: MCU operating voltage 3.3V / 5V). The motors run from a separate supply (not on the Grove pins)."),
    parts_=[part("tb6612fng", "TB6612FNG dual motor driver", "Toshiba TB6612FNG driver with an I2C controller on the Grove board (wiki name: I2C Motor Driver TB6612FNG).")],
    gotchas=["The motor supply (2.5 to 13.5 V, 5 V typical, 15 V max per the wiki) is not on the Grove socket. Give the motors their own supply and screw terminals; do not power motors from the 5 V Grove line.",
             "The wiki's Item table gives 1.2 A average and 3.2 A peak per output. Keep the motor current within it.",
             "The default I2C address is 0x14. The wiki says it is configurable from 0x01 to 0x7f; if you change it, use the new address in the code."],
    notes="The wiki gives L 60 mm, W 40 mm, H 12 mm. The outline and the two motor-terminal blocks are approximate. The motor screw terminals are drawn as blocks but are not listed as pins because the wiki's pin out lists only the Grove signals.",
    sources=[src("Grove-I2C_Motor_Driver-TB6612FNG",
                 "MCU Operating Voltage 3.3V / 5V; Motor Supply Voltage 2.5 ~ 13.5 (5V Typical, 15V Max.); Output Current 1.2 A(ave)/3.2 A (peak); Switching Frequency 100kHz; Logic Interface I2C; I2C Address 0x14 (default); I2C Address Range 0x01 ~ 0x7f; Size L: 60mm W: 40mm H: 12mm; wiring table GND black, 5V or 3.3V red VCC, SDA white, SCL yellow")],
    build=grove_build("Seeed Grove I2C motor driver (TB6612FNG).", 60.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ic_tb6612", 8.0, 8.0, 1.2, 0, 4, BT, P["ic"], 0.1)',
                            'kit.box("motor_term_a", 8.0, 6.0, 6.0, -22, 14, BT, P["gold"], 0.2)',
                            'kit.box("motor_term_b", 8.0, 6.0, 6.0, 22, 14, BT, P["gold"], 0.2)',
                            'kit.part_anchor("tb6612fng", 0, 4, BT + 2.0)']),
    code_title="Scan the I2C bus for the motor driver at 0x14", libraries=[],
    wiring=I2C_WIRING, sketch_name="tb6612_scan",
    sketch=scan_sketch("Grove I2C motor driver (TB6612FNG)", "0x14", "The wiki gives the default address 0x14."))


# ---------------------------------------------------------------- 4. Grove I2C thermocouple amplifier (MCP9600)
module_entry(
    "seeed-grove-i2c-thermocouple-amplifier-mcp9600", name="Grove I2C thermocouple amplifier (MCP9600)", category="sensor",
    summary="An MCP9600 thermocouple amplifier on a Grove board. It reads a K-type (or other) thermocouple and reports hot and cold junction temperatures over I2C.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3V/5V (wiki Item table)"],
           ["Ambient temperature", "-40℃ ~ +125℃ (wiki Item table)"],
           ["Hot-junction accuracy", "±1.5°C (Max.) (wiki Item table)"],
           ["Resolution", "0.0625°C (typical) (wiki Item table)"],
           ["I2C address", "0x60 (default) / 0x67 (optional) (wiki Item table)"],
           ["Size", "L 40 mm, W 20 mm, H 18 mm (wiki Item table)"],
           ["Wiring (wiki table)", "GND black, 5V / 3.3V red VCC, SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Supply 3.3 V or 5 V (wiki Item table: operating voltage 3.3V/5V). The wiki says the MCP9600's own range is 2.7V ~ 5.5V behind an on-board 3.3 V regulator."),
    parts_=[part("mcp9600", "MCP9600 thermocouple amplifier", "Microchip MCP9600 thermocouple EMF to temperature converter (wiki: I2C Thermocouple Amplifier MCP9600).")],
    gotchas=["The wiki says the module has four alert pads that can drive an interrupt. They are not Grove pins; use them only if you wire them yourself.",
             "The wiki says the default address is 0x60 and 0x67 is optional. Scan first to see which one this board uses.",
             "The wiki gives ±1.5°C hot-junction accuracy (max). Treat it as the module's error, not as a calibration standard."],
    notes="The wiki gives L 40 mm, W 20 mm, H 18 mm. The outline is drawn to those numbers; the thermocouple screw terminals are not modelled. Pin order is the Grove socket order from the wiki's wiring table.",
    sources=[src("Grove-I2C_Thermocouple_Amplifier-MCP9600",
                 "Operating Voltage 3.3V/5V; Hot-Junction Accuracy ±1.5°C (Max.); Measurement Resolution 0.0625°C (typical); I2C Address 0x60(default) / 0x67(optional); Size L: 40mm W: 20mm H: 18mm; wiring table GND black, 5V / 3.3V red VCC, SDA white, SCL yellow; four alert pads")],
    build=grove_build("Seeed Grove I2C thermocouple amplifier (MCP9600).", 40.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ic_mcp9600", 5.0, 5.0, 1.0, 0, 3, BT, P["ic"], 0.1)',
                            'kit.box("tc_terminal", 6.0, 3.0, 4.0, -12, 8, BT, P["gold"], 0.2)',
                            'kit.part_anchor("mcp9600", 0, 3, BT + 2.0)']),
    code_title="Scan the I2C bus for the MCP9600 at 0x60", libraries=[],
    wiring=I2C_WIRING, sketch_name="mcp9600_scan",
    sketch=scan_sketch("Grove I2C thermocouple amplifier (MCP9600)", "0x60", "The wiki gives the default address 0x60 (0x67 optional)."))


# ---------------------------------------------------------------- 5. Grove 125 kHz RFID reader
module_entry(
    "seeed-grove-125khz-rfid-reader", name="Grove 125 kHz RFID reader", category="module",
    summary="A 125 kHz RFID card reader on a Grove board. It sends each card's ID as serial bytes (TTL, 9600 baud) or as a Wiegand frame.",
    interfaces=["UART", "Wiegand"],
    specs=[["Voltage", "4.75-5.25V (wiki Parameter table)"],
           ["Working frequency", "125 KHz (wiki Parameter table)"],
           ["Sensing distance (max)", "70mm (wiki Parameter table)"],
           ["TTL output", "9600 baudrate, 8 data bits, 1 stop bit, no parity (wiki Parameter table)"],
           ["Wiegand output", "26 bits (wiki Parameter table)"],
           ["Wiring (wiki table)", "5V red, GND black, D3 white, D2 yellow"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply 4.75 V to 5.25 V (wiki Parameter table: Voltage 4.75-5.25V). Use the 5 V pin.", accepts=[4.75, 5.25]),
          P_("RX", "RX", "sig_in", "Serial input to the reader, white lead. The wiki's table puts it on D3, which the sketch uses as the board's TX."),
          P_("TX", "TX", "sig_out", "Serial output from the reader (TTL, 9600 8N1), yellow lead. The wiki's table puts it on D2.", drives_v=5.0)],
    parts_=[part("rfid_coil", "125 kHz RFID reader head", "125 kHz card reader with a TTL and Wiegand output (wiki name: 125KHz RFID Reader).")],
    gotchas=["The wiki says the TTL output is 9600 baud, 8 data bits, 1 stop bit, no parity. The sketch uses SoftwareSerial at 9600.",
             "The reader's TX goes to the board's RX pin (D2 in this sketch). The reader's RX goes to D3. Do not connect TX to TX.",
             "The wiki gives 70 mm maximum sensing distance. Cards must be held close to the coil; the wiki does not state a minimum."],
    notes="The wiki gives no board size, so the outline is approximate (Grove standard board, 40 x 20 mm). The coil on the reader head is not modelled. Pin order is the Grove socket order from the wiki's wiring table.",
    sources=[src("Grove-125KHz_RFID_Reader",
                 "Voltage 4.75-5.25V; Working Frequency 125 KHz; Sensing Distance(Max) 70mm; TTL Output 9600 baudrate, 8 data bits, 1 stop bit, and no verify bit; Wiegand Output 26 bits; wiring table 5V red, GND black, D3 white, D2 yellow")],
    build=grove_build("Seeed Grove 125 kHz RFID reader.", 40.0, 20.0, "blue", ["GND", "VCC", "RX", "TX"],
                      body=['kit.box("rfid_coil", 14.0, 14.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("rfid_coil", 0, 4, BT + 2.0)']),
    code_title="Read 125 kHz card IDs over SoftwareSerial", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("RX", "D3"), UNO_W("TX", "D2")],
    sketch_name="rfid_125khz_serial",
    sketch="""
// Print the raw bytes from a Grove 125 kHz RFID reader (TTL, 9600 8N1, per the wiki).
// Wiring from the wiki's table: reader TX (yellow) -> D2, reader RX (white) -> D3, 5V red, GND black.
// The frame layout (header, card ID, checksum) is not described on the wiki page; this sketch prints the bytes.
#include <SoftwareSerial.h>

SoftwareSerial rfid(2, 3);   // RX = D2 (reader TX), TX = D3 (reader RX)

void setup() {
  Serial.begin(9600);
  rfid.begin(9600);
  Serial.println("Hold a 125 kHz card near the coil.");
}

void loop() {
  while (rfid.available()) {
    byte b = rfid.read();
    if (b < 16) Serial.print('0');
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  delay(20);
}
""")


# ---------------------------------------------------------------- 6. Grove capacitive fingerprint sensor
module_entry(
    "seeed-grove-capacitive-fingerprint-sensor", name="Grove capacitive fingerprint sensor", category="sensor",
    summary="A capacitive fingerprint module with an onboard GD32 microcontroller. It stores up to 100 templates and talks over a UART (Grove UART wiring).",
    interfaces=["UART"],
    specs=[["Operating voltage", "3.3V/5V (wiki Parameter table)"],
           ["Fingerprint template storage", "Max. 100 (wiki Parameter table)"],
           ["Sensor resolution", "508 DPI (wiki Parameter table)"],
           ["Sensor pixel", "160*160 (wiki Parameter table)"],
           ["Match response time (1:N mode)", "<350ms (wiki Parameter table)"],
           ["Match response time (1:1 mode)", "<7ms (wiki Parameter table)"],
           ["Power consumption", "Full speed: ≤40 mA; Sleep: ≤12uA (wiki Parameter table)"],
           ["Wiring (wiki table)", "GND black, 5V or 3.3V red VCC, D3 white RX, D2 yellow TX"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply 3.3 V or 5 V (wiki Parameter table: Operating Voltage 3.3V/5V).", accepts=[3.3, 5.0]),
          P_("RX", "RX", "sig_in", "Module serial input, white lead. The wiki's table puts it on D3 (the board's TX in the sketch)."),
          P_("TX", "TX", "sig_out", "Module serial output, yellow lead. The wiki's table puts it on D2 (the board's RX in the sketch).", drives_v=3.3)],
    parts_=[part("fp_sensor", "Capacitive fingerprint sensor", "Capacitive fingerprint scanner (wiki name: Capacitive Fingerprint Sensor, GD32 controller).")],
    gotchas=["The wiki gives the module's logic side as 3.3 V/5 V, but its UART signals are not stated as a level. Check the module's own datasheet before connecting it to a 5 V board without level shifting.",
             "The wiki does not give the command protocol. The sketch only prints the bytes it receives; write the protocol from the vendor's manual before you expect enrolment or matching.",
             "The white lead is the module's RX and the yellow lead is its TX. Cross them to the board: module TX to the board RX, module RX to the board TX."],
    notes="The wiki gives a 508 DPI sensor with a 160 x 160 pixel array, sensor size phi 14.9 mm and frame phi 19 mm. The board size is not given, so the outline is approximate. The sensor window is drawn as a disc.",
    sources=[src("Grove-Capacitive-Fingerprint-Sensor",
                 "CPU GD32; Fingerprint Template Storage Max. 100; Connector Grove UART; Sensor Resolution 508 DPI; Sensor Pixel 160*160; Match Response Time(1 :N Mode) <350ms; Match Response Time(1:1 Mode) <7ms; Sensor Size Φ14.9mm; Frame Size Φ19mm; Power Consumption Full speed: ≤40 mA; Sleep: ≤12uA; Operating Voltage 3.3V/5V; wiring table GND black, 5V or 3.3V red VCC, D3 white RX, D2 yellow TX")],
    build=grove_build("Seeed Grove capacitive fingerprint sensor.", 40.0, 20.0, "green", ["GND", "VCC", "RX", "TX"],
                      body=['kit.box("fp_window", 14.0, 14.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("fp_sensor", 0, 4, BT + 2.0)']),
    code_title="Dump the fingerprint module's serial bytes", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("RX", "D3"), UNO_W("TX", "D2")],
    sketch_name="fingerprint_serial_dump",
    sketch="""
// Print the raw bytes from the Grove capacitive fingerprint sensor (UART).
// Wiring from the wiki's table: module TX (yellow) -> D2, module RX (white) -> D3, 5V or 3.3V red, GND black.
// The GD32 command protocol is in the vendor manual, not on the wiki page. This sketch only prints what arrives.
#include <SoftwareSerial.h>

SoftwareSerial finger(2, 3);   // RX = D2 (module TX), TX = D3 (module RX)

void setup() {
  Serial.begin(9600);
  finger.begin(9600);    // baud rate is not stated on the wiki page; change it to the module's rate
  Serial.println("Waiting for bytes from the fingerprint module.");
}

void loop() {
  while (finger.available()) {
    byte b = finger.read();
    if (b < 16) Serial.print('0');
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  delay(20);
}
""")


# ---------------------------------------------------------------- 7. Seeed SMS812 ultrasonic radar (UART)
def sms812_build():
    return """\"\"\"Seeed ultrasonic radar SMS812 (UART, 4-pin PH1.0 connector). Units: mm. Z up, board bottom at z=0.\"\"\"
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 20.0, 20.0, BT, 0, 0, 0, kit.mat("pcb_sms812", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("radar_transducer", 12.0, 12.0, 4.0, 0, 0, BT, P["white"], 0.2)
for i, pid in enumerate(["GND", "TX", "RX", "VCC"]):
    x = -4.5 + 3.0 * i
    kit.box("ph_pin", 0.6, 0.6, 3.0, x, -8.0, BT + 0.2, P["gold"], 0.05)
    kit.pin_anchor(pid, x, -11.0, BT + 1.0)
kit.part_anchor("sms812_radar", 0, 0, BT + 5.0)
kit.export()
"""


module_entry(
    "seeed-grove-ultrasonic-sms812", name="Grove ultrasonic sensor (SMS812)", category="sensor",
    summary="A miniature ultrasonic ranging sensor (SMS812) with a serial UART interface. The wiki gives a four-pin PH1.0 connector: GND, Tx, Rx and VCC at 3.3 V.",
    interfaces=["UART"],
    specs=[["Interface", "PH1.0-4P plug connector (wiki Pin table)"],
           ["Pin: GND", "Power supply negative, 0 V (wiki Pin table)"],
           ["Pin: Tx", "System serial port output, to peripherals (wiki Pin table)"],
           ["Pin: Rx", "System serial port input, from peripherals (wiki Pin table)"],
           ["Pin: VCC", "Power supply positive, 3.3V (wiki Pin table)"],
           ["Detection", "the wiki states an ultra-low power ranging sensor based on ultrasonic time-of-flight (wiki text)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (wiki Pin table: power supply negative, 0 V)."),
          P_("TX", "Tx", "sig_out", "System serial output from the sensor to the board's RX (wiki Pin table: output to peripherals). Level is not stated on the wiki page.", drives_v=3.3),
          P_("RX", "Rx", "sig_in", "System serial input to the sensor from the board's TX (wiki Pin table: input from peripherals)."),
          P_("VCC", "VCC", "power", "Power supply positive, 3.3V (wiki Pin table).", accepts=[3.3, 3.3])],
    parts_=[part("sms812_radar", "SMS812 ultrasonic radar", "Miniature ultrasonic time-of-flight ranging sensor with UART (wiki name: Grove Ultrasonic Sensor SMS812).")],
    gotchas=["The wiki's pin table says VCC is 3.3 V. Connect the sensor to the Uno's 3V3 pin, not 5 V.",
             "The wiki's getting-started uses a XIAO SAMD21 with a Grove expansion board; its pin order is not the Uno's. The sketch uses SoftwareSerial on D2 and D3.",
             "The wiki's example switches the sensor to UART REQ mode, where the sensor only replies to query commands. Send the query command the wiki describes before you expect data."],
    notes="The wiki gives the pin names and voltage but no board drawing. The outline and the pin row are approximate (20 x 20 mm). The pin order in the model is the wiki's table order (GND, Tx, Rx, VCC), not a printed pinout.",
    sources=[src("Grove_Ultrasonic_Sensor_SMS812",
                 "This interface is PH1.0-4P plug connector; Pin Type Description Defaults: GND power supply negative 0V; Tx output system serial port output; Rx input system serial port input; VCC power supply positive 3.3V; setUARTREQMode function sets UART REQ mode")],
    build=sms812_build(),
    code_title="Read the SMS812 over SoftwareSerial", libraries=[],
    wiring=[UNO_W("VCC", "3V3"), UNO_W("GND", "GND_1"), UNO_W("TX", "D2"), UNO_W("RX", "D3")],
    sketch_name="sms812_serial",
    sketch="""
// Print the raw data frames from the Seeed SMS812 ultrasonic radar (UART).
// The wiki's pin table: Tx (sensor output) -> D2 (board RX), Rx (sensor input) -> D3 (board TX), VCC 3.3V, GND.
// The frame format is not described on the wiki page; this sketch prints the bytes.
#include <SoftwareSerial.h>

SoftwareSerial radar(2, 3);   // RX = D2 (sensor Tx), TX = D3 (sensor Rx)

void setup() {
  Serial.begin(9600);
  radar.begin(9600);    // baud rate is not stated on the wiki page; change it to the sensor's rate
  Serial.println("Reading raw SMS812 frames.");
}

void loop() {
  while (radar.available()) {
    byte b = radar.read();
    if (b < 16) Serial.print('0');
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  delay(20);
}
""")


# ---------------------------------------------------------------- 8. Seeed XIAO RS-485 expansion board V1.2
def rs485_build():
    return """\"\"\"Seeed XIAO RS-485 expansion board V1.2 (TP8485E-SR). Units: mm. Z up, board bottom at z=0.\"\"\"
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 40.0, BT, 0, 0, 0, kit.mat("pcb_rs485", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("tp8485e", 6.0, 4.0, 1.5, 0, 0, BT, P["ic"], 0.1)
for i, pid in enumerate(["A", "B", "GND_RS485"]):
    x = -12.0 + 6.0 * i
    kit.box("term_rs485", 4.0, 5.0, 5.0, x, -15, BT, P["gold"], 0.2)
    kit.pin_anchor(pid, x, -19, BT + 1.0)
for i, pid in enumerate(["V5", "V12"]):
    x = 6.0 + 6.0 * i
    kit.box("term_power", 4.0, 5.0, 5.0, x, 15, BT, P["gold"], 0.2)
    kit.pin_anchor(pid, x, 19, BT + 1.0)
for i, pid in enumerate(["D2", "D4", "D5"]):
    x = -10.0 + 4.0 * i
    kit.box("xiao_pad", 2.0, 2.0, 1.0, x, 5, BT, P["gold"], 0.05)
    kit.pin_anchor(pid, x, 7.5, BT + 1.0)
kit.part_anchor("rs485_board", 0, 0, BT + 3.0)
kit.export()
"""


module_entry(
    "seeed-xiao-rs485-expansion-board", name="Seeed XIAO RS-485 expansion board V1.2", category="module", fqbn="esp32:esp32:XIAO_ESP32C3",
    summary="An RS-485 expansion board for the Seeed XIAO. It uses a TP8485E-SR transceiver, runs on 5 V or 12 V input, and reaches up to 1,200 m on the bus. The XIAO drives it through D4 (TX), D5 (RX) and D2 (direction).",
    interfaces=["UART", "RS-485"],
    specs=[["Transceiver", "TP8485E-SR (wiki text)"],
           ["Distance", "up to 1,200 m (wiki text)"],
           ["Power input", "5V or 12V DC (wiki text)"],
           ["Signal map", "RS485_TX to D4, RS485_RX to D5, RS485_DE to D2 (wiki text)"],
           ["Size", "about the size of two XIAO boards (wiki text)"]],
    pins=[P_("A", "A", "io", "RS-485 A (non-inverting) terminal (wiki: three-pin terminal A, B, GND)."),
          P_("B", "B", "io", "RS-485 B (inverting) terminal (wiki: three-pin terminal A, B, GND)."),
          P_("GND_RS485", "GND", "gnd", "RS-485 ground terminal (wiki: three-pin terminal A, B, GND)."),
          P_("V5", "5V", "power", "5 V terminal; output when the board supplies a device, input when it receives 5 V (wiki: 5V OUT/IN switch).", accepts=[5.0, 5.0]),
          P_("V12", "12V", "power", "12 V DC input terminal (wiki: supports 5V or 12V DC input; onboard circuit converts 12 V to 5 V).", accepts=[12.0, 12.0]),
          P_("D2", "D2", "io", "Direction control to the XIAO (wiki: RS485_DE to D2). LOW selects receive mode."),
          P_("D4", "D4", "uart", "XIAO TX into the transceiver (wiki: RS485_TX to D4)."),
          P_("D5", "D5", "uart", "XIAO RX from the transceiver (wiki: RS485_RX to D5).")],
    parts_=[part("rs485_board", "RS-485 expansion board", "Seeed XIAO RS-485 expansion board V1.2 with a TP8485E-SR transceiver.")],
    gotchas=["The wiki says the direction pin D2 must be LOW to receive. Set it HIGH before you send, or use the board's hardware auto-direction (the wiki says the sketch then does not need to drive DE).",
             "The wiki's example uses Serial1 on an ESP32-C3 with D5 as RX and D4 as TX. On an Uno or a SAMD21 XIAO the pins and the serial object differ.",
             "The wiki says the 5V terminal is OUT or IN depending on the switch. Set the switch to match the wiring before you connect a supply to the 5V terminal."],
    notes="The wiki names an INT terminal next to 5V and 12V but gives no voltage or function for it, so it is left out of the model. The wiki gives the signal map and the terminal names but no dimensioned drawing, so the outline (40 x 40 mm) and terminal positions are approximate. The XIAO header is not modelled; the three signal pins are placed in a row for the XIAO side. The transceiver is drawn as a block.",
    sources=[src("XIAO-RS485-Expansion-Board",
                 "The XIAO RS-485 Expansion Board V1.2 uses the TP8485E-SR transceiver; RS485_TX to D4, RS485_RX to D5, RS485_DE to D2; up to 1,200 m (approximately 3,937 ft); 5V or 12V DC Input; two 3-Pin Terminals: RS-485 signals (A, B, GND) and power (INT, 5V, 12V); 5V OUT/IN switch; approximately the size of two XIAO boards; pinMode D2 OUTPUT, LOW selects receive mode")],
    build=rs485_build(),
    code_title="Receive RS-485 bytes on the XIAO ESP32-C3", libraries=[],
    wiring=[], max_input_v=3.3,
    sketch_name="rs485_xiao_esp32c3",
    sketch="""
// Receive and echo bytes on the Seeed XIAO RS-485 expansion board (XIAO ESP32-C3).
// The wiki's example: Serial1.begin(9600, SERIAL_8N1, D5, D4): D5 is RX, D4 is TX. D2 is the direction pin.
// D2 LOW = receive mode. The wiki says the sketch does not need to drive DE when hardware auto-direction is used.
const int DE_PIN = D2;

void setup() {
  Serial.begin(115200);
  pinMode(DE_PIN, OUTPUT);
  digitalWrite(DE_PIN, LOW);            // receive mode
  Serial1.begin(9600, SERIAL_8N1, D5, D4);
  Serial.println("RS-485 receive at 9600 baud.");
}

void loop() {
  while (Serial1.available()) {
    char c = Serial1.read();
    Serial.write(c);
  }
}
""")
