"""Batch: M5Stack controllers and more Units, round 6, group m5stack2.

Every pin name, pin colour, I2C address, specification and overall size below was copied from the product's page on
docs.m5stack.com (PinMap table, specifications table and Product Size line), downloaded and read.
Controller pad positions come from the PinMap picture on the same page (top view), read by eye at 2.54 mm pitch
(Stamp-S3 at 1.27 mm). Only the overall size is exact. The shell, the Grove socket, the chips and the buttons are
placed by eye and are approximate.
Grove cable colours follow the docs PinMap: black GND, red 5V; yellow and white are the two signal lines.
"""
from common import S, pin, part, emit

DOCS = "https://docs.m5stack.com/en/"
UNO = "arduino-uno-r3"
ESP = "esp32:esp32"


# ------------------------------------------------------------------ Grove pins shared by units
def gnd():
    return pin("GND", "GND", "gnd", "Ground. The black wire of the Grove cable. Connect it to your board's ground.", ["black wire"])


def v5():
    return pin("5V", "5V", "power", "5 V supply in (red wire). The docs give 5 V, so supply 5 V.",
               ["red wire"], accepts=[5.0, 5.0])


def sda():
    return pin("SDA", "SDA", "io", "I2C data (yellow wire). Connect it to your board's SDA.", ["yellow wire"], drives_v=0)


def scl():
    return pin("SCL", "SCL", "sig_in", "I2C clock (white wire). Connect it to your board's SCL.", ["white wire"])


def nc(colour):
    return pin("NC", "NC", "nc", "Not connected in the M5 pin map. Leave it unwired.", [colour])


def wires(pairs):
    return [{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "5V", "to": f"{UNO}:5V"}] + \
           [{"pin": a, "to": f"{UNO}:{b}"} for a, b in pairs]


I2C_WIRES = [("SDA", "SDA"), ("SCL", "SCL")]


# ------------------------------------------------------------------ sketches (Uno unless noted)
SCAN = """// @TITLE@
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
  if (found == 0) {
    Serial.println("Nothing found. Check 5V, GND, SDA and SCL.");
  }
  Serial.println("---");
  delay(3000);
}
"""

DIN = """// @TITLE@
// Reads the unit's digital output on D2 and prints HIGH or LOW.
// Wiring: @WIRE@
const int SIG = 2;

void setup() {
  pinMode(SIG, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SIG) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
"""

AIN = """// @TITLE@
// Reads the unit's analog output on A0 and prints the raw value.
// On an Uno, analogRead() gives 0 to 1023 for 0 to 5 V.
// Wiring: @WIRE@
const int SIG = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(SIG));
  delay(200);
}
"""

PWM = """// @TITLE@
// Ramps the unit's light-control input on D9 up and down with PWM.
// Wiring: @WIRE@
const int CTL = 9;

void setup() {
  pinMode(CTL, OUTPUT);
}

void loop() {
  for (int v = 0; v <= 255; v++) { analogWrite(CTL, v); delay(10); }
  for (int v = 255; v >= 0; v--) { analogWrite(CTL, v); delay(10); }
}
"""

GPS = """// @TITLE@
// Copies the GPS unit's text output (NMEA sentences) to the Serial Monitor.
// Uses SoftwareSerial, which comes with the AVR core. The docs give 9600 baud as the default.
// Wiring: @WIRE@
// If no text appears, swap the two wires: the docs label them UART_RX and UART_TX.
#include <SoftwareSerial.h>
SoftwareSerial gps(2, 3);  // receives on D2, sends on D3

void setup() {
  Serial.begin(9600);
  gps.begin(9600);
  Serial.println("Waiting for GPS sentences...");
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}
"""

LASER_TX = """// @TITLE@
// Turns the laser transmitter on and off once a second.
// Safety: do not point the beam at people or at anyone's eyes, and never look into it.
// Wiring: @WIRE@
const int DIN_PIN = 3;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
}

void loop() {
  digitalWrite(DIN_PIN, HIGH);
  delay(1000);
  digitalWrite(DIN_PIN, LOW);
  delay(1000);
}
"""

IR_RX = """// @TITLE@
// Reads the IR receiver's output on D2 and prints each change.
// The unit demodulates a 38 kHz carrier in hardware, so the output is a plain level, not a 38 kHz signal.
// Wiring: @WIRE@
const int RX = 2;
int last = -1;

void setup() {
  pinMode(RX, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(RX);
  if (now != last) {
    Serial.println(now == HIGH ? "level HIGH" : "level LOW");
    last = now;
  }
}
"""


def sk(tpl, title, wire_text, addr=None):
    s = tpl.replace("@TITLE@", title).replace("@WIRE@", wire_text)
    if addr is not None:
        s = s.replace("@ADDR@", addr)
    return s


# ------------------------------------------------------------------ Grove-unit geometry
def build_unit(title, W, D, H, pids, tops):
    lines = []
    for pid, w, d, h, x, y, m in tops:
        lines.append(f'kit.box("{pid}", {w}, {d}, {h}, {x}, {y}, H, P["{m}"], 0.1)')
        lines.append(f'kit.part_anchor("{pid}", {x}, {y}, H + {h})')
    top_text = "\n".join(lines)
    return f'''"""{title}. Units: mm, Z up.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove connector housing and the parts on top are placed by eye: approximate.
Pin order on the connector follows the docs PinMap (black, red, yellow, white)."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
{top_text}
kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
PINS = {list(pids)!r}
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
'''


def camera(W, D):
    m = max(W, D)
    return [round(m * 0.8 + 8, 1), round(m * 1.5, 1), 34]


def part_conn(port="PORT.A"):
    return part("connector", "Grove connector (HY2.0-4P)", f"The 4-wire cable socket. On the {port} port.")


EXTRA_SRC = {"m5-gps": S("M5Stack Unit GPS schematic", "https://static-cdn.m5stack.com/resource/docs/products/unit/gps/gps_sch_01.webp",
                          "the socket RX pin is wired to the module TXD1 (data out), TX to RXD1")}


def unit(*, cid, name, category, summary, interfaces, specs, size, slug, pins, tops, parts, gotchas,
         code_title, sketch_name, sketch_text, wiring_pairs, notes_extra="", libraries=()):
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "unit/Unit_" + slug,
                 "pin map (PinMap table), specifications and Product Size, all read from this page")
    notes = ("Overall size is exact, from the docs Product Size. The case is a plain box; the Grove housing and the parts "
             "on top are placed by eye and are approximate. " + notes_extra).strip()
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins, parts=parts, gotchas=gotchas, model_notes=notes,
                sources=[docs_src] + ([EXTRA_SRC[cid]] if cid in EXTRA_SRC else []),
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=list(libraries)),
                wiring=wires(wiring_pairs))
    emit(cid, build_unit(name, W, D, H, [p["id"] for p in pins], tops), data, sketch_name, sketch_text)


def i2c_unit(*, cid, name, category, summary, specs, addr, size, slug, tops, parts, gotchas, code_title, sketch_name,
             notes_extra=""):
    pins = [gnd(), v5(), sda(), scl()]
    sketch_text = sk(SCAN, code_title, "SDA -> SDA, SCL -> SCL", addr=addr)
    unit(cid=cid, name=name, category=category, summary=summary, interfaces=["I2C"], specs=specs, size=size,
         slug=slug, pins=pins, tops=tops, parts=[part(*p) for p in parts] + [part_conn()],
         gotchas=gotchas, code_title=code_title, sketch_name=sketch_name, sketch_text=sketch_text,
         wiring_pairs=I2C_WIRES, notes_extra=notes_extra)


def port_unit(*, cid, name, category, summary, specs, size, slug, yellow, white, tops, parts, gotchas,
              code_title, sketch_name, template, wire_text, wiring_pairs, interfaces=("digital",), port="PORT.B",
              notes_extra="", libraries=()):
    pins = [gnd(), v5(), yellow, white]
    sketch_text = sk(template, code_title, wire_text)
    unit(cid=cid, name=name, category=category, summary=summary, interfaces=interfaces, specs=specs, size=size,
         slug=slug, pins=pins, tops=tops, parts=[part(*p) for p in parts] + [part_conn(port)], gotchas=gotchas,
         code_title=code_title, sketch_name=sketch_name, sketch_text=sketch_text, wiring_pairs=wiring_pairs,
         notes_extra=notes_extra, libraries=libraries)


def sig_in(pid, label, text, colour):
    return pin(pid, label, "sig_in", text, [colour])


def sig_out(pid, label, text, colour):
    return pin(pid, label, "sig_out", text, [colour])


# ================================================================== controllers (top view PinMap)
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
               sketch_name, sketch_text, image, image_label, notes, libraries=(), extra_lines=""):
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
The shell, chips and buttons are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
PCB_T = 1.2
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
{chr(10).join(top_lines)}
{extra_lines}{chr(10).join(pad_lines)}
kit.export()
'''
    data = dict(name=name, category="board", summary=summary, interfaces=list(interfaces), camera=camera(W, D),
                specs=[list(s) for s in specs], pins=pins, parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas, model_notes=notes, sources=[docs_src, img_src],
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libraries)),
                max_input_v=3.3, logic_v=3.3)
    emit(cid, build_py, data, sketch_name, sketch_text)


ATOM_LEFT = [
    pw("P3V3", "3V3", -9.0, 5.08, 3.3, "3.3 V from the board's regulator. Top of the left column."),
    gpio("G22", -9.0, 2.54, "GPIO 22 on the left column."),
    gpio("G19", -9.0, 0.0, "GPIO 19 on the left column. The docs' top-view picture labels it MOSI."),
    gpio("G23", -9.0, -2.54, "GPIO 23 on the left column. The docs' top-view picture labels it CLK."),
    gpio("G33", -9.0, -5.08, "GPIO 33 on the left column. The docs' top-view picture labels it ADC."),
]
ATOM_RIGHT = [
    gpio("G21", 9.0, 2.54, "GPIO 21 on the right column."),
    gpio("G25", 9.0, 0.0, "GPIO 25 on the right column. The docs' top-view picture labels it DAC."),
    pw("P5V", "5V", 9.0, -2.54, 5.0, "5 V on the right column, from the USB supply. Do not feed it from another 5 V source at the same time as USB."),
    gnd_pad("GND_R", 9.0, -5.08),
]
ATOM_GROVE = [
    gnd_pad("GND_G", -3.0, -10.2, "Ground on the HY2.0-4P Grove socket (black wire)."),
    pw("P5V_G", "5V", -1.0, -10.2, 5.0, "5 V on the HY2.0-4P Grove socket (red wire)."),
    gpio("G26", 1.0, -10.2, "GPIO 26 on the Grove socket (yellow wire). The docs' picture labels it DAC."),
    gpio("G32", 3.0, -10.2, "GPIO 32 on the Grove socket (white wire). The docs' picture labels it ADC."),
]
ATOM_TOPS = [
    ("shell", 16.0, 16.0, 6.0, 0.0, 0.0, "white"),
    ("grove", 8.0, 4.0, 3.5, 0.0, -10.2, "white"),
]
ATOM_PARTS = [
    ("shell", "Plastic shell", "The plastic case that covers the board. Its top is the side with the button and the LED."),
    ("grove", "Grove socket (HY2.0-4P)", "The 4-pin socket for Grove units. It sits on the bottom edge of the board."),
]
ATOM_IMG = "https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/673/C008_PinMap_01.jpg"

controller(
    cid="m5-atom-lite", name="M5Stack ATOM Lite", fqbn="esp32:esp32:m5stack_atom",
    summary="A 24 x 24 mm ESP32 board with a Wi-Fi module, an RGB LED, a button and a Grove socket, for small projects.",
    specs=[("SoC", "ESP32-PICO-D4, dual-core Xtensa LX6, up to 240 MHz"), ("Flash", "4 MB"),
           ("Wi-Fi", "2.4 GHz"), ("Input voltage", "5 V at 500 mA"),
           ("Host interface", "USB Type-C, GROVE (I2C, GPIO, UART)"),
           ("RGB LED", "SK6812 3535 x 1 (on G27)"), ("Button", "1, on G39"), ("IR", "IR transmitter (on G12)"),
           ("Product size", "24.0 x 24.0 x 9.5 mm")],
    size=(24.0, 24.0, 9.5), slug="Atom-Lite", interfaces=["GPIO", "I2C", "UART", "ADC", "DAC", "Wi-Fi", "Bluetooth LE", "USB"],
    pads=ATOM_LEFT + ATOM_RIGHT + ATOM_GROVE,
    tops=ATOM_TOPS, parts=ATOM_PARTS,
    gotchas=["G39 is the button and G27 drives the RGB LED. Those pins are taken by the board, so do not reuse them for other jobs.",
             "The Grove pins G26 and G32 are on the bottom edge. They can be plain GPIO when no Grove unit is attached.",
             "The board is 3.3 V logic. The 5 V pins come from USB, and a 5 V signal on a GPIO can damage the chip.",
             "The docs give 5 V at 500 mA as the input. Power it from USB; do not draw more than the USB port supplies."],
    code_title="Read the button on G39", sketch_name="atom_lite_button",
    sketch_text="""// Prints the button state on the Serial Monitor.
// Board: M5Stack ATOM Lite (esp32:esp32:m5stack_atom). The button is on G39 (docs).
const int BUTTON = 39;

void setup() {
  pinMode(BUTTON, INPUT);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
""",
    image=ATOM_IMG, image_label="M5Stack docs: ATOM Lite PinMap picture",
    notes="Overall size 24 x 24 x 9.5 mm is exact, from the docs. Pad rows are placed by eye from the docs' top-view PinMap at 2.54 mm pitch. The case, the button and the LED are simple shapes placed by eye.")


def atom_pads(extra=None):
    return ATOM_LEFT + ATOM_RIGHT + ATOM_GROVE


ATOM_SCAN_SKETCH = """// Scans the I2C bus on the built-in IMU pins and prints each address that answers.
// Board: M5Stack ATOM Matrix (esp32:esp32:m5stack_atom). Docs PinMap: SDA on G25, SCL on G21.
// The MPU6886 IMU normally sits at 0x68 (the AtomS3 docs give this address).
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(25, 21);  // SDA, SCL
  delay(500);
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found.");
  Serial.println("---");
  delay(3000);
}
"""

MATRIX_LINES = """# 5 x 5 LED matrix: a dark panel on top of the shell with 25 lit cells (cell pitch by eye)
kit.box("matrix_panel", 14.4, 14.4, 0.3, 0.0, 0.0, PCB_T + 6.0, P["ic"], 0.05)
for _i in range(5):
    for _j in range(5):
        kit.box("matrix_cell", 1.8, 1.8, 0.2, (_i - 2) * 2.7, (_j - 2) * 2.7, PCB_T + 6.3, P["silk"], 0.05)
kit.part_anchor("matrix", 0.0, 0.0, PCB_T + 6.5)
"""

controller(
    cid="m5-atom-matrix", name="M5Stack ATOM Matrix", fqbn="esp32:esp32:m5stack_atom",
    summary="An ATOM with a 5 x 5 RGB LED matrix on top, a built-in MPU6886 motion sensor and an IR transmitter.",
    specs=[("SoC", "ESP32-PICO-D4, dual-core Xtensa LX6, up to 240 MHz"), ("Flash", "4 MB"),
           ("Wi-Fi", "2.4 GHz"), ("Input voltage", "5 V at 500 mA"),
           ("Host interface", "USB Type-C, GROVE (I2C, GPIO, UART)"),
           ("LED matrix", "WS2812C 2020 x 25 (on G27)"), ("IMU", "MPU6886 (I2C on G25 and G21)"),
           ("Button", "1, on G39"), ("IR", "IR transmitter (on G12)"),
           ("Product size", "24.0 x 24.0 x 13.8 mm")],
    size=(24.0, 24.0, 13.8), slug="Atom-Matrix", interfaces=["GPIO", "I2C", "UART", "ADC", "DAC", "Wi-Fi", "Bluetooth LE", "USB"],
    pads=atom_pads(), tops=ATOM_TOPS, extra_lines=MATRIX_LINES + "\n",
    parts=ATOM_PARTS + [("matrix", "5 x 5 RGB LED matrix", "Twenty-five WS2812C-2020 RGB LEDs under the top panel, on one data pin (G27, docs). Drawn as a dark panel with 25 lit cells; the cell pitch is by eye.")],
    gotchas=["The LED matrix is on G27. The docs warn that high brightness heats the acrylic panel: their library maps brightness to 0 to 100, and FastLED's recommended value is 20.",
             "The IMU's I2C pins are G25 (SDA) and G21 (SCL). The Grove socket uses G26 and G32 on its own, so the IMU and the Grove bus are separate.",
             "G39 is the button. It sits under the LED panel, so it is not a separate pad.",
             "The board is 3.3 V logic. The 5 V pins come from USB."],
    code_title="Scan the I2C bus on the IMU pins", sketch_name="atom_matrix_imu_scan",
    sketch_text=ATOM_SCAN_SKETCH,
    image="https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/674/C008-B_PinMap_01.jpg",
    image_label="M5Stack docs: ATOM Matrix PinMap picture",
    notes="Overall size 24 x 24 x 13.8 mm is exact, from the docs. Pad rows are placed by eye from the docs' top-view PinMap at 2.54 mm pitch. The shell and the matrix are simple shapes placed by eye.")

# ATOM AtomS3 family: left 3V3, G5-G8; right G39, G38, 5V, GND; bottom GND, 5V, G2, G1 (docs PinMap)
S3_LEFT = [
    pw("P3V3", "3V3", -9.0, 5.08, 3.3, "3.3 V from the board's regulator. Top of the left column."),
    gpio("G5", -9.0, 2.54, "GPIO 5 on the left column. The docs' picture labels it ADC and touch."),
    gpio("G6", -9.0, 0.0, "GPIO 6 on the left column. The docs' picture labels it ADC and touch."),
    gpio("G7", -9.0, -2.54, "GPIO 7 on the left column. The docs' picture labels it ADC and touch."),
    gpio("G8", -9.0, -5.08, "GPIO 8 on the left column. The docs' picture labels it ADC and touch."),
]
S3_RIGHT = [
    gpio("G39", 9.0, 2.54, "GPIO 39 on the right column. On AtomS3 the docs' picture labels it I2C SCL for the IMU."),
    gpio("G38", 9.0, 0.0, "GPIO 38 on the right column. On AtomS3 the docs' picture labels it I2C SDA for the IMU."),
    pw("P5V", "5V", 9.0, -2.54, 5.0, "5 V on the right column, from the USB supply."),
    gnd_pad("GND_R", 9.0, -5.08),
]
S3_BOTTOM = [
    gnd_pad("GND_G", -3.0, -10.2, "Ground on the bottom row."),
    pw("P5V_G", "5V", -1.0, -10.2, 5.0, "5 V on the bottom row."),
    gpio("G2", 1.0, -10.2, "GPIO 2 on the bottom row."),
    gpio("G1", 3.0, -10.2, "GPIO 1 on the bottom row."),
]
S3_SCAN = """// Scans the I2C bus on the IMU pins (AtomS3 docs: SDA on G38, SCL on G39).
// Board: M5Stack AtomS3 (esp32:esp32:m5stack_atoms3). The MPU6886 IMU is at 0x68 per the docs.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(38, 39);  // SDA, SCL
  delay(500);
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found.");
  Serial.println("---");
  delay(3000);
}
"""

controller(
    cid="m5-atoms3", name="M5Stack AtomS3", fqbn="esp32:esp32:m5stack_atoms3",
    summary="A 24 x 24 mm ESP32-S3 board with a 0.85 inch colour screen, an MPU6886 motion sensor, a button and a Grove socket.",
    specs=[("SoC", "ESP32-S3FN8, dual-core Xtensa LX7, 240 MHz"), ("Flash", "8 MB"),
           ("Wi-Fi", "2.4 GHz"), ("Input voltage", "5 V via USB Type-C"),
           ("Host interface", "USB Type-C, HY2.0-4P (I2C, GPIO)"),
           ("Screen", "0.85 inch, 128 x 128 colour LCD (docs picture)"),
           ("IMU", "MPU6886 at 0x68 (I2C on G38 SDA and G39 SCL)"),
           ("Button", "1, on G41"), ("IR", "IR transmitter (on G4)"),
           ("Operating temperature", "0 to 40 C (docs)"), ("Product size", "24.0 x 24.0 x 12.9 mm")],
    size=(24.0, 24.0, 12.9), slug="AtomS3", interfaces=["GPIO", "I2C", "UART", "ADC", "Touch", "SPI", "Wi-Fi", "Bluetooth LE", "USB"],
    pads=S3_LEFT + S3_RIGHT + S3_BOTTOM, tops=ATOM_TOPS, parts=ATOM_PARTS,
    gotchas=["The docs say the I2C pins on the back share the bus with the IMU: G38 is SDA and G39 is SCL for the MPU6886.",
             "The button is on G41 and the IR transmitter on G4. Those pins are taken by the board.",
             "The 0.85 inch LCD uses G15, G16, G17, G21, G33 and G34 (docs LCD table), so do not wire them to anything else.",
             "The board is 3.3 V logic. A 5 V signal on a GPIO can damage the chip."],
    code_title="Scan the I2C bus on the IMU pins", sketch_name="atoms3_imu_scan",
    sketch_text=S3_SCAN,
    image="https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/472/C123_PinMap_01.jpg",
    image_label="M5Stack docs: AtomS3 PinMap picture",
    notes="Overall size 24 x 24 x 12.9 mm is exact, from the docs. Pad rows are placed by eye from the docs' top-view PinMap at 2.54 mm pitch. The shell and the screen are simple shapes placed by eye.")

S3L_SKETCH = """// Prints the button level on the Serial Monitor.
// Board: M5Stack AtomS3 Lite. The button is on G41 (docs PinMap).
// There is no separate Arduino entry for the Lite: esp32:esp32:m5stack_atoms3 is the nearest profile.
const int BUTTON = 41;

void setup() {
  pinMode(BUTTON, INPUT);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
"""

controller(
    cid="m5-atoms3-lite", name="M5Stack AtomS3 Lite", fqbn="esp32:esp32:m5stack_atoms3",
    summary="A 24 x 24 mm ESP32-S3 board without the screen: an RGB LED, a button, an IR transmitter and a Grove socket.",
    specs=[("SoC", "ESP32-S3FN8, dual-core Xtensa LX7, 240 MHz"), ("Flash", "8 MB"),
           ("Wi-Fi", "2.4 GHz"), ("Input voltage", "5 V via USB Type-C"),
           ("Host interface", "USB Type-C, HY2.0-4P (I2C, GPIO)"),
           ("RGB LED", "WS2812C-2020 (on G35)"), ("Button", "1, on G41"), ("IR", "IR transmitter (on G4)"),
           ("Operating temperature", "0 to 40 C (docs)"), ("Product size", "24.0 x 24.0 x 9.5 mm")],
    size=(24.0, 24.0, 9.5), slug="AtomS3-Lite", interfaces=["GPIO", "I2C", "UART", "ADC", "Touch", "Wi-Fi", "Bluetooth LE", "USB"],
    pads=S3_LEFT + S3_RIGHT + S3_BOTTOM, tops=ATOM_TOPS, parts=ATOM_PARTS,
    gotchas=["The Lite has no IMU and no screen. Its G38 and G39 pins are plain GPIO on the right column.",
             "The button is on G41 and the RGB LED on G35. Those pins are taken by the board.",
             "There is no separate Arduino board entry for this Lite in the core. The sketch uses the AtomS3 profile, so check the pin numbers with the docs if a sketch behaves differently."],
    code_title="Read the button on G41", sketch_name="atoms3_lite_button",
    sketch_text=S3L_SKETCH,
    image="https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/471/C124_PinMap_01.jpg",
    image_label="M5Stack docs: AtomS3 Lite PinMap picture",
    notes="Overall size 24 x 24 x 9.5 mm is exact, from the docs. Pad rows are placed by eye from the docs' top-view PinMap at 2.54 mm pitch. The shell is a simple box placed by eye.")


# Stamp series: pads on both long edges at 1.27 mm (Stamp-S3) or 2.54 mm (Stamp-C3) pitch, read from the top view.
def edge_pads(names, x, y0, pitch, side):
    out = []
    for i, n in enumerate(names):
        y = round(y0 - pitch * i, 2)
        if n.startswith("GND"):
            out.append(gnd_pad(n, x, y, f"Ground on the {side} edge."))
        elif n.startswith("5V"):
            out.append(pw(n, "5V", x, y, 5.0, f"5 V on the {side} edge, from the board's own 5 V to 3.3 V regulator input."))
        elif n.startswith("3V3"):
            out.append(pw(n, "3V3", x, y, 3.3, f"3.3 V from the board's regulator, on the {side} edge."))
        elif n == "EN":
            out.append(pad("EN", "EN", "ctl", "EN, the chip enable pin. The docs' picture labels it EN.", x, y))
        else:
            out.append(gpio(n, x, y, f"GPIO {n[1:]} on the {side} edge."))
    return out


S3_LEFT_NAMES = ["G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10", "GND_L", "G11", "5V_L", "G12", "G13", "G14", "G15"]
S3_RIGHT_NAMES = ["3V3", "G46", "G43", "G42", "G44", "G41", "EN", "G40", "G0", "G39", "GND_R"]

S3_PADS = edge_pads(S3_LEFT_NAMES, -8.1, 10.2, 1.27, "left") + edge_pads(S3_RIGHT_NAMES, 7.9, 2.5, 1.27, "right")
S3_PADS = [dict(p, text=p["text"] + (" The docs' picture labels it I2C SDA (default bus)." if p["id"] == "G13" else
                                     " The docs' picture labels it I2C SCL (default bus)." if p["id"] == "G15" else
                                     " The docs' picture labels it TXD (UART)." if p["id"] == "G43" else
                                     " The docs' picture labels it RXD (UART)." if p["id"] == "G44" else
                                     " Labelled JTAG in the docs picture. Avoid it if you need JTAG." if p["id"] in ("G39", "G40", "G41", "G42") else
                                     " Also the board's button (BTN) and boot pin: press it at reset to enter download mode." if p["id"] == "G0" else
                                     "")) for p in S3_PADS]

S3_PADS = [dict(p, kind="strap", text=p["text"] + " Strapping pin (ESP32-S3 datasheet): keep external loads off it during power-up.") if p["id"] in ("G0", "G3", "G46") else p for p in S3_PADS]

S3_STAMP_SCAN = """// Reads the button on G0 and prints the level.
// Board: M5Stamp S3 (esp32:esp32:m5stack_stamp_s3). G0 is the programmable button and boot pin (docs).
const int BUTTON = 0;

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
"""

controller(
    cid="m5-stamp-s3", name="M5Stamp S3", fqbn="esp32:esp32:m5stack_stamp_s3",
    summary="A 24 x 18 mm ESP32-S3 core board with 23 GPIO on both long edges, an RGB LED, a button and a USB Type-C port.",
    specs=[("SoC", "ESP32-S3FN8, dual-core Xtensa LX7, 240 MHz"), ("Flash", "8 MB"),
           ("Wi-Fi", "2.4 GHz"), ("Input voltage", "5 V"),
           ("GPIO", "23 (G0 to G15, G39 to G44 and G46)"), ("RGB LED", "WS2812B-2020 (on G21)"),
           ("Button", "1, on G0"), ("LCD port", "FPC 8-pin and 12-pin on the back (docs)"),
           ("Connection", "SMT, DIP (2.54 and 1.27 mm), fly-wire"), ("Product size", "24.0 x 18.0 x 4.7 mm")],
    size=(18.0, 24.0, 4.7), slug="Stamp-S3", interfaces=["GPIO", "I2C", "UART", "SPI", "ADC", "Touch", "Wi-Fi", "Bluetooth LE", "USB"],
    pads=S3_PADS,
    tops=[("module", 12.0, 12.0, 2.0, 0.0, 1.0, "steel"), ("usb", 9.0, 7.5, 3.0, 0.0, -9.0, "steel")],
    parts=[("module", "ESP32-S3 module shield", "The shielded RF module with the chip inside. The antenna is at the top end of the board."),
           ("usb", "USB Type-C connector", "The USB port on the bottom edge. It is used for power and programming.")],
    gotchas=["G0 is the button and also a boot pin: hold it while you connect USB to enter download mode, as the docs say.",
             "G39 to G42 are the JTAG pins in the docs picture. Do not use them as plain GPIO if you need JTAG debugging.",
             "G46 is pulled down by default (docs). Do not use it for a pull-up input.",
             "The I2C default pins are G13 (SDA) and G15 (SCL) in the docs picture. The UART pins are G43 and G44 by default."],
    code_title="Read the button on G0", sketch_name="stamp_s3_button",
    sketch_text=S3_STAMP_SCAN,
    image="https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/684/S007_PinMap_01.jpg",
    image_label="M5Stack docs: Stamp-S3 PinMap picture",
    notes="Overall size 18 x 24 x 4.7 mm is exact, from the docs (24.0 x 18.0 x 4.7 mm). Pad rows on both long edges are placed by eye from the docs' top-view PinMap at 1.27 mm pitch. The module shield and USB connector are simple boxes placed by eye.")

C3_LEFT_NAMES = ["GND_L", "G4", "G5", "G6", "G7", "G8", "G10", "5V_L", "GND_L2", "5V_L2", "G1", "G0"]
C3_RIGHT_NAMES = ["3V3", "G21", "G20", "EN", "G9", "GND_R", "G18", "G19", "5V_R", "GND_R2"]
C3_PADS = edge_pads(C3_LEFT_NAMES, -9.0, 14.0, 2.54, "left") + edge_pads(C3_RIGHT_NAMES, 9.0, 8.9, 2.54, "right")
C3_PADS = [dict(p, kind="strap", text=p["text"] + " Strapping pin (ESP32-C3 datasheet): keep external loads off it during power-up.") if p["id"] in ("G2", "G8", "G9") else p for p in C3_PADS]
C3_PADS = [dict(p, text=p["text"] + (" Labelled UART Tx0 in the docs picture." if p["id"] == "G21" else
                                     " Labelled UART Rx0 in the docs picture." if p["id"] == "G20" else
                                     " Labelled USB D- in the docs picture." if p["id"] == "G18" else
                                     " Labelled USB D+ in the docs picture." if p["id"] == "G19" else
                                     " Labelled ADC in the docs picture." if p["id"] in ("G4", "G5", "G0", "G1") else
                                     "")) for p in C3_PADS]

C3_SKETCH = """// Reads the onboard button on G3 and prints the level.
// Board: M5Stamp C3 (esp32:esp32:m5stack_stamp_c3). G3 is the programmable button and is not on the pads.
const int BUTTON = 3;

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
}

void loop() {
  Serial.println(digitalRead(BUTTON) == HIGH ? "level HIGH" : "level LOW");
  delay(200);
}
"""

controller(
    cid="m5-stamp-c3", name="M5Stamp C3", fqbn="esp32:esp32:m5stack_stamp_c3",
    summary="A 34 x 20 mm ESP32-C3 core board with 13 GPIO, an RGB LED, a button and a USB Type-C port.",
    specs=[("SoC", "ESP32-C3, 32-bit RISC-V, up to 160 MHz"), ("Flash", "4 MB"),
           ("Wi-Fi", "2.4 GHz 802.11 b/g/n"), ("Input voltage", "5 V at 500 mA"),
           ("GPIO", "13 on the headers (G0, G1, G4 to G10, G18 to G21)"),
           ("RGB LED", "SK6812 (on G2, not on the pads)"), ("Buttons", "programmable (G3) and reset"),
           ("Connection", "SMT, DIP, fly-wire"), ("Product size", "34.0 x 20.0 x 4.6 mm")],
    size=(20.0, 34.0, 4.6), slug="Stamp-C3", interfaces=["GPIO", "I2C", "UART", "SPI", "ADC", "USB", "Wi-Fi", "Bluetooth LE"],
    pads=C3_PADS,
    tops=[("module", 12.0, 9.0, 2.0, 0.0, 9.0, "steel"), ("usb", 8.0, 7.0, 3.0, 0.0, -12.0, "steel")],
    parts=[("module", "ESP32-C3 module shield", "The shielded RF module with the chip inside. The antenna is at the top end of the board."),
           ("usb", "USB Type-C connector", "The USB port on the bottom end. It is used for power and programming.")],
    gotchas=["The RGB LED (G2) and the programmable button (G3) are on the board, not on the pads. The sketch reads the button directly, so you cannot wire it from outside.",
             "The board is 3.3 V logic. The 5 V pads come straight from USB, so do not feed 5 V into a 3.3 V pin.",
             "The docs give 13 GPIO on the headers, all listed in the pads above. The four GND pads, three 5 V pads and one 3V3 pad are power, not GPIO.",
             "Reflow: the docs say the shield is rated for SMT reflow at 230 C."],
    code_title="Read the button on G3", sketch_name="stamp_c3_button",
    sketch_text=C3_SKETCH,
    image="https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/524/C056-B_PinMap_01.jpg",
    image_label="M5Stack docs: Stamp-C3 PinMap picture",
    notes="Overall size 20 x 34 x 4.6 mm is exact, from the docs (34.0 x 20.0 x 4.6 mm). Pad rows on both long edges are placed by eye from the docs' top-view PinMap at 2.54 mm pitch. The module shield and USB connector are simple boxes placed by eye.")


# ================================================================== Units
def pw_port(*a, **k):
    return a, k


i2c_unit(cid="m5-env-pro", name="M5Stack Unit ENV-Pro", category="sensor",
         summary="A BME688 environmental sensor on one I2C port: temperature, humidity, pressure and a gas reading for air quality.",
         specs=[("Sensor", "BME688"), ("I2C address", "0x77"), ("Humidity", "0 to 100 %RH, +-3 %RH"),
                ("Pressure", "300 to 1100 hPa"), ("Temperature", "+-0.5 C absolute accuracy, 0 to 65 C"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 8 mm")],
         addr="0x77", size=(32, 24, 8), slug="ENV-Pro",
         tops=[("chip", 10, 10, 1.6, -4, 0, "ic")],
         parts=[("chip", "BME688 sensor", "One chip that measures temperature, humidity, pressure and gas.")],
         gotchas=["The sensor sits at 0x77. A bus scan should list 0x77; if it does not, check the cable.",
                  "The gas reading changes slowly as the sensor settles. The docs give a standard scan time of 10.8 s.",
                  "Keep the unit away from heat sources, or the temperature reads high."],
         code_title="Unit ENV-Pro: I2C address check", sketch_name="env_pro_scan")

i2c_unit(cid="m5-env-ii", name="M5Stack Unit ENV-II", category="sensor",
         summary="An SHT30 and a BMP280 on one I2C port: temperature, humidity and absolute air pressure.",
         specs=[("Sensors", "SHT30 (temperature, humidity) and BMP280 (pressure)"),
                ("I2C addresses", "SHT30 0x44, BMP280 0x76"), ("Temperature accuracy", "+-0.2 C typical, 0 to 65 C"),
                ("Humidity", "0 to 100 %RH, +-2 %RH typical"), ("Pressure", "300 to 1100 hPa, absolute accuracy +-1 hPa typical"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 8 mm")],
         addr="0x44 and 0x76", size=(32, 24, 8), slug="ENV-II",
         tops=[("chip", 12, 10, 1.6, -4, 0, "ic")],
         parts=[("chip", "SHT30 and BMP280 sensors", "The SHT30 measures temperature and humidity; the BMP280 measures air pressure. Both share one I2C bus.")],
         gotchas=["The SHT30 is at 0x44, the same address as the SHT30 in ENV-III and the SHT40 in ENV-IV. Do not put them on one bus.",
                  "The measurement ranges are sensor specifications, not the operating range of the assembled unit.",
                  "Pressure is absolute, so it changes with weather and altitude. Compare it with a known value before you trust it."],
         code_title="Unit ENV-II: I2C address check", sketch_name="env2_scan")

i2c_unit(cid="m5-tof4m", name="M5Stack Unit ToF4M", category="sensor",
         summary="A VL53L1CX laser distance sensor on a Grove cable: distances from 4 cm to 400 cm over I2C.",
         specs=[("Sensor", "VL53L1CXV0FY/1"), ("I2C address", "0x29"), ("Range", "4 to 400 cm"),
                ("Resolution", "millimetre"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 8 mm")],
         addr="0x29", size=(32, 24, 8), slug="ToF4M",
         tops=[("chip", 10, 8, 1.4, -5, 0, "ic")],
         parts=[("chip", "VL53L1CX laser ranging sensor", "The laser ranging sensor that measures the distance.")],
         gotchas=["The docs' 4 m figure is for a white target in the dark in long-distance mode. Real range depends on the target and the light.",
                  "Address 0x29 is also used by Unit ToF (VL53L0X) and Unit Color. Do not put two of them on one bus.",
                  "Bright sunlight adds noise to the reading."],
         code_title="Unit ToF4M: I2C address check", sketch_name="tof4m_scan")

i2c_unit(cid="m5-thermal", name="M5Stack Unit Thermal", category="sensor",
         summary="An MLX90640 infrared array: 32 x 24 pixels of surface temperature, read over I2C.",
         specs=[("Sensor", "MLX90640 thermopile array"), ("Resolution", "32 x 24 pixels (768 points)"),
                ("I2C address", "0x33"), ("Temperature range", "-40 to 300 C"), ("Accuracy", "+-1.5 C"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 8.6 mm")],
         addr="0x33", size=(32, 24, 8.6), slug="Thermal",
         tops=[("chip", 12, 10, 2.0, -4, 0, "ic")],
         parts=[("chip", "MLX90640 thermal array", "A 32 x 24 array of infrared detectors behind a lens. It reads the temperature of each pixel.")],
         gotchas=["A bus scan proves only the address 0x33. Reading the 768 points needs the full frame read, which this sketch does not do.",
                  "Shiny surfaces reflect the sensor's own view, so they read lower than their true temperature.",
                  "The docs give -40 to 300 C and +-1.5 C accuracy. Check them before you rely on the reading near the top of the range."],
         code_title="Unit Thermal: I2C address check", sketch_name="thermal_scan")

i2c_unit(cid="m5-gesture", name="M5Stack Unit Gesture", category="sensor",
         summary="A PAJ7620U2 gesture sensor that recognises nine hand motions and reports them over I2C.",
         specs=[("Sensor", "PAJ7620U2"), ("I2C address", "0x73"), ("Gestures", "9 built in"),
                ("Update rate", "typical 120 Hz, maximum 240 Hz"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 8 mm")],
         addr="0x73", size=(32, 24, 8), slug="Gesture",
         tops=[("chip", 10, 10, 1.4, -4, 0, "ic"), ("led", 3, 3, 1.0, 6, 0, "white")],
         parts=[("chip", "PAJ7620U2 gesture sensor", "The sensor chip and its optics. It has built-in IR light."),
                ("led", "Infrared LED", "The unit's own infrared light. It is built in, so the sensor works without room light.")],
         gotchas=["The built-in infrared light and optics make the sensor immune to ambient light, according to the docs. Strong IR sources can still confuse it.",
                  "The nine gestures are built in. Custom combinations need extra firmware work (the docs call it secondary development).",
                  "A bus scan should list 0x73."],
         code_title="Unit Gesture: I2C address check", sketch_name="gesture_scan")

i2c_unit(cid="m5-dlight", name="M5Stack Unit DLight", category="sensor",
         summary="A BH1750FVI digital light sensor on one I2C port: measures ambient light from 1 to 65535 lux.",
         specs=[("Sensor", "BH1750FVI"), ("I2C address", "0x23"), ("Range", "1 to 65535 lx"),
                ("Peak sensitivity", "560 nm (typical)"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 8 mm")],
         addr="0x23", size=(32, 24, 8), slug="DLight",
         tops=[("chip", 6, 6, 1.2, 0, 0, "ic")],
         parts=[("chip", "BH1750FVI light sensor", "A digital light sensor with a 16-bit converter inside.")],
         gotchas=["The sensitivity peaks at 560 nm, so it reads green-yellow light best and does not match the eye's response for other colours.",
                  "Unit Light (m5-light) is a different sensor: an analog photoresistor with a comparator. The two measure different things.",
                  "A bus scan should list 0x23."],
         code_title="Unit DLight: I2C address check", sketch_name="dlight_scan")

i2c_unit(cid="m5-weight-i2c", name="M5Stack Unit Weight-I2C", category="sensor",
         summary="A 24-bit weight transmitter: an STM32 with an HX711 reads a load cell and reports the weight over I2C.",
         specs=[("Chip solution", "STM32 + HX711"), ("Resolution", "24 bit"), ("I2C address", "0x26"),
                ("Load range", "depends on the load cell (docs give 0 to 5 kg and 0 to 20 kg examples)"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 11.3 mm")],
         addr="0x26", size=(32, 24, 11.3), slug="Weight-I2C",
         tops=[("board", 26, 18, 1.6, 0, 0, "pcb"), ("chip", 6, 6, 1.4, -4, 0, "ic")],
         parts=[("board", "Weight board", "The board with the STM32 and the HX711 converter."),
                ("chip", "STM32 microcontroller", "The chip that runs the HX711 and talks I2C.")],
         gotchas=["The docs list this unit at 0x26. A bus scan should list it.",
                  "The load range depends on the load cell you attach. The unit itself has no fixed range.",
                  "The firmware is on the STM32. The docs describe a DAPLink procedure for updating it."],
         code_title="Unit Weight-I2C: I2C address check", sketch_name="weight_i2c_scan")

i2c_unit(cid="m5-cardkb", name="M5Stack Unit CardKB", category="basic",
         summary="A small full keyboard with Sym, Shift and Fn combinations, read over I2C at address 0x5F.",
         specs=[("Interface", "I2C at 0x5F"), ("Keys", "full keyboard with Sym, Shift and Fn combinations"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "88 x 54 x 5 mm")],
         addr="0x5F", size=(88, 54, 5), slug="CardKB",
         tops=[("keys", 80, 46, 1.6, 0, 0, "plastic")],
         parts=[("keys", "Keyboard", "The keypad. Sym, Shift and Fn change what a key outputs, as the docs describe.")],
         gotchas=["A bus scan should list 0x5F. The docs give the key value register at 0x5F; this sketch only confirms the bus.",
                  "Sym and Shift are modifier keys: press Sym, then a key, to get the second character. Double-tap to lock.",
                  "The board has an ATmega328P ISP header inside (docs). Leave it alone unless you know the firmware."],
         code_title="Unit CardKB: I2C address check", sketch_name="cardkb_scan")

i2c_unit(cid="m5-scroll", name="M5Stack Unit Scroll", category="module",
         summary="A scroll wheel with a 12-pulse encoder, a button and a WS2812C RGB LED, on one I2C port.",
         specs=[("Encoder", "12 pulses per rotation (docs list a 15 and a 30 pulse variant)"), ("I2C address", "0x40"),
                ("LED", "WS2812C RGB"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 18.9 mm")],
         addr="0x40", size=(32, 24, 18.9), slug="Scroll",
         tops=[("wheel", 6, 14, 14, 0, 0, "steel")],
         parts=[("wheel", "Scroll wheel and encoder", "The wheel turns a 12-pulse encoder read by the unit's STM32.")],
         gotchas=["The docs list three models: 12, 15 and 30 pulses per rotation, at addresses 0x40, 0x40 and 0x41. Check which one you have.",
                  "The STM32 on the unit counts the pulses, so the host only reads the result over I2C.",
                  "The LED is WS2812C, not plain RGB. It needs a one-wire driver such as FastLED."],
         code_title="Unit Scroll: I2C address check", sketch_name="scroll_scan")

i2c_unit(cid="m5-byte-button", name="M5Stack Unit ByteButton", category="basic",
         summary="An 8-button input unit with 9 WS2812C RGB LEDs, on one I2C port and a second Grove port for chaining.",
         specs=[("Buttons", "8 tactile switches"), ("RGB LEDs", "9 x WS2812C-2020"), ("I2C address", "0x47"),
                ("Connector", "HY2.0-4P (Grove), PORT.A, plus a second Grove port"), ("Product size", "88 x 24 x 12 mm")],
         addr="0x47", size=(88, 24, 12), slug="ByteButton",
         tops=[("keys", 80, 16, 4, 0, 0, "plastic")],
         parts=[("keys", "8 button row", "The row of eight tactile buttons, read by an STM32 on the unit.")],
         gotchas=["The docs give 0x47 for this unit. Its sibling ByteSwitch is at 0x46, so check the address with a bus scan.",
                  "The LEDs are WS2812C and need a one-wire driver. They are not controlled by the I2C bus directly.",
                  "The second Grove port is for chaining units. Only one I2C address is used per unit."],
         code_title="Unit ByteButton: I2C address check", sketch_name="bytebutton_scan")

i2c_unit(cid="m5-byte-switch", name="M5Stack Unit ByteSwitch", category="basic",
         summary="An 8-channel toggle switch unit with 9 WS2812C RGB LEDs, read over I2C at address 0x46.",
         specs=[("Switches", "8 toggle switches"), ("RGB LEDs", "9 x WS2812C-2020"), ("I2C address", "0x46"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "88 x 24 x 19.6 mm")],
         addr="0x46", size=(88, 24, 19.6), slug="ByteSwitch",
         tops=[("switches", 80, 16, 6, 0, 0, "plastic")],
         parts=[("switches", "8 toggle switch row", "The row of eight toggle switches, read by an STM32 on the unit.")],
         gotchas=["Toggle switches keep their position: read them as states, not as presses.",
                  "The docs give 0x46 for this unit. Its sibling ByteButton is at 0x47.",
                  "The LEDs are WS2812C and need a one-wire driver."],
         code_title="Unit ByteSwitch: I2C address check", sketch_name="byteswitch_scan")

i2c_unit(cid="m5-step16", name="M5Stack Unit Step16", category="module",
         summary="A rotary encoder with an RGB LED. It reports rotation over I2C; the address can be changed in the unit's settings.",
         specs=[("Interface", "I2C, default 0x48, configurable range 0x08 to 0x77"), ("LED", "RGB, colour and brightness configurable"),
                ("Settings", "kept when powered off (docs)"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 16.9 mm")],
         addr="0x48", size=(32, 24, 16.9), slug="Step16",
         tops=[("knob", 14, 14, 8, 0, 0, "plastic")],
         parts=[("knob", "Rotary knob and encoder", "The knob and its encoder. The LED sits around it.")],
         gotchas=["The address is configurable. A scan shows whatever address is set, not necessarily 0x48.",
                  "The docs say the settings (address, LED, rotation direction) are kept when powered off.",
                  "Unit Ameter also defaults to 0x48. Change one of them before you put both on one bus."],
         code_title="Unit Step16: I2C address check", sketch_name="step16_scan")

i2c_unit(cid="m5-vmeter", name="M5Stack Unit VMeter", category="sensor",
         summary="A voltage meter: an ADS1115 ADC and an isolation chip measure up to plus or minus 36 V over I2C.",
         specs=[("ADC", "ADS1115, 16 bit"), ("Measurement range", "+-36 V"), ("I2C address", "0x49"),
                ("Isolation", "CA-IS3020S, up to 1000 Vrms"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "56 x 24 x 10.2 mm")],
         addr="0x49", size=(56, 24, 10.2), slug="VMeter",
         tops=[("chip", 10, 10, 1.6, -12, 0, "ic"), ("isolator", 6, 6, 1.6, 6, 0, "ic")],
         parts=[("chip", "ADS1115 ADC", "A 16-bit ADC that reads the divided input voltage."),
                ("isolator", "CA-IS3020S isolator", "Keeps the measured side electrically separate from the Grove side.")],
         gotchas=["Do not write to the EEPROM at 0x53. It holds the factory calibration, and the docs warn that writes change the readings.",
                  "The isolation rating is for the measured side. Do not connect a mains voltage without the proper enclosure and training.",
                  "A bus scan should list 0x49."],
         code_title="Unit VMeter: I2C address check", sketch_name="vmeter_scan")

i2c_unit(cid="m5-ameter", name="M5Stack Unit AMeter", category="sensor",
         summary="A current meter: an ADS1115 ADC and an isolation chip measure up to plus or minus 4 A over I2C.",
         specs=[("ADC", "ADS1115, 16 bit"), ("Measurement range", "+-4 A"), ("I2C address", "0x48"),
                ("Calibration EEPROM", "0x51 (do not write)"), ("Isolation", "CA-IS3020S"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "56 x 24 x 8 mm")],
         addr="0x48", size=(56, 24, 8), slug="AMeter",
         tops=[("chip", 10, 10, 1.6, -12, 0, "ic"), ("isolator", 6, 6, 1.6, 6, 0, "ic")],
         parts=[("chip", "ADS1115 ADC", "A 16-bit ADC that reads the shunt voltage."),
                ("isolator", "CA-IS3020S isolator", "Keeps the measured side electrically separate from the Grove side.")],
         gotchas=["The docs give the I2C address as 0x48. A bus scan should list it.",
                  "Do not write to the EEPROM at 0x51. It holds the factory calibration.",
                  "The range is +-4 A. Larger currents will not be measured correctly."],
         code_title="Unit AMeter: I2C address check", sketch_name="ameter_scan")

i2c_unit(cid="m5-kmeter", name="M5Stack Unit KMeter", category="sensor",
         summary="A K-type thermocouple reader with a MAX31855 chip, sending the probe temperature over I2C.",
         specs=[("Thermocouple chip", "MAX31855KASA+T, 14 bit, 0.25 C resolution"), ("I2C address", "0x66"),
                ("Probe", "K-type, -50 to 250 C, 1 m cable (included)"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "56 x 24 x 9.6 mm")],
         addr="0x66", size=(56, 24, 9.6), slug="KMeter",
         tops=[("chip", 8, 8, 1.6, -12, 0, "ic")],
         parts=[("chip", "MAX31855 converter", "The thermocouple converter. It reads the probe voltage and cold-junction temperature.")],
         gotchas=["The included probe is rated -50 to 250 C. The docs give -200 to 1350 C for the chip with a suitable probe.",
                  "The probe plug is flat and only fits one way round.",
                  "The docs say the unit is based on an ESP32-C3, so 0x66 is the unit's own address on the bus."],
         code_title="Unit KMeter: I2C address check", sketch_name="kmeter_scan")

i2c_unit(cid="m5-qrcode", name="M5Stack Unit QRCode", category="module",
         summary="A 1D and 2D barcode scanner with a 640 x 480 camera module, on one I2C port.",
         specs=[("Sensor", "640 x 480 CMOS"), ("I2C address", "0x21"), ("Illumination", "white LED; red aiming LED"),
                ("Scan angle", "pitch and skew +-55 degrees"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "65.8 x 27.2 x 18.4 mm")],
         addr="0x21", size=(65.8, 27.2, 18.4), slug="QRCode",
         tops=[("camera", 14, 14, 10, -18, 0, "ic")],
         parts=[("camera", "640 x 480 camera module", "The CMOS camera that takes the image of the code.")],
         gotchas=["The unit has a switch that selects I2C or UART. A bus scan finds it only with the switch set to I2C.",
                  "A bus scan proves the unit is there. Reading decoded data needs the docs' command protocol, not this sketch.",
                  "Keep the scan window clean. The white light shows the code; the red light aims the scan."],
         code_title="Unit QRCode: I2C address check", sketch_name="qrcode_scan")

i2c_unit(cid="m5-rfid2", name="M5Stack Unit RFID2", category="module",
         summary="A 13.56 MHz RFID reader and writer (WS1850S) for ISO/IEC 14443 A and B cards, on one I2C port.",
         specs=[("Chip", "WS1850S"), ("Frequency", "13.56 MHz, ISO/IEC 14443 Type A and B"), ("I2C address", "0x28"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "48 x 24 x 8 mm")],
         addr="0x28", size=(48, 24, 8), slug="RFID2",
         tops=[("coil", 22, 18, 1.2, 8, 0, "pcb"), ("chip", 6, 6, 1.4, -14, 0, "ic")],
         parts=[("coil", "Antenna coil", "The reader's coil that powers the card and talks to it."),
                ("chip", "WS1850S reader chip", "The reader chip that talks I2C to the host.")],
         gotchas=["A bus scan should list 0x28. The Dial docs use the same WS1850S chip at the same address.",
                  "The docs describe ISO/IEC 14443 cards at 13.56 MHz. Other tag types may not work.",
                  "Keep metal objects away from the coil, or the card will not be read."],
         code_title="Unit RFID2: I2C address check", sketch_name="rfid2_scan")

i2c_unit(cid="m5-ext-encoder", name="M5Stack Unit ExtEncoder", category="module",
         summary="A collector for an external rotary encoder (A, B and Z signals), decoded on the unit and read over I2C at 0x59.",
         specs=[("Input", "AB and ABZ rotary encoder signals"), ("I2C address", "0x59"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32 x 24 x 10.7 mm")],
         addr="0x59", size=(32, 24, 10.7), slug="ExtEncoder",
         tops=[("chip", 10, 10, 1.4, -4, 0, "ic")],
         parts=[("chip", "STM32F030 decoder", "The microcontroller that counts the encoder pulses.")],
         gotchas=["The decoding runs on the unit's STM32, so the host reads counts over I2C.",
                  "The external encoder is wired to the unit's own terminals. This page does not list them on the Grove cable.",
                  "A bus scan should list 0x59."],
         code_title="Unit ExtEncoder: I2C address check", sketch_name="extencoder_scan")

i2c_unit(cid="m5-4relay", name="M5Stack Unit 4Relay", category="output",
         summary="Four independent relays on one I2C port, each with its own LED. The contacts are rated for mains voltage.",
         specs=[("Relays", "4 channels, each with a status LED"), ("Contact rating", "AC 250 V or DC 28 V maximum"),
                ("I2C address", "0x26"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "112 x 24 x 18.4 mm")],
         addr="0x26", size=(112, 24, 18.4), slug="4Relay",
         tops=[("r1", 10, 14, 10, -40, 0, "ic"), ("r2", 10, 14, 10, -20, 0, "ic"),
               ("r3", 10, 14, 10, 0, 0, "ic"), ("r4", 10, 14, 10, 20, 0, "ic")],
         parts=[("r1", "Relay 1", "Relay 1 and its LED."), ("r2", "Relay 2", "Relay 2 and its LED."),
                ("r3", "Relay 3", "Relay 3 and its LED."), ("r4", "Relay 4", "Relay 4 and its LED.")],
         gotchas=["The contacts switch the voltages the docs rate: AC 250 V or DC 28 V. Mains wiring needs an enclosure and the right training. Do not wire mains with the unit open.",
                  "The docs list this unit at 0x26, the same address as Unit Weight-I2C. Keep them on separate buses.",
                  "The docs say the high-voltage and low-voltage sides are physically isolated, so the Grove side stays on the low-voltage side."],
         code_title="Unit 4Relay: I2C address check", sketch_name="4relay_scan")

i2c_unit(cid="m5-accel", name="M5Stack Unit Accel", category="sensor",
         summary="An ADXL345 three-axis accelerometer on one I2C port, measures up to plus or minus 16 g.",
         specs=[("Sensor", "ADXL345"), ("I2C address", "0x53"), ("Measurement range", "+-16 g"),
                ("Resolution", "13 bit at +-16 g in full-resolution mode"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "32 x 24 x 8 mm")],
         addr="0x53", size=(32, 24, 8), slug="Accel",
         tops=[("chip", 6, 6, 1.2, 0, 0, "ic")],
         parts=[("chip", "ADXL345 accelerometer", "A three-axis accelerometer. It measures gravity and movement.")],
         gotchas=["A still unit reads about 1 g on the axis pointing down. That is how it measures tilt.",
                  "Single and double tap, free-fall and activity detection are built into the chip and set by its registers. This sketch does not use them.",
                  "A bus scan should list 0x53."],
         code_title="Unit Accel: I2C address check", sketch_name="accel_scan")

port_unit(cid="m5-gps", name="M5Stack Unit GPS", category="module",
          summary="A GPS and BeiDou receiver (AT6558) that sends NMEA text over a UART on the Grove cable.",
          specs=[("Receiver", "AT6558 (BeiDou and GPS)"), ("Positioning accuracy", "2.5 m"), ("UART baud", "9600 (default)"),
                 ("Connector", "HY2.0-4P (Grove), PORT.C"), ("Product size", "48 x 24 x 8 mm")],
          size=(48, 24, 8), slug="GPS", port="PORT.C",
          yellow=pin("UART_RX", "UART_RX", "uart", "Yellow wire, labelled UART_RX in the docs. The Unit GPS schematic shows this socket pin (RX) wired to the GPS module's TXD1, so the NMEA data comes OUT here: connect it to the board's receive pin (D2 in the sketch). The label names the host's pin, not the module's.", ["yellow wire"]),
          white=pin("UART_TX", "UART_TX", "uart", "White wire, labelled UART_TX in the docs. The schematic wires it to the GPS module's RXD1 (data into the module): connect it to the board's transmit pin (D3 in the sketch).", ["white wire"]),
          tops=[("module", 22, 16, 3, -10, 0, "ic"), ("antenna", 14, 14, 2, 14, 0, "ceramic")],
          parts=[("module", "AT6558 receiver", "The GNSS chip and its amplifier."),
                 ("antenna", "Patch antenna", "The receiving antenna.")],
          gotchas=["The default rate is 9600 baud (docs). The module sends text sentences; without a view of the sky it may report no position.",
                   "A cold start takes time to get a fix. The first sentences can show no position.",
                   "On this unit the docs' UART_RX and UART_TX name the HOST's pins (the schematic wires the socket's RX pin to the module's TXD1), so connect UART_RX to the board's RX and UART_TX to the board's TX. Other M5Stack units label the other way round: check each unit's schematic."],
          code_title="Print the GPS sentences", sketch_name="gps_nmea", template=GPS,
          wire_text="UART_RX (yellow) -> D2, UART_TX (white) -> D3", wiring_pairs=[("UART_RX", "D2"), ("UART_TX", "D3")],
          interfaces=("UART",), libraries=())

port_unit(cid="m5-ir", name="M5Stack Unit IR", category="sensor",
          summary="A short-range infrared transmitter and receiver on one unit: a 940 nm IR LED and a 38 kHz receiver, up to 5 m.",
          specs=[("IR LED", "940 nm"), ("Receiver", "38 kHz hardware demodulator"), ("Range", "up to 5 m"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="IR", port="PORT.B",
          yellow=sig_in("IR_TX", "IR_TX", "Transmitter input (yellow wire). The LED needs a 38 kHz carrier from the board. This sketch does not send, so leave it unwired.", "yellow wire"),
          white=sig_out("IR_RX", "IR_RX", "Receiver output (white wire). The demodulated level. The sketch prints the level changes so you can see the bursts.", "white wire"),
          tops=[("led", 4, 4, 3, -5, 0, "ic"), ("rx", 4, 4, 3, 5, 0, "ic")],
          parts=[("led", "940 nm IR LED", "The transmitter LED."), ("rx", "IR receiver", "The receiver with its 38 kHz demodulator.")],
          gotchas=["The receiver expects a 38 kHz carrier. A plain DC LED will not be seen by it; the transmitter needs a 38 kHz drive.",
                   "Ambient infrared from sunlight and lamps adds noise. Cover the receiver to test it in a quiet state.",
                   "The docs give up to 5 m range for the pair."],
          code_title="Print the IR receiver level", sketch_name="ir_receive", template=IR_RX,
          wire_text="IR_RX -> D2", wiring_pairs=[("IR_RX", "D2")], interfaces=("infrared",))

port_unit(cid="m5-laser-tx", name="M5Stack Unit Laser TX", category="output",
          summary="A laser diode transmitter on a Grove cable, for line-of-sight laser links.",
          specs=[("Operating voltage", "5 V"), ("Input", "DIN, digital on/off"), ("Connector", "HY2.0-4P (Grove), PORT.B"),
                 ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="Laser_TX", port="PORT.B",
          yellow=sig_in("DIN", "DIN", "Laser on/off input (yellow wire). Drive it from a digital pin of the board.", "yellow wire"),
          white=nc("white wire"),
          tops=[("laser", 6, 6, 3, 0, 0, "steel")],
          parts=[("laser", "Laser diode", "The diode that makes the beam.")],
          gotchas=["Lasers can injure eyes. The docs warn not to aim the beam at people or let it enter an eye. Test it on a wall, never at a face.",
                   "The sketch switches the laser once a second. Faster links need a proper modulation scheme, which the docs do not describe.",
                   "The white wire is not connected."],
          code_title="Switch the laser on and off", sketch_name="laser_tx_blink", template=LASER_TX,
          wire_text="DIN -> D3", wiring_pairs=[("DIN", "D3")], interfaces=("digital",))

port_unit(cid="m5-laser-rx", name="M5Stack Unit Laser RX", category="sensor",
          summary="A laser receiver with a laser transistor inside. It pairs with Unit Laser TX over the air.",
          specs=[("Module supply", "5 V"), ("Output", "DOUT, digital"), ("Connector", "HY2.0-4P (Grove), PORT.B"),
                 ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="Laser_RX", port="PORT.B",
          yellow=nc("yellow wire"),
          white=sig_out("DOUT", "DOUT", "Digital output (white wire). Read it with a digital pin of the board.", "white wire"),
          tops=[("sensor", 6, 6, 3, 0, 0, "ic")],
          parts=[("sensor", "Laser receiver", "The laser transistor and its amplifier.")],
          gotchas=["Aim the receiver at the transmitter's beam. Ambient light changes the output level.",
                   "The output is digital. The docs give no threshold, so read the levels and decide for yourself.",
                   "The yellow wire is not connected."],
          code_title="Print the laser receiver output", sketch_name="laser_rx_read", template=DIN,
          wire_text="DOUT -> D2", wiring_pairs=[("DOUT", "D2")], interfaces=("digital",))

port_unit(cid="m5-op90", name="M5Stack Unit OP90", category="sensor",
          summary="A 90-degree photoelectric limit switch: an infrared beam between two halves, with a digital output that changes when it is blocked.",
          specs=[("Type", "90 degree non-contact photoelectric limit switch"), ("Output", "digital"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "32 x 24 x 12.8 mm")],
          size=(32, 24, 12.8), slug="OP90", port="PORT.B",
          yellow=nc("yellow wire"),
          white=sig_out("DOUT", "Digital Output", "Output (white wire). Changes when an object passes through the slot and blocks the beam.", "white wire"),
          tops=[("body", 24, 14, 8, 0, 0, "plastic"), ("slot", 6, 4, 2, 0, 0, "ic")],
          parts=[("body", "Fork body", "The two halves of the fork, with the emitter on one side and the receiver on the other."),
                 ("slot", "Beam slot", "The gap the beam crosses. An object in it blocks the beam.")],
          gotchas=["An object must pass through the slot to change the output. The beam runs across the gap.",
                   "The docs describe an action signal when the beam is blocked. They do not give the logic polarity, so read the levels first.",
                   "The yellow wire is not connected."],
          code_title="Print the limit switch output", sketch_name="op90_read", template=DIN,
          wire_text="Digital Output -> D2", wiring_pairs=[("DOUT", "D2")], interfaces=("digital",))

port_unit(cid="m5-op180", name="M5Stack Unit OP180", category="sensor",
          summary="A 180-degree photoelectric limit switch: the same beam-break output as Unit OP90, in a flat body.",
          specs=[("Type", "180 degree non-contact photoelectric limit switch"), ("Output", "digital"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "36 x 24 x 8.8 mm")],
          size=(36, 24, 8.8), slug="OP180", port="PORT.B",
          yellow=nc("yellow wire"),
          white=sig_out("DOUT", "Digital Output", "Output (white wire). Changes when an object blocks the beam between the emitter and receiver.", "white wire"),
          tops=[("body", 26, 14, 6, 0, 0, "plastic"), ("slot", 6, 4, 2, 0, 0, "ic")],
          parts=[("body", "Body", "The body with the emitter on one side and the receiver on the other."),
                 ("slot", "Beam slot", "The gap the beam crosses.")],
          gotchas=["Unlike OP90, this one has the two sides at 180 degrees. Check which side is which before you mount it.",
                   "The docs describe an action signal when the beam is blocked. They do not give the logic polarity, so read the levels first.",
                   "The yellow wire is not connected."],
          code_title="Print the limit switch output", sketch_name="op180_read", template=DIN,
          wire_text="Digital Output -> D2", wiring_pairs=[("DOUT", "D2")], interfaces=("digital",))

port_unit(cid="m5-watering", name="M5Stack Unit Watering", category="sensor",
          summary="A capacitive soil moisture probe with a small water pump on one unit, reading the moisture as an analog level.",
          specs=[("Sensing", "capacitive soil moisture"), ("Pump", "enabled by PUMP_EN"),
                 ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "192.8 x 26.5 x 33.0 mm")],
          size=(192.8, 26.5, 33.0), slug="Watering", port="PORT.B",
          yellow=sig_in("PUMP_EN", "PUMP_EN", "Pump enable input (yellow wire). The pump runs when this line is driven. The sketch does not drive it.", "yellow wire"),
          white=pin("AOUT", "Analog Output", "analog", "Moisture level as an analog voltage (white wire). Read it on A0.", ["white wire"]),
          tops=[("probe", 180, 6, 3, 0, 8, "pcb"), ("pump", 14, 12, 10, -70, -6, "plastic")],
          parts=[("probe", "Moisture probe", "The capacitive probe that sits in the soil."),
                 ("pump", "Water pump", "The small pump that waters the plant when enabled.")],
          gotchas=["PUMP_EN starts the pump. Do not drive it from a sketch without a plan for a dry or flooded pot.",
                   "The analog level is relative. Calibrate it with your own dry and wet soil readings.",
                   "The unit is about 193 mm long, so it needs room in the pot."],
          code_title="Read the soil moisture level", sketch_name="watering_read", template=AIN,
          wire_text="Analog Output -> A0", wiring_pairs=[("AOUT", "A0")], interfaces=("analog",))

port_unit(cid="m5-flashlight", name="M5Stack Unit Flashlight", category="output",
          summary="A white LED flashlight unit whose brightness follows a PWM signal on its Light Control pin.",
          specs=[("Modes", "torch mode, plus a second mode set by a DIP switch inside"), ("Control", "PWM on the Light Control pin"),
                 ("Connector", "HY2.0-4P (Grove), PORT.C"), ("Product size", "32 x 24 x 8 mm")],
          size=(32, 24, 8), slug="FlashLight", port="PORT.C",
          yellow=sig_in("LIGHT_CTL", "Light Control", "PWM input (yellow wire). Brightness follows the duty cycle of the PWM signal (docs).", "yellow wire"),
          white=nc("white wire"),
          tops=[("led", 6, 6, 3, 0, 0, "white")],
          parts=[("led", "White LED", "The light source.")],
          gotchas=["Brightness follows the average of the PWM signal, as the docs say.",
                   "The DIP switch inside the unit selects the mode. Read the silkscreen before you change it.",
                   "The white wire is not connected."],
          code_title="Ramp the flashlight with PWM", sketch_name="flashlight_pwm", template=PWM,
          wire_text="LIGHT_CTL -> D9", wiring_pairs=[("LIGHT_CTL", "D9")], interfaces=("PWM",))

