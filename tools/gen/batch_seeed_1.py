"""Batch: Seeed Studio XIAO boards and Grove modules (part 1).

Facts come from the Seeed wiki pages (pin maps, specs and wiring tables), read before writing each entry.
XIAO pin positions come from Seeed's own pinout pictures (XIAO ESP32-C3 and ESP32-C6 front views): D0 to D6 down
the left edge, VBUS, GND, 3V3 and D10 to D7 down the right. Board size is the wiki's 21 x 17.8 mm. Pad rows are
read from the picture by eye (within about 0.5 mm). Grove modules: the wiki gives the wiring and some sizes;
the rest of their geometry is approximate and says so in model_notes.

    python tools/gen/batch_seeed_1.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.seeedstudio.com/"
PIC = "https://files.seeedstudio.com/wiki/"
BT = 1.6
UNO = "arduino-uno-r3"
PCB = {"black": (0.02, 0.02, 0.025), "green": (0.04, 0.32, 0.10), "blue": (0.03, 0.14, 0.42)}


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def pin_rows(left, right, x=7.9, pitch=2.54, top=7.62):
    """Two columns of pads (left, right), first name on top, centred on the board."""
    out = []
    for i, nm in enumerate(left):
        out.append((nm, -x, top - i * pitch))
    for i, nm in enumerate(right):
        out.append((nm, x, top - i * pitch))
    return out


def xiao_build(doc, pads, extras=(), module_label="", parts_at=()):
    """XIAO board: 17.8 x 21 mm, castellated pads, USB-C at the top, RF module in the middle, antenna pad at the bottom."""
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0. Pads and modules are approximate except the 21 x 17.8 mm outline."""',
         "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", 17.8, 21.0, BT, 0, 0, 0, kit.mat("pcb_xiao", {PCB["black"]}, 0, .5), 0.0)',
         'kit.box("usb_c", 9.0, 3.2, 3.0, 0, 11.2, BT, P["steel"], 0.8)',
         'kit.box("rf_module", 12.6, 10.6, 2.4, 0, 0.8, BT, kit.mat("rf_shield", (0.72, 0.73, 0.75), 1, .35), 0.1)',
         'kit.cyl("ufl", 1.0, 0.8, 0, -9.0, BT, P["steel"], 24)']
    if module_label:
        L.append(f'fam.chip_text("{module_label}", 1.3, 0, 0.8, BT + 2.4 + 0.01)')
    for k, (pid, x, y) in enumerate(pads):
        L.append(f'kit.cyl("pad", 0.6, 0.04, {x}, {y}, BT, P["gold"], 20)')
        ax = x - 3.0 if x < 0 else x + 3.0
        L.append(f'kit.pin_anchor("{pid}", {ax}, {y}, BT + 0.8)')
    L += list(extras)
    for pid, x, y, z in parts_at:
        L.append(f'kit.part_anchor("{pid}", {x}, {y}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- 1. XIAO ESP32-C3
C3_LEFT = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
C3_RIGHT = ["VBUS", "GND", "3V3", "D10", "D9", "D8", "D7"]
C3_PINS = [
    P_("D0", "D0", "strap", "Pad D0, GPIO2 (ADC1 channel 2). GPIO2 is a strapping pin: it sets the boot mode at reset (wiki). D0 to D3 can wake the chip from deep sleep (wiki)."),
    P_("D1", "D1", "analog", "Pad D1, GPIO3 (ADC1 channel 3). Analog input and a deep-sleep wake pin (wiki)."),
    P_("D2", "D2", "analog", "Pad D2, GPIO4 (ADC1 channel 4). Also a JTAG pin (MTMS) on the chip (wiki pin map)."),
    P_("D3", "D3", "analog", "Pad D3, GPIO5 (ADC2 channel 0). Also a JTAG pin (MTDI) on the chip (wiki pin map)."),
    P_("D4", "D4", "gpio", "Pad D4, GPIO6, the I2C data line (SDA) by default (wiki pin map)."),
    P_("D5", "D5", "gpio", "Pad D5, GPIO7, the I2C clock line (SCL) by default (wiki pin map)."),
    P_("D6", "D6", "gpio", "Pad D6, GPIO21, the UART transmit pin (TX) in the wiki's pin map."),
    P_("VBUS", "5V", "power", "5 V pad: 5 V from USB, or a 5 V input through a diode with its anode to the source (wiki).", volts=5.0),
    P_("GND", "GND", "gnd", "Ground."),
    P_("3V3", "3V3", "power", "Regulated 3.3 V output, up to 700 mA (wiki pin notes). Do not feed 5 V into this pin.", volts=3.3),
    P_("D10", "D10", "gpio", "Pad D10, GPIO10, the SPI MOSI line in the wiki's pin map."),
    P_("D9", "D9", "strap", "Pad D9, GPIO9, the SPI MISO line. GPIO9 is also a strapping pin and the BOOT button (wiki)."),
    P_("D8", "D8", "strap", "Pad D8, GPIO8, the SPI clock line. GPIO8 is a strapping pin (wiki)."),
    P_("D7", "D7", "gpio", "Pad D7, GPIO20, the UART receive pin (RX) in the wiki's pin map."),
]
C3_BUILD = xiao_build("Seeed XIAO ESP32-C3 (wiki board, 21 x 17.8 mm).", pin_rows(C3_LEFT, C3_RIGHT), module_label="ESP32-C3",
                      parts_at=[("module", 0, 0.8, BT + 3.0), ("usb", 0, 11.2, BT + 2.6)])
C3_SKETCH = """
// Blink an external LED on D10 once a second. The XIAO ESP32-C3 has no LED_BUILTIN (wiki).
// Wiring: D10 -> 220 ohm resistor -> LED anode (long leg); LED cathode -> GND.

void setup() {
  pinMode(D10, OUTPUT);
}

void loop() {
  digitalWrite(D10, HIGH);
  delay(1000);
  digitalWrite(D10, LOW);
  delay(1000);
}
"""
data = dict(
    name="Seeed XIAO ESP32-C3", category="board",
    summary="A thumb-sized Wi-Fi and Bluetooth board with a RISC-V ESP32-C3 and 14 pads, for small projects that run from USB or a battery.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC"], camera=[16, 22, 34],
    specs=[["Processor", "ESP32-C3, 32-bit RISC-V, Wi-Fi and Bluetooth (wiki)"], ["Logic level", "3.3 V"],
           ["Power in", "5 V on USB-C (Type-C), or a 3.7 V battery on the battery pads (wiki)"],
           ["3V3 output", "up to 700 mA (wiki pin notes)"], ["Peripherals", "11 GPIO (PWM), 4 ADC, 1 SPI, I2C, UART (wiki)"],
           ["Buttons", "reset and boot (wiki)"], ["Board", "21 x 17.8 mm (wiki)"]],
    pins=C3_PINS,
    parts=[part("module", "ESP32-C3 RF module", "The chip and its antenna matching in one shielded module. It is the processor and the Wi-Fi and Bluetooth radio."),
           part("usb", "USB-C connector", "Powers the board at 5 V and carries the programming and serial connection (wiki).")],
    gotchas=["GPIO2, GPIO8 and GPIO9 are strapping pins. They set the boot mode at reset, so a button or sensor that pulls one of them at power-up can stop the board from booting (wiki).",
             "There is no LED_BUILTIN. The wiki's first example wires an LED to D10.",
             "The pins are 3.3 V logic. A 5 V signal on a pad can damage the chip, so use a level shifter for 5 V sensors.",
             "The 5 V pad is the USB supply. To feed 5 V in from elsewhere, the wiki says to put a diode (Schottky or signal) in series with its anode to the source."],
    model_notes="Board outline (21 x 17.8 mm) and the 7-pad columns with 2.54 mm pitch come from Seeed's pinout picture for the XIAO ESP32-C3. The pad rows are read from the picture by eye and are within about 0.5 mm. The RF module, USB-C connector and antenna pad are simplified boxes placed by eye.",
    sources=[S("Seeed wiki: Getting Started with XIAO ESP32C3", WIKI + "XIAO_ESP32C3_Getting_Started/", "pin map, power pins, strapping pins, dimensions, specs"),
             S("Seeed XIAO ESP32-C3 front pinout picture", PIC + "XIAO_WiFi/XIAO_ESP32-C3_front_pinout.png", "pad order on both edges and the pin functions")],
    code=dict(title="Blink an LED on D10", fqbn="esp32:esp32:XIAO_ESP32C3", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
emit("seeed-xiao-esp32c3", C3_BUILD, data, "blink_d10", C3_SKETCH)

# ---------------------------------------------------------------- 2. XIAO ESP32-C6
C6_LEFT = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
C6_RIGHT = ["VBUS", "GND", "3V3", "D10", "D9", "D8", "D7"]
C6_PINS = [
    P_("D0", "D0", "analog", "Pad D0, GPIO0 (ADC1 channel 0). Also the low-power domain pin LP_GPIO0 in the wiki's pin map."),
    P_("D1", "D1", "analog", "Pad D1, GPIO1 (ADC1 channel 1). Also LP_GPIO1 in the wiki's pin map."),
    P_("D2", "D2", "analog", "Pad D2, GPIO2 (ADC1 channel 2). Also LP_GPIO2 in the wiki's pin map."),
    P_("D3", "D3", "gpio", "Pad D3, GPIO21 (no ADC on this pad in the wiki's pin map)."),
    P_("D4", "D4", "gpio", "Pad D4, GPIO22, the I2C data line (SDA) by default (wiki pin map)."),
    P_("D5", "D5", "gpio", "Pad D5, GPIO23, the I2C clock line (SCL) by default (wiki pin map)."),
    P_("D6", "D6", "gpio", "Pad D6, GPIO16, the UART transmit pin (TX) in the wiki's pin map."),
    P_("VBUS", "5V", "power", "5 V pad: USB 5 V from the Type-C port, or a 5 V input through a diode (wiki).", volts=5.0),
    P_("GND", "GND", "gnd", "Ground."),
    P_("3V3", "3V3", "power", "Regulated 3.3 V output (wiki pin map). Do not feed 5 V into this pin.", volts=3.3),
    P_("D10", "D10", "gpio", "Pad D10, GPIO18, the SPI MOSI line in the wiki's pin map."),
    P_("D9", "D9", "gpio", "Pad D9, GPIO20, the SPI MISO line in the wiki's pin map."),
    P_("D8", "D8", "gpio", "Pad D8, GPIO19, the SPI clock line in the wiki's pin map."),
    P_("D7", "D7", "gpio", "Pad D7, GPIO17, the UART receive pin (RX) in the wiki's pin map."),
]
C6_BUILD = xiao_build("Seeed XIAO ESP32-C6 (wiki board, 21 x 17.8 mm).", pin_rows(C6_LEFT, C6_RIGHT), module_label="ESP32-C6",
                      parts_at=[("module", 0, 0.8, BT + 3.0), ("usb", 0, 11.2, BT + 2.6)])
C6_SKETCH = """
// Blink the XIAO ESP32-C6's user LED (GPIO15, from the wiki's pin map) once a second.
// On ESP32 cores the number in pinMode and digitalWrite is the GPIO number.

const int USER_LED = 15;

void setup() {
  pinMode(USER_LED, OUTPUT);
}

void loop() {
  digitalWrite(USER_LED, HIGH);
  delay(500);
  digitalWrite(USER_LED, LOW);
  delay(500);
}
"""
data = dict(
    name="Seeed XIAO ESP32-C6", category="board",
    summary="The XIAO board with an ESP32-C6: Wi-Fi 6, Bluetooth 5.3 and Thread/Zigbee on a 21 x 17.8 mm board with a user LED.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC"], camera=[16, 22, 34],
    specs=[["Processor", "ESP32-C6, RISC-V (wiki): high-performance core up to 160 MHz, low-power core up to 20 MHz"],
           ["Radios", "Wi-Fi 6, Bluetooth 5.3, Zigbee and Thread (wiki)"], ["Logic level", "3.3 V"],
           ["Power in", "5 V on USB-C (Type-C) (wiki)"], ["Peripherals", "ADC, I2C, SPI, UART, GPIO (wiki pin map)"],
           ["On-board", "1 user LED, reset and boot buttons (wiki)"], ["Board", "21 x 17.8 mm (wiki)"]],
    pins=C6_PINS,
    parts=[part("module", "ESP32-C6 RF module", "The ESP32-C6 chip and its radio circuits in one shielded module."),
           part("usb", "USB-C connector", "5 V input and the programming and serial connection (wiki).")],
    gotchas=["The user LED is on GPIO15 (wiki pin map). It is not a pad: you use it through code only.",
             "The pinout picture marks GPIO3 and GPIO14 as RF antenna-switch controls (GPIO3 low enables the RF path, GPIO14 selects internal or external antenna). Leave those two pins alone.",
             "The pads are 3.3 V logic. A 5 V sensor needs a level shifter.",
             "GPIO9 is marked BOOT on the pinout picture. The wiki has a 'BootLoader Mode' section that explains how to use it."],
    model_notes="Board outline (21 x 17.8 mm) and the 7-pad columns with 2.54 mm pitch come from Seeed's pinout picture for the XIAO ESP32-C6, the same layout as the C3. The pad rows are read from the picture by eye and are within about 0.5 mm. The RF module, USB-C and antenna are simplified boxes placed by eye.",
    sources=[S("Seeed wiki: Getting Started with XIAO ESP32C6", WIKI + "xiao_esp32c6_getting_started/", "pin map, specs (21 x 17.8 mm, 5 V Type-C input, 1 user LED)"),
             S("Seeed XIAO ESP32-C6 front pinout picture", PIC + "SeeedStudio-XIAO-ESP32C6/img/XIAO_ESP32-C6_front_pinout.png", "pad order on both edges, GPIO numbers, RF and BOOT notes")],
    code=dict(title="Blink the user LED (GPIO15)", fqbn="esp32:esp32:XIAO_ESP32C6", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
emit("seeed-xiao-esp32c6", C6_BUILD, data, "blink_user_led", C6_SKETCH)


# ---------------------------------------------------------------- Grove modules
def grove_build(doc, W, H, colour, pins4, body=()):
    """A Grove module: board W x H, a 4-pin Grove socket (2 mm pitch) on the bottom edge, and the body lines."""
    y = -H / 2 + 3.0
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0. Board outline is from the wiki where it gives a size; the rest is approximate."""',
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


GROVE_UNO = lambda pid, to, tie=False: dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))

# ---- Grove OLED 0.96 inch (SSD1315), I2C
OLED_SKETCH = """
// Scan the I2C bus and print each address that answers. The OLED's address is set by its
// wiki page's 'changeable I2C address' note, so scan rather than assume one.
// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL (the Uno's I2C pins).
#include <Wire.h>

void setup() {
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
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("no devices: check VCC, GND, SDA and SCL");
  Serial.println("---");
  delay(3000);
}
"""
emit("seeed-grove-oled-096", grove_build(
    "Seeed Grove OLED 0.96 inch (SSD1315), I2C.", 27.0, 27.0, "blue",
    ["GND", "VCC", "SDA", "SCL"],
    body=['kit.box("oled_glass", 22.0, 11.5, 1.2, 0, 4.0, BT, kit.mat("oled_glass", (0.02, 0.05, 0.14), 0, .2), 0.05)',
          'kit.box("ssd1315", 4.0, 4.0, 1.0, -7.0, -6.0, BT, P["ic"], 0.05)',
          'fam.chip_text("SSD1315", 1.0, -7.0, -6.0, BT + 1.01)',
          'kit.part_anchor("panel", 0, 4.0, BT + 2.0)',
          'kit.part_anchor("driver", -7.0, -6.0, BT + 2.0)']),
    {"name": "Grove OLED display 0.96 inch (SSD1315)", "category": "display",
     "summary": "A small white OLED screen with a Grove I2C connector. It runs from 3.3 V or 5 V, so it works with both Arduino and 3.3 V boards.",
     "interfaces": ["I2C"], "camera": [16, 22, 34],
     "specs": [["Panel", "0.96 inch, 128 x 64 pixels, monochrome white (wiki)"], ["Driver", "SSD1315 (wiki)"],
               ["Supply", "3.3 V or 5 V (wiki)"], ["Interface", "I2C, changeable address (wiki)"], ["Temperature", "-40 to +85 C (wiki)"]],
     "pins": [P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Power, 3.3 V or 5 V (wiki: 3.3V/5V compatible, with a level shifter on board).", accepts=[3.3, 5.0]),
              P_("SDA", "SDA", "io", "I2C data. Connect to the board's SDA pin."),
              P_("SCL", "SCL", "io", "I2C clock. Connect to the board's SCL pin.")],
     "parts": [part("panel", "OLED panel", "The 128 x 64 pixel white display. Each pixel is a self-lit organic element, so the panel needs no backlight."),
               part("driver", "SSD1315 driver", "The chip that holds the screen memory and drives the pixel rows and columns over I2C.")],
     "gotchas": ["The address can be changed (wiki). Run an I2C scan first, because a fixed address in an example may not match your module.",
                 "The wiki's example uses a display library (U8g2). This entry's sketch is a plain I2C scan with no library.",
                 "It works from 3.3 V or 5 V (wiki). Do not feed it more than 5 V.",
                 "The wiki's example plugs it into the Grove base shield's I2C port. On a bare Uno, wire SDA and SCL directly as this entry does."],
     "model_notes": "The wiki gives no board size, so the 27 x 27 mm board is approximate. The 22 x 11.5 mm active area is the typical size of a 0.96 inch panel, not a sourced number. The Grove socket pitch is 2 mm, and the driver chip position is approximate.",
     "sources": [S("Seeed wiki: Grove - OLED Display 0.96 inch (SSD1315)", WIKI + "Grove-OLED-Display-0.96-SSD1315/", "driver chip, 3.3 V / 5 V support, I2C interface, changeable address, operating range")],
     "code": dict(title="I2C scan for the OLED", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SDA", "SDA"), GROVE_UNO("SCL", "SCL")]},
    "i2c_scan", OLED_SKETCH)

# ---- Grove 4-digit display (TM1637): two digital pins, not I2C
TM_SKETCH = """
// Show 0000 to 9999 on a Grove 4-digit display (TM1637), with no library: two digital pins.
// Wiring: VCC -> 5V, GND -> GND, DIO -> D3, CLK -> D2 (the pins the Seeed wiki uses).
// The TM1637 is not I2C, so DIO and CLK can be any two digital pins.

const int CLK_PIN = 2;
const int DIO_PIN = 3;

// Segment patterns for 0 to 9 (bit 0 = segment a, bit 6 = segment g).
const uint8_t DIGIT[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

void bitDelay() {
  delayMicroseconds(5);
}

void tmStart() {
  digitalWrite(CLK_PIN, HIGH);
  digitalWrite(DIO_PIN, HIGH);
  bitDelay();
  digitalWrite(DIO_PIN, LOW);     // DIO falls while CLK is high: start
  bitDelay();
  digitalWrite(CLK_PIN, LOW);
}

void tmStop() {
  digitalWrite(CLK_PIN, LOW);
  digitalWrite(DIO_PIN, LOW);
  bitDelay();
  digitalWrite(CLK_PIN, HIGH);
  bitDelay();
  digitalWrite(DIO_PIN, HIGH);    // DIO rises while CLK is high: stop
  bitDelay();
}

void tmWriteByte(uint8_t b) {
  for (uint8_t i = 0; i < 8; i++) {       // least significant bit first
    digitalWrite(CLK_PIN, LOW);
    digitalWrite(DIO_PIN, (b >> i) & 1);
    bitDelay();
    digitalWrite(CLK_PIN, HIGH);
    bitDelay();
  }
  // ninth clock: the chip pulls DIO low to acknowledge, so release the line and clock once
  digitalWrite(CLK_PIN, LOW);
  pinMode(DIO_PIN, INPUT);
  bitDelay();
  digitalWrite(CLK_PIN, HIGH);
  bitDelay();
  digitalWrite(CLK_PIN, LOW);
  pinMode(DIO_PIN, OUTPUT);
}

void showDigits(const uint8_t* d) {
  tmStart(); tmWriteByte(0x40); tmStop();      // data command: write, auto address increment
  tmStart(); tmWriteByte(0xC0);                // start at digit 0
  for (uint8_t i = 0; i < 4; i++) tmWriteByte(d[i]);
  tmStop();
  tmStart(); tmWriteByte(0x88 | 3); tmStop();  // display on, brightness 3 of 7
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(DIO_PIN, OUTPUT);
  digitalWrite(CLK_PIN, HIGH);
  digitalWrite(DIO_PIN, HIGH);
}

void loop() {
  for (int n = 0; n < 10000; n++) {
    uint8_t d[4] = {DIGIT[n / 1000], DIGIT[(n / 100) % 10], DIGIT[(n / 10) % 10], DIGIT[n % 10]};
    showDigits(d);
    delay(200);
  }
}
"""
emit("seeed-grove-4-digit-display", grove_build(
    "Seeed Grove 4-digit display (TM1637).", 42.0, 24.0, "blue",
    ["GND", "VCC", "DIO", "CLK"],
    body=['kit.box("digit_glass", 36.0, 12.0, 1.0, 0, 2.0, BT, kit.mat("digit_glass", (0.02, 0.02, 0.03), 0, .15), 0.05)',
          *[f'kit.box("digit_{i + 1}", 6.5, 10.0, 0.8, {-12.75 + 8.5 * i}, 2.0, BT + 1.0, P["plastic"], 0.05)' for i in range(4)],
          'kit.box("tm1637", 4.0, 4.0, 1.0, 14.0, -6.0, BT, P["ic"], 0.05)',
          'fam.chip_text("TM1637", 1.0, 14.0, -6.0, BT + 1.01)',
          'kit.part_anchor("display", 0, 2.0, BT + 3.0)',
          'kit.part_anchor("driver", 14.0, -6.0, BT + 2.0)']),
    {"name": "Grove 4-digit display (TM1637)", "category": "display",
     "summary": "Four 7-segment digits on two wires. A TM1637 driver does the multiplexing, so the Arduino only sends two digital signals.",
     "interfaces": ["two-wire (TM1637)"], "camera": [16, 22, 34],
     "specs": [["Driver", "TM1637, two digital pins (wiki)"], ["Supply", "3.3 to 5.5 V, typically 27 mA (wiki table)"],
               ["Size", "42 x 24 x 14 mm (wiki)"], ["Digits", "four 7-segment digits (wiki)"]],
     "pins": [P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Supply, 3.3 to 5.5 V (wiki table; 5 V in the wiki's example).", accepts=[3.3, 5.5]),
              P_("DIO", "DIO", "io", "Data line of the TM1637's own two-wire protocol. Not I2C (wiki). The wiki wires it to D3."),
              P_("CLK", "CLK", "io", "Clock line of the TM1637 protocol. The wiki wires it to D2.")],
     "parts": [part("display", "Four-digit display", "Four 7-segment digits with a decimal point each, lit by the TM1637 in turn."),
               part("driver", "TM1637 driver", "The chip that holds the digit data and scans the segments, so the Arduino needs only two pins.")],
     "gotchas": ["It is not I2C, so do not put it on the SDA and SCL pins. Any two digital pins work, as the wiki says.",
                 "The wiki's example is a Python grove.py class. This sketch does the same two-wire protocol in C++ with no library.",
                 "The wiki's code shifts data out one bit at a time with clock and data lines, the way this sketch does. The chip answers with an acknowledge bit, so the sketch releases DIO for that clock.",
                 "If nothing shows, check that DIO is on D3 and CLK on D2 as wired, and that VCC is 3.3 to 5.5 V."],
     "model_notes": "Overall size 42 x 24 mm is from the wiki. The four digit windows, the TM1637 chip and the board are placed by eye and are approximate.",
     "sources": [S("Seeed wiki: Grove - 4-Digit Display", WIKI + "Grove-4-Digit_Display/", "pins (GND, VCC, DIO, CLK), voltage and current table, size, wiring to D2 and D3")],
     "code": dict(title="Count 0000 to 9999", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("DIO", "D3"), GROVE_UNO("CLK", "D2")]},
    "count_digits", TM_SKETCH)

# ---- Grove ultrasonic ranger: one pin for trigger and echo
US_SKETCH = """
// Grove ultrasonic ranger on one pin: a 10 us trigger pulse, then the echo comes back on the same pin
// as a high pulse whose length is the round trip. 2 to 350 cm (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D7 (NC left unconnected).

const int SIG_PIN = 7;

void setup() {
  Serial.begin(9600);
}

void loop() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);     // trigger: at least 10 us high
  delayMicroseconds(10);
  digitalWrite(SIG_PIN, LOW);

  pinMode(SIG_PIN, INPUT);
  unsigned long us = pulseIn(SIG_PIN, HIGH, 30000UL);   // 30 ms timeout, about 5 m
  if (us == 0) {
    Serial.println("no echo: out of range or nothing in view");
  } else {
    Serial.print(us / 58.0, 1);     // sound travels about 58 us per cm for the round trip
    Serial.println(" cm");
  }
  delay(200);
}
"""
emit("seeed-grove-ultrasonic-ranger", grove_build(
    "Seeed Grove ultrasonic ranger, 40 kHz.", 50.0, 25.0, "blue",
    ["GND", "VCC", "NC", "SIG"],
    body=['kit.cyl("tx_can", 8.0, 13.0, -13.5, 2.0, BT, P["steel"], 48)',
          'kit.cyl("rx_can", 8.0, 13.0, 13.5, 2.0, BT, P["steel"], 48)',
          'kit.cyl("tx_mesh", 7.4, 0.1, -13.5, 2.0, BT + 13.0, P["mesh"], 48)',
          'kit.cyl("rx_mesh", 7.4, 0.1, 13.5, 2.0, BT + 13.0, P["mesh"], 48)',
          'kit.box("driver_chip", 4.0, 4.0, 1.0, 2.0, -7.0, BT, P["ic"], 0.05)',
          'kit.part_anchor("transducers", 0, 2.0, BT + 14.0)',
          'kit.part_anchor("chip", 2.0, -7.0, BT + 2.0)']),
    {"name": "Grove ultrasonic ranger (40 kHz)", "category": "sensor",
     "summary": "Measures distance by sending a 40 kHz ping and timing the echo. One signal pin does both the trigger and the echo.",
     "interfaces": ["one-pin pulse"], "camera": [16, 22, 34],
     "specs": [["Range", "2 to 350 cm, 1 cm resolution (wiki)"], ["Frequency", "40 kHz (wiki)"],
               ["Supply", "3.2 to 5.2 V, about 8 mA (wiki)"], ["Size", "50 x 25 x 16 mm (wiki)"], ["Beam", "15 degrees (wiki)"]],
     "pins": [P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Supply, 3.2 to 5.2 V (wiki). The wiki wires it to 5 V.", accepts=[3.2, 5.2]),
              P_("NC", "NC", "nc", "Not connected in the wiki's wiring table. Leave it open."),
              P_("SIG", "SIG", "io", "Trigger and echo on one pin. Give it a trigger pulse of more than 10 us; the module answers on the same pin with a pulse (the wiki calls the output PWM). The wiki wires it to D7.")],
     "parts": [part("transducers", "Ultrasonic transducers", "Two 40 kHz transducers side by side: one sends the ping and the other listens for the echo."),
               part("chip", "Driver and echo electronics", "The circuit that makes the 40 kHz burst and turns the echo into the output pulse.")],
     "gotchas": ["Do not hot-plug it: the wiki says plugging in while powered can damage the sensor.",
                 "The measured area must be at least 0.5 square metres and smooth (wiki).",
                 "Keep the trigger pulse above 10 us, as the wiki says.",
                 "The sketch converts the echo time with 58 us per cm for the round trip (sound at about 343 m/s, both ways)."],
     "model_notes": "Overall size 50 x 25 x 16 mm is from the wiki. The two transducer cans and the chip are simplified and placed by eye. The wiki does not give the transducer layout.",
     "sources": [S("Seeed wiki: Grove - Ultrasonic Ranger", WIKI + "Grove-Ultrasonic_Ranger/", "specs table (range, frequency, supply, size, beam), trigger rule, wiring to D7, hot-plug warning, 0.5 m2 target rule")],
     "code": dict(title="Distance on one pin", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SIG", "D7")]},
    "pulse_distance", US_SKETCH)

# ---- Grove moisture sensor: analog
MOIST_SKETCH = """
// Grove moisture sensor on A0. The wiki's bands for the raw reading are: dry 0 to 300,
// humid 300 to 700, in water 700 to 950.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC left unconnected).

const int SENSOR_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int v = analogRead(SENSOR_PIN);
  Serial.print("moisture reading: ");
  Serial.print(v);
  if (v < 300) {
    Serial.println(" (dry)");
  } else if (v < 700) {
    Serial.println(" (humid)");
  } else {
    Serial.println(" (in water)");
  }
  delay(1000);
}
"""
emit("seeed-grove-moisture-sensor", grove_build(
    "Seeed Grove moisture sensor (analog).", 20.0, 60.0, "green",
    ["SIG", "NC", "VCC", "GND"],
    body=['kit.box("probe_a", 1.6, 24.0, 0.2, -3.5, 12.0, BT, kit.mat("probe_gold", (0.85, 0.7, 0.35), 1, .3), 0.02)',
          'kit.box("probe_b", 1.6, 24.0, 0.2, 3.5, 12.0, BT, kit.mat("probe_gold", (0.85, 0.7, 0.35), 1, .3), 0.02)',
          'kit.part_anchor("probes", 0, 12.0, BT + 1.0)']),
    {"name": "Grove moisture sensor (analog)", "category": "sensor",
     "summary": "Two exposed probes read how wet the soil or water around them is. The output is an analog voltage, so the reading goes to an analog pin.",
     "interfaces": ["Analog"], "camera": [16, 22, 34],
     "specs": [["Output", "analog; raw readings 0 to 300 dry, 300 to 700 humid, 700 to 950 in water (wiki)"],
               ["Supply", "3.3 to 5 V (wiki)"], ["Current", "up to 35 mA (wiki)"], ["Size", "2.0 x 6.0 cm (wiki)"]],
     "pins": [P_("SIG", "SIG", "sig_out", "Analog output: the reading goes up as the probes get wetter (wiki's bands). Read it with analogRead on an analog pin.", drives_v="vcc"),
              P_("NC", "NC", "nc", "Not connected. The wiki's wiring table lists it but does not use it."),
              P_("VCC", "VCC", "power", "Supply, 3.3 to 5 V (wiki).", accepts=[3.3, 5.0]),
              P_("GND", "GND", "gnd", "Ground.")],
     "parts": [part("probes", "Two sense probes", "Two copper traces at the end of the board. Water between them changes the resistance the circuit measures.")],
     "gotchas": ["Wire the signal to an analog pin, such as A0. A digital pin reads only high or low.",
                 "The bands are the wiki's typical readings. Calibrate on your own soil before you trust a threshold.",
                 "The reading depends on the soil and on how the probes sit in it, so compare readings from the same spot.",
                 "The wiki's table gives up to 35 mA: keep the total load on the Uno's 5 V pin within its limits."],
     "model_notes": "Overall size 2.0 x 6.0 cm is from the wiki. The probes are simplified copper strips and the connector position is approximate.",
     "sources": [S("Seeed wiki: Grove - Moisture Sensor", WIKI + "Grove-Moisture_Sensor/", "voltage and current table, size, output bands, A0 wiring")],
     "code": dict(title="Read soil moisture on A0", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SIG", "A0")]},
    "read_moisture", MOIST_SKETCH)

# ---- Grove sound sensor: analog
SOUND_SKETCH = """
// Grove sound sensor on A0. It reports how loud the room is, not the sound itself.
// Read the peak-to-peak swing of the analog output over 50 ms: a bigger number means more sound.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC left unconnected).

const int SOUND_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023;
  int hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int v = analogRead(SOUND_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.print("sound level (peak to peak): ");
  Serial.println(hi - lo);
  delay(100);
}
"""
emit("seeed-grove-sound-sensor", grove_build(
    "Seeed Grove sound sensor (analog, electret microphone and amplifier).", 20.0, 20.0, "blue",
    ["SIG", "NC", "VCC", "GND"],
    body=['kit.cyl("microphone", 3.0, 2.4, -3.5, 3.5, BT, P["plastic"], 32)',
          'kit.box("amplifier", 5.0, 4.0, 1.0, 4.0, -3.0, BT, P["ic"], 0.05)',
          'kit.part_anchor("microphone", -3.5, 3.5, BT + 2.8)',
          'kit.part_anchor("amplifier", 4.0, -3.0, BT + 2.0)']),
    {"name": "Grove sound sensor (analog)", "category": "sensor",
     "summary": "An electret microphone and an amplifier give an analog level that rises with room noise. It detects loudness, not recordings.",
     "interfaces": ["Analog"], "camera": [16, 22, 34],
     "specs": [["Output", "analog level that follows the sound (wiki)"], ["Supply", "5 V (wiki)"],
               ["Current", "about 4 to 5 mA at 5 V (wiki)"], ["Microphone", "electret, about 2.2 kOhm impedance (wiki)"]],
     "pins": [P_("SIG", "SIG", "sig_out", "Analog output: a voltage that follows the sound level (wiki). Read it on an analog pin.", drives_v="vcc"),
              P_("NC", "NC", "nc", "Not connected. The wiki's wiring table lists it but does not use it."),
              P_("VCC", "VCC", "power", "Supply, 5 V (wiki operating voltage).", accepts=[4.5, 5.5]),
              P_("GND", "GND", "gnd", "Ground.")],
     "parts": [part("microphone", "Electret microphone", "A small electret capsule that turns sound pressure into a tiny voltage."),
               part("amplifier", "Amplifier", "An op-amp stage that raises the microphone's tiny voltage to something the analog pin can read. The wiki names it as an L358 amplifier.")],
     "gotchas": ["The wiki says it detects whether sound is present; do not use it as a recording device.",
                 "Its output is a level, so the sketch reads a 50 ms window of peaks instead of one sample.",
                 "The wiki lists 5 V as the operating voltage: wire VCC to the Uno's 5V pin, not 3V3.",
                 "Its current is about 4 to 5 mA at 5 V (wiki), so it is light on the board's 5 V pin."],
     "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The microphone and amplifier are simplified and placed by eye.",
     "sources": [S("Seeed wiki: Grove - Sound Sensor", WIKI + "Grove-Sound_Sensor/", "analog output, 5 V operating voltage, current, electret microphone and amplifier, the detection-not-recording note")],
     "code": dict(title="Sound level on A0", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SIG", "A0")]},
    "read_sound_level", SOUND_SKETCH)

# ---- Grove button: momentary, digital
BTN_SKETCH = """
// Grove button on D2: print when it is pressed and when it is released.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
// The wiki: the button outputs HIGH while pressed and LOW when released.

const int BUTTON_PIN = 2;
int last = LOW;

void setup() {
  pinMode(BUTTON_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(BUTTON_PIN);
  if (now != last) {
    Serial.println(now == HIGH ? "pressed" : "released");
    last = now;
    delay(20);                     // short debounce
  }
}
"""
emit("seeed-grove-button", grove_build(
    "Seeed Grove button (momentary).", 20.0, 20.0, "blue",
    ["GND", "VCC", "NC", "SIG"],
    body=['kit.cyl("cap", 5.0, 3.5, 0, 2.0, BT, P["white"], 40)',
          'kit.part_anchor("switch", 0, 2.0, BT + 4.5)']),
    {"name": "Grove button (momentary)", "category": "basic",
     "summary": "A momentary push button on a Grove module: it is high while held and low when released. It needs no extra resistor.",
     "interfaces": ["Digital"], "camera": [16, 22, 34],
     "specs": [["Operating voltage", "3.3 V or 5 V (wiki)"], ["Output", "HIGH while pressed, LOW when released (wiki)"],
               ["Electrical life", "200,000 cycles (wiki)"], ["Operating force", "100 +/- 50 gf (wiki)"],
               ["Temperature", "-25 to +70 C (wiki)"], ["Size", "20 x 20 mm (wiki)"]],
     "pins": [P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki).", accepts=[3.3, 5.0]),
              P_("NC", "NC", "nc", "Not used at all, according to the wiki's own note. Leave it open."),
              P_("SIG", "SIG", "sig_out", "Signal: HIGH while the button is pressed and LOW when released (wiki). The wiki wires it to D2.", drives_v="vcc")],
     "parts": [part("switch", "Momentary switch", "A tactile push switch under the cap. It rebounds on release, so the output returns to LOW without a latch.")],
     "gotchas": ["It is momentary: the output is HIGH only while you press. Use the sketch's change check to catch a press.",
                 "The switch bounces for a few milliseconds, so the sketch waits 20 ms after each change.",
                 "NC is not used (wiki), so it stays unconnected.",
                 "The wiki's example plugs it into D2. Any digital pin works if the sketch matches."],
     "model_notes": "The 20 x 20 mm outline is from the wiki. The cap and switch are simplified cylinders placed by eye.",
     "sources": [S("Seeed wiki: Grove - Button", WIKI + "Grove-Button/", "momentary behaviour, HIGH/LOW output, voltage, life, force, size, NC note, D2 wiring")],
     "code": dict(title="Press and release on D2", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SIG", "D2")]},
    "press_events", BTN_SKETCH)

# ---- Grove PIR motion sensor: digital
PIR_SKETCH = """
// Grove PIR motion sensor on D2. The module drives D2 HIGH while it sees movement.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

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
"""
emit("seeed-grove-pir-motion", grove_build(
    "Seeed Grove PIR motion sensor (digital).", 24.0, 30.0, "blue",
    ["GND", "VCC", "NC", "SIG"],
    body=['kit.dome("lens", 9.0, 0, 2.0, BT, kit.mat("pir_lens", (0.85, 0.87, 0.9), 0, .15), 0.6)',
          'kit.box("pir_ic", 4.0, 4.0, 1.0, -6.0, -5.0, BT, P["ic"], 0.05)',
          'kit.part_anchor("lens", 0, 2.0, BT + 5.0)',
          'kit.part_anchor("sensor", -6.0, -5.0, BT + 2.0)']),
    {"name": "Grove PIR motion sensor (digital)", "category": "sensor",
     "summary": "A passive infrared sensor on a Grove module. It drives its signal HIGH when a warm body moves through its view, and LOW otherwise.",
     "interfaces": ["Digital"], "camera": [16, 22, 34],
     "specs": [["Supply", "3 to 5 V (wiki)"], ["Current", "100 uA at 3 V, 150 uA at 5 V (wiki)"],
               ["Range", "0.1 to 6 m, default 3 m (wiki)"], ["Holding time", "1 to 25 s (wiki)"],
               ["Detecting angle", "120 degrees (wiki)"], ["Wavelength", "7 to 14 um (wiki)"]],
     "pins": [P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Supply, 3 to 5 V (wiki).", accepts=[3.0, 5.0]),
              P_("NC", "NC", "nc", "Not connected, per the wiki's wiring table. Leave it open."),
              P_("SIG", "SIG", "sig_out", "Output: HIGH while motion is detected, for the holding time (wiki). The wiki wires it to D2.", drives_v="vcc")],
     "parts": [part("lens", "Fresnel lens", "The plastic dome that splits the view into zones, so the sensor sees a change in infrared as motion."),
               part("sensor", "Pyroelectric sensor and amplifier", "The infrared element and the circuit that turns its changes into the HIGH/LOW output.")],
     "gotchas": ["It senses movement, not presence: a person who sits still does not trigger it after the holding time ends (wiki: 'when anyone moves').",
                 "The default range is 3 m. The wiki says two on-board potentiometers adjust distance and holding time.",
                 "A jumper sets whether it is re-triggerable (wiki).",
                 "Its output is HIGH for the holding time, 1 to 25 s, so a loop that polls it sees HIGH for that long."],
     "model_notes": "The wiki gives no board size, so the 24 x 30 mm outline is approximate. The lens and sensor are placed by eye.",
     "sources": [S("Seeed wiki: Grove - PIR Motion Sensor", WIKI + "Grove-PIR_Motion_Sensor/", "specs table (voltage, current, range, holding time, angle, wavelength), SIG output rule, D2 wiring, pots and jumper")],
     "code": dict(title="Report motion on D2", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SIG", "D2")]},
    "report_motion", PIR_SKETCH)

# ---- Grove rotary angle sensor: analog, 300 degrees
ROT_SKETCH = """
// Grove rotary angle sensor on A0. The output goes from 0 to VCC over the knob's 300 degrees, linearly (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);                  // 0 to 1023 across the travel
  float angle = raw * 300.0 / 1023.0;
  Serial.print("angle: ");
  Serial.print(angle, 1);
  Serial.println(" degrees");
  delay(200);
}
"""
emit("seeed-grove-rotary-angle", grove_build(
    "Seeed Grove rotary angle sensor (10 kOhm, 300 degrees).", 19.0, 19.0, "blue",
    ["GND", "VCC", "NC", "SIG"],
    body=['kit.cyl("pot_body", 9.0, 22.0, 0, 0, BT, P["plastic"], 48)',
          'kit.cyl("shaft", 3.0, 6.0, 0, 0, BT + 22.0, P["steel"], 24)',
          'kit.part_anchor("potentiometer", 0, 0, BT + 11.0)',
          'kit.part_anchor("shaft", 0, 0, BT + 25.0)']),
    {"name": "Grove rotary angle sensor (300 degrees)", "category": "sensor",
     "summary": "A 10 kOhm potentiometer on a Grove module. The knob turns 300 degrees and the output is an analog voltage that follows the angle.",
     "interfaces": ["Analog"], "camera": [16, 22, 34],
     "specs": [["Resistance", "10 kOhm (wiki)"], ["Rotation", "0 to 300 degrees, linear (wiki)"],
               ["Supply", "4.75 to 5.25 V, typically 5 V (wiki table)"], ["Output", "analog, 0 to VCC (wiki)"],
               ["Size", "19 x 19 x 30.1 mm (wiki table)"]],
     "pins": [P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Supply, 4.75 to 5.25 V (wiki table). Use the Uno's 5V pin.", accepts=[4.75, 5.25]),
              P_("NC", "NC", "nc", "Not used: the wiki says the second connector (D2) is not used."),
              P_("SIG", "SIG", "sig_out", "Analog output: the wiper voltage, from 0 to VCC across 300 degrees (wiki). Read it on an analog pin.", drives_v="vcc")],
     "parts": [part("potentiometer", "10 kOhm track", "A resistive track with a wiper: the wiper's position sets the output voltage."),
               part("shaft", "Knob shaft", "The turning shaft that moves the wiper over 300 degrees.")],
     "gotchas": ["It is a 5 V part: the wiki's table gives 4.75 to 5.25 V for VCC.",
                 "The output reads 0 to VCC over 300 degrees, not a full turn, so the sketch maps 0 to 1023 onto 300 degrees.",
                 "The wiki says the D2 connector is not used. Wire only the Grove port that carries the signal to A0.",
                 "There is a panel-mount version ('P') that the wiki describes as identical apart from its connector."],
     "model_notes": "Overall size 19 x 19 x 30.1 mm is from the wiki table. The track body and shaft are simplified cylinders scaled to that height, and their proportions are approximate.",
     "sources": [S("Seeed wiki: Grove - Rotary Angle Sensor", WIKI + "Grove-Rotary_Angle_Sensor/", "10 kOhm, 300 degrees linear, analog output 0 to VCC, 4.75-5.25 V table, 19 x 19 x 30.1 mm size, A0 wiring, D2 not used")],
     "code": dict(title="Read the knob angle on A0", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SIG", "A0")]},
    "read_angle", ROT_SKETCH)

# ---- Grove light sensor: analog, photo-resistor and LM358
LIGHT_SKETCH = """
// Grove light sensor on A0. The module makes a voltage that follows the light (a photo-resistor and an LM358 op-amp).
// Compare readings in bright light and in the dark on your module: the wiki gives no numeric scale.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

void setup() {
  Serial.begin(9600);
}

void loop() {
  int value = analogRead(A0);
  Serial.print("light reading: ");
  Serial.println(value);
  delay(500);
}
"""
emit("seeed-grove-light-sensor", grove_build(
    "Seeed Grove light sensor (photo-resistor and LM358).", 20.0, 20.0, "blue",
    ["GND", "VCC", "NC", "SIG"],
    body=['kit.cyl("ldr", 3.0, 0.8, 0, 3.0, BT, kit.mat("ldr_zigzag", (0.75, 0.55, 0.3), 0, .4), 32)',
          'kit.box("lm358", 4.0, 4.0, 1.0, -4.0, -4.0, BT, P["ic"], 0.05)',
          'fam.chip_text("LM358", 0.9, -4.0, -4.0, BT + 1.01)',
          'kit.part_anchor("ldr", 0, 3.0, BT + 2.0)',
          'kit.part_anchor("opamp", -4.0, -4.0, BT + 2.0)']),
    {"name": "Grove light sensor (photo-resistor, analog)", "category": "sensor",
     "summary": "A photo-resistor with an LM358 op-amp on a Grove module. Its analog output follows how much light falls on it.",
     "interfaces": ["Analog"], "camera": [16, 22, 34],
     "specs": [["Supply", "3 to 5 V (wiki)"], ["Current", "0.5 to 3 mA (wiki)"],
               ["Response time", "20 to 30 ms (wiki)"], ["Peak wavelength", "540 nm (wiki)"], ["Output", "analog voltage (wiki)"],
               ["Weight", "4 g (wiki)"]],
     "pins": [P_("GND", "GND", "gnd", "Ground."),
              P_("VCC", "VCC", "power", "Supply, 3 to 5 V (wiki).", accepts=[3.0, 5.0]),
              P_("NC", "NC", "nc", "Not connected, per the wiki's wiring table."),
              P_("SIG", "SIG", "sig_out", "Analog output: a voltage set by the light falling on the photo-resistor (wiki). Read it on an analog pin.", drives_v="vcc")],
     "parts": [part("ldr", "Photo-resistor", "A light-dependent resistor: its resistance falls as the light gets brighter (wiki)."),
               part("opamp", "LM358 dual op-amp", "Two op-amps on the board. The wiki says one of them turns the photo-resistor's change into the output voltage.")],
     "gotchas": ["The wiki says the photo-resistor's resistance falls as light increases. Check the direction of the reading on your own unit before you write a threshold.",
                 "Its response is 20 to 30 ms, so it follows slow changes, not flashes.",
                 "The wiki's example reads A0 with analogRead, the same as this sketch.",
                 "The wiki gives no board size, so the 20 x 20 mm outline is approximate."],
     "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The photo-resistor and the LM358 are simplified and placed by eye.",
     "sources": [S("Seeed wiki: Grove - Light Sensor", WIKI + "Grove-Light_Sensor/", "photo-resistor and LM358 description, operating voltage and current, response time, wavelength, analog output, A0 example")],
     "code": dict(title="Read the light level on A0", fqbn="arduino:avr:uno", libraries=[]),
     "wiring": [GROVE_UNO("VCC", "5V"), GROVE_UNO("GND", "GND_1"), GROVE_UNO("SIG", "A0")]},
    "read_light", LIGHT_SKETCH)
