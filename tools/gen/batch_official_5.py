"""Batch: RP2040 / RP2350 / AVR boards, part 5 (round 15, group boards15): SparkFun Pro Micro RP2040, Pimoroni Tiny 2350, SparkFun RedBoard Qwiic.

Sources read for every pin (downloaded to scratchpad/agents/boards15/):
  * SparkFun Pro Micro RP2040: SparkFun's Eagle file (github.com/sparkfun/SparkFun_Pro_Micro-RP2040, Hardware/SparkFun_ProMicro-RP2040.brd): outline,
    both 12-pad rows and the NET NAME on every pad (read with tools/eagle.py and a net dump), SparkFun's hookup guide (power pins, Qwiic, LEDs, flash),
    arduino-pico 6.5.0 variants/sparkfun_promicrorp2040/pins_arduino.h (default Serial1/Serial2/SPI/Wire pins)
  * RP2040 / RP2350 datasheets: the GPIO function table (SPI, UART, I2C, PWM per GPIO) and the ADC on GPIO26-29

    python tools/gen/batch_official_5.py      (from the repo root; writes components/<id>/, pincaps.json and boards.json entries)
"""
from common import S, pin, part, emit
from boards15_lib import board_build, box, write_caps, add_board_entry

RP2040_DS = "https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf"
RP2350_DS = "https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf"
ARDUINO_PICO = "https://github.com/earlephilhower/arduino-pico/blob/6.5.0/variants/"
LOGIC = "3.3 V logic, not 5 V tolerant."


def rp_caps(n, adc=True, rp2350=False):
    """Peripheral functions of GPn from the datasheet's GPIO function table (function select 1 SPI, 2 UART, 3 I2C, 4 PWM);
    the pattern repeats every 4 GPIOs. Returns the checker's cap names."""
    c = ["pwm"]
    c.append({0: "spi_miso", 1: "spi_cs", 2: "spi_sck", 3: "spi_mosi"}[n % 4])
    if n % 4 in (0, 1):
        c.append("uart_tx" if n % 4 == 0 else "uart_rx")
    elif rp2350:                       # RP2350 has a second UART function (F11) on every GPIO: even TX, odd RX
        c.append("uart_tx" if n % 2 == 0 else "uart_rx")
    c.append("i2c_sda" if n % 2 == 0 else "i2c_scl")
    if adc and 26 <= n <= 29:
        c.append("adc")
    return sorted(c)


def rp_text(n, adc=True, rp2350=False):
    spi_bus, uart_bus, i2c_bus = (n // 8) % 2, (n // 8) % 2, (n // 2) % 2
    role = {0: "SPI RX (MISO)", 1: "SPI CSn", 2: "SPI SCK", 3: "SPI TX (MOSI)"}[n % 4]
    t = f"GPIO {n}. Can be PWM slice {(n // 2) % 8} channel {'AB'[n % 2]}, SPI{spi_bus} {role}"
    if n % 4 in (0, 1):
        t += f", UART{uart_bus} {'TX' if n % 4 == 0 else 'RX'}"
    elif rp2350:
        t += f", UART{1 - uart_bus} {'TX' if n % 2 == 0 else 'RX'} (alternate function F11)"
    t += f" and I2C{i2c_bus} {'SDA' if n % 2 == 0 else 'SCL'} (datasheet GPIO function table)."
    if adc and 26 <= n <= 29:
        t += f" Also ADC input {n - 26}."
    return t


SCAN = """
// Scan the I2C bus on the default Wire pins and print each address that answers once a second.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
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
  delay(1000);
}
"""

# ============================================================================ SparkFun Pro Micro RP2040
SF = "https://github.com/sparkfun/SparkFun_Pro_Micro-RP2040/"
GUIDE = "https://learn.sparkfun.com/tutorials/pro-micro-rp2040-hookup-guide/all"
P_J3 = ["GP9", "GP8", "GP7", "GP6", "GP5", "GP4", "GP3", "GP2", "GND_1", "GND_2", "GP1", "GP0"]           # x = -7.62, y = -15.24 + 2.54 (n-1)
P_J4 = ["RAW", "GND_3", "RST", "3V3", "GP29", "GP28", "GP27", "GP26", "GP22", "GP20", "GP23", "GP21"]       # x = +7.62, y = 12.7 - 2.54 (n-1)
P_LABEL = {"GP9": "9 / RX1", "GP8": "8 / TX1", "GP1": "1 / RX0", "GP0": "0 / TX0", "GP29": "A3", "GP28": "A2", "GP27": "A1", "GP26": "A0",
           "GP22": "22 / SPI SCK", "GP20": "20 / SPI CIPO", "GP23": "23 / SPI COPI", "GP21": "21 / SPI CS"}
P_ROLE = {"GP0": "Arduino's default Serial1 TX.", "GP1": "Arduino's default Serial1 RX.", "GP8": "Arduino's default Serial2 TX.", "GP9": "Arduino's default Serial2 RX.",
          "GP20": "Arduino's default SPI MISO (CIPO) on this board.", "GP21": "Arduino's default SPI chip select (SS) on this board.",
          "GP22": "Arduino's default SPI clock (SCK) on this board.", "GP23": "Arduino's default SPI MOSI (COPI) on this board."}
p_pins, p_caps, p_xy, p_map = [], {}, [], {}
for rows, x, y0, dy in ((P_J3, -7.62, -15.24, 2.54), (P_J4, 7.62, 12.7, -2.54)):
    for n, pid in enumerate(rows):
        t = [f"pin {pid}"]
        p_xy.append((pid, x, round(y0 + dy * n, 3)))
        if pid.startswith("GP"):
            g = int(pid[2:])
            p_map[pid] = str(g)
            is_adc = 26 <= g <= 29
            txt = f"Pad {P_LABEL.get(pid, str(g))}. " + rp_text(g) + (" " + P_ROLE[pid] if pid in P_ROLE else "") + " " + LOGIC
            p_pins.append(pin(pid, P_LABEL.get(pid, f"GP{g}"), "analog" if is_adc else "gpio", txt, t))
            p_caps[pid] = (" ".join(rp_caps(g)), P_ROLE.get(pid, ""), [0, 1, 2])
        elif pid.startswith("GND"):
            p_pins.append(pin(pid, "GND", "gnd", "Ground.", t))
        elif pid == "RAW":
            p_pins.append(pin(pid, "RAW", "power", "Raw, unregulated voltage input (hookup guide, pin marked +). About 4.8 V when the board is USB-powered (USB 5 V minus a Schottky diode drop); "
                              "when you power the board through this pin, the applied voltage can be up to 5.3 V.", t, accepts=[4.8, 5.3]))
        elif pid == "RST":
            p_pins.append(pin(pid, "RST", "ctl", "Active-low reset, pulled high by a 10 kOhm resistor on the board: connect it to ground to restart the RP2040 (hookup guide). "
                              "The board also has a reset button.", t))
        elif pid == "3V3":
            p_pins.append(pin(pid, "3V3", "power", "The voltage supplied to the on-board RP2040: a regulated 3.3 V. If the board is powered through RAW, this pin can be used as a 3.3 V output (hookup guide).", t, volts=3.3))
p_caps["GP26"] = (p_caps["GP26"][0], "Analog input A0 (the Arduino name of GPIO 26).", [0, 1, 2])
p_build = board_build("SparkFun Pro Micro RP2040.", 17.78, 33.02, [], p_xy,
                      box("usb_c", 9.0, 7.4, 3.3, 0, 13.9, "steel", 0.3, "usb") + box("rp2040", 7.0, 7.0, 0.9, 0, -5.08, "ic", 0.05, "mcu")
                      + box("qwiic", 4.5, 6.0, 3.0, 0, -11.43, "white", 0.2, "qwiic")
                      + box("reset_btn", 4.6, 2.8, 1.4, 5.08, -13.97, "steel", 0.15, "reset")
                      + box("ws2812", 5.0, 5.0, 1.6, 0, 0.0, "white", 0.1, "rgb"), "PRO MICRO RP2040", (-3.0, 3.0), "y", "pcb", 1.0, male=False)
p_data = dict(
    name="SparkFun Pro Micro RP2040", category="board",
    summary="A Pro Micro-format board with an RP2040 microcontroller, USB-C, 16 MB of flash, a Qwiic connector and a WS2812 RGB LED, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "PWM", "Qwiic"], logic_v=3.3, max_input_v=3.3, camera=[0, 20, 45],
    specs=[["Microcontroller", "RP2040, dual-core Arm Cortex-M0+ (SparkFun hookup guide)"],
           ["Flash", "W25Q128JVPIM, 128 Mb (16 MB) external flash (hookup guide)"],
           ["GPIO", "20 GPIO in all, counting the two on the Qwiic connector; 4 have ADCs (hookup guide)"],
           ["Power", "USB-C; RAW input up to 5.3 V; the 3.3 V pin is an output when powered through RAW (hookup guide)"],
           ["LEDs", "A red power LED and one addressable WS2812 RGB LED on GPIO 25 (hookup guide)"],
           ["Qwiic", "I2C connector: SDA on GPIO 16, SCL on GPIO 17 (hookup guide)"],
           ["Board", "17.78 x 33.02 mm, two rows of 12 castellated pads at 2.54 mm pitch (Eagle file)"]],
    parts=[part("mcu", "RP2040 microcontroller", "The main processor, with two Arm Cortex-M0+ cores."),
           part("usb", "USB-C", "Power, programming and the USB serial port."),
           part("qwiic", "Qwiic connector", "A 4-pin JST connector for Qwiic I2C devices, on GPIO 16 (SDA) and GPIO 17 (SCL), which are not on the header pads."),
           part("reset", "Reset button", "Restarts the RP2040."),
           part("rgb", "WS2812 RGB LED", "An addressable RGB LED on GPIO 25, which is not on a pad.")],
    gotchas=["It is a 3.3 V board. A 5 V signal on any GPIO can damage the RP2040: use a level shifter for 5 V devices.",
             "The I2C bus used by Wire is the Qwiic connector (GPIO 16 and 17); those two GPIOs are not on the header pads, so I2C on the pads would use another pair such as GP2 and GP3.",
             "GPIO 25 drives the WS2812 RGB LED, not a plain LED: LED_BUILTIN will not blink it without a NeoPixel library.",
             "The pad names follow the original Pro Micro: SPI is on 20 to 23 here (not 14, 15, 16, 10) and A0 to A3 are GPIO 26 to 29.",
             "The header pins are not fitted; the pads are castellated and also have through holes."],
    model_notes=("Exact: the board outline 17.78 x 33.02 mm, both 12-pad rows (2.54 mm pitch, 15.24 mm apart) and the positions of the RP2040, Qwiic connector and reset button: from SparkFun's Eagle file. "
                 "Pin names come from the net names in that file. The half-hole castellations are the same signals as the through-hole pads and are not drawn. Approximate: heights; the USB-C port and the RGB LED are simple boxes."),
    sources=[S("SparkFun Pro Micro RP2040 hookup guide", GUIDE, "power pins (RAW 4.8 V to 5.3 V, 3.3 V, RST), Qwiic on GPIO 16 and 17, WS2812 on GPIO 25, 16 MB flash, 20 GPIO, 4 ADC pins"),
             S("SparkFun Pro Micro RP2040 product page (DEV-18288)", "https://www.sparkfun.com/products/18288", "product name and part number"),
             S("SparkFun_ProMicro-RP2040.brd (Eagle PCB file)", SF + "blob/main/Hardware/SparkFun_ProMicro-RP2040.brd", "outline, pad positions and net name of every pad, part positions")],
    code=dict(title="Scan I2C on the Qwiic connector", fqbn="rp2040:rp2040:sparkfun_promicrorp2040", libraries=[]))
emit("sparkfun-pro-micro-rp2040", p_build, p_data | dict(pins=p_pins), "i2c_scan", SCAN)
write_caps("sparkfun-pro-micro-rp2040", [
    S("Raspberry Pi RP2040 datasheet, GPIO function table; ADC on GPIO26-29", RP2040_DS, "SPI, UART, I2C and PWM function of every GPIO, ADC inputs 0 to 3 on GPIO26 to GPIO29"),
    S("arduino-pico 6.5.0 variants/sparkfun_promicrorp2040/pins_arduino.h", ARDUINO_PICO + "sparkfun_promicrorp2040/pins_arduino.h", "default Serial1, Serial2, SPI and Wire pins, LED and NeoPixel pin"),
    S("SparkFun_ProMicro-RP2040.brd (Eagle PCB file)", SF + "blob/main/Hardware/SparkFun_ProMicro-RP2040.brd", "which GPIO each header pad is wired to (net names)")], p_caps)
add_board_entry("sparkfun-pro-micro-rp2040", {"chip": "rp2040", "map": p_map})


# ============================================================================ Pimoroni Tiny 2350
T_LEFT = ["VBUS", "GND_1", "3V3", "GP29", "GP28", "GP27", "GP26", "GND_2"]
T_RIGHT = [f"GP{i}" for i in range(8)]
T_AN = {"GP29": "A3", "GP28": "A2", "GP27": "A1", "GP26": "A0"}
T_ROLE = {"GP0": "Arduino's default Serial1 TX.", "GP1": "Arduino's default Serial1 RX.", "GP4": "Arduino's default SPI MISO and Serial2 TX.",
          "GP5": "Arduino's default SPI chip select and Serial2 RX.", "GP6": "Arduino's default SPI clock; also the second I2C bus (Wire1) data line.",
          "GP7": "Arduino's default SPI MOSI; also the second I2C bus (Wire1) clock line.",
          "GP26": "Arduino's default SPI1 clock.", "GP27": "Arduino's default SPI1 MOSI.", "GP28": "Arduino's default SPI1 MISO.", "GP29": "Arduino's default SPI1 chip select."}
t_pins, t_caps, t_xy, t_map = [], {}, [], {}
for rows, x in ((T_LEFT, -8.1), (T_RIGHT, 8.1)):
    for n, pid in enumerate(rows):
        t = [f"pin {pid}"]
        y = round(8.4 - 2.54 * n, 3)
        t_xy.append((pid, x, y))
        if pid.startswith("GP"):
            g = int(pid[2:])
            t_map[pid] = str(g)
            an = T_AN.get(pid)
            txt = (f"Pad {an} " if an else f"Pad {g} ") + rp_text(g, rp2350=True) + (" " + T_ROLE[pid] if pid in T_ROLE else "") + " " + LOGIC
            t_pins.append(pin(pid, f"{an} (GP{g})" if an else f"GP{g}", "analog" if an else "gpio", txt, t))
            t_caps[pid] = (" ".join(rp_caps(g, rp2350=True)), T_ROLE.get(pid, "") + (" Analog input " + an + "." if an else ""), [0, 1, 2])
        elif pid == "VBUS":
            t_pins.append(pin(pid, "VBUS", "power", "The 5 V from the USB-C port when connected. The board takes 3 V to 5.5 V in (pinout diagram), so this pad can also be used to power it.", t, accepts=[3.0, 5.5]))
        elif pid == "3V3":
            t_pins.append(pin(pid, "3V3", "power", "The 3.3 V rail of the board (pinout diagram power table).", t, volts=3.3))
        else:
            t_pins.append(pin(pid, "GND", "gnd", "Ground.", t))
t_build = board_build("Pimoroni Tiny 2350.", 18.0, 21.3, [], t_xy,
                      box("usb_c", 8.5, 3.2, 2.6, 0, 9.05, "steel", 0.5, "usb") + box("rp2350", 7.0, 7.0, 1.0, 0, -2.5, "ic", 0.1, "mcu")
                      + box("reset_button", 3.0, 3.0, 1.6, -3.3, 0.5, "steel", 0.2, "reset") + box("boot_button", 3.0, 3.0, 1.6, 3.3, 0.5, "steel", 0.2, "boot")
                      + box("qwst", 5.0, 3.5, 2.5, 0, -8.6, "white", 0.2, "qwst") + box("rgb_led", 2.0, 2.0, 0.8, 0, 3.0, "white", 0.1, "rgb"),
                      "TINY 2350", (0.0, -5.6), "y", "pcb", 1.0, male=False)
t_data = dict(
    name="Pimoroni Tiny 2350", category="board",
    summary="A postage-stamp RP2350A board with USB-C, 4 MB of flash, an RGB LED, two buttons and a Qw/ST connector, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "PWM", "Qw/ST"], logic_v=3.3, max_input_v=3.3, camera=[0, 10, 35],
    specs=[["Microcontroller", "RP2350A (pinout diagram)"],
           ["Flash", "4 MB (pinout diagram and product page)"],
           ["Pins", "16 pins, 12 of them GPIO (pinout diagram)"],
           ["Power in", "3 V to 5.5 V (pinout diagram)"],
           ["On board", "RGB LED on GP18, GP19, GP20 (active low), reset button, user/boot button on GP23 (active low), Qw/ST connector on GP12 and GP13 (pinout diagram)"],
           ["Board", "18.0 x 21.3 mm (pinout diagram)"]],
    parts=[part("mcu", "RP2350A microcontroller", "The main processor, with two Arm Cortex-M33 (or Hazard3) cores."),
           part("usb", "USB-C", "Power, programming and the USB serial port."),
           part("reset", "Reset button", "Restarts the RP2350 (active low)."),
           part("boot", "Boot / user button", "Connected to GP23 (active low), readable as a user button (pinout diagram: BOOT / USER)."),
           part("qwst", "Qw/ST connector", "A 4-pin JST-SH connector (Qwiic and STEMMA QT compatible) on I2C0: SDA is GP12 and SCL is GP13. These two GPIOs are not on the header pads."),
           part("rgb", "RGB LED", "A red, green and blue LED on GP18, GP19 and GP20; each is switched on by pulling its GPIO low.")],
    gotchas=["It is a 3.3 V board. A 5 V signal on any GPIO can damage the RP2350: use a level shifter for 5 V devices.",
             "The RGB LED is active low: setting GP18, GP19 or GP20 low lights it. LED_BUILTIN is GP19 (the green LED) in the Arduino core.",
             "Only 12 GPIO are on the pads: GP0 to GP7 and GP26 to GP29. GP12 and GP13 are taken by the Qw/ST connector.",
             "The pad names are Pimoroni's; the analog pads are A0 to A3 on GP26 to GP29."],
    model_notes=("Exact: the board size 18.0 x 21.3 mm and the 16-pin layout (two rows of 8, 2.54 mm pitch) are from Pimoroni's pinout diagram. The pad positions along the board are read from that "
                 "picture to about 0.5 mm, the same way as for the Tiny 2040 on this site. Approximate: the USB-C port, the RP2350, the buttons, the Qw/ST connector and the RGB LED are simple boxes placed by eye."),
    sources=[S("Pimoroni Tiny 2350 pinout diagram (PDF)", "https://cdn.shopify.com/s/files/1/0174/1800/files/tiny2350_pinout_diagram.pdf?v=1723124465",
               "pad names and GPIO numbers, functions per pad, 16 pins (12 GPIO), 4 MB flash, USB-C, input 3 V to 5.5 V, 18.0 x 21.3 mm, RGB LED GP18-GP20, boot button GP23, Qw/ST connector"),
             S("Pimoroni Tiny 2350 product page", "https://shop.pimoroni.com/en-us/products/tiny-2350", "product name, 4 MB flash, RP2350, USB-C"),
             S("Pimoroni Tiny 2350 schematic (PDF)", "https://cdn-shop.adafruit.com/product-files/6248/Pimoroni_Tiny_2350_Schematic.pdf", "4 MB W25Q32 flash chip, USB-C connector")],
    code=dict(title="Scan I2C on the Qw/ST connector", fqbn="rp2040:rp2040:pimoroni_tiny2350", libraries=[]))
emit("pimoroni-tiny-2350", t_build, t_data | dict(pins=t_pins), "i2c_scan", SCAN)
write_caps("pimoroni-tiny-2350", [
    S("Raspberry Pi RP2350 datasheet, Table 3 GPIO bank 0 functions (Introduction, PDF pages 18-20); ADC on GPIO26-29", RP2350_DS, "SPI, UART (including the alternate UART function on every GPIO), I2C and PWM function of every GPIO; ADC inputs on GPIO26 to GPIO29"),
    S("arduino-pico 6.5.0 variants/pimoroni_tiny2350/pins_arduino.h", ARDUINO_PICO + "pimoroni_tiny2350/pins_arduino.h", "default Serial1, Serial2, SPI0, SPI1 (GP26 to GP29), Wire (GP12, GP13) and Wire1 (GP6, GP7) pins, LED pin"),
    S("Pimoroni Tiny 2350 pinout diagram (PDF)", "https://cdn.shopify.com/s/files/1/0174/1800/files/tiny2350_pinout_diagram.pdf?v=1723124465", "header pad names and GPIO numbers; function labels per pad")], t_caps)
add_board_entry("pimoroni-tiny-2350", {"chip": "rp2350", "map": t_map})


UNO_SKETCH = """
// Blink the on-board LED on pin 13 and scan the I2C bus on A4 (SDA) and A5 (SCL), which are also the Qwiic connector.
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

# ============================================================================ SparkFun RedBoard Qwiic
import json
from boards15_lib import COMP
RB_GUIDE = "https://learn.sparkfun.com/tutorials/redboard-qwiic-hookup-guide/all"
RB_PROD = "https://www.sparkfun.com/products/15123"
RB_ZIP = "https://cdn.sparkfun.com/assets/e/a/2/1/6/RedBoard-Qwiic.zip"
R_TOP = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12", "D13", "GND_3", "AREF", "SDA", "SCL"]
R_BOT = ["NC", "IOREF", "RESET", "3V3", "5V", "GND_1", "GND_2", "VIN", "A0", "A1", "A2", "A3", "A4", "A5"]
R_X_TOP = [round(29.21 - 2.54 * k, 3) for k in range(8)] + [round(7.366 - 2.54 * k, 3) for k in range(10)]   # JP11 pads 1-8, JP2 pads 10-1
R_X_BOT = [round(-6.35 + 2.54 * k, 3) for k in range(8)] + [round(16.51 + 2.54 * k, 3) for k in range(6)]     # JP10 pads 8-1, JP13 pads 1-6
R_PORT = {**{f"D{i}": f"PD{i}" for i in range(8)}, **{f"D{8 + i}": f"PB{i}" for i in range(6)}, **{f"A{i}": f"PC{i}" for i in range(6)}, "SDA": "PC4", "SCL": "PC5"}
uno = json.loads((COMP / "arduino-uno-r3" / "pincaps.json").read_text(encoding="utf-8"))
CAPTXT = {"adc": "analog input (10-bit ADC)", "pwm": "8-bit PWM output (analogWrite)", "interrupt": "external interrupt pin", "uart_rx": "serial RX, tied to the CH340C USB-serial chip",
          "uart_tx": "serial TX, tied to the CH340C USB-serial chip", "spi_sck": "SPI clock (SCK)", "spi_mosi": "SPI data out (MOSI)", "spi_miso": "SPI data in (MISO)",
          "spi_cs": "SPI chip select (SS)", "i2c_sda": "I2C data (SDA, Wire)", "i2c_scl": "I2C clock (SCL, Wire)", "led": "drives the on-board LED"}
r_pins, r_caps, r_xy = [], {}, []
for rows, xs, y in ((R_TOP, R_X_TOP, 24.13), (R_BOT, R_X_BOT, -24.13)):
    for pid, x in zip(rows, xs):
        t = [f"pin {pid}"]
        r_xy.append((pid, x, y))
        if pid in R_PORT:
            cs = uno["pins"][pid]["caps"]
            what = "; ".join(CAPTXT[c] for c in cs if c in CAPTXT)
            kind = "analog" if pid.startswith("A") and pid[1:].isdigit() else "gpio"
            head = (f"Analog input {pid}" if kind == "analog" else (f"Digital pin {pid[1:]}" if pid[1:].isdigit() else pid)) + f", ATmega328P {R_PORT[pid]}."
            txt = head + (" " + what[0].upper() + what[1:] + "." if what else "") + " Logic level follows the I/O jumper: 5 V as shipped, 3.3 V if you move the jumper (hookup guide)."
            if pid in ("SDA", "SCL"):
                txt += " The same signal as " + ("A4" if pid == "SDA" else "A5") + ", and it feeds the Qwiic connector through the A4/A5 jumpers."
            if pid == "A4" or pid == "A5":
                txt += " The Qwiic connector is tied to this pin: to read analog values here, cut the A4/A5 jumper on the back (hookup guide)."
            if pid == "D13":
                txt += " The status LED with its series resistor is on this pin, so it is hard to use as an input (hookup guide)."
            if pid in ("D0", "D1"):
                txt += " A device wired here can block uploads (hookup guide)."
            r_pins.append(pin(pid, pid, kind, txt, t))
            ent = dict(uno["pins"][pid])
            ent["src"] = [0, 1, 2]
            r_caps[pid] = (" ".join(ent["caps"]), ent.get("note", ""), [0, 1, 2])
        elif pid == "AREF":
            r_pins.append(pin(pid, "AREF", "analog", "Analog reference input: gives the analog inputs a different top voltage, for more resolution at low voltages (hookup guide). Do not drive it above the board's logic voltage.", t))
        elif pid == "NC":
            r_pins.append(pin(pid, "NC", "nc", "Not connected (no net in SparkFun's Eagle file).", t))
        elif pid == "IOREF":
            r_pins.append(pin(pid, "IOREF", "power", "The shield-compatible IOREF position. In SparkFun's Eagle file this pad is tied to the 5 V net.", t, volts=5.0))
        elif pid == "RESET":
            r_pins.append(pin(pid, "RESET", "ctl", "Tied to the reset pin of the microcontroller and the reset button: pull it low or short it to GND to reset the board (hookup guide).", t))
        elif pid == "3V3":
            r_pins.append(pin(pid, "3V3", "power", "A 3.3 V supply from the on-board AP2112 regulator. Maximum current draw is 600 mA (hookup guide). Do not feed power into it.", t, volts=3.3))
        elif pid == "5V":
            r_pins.append(pin(pid, "5V", "power", "A regulated 5 V from the on-board regulator, or USB 5 V. Supplying voltage into this pin bypasses the regulator and can damage the board (hookup guide).", t, volts=5.0))
        elif pid.startswith("GND"):
            r_pins.append(pin(pid, "GND", "gnd", "Ground.", t))
        elif pid == "VIN":
            r_pins.append(pin(pid, "VIN", "power", "The input voltage to the board, directly tied to the barrel jack. Recommended 7 V to 12 V (the board can run on 6 V to 20 V); about 5 V when only USB powers the board (hookup guide).", t, accepts=[7.0, 12.0]))
r_holes = [(31.75, 8.89), (31.75, -19.05), (-19.05, 24.13), (-20.32, -24.13)]
r_build = board_build("SparkFun RedBoard Qwiic.", 68.58, 53.34, r_holes, r_xy,
                      box("usb_micro", 8.0, 7.5, 2.8, -31.4, 12.67, "steel", 0.2, "usb") + box("dc_jack", 13.5, 9.0, 11.0, -28.0, -18.0, "plastic", 0.4, "jack")
                      + box("atmega328p", 7.0, 7.0, 1.0, 7.62, -6.35, "ic", 0.05, "mcu") + box("ch340c", 5.0, 9.0, 1.6, -23.1, 12.7, "ic", 0.05, "usbchip")
                      + box("qwiic", 5.0, 6.0, 3.0, 31.0, -10.16, "white", 0.2, "qwiic") + box("reset_btn", 6.0, 4.0, 3.5, -29.2, 22.86, "steel", 0.2, "reset"),
                      "REDBOARD QWIIC", (10.0, 10.0), "x", "pcb", 3.3, male=False)
r_data = dict(
    name="SparkFun RedBoard Qwiic", category="board",
    summary="An Arduino Uno-compatible board with an ATmega328, a CH340C USB-serial chip, a Qwiic I2C connector and a jumper that sets the I/O level to 5 V or 3.3 V.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "PWM", "Qwiic"], logic_v=5.0, max_input_v=5.0, camera=[0, -10, 120],
    specs=[["Microcontroller", "ATmega328 with the Optiboot (Uno) bootloader, 16 MHz, 32 KB flash (product page)"],
           ["I/O level", "5 V as shipped; a solder jumper selects 3.3 V (hookup guide)"],
           ["Power", "micro-USB, or the barrel jack / VIN: recommended 7 V to 12 V, can run on 6 V to 20 V (hookup guide)"],
           ["3.3 V supply", "AP2112 regulator, up to 600 mA (hookup guide)"],
           ["Pin current", "At most 40 mA per I/O pin (hookup guide)"],
           ["I/O", "20 digital I/O (6 PWM, 6 analog inputs) (hookup guide)"],
           ["Board", "68.58 x 53.34 mm, Arduino Uno R3 shield headers (Eagle file)"]],
    parts=[part("mcu", "ATmega328P microcontroller", "The main processor, the same as the Arduino Uno's. Runs your sketch at 16 MHz."),
           part("usbchip", "CH340C USB-serial chip", "Connects the USB port to the ATmega328 serial pins (D0 and D1) for programming and Serial. Needs a CH340 driver on some computers."),
           part("usb", "Micro-USB", "Power and programming."),
           part("jack", "DC power jack", "Barrel jack, centre positive, 5.5 mm outer and 2.1 mm inner diameter, for a 7 V to 15 V supply (hookup guide)."),
           part("qwiic", "Qwiic connector", "A 4-pin 1 mm JST connector wired to the I2C pins A4 and A5 through level converters that keep the Qwiic bus at 3.3 V."),
           part("reset", "Reset button", "Resets the microcontroller.")],
    gotchas=["The I/O level is a solder jumper: 5 V as shipped, 3.3 V if you cut it and bridge the 3.3 V pad. Check it before wiring a 3.3 V-only sensor or shield.",
             "The Qwiic connector is wired to A4 and A5 through the A4/A5 jumpers on the back. To use A4 or A5 as analog inputs, cut those jumpers, or the level-converter pull-ups skew the readings.",
             "D13 has the status LED and its resistor, so it reads wrong as an input unless you use an external pull-down.",
             "To program through the ISP header, set the I/O jumper to 5 V, otherwise you can damage the pins or the chip (hookup guide).",
             "The USB chip is a CH340C, not the Uno's ATmega16U2: you may need the CH340 driver."],
    model_notes=("Exact: the board bounding box 68.58 x 53.34 mm, the four 3.3 mm holes, the header pad positions (JP2, JP10, JP11, JP13: the standard Uno R3 layout) and the positions of the ATmega328P, "
                 "CH340C, micro-USB, DC jack, Qwiic connector and reset button: from SparkFun's Eagle file RedBoard-Qwiic.brd. Pin names from the net names in that file. "
                 "Approximate: box heights and sizes; the outline is drawn as a plain rectangle."),
    sources=[S("SparkFun RedBoard Qwiic hookup guide", RB_GUIDE, "power pins and ranges (VIN 7-12 V, AP2112 600 mA), I/O jumper 5 V / 3.3 V, Qwiic and A4/A5 jumpers, pin functions (PWM 3 5 6 9 10 11), 40 mA per pin"),
             S("SparkFun RedBoard Qwiic product page (DEV-15123)", RB_PROD, "ATmega328 with Optiboot, CH340C, 32k flash, 16 MHz"),
             S("SparkFun RedBoard Qwiic Eagle files (RedBoard-Qwiic.brd)", RB_ZIP, "outline, holes, header pad positions and net names, part positions")],
    code=dict(title="Blink the built-in LED and scan I2C", fqbn="arduino:avr:uno", libraries=[]))
emit("sparkfun-redboard-qwiic", r_build, r_data | dict(pins=r_pins), "blink_scan", UNO_SKETCH)
write_caps("sparkfun-redboard-qwiic", [
    S("ATmega328P datasheet (Microchip Atmel-7810D-AVR-01/15), alternate port functions (PDF pages 63-70) and ADC pins (PDF page 220)", "https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-7810-Automotive-Microcontrollers-ATmega328P_Datasheet.pdf", "alternate functions of PB, PC and PD pins (SPI, I2C, UART, PWM, interrupts, ADC)"),
    S("ArduinoCore-avr 1.8.6 variants/standard/pins_arduino.h", "https://github.com/arduino/ArduinoCore-avr/blob/1.8.6/variants/standard/pins_arduino.h", "which port pin each Arduino number uses, default SPI, I2C and LED pins (the RedBoard Qwiic is selected as an Arduino Uno)"),
    S("SparkFun RedBoard Qwiic hookup guide", RB_GUIDE, "PWM pins 3, 5, 6, 9, 10, 11; interrupt pins 2 and 3; serial on 0 and 1; SPI on 10 to 13; I2C on A4 and A5")], r_caps)
add_board_entry("sparkfun-redboard-qwiic", {"chip": "atmega328p", "variant": "avr-standard", "aliases_ok": True})
print("batch_official_5: sparkfun-pro-micro-rp2040, pimoroni-tiny-2350, sparkfun-redboard-qwiic written")
