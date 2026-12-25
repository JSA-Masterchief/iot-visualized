"""Batch: Unexpected Maker ESP32-S3 boards (round 10, group um-lilygo).

Three boards whose pinouts were read from the maker's pinout cards (one PNG per board in the
UnexpectedMaker/esp32s3 GitHub repo) and matched pad by pad to the KiCad footprints in the same repo:
TinyS3, FeatherS3 and ProS3. Pad positions come from the footprint files (exact); pad names and order
come from the pinout card; the pad order was checked against the footprint's pad rows and the KiCad symbol
where the symbol lists the same pin. Board outlines are estimated from the pinout card (scaled with the
2.54 mm pad pitch), not from a dimension drawing. Chip, USB, buttons and LED are placed by eye.

    python tools/gen/batch_um_1.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

BT = 1.6
PITCH = 2.54
PCB = "(0.02, 0.02, 0.025)"

UM = "https://www.unexpectedmaker.com"
RAW = "https://raw.githubusercontent.com/UnexpectedMaker/esp32s3/main"
REPO = "https://github.com/UnexpectedMaker/esp32s3"
TINY_CARD = RAW + "/Pinout%20Cards/TinyS3_Pin_Reference.png"
FEATHER_CARD = RAW + "/Pinout%20Cards/FeatherS3_Pin_Reference.png"
PRO_CARD = RAW + "/Pinout%20Cards/ProS3_Pin_Reference.png"
TINY_FP = RAW + "/kicad/footprints/TinyS3.kicad_mod"
FEATHER_FP = RAW + "/kicad/footprints/FeatherS3.kicad_mod"
PRO_FP = RAW + "/kicad/footprints/ProS3_TH.kicad_mod"
TINY_SYM = RAW + "/kicad/symbols/TinyS3.kicad_sym"
FEATHER_SYM = RAW + "/kicad/symbols/FeatherS3.kicad_sym"
PRO_SYM = RAW + "/kicad/symbols/ProS3.kicad_sym"
TINY_SCH = RAW + "/schematics/schematic-tinys3.pdf"
FEATHER_SCH = RAW + "/schematics/schematic-feathers3_p4.pdf"
PRO_SCH = RAW + "/schematics/schematic-pros3.pdf"


def pad_lines(pads, row_gap_side=2.6):
    """pads: (pin id, x, y, side) with side 'L' or 'R'. Returns build lines: a gold pad and its pin anchor."""
    out = []
    for pid, x, y, side in pads:
        out.append(f'kit.cyl("pad", 0.55, 0.04, {x:.2f}, {y:.2f}, BT, P["gold"], 20)')
        ax = x - row_gap_side if side == "L" else x + row_gap_side
        out.append(f'kit.pin_anchor("{pid}", {ax:.2f}, {y:.2f}, BT + 0.8)')
    return "\n".join(out)


def column_pads(ids, x, y_top, side):
    return [(pid, x, round(y_top - i * PITCH, 2), side) for i, pid in enumerate(ids)]


def build_text(doc, board_w, y0, y1, pads, extra, mcu_label, mcu_xy, usb_xy, parts_note):
    """y0 = bottom edge of the board, y1 = top edge (USB end). extra = list of build lines."""
    yc = round((y0 + y1) / 2, 2)
    L = round(y1 - y0, 2)
    pad_block = pad_lines(pads)
    extra_block = "\n".join(extra)
    return f'''
"""{doc}

Units: mm. Z up, board bottom at z=0, front face up, USB-C end toward +Y.
{parts_note}"""
import kit, fam
kit.start()
P = kit.palette()
BT = {BT}
kit.box("pcb", {board_w}, {L}, BT, 0, {yc}, 0, kit.mat("pcb_um", {PCB}, 0, .5), 0.0)
kit.box("usb_c", 9.0, 7.5, 3.2, {usb_xy[0]}, {usb_xy[1]}, BT, P["steel"], 0.8)
kit.box("mcu", 6.9, 6.9, 1.2, {mcu_xy[0]}, {mcu_xy[1]}, BT, P["ic"], 0.05)
fam.chip_text("{mcu_label}", 0.8, {mcu_xy[0]}, {mcu_xy[1]}, BT + 1.21)
{extra_block}
{pad_block}
kit.part_anchor("mcu", {mcu_xy[0]}, {mcu_xy[1]}, BT + 2.4)
kit.part_anchor("usb", {usb_xy[0]}, {usb_xy[1]}, BT + 3.4)
kit.export()
'''


LED_SKETCH = """
// Blink an LED on GPIO 1 and count the cycles on the serial monitor.
// Wiring: LED anode through a 220 ohm resistor to GPIO 1, LED cathode to GND.
// Board-level: GPIO 1 is the pad marked IO1 (D1) on the pinout card.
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

# ---------------------------------------------------------------- TinyS3
# Footprint TinyS3.kicad_mod: right column pads 1-11 (x = +7.73, pitch 2.54, first at y = -13.936 raw),
# left column pads 12-23 (x = -7.51). Card order top to bottom, mapped to the footprint's Y-up model (Y = -raw).
TINY_R = ["VBAT", "GND_1", "5V", "3V3", "IO1", "IO2", "IO3", "IO4", "IO5", "IO21", "IO0"]
TINY_L = ["IO35", "IO37", "IO36", "IO34", "IO9", "IO8", "IO7", "IO6", "RESET", "GND_2", "IO43", "IO44"]
TINY_TOP = 13.94
tiny_pads = column_pads(TINY_R, 7.62, TINY_TOP, "R") + column_pads(TINY_L, -7.62, TINY_TOP, "L")

TINY_BUILD = build_text(
    "Unexpected Maker TinyS3. Pad rows from the KiCad footprint TinyS3.kicad_mod (2.54 mm pitch, rows 15.24 mm apart); "
    "pad names and order from the maker's pinout card. The board outline (17.8 x 34.7 mm) is measured from the "
    "pinout card, approximate. The ESP32-S3 chip, USB-C shell, BOOT and RST buttons and RGB LED are simplified boxes "
    "placed by eye from the card.",
    17.78, -16.65, 18.0, tiny_pads, [
        'kit.box("rst_btn", 2.2, 2.2, 1.4, -3.0, 2.4, BT, P["steel"], 0.2)',
        'kit.box("boot_btn", 2.2, 2.2, 1.4, -3.0, -2.0, BT, P["steel"], 0.2)',
        'kit.box("rgb_led", 1.2, 1.2, 0.6, -3.0, -15.6, BT, P["white"], 0.1)',
        'kit.part_anchor("rst", -3.0, 2.4, BT + 2.0)',
        'kit.part_anchor("boot", -3.0, -2.0, BT + 2.0)',
        'kit.part_anchor("rgb", -3.0, -15.6, BT + 1.4)',
    ], "ESP32-S3", (0.9, -7.8), (0.0, 15.4),
    "The USB-C port is on the top edge. The card puts the RGB LED near the bottom edge.")

TINY_PINS = [
    pin("VBAT", "VBAT", "lead", "Battery pad, top right. The card reads 1S LiPo, MAX 4.2 V. The card does not state a minimum, so no lower limit is given here.", tags=["battery"]),
    pin("GND_1", "GND", "gnd", "Ground pad, second from the top on the right side (square pad on the card)."),
    pin("5V", "5V", "power", "5 V pad, labelled MAX 5V IN / IN OUT on the card. Used as the USB 5 V rail.", volts=5.0),
    pin("3V3", "3V3", "power", "3.3 V pad, labelled MAX 3V3 IN / IN OUT on the card. It is the board's 3.3 V rail; do not feed it more than 3.3 V.", volts=3.3),
    pin("IO1", "IO1", "gpio", "GPIO 1, also D1, A0 (ADC1 channel 0), touch 1 and RTC-IO1 on the card. This is the pin the sketch blinks."),
    pin("IO2", "IO2", "gpio", "GPIO 2, also D2, A1 (ADC1 channel 1), touch 2 and RTC-IO2 on the card."),
    pin("IO3", "IO3", "strap", "GPIO 3, also D3, A2 (ADC1 channel 2), touch 3 and RTC-IO3 on the card. IO3 is a strapping pin: check the ESP32-S3 datasheet before pulling it up or down at boot."),
    pin("IO4", "IO4", "gpio", "GPIO 4, also D4, A3 (ADC1 channel 3), touch 4 and RTC-IO4 on the card."),
    pin("IO5", "IO5", "gpio", "GPIO 5, also D5, A4 (ADC1 channel 4), touch 5 and RTC-IO5 on the card."),
    pin("IO21", "IO21", "gpio", "GPIO 21, also D21 and RTC-IO21 on the card. No ADC or touch label on the card for this pin."),
    pin("IO0", "IO0", "strap", "GPIO 0, also D0 and RTC-IO0 on the card. IO0 is a strapping pin: the card says to check the ESP32-S3 datasheet before using it during boot."),
    pin("RESET", "RESET", "ctl", "Reset pad. The card labels it RESET."),
    pin("IO35", "IO35", "flash", "GPIO 35, D35, labelled SPI MO on the card (SPI data out)."),
    pin("IO37", "IO37", "flash", "GPIO 37, D37, labelled SPI MI on the card (SPI data in). It is grouped with IO35 and IO36 as SPI on the card."),
    pin("IO36", "IO36", "flash", "GPIO 36, D36, labelled SPI SCK on the card (SPI clock). Also part of the SPI group on this board."),
    pin("IO34", "IO34", "gpio", "GPIO 34, D34 on the card. No ADC, touch or SPI label on the card for this pin."),
    pin("IO9", "IO9", "gpio", "GPIO 9, D9, A8, touch 9, ADC1 channel 8, RTC-IO9 and labelled SCL (I2C clock) on the card."),
    pin("IO8", "IO8", "gpio", "GPIO 8, D8, A7, touch 8, ADC1 channel 7, RTC-IO8 and labelled SDA (I2C data) on the card."),
    pin("IO7", "IO7", "gpio", "GPIO 7, D7, A6, touch 7, ADC1 channel 6 and RTC-IO7 on the card."),
    pin("IO6", "IO6", "gpio", "GPIO 6, D6, A5, touch 6, ADC1 channel 5 and RTC-IO6 on the card."),
    pin("GND_2", "GND", "gnd", "Ground pad, second from the bottom on the left side (square pad on the card)."),
    pin("IO43", "TX", "gpio", "GPIO 43, D43, labelled TX on the card. Default serial transmit of the ESP32-S3 UART0. It goes to the RX pin of the other device."),
    pin("IO44", "RX", "gpio", "GPIO 44, D44, labelled RX on the card. Default serial receive of the ESP32-S3 UART0. It takes the TX of the other device."),
]

TINY_PARTS = [
    part("mcu", "ESP32-S3 chip", "The processor, in the middle of the board. The card names it ESP32-S3 (product page: ESP32-S3FN8)."),
    part("usb", "USB-C port", "The USB-C connector on the top edge. It powers the board and carries the program upload."),
    part("rst", "RST button", "Reset button, labelled RST on the card."),
    part("boot", "BOOT button", "Boot button, labelled BOOT on the card."),
    part("rgb", "RGB LED", "A NeoPixel-type RGB LED on the bottom edge. The card lists its data line as IO18 and its power line as IO17 (product page: 1010 NeoPixel)."),
]

TINY_DATA = dict(
    name="Unexpected Maker TinyS3", category="board",
    summary="A thumb-sized ESP32-S3 board with 8 MB flash, 8 MB PSRAM, a USB-C port and a LiPo charger. 17 GPIO are on the pads.",
    interfaces=["GPIO", "ADC", "touch", "I2C", "SPI", "UART", "PWM"],
    specs=[
        ["Processor", "ESP32-S3FN8, dual-core LX7, up to 240 MHz (product page)"],
        ["Flash", "8 MB QSPI (product page)"],
        ["PSRAM", "8 MB QSPI (product page)"],
        ["Wireless", "Wi-Fi 4 and Bluetooth LE 5 (product page)"],
        ["GPIO", "17 pads, labelled on the pinout card (product page: Available IO 17)"],
        ["Battery", "1S LiPo charging, I2C fuel gauge (product page); card: VBAT MAX 4.2 V"],
        ["Power input", "5 V on USB-C; 3V3 pad is MAX 3V3 IN (pinout card)"],
        ["RGB LED", "NeoPixel, data on IO18, power on IO17 (pinout card)"],
    ],
    gotchas=[
        "The 3V3 pad is labelled MAX 3V3 IN on the card. Do not feed the pad from a 5 V supply.",
        "IO0 and IO3 are strapping pins (pinout card): check the ESP32-S3 datasheet before using them during boot.",
        "The SPI pads (IO35, IO36, IO37) are labelled SPI on the card. Check your wiring if you use the on-board memory.",
        "The GPIO pads are 3.3 V logic (ESP32-S3 I/O; the card's 3V3 rail is 3.3 V). A 5 V sensor output needs a level shifter or a divider.",
    ],
    sources=[
        S("UM product page: TinyS3", UM + "/tinys3", "features, 8 MB flash and 8 MB PSRAM, 17 GPIO, LiPo charging and fuel gauge, RGB LED type"),
        S("TinyS3 pinout card (PNG)", TINY_CARD, "pad names and order, pin functions, strapping pins, RGB LED pins IO17 and IO18"),
        S("TinyS3 KiCad footprint", TINY_FP, "pad rows (2.54 mm pitch, 15.24 mm between rows) and pad numbers"),
        S("TinyS3 KiCad symbol", TINY_SYM, "pin names and order check (IO0, IO6, IO7, IO8, RST, RX, TX, GND, VBAT)"),
        S("TinyS3 schematic (PDF)", TINY_SCH, "listed for the power and battery nets; not read in detail"),
        S("UM GitHub repo esp32s3", REPO, "source of the pinout card, footprint and symbol"),
    ],
    code=dict(title="Blink GPIO 1 and print a counter", fqbn="esp32:esp32:um_tinys3", libraries=[]),
    model_notes="The pad positions are exact: they come from the KiCad footprint TinyS3.kicad_mod, and the pad names come from the pinout card. The board outline (17.8 x 34.7 mm) is measured from the pinout card by scale, so it is approximate (about 0.5 mm). The ESP32-S3 chip, USB-C shell, BOOT and RST buttons and RGB LED are simplified boxes placed by eye from the card.",
    max_input_v=3.3, logic_v=3.3,
)


# ---------------------------------------------------------------- FeatherS3
# Footprint FeatherS3.kicad_mod: 16 pads on the left column (x = -10.32), 12 on the right (x = +10.0).
# The raw Y is flipped for the model (USB at +Y). Right column starts 10.16 mm (4 pitches) below the left column top.
FEATHER_L = ["RST", "3V3_1", "IO0", "GND_1", "IO17", "IO18", "IO14", "IO12", "IO6", "IO5", "IO36", "IO35", "IO37", "IO44", "IO43", "3V3_2"]
FEATHER_R = ["VBAT", "EN", "5V", "IO11", "IO10", "IO7", "IO3", "IO1", "IO38", "IO33", "IO9", "IO8"]
FEATHER_TOP = 17.98
feather_pads = column_pads(FEATHER_L, -10.16, FEATHER_TOP, "L") + column_pads(FEATHER_R, 10.16, FEATHER_TOP - 10.16, "R")

FEATHER_BUILD = build_text(
    "Unexpected Maker FeatherS3. Pad rows from the KiCad footprint FeatherS3.kicad_mod (2.54 mm pitch, rows 20.32 mm apart, "
    "the Feather spacing); pad names and order from the maker's pinout card. The board outline (22.9 x 50.2 mm) is "
    "measured from the card by scale and is approximate. The ESP32-S3 chip, USB-C shell, buttons and RGB LED are simplified "
    "boxes placed by eye.",
    22.86, -26.3, 23.9, feather_pads, [
        'kit.box("rst_btn", 2.2, 2.2, 1.4, -5.0, 6.5, BT, P["steel"], 0.2)',
        'kit.box("boot_btn", 2.2, 2.2, 1.4, -4.4, -1.9, BT, P["steel"], 0.2)',
        'kit.box("rgb_led", 1.2, 1.2, 0.6, -3.6, -12.0, BT, P["white"], 0.1)',
        'kit.part_anchor("rst", -5.0, 6.5, BT + 2.0)',
        'kit.part_anchor("boot", -4.4, -1.9, BT + 2.0)',
        'kit.part_anchor("rgb", -3.6, -12.0, BT + 1.4)',
    ], "ESP32-S3", (0.0, -15.4), (0.0, 22.6),
    "USB-C is on the top edge between the two mounting holes. The card puts the RGB LED near the middle-left of the board.")

FEATHER_PINS = [
    pin("RST", "RST", "ctl", "Reset pad, top left. The card labels it RESET (RST)."),
    pin("3V3_1", "3V3", "power", "3.3 V pad, top left. Labelled 3V3.1 and MAX 3V3 IN on the card.", volts=3.3),
    pin("IO0", "IO0", "strap", "GPIO 0, also D4 and RTC-IO0 on the card. IO0 is a strapping pin: the card says to check the ESP32-S3 datasheet before using it during boot."),
    pin("GND_1", "GND", "gnd", "Ground pad, below IO0 on the left side (square pad on the card)."),
    pin("IO17", "IO17", "gpio", "GPIO 17, also A0, D14, ADC2 channel 6 and RTC-IO17 on the card."),
    pin("IO18", "IO18", "gpio", "GPIO 18, also A1, D15, ADC2 channel 7 and RTC-IO18 on the card."),
    pin("IO14", "IO14", "gpio", "GPIO 14, also A2, D16, touch 14, ADC2 channel 3 and RTC-IO14 on the card."),
    pin("IO12", "IO12", "gpio", "GPIO 12, also A3, D17, touch 12, ADC2 channel 1 and RTC-IO12 on the card."),
    pin("IO6", "IO6", "gpio", "GPIO 6, also A4, D18, touch 6, ADC1 channel 5 and RTC-IO6 on the card."),
    pin("IO5", "IO5", "gpio", "GPIO 5, also A5, D19, touch 5, ADC1 channel 4 and RTC-IO5 on the card."),
    pin("IO36", "SCK", "flash", "GPIO 36, labelled SPI SCK on the card (SPI clock, D25 in the Feather names)."),
    pin("IO35", "MO", "flash", "GPIO 35, labelled SPI MO on the card (SPI data out, D24)."),
    pin("IO37", "MI", "flash", "GPIO 37, labelled SPI MI on the card (SPI data in, D23)."),
    pin("IO44", "RX", "gpio", "GPIO 44, labelled RX (D0) on the card. The default serial receive. It takes the TX of the other device."),
    pin("IO43", "TX", "gpio", "GPIO 43, labelled TX (D1) on the card. The default serial transmit. It goes to the RX of the other device."),
    pin("3V3_2", "3V3", "power", "3.3 V pad, bottom left, labelled LDO2 and 3V3 OUT ONLY on the card. It is an output only; do not feed it.", volts=3.3),
    pin("VBAT", "VBAT", "lead", "Battery pad, top right. The card reads 1S LiPo, MAX 4.2 V. The card does not state a minimum, so no lower limit is given here.", tags=["battery"]),
    pin("EN", "EN", "ctl", "3V3 LDO enable pad, labelled EN and 3V3 LDO ENABLE on the card."),
    pin("5V", "5V", "power", "5 V pad, labelled MAX 5V IN / IN OUT on the card.", volts=5.0),
    pin("IO11", "IO11", "gpio", "GPIO 11, also D13, A10, touch 11, ADC2 channel 0 and RTC-IO11 on the card."),
    pin("IO10", "IO10", "gpio", "GPIO 10, also D12, A9, touch 10, ADC1 channel 9 and RTC-IO10 on the card."),
    pin("IO7", "IO7", "gpio", "GPIO 7, also D11, A8, touch 7, ADC1 channel 6 and RTC-IO7 on the card."),
    pin("IO3", "IO3", "strap", "GPIO 3, also D10, A7, touch 3, ADC1 channel 2 and RTC-IO3 on the card. IO3 is a strapping pin: check the ESP32-S3 datasheet before using it at boot."),
    pin("IO1", "IO1", "gpio", "GPIO 1, also D9, A6, touch 1, ADC1 channel 0 and RTC-IO1 on the card. This is the pin the sketch blinks."),
    pin("IO38", "IO38", "gpio", "GPIO 38, also D6 on the card. No ADC or touch label on the card for this pin."),
    pin("IO33", "IO33", "gpio", "GPIO 33, also D5 on the card. No ADC or touch label on the card for this pin."),
    pin("IO9", "SCL", "gpio", "GPIO 9, also D22, A12, touch 9, ADC1 channel 8, RTC-IO9 and labelled SCL (I2C clock) on the card."),
    pin("IO8", "SDA", "gpio", "GPIO 8, also D21, A11, touch 8, ADC1 channel 7, RTC-IO8 and labelled SDA (I2C data) on the card."),
]

FEATHER_PARTS = [
    part("mcu", "ESP32-S3 chip", "The processor, in the middle-bottom of the board (product page: ESP32-S3, 16 MB flash, 8 MB PSRAM)."),
    part("usb", "USB-C port", "The USB-C connector on the top edge, between the two mounting holes."),
    part("rst", "RST button", "Reset button, labelled RST on the card."),
    part("boot", "BOOT button", "Boot button, labelled BOOT on the card."),
    part("rgb", "RGB LED", "A NeoPixel-type RGB LED. The card lists its data line as IO40."),
]

FEATHER_DATA = dict(
    name="Unexpected Maker FeatherS3", category="board",
    summary="An ESP32-S3 board in the Adafruit Feather format with 16 MB flash, 8 MB PSRAM, LiPo charging and two STEMMA connectors. 21 GPIO are on the pads.",
    interfaces=["GPIO", "ADC", "touch", "I2C", "SPI", "UART", "PWM"],
    specs=[
        ["Processor", "ESP32-S3, dual-core LX7, up to 240 MHz (product page)"],
        ["Flash", "16 MB QSPI (product page)"],
        ["PSRAM", "8 MB QSPI (product page)"],
        ["Wireless", "Wi-Fi 4 and Bluetooth LE 5 (product page)"],
        ["GPIO", "21 pads, labelled on the pinout card (product page: GPIO 21)"],
        ["Battery", "1S LiPo charging, I2C fuel gauge (product page); card: VBAT MAX 4.2 V"],
        ["Power input", "5 V on USB-C; 3V3 pad is MAX 3V3 IN (pinout card)"],
        ["Board format", "Feather spacing: pad rows 20.32 mm apart (footprint FeatherS3.kicad_mod)"],
    ],
    gotchas=[
        "The 3V3.2 pad (bottom left) is labelled LDO2 and OUT ONLY on the card. It is an output, so do not power the board through it.",
        "The 3V3 pads are labelled MAX 3V3 IN. Do not feed them from a 5 V supply.",
        "IO0 and IO3 are strapping pins (pinout card): check the ESP32-S3 datasheet before using them during boot.",
        "The GPIO pads are 3.3 V logic (ESP32-S3 I/O; the card's 3V3 rail is 3.3 V). A 5 V sensor output needs a level shifter or a divider.",
    ],
    sources=[
        S("UM product page: FeatherS3", UM + "/feathers3", "features, 16 MB flash and 8 MB PSRAM, 21 GPIO, LiPo charging, STEMMA connectors"),
        S("FeatherS3 pinout card (PNG)", FEATHER_CARD, "pad names and order, pin functions, strapping pins, RGB LED and LDO2 pads"),
        S("FeatherS3 KiCad footprint", FEATHER_FP, "pad rows (2.54 mm pitch, 20.32 mm between rows) and pad numbers"),
        S("FeatherS3 KiCad symbol", FEATHER_SYM, "pin names and order check"),
        S("FeatherS3 schematic page 4 (PDF)", FEATHER_SCH, "listed for the power nets; not read in detail"),
        S("UM GitHub repo esp32s3", REPO, "source of the pinout card, footprint and symbol"),
    ],
    code=dict(title="Blink GPIO 1 and print a counter", fqbn="esp32:esp32:um_feathers3", libraries=[]),
    model_notes="The pad positions are exact: they come from the KiCad footprint FeatherS3.kicad_mod, and the pad names come from the pinout card. The board outline (22.9 x 50.2 mm) is measured from the pinout card by scale, so it is approximate. The ESP32-S3 chip, USB-C shell, buttons and RGB LED are simplified boxes placed by eye from the card.",
    max_input_v=3.3, logic_v=3.3,
)


# ---------------------------------------------------------------- ProS3
# Footprint ProS3_TH.kicad_mod: 17 pads on each side (pads 1-17 on x = +7.6, pads 18-34 on x = -7.64), pitch 2.54.
PRO_R = ["VBAT", "GND_1", "5V", "3V3_1", "IO1", "IO2", "IO3", "IO4", "IO5", "IO21", "IO0", "3V3_2", "IO16", "IO15", "IO14", "IO13", "IO12"]
PRO_L = ["IO35", "IO37", "IO36", "IO34", "IO9", "IO8", "IO7", "IO6", "RESET", "GND_2", "IO43", "IO44", "IO38", "IO39", "IO40", "IO41", "IO42"]
PRO_TOP = 20.32
pro_pads = column_pads(PRO_R, 7.6, PRO_TOP, "R") + column_pads(PRO_L, -7.64, PRO_TOP, "L")

PRO_BUILD = build_text(
    "Unexpected Maker ProS3. Pad rows from the KiCad footprint ProS3_TH.kicad_mod (2.54 mm pitch, rows 15.24 mm apart); "
    "pad names and order from the maker's pinout card. The board outline (17.8 x 51.7 mm) is measured from the card by "
    "scale and is approximate. The ESP32-S3 chip, USB-C shell, buttons, RGB LED and battery connector are simplified boxes "
    "placed by eye.",
    17.78, -27.7, 24.0, pro_pads, [
        'kit.box("rst_btn", 2.2, 2.2, 1.4, -3.9, -1.4, BT, P["steel"], 0.2)',
        'kit.box("boot_btn", 2.2, 2.2, 1.4, -3.9, -8.9, BT, P["steel"], 0.2)',
        'kit.box("rgb_led", 1.2, 1.2, 0.6, -5.5, -21.7, BT, P["white"], 0.1)',
        'kit.box("vbat_conn", 6.0, 4.0, 3.0, 0.0, -25.0, BT, P["plastic"], 0.1)',
        'kit.part_anchor("rst", -3.9, -1.4, BT + 2.0)',
        'kit.part_anchor("boot", -3.9, -8.9, BT + 2.0)',
        'kit.part_anchor("rgb", -5.5, -21.7, BT + 1.4)',
        'kit.part_anchor("vbat", 0.0, -25.0, BT + 3.0)',
    ], "ESP32-S3", (1.6, -15.2), (0.0, 22.5),
    "USB-C is on the top edge. The battery connector sits on the bottom edge, between the pads.")

PRO_PINS = [
    pin("VBAT", "VBAT", "lead", "Battery pad, top right. The card reads 1S LiPo, MAX 4.2 V. The card does not state a minimum, so no lower limit is given here.", tags=["battery"]),
    pin("GND_1", "GND", "gnd", "Ground pad, second from the top on the right side (square pad on the card)."),
    pin("5V", "5V", "power", "5 V pad, labelled MAX 5V IN / IN OUT on the card.", volts=5.0),
    pin("3V3_1", "3V3", "power", "3.3 V pad, labelled 3V3.1 and MAX 3V3 IN / IN OUT on the card.", volts=3.3),
    pin("IO1", "IO1", "gpio", "GPIO 1, also D1, A0, touch 1, ADC1 channel 0 and RTC-IO1 on the card. This is the pin the sketch blinks."),
    pin("IO2", "IO2", "gpio", "GPIO 2, also D2, A1, touch 2, ADC1 channel 1 and RTC-IO2 on the card."),
    pin("IO3", "IO3", "strap", "GPIO 3, also D3, A2, touch 3, ADC1 channel 2 and RTC-IO3 on the card. IO3 is a strapping pin: check the ESP32-S3 datasheet before using it at boot."),
    pin("IO4", "IO4", "gpio", "GPIO 4, also D4, A3, touch 4, ADC1 channel 3 and RTC-IO4 on the card."),
    pin("IO5", "IO5", "gpio", "GPIO 5, also D5, A4, touch 5, ADC1 channel 4 and RTC-IO5 on the card."),
    pin("IO21", "IO21", "gpio", "GPIO 21, also D21 and RTC-IO21 on the card."),
    pin("IO0", "IO0", "strap", "GPIO 0, also D0 and RTC-IO0 on the card. IO0 is a strapping pin: the card says to check the ESP32-S3 datasheet before using it during boot."),
    pin("3V3_2", "3V3", "power", "3.3 V pad, labelled LDO2 and OUT ONLY on the card. It is an output, so do not feed it.", volts=3.3),
    pin("IO16", "IO16", "gpio", "GPIO 16, also D16, A15, ADC2 channel 5 and RTC-IO16 on the card."),
    pin("IO15", "IO15", "gpio", "GPIO 15, also D15, A14, ADC2 channel 4 and RTC-IO15 on the card."),
    pin("IO14", "IO14", "gpio", "GPIO 14, also D14, A13, touch 14, ADC2 channel 3 and RTC-IO14 on the card."),
    pin("IO13", "IO13", "gpio", "GPIO 13, also D13, A12, touch 13, ADC2 channel 2 and RTC-IO13 on the card."),
    pin("IO12", "IO12", "gpio", "GPIO 12, also D12, A11, touch 12, ADC2 channel 1 and RTC-IO12 on the card."),
    pin("IO35", "IO35", "flash", "GPIO 35, labelled SPI MO (D35) on the card. "),
    pin("IO37", "IO37", "flash", "GPIO 37, labelled SPI MI (D37) on the card."),
    pin("IO36", "IO36", "flash", "GPIO 36, labelled SPI SCK (D36) on the card."),
    pin("IO34", "IO34", "gpio", "GPIO 34, D34 on the card. No ADC, touch or SPI label for this pin."),
    pin("IO9", "IO9", "gpio", "GPIO 9, D9, A8, touch 9, ADC1 channel 8, RTC-IO9 and labelled SCL (I2C clock) on the card."),
    pin("IO8", "IO8", "gpio", "GPIO 8, D8, A7, touch 8, ADC1 channel 7, RTC-IO8 and labelled SDA (I2C data) on the card."),
    pin("IO7", "IO7", "gpio", "GPIO 7, D7, A6, touch 7, ADC1 channel 6 and RTC-IO7 on the card."),
    pin("IO6", "IO6", "gpio", "GPIO 6, D6, A5, touch 6, ADC1 channel 5 and RTC-IO6 on the card."),
    pin("RESET", "RESET", "ctl", "Reset pad. The card labels it RESET."),
    pin("GND_2", "GND", "gnd", "Ground pad, below RESET on the left side (square pad on the card)."),
    pin("IO43", "TX", "gpio", "GPIO 43, D43, labelled TX on the card. Default serial transmit. It goes to the RX of the other device."),
    pin("IO44", "RX", "gpio", "GPIO 44, D44, labelled RX on the card. Default serial receive. It takes the TX of the other device."),
    pin("IO38", "IO38", "gpio", "GPIO 38, D38 on the card. No ADC or touch label for this pin."),
    pin("IO39", "MTCK", "gpio", "GPIO 39, D39, labelled MTCK (JTAG clock) on the card."),
    pin("IO40", "MTDO", "gpio", "GPIO 40, D40, labelled MTDO (JTAG data out) on the card."),
    pin("IO41", "MTDI", "gpio", "GPIO 41, D41, labelled MTDI (JTAG data in) on the card."),
    pin("IO42", "MTMS", "gpio", "GPIO 42, D42, labelled MTMS (JTAG mode select) on the card."),
]

PRO_PARTS = [
    part("mcu", "ESP32-S3 chip", "The processor, under the middle of the board (product page: ESP32-S3, 16 MB flash, 8 MB PSRAM)."),
    part("usb", "USB-C port", "The USB-C connector on the top edge."),
    part("rst", "RST button", "Reset button, labelled RST on the card."),
    part("boot", "BOOT button", "Boot button, labelled BOOT on the card."),
    part("rgb", "RGB LED", "A NeoPixel-type RGB LED on the bottom-left of the board. The card lists its data line as IO18."),
    part("vbat", "Battery connector", "The battery connector on the bottom edge. The card labels the pad VBAT."),
]

PRO_DATA = dict(
    name="Unexpected Maker ProS3", category="board",
    summary="A pro-format ESP32-S3 board with 16 MB flash, 8 MB PSRAM, LiPo charging and a STEMMA QT connector. 27 GPIO are on the pads.",
    interfaces=["GPIO", "ADC", "touch", "I2C", "SPI", "UART", "PWM", "JTAG"],
    specs=[
        ["Processor", "ESP32-S3, dual-core LX7, up to 240 MHz (product page)"],
        ["Flash", "16 MB QSPI (product page)"],
        ["PSRAM", "8 MB QSPI (product page)"],
        ["Wireless", "Wi-Fi 4 and Bluetooth LE 5 (product page)"],
        ["GPIO", "27 pads, labelled on the pinout card (product page: GPIO 27)"],
        ["Battery", "1S LiPo charging, I2C fuel gauge (product page); card: VBAT MAX 4.2 V"],
        ["Power input", "5 V on USB-C; 3V3 pads are MAX 3V3 IN (pinout card)"],
        ["Board", "17 pads per side, 2.54 mm pitch, 15.24 mm between rows (footprint ProS3_TH.kicad_mod)"],
    ],
    gotchas=[
        "The 3V3.2 pad is labelled LDO2 and OUT ONLY on the card. It is an output, so do not power the board through it.",
        "IO0 and IO3 are strapping pins (pinout card): check the ESP32-S3 datasheet before using them during boot.",
        "The card marks MTCK, MTDO, MTDI and MTMS as JTAG pins. Avoid them for other jobs if you need JTAG.",
        "The GPIO pads are 3.3 V logic (ESP32-S3 I/O; the card's 3V3 rail is 3.3 V). A 5 V sensor output needs a level shifter or a divider.",
    ],
    sources=[
        S("UM product page: ProS3", UM + "/pros3", "features, 16 MB flash and 8 MB PSRAM, 27 GPIO, LiPo charging, STEMMA QT connector"),
        S("ProS3 pinout card (PNG)", PRO_CARD, "pad names and order, pin functions, strapping pins and JTAG pins"),
        S("ProS3 KiCad footprint (through-hole)", PRO_FP, "pad rows (2.54 mm pitch, 15.24 mm between rows) and pad numbers"),
        S("ProS3 KiCad symbol", PRO_SYM, "pin name check"),
        S("ProS3 schematic (PDF)", PRO_SCH, "listed for the power nets; not read in detail"),
        S("UM GitHub repo esp32s3", REPO, "source of the pinout card, footprint and symbol"),
    ],
    code=dict(title="Blink GPIO 1 and print a counter", fqbn="esp32:esp32:um_pros3", libraries=[]),
    model_notes="The pad positions are exact: they come from the KiCad footprint ProS3_TH.kicad_mod, and the pad names come from the pinout card. The board outline (17.8 x 51.7 mm) is measured from the card by scale, so it is approximate. The ESP32-S3 chip, USB-C shell, buttons, RGB LED and battery connector are simplified boxes placed by eye from the card.",
    max_input_v=3.3, logic_v=3.3,
)


emit("um-tinys3", TINY_BUILD, dict(TINY_DATA, pins=[p for p in TINY_PINS], parts=TINY_PARTS), "blink_serial", LED_SKETCH)
emit("um-feathers3", FEATHER_BUILD, dict(FEATHER_DATA, pins=FEATHER_PINS, parts=FEATHER_PARTS), "blink_serial", LED_SKETCH)
emit("um-pros3", PRO_BUILD, dict(PRO_DATA, pins=PRO_PINS, parts=PRO_PARTS), "blink_serial", LED_SKETCH)
