"""Batch: Unexpected Maker NanoS3 (round 11, group um-lilygo2).

Pad positions come from the KiCad footprint NanoS3.kicad_mod in the maker's esp32s3 repo (exact, 36 castellated
pads; pad numbers are the footprint's own). Pad names and their order along each edge come from the maker's
NanoS3 pinout card (PNG). The KiCad symbol names the same pads (pads 1-36), and it agrees with the card on every
pad except the TX/RX pair: the symbol names pad 31 RX and pad 32 TX, the card names pad 31 IO43 TX and pad 32
IO44 RX. This batch follows the card and says so in the text of both pins. The board size 12.7 x 27.0 mm comes
from the footprint outline (the product page says 28 x 12.7 mm). The ESP32-S3 module shield and the RGB LED are
simplified boxes placed by eye from the card. The module has no USB connector: USB D+ and D- are castellated pads.

    python tools/gen/batch_um_2.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

BT = 1.6
UM = "https://www.unexpectedmaker.com"
RAW = "https://raw.githubusercontent.com/UnexpectedMaker/esp32s3/main"
REPO = "https://github.com/UnexpectedMaker/esp32s3"
CARD = RAW + "/Pinout%20Cards/NanoS3_Pin_Reference.png"
FP = RAW + "/kicad/footprints/NanoS3.kicad_mod"
SYM = RAW + "/kicad/symbols/NanoS3.kicad_sym"

# (footprint pad number, model X, model Y, pin id, card name, side)
# Model: X across the 12.54 mm width, Y along the 27 mm length, USB end at +Y. Coordinates are the
# footprint pad positions mapped as X = -y - 6.27, Y = 13.5 - x (exact, from the footprint file).
PADS = [
    (1, -4.43, 13.4, "STAT", "T"), (2, -3.16, 13.4, "GND_1", "T"), (3, -1.89, 13.4, "RESET", "T"),
    (4, -0.62, 13.4, "5V", "T"), (5, 0.65, 13.4, "USB_DM", "T"), (6, 1.92, 13.4, "USB_DP", "T"),
    (7, 3.19, 13.4, "EN_3V3", "T"), (8, 4.46, 13.4, "3V3", "T"),
    (9, 6.17, 8.74, "VBAT", "R"), (10, 6.17, 7.47, "IO21", "R"), (11, 6.17, 6.2, "IO18", "R"),
    (12, 6.17, 4.93, "IO17", "R"), (13, 6.17, 3.66, "IO16", "R"), (14, 6.17, 2.39, "IO15", "R"),
    (15, 6.17, 1.12, "IO14", "R"), (16, 6.17, -0.15, "IO13", "R"), (17, 6.17, -1.42, "IO12", "R"),
    (18, 6.17, -2.69, "IO11", "R"), (19, 6.17, -3.96, "IO10", "R"), (20, 6.17, -5.23, "IO7", "R"),
    (21, 6.17, -6.5, "IO6", "R"), (22, 6.17, -7.77, "IO5", "R"),
    (23, -6.17, 8.72, "IO35", "L"), (24, -6.17, 7.45, "IO37", "L"), (25, -6.17, 6.18, "IO36", "L"),
    (26, -6.17, 4.91, "IO34", "L"), (27, -6.17, 3.64, "IO9", "L"), (28, -6.17, 2.37, "IO8", "L"),
    (29, -6.17, 1.1, "IO0", "L"), (30, -6.17, -0.17, "IO33", "L"), (31, -6.17, -1.44, "IO43", "L"),
    (32, -6.17, -2.71, "IO44", "L"), (33, -6.17, -3.98, "IO1", "L"), (34, -6.17, -5.25, "IO2", "L"),
    (35, -6.17, -6.52, "IO3", "L"), (36, -6.17, -7.79, "IO4", "L"),
]

PAD_LINES = []
for num, x, y, pid, side in PADS:
    PAD_LINES.append(f'kit.cyl("pad", 0.55, 0.04, {x:.2f}, {y:.2f}, BT, P["gold"], 20)')
    if side == "T":
        ax, ay = x, y - 2.6
    else:
        ax, ay = (x - 2.6 if side == "L" else x + 2.6), y
    PAD_LINES.append(f'kit.pin_anchor("{pid}", {ax:.2f}, {ay:.2f}, BT + 0.8)')

NANO_BUILD = '''
"""Unexpected Maker NanoS3 module. Units: mm. Z up, board bottom at z=0, USB end (top edge) toward +Y.
Pad positions: KiCad footprint NanoS3.kicad_mod (exact). Pad names: maker's pinout card. Board outline 12.54 x 27.0 mm
from the footprint (approximate for the product page's 28 x 12.7 mm). Module shield and RGB LED: simplified boxes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 12.54, 27.0, BT, 0, 0, 0, kit.mat("pcb_um", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("mcu", 6.5, 6.5, 1.2, 0.1, -2.5, BT, P["ic"], 0.05)
fam.chip_text("ESP32-S3", 0.6, 0.1, -2.5, BT + 1.21)
kit.box("rgb_led", 1.2, 1.2, 0.6, -4.8, -11.25, BT, P["white"], 0.1)
kit.part_anchor("mcu", 0.1, -2.5, BT + 2.4)
kit.part_anchor("rgb", -4.8, -11.25, BT + 1.4)
''' + "\n".join(PAD_LINES) + '''
kit.export()
'''

NANO_PINS = [
    pin("STAT", "STAT", "lead", "Top edge pad 1, labelled STAT on the card under the System colour. The card does not say what it is or what it does, so it is not described here. Do not rely on it without checking the schematic.", tags=["system"]),
    pin("GND_1", "GND", "gnd", "Ground pad, top edge pad 2."),
    pin("RESET", "RESET", "ctl", "Reset pad, top edge pad 3, labelled RESET on the card. Pulling it low resets the module."),
    pin("5V", "5V", "power", "5 V pad, top edge pad 4, labelled MAX 5V IN on the card. Used as the 5 V input to the board. The card does not give a minimum, so none is listed.", volts=5.0),
    pin("USB_DM", "USB D-", "lead", "USB data minus, top edge pad 5. The card labels it USB D-. The module has no USB connector of its own, so connect it only to a USB-C port that you wire to D- and D+ yourself."),
    pin("USB_DP", "USB D+", "lead", "USB data plus, top edge pad 6. The card labels it USB D+. Same note as D-: the module has no USB connector of its own."),
    pin("EN_3V3", "3V3 EN", "ctl", "Enable pad, top edge pad 7. The card labels it 3V3 EN and marks it DEF ON above the pad, which means the 3.3 V regulator is on by default. The card gives no voltage range for this pad, so none is listed."),
    pin("3V3", "3V3", "power", "3.3 V pad, top edge pad 8, labelled MAX 3V3 IN on the card. It is the board's 3.3 V rail. Do not feed it more than 3.3 V.", volts=3.3),
    pin("VBAT", "VBAT", "lead", "Battery pad, right edge, first pad. The card reads 1S LiPo MAX 4.2 V. The card does not state a minimum, so no lower limit is given.", tags=["battery"]),
    pin("IO21", "IO21", "gpio", "GPIO 21, labelled D21 and RTC-IO21 on the card."),
    pin("IO18", "IO18", "gpio", "GPIO 18, labelled D18, A17, ADC2 CH7 and RTC-IO18 on the card."),
    pin("IO17", "IO17", "gpio", "GPIO 17, labelled D17, A16, ADC2 CH6 and RTC-IO17 on the card."),
    pin("IO16", "IO16", "gpio", "GPIO 16, labelled D16, A15, ADC2 CH5 and RTC-IO16 on the card."),
    pin("IO15", "IO15", "gpio", "GPIO 15, labelled D15, A14, ADC2 CH4 and RTC-IO15 on the card."),
    pin("IO14", "IO14", "gpio", "GPIO 14, labelled D14, A13, touch 14, ADC2 CH3 and RTC-IO14 on the card."),
    pin("IO13", "IO13", "gpio", "GPIO 13, labelled D13, A12, touch 13, ADC2 CH2 and RTC-IO13 on the card."),
    pin("IO12", "IO12", "gpio", "GPIO 12, labelled D12, A11, touch 12, ADC2 CH1 and RTC-IO12 on the card."),
    pin("IO11", "IO11", "gpio", "GPIO 11, labelled D11, A10, touch 11, ADC2 CH0 and RTC-IO11 on the card."),
    pin("IO10", "IO10", "gpio", "GPIO 10, labelled D10, A9, touch 10, ADC1 CH9 and RTC-IO10 on the card."),
    pin("IO7", "IO7", "gpio", "GPIO 7, labelled D7, A6, touch 7, ADC1 CH6 and RTC-IO7 on the card."),
    pin("IO6", "IO6", "gpio", "GPIO 6, labelled D6, A5, touch 6, ADC1 CH5 and RTC-IO6 on the card."),
    pin("IO5", "IO5", "gpio", "GPIO 5, labelled D5, A4, touch 5, ADC1 CH4 and RTC-IO5 on the card."),
    pin("IO35", "IO35", "flash", "GPIO 35, labelled D35 and SPI MO on the card. The card groups it with the SPI pins. Check the module's flash use before using it: the card does not say which flash pins are internal."),
    pin("IO37", "IO37", "flash", "GPIO 37, labelled D37 and SPI MI on the card (SPI data in). Same flash note as IO35."),
    pin("IO36", "IO36", "flash", "GPIO 36, labelled D36 and SPI SCK on the card (SPI clock). Same flash note as IO35."),
    pin("IO34", "IO34", "gpio", "GPIO 34, labelled D34 on the card. No other function is labelled for this pin."),
    pin("IO9", "IO9", "gpio", "GPIO 9, labelled D9, A8, touch 9, ADC1 CH8, RTC-IO9 and SCL (I2C clock) on the card."),
    pin("IO8", "IO8", "gpio", "GPIO 8, labelled D8, A7, touch 8, ADC1 CH7, RTC-IO8 and SDA (I2C data) on the card."),
    pin("IO0", "IO0", "strap", "GPIO 0, labelled D0 and RTC-IO0 on the card. IO0 is a strapping pin (the card marks it). Check the ESP32-S3 datasheet before using it during boot."),
    pin("IO33", "IO33", "gpio", "GPIO 33, labelled D33 on the card. No other function is labelled for this pin."),
    pin("IO43", "TX", "uart", "GPIO 43, labelled D43 and TX on the card. Serial transmit. The card puts TX here and RX on IO44. The KiCad symbol names these two pads the other way round; this model follows the card. Wire it to the RX pin of the other device."),
    pin("IO44", "RX", "uart", "GPIO 44, labelled D44 and RX on the card. Serial receive. Wire it to the TX pin of the other device. See the note on IO43."),
    pin("IO1", "IO1", "gpio", "GPIO 1, labelled D1, A0, touch 1, ADC1 CH0 and RTC-IO1 on the card. This is the pin the sketch blinks."),
    pin("IO2", "IO2", "gpio", "GPIO 2, labelled D2, A1, touch 2, ADC1 CH1 and RTC-IO2 on the card."),
    pin("IO3", "IO3", "strap", "GPIO 3, labelled D3, A2, touch 3, ADC1 CH2 and RTC-IO3 on the card. IO3 is a strapping pin (the card marks it). Check the ESP32-S3 datasheet before using it during boot."),
    pin("IO4", "IO4", "gpio", "GPIO 4, labelled D4, A3, touch 4, ADC1 CH3 and RTC-IO4 on the card."),
]

NANO_PARTS = [
    part("mcu", "ESP32-S3 module shield", "The metal-shielded ESP32-S3 chip in the middle of the module. The card calls the module the tiny mighty ESP32-S3 complete module."),
    part("rgb", "RGB LED", "A small RGB LED near the bottom-left corner. The card labels its pads LED DATA (IO41) and LED PWR (IO42). Those two pads have no castellated pin, so they are not listed as pins."),
]

NANO_DATA = dict(
    name="Unexpected Maker NanoS3", category="board",
    summary="A castellated ESP32-S3 module in the Nano-style format, with 8 MB flash, 8 MB PSRAM, LiPo charging and 27 GPIO on the edge pads.",
    interfaces=["GPIO", "ADC", "touch", "I2C", "SPI", "UART", "PWM", "USB"],
    specs=[
        ["Processor", "ESP32-S3, dual-core LX7, up to 240 MHz (product page)"],
        ["Flash", "8 MB QSPI (product page)"],
        ["PSRAM", "8 MB QSPI (product page)"],
        ["Wireless", "2.4 GHz Wi-Fi 802.11b/g/n and BLE 5.0 with Mesh (product page)"],
        ["GPIO", "27 GPIO (product page); 27 of them are edge pads on the card (IO41 and IO42 are the LED pads, not edge pads)"],
        ["Regulator", "700 mA 3.3 V LDO (product page)"],
        ["Battery", "1S LiPo charging; card: VBAT MAX 4.2 V"],
        ["Board", "Product page: 28 x 12.7 mm, max thickness 2.4 mm. Footprint outline: 26.99 x 12.54 mm"],
    ],
    gotchas=[
        "The card marks IO0 and IO3 as strapping pins. Check the ESP32-S3 datasheet before using them during boot.",
        "The KiCad symbol names the TX and RX pads the other way round from the card. Check the pad that goes to your serial wire before you connect it.",
        "The module has no USB connector. USB D+ and D- are edge pads, and the card gives no connector for them.",
        "The GPIO pads are 3.3 V logic. A 5 V sensor output needs a level shifter or a divider.",
    ],
    sources=[
        S("UM product page: NanoS3", "https://nanos3.io", "features, 8 MB flash and 8 MB PSRAM, 27 GPIO, 700 mA LDO, LiPo charging, board size 28 x 12.7 mm"),
        S("NanoS3 pinout card (PNG)", CARD, "pad names and order on each edge, ADC, touch, RTC and I2C/SPI labels, strapping pins, VBAT and 5 V and 3 V3 ratings"),
        S("NanoS3 KiCad footprint", FP, "pad positions for all 36 castellated pads and the 26.99 x 12.54 mm outline"),
        S("NanoS3 KiCad symbol", SYM, "pin numbers and names check (TX/RX names differ from the card, see notes)"),
        S("UM GitHub repo esp32s3", REPO, "source of the pinout card, footprint and symbol"),
    ],
    code=dict(title="Blink GPIO 1 and print a counter", fqbn="esp32:esp32:um_nanos3", libraries=[]),
    model_notes="The 36 pad positions are exact: they come from the KiCad footprint NanoS3.kicad_mod, and the pad names and order come from the pinout card. The board outline (12.54 x 27.0 mm) is from the footprint. The product page gives 28 x 12.7 mm, which is not modelled. The ESP32-S3 shield and the RGB LED are simplified boxes placed by eye from the card. The pads IO41 and IO42 and the exposed thermal pad are not listed as pins.",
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

emit("um-nanos3", NANO_BUILD, dict(NANO_DATA, pins=NANO_PINS, parts=NANO_PARTS), "blink_serial", LED_SKETCH)
