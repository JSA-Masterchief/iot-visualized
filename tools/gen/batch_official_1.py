"""Batch: official dev boards from Espressif, Raspberry Pi and Arduino (round 2, group official-boards).

Every pin name and function below was copied from a source that was downloaded and read:
  * Espressif user guides (pin tables J1/J3) and dimension drawings (board size, pin pitch, row spacing)
  * Raspberry Pi 4 datasheet Figure 3 (40-pin header, read from the rendered figure), Pi 4 and Pi 5 mechanical drawings
  * Pico 2 W datasheet (wireless chip, internal GPIO), Arduino pinout PDFs and product pages
Geometry notes are written into each part's model_notes.
"""
import json
import re
from common import COMP, S, pin, part, emit, kicad

base = lambda cid: json.loads((COMP / cid / "component.json").read_text(encoding="utf-8"))
src = lambda cid: (COMP / cid / "build.py").read_text(encoding="utf-8")


def head_of(build, marker):
    """Everything in a base build.py before `marker` (the header/outline part)."""
    return build[:build.index(marker)]


def setp(pins, pid, **kw):
    for p in pins:
        if p["id"] == pid:
            p.update(kw)
            return p
    raise KeyError(pid)


ESP_LOGIC = "3.3 V logic, not 5 V tolerant."
PIN_KIND = {"gnd": "gnd", "3v3": "power", "5v": "power", "ctl": "ctl", "strap": "strap", "gpio": "gpio", "uart": "uart", "nc": "nc", "vbat": "power"}


def esp_pins(rows, j):
    """rows: (name, kind, function text, note) in header order, top to bottom. Returns component pins."""
    out = []
    for i, (name, kind, func, note) in enumerate(rows, start=1):
        pid = f"J{j}_{i}"
        k = PIN_KIND[kind]
        if kind == "gnd":
            text = "Ground. Connect every ground pin together with the sensor's ground."
        elif kind == "3v3":
            out.append(pin(pid, name, "power", "3.3 V power from the board's regulator, or an input when you power the board from 3.3 V. " + note, [f"J{j}-{i}"], volts=3.3))
            continue
        elif kind == "5v":
            out.append(pin(pid, name, "power", "5 V straight from the USB port (or an external 5 V supply). Never connect it to a GPIO. " + note, [f"J{j}-{i}"], volts=5.0))
            continue
        elif kind == "vbat":
            out.append(pin(pid, name, "power", "3.3 V supply or battery input (from the board's datasheet). " + note, [f"J{j}-{i}"], volts=3.3))
            continue
        elif kind == "nc":
            out.append(pin(pid, name, "nc", "Not connected on this board.", [f"J{j}-{i}"]))
            continue
        elif kind == "ctl":
            text = f"{func}. {note}" if note else func
        elif kind == "strap":
            text = f"{func}. Strapping pin: the chip latches its level at power-up or reset as a boot or chip option (see the datasheet's strapping table), so do not force it with a strong pull. {ESP_LOGIC}"
        elif kind == "uart":
            text = f"{func}. It goes to the board's USB-to-UART bridge, which carries uploads and the serial console. {ESP_LOGIC}"
        else:
            text = f"{func}. {ESP_LOGIC} {note}".strip()
        out.append(pin(pid, name, k, text, [f"J{j}-{i}"]))
    return out


# ------------------------------------------------------------------ ESP32 dev kits (shared builder)
GND = ("GND", "gnd", "", "")
ESP_BUILD = '''
"""{title}. Units: mm, Z up.
Board {W} x {H} mm and the 2.54 mm pin pitch with the two pin rows {rowsep} mm apart: exact, from the Espressif
dimension drawing ({dimfile}). Pad heights along each row, the module, the connectors and the small parts are
approximate, placed from the drawing and the board photos."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = {W}, {H}
fam.board(W, H, BT, (0.02, 0.3, 0.1), [])
XL, XR = -{rowsep} / 2, {rowsep} / 2
YTOP = {ytop}
ROWS_L = {nl}
ROWS_R = {nr}
for side, x0, n in (("J1", XL, ROWS_L), ("J3", XR, ROWS_R)):
    for i in range(n):
        y = YTOP - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x0, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{{side}}_{{i + 1}}", x0, y, BT + 0.6)
{chips}
kit.export()
'''

ESP_CHIPS = '''
kit.box("module", {mw}, {mh}, 2.4, 0, {my}, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, {my}, BT + 2.4)
kit.box("ldo", 4.0, 3.0, 1.6, {lx}, {ly}, BT, P["ic"], 0.05)
kit.part_anchor("ldo", {lx}, {ly}, BT + 1.6)
kit.box("rgb_led", 1.6, 1.6, 0.8, {rx}, {ry}, BT, P["white"], 0.1)
kit.part_anchor("rgb", {rx}, {ry}, BT + 0.8)
kit.box("usb_port", 9.0, 7.0, 3.2, {ux}, {uy}, BT, P["steel"], 0.3)
kit.part_anchor("usb", {ux}, {uy}, BT + 3.2)
kit.box("uart_port", 9.0, 7.0, 3.2, {tx}, {ty}, BT, P["steel"], 0.3)
kit.part_anchor("uart", {tx}, {ty}, BT + 3.2)
kit.box("boot_btn", 3.2, 3.2, 1.6, {bx}, {by}, BT, P["steel"], 0.2)
kit.part_anchor("boot", {bx}, {by}, BT + 1.6)
kit.box("reset_btn", 3.2, 3.2, 1.6, {qx}, {qy}, BT, P["steel"], 0.2)
kit.part_anchor("reset", {qx}, {qy}, BT + 1.6)
'''


def esp_chips(**k):
    return ESP_CHIPS.format(**k)


def esp_build(title, W, H, rowsep, ytop, nl, nr, dimfile, mod_label, chips):
    return ESP_BUILD.format(title=title, W=W, H=H, rowsep=rowsep, ytop=ytop, nl=nl, nr=nr, dimfile=dimfile,
                            mod_label=mod_label, chips=chips)


ESP_PARTS = [part("module", "Wi-Fi and Bluetooth module", "A small module with the chip and its antenna, soldered to the board. Most of its pins reach the headers."),
             part("ldo", "3.3 V regulator", "Makes 3.3 V from the 5 V supply. The board's logic runs at 3.3 V."),
             part("rgb", "RGB LED", "A user-controllable RGB LED, driven by one GPIO through a built-in chip."),
             part("usb", "USB port", "Power and programming (the native USB port of the chip)."),
             part("uart", "USB-to-serial port", "A second USB port that talks to the USB-to-serial bridge: the usual serial console."),
             part("boot", "BOOT button", "Hold it while pressing RESET to enter the firmware download mode."),
             part("reset", "RESET button", "Restarts the chip.")]

ESP_BOARD_SPECS = dict(category="board", logic_v=3.3, max_input_v=3.3, camera=[55, 95, 85])


def esp_entry(cid, name, summary, rows1, rows3, module_name, specs, gotchas, notes, sources, code, title, interfaces, extra_parts=None):
    d = dict(name=name, summary=summary, interfaces=interfaces, specs=specs,
             pins=esp_pins(rows1, 1) + esp_pins(rows3, 3), parts=ESP_PARTS + (extra_parts or []), gotchas=gotchas,
             model_notes=notes, sources=sources, code=code, **ESP_BOARD_SPECS)
    return d


USB_OK = "3.3 V logic"

# ---- ESP32-C3-DevKitM-1
C3_J1 = [("GND", "gnd", "", ""), ("3V3", "3v3", "", ""), ("3V3", "3v3", "", ""),
         ("IO2", "strap", "GPIO2, ADC1_CH2, FSPIQ", ""), ("IO3", "gpio", "GPIO3, ADC1_CH3", ""),
         ("GND", "gnd", "", ""), ("RST", "ctl", "RST (chip enable; low resets the chip)", ""),
         ("GND", "gnd", "", ""), ("IO0", "gpio", "GPIO0, ADC1_CH0, XTAL_32K_P", ""),
         ("IO1", "gpio", "GPIO1, ADC1_CH1, XTAL_32K_N", ""), ("IO10", "gpio", "GPIO10, FSPICS0", ""),
         ("GND", "gnd", "", ""), ("5V", "5v", "", ""), ("5V", "5v", "", ""), ("GND", "gnd", "", "")]
C3_J3 = [("GND", "gnd", "", ""), ("TX", "uart", "GPIO21, U0TXD (serial transmit)", ""), ("RX", "uart", "GPIO20, U0RXD (serial receive)", ""),
         ("GND", "gnd", "", ""), ("IO9", "strap", "GPIO9 (boot select)", ""), ("IO8", "strap", "GPIO8, drives the RGB LED", ""),
         ("GND", "gnd", "", ""), ("IO7", "gpio", "GPIO7, FSPID, MTDO", ""), ("IO6", "gpio", "GPIO6, FSPICLK, MTCK", ""),
         ("IO5", "gpio", "GPIO5, ADC2_CH0, FSPIWP, MTDI", ""), ("IO4", "gpio", "GPIO4, ADC1_CH4, FSPIHD, MTMS", ""),
         ("GND", "gnd", "", ""), ("IO18", "gpio", "GPIO18, USB_D-", "The native USB data line; avoid using it as a plain GPIO if you use USB."),
         ("IO19", "gpio", "GPIO19, USB_D+", "The native USB data line; avoid using it as a plain GPIO if you use USB."), ("GND", "gnd", "", "")]
C3_CHIPS = '''
kit.box("module", 13.2, 16.6, 2.4, 0, 10.5, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 10.5, BT + 2.4)
kit.box("ldo", 4.0, 3.0, 1.6, -3.5, -2.0, BT, P["ic"], 0.05)
kit.part_anchor("ldo", -3.5, -2.0, BT + 1.6)
kit.box("rgb_led", 1.6, 1.6, 0.8, 4.5, -4.5, BT, P["white"], 0.1)
kit.part_anchor("rgb", 4.5, -4.5, BT + 0.8)
kit.box("usb_micro", 7.5, 5.0, 3.0, 0, -17.5, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -17.5, BT + 3.0)
kit.box("boot_btn", 3.2, 3.2, 1.6, -4.6, -12.5, BT, P["steel"], 0.2)
kit.part_anchor("boot", -4.6, -12.5, BT + 1.6)
kit.box("reset_btn", 3.2, 3.2, 1.6, 4.6, -12.5, BT, P["steel"], 0.2)
kit.part_anchor("reset", 4.6, -12.5, BT + 1.6)
'''
C3_CODE_BUILD = esp_build("ESP32-C3-DevKitM-1", 25.40, 38.91, 22.86, 17.4, 15, 15,
                          "DIMENSION_ESP32-C3-DEVKITM-1_V1_20200915AA.pdf", "ESP32-C3", C3_CHIPS)

c3 = esp_entry(
    "esp32-c3-devkitm-1", "ESP32-C3-DevKitM-1",
    "Espressif's small Wi-Fi and Bluetooth LE board: a RISC-V chip in a 25 x 39 mm board with 2.54 mm pin headers on both sides and a micro-USB port.",
    C3_J1, C3_J3, "ESP32-C3-MINI-1",
    [["Module", "ESP32-C3-MINI-1 (PCB antenna, 4 MB flash)"], ["Logic level", "3.3 V"], ["Power in", "Micro-USB 5 V, or the 5V or 3V3 pins"],
     ["USB-to-serial", "Single USB-UART bridge chip, up to 3 Mbps"], ["RGB LED", "Addressable, on GPIO8"], ["Board", "25.40 x 38.91 mm"]],
    ["Strapping pins GPIO2, GPIO8 and GPIO9 are read at power-up. A button or sensor that pulls them hard can stop the board from booting.",
     "GPIO18 and GPIO19 are the native USB data lines. Using them as ordinary GPIO breaks USB.",
     "3.3 V logic only. Connect a 5 V sensor's signal lines through a level shifter.",
     "Hold BOOT and press RESET to enter the firmware download mode if an upload fails."],
    "Board outline, pin rows (2.54 mm pitch, rows 22.86 mm apart) and the 25.40 x 38.91 mm size are exact, from the Espressif dimension drawing. Pad heights, the module, LDO, micro-USB and buttons are approximate.",
    [S("ESP32-C3-DevKitM-1 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c3/esp32-c3-devkitm-1/user_guide.html", "pin tables J1/J3, RGB LED on GPIO8, strapping pins, USB-to-UART and boot/reset description"),
     S("ESP32-C3-DevKitM-1 dimension drawing (PDF)", "https://dl.espressif.com/dl/schematics/DIMENSION_ESP32-C3-DEVKITM-1_V1_20200915AA.pdf", "board size 25.40 x 38.91 mm, row spacing 22.86 mm, pin pitch 2.54 mm")],
    dict(title="Cycle the RGB LED", fqbn="esp32:esp32:esp32c3", libraries=[]),
    "ESP32-C3-DevKitM-1", ["Wi-Fi", "Bluetooth LE", "I2C", "SPI", "UART", "ADC", "PWM", "USB"],
)
c3["parts"] = [part("module", "ESP32-C3-MINI-1 module", "The Wi-Fi and Bluetooth LE chip with its PCB antenna at the top of the board."),
               part("ldo", "5 V to 3.3 V regulator", "Makes the board's 3.3 V from the 5 V supply."),
               part("rgb", "RGB LED", "An addressable RGB LED, driven by GPIO8."),
               part("usb", "Micro-USB port", "Power, plus the serial console through the USB-to-UART bridge chip."),
               part("boot", "BOOT button", "Hold it while pressing RESET to enter the firmware download mode."),
               part("reset", "RESET button", "Restarts the chip.")]

# ---- ESP32-C6-DevKitC-1 (two USB-C ports, module on top)
C6_J1 = [("3V3", "3v3", "", ""), ("RST", "ctl", "RST (chip enable; low disables the chip)", ""),
         ("IO4", "strap", "GPIO4, MTMS (JTAG), ADC1_CH4, FSPIHD", ""), ("IO5", "strap", "GPIO5, MTDI (JTAG), ADC1_CH5, FSPIWP", ""),
         ("IO6", "gpio", "GPIO6, MTCK, LP_I2C_SDA, ADC1_CH6", ""), ("IO7", "gpio", "GPIO7, MTDO, LP_I2C_SCL", ""),
         ("IO0", "gpio", "GPIO0, XTAL_32K_P, ADC1_CH0", ""), ("IO1", "gpio", "GPIO1, XTAL_32K_N, ADC1_CH1", ""),
         ("IO8", "strap", "GPIO8, drives the RGB LED", ""), ("IO10", "gpio", "GPIO10", ""), ("IO11", "gpio", "GPIO11", ""),
         ("IO2", "gpio", "GPIO2, LP_GPIO2, ADC1_CH2, FSPIQ", ""), ("IO3", "gpio", "GPIO3, LP_GPIO3, ADC1_CH3", ""),
         ("5V", "5v", "", ""), ("GND", "gnd", "", ""), ("NC", "nc", "", "")]
C6_J3 = [("GND", "gnd", "", ""), ("TX", "uart", "U0TXD, GPIO16, FSPICS0 (serial transmit)", ""), ("RX", "uart", "U0RXD, GPIO17, FSPICS1 (serial receive)", ""),
         ("IO15", "strap", "GPIO15 (strapping pin)", ""), ("IO23", "gpio", "GPIO23, SDIO_DATA3", ""), ("IO22", "gpio", "GPIO22, SDIO_DATA2", ""),
         ("IO21", "gpio", "GPIO21, SDIO_DATA1, FSPICS5", ""), ("IO20", "gpio", "GPIO20, SDIO_DATA0, FSPICS4", ""),
         ("IO19", "gpio", "GPIO19, SDIO_CLK, FSPICS3", ""), ("IO18", "gpio", "GPIO18, SDIO_CMD, FSPICS2", ""),
         ("IO9", "strap", "GPIO9 (strapping pin)", ""), ("GND", "gnd", "", ""), ("IO13", "gpio", "GPIO13, USB_D+", "The native USB data line."),
         ("IO12", "gpio", "GPIO12, USB_D-", "The native USB data line."), ("GND", "gnd", "", ""), ("NC", "nc", "", "")]
C6_CHIPS = esp_chips(mw=18.0, mh=18.3, my=16.8, lx=3.8, ly=3.0, rx=-7.0, ry=-5.0, ux=7.5, uy=-21.5, tx=-7.5, ty=-21.5,
                     bx=5.7, by=-12.0, qx=-7.0, qy=-12.0)
C6 = esp_entry(
    "esp32-c6-devkitc-1", "ESP32-C6-DevKitC-1",
    "Espressif's Wi-Fi 6, Bluetooth LE and Thread/Zigbee board: a 25 x 52 mm board with two USB-C ports, one for the chip and one for the serial bridge.",
    C6_J1, C6_J3, "ESP32-C6-WROOM-1",
    [["Module", "ESP32-C6-WROOM-1 class module (PCB antenna)"], ["Logic level", "3.3 V"], ["Power in", "USB-C 5 V (native port) or the 5V pin"],
     ["Radios", "Wi-Fi 6, Bluetooth LE, IEEE 802.15.4 (Thread, Zigbee)"], ["RGB LED", "Addressable, on GPIO8"], ["Board", "25.40 x 51.80 mm"]],
    ["GPIO4, GPIO5, GPIO8, GPIO9 and GPIO15 are strapping pins, read at power-up. Keep them free of strong pulls at reset.",
     "GPIO12 and GPIO13 are the native USB data lines.",
     "3.3 V logic only. The 5V pin is the input from USB, not a logic level.",
     "The guide labels pin 16 of each row as NC (not connected). Leave it open."],
    "Board outline (25.40 x 51.80 mm) and the two 16-pin rows (2.54 mm pitch, rows 22.86 mm apart) are exact, from the Espressif dimension drawing. The module, pad heights, USB-C ports and buttons are approximate.",
    [S("ESP32-C6-DevKitC-1 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html", "pin tables J1/J3, strapping pins footnote, RGB LED on GPIO8"),
     S("ESP32-C6-DevKitC-1 dimension drawing (PDF)", "https://dl.espressif.com/dl/schematics/esp32-c6-devkitc-1-dimensions_v1.2.pdf", "board size 25.40 x 51.80 mm, row spacing 22.86 mm")],
    dict(title="Cycle the RGB LED", fqbn="esp32:esp32:esp32c6", libraries=[]),
    "ESP32-C6-DevKitC-1", ["Wi-Fi", "Bluetooth LE", "Thread", "Zigbee", "I2C", "SPI", "UART", "ADC", "PWM", "USB"],
)
C6["parts"] = ESP_PARTS
C6["name"] = "ESP32-C6-DevKitC-1"

# ---- ESP32-H2-DevKitM-1
H2_J1 = [("3V3", "3v3", "", ""), ("RST", "ctl", "RST (chip enable; low powers the chip off)", ""), ("IO0", "gpio", "GPIO0, FSPIQ", ""),
         ("IO1", "gpio", "GPIO1, FSPICS0, ADC1_CH0", ""), ("IO2", "gpio", "GPIO2, FSPIWP, ADC1_CH1, MTMS", ""),
         ("IO3", "gpio", "GPIO3, FSPIHD, ADC1_CH2, MTDO", ""), ("IO13", "gpio", "GPIO13, XTAL_32K_P (the 32.768 kHz crystal pin)", ""),
         ("IO14", "gpio", "GPIO14, XTAL_32K_N", ""), ("IO4", "gpio", "GPIO4, FSPICLK, ADC1_CH3, MTCK", ""),
         ("IO5", "gpio", "GPIO5, FSPID, ADC1_CH4, MTDI", ""), ("NC", "nc", "", ""), ("VBAT", "vbat", "", ""),
         ("GND", "gnd", "", ""), ("5V", "5v", "", ""), ("GND", "gnd", "", "")]
H2_J3 = [("GND", "gnd", "", ""), ("TX", "uart", "GPIO24, FSPICS2, U0TXD (serial transmit)", ""), ("RX", "uart", "GPIO23, FSPICS1, U0RXD (serial receive)", ""),
         ("IO10", "gpio", "GPIO10, ZCD0", ""), ("IO11", "gpio", "GPIO11, ZCD1", ""), ("IO25", "strap", "GPIO25, FSPICS3", ""),
         ("IO12", "gpio", "GPIO12", ""), ("IO8", "strap", "GPIO8, drives the RGB LED inside the module, LOG", ""),
         ("IO22", "gpio", "GPIO22", ""), ("GND", "gnd", "", ""), ("IO9", "strap", "GPIO9, BOOT (boot select)", ""),
         ("GND", "gnd", "", ""), ("IO27", "gpio", "GPIO27, FSPICS5, USB_D+", "The native USB data line."),
         ("IO26", "gpio", "GPIO26, FSPICS4, USB_D-", "The native USB data line."), ("GND", "gnd", "", "")]
H2_CHIPS = esp_chips(mw=13.2, mh=11.1, my=18.6, lx=4.6, ly=6.2, rx=-8.0, ry=-3.6, ux=7.3, uy=-20.5, tx=-7.3, ty=-20.5,
                     bx=5.8, by=-13.6, qx=-4.6, qy=-13.6)
H2 = esp_entry(
    "esp32-h2-devkitm-1", "ESP32-H2-DevKitM-1",
    "Espressif's low-power board for Bluetooth LE and Thread/Zigbee (802.15.4): a 25 x 48 mm board with a USB-C port for the chip and a USB-C serial port.",
    H2_J1, H2_J3, "ESP32-H2-MINI-1",
    [["Module", "ESP32-H2-MINI-1 (PCB antenna, 4 MB flash)"], ["Logic level", "3.3 V"], ["Power in", "USB-C 5 V (native or serial port) or the 5V pin"],
     ["Radios", "Bluetooth LE 5, IEEE 802.15.4 (Thread, Zigbee)"], ["RGB LED", "On the module, driven by GPIO8"], ["Board", "25.40 x 48.26 mm"]],
    ["GPIO9 is the BOOT pin. Hold BOOT while pressing RESET to enter the download mode.",
     "GPIO26 and GPIO27 are the native USB data lines.",
     "GPIO13 and GPIO14 are the 32.768 kHz crystal pins on boards that populate the crystal. Check the board's PW number before using them.",
     "The VBAT pin accepts 3.3 V or a battery. Do not feed it 5 V."],
    "Board outline (25.40 x 48.26 mm) and the 2.54 mm pin pitch with rows 22.86 mm apart are exact, from the Espressif dimension drawing. Pad heights (approximate: measured from the drawing), the module, USB-C ports and buttons are approximate.",
    [S("ESP32-H2-DevKitM-1 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32h2/esp32-h2-devkitm-1/user_guide.html", "pin tables J1/J3, BOOT on GPIO9, RGB LED on GPIO8, crystal note"),
     S("ESP32-H2-DevKitM-1 dimension drawing (PDF)", "https://dl.espressif.com/dl/schematics/esp32-h2-devkitm-1_v1.2_dimension.pdf", "board size 25.40 x 48.26 mm, row spacing 22.86 mm")],
    dict(title="Cycle the RGB LED", fqbn="esp32:esp32:esp32h2", libraries=[]),
    "ESP32-H2-DevKitM-1", ["Bluetooth LE", "Thread", "Zigbee", "I2C", "SPI", "UART", "ADC", "PWM", "USB"],
)
H2["parts"] = ESP_PARTS

# ---- ESP32-S3-DevKitC-1 v1.1
S3_J1 = [("3V3", "3v3", "", ""), ("3V3", "3v3", "", ""), ("RST", "ctl", "EN (chip enable; low resets the chip)", ""),
         ("IO4", "gpio", "RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3", ""), ("IO5", "gpio", "RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4", ""),
         ("IO6", "gpio", "RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5", ""), ("IO7", "gpio", "RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6", ""),
         ("IO15", "gpio", "RTC_GPIO15, GPIO15, U0RTS, ADC2_CH4, XTAL_32K_P", ""), ("IO16", "gpio", "RTC_GPIO16, GPIO16, U0CTS, ADC2_CH5, XTAL_32K_N", ""),
         ("IO17", "gpio", "RTC_GPIO17, GPIO17, U1TXD, ADC2_CH6", ""), ("IO18", "gpio", "RTC_GPIO18, GPIO18, U1RXD, ADC2_CH7, CLK_OUT3", ""),
         ("IO8", "gpio", "RTC_GPIO8, GPIO8, TOUCH8, ADC1_CH7, SUBSPICS1", ""), ("IO3", "strap", "RTC_GPIO3, GPIO3, TOUCH3, ADC1_CH2", ""),
         ("IO46", "strap", "GPIO46", ""), ("IO9", "gpio", "RTC_GPIO9, GPIO9, TOUCH9, ADC1_CH8, FSPIHD", ""),
         ("IO10", "gpio", "RTC_GPIO10, GPIO10, TOUCH10, ADC1_CH9, FSPICS0", ""), ("IO11", "gpio", "RTC_GPIO11, GPIO11, TOUCH11, ADC2_CH0, FSPID", ""),
         ("IO12", "gpio", "RTC_GPIO12, GPIO12, TOUCH12, ADC2_CH1, FSPICLK", ""), ("IO13", "gpio", "RTC_GPIO13, GPIO13, TOUCH13, ADC2_CH2, FSPIQ", ""),
         ("IO14", "gpio", "RTC_GPIO14, GPIO14, TOUCH14, ADC2_CH3, FSPIWP", ""), ("5V", "5v", "", ""), ("GND", "gnd", "", "")]
S3_J3 = [("GND", "gnd", "", ""), ("TX", "uart", "U0TXD, GPIO43, CLK_OUT1 (serial transmit)", ""), ("RX", "uart", "U0RXD, GPIO44, CLK_OUT2 (serial receive)", ""),
         ("IO1", "gpio", "RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0", ""), ("IO2", "gpio", "RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1", ""),
         ("IO42", "gpio", "MTMS, GPIO42", ""), ("IO41", "gpio", "MTDI, GPIO41, CLK_OUT1", ""), ("IO40", "gpio", "MTDO, GPIO40, CLK_OUT2", ""),
         ("IO39", "gpio", "MTCK, GPIO39, CLK_OUT3, SUBSPICS1", ""), ("IO38", "gpio", "GPIO38, FSPIWP, SUBSPIWP, drives the RGB LED", ""),
         ("IO37", "gpio", "SPIDQS, GPIO37, FSPIQ, SUBSPIQ", ""), ("IO36", "gpio", "SPIIO7, GPIO36, FSPICLK, SUBSPICLK", ""),
         ("IO35", "gpio", "SPIIO6, GPIO35, FSPID, SUBSPID", ""), ("IO0", "strap", "RTC_GPIO0, GPIO0 (the boot select pin)", ""),
         ("IO45", "strap", "GPIO45", ""), ("IO48", "gpio", "GPIO48, SPICLK_N, SUBSPICLK_N_DIFF", ""), ("IO47", "gpio", "GPIO47, SPICLK_P, SUBSPICLK_P_DIFF", ""),
         ("IO21", "gpio", "RTC_GPIO21, GPIO21", ""), ("IO20", "gpio", "RTC_GPIO20, GPIO20, U1CTS, ADC2_CH9, CLK_OUT1, USB_D+", "The native USB data line."),
         ("IO19", "gpio", "RTC_GPIO19, GPIO19, U1RTS, ADC2_CH8, CLK_OUT2, USB_D-", "The native USB data line."), ("GND", "gnd", "", ""), ("GND", "gnd", "", "")]
S3_CHIPS = esp_chips(mw=18.0, mh=25.5, my=16.0, lx=4.5, ly=-5.0, rx=-4.0, ry=0.5, ux=7.0, uy=-28.0, tx=-8.4, ty=-28.0,
                     bx=-5.8, by=-17.0, qx=5.6, qy=-17.0)
S3 = esp_entry(
    "esp32-s3-devkitc-1", "ESP32-S3-DevKitC-1",
    "Espressif's ESP32-S3 development board: a Wi-Fi and Bluetooth LE module with a native USB port and a serial bridge, on a 25 x 63 mm board with 22-pin headers on both sides.",
    S3_J1, S3_J3, "ESP32-S3-WROOM-1",
    [["Module", "ESP32-S3-WROOM-1 class module (PCB antenna)"], ["Logic level", "3.3 V"], ["Power in", "USB-C 5 V (native port) or the 5V pin"],
     ["Radios", "Wi-Fi and Bluetooth Low Energy"], ["RGB LED", "Addressable, on GPIO38"], ["Board", "25.40 x 62.74 mm"]],
    ["The 5V pin is the input from USB, not a logic level. Connect only 3.3 V signals to the GPIO pins.",
     "GPIO19 and GPIO20 are the native USB data lines. Using them as plain GPIO breaks native USB.",
     "GPIO43 and GPIO44 are the serial pins (U0TXD and U0RXD) for the USB-to-UART bridge. On modules with octal flash or PSRAM (for example the N16R8 boards), GPIO35, GPIO36 and GPIO37 are used by that memory and are not free.",
     "The RGB LED is on GPIO38 on the v1.1 board. The v1.0 board uses GPIO48 (the guide), and the Arduino core also defines LED_BUILTIN as GPIO48, so the on-board LED is dark on a v1.1 board unless you use GPIO38."],
    "Board outline (25.40 x 62.74 mm), the 22-pin rows and the 2.54 mm pitch are from the v1.1 guide and the board's dimension drawing. The module, pad heights, USB ports and buttons are approximate. The dimension drawing's title block reads ESP32-C3-DevKitC-1, which looks like a template carry-over; the outline and pin rows match the S3 guide, so the S3 guide was followed for pin names.",
    [S("ESP32-S3-DevKitC-1 v1.1 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html", "pin tables J1/J3 (22 pins per side), RGB LED on GPIO38, serial and USB pins"),
     S("ESP32-S3-DevKitC-1 v1.1 dimension drawing (PDF)", "https://dl.espressif.com/dl/schematics/esp_idf/DXF_ESP32-S3-DevKitC-1_V1.1_20220429.pdf", "board size 25.40 x 62.74 mm and 2.54 mm pitch"),
     S("Arduino-ESP32 3.2.0 esp32s3 board variant (pins_arduino.h)", "https://raw.githubusercontent.com/espressif/arduino-esp32/3.2.0/variants/esp32s3/pins_arduino.h", "PIN_RGB_LED 48, so LED_BUILTIN and RGB_BUILTIN are GPIO48 in the core")],
    dict(title="Cycle the RGB LED", fqbn="esp32:esp32:esp32s3", libraries=[]),
    "ESP32-S3-DevKitC-1", ["Wi-Fi", "Bluetooth LE", "I2C", "SPI", "UART", "ADC", "PWM", "Touch", "USB"],
)
S3["parts"] = ESP_PARTS
S3["name"] = "ESP32-S3-DevKitC-1"

ESP_CODE = {
    "esp32-c3-devkitm-1": ("c3_rgb", "ESP32-C3-DevKitM-1: cycle the RGB LED (GPIO8) through red, green and blue.", 8),
    "esp32-c6-devkitc-1": ("c6_rgb", "ESP32-C6-DevKitC-1: cycle the RGB LED (GPIO8) through red, green and blue.", 8),
    "esp32-h2-devkitm-1": ("h2_rgb", "ESP32-H2-DevKitM-1: cycle the RGB LED (GPIO8) through red, green and blue.", 8),
    "esp32-s3-devkitc-1": ("s3_rgb", "ESP32-S3-DevKitC-1 v1.1: cycle the RGB LED (GPIO38) through red, green and blue.", 38),
}
ESP_ENTRIES = {"esp32-c3-devkitm-1": (c3, C3_CODE_BUILD), "esp32-c6-devkitc-1": (C6, esp_build("ESP32-C6-DevKitC-1", 25.40, 51.80, 22.86, 24.75, 16, 16, "esp32-c6-devkitc-1-dimensions_v1.2.pdf", "ESP32-C6", C6_CHIPS)),
               "esp32-h2-devkitm-1": (H2, esp_build("ESP32-H2-DevKitM-1", 25.40, 48.26, 22.86, 22.72, 15, 15, "esp32-h2-devkitm-1_v1.2_dimension.pdf", "ESP32-H2", H2_CHIPS)),
               "esp32-s3-devkitc-1": (S3, esp_build("ESP32-S3-DevKitC-1 v1.1", 25.40, 62.74, 22.86, 29.8, 22, 22, "DXF_ESP32-S3-DevKitC-1_V1.1_20220429.pdf", "ESP32-S3", S3_CHIPS))}


def write_esp(cid):
    d, build = ESP_ENTRIES[cid]
    sketch_name, title, gpio = ESP_CODE[cid][0], ESP_CODE[cid][1], ESP_CODE[cid][2]
    data = dict(d)
    emit(cid, build, data, sketch_name, f"""
// {title}
// The RGB LED is driven by one GPIO through a built-in chip: neopixelWrite(pin, red, green, blue).
// Nothing to wire: the LED is on the board.

const int RGB_PIN = {gpio};

void setup() {{}}

void loop() {{
  neopixelWrite(RGB_PIN, 40, 0, 0);
  delay(500);
  neopixelWrite(RGB_PIN, 0, 40, 0);
  delay(500);
  neopixelWrite(RGB_PIN, 0, 0, 40);
  delay(500);
}}
""")


for cid in ESP_ENTRIES:
    write_esp(cid)

print("esp dev kits written")

# ------------------------------------------------------------------ Raspberry Pi 4 B and Pi 5 (85 x 56 mm, 40-pin header)
# Header pin map: Raspberry Pi 4 datasheet Figure 3 (read from the rendered figure, pins 1-40).
PI_HDR = {1: "3V3", 2: "5V", 3: "GPIO2", 4: "5V", 5: "GPIO3", 6: "GND", 7: "GPIO4", 8: "GPIO14", 9: "GND", 10: "GPIO15",
          11: "GPIO17", 12: "GPIO18", 13: "GPIO27", 14: "GND", 15: "GPIO22", 16: "GPIO23", 17: "3V3", 18: "GPIO24", 19: "GPIO10", 20: "GND",
          21: "GPIO9", 22: "GPIO25", 23: "GPIO11", 24: "GPIO8", 25: "GND", 26: "GPIO7", 27: "ID_SD", 28: "ID_SC", 29: "GPIO5", 30: "GND",
          31: "GPIO6", 32: "GPIO12", 33: "GPIO13", 34: "GND", 35: "GPIO19", 36: "GPIO16", 37: "GPIO26", 38: "GPIO20", 39: "GND", 40: "GPIO21"}
PI_ALT = {2: "I2C1 SDA", 3: "I2C1 SCL", 14: "UART TX", 15: "UART RX", 10: "SPI0 MOSI", 9: "SPI0 MISO", 11: "SPI0 SCLK", 8: "SPI0 CE0", 7: "SPI0 CE1",
          12: "PWM0", 13: "PWM1", 18: "PWM0 / PCM CLK", 19: "PWM1 / PCM FS", 4: "GPCLK0"}
PI_LOGIC = "3.3 V logic and NOT 5 V tolerant. A 5 V signal here can destroy the processor."


def pi_pins():
    out = []
    for n, nm in PI_HDR.items():
        pid = f"P{n}"
        tags = [f"pin {n}"]
        if nm == "3V3":
            out.append(pin(pid, "3V3", "power", "3.3 V supply out, shared with the board. Small loads only.", tags, volts=3.3))
        elif nm == "5V":
            out.append(pin(pid, "5V", "power", "5 V straight from the board's 5 V input. Never connect it to a GPIO.", tags, volts=5.0))
        elif nm == "GND":
            out.append(pin(pid, "GND", "gnd", "Ground.", tags))
        elif nm.startswith("ID_"):
            out.append(pin(pid, nm, "nc", "Reserved for a HAT's ID EEPROM. Leave unconnected unless you are adding one.", tags))
        else:
            g = int(nm[4:])
            if g in PI_ALT:
                tags.append(PI_ALT[g])
            out.append(pin(pid, nm, "gpio", f"{nm} (BCM numbering): {PI_LOGIC}", tags))
    return out


PI_BUILD = '''
"""{title}. Units: mm, Z up.
Board 85 x 56 mm (3.0 mm corner radius), four 2.7 mm holes at x = -39 / +19 and y = +/-24.5 mm, and the 2 x 20 header
centred at x = -10 mm, y = +24.5 mm: exact, from the Raspberry Pi mechanical drawing ({mech}).
Chip and connector bodies: placed at the drawing's positions with the drawing's envelope sizes; they are approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 85.0, 56.0
HX, HY = -10.0, 24.5
fam.board(W, H, BT, (0.02, 0.3, 0.1), [(-39.0, 24.5), (19.0, 24.5), (-39.0, -24.5), (19.0, -24.5)], hole_r=1.35)
kit.box("header_body", 50.8, 5.08, 8.5, HX, HY, BT, P["plastic"], 0.2)
for n in range(1, 41):
    col = (n - 1) // 2
    inner = (n % 2 == 1)
    x = HX - 24.13 + col * 2.54
    y = HY - 1.27 if inner else HY + 1.27
    kit.box("pin", 0.64, 0.64, 8.5, x, y, BT, P["gold"], 0.06)
    kit.pin_anchor(f"P{{n}}", x, y, BT + 8.5)
{chips}
kit.export()
'''

PI4_CHIPS = '''
kit.box("soc", 11.5, 15.0, 1.6, 2.45, 4.2, BT, P["ic"], 0.1)
kit.part_anchor("soc", 2.45, 4.2, BT + 1.6)
kit.box("ram", 15.0, 15.0, 2.4, -13.2, 4.2, BT, P["ic"], 0.1)
kit.part_anchor("ram", -13.2, 4.2, BT + 2.4)
kit.box("usb_c_power", 21.3, 15.6, 13.5, 34.75, 17.7, BT, P["steel"], 0.2)
kit.part_anchor("power", 34.75, 17.7, BT + 13.5)
kit.box("hdmi_0", 17.3, 13.2, 16.0, 36.7, -1.1, BT, P["steel"], 0.2)
kit.box("hdmi_1", 17.3, 13.2, 16.0, 36.7, -19.1, BT, P["steel"], 0.2)
kit.part_anchor("hdmi", 36.7, -1.1, BT + 16.0)
kit.box("usb_a_1", 6.4, 7.5, 16.0, -16.4, -25.4, BT, P["steel"], 0.2)
kit.box("usb_a_2", 6.2, 7.5, 16.0, -2.9, -25.4, BT, P["steel"], 0.2)
kit.part_anchor("usb", -9.6, -25.4, BT + 16.0)
kit.box("ethernet", 8.6, 7.3, 3.2, -31.1, -25.3, BT, P["steel"], 0.2)
kit.part_anchor("ethernet", -31.1, -25.3, BT + 3.2)
kit.box("camera_connector", 3.3, 19.2, 5.5, -39.3, 1.65, BT, P["plastic"], 0.1)
kit.part_anchor("camera", -39.3, 1.65, BT + 5.5)
kit.box("display_connector", 4.0, 22.5, 5.5, 4.8, -16.8, BT, P["plastic"], 0.1)
kit.part_anchor("display", 4.8, -16.8, BT + 5.5)
'''

PI5_CHIPS = '''
kit.box("soc", 11.9, 12.2, 1.8, 15.5, 7.7, BT, P["ic"], 0.1)
kit.part_anchor("soc", 15.5, 7.7, BT + 1.8)
kit.box("rp1", 14.6, 10.3, 1.6, -10.2, 11.7, BT, P["ic"], 0.1)
kit.part_anchor("rp1", -10.2, 11.7, BT + 1.6)
kit.box("ram", 15.5, 16.8, 2.4, -10.2, -5.2, BT, P["ic"], 0.1)
kit.part_anchor("ram", -10.2, -5.2, BT + 2.4)
kit.box("usb_upper", 17.3, 12.7, 16.0, 37.2, 19.7, BT, P["steel"], 0.2)
kit.box("usb_lower", 17.3, 14.9, 16.0, 37.2, 2.3, BT, P["steel"], 0.2)
kit.part_anchor("usb_upper", 37.2, 19.7, BT + 16.0)
kit.part_anchor("usb_lower", 37.2, 2.3, BT + 16.0)
kit.box("ethernet", 17.1, 16.6, 13.3, 32.6, -17.8, BT, P["steel"], 0.2)
kit.part_anchor("ethernet", 32.6, -17.8, BT + 13.3)
kit.box("usb_c_power", 8.7, 8.4, 3.0, -31.7, -25.1, BT, P["steel"], 0.3)
kit.part_anchor("power", -31.7, -25.1, BT + 3.0)
kit.box("hdmi_0", 7.1, 8.1, 3.4, -16.4, -25.0, BT, P["steel"], 0.2)
kit.box("hdmi_1", 6.8, 8.1, 3.4, -3.3, -25.0, BT, P["steel"], 0.2)
kit.part_anchor("hdmi_0", -16.4, -25.0, BT + 3.4)
kit.part_anchor("hdmi_1", -3.3, -25.0, BT + 3.4)
kit.box("mipi_connector", 4.3, 10.8, 3.0, -40.3, 3.0, BT, P["plastic"], 0.1)
kit.part_anchor("mipi", -40.3, 3.0, BT + 3.0)
kit.box("fan_header", 2.6, 5.0, 3.0, 24.5, 21.0, BT, P["plastic"], 0.1)
kit.part_anchor("fan", 24.5, 21.0, BT + 3.0)
'''

PI_CODE_TXT = '''
# Blink an LED on GPIO17 (header pin 11). Wiring: pin 11 -> 330 Ohm -> LED anode; LED cathode -> pin 9 (GND)
# Run with: python3 blink.py
from signal import pause
from gpiozero import LED

led = LED(17)
led.blink(on_time=0.5, off_time=0.5)
pause()
'''

pi4_pins = pi_pins()
pi4 = dict(category="board", logic_v=3.3, max_input_v=3.3, camera=[40, 70, 60],
           name="Raspberry Pi 4 Model B",
           summary="A quad-core 1.5 GHz Arm Linux computer on an 85 x 56 mm board, with two micro-HDMI ports, Gigabit Ethernet and the 40-pin GPIO header.",
           interfaces=["Wi-Fi", "Bluetooth", "Ethernet", "I2C", "SPI", "UART", "PWM", "USB"],
           specs=[["SoC", "BCM2711: quad-core Arm Cortex-A72 at 1.5 GHz"], ["RAM", "1, 2, 4 or 8 GB LPDDR4"], ["Video", "2 x micro-HDMI, up to 4Kp60"],
                  ["Network", "Gigabit Ethernet"], ["GPIO", "28 user GPIO on the 40-pin header, 3.3 V logic"], ["Board", "85 x 56 mm"]],
           pins=pi4_pins,
           parts=[part("soc", "BCM2711", "The main processor."), part("ram", "LPDDR4 RAM", "Memory package beside the processor."),
                  part("power", "USB-C power input", "5 V, 3 A supply recommended."), part("hdmi", "Micro-HDMI ports", "Two micro-HDMI video outputs."),
                  part("usb", "USB 3 ports", "Two USB ports (stacked pair on the bottom edge)."), part("ethernet", "Gigabit Ethernet", "Wired network port."),
                  part("camera", "Camera connector", "Flat cable connector for a camera module (CSI)."), part("display", "Display connector", "Flat cable connector for a display (DSI).")],
           gotchas=["GPIO are 3.3 V and not 5 V tolerant. HC-SR04 echo and most 5 V sensors need a level shifter.",
                    "Pin 27 and 28 (ID_SD, ID_SC) are for HAT EEPROMs. Leave them unconnected.",
                    "Shut down with sudo shutdown before pulling power, or the SD card can be corrupted.",
                    "The processor is much faster than the Zero's, but it is Linux, not a real-time microcontroller."],
           model_notes="Exact: board outline (85 x 56 mm, 3 mm corners), mounting holes, and the 40-pin header position and pin rows (pin map from the Pi 4 datasheet Figure 3). Approximate: all chip and connector bodies, placed at the drawing's positions with the drawing's envelope sizes and heights.",
           sources=[S("Raspberry Pi 4 Model B mechanical drawing (PDF)", "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf", "board size, hole positions and spacing, header position, connector envelopes"),
                    S("Raspberry Pi 4 Model B datasheet (PDF)", "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf", "40-pin header pin assignments (Figure 3), BCM2711, RAM options, ports, 3.3 V GPIO")],
           code=dict(title="Blink an LED with gpiozero", fqbn="python", libraries=[]))
pi4.pop("code", None)
pi4["code"] = dict(title="Blink an LED with gpiozero", fqbn="python", libraries=[])
emit("raspberry-pi-4-model-b", PI_BUILD.format(title="Raspberry Pi 4 Model B", mech="raspberry-pi-4-mechanical-drawing.pdf", chips=PI4_CHIPS).replace("{{n}}", "{n}"), pi4, "blink_gpiozero", PI_CODE_TXT, ext="py")

pi5_pins = pi_pins()
pi5 = dict(category="board", logic_v=3.3, max_input_v=3.3, camera=[40, 70, 60],
           name="Raspberry Pi 5",
           summary="A quad-core 2.4 GHz Arm Linux computer on the same 85 x 56 mm board, with an RP1 I/O chip, PCIe for fast add-ons, two USB 3 ports, and the 40-pin header.",
           interfaces=["Wi-Fi", "Bluetooth", "Ethernet", "I2C", "SPI", "UART", "PWM", "USB", "PCIe"],
           specs=[["SoC", "BCM2712: quad-core Arm Cortex-A76 at 2.4 GHz"], ["I/O chip", "RP1 (southbridge)"], ["RAM", "1, 2, 4, 8 or 16 GB LPDDR4X"],
                  ["Network", "Gigabit Ethernet (PoE+ with a HAT)"], ["Storage add-on", "PCIe 2.0 x1 (needs an M.2 HAT)"], ["GPIO", "40-pin header, 3.3 V logic"], ["Board", "85 x 56 mm"]],
           pins=pi5_pins,
           parts=[part("soc", "BCM2712", "The main quad-core processor."), part("rp1", "RP1", "The I/O chip that runs the USB, Ethernet and GPIO controllers."),
                  part("ram", "LPDDR4X RAM", "Memory package."), part("usb_upper", "USB 3 ports (upper stack)", "A stacked pair of USB 3 ports."),
                  part("usb_lower", "USB ports (lower stack)", "A second stacked pair of USB ports."), part("ethernet", "Gigabit Ethernet", "Wired network port."),
                  part("power", "USB-C power input", "5 V, 5 A supply with Power Delivery."), part("hdmi_0", "Micro-HDMI port 1", "Micro-HDMI video output."),
                  part("hdmi_1", "Micro-HDMI port 2", "Second micro-HDMI video output."),
                  part("mipi", "MIPI camera/display connector", "Flat cable connector for a camera or display."), part("fan", "Fan connector", "The board's fan connector, shown on the mechanical drawing.")],
           gotchas=["GPIO are 3.3 V and not 5 V tolerant. Use a level shifter for 5 V sensors.",
                    "Pins 27 and 28 (ID_SD, ID_SC) are for HAT EEPROMs. Leave them unconnected.",
                    "Pi 5 uses a different GPIO chip (RP1). Old scripts that poke /dev/mem registers from a Pi 4 will not work.",
                    "Use a 5 A USB-C supply. Weaker supplies cause undervoltage warnings and random reboots."],
           model_notes="Exact: board outline (85 x 56 mm), hole positions (x = -39 / +19 mm, y = +/-24.5 mm), and the 40-pin header position (pin map from the standard 40-pin header, verified on the Pi 4 datasheet Figure 3). Approximate: all chip and connector bodies, placed from the Pi 5 mechanical drawing's outline; the RP1 and RAM outlines are approximate.",
           sources=[S("Raspberry Pi 5 mechanical drawing (PDF)", "https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf", "board size, hole positions, header position, connector outlines"),
                    S("Raspberry Pi 5 product brief (PDF)", "https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-product-brief.pdf", "BCM2712 quad-core 2.4 GHz, RP1, LPDDR4X options, USB 3 ports, PCIe 2.0 x1, USB-C 5 V/5 A"),
                    S("Raspberry Pi 4 Model B datasheet (PDF)", "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf", "40-pin header pin assignments (Figure 3), used for the shared header map")],
           code=dict(title="Blink an LED with gpiozero", fqbn="python", libraries=[]))
emit("raspberry-pi-5", PI_BUILD.format(title="Raspberry Pi 5", mech="raspberry-pi-5-mechanical-drawing.pdf", chips=PI5_CHIPS), pi5, "blink_gpiozero", PI_CODE_TXT, ext="py")

# ------------------------------------------------------------------ Raspberry Pi Pico 2 W (same board as the Pico 2, with the CYW43439 wireless chip)
pico_head = head_of(src("raspberry-pi-pico"), 'kit.box("rp2040"')
p2 = base("raspberry-pi-pico-2")
p2["max_input_v"] = 3.3
pw2 = dict(p2)
pw2.pop("id", None)
pw2_pins = []
for p in p2["pins"]:
    q = dict(p)
    if q["id"] == "GP25":
        q["text"] = "GPIO25 is the wireless chip's SPI chip select, not a free GPIO on the Pico 2 W. Driving it breaks Wi-Fi and Bluetooth."
        q["tags"] = [t for t in q.get("tags", []) if not t.startswith("LED")] + ["wireless CS"]
    if q["id"] == "GP23":
        q["text"] = "GPIO23 turns the wireless chip on or off. Not a free GPIO on the Pico 2 W."
        q["tags"] = ["internal: wireless power"]
    if q["id"] == "GP24":
        q["text"] = "GPIO24 is the wireless chip's SPI data and interrupt line. Not a free GPIO on the Pico 2 W."
        q["tags"] = ["internal: wireless SPI"]
    if q["id"] == "GP29":
        q["text"] = "GPIO29 measures the system voltage (VSYS/3) through the wireless chip's ADC mode. Not a free GPIO on the Pico 2 W."
        q["tags"] = ["internal: VSYS sense"]
    pw2_pins.append(q)
pw2.update(name="Raspberry Pi Pico 2 W",
           summary="The Pico 2 with 2.4 GHz Wi-Fi and Bluetooth 5.2 added by an Infineon CYW43439 chip, in the same 21 x 51 mm shape and pinout as the Pico 2.",
           interfaces=p2["interfaces"] + ["Wi-Fi", "Bluetooth"],
           specs=p2["specs"] + [["Wireless", "Infineon CYW43439: 2.4 GHz 802.11n Wi-Fi, Bluetooth 5.2 (BLE and Classic)"]],
           pins=pw2_pins,
           parts=[part("mcu", "RP2350", "The dual-core microcontroller (Arm Cortex-M33 or RISC-V cores), same as the Pico 2."),
                  part("wireless", "CYW43439", "The Wi-Fi and Bluetooth chip, connected to the RP2350 over SPI. It also drives the onboard LED."),
                  part("antenna", "Onboard antenna", "At the far end from USB. Keep metal and fingers away from it for range."),
                  part("usb", "Micro-USB", "Power and programming."), part("bootsel", "BOOTSEL button", "Hold while plugging in to get the USB drive."),
                  part("flash", "4 MB flash", "Holds your program."), part("smps", "Buck-boost regulator", "Makes 3.3 V from 1.8 to 5.5 V.")],
           gotchas=["The LED is on the wireless chip, not on a GPIO: use LED_BUILTIN in the Arduino core.",
                    "GPIO23, 24, 25 and 29 are used by the wireless chip. Do not use them as normal pins.",
                    "Code and UF2 files built for the Pico W (RP2040) do not run on the Pico 2 W (RP2350).",
                    "Keep the antenna end of the board clear of metal."],
           model_notes="Exact: board outline (21 x 51 mm, from the Pico 2 W datasheet), four 2.1 mm mounting holes and the 40-pin layout (shared with the Pico 2). Approximate: chip, flash, SMPS, BOOTSEL and antenna placement.",
           sources=[S("Raspberry Pi Pico 2 W datasheet (PDF)", "https://datasheets.raspberrypi.com/picow/pico-2-w-datasheet.pdf", "CYW43439 wireless and Bluetooth 5.2, internal GPIO 23/24/25/29, LED on the wireless chip, 21 x 51 mm and mounting holes"),
                    S("Raspberry Pi Pico 2 datasheet (PDF)", "https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf", "RP2350 pin layout shared with the Pico 2 W")] ,
           code=dict(title="Blink the wireless-chip LED", fqbn="rp2040:rp2040:rpipico2w", libraries=[]))
pw2["code"] = dict(title="Blink the wireless-chip LED", fqbn="rp2040:rp2040:rpipico2w", libraries=[])
pico2w_build = pico_head + '''
kit.box("rp2350", 7.0, 7.0, 0.9, 0, -4.5, BT, P["ic"], 0.05)
kit.text("RP2350", 1.1, 0, -4.5, BT + 0.92, P["silk"])
kit.part_anchor("mcu", 0, -4.5, BT + 1.5)
kit.box("flash", 5.3, 5.3, 1.6, 0, -13.5, BT, P["ic"], 0.05)
kit.part_anchor("flash", 0, -13.5, BT + 2.2)
kit.box("bootsel", 3.6, 3.6, 1.4, -3.4, 13.8, BT, P["steel"], 0.15)
kit.cyl("bootsel_cap", 1.2, 0.7, -3.4, 13.8, BT + 1.4, P["white"], 24)
kit.part_anchor("bootsel", -3.4, 13.8, BT + 2.6)
kit.box("smps", 3.0, 3.0, 1.0, 3.6, 13.0, BT, P["ic"], 0.05)
kit.box("inductor", 3.0, 3.0, 1.5, 3.6, 9.2, BT, P["plastic"], 0.3)
kit.part_anchor("smps", 3.6, 11.0, BT + 2.0)
kit.box("cyw43439", 8.0, 7.0, 1.2, 0, -12.5, BT, P["steel"], 0.1)
kit.part_anchor("wireless", 0, -12.5, BT + 2.0)
for k in range(5):
    kit.box("antenna_trace", 12.0 - k * 1.5, 0.4, 0.03, 0, -19.0 - k * 0.9, BT, P["gold"])
kit.part_anchor("antenna", 0, -21.0, BT + 0.8)
kit.text("Pico 2 W", 1.4, 0, -9.6, BT + 0.02, P["silk"])
kit.export()
'''
emit("raspberry-pi-pico-2-w", pico2w_build, pw2, "blink_w2", """
// Pico 2 W: blink the onboard LED. The LED is driven by the CYW43439 wireless chip,
// so the Arduino core's LED_BUILTIN handles it.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(300);
  digitalWrite(LED_BUILTIN, LOW);
  delay(300);
}
""")

# ------------------------------------------------------------------ Arduino Leonardo and UNO R4 WiFi (UNO R3 header layout)
# Header pads, outline and holes come from the UNO R3 build (KiCad Arduino_UNO_R3 footprint), which the Leonardo
# and UNO R4 WiFi share. The Leonardo pinout PDF (A000057) gives the pin names (D0-D13, A0-A5, SDA/SCL, AREF, ICSP).
uno_head = head_of(src("arduino-uno-r3"), "# ---- connectors")
uno = base("arduino-uno-r3")
ldo_pins = copy_pins = [dict(p) for p in uno["pins"]]
lp = {p["id"]: p for p in ldo_pins}
lp["VIN"].update(text="Input from a 6 to 20 V supply or the barrel jack. Use 7 to 12 V for a barrel jack to keep the regulator cool.", tags=["6-20 V"])
lp["IOREF"].update(text="Logic reference: 5 V on the Leonardo.")
lp["D0"].update(text="RX of the hardware serial port (Serial1). Serial is the USB port, so D0 and D1 are a second serial line.", tags=["RX1 (Serial1)"], kind="gpio")
lp["D1"].update(text="TX of the hardware serial port (Serial1).", tags=["TX1 (Serial1)"], kind="gpio")
lp["D2"].update(text="Digital pin 2. The SDA line of I2C (the SDA pin next to AREF).", tags=["SDA"], kind="gpio")
lp["D3"].update(text="Digital pin 3, PWM. The SCL line of I2C (the SCL pin next to AREF).", tags=["SCL", "PWM"], kind="gpio")
lp["D4"].update(text="Digital pin 4. Also analog input A6.", tags=["A6"], kind="gpio")
lp["D6"].update(text="Digital pin 6, PWM. Also analog input A7.", tags=["PWM", "A7"], kind="gpio")
lp["D8"].update(text="Digital pin 8. Also analog input A8.", tags=["A8"], kind="gpio")
lp["D9"].update(text="Digital pin 9, PWM. Also analog input A9.", tags=["PWM", "A9"], kind="gpio")
lp["D10"].update(text="Digital pin 10, PWM. Also analog input A10.", tags=["PWM", "A10"], kind="gpio")
lp["D12"].update(text="Digital pin 12. Also analog input A11.", tags=["A11"], kind="gpio")
lp["A4"].update(text="Analog input: analogRead(A4) gives 0 to 1023 for 0 to 5 V. Works as a normal digital pin too.", tags=["ADC4", "10-bit, 0-5 V"])
lp["A5"].update(text="Analog input: analogRead(A5) gives 0 to 1023 for 0 to 5 V. Works as a normal digital pin too.", tags=["ADC5", "10-bit, 0-5 V"])
lp["SDA"].update(text="I2C data. The same signal as D2, brought out next to AREF for R3 shields.", tags=["I2C SDA", "= D2"])
lp["SCL"].update(text="I2C clock. The same signal as D3, brought out next to AREF for R3 shields.", tags=["I2C SCL", "= D3"])
lp["D11"].update(tags=["PWM (analogWrite)"])
lp["D13"].update(tags=["onboard LED"])
lp["AREF"].update(text="Analog reference input for analogReference().")
leo_pins = [p for p in ldo_pins]
for p in leo_pins:
    p.pop("warn", None)

LEO_CHIPS = '''
kit.box("usb_micro", 7.5, 5.6, 2.6, X(-26.0), Y(35.5), BT, P["steel"], 0.15)
kit.part_anchor("usb", X(-26.0), Y(35.5), BT + 2.6)
kit.box("dc_jack", 29.84 - 16.51, 9.53 - 0.64, 11.0, X((-29.84 - 16.51) / 2), Y((0.64 + 9.53) / 2), BT, P["plastic"], 0.4)
kit.part_anchor("jack", X(-23.0), Y(5.08), BT + 11.6)
kit.box("atmega32u4", 10.0, 10.0, 1.4, X(20.3), Y(12.0), BT, P["ic"], 0.1)
kit.text("ATMEGA32U4", 1.1, X(20.3), Y(12.0), BT + 1.42, P["silk"])
kit.part_anchor("mcu", X(20.3), Y(12.0), BT + 1.5)
kit.box("crystal_16mhz", 7.0, 3.2, 1.6, X(9.0), Y(21.0), BT, P["ceramic"], 0.3)
kit.part_anchor("clock", X(9.0), Y(21.0), BT + 2.0)
kit.box("reset_btn", 6.0, 6.0, 3.5, X(-23.5), Y(45.7), BT, P["steel"], 0.2)
kit.cyl("reset_cap", 1.75, 1.6, X(-23.5), Y(45.7), BT + 3.5, P["red"], 32)
kit.part_anchor("reset", X(-23.5), Y(45.7), BT + 5.4)
kit.box("regulator", 6.5, 7.0, 1.6, X(-9.0), Y(5.0), BT, P["ic"], 0.1)
kit.part_anchor("regulator", X(-9.0), Y(5.0), BT + 2.0)
for i, (txt, m) in enumerate((("L", P["amber"]), ("TX", P["amber"]), ("RX", P["amber"]))):
    kit.box(f"led_{txt}", 1.6, 0.8, 0.6, X(4.5), Y(41.5 - i * 2.2), BT, m, 0.05)
    kit.text(txt, 0.9, X(7.3), Y(41.5 - i * 2.2), BT + 0.02, P["silk"])
kit.part_anchor("leds", X(4.5), Y(39.3), BT + 1.0)
for r in range(3):
    for c in range(2):
        kit.box("icsp", 2.5, 2.5, 2.5, X(35.0 + c * 2.54), Y(21.6 + r * 2.54), BT, P["plastic"], 0.15)
        kit.box("icsp_pin", 0.64, 0.64, 8.5, X(35.0 + c * 2.54), Y(21.6 + r * 2.54), BT, P["gold"], 0.06)
kit.part_anchor("icsp", X(36.3), Y(24.1), BT + 8.8)
kit.text("LEONARDO", 3.0, X(22.0), Y(30.0), BT + 0.02, P["silk"])
kit.export()
'''
leo = dict(category="board", logic_v=5.0, max_input_v=5.5, camera=[55, 95, 85], name="Arduino Leonardo",
           summary="A UNO-shaped board with an ATmega32u4 that does USB itself, so it can act as a keyboard, mouse or USB serial device as well as an Arduino.",
           interfaces=["USB (native)", "UART", "I2C", "SPI", "ADC", "PWM"],
           specs=[["Microcontroller", "ATmega32u4 with native USB"], ["Clock", "16 MHz crystal"], ["Logic level", "5 V"],
                  ["Digital I/O", "20 pins (7 PWM)"], ["Analog inputs", "12 (A0-A5 and A6-A11 on digital pins)"], ["Power in", "Micro-USB, or 6 to 20 V on VIN or the jack"], ["Board", "UNO R3 size"]],
           pins=leo_pins,
           parts=[part("mcu", "ATmega32u4", "The main microcontroller. It also handles USB, so there is no separate USB-to-serial chip."),
                  part("usb", "Micro-USB", "Power and programming, and the USB keyboard/mouse/serial interface."),
                  part("jack", "DC barrel jack", "Optional power input."),
                  part("clock", "16 MHz crystal", "The clock for the microcontroller."),
                  part("regulator", "5 V regulator", "Makes 5 V from VIN or USB."),
                  part("reset", "Reset button", "Restarts the sketch."),
                  part("leds", "L, TX and RX LEDs", "L follows pin 13. TX and RX blink with serial traffic."),
                  part("icsp", "ICSP header", "The six-pin ICSP header. Its pins are the SPI bus (CIPO, SCK, COPI); D11 and D13 are not SPI on this board.")],
           gotchas=["Serial is the USB port. Use Serial1 (pins D0 and D1) for a real hardware serial line.",
                    "Keyboard and Mouse code controls the computer you plug it into. A bug can make it type or move the mouse, so keep a way to unplug it.",
                    "A6 to A11 are not separate pins. They are digital pins 4, 6, 8, 9, 10 and 12, so one pin can be analog or digital, not both.",
                    "Pins are 5 V with 20 mA per pin. Keep to the limit or use a transistor."],
           model_notes="Exact: board outline, mounting holes and the header pads with their pin positions (UNO R3 layout, which the Leonardo shares; KiCad Arduino_UNO_R3 footprint). Pin names: Leonardo pinout PDF (A000057). Approximate: the ATmega32u4 package, the micro-USB connector, the crystal, the regulator and the other small parts.",
           sources=[S("Arduino Leonardo full pinout (PDF)", "https://docs.arduino.cc/resources/pinouts/A000057-full-pinout.pdf", "pin names D0-D13, A0-A5, SDA/SCL, AREF, ICSP, VIN 6-20 V, 20 mA per I/O pin, Serial1 on D0/D1"),
                    S("Arduino Leonardo product page", "https://docs.arduino.cc/hardware/leonardo/", "ATmega32u4 with built-in USB, 16 MHz, 20 digital pins with 7 PWM, 12 analog inputs, micro-USB, power jack, ICSP, reset button"),
                    kicad("Module.pretty/Arduino_UNO_R3.kicad_mod", "outline and header pad positions (shared UNO R3 layout)")],
           code=dict(title="Blink and print a counter", fqbn="arduino:avr:leonardo", libraries=[]))
emit("arduino-leonardo", uno_head + LEO_CHIPS, leo, "leonardo_blink", """
// Arduino Leonardo: blink the L LED (LED_BUILTIN, pin 13) and print a counter on the USB serial port.

unsigned long count = 0;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(250);
  digitalWrite(LED_BUILTIN, LOW);
  delay(250);
  Serial.println(++count);
}
""")

# UNO R4 WiFi: UNO R3 header layout, RA4M1 plus an ESP32-S3-MINI-1-N8 module, 12x8 LED matrix, Qwiic connector
r4w_pins = [dict(p) for p in uno["pins"]]
rw = {p["id"]: p for p in r4w_pins}
rw["A0"].update(text="Analog input 0 and the 12-bit DAC output (analogWrite after analogWriteResolution(12)). Keep it under 8 mA.", tags=["ADC", "DAC"], kind="analog")
rw["D0"].update(text="RX of the UART (pins D0 and D1). Connected to the RA4M1 microcontroller.", tags=["UART RX"], kind="gpio")
rw["D1"].update(text="TX of the UART (pins D0 and D1).", tags=["UART TX"], kind="gpio")
rw["VIN"].update(text="Barrel jack and VIN input, 6 to 24 V recommended.", tags=["6-24 V"])
rw["IOREF"].update(text="Logic reference: 5 V on the UNO R4 WiFi. The ESP32-S3 side runs at 3.3 V.")
rw["3V3"].update(text="3.3 V output from the board's SGM2205-3.3 regulator. Small loads only. The ESP32-S3 module runs at 3.3 V on its own supply.")
rw["D10"].update(text="SPI chip select (SS), and the RA4M1's CAN transmit pin CTX0 (CAN needs an external transceiver). 5 V logic.")
rw["D13"].update(text="SPI clock (SCK) and the onboard LED, and the RA4M1's CAN receive pin CRX0 (CAN needs an external transceiver). 5 V logic.")
# The UNO R3's INT0/INT1 names belong to the ATmega328P; on the RA4M1 both pins are simply interrupt-capable.
rw["D2"].update(tags=["interrupt"])
rw["D3"].update(tags=["PWM (analogWrite)", "interrupt"])
for pid, name, text in (("ESP_IO42", "ESP_IO42", "GPIO42 of the ESP32-S3 (MTMS debugging). Its 3.3 V logic must never touch a 5 V pin."),
                        ("ESP_IO41", "ESP_IO41", "GPIO41 of the ESP32-S3 (MTDI debugging). 3.3 V logic only."),
                        ("ESP_TXD0", "ESP_TXD0", "UART transmit of the ESP32-S3 (its own console). 3.3 V logic only."),
                        ("ESP_DOWNLOAD", "ESP_DOWNLOAD", "The ESP32-S3's boot pin. Hold it low during reset to enter the download mode. 3.3 V logic only."),
                        ("ESP_RXD0", "ESP_RXD0", "UART receive of the ESP32-S3 (its own console). 3.3 V logic only."),
                        ("ESP_GND", "GND", "Ground for the ESP header.")):
    kind = "gnd" if pid == "ESP_GND" else ("ctl" if pid == "ESP_DOWNLOAD" else "gpio")
    r4w_pins.append(pin(pid, name, kind, text, [f"ESP header"]))

R4W_CHIPS = '''
kit.box("usb_c", 9.0, 7.4, 3.2, X(-26.3), Y(35.5), BT, P["steel"], 1.2)
kit.part_anchor("usb", X(-26.3), Y(35.5), BT + 4.0)
kit.box("dc_jack", 29.84 - 16.51, 9.53 - 0.64, 11.0, X((-29.84 - 16.51) / 2), Y((0.64 + 9.53) / 2), BT, P["plastic"], 0.4)
kit.part_anchor("jack", X(-23.0), Y(5.08), BT + 11.6)
kit.box("ra4m1", 10.0, 10.0, 1.4, X(18.0), Y(14.0), BT, P["ic"], 0.1)
kit.text("RA4M1", 1.2, X(18.0), Y(14.0), BT + 1.42, P["silk"])
kit.part_anchor("mcu", X(18.0), Y(14.0), BT + 2.4)
kit.box("esp32s3_mini", 15.4, 20.5, 2.6, X(-6.0), Y(14.0), BT, P["steel"], 0.2)
kit.part_anchor("wifi", X(-6.0), Y(14.0), BT + 2.6)
kit.box("led_matrix", 26.0, 16.0, 1.2, X(12.0), Y(34.0), BT, P["plastic"], 0.2)
kit.part_anchor("matrix", X(12.0), Y(34.0), BT + 1.2)
kit.box("qwiic", 6.0, 4.0, 3.0, X(24.0), Y(3.0), BT, P["plastic"], 0.2)
kit.part_anchor("qwiic", X(24.0), Y(3.0), BT + 3.0)
kit.box("reset_btn", 6.0, 6.0, 3.5, X(-22.0), Y(45.7), BT, P["steel"], 0.2)
kit.cyl("reset_cap", 1.75, 1.6, X(-22.0), Y(45.7), BT + 3.5, P["red"], 32)
kit.part_anchor("reset", X(-22.0), Y(45.7), BT + 5.4)
kit.box("regulator", 3.0, 3.0, 1.0, X(-8.0), Y(6.0), BT, P["ic"], 0.05)
kit.part_anchor("regulator", X(-8.0), Y(6.0), BT + 1.0)
for k in range(6):
    kit.box("esp_hdr", 0.8, 0.8, 2.4, X(-16.0) + k * 2.54, Y(45.7) - 0.0, BT, P["gold"], 0.05)
kit.part_anchor("esp_header", X(-16.0) + 2.5 * 2.54, Y(45.7), BT + 2.4)
for k, pid in enumerate(("ESP_IO42", "ESP_IO41", "ESP_TXD0", "ESP_DOWNLOAD", "ESP_RXD0", "ESP_GND")):
    kit.pin_anchor(pid, X(-16.0) + k * 2.54, Y(45.7), BT + 2.4)
kit.text("UNO R4 WIFI", 2.6, X(22.0), Y(30.0), BT + 0.02, P["silk"])
kit.export()
'''
r4w = dict(category="board", logic_v=5.0, max_input_v=5.5, camera=[55, 95, 85], name="Arduino UNO R4 WiFi",
           summary="The UNO R4 with a Wi-Fi and Bluetooth module: the same 5 V RA4M1 microcontroller, a 12 x 8 LED matrix, and a Qwiic connector.",
           interfaces=["Wi-Fi", "Bluetooth", "UART", "I2C", "SPI", "CAN", "ADC", "DAC", "PWM", "USB"],
           specs=[["Microcontroller", "Renesas RA4M1, 48 MHz Arm Cortex-M4, 256 kB flash, 32 kB SRAM"], ["Wireless", "ESP32-S3-MINI-1-N8 (Wi-Fi 4, Bluetooth LE), 3.3 V"],
                  ["Logic level", "5 V on the headers; 3.3 V on the ESP32-S3 side"], ["Power in", "USB-C 5 V, or 6 to 24 V on VIN or the jack"], ["Extras", "12 x 8 LED matrix, Qwiic connector, 12-bit DAC"]],
           pins=r4w_pins,
           parts=[part("mcu", "RA4M1", "The main 5 V microcontroller with native USB, the DAC and the CAN controller."),
                  part("wifi", "ESP32-S3-MINI-1-N8", "The Wi-Fi and Bluetooth module. It runs at 3.3 V and talks to the RA4M1 through a level translator."),
                  part("matrix", "12 x 8 LED matrix", "A red LED matrix on the top of the board, driven by the RA4M1 and fully programmable."),
                  part("usb", "USB-C", "Power and programming for the RA4M1."), part("jack", "DC barrel jack", "Optional power input, 6 to 24 V."),
                  part("qwiic", "Qwiic connector", "I2C connector for Qwiic sensors and displays (3.3 V)."), part("regulator", "3.3 V regulator", "Makes 3.3 V for the ESP32-S3 side."),
                  part("reset", "Reset button", "Restarts the RA4M1."), part("esp_header", "ESP header", "Six-pin header wired to the ESP32-S3 directly, next to the RESET button.")],
           gotchas=["The ESP32-S3 side is 3.3 V. Never connect a 5 V signal to the ESP header or to the module's pins.",
                    "The RA4M1 GPIO handle 8 mA each. LEDs need resistors and big loads need a transistor.",
                    "Libraries that write AVR registers (for the ATmega328P) do not run on the RA4M1.",
                    "The Qwiic connector is 3.3 V. Do not put 5 V sensors on it."],
           model_notes="Exact: board outline, mounting holes and the header pads (UNO R3 layout, which the UNO R4 WiFi shares; KiCad Arduino_UNO_R3 footprint). Pin names and the ESP header pin order (datasheet section 6.1): from the UNO R4 WiFi datasheet and pinout PDF. Approximate: the RA4M1, ESP32-S3 module, LED matrix, Qwiic and USB-C bodies and their placement; the ESP header pad positions are approximate, placed near RESET.",
           sources=[S("Arduino UNO R4 WiFi datasheet (ABX00087, PDF)", "https://docs.arduino.cc/resources/datasheets/ABX00087-datasheet.pdf", "RA4M1 at 5 V (48 MHz, 256 kB flash), ESP32-S3-MINI-1-N8 at 3.3 V, UART on D0/D1, DAC, Qwiic, 12x8 LED matrix, ESP header pins, VIN 6-24 V"),
                    S("Arduino UNO R4 WiFi full pinout (PDF)", "https://docs.arduino.cc/resources/pinouts/ABX00087-full-pinout.pdf", "pin names on the header (A0 as DAC, D0/D1 UART)"),
                    kicad("Module.pretty/Arduino_UNO_R3.kicad_mod", "outline and header pad positions (shared UNO R3 layout)")],
           code=dict(title="Blink and print a counter", fqbn="arduino:renesas_uno:unor4wifi", libraries=[]))
emit("arduino-uno-r4-wifi", uno_head + R4W_CHIPS, r4w, "r4wifi_blink", """
// UNO R4 WiFi: blink the L LED (LED_BUILTIN) and print a counter on the USB serial port.

unsigned long count = 0;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(250);
  digitalWrite(LED_BUILTIN, LOW);
  delay(250);
  Serial.println(++count);
}
""")

print("pi, pico 2 w, leonardo and uno r4 wifi written")
