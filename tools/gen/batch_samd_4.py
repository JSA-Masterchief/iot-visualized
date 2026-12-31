"""Batch: Seeed Studio XIAO SAMD21 (round 15, group boards15).

Sources read for every pin (downloaded to scratchpad/agents/boards15/xiao/):
  * Seeed wiki "Seeed Studio XIAO SAMD21" (wiki.seeedstudio.com/Seeeduino-XIAO/): specification table and pin map (XIAO pin, SAMD21 port pin, function)
  * Seeed's KiCad footprint XIAO-SAMD21-SMD (github.com/Seeed-Studio/OSHW-XIAO-Series): the 14 edge pads at 2.54 mm pitch, 16.2 mm apart (pad 1 = D0 at the top left, pad 14 = 5V at the top right)
  * Seeeduino core (Seeed SAMD Boards 1.8.6) variants/XIAO_m0/variant.cpp + variant.h: ADC channel, PWM, external interrupt, default Wire / SPI / Serial1 pins, DAC0
  * the SAM D21 datasheet (already the source of data/chips/samd21.json)

    python tools/gen/batch_samd_4.py      (from the repo root; writes components/<id>/, pincaps.json and boards.json entries)
"""
from pathlib import Path

from common import S, pin, part, emit
from boards15_lib import board_build, box, write_caps, add_board_entry, parse_samd, parse_defs

VAR = Path("C:/Users/Admin/AppData/Local/Arduino15/packages/Seeeduino/hardware/samd/1.8.6/variants/XIAO_m0")
CORE = "https://github.com/Seeed-Studio/ArduinoCore-samd/blob/v1.8.6/variants/XIAO_m0/"
WIKI = "https://wiki.seeedstudio.com/Seeeduino-XIAO/"
FP = "https://github.com/Seeed-Studio/OSHW-XIAO-Series/blob/main/Seeed%20Studio%20XIAO%20Series%20Library/XIAO-SAMD21-SMD.kicad_mod"
DS = ("https://ww1.microchip.com/downloads/aemDocuments/documents/MCU32/ProductDocuments/DataSheets/"
      "SAM-D21-DA1-Family-Data-Sheet-DS40001882.pdf")
LOGIC = "3.3 V logic, not 5 V tolerant."
V = parse_samd(VAR / "variant.cpp")
D = parse_defs(VAR / "variant.h")
# wiki pin map: D number -> (port pin, function text)
WIKI_MAP = {0: ("PA02", "A0 / DAC output, ADC AIN0; no hardware PWM"), 1: ("PA04", "A1, ADC AIN4"), 2: ("PA10", "A2, ADC AIN18"), 3: ("PA11", "A3, ADC AIN19"),
            4: ("PA08", "A4 / SDA, ADC AIN16, I2C data"), 5: ("PA09", "A5 / SCL, ADC AIN17, I2C clock"), 6: ("PB08", "A6 / TX, ADC AIN2, UART transmit"),
            7: ("PB09", "A7 / RX, ADC AIN3, UART receive"), 8: ("PA07", "A8 / SCK, ADC AIN7, SPI clock"), 9: ("PA05", "A9 / MISO, ADC AIN5, SPI data input"),
            10: ("PA06", "A10 / MOSI, ADC AIN6, SPI data output")}
for n, (port, _) in WIKI_MAP.items():
    assert V[n]["port"] == port, (n, V[n]["port"], port)        # the core's variant agrees with the wiki
LEFT = [f"D{i}" for i in range(7)]
RIGHT = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
CAP = {"PIN_WIRE_SDA": ("i2c_sda", "the default I2C data line (Wire SDA)"), "PIN_WIRE_SCL": ("i2c_scl", "the default I2C clock line (Wire SCL)"),
       "PIN_SPI_SCK": ("spi_sck", "the default SPI clock (SCK)"), "PIN_SPI_MISO": ("spi_miso", "the default SPI data in (MISO)"),
       "PIN_SPI_MOSI": ("spi_mosi", "the default SPI data out (MOSI)"), "PIN_SERIAL1_TX": ("uart_tx", "the transmit pin of Serial1 (TX)"),
       "PIN_SERIAL1_RX": ("uart_rx", "the receive pin of Serial1 (RX)")}
roles = {D[k]: v for k, v in CAP.items()}
pins, caps, xy, gmap = [], {}, [], {}
for side, ids, x in (("L", LEFT, -8.08), ("R", RIGHT, 8.08)):
    for i, pid in enumerate(ids):
        y = round(7.62 - 2.54 * i, 3)
        xy.append((pid, x, y))
        t = [f"pin {pid}"]
        if pid.startswith("D"):
            n = int(pid[1:])
            port, func = WIKI_MAP[n]
            info = V[n]
            gmap[pid] = port
            cs, notes = ["adc"], []
            bits = [f"Digital pin {n} (Seeed wiki pin map), SAMD21 {port}. {func}.", f"ADC input AIN[{info['adc']}] (variant.cpp)."]
            if D.get("PIN_DAC0") == n:
                cs.append("dac"); notes.append("The DAC output (DAC0): the only true analog output of the SAMD21.")
            if info["pwm"]:
                cs.append("pwm"); bits.append(f"PWM output (PWM{info['pwm'][0]}_CH{info['pwm'][1]} in variant.cpp).")
            elif n != 0:
                bits.append("No PWM in variant.cpp.")
            if info["ext"] is not None:
                cs.append("interrupt"); bits.append(f"External interrupt line {info['ext']} (variant.cpp).")
            if n in roles:
                cs.append(roles[n][0]); notes.append(f"Default role: {roles[n][1]}.")
                bits.append(f"It is {roles[n][1]} (variant.h).")
            pins.append(pin(pid, pid, "analog" if n <= 3 or n in (4, 5, 6, 7, 8, 9, 10) else "gpio", " ".join(bits) + " " + LOGIC, t))
            caps[pid] = (" ".join(cs), " ".join(notes), [0, 1, 2])
        elif pid == "5V":
            pins.append(pin(pid, "5V", "power", "USB 5 V power input/output (Seeed wiki pin map: 5V is VBUS). The built-in DC-DC converter turns 5 V into 3.3 V, so a 5 V supply on this pin powers the board; it is not a battery input.", t, volts=5.0))
        elif pid == "3V3":
            pins.append(pin(pid, "3V3", "power", "3.3 V power output (Seeed wiki pin map: 3V3_OUT). Do not feed power into this pin.", t, volts=3.3))
        else:
            pins.append(pin(pid, "GND", "gnd", "Ground.", t))
build = board_build("Seeed Studio XIAO SAMD21.", 17.8, 21.0, [], xy,
                    box("usb_c", 9.0, 3.2, 3.0, 0, 9.65, "steel", 0.5, "usb") + box("samd21", 7.0, 7.0, 0.9, 0, 0.6, "ic", 0.05, "mcu")
                    + box("shield", 11.0, 9.0, 1.0, 0, -6.5, "steel", 0.1, "shield"), "XIAO SAMD21", (0.0, -9.5), "y", "pcb", 1.0, male=False)
data = dict(
    name="Seeed Studio XIAO SAMD21", category="board",
    summary="A thumb-sized board with a SAMD21 microcontroller, USB-C and 11 GPIO pins on two rows of 7 edge pads, at 3.3 V logic.",
    interfaces=["USB", "UART", "I2C", "SPI", "ADC", "DAC", "PWM"], logic_v=3.3, max_input_v=3.3, camera=[0, 10, 35],
    specs=[["Microcontroller", "Microchip SAMD21G18, Arm Cortex-M0+ at up to 48 MHz (Seeed wiki)"],
           ["Memory", "256 KB flash and 32 KB SRAM (Seeed wiki)"],
           ["Interfaces", "11 digital pins, 11 analog pins (the pad names A0 to A10), 1 DAC, 1 I2C, 1 UART, 1 SPI (Seeed wiki)"],
           ["Power in", "USB-C 5 V, or 5 V on the 5V pad; no battery input or charger (Seeed wiki)"],
           ["On board", "User LED, power LED and TX / RX status LEDs (Seeed wiki)"],
           ["Board", "21 x 17.8 mm (Seeed wiki)"]],
    parts=[part("mcu", "SAMD21G18 microcontroller", "The main processor, an Arm Cortex-M0+ at up to 48 MHz. Every pad goes to it."),
           part("usb", "USB-C", "Power, programming and the USB serial port; the chip has USB built in."),
           part("shield", "Shield can", "A metal cover over the chip area; the wiki says not to lift it.")],
    gotchas=["It is a 3.3 V board. A voltage above 3.3 V on a GPIO pad may damage the chip (Seeed wiki caution).",
             "D0 is the only analog output (the DAC) and has no hardware PWM; D4 and D5 are the default I2C pins, D6 and D7 the UART and D8 to D10 the SPI (Seeed wiki).",
             "The 5V pad is a USB 5 V input / output, not a battery input: the board has no charger or battery protection (Seeed wiki).",
             "The wiki also lists D11 to D13 for the TX / RX / user LEDs: they are not on the header pads.",
             "The XIAO SAMD21 Plus is a different board with extra back pads; this entry is the plain XIAO SAMD21."],
    model_notes=("Exact: the 14 edge pads (2.54 mm pitch, 16.2 mm apart) are from Seeed's KiCad footprint XIAO-SAMD21-SMD; the board is 21 x 17.8 mm (wiki). Pad names from the wiki pin map and the footprint order "
                 "(pad 1 = D0 top left, pad 14 = 5V top right). Approximate: the chip, the shield can and the USB-C port are simple boxes placed by eye."),
    sources=[S("Seeed Studio XIAO SAMD21 wiki", WIKI, "specification (SAMD21G18, 48 MHz, 256 KB flash, 32 KB SRAM, 21 x 17.8 mm), pin map: XIAO pin, SAMD21 port pin and function, power notes and caution"),
             S("Seeed OSHW XIAO footprint XIAO-SAMD21-SMD (KiCad)", FP, "edge pad positions and pad numbers"),
             S("Seeeduino core 1.8.6 variants/XIAO_m0/variant.cpp", CORE + "variant.cpp", "ADC channel, PWM channel and external interrupt of every pin")],
    code=dict(title="Blink the user LED and scan I2C", fqbn="Seeeduino:samd:seeed_XIAO_m0", libraries=[]))
SKETCH = """
// Blink the user LED (LED_BUILTIN) and scan the I2C bus on D4 (SDA) and D5 (SCL), printing each address that answers.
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
emit("seeed-xiao-samd21", build, data | dict(pins=pins), "samd_blink_scan", SKETCH)
write_caps("seeed-xiao-samd21", [
    S("Seeeduino core 1.8.6 variants/XIAO_m0/variant.cpp", CORE + "variant.cpp", "per-pin ADC channel, PWM channel and external interrupt line"),
    S("Seeeduino core 1.8.6 variants/XIAO_m0/variant.h", CORE + "variant.h", "default Wire SDA/SCL, SPI and Serial1 pin numbers, and DAC0"),
    S("Seeed Studio XIAO SAMD21 wiki", WIKI, "pin map: SAMD21 port pin and function of every pad"),
    S("SAM D21 / DA1 family data sheet (DS40001882)", DS, "PORT function multiplexing: ADC, DAC, PWM (TCC / TC) and external interrupt of each PAxx / PBxx pin")], caps)
add_board_entry("seeed-xiao-samd21", {"chip": "samd21", "map": gmap})
print("batch_samd_4: seeed-xiao-samd21 written")
