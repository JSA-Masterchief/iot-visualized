"""Batch: LOLIN (WEMOS) boards (round 10, group lolin, batch 1).

Boards: S2 mini, S3 mini, C3 mini, C3 Pico, S3 mini Pro, S2 Pico, D1 mini, S3 (WROOM).

Facts come from the LOLIN (wemos.cc) product pages (feature and spec tables), the LOLIN pinout drawings
(PNG, read by eye: pin names, order and the silkscreen labels), the LOLIN dimension drawings (PDF, measured:
outline, mounting holes, header pad rows and columns), the LOLIN schematics (PDF, S2 mini and S2 Pico net
names), and the Espressif datasheets (ESP32-S2, ESP32-S3, ESP32-C3: CHIP_PU / CHIP_EN, strapping pins,
ADC1 channel 0 = GPIO1 on ESP32-S2/S3 and GPIO0 on ESP32-C3).

Geometry: the 25.4 x 34.3 mm mini boards share one outline (dimension drawing: top corners rounded,
bottom-left corner notched). Their header rows are at 7.7 mm below the top edge, 2.54 mm pitch, and the
columns sit at +-11.43 mm (outer) and +-8.89 mm (inner, two-column boards). Chips, USB connectors and
buttons are simplified boxes placed by eye from the pinout drawings.

    python tools/gen/batch_lolin_1.py      (from the repo root; writes components/<id>/)
"""
import math
from common import S, pin, part, emit

WEMOS = "https://www.wemos.cc/en/latest/"
FILES = WEMOS + "_static/files/"
BOARDS = WEMOS + "_static/boards/"
ESP_S2_DS = "https://www.espressif.com/sites/default/files/documentation/esp32-s2_datasheet_en.pdf"
ESP_S3_DS = "https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf"
ESP_C3_DS = "https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf"

BT = 1.6
OUT = 11.43          # outer header column, mm from the centre line
INN = 8.89           # inner header column (two-column boards)
ROW0 = 9.45          # first header row of a 34.3 mm board (7.7 mm below the top edge)
PITCH = 2.54
MINI_ROWS = [round(ROW0 - i * PITCH, 2) for i in range(8)]
GOLD = 'P["gold"]'
STEEL = 'P["steel"]'
WHITE = 'P["white"]'
IC = 'P["ic"]'
PURPLE = (0.22, 0.06, 0.36)


# ------------------------------------------------------------------ geometry helpers

def arc(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def rrect(w, h, r_tr=1.5, r_tl=1.5, r_bl=1.5, r_br=1.5, notch=None):
    """Counter-clockwise outline. notch = (y_top, dx, y_end): a bottom-left chamfer cut as on the mini boards."""
    hw, hh = w / 2, h / 2
    pts = arc(hw - r_br, -hh + r_br, r_br, -90, 0)
    pts += arc(hw - r_tr, hh - r_tr, r_tr, 0, 90)
    pts += arc(-hw + r_tl, hh - r_tl, r_tl, 90, 180)
    if notch:
        y_top, dx, y_end = notch
        pts += [(-hw, y_top), (-hw + dx, y_end)]
        pts += arc(-hw + dx + r_bl, -hh + r_bl, r_bl, 180, 270)
    else:
        pts += arc(-hw + r_bl, -hh + r_bl, r_bl, 180, 270)
    return [(round(x, 3), round(y, 3)) for x, y in pts]


MINI_OUTLINE = rrect(25.4, 34.3, 5.0, 5.0, 1.5, 1.5, notch=(-9.5, 1.9, -10.4))
MINI_HOLES = [(-10.2, 13.85), (10.2, 13.85)]


def box(name, w, d, h, x, y, m, bevel=0.0, label=None, part_id=None, label_size=0.8):
    return dict(name=name, w=w, d=d, h=h, x=x, y=y, m=m, bevel=bevel, label=label, part=part_id,
                label_size=label_size)


def make_build(doc, pcb_name, pcb_rgb, outline, holes, pads, boxes, hole_r=1.0):
    lines = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}"]
    pts = ", ".join(f"({x}, {y})" for x, y in outline)
    lines.append(f'pcb = kit.outline_board("pcb", [{pts}], BT, kit.mat("pcb_{pcb_name}", {pcb_rgb}, 0, .5))')
    for x, y in holes:
        lines.append(f"kit.drill(pcb, {hole_r}, {x}, {y})")
        lines.append(f'kit.torus("hole_ring", {hole_r + 0.35:.2f}, 0.16, {x}, {y}, BT, P["tin"])')
    for b in boxes:
        lines.append(f'kit.box("{b["name"]}", {b["w"]}, {b["d"]}, {b["h"]}, {b["x"]}, {b["y"]}, BT, {b["m"]}, {b["bevel"]})')
        if b["label"]:
            lines.append(f'fam.chip_text("{b["label"]}", {b["label_size"]}, {b["x"]}, {b["y"]}, BT + {b["h"]} + 0.01)')
    for pid, x, y in pads:
        lines.append(f'kit.cyl("pad", 0.6, 0.04, {x}, {y}, BT, {GOLD}, 20)')
        lines.append(f'kit.pin_anchor("{pid}", {x}, {y}, BT + 0.8)')
    for b in boxes:
        if b["part"]:
            lines.append(f'kit.part_anchor("{b["part"]}", {b["x"]}, {b["y"]}, BT + {b["h"]} + 0.6)')
    lines.append("kit.export()")
    return "\n".join(lines) + "\n"


def mini_pads(left_outer, left_inner, right_inner, right_outer):
    """Two-column (S2 mini, S3 mini) layout. Each list runs top to bottom, 8 rows."""
    pads = []
    for col, x in ((left_outer, -OUT), (left_inner, -INN), (right_inner, INN), (right_outer, OUT)):
        for i, pid in enumerate(col):
            pads.append((pid, x, MINI_ROWS[i]))
    return pads


def one_col_pads(left, right):
    """One column per side (C3 mini, D1 mini, S3 mini Pro, C3 Pico with its own rows handled by caller)."""
    pads = []
    for i, pid in enumerate(left):
        pads.append((pid, -OUT, MINI_ROWS[i]))
    for i, pid in enumerate(right):
        pads.append((pid, OUT, MINI_ROWS[i]))
    return pads


def gpio(pid, text=None, kind="gpio", **kw):
    return pin(pid, pid, kind, text or f"GPIO{pid}: a general I/O pin at 3.3 V logic (pinout drawing).", **kw)


def v33(pid, text):
    return pin(pid, "3V3", "power", text, volts=3.3)


def vbus(pid, text):
    return pin(pid, "VBUS", "power", text, volts=5.0)


def gnd(pid):
    return pin(pid, "GND", "gnd", "Ground (0 V). Share it with the Uno and any module you wire to this board.")


def en(pid, text):
    return pin(pid, "EN", "ctl", text)


def adc_pin(pid, text):
    return pin(pid, pid, "analog", text)


PAD_TEXT_GPIO_ADC1 = "ADC1 channel 0 (ESP32-S2/S3 datasheet). Any GPIO can also be routed to SPI, I2C, UART or PWM."

SKETCH_ADC_GPIO1 = """
// Read the ADC on GPIO1 (ADC1 channel 0) once a second and print the raw value.
// Connect a voltage between 0 V and 3.3 V to GPIO1 and GND. No library is used.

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

SKETCH_ADC_GPIO0 = """
// Read the ADC on GPIO0 (ADC1 channel 0 on the ESP32-C3) once a second and print the raw value.
// Connect a voltage between 0 V and 3.3 V to GPIO0 and GND. No library is used.

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}

void loop() {
  int raw = analogRead(0);
  Serial.print("GPIO0 raw ADC: ");
  Serial.println(raw);
  delay(1000);
}
"""

# ================================================================== 1. S2 mini
S2M_PADS = mini_pads(
    ["EN", "3", "5", "7", "9", "11", "12", "3V3"],
    ["1", "2", "4", "6", "8", "10", "13", "14"],
    ["40", "38", "36", "34", "21", "17", "GND_2", "15"],
    ["39", "37", "35", "33", "18", "16", "GND_1", "VBUS"],
)
S2M_BOXES = [
    box("antenna", 14.4, 5.7, 0.05, -0.6, 14.2, GOLD),
    box("mcu", 7.0, 7.0, 1.0, 1.5, 0.75, IC, 0.05, label="ESP32-S2", part_id="mcu"),
    box("usb_c", 9.1, 7.2, 3.2, 0.0, -13.4, STEEL, 0.8, part_id="usb"),
    box("rst_switch", 2.8, 4.0, 2.0, -9.6, -12.8, STEEL, 0.2, part_id="reset"),
    box("boot_switch", 2.8, 4.0, 2.0, 11.6, -12.8, STEEL, 0.2, part_id="boot"),
]
S2M_BUILD = make_build(
    "LOLIN S2 mini (ESP32-S2FH4). Units: mm. Z up, board bottom at z=0, USB-C end toward -Y, front face up.\n"
    "Outline 25.4 x 34.3 mm, mounting holes (2.5 mm from the sides, 3.3 mm from the top) and the 32 header pads\n"
    "come from the LOLIN dimension drawing and pinout drawing. The chip, USB-C, switches and antenna are boxes\n"
    "placed by eye from the pinout drawing.",
    "s2_mini", PURPLE, MINI_OUTLINE, MINI_HOLES, S2M_PADS, S2M_BOXES)
S2M_PINS = [
    en("EN", "Chip enable. On the ESP32-S2 this is CHIP_PU: high runs the chip, low shuts it down (ESP32-S2 datasheet). Do not leave it floating."),
    v33("3V3", "3.3 V output of the board's regulator (schematic: ME6211C33 regulator). Use it for 3.3 V parts only; do not feed 5 V into this pin."),
    vbus("VBUS", "5 V from the USB-C connector (VBUS on the pinout drawing). It is present while USB is plugged in."),
    gnd("GND_1"), gnd("GND_2"),
    gpio("1", "GPIO1: ADC1 channel 0 (ESP32-S2 datasheet). An analog input and a general I/O pin at 3.3 V logic.", kind="analog"),
    gpio("2"), gpio("3"), gpio("4"), gpio("5"), gpio("6"), gpio("7"), gpio("8"), gpio("9"), gpio("10"),
    gpio("11"), gpio("12"), gpio("13"), gpio("14"),
    gpio("15"), gpio("16"), gpio("17"), gpio("18"),
    gpio("21"), gpio("33"), gpio("34"), gpio("35"), gpio("36"), gpio("37"), gpio("38"), gpio("39"), gpio("40"),
]
S2M_PARTS = [
    part("mcu", "ESP32-S2FH4 chip", "The Wi-Fi processor in the middle of the board (ESP32-S2FH4; the product page lists 4 MB flash)."),
    part("usb", "USB-C port", "Power and program upload. The S2 talks to USB directly (schematic: USB D+ and D- go to GPIO19 and GPIO20), so there is no separate USB-serial chip."),
    part("reset", "RST switch", "Resets the chip when pressed. It is labelled RST on the drawing."),
    part("boot", "Second button (GPIO0 on the drawing)", "The button labelled 0 on the drawing, which is GPIO0 (a strapping pin on the ESP32-S2)."),
]
S2M_DATA = dict(
    name="LOLIN S2 mini (ESP32-S2)", category="board",
    summary="A small ESP32-S2 board in the Wemos D1 mini size (25.4 x 34.3 mm) with USB-C and Wi-Fi, for projects that need Wi-Fi and USB in a tiny board.",
    interfaces=["Wi-Fi", "USB", "GPIO", "ADC", "I2C", "SPI", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-S2FH4 (product page)"], ["Flash", "4 MB (product page)"],
           ["Logic", "3.3 V (product page: operating voltage 3.3 V; all I/O at 3.3 V)"],
           ["Power in", "5 V on the USB-C port (VBUS pad)"], ["Size", "34.3 x 25.4 mm (product page; drawing: 25.4 x 34.3)"],
           ["Clock", "240 MHz (product page)"], ["Shields", "Compatible with D1 mini shields (product page)"]],
    pins=S2M_PINS, parts=S2M_PARTS,
    gotchas=["The board is 3.3 V logic. VBUS is 5 V: never connect a 5 V signal to a GPIO pin.",
             "The numbers on the header are GPIO numbers from the pinout drawing, not Arduino D-pin names. GPIO1 is an ADC input (A0 is not printed on this board).",
             "EN is the chip enable (CHIP_PU on the ESP32-S2 datasheet). Do not leave it floating; a switch to ground resets the chip.",
             "The board has no USB-serial chip: schematic USB D+ and D- go to the chip's GPIO19 and GPIO20, so the USB-C port is the chip's own USB."],
    model_notes="Outline (25.4 x 34.3 mm), mounting holes (about 2.0 mm, 2.5 mm from the sides and 3.3 mm from the top), the two header columns at +-11.43 and +-8.89 mm and the 2.54 mm row pitch are from the LOLIN dimension drawing and the pinout drawing (pad positions measured to about 0.1 mm). Header pin order is from the pinout drawing's labels checked against the outer and inner columns. The chip, USB-C shell, switches and antenna are simplified boxes placed by eye from the pinout drawing; their sizes are approximate. The board thickness (1.6 mm) is a standard PCB value, not from the drawing.",
    sources=[S("LOLIN S2 mini product page", WEMOS + "s2/s2_mini.html", "features (ESP32-S2FH4, 4 MB flash, Type-C USB, D1 mini shields), operating voltage 3.3 V, size 34.3 x 25.4 mm"),
             S("LOLIN S2 mini pinout drawing", BOARDS + "s2_mini_v1.0.0_4_16x9.jpg", "header pin names and their order on both sides, the RST and 0 buttons, 3V3 and VBUS pads"),
             S("LOLIN S2 mini dimension drawing (PDF)", FILES + "dim_s2_mini_v1.0.0.pdf", "25.4 x 34.3 mm outline, mounting holes 2.5 mm from the sides, 20.4 mm between hole centres"),
             S("LOLIN S2 mini schematic (PDF)", FILES + "sch_s2_mini_v1.0.0.pdf", "3.3 V regulator (ME6211C33), VBUS, USB D+ and D- on GPIO19 and GPIO20, EN (CHIP_PU) net"),
             S("Espressif ESP32-S2 datasheet", ESP_S2_DS, "CHIP_PU high on, low off, do not float (section 2); ADC1_CH0 on GPIO1 (pin table); input power pins up to 3.6 V (table 5-1)")],
    code=dict(title="Read the ADC on GPIO1", fqbn="esp32:esp32:lolin_s2_mini", libraries=[]),
)
emit("lolin-s2-mini", S2M_BUILD, S2M_DATA, "adc_read", SKETCH_ADC_GPIO1)

# ================================================================== 2. S3 mini
S3M_PADS = mini_pads(
    ["EN", "2", "4", "12", "13", "11", "10", "3V3"],
    ["1", "3", "5", "6", "7", "8", "9", "14"],
    ["33", "37", "38", "34", "21", "17", "GND_2", "15"],
    ["43", "44", "36", "35", "18", "16", "GND_1", "VBUS"],
)
S3M_BOXES = [
    box("antenna", 14.5, 5.1, 0.05, -0.5, 14.8, GOLD),
    box("mcu", 7.4, 7.2, 1.0, -2.25, 2.7, IC, 0.05, label="ESP32-S3", part_id="mcu"),
    box("usb_c", 8.8, 7.9, 3.2, -0.1, -13.2, STEEL, 0.8, part_id="usb"),
    box("rst_switch", 2.8, 4.0, 2.0, -9.5, -13.5, STEEL, 0.2, part_id="reset"),
    box("second_switch", 2.8, 4.0, 2.0, 11.3, -13.5, STEEL, 0.2, part_id="button"),
]
S3M_BUILD = make_build(
    "LOLIN S3 mini (ESP32-S3FH4R2). Units: mm. Z up, board bottom at z=0, USB-C end toward -Y, front face up.\n"
    "Outline 25.4 x 34.3 mm, mounting holes and the 32 header pads come from the LOLIN dimension drawing and the\n"
    "pinout drawing. The chip, USB-C, switches and antenna are boxes placed by eye from the pinout drawing.",
    "s3_mini", (0.16, 0.10, 0.24), MINI_OUTLINE, MINI_HOLES, S3M_PADS, S3M_BOXES)
S3M_PINS = [
    en("EN", "Chip enable. On the ESP32-S3 this is CHIP_PU: high runs the chip, low shuts it down (ESP32-S3 datasheet). Do not leave it floating."),
    v33("3V3", "3.3 V pad from the board's supply (pinout drawing). The board is 3.3 V logic (product page). Do not feed 5 V into it."),
    vbus("VBUS", "5 V from the USB-C connector (VBUS on the pinout drawing)."),
    gnd("GND_1"), gnd("GND_2"),
    gpio("1", "GPIO1: ADC1 channel 0 (ESP32-S3 datasheet). An analog input and a general I/O pin at 3.3 V logic.", kind="analog"),
    gpio("2"), gpio("4"),
    pin("3", "3", "strap", "GPIO3: a strapping pin. The ESP32-S3 datasheet lists GPIO3 among the four strapping pins (with GPIO0, GPIO45, GPIO46) that are read at reset. Keep external loads off it during power-up."),
    gpio("5"), gpio("6"), gpio("7"), gpio("8"), gpio("9"), gpio("10"),
    pin("11", "11", "gpio", "GPIO11: labelled MOSI on the pinout drawing (SPI data out)."),
    pin("12", "12", "gpio", "GPIO12: labelled SCK on the pinout drawing (SPI clock)."),
    pin("13", "13", "gpio", "GPIO13: labelled MISO on the pinout drawing (SPI data in)."),
    gpio("14"),
    pin("15", "15", "gpio", "GPIO15: general I/O at 3.3 V logic (pinout drawing)."),
    gpio("16"), gpio("17"), gpio("18"),
    pin("33", "33", "gpio", "GPIO33: general I/O at 3.3 V logic (pinout drawing)."),
    pin("34", "34", "gpio", "GPIO34: general I/O at 3.3 V logic (pinout drawing)."),
    pin("37", "37", "gpio", "GPIO37: general I/O at 3.3 V logic (pinout drawing)."),
    pin("38", "38", "gpio", "GPIO38: general I/O at 3.3 V logic (pinout drawing)."),
    pin("21", "21", "gpio", "GPIO21: general I/O at 3.3 V logic (pinout drawing)."),
    pin("43", "43", "gpio", "GPIO43: labelled TX on the pinout drawing. Use it as the UART transmit line for a serial module (its RX goes to the module's TX)."),
    pin("44", "44", "gpio", "GPIO44: labelled RX on the pinout drawing. Use it as the UART receive line for a serial module."),
    pin("36", "36", "gpio", "GPIO36: labelled SCL on the pinout drawing (I2C clock)."),
    pin("35", "35", "gpio", "GPIO35: labelled SDA on the pinout drawing (I2C data)."),
]
S3M_PARTS = [
    part("mcu", "ESP32-S3FH4R2 chip", "The Wi-Fi and Bluetooth processor in the middle of the board. The product page lists 4 MB flash and 2 MB PSRAM in the package."),
    part("usb", "USB-C port", "Power and program upload, on the ESP32-S3's own USB (the product page lists Type-C USB with USB OTG)."),
    part("reset", "RST switch", "Resets the chip when pressed. It is labelled RST on the drawing."),
    part("button", "Second button", "A second switch on the board. The pinout drawing does not label it."),
]
S3M_DATA = dict(
    name="LOLIN S3 mini (ESP32-S3)", category="board",
    summary="An ESP32-S3 board in the Wemos D1 mini size (25.4 x 34.3 mm) with USB-C, Wi-Fi and Bluetooth LE, 4 MB flash and 2 MB PSRAM.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "I2C", "SPI", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-S3FH4R2 (product page)"], ["Flash / PSRAM", "4 MB / 2 MB (product page)"],
           ["Logic", "3.3 V (product page: operating voltage 3.3 V)"],
           ["RGB LED", "1 on GPIO47 (product page)"], ["Size", "34.3 x 25.4 mm (product page)"],
           ["Power in", "5 V on the USB-C port (VBUS pad)"]],
    pins=S3M_PINS, parts=S3M_PARTS,
    gotchas=["GPIO3 is a strapping pin (ESP32-S3 datasheet): its level is read at reset, so keep external loads off it during power-up.",
             "The board is 3.3 V logic. VBUS is 5 V: never connect a 5 V signal to a GPIO pin.",
             "The header numbers are GPIO numbers. The pinout drawing prints SPI names on GPIO11, GPIO12 and GPIO13 and I2C on GPIO35 and GPIO36, so use those pins for SPI and I2C.",
             "The RGB LED is on GPIO47 (product page), which is not on the header. Do not wire a second device to it."],
    model_notes="Outline (25.4 x 34.3 mm), mounting holes (about 2.0 mm, 2.5 mm from the sides and 3.3 mm from the top), the two header columns at +-11.43 and +-8.89 mm and the 2.54 mm row pitch are from the LOLIN dimension drawing and the pinout drawing. Pin order is from the pinout drawing's labels; the SPI, UART and I2C names are the drawing's labels. The chip, USB-C shell, switches and antenna are simplified boxes placed by eye; sizes are approximate. The board thickness (1.6 mm) is a standard PCB value.",
    sources=[S("LOLIN S3 mini product page", WEMOS + "s3/s3_mini.html", "features (ESP32-S3FH4R2, 4 MB flash, 2 MB PSRAM, RGB LED on IO47), operating voltage 3.3 V, size 34.3 x 25.4 mm"),
             S("LOLIN S3 mini pinout drawing", BOARDS + "s3_mini_v1.0.0_4_16x9.jpg", "header pin names and order on both sides, SPI, TX, RX, SCL and SDA labels, RST and 3V3 and VBUS pads"),
             S("LOLIN S3 mini dimension drawing (PDF)", FILES + "dim_s3_mini_v1.0.0.pdf", "25.4 x 34.3 mm outline, 22.86 mm between the outer header columns, 7.7 mm to the first row, 8.8 mm to the last"),
             S("Espressif ESP32-S3 datasheet", ESP_S3_DS, "CHIP_PU high on, low off, do not float; strapping pins GPIO0, GPIO3, GPIO45, GPIO46 (section 2 and table 3-1); ADC1_CH0 on GPIO1; input power pins up to 3.6 V")],
    code=dict(title="Read the ADC on GPIO1", fqbn="esp32:esp32:lolin_s3_mini", libraries=[]),
)
emit("lolin-s3-mini", S3M_BUILD, S3M_DATA, "adc_read", SKETCH_ADC_GPIO1)

# ================================================================== 3. C3 mini
C3M_BUILD = make_build(
    "LOLIN C3 mini (ESP32-C3). Units: mm. Z up, board bottom at z=0, USB-C end toward -Y, front face up.\n"
    "Outline 25.4 x 34.3 mm, mounting holes and the 16 header pads (one column per side) come from the LOLIN\n"
    "dimension drawing and the pinout drawing. The chip, USB-C and switches are boxes placed by eye.",
    "c3_mini", PURPLE, MINI_OUTLINE, MINI_HOLES,
    one_col_pads(["EN", "3", "2", "1", "0", "4", "5", "3V3"], ["21", "20", "10", "8", "7", "6", "GND", "VBUS"]),
    [box("mcu", 5.0, 5.0, 0.9, 0.9, 2.95, IC, 0.05, label="ESP32-C3", part_id="mcu"),
     box("usb_c", 8.9, 7.6, 3.2, 0.0, -13.2, STEEL, 0.8, part_id="usb"),
     box("rst_switch", 2.8, 4.0, 2.0, -9.3, -13.5, STEEL, 0.2, part_id="reset"),
     box("boot_switch", 2.8, 4.0, 2.0, 7.0, -13.5, STEEL, 0.2, part_id="button9")])
C3M_PINS = [
    en("EN", "Chip enable. On the ESP32-C3 this is CHIP_EN: high runs the chip, low shuts it down (ESP32-C3 datasheet). Do not leave it floating."),
    v33("3V3", "3.3 V pad from the board's supply (pinout drawing). The board is 3.3 V logic (product page)."),
    vbus("VBUS", "5 V from the USB-C connector (VBUS on the pinout drawing)."),
    gnd("GND"),
    adc_pin("0", "GPIO0: ADC1 channel 0 (ESP32-C3 datasheet), labelled A0 on the pinout drawing. An analog input and a general I/O pin at 3.3 V logic."),
    adc_pin("1", "GPIO1: ADC1 channel 1, labelled A1 on the pinout drawing. An analog input and a general I/O pin at 3.3 V logic."),
    adc_pin("2", "GPIO2: labelled A2 on the pinout drawing. It is also a strapping pin (ESP32-C3 datasheet): read at reset, so keep an external load off it during power-up."),
    adc_pin("3", "GPIO3: labelled A3 on the pinout drawing. An analog input and a general I/O pin at 3.3 V logic."),
    adc_pin("4", "GPIO4: labelled A4 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    adc_pin("5", "GPIO5: labelled A5 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    pin("21", "21", "gpio", "GPIO21: labelled TX on the pinout drawing (UART transmit). Connect it to the RX of a serial module."),
    pin("20", "20", "gpio", "GPIO20: labelled RX on the pinout drawing (UART receive). Connect it to the TX of a serial module."),
    gpio("10"),
    pin("8", "8", "strap", "GPIO8: a strapping pin (ESP32-C3 datasheet lists GPIO2, GPIO8 and GPIO9 as strapping pins). Keep external loads off it during power-up."),
    pin("7", "7", "gpio", "GPIO7: general I/O at 3.3 V logic (pinout drawing). It is printed as the RGB_LED pad: the on-board WS2812 RGB LED is on GPIO7 per the drawing."),
    gpio("6"),
]
C3M_PARTS = [
    part("mcu", "ESP32-C3 chip", "The Wi-Fi and Bluetooth LE processor in the middle of the board (ESP32-C3, 4 MB flash per the product page)."),
    part("usb", "USB-C port", "Power and program upload, on the ESP32-C3's own USB."),
    part("reset", "RST switch", "Resets the chip when pressed. It is labelled RST on the drawing."),
    part("button9", "Button labelled 9", "Button labelled 9 on the drawing (GPIO9, which is a strapping pin on the ESP32-C3)."),
]
C3M_DATA = dict(
    name="LOLIN C3 mini (ESP32-C3)", category="board",
    summary="A small ESP32-C3 board in the Wemos D1 mini size (25.4 x 34.3 mm) with USB-C, Wi-Fi and Bluetooth LE and a single column of 16 header pins.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "I2C", "SPI", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-C3 (product page: Wi-Fi and Bluetooth LE, RISC-V single core)"], ["Flash", "4 MB (product page)"],
           ["Logic", "3.3 V (product page: operating voltage 3.3 V)"], ["RGB LED", "1x WS2812B (product page)"],
           ["Size", "34.3 x 25.4 mm (product page)"], ["Power in", "5 V on the USB-C port (VBUS pad)"]],
    pins=C3M_PINS, parts=C3M_PARTS,
    gotchas=["The board is 3.3 V logic. VBUS is 5 V: never connect a 5 V signal to a GPIO pin.",
             "GPIO2, GPIO8 and GPIO9 are strapping pins on the ESP32-C3 (datasheet). Do not hold them at a fixed level by a wire during power-up.",
             "A0 to A5 are printed on the left side of the drawing and map to GPIO0 to GPIO5. Only these six pins are ADC inputs on this board.",
             "The header numbers are GPIO numbers. TX is GPIO21 and RX is GPIO20 on the pinout drawing: a serial module's TX goes to the board's RX pin."],
    model_notes="Outline (25.4 x 34.3 mm), mounting holes and the 16 header pads (one column per side, 2.54 mm pitch) are from the LOLIN dimension drawing and the pinout drawing. The pads sit at +-11.43 mm. The chip, USB-C shell and switches are simplified boxes placed by eye; sizes are approximate. The board thickness (1.6 mm) is a standard PCB value.",
    sources=[S("LOLIN C3 mini product page", WEMOS + "c3/c3_mini.html", "features (ESP32-C3, 4 MB flash, 12 IO, WS2812B RGB LED), operating voltage 3.3 V, size 34.3 x 25.4 mm"),
             S("LOLIN C3 mini pinout drawing", BOARDS + "c3_mini_v2.1.0_4_16x9.png", "header pin names and order, A0 to A5 labels, TX, RX and RGB_LED labels, EN, 3V3 and VBUS pads"),
             S("LOLIN C3 mini dimension drawing (PDF)", FILES + "dim_c3_mini_v1.0.0.pdf", "25.4 x 34.3 mm outline, holes 2.5 mm from the sides, 22.86 mm between the header columns, 7.7 mm to the first row"),
             S("Espressif ESP32-C3 datasheet", ESP_C3_DS, "CHIP_EN high on, low off (section 2); strapping pins GPIO2, GPIO8, GPIO9; ADC1_CH0 on GPIO0")],
    code=dict(title="Read the ADC on GPIO0", fqbn="esp32:esp32:lolin_c3_mini", libraries=[]),
)
emit("lolin-c3-mini", C3M_BUILD, C3M_DATA, "adc_read", SKETCH_ADC_GPIO0)

# ================================================================== 4. C3 Pico
C3P_BUILD = make_build(
    "LOLIN C3 Pico (ESP32-C3 with a LiPo charger). Units: mm. Z up, board bottom at z=0, USB-C at the bottom.\n"
    "Outline 25.4 x 25.4 mm and the 16 header pads (one column per side, rows 6.35 mm from the centre line down\n"
    "2.54 mm apart) come from the LOLIN dimension drawing and the pinout drawing. The chip, USB-C, battery port,\n"
    "switches and RGB LED are boxes placed by eye.",
    "c3_pico", PURPLE, rrect(25.4, 25.4, 1.2, 1.2, 1.2, 1.2), [],
    [(pid, x, round(6.35 - i * PITCH, 2)) for i, (pid, x) in enumerate(
        [(p, -OUT) for p in ["EN", "3", "2", "1", "0", "4", "5", "3V3"]])] +
    [(pid, OUT, round(6.35 - i * PITCH, 2)) for i, pid in enumerate(["21", "20", "10", "8", "7", "6", "GND", "VIN"])],
    [box("mcu", 5.3, 5.3, 0.9, 2.47, 1.1, IC, 0.05, label="ESP32-C3", part_id="mcu"),
     box("usb_c", 9.0, 7.4, 3.2, 4.0, -9.0, STEEL, 0.8, part_id="usb"),
     box("battery_port", 8.3, 7.5, 2.8, -5.45, -8.7, WHITE, 0.2, part_id="battery"),
     box("i2c_port", 6.0, 4.5, 2.8, -6.2, 10.3, WHITE, 0.2, part_id="i2c"),
     box("rst_switch", 2.8, 4.1, 2.0, -8.2, 2.2, STEEL, 0.2, part_id="reset"),
     box("boot_switch", 2.8, 4.1, 2.0, -5.0, 2.2, STEEL, 0.2, part_id="button9"),
     box("rgb_led", 1.8, 1.8, 0.9, 8.6, -3.3, WHITE, 0.1, part_id="rgb")])
C3P_PINS = [
    en("EN", "Chip enable. On the ESP32-C3 this is CHIP_EN: high runs the chip, low shuts it down (ESP32-C3 datasheet). Do not leave it floating."),
    v33("3V3", "3.3 V output of the board's 500 mA LDO (back view of the pinout drawing: 3.3 V / 500 mA LDO)."),
    pin("VIN", "VIN", "lead", "Power pad marked V (VIN) on the pinout drawing. The LOLIN page does not state its voltage range; the board is normally powered from its Type-C USB port. Leave it unconnected unless you have checked the input range."),
    gnd("GND"),
    adc_pin("0", "GPIO0: ADC1 channel 0 (ESP32-C3 datasheet), labelled A0 on the drawing (MISO on the drawing's SPI legend). An analog input and a general I/O pin."),
    adc_pin("1", "GPIO1: labelled A1 on the drawing (SCK on the drawing's SPI legend). An analog input and a general I/O pin."),
    adc_pin("2", "GPIO2: labelled A2 on the drawing. It is a strapping pin (ESP32-C3 datasheet)."),
    pin("3", "3", "analog", "GPIO3: labelled A3 on the drawing and VBAT on the back view: the battery voltage is routed to this pin (back view of the pinout drawing: Battery to IO3(A3))."),
    adc_pin("4", "GPIO4: labelled A4 on the drawing (MOSI on the drawing's SPI legend). An analog input and a general I/O pin."),
    adc_pin("5", "GPIO5: labelled A5 on the drawing. An analog input and a general I/O pin."),
    pin("21", "21", "gpio", "GPIO21: labelled TX on the pinout drawing (UART transmit). Connect it to the RX of a serial module."),
    pin("20", "20", "gpio", "GPIO20: labelled RX on the pinout drawing (UART receive). Connect it to the TX of a serial module."),
    gpio("10", "GPIO10: labelled 10 on the drawing and SCL in the drawing's I2C legend. I2C clock on this board (pinout drawing)."),
    pin("8", "8", "strap", "GPIO8: labelled SDA on the drawing's I2C legend. It is a strapping pin on the ESP32-C3 (datasheet): keep external loads off it during power-up."),
    pin("7", "7", "gpio", "GPIO7: labelled RGB_LED on the pinout drawing (the on-board WS2812 RGB LED)."),
    gpio("6"),
]
C3P_PARTS = [
    part("mcu", "ESP32-C3 chip", "The Wi-Fi and Bluetooth LE processor on the front of the board."),
    part("usb", "USB-C port", "Power and program upload, on the ESP32-C3's own USB. The back view of the pinout drawing shows an onboard Li-ion charger."),
    part("battery", "Battery port (PH 2.0 mm)", "A two-pin PH 2.0 mm connector for a single-cell LiPo. The pinout drawing says the charger is 4.2 V, 500 mA Li-ion."),
    part("i2c", "LOLIN I2C port", "A small connector for LOLIN I2C modules. It is printed I2C on the board (front pinout drawing)."),
    part("reset", "RST switch", "Resets the chip when pressed. It is labelled RST on the drawing."),
    part("button9", "Button labelled 9", "Button labelled 9 on the drawing (GPIO9: a strapping pin on the ESP32-C3)."),
    part("rgb", "WS2812 RGB LED", "The on-board RGB LED. The pinout drawing labels it WS2812 RGB LED, on GPIO7."),
]
C3P_DATA = dict(
    name="LOLIN C3 Pico (ESP32-C3)", category="board",
    summary="A 25.4 mm square ESP32-C3 board with a LiPo charger, a 3.3 V regulator, a battery port and a LOLIN I2C port, for battery-powered Wi-Fi projects.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "I2C", "SPI", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-C3 (product page)"], ["Flash", "4 MB (product page)"],
           ["Logic", "3.3 V (product page: operating voltage 3.3 V)"],
           ["Battery charger", "500 mA, Li-ion (pinout drawing: 4.2 V / 500 mA)"],
           ["Regulator", "3.3 V / 500 mA LDO (pinout drawing)"],
           ["RGB LED", "1x WS2812 (product page)"], ["Size", "25.4 x 25.4 mm (product page)"]],
    pins=C3P_PINS, parts=C3P_PARTS,
    gotchas=["The board is 3.3 V logic. The GPIO pins must never see more than 3.3 V.",
             "GPIO3 (A3) is the battery voltage input from the charger circuit (back view of the pinout drawing). Do not drive it from another source.",
             "GPIO2 and GPIO8 are strapping pins on the ESP32-C3 (datasheet). Keep external loads off them during power-up.",
             "The VIN pad's voltage is not stated by the maker. Only connect it after you have checked the board's input range."],
    model_notes="Outline (25.4 x 25.4 mm) and the 16 header pads (one column per side, 2.54 mm pitch, 22.86 mm between columns) are from the LOLIN dimension drawing and the pinout drawing. Pin order is from the front pinout drawing's labels. The chip, USB-C shell, battery port, I2C port, switches and RGB LED are simplified boxes placed by eye from the front view; their sizes are approximate. The board thickness (1.6 mm) is a standard PCB value.",
    sources=[S("LOLIN C3 Pico product page", WEMOS + "c3/c3_pico.html", "features (ESP32-C3, 4 MB flash, RGB LED, LOLIN I2C port, battery port with 500 mA charging), 3.3 V operating voltage, size 25.4 x 25.4 mm"),
             S("LOLIN C3 Pico pinout drawing (front and back)", BOARDS + "c3_pico_v1.0.0_4_16x9.png", "front: header pin names and order, A0 to A5 labels, TX, RX, SCL, SDA, RGB_LED, VIN, EN, 3V3; back: 3.3 V / 500 mA LDO, 4.2 V / 500 mA charger, battery to IO3 (A3), enable/disable of the charging LED"),
             S("LOLIN C3 Pico dimension drawing (PDF)", FILES + "dim_c3_pico_v1.0.0.pdf", "25.4 x 25.4 mm outline, 22.86 mm between header columns, 2.54 mm pitch, 6.3 mm from the top edge to the first row"),
             S("Espressif ESP32-C3 datasheet", ESP_C3_DS, "CHIP_EN high on, low off; strapping pins GPIO2, GPIO8, GPIO9; ADC1_CH0 on GPIO0")],
    code=dict(title="Read the ADC on GPIO0", fqbn="esp32:esp32:lolin_c3_pico", libraries=[]),
)
emit("lolin-c3-pico", C3P_BUILD, C3P_DATA, "adc_read", SKETCH_ADC_GPIO0)

# ================================================================== 5. S3 mini Pro
S3P_BUILD = make_build(
    "LOLIN S3 mini Pro (ESP32-S3 with a 0.85 inch TFT). Units: mm. Z up, board bottom at z=0, front (TFT side) up.\n"
    "Outline 25.4 x 34.3 mm, mounting holes and the 16 header pads (one column per side) come from the LOLIN\n"
    "dimension drawing and the front pinout drawing. The TFT, buttons and RGB LED are boxes placed from the front view.",
    "s3_mini_pro", (0.82, 0.82, 0.8), MINI_OUTLINE, MINI_HOLES,
    one_col_pads(["EN", "42", "41", "40", "39", "38", "37", "3V3"], ["43", "44", "11", "12", "13", "14", "GND", "5V"]),
    [box("tft_board", 17.6, 20.9, 1.2, 0.0, 1.1, 'kit.mat("tft_pcb", (0.1, 0.1, 0.12), 0, .5)', 0.1, part_id="tft"),
     box("tft_glass", 15.2, 15.2, 0.3, 0.0, -0.4, 'kit.mat("tft_glass", (0.3, 0.65, 0.9), 0, .15)', 0.0),
     box("reset_switch", 1.4, 2.6, 1.6, -12.9, -13.8, STEEL, 0.2, part_id="reset"),
     box("io0_switch", 3.5, 3.5, 1.6, -7.3, -13.8, STEEL, 0.2, part_id="io0"),
     box("io47_switch", 3.5, 3.5, 1.6, 0.0, -13.8, STEEL, 0.2, part_id="io47"),
     box("io48_switch", 3.5, 3.5, 1.6, 8.1, -13.8, STEEL, 0.2, part_id="io48"),
     box("rgb_led", 1.8, 1.8, 0.8, 6.4, 15.5, WHITE, 0.1, part_id="rgb")])
S3P_PINS = [
    en("EN", "Chip enable. On the ESP32-S3 this is CHIP_PU: high runs the chip, low shuts it down (ESP32-S3 datasheet). Do not leave it floating."),
    pin("42", "42", "gpio", "GPIO42: general I/O at 3.3 V logic (front pinout drawing)."),
    pin("41", "41", "gpio", "GPIO41: general I/O at 3.3 V logic (front pinout drawing)."),
    pin("40", "40", "gpio", "GPIO40: labelled SCK on the front pinout drawing. It is one of the TFT's SPI pins on this board, so using it for something else disturbs the display."),
    pin("39", "39", "gpio", "GPIO39: labelled MISO (MI) on the front pinout drawing. It is on the TFT's SPI bus on this board."),
    pin("38", "38", "gpio", "GPIO38: labelled MOSI (MO) on the front pinout drawing. It is on the TFT's SPI bus on this board."),
    pin("37", "37", "gpio", "GPIO37: general I/O at 3.3 V logic (front pinout drawing)."),
    v33("3V3", "3.3 V pad (front pinout drawing: 3V in the drawing's pad box). The board is 3.3 V logic (product page)."),
    pin("43", "43", "gpio", "GPIO43: labelled TX on the front pinout drawing (UART transmit). Connect it to the RX of a serial module."),
    pin("44", "44", "gpio", "GPIO44: labelled RX on the front pinout drawing (UART receive). Connect it to the TX of a serial module."),
    pin("11", "11", "gpio", "GPIO11: labelled SCL on the front pinout drawing (I2C clock)."),
    pin("12", "12", "gpio", "GPIO12: labelled SDA on the front pinout drawing (I2C data)."),
    pin("13", "13", "gpio", "GPIO13: general I/O at 3.3 V logic (front pinout drawing)."),
    pin("14", "14", "gpio", "GPIO14: general I/O at 3.3 V logic (front pinout drawing)."),
    gnd("GND"),
    pin("5V", "5V", "power", "5 V pad (VBUS in the drawing's legend): the USB 5 V rail from the Type-C port. Do not feed 5 V into a GPIO.", volts=5.0),
]
S3P_PARTS = [
    part("tft", "0.85 inch TFT display (128 x 128)", "A 128 x 128 colour display on the front of the board. The product page says it is an ST7789 or GC9A01 panel. It uses GPIO38, GPIO39 and GPIO40 for its SPI bus (front pinout drawing)."),
    part("reset", "RESET button", "Resets the chip. It sits on the left edge, outside the header, and is labelled RESET on the drawing."),
    part("io0", "IO0 button", "One of the three buttons (product page: IO0, IO47, IO48). Labelled 0 on the drawing. GPIO0 is a strapping pin on the ESP32-S3 (datasheet)."),
    part("io47", "IO47 button", "Labelled 47 on the drawing. A general button on GPIO47."),
    part("io48", "IO48 button", "Labelled 48 on the drawing. A general button on GPIO48."),
    part("rgb", "RGB LED", "The RGB LED at the top right. The drawing says data is on IO8 and power is on IO7."),
]
S3P_DATA = dict(
    name="LOLIN S3 mini Pro (ESP32-S3 with TFT)", category="board",
    summary="An ESP32-S3 board in the D1 mini size with a built-in 0.85 inch 128 x 128 TFT, three buttons, an RGB LED and a 6-axis IMU.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "I2C", "SPI", "UART", "Display"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-S3FH4R2 (product page)"], ["Flash / PSRAM", "4 MB / 2 MB (product page)"],
           ["Display", "0.85 inch, 128 x 128, ST7789 or GC9A01 (product page)"],
           ["IMU", "QMI8658C, 6-axis, at I2C address 0x6B (back view of the pinout drawing)"],
           ["Logic", "3.3 V (product page)"], ["Size", "34.3 x 25.4 mm (product page)"]],
    pins=S3P_PINS, parts=S3P_PARTS,
    gotchas=["GPIO38, GPIO39 and GPIO40 are the built-in TFT's SPI pins (front pinout drawing). Using them for other devices can break the display.",
             "The board is 3.3 V logic. The 5 V pad is USB power: never connect a 5 V signal to a GPIO.",
             "GPIO0 (the IO0 button) is a strapping pin on the ESP32-S3 (datasheet). Do not hold it low by an external wire at power-up.",
             "The 3V3 pad is the regulated 3.3 V output; the 5V pad is the USB 5 V rail. Check which one a module needs before you wire it."],
    model_notes="Outline (25.4 x 34.3 mm), mounting holes, and the 16 header pads (one column per side at +-11.43 mm, 2.54 mm pitch) are from the LOLIN dimension drawing and the front pinout drawing. The TFT is a box of the drawn size, the three buttons and the RGB LED are placed from the front view. The ESP32-S3 chip and the IMU are on the back of the board and are not drawn on this model. The pin order is the front (TFT) view.",
    sources=[S("LOLIN S3 mini Pro product page", WEMOS + "s3/s3_mini_pro.html", "features (ESP32-S3FH4R2, 0.85 inch 128x128 TFT, QMI8658C IMU, RGB LED data IO8 and power IO7, three buttons IO0 IO47 IO48, IR on IO9), 3.3 V operating voltage, size 34.3 x 25.4 mm"),
             S("LOLIN S3 mini Pro pinout drawing (front)", BOARDS + "s3_mini_pro_v1.0.0_4_16x9.png", "front view: header pin names and order, SCK, MI, MO, TX, RX, SCL, SDA labels, RESET, IO0, IO47, IO48, RGB LED labels"),
             S("LOLIN S3 mini Pro pinout drawing (back)", BOARDS + "s3_mini_pro_v1.0.0_5_16x9.png", "back view: IMU QMI8658C at 0x6B, the 4-pin I2C connector, IR on IO9, 3.3 V / 2 A DC/DC"),
             S("LOLIN S3 mini Pro dimension drawing (PDF)", FILES + "dim_s3_mini_pro_v1.0.0.pdf", "25.4 x 34.3 mm outline, 20.4 mm between hole centres, 2.5 mm from the sides"),
             S("Espressif ESP32-S3 datasheet", ESP_S3_DS, "CHIP_PU high on, low off; strapping pins GPIO0, GPIO3, GPIO45, GPIO46")],
    code=dict(title="Toggle GPIO13 and print", fqbn="esp32:esp32:lolin_s3_mini_pro", libraries=[]),
)
S3P_SKETCH = """
// Toggle GPIO13 once a second and print the state. GPIO13 is a plain header pin on this board.
// Put an LED and a 220 Ohm resistor from GPIO13 to GND to see it blink. No library is used.

bool on = false;

void setup() {
  Serial.begin(115200);
  pinMode(13, OUTPUT);
}

void loop() {
  on = !on;
  digitalWrite(13, on ? HIGH : LOW);
  Serial.println(on ? "GPIO13 high" : "GPIO13 low");
  delay(1000);
}
"""
emit("lolin-s3-mini-pro", S3P_BUILD, S3P_DATA, "toggle_gpio13", S3P_SKETCH)

# ================================================================== 6. S2 Pico
S2P_ROWS_L = [round(19.93 - i * PITCH, 2) for i in range(8)]
S2P_ROWS_R = [round(19.93 - i * PITCH, 2) for i in range(16)]
S2P_PADS = ([(pid, -10.16, y) for pid, y in zip(["1", "2", "3", "4", "5", "6", "7", "3V3"], S2P_ROWS_L)] +
            [(pid, 10.16, y) for pid, y in zip(["38", "37", "36", "35", "34", "33", "21", "17", "16", "15", "14",
                                              "13", "12", "11", "VBUS", "GND"], S2P_ROWS_R)])
S2P_BUILD = make_build(
    "LOLIN S2 Pico (ESP32-S2). Units: mm. Z up, board bottom at z=0, USB-C end toward -Y, front face up.\n"
    "Outline 23 x 50 mm, four mounting holes (19 mm between the hole centres, 2 mm from the ends) and the 24 header\n"
    "pads (8 on the left, 16 on the right, 20.32 mm apart) come from the LOLIN dimension drawing and the pinout\n"
    "drawing. The chip, USB-C, switches and I2C port are boxes placed by eye.",
    "s2_pico", (0.3, 0.12, 0.5), rrect(23.0, 50.0, 2.5, 2.5, 2.5, 2.5),
    [(9.5, 23.0), (-9.5, 23.0), (9.5, -23.0), (-9.5, -23.0)], S2P_PADS,
    [box("mcu", 7.2, 7.5, 1.0, 2.8, 9.1, IC, 0.05, label="ESP32-S2", part_id="mcu"),
     box("usb_c", 9.0, 7.0, 3.2, 0.0, -21.5, STEEL, 0.8, part_id="usb"),
     box("reset_switch", 2.6, 4.0, 2.0, -10.3, -18.3, STEEL, 0.2, part_id="reset"),
     box("boot_switch", 2.6, 4.0, 2.0, -10.3, -11.6, STEEL, 0.2, part_id="boot0"),
     box("i2c_port", 4.2, 6.6, 2.6, -9.3, -3.4, WHITE, 0.2, part_id="i2c")],
    hole_r=1.0)
S2P_PINS = [
    pin("1", "1", "analog", "GPIO1: labelled A0 on the pinout drawing. ADC1 channel 0 (ESP32-S2 datasheet). An analog input and a general I/O pin at 3.3 V logic."),
    gpio("2", "GPIO2: labelled A1 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    gpio("3", "GPIO3: labelled A2 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    gpio("4", "GPIO4: labelled A3 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    gpio("5", "GPIO5: labelled A4 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    gpio("6", "GPIO6: labelled A5 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    gpio("7", "GPIO7: labelled A6 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    v33("3V3", "3.3 V pad from the board's regulator (pinout drawing: red 3.3V pads). Use it for 3.3 V parts only."),
    gpio("38", "GPIO38: general I/O at 3.3 V logic (pinout drawing)."),
    gpio("37", "GPIO37: labelled MISO on the pinout drawing (SPI data in). General I/O at 3.3 V logic."),
    gpio("36", "GPIO36: labelled SCK on the pinout drawing (SPI clock). General I/O at 3.3 V logic."),
    gpio("35", "GPIO35: labelled MOSI on the pinout drawing (SPI data out). General I/O at 3.3 V logic."),
    gpio("34", "GPIO34: labelled SS on the pinout drawing (SPI chip select). General I/O at 3.3 V logic."),
    gpio("33", "GPIO33: general I/O at 3.3 V logic (pinout drawing)."),
    gpio("21", "GPIO21: general I/O at 3.3 V logic (pinout drawing)."),
    pin("17", "17", "gpio", "GPIO17: labelled A16 and DAC1 on the pinout drawing. General I/O at 3.3 V logic."),
    gpio("16", "GPIO16: labelled A15 on the pinout drawing (ADC). General I/O at 3.3 V logic."),
    gpio("15", "GPIO15: labelled A14 on the pinout drawing (ADC). General I/O at 3.3 V logic."),
    gpio("14", "GPIO14: labelled A13 on the pinout drawing (ADC). General I/O at 3.3 V logic."),
    gpio("13", "GPIO13: labelled A12 on the pinout drawing (ADC). General I/O at 3.3 V logic."),
    gpio("12", "GPIO12: labelled A11 on the pinout drawing (ADC). General I/O at 3.3 V logic."),
    gpio("11", "GPIO11: labelled A10 on the pinout drawing (ADC). General I/O at 3.3 V logic."),
    vbus("VBUS", "5 V from the USB-C connector (VBUS on the pinout drawing)."),
    gnd("GND"),
]
S2P_PARTS = [
    part("mcu", "ESP32-S2 chip", "The Wi-Fi processor on the top half of the board (ESP32-S2FN4R2 per the product page)."),
    part("usb", "USB-C port", "Power and program upload, on the ESP32-S2's own USB."),
    part("reset", "RESET switch", "Resets the chip when pressed. It is labelled RESET on the drawing."),
    part("boot0", "Button labelled 0", "Labelled 0 on the drawing (GPIO0). Hold it while you plug in USB to enter the download mode."),
    part("i2c", "LOLIN I2C port", "A connector for LOLIN I2C modules. It is printed I2C on the board, next to the 3.3V, 9, 8 and GND pads, which are not on the header."),
]
S2P_DATA = dict(
    name="LOLIN S2 Pico (ESP32-S2)", category="board",
    summary="A 23 x 50 mm ESP32-S2 board with USB-C, a LOLIN I2C port and two header columns (24 pins), in the Raspberry Pi Pico-style long format.",
    interfaces=["Wi-Fi", "USB", "GPIO", "ADC", "I2C", "SPI", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-S2FN4R2 (product page)"], ["Flash / PSRAM", "4 MB / 2 MB (product page)"],
           ["Logic", "3.3 V (product page: operating voltage 3.3 V)"],
           ["Display", "The product page lists a 128 x 32 OLED (SSD1306); it is not drawn on this model"],
           ["Size", "50 x 23 mm (product page; drawing 23 x 50 mm)"]],
    pins=S2P_PINS, parts=S2P_PARTS,
    gotchas=["The board is 3.3 V logic. VBUS is 5 V: never connect a 5 V signal to a GPIO pin.",
             "The header's left column is 8 pins and its right column is 16 pins. The 3.3V, 9, 8, GND, 0, RESET and 18 pads beside the I2C port and buttons are not on the header.",
             "GPIO18 is labelled OLED RESET on the pinout drawing. It is not on the header; use it only for the OLED if you add one.",
             "The board's numbers A0 to A16 are ADC names from the drawing: A0 is GPIO1."],
    model_notes="Outline (23 x 50 mm), the four mounting holes (2.0 mm, 2 mm from each end, 19 mm apart), and the header (left column 8 pads, right column 16 pads, 2.54 mm pitch, 20.32 mm between columns) are from the LOLIN dimension drawing and the pinout drawing. The 3.3V, 9, 8, GND, 0, RESET and 18 pads and the I2C connector are outside this header and are only modelled as boxes. The chip, USB-C, switches and I2C port are simplified boxes placed by eye. The OLED that the product page lists is not drawn here.",
    sources=[S("LOLIN S2 Pico product page", WEMOS + "s2/s2_pico.html", "features (ESP32-S2FN4R2, 128x32 OLED SSD1306, Type-C USB, 4 MB flash, 2 MB PSRAM), 3.3 V operating voltage, size 50 x 23 mm"),
             S("LOLIN S2 Pico pinout drawing", BOARDS + "s2_pico_v1.0.0_4_16x9.png", "header pin names: A0 to A16, GPIO numbers, SPI (MISO, SCK, MOSI, SS), 3V3, VBUS, GND, RST, OLED RESET labels"),
             S("LOLIN S2 Pico dimension drawing (PDF)", FILES + "dim_s2_pico_v1.0.0.pdf", "23 x 50 mm outline, holes at 19 mm and 46 mm, header column spacing 20.3 mm and 2.54 mm pitch"),
             S("LOLIN S2 Pico schematic (PDF)", FILES + "sch_s2_pico_v1.0.0.pdf", "reviewed for the board's power and enable nets; not used for a pin assignment"),
             S("Espressif ESP32-S2 datasheet", ESP_S2_DS, "ADC1_CH0 on GPIO1; input power pins up to 3.6 V (table 5-1)")],
    code=dict(title="Read the ADC on GPIO1", fqbn="esp32:esp32:lolin_s2_pico", libraries=[]),
)
emit("lolin-s2-pico", S2P_BUILD, S2P_DATA, "adc_read", SKETCH_ADC_GPIO1)

# ================================================================== 7. D1 mini (ESP8266)
D1_BUILD = make_build(
    "LOLIN D1 mini (ESP-8266EX). Units: mm. Z up, board bottom at z=0, USB-C end toward -Y, front face up.\n"
    "Outline 25.4 x 34.3 mm, mounting holes and the 16 header pads (one column per side) come from the LOLIN\n"
    "dimension drawing and the pinout drawing. The chip, flash, USB-C, reset switch and I2C port are boxes placed by eye.",
    "d1_mini", (0.1, 0.3, 0.6), MINI_OUTLINE, MINI_HOLES,
    one_col_pads(["RST", "A0", "16", "14", "12", "13", "15", "3V3"], ["TX", "RX", "5", "4", "0", "2", "GND", "VBUS"]),
    [box("mcu", 5.2, 5.2, 0.9, 2.9, 3.8, IC, 0.05, label="ESP8266", part_id="mcu"),
     box("flash", 4.7, 5.1, 0.9, -6.5, 4.75, IC, 0.05, label="FLASH", part_id="flash"),
     box("usb_c", 9.0, 7.5, 3.2, 0.1, -13.6, STEEL, 0.8, part_id="usb"),
     box("rst_switch", 2.8, 5.1, 2.0, -9.8, -14.0, STEEL, 0.2, part_id="reset"),
     box("i2c_port", 4.2, 6.0, 2.8, 10.6, -12.6, WHITE, 0.2, part_id="i2c")])
D1_PINS = [
    pin("RST", "RST", "ctl", "Reset pin of the ESP8266 (labelled RST on the pinout drawing). Use it as a reset input only; check the ESP8266 datasheet before you add anything else to it."),
    pin("A0", "A0", "analog", "A0: the board's only analog input (pinout drawing). The product page gives 3.2 V as the maximum input, so never feed it 3.3 V or 5 V."),
    gpio("16", "GPIO16: general I/O at 3.3 V logic (pinout drawing). The drawing does not print the Arduino D-names; the product page says interrupt, PWM and one-wire work on the digital pins except D0."),
    pin("14", "14", "gpio", "GPIO14: labelled SCK on the pinout drawing (SPI clock)."),
    pin("12", "12", "gpio", "GPIO12: labelled MISO on the pinout drawing (SPI data in)."),
    pin("13", "13", "gpio", "GPIO13: labelled MOSI on the pinout drawing (SPI data out)."),
    pin("15", "15", "strap", "GPIO15: a strapping pin (MTDO, ESP8266 datasheet). Its level at reset selects the boot mode, so keep external loads off it during power-up."),
    v33("3V3", "3.3 V pad from the board's regulator (pinout drawing). All I/O runs at 3.3 V (product page)."),
    pin("TX", "TX", "uart", "UART transmit (labelled TX on the pinout drawing). It is wired to the board's CH340 USB-serial chip, which uploads and Serial output use, so a module on this pin shares that link. Connect it to the RX of a serial module."),
    pin("RX", "RX", "uart", "UART receive (labelled RX on the pinout drawing). It is wired to the board's CH340 USB-serial chip, which uploads and Serial output use, so a module on this pin shares that link. Connect it to the TX of a serial module."),
    pin("5", "5", "gpio", "GPIO5: labelled SCL on the pinout drawing (I2C clock)."),
    pin("4", "4", "gpio", "GPIO4: labelled SDA on the pinout drawing (I2C data)."),
    pin("0", "0", "strap", "GPIO0: a strapping pin (ESP8266 datasheet). Its level at reset selects the boot mode, so keep external loads off it during power-up."),
    pin("2", "2", "strap", "GPIO2: labelled LED on the pinout drawing. The on-board LED is on this pin. It is also a strapping pin (ESP8266 datasheet): keep external loads off it during power-up."),
    gnd("GND"),
    vbus("VBUS", "5 V from the USB Type-C port (VBUS on the pinout drawing). Do not feed 5 V into a GPIO."),
]
D1_PARTS = [
    part("mcu", "ESP8266EX chip", "The Wi-Fi processor on the top half of the board (product page: ESP-8266EX)."),
    part("flash", "SPI flash", "The program memory chip next to the processor. The product page says 4 MB flash."),
    part("usb", "USB Type-C port", "Power and program upload through the board's USB port (product page: Type-C USB Port, CH340 driver)."),
    part("reset", "RST switch", "Resets the chip when pressed. It is labelled RST on the drawing."),
    part("i2c", "LOLIN I2C port", "A small connector for LOLIN I2C modules (product page). Its four pads (GND, 4, 5, 3.3 V) are a separate connector, not the header."),
]
D1_DATA = dict(
    name="LOLIN D1 mini (ESP8266)", category="board",
    summary="The classic Wemos D1 mini: an ESP8266 Wi-Fi board with USB-C, 4 MB flash and 11 digital pins in the 25.4 x 34.3 mm D1 mini size, the format most D1 mini shields use.",
    interfaces=["Wi-Fi", "USB", "GPIO", "ADC", "I2C", "SPI", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP-8266EX (product page)"], ["Flash", "4 MB (product page)"],
           ["Logic", "3.3 V; all I/O pins at 3.3 V (product page)"],
           ["Analog input", "1 (A0), 3.2 V maximum (product page)"],
           ["Digital I/O", "11 (product page)"], ["Clock", "80 / 160 MHz (product page)"],
           ["Size", "34.2 x 25.6 mm (product page; drawing 25.4 x 34.3 mm)"]],
    pins=D1_PINS, parts=D1_PARTS,
    gotchas=["A0 is the only analog input and takes at most 3.2 V (product page). Feeding it 3.3 V or 5 V can damage the chip.",
             "All I/O pins are 3.3 V logic (product page). VBUS is 5 V: never connect a 5 V signal to a GPIO.",
             "The pinout drawing prints GPIO numbers and a few functions (SCK, MISO, MOSI, SCL, SDA, LED). It does not print the Arduino D-names, so use the GPIO numbers in your sketch.",
             "The product page says interrupt, PWM and one-wire are not supported on D0; check that pin before you use it for any of these."],
    model_notes="Outline and holes (25.4 x 34.3 mm, holes about 2.0 mm, 2.5 mm from the sides and 3.3 mm from the top) and the 16 header pads (one column per side at +-11.43 mm, 2.54 mm pitch, first row 7.7 mm from the top edge) come from the LOLIN dimension drawing and the pinout drawing. The product page gives the size as 34.2 x 25.6 mm; the drawing is used here and the difference is under 0.5 mm. The chip, flash, USB-C, switch and I2C port are simplified boxes placed by eye. The ESP8266 is not in the sources as a datasheet, so no register or electrical limits are stated beyond the product page's.",
    sources=[S("LOLIN D1 mini product page", WEMOS + "d1/d1_mini.html", "features (ESP-8266EX, 4 MB flash, 11 digital IO, 1 analog input at 3.2 V max, Type-C USB, LOLIN I2C port), 3.3 V operating voltage, size 34.2 x 25.6 mm"),
             S("LOLIN D1 mini pinout drawing", BOARDS + "d1_mini_v4.0.0_5_16x9.png", "header pin names and order, SCK, MISO, MOSI, SCL, SDA and LED labels, RST, A0, TX, RX, 3V3, VBUS, GND"),
             S("LOLIN D1 mini dimension drawing (PDF)", FILES + "dim_d1_mini_v4.0.0.pdf", "25.4 x 34.3 mm outline, holes 2.5 mm from the sides, 20.4 mm between hole centres, 7.7 mm to the first row and 8.8 mm to the last")],
    code=dict(title="Blink the LED and read A0", fqbn="esp8266:esp8266:d1_mini", libraries=[]),
)
D1_SKETCH = """
// Toggle the on-board LED (GPIO2) once a second and print the A0 reading.
// A0 takes at most 3.2 V on this board (product page). No library is used.

bool on = false;

void setup() {
  Serial.begin(115200);
  pinMode(2, OUTPUT);
}

void loop() {
  on = !on;
  digitalWrite(2, on ? HIGH : LOW);
  Serial.print("A0 = ");
  Serial.println(analogRead(A0));
  delay(1000);
}
"""
emit("lolin-d1-mini", D1_BUILD, D1_DATA, "blink_and_a0", D1_SKETCH)

# ================================================================== 8. LOLIN S3 (WROOM, 2 x 20 pins)
S3W_LEFT = ["3V3", "3V3_2", "RESET", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10", "11", "12", "5V", "GND_1"]
S3W_RIGHT = ["GND_2", "1", "2", "TX0", "RX0", "42", "41", "40", "39", "38", "0", "45", "48", "47", "21", "14", "13", "GND_3", "GND_4", "GND_5"]
S3W_ROWS = [round(28.38 - i * PITCH, 2) for i in range(20)]
S3W_PADS = ([(pid, -OUT, y) for pid, y in zip(S3W_LEFT, S3W_ROWS)] +
            [(pid, OUT, y) for pid, y in zip(S3W_RIGHT, S3W_ROWS)])
S3W_BUILD = make_build(
    "LOLIN S3 (ESP32-S3-WROOM-1). Units: mm. Z up, board bottom at z=0, USB-C end toward -Y, front face up.\n"
    "Board body 25.4 x 59.3 mm and the two 20-pin header strips (2.54 mm pitch, 1.27 mm margin at each end,\n"
    "columns at +-11.43 mm) come from the LOLIN dimension drawing and the pinout drawing. The module (body only;\n"
    "its antenna overhangs the board edge and is not modelled), the two USB-C ports, the switches and the I2C\n"
    "port are boxes placed from the drawing.",
    "s3", (0.2, 0.06, 0.3), rrect(25.4, 59.3, 1.2, 1.2, 1.2, 1.2), [], S3W_PADS,
    [box("mcu", 16.4, 19.45, 3.1, 0.2, 19.9, 'kit.mat("wroom_can", (0.8, 0.8, 0.78), 0.6, .35)', 0.1, label="ESP32-S3", part_id="mcu"),
     box("usb_otg", 8.7, 7.65, 3.2, -6.2, -25.8, STEEL, 0.8, part_id="usb_otg"),
     box("usb_uart", 8.8, 7.65, 3.2, 6.4, -25.8, STEEL, 0.8, part_id="usb_uart"),
     box("reset_switch", 2.6, 4.0, 2.0, -5.2, -17.0, STEEL, 0.2, part_id="reset"),
     box("boot_switch", 2.6, 4.0, 2.0, 6.8, -17.0, STEEL, 0.2, part_id="boot"),
     box("i2c_port", 6.0, 3.0, 3.2, -2.4, -9.2, WHITE, 0.2, part_id="i2c"),
     box("uart_chip", 3.1, 3.0, 0.9, 6.0, -9.4, IC, 0.05)])


def gp(n, text=None, kind="gpio"):
    return pin(str(n), str(n), kind, text or f"GPIO{n}: general I/O at 3.3 V logic (pinout drawing).")


S3W_PINS = [
    pin("3V3", "3V3", "power", "3.3 V pad (pinout drawing: red 3.3V pad). The board's operating voltage is 3.3 V (product page).", volts=3.3),
    pin("3V3_2", "3V3", "power", "Second 3.3 V pad (pinout drawing).", volts=3.3),
    pin("RESET", "RESET", "ctl", "Reset pad (labelled RESET on the pinout drawing; EN on the board silkscreen). It is the chip's enable and reset line. Do not leave it floating; a button to ground resets the board."),
    gp(4), gp(5), gp(6), gp(7), gp(15), gp(16), gp(17), gp(18), gp(8),
    pin("3", "3", "strap", "GPIO3: a strapping pin on the ESP32-S3 (datasheet). Its level is read at reset, so keep external loads off it during power-up."),
    pin("46", "46", "strap", "GPIO46: a strapping pin on the ESP32-S3 (datasheet). Keep external loads off it during power-up."),
    gp(9),
    pin("10", "10", "gpio", "GPIO10: labelled SS on the pinout drawing (SPI chip select)."),
    pin("11", "11", "gpio", "GPIO11: labelled MOSI on the pinout drawing (SPI data out)."),
    pin("12", "12", "gpio", "GPIO12: labelled SCK on the pinout drawing (SPI clock)."),
    pin("5V", "5V", "power", "5 V pad from the USB port (pinout drawing: 5V). Do not feed 5 V into a GPIO.", volts=5.0),
    gnd("GND_1"),
    gnd("GND_2"), gnd("GND_3"), gnd("GND_4"), gnd("GND_5"),
    gp(1, "GPIO1: labelled A0 on the pinout drawing. ADC1 channel 0 (ESP32-S3 datasheet), an analog input and a general I/O pin.", kind="analog"),
    gp(2, "GPIO2: labelled A1 on the pinout drawing (ADC). A general I/O pin at 3.3 V logic."),
    pin("TX0", "TX0", "uart", "UART0 transmit (labelled TX0 on the pinout drawing). The drawing labels the right-hand USB-C port UART, and this pin is that UART, so a module on this pin shares that link. Connect it to the RX of a serial module."),
    pin("RX0", "RX0", "uart", "UART0 receive (labelled RX0 on the pinout drawing). The drawing labels the right-hand USB-C port UART, and this pin is that UART, so a module on this pin shares that link. Connect it to the TX of a serial module."),
    gp(42), gp(41), gp(40), gp(39), gp(38, "GPIO38: labelled RGB_LED on the pinout drawing (the on-board RGB LED)."),
    pin("0", "0", "strap", "GPIO0: labelled Button on the pinout drawing (the boot button). A strapping pin on the ESP32-S3 (datasheet)."),
    pin("45", "45", "strap", "GPIO45: a strapping pin on the ESP32-S3 (datasheet). Keep external loads off it during power-up."),
    gp(48), gp(47),
    gp(21),
    gp(14),
    pin("13", "13", "gpio", "GPIO13: labelled MISO on the pinout drawing (SPI data in)."),
]
S3W_PARTS = [
    part("mcu", "ESP32-S3-WROOM-1 module", "The Wi-Fi and Bluetooth module, the large shielded box at the top of the board. The product page lists 16 MB flash and 8 MB PSRAM."),
    part("usb_otg", "USB-C port (OTG)", "The left USB-C port. The pinout drawing labels it OTG: it is the ESP32-S3's own USB."),
    part("usb_uart", "USB-C port (UART)", "The right USB-C port. The pinout drawing labels it UART."),
    part("reset", "RESET switch", "Resets the chip when pressed. It is labelled RST on the drawing."),
    part("boot", "IO0 button", "The button labelled IO0 on the drawing (GPIO0). GPIO0 is a strapping pin on the ESP32-S3 (datasheet)."),
    part("i2c", "LOLIN I2C port", "A 4-pin connector for LOLIN I2C modules (the drawing labels it I2C, SH1.0 4P)."),
]
S3W_DATA = dict(
    name="LOLIN S3 (ESP32-S3-WROOM-1)", category="board",
    summary="A 25.4 mm wide ESP32-S3 board with two USB-C ports, 16 MB flash, 8 MB PSRAM, 40 header pins and a LOLIN I2C port.",
    interfaces=["Wi-Fi", "Bluetooth", "USB", "GPIO", "ADC", "I2C", "SPI", "UART"],
    logic_v=3.3, max_input_v=3.3,
    specs=[["Chip", "ESP32-S3-WROOM-1 (product page)"], ["Flash / PSRAM", "16 MB (quad SPI) / 8 MB (octal SPI) (product page)"],
           ["Logic", "3.3 V (product page: operating voltage 3.3 V)"],
           ["USB", "2 x Type-C USB, one for OTG and one for UART (product page)"],
           ["Digital I/O", "31 (product page)"], ["Size", "65.3 x 25.4 mm with the antenna (product page); board body 59.3 mm (drawing)"]],
    pins=S3W_PINS, parts=S3W_PARTS,
    gotchas=["GPIO0, GPIO3, GPIO45 and GPIO46 are strapping pins on the ESP32-S3 (datasheet). The IO0 button is on GPIO0, so holding it at reset changes the boot mode.",
             "The board is 3.3 V logic. The 5V pad is USB power: never connect a 5 V signal to a GPIO.",
             "The drawing labels GPIO38 as RGB_LED (the on-board RGB LED) and GPIO0 as the Button. Do not wire a second device to those pins without a plan.",
             "The drawing labels the two USB-C ports OTG (left) and UART (right); the pin list does not say more about how they are used."],
    model_notes="Board body (25.4 x 59.3 mm) and the two 20-pin header strips (2.54 mm pitch, the first pad 1.27 mm from the header's top end, columns at +-11.43 mm) are from the LOLIN dimension drawing and the pinout drawing; pin order is from the pinout drawing's labels (both columns, top to bottom). The module body is a box of the drawn size; its antenna extends past the board edge and is not modelled. The two USB-C ports, the switches, the I2C connector and the CH343-type USB chip are simplified boxes placed from the drawing. The pad numbers 3V3 (twice), GND (five times) and the TX0 and RX0 labels are used as ids because the drawing does not print unique numbers for them.",
    sources=[S("LOLIN S3 product page", WEMOS + "s3/s3.html", "features (ESP32-S3-WROOM-1, 2 x Type-C USB, 16 MB flash, 8 MB PSRAM, 31 IO, LOLIN I2C port), 3.3 V operating voltage, size 65.3 x 25.4 mm"),
             S("LOLIN S3 pinout drawing", BOARDS + "s3_v1.0.0_4_16x9.jpg", "both header columns (pin names and order), A0 and A1 labels, SS, MOSI, SCK, MISO, TX0, RX0, RGB_LED, Button, OTG and UART labels, RST and IO0 buttons, I2C label"),
             S("LOLIN S3 dimension drawing (PDF)", FILES + "dim_s3_v1.0.0.pdf", "25.4 mm board width, 59.3 mm board body, 20 pads per strip, 2.54 mm pitch, module and USB-C outlines and button positions"),
             S("Espressif ESP32-S3 datasheet", ESP_S3_DS, "strapping pins GPIO0, GPIO3, GPIO45, GPIO46 (table 3-1); ADC1_CH0 on GPIO1; input power pins up to 3.6 V (table 5-1)")],
    code=dict(title="Read the ADC on GPIO1", fqbn="esp32:esp32:lolin_s3", libraries=[]),
)
emit("lolin-s3", S3W_BUILD, S3W_DATA, "adc_read", SKETCH_ADC_GPIO1)
