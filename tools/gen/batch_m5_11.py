"""Batch: M5Stack Atomic Bases (2) and Hats (8), round 15, group m5more (file 2 of 4).

Every name, SKU, Product Size, pin name and spec below was copied from the product's page on docs.m5stack.com
(downloaded with curl, read as text). The Atomic-Bus helper (atomic, bus pin kinds) and the emit wrapper come from
batch_m5_10.py: importing it also rewrites that file's ten parts with the same content.
The Hat-Bus pin numbers are the docs' PinMap table (CONNECTOR VIEW), in order 1 to 8. The hats plug onto an M5StickC
(an ESP32 host, modelled as esp32-devkitc), so the wiring here is power and GND only.
"""
import re
from common import S, pin, emit as _emit
from batch_m5_10 import atomic, v33, v5, gnd, nc, bus_sig, tmpl, ESP, ESP_FQBN, DOCS, PCB_T, ident


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor in the body lines gets one on top of the case."""
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 6.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)


def hat(*, cid, name, slug, summary, specs, size, bus, tops, parts, gotchas, title, sname, stext,
        interfaces, category="module", notes=""):
    """bus: eight (label, kind, text, opts) tuples in Hat-Bus PinMap order 1..8. label 'NC' = not connected."""
    W, D, H = size
    docs_src = S(f"M5Stack docs: {name}", DOCS + "hat/" + slug,
                 "SKU, Product Size, specifications and the Hat-Bus PinMap table read from this page")
    pins, pads, used = [], [], set()
    n_bus = len(bus)
    for n, (label, kind, text, opts) in enumerate(bus, start=1):
        x = round((n - (n_bus + 1) / 2) * 2.54, 2)
        y = round(-D / 2 + 2.5, 2)
        if label == "NC":
            pid = f"NC_{n}"
            pins.append(pin(pid, "NC", "nc", f"Hat-Bus position {n}: not connected (docs PinMap: NC)."))
        else:
            pid = ident(label)
            if pid in used:
                pid = f"{pid}_{n}"
            used.add(pid)
            pins.append(pin(pid, label, kind, text, [f"hat-bus {n}"], **dict(opts)))
        pads.append(f'kit.cyl("pad_{n}", 0.45, 0.05, {x}, {y}, PCB_T, P["gold"], 16)')
        pads.append(f'kit.pin_anchor("{pid}", {x}, {y}, PCB_T + 0.6)')
    top_lines, top_anchor = [], []
    for tid, w, d, h, x, y, m in tops:
        top_lines.append(f'kit.box("{tid}", {w}, {d}, {h}, {x}, {y}, PCB_T, P["{m}"], 0.2)')
        top_anchor.append(f'kit.part_anchor("{tid}", {x}, {y}, PCB_T + {h})')
    build = f'''"""{name}. Units: mm, Z up, board bottom at z=0.
Overall size {W} x {D} x {H} mm: exact, from the Product Size line on the M5Stack docs page.
The eight Hat-Bus pins are placed along the bottom edge in the docs' order; their spacing is approximate.
The parts on the board are simple boxes placed by eye: approximate."""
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
    wires = ([{"pin": "3V3", "to": f"{ESP}:J2_1"}] if "3V3" in ids else []) + \
            ([{"pin": "GND", "to": f"{ESP}:J3_1"}] if "GND" in ids else [])
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces),
                camera=[round(max(W, D) * 0.8 + 8, 1), round(max(W, D) * 1.5, 1), 34],
                specs=[list(s) for s in specs], pins=pins,
                parts=[dict(id=t[0], name=t[1], text=t[2]) for t in parts],
                gotchas=gotchas,
                model_notes=(f"Overall size {W} x {D} x {H} mm is exact, from the docs Product Size. "
                             "The Hat-Bus pins are the docs' PinMap table in its order, placed along the bottom edge by eye. "
                             "The parts on the board are placed by eye. " + notes).strip(),
                sources=[docs_src],
                code=dict(title=title, fqbn=ESP_FQBN, libraries=[]),
                wiring=wires)
    emit(cid, build, data, sname, stext)


def ftext(label):
    return label


def bus3(label, kind, text, **opts):
    return (label, kind, text, opts)


def sig_in(label, text):
    return (label, "sig_in", text, {})


def sig_out(label, text):
    return (label, "sig_out", text, dict(drives_v=0))


def io(label, text):
    return (label, "io", text, dict(drives_v=0))


def hgnd():
    return ("GND", "gnd", "Ground on the Hat-Bus (docs PinMap).", {})


def h5v(label="5V", text="5 V on the Hat-Bus (docs PinMap)."):
    return (label, "power", text, dict(accepts=[5.0, 5.0]))


def h33():
    return ("3V3", "power", "3.3 V on the Hat-Bus (docs PinMap).", dict(accepts=[3.3, 3.3]))


def hnc():
    return ("NC", None, None, {})


def sketch_note(title, body):
    return f"""// {title}
// Hat on an M5StickC (ESP32). The pins below are the Hat-Bus names from the docs; the GPIO numbers are set by the
// defines, so check them against the M5StickC pin table on the docs before you wire anything.
{body}
"""


# ------------------------------------------------------------------ Atomic bases (the other two)
atomic(
    cid="m5-atomic-tfcard-base", name="M5Stack Atomic TFCard Base", slug="Atomic_TFCard_Base",
    summary="A microSD card reader base for the Atom hosts: a self-ejecting slot that reads and writes TF cards up to 16 GB over SPI.",
    specs=[("SKU", "A135"), ("Supported type", "16GB FAT/FAT32 microSD"), ("Product Size", "48 x 24 x 18mm"),
           ("Product Weight", "8.8g")],
    size=(48, 24, 18),
    bus=[v33(), nc(), nc(), nc(),
         bus_sig("SPI_MOSI", "SPI data to the card (docs PinMap, bus position 5)."), v5(),
         bus_sig("SPI_CLK", "SPI clock to the card (docs PinMap, bus position 7)."), gnd(),
         bus_sig("SPI_MISO", "SPI data from the card (docs PinMap, bus position 9).")],
    tops=[("slot", 14, 14, 3, -12, 0, "plastic"), ("eject", 6, 6, 4, 14, 0, "white")],
    parts=[("slot", "microSD card slot", "The self-ejecting TF (microSD) card slot (docs: Atomic TF-Card Reader)."),
           ("eject", "Eject mechanism", "The push-to-eject part of the slot (docs: self-ejecting card slot).")],
    gotchas=["The docs support FAT and FAT32 cards up to 16GB. Larger cards are not listed as supported.",
             "The docs' PinMap leaves bus positions 2, 3 and 4 blank: no signal is used there."],
    title="Atomic TFCard Base: write and read a file on a microSD card",
    sname="atomic_tfcard_file",
    stext=tmpl("Atomic TFCard Base: writes a text file to the card and reads it back (SD library on the host).",
               """// Library: SD (the ESP32 core includes it). Set CS_PIN to the host pin wired to the base's card chip select.
// The docs' bus has MOSI, CLK and MISO on positions 5, 7 and 9; the chip select is not one of the bus pins, so set it.
#include <SPI.h>
#include <SD.h>

#define CS_PIN 4

void setup() {
  Serial.begin(115200);
  if (!SD.begin(CS_PIN)) {
    Serial.println("No card found: check the slot and FAT/FAT32 format.");
    return;
  }
  File f = SD.open("/test.txt", FILE_WRITE);
  if (f) {
    f.println("hello from the Atomic TFCard Base");
    f.close();
  }
  f = SD.open("/test.txt");
  while (f && f.available()) Serial.write(f.read());
  if (f) f.close();
}

void loop() {}"""),
    interfaces=("SPI",), category="module")

atomic(
    cid="m5-atomic-port-abc-base", name="M5Stack Atomic Port ABC Base", slug="Atomic_Port_ABC_Base",
    summary="A Grove port expansion base for the Atom hosts: three Grove ports (PORT A, B and C) for I2C, UART and GPIO Units.",
    specs=[("SKU", "A130"), ("Supported sensor interfaces", "I2C, UART, GPIO"),
           ("Supported ATOM models", "Atom-Matrix, Atom-Lite, ATOMS3, AtomS3-Lite"), ("Product Size", "64 x 24 x 29mm"),
           ("Product Weight", "5g")],
    size=(64, 24, 29),
    bus=[v33(), bus_sig("PORT.A", "Grove PORT A signal on bus position 2 (docs PinMap label: PORT.A)."),
         bus_sig("PORT.C", "Grove PORT C signal on bus position 3 (docs PinMap label: PORT.C)."),
         bus_sig("PORT.A", "Grove PORT A signal on bus position 4 (docs PinMap label: PORT.A)."),
         bus_sig("PORT.C", "Grove PORT C signal on bus position 5 (docs PinMap label: PORT.C)."),
         v5(),
         bus_sig("PORT.B", "Grove PORT B signal on bus position 7 (docs PinMap label: PORT.B)."),
         gnd(),
         bus_sig("PORT.B", "Grove PORT B signal on bus position 9 (docs PinMap label: PORT.B).")],
    tops=[("grove_a", 10, 14, 7, -20, 0, "white"), ("grove_b", 10, 14, 7, 0, 0, "white"),
          ("grove_c", 10, 14, 7, 20, 0, "white")],
    parts=[("grove_a", "Grove port PORT A", "The PORT A Grove socket on the base (docs: PORT A/B/C, I2C/GPIO/UART)."),
           ("grove_b", "Grove port PORT B", "The PORT B Grove socket on the base."),
           ("grove_c", "Grove port PORT C", "The PORT C Grove socket on the base.")],
    gotchas=["The docs' PinMap uses the same label for two bus positions (PORT.A on 2 and 4, PORT.C on 3 and 5, PORT.B on 7 and 9): "
             "which of the two is SDA, SCL, TX or RX depends on the port's use, so the model names them by position.",
             "The docs list I2C, UART and GPIO on the ports: a Unit's cable must match the port's use."],
    title="Atomic Port ABC Base: scan an I2C Unit on PORT A",
    sname="atomic_port_abc_scan",
    stext=tmpl("Atomic Port ABC Base: scans the I2C bus on the PORT A Grove socket.",
               """// Set SDA_PIN and SCL_PIN to the Atom host's pins for PORT A (docs host table).
#include <Wire.h>

#define SDA_PIN 21
#define SCL_PIN 22

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
}

void loop() {
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found 0x");
      Serial.println(addr, HEX);
    }
  }
  Serial.println("---");
  delay(3000);
}"""),
    interfaces=("I2C", "UART", "GPIO"), category="module")


# ------------------------------------------------------------------ Hats
hat(
    cid="m5-hat-18650c", name="M5Stack Hat 18650C", slug="Hat_18650C",
    summary="A battery Hat for the M5StickC: a 2200 mAh 18650 cell that powers the StickC through the Hat-Bus.",
    specs=[("SKU", "U080"), ("Battery", "2200mAh rechargeable battery"), ("Product Size", "150.0 x 24.0 x 24.0mm"),
           ("Net Weight", "90.0g"), ("Fixing", "2 x M2 * 12mm cap head machine screws")],
    size=(150, 24, 24),
    bus=[hgnd(), hnc(), hnc(), hnc(), hnc(), io("BAT", "Battery pin on the Hat-Bus (docs PinMap, position 6)."),
         hnc(), h5v("5V_IN", "5 V input on the Hat-Bus (docs PinMap, position 8: 5V_IN).")],
    tops=[("cell", 140, 22, 22, 0, 0, "steel")],
    parts=[("cell", "18650 lithium cell", "The 2200 mAh rechargeable 18650 cell in the Hat (docs: 2200mAh rechargeable battery).")],
    gotchas=["The docs' Product Size is 150 mm long: the battery is the bulk of the Hat. It sits on the StickC's top slot.",
             "The docs give the Hat-Bus names BAT and 5V_IN only: which way BAT flows is not stated, so the model does not wire it."],
    title="Hat 18650C: report the StickC running from the battery",
    sname="hat_18650c_note",
    stext=sketch_note("Hat 18650C: a battery Hat needs no code. This sketch only shows the StickC running from it.",
                      """void setup() {
  Serial.begin(115200);
  Serial.println("Hat 18650C: powered from the battery; no code needed for the Hat itself.");
}

void loop() {
  delay(5000);
}"""),
    interfaces=("Power",), category="power")

hat(
    cid="m5-hat-cback-nbiot", name="M5Stack Hat CBack NBIoT", slug="Hat_CBack_NBIoT",
    summary="An NB-IoT Hat for the M5StickC: a SIM7020G module with an SMA antenna, driven by AT commands over UART at 115200 bps.",
    specs=[("SKU", "A113"), ("Communication module", "SIM7020G"), ("Communication method", "UART 115200bps"),
           ("Antenna", "SMA antenna"), ("Product Size", "68 x 24 x 21mm")],
    size=(68, 24, 21),
    bus=[hgnd(), hnc(), sig_in("UART_RX", "UART receive on the Hat-Bus (docs PinMap, position 3)."),
         sig_out("UART_TX", "UART transmit on the Hat-Bus (docs PinMap, position 4)."),
         sig_in("PWRKEY", "Power key input on the Hat-Bus (docs PinMap, position 5)."),
         io("BAT", "Battery pin on the Hat-Bus (docs PinMap, position 6)."), h33(), hnc()],
    tops=[("sim7020", 16, 16, 2.5, -16, 0, "ic"), ("sma", 8, 8, 8, 18, 0, "gold")],
    parts=[("sim7020", "SIM7020G module", "The NB-IoT module (docs: SIM7020G, UART 115200bps)."),
           ("sma", "SMA antenna connector", "The external antenna socket (docs: External antenna SMA).")],
    gotchas=["The docs give the link as UART at 115200bps with AT commands. The Hat needs a SIM card and a network plan; the sketch only sends AT.",
             "The Hat's logic is 3.3 V on the Hat-Bus (3V3 on position 7): the StickC's UART is also 3.3 V."],
    title="Hat CBack NBIoT: send AT and read the reply",
    sname="hat_cback_nbiot_at",
    stext=sketch_note("Hat CBack NBIoT: sends AT and prints the module's reply over UART at 115200 bps.",
                      """#define RX_PIN 36   // set to the StickC pin wired to UART_RX (docs: check the StickC pin table)
#define TX_PIN 26   // set to the StickC pin wired to UART_TX

HardwareSerial nb(1);

void setup() {
  Serial.begin(115200);
  nb.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
  delay(1000);
  nb.print("AT\\r\\n");
}

void loop() {
  while (nb.available()) Serial.write(nb.read());
  delay(2000);
  nb.print("AT\\r\\n");
}"""),
    interfaces=("UART",), category="module")

hat(
    cid="m5-hat-cback-nbiot-cn", name="M5Stack Hat CBack NBIoT-CN", slug="Hat_Hat_CBack_NBIoT-CN",
    summary="The China-band NB-IoT Hat for the M5StickC: a SIM7020C module (Cat-NB bands B1, B3, B5 and B8) with an SMA antenna.",
    specs=[("SKU", "A112"), ("Communication module", "SIM7020C"), ("Serial", "UART 115200bps"),
           ("Cat-NB frequency bands", "B1/B3/B5/B8"), ("Data transmission (kbps)", "26.15 (DL)/62.5 (UL)"),
           ("Product Size", "68 * 24 * 21mm")],
    size=(68, 24, 21),
    bus=[hgnd(), hnc(), sig_in("UART_RX", "UART receive on the Hat-Bus (docs PinMap, position 3)."),
         sig_out("UART_TX", "UART transmit on the Hat-Bus (docs PinMap, position 4)."),
         sig_in("PWRKEY", "Power key input on the Hat-Bus (docs PinMap, position 5)."),
         io("BAT", "Battery pin on the Hat-Bus (docs PinMap, position 6)."), h33(), hnc()],
    tops=[("sim7020c", 16, 16, 2.5, -16, 0, "ic"), ("sma", 8, 8, 8, 18, 0, "gold")],
    parts=[("sim7020c", "SIM7020C module", "The NB-IoT module for the Chinese Cat-NB bands (docs: SIM7020C)."),
           ("sma", "SMA antenna connector", "The external antenna socket (docs: External antenna SMA).")],
    gotchas=["The Cat-NB bands are B1, B3, B5 and B8 per the docs; this is not the global Hat (the CBack NBIoT) with its own band list.",
             "The docs' data rates are 26.15 kbps downlink and 62.5 kbps uplink. Use them as the network's limits, not as a throughput promise."],
    title="Hat CBack NBIoT-CN: send AT and read the reply",
    sname="hat_cback_nbiot_cn_at",
    stext=sketch_note("Hat CBack NBIoT-CN: sends AT and prints the module's reply over UART at 115200 bps.",
                      """#define RX_PIN 36   // set to the StickC pin wired to UART_RX
#define TX_PIN 26   // set to the StickC pin wired to UART_TX

HardwareSerial nb(1);

void setup() {
  Serial.begin(115200);
  nb.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
  delay(1000);
  nb.print("AT\\r\\n");
}

void loop() {
  while (nb.available()) Serial.write(nb.read());
  delay(2000);
  nb.print("AT\\r\\n");
}"""),
    interfaces=("UART",), category="module")

hat(
    cid="m5-hat-neoflash", name="M5Stack Hat NeoFlash", slug="Hat_NeoFlash",
    summary="A 126-LED RGB matrix Hat for the M5StickC: WS2812 LEDs driven from one data pin on the Hat-Bus.",
    specs=[("SKU", "U071"), ("Number of RGB LEDs", "126"), ("LED type", "WS2812"), ("Data", "24-bit RGB control data"),
           ("Product size", "58 x 24 x 3mm"), ("Product weight", "2g")],
    size=(58, 24, 3),
    bus=[hgnd(), h5v(), sig_in("DATA", "LED data from the StickC (docs PinMap, position 3: DATA)."), hnc(), hnc(), hnc(),
         hnc(), hnc()],
    tops=[("matrix", 50, 16, 1.0, 0, 0, "ic")],
    parts=[("matrix", "126-LED RGB matrix", "The 126 programmable RGB LEDs in a matrix (docs: 126 RGB LEDs, WS2812).")],
    gotchas=["The docs' Product Size line says 58 x 24 x 3mm; the description says 58 x 23.5 x 1mm. The model uses the Product Size line.",
             "126 LEDs at full white draw much more than the StickC's own supply: keep the brightness low in the sketch."],
    title="Hat NeoFlash: light the matrix in a rainbow",
    sname="hat_neoflash_rainbow",
    stext=sketch_note("Hat NeoFlash: a rainbow across 126 WS2812 LEDs on the DATA pin.",
                      """// Library: FastLED (the docs' software list names it).
#include <FastLED.h>

#define DATA_PIN 26   // set to the StickC pin wired to DATA
#define NUM_LEDS 126

CRGB leds[NUM_LEDS];

void setup() {
  FastLED.addLeds<WS2812, DATA_PIN, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(30);
}

void loop() {
  static uint8_t hue = 0;
  fill_rainbow(leds, NUM_LEDS, hue, 3);
  FastLED.show();
  hue++;
  delay(20);
}"""),
    interfaces=("GPIO",), category="output")

hat(
    cid="m5-hat-powerc", name="M5Stack Hat PowerC", slug="Hat_PowerC",
    summary="A power management Hat for the M5StickC: an IP5209 charger and boost with a 14-bit power meter over I2C.",
    specs=[("SKU", "U081"), ("Power chip", "IP5209"), ("Protection IC", "IP3005"),
           ("Boost", "2.4A synchronous boost conversion"), ("Charging", "2.1A synchronous switch charging"),
           ("Charging efficiency", "up to 97%"), ("Product Size", "55.0 x 35.0 x 25.0mm")],
    size=(55, 35, 25),
    bus=[hgnd(), h5v("5V", "5 V output on the Hat-Bus (docs PinMap, position 2)."),
         io("I2C_SCL", "I2C clock on the Hat-Bus (docs PinMap, position 3)."),
         sig_out("INT", "Interrupt output on the Hat-Bus (docs PinMap, position 4)."),
         io("I2C_SDA", "I2C data on the Hat-Bus (docs PinMap, position 5)."),
         io("BAT", "Battery pin on the Hat-Bus (docs PinMap, position 6)."), hnc(), hnc()],
    tops=[("ip5209", 6, 6, 1.5, -10, 0, "ic"), ("ip3005", 4, 4, 1.0, 10, 0, "ic"), ("cell", 40, 20, 10, 0, 0, "steel")],
    parts=[("ip5209", "IP5209 power chip", "Charger, boost and power path chip with a 14-bit power meter (docs: IP5209 Datasheet)."),
           ("ip3005", "IP3005 protection IC", "The lithium battery protection IC (docs: IP3005 Datasheet)."),
           ("cell", "Battery pack", "The battery the Hat charges and boosts from. The docs' Product Size includes it.")],
    gotchas=["The docs give the charging as 2.1A and the boost as 2.4A: they are the chip's figures, not the Hat's supply to the StickC.",
             "The model's battery is a box placed by eye: the docs' Product Size is the whole Hat."],
    title="Hat PowerC: read the battery level over I2C",
    sname="hat_powerc_scan",
    stext=sketch_note("Hat PowerC: scans the I2C bus that the IP5209 power meter is on.",
                      """#include <Wire.h>

#define SDA_PIN 21   // StickC I2C pins: set to the pins the Hat-Bus I2C_SDA and I2C_SCL use
#define SCL_PIN 22

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
}

void loop() {
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found 0x");
      Serial.println(addr, HEX);
    }
  }
  Serial.println("---");
  delay(3000);
}"""),
    interfaces=("I2C",), category="power")

hat(
    cid="m5-hat-spk", name="M5Stack Hat SPK", slug="Hat_SPK",
    summary="A speaker Hat for the M5StickC: a PAM8303 3 W class-D amplifier with a speaker, fed through the Hat-Bus input IN-.",
    specs=[("SKU", "U055"), ("Amplifier chip", "PAM8303"), ("Output power", "3W at 5V supply voltage with 4Ω load"),
           ("Total harmonic distortion", "10%"), ("Operating voltage", "2.8V ~ 5.5V"), ("Product Size", "25.0 x 24.0 x 14.0mm"),
           ("Product Weight", "5.5g")],
    size=(25, 24, 14),
    bus=[hgnd(), h5v(), sig_in("IN_MINUS", "Input IN- on the Hat-Bus (docs PinMap, position 3: IN-). The amplifier's audio input."),
         hnc(), sig_in("SD", "Shutdown pin on the Hat-Bus (docs PinMap, position 5: SD)."), hnc(), h33(), hnc()],
    tops=[("pam8303", 5, 5, 1.0, 0, 0, "ic"), ("speaker", 16, 16, 6, 0, 0, "mesh")],
    parts=[("pam8303", "PAM8303 amplifier", "The 3 W single-channel class-D audio amplifier (docs: PAM8303 Datasheet)."),
           ("speaker", "Speaker", "The speaker on the Hat (docs: speaker Hat, 3W output at 4Ω).")],
    gotchas=["The docs' 3W is at 5 V supply and a 4 Ω load, with 10% THD: not a continuous figure at any supply.",
             "The docs' PinMap names IN- and SD only: which source feeds IN- is not given, so the sketch does not drive it."],
    title="Hat SPK: enable the amplifier",
    sname="hat_spk_enable",
    stext=sketch_note("Hat SPK: sets the SD pin high to enable the PAM8303 (the docs' test program is the reference).",
                      """#define SD_PIN 26   // set to the StickC pin wired to SD

void setup() {
  pinMode(SD_PIN, OUTPUT);
  digitalWrite(SD_PIN, HIGH);   // enable the amplifier; the audio input IN- needs a source from your sketch or a module
}

void loop() {
  delay(1000);
}"""),
    interfaces=("Analog",), category="output")

hat(
    cid="m5-hat-rs485", name="M5Stack Hat RS485", slug="Hat_RS485",
    summary="An RS-485 Hat for the M5StickC: an SP485EEN transceiver with an automatic direction circuit, at up to 115200 baud.",
    specs=[("SKU", "U067"), ("RS485 chip", "SP485EEN"), ("Input voltage", "DC 12V"), ("Baud rate", "115200"),
           ("Product Size", "34.9 x 24.0 x 13.7mm"), ("Net Weight", "7g")],
    size=(34.9, 24.0, 13.7),
    bus=[hgnd(), h5v(), sig_out("UART_TX", "UART transmit from the StickC (docs PinMap, position 3)."), hnc(),
         sig_in("UART_RX", "UART receive to the StickC (docs PinMap, position 5)."), hnc(), hnc(),
         h5v("5V_IN", "5 V input on the Hat-Bus (docs PinMap, position 8: 5V_IN).")],
    tops=[("sp485", 6, 6, 1.5, -8, 0, "ic"), ("terminal", 10, 14, 7, 10, 0, "white")],
    parts=[("sp485", "SP485EEN transceiver", "The RS-485 transceiver with automatic direction (docs: SP485EEN)."),
           ("terminal", "RS-485 terminal", "The bus terminal on the Hat (the docs' Hat RS485 connector).")],
    gotchas=["The docs give DC 12 V for input and 115200 baud: the bus is powered by the Hat's input, not by the StickC.",
             "The automatic transceiver circuit means the sketch does not switch the direction pin."],
    title="Hat RS485: send a line at 115200 baud",
    sname="hat_rs485_line",
    stext=sketch_note("Hat RS485: sends a line and echoes what it hears over UART at 115200 baud.",
                      """#define RX_PIN 36   // set to the StickC pin wired to UART_RX
#define TX_PIN 26   // set to the StickC pin wired to UART_TX

HardwareSerial rs(1);

void setup() {
  Serial.begin(115200);
  rs.begin(115200, SERIAL_8N1, RX_PIN, TX_PIN);
}

void loop() {
  rs.print("hello\\r\\n");
  while (rs.available()) Serial.write(rs.read());
  delay(1000);
}"""),
    interfaces=("UART",), category="module")

hat(
    cid="m5-hat-vibrator", name="M5Stack Hat Vibrator", slug="Hat_Vibrator",
    summary="A vibration Hat for the M5StickC: a cylindrical ERM motor switched from the Hat-Bus MOTOR pin.",
    specs=[("SKU", "U159"), ("Motor", "Eccentric rotating mass (ERM)"), ("Motor poles", "2 Poles"),
           ("Rated voltage", "3.0V"), ("Rated current", "85mA"), ("Rated speed", "12000RPM"),
           ("Product Size", "24.0 x 21.0 x 14.0mm")],
    size=(24, 21, 14),
    bus=[hgnd(), hnc(), sig_in("MOTOR", "Motor drive input on the Hat-Bus (docs PinMap, position 3: MOTOR)."), hnc(), hnc(),
         io("BAT", "Battery pin on the Hat-Bus (docs PinMap, position 6)."), hnc(), hnc()],
    tops=[("motor", 12, 12, 10, 0, 0, "steel")],
    parts=[("motor", "ERM vibration motor", "The cylindrical eccentric rotating mass motor (docs: rated 3.0V, 85mA, 12000RPM).")],
    gotchas=["The docs' rated voltage is 3.0V and current 85mA: the motor is driven from the Hat-Bus, not from a 5 V pin, in the example.",
             "The docs' PinMap names BAT on position 6 but does not say the direction, so the sketch does not use it."],
    title="Hat Vibrator: pulse the motor on and off",
    sname="hat_vibrator_pulse",
    stext=sketch_note("Hat Vibrator: pulses the ERM motor from the MOTOR pin.",
                      """#define MOTOR_PIN 26   // set to the StickC pin wired to MOTOR

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
}

void loop() {
  digitalWrite(MOTOR_PIN, HIGH);   // vibrate
  delay(500);
  digitalWrite(MOTOR_PIN, LOW);    // stop
  delay(1000);
}"""),
    interfaces=("GPIO",), category="output")
