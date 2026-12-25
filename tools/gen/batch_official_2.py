"""Batch: official boards, round 3 (group official2).

Every pin name and function below was copied from a source that was downloaded and read:
  * ESP32-S2-DevKitM-1 user guide (J1/J3 pin tables, power options, boot and RGB LED notes) and the
    ESP32-S2-DevKitM-1 dimension drawing (board 25.40 x 54.00 mm, 2.54 mm pitch, rows 22.86 mm apart;
    top view with the antenna at the top and the USB connector at the bottom)
  * Arduino Nano RP2040 Connect pinout PDF (ABX00053 full pinout, header names and GPIO numbers read from the
    rendered page) and datasheet (VIN 4-20 V, VUSB 4.75-5.25 V, 3.3 V output 800 mA, mechanical drawing 43.18 x 17.77 mm)
  * Raspberry Pi 3 Model B+ product brief and mechanical drawing (board 85 x 56 mm, holes, connector positions),
    40-pin header names from the Pi 4 datasheet
Geometry notes are written into each part's model_notes.
"""
import json
from common import COMP, S, pin, part, emit, kicad

PI_LOGIC = "3.3 V logic and NOT 5 V tolerant. A 5 V signal here can destroy the processor."


# ------------------------------------------------------------------ ESP32-S2-DevKitM-1
# J1 (left column, top to bottom) and J3 (right column, top to bottom), copied from the user guide's tables.
S2_J1 = [
    ("3V3", "3v3", "3.3 V power pin"),
    ("IO0", "strap", "RTC_GPIO0, GPIO0"),
    ("IO1", "gpio", "RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0"),
    ("IO2", "gpio", "RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1"),
    ("IO3", "gpio", "RTC_GPIO3, GPIO3, TOUCH3, ADC1_CH2"),
    ("IO4", "gpio", "RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3"),
    ("IO5", "gpio", "RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4"),
    ("IO6", "gpio", "RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5"),
    ("IO7", "gpio", "RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6"),
    ("IO8", "gpio", "RTC_GPIO8, GPIO8, TOUCH8, ADC1_CH7"),
    ("IO9", "gpio", "RTC_GPIO9, GPIO9, TOUCH9, ADC1_CH8, FSPIHD"),
    ("IO10", "gpio", "RTC_GPIO10, GPIO10, TOUCH10, ADC1_CH9, FSPICS0, FSPIIO4"),
    ("IO11", "gpio", "RTC_GPIO11, GPIO11, TOUCH11, ADC2_CH0, FSPID, FSPIIO5"),
    ("IO12", "gpio", "RTC_GPIO12, GPIO12, TOUCH12, ADC2_CH1, FSPICLK, FSPIIO6"),
    ("IO13", "gpio", "RTC_GPIO13, GPIO13, TOUCH13, ADC2_CH2, FSPIQ, FSPIIO7"),
    ("IO14", "gpio", "RTC_GPIO14, GPIO14, TOUCH14, ADC2_CH3, FSPIWP, FSPIDQS"),
    ("IO15", "gpio", "RTC_GPIO15, GPIO15, U0RTS, ADC2_CH4, XTAL_32K_P"),
    ("IO16", "gpio", "RTC_GPIO16, GPIO16, U0CTS, ADC2_CH5, XTAL_32K_N"),
    ("IO17", "gpio", "RTC_GPIO17, GPIO17, U1TXD, ADC2_CH6, DAC_1"),
    ("5V", "5v", "5 V power pin"),
    ("GND", "gnd", "Ground"),
]
S2_J3 = [
    ("GND", "gnd", "Ground"),
    ("RST", "ctl", "CHIP_PU, the reset pin (low resets the chip)"),
    ("IO46", "strap", "GPIO46"),
    ("IO45", "strap", "GPIO45"),
    ("RX", "uart", "U0RXD, GPIO44, CLK_OUT2 (serial receive)"),
    ("TX", "uart", "U0TXD, GPIO43, CLK_OUT1 (serial transmit)"),
    ("IO42", "gpio", "MTMS, GPIO42"),
    ("IO41", "gpio", "MTDI, GPIO41, CLK_OUT1"),
    ("IO40", "gpio", "MTDO, GPIO40, CLK_OUT2"),
    ("IO39", "gpio", "MTCK, GPIO39, CLK_OUT3"),
    ("IO38", "gpio", "GPIO38, FSPIWP"),
    ("IO37", "gpio", "SPIDQS, GPIO37, FSPIQ"),
    ("IO36", "gpio", "SPIIO7, GPIO36, FSPICLK"),
    ("IO35", "gpio", "SPIIO6, GPIO35, FSPID"),
    ("IO34", "gpio", "SPIIO5, GPIO34, FSPICS0"),
    ("IO33", "gpio", "SPIIO4, GPIO33, FSPIHD"),
    ("IO26", "gpio", "SPICS1, GPIO26"),
    ("IO21", "gpio", "RTC_GPIO21, GPIO21"),
    ("IO20", "gpio", "RTC_GPIO20, GPIO20, U1CTS, ADC2_CH9, CLK_OUT1, USB_D+"),
    ("IO19", "gpio", "RTC_GPIO19, GPIO19, U1RTS, ADC2_CH8, CLK_OUT2, USB_D-"),
    ("IO18", "gpio", "RTC_GPIO18, GPIO18, U1RXD, ADC2_CH7, DAC_2, CLK_OUT3, RGB LED"),
]
S2_LOGIC = "3.3 V logic, not 5 V tolerant."


def s2_pins():
    out = []
    for j, rows in ((1, S2_J1), (3, S2_J3)):
        for i, (name, kind, func) in enumerate(rows, start=1):
            pid = f"J{j}_{i}"
            tag = [f"J{j}-{i}"]
            if kind == "3v3":
                out.append(pin(pid, name, "power", "3.3 V power pin. The board's regulator makes it from 5 V. It can also power the board "
                               "(one of the guide's three mutually exclusive power options), so do not feed it from a second 3.3 V supply at the same time.", tag, volts=3.3))
            elif kind == "5v":
                out.append(pin(pid, name, "power", "5 V power pin. The micro-USB port is the recommended supply; this pin is the other option. "
                               "Never connect it to a GPIO.", tag, volts=5.0))
            elif kind == "gnd":
                out.append(pin(pid, name, "gnd", "Ground. Connect the sensor's ground here.", tag))
            elif kind == "ctl":
                out.append(pin(pid, name, "ctl", f"{func}. {S2_LOGIC}", tag))
            elif kind == "uart":
                out.append(pin(pid, name, "uart", f"{func}. {S2_LOGIC}", tag))
            elif kind == "strap":
                out.append(pin(pid, name, "strap", f"{func}. Strapping pin: the chip latches its level at power-up or reset (datasheet strapping table), so do not force it with a strong pull. {S2_LOGIC}", tag))
            else:
                out.append(pin(pid, name, "gpio", f"{func}. {S2_LOGIC}", tag))
    return out


S2_BUILD = '''
"""ESP32-S2-DevKitM-1. Units: mm, Z up.
Board 25.40 x 54.00 mm, 21 header pins on each side at 2.54 mm pitch, the two rows 22.86 mm apart: exact, from the
ESP32-S2-DevKitM-1 dimension drawing (dl.espressif.com, V1 Dimensions PDF). Pin order: top view, 3V3 at the top of the
left row (J1) and GND at its bottom, GND at the top of the right row (J3) and RST second. Approximate: the module body,
the USB connector, the two buttons, placed from the same drawing."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 54.00
fam.board(W, H, BT, (0.02, 0.3, 0.1), [])
XL, XR = -22.86 / 2, 22.86 / 2
YTOP = 25.40
for side, x0, rows in (("J1", XL, 21), ("J3", XR, 21)):
    for i in range(rows):
        y = YTOP - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x0, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x0, y, BT + 0.6)
kit.box("module", 15.4, 15.1, 2.4, 0, 19.45, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 19.45, BT + 2.4)
kit.box("usb_port", 9.0, 7.0, 3.2, 0, -23.7, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -23.7, BT + 3.2)
kit.box("boot_btn", 3.2, 3.2, 1.6, -7.0, -23.5, BT, P["steel"], 0.2)
kit.part_anchor("boot", -7.0, -23.5, BT + 1.6)
kit.box("reset_btn", 3.2, 3.2, 1.6, 6.9, -23.5, BT, P["steel"], 0.2)
kit.part_anchor("reset", 6.9, -23.5, BT + 1.6)
kit.text("S2 DEVKITM-1", 1.4, 0, -4.0, BT + 0.02, P["silk"])
kit.export()
'''

S2_CODE = r'''
// ESP32-S2-DevKitM-1: scan the I2C bus on GPIO8 (SDA) and GPIO9 (SCL) and print each address found.
// On the S2 the USB port is the chip's own USB, so the Serial output goes to it only when
// "USB CDC On Boot" is enabled in the Tools menu (Arduino-ESP32 core option).
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(8, 9);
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

s2 = dict(
    category="board", logic_v=3.3, max_input_v=3.3, camera=[55, 95, 85],
    name="ESP32-S2-DevKitM-1",
    summary="Espressif's small ESP32-S2 board: a Wi-Fi module with an on-board antenna, a USB port on the chip itself, and 42 header pins.",
    interfaces=["Wi-Fi", "USB", "I2C", "SPI", "UART", "ADC", "DAC", "PWM", "Touch"],
    specs=[["Module", "ESP32-S2-MINI series (on-board PCB antenna or external antenna connector)"], ["Logic level", "3.3 V"],
           ["Power", "micro-USB port (recommended), or 5 V or 3.3 V on the header pins"], ["Header pins", "21 + 21 at 2.54 mm pitch"],
           ["Board size", "25.40 x 54.00 mm"], ["Extras", "RGB LED on GPIO18, BOOT and RST buttons, power LED"]],
    pins=s2_pins(),
    parts=[part("module", "ESP32-S2-MINI module", "The Wi-Fi module with its PCB antenna at the top edge of the board. Its pins reach the headers."),
           part("usb", "USB port", "Power, programming and the chip's own USB. The guide calls it Micro-USB; the dimension drawing is labelled TYPEC, so check the connector on your board."),
           part("boot", "BOOT button", "Hold it while pressing RST to enter the firmware download mode."),
           part("reset", "RST button", "Restarts the chip.")],
    gotchas=["The USB port is the chip's native USB. Output on Serial needs \"USB CDC On Boot\" set in the IDE, or nothing shows up.",
             "GPIO19 and GPIO20 are the USB data lines (USB_D- and USB_D+). Do not use them as plain GPIO if you need the USB port.",
             "Power comes from one source only: micro-USB, 5 V on the header, or 3.3 V on the header (the guide says this is mutually exclusive).",
             "The pins are 3.3 V. A 5 V sensor output needs a level shifter."],
    model_notes="Exact: board outline 25.40 x 54.00 mm, the 2.54 mm pitch, the 22.86 mm row spacing, the pin order (top view) and the J1/J3 pin names (ESP32-S2-DevKitM-1 dimension drawing and user guide Header Block tables). Approximate: the module body (placed from the drawing; the antenna keep-out is not modelled), the USB connector (the guide says Micro-USB, the drawing says TYPEC) and the two buttons. The guide does not mark strapping pins, so none are tagged as strapping here.",
    sources=[S("ESP32-S2-DevKitM-1 user guide (HTML)", "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s2/esp32-s2-devkitm-1/user_guide.html", "J1 and J3 header tables (pin names and functions), power options, BOOT button, RGB LED on GPIO18, USB description"),
             S("ESP32-S2-DevKitM-1 dimension drawing (PDF)", "https://dl.espressif.com/dl/schematics/ESP32-S2-DevKitM-1_V1_Dimensions.pdf", "board size 25.40 x 54.00 mm, 2.54 mm pitch, 22.86 mm row spacing, top-view pin order, antenna and USB positions")],
    code=dict(title="I2C bus scan on GPIO8 and GPIO9", fqbn="esp32:esp32:esp32s2", libraries=[]),
)
emit("esp32-s2-devkitm-1", S2_BUILD, s2, "s2_i2c_scan", S2_CODE)


# ------------------------------------------------------------------ Arduino Nano RP2040 Connect
# Nano-format board: the same 2 x 15 header rows as the Nano (15.24 mm apart), USB on the D13/D12 end (+X).
# Top row (Y = +7.62), from the USB end: D13 ... VIN. Bottom row (Y = -7.62), from the far end: TX ... D12.
NANO_TOP = [("D13", "gpio"), ("3V3", "3v3"), ("AREF", "analog"), ("A0", "analog"), ("A1", "analog"), ("A2", "analog"),
            ("A3", "analog"), ("A4", "analog"), ("A5", "analog"), ("A6", "input"), ("A7", "input"), ("5V", "5v"),
            ("REC", "ctl"), ("GND_2", "gnd"), ("VIN", "vin")]
NANO_BOTTOM = [("D1", "gpio"), ("D0", "gpio"), ("RESET_1", "ctl"), ("GND_1", "gnd"), ("D2", "gpio"), ("D3", "gpio"), ("D4", "gpio"),
               ("D5", "gpio"), ("D6", "gpio"), ("D7", "gpio"), ("D8", "gpio"), ("D9", "gpio"), ("D10", "gpio"), ("D11", "gpio"), ("D12", "gpio")]
NANO_GPIO = {"D0": "GPIO1", "D1": "GPIO0", "D2": "GPIO25", "D3": "GPIO15", "D4": "GPIO16", "D5": "GPIO17", "D6": "GPIO18",
             "D7": "GPIO19", "D8": "GPIO20", "D9": "GPIO21", "D10": "GPIO5", "D11": "GPIO7", "D12": "GPIO4", "D13": "GPIO6",
             "A0": "GPIO26", "A1": "GPIO27", "A2": "GPIO28", "A3": "GPIO29", "A4": "GPIO12", "A5": "GPIO13"}
NANO_ALT = {"D11": "COPI (SPI TX)", "D12": "CIPO (SPI RX)", "D13": "SCK (SPI clock); onboard LED", "A4": "I2C SDA", "A5": "I2C SCL", "D0": "Serial1 RX", "D1": "Serial1 TX"}
NANO_LOGIC = "3.3 V logic: the GPIO are not 5 V tolerant (3.3 V max input, 50 mA total sunk across GPIO and QSPI pins)."


def nano_pins():
    out = []
    for pid, kind in NANO_TOP + NANO_BOTTOM:
        name = pid.split("_")[0] if pid.startswith(("GND", "RESET")) else pid
        if pid == "RESET_1":
            name = "RESET"
        if pid == "GND_2" or pid == "GND_1":
            name = "GND"
        tags = [f"pin {pid}"]
        if kind == "gnd":
            out.append(pin(pid, name, "gnd", "Ground.", tags))
        elif kind == "3v3":
            out.append(pin(pid, "3V3", "power", "3.3 V output from the board's regulator, up to 800 mA including the board's own chips (datasheet 2.1). Do not feed 3.3 V in here.", tags, volts=3.3))
        elif kind == "5v":
            out.append(pin(pid, "5V", "power", "5 V from the USB rail (VUSB, 4.75 to 5.25 V per the datasheet). Do not connect a second 5 V supply here while USB is connected.", tags, volts=5.0))
        elif kind == "vin":
            out.append(pin(pid, "VIN", "power", "Unregulated input, 4 to 20 V (typical 5 V) per the datasheet. The onboard regulator makes 3.3 V from it.", tags, accepts=[4.0, 20.0]))
        elif pid == "REC":
            out.append(pin(pid, "REC", "ctl", "Labelled REC on the pinout. Its signal is the RP2040's BOOTSEL input (datasheet pin 13). Leave it unconnected unless you know you need it.", tags))
        elif pid in ("RESET_1",):
            out.append(pin(pid, "RESET", "ctl", "Resets the board when pulled low, like the reset button. Double-tap the reset button right after power-up to enter the bootloader (datasheet 4.6).", tags))
        elif pid in ("A6", "A7"):
            out.append(pin(pid, pid, "input", f"{pid}: analog input only. The pinout shows no GPIO number for it, so do not expect digital I/O. {NANO_LOGIC}", tags + ["analog only"]))
        elif pid == "AREF":
            out.append(pin(pid, "AREF", "analog", "Analog reference input. The pinout also lists this pad as PA03. Never apply more than 3.3 V.", tags))
        elif pid.startswith("A"):
            g = NANO_GPIO[pid]
            extra = f" Also {NANO_ALT[pid]}." if pid in NANO_ALT else ""
            out.append(pin(pid, pid, "analog", f"Analog input {pid[1:]}, also digital pin D{14 + int(pid[1:])}, {g} on the RP2040.{extra} {NANO_LOGIC}", tags + ([NANO_ALT[pid]] if pid in NANO_ALT else [])))
        elif pid in ("D0", "D1"):
            tag = NANO_ALT[pid]
            out.append(pin(pid, pid, "gpio", f"{'RX' if pid == 'D0' else 'TX'} of Serial1 on the RP2040 ({NANO_GPIO[pid]}). {NANO_LOGIC}", tags + [tag]))
        else:
            g = NANO_GPIO.get(pid, "")
            tg = [NANO_ALT[pid]] if pid in NANO_ALT else []
            extra = f" {NANO_ALT[pid]} on this pin." if pid in NANO_ALT else ""
            out.append(pin(pid, pid, "gpio", f"Digital pin {pid[1:]}, {g} on the RP2040.{extra} {NANO_LOGIC}", tags + tg))
    return out


NANO_BUILD = '''
"""Arduino Nano RP2040 Connect. Units: mm, Z up.
Board 43.18 x 17.77 mm, four 1.65 mm holes on a 40.64 x 15.24 mm grid, header rows 15.24 mm apart, 15 pins per row
at 2.54 mm pitch: exact, from the datasheet's mechanical drawing (ABX00053 datasheet, section 6). The USB end is +X.
Pin names and positions: from the board's full pinout PDF (ABX00053). Approximate: the RP2040, the NINA-W102 module,
the IMU, the micro-USB connector and the reset button, placed by eye from the board photo on the pinout."""
import kit
kit.start()
P = kit.palette()
BW, BH, BT = 43.18, 17.77, 1.6
board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["pcb_blue"])
for x in (-20.32, 20.32):
    for y in (-7.62, 7.62):
        kit.drill(board, 0.825, x, y)
        kit.torus("hole_ring", 1.2, 0.15, x, y, BT, P["tin"])

bottom = ["D1", "D0", "RESET_1", "GND_1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12"]
top = ["D13", "3V3", "AREF", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "5V", "REC", "GND_2", "VIN"]
for i, pid in enumerate(bottom):
    x, y = i * 2.54 - 17.78, -7.62
    kit.drill(board, 0.5, x, y)
    for zz in (BT, -0.035):
        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)
    kit.male_pin(f"b{i}", x, y, BT, P["gold"], P["plastic"])
    kit.pin_anchor(pid, x, y - (3.0 if i % 2 == 0 else 6.0), BT + 0.8)
    kit.text(pid.split("_")[0].replace("RESET", "RST"), 0.7, x, y + 2.0, BT + 0.02, P["silk"], 1.5708)
for i, pid in enumerate(top):
    x, y = 17.78 - i * 2.54, 7.62
    kit.drill(board, 0.5, x, y)
    for zz in (BT, -0.035):
        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)
    kit.male_pin(f"t{i}", x, y, BT, P["gold"], P["plastic"])
    kit.pin_anchor(pid, x, y + (3.0 if i % 2 == 0 else 6.0), BT + 0.8)
    kit.text(pid.split("_")[0], 0.7, x, y - 2.0, BT + 0.02, P["silk"], 1.5708)

kit.box("usb_micro", 5.6, 7.5, 3.0, 20.3, 0, BT, P["steel"], 0.2)
kit.part_anchor("usb", 20.3, 0, BT + 3.0)
kit.box("rp2040", 7.0, 7.0, 1.0, -1.4, -1.7, BT, P["ic"], 0.05)
kit.part_anchor("mcu", -1.4, -1.7, BT + 1.5)
kit.box("nina_w102", 13.5, 10.6, 2.4, -14.1, 0, BT, P["steel"], 0.15)
kit.part_anchor("wifi", -14.1, 0, BT + 2.4)
kit.box("imu", 3.0, 2.5, 1.0, 8.3, -2.5, BT, P["ic"], 0.05)
kit.part_anchor("imu", 8.3, -2.5, BT + 1.0)
kit.box("reset_btn", 3.0, 3.0, 1.4, 12.5, 4.5, BT, P["steel"], 0.15)
kit.part_anchor("reset", 12.5, 4.5, BT + 1.6)
kit.text("NANO RP2040", 1.6, -8.0, 0.0, BT + 0.02, P["silk"])
kit.export()
'''

NANO_CODE = r'''
// Arduino Nano RP2040 Connect: blink the built-in LED and print a counter on the USB serial port.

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
'''

nano = dict(
    category="board", logic_v=3.3, max_input_v=3.3, camera=[10, 120, 70],
    name="Arduino Nano RP2040 Connect",
    summary="The Nano form factor with a Raspberry Pi RP2040 microcontroller, a Wi-Fi and Bluetooth module, a 6-axis motion sensor and a 3.3 V logic level.",
    interfaces=["Wi-Fi", "Bluetooth", "UART", "I2C", "SPI", "ADC", "PWM", "USB"],
    specs=[["Microcontroller", "Raspberry Pi RP2040"], ["Wireless", "u-blox NINA-W102 (Wi-Fi and Bluetooth)"], ["Logic level", "3.3 V (GPIO not 5 V tolerant)"],
           ["Power in", "micro-USB, 5 V on the 5V pin, or 4 to 20 V on VIN"], ["Pins", "30, rows 15.24 mm apart (fits a breadboard)"],
           ["Board size", "43.18 x 17.77 mm"], ["Extras", "6-axis IMU, microphone, RGB LED, crypto chip"]],
    pins=nano_pins(),
    parts=[part("mcu", "RP2040", "The main microcontroller. It runs at 3.3 V, and it is not the same chip as the classic Nano's ATmega328P."),
           part("wifi", "NINA-W102 module", "The Wi-Fi and Bluetooth module. It is the shielded module on the board and uses its own GPIO for the RGB LED."),
           part("imu", "LSM6DSOX IMU", "A 6-axis accelerometer and gyroscope (ST LSM6DSOXTR, per the datasheet)."),
           part("usb", "Micro-USB", "Power and programming (datasheet connector J1)."),
           part("reset", "Reset button", "Restarts the board. Double-tap it right after power-up to enter the bootloader.")],
    gotchas=["It is 3.3 V logic. Connecting a 5 V sensor output to a GPIO can damage the RP2040.",
             "Pins A6 and A7 are analog input only on the pinout. They are not digital I/O.",
             "The 5V pin is the USB 5 V rail, not a regulated output for big loads. Keep it for small loads.",
             "Serial is the USB port. Serial1 on D0 and D1 is the hardware UART."],
    model_notes="Exact: the board outline 43.18 x 17.77 mm, the four 1.65 mm holes (40.64 x 15.24 mm grid) and the 2 x 15 header rows at 15.24 mm apart (datasheet section 6 mechanical drawing). Pin names and positions: the full pinout PDF (ABX00053), read from the rendered page; the pin order matches the Nano footprint. Approximate: the RP2040, the NINA module, the IMU, the micro-USB connector and the reset button, placed by eye from the board photo on the pinout. The pinout shows D13 and the header order from the USB end; the USB connector is on that end.",
    sources=[S("Arduino Nano RP2040 Connect datasheet (PDF)", "https://docs.arduino.cc/resources/datasheets/ABX00053-datasheet.pdf", "board size 43.18 x 17.77 mm, holes 1.65 mm on 40.64 x 15.24 mm, VIN 4 to 20 V, VUSB 4.75 to 5.25 V, 3V3 output 800 mA, REC pin is BOOTSEL, double-tap reset bootloader, IMU and module names"),
             S("Arduino Nano RP2040 Connect full pinout (PDF)", "https://docs.arduino.cc/resources/pinouts/ABX00053-full-pinout.pdf", "header pin names and GPIO numbers (D0-D13, A0-A7, 3V3, 5V, REC, RESET, VIN), I2C and SPI and UART alt functions on D11 to D13 and A4 and A5, GPIO maximum 3.3 V")],
    code=dict(title="Blink the built-in LED and print a counter", fqbn="rp2040:rp2040:arduino_nano_connect", libraries=[]),
)
emit("arduino-nano-rp2040-connect", NANO_BUILD, nano, "nano_rp2040_blink", NANO_CODE)


# ------------------------------------------------------------------ Raspberry Pi 3 Model B+
# Header pin map: the 40-pin header of the Pi 4 datasheet (Figure 3, read from the rendered figure). The Pi 3 Model B+
# keeps the Pi 2 and Pi 3 mechanical footprint (product brief), so the holes and header position are the same.
PI_HDR = {1: "3V3", 2: "5V", 3: "GPIO2", 4: "5V", 5: "GPIO3", 6: "GND", 7: "GPIO4", 8: "GPIO14", 9: "GND", 10: "GPIO15",
          11: "GPIO17", 12: "GPIO18", 13: "GPIO27", 14: "GND", 15: "GPIO22", 16: "GPIO23", 17: "3V3", 18: "GPIO24", 19: "GPIO10", 20: "GND",
          21: "GPIO9", 22: "GPIO25", 23: "GPIO11", 24: "GPIO8", 25: "GND", 26: "GPIO7", 27: "ID_SD", 28: "ID_SC", 29: "GPIO5", 30: "GND",
          31: "GPIO6", 32: "GPIO12", 33: "GPIO13", 34: "GND", 35: "GPIO19", 36: "GPIO16", 37: "GPIO26", 38: "GPIO20", 39: "GND", 40: "GPIO21"}
PI_ALT = {2: "I2C1 SDA", 3: "I2C1 SCL", 14: "UART TX", 15: "UART RX", 10: "SPI0 MOSI", 9: "SPI0 MISO", 11: "SPI0 SCLK", 8: "SPI0 CE0", 7: "SPI0 CE1",
          12: "PWM0", 13: "PWM1", 18: "PWM0 / PCM CLK", 19: "PWM1 / PCM FS", 4: "GPCLK0"}


def pi_pins():
    out = []
    for n, nm in PI_HDR.items():
        pid = f"P{n}"
        tags = [f"pin {n}"]
        if nm == "3V3":
            out.append(pin(pid, "3V3", "power", "3.3 V supply out, shared with the board. Small loads only.", tags, volts=3.3))
        elif nm == "5V":
            out.append(pin(pid, "5V", "power", "5 V straight from the board's 5 V input (the micro-USB supply). Never connect it to a GPIO.", tags, volts=5.0))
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


PI3_BUILD = '''
"""Raspberry Pi 3 Model B+. Units: mm, Z up.
Board 85 x 56 mm with 3 mm corners, four 2.7 mm holes at x = -39 / +19 and y = +/-24.5 mm (3.5 mm from the edges, 58 x 49 mm
spacing), and the 2 x 20 header centred at x = -10 mm, y = +24.5 mm: exact, from the Raspberry Pi 3 Model B+ mechanical
drawing (raspberry-pi-3-b-plus-mechanical-drawing.pdf). The connector and chip positions come from the same drawing; their
heights are the drawing's Z heights. Approximate: the sizes of the chips and the Wi-Fi can, read from the drawing by eye.
The micro-USB power input and the HDMI port are not drawn in the mechanical drawing, so they are not modelled."""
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
    kit.pin_anchor(f"P{n}", x, y, BT + 8.5)
kit.box("soc", 14.1, 14.3, 1.6, -15.3, 3.5, BT, P["ic"], 0.1)
kit.part_anchor("soc", -15.3, 3.5, BT + 1.6)
kit.box("lan", 10.6, 13.0, 1.2, -30.4, 14.7, BT, P["ic"], 0.1)
kit.part_anchor("lan", -30.4, 14.7, BT + 1.2)
kit.box("wifi_can", 14.3, 12.1, 6.5, -10.4, -23.5, BT, P["steel"], 0.2)
kit.part_anchor("wifi", -10.4, -23.5, BT + 6.5)
kit.box("usb_stack_top", 17.5, 13.3, 16.0, 36.0, 18.9, BT, P["steel"], 0.2)
kit.part_anchor("usb_top", 36.0, 18.9, BT + 16.0)
kit.box("usb_stack_mid", 17.5, 13.5, 16.0, 36.0, 1.1, BT, P["steel"], 0.2)
kit.part_anchor("usb_mid", 36.0, 1.1, BT + 16.0)
kit.box("ethernet", 21.0, 15.6, 13.5, 34.3, -17.9, BT, P["steel"], 0.2)
kit.part_anchor("ethernet", 34.3, -17.9, BT + 13.5)
kit.box("sd_slot", 7.6, 5.8, 1.5, -31.9, -26.1, BT, P["steel"], 0.2)
kit.part_anchor("sd", -31.9, -26.1, BT + 1.5)
kit.box("av_jack", 6.4, 6.0, 6.0, 10.9, -26.0, BT, P["steel"], 0.2)
kit.part_anchor("av", 10.9, -26.0, BT + 6.0)
kit.box("display_connector", 3.0, 22.5, 5.5, 2.8, -16.8, BT, P["plastic"], 0.1)
kit.part_anchor("display", 2.8, -16.8, BT + 5.5)
kit.box("camera_connector", 5.0, 22.5, 5.5, -39.2, 0.0, BT, P["plastic"], 0.1)
kit.part_anchor("camera", -39.2, 0.0, BT + 5.5)
kit.text("PI 3 B+", 2.4, 20.0, 12.0, BT + 0.02, P["silk"])
kit.export()
'''

PI3_CODE = '''
# Blink an LED on GPIO17 (header pin 11). Wiring: pin 11 -> 330 Ohm -> LED anode; LED cathode -> pin 9 (GND)
# Run with: python3 blink.py
from signal import pause
from gpiozero import LED

led = LED(17)
led.blink(on_time=0.5, off_time=0.5)
pause()
'''

pi3 = dict(
    category="board", logic_v=3.3, max_input_v=3.3, camera=[40, 70, 60],
    name="Raspberry Pi 3 Model B+",
    summary="A quad-core 1.4 GHz Arm Linux computer on an 85 x 56 mm board, with dual-band Wi-Fi, Bluetooth, Ethernet over USB and the 40-pin GPIO header.",
    interfaces=["Wi-Fi", "Bluetooth", "Ethernet", "I2C", "SPI", "UART", "PWM", "USB", "CSI camera", "DSI display"],
    specs=[["SoC", "Broadcom BCM2837B0, quad-core Arm Cortex-A53 64-bit at 1.4 GHz"], ["RAM", "1 GB"],
           ["Wireless", "2.4 GHz and 5 GHz 802.11 b/g/n/ac, Bluetooth 4.2 and BLE"], ["Network", "Gigabit Ethernet over USB 2.0 (maximum 300 Mbps)"],
           ["Ports", "4 x USB 2.0, 1 x full-size HDMI, 4-pole audio and composite video"], ["Power in", "5 V 2.5 A micro-USB, or 5 V on the GPIO header"],
           ["GPIO", "28 user GPIO on the 40-pin header, 3.3 V logic"], ["Board", "85 x 56 mm"]],
    pins=pi_pins(),
    parts=[part("soc", "BCM2837B0", "The main processor."),
           part("lan", "USB Ethernet controller", "The chip that turns the USB bus into the Gigabit Ethernet port (shares the USB 2.0 bandwidth)."),
           part("wifi", "Wi-Fi and Bluetooth module", "The shielded module for 2.4 and 5 GHz Wi-Fi and Bluetooth 4.2."),
           part("usb_top", "USB 2.0 stack (upper)", "Two stacked USB 2.0 ports on the right edge."),
           part("usb_mid", "USB 2.0 stack (lower)", "The second stack of two USB 2.0 ports on the right edge."),
           part("ethernet", "Ethernet jack", "Wired network port, with its built-in LEDs."),
           part("sd", "microSD slot", "Holds the operating system and the data storage."),
           part("av", "3.5 mm audio and video jack", "Four-pole stereo audio and composite video."),
           part("display", "Display connector", "Flat cable connector for a DSI display."),
           part("camera", "Camera connector", "Flat cable connector for a CSI camera module.")],
    gotchas=["GPIO are 3.3 V and not 5 V tolerant. HC-SR04 echo and most 5 V sensors need a level shifter.",
             "Pins 27 and 28 (ID_SD, ID_SC) are for HAT EEPROMs. Leave them unconnected.",
             "Ethernet goes through USB 2.0, so it shares that bus with the four USB ports and tops out near 300 Mbps.",
             "Shut down with sudo shutdown before pulling power, or the SD card can be corrupted."],
    model_notes="Exact: board outline (85 x 56 mm, 3 mm corners), the four 2.7 mm mounting holes (58 x 49 mm spacing), the 40-pin header position, and the Z heights and placements of the USB stacks, Ethernet jack, microSD slot, audio jack, DSI and CSI connectors (Raspberry Pi 3 Model B+ mechanical drawing). Pin names: the 40-pin header pin map from the Pi 4 datasheet (Figure 3). The Pi 3 Model B+ has the same header footprint, but its pin table was not re-read from a Pi 3 source, so check it against the Pi 3 Model B+ documentation before a critical use. Approximate: the sizes of the SoC, the USB Ethernet chip and the Wi-Fi can, read by eye from the drawing. The HDMI port and the micro-USB power input are not in the mechanical drawing and are not modelled.",
    sources=[S("Raspberry Pi 3 Model B+ product brief (PDF)", "https://datasheets.raspberrypi.com/rpi3/raspberry-pi-3-b-plus-product-brief.pdf", "BCM2837B0 at 1.4 GHz, 1 GB RAM, 2.4/5 GHz Wi-Fi, Bluetooth 4.2, Ethernet over USB 2.0 at 300 Mbps, 4 USB 2.0, 5 V 2.5 A micro-USB, 3.3 V GPIO, 85 x 56 mm, same mechanical footprint as Pi 2 and 3 B"),
             S("Raspberry Pi 3 Model B+ mechanical drawing (PDF)", "https://datasheets.raspberrypi.com/rpi3/raspberry-pi-3-b-plus-mechanical-drawing.pdf", "board outline and corner radius, hole positions and spacing (58 x 49 mm), header position, connector positions and Z heights"),
             S("Raspberry Pi 4 Model B datasheet (PDF)", "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf", "40-pin header pin assignments (Figure 3) and BCM numbering")],
    code=dict(title="Blink an LED with gpiozero", fqbn="python", libraries=[]),
)
emit("raspberry-pi-3-model-b-plus", PI3_BUILD, pi3, "blink_gpiozero", PI3_CODE, ext="py")

print("batch_official_2: esp32-s2-devkitm-1, arduino-nano-rp2040-connect, raspberry-pi-3-model-b-plus written")
