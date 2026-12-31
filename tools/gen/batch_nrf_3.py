"""Batch: Seeed Studio XIAO nRF52840 (round 15, group boards15).

Sources read for every pin (downloaded to scratchpad/agents/boards15/xiao/):
  * Seeed wiki "Seeed Studio XIAO nRF52840" (wiki.seeedstudio.com/XIAO_BLE/): specification comparison and pin map (XIAO pin, nRF52840 port pin, function)
  * Seeed's KiCad footprint XIAO-nRF52840-SMD (github.com/Seeed-Studio/OSHW-XIAO-Series): the 14 edge pads (pad 1 = D0 at the top left, pad 14 = 5V at the top right)
  * Seeed nRF52 core 1.1.13 variants/Seeed_XIAO_nRF52840/variant.cpp + variant.h: Dn to port pin table (checked against the wiki), default Wire / SPI / Serial1 pins
  * the nRF52840 product specification (already the source of data/chips/nrf52840.json)

    python tools/gen/batch_nrf_3.py      (from the repo root; writes components/<id>/, pincaps.json and boards.json entries)
"""
import re
from pathlib import Path

from common import S, pin, part, emit
from boards15_lib import board_build, box, write_caps, add_board_entry, parse_defs

VAR = Path("C:/Users/Admin/AppData/Local/Arduino15/packages/Seeeduino/hardware/nrf52/1.1.13/variants/Seeed_XIAO_nRF52840")
CORE = "https://github.com/Seeed-Studio/Adafruit_nRF52_Arduino/blob/1.1.13/variants/Seeed_XIAO_nRF52840/"
WIKI = "https://wiki.seeedstudio.com/XIAO_BLE/"
FP = "https://github.com/Seeed-Studio/OSHW-XIAO-Series/blob/main/Seeed%20Studio%20XIAO%20Series%20Library/XIAO-nRF52840-SMD.kicad_mod"
NRF_PS = "https://content.arduino.cc/assets/Nano_BLE_MCU-nRF52840_PS_v1.1.pdf"
LOGIC = "3.3 V logic, not 5 V tolerant."
D = parse_defs(VAR / "variant.h")
# wiki pin map: D number -> (port pin, function from the wiki, ADC input or None)
WIKI_MAP = {0: ("P0.02", "analog input, AIN0", 0), 1: ("P0.03", "analog input, AIN1", 1), 2: ("P0.28", "analog input, AIN4", 4), 3: ("P0.29", "analog input, AIN5", 5),
            4: ("P0.04", "analog input AIN2 and the I2C data line (SDA)", 2), 5: ("P0.05", "analog input AIN3 and the I2C clock line (SCL)", 3),
            6: ("P1.11", "UART transmit (TX)", None), 7: ("P1.12", "UART receive (RX)", None), 8: ("P1.13", "SPI clock (SCK)", None),
            9: ("P1.14", "SPI data in (MISO)", None), 10: ("P1.15", "SPI data out (MOSI)", None)}
# the core's table (port pin number = 32 * port + pin) must agree with the wiki
_txt = (VAR / "variant.cpp").read_text(encoding="utf-8", errors="replace")
_map = [int(x) for x in re.findall(r"^\s*(\d+),\s*//\s*D\d+", _txt, re.M)]
for n, (port, _, _a) in WIKI_MAP.items():
    p, q = port[1:].split(".")
    assert _map[n] == (int(p) * 32 + int(q)) if int(p) == 0 else _map[n] == 32 + int(q), (n, _map[n], port)
LEFT = [f"D{i}" for i in range(7)]
RIGHT = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
CAPS = {4: ("i2c_sda", "Arduino's default I2C data (Wire SDA)."), 5: ("i2c_scl", "Arduino's default I2C clock (Wire SCL)."), 6: ("uart_tx", "Arduino's default Serial1 TX."),
        7: ("uart_rx", "Arduino's default Serial1 RX."), 8: ("spi_sck", "Arduino's default SPI clock (SCK)."), 9: ("spi_miso", "Arduino's default SPI MISO."),
        10: ("spi_mosi", "Arduino's default SPI MOSI.")}
assert (D["PIN_WIRE_SDA"], D["PIN_WIRE_SCL"], D["PIN_SERIAL1_TX"], D["PIN_SERIAL1_RX"], D["PIN_SPI_SCK"], D["PIN_SPI_MISO"], D["PIN_SPI_MOSI"]) == (4, 5, 6, 7, 8, 9, 10)
pins, caps, xy, gmap = [], {}, [], {}
for ids, x in ((LEFT, -8.08), (RIGHT, 8.08)):
    for i, pid in enumerate(ids):
        y = round(7.62 - 2.54 * i, 3)
        xy.append((pid, x, y))
        t = [f"pin {pid}"]
        if pid.startswith("D"):
            n = int(pid[1:])
            port, func, ain = WIKI_MAP[n]
            gmap[pid] = port
            cs = ["pwm"]
            if ain is not None:
                cs.append("adc")
            note = ""
            if n in CAPS:
                cs.append(CAPS[n][0]); note = CAPS[n][1]
            txt = f"Digital pin {n} (Seeed wiki pin map), nRF52840 {port}: {func}. The wiki counts it among the 11 PWM pins. {LOGIC}"
            pins.append(pin(pid, pid, "analog" if ain is not None else "gpio", txt, t))
            caps[pid] = (" ".join(cs), note, [0, 1, 2])
        elif pid == "5V":
            pins.append(pin(pid, "5V", "power", "USB 5 V power input / output (Seeed wiki pin map: 5V is VBUS).", t, volts=5.0))
        elif pid == "3V3":
            pins.append(pin(pid, "3V3", "power", "3.3 V power output (Seeed wiki pin map: 3V3_OUT). Do not feed power into this pin.", t, volts=3.3))
        else:
            pins.append(pin(pid, "GND", "gnd", "Ground.", t))
build = board_build("Seeed Studio XIAO nRF52840.", 17.8, 21.0, [], xy,
                    box("usb_c", 9.0, 3.2, 3.0, 0, 9.65, "steel", 0.5, "usb") + box("nrf52840", 7.0, 7.0, 0.9, 0, 0.6, "ic", 0.05, "mcu")
                    + box("reset_btn", 3.0, 2.0, 1.0, -4.3, -8.9, "steel", 0.1, "reset") + box("rgb_led", 1.6, 1.6, 0.6, 4.3, -8.9, "white", 0.1, "rgb"),
                    "XIAO NRF52840", (0.0, -4.5), "y", "pcb", 1.0, male=False)
data = dict(
    name="Seeed Studio XIAO nRF52840", category="board",
    summary="A thumb-sized board with a Nordic nRF52840 Bluetooth Low Energy microcontroller, USB-C, a battery charger and an RGB LED, at 3.3 V logic.",
    interfaces=["Bluetooth", "USB", "UART", "I2C", "SPI", "ADC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, 10, 35],
    specs=[["Processor", "Nordic nRF52840, Arm Cortex-M4 with FPU at 64 MHz (Seeed wiki)"],
           ["Wireless", "Bluetooth Low Energy 5.4, Bluetooth Mesh and NFC (Seeed wiki)"],
           ["Memory", "256 KB RAM, 1 MB flash and 2 MB onboard flash (Seeed wiki)"],
           ["Interfaces", "1 I2C, 1 UART, 1 SPI; 11 PWM and 6 analog pins (Seeed wiki)"],
           ["Battery charger", "BQ25101 charge chip for a Li-ion / LiPo battery on the back pads (Seeed wiki)"],
           ["On board", "Reset button, 3-in-one RGB LED and a charge LED (Seeed wiki)"],
           ["Board", "21 x 17.8 mm (Seeed wiki)"]],
    parts=[part("mcu", "nRF52840 microcontroller", "The main processor with the Bluetooth radio. Every pad goes to it."),
           part("usb", "USB-C", "Power, programming and the USB serial port."),
           part("reset", "Reset button", "Restarts the chip."),
           part("rgb", "RGB LED", "A 3-in-one LED on P0.26 (red), P0.30 (green) and P0.06 (blue): user-controlled, not on the header pads (Seeed wiki).")],
    gotchas=["It is a 3.3 V board. A voltage above 3.3 V on a GPIO pad can damage the chip: use a level shifter for 5 V devices.",
             "D0 to D5 are the 6 analog pins, D4 and D5 the default I2C, D6 and D7 the UART and D8 to D10 the SPI (Seeed wiki pin map).",
             "The RGB LED and the charge LED are not on the header pads; the wiki gives the LED pins as P0.26 red, P0.30 green and P0.06 blue.",
             "The NFC pins (P0.09, P0.10) and the battery pads are on the back, not on the 14 edge pads.",
             "Seeed also sells the XIAO nRF52840 Sense (with an IMU and a microphone) and the Plus versions: this entry is the plain XIAO nRF52840."],
    model_notes=("Exact: the 14 edge pads (2.54 mm pitch, 16.2 mm apart) are from Seeed's KiCad footprint XIAO-nRF52840-SMD; the board is 21 x 17.8 mm (wiki). Pad names from the wiki pin map and the footprint order "
                 "(pad 1 = D0 top left, pad 14 = 5V top right). Approximate: the chip, the USB-C port, the reset button and the RGB LED are simple boxes placed by eye."),
    sources=[S("Seeed Studio XIAO nRF52840 wiki", WIKI, "specification (nRF52840, 64 MHz, 256 KB RAM, 1 MB flash, BQ25101, 11 PWM / 6 analog pins), pin map: XIAO pin, nRF52840 port pin, function, LED pins"),
             S("Seeed OSHW XIAO footprint XIAO-nRF52840-SMD (KiCad)", FP, "edge pad positions and pad numbers"),
             S("Seeed nRF52 core 1.1.13 variants/Seeed_XIAO_nRF52840/variant.cpp", CORE + "variant.cpp", "Dn to port pin table (checked against the wiki)")],
    code=dict(title="Blink the RGB LED and scan I2C", fqbn="Seeeduino:nrf52:xiaonRF52840", libraries=[]))
SKETCH = """
// Blink the red LED (LED_BUILTIN, active low on this board) and scan the I2C bus on D4 (SDA) and D5 (SCL),
// printing each address that answers.
#include <Wire.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Wire.begin();
}

void loop() {
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
  digitalWrite(LED_BUILTIN, HIGH);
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
emit("seeed-xiao-nrf52840", build, data | dict(pins=pins), "xiao_blink_scan", SKETCH)
write_caps("seeed-xiao-nrf52840", [
    S("Seeed Studio XIAO nRF52840 wiki", WIKI, "pin map: nRF52840 port pin and function of every pad; 11 PWM and 6 analog pins"),
    S("Seeed nRF52 core 1.1.13 variants/Seeed_XIAO_nRF52840/variant.h", CORE + "variant.h", "default Wire SDA/SCL, SPI and Serial1 pin numbers (Dn)"),
    S("nRF52840 product specification v1.1 (Nordic, PDF hosted by Arduino)", NRF_PS, "SAADC analog inputs AIN0 to AIN7 on the port pins")], caps)
add_board_entry("seeed-xiao-nrf52840", {"chip": "nrf52840", "map": gmap})
print("batch_nrf_3: seeed-xiao-nrf52840 written")
