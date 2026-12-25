"""Batch: LOLIN boards D32, D32 Pro and S3 Pro (round 11, group lolin-shields, batch 2).

Facts: the LOLIN product pages (specs, operating voltage 3.3 V, all I/O at 3.3 V, sizes), the top-view photos
(pin names and order on both header columns, read by eye; the bottom-view photo of the D32 agrees after a
mirror), the LOLIN schematics (header net names: JP1/JP2 on the D32 and D32 Pro, J3/J4 on the S3 Pro, which
tell the USB, battery, EN and 3V3 nets apart), the LOLIN dimension drawings (D32: 25.4 x 57.0 mm, D32 Pro:
25.4 x 65.0 mm, mounting holes 2.1 mm at 21.4 mm spacing 2.0 mm from the top edge), and the Espressif ESP32
datasheet (strapping pins, input-only GPIOs 34 to 39, ADC1 channels: VP = GPIO36, VN = GPIO39).

Geometry: outlines and the D32 holes come from the dimension drawings. The header pad columns (+-11.43 mm)
and first-row positions are read from the photos (about +-0.5 mm); the S3 Pro dimension drawing was not
measured, so its pad rows and outline use the D32 layout (approximate). Modules and chips are boxes placed by eye.

    python tools/gen/batch_lolin_shields_2.py      (from the repo root; writes components/<id>/)
"""
import math
from common import S, pin, part, emit

WEMOS = "https://www.wemos.cc/en/latest/"
FILES = WEMOS + "_static/files/"
BOARDS = WEMOS + "_static/boards/"
ESP32_DS = "https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf"
ESP32S3_DS = "https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf"

BT = 1.6
OUT = 11.43
PITCH = 2.54
GOLD = 'P["gold"]'
STEEL = 'P["steel"]'
WHITE = 'P["white"]'
IC = 'P["ic"]'
GREEN = 'P["green"]'
RED = 'P["red"]'
PLASTIC = 'P["plastic"]'
ESP32_FQBN = "esp32:esp32:d32"
D32PRO_FQBN = "esp32:esp32:d32_pro"
S3PRO_FQBN = "esp32:esp32:lolin_s3_pro"


def arc(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def rrect(w, h, r=2.0):
    hw, hh = w / 2, h / 2
    pts = arc(hw - r, -hh + r, r, -90, 0) + arc(hw - r, hh - r, r, 0, 90)
    pts += arc(-hw + r, hh - r, r, 90, 180) + arc(-hw + r, -hh + r, r, 180, 270)
    return [(round(x, 3), round(y, 3)) for x, y in pts]


def header_pads(top, first_from_top, rows=16):
    """Two header columns (left x = -11.43, right x = +11.43), rows from the top edge down. Returns (x, y, side, idx)."""
    pads = []
    for i in range(rows):
        y = round(top - first_from_top - i * PITCH, 3)
        pads.append((-OUT, y, "L", i))
        pads.append((OUT, y, "R", i))
    return pads


def build_text(doc, name, rgb, outline, holes, hole_r, pads, anchors, boxes):
    lines = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}"]
    pts = ", ".join(f"({x}, {y})" for x, y in outline)
    lines.append(f'pcb = kit.outline_board("pcb", [{pts}], BT, kit.mat("pcb_{name}", {rgb}, 0, .5))')
    for x, y in holes:
        lines.append(f"kit.drill(pcb, {hole_r}, {x}, {y})")
        lines.append(f'kit.torus("hole_ring", {hole_r + 0.35:.2f}, 0.16, {x}, {y}, BT, P["tin"])')
    for x, y in pads:
        lines.append(f'kit.cyl("pad", 0.6, 0.04, {x}, {y}, BT, {GOLD}, 20)')
    for pid, x, y in anchors:
        lines.append(f'kit.pin_anchor("{pid}", {x}, {y}, BT + 0.8)')
    for bname, w, d, h, x, y, m, bevel, label, part_id in boxes:
        lines.append(f'kit.box("{bname}", {w}, {d}, {h}, {x}, {y}, BT, {m}, {bevel})')
        if label:
            lines.append(f'fam.chip_text("{label}", 0.8, {x}, {y}, BT + {h} + 0.01)')
        if part_id:
            lines.append(f'kit.part_anchor("{part_id}", {x}, {y}, BT + {h} + 0.6)')
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


def bx(bname, w, d, h, x, y, m=STEEL, bevel=0.1, label=None, part_id=None):
    return (bname, w, d, h, x, y, m, bevel, label, part_id)


def gnd(pid, text="Ground (0 V). Share it with every module you wire to this board."):
    return pin(pid, "GND", "gnd", text)


# ------------------------------------------------------------------ D32 (25.4 x 57.0 mm)
D32_H = 57.0
D32_TOP = D32_H / 2
D32_FIRST = 7.1            # measured on the top photo (first header pad about 7.1 mm below the top edge)
D32_LEFT = ["3V3", "RESET", "VP", "VN", "34", "32", "33", "25", "26", "27", "14", "12", "13", "EN", "USB", "BAT"]
D32_RIGHT = ["GND_1", "23", "22", "TX0", "RX0", "21", "19", "18", "5", "17", "16", "4", "0", "2", "15", "GND_2"]
D32_PADS = [(x, y) for x, y, s, i in header_pads(D32_TOP, D32_FIRST)]
D32_ANCHORS = []
for i, pid in enumerate(D32_LEFT):
    D32_ANCHORS.append((pid, -OUT, round(D32_TOP - D32_FIRST - i * PITCH, 3)))
for i, pid in enumerate(D32_RIGHT):
    D32_ANCHORS.append((pid, OUT, round(D32_TOP - D32_FIRST - i * PITCH, 3)))
D32_BUILD = build_text(
    "LOLIN D32 (ESP32-WROOM-32). Units: mm. Z up, board bottom at z=0, module end toward +Y, micro-USB toward -Y.\n"
    "Outline 25.4 x 57.0 mm and the two 2.1 mm holes (21.4 mm apart, 2.0 mm from the top edge) come from the LOLIN dimension\n"
    "drawing. The 32 header pads are read from the top photo (columns +-11.43 mm, first row 7.1 mm from the top edge, 2.54 mm pitch).\n"
    "The module, the CH340C, the regulator, the charger, the micro-USB port, the battery connector and the reset button are boxes placed by eye.",
    "d32", (0.1, 0.3, 0.6), rrect(25.4, D32_H, 2.0), [(-10.7, D32_TOP - 2.0), (10.7, D32_TOP - 2.0)], 1.05,
    D32_PADS, D32_ANCHORS,
    [bx("module", 16.0, 19.0, 3.1, 0.0, 12.0, STEEL, 0.1, "ESP32", "module"),
     bx("ch340c", 4.0, 4.5, 1.2, 0.0, -1.0, IC, 0.05, "CH340C", "usb_serial"),
     bx("me6211", 3.0, 3.0, 1.2, -6.0, -10.5, IC, 0.05, None, "regulator"),
     bx("tp4054", 3.5, 3.5, 1.2, -6.0, -16.0, IC, 0.05, None, "charger"),
     bx("usb_micro", 7.5, 6.0, 3.0, 0.0, -25.5, STEEL, 0.5, None, "usb_port"),
     bx("battery_port", 6.0, 6.0, 4.0, -6.0, -24.0, WHITE, 0.2, None, "battery_port"),
     bx("reset_button", 4.0, 4.0, 1.5, 7.0, -20.0, STEEL, 0.2, None, "reset_button"),
     bx("led", 1.6, 0.8, 0.8, 6.0, -15.0, GREEN, 0.05, None, "led")])
D32_PINS = [
    pin("3V3", "3V3", "power", "3.3 V output of the ME6211 regulator (schematic: +3V3). The page gives 3.3 V as the operating voltage.", volts=3.3),
    pin("RESET", "RESET", "ctl", "RESET: the ESP32's EN (CHIP_PU) net. A 10 kOhm pull-up goes to +3V3 and the RESET button to GND (schematic). Pulling it low resets the chip (ESP32 datasheet: CHIP_PU high enables the chip)."),
    pin("VP", "VP (GPIO36)", "analog", "VP: GPIO36, ADC1 channel 0 (ESP32 datasheet, SENSOR_VP). Input only. The page lists it as an analog input."),
    pin("VN", "VN (GPIO39)", "analog", "VN: GPIO39, ADC1 channel 3 (ESP32 datasheet, SENSOR_VN). Input only. The page lists it as an analog input."),
    pin("34", "34", "input", "GPIO34: input only (ESP32 datasheet: GPIO34 to 39 are input-only, with no output or pull-up). It is an ADC1 input (page)."),
    pin("32", "32", "gpio", "GPIO32: ADC1 channel 4 (schematic label A1_4 on the board's silk). Analog input (page)."),
    pin("33", "33", "gpio", "GPIO33: ADC1 channel 5 (schematic label A1_5). Analog input (page)."),
    pin("25", "25", "gpio", "GPIO25: DAC1 output (page: analog output pins 25 and 26)."),
    pin("26", "26", "gpio", "GPIO26: DAC2 output (page: analog output pins 25 and 26)."),
    pin("27", "27", "gpio", "GPIO27: general I/O at 3.3 V (schematic: IO27)."),
    pin("14", "14", "gpio", "GPIO14: general I/O at 3.3 V (schematic: IO14)."),
    pin("12", "12", "strap", "GPIO12: a strapping pin (MTDI). The ESP32 datasheet lists it among the five strapping GPIOs (with GPIO0, GPIO2, GPIO5 and GPIO15). Keep it at a known level at reset."),
    pin("13", "13", "gpio", "GPIO13: general I/O at 3.3 V (schematic: IO13)."),
    pin("EN", "EN (regulator enable)", "ctl", "EN on the header is the enable of the ME6211 3.3 V regulator (schematic: EN, pulled up to VIN through 100 kOhm). It is not the ESP32's EN; that one is on the RESET pad."),
    pin("USB", "USB (VBUS)", "power", "USB: the 5 V from the micro-USB port (schematic: VBUS). The 5 V figure is the USB standard; the page does not print it.", volts=5.0),
    pin("BAT", "BAT (battery)", "power", "BAT: the battery connector's positive (schematic: VBAT, PH-2.0). The page gives a 3.7 V LiPo as the supported battery.", volts=3.7),
    gnd("GND_1"),
    pin("23", "23", "gpio", "GPIO23: general I/O at 3.3 V (schematic: IO23)."),
    pin("22", "22", "gpio", "GPIO22: general I/O at 3.3 V (schematic: IO22)."),
    pin("TX0", "TX0", "uart", "TX0: UART0 transmit to the CH340C USB serial chip (schematic: TXD0). Wiring a module here breaks uploads."),
    pin("RX0", "RX0", "uart", "RX0: UART0 receive from the CH340C USB serial chip (schematic: RXD0). Wiring a module here breaks uploads."),
    pin("21", "21", "gpio", "GPIO21: general I/O at 3.3 V (schematic: IO21)."),
    pin("19", "19", "gpio", "GPIO19: general I/O at 3.3 V (schematic: IO19)."),
    pin("18", "18", "gpio", "GPIO18: general I/O at 3.3 V (schematic: IO18)."),
    pin("5", "5", "strap", "GPIO5: the on-board LED (LED2, schematic IO5; page: LED_BUILTIN GPIO5). Also a strapping pin (ESP32 datasheet)."),
    pin("17", "17", "gpio", "GPIO17: general I/O at 3.3 V (schematic: IO17)."),
    pin("16", "16", "gpio", "GPIO16: general I/O at 3.3 V (schematic: IO16)."),
    pin("4", "4", "gpio", "GPIO4: general I/O at 3.3 V (schematic: IO4)."),
    pin("0", "0", "strap", "GPIO0: a strapping pin (ESP32 datasheet: chip boot mode). Holding it low at reset enters download mode."),
    pin("2", "2", "strap", "GPIO2: a strapping pin (ESP32 datasheet: chip boot mode)."),
    pin("15", "15", "strap", "GPIO15: a strapping pin (MTDO, ESP32 datasheet)."),
    gnd("GND_2"),
]
D32_PARTS = [part("module", "ESP32-WROOM-32 module", "The Wi-Fi and Bluetooth module (page: Espressif official ESP32-WROOM-32). Its antenna sits at the top edge."),
             part("usb_serial", "CH340C USB serial chip", "Converts the micro-USB port to UART0 (TXD0, RXD0) for uploads (schematic U3)."),
             part("regulator", "ME6211 3.3 V regulator", "Makes +3V3 from VIN (schematic U2). Its EN is the header EN pad."),
             part("charger", "TP4054 Li-ion charger", "Charges the battery from VBUS (schematic U5). The page gives 500 mA as the maximum charge current."),
             part("usb_port", "Micro-USB port", "Power and programming (schematic P2 USB-MICRO_5P)."),
             part("battery_port", "Battery connector (PH-2.0)", "The LiPo connector (schematic P1, PH-2-WO; page: PH-2.0 mm)."),
             part("reset_button", "RESET button", "Pulls the RESET net to GND when pressed (schematic K1)."),
             part("led", "LED2 (GPIO5)", "The on-board LED on GPIO5 (schematic LED2, page LED_BUILTIN).")]
D32_DATA = dict(
    name="LOLIN D32 (ESP32)", category="board",
    summary="A 25.4 x 57 mm ESP32-WROOM-32 board with micro-USB, a LiPo charger and 3.3 V regulator, two 16-pin header columns, and a 4 MB flash.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "DAC", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-WROOM-32 (page)"], ["Flash", "4 MB (page)"], ["Operating voltage", "3.3 V; all I/O pins at 3.3 V (page)"],
           ["Battery", "LiPo 3.7 V, PH-2.0 connector, 500 mA max charge (page)"],
           ["Analog inputs", "6: VP, VN, 32, 33, 34, 35 (page; 35 is not on the header)"],
           ["Analog outputs", "2: 25, 26 (page)"], ["Clock", "240 MHz (page)"], ["Size", "57 x 25.4 mm (page; dimension drawing 25.4 x 57.0 mm)"]],
    pins=D32_PINS, parts=D32_PARTS,
    gotchas=["All I/O pins are 3.3 V (page). Do not feed 5 V into a GPIO. The USB pad is 5 V and must never touch a signal pin.",
             "GPIO34 to GPIO39 are input-only (ESP32 datasheet). Do not use them as outputs.",
             "GPIO0, GPIO2, GPIO5, GPIO12 and GPIO15 are strapping pins (ESP32 datasheet). Check what each one drives before reset.",
             "The header EN pad is the regulator enable, not the chip enable. Reset the chip through the RESET pad.",
             "GPIO35 is on the page's analog list but not on the header. The schematic uses it for the battery voltage divider (R12 and R17)."],
    model_notes="Outline (25.4 x 57.0 mm, rounded corners) and the two 2.1 mm mounting holes are from the LOLIN dimension drawing. The header pads are the 32 pads "
                "read from the top photo, at columns +-11.43 mm and 2.54 mm pitch, first row 7.1 mm from the top edge (approximate, from the photo). "
                "The module, CH340C, regulator, charger, micro-USB port, battery connector, reset button and LED are boxes placed by eye. The bottom mounting holes "
                "visible in the bottom photo are not in the dimension drawing and are not modelled.",
    sources=[S("LOLIN D32 product page", WEMOS + "d32/d32.html", "specs (ESP32-WROOM-32, 4 MB flash, 3.3 V, LiPo 3.7 V, PH-2.0, 500 mA, 22 digital pins, 6 analog inputs, 2 analog outputs, 57 x 25.4 mm)"),
             S("LOLIN D32 top photo", BOARDS + "d32_v1.0.0_1_16x16.jpg", "header pin names and order on both columns (top view)"),
             S("LOLIN D32 bottom photo", BOARDS + "d32_v1.0.0_2_16x16.jpg", "mirror check against the top view: the same pins in reverse column order"),
             S("LOLIN D32 dimension drawing (PDF)", FILES + "dim_d32_v1.0.0.pdf", "25.4 x 57.0 mm outline, 2.1 mm holes 21.4 mm apart, 2.0 mm from the top edge"),
             S("LOLIN D32 schematic (PDF)", FILES + "sch_d32_v1.0.0.pdf", "header net names: JP1 (3V3, RESET, VP, VN, IO34 ... VBUS, VBAT), JP2 (GND, IO23 ... GND), EN on the regulator, TXD0/RXD0 to the CH340C, LED2 on IO5, the IO35 divider"),
             S("Espressif ESP32 datasheet (PDF)", ESP32_DS, "strapping pins (GPIO0, 2, 5, 12, 15), input-only GPIO34 to 39, SENSOR_VP = GPIO36 = ADC1_CH0, SENSOR_VN = GPIO39 = ADC1_CH3, CHIP_PU high enables the chip")],
    code=dict(title="Blink GPIO5 and read VP", fqbn=ESP32_FQBN, libraries=[]),
    wiring=[],
)
D32_SKETCH = """
// Blink the on-board LED on GPIO5 and print the raw ADC value of VP (GPIO36, ADC1 channel 0) once a second.
// VP is input only and takes at most 3.3 V. No library is needed.

const int LED_PIN = 5;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  Serial.print("VP raw: ");
  Serial.println(analogRead(36));
  delay(500);
}
"""

# ------------------------------------------------------------------ D32 Pro (25.4 x 65.0 mm)
D32P_H = 65.0
D32P_TOP = D32P_H / 2
D32P_FIRST = 12.0         # measured on the top photo (first header pad about 12 mm below the top edge)
D32P_LEFT = ["3V3", "RESET", "VP", "VN", "34", "32", "33", "25", "26", "27", "14", "12", "13", "EN", "USB", "BAT"]
D32P_RIGHT = ["GND_1", "23", "22", "TX0", "RX0", "21", "19", "18", "5", "NC_1", "NC_2", "4", "0", "2", "15", "GND_2"]
D32P_ANCHORS = []
for i, pid in enumerate(D32P_LEFT):
    D32P_ANCHORS.append((pid, -OUT, round(D32P_TOP - D32P_FIRST - i * PITCH, 3)))
for i, pid in enumerate(D32P_RIGHT):
    D32P_ANCHORS.append((pid, OUT, round(D32P_TOP - D32P_FIRST - i * PITCH, 3)))
D32P_BUILD = build_text(
    "LOLIN D32 Pro (ESP32 with 8 MB PSRAM, 16 MB flash). Units: mm. Z up, board bottom at z=0, module end toward +Y, micro-USB toward -Y.\n"
    "Outline 25.4 x 65.0 mm and the two 2.1 mm holes (21.4 mm apart, 2.0 mm from the top edge) come from the LOLIN dimension\n"
    "drawing. The 32 header pads are read from the top photo (columns +-11.43 mm, first row 12 mm from the top edge, 2.54 mm pitch).\n"
    "The module, the USB serial chip, the regulator, the charger, the TFT and I2C connectors, the SD slot and the buttons are boxes placed by eye.",
    "d32pro", (0.1, 0.3, 0.6), rrect(25.4, D32P_H, 2.0), [(-10.7, D32P_TOP - 2.0), (10.7, D32P_TOP - 2.0)], 1.05,
    [(x, y) for x, y, s, i in header_pads(D32P_TOP, D32P_FIRST)], D32P_ANCHORS,
    [bx("module", 16.0, 25.0, 3.1, 0.0, 14.0, STEEL, 0.1, None, "module"),
     bx("ch340c", 4.0, 4.5, 1.2, 0.0, -12.0, IC, 0.05, "CH340C", "usb_serial"),
     bx("me6211", 3.0, 3.0, 1.2, -6.0, -2.0, IC, 0.05, None, "regulator"),
     bx("tft_connector", 5.0, 9.0, 4.0, 4.0, 2.0, WHITE, 0.2, None, "tft_connector"),
     bx("i2c_connector", 6.0, 4.0, 4.0, -6.5, -24.0, WHITE, 0.2, None, "i2c_connector"),
     bx("sd_slot", 7.0, 9.0, 2.0, 8.5, -21.0, STEEL, 0.2, None, "sd_slot"),
     bx("usb_micro", 7.5, 6.0, 3.0, 0.0, -30.5, STEEL, 0.5, None, "usb_port"),
     bx("battery_port", 6.0, 6.0, 4.0, -6.0, -29.0, WHITE, 0.2, None, "battery_port")])
D32P_PINS = [
    pin("3V3", "3V3", "power", "3.3 V output of the regulator (schematic: +3V3). The page gives 3.3 V as the operating voltage.", volts=3.3),
    pin("RESET", "RESET", "ctl", "RESET: the ESP32's EN net (schematic: RESET). It has a pull-up to +3V3 and the reset button to GND. Pulling it low resets the chip."),
    pin("VP", "VP (GPIO36)", "analog", "VP: GPIO36, ADC1 channel 0 (ESP32 datasheet). Input only; the page lists it as an analog input."),
    pin("VN", "VN (GPIO39)", "analog", "VN: GPIO39, ADC1 channel 3 (ESP32 datasheet). Input only; the page lists it as an analog input."),
    pin("34", "34", "input", "GPIO34: input only (ESP32 datasheet: GPIO34 to 39 are input-only)."),
    pin("32", "32", "gpio", "GPIO32: labelled IO32/TFT_LED on the schematic, so it drives the TFT backlight on this board. ADC1 channel 4."),
    pin("33", "33", "gpio", "GPIO33: labelled IO33/TFT_RST on the schematic (TFT reset on this board). ADC1 channel 5."),
    pin("25", "25", "gpio", "GPIO25: DAC1 output (page)."),
    pin("26", "26", "gpio", "GPIO26: DAC2 output (page)."),
    pin("27", "27", "gpio", "GPIO27: labelled IO27/TFT_DC on the schematic (TFT data/command on this board)."),
    pin("14", "14", "gpio", "GPIO14: labelled IO14/TFT_CS on the schematic (TFT chip select on this board)."),
    pin("12", "12", "strap", "GPIO12: labelled IO12/TS_CS on the schematic (touch screen chip select). A strapping pin (ESP32 datasheet, MTDI)."),
    pin("13", "13", "gpio", "GPIO13: general I/O at 3.3 V (schematic: IO13)."),
    pin("EN", "EN (regulator enable)", "ctl", "EN on the header is the enable of the regulator (schematic: EN, through 100 kOhm to VIN). It is not the ESP32's EN; that is the RESET pad."),
    pin("USB", "USB (VBUS)", "power", "USB: the 5 V from the micro-USB port (schematic: VBUS). The 5 V figure is the USB standard; the page does not print it.", volts=5.0),
    pin("BAT", "BAT (battery)", "power", "BAT: the battery connector's positive (schematic: VBAT). The page gives a 3.7 V LiPo as the supported battery.", volts=3.7),
    gnd("GND_1"),
    pin("23", "23", "gpio", "GPIO23: labelled IO23/MOSI on the schematic (SPI MOSI by default)."),
    pin("22", "22", "gpio", "GPIO22: labelled IO22/SCL on the schematic (I2C clock on this board)."),
    pin("TX0", "TX0", "uart", "TX0: UART0 transmit to the CH340C USB serial chip (schematic: TXD0). Wiring a module here breaks uploads."),
    pin("RX0", "RX0", "uart", "RX0: UART0 receive from the CH340C USB serial chip (schematic: RXD0). Wiring a module here breaks uploads."),
    pin("21", "21", "gpio", "GPIO21: labelled IO21/SDA on the schematic (I2C data on this board)."),
    pin("19", "19", "gpio", "GPIO19: labelled IO19/MISO on the schematic."),
    pin("18", "18", "gpio", "GPIO18: labelled IO18/SCK on the schematic."),
    pin("5", "5", "strap", "GPIO5: labelled IO5/SS on the schematic. Also a strapping pin (ESP32 datasheet)."),
    pin("NC_1", "NC", "nc", "Not connected (the photo and the schematic show no net on this pad). Do not wire it."),
    pin("NC_2", "NC", "nc", "Not connected (the photo and the schematic show no net on this pad). Do not wire it."),
    pin("4", "4", "gpio", "GPIO4: labelled IO4/TF_CS on the schematic (SD card chip select on this board)."),
    pin("0", "0", "strap", "GPIO0: labelled IO0 on the schematic. A strapping pin: holding it low at reset enters download mode (ESP32 datasheet)."),
    pin("2", "2", "strap", "GPIO2: labelled IO2 on the schematic. A strapping pin (ESP32 datasheet)."),
    pin("15", "15", "strap", "GPIO15: labelled IO15 on the schematic. A strapping pin (MTDO, ESP32 datasheet)."),
    gnd("GND_2"),
]
D32P_PARTS = [part("module", "ESP32 module with PSRAM", "The Wi-Fi and Bluetooth module with 8 MB PSRAM and 16 MB flash (page). The module part number is not in the sources."),
              part("usb_serial", "CH340C USB serial chip", "Converts the micro-USB port to UART0 (schematic U3)."),
              part("regulator", "3.3 V regulator (ME6211)", "Makes +3V3 from VIN (schematic U2)."),
              part("tft_connector", "TFT connector", "The 1 x 12 TFT display connector (page: TFT port; the photo shows its label)."),
              part("i2c_connector", "LOLIN I2C port", "The 4-pin LOLIN I2C connector (page: LOLIN I2C port)."),
              part("sd_slot", "Micro-SD (TF) slot", "The card slot on SPI (page: TF card slot, SPI mode)."),
              part("usb_port", "Micro-USB port", "Power and programming (schematic P2)."),
              part("battery_port", "Battery connector (PH-2.0)", "The LiPo connector (page: PH-2.0 mm)."),
              ]
D32P_DATA = dict(
    name="LOLIN D32 Pro (ESP32)", category="board",
    summary="A 25.4 x 65 mm ESP32 board with 8 MB PSRAM, 16 MB flash, a TFT port, a LOLIN I2C port, a micro-SD slot and a LiPo charger. The header has two NC pads.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "DAC", "UART", "I2C", "SPI", "Display"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Flash", "16 MB (page)"], ["PSRAM", "8 MB (page)"], ["Operating voltage", "3.3 V; all I/O pins at 3.3 V (page)"],
           ["Battery", "LiPo 3.7 V, PH-2.0 connector, 500 mA max charge (page)"],
           ["Analog inputs", "6: VP, VN, 32, 33, 34, 35 (page)"], ["Analog outputs", "2: 25, 26 (page)"],
           ["Clock", "240 MHz (page)"], ["Size", "65 x 25.4 mm (page; dimension drawing 25.4 x 65.0 mm)"]],
    pins=D32P_PINS, parts=D32P_PARTS,
    gotchas=["All I/O pins are 3.3 V (page). The USB pad is 5 V; never connect it to a GPIO.",
             "The TFT, SD and I2C connectors use GPIOs 4, 14, 21, 22, 27, 32, 33 and 12 (schematic labels). Check the labels before you use those pins for something else.",
             "GPIO34 to GPIO39 are input-only (ESP32 datasheet).",
             "The two NC pads are not connected. Do not wire them.",
             "GPIO0, GPIO2, GPIO5, GPIO12 and GPIO15 are strapping pins (ESP32 datasheet)."],
    model_notes="Outline (25.4 x 65.0 mm) and the two 2.1 mm mounting holes are from the LOLIN dimension drawing. The header pads are the 32 pads read from the top photo, "
                "at columns +-11.43 mm and 2.54 mm pitch, first row 12 mm from the top edge (approximate, from the photo). The module, the USB serial chip, the regulator, the "
                "connectors, the card slot and the buttons are boxes placed by eye. The chip's module part number is not in the sources.",
    sources=[S("LOLIN D32 Pro product page", WEMOS + "d32/d32_pro.html", "specs (16 MB flash, 8 MB PSRAM, LOLIN I2C, TFT port, micro-SD, PH-2.0 battery, 3.3 V, 65 x 25.4 mm)"),
             S("LOLIN D32 Pro top photo", BOARDS + "d32_pro_v2.0.0_1_16x16.jpg", "header pin names and order on both columns (top view), including the two NC pads"),
             S("LOLIN D32 Pro dimension drawing (PDF)", FILES + "dim_d32_pro_v2.0.0.pdf", "25.4 x 65.0 mm outline, 2.1 mm holes 21.4 mm apart, 2.0 mm from the top edge"),
             S("LOLIN D32 Pro schematic (PDF)", FILES + "sch_d32_pro_v2.0.0.pdf", "header net names JP1 and JP2 (3V3, RESET, VP, VN, IO34 ... VBUS, VBAT; GND, IO23 ... IO15, GND), the TFT and SD labels, TXD0 and RXD0, the EN regulator pad"),
             S("Espressif ESP32 datasheet (PDF)", ESP32_DS, "strapping pins, input-only GPIO34 to 39, ADC1 channels for VP and VN")],
    code=dict(title="Blink GPIO5 and read VP", fqbn=D32PRO_FQBN, libraries=[]),
    wiring=[],
)
D32P_SKETCH = """
// Blink the on-board LED on GPIO5 and print the raw ADC value of VP (GPIO36) once a second.
// VP is input only and takes at most 3.3 V. No library is needed.

const int LED_PIN = 5;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  Serial.print("VP raw: ");
  Serial.println(analogRead(36));
  delay(500);
}
"""

# ------------------------------------------------------------------ S3 Pro (25.4 x 65.3 mm)
S3P_H = 65.3
S3P_TOP = S3P_H / 2
S3P_FIRST = 7.1           # NOT measured: the D32 first-row position is used (approximate)
S3P_LEFT = ["3V3", "EN", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "9", "10", "3V3_2", "VIN"]
S3P_RIGHT = ["GND_1", "1", "2", "TX0", "RX0", "42", "41", "40", "39", "38", "0", "13", "12", "11", "GND_2", "GND_3"]
S3P_ANCHORS = []
for i, pid in enumerate(S3P_LEFT):
    S3P_ANCHORS.append((pid, -OUT, round(S3P_TOP - S3P_FIRST - i * PITCH, 3)))
for i, pid in enumerate(S3P_RIGHT):
    S3P_ANCHORS.append((pid, OUT, round(S3P_TOP - S3P_FIRST - i * PITCH, 3)))
S3P_BUILD = build_text(
    "LOLIN S3 Pro (ESP32-S3-WROOM-1, 16 MB flash, 8 MB PSRAM). Units: mm. Z up, board bottom at z=0, module end toward +Y, USB-C toward -Y.\n"
    "Outline 25.4 x 65.3 mm (page size) is a rounded rectangle; the S3 Pro dimension drawing was not measured, so the holes and\n"
    "header pad rows are approximate (the first row is placed like the D32). Header pin names and order are read from the top photo.\n"
    "The module, the USB-C port, the regulator, the charger, the SD slot, the display and I2C connectors and the buttons are boxes placed by eye.",
    "s3pro", (0.25, 0.1, 0.55), rrect(25.4, S3P_H, 2.0), [(-10.7, S3P_TOP - 2.0), (10.7, S3P_TOP - 2.0)], 1.05,
    [(x, y) for x, y, s, i in header_pads(S3P_TOP, S3P_FIRST)], S3P_ANCHORS,
    [bx("module", 18.0, 25.5, 3.1, 0.0, 14.0, STEEL, 0.1, "ESP32-S3", "module"),
     bx("tp4054", 3.5, 3.5, 1.2, -6.0, -6.0, IC, 0.05, "TP4054", "charger"),
     bx("me6211", 3.0, 3.0, 1.2, 4.0, -18.0, IC, 0.05, None, "regulator"),
     bx("usb_c", 9.0, 7.0, 3.2, 0.0, -28.0, STEEL, 0.5, None, "usb_c"),
     bx("battery_port", 5.0, 4.0, 3.0, 6.0, -27.0, WHITE, 0.2, None, "battery_port"),
     bx("sd_slot", 13.0, 10.0, 2.0, 0.0, -8.0, STEEL, 0.2, None, "sd_slot"),
     bx("display_connector", 4.0, 14.0, 3.0, 10.0, -10.0, WHITE, 0.2, None, "display_connector"),
     bx("i2c_connector", 6.0, 4.0, 4.0, -9.0, -18.0, WHITE, 0.2, None, "i2c_connector"),
     bx("reset_button", 4.0, 4.0, 1.5, 8.0, -24.0, STEEL, 0.2, None, "reset_button"),
     bx("boot_button", 4.0, 4.0, 1.5, -7.0, 2.0, STEEL, 0.2, None, "boot_button")])
S3P_PINS = [
    pin("3V3", "3V3", "power", "3.3 V output of the ME6211C33 regulator (schematic: +3V3). The page gives 3.3 V as the operating voltage.", volts=3.3),
    pin("EN", "EN", "ctl", "EN: the ESP32-S3's chip enable (schematic: EN, with a 10 kOhm pull-up to +3V3 and the RST button to GND). High runs the chip."),
    pin("4", "4", "gpio", "GPIO4 (schematic: IO4). General I/O at 3.3 V."),
    pin("5", "5", "gpio", "GPIO5 (schematic: IO5). General I/O at 3.3 V."),
    pin("6", "6", "gpio", "GPIO6 (schematic: IO6). General I/O at 3.3 V."),
    pin("7", "7", "gpio", "GPIO7 (schematic: IO7). General I/O at 3.3 V."),
    pin("15", "15", "gpio", "GPIO15 (schematic: IO15). General I/O at 3.3 V."),
    pin("16", "16", "gpio", "GPIO16 (schematic: IO16). General I/O at 3.3 V."),
    pin("17", "17", "gpio", "GPIO17 (schematic: IO17). General I/O at 3.3 V."),
    pin("18", "18", "gpio", "GPIO18 (schematic: IO18). General I/O at 3.3 V."),
    pin("8", "8", "gpio", "GPIO8 (schematic: IO8). General I/O at 3.3 V."),
    pin("3", "3", "gpio", "GPIO3 (schematic: IO3). General I/O at 3.3 V."),
    pin("9", "9", "gpio", "GPIO9 (schematic: IO9/SDA). The I2C data line on the board's I2C connector (the header label on the schematic)."),
    pin("10", "10", "gpio", "GPIO10 (schematic: IO10/SCL). The I2C clock line on the board's I2C connector (schematic)."),
    pin("3V3_2", "3V3", "power", "+3V3 (second pad, schematic J3 pin 15).", volts=3.3),
    pin("VIN", "VIN", "lead", "VIN: input to the 3.3 V regulator (schematic: from VBUS through a 1N5819W diode and from VBAT through a CJ2301 switch). The page gives no input range for the board's VIN pad, so this model does not state one."),
    gnd("GND_1"),
    pin("1", "1", "gpio", "GPIO1 (schematic: IO1). General I/O at 3.3 V."),
    pin("2", "2", "gpio", "GPIO2 (schematic: IO2). General I/O at 3.3 V."),
    pin("TX0", "TX0", "uart", "TX0: UART0 transmit to the USB serial path (schematic: TXD0). Wiring a module here breaks uploads."),
    pin("RX0", "RX0", "uart", "RX0: UART0 receive (schematic: RXD0). Wiring a module here breaks uploads."),
    pin("42", "42", "gpio", "GPIO42 (schematic: IO42). General I/O at 3.3 V."),
    pin("41", "41", "gpio", "GPIO41 (schematic: IO41). General I/O at 3.3 V."),
    pin("40", "40", "gpio", "GPIO40 (schematic: IO40). General I/O at 3.3 V."),
    pin("39", "39", "gpio", "GPIO39 (schematic: IO39). General I/O at 3.3 V."),
    pin("38", "38", "gpio", "GPIO38 (schematic: IO38, also the WS2812B RGB LED data line on this board). General I/O at 3.3 V."),
    pin("0", "0", "strap", "GPIO0: labelled 0 on the board, next to the boot button. Holding it low at reset enters download mode (strapping pin, ESP32-S3 datasheet)."),
    pin("13", "13", "gpio", "GPIO13 (schematic: IO13/MISO on the SD slot and the header). General I/O at 3.3 V."),
    pin("12", "12", "gpio", "GPIO12 (schematic: IO12/SCK on the SD slot and the header). General I/O at 3.3 V."),
    pin("11", "11", "gpio", "GPIO11 (schematic: IO11/MOSI on the SD slot and the header). General I/O at 3.3 V."),
    gnd("GND_2"),
    gnd("GND_3"),
]
S3P_PARTS = [part("module", "ESP32-S3-WROOM-1 module", "The Wi-Fi, Bluetooth and processor module (schematic U2, page: ESP32-S3-WROOM-1). Its antenna sits at the top edge."),
             part("charger", "TP4054 charger", "Charges the LiPo cell from VBUS (schematic U4, with JP1 for the charge LED and the status pin)."),
             part("regulator", "ME6211C33 3.3 V regulator", "Makes +3V3 from VIN (schematic U1)."),
             part("usb_c", "USB-C port", "Power and programming (schematic J1, USB_C_16P)."),
             part("battery_port", "Battery connector (PH2.0)", "The LiPo connector (schematic P3, PH2.0)."),
             part("sd_slot", "Micro-SD (TF) slot", "The card slot on SPI (schematic P2, label TF_CS:46 on the board)."),
             part("display_connector", "Display connector", "The display connector (schematic J2, SH1.0 10-pin; page: LOLIN DISPLAY port)."),
             part("i2c_connector", "LOLIN I2C port", "The 4-pin I2C connector (schematic P1, SH1.0-4P; page: LOLIN I2C port)."),
             part("reset_button", "RST button (SW1)", "Pulls EN to GND when pressed (schematic SW1)."),
             part("boot_button", "Boot button (SW2, GPIO0)", "Holds GPIO0 low when pressed (schematic SW2, IO0).")]
S3P_DATA = dict(
    name="LOLIN S3 Pro (ESP32-S3)", category="board",
    summary="A 25.4 x 65.3 mm ESP32-S3-WROOM-1 board with 16 MB flash and 8 MB PSRAM, USB-C, a LiPo charger, a micro-SD slot, a display port and a LOLIN I2C port.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "DAC", "UART", "I2C", "SPI", "Display"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-S3-WROOM-1 (page; schematic U2)"], ["Flash", "16 MB, Quad SPI (page)"], ["PSRAM", "8 MB, Octal SPI (page)"],
           ["Operating voltage", "3.3 V (page)"], ["Digital I/O", "25 (page)"], ["Clock", "240 MHz (page)"],
           ["Size", "65.3 x 25.4 mm (page)"]],
    pins=S3P_PINS, parts=S3P_PARTS,
    gotchas=["All I/O pins are 3.3 V (page). Do not feed 5 V into a GPIO.",
             "The header's VIN pad is the regulator input (schematic), not a 3.3 V output. Do not wire it to a signal.",
             "Several GPIOs (9, 10, 11, 12, 13, 46) also feed the SD slot and the I2C port (schematic labels). Check the board labels before you reuse them.",
             "GPIO46 is the SD card chip select on this board (board label TF_CS:46). It is not on the header.",
             "The sources in this model do not give the S3 Pro's header pad positions from a dimension drawing. Treat the pad rows as approximate."],
    model_notes="Outline (25.4 x 65.3 mm, rounded corners) follows the page size, not a measured drawing. The two mounting holes and the header pads are approximate: the "
                "header pin names and order are read from the top photo, the columns are at +-11.43 mm, and the first row is placed like the D32 (7.1 mm from the top edge). "
                "The module, charger, regulator, USB-C, battery connector, SD slot, connectors and buttons are boxes placed by eye.",
    sources=[S("LOLIN S3 Pro product page", WEMOS + "s3/s3_pro.html", "specs (ESP32-S3-WROOM-1, 16 MB flash, 8 MB PSRAM, 3.3 V, 25 I/O, 65.3 x 25.4 mm, I2C, display and SD ports)"),
             S("LOLIN S3 Pro top photo", BOARDS + "s3_pro_v1.0.0_1_16x16.jpg", "header pin names and order on both columns (top view)"),
             S("LOLIN S3 Pro schematic (PDF)", FILES + "sch_s3_pro_v1.0.0.pdf", "header nets: J3 (+3V3, EN, IO4 ... IO10, +3V3, VIN) and J4 (GND, IO1, IO2, TXD0, RXD0, IO42 ... IO11, GND); IO38 to the WS2812B; the regulator input from VBUS and VBAT"),
             S("ESP32-S3-WROOM-1 datasheet (PDF)", ESP32S3_DS, "module name and the S3 family (the module's own pinout is not used for this model)")],
    code=dict(title="Read the boot button on GPIO0", fqbn=S3PRO_FQBN, libraries=[]),
    wiring=[],
)
S3P_SKETCH = """
// Print the state of the boot button on GPIO0 twice a second. The boot button pulls GPIO0 low when pressed.
// No library is needed.

void setup() {
  Serial.begin(115200);
  pinMode(0, INPUT_PULLUP);
}

void loop() {
  Serial.println(digitalRead(0) == LOW ? "boot button pressed" : "boot button released");
  delay(500);
}
"""

for cid, build, data, sketch_name, sketch in [
        ("lolin-d32", D32_BUILD, D32_DATA, "d32_blink_adc", D32_SKETCH),
        ("lolin-d32-pro", D32P_BUILD, D32P_DATA, "d32pro_blink_adc", D32P_SKETCH),
        ("lolin-s3-pro", S3P_BUILD, S3P_DATA, "s3pro_button", S3P_SKETCH)]:
    emit(cid, build, data, sketch_name, sketch)
