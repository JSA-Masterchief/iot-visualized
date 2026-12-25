"""Batch: Seeed Studio XIAO boards (round 11, group xiao).

Three XIAO boards, each built from sources that were downloaded and read:
- Pad positions and pad numbers: Seeed's KiCad footprints (XIAO-RP2040-SMD, XIAO-RP2350-SMD,
  XIAO-ESP32-S3-SMD) and pin names: Seeed's KiCad symbol library (Seeed_Studio_XIAO_Series.kicad_sym),
  all in github.com/Seeed-Studio/OSHW-XIAO-Series. Footprint coordinates are exact; the board is
  21 x 17.8 mm (footprint outline). The footprints are KiCad y-down, so they are flipped here to a
  top view with USB-C at the top.
- Dn to GPIO numbers: the pins_arduino.h of the core for each board (rp2040 6.5.0 and esp32 3.2.0),
  checked byte-for-byte against the upstream tags.
- Text: Seeed wiki pages and the chip datasheets listed in each entry's sources.

Chip and USB-C outlines are placed by eye and say so in model_notes.

    python tools/gen/batch_xiao_1.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

BT = 1.6
WIKI = "https://wiki.seeedstudio.com/"
KIC = "https://raw.githubusercontent.com/Seeed-Studio/OSHW-XIAO-Series/main/Seeed%20Studio%20XIAO%20Series%20Library/"
RP_VAR = "https://raw.githubusercontent.com/earlephilhower/arduino-pico/6.5.0/variants/"
ESP_VAR = "https://raw.githubusercontent.com/espressif/arduino-esp32/3.2.0/variants/"
UNO = "arduino-uno-r3"
PCB = "(0.02, 0.02, 0.025)"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def xiao_build(doc, pads, test_pads, chip_label, chip_size, chip_xy, usb_y=11.25):
    """XIAO board, top view, USB-C at the top, 14 edge pads in two columns (2.54 mm pitch) plus
    the extra pads drawn from the footprint (no pin anchors for those)."""
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0. Edge pads and board outline are exact (KiCad footprint); chip and USB-C are approximate."""',
         "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", 17.8, 21.0, BT, 0, 0, 0, kit.mat("pcb_xiao", {PCB}, 0, .5), 0.0)',
         f'kit.box("usb_c", 9.0, 2.5, 3.0, 0, {usb_y}, BT, P["steel"], 0.8)',
         f'kit.box("chip", {chip_size}, {chip_size}, 0.9, {chip_xy[0]}, {chip_xy[1]}, BT, P["ic"], 0.05)',
         f'fam.chip_text("{chip_label}", 0.9, {chip_xy[0]}, {chip_xy[1]}, BT + 0.9 + 0.01)']
    for kind, x, y, a, b in test_pads:
        if kind == "c":
            L.append(f'kit.cyl("pad", {a}, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        else:
            L.append(f'kit.box("pad", {a}, {b}, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 0.15)')
    for pid, x, y in pads:
        L.append(f'kit.cyl("pad", 0.6, 0.04, {x:.3f}, {y:.3f}, BT, P["gold"], 20)')
        ax = x - 3.0 if x < 0 else x + 3.0
        L.append(f'kit.pin_anchor("{pid}", {ax:.3f}, {y:.3f}, BT + 0.8)')
    L.append(f'kit.part_anchor("chip", {chip_xy[0]}, {chip_xy[1]}, BT + 1.4)')
    L.append(f'kit.part_anchor("usb", 0, {usb_y}, BT + 1.8)')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def edge_pads(left_x, right_x, left_names, right_names, top=7.62, pitch=2.54):
    """Left column top to bottom, right column top to bottom."""
    out = []
    for i, nm in enumerate(left_names):
        out.append((nm, left_x, top - i * pitch))
    for i, nm in enumerate(right_names):
        out.append((nm, right_x, top - i * pitch))
    return out


BLINK = """
// Blink an external LED on D0 once a second.
// Wiring: D0 -> 220 ohm resistor -> LED anode (long leg); LED cathode -> GND.

void setup() {
  pinMode(D0, OUTPUT);
}

void loop() {
  digitalWrite(D0, HIGH);
  delay(1000);
  digitalWrite(D0, LOW);
  delay(1000);
}
"""

LEFT = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
RIGHT = ["VBUS", "GND", "3V3", "D10", "D9", "D8", "D7"]   # right column, top to bottom

# =============================================================== 1. XIAO RP2040
# Footprint XIAO-RP2040-SMD: pads 1-7 left column (top to bottom), 8-14 right column (bottom to top),
# numbered like the symbol: 1=D0 ... 11=D10, 12=3V3_OUT, 13=GND, 14=VBUS. Test pads 15-20 at the top
# and bottom of the board have no pin names in this model.
RP_PADS = edge_pads(-8.065, 8.1, LEFT, RIGHT)
RP_TEST = [
    ("c", -1.153, 8.378, 0.85, 0), ("c", 1.387, 8.378, 0.85, 0),
    ("c", -1.153, 5.838, 0.85, 0), ("c", 1.387, 5.838, 0.85, 0),
    ("b", -1.153, -8.64, 1.1, 2.5), ("b", 1.387, -8.64, 1.1, 2.5),
]
RP_PINS = [
    P_("D0", "D0", "analog", "Pad D0, GPIO26 (ADC0, A0). Analog input and a normal digital pin. The core's pins_arduino.h names it D0 and A0 (core 6.5.0)."),
    P_("D1", "D1", "analog", "Pad D1, GPIO27 (ADC1, A1). Analog input and a normal digital pin (pins_arduino.h)."),
    P_("D2", "D2", "analog", "Pad D2, GPIO28 (ADC2, A2). Analog input and a normal digital pin (pins_arduino.h)."),
    P_("D3", "D3", "analog", "Pad D3, GPIO29 (ADC3, A3). Analog input and a normal digital pin (pins_arduino.h)."),
    P_("D4", "D4", "gpio", "Pad D4, GPIO6, the I2C data line (SDA) of the core's default Wire bus (pins_arduino.h)."),
    P_("D5", "D5", "gpio", "Pad D5, GPIO7, the I2C clock line (SCL) of the core's default Wire bus (pins_arduino.h)."),
    P_("D6", "D6", "gpio", "Pad D6, GPIO0, the UART transmit pin (TX) of Serial1 (pins_arduino.h)."),
    P_("VBUS", "5V", "power", "5 V pad (VBUS in Seeed's KiCad symbol). The wiki says the board can be powered from 5 V on this pad and the VIN pad, through its built-in DC-DC converter.", volts=5.0),
    P_("GND", "GND", "gnd", "Ground."),
    P_("3V3", "3V3", "power", "Regulated 3.3 V from the on-board converter. The wiki gives no current limit for this pad. Do not feed 5 V into it.", volts=3.3),
    P_("D10", "D10", "gpio", "Pad D10, GPIO3, the SPI MOSI line (pins_arduino.h)."),
    P_("D9", "D9", "gpio", "Pad D9, GPIO4, the SPI MISO line (pins_arduino.h)."),
    P_("D8", "D8", "gpio", "Pad D8, GPIO2, the SPI clock line (SCK) (pins_arduino.h)."),
    P_("D7", "D7", "gpio", "Pad D7, GPIO1, the UART receive pin (RX) of Serial1 (pins_arduino.h)."),
]
RP_SKETCH = BLINK
RP_DATA = dict(
    name="Seeed XIAO RP2040", category="board",
    summary="A thumb-sized RP2040 board with 2 MB of flash, 264 KB of RAM and a USB-C port, for small projects that run from USB power.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM"],
    specs=[["Processor", "RP2040, dual Cortex-M0+ up to 133 MHz (wiki)"],
           ["Memory", "264 KB SRAM and 2 MB on-board flash (wiki)"],
           ["Logic level", "3.3 V on all I/O pins (wiki)"],
           ["Power in", "USB-C, or 5 V on the 5V and VIN pads (wiki)"],
           ["Peripherals", "11 digital pins, 4 analog pins, 11 PWM pins, 1 I2C, 1 UART, 1 SPI (wiki)"],
           ["Buttons", "R (reset) and B (boot) (wiki)"],
           ["Board", "21 x 17.8 mm (KiCad footprint; the wiki's overview says 20 x 17.5 mm)"]],
    pins=RP_PINS,
    parts=[part("chip", "RP2040 chip", "The processor: two Cortex-M0+ cores with 264 KB of SRAM. The wiki lists 2 MB of flash on the board (wiki)."),
           part("usb", "USB-C connector", "Powers the board and carries the programming and serial link. Hold the B button while plugging in to enter the bootloader (wiki).")],
    gotchas=["Every I/O pin is 3.3 V. The wiki warns that a higher voltage on an I/O pin can damage the chip, so use a level shifter for 5 V sensors.",
             "D6 and D7 are Serial1 (GPIO0 and GPIO1). Use Serial1 in the sketch to reach those pads; plain Serial is the USB port.",
             "The built-in RGB LEDs are active low: a pin must go LOW to light them. LED_BUILTIN is the red LED on GPIO17 (pins_arduino.h and the wiki).",
             "The wiki says the board cannot be connected to USB-C while a battery is connected, because that may be unsafe.",
             "If the upload port disappears after a failed upload, hold B while plugging in the board to get the drive back (wiki)."],
    model_notes="Board outline (21 x 17.8 mm), the 14 edge pads and their numbers come from Seeed's KiCad footprint XIAO-RP2040-SMD (exact). Pin names come from Seeed's KiCad symbol library, and Dn to GPIO numbers from the rp2040 core's pins_arduino.h (identical to the 6.5.0 tag upstream). The four test pads and two rounded pads near the top and bottom are drawn from the footprint but are not listed as pins. The RP2040 chip and USB-C outline are simplified boxes placed by eye.",
    sources=[S("Seeed wiki: Getting Started with XIAO RP2040", WIKI + "XIAO-RP2040/", "specs, 3.3 V I/O warning, 5 V and VIN power, reset and boot buttons, LED polarity, battery caution"),
             S("Seeed KiCad footprint XIAO-RP2040-SMD", KIC + "XIAO-RP2040-SMD.kicad_mod", "edge pad positions and numbers, board outline (exact)"),
             S("Seeed KiCad symbol library (Seeed_Studio_XIAO_Series)", KIC + "Seeed_Studio_XIAO_Series.kicad_sym", "pin names by pad number (D0 to D10, 3V3_OUT, GND, VBUS)"),
             S("rp2040 core 6.5.0 variant seeed_xiao_rp2040 pins_arduino.h", RP_VAR + "seeed_xiao_rp2040/pins_arduino.h", "Dn to GPIO numbers, LED, Serial1, Wire and SPI pins")],
    code=dict(title="Blink an LED on D0", fqbn="rp2040:rp2040:seeed_xiao_rp2040", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)

# =============================================================== 2. XIAO RP2350
# Footprint XIAO-RP2350-SMD is laid out sideways (USB-C on +X). Rotated here so USB-C is at the top:
# model x = footprint y, model y = footprint x. Pads 1-7 run down the left column (D0 at the top),
# pads 8-14 down the right column (D7 at the bottom), numbered like the symbol.
RP2_PADS = edge_pads(-8.0825, 8.0825, LEFT, RIGHT)
RP2_TEST = [
    ("c", 5.001, 3.81, 0.85, 0), ("c", 5.001, 1.27, 0.85, 0), ("c", 5.001, -1.27, 0.85, 0), ("c", 5.001, -3.81, 0.85, 0),
    ("c", -5.159, -3.81, 0.85, 0), ("c", -5.159, -1.27, 0.85, 0), ("c", -5.159, 1.27, 0.85, 0), ("c", -5.159, 3.81, 0.85, 0),
    ("c", -1.27, 8.65, 0.85, 0), ("c", 1.27, 8.65, 0.85, 0), ("c", -1.27, 6.11, 0.85, 0), ("c", 1.27, 6.11, 0.85, 0),
    ("c", -1.27, 3.57, 0.85, 0), ("c", 1.27, 3.57, 0.85, 0),
    ("b", -1.0, -4.975, 1.1, 2.5), ("b", 1.0, -4.975, 1.1, 2.5),
]
RP2_PINS = [
    P_("D0", "D0", "analog", "Pad D0, GPIO26 (ADC0, A0). Analog input and a normal digital pin (pins_arduino.h, rp2040 core 6.5.0)."),
    P_("D1", "D1", "analog", "Pad D1, GPIO27 (ADC1, A1). Analog input and a normal digital pin (pins_arduino.h)."),
    P_("D2", "D2", "analog", "Pad D2, GPIO28 (ADC2, A2). Analog input and a normal digital pin (pins_arduino.h)."),
    P_("D3", "D3", "gpio", "Pad D3, GPIO5. This is not GPIO29: on the RP2350 the D3 pad is GPIO5 (pins_arduino.h)."),
    P_("D4", "D4", "gpio", "Pad D4, GPIO6, the SDA line of Wire1 (pins_arduino.h)."),
    P_("D5", "D5", "gpio", "Pad D5, GPIO7, the SCL line of Wire1 (pins_arduino.h)."),
    P_("D6", "D6", "gpio", "Pad D6, GPIO0, the UART transmit pin (TX) of Serial1 (pins_arduino.h)."),
    P_("VBUS", "5V", "power", "5 V pad (VBUS in Seeed's KiCad symbol). Seeed's pages do not give an input range for this pad, so check the schematic before using it as a supply.", volts=5.0),
    P_("GND", "GND", "gnd", "Ground."),
    P_("3V3", "3V3", "power", "Regulated 3.3 V pad (3V3_OUT in Seeed's KiCad symbol). Seeed gives no current limit for it. Do not feed 5 V into this pin.", volts=3.3),
    P_("D10", "D10", "gpio", "Pad D10, GPIO3, the SPI MOSI line (pins_arduino.h)."),
    P_("D9", "D9", "gpio", "Pad D9, GPIO4, the SPI MISO line (pins_arduino.h)."),
    P_("D8", "D8", "gpio", "Pad D8, GPIO2, the SPI clock line (SCK) (pins_arduino.h)."),
    P_("D7", "D7", "gpio", "Pad D7, GPIO1, the UART receive pin (RX) of Serial1 (pins_arduino.h)."),
]
RP2_DATA = dict(
    name="Seeed XIAO RP2350", category="board",
    summary="A thumb-sized RP2350 board with dual Cortex-M33 cores, 520 KB of RAM and USB-C, for small projects that need more speed than an RP2040.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM"],
    specs=[["Processor", "RP2350A, dual Cortex-M33 up to 150 MHz with FPU (wiki)"],
           ["Memory", "520 KB SRAM (wiki)"],
           ["Logic level", "Seeed does not state the I/O level. The RP2350 datasheet gives IOVDD (the digital I/O supply) as 1.8 V to 3.3 V nominal, so 3.3 V is used as the limit"],
           ["Power in", "USB-C (wiki)"],
           ["Peripherals", "19 digital pins, 3 analog pins, 2 I2C, 2 UART, 2 SPI, all pins PWM (wiki)"],
           ["Buttons", "RESET and BOOT (wiki)"],
           ["Board", "21 x 17.8 mm (wiki and KiCad footprint)"]],
    pins=RP2_PINS,
    parts=[part("chip", "RP2350 chip", "The processor: two Cortex-M33 cores at up to 150 MHz with an FPU (wiki)."),
           part("usb", "USB-C connector", "Powers the board and carries the programming and serial link (wiki).")],
    gotchas=["Pin numbers differ from the RP2040 XIAO: D3 is GPIO5 here, not GPIO29.",
             "The core's default Wire bus uses GPIO16 and GPIO17, which are the back-side pads D14 and D13 (pins_arduino.h). On the edge pads, D4 and D5 (GPIO6 and GPIO7) are the Wire1 pins.",
             "The user LED is GPIO25 and lights when the pin is LOW (wiki).",
             "Eight extra I/O (D11 to D18) are on the back of the board according to the wiki. They are not modelled here, so the sketch uses only D0 to D10.",
             "The wiki's battery example reads GPIO29 (A3) with GPIO19 set high. A3 is not on the pads in this model."],
    model_notes="Board outline (21 x 17.8 mm), the 14 edge pads and their numbers come from Seeed's KiCad footprint XIAO-RP2350-SMD (exact, rotated here so USB-C is at the top). Pin names come from Seeed's KiCad symbol library and Dn to GPIO numbers from the rp2040 core's pins_arduino.h for seeed_xiao_rp2350 (identical to the 6.5.0 tag upstream). The 8 pads of D11 to D18 and the other test pads are drawn but not listed as pins. The RP2350A chip and USB-C outline are placed by eye.",
    sources=[S("Seeed wiki: Getting Started with XIAO RP2350", WIKI + "getting-started-xiao-rp2350/", "specs, 21 x 17.8 mm, 19 digital pins, RESET and BOOT buttons, user LED polarity"),
             S("Seeed wiki: XIAO RP2350 Pin Multiplexing", WIKI + "XIAO_RP2350_Pin_Multiplexing/", "digital pin count, back-side extra I/O, battery example pins"),
             S("Seeed KiCad footprint XIAO-RP2350-SMD", KIC + "XIAO-RP2350-SMD.kicad_mod", "edge pad positions and numbers, board outline (exact)"),
             S("Seeed KiCad symbol library (Seeed_Studio_XIAO_Series)", KIC + "Seeed_Studio_XIAO_Series.kicad_sym", "pin names by pad number"),
             S("rp2040 core 6.5.0 variant seeed_xiao_rp2350 pins_arduino.h", RP_VAR + "seeed_xiao_rp2350/pins_arduino.h", "Dn to GPIO numbers, LED, Serial1, Wire and SPI pins"),
             S("Raspberry Pi RP2350 datasheet", "https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf", "IOVDD (digital I/O supply) nominal 1.8 V to 3.3 V, section 6.1.1 and the pin list")],
    code=dict(title="Blink an LED on D0", fqbn="rp2040:rp2040:seeed_xiao_rp2350", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)

# =============================================================== 3. XIAO ESP32-S3
# Footprint XIAO-ESP32-S3-SMD has the same edge pad layout as the RP2040 board.
S3_PADS = edge_pads(-8.065, 8.1, LEFT, RIGHT)
S3_TEST = [
    ("c", -1.28, 8.632, 0.85, 0), ("c", 1.26, 8.632, 0.85, 0), ("c", -1.28, 6.092, 0.85, 0), ("c", 1.26, 6.092, 0.85, 0),
    ("c", -1.28, 3.552, 0.85, 0), ("c", 1.26, 3.552, 0.85, 0), ("c", -1.28, 1.012, 0.85, 0), ("c", 1.26, 1.012, 0.85, 0),
    ("b", -4.455, 0.382, 1.1, 2.5), ("b", -4.455, -2.287, 1.1, 2.5), ("b", 1.11, 2.0, 2.75, 2.5),
]
S3_PINS = [
    P_("D0", "D0", "analog", "Pad D0, GPIO1 (A0 in the core). Analog input and a normal digital pin (pins_arduino.h, esp32 core 3.2.0)."),
    P_("D1", "D1", "analog", "Pad D1, GPIO2 (A1 in the core). Analog input and a normal digital pin (pins_arduino.h)."),
    P_("D2", "D2", "strap", "Pad D2, GPIO3 (A2 in the core). GPIO3 is a strapping pin: it sets the JTAG signal source at reset (ESP32-S3 datasheet, Table 3-5, and the wiki)."),
    P_("D3", "D3", "analog", "Pad D3, GPIO4 (A3 in the core). Analog input and a normal digital pin (pins_arduino.h)."),
    P_("D4", "D4", "gpio", "Pad D4, GPIO5, the I2C data line (SDA) of the core (pins_arduino.h). Also analog input A4."),
    P_("D5", "D5", "gpio", "Pad D5, GPIO6, the I2C clock line (SCL) of the core (pins_arduino.h). Also analog input A5."),
    P_("D6", "D6", "gpio", "Pad D6, GPIO43, the UART transmit pin (TX) of the core (pins_arduino.h). The wiki says D6 and D7 are used for serial communication."),
    P_("VBUS", "5V", "power", "5 V pad: 5 V out from USB, or a 5 V input through a diode with its anode on the source and its cathode on this pad (wiki). With battery power there is no voltage on this pad (wiki).", volts=5.0),
    P_("GND", "GND", "gnd", "Ground."),
    P_("3V3", "3V3", "power", "Regulated 3.3 V output from the on-board regulator, up to 700 mA (wiki). Do not feed 5 V into this pin.", volts=3.3),
    P_("D10", "D10", "gpio", "Pad D10, GPIO9, the SPI MOSI line (pins_arduino.h). Analog input A10 in the core."),
    P_("D9", "D9", "gpio", "Pad D9, GPIO8, the SPI MISO line (pins_arduino.h). Analog input A9 in the core."),
    P_("D8", "D8", "gpio", "Pad D8, GPIO7, the SPI clock line (SCK) (pins_arduino.h). Analog input A8 in the core."),
    P_("D7", "D7", "gpio", "Pad D7, GPIO44, the UART receive pin (RX) of the core (pins_arduino.h)."),
]
S3_DATA = dict(
    name="Seeed XIAO ESP32-S3", category="board",
    summary="A thumb-sized ESP32-S3 board with Wi-Fi and Bluetooth LE, a USB-C port and 11 usable pads, for small projects that run from USB or a battery.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "I2S", "ADC", "PWM"],
    specs=[["Processor", "ESP32-S3R8, Xtensa LX7 dual-core up to 240 MHz (wiki)"],
           ["Wireless", "2.4 GHz Wi-Fi and Bluetooth LE (wiki)"],
           ["Logic level", "3.3 V on the I/O pins. The chip's VDD3P3 supply is 3.0 V to 3.6 V, absolute maximum 3.6 V (ESP32-S3 datasheet, Tables 5-1 and 5-2)"],
           ["Power in", "USB-C 5 V, or a battery on the BAT input at up to 4.2 V (wiki)"],
           ["Peripherals", "1 UART, 1 I2C, 1 I2S, 1 SPI, 11 GPIO (PWM), 9 ADC, 1 user LED, 1 charge LED (wiki)"],
           ["3V3 output", "up to 700 mA (wiki)"],
           ["Board", "21 x 17.8 mm (KiCad footprint)"]],
    pins=S3_PINS,
    parts=[part("chip", "ESP32-S3R8 processor", "The chip: an Xtensa LX7 dual-core processor with the Wi-Fi and Bluetooth LE radio (wiki)."),
           part("usb", "USB-C connector", "Powers the board at 5 V and carries the programming and serial connection (wiki).")],
    gotchas=["D2 is GPIO3, a strapping pin. The ESP32-S3 datasheet says it selects the JTAG signal source at reset. Do not hold it low or high at power-up with a sensor or a button.",
             "The chip's other strapping pins, GPIO0, GPIO45 and GPIO46, set the boot mode and the flash voltage at reset. They are not on the pads in this model (wiki). The chip is the ESP32-S3R8, whose octal PSRAM uses GPIO33 to GPIO37; those pins are not on the pads either.",
             "The pins are 3.3 V logic. A 5 V signal on a pad can damage the chip, so use a level shifter for 5 V sensors.",
             "The core defines LED_BUILTIN as GPIO21 (pins_arduino.h). GPIO21 is not one of the D pins in this model, so the blink sketch uses an external LED on D0.",
             "D6 and D7 are the UART pins (TX GPIO43 and RX GPIO44). Use Serial1 to reach them; plain Serial is the USB port."],
    model_notes="Board outline (21 x 17.8 mm), the 14 edge pads and their numbers come from Seeed's KiCad footprint XIAO-ESP32-S3-SMD (exact). Pin names come from Seeed's KiCad symbol library and Dn to GPIO numbers from the esp32 core's pins_arduino.h for XIAO_ESP32S3 (identical to the 3.2.0 tag upstream). The eight pads in the middle, and the three rounded or rectangular pads near the bottom, are drawn from the footprint but are not listed as pins. The ESP32-S3R8 chip and USB-C outline are simplified boxes placed by eye. This entry is the base board, not the Sense version with the camera and microphone expansion.",
    sources=[S("Seeed wiki: Getting Started with XIAO ESP32S3 (Sense)", WIKI + "xiao_esp32s3_getting_started/", "specs, 5 V diode rule, 3V3 700 mA, strapping pins, battery input"),
             S("Seeed KiCad footprint XIAO-ESP32-S3-SMD", KIC + "XIAO-ESP32-S3-SMD.kicad_mod", "edge pad positions and numbers, board outline (exact)"),
             S("Seeed KiCad symbol library (Seeed_Studio_XIAO_Series)", KIC + "Seeed_Studio_XIAO_Series.kicad_sym", "pin names by pad number"),
             S("esp32 core 3.2.0 variant XIAO_ESP32S3 pins_arduino.h", ESP_VAR + "XIAO_ESP32S3/pins_arduino.h", "Dn to GPIO numbers, LED_BUILTIN, Serial and I2C pins"),
             S("ESP32-S3 Series datasheet", "https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf", "VDD3P3 range and absolute maximum (Tables 5-1, 5-2), strapping pin list")],
    code=dict(title="Blink an LED on D0", fqbn="esp32:esp32:XIAO_ESP32S3", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)

# ---------------------------------------------------------------- build files
RP_BUILD = xiao_build("Seeed XIAO RP2040 (21 x 17.8 mm).", RP_PADS, RP_TEST, "RP2040", 7.0, (0, 0.6))
RP2_BUILD = xiao_build("Seeed XIAO RP2350 (21 x 17.8 mm, footprint rotated to put USB-C at the top).", RP2_PADS, RP2_TEST, "RP2350A", 7.0, (0, 0.6))
S3_BUILD = xiao_build("Seeed XIAO ESP32-S3 (21 x 17.8 mm).", S3_PADS, S3_TEST, "ESP32-S3", 7.0, (0, 0.6))

emit("seeed-xiao-rp2040", RP_BUILD, RP_DATA, "blink_d0", RP_SKETCH)
emit("seeed-xiao-rp2350", RP2_BUILD, RP2_DATA, "blink_d0", RP_SKETCH)
emit("seeed-xiao-esp32s3", S3_BUILD, S3_DATA, "blink_d0", RP_SKETCH)
