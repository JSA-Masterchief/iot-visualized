"""Batch: Unexpected Maker OMGS3 (round 11, group um-lilygo2).

Pad positions come from the KiCad footprint OMGS3.kicad_mod in the maker's esp32s3 repo (exact: 25 castellated
pads, numbered as in the footprint). The footprint outline is 25 x 10 mm, which matches the product page. Pad names
come from the maker's OMGS3 pinout card. The KiCad symbol agrees with the card on every pad (pad 1 TX, pad 2 RX,
pad 9 EN, pad 10 GND, pad 17 BAT, pad 25 IO7). The model maps the footprint to the card as X = -(y + 5) and
Y = 12.5 - x, so the USB end (footprint x = 0, the 10 mm edge with GND, RESET, 5V, IO0, D-, D+, 3V3) is at +Y.
The ESP32-S3 chip and the battery connector are simplified boxes placed by eye from the card.

    python tools/gen/batch_um_3.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

BT = 1.6
UM = "https://www.unexpectedmaker.com"
RAW = "https://raw.githubusercontent.com/UnexpectedMaker/esp32s3/main"
REPO = "https://github.com/UnexpectedMaker/esp32s3"
CARD = RAW + "/Pinout%20Cards/OMGS3_Pin_Reference.png"
FP = RAW + "/kicad/footprints/OMGS3.kicad_mod"
SYM = RAW + "/kicad/symbols/OMGS3.kicad_sym"

# (model X, model Y, pin id). Values are the footprint pad positions mapped as above (exact to 0.01 mm).
TOP = [(-4.01, 11.63, "GND_1"), (-2.54, 11.63, "RESET"), (-1.27, 11.63, "5V"), (0.0, 11.63, "IO0"),
       (1.27, 11.63, "USB_DM"), (2.54, 11.63, "USB_DP"), (3.81, 11.63, "3V3")]
LEFT = [(-4.12, 9.11, "EN_3V3"), (-4.12, 7.84, "IO6"), (-4.12, 6.57, "IO5"), (-4.12, 5.30, "IO4"),
        (-4.12, 4.03, "IO3"), (-4.12, 2.76, "IO2"), (-4.12, 1.49, "IO1"), (-4.12, 0.22, "IO44"),
        (-4.12, -1.05, "IO43")]
RIGHT = [(4.12, 9.11, "VBAT"), (4.12, 7.84, "IO14"), (4.12, 6.57, "IO13"), (4.12, 5.30, "IO12"),
         (4.12, 4.03, "IO11"), (4.12, 2.76, "IO10"), (4.12, 1.49, "IO9"), (4.12, 0.22, "IO8"),
         (4.12, -1.05, "IO7")]

PAD_LINES = []
for x, y, pid in TOP:
    PAD_LINES.append(f'kit.cyl("pad", 0.55, 0.04, {x:.2f}, {y:.2f}, BT, P["gold"], 20)')
    PAD_LINES.append(f'kit.pin_anchor("{pid}", {x:.2f}, {y - 2.6:.2f}, BT + 0.8)')
for x, y, pid in LEFT + RIGHT:
    PAD_LINES.append(f'kit.cyl("pad", 0.55, 0.04, {x:.2f}, {y:.2f}, BT, P["gold"], 20)')
    ax = x - 2.6 if x < 0 else x + 2.6
    PAD_LINES.append(f'kit.pin_anchor("{pid}", {ax:.2f}, {y:.2f}, BT + 0.8)')

OMG_BUILD = '''
"""Unexpected Maker OMGS3 module. Units: mm. Z up, board bottom at z=0, USB end (top edge) toward +Y.
Pad positions: KiCad footprint OMGS3.kicad_mod (exact). Pad names: maker's pinout card. Outline 10 x 25 mm (footprint
and product page). ESP32-S3 chip and battery connector: simplified boxes placed by eye from the card."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 10.0, 25.0, BT, 0, 0, 0, kit.mat("pcb_um", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("mcu", 6.5, 6.5, 1.2, 0.0, -2.9, BT, P["ic"], 0.05)
fam.chip_text("ESP32-S3", 0.6, 0.0, -2.9, BT + 1.21)
kit.box("batt_conn", 5.5, 3.0, 2.2, 2.5, -11.0, BT, P["plastic"], 0.1)
kit.part_anchor("mcu", 0.0, -2.9, BT + 2.4)
kit.part_anchor("batt", 2.5, -11.0, BT + 2.0)
''' + "\n".join(PAD_LINES) + '''
kit.export()
'''

OMG_PINS = [
    pin("GND_1", "GND", "gnd", "Ground pad, top edge, leftmost pad on the card."),
    pin("RESET", "RESET", "ctl", "Reset pad, top edge, labelled RESET on the card."),
    pin("5V", "5V", "power", "5 V pad, top edge, labelled MAX 5V IN on the card. The card gives no minimum, so none is listed.", volts=5.0),
    pin("IO0", "IO0", "strap", "GPIO 0, top edge, labelled IO0, D0 and RTC-IO0 on the card. IO0 is a strapping pin (the card marks it). Check the ESP32-S3 datasheet before using it during boot."),
    pin("USB_DM", "USB D-", "lead", "USB data minus, top edge. The card labels it USB D-. The module has no USB connector of its own: the product page says the D+ and D- pads are for an external USB connector."),
    pin("USB_DP", "USB D+", "lead", "USB data plus, top edge. The card labels it USB D+. Same note as D-: an external USB connector is needed."),
    pin("3V3", "3V3", "power", "3.3 V pad, top edge, labelled MAX 3V3 IN on the card. It is the 3.3 V rail; do not feed it more than 3.3 V.", volts=3.3),
    pin("EN_3V3", "3V3 EN", "ctl", "Enable pad, left edge, top pad. The card labels it 3V3 EN and marks it DEFAULT ON, which means the 3.3 V regulator is on by default. The card gives no voltage range for this pad."),
    pin("IO6", "IO6", "gpio", "GPIO 6, labelled D6, A5, touch 6, ADC1 CH5, RTC-IO6 and MO (SPI, MOSI) on the card."),
    pin("IO5", "IO5", "gpio", "GPIO 5, labelled D5, A4, touch 5, ADC1 CH4, RTC-IO5 and MI (SPI, MISO) on the card."),
    pin("IO4", "IO4", "gpio", "GPIO 4, labelled D4, A3, touch 4, ADC1 CH3, RTC-IO4 and CLK (SPI clock) on the card."),
    pin("IO3", "IO3", "strap", "GPIO 3, labelled D3, A2, touch 3, ADC1 CH2 and RTC-IO3 on the card. IO3 is a strapping pin (the card marks it). Check the ESP32-S3 datasheet before using it during boot."),
    pin("IO2", "IO2", "gpio", "GPIO 2, labelled D2, A1, touch 2, ADC1 CH1 and RTC-IO2 on the card."),
    pin("IO1", "IO1", "gpio", "GPIO 1, labelled D1, A0, touch 1, ADC1 CH0 and RTC-IO1 on the card. This is the pin the sketch blinks."),
    pin("IO44", "RX", "gpio", "GPIO 44, labelled D44 and RX on the card. Serial receive. Wire it to the TX pin of the other device."),
    pin("IO43", "TX", "gpio", "GPIO 43, labelled D43 and TX on the card. Serial transmit. Wire it to the RX pin of the other device."),
    pin("VBAT", "VBAT", "lead", "Battery pad, right edge, top pad, labelled 1S LiPo MAX 4.2 V on the card. The card gives no minimum, so none is listed.", tags=["battery"]),
    pin("IO14", "IO14", "gpio", "GPIO 14, labelled D14, A13, touch 14, ADC2 CH3 and RTC-IO14 on the card."),
    pin("IO13", "IO13", "gpio", "GPIO 13, labelled D13, A12, touch 13, ADC2 CH2 and RTC-IO13 on the card."),
    pin("IO12", "IO12", "gpio", "GPIO 12, labelled D12, A11, touch 12, ADC2 CH1 and RTC-IO12 on the card."),
    pin("IO11", "IO11", "gpio", "GPIO 11, labelled D11, A10, touch 11, ADC2 CH0 and RTC-IO11 on the card."),
    pin("IO10", "IO10", "gpio", "GPIO 10, labelled D10, A9, touch 10, ADC1 CH9 and RTC-IO10 on the card."),
    pin("IO9", "IO9", "gpio", "GPIO 9, labelled D9, A8, SCL (I2C clock), touch 9, ADC1 CH8 and RTC-IO9 on the card. The card ties this I2C line to the on-board MAX17048G fuel gauge, so an extra I2C device shares that bus."),
    pin("IO8", "IO8", "gpio", "GPIO 8, labelled D8, A7, SDA (I2C data), touch 8, ADC1 CH7 and RTC-IO8 on the card. Same fuel-gauge bus note as IO9."),
    pin("IO7", "IO7", "gpio", "GPIO 7, labelled D7, A6, touch 7, ADC1 CH6 and RTC-IO7 on the card."),
]

OMG_PARTS = [
    part("mcu", "ESP32-S3-PICO chip", "The processor, in the middle of the board. The product page names it ESP32-S3-PICO with 8 MB flash and 2 MB PSRAM."),
    part("batt", "Battery connector", "A white battery connector on the bottom edge. The card does not label it: the VBAT pad on the right edge is the battery input."),
]

OMG_DATA = dict(
    name="Unexpected Maker OMGS3", category="board",
    summary="A 25 x 10 mm ESP32-S3 module with 8 MB flash, 2 MB PSRAM, LiPo charging and a fuel gauge. 17 GPIO are on the edge pads.",
    interfaces=["GPIO", "ADC", "touch", "I2C", "SPI", "UART", "PWM"],
    specs=[
        ["Processor", "ESP32-S3-PICO, dual-core LX7, up to 240 MHz (product page)"],
        ["Flash", "8 MB QSPI (product page)"],
        ["PSRAM", "2 MB QSPI (product page)"],
        ["Wireless", "Wi-Fi 4 2.4 GHz 802.11b/g/n and BLE 5 with Mesh (product page)"],
        ["GPIO", "17 GPIO on the edge pads (product page; the card shows 17 IO pads)"],
        ["Power", "700 mA 3.3 V regulator (product page); VBAT 1S LiPo MAX 4.2 V (card)"],
        ["Fuel gauge", "MAX17048G on I2C (IO8 SDA, IO9 SCL) (product page and card)"],
        ["Size", "25 x 10 mm (product page and footprint outline)"],
    ],
    gotchas=[
        "The card marks IO0 and IO3 as strapping pins. Check the ESP32-S3 datasheet before using them during boot.",
        "IO8 and IO9 are the I2C bus to the on-board MAX17048G fuel gauge. An extra I2C device shares that bus.",
        "The module has no USB connector. USB D+ and D- are edge pads for an external USB connector.",
        "The GPIO pads are 3.3 V logic. A 5 V sensor output needs a level shifter or a divider.",
    ],
    sources=[
        S("UM product page: OMGS3", UM + "/omgs3", "features, ESP32-S3-PICO, 8 MB flash, 2 MB PSRAM, 17 GPIO, MAX17048G fuel gauge, 25 x 10 mm size"),
        S("OMGS3 pinout card (PNG)", CARD, "pad names and order on each edge, ADC, touch, RTC and I2C/SPI labels, strapping pins, VBAT, 5 V and 3 V3 ratings"),
        S("OMGS3 KiCad footprint", FP, "exact positions of all 25 castellated pads and the 25 x 10 mm outline"),
        S("OMGS3 KiCad symbol", SYM, "pin number and name check (matches the card)"),
        S("UM GitHub repo esp32s3", REPO, "source of the pinout card, footprint and symbol"),
    ],
    code=dict(title="Blink GPIO 1 and print a counter", fqbn="esp32:esp32:um_omgs3", libraries=[]),
    model_notes="The 25 pad positions are exact: they come from the KiCad footprint OMGS3.kicad_mod, and the names come from the pinout card. The 25 x 10 mm outline is from the footprint and the product page. The ESP32-S3 chip and the battery connector are simplified boxes placed by eye from the card. The on-board RGB LED (data IO35, power IO34), the 5 V detect pin (IO33) and the fuel-gauge interrupt (IO21) are on the card but not on the edge pads, so they are not listed as pins.",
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

emit("um-omgs3", OMG_BUILD, dict(OMG_DATA, pins=OMG_PINS, parts=OMG_PARTS), "blink_serial", LED_SKETCH)
