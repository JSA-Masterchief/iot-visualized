"""Batch: M5Stack Units, round 15, group m5more (file 3 of 4).

Every SKU, Product Size, wire-colour pin name and spec below was copied from the unit's page on docs.m5stack.com
(downloaded with curl, read as text). The HY2.0-4P PinMap is the docs' table: the wire colours in the order
Black, Red, Yellow, White. The case, the port and the chip on top are boxes placed by eye.
Units are for an Uno (the wiring) unless the page says otherwise; the UART units use SoftwareSerial on D2/D3.
"""
from common import S, pin, emit as _emit

DOCS = "https://docs.m5stack.com/en/"
UNO = "arduino-uno-r3"
UNO_FQBN = "arduino:avr:uno"


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor in the body lines gets one on top of the case."""
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 6.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)


def ident(label):
    import re
    return re.sub(r"[^A-Za-z0-9]+", "_", label).strip("_")


def unit(*, cid, name, slug, summary, specs, size, pins, chip, gotchas, title, sname, stext, wiring,
         interfaces, category="module", chip_size=(8.0, 8.0, 2.0), chip_at=(0.0, 0.0), notes="", libs=(),
         fqbn=UNO_FQBN, chip_mat="ic"):
    """A Grove (HY2.0-4P) unit: a case, one port on the +X end, and one chip on top.
    pins: four (label, kind, text, opts) tuples in the docs' wire order (black, red, yellow, white)."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "unit/" + slug,
                 "Specifications, Product Size and the HY2.0-4P PinMap (wire colours) read from this page")
    pin_objs, pin_lines, pin_anchor = [], [], []
    used = set()
    for i, (label, kind, text, opts) in enumerate(pins):
        if label == "NC":
            pid = f"NC_{i + 1}"
            pin_objs.append(pin(pid, "NC", "nc", f"Yellow or white wire, not connected (docs PinMap: NC) at position {i + 1}."))
        else:
            pid = ident(label)
            if pid in used:
                pid = f"{pid}_{i + 1}"
            used.add(pid)
            pin_objs.append(pin(pid, label, kind, text, [f"{['black', 'red', 'yellow', 'white'][i]} wire"], **dict(opts)))
        y = -3.0 + 2.0 * i
        pin_lines.append(f'kit.cyl("pin{i}", 0.3, 5.0, W / 2 + 3.5, {y}, 3.0, P["gold"], 12, axis="X")')
        pin_anchor.append(f'kit.pin_anchor("{pid}", W / 2 + 6.0, {y}, 3.0)')
    cw, cd, ch = chip_size
    cx, cy = chip_at
    build = f'''"""{name}. Units: mm, Z up.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The case is a plain box. The Grove housing, the pins and the chip are placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.6)
kit.box("port", 4.0, 8.4, 4.0, W / 2 + 2.0, 0, 1.0, P["white"], 0.3)
kit.part_anchor("connector", W / 2 + 2.0, 0, 5.0)
kit.box("chip", {cw}, {cd}, {ch}, {cx}, {cy}, H, P["{chip_mat}"], 0.1)
kit.part_anchor("chip", {cx}, {cy}, H + {ch})
{chr(10).join(pin_lines)}
{chr(10).join(pin_anchor)}
kit.export()
'''
    notes_full = (f"Overall size {W} x {D} x {H} mm: the width, depth and height are exact from the docs Product Size. "
                  "The port is HY2.0-4P (Grove); the wire colours are the docs' PinMap table. "
                  "The chip on top and the port are placed by eye. " + notes).strip()
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces),
                camera=[round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34],
                specs=[list(s) for s in specs], pins=pin_objs,
                parts=[dict(id="connector", name="Grove connector (HY2.0-4P)", text="The 4-wire cable socket for the port."),
                       dict(id="chip", name=chip[0], text=chip[1])],
                gotchas=gotchas, model_notes=notes_full,
                sources=[docs_src], code=dict(title=title, fqbn=fqbn, libraries=list(libs)), wiring=wiring)
    emit(cid, build, data, sname, stext)


def uno(sig=(), power=True):
    """GND and 5V to the Uno, plus each (unit pin, Uno pin) pair."""
    w = []
    if power:
        w += [{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "5V", "to": f"{UNO}:5V"}]
    return w + [{"pin": a, "to": f"{UNO}:{b}"} for a, b in sig]


def gnd():
    return ("GND", "gnd", "Ground. The black wire of the Grove cable. Connect it to your board's ground.", {})


def v5():
    return ("5V", "power", "5 V supply in (red wire). The docs give the port's 5V.", dict(accepts=[5.0, 5.0]))


def sda(text="I2C data (yellow wire, docs: SDA). Connect it to your board's SDA."):
    return ("SDA", "io", text, dict(drives_v=0))


def scl(text="I2C clock (white wire, docs: SCL). Connect it to your board's SCL."):
    return ("SCL", "sig_in", text, {})


def scan(title, addr):
    return f"""// {title}
// Scans the I2C bus and prints each address that answers. Expected on this unit: {addr}.
// The docs page gives the address but no register map, so this sketch only scans. Read the unit's own
// documentation before you write registers.
// Wiring: Grove GND to GND, red to 5V, yellow to SDA, white to SCL (Uno A4 and A5 are SDA and SCL).
#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
  delay(500);
  Serial.println("I2C scan starting");
}}

void loop() {{
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {{
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {{
      Serial.print("Found device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }}
  }}
  if (found == 0) Serial.println("Nothing found. Check the cable and the wires.");
  Serial.println("---");
  delay(3000);
}}
"""


def uart_echo(title, text, rate):
    return f"""// {title}
// {text}
// Wiring: Grove black to GND, red to 5V. White (UART_TX from the unit) to D2, yellow (UART_RX to the unit) to D3.
// SoftwareSerial on D2 (RX) and D3 (TX): the Uno's one hardware UART is kept for the USB console.
#include <SoftwareSerial.h>

SoftwareSerial unit(2, 3);   // RX, TX

void setup() {{
  Serial.begin(9600);
  unit.begin({rate});
}}

void loop() {{
  while (unit.available()) Serial.write(unit.read());
  while (Serial.available()) unit.write(Serial.read());
}}
"""


# ------------------------------------------------------------------ 1. 16-Key Capacitive Touch
unit(
    cid="m5-unit-16-key-touch", name="M5Stack Unit 16-Key Capacitive Touch", slug="16-Key_Capacitive_Touch",
    summary="A 16-key capacitive touch keypad Unit on PORT A (I2C at 0x51): an invention-kit style touch keyboard for Makey-Makey style projects.",
    specs=[("SKU", "U026"), ("Communication protocol", "I2C:0x51"), ("I2C address", "0x51"), ("Product Size", "32 x 24 x 8mm")],
    size=(32, 24, 8),
    pins=[gnd(), v5(), sda(), scl()],
    chip=("Touch controller", "The 16-channel capacitive touch controller behind the keypad (the docs do not name its chip)."),
    chip_size=(14.0, 14.0, 1.5), chip_at=(0.0, 0.0),
    gotchas=["The docs give the I2C address as 0x51. The sketch scans the bus rather than assuming it.",
             "The Uno runs at 5 V: a 3.3 V board on this I2C bus needs a level shifter (the docs give no logic level for this Unit)."],
    title="Unit 16-Key Capacitive Touch: scan for the 0x51 address",
    sname="unit16key_scan",
    stext=scan("Unit 16-Key Capacitive Touch: I2C scan (the keypad is expected at 0x51).", "0x51"),
    wiring=uno(sig=(("SDA", "SDA"), ("SCL", "SCL"))),
    interfaces=("I2C",), category="sensor")

# ------------------------------------------------------------------ 2. CatEar
unit(
    cid="m5-unit-catear", name="M5Stack Unit CatEar", slug="CatEar",
    summary="A cat-ear headband of 118 SK6812 RGB LEDs on an acrylic frame, lit from one LED Signal wire on PORT B.",
    specs=[("SKU", "A043"), ("Number of RGB LEDs", "118"), ("RGB LED", "SK6812"), ("Product Size", "160 x 135 x 8mm"),
           ("Net Weight", "152g")],
    size=(160, 135, 8),
    pins=[gnd(), v5(), ("LED_SIGNAL", "sig_in", "LED data in (yellow wire, docs: LED Signal). Connect it to your board's data pin.", {}),
          ("NC", "nc", "", {})],
    chip=("SK6812 LED strip", "The 118 SK6812 RGB LEDs on the headband (docs: RGB LED SK6812, 118 LEDs)."),
    chip_size=(150.0, 6.0, 1.0), chip_at=(0.0, 0.0), chip_mat="red",
    gotchas=["The docs give 118 LEDs. The sketch's NUM_LEDS must be 118 or the strip will not light as the docs show.",
             "The white wire is NC per the docs' PinMap. Do not connect it."],
    title="Unit CatEar: a rainbow across 118 LEDs",
    sname="catear_rainbow",
    stext="""// Unit CatEar: 118 SK6812 LEDs, data on the Grove yellow wire (LED Signal).
// Library: FastLED (the docs' software list names it).
// Wiring: Grove black to GND, red to 5V, yellow (LED Signal) to D6. The white wire is NC.
#include <FastLED.h>

#define DATA_PIN 6
#define NUM_LEDS 118

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<SK6812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(30);
}

void loop() {
  static uint8_t hue = 0;
  fill_rainbow(leds, NUM_LEDS, hue, 3);
  FastLED.show();
  hue++;
  delay(20);
}
""",
    wiring=uno(sig=(("LED_SIGNAL", "D6"),)), libs=["FastLED"],
    interfaces=("GPIO",), category="output")

# ------------------------------------------------------------------ 3. Catch
unit(
    cid="m5-unit-catch", name="M5Stack Unit Catch", slug="Catch",
    summary="A small gripper on PORT B: an SG92R servo that opens and closes the jaws from a PWM signal at 50 Hz.",
    specs=[("SKU", "U102"), ("Control signal", "PWM @ 50 Hz; 0 ~ 45° corresponds to 0.5 ~ 1 ms"),
           ("Input voltage range", "DC 4.2 ~ 6V"), ("Output torque", "2.5 kg·cm"), ("Product Weight", "22.1 g"),
           ("Product Size (gripper open)", "72.0 x 56.0 x 37.0 mm")],
    size=(72, 56, 37),
    pins=[gnd(), v5(), ("PWM", "sig_in", "PWM control (yellow wire, docs: PWM). Use 50 Hz, 0.5 to 1 ms pulses for 0 to 45 degrees.", {}),
          ("NC", "nc", "", {})],
    chip=("SG92R servo", "The SG92R servo that turns the gear and the gripper jaws (docs: SG92R servo motor)."),
    chip_size=(23.0, 12.0, 29.0), chip_at=(0.0, 0.0), chip_mat="plastic",
    gotchas=["The docs limit the rotation to 0 to 45 degrees: the jaws open and close through 90 degrees, so a sketch that goes past 45 degrees is outside the spec.",
             "The servo takes 4.2 to 6 V (docs). The Uno's 5 V is inside that range."],
    title="Unit Catch: open and close the gripper",
    sname="catch_open_close",
    stext="""// Unit Catch: a gripper servo on the Grove yellow wire (PWM).
// Library: Servo (built into the Arduino IDE). The docs limit the control to 0 to 45 degrees.
// Wiring: Grove black to GND, red to 5V, yellow (PWM) to D9. The white wire is NC.
#include <Servo.h>

Servo jaws;

void setup() {
  jaws.attach(9);
}

void loop() {
  jaws.write(0);     // jaws one way
  delay(1000);
  jaws.write(45);    // jaws the other way (the docs' limit)
  delay(1000);
}
""",
    wiring=uno(sig=(("PWM", "D9"),)), libs=["Servo"],
    interfaces=("PWM",), category="output")

# ------------------------------------------------------------------ 4. ACSSR
unit(
    cid="m5-unit-acssr", name="M5Stack Unit ACSSR", slug="Unit_ACSSR",
    summary="A single-phase AC solid-state relay Unit with an ESP32-C3 controller: switches mains AC loads from a button, I2C or Modbus over RS485.",
    specs=[("SKU", "U139"), ("Relay type", "Single-phase solid-state relay"), ("Load supply voltage", "AC 24 ~ 480V"),
           ("Control modes", "Button Control, I2C Mode, RS485PWR control (Modbus)"), ("Product Size", "80 x 45 x 31mm")],
    size=(80, 45, 31),
    pins=[gnd(), v5(), sda("I2C data (yellow wire, docs: SDA) for I2C mode. Connect it to your board's SDA."),
          scl("I2C clock (white wire, docs: SCL) for I2C mode. Connect it to your board's SCL.")],
    chip=("ESP32-C3 controller", "The ESP32-C3 control board that runs the relay (docs: ESP32-C3 controller)."),
    chip_size=(18.0, 14.0, 3.0), chip_at=(-10.0, 0.0),
    gotchas=["The load is mains AC (AC 24 to 480 V per the docs). Work with the power off, and keep mains wiring out of the Uno's reach.",
             "The docs' I2C mode needs the Unit's address set in its own configuration; the sketch only scans the bus."],
    title="Unit ACSSR: scan the I2C bus",
    sname="acssr_scan",
    stext=scan("Unit ACSSR: I2C scan. The docs' I2C address depends on the Unit's configuration.", "the address you set on the Unit"),
    wiring=uno(sig=(("SDA", "SDA"), ("SCL", "SCL"))),
    interfaces=("I2C",), category="output")

# ------------------------------------------------------------------ 5. ASR
unit(
    cid="m5-unit-asr", name="M5Stack Unit ASR", slug="Unit_ASR",
    summary="An offline speech recognition Unit: a CI-03T AI module with an analog microphone and a speaker, read over UART at 115200 baud on PORT C.",
    specs=[("SKU", "U194"), ("Microphone", "Analog microphone"), ("Communication", "UART serial communication, default Baud rate: 115200@8N1"),
           ("Standby power", "DC 5V / 47.73mA"), ("Working power", "DC 5V / 250.12mA"), ("Product Size", "48.0 x 24.0 x 16.0mm")],
    size=(48, 24, 16),
    pins=[gnd(), v5(), ("UART_RX", "sig_in", "UART receive for the Unit (yellow wire, docs: UART_RX).", {}),
          ("UART_TX", "sig_out", "UART transmit from the Unit (white wire, docs: UART_TX). Level as the docs' 5V supply implies.", dict(drives_v=0))],
    chip=("CI-03T module", "The CI-03T AI offline speech module with its own microphone and speaker (docs: CI-03T AI Module Specification)."),
    chip_size=(14.0, 14.0, 3.0), chip_at=(-6.0, 0.0),
    gotchas=["The docs give 115200 baud 8N1 by default. SoftwareSerial on an Uno may drop bytes at that rate: use a board with a second hardware UART for reliable results.",
             "The docs' wire labels are from the Unit's view: yellow is UART_RX (the Unit receives), white is UART_TX (the Unit sends)."],
    title="Unit ASR: print what the speech module sends",
    sname="asr_uart_echo",
    stext=uart_echo("Unit ASR: prints the speech module's UART output and forwards what you type.",
                    "The module's commands are in the docs' Arduino tutorial; this sketch only reads and forwards.", 115200),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))), libs=[],
    interfaces=("UART",), category="sensor")

# ------------------------------------------------------------------ 6. AudioPlayer
unit(
    cid="m5-unit-audioplayer", name="M5Stack Unit AudioPlayer", slug="Unit_AudioPlayer",
    summary="An MP3 player Unit with an N9301 decoder and a microSD slot (up to 32 GB), controlled over UART on PORT C.",
    specs=[("SKU", "U197"), ("Audio decoding chip", "N9301"), ("Storage", "microSD card slot, up to 32GB"),
           ("Interface", "UART"), ("Product Size", "48.0 x 24.0 x 8.0mm")],
    size=(48, 24, 8),
    pins=[gnd(), v5(), ("UART_RX", "sig_in", "UART receive for the Unit (yellow wire, docs: UART_RX).", {}),
          ("UART_TX", "sig_out", "UART transmit from the Unit (white wire, docs: UART_TX).", dict(drives_v=0))],
    chip=("N9301 decoder", "The N9301 audio decoding chip (docs: N9301 audio decoding chip)."),
    chip_size=(6.0, 6.0, 1.5), chip_at=(0.0, 0.0),
    gotchas=["The docs' command set for playback is in the Unit's Arduino tutorial; the sketch only forwards bytes.",
             "The card is up to 32GB per the docs; the card's FAT format is the docs' reference, not checked here."],
    title="Unit AudioPlayer: read the player's UART output",
    sname="audioplayer_uart",
    stext=uart_echo("Unit AudioPlayer: prints the player's UART output and forwards what you type.",
                    "The playback commands are in the docs' Arduino tutorial; this sketch only forwards bytes.", 9600),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="output")

# ------------------------------------------------------------------ 7. Cat1-CN
unit(
    cid="m5-unit-cat1-cn", name="M5Stack Unit Cat1-CN", slug="Unit_Cat1-CN",
    summary="An LTE Cat.1 cellular Unit for China with an ML307R-DL module: TCP, SSL, HTTP and MQTT over AT commands on UART.",
    specs=[("SKU", "U204"), ("Module", "ML307R-DL"), ("Theoretical speed (LTE-FDD)", "Max downlink 10Mbps, Max uplink 5Mbps"),
           ("Theoretical speed (LTE-TDD)", "Max downlink 9.010Mbps, Max uplink 3.096Mbps"), ("Interface", "UART"),
           ("Product Size", "71.4 x 24.0 x 8.0mm")],
    size=(71.4, 24.0, 8.0),
    pins=[gnd(), v5(), ("UART_RX", "sig_in", "UART receive for the Unit (yellow wire, docs: UART_RX).", {}),
          ("UART_TX", "sig_out", "UART transmit from the Unit (white wire, docs: UART_TX).", dict(drives_v=0))],
    chip=("ML307R-DL module", "The LTE Cat.1 module for the Chinese networks (docs: ML307R-DL, M307R Hardware Design Manual)."),
    chip_size=(16.0, 16.0, 2.5), chip_at=(-10.0, 0.0),
    gotchas=["The docs do not state the Unit's logic level on this page: check the M307R manual before wiring a 5 V Uno pin to the UART.",
             "The module needs a SIM card and an antenna; the sketch only sends AT and prints the reply."],
    title="Unit Cat1-CN: send AT and read the reply",
    sname="cat1cn_at",
    stext=uart_echo("Unit Cat1-CN: sends AT to the ML307R module and prints the reply.",
                    "Send AT and read the reply; the Cat.1 commands are in the module's manual.", 115200).replace(
        "  while (Serial.available()) unit.write(Serial.read());",
        "  while (Serial.available()) unit.write(Serial.read());\n  static unsigned long last = 0;\n  if (millis() - last > 3000) { unit.print(\"AT\\r\\n\"); last = millis(); }"),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="module")

# ------------------------------------------------------------------ 8. CatM
unit(
    cid="m5-unit-catm", name="M5Stack Unit CatM", slug="Unit_CatM",
    summary="A CatM and NB-IoT dual-mode Unit with a SIM7080G module: AT commands over UART at 115200 8N1 on PORT C.",
    specs=[("SKU", "U128"), ("Module", "SIM7080G"), ("Communication interface", "UART: baud 115200 8N1"),
           ("RF power class", "Class 5 (Typ. 21dbm)"), ("Standby power consumption", "49.4mA"),
           ("Product Size", "72 x 24 x 8mm")],
    size=(72, 24, 8),
    pins=[gnd(), v5(), ("UART_RX", "sig_in", "UART receive for the Unit (yellow wire, docs: UART_RX).", {}),
          ("UART_TX", "sig_out", "UART transmit from the Unit (white wire, docs: UART_TX).", dict(drives_v=0))],
    chip=("SIM7080G module", "The CatM and NB-IoT module (docs: SIM7080G, AT Command control)."),
    chip_size=(16.0, 16.0, 2.5), chip_at=(-10.0, 0.0),
    gotchas=["The docs give 115200 baud 8N1 and AT commands. SoftwareSerial on an Uno may drop bytes at 115200: use a board with a second UART.",
             "The module needs a SIM and an antenna. The sketch only sends AT."],
    title="Unit CatM: send AT and read the reply",
    sname="catm_at",
    stext=uart_echo("Unit CatM: sends AT to the SIM7080G and prints the reply.",
                    "Send AT and read the reply; the SIM7080G command set is in the module's documentation.", 115200),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="module")

# ------------------------------------------------------------------ 9. CatM GNSS
unit(
    cid="m5-unit-catm-gnss", name="M5Stack Unit CatM GNSS", slug="Unit_CatM_GNSS",
    summary="A CatM, NB-IoT and GNSS Unit with a SIM7080G module and two SMA antennas: cellular and satellite positioning on one board.",
    specs=[("SKU", "U137"), ("Module", "SIM7080G"), ("Communication interface", "UART (3.3V TTL), AT Command control"),
           ("Power input", "External DC 9 ~ 24V power input; built-in DC-DC to DC 5V"), ("External 5V", "HY2.0-4P cable"),
           ("NB-IoT uplink", "150Kbps"), ("NB-IoT downlink", "136Kbps"), ("Product Size", "61.6 x 40.0 x 14.8mm")],
    size=(61.6, 40.0, 14.8),
    pins=[gnd(), v5(), ("UART_RX", "sig_in", "UART receive for the Unit, 3.3V TTL (yellow wire, docs: UART_RX).", {}),
          ("UART_TX", "sig_out", "UART transmit from the Unit, 3.3V TTL (white wire, docs: UART_TX).", dict(drives_v=3.3))],
    chip=("SIM7080G module", "The CatM and NB-IoT module with GNSS (docs: SIM7080G)."),
    chip_size=(16.0, 16.0, 2.5), chip_at=(-14.0, 0.0),
    gotchas=["The docs give the UART as 3.3V TTL. An Uno's 5 V TX pin must not drive the Unit's RX directly: use a level shifter or divider.",
             "The docs say the Unit can take 9 to 24 V on its power input and has a DC-DC to 5 V: the Grove 5 V is a supply in, not the power input."],
    title="Unit CatM GNSS: send AT through a level shifter",
    sname="catm_gnss_at",
    stext=uart_echo("Unit CatM GNSS: sends AT and prints the reply. The Unit's RX needs 3.3 V logic: use a level shifter.",
                    "The UART is 3.3V TTL per the docs. Do not drive the Unit's RX from a 5 V pin without a shifter.", 115200),
    wiring=uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3"))),
    interfaces=("UART",), category="module")

# ------------------------------------------------------------------ 10. DCSSR
unit(
    cid="m5-unit-dcssr", name="M5Stack Unit DCSSR", slug="Unit_DCSSR",
    summary="A DC-switching solid-state relay Unit with an ESP32-C3 controller: switches a single-phase load from a button, I2C or Modbus.",
    specs=[("SKU", "U140"), ("Relay type", "Single-phase solid-state relay"),
           ("Control modes", "Button control, I2C slave, Modbus networking"), ("RS485PWR interface", "9-24V device power supply"),
           ("Product Size", "45.0 x 30.7 x 11.5mm")],
    size=(45.0, 30.7, 11.5),
    pins=[gnd(), v5(), sda("I2C data (yellow wire, docs: SDA) for I2C mode. Connect it to your board's SDA."),
          scl("I2C clock (white wire, docs: SCL) for I2C mode. Connect it to your board's SCL.")],
    chip=("ESP32-C3 controller", "The ESP32-C3 control board that runs the relay (docs: Unit DCSSR, ESP32C3 core control board)."),
    chip_size=(12.0, 12.0, 2.5), chip_at=(-8.0, 0.0),
    gotchas=["The docs' I2C mode uses the address configured on the Unit; the sketch scans for it rather than assuming one.",
             "The load is switched by the relay: keep the load's wiring rated for it, and check the docs' load rating before you connect one."],
    title="Unit DCSSR: scan the I2C bus",
    sname="dcssr_scan",
    stext=scan("Unit DCSSR: I2C scan. The docs' I2C address depends on the Unit's configuration.", "the address you set on the Unit"),
    wiring=uno(sig=(("SDA", "SDA"), ("SCL", "SCL"))),
    interfaces=("I2C",), category="output")
