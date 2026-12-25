"""Batch: more M5Stack Units, round 7, group m5stack3.

Every pin name (the PinMap table), pin colour, I2C address, specification and overall size below was copied from the
product's page on docs.m5stack.com, downloaded and read (text extracted from the page; the PinMap tables are text).
Only the overall size is exact. The case, the Grove housing and the parts on top are simple shapes placed by eye.
Grove cable colours follow the docs PinMap: black GND, red 5V; yellow and white are the two signal lines.

Wiring: Uno examples only where the unit's signal can go to a plain Uno pin. Units that need an ESP32 (CAN) have no
wiring example, because the ESP32 pins are a choice made in the sketch.
Sketches for display, motor-driver and register-based units only scan the I2C bus: their register maps are not in the
docs text, so the sketch does not guess them.
"""
from common import S, pin, part, emit

DOCS = "https://docs.m5stack.com/en/"
UNO = "arduino-uno-r3"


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


def sig_in(pid, label, text, colour):
    return pin(pid, label, "sig_in", text, [colour])


def sig_out(pid, label, text, colour):
    return pin(pid, label, "sig_out", text, [colour])


def nc(colour):
    return pin("NC", "NC", "nc", "Not connected in the M5 pin map. Leave it unwired.", [colour])


def uno_wires(pairs):
    return [{"pin": "GND", "to": f"{UNO}:GND_1"}, {"pin": "5V", "to": f"{UNO}:5V"}] + \
           [{"pin": a, "to": f"{UNO}:{b}"} for a, b in pairs]


I2C_WIRES = [("SDA", "SDA"), ("SCL", "SCL")]


# ------------------------------------------------------------------ sketches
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

RELAY = """// @TITLE@
// Switches both relays on and off once a second and prints the state.
// Wiring: RELAY-1 (white) -> D2, RELAY-2 (yellow) -> D3, plus 5V and GND.
// The docs say the relays are driven directly by a logic level. They do not say which level closes a contact,
// so test with nothing connected to the contacts first.
// Mains (AC 250 V) on the contacts needs an enclosure and proper wiring.
const int RELAY_1 = 2;
const int RELAY_2 = 3;

void setup() {
  pinMode(RELAY_1, OUTPUT);
  pinMode(RELAY_2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RELAY_1, HIGH);
  digitalWrite(RELAY_2, LOW);
  Serial.println("relay 1 HIGH, relay 2 LOW");
  delay(1000);
  digitalWrite(RELAY_1, LOW);
  digitalWrite(RELAY_2, HIGH);
  Serial.println("relay 1 LOW, relay 2 HIGH");
  delay(1000);
}
"""

CAN_ESP32 = """// @TITLE@
// Receives CAN frames and prints each frame's ID and data bytes. Uses the ESP32's built-in TWAI (CAN) controller.
// Board: ESP32 (esp32:esp32:esp32). The unit's CAN_TX goes to GPIO 5 and its CAN_RX to GPIO 4 in this sketch;
// those pins are a choice, change them in the code. Power the unit from 5V and GND.
// The bus speed here is 500 kbit/s. Every other node on the bus must use the same speed.
// Note: the unit's CAN_TX/CAN_RX are logic-level signals from the transceiver. The docs do not give their level,
// so check the level with a meter before you connect them to a 3.3 V board.
#include "driver/twai.h"

void setup() {
  Serial.begin(115200);
  twai_general_config_t g_config = TWAI_GENERAL_CONFIG_DEFAULT(GPIO_NUM_5, GPIO_NUM_4, TWAI_MODE_NORMAL);
  twai_timing_config_t t_config = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config_t f_config = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  if (twai_driver_install(&g_config, &t_config, &f_config) != ESP_OK) {
    Serial.println("driver install failed");
    while (1) delay(1000);
  }
  if (twai_start() != ESP_OK) {
    Serial.println("start failed");
    while (1) delay(1000);
  }
  Serial.println("CAN listening at 500 kbit/s");
}

void loop() {
  twai_message_t msg;
  if (twai_receive(&msg, pdMS_TO_TICKS(1000)) == ESP_OK) {
    Serial.print("id 0x");
    Serial.print(msg.identifier, HEX);
    Serial.print("  len ");
    Serial.print(msg.data_length_code);
    Serial.print("  data");
    for (int i = 0; i < msg.data_length_code; i++) {
      Serial.print(" ");
      if (msg.data[i] < 16) Serial.print("0");
      Serial.print(msg.data[i], HEX);
    }
    Serial.println();
  }
}
"""

FINGER = """// @TITLE@
// Prints every byte the fingerprint unit sends, in hex, from a software serial port.
// Wiring: the unit's UART_TX (white) -> D2 (the board receives on D2), the unit's UART_RX (yellow) -> D3 (the board
// sends on D3), plus 5V and GND. The docs do not confirm this direction: if no bytes arrive, swap the yellow and white wires. The docs give 19200 baud, 8 data bits, 1 stop bit, no parity.
// This sketch only prints what the unit sends. Its command frames are not in the docs text read for this part.
#include <SoftwareSerial.h>
SoftwareSerial finger(2, 3);  // RX on D2, TX on D3

void setup() {
  Serial.begin(9600);
  finger.begin(19200);
  Serial.println("Listening to the fingerprint unit at 19200 baud");
}

void loop() {
  while (finger.available()) {
    byte b = finger.read();
    if (b < 16) Serial.print("0");
    Serial.print(b, HEX);
    Serial.print(" ");
  }
}
"""

NEOHEX = """// @TITLE@
// Runs a colour chase around the 37 LEDs of the NeoHEX panel.
// Needs the Adafruit NeoPixel library (Library Manager name: Adafruit NeoPixel).
// Wiring: LED Signal (yellow) -> D6, plus 5V and GND. Use a separate 5 V supply for the panel at full brightness:
// the docs give 568 mA for all-white at 5 V.
#include <Adafruit_NeoPixel.h>

const int PIN = 6;
const int COUNT = 37;
Adafruit_NeoPixel strip(COUNT, PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  strip.begin();
  strip.setBrightness(20);  // low brightness keeps the current down
  strip.show();
}

void loop() {
  for (int i = 0; i < COUNT; i++) {
    strip.clear();
    strip.setPixelColor(i, strip.Color(0, 120, 255));
    strip.show();
    delay(60);
  }
}
"""

PUZZLE = """// @TITLE@
// Fills the 8 x 8 grid with a slow colour sweep.
// Needs the Adafruit NeoPixel library (Library Manager name: Adafruit NeoPixel).
// Wiring: SIG_IN (yellow) -> D6, plus 5V and GND. The docs recommend about 10% brightness; setBrightness(26) is 10%.
// The IO2 pin (white) goes straight through to GROVE_OUT. This sketch does not use it.
#include <Adafruit_NeoPixel.h>

const int PIN = 6;
const int COUNT = 64;
Adafruit_NeoPixel grid(COUNT, PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  grid.begin();
  grid.setBrightness(26);
  grid.show();
}

void loop() {
  for (int step = 0; step < 256; step++) {
    for (int i = 0; i < COUNT; i++) {
      grid.setPixelColor(i, grid.ColorHSV((uint16_t)(step * 256 + i * 1024)));
    }
    grid.show();
    delay(30);
  }
}
"""

SYNTH = """// @TITLE@
// Sends one MIDI note (middle C, 1 second) to Unit Synth.
// Uses SoftwareSerial for the transmit side only: the board's D3 pin goes to the unit's UART_RX (yellow) wire.
// The docs say the unit takes standard MIDI over serial but do not give a baud rate. MIDI is 31250 baud by standard.
// Power the unit from 5V and GND. Software serial at this speed can be unreliable on a busy board.
#include <SoftwareSerial.h>
SoftwareSerial midi(2, 3);  // RX (unused) on D2, TX on D3

void setup() {
  midi.begin(31250);
  delay(500);
}

void loop() {
  midi.write((byte)0x90);  // note on, channel 1
  midi.write((byte)60);    // middle C
  midi.write((byte)100);   // velocity
  delay(1000);
  midi.write((byte)0x80);  // note off, channel 1
  midi.write((byte)60);
  midi.write((byte)0);
  delay(1000);
}
"""

ULTRA_IO = """// @TITLE@
// Measures distance with the GPIO ultrasonic unit and prints it in centimetres.
// Wiring: TRIG (yellow) -> D7, ECHO (white) -> D8, plus 5V and GND.
// The docs: range 2 cm to 450 cm, one measurement about every 50 ms, longer delay past 3.5 m.
// The 10 microsecond trigger pulse is the usual width for this kind of sensor; check the datasheet if readings fail.
// The echo pulse is as long as the sound takes to go out and back: about 58 microseconds per centimetre.
const int TRIG = 7;
const int ECHO = 8;

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000);  // stop waiting after 30 ms
  if (us == 0) {
    Serial.println("no echo");
  } else {
    Serial.print(us / 58.0);
    Serial.println(" cm");
  }
  delay(100);
}
"""

MIC = """// @TITLE@
// Prints the analog level (A0) and the digital threshold output (D2) of the microphone unit.
// Wiring: Digital Output (yellow) -> D2, Analog Output (white) -> A0, plus 5V and GND.
// The digital output changes when the sound passes the threshold set by the 10 K pot on the unit.
const int DOUT = 2;
const int AOUT = A0;

void setup() {
  pinMode(DOUT, INPUT);
  Serial.begin(9600);
}

void loop() {
  int a = analogRead(AOUT);
  int d = digitalRead(DOUT);
  Serial.print("analog ");
  Serial.print(a);
  Serial.print("  digital ");
  Serial.println(d == HIGH ? "HIGH" : "LOW");
  delay(100);
}
"""

FAN = """// @TITLE@
// Ramps the fan up and down with PWM on D9, then stops it.
// Wiring: DIN (yellow) -> D9, plus 5V and GND. The docs say the unit takes a GPIO level for start/stop or PWM for speed.
const int DIN_PIN = 9;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
}

void loop() {
  for (int v = 0; v <= 255; v += 5) { analogWrite(DIN_PIN, v); delay(40); }
  for (int v = 255; v >= 0; v -= 5) { analogWrite(DIN_PIN, v); delay(40); }
  digitalWrite(DIN_PIN, LOW);
  delay(2000);
}
"""

def sk(tpl, title, wire_text, addr=None):
    s = tpl.replace("@TITLE@", title).replace("@WIRE@", wire_text)
    if addr is not None:
        s = s.replace("@ADDR@", addr)
    return s


# ------------------------------------------------------------------ geometry
def make_unit(*, cid, name, category, summary, interfaces, specs, size, slug, port, pins, tops, parts, gotchas,
              code_title, sketch_name, sketch_text, wiring, fqbn="arduino:avr:uno", libraries=(), notes_extra=""):
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "unit/Unit_" + slug,
                 "PinMap table, specifications and Product Size, all read from this page")
    lines = []
    for pid, w, d, h, x, y, m in tops:
        lines.append(f'kit.box("{pid}", {w}, {d}, {h}, {x}, {y}, H, P["{m}"], 0.1)')
        lines.append(f'kit.part_anchor("{pid}", {x}, {y}, H + {h})')
    top_text = "\n".join(lines)
    pids = [p["id"] for p in pins]
    build = f'''"""{name}. Units: mm, Z up.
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
PINS = {pids!r}
for i, pid in enumerate(PINS):
    y = -3.0 + 2.0 * i
    kit.cyl("pin%d" % i, 0.3, 5.0, W / 2 + 3.5, y, 3.0, P["gold"], 12, axis="X")
    kit.pin_anchor(pid, W / 2 + 6.0, y, 3.0)
kit.export()
'''
    notes = ("Overall size is exact, from the docs Product Size. The case is a plain box; the Grove housing and the parts "
             "on top are placed by eye and are approximate. " + notes_extra).strip()
    camera = [round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34]
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=camera,
                specs=[list(s) for s in specs], pins=pins,
                parts=[part(*p) for p in parts] + [part("connector", "Grove connector (HY2.0-4P)",
                                                         f"The 4-wire cable socket. On the {port} port.")],
                gotchas=gotchas, model_notes=notes, sources=[docs_src],
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libraries)), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch_text)


def i2c_unit(*, cid, name, category, summary, specs, addr, size, slug, tops, parts, gotchas, code_title, sketch_name,
             notes_extra=""):
    make_unit(cid=cid, name=name, category=category, summary=summary, interfaces=["I2C"], specs=specs, size=size,
              slug=slug, port="PORT.A", pins=[gnd(), v5(), sda(), scl()], tops=tops, parts=parts, gotchas=gotchas,
              code_title=code_title, sketch_name=sketch_name,
              sketch_text=sk(SCAN, code_title, "SDA -> SDA, SCL -> SCL", addr=addr),
              wiring=uno_wires(I2C_WIRES), notes_extra=notes_extra)


def port_unit(*, cid, name, category, summary, specs, size, slug, port, yellow, white, tops, parts, gotchas,
              code_title, sketch_name, template, wire_text, wiring_pairs, interfaces=("digital",), notes_extra="",
              wiring=None, fqbn="arduino:avr:uno", libraries=()):
    make_unit(cid=cid, name=name, category=category, summary=summary, interfaces=interfaces, specs=specs, size=size,
              slug=slug, port=port, pins=[gnd(), v5(), yellow, white], tops=tops, parts=parts, gotchas=gotchas,
              code_title=code_title, sketch_name=sketch_name, sketch_text=sk(template, code_title, wire_text),
              wiring=uno_wires(wiring_pairs) if wiring is None else wiring, fqbn=fqbn, libraries=libraries,
              notes_extra=notes_extra)


# ================================================================== Units
port_unit(cid="m5-2relay", name="M5Stack Unit 2Relay", category="output",
          summary="Two normally open relays on one Grove cable, each with a blue LED. Switches AC 250 V or DC 28 V at 8 A per channel.",
          specs=[("Relays", "2 channels, normally open (NO), each with a status LED"), ("Contact rating", "AC 250 V or DC 28 V, 8 A"),
                 ("Coil control", "DC 5 V, driven from a GPIO logic level"), ("Coil power", "5 V at 154 mA"),
                 ("Action / release time", "8 ms / 5 ms maximum"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                 ("Product size", "56.0 x 24.0 x 19.0 mm")],
          size=(56, 24, 19), slug="2Relay", port="PORT.A",
          yellow=sig_in("RELAY_2", "RELAY_2", "Channel 2 control (yellow wire). A logic level from the board; the docs call it IO output mode.", "yellow wire"),
          white=sig_in("RELAY_1", "RELAY_1", "Channel 1 control (white wire). A logic level from the board.", "white wire"),
          tops=[("r1", 14, 14, 12, -12, 0, "steel"), ("r2", 14, 14, 12, 12, 0, "steel")],
          parts=[("r1", "Relay 1", "Relay 1 and its blue LED."), ("r2", "Relay 2", "Relay 2 and its blue LED.")],
          gotchas=["The contacts switch AC 250 V or DC 28 V at 8 A. Mains wiring needs an enclosure and the right training. Do not wire mains with the unit open.",
                   "The docs say the relays are driven straight from a GPIO logic level, and that the ESP32's G36 cannot be set as an output. Check your board's pin mode before you use a pin.",
                   "The docs give no level for closing a contact. Test with nothing on the contacts first."],
          code_title="Switch both relays", sketch_name="2relay_toggle", template=RELAY,
          wire_text="RELAY-1 -> D2, RELAY-2 -> D3", wiring_pairs=[("RELAY_1", "D2"), ("RELAY_2", "D3")],
          interfaces=("digital",))

port_unit(cid="m5-can", name="M5Stack Unit CAN", category="module",
          summary="A standalone CAN bus transceiver (CA-IS3050G) with a built-in isolated DC-DC supply. It needs a CAN controller on the host.",
          specs=[("Transceiver", "CA-IS3050G, isolated"), ("Standard", "ISO 11898-2"), ("Bus rate", "up to 1 Mbps"),
                 ("Bus nodes", "up to 110"), ("Ground-loss protection", "-40 V to 40 V"),
                 ("Connector", "HY2.0-4P (Grove), PORT.C"), ("Product size", "56.0 x 24.0 x 10.2 mm")],
          size=(56, 24, 10.2), slug="CAN", port="PORT.C",
          yellow=sig_in("CAN_TX", "CAN_TX", "Transmit data from the host (yellow wire). Connect it to the host's CAN controller TX pin.", "yellow wire"),
          white=sig_out("CAN_RX", "CAN_RX", "Receive data to the host (white wire). Connect it to the host's CAN controller RX pin.", "white wire"),
          tops=[("iso", 10, 12, 6, -14, 0, "ic"), ("led", 4, 4, 3, 14, 6, "red")],
          parts=[("iso", "CA-IS3050G transceiver", "The isolated CAN transceiver. It sits between the host and the bus."),
                 ("led", "Power LED", "The power indicator.")],
          gotchas=["This unit is only the transceiver. It does not decode frames. The host needs a CAN controller, such as the ESP32's built-in TWAI.",
                   "Every node on the bus must run at the same speed. The sketch uses 500 kbit/s.",
                   "The bus needs a termination resistor at each end. ISO 11898-2, the standard the docs cite, specifies 120 ohm.",
                   "The docs do not give the logic level of CAN_TX and CAN_RX. Check it before you connect a 3.3 V board."],
          code_title="Print CAN frames (ESP32 TWAI)", sketch_name="can_receive", template=CAN_ESP32,
          wire_text="CAN_TX -> GPIO 5, CAN_RX -> GPIO 4 (set in the sketch)", wiring_pairs=[],
          interfaces=("CAN",), wiring=[], fqbn="esp32:esp32:esp32")

port_unit(cid="m5-mini-can", name="M5Stack Unit Mini CAN", category="module",
          summary="A small CAN bus unit with a TJA1051T transceiver, a wide-range power terminal and a Grove signal port, up to 1 Mbit/s.",
          specs=[("Transceiver", "TJA1051T"), ("Standard", "ISO 11898-2:2016 and SAE J2284-1 to J2284-5"),
                 ("Transmission rate", "up to 1 Mbit/s"), ("Power input", "HT3.96 terminal 9 to 24 V, or Grove 5 V"),
                 ("Load", "5 V, 700 mA maximum"), ("Connector", "HY2.0-4P (Grove), PORT.C"),
                 ("Product size", "32.0 x 24.0 x 10.2 mm")],
          size=(32, 24, 10.2), slug="Mini_CAN", port="PORT.C",
          yellow=sig_in("CAN_TX", "CAN_TX", "Transmit data from the host (yellow wire). Connect it to the host's CAN controller TX pin.", "yellow wire"),
          white=sig_out("CAN_RX", "CAN_RX", "Receive data to the host (white wire). Connect it to the host's CAN controller RX pin.", "white wire"),
          tops=[("tja", 6, 6, 1.5, 0, 0, "ic")],
          parts=[("tja", "TJA1051T transceiver", "The CAN transceiver chip.")],
          gotchas=["The power terminal takes 9 to 24 V; the Grove 5 V pin is for the logic side. The docs list both, so check which one your build uses.",
                   "This unit is only the transceiver. The host needs a CAN controller.",
                   "The bus needs a termination resistor at each end. ISO 11898-2, which the docs cite, specifies 120 ohm.",
                   "The docs do not give the logic level of CAN_TX and CAN_RX. Check it before you connect a 3.3 V board."],
          code_title="Print CAN frames (ESP32 TWAI)", sketch_name="mini_can_receive", template=CAN_ESP32,
          wire_text="CAN_TX -> GPIO 5, CAN_RX -> GPIO 4 (set in the sketch)", wiring_pairs=[],
          interfaces=("CAN",), wiring=[], fqbn="esp32:esp32:esp32")

port_unit(cid="m5-finger", name="M5Stack Unit Finger", category="sensor",
          summary="A capacitive fingerprint sensor (FPC1020A) that stores up to 150 fingerprints and talks over UART at 19200 baud by default.",
          specs=[("Sensor", "FPC1020A capacitive area array"), ("Fingerprint capacity", "150"), ("Security level", "0 to 9, default 5"),
                 ("Output", "username, image, feature value (193 bytes)"), ("UART", "9600 to 115200 baud, default 19200, 8 data bits, no parity"),
                 ("Connector", "HY2.0-4P (Grove), PORT.C"), ("Product size", "48.0 x 24.0 x 8.0 mm")],
          size=(48, 24, 8), slug="Finger", port="PORT.C",
          yellow=sig_in("UART_RX", "UART_RX", "Yellow wire, labelled UART_RX in the docs. M5Stack labels this pin from the host's side on some units and from the unit's side on others, and the Finger schematic does not show which socket pin joins the sensor's TX, so the direction is not confirmed. If no reply comes back, swap it with the white wire.", "yellow wire"),
          white=sig_out("UART_TX", "UART_TX", "White wire, labelled UART_TX in the docs. Direction not confirmed (see UART_RX).", "white wire"),
          tops=[("sensor", 18, 14, 2, 4, 0, "ceramic"), ("chip", 6, 6, 2, -12, 0, "ic")],
          parts=[("sensor", "Fingerprint sensor", "The capacitive sensing area where the finger touches."),
                 ("chip", "Processor", "The chip that matches and stores fingerprints.")],
          gotchas=["The docs give 19200 baud as the default, with the UART settings listed above. Change the baud rate only with the unit's own command.",
                   "The docs do not give the logic level of the UART lines. Check it before you connect a 3.3 V board.",
                   "The docs label the yellow wire UART_RX and the white wire UART_TX, but do not confirm which end of the link those labels are on. If no bytes arrive, swap the yellow and white wires."],
          code_title="Print the fingerprint unit's bytes", sketch_name="finger_bytes", template=FINGER,
          wire_text="yellow and white to D2/D3 (swap them if no reply: the direction is not confirmed)", wiring_pairs=[],
          interfaces=("UART",))

i2c_unit(cid="m5-ext-io2", name="M5Stack Unit EXT.IO2", category="module",
         summary="An 8-channel I/O expander on I2C (address 0x45). Each channel can be digital, ADC, servo PWM or RGB LED, run by an STM32F030.",
         specs=[("MCU", "STM32F030F4P6"), ("I2C address", "0x45 (configurable)"), ("Channels", "8, 2.54 mm pin spacing"),
                ("Channel modes", "digital input/output, ADC, servo (PWM), RGB LED"), ("IO level", "3.3 V"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "32.0 x 24.0 x 10.2 mm")],
         addr="0x45", size=(32, 24, 10.2), slug="EXT.IO2",
         tops=[("mcu", 6, 6, 1.5, 0, 0, "ic")],
         parts=[("mcu", "STM32F030F4P6", "The microcontroller that runs the expander.")],
         gotchas=["The IO header is 3.3 V (docs). Do not feed it 5 V signals.",
                  "The docs say the I2C address can be set, and list 0x45 as the default. Check the address with the scan before you use it.",
                  "The 8 IO header pins are not in the docs' PinMap table, so they are not modelled here. The register map is not in the docs text read, so the sketch only scans."],
         code_title="Unit EXT.IO2: I2C address check", sketch_name="extio2_scan",
         notes_extra="The eight IO header pins are not modelled: the docs give no pin table for them.")

i2c_unit(cid="m5-hbridge", name="M5Stack Unit HBridge", category="output",
         summary="A DC motor driver (RZ7899) with an STM32 controller, run over I2C at 0x20: speed by PWM, forward, reverse and brake, up to 3 A.",
         specs=[("Motor driver", "RZ7899, bi-directional DC"), ("MCU", "STM32F030F4P6"), ("I2C address", "0x20 (changed by DIP switch)"),
                ("Motor supply", "6 to 12 V from the HT3.96 terminal, or 5 V from the internal buck converter"), ("Maximum current", "3 A"),
                ("Operating temperature", "0 to 40 C"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "56.0 x 24.0 x 10.2 mm")],
         addr="0x20", size=(56, 24, 10.2), slug="HBridge",
         tops=[("drv", 10, 10, 2, -8, 0, "ic"), ("cap", 5, 5, 8, 16, 0, "steel")],
         parts=[("drv", "RZ7899 motor driver", "The H-bridge chip that switches the motor."),
                ("cap", "Electrolytic capacitor", "The aluminium capacitor across the motor supply. It is polarised.")],
         gotchas=["The aluminium capacitor is polarised. The docs say not to reverse the motor supply terminals.",
                  "The motor supply is up to 12 V (docs). Pick 5 V or the external supply with the unit's power switch to suit your motor.",
                  "The register map is not in the docs text read, so the sketch only scans the bus. Use the docs' examples to drive the motor."],
         code_title="Unit HBridge: I2C address check", sketch_name="hbridge_scan",
         notes_extra="The HT3.96 motor supply terminal is not modelled: the docs give no pin table for it.")

i2c_unit(cid="m5-mq", name="M5Stack Unit MQ", category="sensor",
         summary="A combustible gas sensor (MQ-5) with its own STM32G030 controller, reading LPG and methane over I2C at 0x11.",
         specs=[("Sensor", "MQ-5 semiconductor"), ("Detected gases", "LPG, methane"), ("Detection range", "300 to 10000 ppm (methane, propane)"),
                ("I2C address", "0x11 (configurable)"), ("Heating modes", "continuous or intermittent"), ("Preheat", "20 s recommended, continuous mode"),
                ("Operating current", "5.05 V at 188.89 mA, continuous heating"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "64.0 x 24.0 x 25.0 mm")],
         addr="0x11", size=(64, 24, 25), slug="MQ",
         tops=[("sensor", 14, 14, 10, -18, 0, "steel"), ("mcu", 6, 6, 1.5, 14, 0, "ic")],
         parts=[("sensor", "MQ-5 gas sensor", "The heated gas sensor. It needs warm-up before the readings mean anything."),
                ("mcu", "STM32G030F6P6", "The controller that heats the sensor and reads it.")],
         gotchas=["The sensor needs a warm-up. The docs recommend about 20 s in continuous heating mode before you trust a reading.",
                  "Continuous heating uses about 189 mA at 5 V. Intermittent heating saves power but reacts more slowly (docs).",
                  "The docs give a detection range, not a calibrated concentration. Do not treat the numbers as a safety alarm."],
         code_title="Unit MQ: I2C address check", sketch_name="mq_scan")

i2c_unit(cid="m5-nfc", name="M5Stack Unit NFC", category="module",
         summary="An NFC reader and writer (ST25R3916) at 13.56 MHz on I2C at 0x50, for ISO 14443 A and B, FeliCa and ISO 15693 tags.",
         specs=[("IC", "ST25R3916-AQWT"), ("Frequency", "13.56 MHz"), ("I2C address", "0x50, 100 kHz or 400 kHz"),
                ("Protocols", "ISO 14443 A and B, FeliCa (NFC-F), ISO 15693 (NFC-V)"), ("Read/write range", "40 mm maximum"),
                ("Power (intermittent reading)", "5 V at 66.48 mA"), ("Connector", "HY2.0-4P (Grove), PORT.A"),
                ("Product size", "48.0 x 24.0 x 8.0 mm")],
         addr="0x50", size=(48, 24, 8), slug="NFC",
         tops=[("chip", 8, 8, 1.5, -12, 0, "ic"), ("ant", 16, 12, 1, 8, 0, "gold")],
         parts=[("chip", "ST25R3916 NFC front end", "The NFC reader chip with its automatic antenna tuning."),
                ("ant", "Antenna", "The loop that talks to the tag. Keep metal away from it.")],
         gotchas=["The read/write range is up to 40 mm (docs). Metal close to the antenna shortens it.",
                  "The chip's command set is not in the docs text read, so the sketch only scans the bus. Use the docs' examples to read tags.",
                  "The docs list 0x50, the same address many EEPROMs use. Keep this unit's address clear of an EEPROM on the same bus."],
         code_title="Unit NFC: I2C address check", sketch_name="nfc_scan")

i2c_unit(cid="m5-mini-tof90", name="M5Stack Unit Mini ToF-90", category="sensor",
         summary="A VL53L0X laser distance sensor turned 90 degrees to look forward. Measures 3 to 200 cm over I2C at 0x29.",
         specs=[("Sensor", "VL53L0X laser time of flight"), ("Measurement range", "3 to 200 cm"), ("Resolution", "1 mm"),
                ("Field of view", "25 degrees"), ("Laser", "940 nm VCSEL, Class 1"), ("I2C address", "0x29"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "24.0 x 24.0 x 8.0 mm")],
         addr="0x29", size=(24, 24, 8), slug="Mini_ToF-90",
         tops=[("laser", 8, 8, 4, 0, 0, "steel")],
         parts=[("laser", "VL53L0X module", "The laser emitter and receiver, turned 90 degrees to face forward.")],
         gotchas=["The docs give 120 cm as the normal maximum. Long-range mode reaches 200 cm, in a dark place with little infrared.",
                  "The unit uses address 0x29, the same as Unit ToF (m5-tof). Do not put both on one bus.",
                  "The laser is Class 1 (docs). Do not look into the emitter through a lens."],
         code_title="Unit Mini ToF-90: I2C address check", sketch_name="tof90_scan")

i2c_unit(cid="m5-mini-bps", name="M5Stack Unit Mini BPS", category="sensor",
         summary="A BMP280 barometric pressure and temperature sensor on I2C at 0x76. Measures 300 to 1100 hPa.",
         specs=[("Sensor", "Bosch BMP280"), ("Pressure range", "300 to 1100 hPa"), ("Relative accuracy", "0.12 hPa (about 1 m of height)"),
                ("Absolute accuracy", "1 hPa"), ("Temperature range", "-40 to +85 C"), ("I2C address", "0x76"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "24.0 x 24.0 x 13.0 mm")],
         addr="0x76", size=(24, 24, 13), slug="Mini_BPS",
         tops=[("chip", 5, 5, 1.2, 0, 0, "ic")],
         parts=[("chip", "BMP280 sensor", "The pressure and temperature sensor. It sits on the top of the board.")],
         gotchas=["The docs give 1 m of height for 0.12 hPa of relative accuracy. Absolute pressure is only good to about 1 hPa, so calibrate against a known height before you read altitude.",
                  "The pressure changes with the weather as well as the height. A single reading does not give altitude.",
                  "The sensor reads temperature too, as the docs say, but it runs warm if the board is hot."],
         code_title="Unit Mini BPS: I2C address check", sketch_name="mini_bps_scan")

i2c_unit(cid="m5-mini-oled", name="M5Stack Unit Mini OLED", category="output",
         summary="A 0.42-inch monochrome OLED with 72 x 40 pixels, on I2C at 0x3C.",
         specs=[("Display", "0.42 inch OLED, monochrome white"), ("Resolution", "72 x 40"), ("I2C address", "0x3C"),
                ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "25.8 x 12.0 x 6.8 mm")],
         addr="0x3C", size=(25.8, 12.0, 6.8), slug="Mini_OLED",
         tops=[("panel", 16, 10, 1.5, -3, 0, "ic")],
         parts=[("panel", "OLED panel", "The 72 x 40 pixel display.")],
         gotchas=["The address is 0x3C (docs). The display commands are not in the docs text read, so the sketch only checks the address.",
                  "Small panel: text is tiny. Start with large characters.",
                  "Do not connect this unit to the same address as another 0x3C device on the bus."],
         code_title="Unit Mini OLED: I2C address check", sketch_name="mini_oled_scan")

i2c_unit(cid="m5-glass", name="M5Stack Unit Glass", category="output",
         summary="A 1.51-inch transparent OLED (128 x 64 pixels) on I2C at 0x3D, with two buttons and a buzzer.",
         specs=[("Display", "1.51 inch transparent OLED, SSD1309 driver"), ("Resolution", "128 x 64; 128 x 56 visible area"),
                ("MCU", "STM32F030F4P6"), ("Inputs", "two buttons"), ("Sound", "one buzzer"),
                ("I2C address", "0x3D"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "53 x 42 x 6 mm")],
         addr="0x3D", size=(53, 42, 6), slug="Glass",
         tops=[("panel", 40, 30, 1.5, 0, 0, "white"), ("btn1", 4, 4, 2, -16, -14, "steel"), ("btn2", 4, 4, 2, 16, -14, "steel")],
         parts=[("panel", "Transparent OLED panel", "The display area. It is see-through, so the background shows through the dark pixels."),
                ("btn1", "Button 1", "The first input button."), ("btn2", "Button 2", "The second input button.")],
         gotchas=["The panel is transparent: the background shows through the unlit pixels, so place it in front of a dark area for contrast.",
                  "The address is 0x3D (docs). Commands are not in the docs text read, so the sketch only checks the address.",
                  "The docs say the unit can be firmware-updated over I2C. Do not change the firmware without the docs' tool."],
         code_title="Unit Glass: I2C address check", sketch_name="glass_scan")

i2c_unit(cid="m5-lcd", name="M5Stack Unit LCD", category="output",
         summary="A 1.14-inch color LCD (135 x 240, ST7789V2) with its own ESP32-PICO controller, driven over I2C at 0x3E.",
         specs=[("Display", "1.14 inch color TFT, ST7789V2"), ("Resolution", "135 x 240, RGB666 (262,144 colours)"),
                ("Controller", "ESP32-PICO, firmware built in"), ("I2C address", "0x3E (changed with the CHANGE_ADDR command)"),
                ("Mounting", "magnet on the back"), ("Connector", "HY2.0-4P (Grove), PORT.A"), ("Product size", "48.0 x 24.0 x 8.0 mm")],
         addr="0x3E", size=(48, 24, 8), slug="LCD",
         tops=[("panel", 22, 20, 1.5, 6, 0, "ic"), ("magnet", 8, 8, 1.5, -14, 0, "steel")],
         parts=[("panel", "1.14 inch LCD", "The colour display, driven by its own controller."),
                ("magnet", "Magnet", "The magnet on the back for fixing to metal.")],
         gotchas=["The address is 0x3E. The docs describe a CHANGE_ADDR command, which is not described in the text read. Do not change it without the docs.",
                  "The unit runs its own firmware, so the display commands are sent over I2C in the unit's protocol. The sketch only scans.",
                  "The magnet holds the unit on steel: keep it away from cards and drives with magnetic stripes."],
         code_title="Unit LCD: I2C address check", sketch_name="lcd_scan")

port_unit(cid="m5-mic", name="M5Stack Unit MIC", category="sensor",
          summary="A sound sensor with a MAX4466 microphone amplifier, an analog output and a digital threshold output set by a 10 K pot.",
          specs=[("Amplifier", "MAX4466 with an electret microphone"), ("Sensitivity / SNR", "52 dB / 40 dB"),
                 ("Outputs", "analog and digital (LM393 comparator)"), ("Threshold", "10 K potentiometer"),
                 ("Input voltage", "5 V"), ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "32.0 x 24.0 x 8.0 mm")],
          size=(32, 24, 8), slug="MIC", port="PORT.B",
          yellow=sig_out("DIGITAL_OUT", "Digital Output", "Digital output (yellow wire). Goes high or low when the sound passes the threshold.", "yellow wire"),
          white=sig_out("ANALOG_OUT", "Analog Output", "Analog output (white wire). The amplified sound level.", "white wire"),
          tops=[("mic", 8, 8, 4, -6, 0, "steel"), ("pot", 4, 4, 3, 8, 6, "gold")],
          parts=[("mic", "Electret microphone", "The microphone capsule with its amplifier."),
                 ("pot", "10 K potentiometer", "The threshold pot for the digital output.")],
          gotchas=["Turn the pot to set the digital threshold. The digital output is the comparator's output, not a sound level.",
                   "The analog level depends on the sound and on the amplifier's bias. Read a quiet level and a loud level to set your limits.",
                   "The unit runs on 5 V, so its outputs swing with the supply: check the level before you connect a 3.3 V board."],
          code_title="Print the microphone levels", sketch_name="mic_levels", template=MIC,
          wire_text="Digital Output -> D2, Analog Output -> A0",
          wiring_pairs=[("DIGITAL_OUT", "D2"), ("ANALOG_OUT", "A0")], interfaces=("analog", "digital"))

port_unit(cid="m5-fan", name="M5Stack Unit Fan", category="output",
          summary="A fan unit built on an N20 DC motor, started and stopped by a GPIO level or sped up with PWM. Up to 8800 rpm with no load.",
          specs=[("Motor", "N20 DC gear motor"), ("No-load speed", "up to 8800 rpm"),
                 ("Control", "GPIO level (start and stop) or PWM (speed)"), ("Connector", "HY2.0-4P (Grove), PORT.B"),
                 ("Product size", "32.0 x 24.0 x 12.2 mm")],
          size=(32, 24, 12.2), slug="Fan", port="PORT.B",
          yellow=sig_in("DIN", "DIN", "Control input (yellow wire). A GPIO level or PWM from the board.", "yellow wire"),
          white=nc("white wire"),
          tops=[("motor", 12, 12, 8, 0, 0, "steel")],
          parts=[("motor", "N20 motor", "The DC motor that turns the fan.")],
          gotchas=["The docs give a no-load speed. A loaded fan turns more slowly and draws more current.",
                   "The white wire is not connected.",
                   "The docs do not give the motor's current draw. Check it with a meter before you power the unit from a small supply."],
          code_title="Ramp the fan with PWM", sketch_name="fan_pwm", template=FAN,
          wire_text="DIN -> D9", wiring_pairs=[("DIN", "D9")], interfaces=("PWM",))

port_unit(cid="m5-neohex", name="M5Stack Unit NeoHEX", category="output",
          summary="A hexagonal RGB light panel with 37 WS2812C LEDs on one data line. Chain several panels for larger displays.",
          specs=[("LEDs", "37 x WS2812C-2020"), ("Supply", "3.7 to 5.3 V"), ("Brightness levels", "256"),
                 ("Refresh", "30 frames per second, up to 1024 cascaded"), ("Current, all white at 5 V", "568 mA"),
                 ("Mounting hole", "2 mm"), ("Connector", "HY2.0-4P (Grove), PORT.B"), ("Product size", "36.0 x 36.0 x 9.6 mm")],
          size=(36, 36, 9.6), slug="NeoHEX", port="PORT.B",
          yellow=sig_in("LED_SIGNAL", "LED Signal", "Data into the first LED (yellow wire). A logic level from the board.", "yellow wire"),
          white=nc("white wire"),
          tops=[("panel", 30, 30, 2, 0, 0, "white")],
          parts=[("panel", "Hex LED panel", "The light panel with its 37 LEDs under a milky white diffuser.")],
          gotchas=["All white at 5 V takes 568 mA (docs). The board's USB port cannot give that much. Keep the brightness low or use a separate 5 V supply.",
                   "The white wire is not connected. The docs give a second input socket for a separate supply.",
                   "The panel needs the Adafruit NeoPixel library for the sketch. The data timing is fixed by the WS2812 protocol."],
          code_title="Chase a colour around the NeoHEX", sketch_name="neohex_chase", template=NEOHEX,
          wire_text="LED Signal -> D6", wiring_pairs=[("LED_SIGNAL", "D6")], interfaces=("digital",),
          libraries=("Adafruit NeoPixel",))

port_unit(cid="m5-puzzle", name="M5Stack Unit Puzzle", category="output",
          summary="An 8 x 8 grid of 64 WS2812E RGB LEDs on a Grove cable, with a second port to chain more units or pass a sensor signal through.",
          specs=[("LEDs", "64 x WS2812E-1313 in an 8 x 8 grid"), ("Supply", "5 V"), ("Standby", "5 V at 14.27 mA"),
                 ("Operating", "5 V at 93.99 mA (8% brightness, white)"), ("Recommended brightness", "about 10%"),
                 ("Connector", "two HY2.0-4P (Grove), GROVE_IN and GROVE_OUT"), ("Product size", "24 x 24 x 15 mm")],
          size=(24, 24, 15), slug="Puzzle", port="GROVE_IN",
          yellow=sig_in("SIG_IN", "SIG_IN", "LED data in (yellow wire). A logic level from the board.", "yellow wire"),
          white=pin("IO2", "IO2", "io", "IO2 (white wire). Connected straight through to GROVE_OUT, so the host can read an external sensor here.", ["white wire"]),
          tops=[("grid", 20, 20, 2, 0, 0, "pcb"), ("leds", 18, 18, 2, 0, 0, "white")],
          parts=[("grid", "LED board", "The board that carries the 64 LEDs."),
                 ("leds", "Diffuser grid", "The grid walls that stop each LED lighting its neighbours.")],
          gotchas=["Long-term full brightness can damage the unit (docs). Use about 10% brightness.",
                   "IO2 is connected through between the two Grove ports, so a sensor on IO2 is not wired in this sketch.",
                   "The docs give the operating current at 8% brightness only. A full white grid draws much more."],
          code_title="Sweep colour over the Puzzle grid", sketch_name="puzzle_sweep", template=PUZZLE,
          wire_text="SIG_IN -> D6", wiring_pairs=[("SIG_IN", "D6")], interfaces=("digital",),
          libraries=("Adafruit NeoPixel",),
          notes_extra="Only the input port is modelled; the output port repeats the same power and LED data pins.")

port_unit(cid="m5-synth", name="M5Stack Unit Synth", category="output",
          summary="A MIDI sound unit with a SAM2695 synthesizer and an NS4150B class-D amplifier. Takes MIDI over a serial line.",
          specs=[("Synthesizer", "SAM2695"), ("Amplifier", "NS4150B class D"), ("Input", "MIDI standard over serial (UART_RX)"),
                 ("Speaker", "1 W into 8 ohm"), ("Operating temperature", "0 to 40 C"),
                 ("Connector", "HY2.0-4P (Grove), PORT.C"), ("Product size", "48.0 x 24.0 x 16.0 mm")],
          size=(48, 24, 16), slug="Synth", port="PORT.C",
          yellow=sig_in("UART_RX", "UART_RX", "MIDI data in (yellow wire). The board's transmit line goes here.", "yellow wire"),
          white=nc("white wire"),
          tops=[("synth", 10, 10, 2, -12, 0, "ic"), ("amp", 6, 6, 2, 8, 0, "ic"), ("spk", 14, 14, 3, 0, 0, "steel")],
          parts=[("synth", "SAM2695 synthesizer", "The synthesizer chip that makes the sound."),
                 ("amp", "NS4150B amplifier", "The class-D amplifier that drives the speaker."),
                 ("spk", "Speaker", "The 1 W speaker.")],
          gotchas=["The docs say MIDI over serial but give no baud rate. MIDI is 31250 baud by standard; check the docs' Arduino library if no sound comes out.",
                   "The white wire is not connected: the unit only receives.",
                   "The docs give the speaker as 1 W into 8 ohm. Do not drive a lower-impedance speaker from it."],
          code_title="Play a MIDI note", sketch_name="synth_note", template=SYNTH,
          wire_text="UART_RX (yellow) -> D3", wiring_pairs=[("UART_RX", "D3")], interfaces=("MIDI", "UART"))

port_unit(cid="m5-ultrasonic-io", name="M5Stack Unit Ultrasonic-IO", category="sensor",
          summary="An ultrasonic distance sensor (RCWL-9620) with a 16 mm probe, read with two GPIO pins: a trigger in and an echo out. Range 2 to 450 cm.",
          specs=[("Chip", "RCWL-9620"), ("Range", "2 to 450 cm"), ("Accuracy", "+-2%"), ("Frequency", "40 kHz"),
                 ("Beam angle", "60 degrees"), ("Measurement cycle", "50 ms"), ("Operating current", "3 mA"),
                 ("Connector", "HY2.0-4P (Grove), GPIO"), ("Product size", "56.0 x 24.0 x 15.2 mm")],
          size=(56, 24, 15.2), slug="Ultrasonic-IO", port="GPIO",
          yellow=sig_in("TRIG", "TRIG", "Trigger input (yellow wire). The host pulses it high to start a measurement.", "yellow wire"),
          white=sig_out("ECHO", "ECHO", "Echo output (white wire). The module holds it high for the echo time.", "white wire"),
          tops=[("probe", 14, 14, 12, 14, 0, "steel"), ("chip", 8, 8, 2, -14, 0, "ic")],
          parts=[("probe", "Ultrasonic probe", "The 16 mm transducer that sends and receives the sound."),
                 ("chip", "RCWL-9620", "The ranging chip.")],
          gotchas=["Past 3.5 m the docs say the response is slightly delayed.",
                   "The docs say the host drives TRIG and the module drives ECHO. Wire them that way round.",
                   "Soft and angled surfaces can absorb the sound. Test against a flat wall first."],
          code_title="Print the distance in cm", sketch_name="ultrasonic_io", template=ULTRA_IO,
          wire_text="TRIG -> D7, ECHO -> D8", wiring_pairs=[("TRIG", "D7"), ("ECHO", "D8")], interfaces=("digital",))
