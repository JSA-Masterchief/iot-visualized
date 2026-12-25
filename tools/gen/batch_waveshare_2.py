"""Batch: Waveshare boards (round 9, group waveshare2).

Six boards with pinouts we could read: ESP32-C6-Zero, RP2040-Tiny, RP2350-Zero, RP2040-Plus, RP2040-LCD-0.96
and ESP32-S3-Pico. Sources are the Waveshare wiki pinout and dimension drawings, Waveshare's schematics where
the wiki links one, the Raspberry Pi Pico and RP2350 datasheets, the ESP32-C6 datasheet, and the variant
pins_arduino.h files of the arduino-pico core (installed core 6.5.0). Boards whose pinout only exists as a
Pico HAT, a placeholder wiki page or no readable drawing are not in this batch (see the report).

    python tools/gen/batch_waveshare_2.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

BOARD_W, BOARD_L = 18.0, 23.5          # Waveshare zero-format boards (wiki dimension drawings)
PICO_W, PICO_L = 21.0, 51.0            # Pico-format boards (wiki dimension drawings)
RED_LED = None

WS_ESP32C6 = "https://www.waveshare.com/wiki/ESP32-C6-Zero"
WS_TINY = "https://www.waveshare.com/wiki/RP2040-Tiny"
WS_RP2350Z = "https://www.waveshare.com/wiki/RP2350-Zero"
WS_PLUS = "https://www.waveshare.com/wiki/RP2040-Plus"
WS_LCD = "https://www.waveshare.com/wiki/RP2040-LCD-0.96"
WS_S3PICO = "https://www.waveshare.com/wiki/ESP32-S3-Pico"
PIC_C6_PIN = "https://www.waveshare.com/w/upload/2/2e/ESP32-C6-Zero_Pin.png"
PIC_C6_DIM = "https://www.waveshare.com/w/upload/8/82/ESP32-C6-Zero-Diagram-2.png"
PIC_TINY = "https://www.waveshare.com/w/upload/thumb/f/f2/RP2040-Tiny-Kit-details-11.png/800px-RP2040-Tiny-Kit-details-11.png"
DIM_TINY = "https://www.waveshare.com/w/upload/f/fa/RP2040-Tiny-Kit-details-size.jpg"
PIC_RP2350Z = "https://www.waveshare.com/w/upload/thumb/6/6d/800px-RP2350-Zero-details-7.png/800px-800px-RP2350-Zero-details-7.png"
DIM_RP2350Z = "https://www.waveshare.com/w/upload/9/95/800px-RP2350-Zero-details-size.jpg"
PIC_PLUS = "https://www.waveshare.com/w/upload/thumb/e/e2/RP2040-Plus-details-7.jpg/680px-RP2040-Plus-details-7.jpg"
DIM_PLUS = "https://www.waveshare.com/w/upload/thumb/4/4e/RP2040-Plus-details-size.jpg/800px-RP2040-Plus-details-size.jpg"
PIC_LCD = "https://www.waveshare.com/w/upload/thumb/8/8e/RP2040-LCD-0.96-details-7.jpg/800px-RP2040-LCD-0.96-details-7.jpg"
DIM_LCD = "https://www.waveshare.com/w/upload/thumb/d/db/RP2040-LCD-0.96-details-size.jpg/750px-RP2040-LCD-0.96-details-size.jpg"
PIC_S3PICO = "https://www.waveshare.com/w/upload/thumb/9/90/ESP32-S3-Pico-details-inter-1.jpg/900px-ESP32-S3-Pico-details-inter-1.jpg"
DIM_S3PICO = "https://www.waveshare.com/w/upload/thumb/8/8d/ESP32-S3-Pico-details-size.jpg/900px-ESP32-S3-Pico-details-size.jpg"
PICO_DS = "https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf"
RP2350_DS = "https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf"
C6_DS = "https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf"
TINY_SCH = "https://files.waveshare.com/upload/7/7f/RP2040-Tiny_V1.1_SCH.pdf"
LCD_SCH = "https://files.waveshare.com/upload/0/01/RP2040-LCD-0.96.pdf"
CORE_VAR = "https://raw.githubusercontent.com/earlephilhower/arduino-pico/6.5.0/variants/"

BT = 1.6          # PCB thickness: standard board, not given by the wiki (approximate)
PCB = "(0.03, 0.14, 0.42)"

# Alternate functions for RP2040 GPIO, read from the Waveshare pinout drawings (RP2040-Plus, RP2040-Tiny,
# RP2350-Zero, RP2040-LCD-0.96 all agree on these pins).
RP_ALT = {
    0: "SPI0 RX, I2C0 SDA, UART0 TX", 1: "SPI0 CSn, I2C0 SCL, UART0 RX", 2: "SPI0 SCK, I2C1 SDA",
    3: "SPI0 TX, I2C1 SCL", 4: "SPI0 RX, I2C0 SDA, UART1 TX", 5: "SPI0 CSn, I2C0 SCL, UART1 RX",
    6: "SPI0 SCK, I2C1 SDA", 7: "SPI0 TX, I2C1 SCL", 8: "SPI1 RX, I2C0 SDA, UART1 TX",
    9: "SPI1 CSn, I2C0 SCL, UART1 RX", 10: "SPI1 SCK, I2C1 SDA", 11: "SPI1 TX, I2C1 SCL",
    12: "SPI1 RX, I2C0 SDA, UART0 TX", 13: "SPI1 CSn, I2C0 SCL, UART0 RX", 14: "SPI1 SCK, I2C1 SDA",
    15: "SPI1 TX, I2C1 SCL", 16: "SPI0 RX, I2C0 SDA, UART0 TX", 17: "SPI0 CSn, I2C0 SCL, UART0 RX",
    18: "SPI0 SCK, I2C1 SDA", 19: "SPI0 TX, I2C1 SCL", 20: "I2C0 SDA", 21: "I2C0 SCL",
    26: "ADC0, I2C1 SDA", 27: "ADC1, I2C1 SCL", 28: "ADC2",
}

# The RP2040 / RP2350 pins are all GPIO, PIO and PWM capable (the drawings' green key).
RP_COMMON = "GPIO, PIO and PWM capable. Pinout drawing alternates: {alt}."


def gp_text(n, extra=""):
    alt = RP_ALT.get(n)
    base = f"GP{n}: " + (f"{alt}. " if alt else "")
    return base + "GPIO, PWM and PIO capable (pinout drawing). " + extra


# ---------------------------------------------------------------- shared geometry helpers

def pad_code(pads):
    """pads: (pin id, x, y, side) with side in L/R/B/U(nder). Front pads sit on the top face, back pads under."""
    out = []
    for pid, x, y, side in pads:
        if side == "U":            # test pad on the underside (back of the board)
            out.append(f'kit.cyl("pad", 0.45, 0.04, {x}, {y}, -0.04, P["gold"], 16)')
            out.append(f'kit.pin_anchor("{pid}", {x}, {y}, -1.2)')
            continue
        out.append(f'kit.cyl("pad", 0.55, 0.04, {x}, {y}, BT, P["gold"], 20)')
        if side == "L":
            ax, ay = x - 2.6, y
        elif side == "R":
            ax, ay = x + 2.6, y
        else:                       # bottom edge
            ax, ay = x, y - 2.6
        out.append(f'kit.pin_anchor("{pid}", {ax:.2f}, {ay:.2f}, BT + 0.8)')
    return "\n".join(out)


def zero_pads(left, right, bottom=None):
    """18 x 23.5 mm zero-format board: left column top to bottom, right column top to bottom, bottom row left to right."""
    pads = []
    y0, pitch = 10.2, 2.54
    for i, pid in enumerate(left):
        pads.append((pid, -7.62, round(y0 - i * pitch, 2), "L"))
    for i, pid in enumerate(right):
        pads.append((pid, 7.62, round(y0 - i * pitch, 2), "R"))
    for i, pid in enumerate(bottom or []):
        pads.append((pid, round(-3.8 + i * pitch, 2), -10.35, "B"))
    return pads


def pico_pads(left, right, swd=None):
    """21 x 51 mm Pico footprint, USB at the top. left/right: 20 pin ids each, top to bottom (2.54 mm pitch, rows 17.78 mm apart)."""
    pads = []
    y0, pitch = 24.13, 2.54
    for i, pid in enumerate(left):
        pads.append((pid, -8.89, round(y0 - i * pitch, 2), "L"))
    for i, pid in enumerate(right):
        pads.append((pid, 8.89, round(y0 - i * pitch, 2), "R"))
    for pid, x in (swd or []):
        pads.append((pid, x, -24.6, "B"))
    return pads


def part_lines(d):
    return "\n".join(d)


# ---------------------------------------------------------------- ESP32-C6-Zero

C6_LEFT = ["5V", "GND", "3V3", "GP0", "GP1", "GP2", "GP3", "GP4", "GP5"]
C6_RIGHT = ["TX", "RX", "GP14", "GP15", "GP18", "GP19", "GP20", "GP21", "GP22"]
C6_BACK = [("GP13", 5.37, 2.95), ("GP12", 5.37, 1.35), ("GP23", 5.37, -0.2), ("GP9", 5.37, -1.9),
           ("GP8", 5.37, -3.55), ("GP7", 5.37, -5.15), ("GP6", 5.37, -6.85)]

c6_pads = zero_pads(C6_LEFT, C6_RIGHT) + [(pid, x, y, "U") for pid, x, y in C6_BACK]
C6_PADS = pad_code(c6_pads)

C6_BUILD = f'''
"""Waveshare ESP32-C6-Zero. Units: mm. Z up, board bottom at z=0, USB-C end toward +Y, front face up.
Board 18.00 x 23.50 mm from the wiki dimension drawing. Front pads (9 per side) and the front-side pin
positions come from the wiki pinout drawing; the 5.37 mm column and the seven underside test pads come from
the back view of the same drawing (mirrored to the front). The ESP32-C6 chip, buttons and the RGB LED are
simplified boxes placed by eye from the front photo."""
import kit, fam
kit.start()
P = kit.palette()
BT = {BT}
kit.box("pcb", {BOARD_W}, {BOARD_L}, BT, 0, 0, 0, kit.mat("pcb_c6_zero", {PCB}, 0, .5), 0.0)
kit.box("usb_c", 9.0, 7.4, 3.2, 0, 10.6, BT, P["steel"], 0.8)
kit.box("esp32c6", 5.5, 5.5, 1.0, -0.2, -1.4, BT, P["ic"], 0.05)
fam.chip_text("ESP32-C6", 0.9, -0.2, -1.4, BT + 1.01)
kit.box("rst_btn", 2.2, 2.2, 1.4, -5.0, 2.35, BT, P["steel"], 0.2)
kit.box("boot_btn", 2.2, 2.2, 1.4, 4.0, 2.35, BT, P["steel"], 0.2)
kit.box("rgb_led", 1.2, 1.2, 0.8, -0.2, 2.35, BT, P["white"], 0.1)
{C6_PADS}
kit.part_anchor("mcu", -0.2, -1.4, BT + 2.4)
kit.part_anchor("usb", 0, 10.6, BT + 3.4)
kit.part_anchor("reset", -5.0, 2.35, BT + 2.0)
kit.part_anchor("boot", 4.0, 2.35, BT + 2.0)
kit.part_anchor("rgb", -0.2, 2.35, BT + 1.6)
kit.export()
'''

C6_SKETCH = """
// Cycle the WS2812 RGB LED on the ESP32-C6-Zero through red, green and blue, one colour a second.
// The LED data line is GPIO8 (Waveshare pinout chart: "WS2812 RGB LED used pin, GP8, DIN").
// rgbLedWrite() is the ESP32 Arduino core 3.x call for WS2812 LEDs, so no library is needed.

void setup() {
  Serial.begin(115200);
  Serial.println("ESP32-C6-Zero RGB test");
}

void loop() {
  rgbLedWrite(8, 40, 0, 0);
  delay(1000);
  rgbLedWrite(8, 0, 40, 0);
  delay(1000);
  rgbLedWrite(8, 0, 0, 40);
  delay(1000);
}
"""

C6_PINS = [
    pin("5V", "5V", "power", "5 V pad, top left, marked red as power on the pinout chart. The USB 5 V rail; USB supplies 5 V nominal. Do not feed it from a 3.3 V source.", volts=5.0),
    pin("GND", "GND", "gnd", "Ground pad under the 5V pad."),
    pin("3V3", "3V3", "power", "3V3(OUT) pad: the board's 3.3 V output (pinout chart, marked red as a power output). Do not feed 5 V into this pad.", volts=3.3),
    pin("GP0", "GP0", "analog", "GP0 (pinout chart: UART, PWM, I2S, ADC, I2C, SPI). An ADC input and a general I/O pin."),
    pin("GP1", "GP1", "analog", "GP1 (pinout chart: UART, PWM, I2S, ADC, I2C, SPI). An ADC input and a general I/O pin."),
    pin("GP2", "GP2", "analog", "GP2 (pinout chart: UART, PWM, I2S, ADC, I2C, SPI). An ADC input and a general I/O pin."),
    pin("GP3", "GP3", "analog", "GP3 (pinout chart: UART, PWM, I2S, ADC, I2C, SPI). An ADC input and a general I/O pin."),
    pin("GP4", "GP4", "strap", "GP4 (pinout chart: UART, PWM, I2S, ADC, I2C, SPI). The pinout chart lists it as an ADC pin; the wiki's UART example shorts GPIO4 and GPIO5. Strapping pin (ESP32-C6 datasheet): keep external loads off it during power-up."),
    pin("GP5", "GP5", "strap", "GP5 (pinout chart: UART, PWM, I2S, ADC, I2C, SPI). The wiki's UART example shorts GPIO4 and GPIO5 to loop data back. Strapping pin (ESP32-C6 datasheet): keep external loads off it during power-up."),
    pin("TX", "TX", "uart", "UART0 TX (pinout chart). The wiki's download steps select the UART method, so this UART carries the upload. Do not wire a module here while you upload."),
    pin("RX", "RX", "uart", "UART0 RX (pinout chart). The default serial receive line used by the upload path. Do not wire a module here while you upload."),
    pin("GP14", "GP14", "gpio", "GP14 (pinout chart: SPI, I2C, I2S, PWM, UART). A general I/O pin."),
    pin("GP15", "GP15", "strap", "GP15 (pinout chart: SPI, I2C, I2S, PWM, UART). Strapping pin (ESP32-C6 datasheet): keep external loads off it during power-up."),
    pin("GP18", "GP18", "gpio", "GP18 (pinout chart: SPI, I2C, I2S, PWM, UART). A general I/O pin."),
    pin("GP19", "GP19", "gpio", "GP19 (pinout chart: SPI, I2C, I2S, PWM, UART). A general I/O pin."),
    pin("GP20", "GP20", "gpio", "GP20 (pinout chart: SPI, I2C, I2S, PWM, UART). A general I/O pin."),
    pin("GP21", "GP21", "gpio", "GP21 (pinout chart: SPI, I2C, I2S, PWM, UART). A general I/O pin."),
    pin("GP22", "GP22", "gpio", "GP22 (pinout chart: SPI, I2C, I2S, PWM, UART). A general I/O pin."),
    pin("GP13", "GP13", "gpio", "GP13, on the underside test pad (back view of the pinout chart: UART, PWM, I2S, I2C, SPI). Reach it from below; it is not a castellated edge pad.", ["underside"]),
    pin("GP12", "GP12", "gpio", "GP12, on the underside test pad (back view of the pinout chart: UART, PWM, I2S, I2C, SPI). Reach it from below.", ["underside"]),
    pin("GP23", "GP23", "gpio", "GP23, on the underside test pad (back view of the pinout chart: UART, PWM, I2S, I2C, SPI). Reach it from below.", ["underside"]),
    pin("GP9", "GP9", "strap", "GP9 is the BOOT button line (pinout chart, marked BOOT). Held low at reset it enters the download mode. It is on an underside test pad.", ["underside"]),
    pin("GP8", "GP8", "strap", "GP8 drives the on-board WS2812 RGB LED (pinout chart: 'WS2812 RGB LED used pin'). Strapping pin (ESP32-C6 datasheet). It is on an underside test pad, so an external wire is hard to add.", ["underside", "WS2812"]),
    pin("GP7", "GP7", "gpio", "GP7 (pinout chart: UART, PWM, I2S, I2C, SPI). On an underside test pad.", ["underside"]),
    pin("GP6", "GP6", "analog", "GP6 (pinout chart: UART, PWM, I2S, ADC, I2C, SPI). An ADC pin on an underside test pad.", ["underside"]),
]

C6_DATA = dict(
    name="Waveshare ESP32-C6-Zero", category="board",
    summary="A thumb-sized ESP32-C6 board with a USB-C port, Wi-Fi 6, Bluetooth 5 and an RGB LED, with its GPIO on castellated pads.",
    interfaces=["GPIO", "UART", "I2C", "SPI", "I2S", "ADC", "PWM", "WiFi", "Bluetooth"],
    specs=[["Chip", "ESP32-C6FH4, RISC-V single core up to 160 MHz (wiki)"],
           ["Memory", "512 KB HP SRAM, 320 KB ROM, 4 MB flash (wiki)"],
           ["Wireless", "Wi-Fi 6, Bluetooth 5, IEEE 802.15.4 (Zigbee 3.0, Thread) (wiki)"],
           ["USB", "USB-C port for power, programming and serial (wiki)"],
           ["Logic level", "3.3 V (ESP32-C6 datasheet: 3.6 V absolute maximum on power input pins, table 5-1)"],
           ["RGB LED", "WS2812 on GPIO8 (pinout chart)"],
           ["Board", "18.00 x 23.50 mm (wiki dimension drawing)"]],
    pins=C6_PINS,
    parts=[part("mcu", "ESP32-C6 chip", "The Wi-Fi 6 and Bluetooth processor. It is in the middle of the board, on the front."),
           part("usb", "USB-C port", "Powers the board and carries the program upload and the serial monitor."),
           part("reset", "RST button", "Restarts the chip. Hold BOOT while you press RST to enter the download mode (wiki download steps)."),
           part("boot", "BOOT button", "Hold it while you press RST, then release RST and then BOOT, to put the board in download mode."),
           part("rgb", "RGB LED", "A WS2812 addressable LED on GPIO8. It is driven by its data line, not by a plain on/off pin.")],
    gotchas=["The chip is 3.3 V only. A 5 V sensor output on any GPIO will damage it: use a level shifter or a divider.",
             "The underside test pads (GP6, GP7, GP8, GP9, GP12, GP13, GP23) are not castellated edge pads. Solder to them from below or use a header.",
             "GP8 is the RGB LED data line and GP9 is the BOOT button line. Do not use them for a module unless you accept those roles.",
             "TX and RX are the default UART0 serial pins used by the USB serial link. A module wired there will fight the upload."],
    model_notes="Board outline (18.00 x 23.50 mm) is from the wiki's dimension drawing. The 18 front edge pads (5V, GND, 3V3, GP0 to GP5, TX, RX, GP14, GP15, GP18 to GP22) and their 2.54 mm pitch are read from the wiki's pinout chart and dimension drawing. The seven underside test pads are placed from the back view of the same drawing (mirrored to the top view; they are under the board in the model). Pin alternate functions are from the pinout chart. The chip, USB-C, buttons and RGB LED are simplified boxes placed by eye from the front photo, not from a dimension drawing. The board thickness (1.6 mm) is a standard PCB value, not from the wiki.",
    sources=[S("Waveshare wiki: ESP32-C6-Zero", WS_ESP32C6, "features, 4 MB flash, RGB LED, UART example and download steps"),
             S("Waveshare pinout chart (ESP32-C6-Zero)", PIC_C6_PIN, "front pad names and order, alternate functions, WS2812 on GP8, BOOT on GP9, 3V3(OUT) and 5V pads, underside pad names"),
             S("Waveshare dimension drawing (ESP32-C6-Zero)", PIC_C6_DIM, "18.00 x 23.50 mm outline, 1.59 mm and 2.54 mm pad rows, 5.37 mm underside pad column (back view mirrored)"),
             S("ESP32-C6 datasheet (Espressif)", C6_DS, "3.0 to 3.6 V supply range, 3.6 V absolute maximum on power pins, 512 KB SRAM and 4 MB flash ratings")],
    code=dict(title="Cycle the RGB LED on GPIO8", fqbn="esp32:esp32:esp32c6", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
emit("waveshare-esp32-c6-zero", C6_BUILD, C6_DATA, "rgb_cycle", C6_SKETCH)


# ---------------------------------------------------------------- RP2040-Tiny

TINY_LEFT = ["5V", "GND", "3V3", "GP29", "GP28", "GP27", "GP26", "GP15", "GP14"]
TINY_RIGHT = ["GP0", "GP1", "GP2", "GP3", "GP4", "GP5", "GP6", "GP7", "GP8"]
TINY_BOTTOM = ["GP13", "GP12", "GP11", "GP10", "GP9"]

tiny_pads = zero_pads(TINY_LEFT, TINY_RIGHT, TINY_BOTTOM)
TINY_PADS = pad_code(tiny_pads)

TINY_BUILD = f'''
"""Waveshare RP2040-Tiny. Units: mm. Z up, board bottom at z=0, the FPC connector end toward +Y, front face up.
Board 18.00 x 23.50 mm from the wiki dimension drawing (its side view gives 2.10 mm overall height with parts,
not used here). Pad rows (2.54 mm pitch), the front pad order and the bottom-row pads come from the wiki's
dimension and pinout drawings; the bottom row is placed by measurement on the drawing and is approximate.
The RP2040 chip, FPC connector and the small RGB LED are simplified boxes placed by eye.
The USB-C port is NOT on this board: it is on a separate adapter board that plugs in through the FPC."""
import kit, fam
kit.start()
P = kit.palette()
BT = {BT}
kit.box("pcb", {BOARD_W}, {BOARD_L}, BT, 0, 0, 0, kit.mat("pcb_tiny", {PCB}, 0, .5), 0.0)
kit.box("fpc", 5.0, 2.0, 1.8, -0.2, 10.4, BT, P["plastic"], 0.1)
kit.box("rp2040", 6.5, 6.5, 0.9, 2.3, -1.9, BT, P["ic"], 0.05)
fam.chip_text("RP2040", 0.9, 2.3, -1.9, BT + 0.91)
kit.box("rgb_led", 1.0, 1.0, 0.6, 3.6, -8.1, BT, P["white"], 0.1)
{TINY_PADS}
kit.part_anchor("mcu", 2.3, -1.9, BT + 2.0)
kit.part_anchor("fpc", -0.2, 10.4, BT + 2.6)
kit.part_anchor("rgb", 3.6, -8.1, BT + 1.4)
kit.export()
'''

TINY_SKETCH = """
// Cycle the WS2812 RGB LED on the RP2040-Tiny through red, green and blue, one colour a second.
// The LED data line is GP16 (Waveshare pinout drawing "WS2812 RGB LED used pins: GP16, DIN" and the
// RP2040-Tiny schematic: GPIO16 to the WS2812B DIN net). GP16 is not on a castellated pad.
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

TINY_PINS = [
    pin("5V", "5V", "power", "5 V pad, top left (red power key on the pinout drawing). The board takes 5 V from its USB adapter; check the RP2040-Tiny schematic before feeding it from anything else.", volts=5.0),
    pin("GND", "GND", "gnd", "Ground pad under the 5V pad."),
    pin("3V3", "3V3", "power", "3V3 pad: the board's 3.3 V rail (pinout drawing, red power key; the RP2040 runs from 3.3 V on the schematic). Do not feed 5 V into it.", volts=3.3),
    pin("GP29", "GP29", "analog", "GP29, ADC3 (pinout drawing). On the Raspberry Pi Pico this pin reads VSYS/3 (Pico datasheet); check the RP2040-Tiny schematic before using it for that."),
    pin("GP28", "GP28", "analog", "GP28, ADC2 (pinout drawing). A 12-bit analog input on the RP2040."),
    pin("GP27", "GP27", "analog", "GP27, ADC1, I2C1 SCL (pinout drawing). A 12-bit analog input and I2C1 clock."),
    pin("GP26", "GP26", "analog", "GP26, ADC0, I2C1 SDA (pinout drawing). A 12-bit analog input and I2C1 data."),
    pin("GP15", "GP15", "gpio", gp_text(15, "The drawing lists SPI1 TX and I2C1 SCL.")),
    pin("GP14", "GP14", "gpio", gp_text(14, "The drawing lists SPI1 SCK and I2C1 SDA.")),
    pin("GP0", "GP0", "gpio", gp_text(0, "Default UART0 TX.")),
    pin("GP1", "GP1", "gpio", gp_text(1, "Default UART0 RX.")),
    pin("GP2", "GP2", "gpio", gp_text(2)),
    pin("GP3", "GP3", "gpio", gp_text(3)),
    pin("GP4", "GP4", "gpio", gp_text(4)),
    pin("GP5", "GP5", "gpio", gp_text(5)),
    pin("GP6", "GP6", "gpio", gp_text(6)),
    pin("GP7", "GP7", "gpio", gp_text(7)),
    pin("GP8", "GP8", "gpio", gp_text(8)),
    pin("GP13", "GP13", "gpio", gp_text(13, "On the bottom edge.")),
    pin("GP12", "GP12", "gpio", gp_text(12, "On the bottom edge.")),
    pin("GP11", "GP11", "gpio", gp_text(11, "On the bottom edge.")),
    pin("GP10", "GP10", "gpio", gp_text(10, "On the bottom edge.")),
    pin("GP9", "GP9", "gpio", gp_text(9, "On the bottom edge.")),
]

TINY_DATA = dict(
    name="Waveshare RP2040-Tiny", category="board",
    summary="A small RP2040 board with 20 GPIO on castellated pads and a WS2812 RGB LED. Its USB-C port is on a separate adapter that plugs into an 8-pin FPC connector.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM", "PIO"],
    specs=[["Processor", "RP2040, dual Arm Cortex-M0+ (wiki)"],
           ["Memory", "264 KB SRAM, 2 MB onboard flash (wiki)"],
           ["GPIO", "20 multi-function pins on the pads (wiki)"],
           ["USB", "Onboard 8-pin FPC connector; USB Type-C is on the adapter board (wiki)"],
           ["Logic level", "3.3 V (the RP2040 IO supply, IOVDD 3.3 V; RP2040 datasheet)"],
           ["RGB LED", "WS2812B on GP16 (pinout drawing and schematic)"],
           ["Board", "18.00 x 23.50 mm (wiki dimension drawing)"]],
    pins=TINY_PINS,
    parts=[part("mcu", "RP2040 chip", "The processor, on the front of the board, under the FPC connector."),
           part("fpc", "FPC connector", "An 8-pin ribbon connector. The USB-C adapter board cable plugs in here."),
           part("rgb", "RGB LED", "A WS2812B addressable LED on GP16. It is driven by its data line.")],
    gotchas=["The pads are 3.3 V logic. A 5 V sensor output on a GPIO needs a level shifter or a divider.",
             "There is no USB-C port on the board. Power and programming need the separate adapter board on the FPC connector.",
             "GP16 (the RGB LED data line) is not on a pad. Do not plan a module on it.",
             "GP24 and GP25 are user-mode selection pads on the top edge (pinout drawing); they are not modelled here."],
    model_notes="The board outline (18.00 x 23.50 mm), the 2.54 mm pad pitch and the left and right pad rows are from the wiki's dimension drawing. The pad names and order come from the pinout drawing. The bottom-row pad positions are measured on the dimension drawing and are approximate (within about 0.5 mm). The RP2040 chip, FPC connector and RGB LED are simplified boxes placed by eye. The board thickness (1.6 mm) is a standard PCB value, not from the wiki; the wiki's 2.10 mm height includes parts on top. The USB adapter is not modelled.",
    sources=[S("Waveshare wiki: RP2040-Tiny", WS_TINY, "features, 264 KB SRAM and 2 MB flash, 20 GPIO, FPC connector with the USB adapter"),
             S("Waveshare pinout drawing (RP2040-Tiny)", PIC_TINY, "pad names and order, ADC and I2C/SPI/UART alternates, WS2812 on GP16"),
             S("Waveshare dimension drawing (RP2040-Tiny)", DIM_TINY, "18.00 x 23.50 mm, 1.38 mm edge offset, 2.54 mm pitch, bottom pad row"),
             S("RP2040-Tiny schematic (PDF)", TINY_SCH, "GPIO16 to the WS2812B DIN net, 3V3 and VSYS nets, the FPC connector"),
             S("RP2040 datasheet", "https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf", "RP2040 IOVDD 3.3 V and the GPIO voltage rule (ADC pins must not exceed IOVDD + 0.3 V)")],
    code=dict(title="Cycle the RGB LED on GP16", fqbn="rp2040:rp2040:generic", libraries=["Adafruit NeoPixel"]),
    max_input_v=3.3, logic_v=3.3,
)
emit("waveshare-rp2040-tiny", TINY_BUILD, TINY_DATA, "rgb_cycle", TINY_SKETCH)


# ---------------------------------------------------------------- RP2350-Zero

RP2350_BOTTOM = ["GP13", "GP12", "GP11", "GP10", "GP9"]
rp2350_pads = zero_pads(TINY_LEFT, TINY_RIGHT, RP2350_BOTTOM)
RP2350_PADS = pad_code(rp2350_pads)

RP2350_BUILD = f'''
"""Waveshare RP2350-Zero. Units: mm. Z up, board bottom at z=0, USB-C end toward +Y, front face up.
Board 18.00 x 23.50 mm from the wiki dimension drawing. Pad rows (2.54 mm pitch) and the front pad order are
from the wiki's pinout drawing and the dimension drawing; the bottom-row pad positions are measured on the
dimension drawing and are approximate. The RP2350 chip, the USB-C shell and the BOOT and RUN buttons are
simplified boxes placed by eye. The WS2812 LED and the pads on the back (GP17 to GP25) are not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = {BT}
kit.box("pcb", {BOARD_W}, {BOARD_L}, BT, 0, 0, 0, kit.mat("pcb_rp2350_zero", {PCB}, 0, .5), 0.0)
kit.box("usb_c", 8.9, 7.4, 3.2, 0, 10.6, BT, P["steel"], 0.8)
kit.box("boot_btn", 2.2, 2.2, 1.4, -4.6, -2.9, BT, P["steel"], 0.2)
kit.box("run_btn", 2.2, 2.2, 1.4, 4.6, -2.9, BT, P["steel"], 0.2)
kit.box("rp2350", 7.0, 7.0, 0.9, 0, -6.0, BT, P["ic"], 0.05)
fam.chip_text("RP2350", 0.9, 0, -6.0, BT + 0.91)
{RP2350_PADS}
kit.part_anchor("mcu", 0, -6.0, BT + 2.0)
kit.part_anchor("usb", 0, 10.6, BT + 2.6)
kit.part_anchor("boot", -4.6, -2.9, BT + 2.0)
kit.part_anchor("run", 4.6, -2.9, BT + 2.0)
kit.export()
'''

RP2350_SKETCH = """
// Cycle the WS2812 RGB LED on the RP2350-Zero through red, green and blue, one colour a second.
// The core's variant file (arduino-pico 6.5.0, variants/waveshare_rp2350_zero/pins_arduino.h) defines
// PIN_NEOPIXEL as GP16, which matches the Waveshare pinout drawing ("WS2812 RGB LED used pin: GP16").
// Library: Adafruit NeoPixel (Library Manager name).

#include <Adafruit_NeoPixel.h>

Adafruit_NeoPixel pixel(1, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800);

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

RP2350_PINS = [
    pin("5V", "5V", "power", "5 V pad, top left (red power key on the pinout drawing). It is the USB 5 V rail; USB supplies 5 V nominal. Do not feed it from a 3.3 V source.", volts=5.0),
    pin("GND", "GND", "gnd", "Ground pad under the 5V pad."),
    pin("3V3", "3V3", "power", "3V3 pad: the board's 3.3 V rail (red power key on the pinout drawing). Do not feed 5 V into it.", volts=3.3),
    pin("GP29", "GP29", "analog", "GP29, ADC3 (pinout drawing)."),
    pin("GP28", "GP28", "analog", "GP28, ADC2 (pinout drawing)."),
    pin("GP27", "GP27", "analog", "GP27, ADC1, I2C1 SCL (pinout drawing)."),
    pin("GP26", "GP26", "analog", "GP26, ADC0, I2C1 SDA (pinout drawing)."),
    pin("GP15", "GP15", "gpio", gp_text(15, "The drawing lists SPI1 TX and I2C1 SCL.")),
    pin("GP14", "GP14", "gpio", gp_text(14, "The drawing lists SPI1 SCK and I2C1 SDA.")),
    pin("GP0", "GP0", "gpio", gp_text(0, "Default UART0 TX.")),
    pin("GP1", "GP1", "gpio", gp_text(1, "Default UART0 RX.")),
    pin("GP2", "GP2", "gpio", gp_text(2)),
    pin("GP3", "GP3", "gpio", gp_text(3)),
    pin("GP4", "GP4", "gpio", gp_text(4)),
    pin("GP5", "GP5", "gpio", gp_text(5)),
    pin("GP6", "GP6", "gpio", gp_text(6)),
    pin("GP7", "GP7", "gpio", gp_text(7)),
    pin("GP8", "GP8", "gpio", gp_text(8)),
    pin("GP13", "GP13", "gpio", gp_text(13, "On the bottom edge.")),
    pin("GP12", "GP12", "gpio", gp_text(12, "On the bottom edge.")),
    pin("GP11", "GP11", "gpio", gp_text(11, "On the bottom edge.")),
    pin("GP10", "GP10", "gpio", gp_text(10, "On the bottom edge.")),
    pin("GP9", "GP9", "gpio", gp_text(9, "On the bottom edge.")),
]

RP2350_DATA = dict(
    name="Waveshare RP2350-Zero", category="board",
    summary="A thumb-sized RP2350 board with a USB-C port, 20 GPIO on its pads and a WS2812 RGB LED. The same pad layout as the RP2040-Zero, with the newer RP2350 chip.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM", "PIO"],
    specs=[["Processor", "RP2350A, dual Cortex-M33 plus dual Hazard3 RISC-V, up to 150 MHz (wiki)"],
           ["Memory", "520 KB SRAM, 4 MB onboard flash (wiki)"],
           ["GPIO", "29 on the chip, 20 led out to the pads (wiki)"],
           ["Logic level", "3.3 V IO supply (RP2350 datasheet: IOVDD 3.63 V absolute maximum)"],
           ["RGB LED", "WS2812 on GP16 (pinout drawing; PIN_NEOPIXEL in the core variant file)"],
           ["Board", "18.00 x 23.50 mm (wiki dimension drawing)"]],
    pins=RP2350_PINS,
    parts=[part("mcu", "RP2350A chip", "The processor, on the front of the board, under the USB-C port area."),
           part("usb", "USB-C port", "Powers the board and carries the program upload and the serial link."),
           part("boot", "BOOT button", "Hold it while you plug in USB to start the drag-and-drop bootloader."),
           part("run", "RUN button", "Resets the chip. Pressing BOOT and RUN together is the bootloader entry on the wiki.")],
    gotchas=["The pads are 3.3 V logic. A 5 V sensor output on a GPIO needs a level shifter or a divider.",
             "GP0 and GP1 are the default UART0 pins used by the USB serial link. A module wired there will fight the upload.",
             "GP16 (the RGB LED data line) is not on a pad. GP17 to GP25 are on the back of the board and are not modelled.",
             "The RP2350 IO is 3.3 V. Its absolute maximum for standard pins is IOVDD + 0.5 V, but the design limit used here is 3.3 V."],
    model_notes="The board outline (18.00 x 23.50 mm) and the 2.54 mm pad pitch are from the wiki's dimension drawing. The front pad names, their order and the alternate functions are from the pinout drawing. The bottom-row pad positions are measured on the dimension drawing (approximate). The USB-C shell, the two buttons and the RP2350 chip are simplified boxes placed by eye. The board thickness (1.6 mm) is a standard PCB value, not from the wiki. The WS2812 LED and the back-side pads GP17 to GP25 are not modelled.",
    sources=[S("Waveshare wiki: RP2350-Zero", WS_RP2350Z, "features, 520 KB SRAM, 4 MB flash, 29 GPIO with 20 led out, boot and run buttons"),
             S("Waveshare pinout drawing (RP2350-Zero)", PIC_RP2350Z, "front pad names and order, alternate functions, WS2812 on GP16, back-side pad list"),
             S("Waveshare dimension drawing (RP2350-Zero)", DIM_RP2350Z, "18.00 x 23.50 mm outline, 1.59 mm edge offset, 2.54 mm pitch, bottom pad row"),
             S("Arduino-Pico core variant file (waveshare_rp2350_zero)", CORE_VAR + "waveshare_rp2350_zero/pins_arduino.h", "PIN_NEOPIXEL is GP16 and the I2C0 pins are GP4 and GP5, matching the drawing"),
             S("RP2350 datasheet (Raspberry Pi)", RP2350_DS, "IO supply and absolute maximum ratings for standard GPIO (table 1680)")],
    code=dict(title="Cycle the RGB LED on GP16", fqbn="rp2040:rp2040:waveshare_rp2350_zero", libraries=["Adafruit NeoPixel"]),
    max_input_v=3.3, logic_v=3.3,
)
emit("waveshare-rp2350-zero", RP2350_BUILD, RP2350_DATA, "rgb_cycle", RP2350_SKETCH)


# ---------------------------------------------------------------- Pico-format boards (21 x 51 mm)

# Front view, USB at the top. The Waveshare RP2040-Plus and RP2040-LCD-0.96 pinout drawings are the BACK view
# (mirrored: their pin 1 is at the top right), so the columns are re-read here for the front.
# Left column = pins 1-20 top to bottom. Right column = pins 40-21 top to bottom:
# 40 VBUS, 39 VSYS, 38 GND, 37 3V3_EN, 36 3V3, 35 ADC_VREF, 34 GP28, 33 AGND, 32 GP27, 31 GP26, 30 RUN,
# 29 GP22, 28 GND, 27 GP21, 26 GP20, 25 GP19, 24 GP18, 23 GND, 22 GP17, 21 GP16.
# GP23, GP24 and GP25 are not on the 40-pin header.
PICO_SWD = [("SWCLK", -2.54), ("GND_9", 0.0), ("SWDIO", 2.54)]
PLUS_LEFT = ["GP0", "GP1", "GND_1", "GP2", "GP3", "GP4", "GP5", "GND_2", "GP6", "GP7",
             "GP8", "GP9", "GND_3", "GP10", "GP11", "GP12", "GP13", "GND_4", "GP14", "GP15"]
PLUS_RIGHT = ["VBUS", "VSYS", "GND_5", "3V3_EN", "3V3", "ADC_VREF", "GP28", "AGND", "GP27", "GP26",
              "RUN", "GP22", "GND_6", "GP21", "GP20", "GP19", "GP18", "GND_7", "GP17", "GP16"]
# Pico-format pin text shared by the RP2040 boards (pin numbers from the drawing).
PICO_PIN_NOTES = {
    "VBUS": ("power", dict(volts=5.0), "VBUS: the USB 5 V input (pinout drawing: power). "),
    "VSYS": ("lead", {}, "VSYS: the main system power input (pinout drawing: power). Waveshare does not state an input range for this board on its wiki, so none is given here: read the board's schematic and regulator datasheet before feeding it anything other than USB power."),
    "3V3": ("power", dict(volts=3.3), "3V3(OUT): the 3.3 V output of the on-board regulator (pinout drawing). Waveshare does not state how much current it can supply, so keep external loads small."),
    "3V3_EN": ("ctl", {}, "3V3_EN: the regulator enable (pinout drawing: system control). Short it to GND to switch the 3.3 V off."),
    "ADC_VREF": ("analog", {}, "ADC_VREF: the ADC supply and reference voltage, generated on the board (pinout drawing). Do not load it with an external supply."),
    "AGND": ("gnd", {}, "AGND: analogue ground for the ADC (pinout drawing). "),
    "RUN": ("ctl", {}, "RUN: the RP2040 enable pin, with an internal pull-up to 3.3 V of about 50 kOhm. Short it to GND to reset the chip (RP2040 datasheet)."),
    "GND": ("gnd", {}, "Ground pin."),
}


def pico_pins(left, right, swd=False, lcd=False, plus=False):
    """Build the pin list for a Pico-format board from its front-view left and right columns."""
    pins = []
    seen = set()
    for pid in left + right:
        if pid in seen:
            continue
        seen.add(pid)
        if pid.startswith("GND"):
            pins.append(pin(pid, "GND", "gnd", "Ground pin (pinout drawing). Several ground pins are on the board; any one will do."))
            continue
        if pid in PICO_PIN_NOTES:
            kind, kw, text = PICO_PIN_NOTES[pid]
            pins.append(pin(pid, pid, kind, text, **kw))
            continue
        n = int(pid[2:])
        kind = "analog" if n in (26, 27, 28) else "gpio"
        extra = ""
        if lcd and n in (8, 9, 10, 11, 12, 25):
            extra = {8: "LCD_DC (the LCD data/command select). ", 9: "LCD_CS (LCD chip select). ",
                     10: "LCD_CLK (LCD SPI clock). ", 11: "LCD_DIN (LCD SPI data in). ",
                     12: "LCD_RST (LCD reset). ", 25: "LCD_BL (LCD backlight, PWM). "}[n]
        tail = extra + "Not used by the on-board LCD; free for your project." if (lcd and n not in (8, 9, 10, 11, 12, 25)) else extra
        pins.append(pin(pid, pid, kind, gp_text(n, tail).strip()))
    if swd:
        for name, _x in PICO_SWD:
            if name == "GND_9":
                pins.append(pin("GND_9", "GND", "gnd", "Ground pad on the debug row (pinout drawing: SWCLK, GND, SWDIO). Use it for SWD probes."))
            elif name == "SWCLK":
                pins.append(pin("SWCLK", "SWCLK", "ctl", "SWCLK: the serial-wire debug clock pad (pinout drawing: debugging). Connect it to a debug probe only."))
            else:
                pins.append(pin("SWDIO", "SWDIO", "ctl", "SWDIO: the serial-wire debug data pad (pinout drawing: debugging). Connect it to a debug probe only."))
    return pins


def pico_build(title_doc, left, right, swd, usb_x, chip_y, btns, extra_boxes, extra_parts, name_pcb, pins_for_pads):
    pads = pico_pads(left, right, swd=[(n, x) for n, x in PICO_SWD] if swd else None)
    pads_code = pad_code(pads)
    chip_label = "ESP32-S3" if name_pcb.startswith("esp32") else "RP2040"
    btn_lines = "\n".join(
        f'kit.box("{b_id}", 2.2, 2.2, 1.4, {x}, {y}, BT, P["steel"], 0.2)' for b_id, x, y in btns)
    box_lines = "\n".join(extra_boxes)
    part_lines_ = "\n".join(extra_parts)
    return f'''
"""{title_doc} Units: mm. Z up, board bottom at z=0, USB end toward +Y, front face up.
Board 21.00 x 51.00 mm from the wiki dimension drawing; the 17.78 mm row spacing, 2.54 mm pitch and the 1.37 mm
end offset are from the same drawing. Pin names and their order are the Pico footprint, read from the wiki's
pinout drawing (which is the back view, mirrored here to the front). The USB shell, the chip, the buttons and
the parts on top are simplified boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = {BT}
kit.box("pcb", {PICO_W}, {PICO_L}, BT, 0, 0, 0, kit.mat("pcb_{name_pcb}", {PCB}, 0, .5), 0.0)
kit.box("usb_c", 8.95, 7.0, 3.2, {usb_x}, 24.0, BT, P["steel"], 0.8)
kit.box("mcu", 7.0, 7.0, 0.9, 0, {chip_y}, BT, P["ic"], 0.05)
fam.chip_text("{chip_label}", 0.9, 0, {chip_y}, BT + 0.91)
{btn_lines}
{box_lines}
{pads_code}
kit.part_anchor("mcu", 0, {chip_y}, BT + 2.0)
kit.part_anchor("usb", {usb_x}, 24.0, BT + 2.6)
kit.part_anchor("boot", -4.5, 16.0, BT + 2.0)
kit.part_anchor("reset", 4.5, 16.0, BT + 2.0)
{part_lines_}
kit.export()
'''


# ---- RP2040-Plus

PLUS_BUILD = pico_build(
    "Waveshare RP2040-Plus.", PLUS_LEFT, PLUS_RIGHT, True, -0.5, -4.0,
    [("boot_btn", -4.5, 16.0), ("reset_btn", 4.5, 16.0)], [], [],
    "rp2040_plus", None)

PLUS_SKETCH = """
// Blink the on-board LED and scan the I2C0 bus on the RP2040-Plus.
// The core variant file (arduino-pico 6.5.0, variants/waveshare_rp2040_plus/pins_arduino.h) defines the LED
// as GP25 (PIN_LED) and the I2C0 pins as GP8 (SDA) and GP9 (SCL), which match the pinout drawing.
// No library is used: Wire is part of the core.

#include <Wire.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Wire.begin();
  Serial.println("RP2040-Plus I2C scan on GP8 (SDA) and GP9 (SCL)");
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  Serial.print("devices: ");
  Serial.println(found);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
"""

PLUS_PINS = pico_pins(PLUS_LEFT, PLUS_RIGHT, swd=True, plus=True)
PLUS_PARTS = [part("mcu", "RP2040 chip", "The processor. It sits on the board near the middle; the BOOT and RESET buttons are near the USB port."),
              part("usb", "USB-C port", "Powers the board and carries the program upload and the serial monitor."),
              part("boot", "BOOT button", "Hold it while you plug in USB to start the drag-and-drop bootloader."),
              part("reset", "RESET button", "Restarts the chip.")]

PLUS_DATA = dict(
    name="Waveshare RP2040-Plus", category="board",
    summary="A Pico-format RP2040 board (21 x 51 mm) with USB-C, 16 MB or 4 MB flash and a LiPo battery connector, in the same 40-pin layout as the Raspberry Pi Pico.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM", "PIO"],
    specs=[["Processor", "RP2040, dual Arm Cortex-M0+ (wiki)"],
           ["Memory", "264 KB SRAM and 4 MB or 16 MB onboard flash, depending on version (wiki)"],
           ["GPIO", "26 multi-function GPIO on the pads (wiki: 26 x multi-function GPIO)"],
           ["USB", "USB Type-C (wiki)"],
           ["Battery", "BAT connector on the board (drawing); Waveshare gives no VSYS range"],
           ["Board", "21.00 x 51.00 mm, 17.78 mm row spacing (wiki dimension drawing)"]],
    pins=PLUS_PINS,
    parts=PLUS_PARTS,
    gotchas=["The pads are 3.3 V logic. GP26 to GP28 are ADC inputs that must not go above IOVDD plus about 0.3 V (RP2040 datasheet).",
             "The user LED is on GP25 (core variant file), which is not on the 40-pin header. The sketch uses LED_BUILTIN.",
             "Waveshare does not publish a VSYS range for this board; do not assume the Raspberry Pi Pico figure. Do not feed 5 V into a 3V3 pin: 3V3 is an output.",
             "Pin 1 is at the top left of the front view. The wiki's pinout drawing is the back view, so its numbers look mirrored."],
    model_notes="Board outline (21.00 x 51.00 mm), the 17.78 mm row spacing, the 2.54 mm pitch and the 1.37 mm end offset are from the wiki's dimension drawing. The pin names and order are from the pinout drawing, which is the back view: it is mirrored here so pin 1 sits at the top left of the front view (the same convention as the drawing's own size photo). The SWD pads are placed at the bottom edge by eye (approximate). The USB shell, the chip, the buttons and the battery connector are simplified boxes placed by eye. The board thickness (1.6 mm) is a standard PCB value, not from the wiki.",
    sources=[S("Waveshare wiki: RP2040-Plus", WS_PLUS, "features, flash options, 26 multi-function GPIO, USB Type-C"),
             S("Waveshare pinout drawing (RP2040-Plus, back view)", PIC_PLUS, "pin names and order (mirrored to the front), ADC, I2C, SPI and UART alternates, SWD pads"),
             S("Waveshare dimension drawing (RP2040-Plus)", DIM_PLUS, "21.00 x 51.00 mm, 17.78 mm row spacing, 2.54 mm pitch, 1.37 mm end offset"),
             S("Arduino-Pico core variant file (waveshare_rp2040_plus)", CORE_VAR + "waveshare_rp2040_plus/pins_arduino.h", "PIN_LED is GP25, I2C0 on GP8 and GP9"),
             S("RP2040 datasheet", "https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf", "GPIO26-29 ADC voltage rule (RP2040 chip)")],
    code=dict(title="Blink LED and scan I2C0", fqbn="rp2040:rp2040:waveshare_rp2040_plus", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
emit("waveshare-rp2040-plus", PLUS_BUILD, PLUS_DATA, "led_i2c_scan", PLUS_SKETCH)


# ---- RP2040-LCD-0.96

LCD_BOX = ['kit.box("lcd_0_96", 13.5, 28.0, 1.4, 0, -2.35, BT, kit.mat("lcd_glass", (0.03, 0.04, 0.07), 0, .2), 0.0)']

LCD_BUILD = pico_build(
    "Waveshare RP2040-LCD-0.96.", PLUS_LEFT, PLUS_RIGHT, True, -0.1, -20.0,
    [("boot_btn", -4.5, 16.0), ("reset_btn", 4.5, 16.0)], LCD_BOX,
    ['kit.part_anchor("lcd", 0, -2.35, BT + 1.6)'],
    "rp2040_lcd096", None)

LCD_SKETCH = """
// Fade the LCD backlight on the RP2040-LCD-0.96 up and down, without a display library.
// The core variant file (arduino-pico 6.5.0, variants/waveshare_rp2040_lcd_0_96/pins_arduino.h) defines
// PIN_LCD_BL as GP25, matching the pinout drawing ("LCD_BL").
// The LCD controller is an ST7735S (the wiki links its datasheet); this sketch does not talk to it.

void setup() {
  Serial.begin(115200);
  analogWriteRange(255);
  Serial.println("Backlight fade on GP25 (LCD_BL)");
}

void loop() {
  for (int level = 0; level <= 255; level += 5) {
    analogWrite(PIN_LCD_BL, level);
    delay(20);
  }
  for (int level = 255; level >= 0; level -= 5) {
    analogWrite(PIN_LCD_BL, level);
    delay(20);
  }
}
"""

LCD_PINS = pico_pins(PLUS_LEFT, PLUS_RIGHT, swd=True, lcd=True)

LCD_DATA = dict(
    name="Waveshare RP2040-LCD-0.96", category="board",
    summary="A Pico-format RP2040 board (21 x 51 mm) with a 0.96-inch 160 x 80 colour LCD on the front, the LCD wired to GP8 to GP12 and GP25.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM", "PIO", "LCD"],
    specs=[["Processor", "RP2040, dual Arm Cortex-M0+ (wiki)"],
           ["Memory", "264 KB SRAM, 2 MB onboard flash (wiki)"],
           ["Display", "0.96-inch 160 x 80 pixel, 65K colour IPS LCD (wiki); controller ST7735S (datasheet linked on the wiki)"],
           ["LCD pins", "GP8 DC, GP9 CS, GP10 CLK, GP11 DIN, GP12 RST, GP25 backlight (pinout drawing and schematic)"],
           ["USB", "USB-C (wiki)"],
           ["Board", "21.00 x 51.00 mm (wiki dimension drawing); LCD 13.50 x 28.00 mm (dimension drawing)"]],
    pins=LCD_PINS,
    parts=[part("mcu", "RP2040 chip", "The processor. The real chip sits on the back of this board; the model shows its marker below the LCD on the front."),
           part("usb", "USB-C port", "Powers the board and carries the program upload and the serial monitor."),
           part("lcd", "0.96-inch LCD", "The 160 x 80 colour display on the front, driven from GP8 to GP12 and GP25."),
           part("boot", "BOOT button", "Hold it while you plug in USB to start the drag-and-drop bootloader."),
           part("reset", "RESET button", "Restarts the chip.")],
    gotchas=["GP8 to GP12 and GP25 are used by the LCD. A module on those pins will fight the display.",
             "The LCD backlight is on GP25 (core variant file: PIN_LCD_BL). GP25 is not on the 40-pin header, so it cannot be wired from outside.",
             "The pads are 3.3 V logic. GP26 to GP28 are ADC inputs that must not go above IOVDD plus about 0.3 V.",
             "The LCD controller needs its own initialisation over SPI; the example here only drives the backlight."],
    model_notes="Board outline (21.00 x 51.00 mm) and the 17.78 mm row spacing are from the wiki's dimension drawing. The LCD outline (13.50 x 28.00 mm) and its position on the front are from the same drawing; its thickness (1.4 mm) is approximate. The pin names and order come from the pinout drawing, which is the back view: it is mirrored so pin 1 sits at the top left of the front view. The LCD pin functions are from the drawing's LCD key and checked against the core variant file and the schematic. The battery connector, the SWD pads (approximate) and the USB shell are simplified or omitted. The board thickness (1.6 mm) is a standard PCB value.",
    sources=[S("Waveshare wiki: RP2040-LCD-0.96", WS_LCD, "features, 0.96-inch 160 x 80 LCD, 2 MB flash, 26 GPIO"),
             S("Waveshare pinout drawing (RP2040-LCD-0.96, back view)", PIC_LCD, "pin names and order (mirrored to the front), the LCD pin key GP8 to GP12 and GP25"),
             S("Waveshare dimension drawing (RP2040-LCD-0.96)", DIM_LCD, "21.00 x 51.00 mm board, 13.50 x 28.00 mm LCD and its position"),
             S("RP2040-LCD-0.96 schematic (PDF)", LCD_SCH, "the 0.96-inch LCD net names DC, RST, CS, BL and the GP8 to GP12 wiring"),
             S("Arduino-Pico core variant file (waveshare_rp2040_lcd_0_96)", CORE_VAR + "waveshare_rp2040_lcd_0_96/pins_arduino.h", "PIN_LCD_DC 8, PIN_LCD_CS 9, PIN_LCD_SCLK 10, PIN_LCD_MOSI 11, PIN_LCD_RST 12, PIN_LCD_BL 25"),
             S("RP2040 datasheet", "https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf", "GPIO26-29 ADC voltage rule (RP2040 chip)")],
    code=dict(title="Fade the LCD backlight on GP25", fqbn="rp2040:rp2040:waveshare_rp2040_lcd_0_96", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
emit("waveshare-rp2040-lcd-0-96", LCD_BUILD, LCD_DATA, "backlight_fade", LCD_SKETCH)


# ---- ESP32-S3-Pico (Pico format; the drawing is the back view, mirrored here)

S3_LEFT = ["GP11", "GP12", "GND_1", "GP13", "GP14", "GP15", "GP16", "GND_2", "GP17", "GP18",
           "GP33", "GP34", "GND_3", "GP35", "GP36", "GP37", "GP38", "GND_4", "GP39", "GP40"]
S3_RIGHT = ["VBUS", "VSYS", "GND_5", "3V3_EN", "3V3", "GP10", "GP9", "GND_6", "GP8", "GP7",
            "RUN", "GP6", "GND_7", "GP5", "GP4", "GP2", "GP1", "GND_8", "GP41", "GP42"]
S3_ADC = {"GP10": "ADC1_CH9", "GP9": "ADC1_CH8", "GP8": "ADC1_CH7", "GP7": "ADC1_CH6", "GP6": "ADC1_CH5",
          "GP5": "ADC1_CH4", "GP4": "ADC1_CH3", "GP2": "ADC1_CH1", "GP1": "ADC1_CH0"}


# The ESP32-S3-Pico shares the Pico header layout but not the RP2040: its power/control pins get their own text.
S3_PIN_NOTES = {
    "VBUS": ("power", dict(volts=5.0), "VBUS: the USB 5 V input (pinout drawing: power)."),
    "VSYS": PICO_PIN_NOTES["VSYS"],
    "3V3": PICO_PIN_NOTES["3V3"],
    "3V3_EN": ("ctl", {}, "3V3_EN: the 3.3 V regulator enable (pinout drawing: system control). The wiki does not give its pull-up or level, so check the schematic before driving it."),
    "RUN": ("ctl", {}, "RUN: labelled RUN on the pinout drawing, in the position the Pico uses for its reset pin. The wiki does not say which ESP32-S3 signal it connects to; check the schematic before using it."),
}


def s3_pins():
    pins = []
    seen = set()
    for pid in S3_LEFT + S3_RIGHT:
        if pid in seen:
            continue
        seen.add(pid)
        if pid.startswith("GND"):
            pins.append(pin(pid, "GND", "gnd", "Ground pin (pinout drawing). Several ground pins are on the board; any one will do."))
        elif pid in S3_PIN_NOTES:
            kind, kw, text = S3_PIN_NOTES[pid]
            pins.append(pin(pid, pid, kind, text, **kw))
        elif pid in PICO_PIN_NOTES:
            kind, kw, text = PICO_PIN_NOTES[pid]
            pins.append(pin(pid, pid, kind, text, **kw))
        elif pid in S3_ADC:
            pins.append(pin(pid, pid, "analog", f"{pid}: {S3_ADC[pid]} on the ADC1 unit (pinout drawing). Any GPIO can also be routed to SPI, I2C, UART or PWM through the GPIO matrix (wiki)."))
        else:
            pins.append(pin(pid, pid, "gpio", f"{pid}: a general I/O pin (pinout drawing). Any GPIO can be routed to SPI, I2C, UART or PWM through the GPIO matrix (wiki)."))
    return pins


S3_BUILD = pico_build(
    "Waveshare ESP32-S3-Pico.", S3_LEFT, S3_RIGHT, False, -0.1, -2.0,
    [("boot_btn", -4.5, 16.0), ("reset_btn", 4.5, 16.0)], [], [],
    "esp32s3_pico", None)

S3_SKETCH = """
// Read the ADC1 channel on GPIO1 (ADC1_CH0 in the pinout drawing) and print the value once a second.
// No library is used. Connect a voltage between 0 V and 3.3 V to GPIO1 and GND.

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}

void loop() {
  int raw = analogRead(1);
  Serial.print("GPIO1 raw ADC: ");
  Serial.println(raw);
  delay(1000);
}
"""

S3_PINS = s3_pins()

S3_DATA = dict(
    name="Waveshare ESP32-S3-Pico", category="board",
    summary="A Pico-format ESP32-S3 board (21 x 51 mm) with USB-C, Wi-Fi, Bluetooth, 16 MB flash and 2 MB PSRAM, in the same 40-pin layout as the Raspberry Pi Pico.",
    interfaces=["GPIO", "I2C", "SPI", "UART", "ADC", "PWM", "WiFi", "Bluetooth"],
    specs=[["Chip", "ESP32-S3R2 (wiki: 2.4 GHz Wi-Fi and Bluetooth 5 LE)"],
           ["Memory", "512 KB SRAM, 2 MB PSRAM, 16 MB flash (wiki)"],
           ["USB", "USB Type-C, with a CH343 USB-UART chip (wiki)"],
           ["Logic level", "3.3 V (ESP32-S3 datasheet table 5-1: 3.6 V absolute maximum on power input pins)"],
           ["Board", "21.00 x 51.00 mm, 17.78 mm row spacing (wiki dimension drawing)"]],
    pins=S3_PINS,
    parts=[part("mcu", "ESP32-S3 module", "The Wi-Fi and Bluetooth processor on the front of the board."),
           part("usb", "USB-C port", "Powers the board and carries the program upload and the serial monitor (through the CH343 chip)."),
           part("boot", "BOOT button", "Hold it while you press RESET to enter the download mode."),
           part("reset", "RESET button", "Restarts the chip.")],
    gotchas=["Pin 1 is at the top left of the front view. The wiki's pinout drawing is the back view, so its numbers look mirrored.",
             "The board has 3.3 V logic. Do not feed 5 V into a GPIO.",
             "The test pads on the top edge (GND, D_N, D_P, GP3, GP21, GP0) are not modelled as header pins.",
             "The ADC channels are ADC1 only (pinout drawing); ADC2 is not labelled on this board."],
    model_notes="Board outline (21.00 x 51.00 mm) and the 17.78 mm row spacing are from the wiki's dimension drawing. The 40 header pins are from the wiki's pinout drawing, which is the back view: they are mirrored here so pin 1 sits at the top left of the front view (the drawing's own size photo is the front view and agrees). ADC1 channel labels are from the drawing. The ESP32-S3 chip, USB-C shell and buttons are simplified boxes placed by eye. The board thickness (1.6 mm) is a standard PCB value. The 3.3 V logic and the 3.6 V power-pin limit are from the ESP32-S3 datasheet (table 5-1). Waveshare gives no VSYS input range for this board, so none is stated: check its schematic before powering it from VSYS.",
    sources=[S("Waveshare wiki: ESP32-S3-Pico", WS_S3PICO, "chip, memory (512 KB SRAM, 2 MB PSRAM, 16 MB flash), CH343 USB-UART, GPIO matrix note"),
             S("Waveshare pinout drawing (ESP32-S3-Pico, back view)", PIC_S3PICO, "pin names and order (mirrored to the front), ADC1 channel labels"),
             S("Waveshare dimension drawing (ESP32-S3-Pico, front view)", DIM_S3PICO, "21.00 x 51.00 mm board, 17.78 mm row spacing, 1.37 mm end offset, front pin order used to check the mirror")],
    code=dict(title="Read ADC1 channel 0 on GPIO1", fqbn="esp32:esp32:esp32s3", libraries=[]),
    max_input_v=3.3, logic_v=3.3,
)
emit("waveshare-esp32-s3-pico", S3_BUILD, S3_DATA, "adc_read", S3_SKETCH)
