"""Batch: Unexpected Maker TinyC6 (round 11, group um-lilygo2).

Pad positions come from the KiCad footprint TinyC6.kicad_mod in the maker's esp32c6 repo (exact: 23 pads, 11 on the
right at x = +7.73 and 12 on the left at x = -7.51, pitch 2.54 mm, rows 15.24 mm apart; the same pad layout as TinyS3).
Pad names and order come from the maker's TinyC6 pinout card (JPG). The KiCad symbol agrees with the card on every
pad it names (pin 1 VBAT, 2 GND, 3 5V, 4 3V3, 12 RX, 13 TX, 14 GND, 15 RST, and the GPIO pins). The board outline
(17.8 x 34.6 mm) is measured from the card by scale and is approximate; the product page gives 36.3 x 17.8 mm with
the USB-C connector included. The ESP32-C6 chip, USB-C shell, buttons and RGB LED are simplified boxes placed by eye.

    python tools/gen/batch_um_4.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

BT = 1.6
PITCH = 2.54
UM = "https://www.unexpectedmaker.com"
RAW = "https://raw.githubusercontent.com/UnexpectedMaker/esp32c6/main/TinyC6"
REPO = "https://github.com/UnexpectedMaker/esp32c6"
CARD = RAW + "/TinyC6_P1_Pinout_Card.jpg"
FP = RAW + "/KiCAD%207/TinyC6.kicad_mod"
SYM = RAW + "/KiCAD%207/TinyC6.kicad_sym"

# Right edge: card order top to bottom = footprint pads 1-11. Left edge: card order top to bottom = pads 23-12.
TINYC6_R = ["VBAT", "GND_1", "5V", "3V3", "IO3", "IO2", "IO1", "IO0", "IO11", "IO8", "IO9"]
TINYC6_L = ["IO21", "IO20", "IO19", "IO18", "IO7", "IO6", "IO5", "IO15", "RESET", "GND_2", "IO16", "IO17"]
TOP = 13.94  # footprint pad 1 raw y = -13.936; model Y = -raw


def column_pads(ids, x, y_top, side):
    return [(pid, x, round(y_top - i * PITCH, 2), side) for i, pid in enumerate(ids)]


pads = column_pads(TINYC6_R, 7.73, TOP, "R") + column_pads(TINYC6_L, -7.51, TOP, "L")
pad_lines = []
for pid, x, y, side in pads:
    pad_lines.append(f'kit.cyl("pad", 0.55, 0.04, {x:.2f}, {y:.2f}, BT, P["gold"], 20)')
    ax = x - 2.6 if side == "L" else x + 2.6
    pad_lines.append(f'kit.pin_anchor("{pid}", {ax:.2f}, {y:.2f}, BT + 0.8)')

BUILD = '''
"""Unexpected Maker TinyC6. Units: mm. Z up, board bottom at z=0, front face up, USB-C end toward +Y.
Pad rows: KiCad footprint TinyC6.kicad_mod (2.54 mm pitch, rows 15.24 mm apart; exact). Pad names and order: the maker's
pinout card. Board outline 17.8 x 34.65 mm, measured from the card by scale (approximate). Chip, USB shell, buttons and
RGB LED: simplified boxes placed by eye from the card."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 17.8, 34.65, BT, 0, 0.72, 0, kit.mat("pcb_um", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("usb_c", 9.0, 6.0, 3.2, 0.0, 18.4, BT, P["steel"], 0.8)
kit.box("mcu", 6.9, 6.9, 1.2, 0.0, -0.6, BT, P["ic"], 0.05)
fam.chip_text("ESP32-C6", 0.8, 0.0, -0.6, BT + 1.21)
kit.box("rst_btn", 2.2, 2.2, 1.4, -4.6, 1.0, BT, P["steel"], 0.2)
kit.box("boot_btn", 2.2, 2.2, 1.4, 4.6, 1.0, BT, P["steel"], 0.2)
kit.box("rgb_led", 1.2, 1.2, 0.6, -3.5, -15.0, BT, P["white"], 0.1)
kit.part_anchor("mcu", 0.0, -0.6, BT + 2.4)
kit.part_anchor("usb", 0.0, 18.4, BT + 3.4)
kit.part_anchor("rst", -4.6, 1.0, BT + 2.0)
kit.part_anchor("boot", 4.6, 1.0, BT + 2.0)
kit.part_anchor("rgb", -3.5, -15.0, BT + 1.4)
''' + "\n".join(pad_lines) + '''
kit.export()
'''

PINS = [
    pin("VBAT", "VBAT", "lead", "Battery pad, right edge, top pad, labelled BAT and VBAT (1S LiPo MAX 4.2 V) on the card. The card gives no minimum, so none is listed.", tags=["battery"]),
    pin("GND_1", "GND", "gnd", "Ground pad, right edge, second from the top."),
    pin("5V", "5V", "power", "5 V pad, right edge, labelled MAX 5V IN / IN OUT on the card. Used as the 5 V rail. The card gives no minimum, so none is listed.", volts=5.0),
    pin("3V3", "3V3", "power", "3.3 V pad, right edge, labelled MAX 3V3 IN / IN OUT on the card. It is the board's 3.3 V rail; do not feed it more than 3.3 V.", volts=3.3),
    pin("IO3", "IO3", "gpio", "GPIO 3, labelled D3, A3 and ADC1 CH3 on the card."),
    pin("IO2", "IO2", "gpio", "GPIO 2, labelled D2, A2 and ADC1 CH2 on the card."),
    pin("IO1", "IO1", "gpio", "GPIO 1, labelled D1, A1 and ADC1 CH1 on the card. This is the pin the sketch blinks."),
    pin("IO0", "IO0", "gpio", "GPIO 0, labelled D0, A0 and ADC1 CH0 on the card."),
    pin("IO11", "IO11", "gpio", "GPIO 11, labelled D11 on the card. No other function is labelled for this pin."),
    pin("IO8", "IO8", "strap", "GPIO 8, labelled D8 on the card. IO8 and IO9 are the strapping pins the card marks. Check the ESP32-C6 datasheet before using it during boot."),
    pin("IO9", "IO9", "strap", "GPIO 9, labelled D9 on the card. IO9 is a strapping pin (the card marks it). Check the ESP32-C6 datasheet before using it during boot."),
    pin("IO21", "IO21", "flash", "GPIO 21, labelled D21 and SPI MO (SPI data out) on the card. Left edge, top pad."),
    pin("IO20", "IO20", "flash", "GPIO 20, labelled D20 and SPI MI (SPI data in) on the card."),
    pin("IO19", "IO19", "flash", "GPIO 19, labelled D19 and SPI SCK (SPI clock) on the card."),
    pin("IO18", "IO18", "gpio", "GPIO 18, labelled D18 on the card. No other function is labelled for this pin."),
    pin("IO7", "IO7", "gpio", "GPIO 7, labelled D7 and SCL (I2C clock) on the card."),
    pin("IO6", "IO6", "gpio", "GPIO 6, labelled D6, A6, ADC1 CH6 and SDA (I2C data) on the card."),
    pin("IO5", "IO5", "strap", "GPIO 5, labelled D5, A5 and ADC1 CH5 on the card. Strapping pin (ESP32-C6 datasheet): check it before using it during boot."),
    pin("IO15", "IO15", "strap", "GPIO 15, printed on the card with the label D6. IO6 is also labelled D6 on the card, so use the GPIO number (IO15) when you write code. Strapping pin (ESP32-C6 datasheet)."),
    pin("RESET", "RESET", "ctl", "Reset pad, labelled RESET on the card."),
    pin("GND_2", "GND", "gnd", "Ground pad, left edge, second from the bottom."),
    pin("IO16", "TX", "gpio", "GPIO 16, labelled D16 and TX on the card. Serial transmit. Wire it to the RX pin of the other device."),
    pin("IO17", "RX", "gpio", "GPIO 17, labelled D17 and RX on the card. Serial receive. Wire it to the TX pin of the other device."),
]

PARTS = [
    part("mcu", "ESP32-C6 chip", "The processor, in the middle of the board (product page: ESP32-C6, 8 MB flash, no PSRAM)."),
    part("usb", "USB-C port", "The USB-C connector on the top edge. It powers the board and carries the program upload."),
    part("rst", "RST button", "Reset button, labelled RST on the card."),
    part("boot", "BOOT button", "Boot button, labelled BOOT on the card."),
    part("rgb", "RGB LED", "A low-power RGB LED near the bottom edge. The card lists its data line as IO23 and its power line as IO22; those pads are not on the edge, so they are not listed as pins."),
]

DATA = dict(
    name="Unexpected Maker TinyC6", category="board",
    summary="A tiny ESP32-C6 board in the TinyS3 footprint, with 8 MB flash, USB-C, LiPo charging and 17 GPIO on the edge pads. Wi-Fi 6, BLE and Zigbee/Thread.",
    interfaces=["GPIO", "ADC", "I2C", "SPI", "UART", "PWM"],
    specs=[
        ["Processor", "ESP32-C6, 160 MHz RISC-V plus a 20 MHz low-power core (product page)"],
        ["Flash", "8 MB QSPI (product page)"],
        ["PSRAM", "None (product page)"],
        ["Wireless", "Wi-Fi 6 2.4 GHz 802.11ax, BLE 5.3 with Mesh, Zigbee and Thread 802.15.4 (product page)"],
        ["GPIO", "17 GPIO on the product page; the pinout card shows 23 edge pads with power, ground and reset among them"],
        ["Regulator", "700 mA 3.3 V (product page)"],
        ["Battery", "LiPo charging; card: VBAT 1S LiPo MAX 4.2 V"],
        ["Size", "Product page: 36.3 x 17.8 mm including USB-C; card-measured board body 17.8 x 34.6 mm"],
    ],
    gotchas=[
        "IO8 and IO9 are strapping pins (pinout card). Check the ESP32-C6 datasheet before using them during boot.",
        "The card prints the label D6 next to both IO6 and IO15. Use the GPIO number in code, and check the pad on the board before wiring.",
        "The 3V3 and 5V pads are labelled MAX 3V3 IN and MAX 5V IN on the card. Do not feed the 3V3 pad more than 3.3 V.",
        "The GPIO pads are 3.3 V logic. A 5 V sensor output needs a level shifter or a divider.",
    ],
    sources=[
        S("UM product page: TinyC6", "https://tinyc6.io", "features, ESP32-C6, 8 MB flash, no PSRAM, 17 GPIO, LiPo charging, 3.3 V regulator, size 36.3 x 17.8 mm"),
        S("TinyC6 pinout card (JPG)", CARD, "pad names and order on both edges, ADC, I2C, SPI, strapping pins, VBAT and 5 V and 3 V3 ratings"),
        S("TinyC6 KiCad footprint", FP, "exact positions of the 23 edge pads (2.54 mm pitch, rows 15.24 mm apart)"),
        S("TinyC6 KiCad symbol", SYM, "pin name and number check (VBAT, GND, 5V, 3V3, RX, TX, RST and the GPIO pads)"),
        S("UM GitHub repo esp32c6", REPO, "source of the pinout card, footprint and symbol"),
    ],
    code=dict(title="Blink GPIO 1 and print a counter", fqbn="esp32:esp32:um_tinyc6", libraries=[]),
    model_notes="The 23 pad positions are exact: they come from the KiCad footprint TinyC6.kicad_mod, and the names and order come from the pinout card. The board outline is measured from the card by scale and is approximate. The ESP32-C6 chip, USB-C shell, buttons and RGB LED are simplified boxes placed by eye from the card.",
    max_input_v=3.3, logic_v=3.3,
    wiring=[],
)

LED_SKETCH = """
// Blink an LED on GPIO 1 and count the cycles on the serial monitor.
// Wiring: LED anode through a 220 ohm resistor to GPIO 1 (pad D1), LED cathode to GND.
const int LED_PIN = 1;
int cycle = 0;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
  cycle++;
  Serial.print("cycle ");
  Serial.println(cycle);
}
"""

emit("um-tinyc6", BUILD, dict(DATA, pins=PINS, parts=PARTS), "blink_serial", LED_SKETCH)
