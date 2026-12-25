"""Batch: Waveshare RP2040-Zero (round 3, group dfrobot-waveshare).

Facts come from the Waveshare wiki page, the pinout drawing on that page, Waveshare's RP2040-Zero schematic PDF,
the sample code zip (WS2812 data pin) and the STEP model (board length). Pad positions and order are read from
the pinout drawing (front view, USB-C at the top). Board width is the wiki's 18.00 mm; board length (about 23.5 mm)
and thickness (about 1.1 mm) come from the STEP model's bounding box.

    python tools/gen/batch_waveshare_1.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://www.waveshare.com/wiki/RP2040-Zero"
PIC = "https://www.waveshare.com/w/upload/1/1f/900px-RP2040-Zero-details-7.jpg"
SCH = "https://files.waveshare.com/upload/4/4c/RP2040_Zero.pdf"
STEP = "https://files.waveshare.com/upload/f/f7/RP2040_Zero_stp.zip"
DEMO = "https://files.waveshare.com/upload/5/58/RP2040-Zero.zip"
BT = 1.1
PCB = "(0.03, 0.14, 0.42)"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


# Pad rows: left column (top to bottom), right column (top to bottom), bottom row (left to right).
LEFT = ["5V", "GND", "3V3", "GP29", "GP28", "GP27", "GP26", "GP15", "GP14"]
RIGHT = ["GP0", "GP1", "GP2", "GP3", "GP4", "GP5", "GP6", "GP7", "GP8"]
BOTTOM = ["GP13", "GP12", "GP11", "GP10", "GP9"]
Y0, PITCH = 9.5, 2.54

pads = []
for i, pid in enumerate(LEFT):
    pads.append((pid, -8.3, Y0 - i * PITCH, "L"))
for i, pid in enumerate(RIGHT):
    pads.append((pid, 8.3, Y0 - i * PITCH, "R"))
for i, pid in enumerate(BOTTOM):
    pads.append((pid, -5.08 + i * PITCH, -11.2, "B"))

lines = []
for pid, x, y, side in pads:
    lines.append(f'kit.cyl("pad", 0.6, 0.04, {x}, {y}, BT, P["gold"], 20)')
    if side == "L":
        ax, ay = x - 3.0, y
    elif side == "R":
        ax, ay = x + 3.0, y
    else:
        ax, ay = x, y - 3.0
    lines.append(f'kit.pin_anchor("{pid}", {ax}, {ay}, BT + 0.8)')
PADS_CODE = "\n".join(lines)

RP_BUILD = f'''
"""Waveshare RP2040-Zero. Units: mm. Z up, board bottom at z=0, front (USB-C side toward +Y) facing up.
Board 18.0 x 23.5 mm: width from the wiki's dimension drawing, length from Waveshare's STEP model. Pad positions
are read from the wiki's pinout drawing (2.54 mm pitch). The USB-C shell, the BOOT and RESET buttons and the
RP2040 chip (on the back, drawn under the board) are simplified boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = {BT}
kit.box("pcb", 18.0, 23.5, BT, 0, 0, 0, kit.mat("pcb_rp2040_zero", {PCB}, 0, .5), 0.0)
kit.box("usb_c", 8.9, 7.4, 3.2, 0, 10.45, BT, P["steel"], 0.8)
kit.box("boot_btn", 2.2, 2.2, 1.4, -5.2, -4.2, BT, P["steel"], 0.2)
kit.box("reset_btn", 2.2, 2.2, 1.4, 5.2, -4.2, BT, P["steel"], 0.2)
kit.box("rp2040", 7.0, 7.0, 0.9, 0, -1.0, -0.9, P["ic"], 0.05)
fam.chip_text("RP2040-Zero", 1.0, 0, 3.0, BT + 0.01)
{PADS_CODE}
kit.part_anchor("mcu", 0, -1.0, -2.2)
kit.part_anchor("usb", 0, 10.45, BT + 2.6)
kit.part_anchor("boot", -5.2, -4.2, BT + 2.0)
kit.part_anchor("reset", 5.2, -4.2, BT + 2.0)
kit.export()
'''

RP_SKETCH = """
// Cycle the WS2812 RGB LED on the RP2040-Zero through red, green and blue, one colour a second.
// The LED's data pin is GP16 (Waveshare pinout legend and the sample code in RP2040-Zero.zip).
// Library: Adafruit NeoPixel (Library Manager name).

#include <Adafruit_NeoPixel.h>

const int LED_PIN = 16;
Adafruit_NeoPixel pixel(1, LED_PIN, NEO_GRB + NEO_KHZ800);

void setup() {
  pixel.begin();
  pixel.setBrightness(40);
}

void loop() {
  pixel.setPixelColor(0, pixel.Color(255, 0, 0));
  pixel.show();
  delay(1000);
  pixel.setPixelColor(0, pixel.Color(0, 255, 0));
  pixel.show();
  delay(1000);
  pixel.setPixelColor(0, pixel.Color(0, 0, 255));
  pixel.show();
  delay(1000);
}
"""

PINS = [
    P_("5V", "5V", "power", "5 V pad, top left. The pinout marks it as power. Check the schematic before feeding it from anything other than USB.", volts=5.0),
    P_("GND", "GND", "gnd", "Ground, next to the 5V pad."),
    P_("3V3", "3V3", "power", "3.3 V output of the on-board RT9013-33 regulator (schematic). Do not feed 5 V into this pad.", volts=3.3),
    P_("GP29", "GP29", "analog", "GP29, ADC3 (pinout legend). A 12-bit analog input on the RP2040."),
    P_("GP28", "GP28", "analog", "GP28, ADC2 (pinout legend). A 12-bit analog input on the RP2040."),
    P_("GP27", "GP27", "analog", "GP27, ADC1 (pinout legend). A 12-bit analog input on the RP2040."),
    P_("GP26", "GP26", "analog", "GP26, ADC0 (pinout legend). A 12-bit analog input on the RP2040."),
    P_("GP15", "GP15", "gpio", "GP15, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP14", "GP14", "gpio", "GP14, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP0", "GP0", "gpio", "GP0, a digital pin. The pinout legend marks it as UART0 TX by default.", ["UART0 TX (default)"]),
    P_("GP1", "GP1", "gpio", "GP1, a digital pin. The pinout legend marks it as UART0 RX by default.", ["UART0 RX (default)"]),
    P_("GP2", "GP2", "gpio", "GP2, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP3", "GP3", "gpio", "GP3, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP4", "GP4", "gpio", "GP4, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP5", "GP5", "gpio", "GP5, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP6", "GP6", "gpio", "GP6, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP7", "GP7", "gpio", "GP7, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP8", "GP8", "gpio", "GP8, a digital pin. One of the 20 GPIO led out to the header pads (wiki)."),
    P_("GP13", "GP13", "gpio", "GP13, a digital pin on the bottom edge."),
    P_("GP12", "GP12", "gpio", "GP12, a digital pin on the bottom edge."),
    P_("GP11", "GP11", "gpio", "GP11, a digital pin on the bottom edge."),
    P_("GP10", "GP10", "gpio", "GP10, a digital pin on the bottom edge."),
    P_("GP9", "GP9", "gpio", "GP9, a digital pin on the bottom edge."),
]

data = dict(
    name="Waveshare RP2040-Zero", category="board",
    summary="A thumb-sized RP2040 board with a USB-C port, 20 GPIO on its pads and a WS2812 RGB LED, for projects that want a Pico-class chip in a small castellated board.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM"], camera=[16, 22, 34],
    specs=[["Processor", "RP2040, dual Arm Cortex-M0+, up to 133 MHz (wiki)"],
           ["Memory", "264 KB SRAM, 2 MB flash (wiki)"],
           ["Logic level", "3.3 V (IOVDD is 3V3 in the schematic)"],
           ["Power in", "USB-C (Type-C) port (wiki)"],
           ["3V3 output", "from the on-board RT9013-33 regulator (schematic)"],
           ["GPIO", "29 on the chip, 20 led out to the header pads (wiki)"],
           ["Peripherals", "2 SPI, 2 I2C, 2 UART, 4 ADC (12-bit), 16 PWM, 8 PIO state machines (wiki)"],
           ["RGB LED", "WS2812 on GP16 (wiki pinout legend)"],
           ["Board", "18.00 mm wide (wiki dimension drawing), about 23.5 mm long (STEP model)"]],
    pins=PINS,
    parts=[part("mcu", "RP2040 chip", "The processor. It sits on the back of the board, under the front pads. The model draws it under the board."),
           part("usb", "USB-C port", "Powers the board and carries the program upload and serial link."),
           part("boot", "BOOT button", "Hold it while you plug in USB to start the drag-and-drop bootloader (wiki: hold BOOT, connect USB, release BOOT)."),
           part("reset", "RESET button", "Restarts the board. Pressing BOOT and RESET together, then releasing RESET first, is the wiki's bootloader entry (wiki).")],
    gotchas=["The pads are 3.3 V logic (the chip's IO supply is 3V3 in the schematic). A 5 V sensor output needs a level shifter or a divider before a GPIO pad.",
             "GP16 is not on any pad. It drives the RGB LED (pinout legend and sample code), so do not use it for a module.",
             "Only 20 of the 29 GPIO are on the front pads (wiki). GP17 to GP25 are on the back edge and are not drawn here.",
             "If a sketch locks up and the board stops showing up on USB, hold BOOT, plug in USB, then release BOOT (wiki)."],
    model_notes="Board width (18.00 mm) is from the wiki's dimension drawing. Board length (about 23.5 mm) and thickness (about 1.1 mm) are from the bounding box of Waveshare's STEP model, which is the only source with those numbers. Pad rows, order and 2.54 mm pitch are read from the wiki's pinout drawing. The USB-C shell, the two buttons and the RP2040 are simplified boxes placed by eye. The RP2040 is drawn under the board because it sits on the back. Back-edge pads (GP17 to GP25) and the WS2812 LED are not modelled.",
    sources=[S("Waveshare wiki: RP2040-Zero", WIKI, "features, 20 of 29 GPIO led out, 3.3 V IO, bootloader steps, 18.00 mm dimension drawing"),
             S("Waveshare wiki pinout drawing (RP2040-Zero front and back)", PIC, "pad names and order on all edges, ADC labels, WS2812 on GP16, UART0 default marks"),
             S("RP2040-Zero schematic (PDF)", SCH, "RT9013-33 3.3 V regulator, IOVDD 3V3, WS2812B on the DIN net"),
             S("RP2040-Zero STEP model (zip)", STEP, "board length (about 23.5 mm) and thickness (about 1.1 mm) from the bounding box"),
             S("RP2040-Zero sample code (zip)", DEMO, "WS2812 data pin GP16 in the sample code")],
    code=dict(title="Cycle the RGB LED on GP16", fqbn="rp2040:rp2040:waveshare_rp2040_zero", libraries=["Adafruit NeoPixel"]),
    max_input_v=3.3, logic_v=3.3,
)
emit("waveshare-rp2040-zero", RP_BUILD, data, "rgb_cycle", RP_SKETCH)
