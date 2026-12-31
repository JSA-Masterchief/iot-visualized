"""Batch: Arduino SAMD21 boards (round 15, group boards15): Nano 33 IoT, MKR WiFi 1010, MKR Zero.

Sources read for every pin (downloaded to scratchpad/agents/boards15/):
  * Arduino user manuals ABX00027 (Nano 33 IoT) and ABX00023 (MKR WiFi 1010): header pin tables, ratings, mechanical drawings
  * Arduino full pinout PDFs (ABX00027, ABX00023, ABX00012): port pin (PAxx / PBxx), ADC input and default role of every header pin
  * ArduinoCore-samd 1.8.14 variants/<board>/variant.cpp + variant.h: per-pin ADC channel, PWM channel, external interrupt,
    default SDA/SCL/SPI/UART pins, LED_BUILTIN (parsed here with boards15_lib.parse_samd / parse_defs)
  * MKR Zero: Arduino's own Eagle file MKRZero_V5.0.brd (content.arduino.cc/assets/MKRZero-reference.zip): exact outline, holes,
    both header rows (pad x, y) and the SAMD21, USB, battery connector, SD slot and button positions
  * the SAM D21 datasheet (already the source of data/chips/samd21.json)

    python tools/gen/batch_samd_2.py      (from the repo root; writes components/<id>/, pincaps.json and boards.json entries)
"""
import sys
from pathlib import Path

from common import S, pin, part, emit
from boards15_lib import (nano_build, board_build, box, write_caps, add_board_entry, parse_samd, parse_defs)

VAR = Path("C:/Users/Admin/AppData/Local/Arduino15/packages/arduino/hardware/samd/1.8.14/variants")
DOCS = "https://docs.arduino.cc/resources/"
CORE = "https://github.com/arduino/ArduinoCore-samd/blob/1.8.14/variants/"
ASSET = "https://content.arduino.cc/assets/"
LOGIC = "3.3 V logic, not 5 V tolerant."


def samd_pins(var, header, extra_text, vin, v5_text, port_override=None):
    """header: list of (pid, kind, index or None). Returns (pins, caps, gpio map)."""
    V = parse_samd(VAR / var / "variant.cpp")
    D = parse_defs(VAR / var / "variant.h")
    roles = {D.get("PIN_WIRE_SDA"): ("i2c_sda", "the default I2C data line (Wire SDA)"),
             D.get("PIN_WIRE_SCL"): ("i2c_scl", "the default I2C clock line (Wire SCL)"),
             D.get("PIN_SPI_MOSI"): ("spi_mosi", "the default SPI data out (COPI, formerly MOSI)"),
             D.get("PIN_SPI_MISO"): ("spi_miso", "the default SPI data in (CIPO, formerly MISO)"),
             D.get("PIN_SPI_SCK"): ("spi_sck", "the default SPI clock (SCK)"),
             D.get("PIN_SERIAL1_RX"): ("uart_rx", "the receive pin of Serial1 (RX)"),
             D.get("PIN_SERIAL1_TX"): ("uart_tx", "the transmit pin of Serial1 (TX)")}
    led = D.get("LED_BUILTIN")
    dac = D.get("PIN_DAC0")
    pins, caps, gmap = [], {}, {}
    for pid, kind, idx in header:
        if kind == "gpio" or kind == "analog":
            info = V[idx] if idx is not None else None
            port = port_override.get(pid) if port_override and pid in port_override else info["port"]
            gmap[pid] = port
            bits, cs, notes = [], [], []
            if pid.startswith("A") and pid[1:].isdigit():
                bits.append(f"Analog input {pid} (Arduino pin {idx})")
            else:
                bits.append(f"Digital pin {pid[1:]} (Arduino pin {idx})")
            bits[0] += f", SAMD21 {port}."
            if info["adc"] is not None:
                cs.append("adc"); bits.append(f"ADC input AIN[{info['adc']}] (variant.cpp).")
            if dac is not None and idx == dac:
                cs.append("dac"); bits.append("Also the DAC output (DAC0), the chip's only true analog output.")
                notes.append("Also the DAC output DAC0 (the only DAC on the SAMD21).")
            if info["pwm"]:
                cs.append("pwm"); bits.append(f"PWM output (PWM{info['pwm'][0]}_CH{info['pwm'][1]} in variant.cpp).")
            if info["ext"] is not None:
                cs.append("interrupt"); bits.append(f"External interrupt line {info['ext']} (variant.cpp).")
            if idx in roles:
                cs.append(roles[idx][0]); bits.append(f"It is {roles[idx][1]} (variant.h).")
                notes.append(f"Default role: {roles[idx][1]}.")
            if idx == led:
                cs.append("led"); bits.append("It also drives the on-board LED (LED_BUILTIN).")
                notes.append("Drives the on-board LED (LED_BUILTIN).")
            if extra_text.get(pid):
                bits.append(extra_text[pid]); notes.append(extra_text[pid])
            if not cs and not notes:
                notes.append(f"Plain digital pin on SAMD21 {port}; no default special role.")
            pins.append(pin(pid, pid, kind, " ".join(bits) + " " + LOGIC, [f"pin {pid}"]))
            caps[pid] = (" ".join(cs), " ".join(notes), [0, 1, 2])
        else:
            pins.append(kind(pid))
    return pins, caps, gmap


def pwr(pid, name, text, **kw):
    return lambda p: pin(p, name, "power", text, [f"pin {p}"], **kw)


def gnd(pid="GND"):
    return lambda p: pin(p, "GND", "gnd", "Ground.", [f"pin {p}"])


def ctl(text):
    return lambda p: pin(p, "RESET", "ctl", text, [f"pin {p}"])


def aref(text):
    return lambda p: pin(p, "AREF", "analog", text, [f"pin {p}"])


SKETCH = """
// Blink the built-in LED and scan the I2C bus on the default Wire pins, printing each address that answers.
// LED_BUILTIN is defined by the board's variant.h.
#include <Wire.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);

  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("I2C device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) {
    Serial.println("No I2C devices found");
  }
}
"""


def finish(cid, name, var, sku_label, pins, caps, gmap, build, data, extra_sources=()):
    data = dict(data)
    data["pins"] = pins
    emit(cid, build, data, "samd_blink_scan", SKETCH)
    csrc = [S(f"ArduinoCore-samd 1.8.14 variants/{var}/variant.cpp", CORE + f"{var}/variant.cpp",
              "per-pin ADC channel, PWM channel and external interrupt line for every Arduino pin number"),
            S(f"ArduinoCore-samd 1.8.14 variants/{var}/variant.h", CORE + f"{var}/variant.h",
              "default Wire SDA/SCL, SPI, Serial1 and LED_BUILTIN pin numbers, and DAC0"),
            S(f"{name} full pinout (PDF)", sku_label,
              "SAMD21 port pin (PAxx / PBxx) and ADC input of every header pin; maximum pin currents (7 mA per pin, 46 mA source / 65 mA sink per group)")]
    write_caps(cid, csrc + list(extra_sources), caps)
    add_board_entry(cid, {"chip": "samd21", "map": gmap})


# ============================================================================ Nano 33 IoT
N_TOP = [("D13", "gpio", 13), ("3V3", pwr("3V3", "3V3", "3.3 V output from the board's regulator, for external devices (datasheet pin 2, 'Power Out'). Do not feed power into this pin.", volts=3.3), None),
         ("AREF", aref("Analog reference pin PA03 (datasheet pin 3: 'Analog Reference; can be used as GPIO'). Never give it more than 3.3 V."), None)]
N_TOP += [(f"A{i}", "analog", 14 + i) for i in range(8)]
N_TOP += [("5V", pwr("5V", "5V", "Header pin 12, labelled VUSB in the datasheet and +5V in the pinout. It is not connected until you close the VUSB solder bridge on the back; then it carries the USB 5 V rail. It is not a regulated 5 V output.", volts=5.0), None),
          ("RESET_2", ctl("Active-low reset input (datasheet pins 13 and 18 are the same signal). Pull it to ground to reset the board."), None),
          ("GND_2", gnd(), None),
          ("VIN", pwr("VIN", "VIN", "Power input to the board's step-down converter (MPM3610): 5 to 21 V (pinout PDF: 'VIN 5-21 V input to the board'; datasheet maximum VIN 21 V).", accepts=[5.0, 21.0]), None)]
N_BOTTOM = [("D1", "gpio", 1), ("D0", "gpio", 0),
            ("RESET_1", ctl("Active-low reset input (the same signal as the other RESET pin)."), None), ("GND_1", gnd(), None)]
N_BOTTOM += [(f"D{i}", "gpio", i) for i in range(2, 13)]
N_EXTRA = {"D1": "Serial1 TX on this board (header pin 16).", "D0": "Serial1 RX on this board (header pin 17)."}
n_pins, n_caps, n_map = samd_pins("nano_33_iot", N_TOP + N_BOTTOM, {}, None, None)
# the Nano 33 IoT's D2 .. D12 and A pins are listed in header order above; AREF is PA03
n_map["AREF"] = "PA03"
n_caps["AREF"] = ("", "Analog reference input (PA03). Keep it at or below 3.3 V.", [2])
n_caps["D4"] = (n_caps["D4"][0], "The core's variant.cpp lists PWM on this pin; Arduino's pinout drawing does not mark it with a tilde. Test analogWrite before you rely on it.", [0, 1, 2])
_n_build = nano_build(
    "Arduino Nano 33 IoT.", [p for p, _, _ in N_TOP], [p for p, _, _ in N_BOTTOM], 43.16, 17.77,
    box("samd21", 7.0, 7.0, 1.0, 1.5, -1.7, "ic", 0.05, "mcu")
    + box("nina_w102", 14.0, 10.0, 2.2, -12.0, 0, "steel", 0.15, "wifi")
    + box("usb_micro", 5.6, 7.5, 3.0, 20.3, 0, "steel", 0.2, "usb")
    + box("imu", 3.0, 2.5, 0.9, 8.3, -2.5, "ic", 0.05, "imu")
    + box("reset_btn", 3.0, 3.0, 1.4, 12.5, 4.5, "steel", 0.15, "reset"), "NANO 33 IOT")
N_SOURCES = [
    S("Arduino Nano 33 IoT user manual (ABX00027)", DOCS + "datasheets/ABX00027-datasheet.pdf",
      "features, 3.3 V I/O only warning, ratings (VIN max 21 V), header pin table (pins 1-30), mechanical drawing 43.16 x 17.77 mm"),
    S("Arduino Nano 33 IoT full pinout (PDF)", DOCS + "pinouts/ABX00027-full-pinout.pdf",
      "SAMD21 port pin and ADC input of every header pin, 'VIN 5-21 V input to the board', maximum pin currents"),
    S("ArduinoCore-samd 1.8.14 variants/nano_33_iot/variant.cpp", CORE + "nano_33_iot/variant.cpp",
      "ADC channel, PWM channel and external interrupt of every Arduino pin number")]
n_data = dict(
    name="Arduino Nano 33 IoT", category="board",
    summary="A Nano-format board with a SAMD21 microcontroller, a Wi-Fi and Bluetooth module, a 6-axis motion sensor and a crypto chip, at 3.3 V logic.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[10, 120, 70],
    specs=[["Processor", "SAMD21G18A, Arm Cortex-M0+ at up to 48 MHz, 256 kB flash and 32 kB SRAM (user manual, features)"],
           ["Wireless", "u-blox NINA-W102 module: Wi-Fi 802.11 b/g/n 2.4 GHz and Bluetooth BR/EDR and LE (user manual, features)"],
           ["Logic level", "3.3 V I/O only, not 5 V tolerant (user manual, section 1)"],
           ["Power in", "micro-USB, or VIN at 5 to 21 V (pinout PDF); the 5V pin is not an output unless the VUSB bridge is closed (user manual, section 1)"],
           ["Pin current", "7 mA per pin, 46 mA source and 65 mA sink per pin group (full pinout PDF)"],
           ["On board", "LSM6DSL 6-axis IMU and ATECC608A crypto chip (user manual, features)"],
           ["Board", "43.16 x 17.77 mm, two 15-pin rows 15.24 mm apart (user manual, mechanical drawing)"]],
    parts=[part("mcu", "SAMD21G18A microcontroller", "The main processor, an Arm Cortex-M0+ at up to 48 MHz. Most header pins connect to it."),
           part("wifi", "NINA-W102 module", "The u-blox Wi-Fi and Bluetooth module, talking to the SAMD21 over SPI and UART on internal pins that are not on the headers."),
           part("usb", "Micro-USB", "Power and programming (datasheet connector J1)."),
           part("imu", "LSM6DSL IMU", "A 3-axis accelerometer and 3-axis gyroscope on an internal I2C bus."),
           part("reset", "Reset button", "Restarts the board. Double-tap it right after power-up to enter the bootloader (user manual, board recovery).")],
    gotchas=["It is a 3.3 V board. A 5 V signal on any pin can damage it, and the 5V pin does not supply 5 V: it is only connected to the USB rail after you close the VUSB solder bridge.",
             "On this board D1 is TX and D0 is RX (Serial1), the same as the classic Nano, so the TX pin is the first pin of the lower row.",
             "A4 and A5 are the default I2C pins (SDA and SCL, Wire in variant.h). The manual does not list pull-up resistors for them, so check the bus idles high before blaming a sensor.",
             "The Wi-Fi module uses SAMD21 pins PA12 to PA15, PA27, PA28 and PA08 internally (variant.cpp): they are not on the headers and cannot be used as GPIO.",
             "Only one pin, A0, is a real DAC output. The other analog pins are inputs only."],
    model_notes=("Exact: the board outline 43.16 x 17.77 mm, the four 1.65 mm holes (40.64 x 15.24 mm grid) and the two 15-pin header rows 15.24 mm apart "
                 "at 2.54 mm pitch (user manual mechanical drawing). Pin names and order: the header table and full pinout PDF (pin 1 = D13 at the USB end, "
                 "pin 16 = TX/D1 at the far end, pin 30 = D12). Approximate: the SAMD21, the NINA module, the USB connector, the IMU and the "
                 "reset button are simple boxes placed by eye from the pinout drawing; the NINA module is drawn 14 x 10 mm after the NINA-W10 data sheet used for the Nano RP2040 Connect."),
    sources=N_SOURCES, code=dict(title="Blink the built-in LED and scan I2C", fqbn="arduino:samd:nano_33_iot", libraries=[]))
finish("arduino-nano-33-iot", "Arduino Nano 33 IoT", "nano_33_iot", DOCS + "pinouts/ABX00027-full-pinout.pdf", n_pins, n_caps, n_map, _n_build, n_data,
       [S("Arduino Nano 33 IoT user manual (ABX00027)", DOCS + "datasheets/ABX00027-datasheet.pdf", "header pin table")])

# ============================================================================ MKR family (WiFi 1010 and Zero share the header layout)
M_XS = [round(-8.615 + 2.54 * i, 3) for i in range(14)]           # pad x of both rows (Eagle file MKRZero_V5.0.brd)
M_BOTTOM_IDS = ["AREF", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "D0", "D1", "D2", "D3", "D4", "D5"]
M_TOP_IDS = ["5V", "VIN", "3V3", "GND", "RESET", "D14", "D13", "D12", "D11", "D10", "D9", "D8", "D7", "D6"]
M_IDX = {"A0": 15, "A1": 16, "A2": 17, "A3": 18, "A4": 19, "A5": 20, "A6": 21}
M_IDX.update({f"D{i}": i for i in range(15)})


def mkr_header(vin_text, vin_acc, v5_text):
    h = []
    for pid in M_BOTTOM_IDS:
        if pid == "AREF":
            h.append((pid, aref("Analog reference pin PA03 (AREF/AIN[1] in the pinout). Never give it more than 3.3 V."), None))
        else:
            h.append((pid, "analog" if pid.startswith("A") else "gpio", M_IDX[pid]))
    for pid in M_TOP_IDS:
        if pid == "5V":
            h.append((pid, pwr(pid, "5V", v5_text, volts=5.0), None))
        elif pid == "VIN":
            h.append((pid, pwr(pid, "VIN", vin_text, accepts=vin_acc), None))
        elif pid == "3V3":
            h.append((pid, pwr(pid, "3V3", "3.3 V output from the board's regulator, for external devices ('Power Out' in the datasheet). Do not feed power into this pin.", volts=3.3), None))
        elif pid == "GND":
            h.append((pid, gnd(), None))
        elif pid == "RESET":
            h.append((pid, ctl("Active-low reset input. Pull it to ground to reset the board; double-tap the button for the bootloader."), None))
        else:
            h.append((pid, "gpio", M_IDX[pid]))
    return h


def mkr_build(doc, extras, label):
    pins = [(pid, M_XS[i], -10.16) for i, pid in enumerate(M_BOTTOM_IDS)] + [(pid, M_XS[i], 10.16) for i, pid in enumerate(M_TOP_IDS)]
    holes = [(sx * 28.5, sy * 10.25) for sx in (-1, 1) for sy in (-1, 1)]
    return board_build(doc, 61.5, 25.0, holes, pins, extras, label, (6.0, 0.0), "x", "pcb_blue", 2.2)


MKR_ALL_GOTCHAS = [
    "It is a 3.3 V board. A 5 V signal on any I/O pin can damage it. The 5V pin is not a regulated output: it is tied to the USB (or VIN) supply.",
    "D11 and D12 are the I2C pins (SDA, SCL) and D8, D9, D10 the SPI pins (COPI, SCK, CIPO), D13 and D14 are Serial1 RX and TX: the MKR numbering differs from the Uno.",
    "Pin maximum current is only 7 mA per pin (pinout PDF), much lower than an Uno's 20 mA: drive an LED through a 1 K resistor or use a transistor for loads.",
]

# ---- MKR WiFi 1010
w_head = mkr_header(
    "Power input to the board. The datasheet gives 5.5 V as the maximum input from the VIN pad and Arduino's MKR boards are meant to run from a regulated 5 V supply; do not exceed 5.5 V.",
    [5.0, 5.5], "Header pin 28 ('+5V, Power Out'). The datasheet says this pin does not supply a voltage of its own: it is connected, through a jumper, to the USB power input. It is not a regulated 5 V supply.")
w_pins, w_caps, w_map = samd_pins("mkrwifi1010", w_head, {}, None, None)
w_map["AREF"] = "PA03"
w_caps["AREF"] = ("", "Analog reference input (PA03). Keep it at or below 3.3 V.", [2])
w_caps["D6"] = (w_caps["D6"][0], "Drives the on-board LED (LED_BUILTIN is pin 6 on the MKR WiFi 1010), so a load on D6 also lights the LED.", [0, 1, 2])
w_build = mkr_build("Arduino MKR WiFi 1010.",
                    box("samd21", 7.0, 7.0, 1.0, -4.6, 0, "ic", 0.05, "mcu")
                    + box("nina_w102", 10.5, 14.0, 2.2, 19.7, 0, "steel", 0.15, "wifi")
                    + box("usb_micro", 5.6, 7.5, 3.0, -28.2, 0, "steel", 0.2, "usb")
                    + box("battery_jst", 6.7, 5.7, 5.0, -15.5, -7.0, "plastic", 0.2, "battery")
                    + box("reset_btn", 3.0, 3.0, 1.4, -12.6, 0, "steel", 0.15, "reset"),
                    "MKR WIFI 1010")
w_data = dict(
    name="Arduino MKR WiFi 1010", category="board",
    summary="A small board in the MKR format with a SAMD21 microcontroller, a Wi-Fi and Bluetooth module, a crypto chip and a LiPo battery charger, at 3.3 V logic.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, 140, 90],
    specs=[["Processor", "SAMD21G18A, Arm Cortex-M0+ at up to 48 MHz, 256 kB flash and 32 kB SRAM (user manual, features)"],
           ["Wireless", "u-blox NINA-W102 module (ESP32-based): Wi-Fi 802.11 b/g/n 2.4 GHz, Bluetooth BR/EDR and LE 5.0 (user manual, features)"],
           ["Logic level", "3.3 V I/O only, not 5 V tolerant (user manual, section 1)"],
           ["Power in", "micro-USB, VIN (5.5 V maximum, user manual ratings table) or a LiPo battery on the JST connector with a BQ24195L charger, at least 512 mA charge current (user manual, section 1)"],
           ["Pin current", "7 mA per pin, 46 mA source and 65 mA sink per pin group (full pinout PDF)"],
           ["On board", "ECC508 crypto chip (user manual, features)"],
           ["Board", "61.50 x 25.00 mm (user manual, board outline drawing)"]],
    parts=[part("mcu", "SAMD21G18A microcontroller", "The main processor, an Arm Cortex-M0+ at up to 48 MHz. Most header pins connect to it."),
           part("wifi", "NINA-W102 module", "The u-blox Wi-Fi and Bluetooth module (an ESP32 inside), connected to the SAMD21 by SPI and UART on internal pins."),
           part("usb", "Micro-USB", "Power and programming (connector J1 in the datasheet)."),
           part("battery", "Battery connector", "A JST connector for a single-cell lithium or LiPo battery, charged by the on-board BQ24195L charger."),
           part("reset", "Reset button", "Restarts the board. Double-tap it to enter the bootloader.")],
    gotchas=MKR_ALL_GOTCHAS + ["The battery charger has a minimum charge current of 512 mA (user manual): check that your battery can take it before you plug it in."],
    model_notes=("Exact: the 61.5 x 25.0 mm outline from the user manual drawing, and the hole and header pad positions (pad pitch 2.54 mm, rows 20.32 mm apart, holes 2.2 mm on a 57.0 x 20.5 mm grid) "
                 "from Arduino's MKR Zero Eagle file MKRZero_V5.0.brd: the MKR WiFi 1010 uses the same MKR form factor, and its mechanical drawing shows the same outline and hole spacing (2.31 mm from the edges). "
                 "Pin names and order from the user manual's header table and the full pinout PDF (bottom row AREF, A0 to A6, D0 to D5; top row +5V, VIN, +3V3, GND, RESET, D14 down to D6, with the USB end on the left). "
                 "Approximate: the SAMD21, the NINA module, the USB connector, the battery connector and the button are boxes placed by eye from the user manual drawing."),
    sources=[S("Arduino MKR WiFi 1010 user manual (ABX00023)", DOCS + "datasheets/ABX00023-datasheet.pdf",
               "features, 3.3 V I/O only warning, ratings (VIN max 5.5 V), header pin table (pins 1-28), battery charger note, outline 61.50 x 25.00 mm"),
             S("Arduino MKR WiFi 1010 full pinout (PDF)", DOCS + "pinouts/ABX00023-full-pinout.pdf",
               "SAMD21 port pin and ADC input of every header pin; maximum pin currents"),
             S("Arduino MKR Zero Eagle files (MKRZero_V5.0.brd)", ASSET + "MKRZero-reference.zip",
               "MKR form factor: outline, hole and header pad positions (the MKR WiFi 1010 shares them)"),
             S("ArduinoCore-samd 1.8.14 variants/mkrwifi1010/variant.cpp", CORE + "mkrwifi1010/variant.cpp",
               "ADC channel, PWM channel and external interrupt of every Arduino pin number")],
    code=dict(title="Blink the built-in LED and scan I2C", fqbn="arduino:samd:mkrwifi1010", libraries=[]))
finish("arduino-mkr-wifi-1010", "Arduino MKR WiFi 1010", "mkrwifi1010", DOCS + "pinouts/ABX00023-full-pinout.pdf", w_pins, w_caps, w_map, w_build, w_data,
       [S("Arduino MKR WiFi 1010 user manual (ABX00023)", DOCS + "datasheets/ABX00023-datasheet.pdf", "header pin table and notes")])

# ---- MKR Zero
z_head = mkr_header(
    "Power input to the board: 5 V to 6 V maximum, from a regulated 5 V source (Arduino store page FAQ). It is an input, and powering through it disconnects USB power.",
    [5.0, 6.0], "Header pin 28. It carries the USB or VIN supply, unregulated (Arduino store page FAQ), and about 3.7 V when the board runs on the battery.")
z_pins, z_caps, z_map = samd_pins("mkrzero", z_head, {}, None, None)
z_map["AREF"] = "PA03"
z_caps["AREF"] = ("", "Analog reference input (PA03). Keep it at or below 3.3 V.", [2])
z_build = mkr_build("Arduino MKR Zero.",
                    box("samd21", 7.0, 7.0, 1.0, 7.5, 0.2, "ic", 0.05, "mcu")
                    + box("usb_micro", 5.6, 7.5, 3.0, -28.0, 0, "steel", 0.2, "usb")
                    + box("battery_jst", 6.7, 5.7, 5.0, -15.5, -7.5, "plastic", 0.2, "battery")
                    + box("sd_slot", 10.8, 12.0, 1.8, 23.5, -0.3, "steel", 0.2, "sd")
                    + box("reset_btn", 3.0, 4.2, 1.4, -12.6, 0, "steel", 0.15, "reset"),
                    "MKR ZERO")
z_data = dict(
    name="Arduino MKR Zero", category="board",
    summary="A small MKR-format board with a SAMD21 microcontroller, an SD card slot on its own SPI bus and a LiPo battery charger, made for playing audio files, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "I2S", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, 140, 90],
    specs=[["Processor", "SAMD21 Cortex-M0+ 32-bit at 48 MHz, 256 KB flash, 32 KB SRAM (Arduino store page, tech specs)"],
           ["Logic level", "3.3 V; the I/O pins tolerate at most 3.3 V (Arduino store page warning)"],
           ["Power in", "micro-USB or VIN (5 V, 5 V to 6 V maximum), or a single-cell Li-Po battery of at least 700 mAh (Arduino store page)"],
           ["Pin current", "7 mA per I/O pin (Arduino store page); the 3.3 V and 5 V pins can supply 600 mA each (store page)"],
           ["Pins", "22 digital I/O, 12 PWM, 7 analog inputs, 1 DAC output, 1 UART, 1 SPI, 1 I2C (Arduino store page)"],
           ["On board", "microSD card slot on a dedicated SPI bus (SPI1) (Arduino store page)"],
           ["Board", "61.5 x 25.0 mm (Eagle file outline)"]],
    parts=[part("mcu", "SAMD21 microcontroller", "The main processor, an Arm Cortex-M0+ at 48 MHz. Most header pins connect to it."),
           part("usb", "Micro-USB", "Power and programming (connector J1 in the Eagle file)."),
           part("battery", "Battery connector", "A JST connector for a single-cell Li-Po battery, charged by the board."),
           part("sd", "microSD slot", "A card holder wired to its own SPI bus, so the SD library works with no pin number."),
           part("reset", "Reset button", "Restarts the board. Double-tap it to enter the bootloader.")],
    gotchas=MKR_ALL_GOTCHAS + ["The SD slot has its own SPI bus (SPI1), so it does not use the SPI header pins; call SD.begin() with no pin number (Arduino store page FAQ)."],
    model_notes=("Exact: the board outline 61.5 x 25.0 mm, the four 2.2 mm holes, both header rows (pad pitch 2.54 mm, rows 20.32 mm apart), and the position and "
                 "size of the SAMD21 chip, the micro-USB connector, the battery connector, the SD slot and the button: all from Arduino's own Eagle file MKRZero_V5.0.brd. "
                 "Pin names and order from the full pinout PDF (bottom row AREF, A0 to A6, D0 to D5; top row +5V, VIN, +3V3, GND, RESET, D14 down to D6, USB end on the left). "
                 "Approximate: heights of every box (the Eagle file has footprints, not 3D bodies)."),
    sources=[S("Arduino MKR Zero store page (tech specs and FAQ)", "https://store.arduino.cc/products/arduino-mkr-zero-i2s-bus-sd-for-sound-music-digital-audio-data",
               "tech specs (SAMD21, 3.3 V, 7 mA per pin, 600 mA on 3.3 V and 5 V pins, PWM and interrupt pins, flash and RAM) and the Vin / 5V FAQ (VIN 5 V to 6 V)"),
             S("Arduino MKR Zero full pinout (PDF)", DOCS + "pinouts/ABX00012-full-pinout.pdf",
               "SAMD21 port pin and ADC input of every header pin; maximum pin currents"),
             S("Arduino MKR Zero Eagle files (MKRZero_V5.0.brd)", ASSET + "MKRZero-reference.zip",
               "outline 61.5 x 25.0 mm, holes, both header rows, chip, USB, battery connector, SD slot and button positions"),
             S("ArduinoCore-samd 1.8.14 variants/mkrzero/variant.cpp", CORE + "mkrzero/variant.cpp",
               "ADC channel, PWM channel and external interrupt of every Arduino pin number")],
    code=dict(title="Blink the built-in LED and scan I2C", fqbn="arduino:samd:mkrzero", libraries=[]))
finish("arduino-mkr-zero", "Arduino MKR Zero", "mkrzero", DOCS + "pinouts/ABX00012-full-pinout.pdf", z_pins, z_caps, z_map, z_build, z_data,
       [S("Arduino MKR Zero store page", "https://store.arduino.cc/products/arduino-mkr-zero-i2s-bus-sd-for-sound-music-digital-audio-data", "tech specs: 7 mA per pin, PWM and interrupt pins")])
print("batch_samd_2: arduino-nano-33-iot, arduino-mkr-wifi-1010, arduino-mkr-zero written")
