"""Batch: Arduino Micro and Arduino UNO WiFi Rev2 (round 15, group boards15).

Sources read for every pin (downloaded to scratchpad/agents/boards15/):
  * Arduino full pinout PDFs (A000053 Micro, ABX00021 UNO WiFi Rev2): header pin names and order, port pins, ADC inputs, LEDs, limits
  * Arduino store pages (Micro, UNO WiFi Rev2): tech specs (voltages, currents, memory, size)
  * Arduino's own Eagle files (Micro-reference-Eagle.zip: Micro_Rev1j.brd; UNOWiFiREV2-reference.zip: UNOWiFiREV2V4.0.brd): exact
    outline, hole and header pad positions, and the chips', connectors' and buttons' positions (copied below as numbers)
  * ArduinoCore-avr 1.8.6 variants/micro + leonardo pins_arduino.h (PWM pins, interrupt pins, SDA/SCL/SPI/LED defaults);
    ArduinoCore-megaavr 1.8.8 variants/uno2018/pins_arduino.h (UNO WiFi Rev2 port map, PWM pins, SPI on PC0-PC2, LED_BUILTIN 25)

    python tools/gen/batch_official_4.py      (from the repo root; writes components/<id>/, pincaps.json and boards.json entries)
"""
from common import S, pin, part, emit
from boards15_lib import board_build, box, write_caps, add_board_entry

DOCS = "https://docs.arduino.cc/resources/"
ASSET = "https://content.arduino.cc/assets/"
AVR = "https://github.com/arduino/ArduinoCore-avr/blob/1.8.6/variants/"
MEGA = "https://github.com/arduino/ArduinoCore-megaavr/blob/1.8.8/variants/uno2018/pins_arduino.h"
STORE_MICRO = "https://store.arduino.cc/products/arduino-micro"
STORE_UNO = "https://store.arduino.cc/products/arduino-uno-wifi-rev2"
V5 = "5 V logic. Do not drive it above 5 V."

# ============================================================================ Arduino Micro
# pinout PDF, left column then right column, both top to bottom (USB at the top):
M_LEFT = ["D13", "3V3", "AREF", "A0", "A1", "A2", "A3", "A4", "A5", "NC_1", "NC_2", "5V", "RESET_1", "GND_1", "VIN", "D14", "D15"]
M_RIGHT = ["D12", "D11", "D10", "D9", "D8", "D7", "D6", "D5", "D4", "D3", "D2", "GND_2", "RESET_2", "D0", "D1", "D17", "D16"]
M_PORT = {"D0": "PD2", "D1": "PD3", "D2": "PD1", "D3": "PD0", "D4": "PD4", "D5": "PC6", "D6": "PD7", "D7": "PE6", "D8": "PB4",
          "D9": "PB5", "D10": "PB6", "D11": "PB7", "D12": "PD6", "D13": "PC7", "D14": "PB3", "D15": "PB1", "D16": "PB2", "D17": "PB0",
          "A0": "PF7", "A1": "PF6", "A2": "PF5", "A3": "PF4", "A4": "PF1", "A5": "PF0"}
M_ALT_ANALOG = {"D4": "A6", "D6": "A7", "D8": "A8", "D9": "A9", "D10": "A10", "D12": "A11"}   # pinout PDF
M_PWM = {"D3", "D5", "D6", "D9", "D10", "D11", "D13"}                                          # digitalPinHasPWM in leonardo/pins_arduino.h
M_INT = {"D0": 2, "D1": 3, "D2": 1, "D3": 0, "D7": 4}                                         # digitalPinToInterrupt
M_ROLE = {"D0": ("uart_rx", "Serial1 RX (RXD1)."), "D1": ("uart_tx", "Serial1 TX (TXD1)."),
          "D2": ("i2c_sda", "The default I2C data line (SDA, PIN_WIRE_SDA 2)."), "D3": ("i2c_scl", "The default I2C clock line (SCL, PIN_WIRE_SCL 3)."),
          "D14": ("spi_miso", "SPI data in (CIPO, formerly MISO). On this board the SPI pins are only on D14 to D17 and the ICSP header, not on D10 to D13."),
          "D15": ("spi_sck", "SPI clock (SCK)."), "D16": ("spi_mosi", "SPI data out (COPI, formerly MOSI)."),
          "D17": ("spi_cs", "The SPI slave-select pin (SS); it also drives the RX LED."), "D13": ("led", "Drives the on-board LED (LED_BUILTIN is 13).")}


def micro_pins():
    pins, caps = [], {}
    for pid in M_LEFT + M_RIGHT:
        if pid in M_PORT:
            port = M_PORT[pid]
            alt = M_ALT_ANALOG.get(pid)
            if pid.startswith("A"):
                n = {"A0": "D18", "A1": "D19", "A2": "D20", "A3": "D21", "A4": "D22", "A5": "D23"}[pid]
                txt = f"Analog input {pid} (also digital pin {n[1:]}), ATmega32U4 {port}."
                kind = "analog"
            else:
                txt = f"Digital pin {pid[1:]}, ATmega32U4 {port}." + (f" Also analog input {alt}." if alt else "")
                kind = "gpio"
            cs, notes = [], []
            if pid.startswith("A") or alt:
                cs.append("adc")
            if pid in M_PWM:
                cs.append("pwm"); txt += " PWM output (digitalPinHasPWM)."
            if pid in M_INT:
                cs.append("interrupt"); txt += f" External interrupt INT{M_INT[pid]} (attachInterrupt)."
            if pid in M_ROLE:
                cs.append(M_ROLE[pid][0]); txt += " " + M_ROLE[pid][1]; notes.append(M_ROLE[pid][1])
            if alt:
                notes.append(f"Also analog input {alt}.")
            if not cs and not notes:
                notes.append(f"Plain digital pin on ATmega32U4 {port}; no default special role.")
            pins.append(pin(pid, pid, kind, txt + " " + V5, [f"pin {pid}"]))
            caps[pid] = (" ".join(cs), " ".join(notes), [0, 1, 2])
        elif pid.startswith("NC"):
            pins.append(pin(pid, "NC", "nc", "Not connected (the pinout drawing marks it NC).", [f"pin {pid}"]))
        elif pid == "3V3":
            pins.append(pin(pid, "3V3", "power", "3.3 V from the board's regulator. Maximum current is 50 mA (pinout PDF, store page).", [f"pin {pid}"], volts=3.3))
        elif pid == "5V":
            pins.append(pin(pid, "5V", "power", "5 V rail. Output when the board is powered from USB or VIN; the pinout shows it as a power output.", [f"pin {pid}"], volts=5.0))
        elif pid == "AREF":
            pins.append(pin(pid, "AREF", "analog", "Analog reference input for the ADC. Do not apply more than 5 V; leave it open to use the 5 V supply as the reference.", [f"pin {pid}"]))
        elif pid.startswith("RESET"):
            pins.append(pin(pid, "RESET", "ctl", "Active-low reset. Pull it to ground to reset the ATmega32U4 (both RESET pins are the same signal).", [f"pin {pid}"]))
        elif pid.startswith("GND"):
            pins.append(pin(pid, "GND", "gnd", "Ground.", [f"pin {pid}"]))
        elif pid == "VIN":
            pins.append(pin(pid, "VIN", "power", "Input to the board's regulator. The pinout PDF says 6 to 9 V and the store page recommends 7 to 12 V: stay between 7 and 9 V to satisfy both.", [f"pin {pid}"], accepts=[7.0, 9.0]))
    caps["AREF"] = ("", "Analog reference input.", [2])
    return pins, caps


MICRO_SKETCH = """
// Blink the built-in LED (D13) and scan the I2C bus on SDA (D2) and SCL (D3).
// Serial is the USB port: open the Serial Monitor after the board restarts.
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

mp, mc = micro_pins()
m_pinxy = [(pid, -7.62, round(20.32 - 2.54 * i, 3)) for i, pid in enumerate(M_LEFT)] + \
          [(pid, 7.62, round(20.32 - 2.54 * i, 3)) for i, pid in enumerate(M_RIGHT)]
m_build = board_build(
    "Arduino Micro.", 17.78, 48.26, [(sx * 7.62, sy * 22.86) for sx in (-1, 1) for sy in (-1, 1)], m_pinxy,
    box("usb_micro", 8.0, 6.0, 3.0, 0, 22.5, "steel", 0.2, "usb")
    + box("atmega32u4", 9.0, 9.0, 1.0, 0, 2.5, "ic", 0.05, "mcu")
    + box("crystal", 4.5, 2.5, 1.2, 0, -7.0, "crystal", 0.3, "crystal")
    + box("reset_btn", 3.5, 3.5, 1.6, 2.6, -19.5, "steel", 0.15, "reset"),
    "MICRO", (0.0, -8.0), "y", "pcb_teal", 1.2)
m_data = dict(
    name="Arduino Micro", category="board",
    summary="A small breadboard-friendly board with an ATmega32U4 that has native USB, so it can act as a keyboard or mouse. It runs at 5 V and has 20 I/O pins.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "PWM"], logic_v=5.0, max_input_v=5.0, camera=[40, 10, 80],
    specs=[["Microcontroller", "ATmega32U4 (store page, tech specs)"],
           ["Operating voltage", "5 V (store page)"],
           ["Input voltage", "7 to 12 V recommended (store page); VIN 6 to 9 V (pinout PDF)"],
           ["Current", "20 mA per I/O pin recommended, 40 mA maximum (pinout PDF); 50 mA on the 3.3 V pin (store page)"],
           ["Memory", "32 KB flash of which 4 KB is used by the bootloader, 2.5 KB SRAM (store page)"],
           ["Clock", "16 MHz (store page)"],
           ["Size", "48 x 18 mm (store page); the Eagle file outline is 48.26 x 17.78 mm"]],
    parts=[part("mcu", "ATmega32U4", "The microcontroller. Its built-in USB port is why Serial is the USB cable here and the board can act as a keyboard or mouse."),
           part("usb", "Micro-USB", "Power and programming. It is wired straight to the ATmega32U4."),
           part("crystal", "16 MHz crystal", "The clock source that makes the chip run at 16 MHz."),
           part("reset", "Reset button", "Resets the board. Pressing it quickly twice starts the bootloader, as on the Leonardo.")],
    gotchas=["Serial is the USB port (it appears only after the sketch starts it); use Serial1 on D0 and D1 for a real hardware serial line.",
             "The SPI pins are D14 (CIPO), D15 (SCK), D16 (COPI) and D17 (SS) and the ICSP header. Shields and libraries that expect SPI on D11 to D13 will not work.",
             "SDA is D2 and SCL is D3. D2 and D3 are the I2C pins, not A4 and A5 as on the Uno.",
             "A keyboard or mouse sketch controls the computer you plug it into. A bug can make it type or click nonstop, so keep a way to unplug it."],
    model_notes=("Exact: the board outline 17.78 x 48.26 mm, the four 1.2 mm holes at the corners of the pin rows, and the two 17-pin header rows (2.54 mm pitch, rows 15.24 mm apart) "
                 "from Arduino's Eagle file Micro_Rev1j.brd. Pin names and order from the full pinout PDF (pin 1 of the left row is D13, the top of the right row is D12, USB at the top). "
                 "Approximate: the USB connector, the ATmega32U4 package, the crystal and the reset button are boxes placed by eye from the pinout drawing."),
    sources=[S("Arduino Micro full pinout (PDF)", DOCS + "pinouts/A000053-full-pinout.pdf",
               "header pin names and order, port pin of every pin, ADC alternates (A6 to A11), NC pins, LEDs, VIN 6-9 V, 40 mA per I/O pin, 50 mA on 3.3 V"),
             S("Arduino Micro store page (tech specs)", STORE_MICRO, "operating voltage 5 V, input voltage 7 to 12 V, 20 mA per I/O pin, 50 mA on the 3.3 V pin, flash, SRAM, clock, size"),
             S("Arduino Micro Eagle file (Micro_Rev1j.brd)", ASSET + "Micro-reference-Eagle.zip", "outline 17.78 x 48.26 mm, holes, two 17-pin header rows"),
             S("ArduinoCore-avr 1.8.6 variants/leonardo/pins_arduino.h (the Micro variant includes it)", AVR + "leonardo/pins_arduino.h",
               "PWM pins 3, 5, 6, 9, 10, 11, 13; interrupt pins 0, 1, 2, 3, 7; SDA 2, SCL 3, SPI on 14 to 17, LED_BUILTIN 13")],
    code=dict(title="Blink the built-in LED and scan I2C", fqbn="arduino:avr:micro", libraries=[]))
emit("arduino-micro", m_build, dict(m_data, pins=mp), "micro_blink_scan", MICRO_SKETCH)
write_caps("arduino-micro", [
    S("Arduino Micro full pinout (PDF)", DOCS + "pinouts/A000053-full-pinout.pdf", "port pin, ADC alternates and SPI/I2C/UART roles of every header pin"),
    S("ArduinoCore-avr 1.8.6 variants/leonardo/pins_arduino.h", AVR + "leonardo/pins_arduino.h", "digitalPinHasPWM, digitalPinToInterrupt, SDA/SCL, SPI pins, LED_BUILTIN"),
    S("Arduino Micro store page (tech specs)", STORE_MICRO, "20 mA per I/O pin")], mc)
add_board_entry("arduino-micro", {"chip": "atmega32u4", "variant": "avr-leonardo", "aliases_ok": True})

# ============================================================================ Arduino UNO WiFi Rev2
U_TOP = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12", "D13", "GND_3", "AREF", "SDA", "SCL"]   # JDIGITAL pads 1-18
U_BOT = ["NC", "IOREF", "RESET", "3V3", "5V", "GND_1", "GND_2", "VIN", "A0", "A1", "A2", "A3", "A4", "A5"]                         # JANALOG pads 1-14
U_X_TOP = [round(29.217 - 2.54 * k, 3) for k in range(8)] + [round(7.373 - 2.54 * k, 3) for k in range(10)]
U_X_BOT = [round(-6.35 + 2.54 * k, 3) for k in range(8)] + [round(16.51 + 2.54 * k, 3) for k in range(6)]
U_PORT = {"D0": "PC5", "D1": "PC4", "D2": "PA0", "D3": "PF5", "D4": "PC6", "D5": "PB2", "D6": "PF4", "D7": "PA1", "D8": "PE3", "D9": "PB0",
          "D10": "PB1", "D11": "PE0", "D12": "PE1", "D13": "PE2", "A0": "PD0", "A1": "PD1", "A2": "PD2", "A3": "PD3", "A4": "PD4", "A5": "PD5",
          "SDA": "PA2", "SCL": "PA3", "AREF": "PD7"}
U_PWM = {"D3", "D5", "D6", "D9", "D10"}


def uno_pins():
    pins, caps = [], {}
    for pid in U_TOP + U_BOT:
        t = [f"pin {pid}"]
        if pid in U_PORT and pid != "AREF":
            port = U_PORT[pid]
            cs, notes = [], []
            if pid.startswith("A"):
                kind = "analog"; txt = f"Analog input {pid} (digital pin {14 + int(pid[1])}), ATmega4809 {port}."; cs.append("adc")
            else:
                kind = "gpio"; txt = f"{'Digital pin ' + pid[1:] if pid[0] == 'D' else pid}, ATmega4809 {port}."
            if pid in U_PWM:
                cs.append("pwm"); txt += " PWM output (digitalPinHasPWM)."
            cs.append("interrupt"); txt += " Can raise an interrupt (the core declares 48 external interrupts)."
            if pid == "D0":
                cs.append("uart_rx"); notes.append("Serial1 RX (USART1)."); txt += " Serial1 RX."
            if pid == "D1":
                cs.append("uart_tx"); notes.append("Serial1 TX (USART1)."); txt += " Serial1 TX."
            if pid == "SDA":
                cs.append("i2c_sda"); notes.append("The default I2C data line (Wire SDA, digital pin 20). A separate pin from A4 on this board."); txt += " The default I2C data line (Wire)."
            if pid == "SCL":
                cs.append("i2c_scl"); notes.append("The default I2C clock line (Wire SCL, digital pin 21). A separate pin from A5 on this board."); txt += " The default I2C clock line (Wire)."
            if pid in ("D11", "D12", "D13"):
                notes.append("Not the hardware SPI pin on this board: SPI is on PC0 to PC2 (the ICSP-style SPI header), so shields that use D11 to D13 do not get hardware SPI.")
                txt += " Not a hardware SPI pin on this board (SPI is on the SPI header)."
            pins.append(pin(pid, pid, kind, txt + " " + V5, t))
            caps[pid] = (" ".join(cs), " ".join(notes), [0, 1, 2])
        elif pid == "AREF":
            pins.append(pin(pid, "AREF", "analog", "Analog reference input (PD7, VREF). Do not apply more than 5 V.", t))
            caps[pid] = ("", "Analog reference input (PD7).", [0])
        elif pid == "NC":
            pins.append(pin(pid, "NC", "nc", "Not connected.", t))
        elif pid == "IOREF":
            pins.append(pin(pid, "IOREF", "power", "Tells shields the board's logic voltage: 5 V on this board.", t, volts=5.0))
        elif pid == "RESET":
            pins.append(pin(pid, "RESET", "ctl", "Active-low reset. Pull it to ground to reset the board.", t))
        elif pid == "3V3":
            pins.append(pin(pid, "3V3", "power", "3.3 V output. The store page gives 50 mA for this pin. Do not feed power into it.", t, volts=3.3))
        elif pid == "5V":
            pins.append(pin(pid, "5V", "power", "5 V rail, output when the board is powered through USB or VIN.", t, volts=5.0))
        elif pid.startswith("GND"):
            pins.append(pin(pid, "GND", "gnd", "Ground.", t))
        elif pid == "VIN":
            pins.append(pin(pid, "VIN", "power", "Input to the board's regulator: 7 to 12 V (pinout PDF); the store page recommends 6 to 20 V. Use 7 to 12 V.", t, accepts=[7.0, 12.0]))
    return pins, caps


UNO_SKETCH = """
// Blink the on-board LED (LED_BUILTIN is pin 25, PD6 on this board) and scan the I2C bus on SDA (pin 20) and SCL (pin 21).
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
up, uc = uno_pins()
u_pinxy = [(pid, U_X_TOP[i], 24.13) for i, pid in enumerate(U_TOP)] + [(pid, U_X_BOT[i], -24.13) for i, pid in enumerate(U_BOT)]
u_extras = (
    ['kit.box("usb_b", 15.88, 11.43, 10.9, -32.7, 11.4, BT, P["steel"], 0.3)', 'kit.part_anchor("usb", -30.0, 11.4, BT + 11.5)']
    + ['kit.box("dc_jack", 13.3, 8.9, 11.0, -29.5, -19.05, BT, P["plastic"], 0.4)', 'kit.part_anchor("jack", -29.5, -19.05, BT + 11.6)']
    + [f'kit.female_header("hdr{i}", {xs!r}, {y}, BT, P["plastic"], P["gold"])'
       for i, (xs, y) in enumerate([(U_X_TOP[:8], 24.13), (U_X_TOP[8:], 24.13), (U_X_BOT[:8], -24.13), (U_X_BOT[8:], -24.13)])]
    + box("atmega4809", 9.9, 9.9, 1.0, -2.95, -2.85, "ic", 0.05, "mcu")
    + box("nina_w132", 9.0, 8.3, 1.8, 25.6, -10.05, "steel", 0.15, "wifi")
    + box("atmega32u4_usb", 7.0, 7.0, 1.0, -12.75, 9.65, "ic", 0.05, "usbchip")
    + box("ecc608", 1.5, 3.1, 0.6, -14.75, 18.25, "ic", 0.05, "crypto")
    + box("reset_btn", 8.4, 4.5, 3.5, -27.9, 22.75, "steel", 0.2, "reset")
    + box("rgb_led", 2.8, 2.1, 1.0, 23.5, 1.25, "amber", 0.05, "rgb"))
u_holes = [(31.75, 8.89), (31.75, -19.05), (-19.05, 24.13), (-20.32, -24.13)]
u_build = board_build("Arduino UNO WiFi Rev2.", 68.58, 53.34, u_holes, u_pinxy, u_extras, "UNO WIFI REV2", (14.0, 14.0), "x", "pcb_teal", 3.0, male=False)
# female headers would be nicer, but board_build draws pins; keep pads + pins (same as other board entries)
u_data = dict(
    name="Arduino UNO WiFi Rev2", category="board",
    summary="An Uno-format board with an ATmega4809, a Wi-Fi and Bluetooth module and a motion sensor, at 5 V logic and with the Uno's shield-compatible headers.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "UART", "I2C", "SPI", "ADC", "PWM"], logic_v=5.0, max_input_v=5.0, camera=[0, -10, 120],
    specs=[["Microcontroller", "ATmega4809 (store page, tech specs)"],
           ["Operating voltage", "5 V (store page)"],
           ["Input voltage", "7 to 12 V (pinout PDF); 6 to 20 V recommended on the store page"],
           ["Current", "20 mA per I/O pin recommended, 40 mA maximum (pinout PDF); 50 mA on the 3.3 V pin (store page)"],
           ["Memory", "48 KB flash and 6,144 bytes SRAM (store page)"],
           ["Clock", "16 MHz (store page)"],
           ["Size", "68.6 x 53.4 mm (store page and Eagle file)"]],
    parts=[part("mcu", "ATmega4809", "The main microcontroller. It runs your sketch at 5 V and 16 MHz."),
           part("wifi", "NINA-W132 module", "The u-blox Wi-Fi and Bluetooth module (u-blox NINA-W13). The main chip talks to it over a serial link (NINA TX and RX pins that are not on the headers)."),
           part("usbchip", "ATmega32U4 USB bridge", "The chip that connects the USB port to the ATmega4809 for programming and serial."),
           part("crypto", "ECC608 crypto chip", "A secure element for storing keys and certificates."),
           part("usb", "USB-B connector", "Power and programming (USB-B, as on the Uno R3)."),
           part("jack", "DC power jack", "The barrel jack for the 7 to 12 V supply."),
           part("reset", "Reset button", "Resets the board."),
           part("rgb", "RGB LED", "A three-colour LED controlled by the Wi-Fi module, not by a header pin (pinout PDF: 'Controlled by NINA').")],
    gotchas=["Pins D11, D12 and D13 are plain digital pins here, not the hardware SPI pins. SPI comes out on the 6-pin SPI header (PC0 to PC2), so shields that rely on D11 to D13 for SPI will not work.",
             "SDA and SCL are their own pins (digital pins 20 and 21) and are separate from A4 and A5, which are plain analog inputs on this board.",
             "Only D3, D5, D6, D9 and D10 have PWM, the same as the Uno R3 (digitalPinHasPWM).",
             "The built-in LED is on pin 25 (PD6) and is not on a header pin. D13 is an ordinary pin with no LED.",
             "The RGB LED is controlled by the Wi-Fi module, so a sketch cannot drive it directly."],
    model_notes=("Exact: the board bounding box 68.58 x 53.34 mm, the four 3.0 mm holes, the two digital header rows (JDIGITAL: 8 and 10 pins) and the analog row (JANALOG: 8 power and 6 analog pins), "
                 "and the position and pad size of the ATmega4809, NINA-W132, ATmega32U4, ECC608, RGB LED, USB-B connector, DC jack and reset button: from Arduino's Eagle file UNOWiFiREV2V4.0.brd. "
                 "Pin names and order from the full pinout PDF. Approximate: heights of every box; the outline is drawn as a rectangle (the Eagle file gives only its bounding box, "
                 "and the real board has chamfered corners)."),
    sources=[S("Arduino UNO WiFi Rev2 full pinout (PDF)", DOCS + "pinouts/ABX00021-full-pinout.pdf",
               "header pin names and order, port pin of every pin, RGB LED controlled by NINA, VIN 7-12 V, 40 mA / 20 mA recommended per pin"),
             S("Arduino UNO WiFi Rev2 store page (tech specs)", STORE_UNO, "operating voltage 5 V, input 6-20 V, 20 mA per pin, 50 mA on 3.3 V, 48 KB flash, 6144 bytes SRAM, 16 MHz, size 68.6 x 53.4 mm"),
             S("Arduino UNO WiFi Rev2 Eagle file (UNOWiFiREV2V4.0.brd)", ASSET + "UNOWiFiREV2-reference.zip", "outline, holes, header pads, chip and connector positions"),
             S("ArduinoCore-megaavr 1.8.8 variants/uno2018/pins_arduino.h", MEGA,
               "Arduino pin to port map, PWM pins (3, 5, 6, 9, 10), SDA 20 and SCL 21, SPI on PC0 to PC2, LED_BUILTIN 25")],
    code=dict(title="Blink the built-in LED and scan I2C", fqbn="arduino:megaavr:uno2018", libraries=[]))
emit("arduino-uno-wifi-rev2", u_build, dict(u_data, pins=up), "unowifi_blink_scan", UNO_SKETCH)
write_caps("arduino-uno-wifi-rev2", [
    S("Arduino UNO WiFi Rev2 full pinout (PDF)", DOCS + "pinouts/ABX00021-full-pinout.pdf", "port pin and role of every header pin"),
    S("ArduinoCore-megaavr 1.8.8 variants/uno2018/pins_arduino.h", MEGA, "digitalPinHasPWM, EXTERNAL_NUM_INTERRUPTS 48, SDA/SCL, SPI pins PC0-PC2, LED_BUILTIN 25"),
    S("Arduino UNO WiFi Rev2 store page (tech specs)", STORE_UNO, "20 mA per I/O pin")], uc)
add_board_entry("arduino-uno-wifi-rev2", {"chip": "atmega4809", "map": {k: v for k, v in U_PORT.items()}})
print("batch_official_4: arduino-micro, arduino-uno-wifi-rev2 written")
