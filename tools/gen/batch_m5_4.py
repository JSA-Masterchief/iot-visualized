"""Batch: M5Stack controller, Units and HATs, round 9, group m5stack4.

Every pin name, pin colour, I2C address, specification and overall size below was copied from the product's page on
docs.m5stack.com (text downloaded and read), or from the top-view PinMap picture on that page (read by eye).

Pin positions: the Stamp-Pico PinMap picture is top view and was read by eye: approximate, within about 0.5 mm.
HAT pin names: the docs give one row per HAT with the 8 Hat-Bus pins in front-view order (8 to 1, left to right).
The HAT pins are placed in that order along the bottom edge; the bus pin numbers are not used anywhere else.
Unit RS485: the power question was settled from the docs schematic: the module runs from 12 V on its terminal, and
the Grove 5 V net is the module's own regulated +5 V output, so it is not a supply input.

Wiring: HATs are 3.3 V I2C, so they wire to a 3.3 V ESP32 board (esp32-devkitc), not to the 5 V Uno.
Units with 5 V Grove I2C wire to the Uno as the earlier unit batches do.
"""
from common import S, pin, part, emit

DOCS = "https://docs.m5stack.com/en/"
UNO = "arduino-uno-r3"
ESP = "esp32-devkitc"
ESP_FQBN = "esp32:esp32:esp32"


# ------------------------------------------------------------------ shared pins
def gnd():
    return pin("GND", "GND", "gnd", "Ground. The black wire of the Grove cable. Connect it to your board's ground.", ["black wire"])


def v5():
    return pin("5V", "5V", "power", "5 V supply in (red wire). The docs give 5 V, so supply 5 V.",
               ["red wire"], accepts=[5.0, 5.0])


def sda():
    return pin("SDA", "SDA", "io", "I2C data (yellow wire). Connect it to your board's SDA.", ["yellow wire"], drives_v=0)


def scl():
    return pin("SCL", "SCL", "sig_in", "I2C clock (white wire). Connect it to your board's SCL.", ["white wire"])


def uno_wires(pairs):
    return [{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "5V", "to": f"{UNO}:5V"}] + \
           [{"pin": a, "to": f"{UNO}:{b}"} for a, b in pairs]


def esp_wires(extra=(), i2c=True):
    """3.3 V bus: HAT 3V3 is fed from the board's 3V3, GND to GND, SDA on IO21 (J3_6), SCL on IO22 (J3_3)."""
    w = [{"pin": "3V3", "to": f"{ESP}:J2_1"}, {"pin": "GND", "to": f"{ESP}:J3_1"}]
    if i2c:
        w += [{"pin": "SDA", "to": f"{ESP}:J3_6"}, {"pin": "SCL", "to": f"{ESP}:J3_3"}]
    return w + list(extra)


# ------------------------------------------------------------------ sketches
SCAN_UNO = """// @TITLE@
// Scans the I2C bus and prints each address that answers.
// Expected on this unit: @ADDR@.
// Wiring: SDA -> SDA and SCL -> SCL on an Uno, plus 5V and GND.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check 3V3, GND, SDA and SCL.");
  Serial.println("---");
  delay(3000);
}
"""

SCAN_ESP = """// @TITLE@
// Scans the I2C bus on SDA = GPIO 21 and SCL = GPIO 22 and prints each address that answers.
// Expected on this HAT: @ADDR@.
// Board: any ESP32 with the esp32:esp32:esp32 core (3.3 V logic). Wiring: HAT 3V3, GND, SDA, SCL.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check 3V3, GND, SDA and SCL.");
  Serial.println("---");
  delay(3000);
}
"""

PIR_ESP = """// Prints the PIR HAT's OUT line on GPIO 13 each time it changes.
// Board: any ESP32 with the esp32:esp32:esp32 core. Wiring: OUT -> GPIO 13, plus 3V3 and GND.
// The docs give a 2 second delay after a detection. They do not say which level means motion,
// so compare the printed level with the room when you test it.
const int PIR_OUT = 13;
int last = -1;

void setup() {
  pinMode(PIR_OUT, INPUT);
  Serial.begin(115200);
  Serial.println("Waiting for the PIR HAT to settle (about 60 seconds)");
  delay(60000);
}

void loop() {
  int now = digitalRead(PIR_OUT);
  if (now != last) {
    Serial.println(now == HIGH ? "OUT HIGH" : "OUT LOW");
    last = now;
  }
  delay(50);
}
"""

JOY_UNO = """// @TITLE@
// Reads the X, Y and button bytes from Unit Joystick (I2C address 0x52) and prints them.
// Wiring: SDA -> SDA, SCL -> SCL, plus 5V and GND on an Uno.
// The docs give register 0x52 with 3 bytes: [0] X value, [1] Y value, [2] button (0 or 1).
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  Wire.beginTransmission(0x52);
  Wire.write(0x52);
  if (Wire.endTransmission() != 0) {
    Serial.println("No answer from the joystick. Check the wiring.");
    delay(1000);
    return;
  }
  Wire.requestFrom(0x52, 3);
  if (Wire.available() >= 3) {
    int x = Wire.read();
    int y = Wire.read();
    int btn = Wire.read();
    Serial.print("x ");
    Serial.print(x);
    Serial.print("  y ");
    Serial.print(y);
    Serial.print("  button ");
    Serial.println(btn);
  }
  delay(200);
}
"""

RS485_UNO = """// Receives bytes from the RS485 bus through Unit RS485 and echoes them as hex; sends "hello" every 2 s.
// Needs a separate 12 V supply on the unit's 12V+ and 12V- terminal. The Grove 5V pin is the unit's own output, not an input.
// Wiring: Grove yellow (UART_RX, the unit's data out) -> D10, Grove white (UART_TX, the unit's data in) -> D11,
// plus GND. The unit switches its driver direction automatically, so no direction pin is needed.
// The docs give no baud rate for this unit. 9600 is used here and must match every other device on the bus.
#include <SoftwareSerial.h>
SoftwareSerial rs485(10, 11);  // RX on D10, TX on D11

unsigned long lastSend = 0;

void setup() {
  Serial.begin(9600);
  rs485.begin(9600);
  Serial.println("RS485 bridge at 9600 baud");
}

void loop() {
  while (rs485.available()) {
    byte b = rs485.read();
    if (b < 16) Serial.print("0");
    Serial.print(b, HEX);
    Serial.print(" ");
  }
  if (millis() - lastSend > 2000) {
    rs485.print("hello\\n");
    lastSend = millis();
  }
}
"""


def sk(tpl, title, addr=None):
    s = tpl.replace("@TITLE@", title)
    if addr is not None:
        s = s.replace("@ADDR@", addr)
    return s


# ------------------------------------------------------------------ units and HATs: geometry
def camera(W, D):
    return [round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34]


def hat(*, cid, name, category, summary, interfaces, specs, size, slug, bus, tops, parts, gotchas, code_title,
        sketch_name, sketch_text, wiring, notes_extra="", extra_pins=(), fqbn=ESP_FQBN, libraries=()):
    """bus: the 8 Hat-Bus names in the docs' front-view order (position 8 to 1, left to right); 'NC' is skipped."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "hat/" + slug,
                 "Hat-Bus pin names (front-view row), I2C address, specifications and Product Size, read from this page")
    pins = []
    pad_lines = []
    for k, bname in enumerate(bus):
        if bname == "NC":
            continue
        x = round((k - 3.5) * 2.54, 2)
        y = round(-D / 2 + 2.5, 2)
        pid = bname
        pins.append(BUS_PINS[bname])
        pad_lines.append(f'kit.cyl("pad_{pid}", 0.45, 0.05, {x}, {y}, PCB_T, P["gold"], 16)')
        pad_lines.append(f'kit.pin_anchor("{pid}", {x}, {y}, PCB_T + 0.6)')
    pins += list(extra_pins)
    top_lines = []
    for tid, w, d, h, x, y, m in tops:
        top_lines.append(f'kit.box("{tid}", {w}, {d}, {h}, {x}, {y}, PCB_T, P["{m}"], 0.1)')
        top_lines.append(f'kit.part_anchor("{tid}", {x}, {y}, PCB_T + {h})')
    build_py = f'''"""{name}. Units: mm, Z up, board bottom at z=0.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The Hat-Bus header is placed along the bottom edge in the docs' front-view order; its position is approximate.
The chips and the case are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
{chr(10).join(top_lines)}
{chr(10).join(pad_lines)}
kit.export()
'''
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas,
                model_notes=("Overall size " + f"{W} x {D} x {H} mm is exact, from the docs. " +
                             "The Hat-Bus pin row follows the docs' front-view order and is placed by eye (about 0.5 mm). "
                             "The chips and the case are simple boxes, placed by eye. " + notes_extra).strip(),
                sources=[docs_src], code=dict(title=code_title, fqbn=fqbn, libraries=list(libraries)),
                wiring=wiring)
    emit(cid, build_py, data, sketch_name, sketch_text)


BUS_PINS = {
    "3V3": pin("3V3", "3V3", "power", "3.3 V on the Hat-Bus (docs). The HAT draws its supply from the host's 3V3, so this is an input here.",
               ["bus pin"], accepts=[3.3, 3.3]),
    "GND": pin("GND", "GND", "gnd", "Ground on the Hat-Bus.", ["bus pin"]),
    "SDA": pin("SDA", "I2C_SDA", "io", "I2C data on the Hat-Bus (docs name it I2C_SDA).", ["bus pin"], drives_v=0),
    "SCL": pin("SCL", "I2C_SCL", "sig_in", "I2C clock on the Hat-Bus (docs name it I2C_SCL).", ["bus pin"]),
    "5V": pin("5V", "5V", "power", "5 V on the Hat-Bus (docs). Not wired in the examples: the docs give 5 V for this HAT only as the bus name.",
              ["bus pin"], accepts=[5.0, 5.0]),
    "OUT": pin("OUT", "OUT", "sig_out", "Digital output of the PIR sensor on the Hat-Bus (docs name it OUT). The host reads it.", ["bus pin"]),
    "INT": pin("INT", "INT", "sig_out", "Interrupt output from the MAX30102 on the Hat-Bus (docs name it INT). Not used by the sketch.", ["bus pin"]),
    "BAT": pin("BAT", "BAT", "io", "Battery pin on the Hat-Bus (docs name it BAT). The docs do not give its voltage; not wired.", ["bus pin"]),
}
BUS_ENV = ["NC", "3V3", "NC", "SDA", "NC", "SCL", "NC", "GND"]


# ================================================================== Units
STAMP_SCAN = """// Scans the I2C bus on the Stamp Pico's G21 (SDA) and G22 (SCL) and prints each address that answers.
// Board: M5Stamp Pico (esp32:esp32:esp32). Pads from the docs' PinMap: SDA on G21, SCL on G22.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  Serial.println("I2C scan starting");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found. Check 3V3, GND, G21 and G22.");
  Serial.println("---");
  delay(3000);
}
"""

# ------------------------------------------------------------------ Stamp-Pico (controller, top-view PinMap)
PICO_PCB_T = 1.2


def pad(pid, name, kind, text, x, y, **kw):
    d = dict(id=pid, name=name, kind=kind, text=text, tags=[], x=x, y=y)
    d.update(kw)
    return d


def gpio(pid, x, y, text):
    return pad(pid, pid, "gpio", text, x, y)


def pw(pid, name, x, y, volts, text):
    return pad(pid, name, "power", text, x, y, volts=volts)


def gnd_pad(pid, x, y, text="Ground. Connect it to the ground of your circuit."):
    return pad(pid, "GND", "gnd", text, x, y)


def controller(*, cid, name, fqbn, summary, specs, size, slug, interfaces, pads, tops, parts, gotchas, code_title,
               sketch_name, sketch_text, image, image_label, notes, libraries=()):
    W, D, H = size
    pins = [{k: v for k, v in p.items() if k not in ("x", "y")} for p in pads]
    docs_src = S(f"M5Stack docs: {name}", DOCS + "core/" + slug,
                 "specifications, Product Size and the pin-function text, read from this page")
    img_src = S(image_label, image, "pad order and labels from the top-view PinMap picture on this page")
    top_lines = []
    for tid, w, d, h, x, y, m in tops:
        top_lines.append(f'kit.box("{tid}", {w}, {d}, {h}, {x}, {y}, PCB_T, P["{m}"], 0.1)')
        top_lines.append(f'kit.part_anchor("{tid}", {x}, {y}, PCB_T + {h})')
    pad_lines = []
    for p in pads:
        pad_lines.append(f'kit.cyl("pad_{p["id"]}", 0.45, 0.05, {p["x"]}, {p["y"]}, PCB_T, P["gold"], 16)')
        pad_lines.append(f'kit.pin_anchor("{p["id"]}", {p["x"]}, {p["y"]}, PCB_T + 0.6)')
    build_py = f'''"""{name}. Units: mm, Z up, board bottom at z=0.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
Pad positions: read by eye from the docs' top-view PinMap picture: approximate, within about 0.5 mm.
The shell, chip and parts on top are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
PCB_T = {PICO_PCB_T}
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
{chr(10).join(top_lines)}
{chr(10).join(pad_lines)}
kit.export()
'''
    data = dict(name=name, category="board", summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas, model_notes=notes, sources=[docs_src, img_src],
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libraries)),
                max_input_v=3.3, logic_v=3.3)
    emit(cid, build_py, data, sketch_name, sketch_text)


# Left column (9 rows, top to bottom) at x = -7.68; right column (6 rows, starting 3 rows down) at x = +7.68;
# bottom four pads on the row of the GND pads, ordered left to right as their labels are in the picture.
PICO_PADS = [
    pad("G26", "G26", "gpio", "GPIO 26 on the left edge. The PinMap labels it MOSI and DAC2.", -7.68, 10.16),
    pad("G36", "G36", "input", "GPIO 36 on the left edge. Input only. The PinMap labels it MISO and ADC.", -7.68, 7.62),
    gpio("G18", -7.68, 5.08, "GPIO 18 on the left edge. The PinMap labels it SCK (SPI)."),
    gpio("G19", -7.68, 2.54, "GPIO 19 on the left edge. The PinMap labels it CS (SPI)."),
    gpio("G21", -7.68, 0.0, "GPIO 21 on the left edge. The PinMap labels it SDA (I2C)."),
    gpio("G22", -7.68, -2.54, "GPIO 22 on the left edge. The PinMap labels it SCL (I2C)."),
    gpio("G25", -7.68, -5.08, "GPIO 25 on the left edge. The PinMap labels it DAC1."),
    pw("5V_L", "5V", -7.68, -7.62, 5.0, "5 V on the left edge, from USB or the board's supply. Do not feed it from a second 5 V source at the same time."),
    gnd_pad("GND_L", -7.68, -10.16),
    pw("3V3", "3V3", 7.68, 2.54, 3.3, "3.3 V from the board's regulator. Top of the right column."),
    gpio("G1", 7.68, 0.0, "GPIO 1 on the right edge. The PinMap labels it Tx0 (UART 0 transmit)."),
    gpio("G3", 7.68, -2.54, "GPIO 3 on the right edge. The PinMap labels it Rx0 (UART 0 receive)."),
    pad("EN", "EN", "ctl", "EN, the chip enable pin. Pull it low to reset the chip.", 7.68, -5.08),
    pad("G0", "G0", "strap", "GPIO 0 on the right edge. Boot pin: low at reset starts download mode.", 7.68, -7.62),
    gnd_pad("GND_R", 7.68, -10.16),
    gnd_pad("GND_B", -3.81, -10.16, "Ground on the bottom edge (the first bottom pad)."),
    pw("5V_B", "5V", -1.27, -10.16, 5.0, "5 V on the bottom edge (the second bottom pad)."),
    gpio("G32", 1.27, -10.16, "GPIO 32 on the bottom edge. The PinMap labels it ADC."),
    gpio("G33", 3.81, -10.16, "GPIO 33 on the bottom edge. The PinMap labels it ADC."),
]

controller(
    cid="m5-stamp-pico", name="M5Stamp Pico", fqbn="esp32:esp32:esp32",
    summary="An 18 x 24 mm ESP32-PICO-D4 core board with 12 GPIO, an RGB LED, a button and 2.54 mm pads for plug-in or solder mounting. No USB: a USB-TTL adapter flashes it.",
    specs=[("SoC", "ESP32-PICO-D4, dual-core Xtensa LX6, up to 240 MHz"), ("Flash", "4 MB"),
           ("Wi-Fi", "2.4 GHz"), ("Input voltage", "5 V at 500 mA"),
           ("GPIO", "12 (G0, G1, G3, G18, G19, G21, G22, G25, G26, G32, G33, G36)"),
           ("HMI", "1 programmable button, 1 programmable RGB LED (SK6812)"),
           ("Peripherals", "ADC, DAC, touch, SPI, UART, I2C, I2S, IR, PCNT, LED PWM"),
           ("Operating temperature", "0 to 60 C"), ("Product size", "24.0 x 18.0 x 4.6 mm")],
    size=(18.0, 24.0, 4.6), slug="Stamp-Pico",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "DAC", "Wi-Fi", "Bluetooth"],
    pads=PICO_PADS,
    tops=[("antenna", 8.0, 9.0, 2.4, 0.0, 8.0, "steel"), ("chip", 7.0, 7.0, 1.0, 0.0, 0.0, "ic"),
          ("led", 2.4, 2.4, 1.2, -5.0, -4.1, "white"), ("btn", 2.4, 2.4, 1.6, -5.0, 2.5, "steel")],
    parts=[("antenna", "3D antenna shield", "The metal shield at the top end of the board, over the antenna and the module."),
           ("chip", "ESP32-PICO-D4", "The chip inside the module that runs the program and the radio."),
           ("led", "RGB LED (SK6812)", "The programmable RGB LED on the board."),
           ("btn", "Button", "The programmable button on the board.")],
    gotchas=["The docs say Stamp-Pico has no download circuit. Flash it through a USB-TTL adapter: wire its TX and RX to G1 and G3 and hold G0 low at reset.",
             "G36 is input only. It cannot drive an output, so do not use it for a LED or a relay.",
             "G0 is a boot pin. A load that pulls it low at reset keeps the chip from starting normally.",
             "The 5 V pads come straight from the board supply and are not regulated. Do not feed 5 V into a 3.3 V pin."],
    code_title="Scan the I2C bus on G21 and G22", sketch_name="stamp_pico_scan",
    sketch_text=STAMP_SCAN,
    image="https://static-cdn.m5stack.com/resource/docs/products/core/stamp_pico/stamp_pico_12.webp",
    image_label="M5Stack docs: Stamp-Pico PinMap picture (stamp_pico_12.webp)",
    notes="Overall size 18 x 24 x 4.6 mm is exact, from the docs (Product Size 24.0 x 18.0 x 4.6 mm, long side along Y). Pad rows are placed by eye from the docs' top-view PinMap at 2.54 mm pitch; the four bottom pads are matched to their labels in left-to-right order. The antenna shield, chip, LED and button are simple boxes placed by eye.")


# ------------------------------------------------------------------ Unit RS485 (12 V on the terminal, UART on Grove)
RS485_PINS = [
    gnd(),
    pin("5V", "5V", "power", "5 V on the Grove (red wire). The unit makes this +5 V itself from its 12 V input (schematic: this net is the buck converter output). Do not feed 5 V into it.", ["red wire"], volts=5.0),
    pin("UART_RX", "UART_RX", "uart", "Yellow wire. The unit's data out: its RS485 receiver output goes here (docs name it UART_RX). Connect it to the host's receive pin.", ["yellow wire"]),
    pin("UART_TX", "UART_TX", "uart", "White wire. The unit's data in (docs name it UART_TX). The host's transmit pin goes here.", ["white wire"]),
    pin("12V_PLUS", "12V+", "power", "12 V input on the terminal block. The unit needs 12 V here; the docs say 'Input DC 12V'.", ["terminal"], accepts=[12.0, 12.0]),
    pin("12V_MINUS", "12V-", "gnd", "12 V return on the terminal block.", ["terminal"]),
    pin("RS485_A", "A", "io", "RS485 A line on the terminal block (differential, non-inverting side as the docs label it).", ["terminal"]),
    pin("RS485_B", "B", "io", "RS485 B line on the terminal block (differential, inverting side as the docs label it).", ["terminal"]),
]

port_pads = []
RS485_TOPS = [("chip", 6.0, 6.0, 1.2, -4.0, 0.0, "ic"), ("term", 12.0, 8.0, 6.0, -6.0, 0.0, "white")]


def make_unit(cid, name, category, summary, interfaces, specs, size, slug, pins, tops, parts, gotchas, code_title,
              sketch_name, sketch_text, wiring, fqbn="arduino:avr:uno", libraries=(), notes_extra=""):
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "unit/" + slug,
                 "PinMap table, specifications and Product Size, all read from this page")
    lines = []
    for tid, w, d, h, x, y, m in tops:
        lines.append(f'kit.box("{tid}", {w}, {d}, {h}, {x}, {y}, H, P["{m}"], 0.1)')
        lines.append(f'kit.part_anchor("{tid}", {x}, {y}, H + {h})')
    pids = [p["id"] for p in pins]
    build = f'''"""{name}. Units: mm, Z up.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove housing, the terminal block and the parts on top are placed by eye: approximate.
Pin order on the Grove connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
{chr(10).join(lines)}
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = {pids!r}
for i, pid in enumerate(PINS[:4]):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
for i, pid in enumerate(PINS[4:]):
    x = -6.0 + 4.0 * i
    kit.cyl("term%d" % i, 0.4, 3.0, x, -D / 2 - 1.5, 3.0, P["gold"], 12, axis="Y")
    kit.pin_anchor(pid, x, -D / 2 - 3.0, 3.0)
kit.export()
'''
    notes = ("Overall size is exact, from the docs Product Size. The Grove connector pins follow the docs PinMap. "
             "The terminal block and the power input were read from the docs' schematic: 12 V in, +5 V from the buck converter. "
             "The case, the Grove housing and the parts on top are placed by eye and are approximate. " + notes_extra).strip()
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts] +
                      [dict(id="connector", name="Grove connector (HY2.0-4P)", text="The 4-wire cable socket. PORT.C.")],
                gotchas=gotchas, model_notes=notes, sources=[docs_src],
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libraries)), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch_text)


make_unit(
    "m5-unit-rs485", "M5Stack Unit RS485", "module",
    "A TTL-to-RS485 converter on a Grove cable, built around an SP485EEN transceiver. Needs 12 V on its own terminal.",
    ["UART", "RS485"],
    [("Transceiver", "SP485EEN (built-in)"), ("Power input", "DC 12 V on the terminal block"),
     ("Grove side", "UART_RX (yellow), UART_TX (white), 5 V out (red), GND (black)"),
     ("Connector", "HY2.0-4P (Grove), PORT.C, plus HT3.96 4-pin terminal"), ("Product size", "32.0 x 24.0 x 10.2 mm")],
    (32.0, 24.0, 10.2), "Unit_RS485",
    pins=RS485_PINS, tops=RS485_TOPS,
    parts=[("chip", "SP485EEN transceiver", "The RS485 chip. It turns the TTL UART lines into the A and B pair."),
           ("term", "Terminal block", "The 4-pin HT3.96 terminal: RS485 B, RS485 A, 12 V+ and 12 V-.")],
    gotchas=["The unit needs 12 V on its terminal block. The Grove red wire is the unit's own +5 V output, not an input. Feeding the host's 5 V into it can damage the unit.",
             "Share the ground between the host and the RS485 bus. A bus with no common ground gives random errors.",
             "The docs give no baud rate for this unit. Match the rate of every device on the bus.",
             "The bus needs a termination resistor at each end of a long run. The docs do not describe one, so add it yourself if you need it."],
    code_title="Bridge RS485 bytes to the Serial Monitor", sketch_name="rs485_bridge",
    sketch_text=sk(RS485_UNO, ""),
    wiring=[{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "UART_RX", "to": f"{UNO}:D10"},
            {"pin": "UART_TX", "to": f"{UNO}:D11"}],
    libraries=(),
    notes_extra="The power question: the docs schematic shows a buck converter (AOZ1282CI) from +12 V to the +5 V net that feeds the transceiver and the Grove 5 V pin, so the Grove 5 V is an output.")

make_unit(
    "m5-unit-joystick", "M5Stack Unit Joystick", "module",
    "A two-axis analog joystick with a push button, read over I2C at address 0x52. Gives X and Y as 0 to 255 bytes.",
    ["I2C"],
    [("Protocol", "I2C, address 0x52"), ("X and Y output", "0 to 255"), ("Z (button) output", "0 or 1"),
     ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "48 x 24 x 32 mm")],
    (48.0, 24.0, 32.0), "Unit_Joystick",
    pins=[gnd(), v5(), sda(), scl()],
    tops=[("stick", 12.0, 12.0, 10.0, 0.0, 0.0, "steel"), ("cap", 9.0, 9.0, 3.0, 0.0, 0.0, "plastic")],
    parts=[("stick", "Joystick base", "The two-axis potentiometer block with the stick on top."),
           ("cap", "Stick cap", "The cap you push.")],
    gotchas=["The docs give X and Y as 0 to 255 and the button as 0 or 1. They do not say where the centre is: move the stick and check the printed centre value before you use it.",
             "The unit is I2C. Do not put another device at 0x52 on the same bus.",
             "Use it on a 5 V bus as the docs give 5 V on the red wire."],
    code_title="Read X, Y and the button", sketch_name="joystick_read",
    sketch_text=sk(JOY_UNO, "Reads Unit Joystick X, Y and button over I2C."),
    wiring=uno_wires([("SDA", "SDA"), ("SCL", "SCL")]),
    notes_extra="The stick is drawn as a simple cylinder placed by eye.")


# ================================================================== HATs (Hat-Bus, 3.3 V I2C or GPIO)
hat(cid="m5-hat-env-ii", name="M5Stack Hat ENV-II", category="sensor",
    summary="A Hat for the StickC series with an SHT30 (temperature, humidity), a BMP280 (pressure) and a BMM150 (compass).",
    interfaces=["I2C"],
    specs=[("Sensors", "SHT30 (0x44), BMP280 (0x76), BMM150 (0x10)"), ("Interface", "I2C on the Hat-Bus"),
           ("Product size", "15.0 x 24.0 x 14.0 mm")],
    size=(15.0, 24.0, 14.0), slug="Hat_ENV-II", bus=BUS_ENV,
    tops=[("sensor", 8.0, 8.0, 3.0, 0.0, 4.0, "white"), ("mag", 6.0, 6.0, 2.0, 0.0, -6.0, "ic")],
    parts=[("sensor", "SHT30 and BMP280", "The temperature and humidity sensor, next to the pressure sensor."),
           ("mag", "BMM150 compass", "The 3-axis magnetometer.")],
    gotchas=["The three sensors share one I2C bus. The docs list three different addresses, so they do not clash.",
             "Keep magnets and speaker magnets away from the BMM150 compass, or its heading will be wrong.",
             "The Hat uses the host's 3.3 V bus. Do not feed it 5 V."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_env_ii_scan",
    sketch_text=sk(SCAN_ESP, "Scans the Hat-Bus I2C bus for ENV-II.", addr="0x10, 0x44 and 0x76"),
    wiring=esp_wires(), notes_extra="")

hat(cid="m5-hat-env-iii", name="M5Stack Hat ENV-III", category="sensor",
    summary="A Hat for the StickC series with an SHT30 (temperature, humidity) and a QMP6988 (pressure) on one I2C bus.",
    interfaces=["I2C"],
    specs=[("Sensors", "SHT30 (0x44), QMP6988 (0x70)"), ("Interface", "I2C on the Hat-Bus"),
           ("Product size", "20.0 x 24.0 x 13.7 mm")],
    size=(20.0, 24.0, 13.7), slug="Hat_ENV-III", bus=BUS_ENV,
    tops=[("sensor", 9.0, 9.0, 3.0, 0.0, 3.0, "white")],
    parts=[("sensor", "SHT30 and QMP6988", "The humidity and temperature sensor with the pressure sensor on one board.")],
    gotchas=["The docs list the sensors at 0x44 and 0x70. Check the scan before you read them, since a missing sensor shows up as no address.",
             "The Hat uses the host's 3.3 V bus. Do not feed it 5 V.",
             "The sensor reads the air around the Hat. Keep it away from the board's heat."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_env_iii_scan",
    sketch_text=sk(SCAN_ESP, "Scans the Hat-Bus I2C bus for ENV-III.", addr="0x44 and 0x70"),
    wiring=esp_wires())

hat(cid="m5-hat-tof", name="M5Stack Hat ToF", category="sensor",
    summary="A laser distance Hat with a VL53L0X time-of-flight sensor, range up to 2 m, read over I2C at 0x29.",
    interfaces=["I2C"],
    specs=[("Chip", "VL53L0X (ST time-of-flight)"), ("Address", "I2C 0x29"), ("Range", "0.3 to 2 m (120 cm normal, 200 cm long-range mode)"),
           ("Accuracy", "+-3 %"), ("Product size", "24.0 x 20.0 x 13.7 mm")],
    size=(24.0, 20.0, 13.7), slug="Hat_ToF", bus=BUS_ENV,
    tops=[("chip", 6.0, 6.0, 1.5, -4.0, 0.0, "ic"), ("window", 8.0, 4.0, 1.0, 5.0, 2.0, "plastic")],
    parts=[("chip", "VL53L0X", "The ranging chip."),
           ("window", "Laser window", "The window the laser and the receiver look through.")],
    gotchas=["Normal range is up to 120 cm. The docs say 200 cm needs the long-range mode, and dark surroundings with no infrared interference.",
             "The sensor is an I2C device at 0x29 (docs). The scan finds it only when it is powered from the 3.3 V bus.",
             "Keep the window clean. Dust or a fingerprint reduces the range."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_tof_scan",
    sketch_text=sk(SCAN_ESP, "Scans the Hat-Bus I2C bus for ToF.", addr="0x29"),
    wiring=esp_wires())

hat(cid="m5-hat-ncir", name="M5Stack Hat NCIR", category="sensor",
    summary="A non-contact infrared temperature Hat built around an MLX90614, read over I2C at 0x5A.",
    interfaces=["I2C"],
    specs=[("Sensor", "MLX90614 infrared thermometer"), ("Address", "I2C 0x5A"), ("Product size", "24.9 x 24.0 x 13.7 mm")],
    size=(24.9, 24.0, 13.7), slug="Hat_NCIR", bus=BUS_ENV,
    tops=[("chip", 6.0, 6.0, 1.5, -6.0, 0.0, "ic"), ("lens", 7.0, 7.0, 3.0, 4.0, 0.0, "plastic")],
    parts=[("chip", "MLX90614 sensor", "The infrared thermometer chip."),
           ("lens", "Infrared lens", "The lens that gathers the infrared from the target.")],
    gotchas=["It measures the surface in front of the lens, not the air. Point it at the target and wait a few seconds for it to settle.",
             "Shiny or reflective surfaces read low. Use a dark surface for a check.",
             "The Hat uses the 3.3 V bus. Do not feed 5 V."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_ncir_scan",
    sketch_text=sk(SCAN_ESP, "Scans the Hat-Bus I2C bus for NCIR.", addr="0x5A"),
    wiring=esp_wires())

hat(cid="m5-hat-heart", name="M5Stack Hat Heart", category="sensor",
    summary="A pulse oximeter and heart-rate Hat with a MAX30102 optical sensor, read over I2C at 0x57.",
    interfaces=["I2C", "GPIO"],
    specs=[("Sensor", "MAX30102"), ("Address", "I2C 0x57"), ("Interrupt", "INT output on the Hat-Bus"),
           ("Product size", "24.9 x 24.0 x 13.7 mm")],
    size=(24.9, 24.0, 13.7), slug="Hat_Heart", bus=["NC", "3V3", "NC", "SDA", "INT", "SCL", "NC", "GND"],
    tops=[("glass", 10.0, 9.0, 1.0, 0.0, 6.0, "crystal"), ("chip", 6.0, 6.0, 1.5, 0.0, -2.0, "ic")],
    parts=[("glass", "Protective glass", "The glass over the optical sensor. Press your finger on it, not on the edge."),
           ("chip", "MAX30102", "The optical sensor and its driver.")],
    gotchas=["The sensor reads through the finger on the glass. Keep the finger still: motion adds noise.",
             "The Hat uses the 3.3 V bus. Do not feed 5 V.",
             "The docs name the interrupt pin INT. The sketch does not use it."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_heart_scan",
    sketch_text=sk(SCAN_ESP, "Scans the Hat-Bus I2C bus for Heart.", addr="0x57"),
    wiring=esp_wires())

hat(cid="m5-hat-pir", name="M5Stack Hat PIR", category="sensor",
    summary="A passive infrared motion Hat with a single digital OUT line on the Hat-Bus, detecting out to 5 m.",
    interfaces=["GPIO"],
    specs=[("Sensor", "passive pyroelectric infrared detector"), ("Detection distance", "500 cm"),
           ("Static current", "below 60 uA"), ("Output", "OUT on the Hat-Bus, digital"), ("Product size", "24.0 x 25.0 x 20.0 mm")],
    size=(24.0, 25.0, 20.0), slug="Hat_PIR", bus=["NC", "3V3", "NC", "NC", "OUT", "NC", "NC", "GND"],
    tops=[("dome", 14.0, 14.0, 9.0, 0.0, 2.0, "white"), ("pyro", 6.0, 6.0, 1.5, 0.0, 0.0, "ic")],
    parts=[("dome", "Fresnel lens dome", "The plastic dome that splits the view into zones."),
           ("pyro", "Pyroelectric sensor", "The infrared sensor under the dome.")],
    gotchas=["The docs give a 2 second delay after each detection. Do not expect a fast response.",
             "The docs do not state which level means motion. Compare the reading with a known movement before you rely on it.",
             "Warm air moving over the sensor can trigger it. Keep it away from heaters and fans."],
    code_title="Print the OUT line changes", sketch_name="hat_pir_out",
    sketch_text=PIR_ESP,
    wiring=esp_wires([{"pin": "OUT", "to": f"{ESP}:J2_15"}], i2c=False),
    notes_extra="Pin positions are placed by the docs' front-view order. The lens shape is placed by eye.")

hat(cid="m5-hat-joystick", name="M5Stack Hat Joystick", category="module",
    summary="A joystick Hat for the StickC series. An STM32 reads the stick and reports X, Y and a button over I2C at 0x38.",
    interfaces=["I2C"],
    specs=[("Protocol", "I2C, address 0x38"), ("Controller", "STM32F030F4"), ("Product size", "34.9 x 24.0 x 16.7 mm")],
    size=(34.9, 24.0, 16.7), slug="Hat_Joystick", bus=BUS_ENV,
    tops=[("stm", 7.0, 7.0, 1.5, -8.0, 0.0, "ic"), ("stick", 6.0, 6.0, 8.0, 6.0, 0.0, "steel")],
    parts=[("stm", "STM32F030F4", "The microcontroller that reads the stick and talks I2C."),
           ("stick", "Joystick", "The stick you move. It sits under the cap.")],
    gotchas=["The docs give the address 0x38 but not the data format. Scan first; do not guess the registers.",
             "The Hat uses the 3.3 V bus. Do not feed 5 V."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_joystick_scan",
    sketch_text=sk(SCAN_ESP, "Scans the Hat-Bus I2C bus for the Joystick Hat.", addr="0x38"),
    wiring=esp_wires())

hat(cid="m5-hat-mini-joyc", name="M5Stack Hat Mini JoyC", category="module",
    summary="A joystick base for StickC with an XY stick and a centre button, on the Hat-Bus with an I2C port at 0x54.",
    interfaces=["I2C"],
    specs=[("Protocol", "I2C, address 0x54"), ("Stick", "XY joystick, 23 degrees max each way"),
           ("Resistance", "10 kOhm"), ("Battery", "200 mAh (docs)"), ("Product size", "81.1 x 36.0 x 24.0 mm")],
    size=(81.1, 36.0, 24.0), slug="Hat_Mini_JoyC",
    bus=["NC", "3V3", "BAT", "SDA", "NC", "SCL", "5V", "GND"],
    tops=[("stick", 10.0, 10.0, 8.0, -20.0, 0.0, "steel"), ("pcb2", 30.0, 26.0, 1.0, 16.0, 0.0, "pcb")],
    parts=[("stick", "XY joystick", "The joystick and its centre button."),
           ("pcb2", "Mini JoyC board", "The board with the I2C interface and the battery.")],
    gotchas=["The docs give the power supply as 3.3 V and the address as 0x54. The scan confirms the address; it does not give the stick's register map.",
             "The BAT and 5V pins are on the Hat-Bus, but the docs do not give how they are used: this part's example wires only 3V3, GND, SDA and SCL.",
             "The stick is a potentiometer pair. Its centre value is not zero: measure it before you use it as a centred input."],
    code_title="Scan the Hat-Bus I2C addresses", sketch_name="hat_mini_joyc_scan",
    sketch_text=sk(SCAN_ESP, "Scans the Hat-Bus I2C bus for the Mini JoyC.", addr="0x54"),
    wiring=esp_wires(),
    notes_extra="The pin row follows the docs' front-view order; the stick and the board are simple boxes placed by eye.")
