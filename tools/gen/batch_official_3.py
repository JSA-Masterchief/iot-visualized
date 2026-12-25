"""Batch: Espressif dev kits (group espressif-arduino, round 11).

The Arduino UNO WiFi Rev2 and Arduino Micro were dropped: no sourced logic level or maximum input voltage
(the checker requires max_input_v) could be found in any downloadable datasheet or page.

Every pin name, pin order and dimension below was read from a downloaded source
(scratchpad/agents/espressif-arduino/):
  * ESP32-DevKitM-1: user guide Pin Descriptions table (pins 1-34, names, functions, strapping footnote),
    pin layout image (top view), PCB layout PDF with dimension call-outs (25.40 x 43.81 mm, 22.86 mm rows, 2.54 mm pitch).
  * ESP32-C3-DevKitC-02: user guide Header Block tables (J1 left, J3 right), pinout image, dimension PDF
    (25.40 x 38.91 mm, 22.86 mm rows, 2.54 mm pitch).
  * ESP32-PICO-KIT-1: user guide J3 (left) and J2 (right) tables, pin layout image (top view), PCB layout PDF
    (47.00 x 20.30 mm). The row spacing is read off the drawing, not stated.
"""
from common import COMP, S, pin, part, emit, kicad

S_ESP_LOGIC = "3.3 V logic. Do not drive a GPIO from 5 V logic: use a level shifter."


# ================================================================== ESP32-DevKitM-1
# Pin order from the guide's Pin Descriptions table (No. 1-34) and the pin layout image (top view,
# antenna at the top, micro-USB at the bottom). Left column = pins 1-17 going down; right column = pins 18-34
# going up (pin 18 at the bottom, pin 34 at the top).
DM1_ROWS = [
    (1, "GND", "gnd", "Ground."),
    (2, "3V3", "3v3", "3.3 V power supply pin. The guide lists it as one of three mutually exclusive power options."),
    (3, "GPIO36", "in", "GPIO36, ADC1_CH0, RTC_GPIO0. Input only (guide type I)."),
    (4, "GPIO37", "in", "GPIO37, ADC1_CH1, RTC_GPIO1. Input only (guide type I)."),
    (5, "GPIO38", "in", "GPIO38, ADC1_CH2, RTC_GPIO2. Input only (guide type I)."),
    (6, "GPIO39", "in", "GPIO39, ADC1_CH3, RTC_GPIO3. Input only (guide type I)."),
    (7, "RST", "rst", "Reset. The guide says: High enables the chip; Low powers it off."),
    (8, "GPIO34", "in", "GPIO34, ADC1_CH6, RTC_GPIO4. Input only (guide type I)."),
    (9, "GPIO35", "in", "GPIO35, ADC1_CH7, RTC_GPIO5. Input only (guide type I)."),
    (10, "GPIO32", "gpio", "GPIO32, XTAL_32K_P (32.768 kHz crystal input), ADC1_CH4, TOUCH9, RTC_GPIO9."),
    (11, "GPIO33", "gpio", "GPIO33, XTAL_32K_N (32.768 kHz crystal output), ADC1_CH5, TOUCH8, RTC_GPIO8."),
    (12, "GPIO25", "gpio", "GPIO25, DAC_1, ADC2_CH8, RTC_GPIO6, EMAC_RXD0."),
    (13, "GPIO26", "gpio", "GPIO26, DAC_2, ADC2_CH9, RTC_GPIO7, EMAC_RXD1."),
    (14, "GPIO27", "gpio", "GPIO27, ADC2_CH7, TOUCH7, RTC_GPIO17, EMAC_RX_DV."),
    (15, "GPIO14", "gpio", "GPIO14, ADC2_CH6, TOUCH6, RTC_GPIO16, MTMS, HSPICLK, SD_CLK."),
    (16, "5V", "5v", "5 V power supply pin. One of the three mutually exclusive power options. The micro-USB port is the recommended supply."),
    (17, "GND", "gnd", "Ground."),
    (18, "GPIO12", "strap", "GPIO12, ADC2_CH5, TOUCH5, RTC_GPIO15, MTDI, HSPIQ. Strapping pin (guide footnote 2): read when the chip resets."),
    (19, "GPIO13", "gpio", "GPIO13, ADC2_CH4, TOUCH4, RTC_GPIO14, MTCK, HSPID."),
    (20, "GPIO15", "strap", "GPIO15, ADC2_CH3, TOUCH3, RTC_GPIO13, MTDO, HSPICS0. Strapping pin (guide footnote 2)."),
    (21, "GPIO2", "strap", "GPIO2, ADC2_CH2, TOUCH2, RTC_GPIO12, HSPIWP. Strapping pin (guide footnote 2)."),
    (22, "GPIO0", "strap", "GPIO0, ADC2_CH1, TOUCH1, RTC_GPIO11, CLK_OUT1. Strapping pin (guide footnote 2). The guide's download mode is entered by holding BOOT and pressing RST."),
    (23, "GPIO4", "gpio", "GPIO4, ADC2_CH0, TOUCH0, RTC_GPIO10, HSPIHD."),
    (24, "GPIO9", "gpio", "GPIO9, HS1_DATA2, U1RXD, SD_DATA2."),
    (25, "GPIO10", "gpio", "GPIO10, HS1_DATA3, U1TXD, SD_DATA3."),
    (26, "GPIO5", "strap", "GPIO5, HS1_DATA6, VSPICS0, EMAC_RX_CLK. Strapping pin (guide footnote 2)."),
    (27, "GPIO18", "gpio", "GPIO18, HS1_DATA7, VSPICLK."),
    (28, "GPIO23", "gpio", "GPIO23, HS1_STROBE, VSPID."),
    (29, "GPIO19", "gpio", "GPIO19, VSPIQ, U0CTS, EMAC_TXD0."),
    (30, "GPIO22", "gpio", "GPIO22, VSPIWP, U0RTS, EMAC_TXD1."),
    (31, "GPIO21", "gpio", "GPIO21, VSPIHD, EMAC_TX_EN."),
    (32, "RXD0", "uart", "RXD0 = GPIO3 (U0RXD, CLK_OUT2). The chip's serial receive, wired to the board's USB-to-UART bridge, which carries uploads and Serial output. The pin layout image silkscreens this pin TX, from the host's side."),
    (33, "TXD0", "uart", "TXD0 = GPIO1 (U0TXD, CLK_OUT3, EMAC_RXD2). The chip's serial transmit, wired to the board's USB-to-UART bridge, which carries uploads and Serial output. The pin layout image silkscreens this pin RX, from the host's side."),
    (34, "GND", "gnd", "Ground."),
]


def dm1_pins():
    out = []
    for no, name, kind, text in DM1_ROWS:
        pid, tag = f"P{no}", [f"pin {no}"]
        if kind == "gnd":
            out.append(pin(pid, name, "gnd", text, tag))
        elif kind == "3v3":
            out.append(pin(pid, name, "power", f"{text} {S_ESP_LOGIC}", tag, volts=3.3))
        elif kind == "5v":
            out.append(pin(pid, name, "power", text, tag, volts=5.0))
        elif kind == "rst":
            out.append(pin(pid, name, "ctl", text, tag))
        elif kind == "in":
            out.append(pin(pid, name, "input", f"{text} {S_ESP_LOGIC}", tag + ["input only"]))
        elif kind == "strap":
            out.append(pin(pid, name, "strap", text, tag + ["strapping"]))
        elif kind == "uart":
            out.append(pin(pid, name, "uart", f"{text} {S_ESP_LOGIC}", tag + ["serial"]))
        else:
            out.append(pin(pid, name, "gpio", f"{text} {S_ESP_LOGIC}", tag))
    return out


DM1_BUILD = '''
"""ESP32-DevKitM-1. Units: mm, Z up.
Board 25.40 x 43.81 mm, two rows of 17 pins at 2.54 mm pitch, rows 22.86 mm apart: exact (PCB layout PDF call-outs).
Pin order (top view, antenna at the top): left column pins 1-17 going down, right column pins 18-34 going up
(pin 18 at the bottom, pin 34 at the top), from the guide's pin layout image. Pin ids P1-P34 are the guide's numbers.
Approximate: the ESP32-MINI-1 module (12.4 x 13 mm, placed from the pin layout image), the micro-USB connector and
the BOOT and RST buttons. The antenna keep-out is not modelled."""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 43.81
XL, XR = -11.43, 11.43
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_teal"])
for no in range(1, 18):
    x, y = XL, 20.32 - (no - 1) * 2.54
    kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
    kit.pin_anchor(f"P{no}", x, y, BT + 0.6)
for no in range(18, 35):
    x, y = XR, -20.32 + (no - 18) * 2.54
    kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
    kit.pin_anchor(f"P{no}", x, y, BT + 0.6)
kit.box("module", 12.4, 13.0, 2.5, 0, 15.4, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 15.4, BT + 2.5)
kit.box("usb_port", 8.4, 6.0, 3.2, 0, -20.4, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -20.4, BT + 3.2)
kit.box("boot_btn", 3.2, 3.2, 1.6, -7.1, -18.1, BT, P["steel"], 0.2)
kit.part_anchor("boot", -7.1, -18.1, BT + 1.6)
kit.box("reset_btn", 3.2, 3.2, 1.6, 7.1, -18.1, BT, P["steel"], 0.2)
kit.part_anchor("reset", 7.1, -18.1, BT + 1.6)
kit.text("ESP32 DEVKITM-1", 1.2, 0, -2.0, BT + 0.02, P["silk"])
kit.export()
'''

DM1_CODE = r'''
// ESP32-DevKitM-1: scan the I2C bus on GPIO21 (SDA) and GPIO22 (SCL) and print each address that answers.
// Wire.begin(sda, scl) takes the pin numbers. Serial goes through the board's USB-to-UART bridge.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
}

void loop() {
  Serial.println("Scanning...");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("Found device at 0x%02X\n", addr);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No devices found");
  }
  delay(5000);
}
'''

dm1 = dict(
    category="board", logic_v=3.3, max_input_v=3.3, camera=[55, 95, 85],
    name="ESP32-DevKitM-1",
    summary="Espressif's ESP32-MINI-1 development board: a Wi-Fi and Bluetooth module with an on-board antenna, a micro-USB port with a USB-to-UART bridge, and 34 header pins.",
    interfaces=["Wi-Fi", "Bluetooth", "UART", "I2C", "SPI", "ADC", "DAC", "PWM", "Touch"],
    specs=[["Module", "ESP32-MINI-1, PCB antenna, 4 MB flash"],
           ["Processor", "ESP32, dual-core, up to 240 MHz (pin layout image)"],
           ["Wireless", "Wi-Fi 802.11 b/g/n 2.4 GHz; Bluetooth 4.2 BR/EDR and BLE (pin layout image)"],
           ["Logic level", "3.3 V"],
           ["Power in", "micro-USB (recommended), or 5 V or 3.3 V on the header. Use one source only."],
           ["Header pins", "34 (17 + 17) at 2.54 mm pitch, rows 22.86 mm apart"],
           ["Board size", "25.40 x 43.81 mm (PCB layout drawing)"]],
    pins=dm1_pins(),
    parts=[part("module", "ESP32-MINI-1 module", "The Wi-Fi and Bluetooth module with its PCB antenna at the top edge of the board. Its pins reach the headers, except the flash SPI bus."),
           part("usb", "Micro-USB port", "Power and programming. A USB-to-UART bridge chip sits behind it (guide: transfer rates up to 3 Mbps)."),
           part("boot", "BOOT button", "Holding it while pressing RST starts firmware download mode (guide)."),
           part("reset", "RST button", "Resets the chip.")],
    gotchas=["Power from one source only: micro-USB, the 5 V pin, or the 3V3 pin. The guide's warning says two sources can damage the board or the supply.",
             "GPIO0, GPIO2, GPIO5, GPIO12 (MTDI) and GPIO15 (MTDO) are strapping pins. They are read at reset, so a wired load can stop the chip booting.",
             "GPIO34 to GPIO39 are input only. They have no output driver.",
             "GPIO6 to GPIO11 are not on the headers: the guide says they carry the flash SPI bus."],
    model_notes="Exact: the 25.40 x 43.81 mm board outline, the 2.54 mm pitch, the 22.86 mm row spacing (PCB layout PDF call-outs), and the pin names and order of all 34 pins (guide Pin Descriptions table and the pin layout image). Pin ids P1-P34 are the guide's numbers. Approximate: the ESP32-MINI-1 module (12.4 x 13 mm, placed from the pin layout image), the micro-USB connector, the BOOT and RST buttons and their positions. The antenna keep-out and the bridge chip are not modelled.",
    sources=[S("ESP32-DevKitM-1 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitm-1/user_guide.html", "Pin Descriptions table (34 pins, names and functions), power options, BOOT and RST behaviour, strapping footnote, GPIO6-11 not broken out, module variant with 4 MB flash"),
             S("ESP32-DevKitM-1 pin layout (PNG)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/_images/ESP32_DevKitM-1_pinlayout.png", "physical order of the two columns (top view, antenna at the top), Wi-Fi and Bluetooth versions"),
             S("ESP32-DevKitM-1 PCB layout (PDF)", "https://dl.espressif.com/dl/schematics/PCB_ESP32-DevKitM-1_V1_20200910AE.pdf", "board 25.40 x 43.81 mm, 22.86 mm row spacing, 2.54 mm pitch (dimension call-outs)")],
    code=dict(title="I2C bus scan on GPIO21 and GPIO22", fqbn="esp32:esp32:esp32", libraries=[]),
    wiring=[],
)
emit("esp32-devkitm-1", DM1_BUILD, dm1, "devkitm1_i2c_scan", DM1_CODE)


# ================================================================== ESP32-C3-DevKitC-02
# J1 (left column, pin 1 at the top) and J3 (right column, pin 1 at the top), from the guide's Header Block tables.
C3_J1 = [
    ("GND", "gnd", "Ground."),
    ("3V3", "3v3", "3.3 V power supply pin."),
    ("3V3", "3v3", "3.3 V power supply pin."),
    ("RST", "ctl", "CHIP_PU, the reset input. Pulling it low resets the chip."),
    ("GND", "gnd", "Ground."),
    ("GPIO4", "gpio", "GPIO4, ADC1_CH4, FSPIHD, MTMS. The guide and pinout image mark it as a JTAG pin."),
    ("GPIO5", "gpio", "GPIO5, ADC2_CH0, FSPIWP, MTDI. The guide and pinout image mark it as a JTAG pin."),
    ("GPIO6", "gpio", "GPIO6, FSPICLK, MTCK. The guide and pinout image mark it as a JTAG pin."),
    ("GPIO7", "gpio", "GPIO7, FSPID, MTDO. The guide and pinout image mark it as a JTAG pin."),
    ("GND", "gnd", "Ground."),
    ("GPIO8", "strap", "GPIO8, drives the on-board RGB LED. Strapping pin (guide footnote 2)."),
    ("GPIO9", "strap", "GPIO9. Strapping pin (guide footnote 2). The pinout image labels it BOOT, the BOOT button."),
    ("5V", "5v", "5 V power supply pin. One of three mutually exclusive power options."),
    ("5V", "5v", "5 V power supply pin. One of three mutually exclusive power options."),
    ("GND", "gnd", "Ground."),
]
C3_J3 = [
    ("GND", "gnd", "Ground."),
    ("GPIO0", "gpio", "GPIO0, ADC1_CH0, XTAL_32K_P."),
    ("GPIO1", "gpio", "GPIO1, ADC1_CH1, XTAL_32K_N."),
    ("GPIO2", "strap", "GPIO2, ADC1_CH2, FSPIQ. Strapping pin (guide footnote 2)."),
    ("GPIO3", "gpio", "GPIO3, ADC1_CH3."),
    ("GND", "gnd", "Ground."),
    ("GPIO10", "gpio", "GPIO10, FSPICS0."),
    ("GND", "gnd", "Ground."),
    ("RX", "uart", "GPIO20, U0RXD. The chip's serial receive, wired to the board's USB-to-UART bridge (user guide); the guide names this pin RX."),
    ("TX", "uart", "GPIO21, U0TXD. The chip's serial transmit, wired to the board's USB-to-UART bridge (user guide); the guide names this pin TX."),
    ("GND", "gnd", "Ground."),
    ("GPIO18", "gpio", "GPIO18, USB_D-. It is the USB data line: do not use it as plain GPIO if you need the USB port."),
    ("GPIO19", "gpio", "GPIO19, USB_D+. It is the USB data line: do not use it as plain GPIO if you need the USB port."),
    ("GND", "gnd", "Ground."),
    ("GND", "gnd", "Ground."),
]


def c3_pins():
    out = []
    for side, rows in (("J1", C3_J1), ("J3", C3_J3)):
        for i, (name, kind, text) in enumerate(rows, start=1):
            pid, tag = f"{side}_{i}", [f"{side}-{i}"]
            if kind == "gnd":
                out.append(pin(pid, "GND" if name == "GND" else name, "gnd", text, tag))
            elif kind == "3v3":
                out.append(pin(pid, name, "power", f"{text} {S_ESP_LOGIC}", tag, volts=3.3))
            elif kind == "5v":
                out.append(pin(pid, name, "power", text, tag, volts=5.0))
            elif kind == "ctl":
                out.append(pin(pid, name, "ctl", text, tag))
            elif kind == "strap":
                out.append(pin(pid, name, "strap", text, tag + ["strapping"]))
            elif kind == "uart":
                out.append(pin(pid, name, "uart", f"{text} {S_ESP_LOGIC}", tag + ["serial"]))
            else:
                out.append(pin(pid, name, "gpio", f"{text} {S_ESP_LOGIC}", tag))
    return out


C3_BUILD = '''
"""ESP32-C3-DevKitC-02. Units: mm, Z up.
Board 25.40 x 38.91 mm, two rows of 15 pins at 2.54 mm pitch, rows 22.86 mm apart: exact (dimension drawing).
J1 (left column, pin 1 at the top) and J3 (right column, pin 1 at the top) from the guide's Header Block tables.
Approximate: the ESP32-C3-WROOM-02 module (17.6 x 13.3 mm, placed from the dimension drawing), the micro-USB connector
and the BOOT and RST buttons (positions read off the drawing). The RGB LED and the other chips are not modelled."""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 38.91
XL, XR = -11.43, 11.43
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_teal"])
for side, x in (("J1", XL), ("J3", XR)):
    for i in range(15):
        y = 17.78 - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x, y, BT + 0.6)
kit.box("module", 17.6, 13.3, 3.0, 0, 12.2, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 12.2, BT + 3.0)
kit.box("usb_port", 7.4, 7.2, 3.2, 0, -16.6, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -16.6, BT + 3.2)
kit.box("boot_btn", 3.3, 5.0, 1.6, -7.6, -16.5, BT, P["steel"], 0.2)
kit.part_anchor("boot", -7.6, -16.5, BT + 1.6)
kit.box("reset_btn", 3.3, 5.0, 1.6, 7.7, -16.5, BT, P["steel"], 0.2)
kit.part_anchor("reset", 7.7, -16.5, BT + 1.6)
kit.text("ESP32-C3", 1.2, 0, 3.0, BT + 0.02, P["silk"])
kit.export()
'''

C3_CODE = r'''
// ESP32-C3-DevKitC-02: scan the I2C bus on GPIO4 (SDA) and GPIO5 (SCL) and print each address that answers.
// GPIO4 and GPIO5 are also JTAG pins; this sketch does not use JTAG. Serial goes through the board's USB-to-UART bridge.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(4, 5);
}

void loop() {
  Serial.println("Scanning...");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("Found device at 0x%02X\n", addr);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No devices found");
  }
  delay(5000);
}
'''

c3 = dict(
    category="board", logic_v=3.3, max_input_v=3.3, camera=[55, 95, 85],
    name="ESP32-C3-DevKitC-02",
    summary="Espressif's ESP32-C3 development board: a WROOM-02 module with a PCB antenna, a micro-USB port with a USB-to-UART bridge, an RGB LED on GPIO8, and 30 header pins.",
    interfaces=["Wi-Fi", "Bluetooth LE", "UART", "I2C", "SPI", "ADC", "PWM", "USB", "JTAG"],
    specs=[["Module", "ESP32-C3-WROOM-02, PCB antenna, 4 MB flash"],
           ["Processor", "ESP32-C3, 32-bit RISC-V, single core, up to 160 MHz (pinout image)"],
           ["Wireless", "Wi-Fi 802.11 b/g/n 2.4 GHz; Bluetooth LE 5 (pinout image)"],
           ["Logic level", "3.3 V"],
           ["Power in", "micro-USB (recommended), or 5 V or 3.3 V on the header. Use one source only."],
           ["Header pins", "30 (15 + 15) at 2.54 mm pitch, rows 22.86 mm apart"],
           ["Board size", "25.40 x 38.91 mm (dimension drawing)"],
           ["Extras", "RGB LED on GPIO8, BOOT (GPIO9) and RST buttons"]],
    pins=c3_pins(),
    parts=[part("module", "ESP32-C3-WROOM-02 module", "The Wi-Fi and Bluetooth LE module with its PCB antenna at the top of the board. Its pins reach the headers, except the flash bus."),
           part("usb", "Micro-USB port", "Power and programming. A USB-to-UART bridge (guide: up to 3 Mbps) handles the serial link."),
           part("boot", "BOOT button", "Holding it while pressing RST enters firmware download mode. It is wired to GPIO9."),
           part("reset", "RST button", "Resets the chip.")],
    gotchas=["Power from one source only. The guide lists three mutually exclusive options: micro-USB, the 5 V pins, or the 3V3 pins.",
             "GPIO2, GPIO8 and GPIO9 are strapping pins. They are read at reset, so a wired load can stop the chip booting.",
             "GPIO18 and GPIO19 are the USB data lines. Keep them free if you need the USB port.",
             "GPIO8 drives the on-board RGB LED, so the LED changes when your sketch uses this pin."],
    model_notes="Exact: the 25.40 x 38.91 mm board outline, the 2.54 mm pitch, the 22.86 mm row spacing (dimension drawing), and the pin names and order of all 30 pins (guide Header Block tables, the pinout image). Pin ids J1_1 to J1_15 are the left column and J3_1 to J3_15 the right column, both counted from the top. Approximate: the WROOM-02 module (17.6 x 13.3 mm, placed from the dimension drawing), the micro-USB connector and the two buttons. The RGB LED and the chips are not modelled.",
    sources=[S("ESP32-C3-DevKitC-02 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c3/esp32-c3-devkitc-02/user_guide.html", "Header Block J1 and J3 tables (pin names and functions), power options, RGB LED on GPIO8, strapping footnote, USB-to-UART bridge"),
             S("ESP32-C3-DevKitC-02 pinout (PNG)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c3/_images/esp32-c3-devkitc-02-v1-pinout.png", "physical order of both columns, BOOT label on GPIO9, RX and TX labels on GPIO20 and GPIO21, USB_D- and USB_D+ on GPIO18 and GPIO19, 160 MHz spec"),
             S("ESP32-C3-DevKitC-02 dimension drawing (PDF)", "https://dl.espressif.com/dl/schematics/DXF_ESP32-C3-DevKitC-02_V1_1_20210121AA.pdf", "board 25.40 x 38.91 mm, 22.86 mm row spacing, 2.54 mm pitch and pin positions")],
    code=dict(title="I2C bus scan on GPIO4 and GPIO5", fqbn="esp32:esp32:esp32c3", libraries=[]),
    wiring=[],
)
emit("esp32-c3-devkitc-02", C3_BUILD, c3, "c3_i2c_scan", C3_CODE)


# ================================================================== ESP32-PICO-KIT-1
# J3 = left column (pin 1 at the top), J2 = right column (pin 1 at the top), from the guide's tables.
PICO_J3 = [
    ("GND", "gnd", "Ground."),
    ("GPIO36", "in", "GPIO36, ADC1_CH0, RTC_GPIO0 (SENSOR_VP). Input only (guide type I)."),
    ("GPIO39", "in", "GPIO39, ADC1_CH3, RTC_GPIO3 (SENSOR_VN). Input only (guide type I)."),
    ("GPIO25", "gpio", "GPIO25, DAC_1, ADC2_CH8, RTC_GPIO6, EMAC_RXD0."),
    ("GPIO26", "gpio", "GPIO26, DAC_2, ADC2_CH9, RTC_GPIO7, EMAC_RXD1."),
    ("GPIO32", "gpio", "GPIO32, 32K_XP (32.768 kHz crystal input), ADC1_CH4, TOUCH9, RTC_GPIO9."),
    ("GPIO33", "gpio", "GPIO33, 32K_XN (32.768 kHz crystal output), ADC1_CH5, TOUCH8, RTC_GPIO8."),
    ("GPIO27", "gpio", "GPIO27, ADC2_CH7, TOUCH7, RTC_GPIO17, EMAC_RX_DV."),
    ("GPIO14", "gpio", "GPIO14, ADC2_CH6, TOUCH6, RTC_GPIO16, MTMS, HSPICLK, HS2_CLK, SD_CLK, EMAC_TXD2."),
    ("GPIO12", "strap", "GPIO12, ADC2_CH5, TOUCH5, RTC_GPIO15, MTDI, HSPIQ. The guide says MTDI must be pulled down at power-on reset. If it is connected, do not hold it high at reset."),
    ("GPIO13", "gpio", "GPIO13, ADC2_CH4, TOUCH4, RTC_GPIO14, MTCK, HSPID."),
    ("GPIO15", "strap", "GPIO15, ADC2_CH3, TOUCH3, RTC_GPIO13, MTDO, HSPICS0, HS2_CMD, SD_CMD, EMAC_RXD3. Strapping pin (ESP32 datasheet, MTDO)."),
    ("GPIO2", "strap", "GPIO2, ADC2_CH2, TOUCH2, RTC_GPIO12, HSPIWP, HS2_DATA0, SD_DATA0."),
    ("GPIO4", "gpio", "GPIO4, ADC2_CH0, TOUCH0, RTC_GPIO10, HSPIHD, HS2_DATA1, SD_DATA1, EMAC_TX_ER."),
    ("GPIO0", "strap", "GPIO0, ADC2_CH1, TOUCH1, RTC_GPIO11, CLK_OUT1, EMAC_TX_CLK. This is the BOOT button: holding BOOT and pressing EN starts firmware download mode (guide)."),
    ("3V3", "3v3", "3.3 V power supply pin. One of three mutually exclusive power options."),
    ("GND", "gnd", "Ground."),
    ("5V", "5v", "5 V pin (EXT_5V). The guide says this pin is connected to a pin of the USB bridge chip, so check the schematic before powering other parts from it."),
]
PICO_J2 = [
    ("GPIO20", "gpio", "GPIO20."),
    ("GPIO21", "gpio", "GPIO21, VSPIHD, EMAC_TX_EN."),
    ("GPIO22", "gpio", "GPIO22, VSPIWP, U0RTS, EMAC_TXD1."),
    ("GPIO19", "gpio", "GPIO19, VSPIQ, U0CTS, EMAC_TXD0."),
    ("GPIO8", "gpio", "GPIO8, SD_DATA1, HS1_DATA1, U2CTS."),
    ("GPIO7", "gpio", "GPIO7, SD_DATA0, HS1_DATA0, U2RTS."),
    ("GPIO5", "strap", "GPIO5, VSPICS0, HS1_DATA6, EMAC_RX_CLK."),
    ("GPIO10", "gpio", "GPIO10, SD_DATA3, SPIWP, HS1_DATA3, U1TXD."),
    ("GPIO9", "gpio", "GPIO9, SD_DATA2, SPIHD, HS1_DATA2, U1RXD."),
    ("RXD0", "uart", "RXD0 = GPIO3, U0RXD, CLK_OUT2. The chip's serial receive."),
    ("TXD0", "uart", "TXD0 = GPIO1, U0TXD, CLK_OUT3, EMAC_RXD2. The chip's serial transmit."),
    ("GPIO35", "in", "GPIO35, ADC1_CH7, RTC_GPIO5. Input only (guide type I)."),
    ("GPIO34", "in", "GPIO34, ADC1_CH6, RTC_GPIO4. Input only (guide type I)."),
    ("GPIO38", "in", "GPIO38, ADC1_CH2, RTC_GPIO2. Input only (guide type I)."),
    ("GPIO37", "in", "GPIO37, ADC1_CH1, RTC_GPIO1. Input only (guide type I)."),
    ("EN", "ctl", "CHIP_PU, the enable and reset input. Pulling it low resets the chip (EN button)."),
    ("GND", "gnd", "Ground."),
    ("3V3", "3v3", "3.3 V power supply pin. One of three mutually exclusive power options."),
]


def pico_pins():
    out = []
    for side, rows in (("J3", PICO_J3), ("J2", PICO_J2)):
        for i, (name, kind, text) in enumerate(rows, start=1):
            pid, tag = f"{side}_{i}", [f"{side}-{i}"]
            if kind == "gnd":
                out.append(pin(pid, name, "gnd", text, tag))
            elif kind == "3v3":
                out.append(pin(pid, name, "power", f"{text} {S_ESP_LOGIC}", tag, volts=3.3))
            elif kind == "5v":
                out.append(pin(pid, name, "power", text, tag, volts=5.0))
            elif kind == "ctl":
                out.append(pin(pid, name, "ctl", text, tag))
            elif kind == "in":
                out.append(pin(pid, name, "input", f"{text} {S_ESP_LOGIC}", tag + ["input only"]))
            elif kind == "strap":
                out.append(pin(pid, name, "strap", text, tag + ["strapping"]))
            elif kind == "uart":
                out.append(pin(pid, name, "uart", f"{text} {S_ESP_LOGIC}", tag + ["serial"]))
            else:
                out.append(pin(pid, name, "gpio", f"{text} {S_ESP_LOGIC}", tag))
    return out


PICO_BUILD = '''
"""ESP32-PICO-KIT-1. Units: mm, Z up.
Board 20.30 x 47.00 mm (PCB layout drawing). Two rows of 18 pins at 2.54 mm pitch: exact pitch. The row spacing of about
17.9 mm is approximate, read off the pin layout image (no figure is stated in the sources). Pin order (top view, USB at the
bottom): the left column is header J3 (pin 1 at the top), the right column is header J2 (pin 1 at the top), from the guide's
tables and pin layout image. Approximate: the ESP32-PICO-V3 module (7 x 7 mm, placed from the image), the micro-USB
connector, the USB-to-UART bridge and the EN and BOOT buttons."""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = 20.30, 47.00
XL, XR = -8.95, 8.95
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_teal"])
for side, x in (("J3", XL), ("J2", XR)):
    for i in range(18):
        y = 21.59 - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x, y, BT + 0.6)
kit.box("module", 7.0, 7.0, 2.2, 1.5, 11.0, BT, P["ic"], 0.1)
kit.part_anchor("module", 1.5, 11.0, BT + 2.2)
kit.box("bridge", 5.5, 5.5, 1.0, 0.5, -8.8, BT, P["ic"], 0.1)
kit.part_anchor("bridge", 0.5, -8.8, BT + 1.0)
kit.box("usb_port", 8.0, 6.0, 3.2, 0, -21.5, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -21.5, BT + 3.2)
kit.box("en_btn", 3.5, 3.5, 1.6, -5.3, 2.3, BT, P["steel"], 0.2)
kit.part_anchor("en", -5.3, 2.3, BT + 1.6)
kit.box("boot_btn", 3.5, 3.5, 1.6, -5.3, -5.7, BT, P["steel"], 0.2)
kit.part_anchor("boot", -5.3, -5.7, BT + 1.6)
kit.text("PICO-KIT", 1.1, 0, 15.0, BT + 0.02, P["silk"], 1.5708)
kit.export()
'''

PICO_CODE = r'''
// ESP32-PICO-KIT-1: scan the I2C bus on GPIO21 (SDA) and GPIO22 (SCL) and print each address that answers.
// Both pins are on header J2. Serial goes through the board's USB-to-UART bridge.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
}

void loop() {
  Serial.println("Scanning...");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("Found device at 0x%02X\n", addr);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No devices found");
  }
  delay(5000);
}
'''

pico = dict(
    category="board", logic_v=3.3, max_input_v=3.3, camera=[55, 95, 85],
    name="ESP32-PICO-KIT-1",
    summary="Espressif's ESP32-PICO-V3 development board: a system-in-package module with 4 MB flash built in, a micro-USB port with a USB-to-UART bridge, and 36 header pins in two rows of 18.",
    interfaces=["Wi-Fi", "Bluetooth", "UART", "I2C", "SPI", "ADC", "DAC", "PWM", "Touch"],
    specs=[["Module", "ESP32-PICO-V3 system-in-package, 4 MB flash (guide)"],
           ["Processor", "ESP32, dual-core, 240 MHz (pin layout image)"],
           ["Wireless", "Wi-Fi 802.11 b/g/n 2.4 GHz; Bluetooth 4.2 BR/EDR and BLE (pin layout image)"],
           ["Logic level", "3.3 V"],
           ["Power in", "micro-USB (recommended), or 5 V or 3.3 V on the header. Use one source only."],
           ["Header pins", "36 (18 + 18) at 2.54 mm pitch"],
           ["Board size", "47.00 x 20.30 mm (PCB layout drawing)"]],
    pins=pico_pins(),
    parts=[part("module", "ESP32-PICO-V3 module", "The system-in-package with the processor, the Wi-Fi and Bluetooth radio, and 4 MB of flash. The guide says it needs only an external antenna matching network. Its pins reach the headers."),
           part("usb", "Micro-USB port", "Power and programming. The guide says power from it is the default."),
           part("bridge", "USB-to-UART bridge", "The chip that turns USB into the serial link used for programming and Serial output."),
           part("en", "EN button", "Resets the chip."),
           part("boot", "BOOT button", "Holding BOOT and pressing EN starts firmware download mode.")],
    gotchas=["Power from one source only. The guide lists three mutually exclusive options: micro-USB, the 5V pins, or the 3V3 pins.",
             "GPIO12 (MTDI) must be pulled down at power-on reset (guide). A load that holds it high during reset can stop the chip booting.",
             "GPIO34 to GPIO39 are input only (guide type I). They have no output driver.",
             "The 5V pin is connected to the USB bridge chip (guide note). Check the schematic before powering other parts from it."],
    model_notes="Exact: the 20.30 x 47.00 mm board outline (PCB layout drawing), the 2.54 mm pitch, and the pin names and order of all 36 pins (guide J2 and J3 tables and the pin layout image). Pin ids J3_1 to J3_18 are the left column and J2_1 to J2_18 the right column, both from the top. Approximate: the row spacing of about 17.9 mm (read off the drawing, not stated), the module (7 x 7 mm, placed from the image), the micro-USB connector, the bridge chip and the two buttons. Only the parts named in the guide are listed.",
    sources=[S("ESP32-PICO-KIT-1 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-pico-kit-1/user_guide.html", "J2 and J3 header tables (pin names and functions), power options, EN and BOOT buttons, MTDI note, 4 MB flash in ESP32-PICO-V3"),
             S("ESP32-PICO-KIT-1 pin layout (PNG)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/_images/esp32-pico-kit-1-pin-layout.png", "physical order of both columns (top view, USB at the bottom), Wi-Fi and Bluetooth versions"),
             S("ESP32-PICO-KIT-1 PCB layout (PDF)", "https://dl.espressif.com/dl/schematics/PCB_ESP32-PICO-KIT-1_V1.0_20200811.pdf", "board 47.00 x 20.30 mm (dimension call-outs)")],
    code=dict(title="I2C bus scan on GPIO21 and GPIO22", fqbn="esp32:esp32:pico32", libraries=[]),
    wiring=[],
)
emit("esp32-pico-kit-1", PICO_BUILD, pico, "pico_i2c_scan", PICO_CODE)


print("batch_official_3: esp32-devkitm-1, esp32-c3-devkitc-02, esp32-pico-kit-1 written")
