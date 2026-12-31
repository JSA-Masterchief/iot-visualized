"""Batch: Arduino Nano 33 BLE Rev2 and Nano 33 BLE Sense Rev2 (round 15, group boards15).

Sources read for every pin (downloaded to scratchpad/agents/boards15/):
  * the boards' user manuals (ABX00071, ABX00069): header pin table (pins 1-30), ratings, power notes, mechanical drawing
  * the boards' full pinout PDFs (ABX00071, ABX00069): the nRF52840 port pin (P0.xx / P1.xx), ADC input (AINx) and default role of each header pin
  * ArduinoCore-mbed 4.6.0 variants/ARDUINO_NANO33BLE/pins_arduino.h: D0 = TX, D1 = RX, LED_BUILTIN, SPI and Wire default pins
  * the nRF52840 product specification (already the source of data/chips/nrf52840.json)

    python tools/gen/batch_nrf_2.py      (from the repo root; writes components/<id>/, pincaps.json and boards.json entries)
"""
from common import S, pin, part, emit
from boards15_lib import nano_build, box, write_caps, add_board_entry

DOCS = "https://docs.arduino.cc/resources/"
CORE = "https://github.com/arduino/ArduinoCore-mbed/blob/4.6.0/variants/ARDUINO_NANO33BLE/pins_arduino.h"
NRF_PS = "https://content.arduino.cc/assets/Nano_BLE_MCU-nRF52840_PS_v1.1.pdf"

# header pin -> (nRF52840 port pin, ADC input or None), from the full pinout PDFs
GPIO = {
    "D0": ("P1.03", None), "D1": ("P1.10", None), "D2": ("P1.11", None), "D3": ("P1.12", None), "D4": ("P1.15", None),
    "D5": ("P1.13", None), "D6": ("P1.14", None), "D7": ("P0.23", None), "D8": ("P0.21", None), "D9": ("P0.27", None),
    "D10": ("P1.02", None), "D11": ("P1.01", None), "D12": ("P1.08", None), "D13": ("P0.13", None),
    "A0": ("P0.04", 2), "A1": ("P0.05", 3), "A2": ("P0.30", 6), "A3": ("P0.29", 5),
    "A4": ("P0.31", 7), "A5": ("P0.02", 0), "A6": ("P0.28", 4), "A7": ("P0.03", 1),
}
PWM = {"D3", "D5", "D6", "D9", "D10"}          # datasheet header table: "D3/PWM", "D5/PWM", "D6/PWM", "D9/PWM", "D10/PWM"
TOP = ["D13", "3V3", "AREF", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "5V", "RESET_2", "GND_2", "VIN"]
BOTTOM = ["D0", "D1", "RESET_1", "GND_1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12"]
LOGIC = "3.3 V logic, not 5 V tolerant (datasheet, section 1)."


def nano_pins(vin_lo):
    out = []

    def g(pid, kind, text, **kw):
        out.append(pin(pid, pid, kind, text, [f"pin {pid}"], **kw))
    for pid in TOP + BOTTOM:
        if pid in GPIO:
            port, ain = GPIO[pid]
            base = {
                "D13": "Digital pin 13 (header pin 1), nRF52840 " + port + ". The default SPI clock (SCK) and the on-board LED (LED_BUILTIN) in the core.",
                "D0": "Digital pin 0 (header pin 16), nRF52840 " + port + ". It is the UART TX of Serial1 in the core (D0/TX), the opposite of the classic Nano where D1 is TX.",
                "D1": "Digital pin 1 (header pin 17), nRF52840 " + port + ". It is the UART RX of Serial1 in the core (D1/RX), the opposite of the classic Nano where D0 is RX.",
                "D11": "Digital pin 11 (header pin 29), nRF52840 " + port + ". The default SPI data out (COPI, formerly called MOSI).",
                "D12": "Digital pin 12 (header pin 30), nRF52840 " + port + ". The default SPI data in (CIPO, formerly called MISO).",
                "A4": "Analog input A4 (header pin 8), nRF52840 " + port + ", ADC input AIN7. The default I2C data line (SDA). The board gives this pin an internal pull-up and the datasheet says not to use it as an analog input.",
                "A5": "Analog input A5 (header pin 9), nRF52840 " + port + ", ADC input AIN0. The default I2C clock line (SCL). The board gives this pin an internal pull-up and the datasheet says not to use it as an analog input.",
            }.get(pid)
            if base is None and pid.startswith("A"):
                base = f"Analog input {pid} (also digital pin {14 + int(pid[1])}), nRF52840 {port}, ADC input AIN{ain}."
            elif base is None:
                base = f"Digital pin {pid[1:]}, nRF52840 {port}." + (" It can do PWM (datasheet header table)." if pid in PWM else "")
            if pid in ("A4", "A5"):
                g(pid, "analog", base + " " + LOGIC)
            elif pid.startswith("A"):
                g(pid, "analog", base + " " + LOGIC)
            else:
                g(pid, "gpio", base + " " + LOGIC)
        elif pid == "3V3":
            g(pid, "power", "3.3 V output from the board's regulator, for external devices (datasheet pin 2, 'Power Out'). Do not feed power into this pin.", volts=3.3)
        elif pid == "AREF":
            g(pid, "analog", "Analog reference pin (datasheet pin 3). It can also be used as a GPIO. Never give it more than 3.3 V.")
        elif pid == "5V":
            g(pid, "power", "Header pin 12, labelled VUSB in the datasheet and 5V in the pinout. It is not connected until you short the VUSB jumper on the back; then it carries the USB 5 V rail (in or out). It is not a regulated 5 V output.", volts=5.0)
        elif pid.startswith("RESET"):
            g(pid, "ctl", "Active-low reset input (datasheet pins 13 and 18 are the same signal). Pull it to ground to reset the board; double-tap it to enter the bootloader.")
        elif pid.startswith("GND"):
            g(pid, "gnd", "Ground.")
        elif pid == "VIN":
            g(pid, "power", f"Power input to the board's step-down converter (MP2322): up to 21 V (datasheet features and pinout), but the converter's specified minimum is 4.5 V (datasheet power tree note). Use at least {vin_lo:g} V.", accepts=[vin_lo, 21.0])
    return out


def caps(cid_note):
    c = {}
    for pid, (port, ain) in GPIO.items():
        cs = []
        notes = []
        if ain is not None:
            cs.append("adc")
        if pid in PWM:
            cs.append("pwm")
        if pid == "D0":
            cs.append("uart_tx"); notes.append("Serial1 TX: this is D0 on this board, not D1 as on the classic Nano.")
        if pid == "D1":
            cs.append("uart_rx"); notes.append("Serial1 RX: this is D1 on this board, not D0 as on the classic Nano.")
        if pid == "D11":
            cs.append("spi_mosi"); notes.append("The default SPI COPI (MOSI).")
        if pid == "D12":
            cs.append("spi_miso"); notes.append("The default SPI CIPO (MISO).")
        if pid == "D13":
            cs += ["spi_sck", "led"]; notes.append("Default SPI SCK. It also drives the on-board LED through a transistor, so SPI traffic blinks the LED.")
        if pid == "A4":
            cs.append("i2c_sda"); notes.append("The default Wire SDA, with an internal pull-up. The datasheet advises against using it as an analog input.")
        if pid == "A5":
            cs.append("i2c_scl"); notes.append("The default Wire SCL, with an internal pull-up. The datasheet advises against using it as an analog input.")
        if not cs and not notes:
            notes.append(f"Plain digital pin on nRF52840 {port}; no default special role.")
        c[pid] = (" ".join(cs), " ".join(notes), [0, 1, 2])
    return c


def nano_board(cid, name, sku, summary, interfaces, specs, gotchas, sources, parts, extras, label, vin_lo, datasheet_title):
    pins = nano_pins(vin_lo)
    build = nano_build(
        f"{name}.", TOP, BOTTOM, 43.18, 17.78, extras, label)
    data = dict(name=name, category="board", summary=summary, interfaces=interfaces, logic_v=3.3, max_input_v=3.3,
                camera=[10, 120, 70], specs=specs, pins=pins, parts=parts, gotchas=gotchas,
                model_notes=("Exact: the board outline 43.18 x 17.78 mm, the four 1.65 mm holes (40.64 x 15.24 mm grid) and the two 15-pin header rows "
                             f"15.24 mm apart at 2.54 mm pitch (the mechanical drawing in the {sku} user manual). Pin names and order: the manual's header table "
                             "and the full pinout PDF (pin 1 = D13 at the USB end, pin 16 = D0/TX at the far end, pin 30 = D12). Approximate: every other part "
                             "(the NINA-B306 module, the USB connector, the reset button and the sensor chips) is a simple box placed by eye from the pinout drawing; "
                             "the module's size is not from a datasheet."),
                sources=sources,
                code=dict(title=datasheet_title, fqbn="arduino:mbed_nano:nano33ble", libraries=[]))
    emit(cid, build, data, "nano33ble_blink", SKETCH)
    cp = caps(None)
    csrc = [S(f"Arduino {name} full pinout (PDF)", DOCS + f"pinouts/{sku}-full-pinout.pdf",
              "nRF52840 port pin, ADC input and default role of every header pin; output current limits"),
            S("ArduinoCore-mbed 4.6.0 variants/ARDUINO_NANO33BLE/pins_arduino.h", CORE,
              "Arduino pin numbers D0 to D13 and A0 to A7, LED_BUILTIN 13, SPI pins 11/12/13, Wire pins A4/A5, Serial1 TX D0 and RX D1"),
            S(f"Arduino {name} user manual ({sku})", DOCS + f"datasheets/{sku}-datasheet.pdf",
              "header pin table: which pins are PWM (D3, D5, D6, D9, D10) and that A4 and A5 default to I2C with internal pull-ups")]
    write_caps(cid, csrc, cp)
    add_board_entry(cid, {"chip": "nrf52840", "map": {p: g[0] for p, g in GPIO.items()}})


SKETCH = """
// Blink the built-in LED (D13) and scan the I2C bus on A4 (SDA) and A5 (SCL).
// LED_BUILTIN is D13 on this board (pins_arduino.h). A4 and A5 have internal pull-ups on this board.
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
    Serial.println("No I2C devices on A4/A5");
  }
}
"""

# ============================================================================ Nano 33 BLE Rev2
R2_SPECS = [
    ["Processor", "NINA-B306 module with a Nordic nRF52840, Arm Cortex-M4F at 64 MHz, 1 MB flash and 256 kB RAM (user manual, features)"],
    ["Radio", "Bluetooth 5 multiprotocol radio, also IEEE 802.15.4 (Thread, Zigbee), +8 dBm TX power (user manual, features)"],
    ["Logic level", "3.3 V I/O only, not 5 V tolerant (user manual, section 1)"],
    ["Power in", "micro-USB, or VIN up to 21 V through an MP2322 step-down converter whose minimum input is 4.5 V (user manual, features and power tree note)"],
    ["Pin current", "output 15 mA per pin, input 5 mA per pin, 25 mA for the sum of all GPIOs and VDDs (full pinout PDF)"],
    ["Sensors on board", "BMI270 6-axis IMU and BMM150 magnetometer (user manual, features)"],
    ["Board", "43.18 x 17.78 mm, two 15-pin rows 15.24 mm apart (user manual, mechanical drawing)"],
]
R2_GOTCHAS = [
    "It is a 3.3 V board. A 5 V signal on any pin can damage it, and the 5V pin does not supply 5 V: it is only connected to the USB rail after you close the VUSB jumper.",
    "D0 is TX and D1 is RX, the opposite of the classic Nano. Wiring a serial device the 'Nano way' swaps the two lines.",
    "A4 and A5 default to the I2C bus and have internal pull-ups, so do not use them as analog inputs.",
    "The datasheet lists PWM only on D3, D5, D6, D9 and D10, while Arduino's pinout drawing marks more pins with a tilde. Check analogWrite on any other pin before you rely on it.",
    "The user manual's header table labels A0 'A0/DAC0 ... ADC in/DAC out', but the nRF52840 product specification describes no DAC, and the pinout drawing shows A0 as an ADC input only. Treat A0 as an analog input.",
]
R2_SOURCES = lambda sku, title: [
    S(f"Arduino {title} user manual ({sku})", DOCS + f"datasheets/{sku}-datasheet.pdf",
      "features, ratings, power tree, header pin table (pins 1-30), 3.3 V I/O warning, mechanical drawing 43.18 x 17.78 mm"),
    S(f"Arduino {title} full pinout (PDF)", DOCS + f"pinouts/{sku}-full-pinout.pdf",
      "nRF52840 port pin (P0.xx, P1.xx), ADC input and default role of every header pin; maximum pin currents"),
    S("ArduinoCore-mbed 4.6.0 variants/ARDUINO_NANO33BLE/pins_arduino.h", CORE,
      "D0/TX and D1/RX, LED_BUILTIN is D13, SPI and Wire default pins"),
]

nano_board(
    "arduino-nano-33-ble-rev2", "Arduino Nano 33 BLE Rev2", "ABX00071",
    "A Nano-format board with an nRF52840 Bluetooth Low Energy module, a 9-axis IMU and a 3.3 V logic level, for wearable and wireless projects.",
    ["Bluetooth", "USB", "UART", "I2C", "SPI", "ADC", "PWM"], R2_SPECS, R2_GOTCHAS, R2_SOURCES("ABX00071", "Nano 33 BLE Rev2"),
    [part("mcu", "NINA-B306 module", "The Bluetooth module that contains the nRF52840 microcontroller. It is the main processor, and most header pins connect to it."),
     part("usb", "Micro-USB", "Power and programming. The board's USB connector is a micro-USB socket (user manual, section 3.1)."),
     part("reset", "Reset button", "Resets the board. Double-tap it right after power-up to enter the bootloader (user manual, 3.6)."),
     part("imu", "BMI270 and BMM150", "The 6-axis motion sensor and the magnetometer that together make the 9-axis IMU. They talk to the processor over an internal I2C bus.")],
    box("nina_b306", 15.0, 10.0, 2.2, -12.0, 0, "steel", 0.15, "mcu")
    + box("usb_micro", 5.6, 7.5, 3.0, 20.3, 0, "steel", 0.2, "usb")
    + box("reset_btn", 3.0, 3.0, 1.4, 11.0, 4.5, "steel", 0.15, "reset")
    + box("imu", 3.0, 2.5, 0.9, 4.0, -3.0, "ic", 0.05, "imu"),
    "NANO 33 BLE REV2", 4.5, "Blink the built-in LED and scan I2C")

# ============================================================================ Nano 33 BLE Sense Rev2
S2_SPECS = [
    ["Processor", "NINA-B306 module with a Nordic nRF52840, Arm Cortex-M4F at 64 MHz, 1 MB flash and 256 kB RAM (user manual, features)"],
    ["Radio", "Bluetooth 5 multiprotocol radio, also IEEE 802.15.4 (Thread, Zigbee), +8 dBm TX power (user manual, features)"],
    ["Logic level", "3.3 V I/O only, not 5 V tolerant (user manual, section 1)"],
    ["Power in", "micro-USB, or VIN at 5 to 21 V through an MP2322 step-down converter (full pinout PDF; user manual power tree note gives a 4.5 V converter minimum)"],
    ["Pin current", "output 15 mA per pin, input 5 mA per pin, 25 mA for the sum of all GPIOs and VDDs (full pinout PDF)"],
    ["Sensors on board", "BMI270 IMU, BMM150 magnetometer, LPS22HB pressure, HS3003 humidity and temperature, APDS-9960 light, colour, proximity and gesture, MP34DT06JTR microphone (user manual, features)"],
    ["Board", "43.18 x 17.78 mm, two 15-pin rows 15.24 mm apart (same mechanical drawing as Nano 33 BLE Rev2; Sense Rev2 manual lists the same headers)"],
]
S2_GOTCHAS = R2_GOTCHAS[:5] + [
    "The environment sensors are powered through nRF52840 pin P0.22 and the microphone through P0.17 (pinout PDF): setting those pins low turns the sensors off, so their readings stop.",
]
nano_board(
    "arduino-nano-33-ble-sense-rev2", "Arduino Nano 33 BLE Sense Rev2", "ABX00069",
    "A Nano-format board with an nRF52840 Bluetooth Low Energy module and a full set of environment, motion, light and sound sensors on board.",
    ["Bluetooth", "USB", "UART", "I2C", "SPI", "ADC", "PWM"], S2_SPECS, S2_GOTCHAS, R2_SOURCES("ABX00069", "Nano 33 BLE Sense Rev2"),
    [part("mcu", "NINA-B306 module", "The Bluetooth module that contains the nRF52840 microcontroller. It is the main processor, and most header pins connect to it."),
     part("usb", "Micro-USB", "Power and programming. The board's USB connector is a micro-USB socket (user manual, section 3.1)."),
     part("reset", "Reset button", "Resets the board. Double-tap it right after power-up to enter the bootloader (user manual, 3.6)."),
     part("imu", "BMI270 and BMM150", "The 6-axis motion sensor and the magnetometer that together make the 9-axis IMU."),
     part("env", "LPS22HB and HS3003", "The pressure and temperature sensor and the humidity and temperature sensor, both on an internal I2C bus."),
     part("mic", "MP34DT06JTR microphone", "A digital MEMS microphone read through the nRF52840's PDM input; it is powered through a switchable pin.")],
    box("nina_b306", 15.0, 10.0, 2.2, -12.0, 0, "steel", 0.15, "mcu")
    + box("usb_micro", 5.6, 7.5, 3.0, 20.3, 0, "steel", 0.2, "usb")
    + box("reset_btn", 3.0, 3.0, 1.4, 11.0, 4.5, "steel", 0.15, "reset")
    + box("imu", 3.0, 2.5, 0.9, 4.0, -3.0, "ic", 0.05, "imu")
    + box("env", 2.5, 2.5, 0.9, 0.0, 3.0, "ic", 0.05, "env")
    + box("mic", 3.0, 2.0, 1.0, 5.0, 3.5, "steel", 0.1, "mic"),
    "NANO 33 BLE SENSE REV2", 5.0, "Blink the built-in LED and scan I2C")
print("batch_nrf_2: arduino-nano-33-ble-rev2, arduino-nano-33-ble-sense-rev2 written")
