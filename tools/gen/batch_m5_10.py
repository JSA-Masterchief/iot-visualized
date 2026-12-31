"""Batch: M5Stack Atomic Bases, round 15, group m5more (file 1 of 4).

Every name, SKU, Product Size and spec below was copied from the base's page on docs.m5stack.com (downloaded with
curl, read as text). The Atomic-Bus PinMap (9 numbered positions, odd numbers on the right, even on the left) is the
docs' table, row by row. The bus positions and the case are placed by eye. Each base plugs onto an Atom host
(Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite) that is not in the model, so the wiring here is power only.
"""
import re
from common import S, pin, emit as _emit


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor in the body lines gets one on top of the case."""
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 6.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)


DOCS = "https://docs.m5stack.com/en/"
ESP = "esp32-devkitc"
ESP_FQBN = "esp32:esp32:esp32"
PCB_T = 1.2


def ident(label):
    return re.sub(r"[^A-Za-z0-9]+", "_", label).strip("_")


def atomic(*, cid, name, slug, summary, specs, size, bus, tops, parts, gotchas, title, sname, stext,
           category="module", interfaces=("UART",), notes=""):
    """bus: nine (label, kind, text, opts) tuples in PinMap order 1..9. label 'NC' = not connected."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "atom/" + slug,
                 "SKU, Product Size, specifications and the Atomic-Bus PinMap table read from this page")
    pins, pads, used = [], [], set()
    for n, (label, kind, text, opts) in enumerate(bus, start=1):
        if n % 2 == 1:
            row, x = (n - 1) // 2, 1.27
        else:
            row, x = n // 2, -1.27
        px = round(-W / 2 + 6.0 + row * 2.54, 2)
        py = x
        if label == "NC":
            pid = f"NC_{n}"
            pins.append(pin(pid, "NC", "nc", f"Bus position {n}: not connected on this base (docs PinMap: blank or NC)."))
        else:
            pid = ident(label)
            if pid in used:
                pid = f"{pid}_{n}"
            used.add(pid)
            pins.append(pin(pid, label, kind, text, [f"bus pin {n}"], **dict(opts)))
        pads.append(f'kit.cyl("pad_{n}", 0.45, 0.05, {px}, {py}, PCB_T, P["gold"], 16)')
        pads.append(f'kit.pin_anchor("{pid}", {px}, {py}, PCB_T + 0.6)')
    top_lines, top_anchor = [], []
    for tid, w, d, h, x, y, m in tops:
        top_lines.append(f'kit.box("{tid}", {w}, {d}, {h}, {x}, {y}, PCB_T, P["{m}"], 0.2)')
        top_anchor.append(f'kit.part_anchor("{tid}", {x}, {y}, PCB_T + {h})')
    build = f'''"""{name}. Units: mm, Z up, board bottom at z=0.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The nine Atomic-Bus positions are placed in a 2 x 5 grid along the board's length, by eye; the docs give the
pin order, not the spacing. The parts on the board are simple boxes placed by eye: approximate."""
import kit
kit.start()
P = kit.palette()
W, D, H = {W}, {D}, {H}
PCB_T = {PCB_T}
kit.box("pcb", W, D, PCB_T, 0, 0, 0, P["pcb"], 0.2)
{chr(10).join(top_lines)}
{chr(10).join(top_anchor)}
{chr(10).join(pads)}
kit.export()
'''
    ids = [p["id"] for p in pins]
    wires = ([{"pin": "3V3", "to": f"{ESP}:J2_1"}] if "3V3" in ids else []) +             ([{"pin": "GND", "to": f"{ESP}:J3_1"}] if "GND" in ids else [])
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces),
                camera=[round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34],
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas,
                model_notes=(f"Overall size {W} x {D} x {H} mm is exact, from the docs Product Size. "
                             "The nine Atomic-Bus pins are the docs' PinMap table in its order (odd numbers on the right, "
                             "even on the left; the docs leave the top-left position blank). Their spacing and the parts "
                             "on the board are placed by eye. " + notes).strip(),
                sources=[docs_src],
                code=dict(title=title, fqbn=ESP_FQBN, libraries=[]),
                wiring=wires)
    emit(cid, build, data, sname, stext)


def gnd():
    return ("GND", "gnd", "Ground on the Atomic bus (docs PinMap, bus position 8).", {})


def v33():
    return ("3V3", "power", "3.3 V on the Atomic bus (docs PinMap, bus position 1).", dict(accepts=[3.3, 3.3]))


def v5():
    return ("5V", "power", "5 V on the Atomic bus (docs PinMap, bus position 6). The Atom host supplies it.",
            dict(accepts=[5.0, 5.0]))


def nc():
    return ("NC", None, None, {})


def bus_sig(label, text):
    return (label, "io", text, dict(drives_v=0))


def tmpl(title, body):
    return f"""// {title}
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
{body}
"""


# ------------------------------------------------------------------ 1. CAN
atomic(
    cid="m5-atomic-can-base", name="M5Stack Atomic CAN Base", slug="Atomic_CAN_Base",
    summary="A CAN bus transceiver base for the Atom hosts: a CA-IS3050G transceiver with a built-in isolated DC-DC, on an HT3.96-4P terminal.",
    specs=[("SKU", "A103"), ("CAN transceiver", "CA-IS3050G"), ("Maximum rate", "1Mbps"), ("Supported nodes", "110"),
           ("Low loop delay", "150ns"), ("Common-mode voltage", "-12V ~ 12V"), ("External port", "HT3.96-4P"),
           ("Product Size", "24 x 48 x 18mm")],
    size=(48, 24, 18),
    bus=[v33(), nc(), bus_sig("CAN_TX", "CAN transmit from the Atom host (docs PinMap, bus position 3)."), nc(),
         bus_sig("CAN_RX", "CAN receive to the Atom host (docs PinMap, bus position 5)."), v5(), nc(), gnd(), nc()],
    tops=[("ca", 14, 14, 3, 12, 0, "ic"), ("terminal", 12, 14, 8, -14, 0, "white")],
    parts=[("ca", "CA-IS3050G CAN transceiver", "The CAN transceiver with a built-in isolated DC-DC (docs). Its outputs go to the external terminal."),
           ("terminal", "HT3.96-4P terminal", "The external CAN port (docs: HT3.96-4P). Connect the CAN bus here.")],
    gotchas=["The docs give the common-mode range as -12V to 12V and the rate as up to 1Mbps. The host's CAN driver must be set to a rate the bus uses; the example here uses 500 kbps.",
             "The base is for an Atom host only: it does not plug into an Uno or a Dev board."],
    title="Atomic CAN Base: send and receive one CAN frame",
    sname="atomic_can_base_frame",
    stext=tmpl("Atomic CAN Base: sends and reads one CAN frame with the ESP32 TWAI driver (built into the ESP-IDF core).",
               """#include "driver/twai.h"

// Set these to the Atom host's pins for CAN_TX and CAN_RX (from the docs host table). 500 kbps is an example rate.
#define CAN_TX_PIN 21
#define CAN_RX_PIN 22

void setup() {
  Serial.begin(115200);
  twai_general_config g = TWAI_GENERAL_CONFIG_DEFAULT((gpio_num_t)CAN_TX_PIN, (gpio_num_t)CAN_RX_PIN, TWAI_MODE_NORMAL);
  twai_timing_config t = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  twai_driver_install(&g, &t, &f);
  twai_start();
}

void loop() {
  twai_message_t msg;
  msg.identifier = 0x123;
  msg.data_length_code = 2;
  msg.data[0] = 0xAB;
  msg.data[1] = 0xCD;
  twai_transmit(&msg, pdMS_TO_TICKS(100));
  if (twai_receive(&msg, pdMS_TO_TICKS(100)) == ESP_OK) {
    Serial.printf("rx id 0x%X len %d\\n", msg.identifier, msg.data_length_code);
  }
  delay(1000);
}"""))

# ------------------------------------------------------------------ 2. GPS v2.0
atomic(
    cid="m5-atomic-gps-base-v2", name="M5Stack Atomic GPS Base v2.0", slug="Atomic_GPS_Base_v2.0",
    summary="A GNSS receiver base for the Atom hosts: an ATGM336H-6N module with an AT6668 chip, an AT2659 low-noise amplifier and a ceramic antenna.",
    specs=[("SKU", "A134-V2"), ("SoC", "ATGM336H-6N-74 module @AT6668"), ("Positioning accuracy", "<1.5m (CEP50)"),
           ("Channels", "50"), ("Output frequency", "1Hz (max 10Hz)"), ("Cold start", "23s"), ("Hot start", "1s"),
           ("Product Size", "48.0 x 24.0 x 17.5 mm")],
    size=(48, 24, 17.5),
    bus=[nc(), nc(), bus_sig("UART_TX", "UART line (docs PinMap, bus position 3). Direction as the docs name it."), nc(),
         bus_sig("UART_RX", "UART line (docs PinMap, bus position 5). Direction as the docs name it."), v5(),
         bus_sig("RST", "Reset line on the bus (docs PinMap, bus position 7)."), gnd(), nc()],
    tops=[("gnss", 18, 18, 2.5, -8, 2, "ceramic"), ("lna", 4, 4, 1.0, 9, 6, "ic")],
    parts=[("gnss", "ATGM336H-6N module (AT6668)", "The GNSS receiver module with a ceramic antenna (docs: ATGM336H-6N-74 module @AT6668)."),
           ("lna", "AT2659 low-noise amplifier", "The low-noise amplifier stage (docs).")],
    gotchas=["The docs give the update rate as 1Hz, up to 10Hz. Reads at 10Hz need the host to set the module's rate; the example does not change it.",
             "Cold start is 23 seconds per the docs: the first fix from a cold start takes that long outdoors."],
    title="Atomic GPS Base v2.0: read NMEA sentences",
    sname="atomic_gps_v2_nmea",
    stext=tmpl("Atomic GPS Base v2.0: prints the NMEA sentences the GNSS module sends on its UART.",
               """// Set RX_PIN and TX_PIN to the Atom host's UART pins for UART_RX and UART_TX (docs host table).
// 115200 baud is the rate used here; the docs' Arduino example is the reference for the rate.
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial gps(1);

void setup() {
  Serial.begin(115200);
  gps.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}"""))

# ------------------------------------------------------------------ 3. HDriver
atomic(
    cid="m5-atomic-hdriver-base", name="M5Stack Atomic HDriver Base", slug="Atomic_HDriver_Base",
    summary="An H-bridge motor driver base for the Atom hosts: a DRV8876 driver that runs a DC motor from 9 to 24 V.",
    specs=[("SKU", "A092"), ("Motor driver", "DRV8876PWPR"), ("Input voltage", "DC 9~24V"),
           ("Output current", "1.5A typical, 2A peak"), ("Logic input", "3.3V logic input"),
           ("External port", "HT3.96-4P"), ("Product Size", "48 x 24 x 17.5mm")],
    size=(48, 24, 17.5),
    bus=[v33(), nc(), bus_sig("FAULT", "Driver fault output on the bus (docs PinMap, bus position 3)."), nc(),
         bus_sig("IN1", "Driver input 1 (docs PinMap, bus position 5)."), v5(),
         bus_sig("IN2", "Driver input 2 (docs PinMap, bus position 7)."), gnd(),
         bus_sig("VIN_1_10", "Bus position 9, named VIN-1/10 by the docs. The docs do not explain it, so the example does not use it.")],
    tops=[("drv", 6, 6, 1.5, 0, 0, "ic"), ("terminal", 12, 14, 8, -14, 0, "white")],
    parts=[("drv", "DRV8876PWPR driver", "The H-bridge motor driver chip (docs: DRV8876PWPR Datasheet)."),
           ("terminal", "HT3.96-4P terminal", "The motor and supply terminal (docs: 1 x HT3.96-4P terminal).")],
    gotchas=["The docs list 3.3V logic inputs: the IN1, IN2 and FAULT pins are 3.3 V signals from the Atom host, not 5 V.",
             "The motor supply is DC 9 to 24 V on the terminal; the Atom host does not power the motor."],
    title="Atomic HDriver Base: run a motor forward and back",
    sname="atomic_hdriver_motor",
    stext=tmpl("Atomic HDriver Base: drives a DC motor through IN1 and IN2 (3.3 V logic from the host).",
               """// Set IN1_PIN and IN2_PIN to the Atom host's pins for IN1 and IN2 (docs host table).
#define IN1_PIN 21
#define IN2_PIN 22

void setup() {
  pinMode(IN1_PIN, OUTPUT);
  pinMode(IN2_PIN, OUTPUT);
}

void loop() {
  digitalWrite(IN2_PIN, LOW);
  digitalWrite(IN1_PIN, HIGH);   // forward
  delay(1000);
  digitalWrite(IN1_PIN, LOW);    // coast
  delay(500);
  digitalWrite(IN2_PIN, HIGH);   // reverse
  delay(1000);
  digitalWrite(IN2_PIN, LOW);
  delay(500);
}"""),
    interfaces=("GPIO",), category="output")

# ------------------------------------------------------------------ 4. PoE
atomic(
    cid="m5-atomic-poe-base", name="M5Stack Atomic PoE Base", slug="Atomic_PoE_Base",
    summary="An Ethernet base for the Atom hosts: a W5500 controller with a 10/100 PHY and power from the Ethernet port (IEEE 802.3af PoE).",
    specs=[("SKU", "A091"), ("Ethernet chip", "W5500"), ("PoE standard", "IEEE802.3 AF"),
           ("Hardware sockets", "8 independent"), ("Product Size", "64.0 x 24.0 x 17.5mm"), ("Product Weight", "17g")],
    size=(64, 24, 17.5),
    bus=[v33(), nc(), bus_sig("SPI_CLK", "SPI clock to the W5500 (docs PinMap, bus position 3)."), nc(),
         bus_sig("CS", "SPI chip select (docs PinMap, bus position 5)."), v5(),
         bus_sig("SPI_MISO", "SPI data from the W5500 (docs PinMap, bus position 7)."), gnd(),
         bus_sig("SPI_MOSI", "SPI data to the W5500 (docs PinMap, bus position 9).")],
    tops=[("w5500", 8, 8, 1.2, -18, 0, "ic"), ("rj45", 16, 14, 13, 18, 0, "plastic")],
    parts=[("w5500", "W5500 Ethernet controller", "The hardwired TCP/IP Ethernet controller (docs: W5500)."),
           ("rj45", "Ethernet (RJ45) port", "The Ethernet socket that also carries PoE power (docs: PoE power method).")],
    gotchas=["The docs' PoE method uses the idle pins of the 10M/100M Ethernet and the J4/J5 and J7/J8 pads; this model does not show those routes.",
             "The docs list 8 independent sockets: a sketch that opens more than one socket must share them."],
    title="Atomic PoE Base: serve a text page over Ethernet",
    sname="atomic_poe_http",
    stext=tmpl("Atomic PoE Base: the W5500 needs the host's SPI pins. This sketch shows the library call sequence.",
               """// Library: Ethernet.h with the W5500 driver (the docs' PoE example uses the W5500 library).
// Set CS_PIN to the Atom host's pin for CS (docs host table). SCK, MISO and MOSI use the host's SPI pins.
#include <SPI.h>
#include <Ethernet.h>

#define CS_PIN 21

EthernetServer server(80);

void setup() {
  Serial.begin(115200);
  Ethernet.init(CS_PIN);
  byte mac[] = {0xDE, 0xAD, 0xBE, 0xEF, 0x00, 0x01};
  Ethernet.begin(mac);
  server.begin();
  Serial.println(Ethernet.localIP());
}

void loop() {
  EthernetClient client = server.available();
  if (client) {
    client.println("HTTP/1.1 200 OK");
    client.println("Content-Type: text/plain");
    client.println();
    client.println("hello from the Atomic PoE Base");
    client.stop();
  }
}"""),
    interfaces=("SPI", "Ethernet"), category="module")

# ------------------------------------------------------------------ 5. PWM
atomic(
    cid="m5-atomic-pwm-base", name="M5Stack Atomic PWM Base", slug="Atomic_PWM_Base",
    summary="A single-channel PWM output base for the Atom hosts: an FDD8447L MOSFET switches up to 100 W from a 12 to 24 V supply.",
    specs=[("SKU", "A114"), ("Driver chip", "EG27324"), ("MOSFET", "FDD8447L"), ("Maximum output power", "100W"),
           ("Input voltage", "DC 12V-24V"), ("Number of channels", "1"), ("Built-in DC-DC", "12V->5V"),
           ("Product Size", "24.0 x 48.0 x 18.0mm")],
    size=(48, 24, 18),
    bus=[v33(), nc(), bus_sig("PWM", "PWM input from the host (docs PinMap, bus position 3)."), nc(), nc(), v5(), nc(),
         gnd(), nc()],
    tops=[("mosfet", 8, 8, 2.5, -12, 0, "ic"), ("terminal", 12, 14, 8, 14, 0, "white")],
    parts=[("mosfet", "FDD8447L MOSFET", "The high-power switch that drives the output (docs: FDD8447L)."),
           ("terminal", "HT3.96-4P terminal", "The load terminal and the DC 12 to 24 V input (docs: 1 x HT3.96-4P Terminal).")],
    gotchas=["The docs give 12 V at 100 W as the output capability: the supply and the load must suit that. The base is not a 5 V output.",
             "The PWM input is a logic signal from the Atom host; the driver's output is the switched supply, not a logic level."],
    title="Atomic PWM Base: fade a 12 V load",
    sname="atomic_pwm_fade",
    stext=tmpl("Atomic PWM Base: sets the duty cycle of the PWM input from the host.",
               """// Set PWM_PIN to the Atom host's pin for PWM (docs host table).
#define PWM_PIN 21

void setup() {
  ledcAttach(PWM_PIN, 1000, 8);   // 1 kHz, 8-bit: an example rate, the docs do not give one
}

void loop() {
  for (int duty = 0; duty <= 255; duty += 5) {
    ledcWrite(PWM_PIN, duty);
    delay(20);
  }
  for (int duty = 255; duty >= 0; duty -= 5) {
    ledcWrite(PWM_PIN, duty);
    delay(20);
  }
}"""),
    interfaces=("PWM",), category="output")

# ------------------------------------------------------------------ 6. QRCode2
atomic(
    cid="m5-atomic-qrcode2-base", name="M5Stack Atomic QRCode2 Base", slug="Atomic_QRCode2_Base",
    summary="A 1D and 2D code scanner base for the Atom hosts: a 640 x 480 CMOS module that reads QR codes, PDF417, Data Matrix and 14 barcode types over UART.",
    specs=[("SKU", "A133-B"), ("Sensor", "640x480 CMOS@M14 module"), ("Communication", "UART@115200"),
           ("Field of view", "Horizontal 34°, Vertical 28°"), ("Standby current", "DC 5V/116.57mA"),
           ("Operating current (with Atom-Lite)", "DC 5V/174.18mA"), ("Product Size", "48 x 24 x 17.5mm")],
    size=(48, 24, 17.5),
    bus=[v33(), nc(), bus_sig("UART_RX", "UART receive for scan data (docs PinMap, bus position 3)."), nc(),
         bus_sig("UART_TX", "UART transmit for scan commands (docs PinMap, bus position 5)."), v5(),
         bus_sig("TRIG", "Trigger input (docs PinMap, bus position 7)."), gnd(), nc()],
    tops=[("camera", 10, 10, 6, 10, 0, "plastic"), ("buzz", 6, 6, 2, -12, 0, "ic")],
    parts=[("camera", "640 x 480 CMOS scan module", "The scan head (docs: 640x480 CMOS@M14 module)."),
           ("buzz", "Buzzer and LED", "The base has a buzzer and an indicator (docs say it integrates a buzzer).")],
    gotchas=["The docs give the UART as 115200 baud. The base's power draw is about 175 mA with an Atom-Lite (docs), more than the Atom alone.",
             "The docs list QR, PDF417 and Data Matrix as 2D codes. Reading range depends on the table the docs give; this model does not use it."],
    title="Atomic QRCode2 Base: print each scanned code",
    sname="atomic_qrcode2_read",
    stext=tmpl("Atomic QRCode2 Base: prints each code the scanner reads, from its UART at 115200 baud.",
               """// Set RX_PIN and TX_PIN to the Atom host's UART pins for UART_RX and UART_TX (docs host table).
// TRIG_PIN: the host pin wired to TRIG on the bus. Pull it high while idle.
#define RX_PIN 21
#define TX_PIN 22
#define TRIG_PIN 23

HardwareSerial scanner(1);

void setup() {
  Serial.begin(115200);
  scanner.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, HIGH);
}

void loop() {
  while (scanner.available()) {
    Serial.write(scanner.read());
  }
}"""),
    interfaces=("UART",), category="sensor")

# ------------------------------------------------------------------ 7. RS232
atomic(
    cid="m5-atomic-rs232-base", name="M5Stack Atomic RS232 Base", slug="Atomic_RS232_Base",
    summary="A TTL to RS-232 level converter base for the Atom hosts: a MAX232 chip with an AOZ1282CI DC-DC, on a VH-3.96 4P external port.",
    specs=[("SKU", "A136"), ("Level conversion chip", "MAX232"), ("DC-DC", "AOZ1282CI"),
           ("External port", "VH-3.96 4P"), ("Product Size", "24.0 x 48.0 x 18.0mm"), ("Product Weight", "9.4g")],
    size=(48, 24, 18),
    bus=[v33(), nc(), bus_sig("UART_RX", "UART receive from the RS-232 side (docs PinMap, bus position 3)."), nc(),
         bus_sig("UART_TX", "UART transmit to the RS-232 side (docs PinMap, bus position 5)."), v5(), nc(), gnd(), nc()],
    tops=[("max232", 8, 8, 1.5, -12, 0, "ic"), ("terminal", 12, 14, 8, 14, 0, "white")],
    parts=[("max232", "MAX232 level converter", "The RS-232 level converter chip (docs: MAX232)."),
           ("terminal", "VH-3.96 4P port", "The RS-232 connector (docs: External Port VH-3.96 4P).")],
    gotchas=["The bus UART is TTL level and the port is RS-232 level: never connect the port straight to a 3.3 V or 5 V pin.",
             "The docs give no baud rate for this base's example: match the rate of the device on the other end."],
    title="Atomic RS232 Base: echo RS-232 data to the PC",
    sname="atomic_rs232_echo",
    stext=tmpl("Atomic RS232 Base: passes UART data between the Atom and the RS-232 device.",
               """// Set RX_PIN and TX_PIN to the Atom host's UART pins (docs host table). 9600 baud is an example rate.
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial rs(1);

void setup() {
  Serial.begin(115200);
  rs.begin(9600, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  while (rs.available()) Serial.write(rs.read());
  while (Serial.available()) rs.write(Serial.read());
}"""),
    interfaces=("UART",), category="module")

# ------------------------------------------------------------------ 8. RS485
atomic(
    cid="m5-atomic-rs485-base", name="M5Stack Atomic RS485 Base", slug="Atomic_RS485_Base",
    summary="A TTL to RS-485 converter base for the Atom hosts: an SP3485EE transceiver with an AOZ1282CI DC-DC, which takes 6 to 24 V on its port.",
    specs=[("SKU", "A131"), ("Level conversion IC", "SP3485EE"), ("DC-DC", "A0Z1282CI"),
           ("Level conversion", "6 ~ 24V -> 5V"), ("External port", "VH-3.96 4P"), ("Product Size", "24.0 x 48.0 x 18.0mm"),
           ("Product Weight", "9.9g")],
    size=(48, 24, 18),
    bus=[v33(), nc(), bus_sig("RS485_RX", "RS-485 receive to the Atom host (docs PinMap, bus position 3)."), nc(),
         bus_sig("RS485_TX", "RS-485 transmit from the Atom host (docs PinMap, bus position 5)."), v5(), nc(), gnd(), nc()],
    tops=[("sp3485", 8, 8, 1.5, -12, 0, "ic"), ("terminal", 12, 14, 8, 14, 0, "white")],
    parts=[("sp3485", "SP3485EE transceiver", "The RS-485 transceiver chip (docs: SP3485EE)."),
           ("terminal", "VH-3.96 4P port", "The RS-485 bus connector (docs: External Port VH-3.96 4P).")],
    gotchas=["The docs' level conversion is 6 to 24 V on the port to 5 V on the converter side. The Atom's own pins stay at 3.3 V logic.",
             "The docs' PinMap has no direction-control pin for this base: the sketch uses the two data lines only."],
    title="Atomic RS485 Base: send a frame and read the reply",
    sname="atomic_rs485_frame",
    stext=tmpl("Atomic RS485 Base: sends a frame and reads the reply on the RS-485 bus.",
               """// Set RX_PIN and TX_PIN to the Atom host's pins for RS485_RX and RS485_TX (docs host table).
#define RX_PIN 21
#define TX_PIN 22

HardwareSerial rs(1);

void setup() {
  Serial.begin(115200);
  rs.begin(9600, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  rs.print("ping\\r\\n");
  delay(500);
  while (rs.available()) Serial.write(rs.read());
  delay(1000);
}"""),
    interfaces=("UART",), category="module")

# ------------------------------------------------------------------ 9. SPK
atomic(
    cid="m5-atomic-spk-base", name="M5Stack Atomic SPK Base", slug="Atomic_SPK_Base",
    summary="An audio output base for the Atom hosts: an NS4168 class-D amplifier on an I2S input, with a 3.5 mm jack and a 1 W speaker.",
    specs=[("SKU", "A098"), ("Amplifier chip", "NS4168"), ("Amplifier output", "1W (VDD=3.3V)"),
           ("Sampling rate", "8kHz ~ 96kHz"), ("Headphone jack", "3.5mm"), ("Speaker interface", "1.25mm-2P"),
           ("Speaker power", "1W @ 8Ω"), ("Product Size", "24.0 x 48.0 x 18.0mm")],
    size=(48, 24, 18),
    bus=[v33(), bus_sig("LRCLK", "I2S word clock from the host (docs PinMap, bus position 2)."),
         bus_sig("BLCK", "I2S bit clock from the host (docs PinMap, bus position 3)."),
         bus_sig("DATA", "I2S data from the host (docs PinMap, bus position 4)."),
         bus_sig("SPI_MOSI", "Bus position 5 (docs name it SPI_MOSI). The base's I2S input uses the lines above."),
         v5(), bus_sig("SPI_CLK", "Bus position 7 (docs name it SPI_CLK)."), gnd(),
         bus_sig("SPI_MISO", "Bus position 9 (docs name it SPI_MISO).")],
    tops=[("ns4168", 6, 6, 1.2, -12, 0, "ic"), ("jack", 8, 10, 7, 14, 0, "plastic")],
    parts=[("ns4168", "NS4168 amplifier", "The I2S input class-D amplifier (docs: NS4168)."),
           ("jack", "3.5 mm headphone jack", "The audio jack (docs: Headphone Jack 3.5mm).")],
    gotchas=["The docs give the amplifier output as 1W at VDD = 3.3V. The 1 W speaker is the base's own; a louder output needs a different speaker.",
             "The base takes I2S digital audio, not analog: the host needs an I2S output, as the sketch makes."],
    title="Atomic SPK Base: play a tone over I2S",
    sname="atomic_spk_tone",
    stext=tmpl("Atomic SPK Base: writes a square-wave tone into the I2S output the NS4168 reads.",
               """#include <driver/i2s.h>

// Set these to the Atom host's pins for LRCLK, BLCK and DATA (docs host table).
#define I2S_LRCLK 21
#define I2S_BLCK  22
#define I2S_DATA  23

void setup() {
  i2s_config_t cfg = {};
  cfg.mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX);
  cfg.sample_rate = 16000;     // inside the docs' 8 kHz to 96 kHz range
  cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  cfg.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  cfg.dma_buf_count = 4;
  cfg.dma_buf_len = 256;
  i2s_driver_install(I2S_NUM_0, &cfg, 0, NULL);
  i2s_pin_config_t pins = {};
  pins.bck_io_num = I2S_BLCK;
  pins.ws_io_num = I2S_LRCLK;
  pins.data_out_num = I2S_DATA;
  pins.data_in_num = I2S_PIN_NO_CHANGE;
  i2s_set_pin(I2S_NUM_0, &pins);
}

void loop() {
  static int16_t buf[256];
  static int phase = 0;
  for (int i = 0; i < 256; i++) {
    buf[i] = ((phase / 40) & 1) ? 6000 : -6000;   // about 200 Hz square wave
    phase++;
  }
  size_t written = 0;
  i2s_write(I2S_NUM_0, buf, sizeof(buf), &written, portMAX_DELAY);
}"""),
    interfaces=("I2S",), category="output")

# ------------------------------------------------------------------ 10. Stepmotor
atomic(
    cid="m5-atomic-stepmotor-base", name="M5Stack Atomic Stepmotor Base", slug="Atomic_Stepmotor_Base",
    summary="A stepper motor driver base for the Atom hosts: a DRV8825 driver that steps a motor in up to 1/32 steps at up to 1.2 A.",
    specs=[("SKU", "A132"), ("Driver chip", "DRV8825"), ("Subdivision", "Up to 1/32"), ("Output current", "Up to 1.2A"),
           ("Supply voltage", "9V ~ 18V"), ("Interface", "KF128L 2.54 6P"), ("Product Size", "48 x 24 x 18mm")],
    size=(48, 24, 18),
    bus=[v33(), bus_sig("RESET", "Driver reset line (docs PinMap, bus position 2)."),
         bus_sig("EN", "Driver enable line (docs PinMap, bus position 3)."),
         bus_sig("FAULT", "Driver fault output (docs PinMap, bus position 4)."),
         bus_sig("STEP", "Step pulse input (docs PinMap, bus position 5)."), v5(),
         bus_sig("DIR", "Direction input (docs PinMap, bus position 7)."), gnd(),
         bus_sig("PWR_ADC", "Bus position 9 (docs name it PWR-ADC).")],
    tops=[("drv8825", 8, 8, 1.5, -12, 0, "ic"), ("terminal", 12, 10, 8, 14, 0, "white")],
    parts=[("drv8825", "DRV8825 stepper driver", "The stepper driver chip (docs: DRV8825)."),
           ("terminal", "KF128L 6P terminal", "The motor connector (docs: Interface KF128L 2.54 6P).")],
    gotchas=["The docs give the supply as 9 V to 18 V: the motor and driver need that supply, not the Atom's 5 V.",
             "The microstep setting is the DIP switch on the base (docs DIP Switch table); the example does not change it."],
    title="Atomic Stepmotor Base: step one revolution",
    sname="atomic_stepmotor_rev",
    stext=tmpl("Atomic Stepmotor Base: one revolution of a 200-step motor using STEP and DIR.",
               """// Set STEP_PIN and DIR_PIN to the Atom host's pins for STEP and DIR (docs host table).
// 200 steps per turn is a typical 1.8 degree motor. The DIP switch sets the real count per turn.
#define STEP_PIN 21
#define DIR_PIN  22

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(DIR_PIN, HIGH);
}

void loop() {
  for (int i = 0; i < 200; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(800);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(800);
  }
  delay(1000);
}"""),
    interfaces=("GPIO",), category="output")
