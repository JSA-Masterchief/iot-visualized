"""Batch: Raspberry Pi HATs and pHATs (round 2, group pi-hats).

Eighteen add-on boards whose pins and outline we could read in a source. Waveshare: 7.5 inch e-Paper HAT,
2.7 inch e-Paper HAT, 1.3 inch LCD HAT, RS485/CAN HAT (B), Environment Sensor HAT, Stepper Motor HAT, Power
Management HAT, RTC WatchDog HAT, Serial Expansion HAT, Pan-Tilt HAT, 2-CH CAN FD HAT, Current/Power Monitor HAT. Pimoroni: Inky pHAT,
Display HAT Mini, Pirate Audio Headphone Amp, Pirate Audio Line-out. Adafruit: DC and Stepper Motor HAT,
16-Channel PWM Servo HAT.

Sources are the Waveshare wiki pages (pin tables and dimensions as text, or the size drawing for the Environment
Sensor HAT), the Pimoroni product pages and library files, the Adafruit product and learn pages and the Adafruit
Motor HAT library, the Raspberry Pi HAT and uHAT mechanical specifications, and the Raspberry Pi 4 datasheet for
the 40-pin numbering. pinout.xyz was not used.

Every board plugs onto the 40-pin header. Each HAT pin is named after the signal and the Pi pin it uses (GPIO
number and physical pin). Pins sit at the Pi header's own positions (pin 1 top left, header along the top edge,
the same layout as raspberry-pi-4-model-b). Wiring examples go to raspberry-pi-4-model-b pins. Pins the sources do
not name are left out.

    python tools/gen/batch_pihat_2.py      (from tools/gen or the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PI4 = "raspberry-pi-4-model-b"
PI_DS = "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf"
HAT_MECH = "https://raw.githubusercontent.com/raspberrypi/hats/master/hat-board-mechanical.pdf"
UHAT_MECH = "https://raw.githubusercontent.com/raspberrypi/hats/master/uhat-board-mechanical.pdf"
WS = "https://www.waveshare.com/wiki/"
ENV_SIZE = "https://www.waveshare.com/w/upload/1/1d/Environment-Sensor-HAT-details-size.jpg"
PIM_INKY_CODE = "https://raw.githubusercontent.com/pimoroni/inky/master/inky/inky_ssd1608.py"
PIM_INKY_README = "https://raw.githubusercontent.com/pimoroni/inky/master/README.md"
PIM_INKY_PAGE = "https://shop.pimoroni.com/products/inky-phat"
PIM_DHM_CODE = "https://raw.githubusercontent.com/pimoroni/displayhatmini-python/main/library/displayhatmini/__init__.py"
PIM_DHM_PAGE = "https://shop.pimoroni.com/products/display-hat-mini"
PIM_PIRATE_HP = "https://shop.pimoroni.com/products/pirate-audio-headphone-amp"
PIM_PIRATE_LO = "https://shop.pimoroni.com/products/pirate-audio-line-out"
AF_MOTOR_GUIDE = "https://learn.adafruit.com/adafruit-dc-and-stepper-motor-hat-for-raspberry-pi"
AF_MOTOR_PAGE = "https://www.adafruit.com/product/2348"
AF_MOTOR_LIB = "https://raw.githubusercontent.com/adafruit/Adafruit-Motor-HAT-Python-Library/master/Adafruit_MotorHAT/Adafruit_MotorHAT_Motors.py"
AF_PWM_GUIDE = "https://learn.adafruit.com/adafruit-16-channel-pwm-servo-hat-for-raspberry-pi"
AF_PWM_PAGE = "https://www.adafruit.com/product/2327"

BT = 1.6                 # PCB thickness: a standard value, not from the sources
PITCH = 2.54             # 0.1 in header pitch (Pi 40-pin header)
ROW_HALF = 1.27          # the two header rows are 2.54 mm apart, so each is 1.27 mm from the header centre
COL0 = -24.13            # first column of the header (20 columns at 2.54 mm, centred on x = 0)
BLUE = "(0.03, 0.14, 0.42)"


# Build.py helper text shared by the HATs that draw servo headers and screw terminals.
SERVO_BLOCK_FN = [
    'def servo_block(name, cols, x, y):',
    '    """cols x 3 male header pins (0.1 in) on a black base, centred on (x, y)."""',
    '    w = cols * 2.54',
    '    kit.box(name + "_base", w, 7.62, 2.5, x, y, BT, P["plastic"], 0.15)',
    '    for i in range(cols):',
    '        for j in range(3):',
    '            kit.box(name + "_pin", 0.64, 0.64, 8.0, x - w / 2 + 1.27 + i * 2.54, y + (j - 1) * 2.54, BT + 0.5, P["gold"], 0.05)',
]
TBLOCK_FN = [
    'BLUE_TB = kit.mat("terminal_blue", (0.02, 0.12, 0.5), 0, .45)',
    'def tblock(name, n, x, y, pitch=5.08, depth=8.0, h=9.0):',
    '    """A screw terminal block: n ways, wire openings on the -y face, a screw head with a slot on top of each way."""',
    '    w = n * pitch',
    '    kit.box(name, w, depth, h, x, y, BT, BLUE_TB, 0.2)',
    '    for i in range(n):',
    '        cx = x - w / 2 + pitch * (i + 0.5)',
    '        kit.cyl(name + "_screw", 1.8, 0.5, cx, y + 1.0, BT + h, P["steel"], 24)',
    '        kit.box(name + "_slot", 2.6, 0.45, 0.2, cx, y + 1.0, BT + h + 0.5, P["ic"])',
    '        kit.box(name + "_wire", 3.4, 0.3, 3.6, cx, y - depth / 2 - 0.05, BT + 2.4, P["ic"])',
]


def geom(w, h, hy, holes):
    return dict(W=w, H=h, HY=hy, holes=holes, colour=BLUE)


# HAT outline: holes and header position as in the Raspberry Pi HAT specification (hole layout assumed for boards
# whose source gives no hole layout; the note says so).
HAT_HOLES = [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)]
PHAT_HOLES = [(-29.0, -11.5), (29.0, -11.5), (-29.0, 11.5), (29.0, 11.5)]
HAT = geom(65.0, 56.5, 24.25, HAT_HOLES)
PHAT = geom(65.0, 30.0, 11.5, PHAT_HOLES)
HOLE_R = 1.375           # 2.75 mm mounting holes (HAT and uHAT specifications)


def pin_xy(no, hy):
    """Pi header position of pin `no` in board coordinates: pin 1 is the left pin of the row nearer the board centre."""
    col = (no - 1) // 2
    x = COL0 + col * PITCH
    y = hy - ROW_HALF if no % 2 == 1 else hy + ROW_HALF
    return round(x, 2), round(y, 2)


def hp(pid, no, kind, name, text, tags=(), wire=True, **kw):
    """A HAT pin: id `pid`, Pi physical pin `no`, kind and text. wire=False leaves it out of wiring."""
    d = pin(pid, name, kind, text, [f"pin {no}", *tags], **kw)
    return dict(d=d, no=no, wire=wire)


def gnd(pid, no):
    return hp(pid, no, "gnd", "GND", "Ground.")


def build_text(doc, g, body_lines, pins, parts):
    """build.py for one board. body_lines: kit.box calls for chips and connectors; parts: (id, x, y, z_top)."""
    W, H, HY = g["W"], g["H"], g["HY"]
    holes = g["holes"]
    lines = [
        '"""' + doc + ' Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.',
        f'Board {W} x {H} mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,',
        '2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).',
        'Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""',
        'import kit, fam',
        'kit.start()',
        'P = kit.palette()',
        f'BT = {BT}',
        f'fam.board({W}, {H}, BT, {g["colour"]}, {holes}, hole_r={HOLE_R})',
        f'kit.box("socket", 50.8, 5.08, 8.5, 0.0, {HY}, -8.5, P["plastic"], 0.2)',
        '# the socket is soldered through the board: its 40 pads show on top',
    ]
    if g.get("socket_holes", True):
        # the open face of the socket (down): a 2 x 20 grid of square contact openings with a gold contact in each
        lines += [
            'for _c in range(20):',
            '    for _r in (-1.27, 1.27):',
            f'        kit.box("socket_mouth", 1.5, 1.5, 0.06, {COL0} + _c * 2.54, {HY} + _r, -8.56, P["ic"])',
            f'        kit.box("socket_contact", 0.9, 0.9, 0.1, {COL0} + _c * 2.54, {HY} + _r, -8.6, P["gold"])',
        ]
    for no in range(1, 41):
        x, y = pin_xy(no, HY)
        lines.append(f'kit.box("pad", 1.7, 1.7, 0.06, {x}, {y}, BT, P["gold"])')
    for fn in g.get("fns", ()):
        lines += fn
    lines += body_lines
    for d, no in pins:
        x, y = pin_xy(no, HY)
        lines.append(f'kit.pin_anchor("{d["id"]}", {x}, {y}, BT + 1.2)')
    for pid, x, y, z in parts:
        lines.append(f'kit.part_anchor("{pid}", {x}, {y}, {round(z, 2)})')
    lines.append('kit.export()')
    return "\n".join(lines) + "\n"


def make(cid, doc, g, data, pins, parts, body, sketch_name, sketch, ext="py"):
    """Write one board. pins: hp() dicts; parts: (part dict, x, y, z_top) without the socket; body: kit lines."""
    socket = part("socket", "2 x 20 socket", "A row of female sockets under the board. Each pin sits on the Pi header pin of the same number.")
    anchors = [(p["id"], x, y, z) for p, x, y, z in parts]
    anchors.append((socket["id"], 0.0, g["HY"], -4.25))
    build = build_text(doc, g, body, [(h["d"], h["no"]) for h in pins], anchors)
    d = dict(data)
    d["category"] = "module"
    d["pins"] = [h["d"] for h in pins]
    d["parts"] = [p for p, _x, _y, _z in parts] + [socket]
    d["wiring"] = [{"pin": h["d"]["id"], "to": f"{PI4}:P{h['no']}"} for h in pins if h["wire"]]
    emit(cid, build, d, sketch_name, sketch, ext=ext)


# ------------------------------------------------------------------ Waveshare 7.5 inch e-Paper HAT (pHAT size)
EPD75_PINS = [
    hp("3V3", 1, "power", "3.3 V in", "3.3 V power input. The wiki's table gives 3.3V without a pin number; pin 1 is one of the header's 3.3 V pins.", accepts=[3.3, 3.3]),
    gnd("GND_6", 6),
    hp("GPIO10", 19, "sig_in", "DIN (MOSI)", "SPI data from the Pi to the panel (GPIO10, MOSI; the wiki's table says DIN).", ["SPI0 MOSI"]),
    hp("GPIO11", 23, "sig_in", "CLK (SCLK)", "SPI clock from the Pi to the panel (GPIO11, SCLK).", ["SPI0 SCLK"]),
    hp("GPIO8", 24, "sig_in", "CS (CE0)", "Chip select for the panel (GPIO8, CE0). Low selects the panel.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_in", "DC", "Data/command select from the Pi (GPIO25). Low for a command, high for data.", ["D/C"]),
    hp("GPIO17", 11, "sig_in", "RST", "Reset from the Pi (GPIO17).", ["reset"]),
    hp("GPIO24", 18, "sig_out", "BUSY", "Busy line from the panel to the Pi (GPIO24). The wiki's table lists it as BUSY.", ["busy"]),
    hp("GPIO18", 12, "sig_in", "PWR", "The wiki's table lists PWR on BCM 18 (pin 12). The wiki text does not say what this line does, so the model only shows the pin.", ["PWR"]),
]
EPD75_BODY = [
    'kit.box("driver_chip", 6.0, 6.0, 1.2, -18.0, 0.0, BT, P["ic"], 0.1)',
    'kit.box("panel_connector", 12.0, 3.0, 3.0, 12.0, -12.6, BT, P["plastic"], 0.2)',
    'kit.box("panel_connector_flap", 10.4, 1.4, 0.5, 12.0, -12.0, BT + 3.0, P["ceramic"], 0.1)',
]
EPD75_PARTS = [
    (part("driver_chip", "Panel driver chip", "The chip on the driver board that drives the panel. The wiki text read does not name it. Placed by eye."), -18.0, 0.0, BT + 1.2),
    (part("panel_connector", "Panel flat-cable connector", "The connector for the flat cable to the 7.5 inch panel. The panel (170.2 x 111.2 mm) is a separate part joined by that cable and is far wider than the board, so it is not drawn. Placed on the bottom edge by eye."), 12.0, -12.6, BT + 3.5),
]
EPD75_SKETCH = '''
# Check the SPI device and read the BUSY line of the 7.5 inch e-Paper HAT.
# Wiki table: DIN = MOSI (GPIO10), CLK = SCLK (GPIO11), CS = CE0 (GPIO8), DC = GPIO25, RST = GPIO17, BUSY = GPIO24.
# This sketch only reads the lines. It sends no panel commands, so the panel is not refreshed.
from pathlib import Path
from gpiozero import DigitalInputDevice

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
busy = DigitalInputDevice(24)
print("BUSY (GPIO24) level:", int(busy.value))
'''
EPD75_DATA = dict(
    name="Waveshare 7.5 inch e-Paper HAT",
    summary="A pHAT-size driver board for a 7.5 inch black and white e-paper panel, on SPI0 with a reset, a data/command pin, a busy pin and a PWR line.",
    interfaces=["SPI"],
    specs=[["Driver board", "65.0 x 30.2 mm (wiki)"],
           ["Panel", "7.5 inch, 800 x 480 pixels, black and white (wiki)"],
           ["Panel outline", "170.2 x 111.2 x 1.18 mm, raw panel (wiki)"],
           ["Operating voltage", "3.3 V or 5 V, the IO level must match the supply (wiki)"],
           ["Interface", "SPI (wiki)"]],
    gotchas=["Wire the pins as the wiki's table says: DIN to MOSI, CLK to SCLK, CS to CE0, DC to GPIO25, RST to GPIO17, BUSY to GPIO24.",
             "Enable SPI with raspi-config first. The wiki checks /dev/spidev0.0.",
             "The wiki says the flat cable is fragile: do not bend it toward the screen face or bend it repeatedly.",
             "The wiki says to refresh at least every 180 seconds and at least once every 24 hours."],
    model_notes="The driver board outline (65.0 x 30.2 mm) and the pin table are the wiki's (exact as listed). The Pi pin numbers come from the wiki table's Board column and match the Pi 4 header. The panel is far wider than the HAT, so it is not drawn. The driver chip and the connector are placeholder boxes placed by eye. The hole layout is the uHAT (pHAT) layout, 58 x 23 mm, assumed for this board.",
    sources=[S("Waveshare wiki: 7.5inch e-Paper HAT manual", WS + "7.5inch_e-Paper_HAT_Manual", "driver board 65.0 x 30.2 mm, panel sizes, SPI, pin table (VCC 3.3V, GND, DIN MOSI pin 19, CLK SCLK pin 23, CS CE0 pin 24, DC GPIO25 pin 22, RST GPIO17 pin 11, BUSY GPIO24 pin 18, PWR GPIO18 pin 12)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline, 58 x 23 mm hole spacing, 2.75 mm holes"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO8, GPIO10, GPIO11, GPIO17, GPIO18, GPIO24, GPIO25")],
    code=dict(title="Read the e-Paper BUSY line", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare 1.3 inch LCD HAT (pHAT size)
LCD13_PINS = [
    hp("GPIO21", 40, "sig_out", "KEY1", "Push button KEY1 (GPIO21). The wiki's table names it KEY1; the button is a switch to ground.", ["KEY1"]),
    hp("GPIO20", 38, "sig_out", "KEY2", "Push button KEY2 (GPIO20).", ["KEY2"]),
    hp("GPIO16", 36, "sig_out", "KEY3", "Push button KEY3 (GPIO16).", ["KEY3"]),
    hp("GPIO6", 31, "sig_out", "Joystick UP", "Joystick up (GPIO6).", ["joystick UP"]),
    hp("GPIO19", 35, "sig_out", "Joystick DOWN", "Joystick down (GPIO19).", ["joystick DOWN"]),
    hp("GPIO5", 29, "sig_out", "Joystick LEFT", "Joystick left (GPIO5).", ["joystick LEFT"]),
    hp("GPIO26", 37, "sig_out", "Joystick RIGHT", "Joystick right (GPIO26).", ["joystick RIGHT"]),
    hp("GPIO13", 33, "sig_out", "Joystick PRESS", "Joystick press (GPIO13).", ["joystick PRESS"]),
    hp("GPIO11", 23, "sig_in", "SCLK", "SPI clock from the Pi (GPIO11).", ["SPI0 SCLK"]),
    hp("GPIO10", 19, "sig_in", "MOSI", "SPI data from the Pi (GPIO10, MOSI).", ["SPI0 MOSI"]),
    hp("GPIO8", 24, "sig_in", "CS", "Chip select (GPIO8, CE0). Low selects the display.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_in", "DC", "Data/command select (GPIO25). Low for a command, high for data.", ["D/C"]),
    hp("GPIO27", 13, "sig_in", "RST", "Reset (GPIO27).", ["reset"]),
    hp("GPIO24", 18, "sig_in", "BL", "Backlight control (GPIO24). The wiki's table says BL; the model does not assume PWM.", ["backlight"]),
]
LCD13_BODY = [
    'kit.box("lcd_glass", 24.0, 24.0, 2.5, -14.0, -2.0, BT, kit.mat("lcd_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)',
    'kit.box("joystick", 9.0, 9.0, 5.0, 22.0, 0.0, BT, P["plastic"], 0.2)',
    'kit.box("keys", 12.0, 4.0, 3.0, 16.0, -10.0, BT, P["plastic"], 0.2)',
]
LCD13_PARTS = [
    (part("lcd", "1.3 inch IPS LCD", "A 240 x 240 colour display on an ST7789VM controller (wiki). Its place on the board is placed by eye."), -14.0, -2.0, BT + 2.5),
    (part("joystick", "Joystick", "Five switches: up, down, left, right and press (wiki)."), 22.0, 0.0, BT + 5.0),
    (part("keys", "KEY1 to KEY3 buttons", "Three push buttons on the board (wiki)."), 16.0, -10.0, BT + 3.0),
]
LCD13_SKETCH = '''
# Print a line for each key and joystick direction on the 1.3 inch LCD HAT.
# Pins from the wiki table: KEY1 GPIO21, KEY2 GPIO20, KEY3 GPIO16, UP GPIO6, DOWN GPIO19, LEFT GPIO5,
# RIGHT GPIO26, PRESS GPIO13. The wiki does not say how the switches are wired. This sketch assumes each
# switch joins its pin to ground, which gpiozero's pull-up input expects. Check the schematic before relying on it.
from signal import pause
from gpiozero import Button

NAMES = {21: "KEY1", 20: "KEY2", 16: "KEY3", 6: "UP", 19: "DOWN", 5: "LEFT", 26: "RIGHT", 13: "PRESS"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print(n, "pressed")
    buttons.append(button)

print("Press a key or move the joystick. Ctrl+C to stop.")
pause()
'''
LCD13_DATA = dict(
    name="Waveshare 1.3 inch LCD HAT", category="module",
    summary="A pHAT-size board with a 1.3 inch 240 x 240 colour LCD on SPI0, three keys and a five-way joystick.",
    interfaces=["SPI", "GPIO buttons"],
    specs=[["Form factor", "65 x 30.2 mm (wiki)"],
           ["Display", "1.3 inch, 240 x 240 pixels, ST7789VM controller (wiki)"],
           ["Inputs", "KEY1 to KEY3 and a five-way joystick (wiki)"],
           ["Interface", "4-wire SPI, DC, RST and BL (wiki)"]],
    gotchas=["The display is SPI, so the header's SPI0 pins (GPIO10, GPIO11, GPIO8) must not be used for anything else.",
             "The keys and joystick use GPIO5, GPIO6, GPIO13, GPIO16, GPIO19, GPIO20, GPIO21 and GPIO26. Keep those pins for the board.",
             "The wiki's table has no power or ground pin. Connect the Pi's ground and check the wiki before you power the board from the header.",
             "The wiki's table names the backlight on GPIO24 (BL). The model does not say whether it is on/off or PWM."],
    model_notes="The 65 x 30.2 mm outline (wiki) uses the pHAT size and the uHAT hole layout. The pin table (keys, joystick, SPI0, DC, RST, BL) is the wiki's, with its BCM numbers converted to header pins with the Pi 4 datasheet. The power and ground pins are not in the wiki table, so none are modelled. The display, joystick and key bodies are placed by eye.",
    sources=[S("Waveshare wiki: 1.3inch LCD HAT", WS + "1.3inch_LCD_HAT", "65 x 30.2 mm, ST7789VM 240 x 240, pin table (KEY1 P21, KEY2 P20, KEY3 P16, joystick UP P6, DOWN P19, LEFT P5, RIGHT P26, PRESS P13, SCLK P11, MOSI P10, CS P8, DC P25, RST P27, BL P24)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO5, 6, 8, 10, 11, 13, 16, 19, 20, 21, 24, 25, 26, 27")],
    code=dict(title="Print key and joystick presses", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare RS485/CAN HAT (B) (HAT size)
RSCANB_PINS = [
    hp("5V", 2, "power", "5 V in", "5 V power input (the wiki's feature list and the RS485/CAN HAT (B) power section). The wiki also takes 8 to 28 V on the screw terminal; this model uses the header's 5 V. Pin 2 is one of the header's 5 V pins; the wiki does not give the pin number.", accepts=[5.0, 5.0]),
    gnd("GND_6", 6),
    hp("GPIO11", 23, "sig_in", "SCLK_0", "SPI0 clock from the Pi to the CAN controller (GPIO11, SCLK).", ["SPI0 SCLK"]),
    hp("GPIO10", 19, "sig_in", "MOSI_0", "SPI0 data from the Pi to the CAN controller (GPIO10, MOSI).", ["SPI0 MOSI"]),
    hp("GPIO9", 21, "sig_out", "MISO_0", "SPI0 data from the CAN controller to the Pi (GPIO9, MISO).", ["SPI0 MISO"]),
    hp("GPIO8", 24, "sig_in", "CE_0", "Chip select for CAN_0 (GPIO8, CE0). The wiki says CE_0 is soldered to CE0 by default.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_out", "INT_0", "Interrupt from CAN_0 (GPIO25). The wiki says INT_0 is soldered to D25 by default; a 0 ohm change on the back moves it to D13.", ["CAN_0 interrupt"]),
    hp("GPIO21", 40, "sig_in", "SCLK_1", "SPI1 clock from the Pi to the RS485 bridge (GPIO21, SPI1 SCLK).", ["SPI1 SCLK"]),
    hp("GPIO20", 38, "sig_in", "MOSI_1", "SPI1 data from the Pi to the RS485 bridge (GPIO20, SPI1 MOSI).", ["SPI1 MOSI"]),
    hp("GPIO19", 35, "sig_out", "MISO_1", "SPI1 data from the RS485 bridge to the Pi (GPIO19, SPI1 MISO).", ["SPI1 MISO"]),
    hp("GPIO18", 12, "sig_in", "CE_1", "Chip select for the RS485 bridge (GPIO18, SPI1 CE0). The wiki's table lists D18 for CE_1 with no alternative.", ["SPI1 CE0"]),
    hp("GPIO24", 18, "sig_out", "INT_1", "Interrupt from the RS485 bridge (GPIO24). The wiki says INT_1 is soldered to D24 by default; the table lists D25, D16 and D12 as alternatives.", ["RS485 interrupt"]),
]
RSCANB_BODY = [
    'kit.box("mcp2515", 6.0, 6.0, 1.2, -22.0, 8.0, BT, P["ic"], 0.1)',
    'kit.box("can_transceiver", 4.0, 4.0, 1.5, -12.0, 8.0, BT, P["ic"], 0.1)',
    'kit.box("sc16is752", 7.0, 7.0, 1.4, -22.0, -6.0, BT, P["ic"], 0.1)',
    'kit.box("sp3485", 4.0, 4.0, 1.5, -12.0, -6.0, BT, P["ic"], 0.1)',
    'kit.box("can_terminal", 10.0, 8.0, 9.0, 24.0, -2.0, BT, P["plastic"], 0.2)',
    'kit.box("rs485_terminal", 10.0, 8.0, 9.0, 24.0, -16.0, BT, P["plastic"], 0.2)',
]
RSCANB_PARTS = [
    (part("mcp2515", "MCP2515 CAN controller", "The CAN controller on SPI0 (wiki). Its CE is GPIO8 and its interrupt GPIO25 by default. Placed by eye."), -22.0, 8.0, BT + 1.2),
    (part("can_transceiver", "CAN transceiver", "Turns the controller signal into the CAN pair. The wiki names SIT65HVD230DR or SN65HVD23D."), -12.0, 8.0, BT + 1.5),
    (part("sc16is752", "SC16IS752 dual UART", "The dual UART that turns SPI1 into the two RS485 channels (wiki)."), -22.0, -6.0, BT + 1.4),
    (part("sp3485", "SP3485 RS485 transceiver", "Turns the UART signal into an RS485 pair (wiki)."), -12.0, -6.0, BT + 1.5),
    (part("can_terminal", "CAN terminal", "The CAN screw terminal. Placed by eye."), 24.0, -2.0, BT + 9.0),
    (part("rs485_terminal", "RS485 terminal", "The RS485 screw terminal. Placed by eye."), 24.0, -16.0, BT + 9.0),
]
RSCANB_SKETCH = '''
# Check the two SPI buses that the RS485/CAN HAT (B) uses: SPI0 for the CAN controller and SPI1 for the
# RS485 bridge. The wiki says SPI0 CE0 is the CAN chip select and SPI1 carries the SC16IS752 bridge.
# Only the device nodes are checked. Nothing is written to the HAT.
from pathlib import Path

for node in ("/dev/spidev0.0", "/dev/spidev1.0"):
    print(node, "present" if Path(node).exists() else "missing (enable SPI and the SPI1 overlay the wiki describes)")
'''
RSCANB_DATA = dict(
    name="Waveshare RS485/CAN HAT (B)", summary="A HAT with one CAN channel (MCP2515 on SPI0) and two isolated RS485 channels (SC16IS752 and SP3485 on SPI1).",
    interfaces=["SPI", "CAN", "RS485"],
    specs=[["Form factor", "65 x 56.5 mm (wiki)"],
           ["CAN", "1 channel, MCP2515 controller, SIT65HVD230DR or SN65HVD23D transceiver, up to 1 Mbps (wiki)"],
           ["RS485", "2 channels, SC16IS752 and SP3485, 300 to 921600 bps (wiki)"],
           ["Power", "8 to 28 V on the screw terminal, or the Raspberry Pi (wiki)"],
           ["Isolation", "power and digital isolation (wiki)"]],
    gotchas=["The CAN controller and the RS485 bridge use two SPI buses: SPI0 for CAN, SPI1 for RS485. Set up both before you use the board.",
             "The default solder routes are CE_0 on CE0, INT_0 on D25 and INT_1 on D24. Changing one needs a 0 ohm resistor move on the back (wiki).",
             "The wiki says the board takes 8 to 28 V and can power the Pi. The model shows only the header's 5 V pin.",
             "The wiki's table lists the RS485 interrupt and chip select with BCM numbers only; check the bus wiring before you connect a line."],
    model_notes="The outline 65 x 56.5 mm and the pin table are the wiki's (exact as listed). The default solder routes are the ones the wiki marks as default (CE0, D25, D24). The header positions are the Pi's own (Pi 4 datasheet). The 5 V pin is pin 2; the wiki does not give a pin number. The controller, transceivers and terminals are placeholder boxes placed by eye.",
    sources=[S("Waveshare wiki: RS485/CAN HAT (B)", WS + "RS485_CAN_HAT_(B)", "65 x 56.5 mm, MCP2515, SIT65HVD230DR or SN65HVD23D, SC16IS752 and SP3485, 8 to 28 V input, pin table (SCLK_0 P11, MOSI_0 P10, MISO_0 P9, CE_0 P8, INT_0 D25, SCLK_1 D21, MOSI_1 D20, MISO_1 D19, CE_1 D18, INT_1 D24) and default solder routes"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO8 to GPIO11, GPIO18 to GPIO21, GPIO24 and GPIO25")],
    code=dict(title="Check the CAN and RS485 SPI buses", fqbn="python", libraries=[]),
)


# ------------------------------------------------------------------ Waveshare Environment Sensor HAT (pHAT size)
ENV_PINS = [
    hp("5V", 2, "power", "5 V in", "5 V input to the board's regulator (the wiki's pinout: 5V to 3.3V/1.8V regulator). The size drawing labels pins 2 and 4 as 5V; pin 2 is used here.", accepts=[5.0, 5.0]),
    gnd("GND_6", 6),
    hp("GPIO2", 3, "io", "SDA", "I2C data (GPIO2, SDA1) for all five sensors. The size drawing labels pin 3 as SDA.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock (GPIO3, SCL1). The size drawing labels pin 5 as SCL.", ["I2C1 SCL"]),
]
ENV_BODY = [
    'kit.box("tsl25911", 3.0, 3.0, 1.0, -26.0, -6.0, BT, P["ic"], 0.1)',
    'kit.box("ltr390", 2.5, 2.5, 1.0, -18.0, -6.0, BT, P["ic"], 0.1)',
    'kit.box("sgp40", 3.0, 3.0, 1.0, -10.0, -6.0, BT, P["ic"], 0.1)',
    'kit.box("icm20948", 4.0, 4.0, 1.0, -2.0, -6.0, BT, P["ic"], 0.1)',
    'kit.box("bme280", 3.0, 3.0, 1.0, 6.0, -6.0, BT, P["ic"], 0.1)',
]
ENV_PARTS = [
    (part("tsl25911", "TSL25911FN light sensor", "Ambient light sensor at I2C address 0x29 (wiki specifications and size drawing)."), -26.0, -6.0, BT + 1.0),
    (part("ltr390", "LTR-390UV-1 UV sensor", "UV sensor at I2C address 0x53 (wiki specifications and size drawing)."), -18.0, -6.0, BT + 1.0),
    (part("sgp40", "SGP40 VOC sensor", "VOC sensor. The size drawing and the wiki demo give address 0x59; the wiki's specification list gives 0x60. Placed by eye."), -10.0, -6.0, BT + 1.0),
    (part("icm20948", "ICM-20948 9-axis sensor", "Accelerometer, gyroscope and magnetometer at I2C address 0x68 (wiki specifications and size drawing)."), -2.0, -6.0, BT + 1.0),
    (part("bme280", "BME280 temperature, humidity and pressure", "Environment sensor at I2C address 0x76 (wiki specifications and size drawing)."), 6.0, -6.0, BT + 1.0),
]
ENV_SKETCH = '''
# Scan I2C bus 1 and report which of the Environment Sensor HAT's sensors answer.
# Addresses: 0x29 TSL25911FN, 0x53 LTR-390UV-1, 0x59 SGP40 (the wiki's size drawing and demo; the wiki's spec list says 0x60),
# 0x68 ICM-20948, 0x76 BME280. Only address probes are sent; no sensor register is changed.
from smbus2 import SMBus

EXPECTED = {
    0x29: "TSL25911FN light sensor",
    0x53: "LTR-390UV-1 UV sensor",
    0x59: "SGP40 VOC sensor",
    0x68: "ICM-20948 9-axis sensor",
    0x76: "BME280 temperature, humidity and pressure",
}

with SMBus(1) as bus:
    for addr, name in EXPECTED.items():
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent:  {name}")
'''
ENV_DATA = dict(
    name="Waveshare Environment Sensor HAT", category="module",
    summary="A pHAT-size board with five I2C sensors: ambient light, UV, VOC, a 9-axis motion sensor, and temperature, humidity and pressure.",
    interfaces=["I2C"],
    specs=[["Form factor", "65 x 30 mm (size drawing)"],
           ["Hole spacing", "58 x 23 mm (size drawing)"],
           ["Sensors", "TSL25911FN light, LTR-390UV-1 UV, SGP40 VOC, ICM-20948 9-axis, BME280 temperature, humidity and pressure (wiki)"],
           ["I2C addresses", "0x29, 0x53, 0x59 (SGP40, size drawing and demo), 0x68, 0x76 (size drawing)"],
           ["Power", "5 V input, 3.3 V and 1.8 V regulators (wiki)"]],
    gotchas=["The SGP40 address is 0x59 on the wiki's size drawing and in its demo, but 0x60 in the specification list. Scan the bus to see which one your board answers on.",
             "Enable I2C with raspi-config first.",
             "Only SDA, SCL, 5 V and ground are modelled. The wiki's drawing also labels the SPI pins and other header pins, but the sensors use only I2C."],
    model_notes="The outline 65 x 30 mm and the 58 x 23 mm hole spacing come from the wiki's size drawing (exact as drawn). The header pin labels (SDA on pin 3, SCL on pin 5, 5V on pin 2) are read from the same drawing; they match the Pi 4 header. The sensor bodies are placed by eye. The hole diameter is the uHAT value (2.75 mm), assumed for this board. The SGP40 address conflict is flagged in the gotchas.",
    sources=[S("Waveshare wiki: Environment Sensor HAT", WS + "Environment_Sensor_HAT", "sensor list, I2C addresses (specification list, demo), 5 V input and regulators"),
             S("Waveshare Environment Sensor HAT size drawing (image)", ENV_SIZE, "65.00 x 30.00 mm outline, 58.00 x 23.00 mm hole spacing, 3.00 mm edge distance, header pin labels (SDA pin 3, SCL pin 5, 5V pins 2 and 4) and the I2C address table (0x29, 0x53, 0x59, 0x68, 0x76)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "hole diameter (2.75 mm)"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3), GPIO3 (pin 5) and the 5 V and ground pins")],
    code=dict(title="Scan the Environment Sensor HAT sensors", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Waveshare Stepper Motor HAT (HAT size, 65 x 56)
STEP_PINS = [
    hp("A1A2B1B2_DIR", 33, "sig_in", "DIR (A1A2B1B2)", "Direction for the first stepper channel (GPIO13, the wiki's table: A1A2B1B2 dir).", ["stepper 1 DIR"]),
    hp("A1A2B1B2_STEP", 35, "sig_in", "STEP (A1A2B1B2)", "Step pulses for the first channel (GPIO19, A1A2B1B2 step).", ["stepper 1 STEP"]),
    hp("A1A2B1B2_ENABLE", 32, "sig_in", "ENABLE (A1A2B1B2)", "Enable for the first channel (GPIO12, A1A2B1B2 enable).", ["stepper 1 ENABLE"]),
    hp("A1A2B1B2_MODE_1", 36, "sig_in", "MODE (A1A2B1B2, one of three)", "One of the three mode lines of the first channel (GPIO16). The wiki lists GPIO16, GPIO17 and GPIO20 together without saying which is MODE0, MODE1 or MODE2.", ["stepper 1 MODE"]),
    hp("A1A2B1B2_MODE_2", 11, "sig_in", "MODE (A1A2B1B2, one of three)", "One of the three mode lines of the first channel (GPIO17), see the note on GPIO16.", ["stepper 1 MODE"]),
    hp("A1A2B1B2_MODE_3", 38, "sig_in", "MODE (A1A2B1B2, one of three)", "One of the three mode lines of the first channel (GPIO20), see the note on GPIO16.", ["stepper 1 MODE"]),
    hp("A3A4B3B4_DIR", 18, "sig_in", "DIR (A3A4B3B4)", "Direction for the second stepper channel (GPIO24, A3A4B3B4 dir).", ["stepper 2 DIR"]),
    hp("A3A4B3B4_STEP", 12, "sig_in", "STEP (A3A4B3B4)", "Step pulses for the second channel (GPIO18, A3A4B3B4 step).", ["stepper 2 STEP"]),
    hp("A3A4B3B4_ENABLE", 7, "sig_in", "ENABLE (A3A4B3B4)", "Enable for the second channel (GPIO4, A3A4B3B4 enable).", ["stepper 2 ENABLE"]),
    hp("A3A4B3B4_MODE_1", 40, "sig_in", "MODE (A3A4B3B4, one of three)", "One of the three mode lines of the second channel (GPIO21). The wiki lists GPIO21, GPIO22 and GPIO27 together.", ["stepper 2 MODE"]),
    hp("A3A4B3B4_MODE_2", 15, "sig_in", "MODE (A3A4B3B4, one of three)", "One of the three mode lines of the second channel (GPIO22), see the note on GPIO21.", ["stepper 2 MODE"]),
    hp("A3A4B3B4_MODE_3", 13, "sig_in", "MODE (A3A4B3B4, one of three)", "One of the three mode lines of the second channel (GPIO27), see the note on GPIO21.", ["stepper 2 MODE"]),
]
STEP_BODY = [
    'kit.box("driver_1", 8.0, 8.0, 1.5, -18.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("driver_2", 8.0, 8.0, 1.5, 2.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("dip_switch", 10.0, 4.0, 3.0, 22.0, -10.0, BT, P["plastic"], 0.2)',
    'kit.box("motor_terminal", 14.0, 6.0, 8.0, 22.0, 6.0, BT, P["plastic"], 0.2)',
]
STEP_PARTS = [
    (part("driver_1", "Stepper driver channel 1", "The driver for the first stepper channel (wiki label A1A2B1B2). The wiki text does not name the chip. Placed by eye."), -18.0, -2.0, BT + 1.5),
    (part("driver_2", "Stepper driver channel 2", "The driver for the second stepper channel (wiki label A3A4B3B4). Placed by eye."), 2.0, -2.0, BT + 1.5),
    (part("dip_switch", "Subdivision DIP switch", "Six DIP switches D0 to D5 set the step format; D0 to D2 control stepper 1 and D3 to D5 control stepper 2 (wiki)."), 22.0, -10.0, BT + 3.0),
    (part("motor_terminal", "Motor terminal blocks", "The screw terminals for the two motors. Placed by eye."), 22.0, 6.0, BT + 8.0),
]
STEP_SKETCH = '''
# Read the stepper HAT's control lines without moving a motor. The wiki's table lists these BCM pins.
# The MODE lines are listed as three pins per channel; the wiki does not say which is MODE0, MODE1 or MODE2.
from gpiozero import InputDevice

LINES = {
    "A1A2B1B2 dir": 13, "A1A2B1B2 step": 19, "A1A2B1B2 enable": 12,
    "A1A2B1B2 mode": 16,
    "A3A4B3B4 dir": 24, "A3A4B3B4 step": 18, "A3A4B3B4 enable": 4,
    "A3A4B3B4 mode": 21,
}
for name, bcm in LINES.items():
    print(f"{name:<18} GPIO{bcm:<3} level {int(InputDevice(bcm).value)}")
'''
STEP_DATA = dict(
    name="Waveshare Stepper Motor HAT", category="module",
    summary="A HAT with two stepper driver channels that the Pi drives from GPIO lines, with DIP switches for the step format.",
    interfaces=["GPIO"],
    specs=[["Form factor", "65 x 56 mm (wiki)"],
           ["Channels", "two stepper channels, labelled A1A2B1B2 and A3A4B3B4 (wiki)"],
           ["Control", "direction, step, enable and mode lines on GPIO (wiki table)"],
           ["Step format", "DIP switches D0 to D5 (wiki)"],
           ["Pi compatibility", "Raspberry Pi Zero, Zero W, 2B, 3B, 3B+, 4B and 5 (wiki)"]],
    gotchas=["The control lines are on GPIO4, GPIO12, GPIO13, GPIO16 to GPIO22, GPIO24 and GPIO27 (wiki table). Do not share them with other parts.",
             "The sample program needs all six DIP switches set to 0 for full step (wiki).",
             "The wiki says not to turn the current potentiometer fully counterclockwise for long periods, as the chip can burn out.",
             "The wiki's pin table has no power or ground line. Check the wiki before you connect a motor supply."],
    model_notes="The outline 65 x 56 mm is the wiki's (exact). The pin table is the wiki's BCM list, converted to header pins with the Pi 4 datasheet. The wiki does not say which of the three MODE pins is MODE0, MODE1 or MODE2, so those pins are named by position only. The driver chips, DIP switch and terminals are placeholder boxes placed by eye. No power or ground pin is modelled because the table names none.",
    sources=[S("Waveshare wiki: Stepper Motor HAT", WS + "Stepper_Motor_HAT", "65 x 56 mm, Raspberry Pi pin table (A1A2B1B2 dir 13, step 19, enable 12, mode 16/17/20; A3A4B3B4 dir 24, step 18, enable 4, mode 21/22/27), D0 to D5 DIP switches, potentiometer warning, Pi compatibility"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO4, GPIO12, GPIO13, GPIO16 to GPIO22, GPIO24 and GPIO27")],
    code=dict(title="Read the stepper HAT control lines", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare Power Management HAT (HAT size, 56.5 x 65)
PWRM_PINS = [
    hp("GPIO20", 38, "sig_out", "SHUTDOWN_REQUEST", "Shutdown request from the HAT's ATmega328P to the Pi (GPIO20). The wiki's table: the Pi shuts down when this pin reads high, so keep it low while the Pi works.", ["shutdown request"]),
    hp("GPIO21", 40, "sig_in", "RUNNING", "Running signal from the Pi to the HAT (GPIO21). The wiki's table: set it high after power-on and low after shutdown.", ["running"]),
]
PWRM_BODY = [
    'kit.box("atmega328p", 8.0, 8.0, 1.5, -16.0, -4.0, BT, P["ic"], 0.1)',
    'kit.box("ph20_connector", 8.0, 6.0, 6.0, 20.0, -14.0, BT, P["plastic"], 0.2)',
    'kit.box("usb_connector", 10.0, 6.0, 6.0, -26.0, -22.0, BT, P["plastic"], 0.2)',
]
PWRM_PARTS = [
    (part("atmega328p", "ATmega328P controller", "The microcontroller on the board (wiki: ATmega328P-AU). It runs the power sequence and talks to the Pi over UART and two GPIO lines. Placed by eye."), -16.0, -4.0, BT + 1.5),
    (part("ph20_connector", "PH2.0 power connector", "Battery or 7 to 28 V input connector (wiki)."), 20.0, -14.0, BT + 6.0),
    (part("usb_connector", "USB power input", "5 V USB input (wiki)."), -26.0, -22.0, BT + 6.0),
]
PWRM_SKETCH = '''
# Tell the Raspberry Pi that it is running, and watch for a shutdown request from the HAT.
# The wiki's table: GPIO21 is set high after boot and low after shutdown; the HAT raises GPIO20 to ask the Pi
# to shut down. This script only sets GPIO21 and reports GPIO20. It does not run a shutdown command.
import time
from gpiozero import DigitalOutputDevice, InputDevice

running = DigitalOutputDevice(21, initial_value=True)
request = InputDevice(20)
print("GPIO21 set high: the Pi is running")
try:
    while True:
        print("shutdown request (GPIO20):", "HIGH" if request.value else "low")
        time.sleep(2)
except KeyboardInterrupt:
    running.off()
    print("GPIO21 set low")
'''
PWRM_DATA = dict(
    name="Waveshare Power Management HAT", category="module",
    summary="A HAT with an ATmega328P that runs power on and off with the Pi over two GPIO lines, and takes USB or a 7 to 28 V battery.",
    interfaces=["GPIO", "UART"],
    specs=[["Form factor", "56.5 x 65 mm (wiki)"],
           ["Controller", "ATmega328P-AU (wiki)"],
           ["Pi link", "UART and two GPIO lines, GPIO20 and GPIO21 (wiki)"],
           ["UART baud", "115200 bps by default (wiki)"],
           ["Power input", "USB 5 V, or PH2.0 7 to 28 V (wiki)"]],
    gotchas=["GPIO20 and GPIO21 are the HAT's shutdown link. Do not use them for other jobs.",
             "GPIO21 must go high after the Pi boots, or the HAT treats the Pi as off (wiki).",
             "If GPIO20 goes high the Pi shuts down (wiki): keep it low while the Pi works.",
             "The wiki says the input has reverse-connection protection. Still check the battery polarity before you connect it."],
    model_notes="The outline 56.5 x 65 mm is the wiki's (the long side is 65 mm, so the board is drawn as a 65 x 56.5 HAT). The two GPIO lines and their roles come from the wiki's table (exact as listed). The wiki names the UART link but not its pins, so no UART pin is modelled. The ATmega328P, connectors and the USB input are placeholder boxes placed by eye.",
    sources=[S("Waveshare wiki: Power Management HAT", WS + "Power_Management_HAT", "56.5 x 65 mm, ATmega328P-AU, UART and GPIO link, GPIO20 and GPIO21 roles (table), baud rate, USB 5 V and PH2.0 7 to 28 V input"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO20 (pin 38) and GPIO21 (pin 40)")],
    code=dict(title="Report the HAT shutdown request", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare RTC WatchDog HAT (pHAT size, 65 x 30.5)
RTCWD_PINS = [
    hp("5V", 2, "power", "5 V in", "5 V power input (the wiki's parameters list Power Supply 5V). Pin 2 is one of the header's 5 V pins.", accepts=[5.0, 5.0]),
    gnd("GND_6", 6),
    hp("GPIO2", 3, "io", "SDA", "I2C data for the DS3231 real-time clock (GPIO2, SDA1). The wiki names the I2C interface without pin numbers, so the Pi's I2C1 pins are used.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock for the DS3231 real-time clock (GPIO3, SCL1).", ["I2C1 SCL"]),
    hp("GPIO4", 7, "sig_in", "WDT", "Watchdog feed line. The wiki calls it the D4 pin: the MAX705 watchdog is fed when this pin toggles.", ["watchdog feed"]),
]
RTCWD_BODY = [
    'kit.box("ds3231", 6.0, 6.0, 1.5, -22.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("max705", 4.0, 4.0, 1.5, -10.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("battery_holder", 20.0, 10.0, 4.0, 14.0, -6.0, BT, P["plastic"], 0.2)',
]
RTCWD_PARTS = [
    (part("ds3231", "DS3231SN real-time clock", "A high precision real-time clock on I2C (wiki). Placed by eye."), -22.0, -2.0, BT + 1.5),
    (part("max705", "MAX705 watchdog", "The watchdog chip. If it is not fed in time it cuts the power and the Pi restarts (wiki)."), -10.0, -2.0, BT + 1.5),
    (part("battery_holder", "Backup battery holder", "The holder for the RTC's backup battery (wiki). Placed by eye."), 14.0, -6.0, BT + 4.0),
]
RTCWD_SKETCH = '''
# Read the RTC time once and feed the watchdog once. The wiki's commands: `sudo hwclock -r` reads the RTC, and the
# watchdog is fed when the D4 pin (GPIO4) toggles. The sketch toggles GPIO4 a few times and then leaves it low.
import subprocess
from time import sleep
from gpiozero import DigitalOutputDevice

result = subprocess.run(["sudo", "hwclock", "-r"], capture_output=True, text=True)
print("RTC:", result.stdout.strip() or result.stderr.strip())

feed = DigitalOutputDevice(4)
for _ in range(4):
    feed.toggle()
    sleep(0.5)
feed.off()
print("GPIO4 toggled 4 times (watchdog fed)")
'''
RTCWD_DATA = dict(
    name="Waveshare RTC WatchDog HAT", category="module",
    summary="A pHAT-size board with a DS3231 real-time clock on I2C and a MAX705 watchdog that the Pi must keep feeding on GPIO4.",
    interfaces=["I2C", "GPIO watchdog"],
    specs=[["Form factor", "65 x 30.5 mm (wiki)"],
           ["RTC", "DS3231SN, I2C, with a backup battery holder (wiki)"],
           ["Watchdog", "MAX705 (wiki)"],
           ["Power supply", "5 V (wiki)"]],
    gotchas=["The watchdog must be fed on GPIO4 (the wiki's D4 pin). If it is not fed in time, the MAX705 cuts the power and the Pi restarts.",
             "The wiki's timeout is T = 0.7 x R x C + 1.6 s, with R = 5.1 MOhm and C = 44 uF by default.",
             "Enable I2C with raspi-config first, so the RTC appears."],
    model_notes="The outline is the wiki's 30.5 x 65 mm, drawn as a 65 x 30.5 pHAT. The hole layout is the uHAT (pHAT) layout, assumed for this board. The I2C pins are the Pi's I2C1 pins (GPIO2 and GPIO3), because the wiki names the I2C interface without pin numbers. The watchdog pin is the wiki's D4, which is GPIO4 (the wiki writes D-numbers for BCM pins, as on its RS485/CAN HAT (B) table). The chips and the battery holder are placed by eye.",
    sources=[S("Waveshare wiki: RTC WatchDog HAT", WS + "RTC_WatchDog_HAT", "30.5 x 65 mm, DS3231SN on I2C, MAX705 watchdog, 5 V supply, D4 pin feed, watchdog timeout formula"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3), GPIO3 (pin 5), GPIO4 (pin 7) and the 5 V and ground pins")],
    code=dict(title="Read the RTC and feed the watchdog", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare Serial Expansion HAT (pHAT size, 65 x 30)
SERIALX_PINS = [
    hp("GPIO2", 3, "io", "SDA", "I2C data (GPIO2, SDA1) to the SC16IS752. The wiki gives the I2C interface; the Pi's I2C1 pins are the bus.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock (GPIO3, SCL1) to the SC16IS752.", ["I2C1 SCL"]),
]
SERIALX_BODY = [
    'kit.box("sc16is752", 7.0, 7.0, 1.4, -14.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("uart_a", 10.0, 6.0, 8.0, 14.0, -8.0, BT, P["plastic"], 0.2)',
    'kit.box("uart_b", 10.0, 6.0, 8.0, 14.0, 2.0, BT, P["plastic"], 0.2)',
]
SERIALX_PARTS = [
    (part("sc16is752", "SC16IS752 dual UART", "A dual UART chip on I2C, with eight extra GPIO pins (wiki). Placed by eye."), -14.0, -2.0, BT + 1.4),
    (part("uart_a", "UART channel A", "The first of the two UART channels (wiki: 2-ch UART). Placed by eye."), 14.0, -8.0, BT + 8.0),
    (part("uart_b", "UART channel B", "The second UART channel. Placed by eye."), 14.0, 2.0, BT + 8.0),
]
SERIALX_SKETCH = '''
# Check that the Serial Expansion HAT answers on I2C bus 1 at its default address, 0x48.
# The wiki says A0 and A1 are welded to 3.3 V by default, which gives 0x48. Only the address is probed; no register is written.
from smbus2 import SMBus

with SMBus(1) as bus:
    try:
        bus.read_byte(0x48)
        print("0x48 answers: SC16IS752 (Serial Expansion HAT)")
    except OSError:
        print("0x48 silent: check I2C is enabled and the A0/A1 resistors")
'''
SERIALX_DATA = dict(
    name="Waveshare Serial Expansion HAT", category="module",
    summary="A pHAT-size board that adds two UART channels and eight GPIO pins over I2C, with an SC16IS752.",
    interfaces=["I2C", "UART"],
    specs=[["Form factor", "65 x 30 mm (wiki)"],
           ["Chip", "SC16IS752: two UARTs and eight programmable I/O pins (wiki)"],
           ["Interface", "I2C (wiki)"],
           ["I2C address", "0x48 by default; A0 and A1 change it with 0 ohm resistors (wiki)"],
           ["Stacking", "up to 16 modules by address (wiki)"]],
    gotchas=["Enable I2C with raspi-config first.",
             "The default address is 0x48. Boards on the same bus need different addresses, set by the A0 and A1 resistors.",
             "The wiki says older boards wire the interrupt pin straight to a Pi GPIO, and newer boards set it by resistor. The model does not wire the interrupt."],
    model_notes="The outline 65 x 30 mm is the wiki's (exact). The hole layout is the uHAT (pHAT) layout, assumed for this board. Only the I2C pins are modelled: the wiki names the I2C interface and the Pi's I2C1 pins (GPIO2 and GPIO3) are the bus. The interrupt pin depends on the board version and resistors, so it is left out. The chip and UART connectors are placed by eye.",
    sources=[S("Waveshare wiki: Serial Expansion HAT", WS + "Serial_Expansion_HAT", "65 x 30 mm, SC16IS752 on I2C, 2-ch UART and 8 GPIO, default address 0x48, A0 and A1 resistors, stacking up to 16"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3) and GPIO3 (pin 5)")],
    code=dict(title="Check the Serial Expansion HAT address", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Waveshare Pan-Tilt HAT (HAT size, 56.6 x 65)
PANTILT_PINS = [
    hp("GPIO2", 3, "io", "SDA", "I2C data (GPIO2, SDA1) to the PCA9685 and the light sensor. The wiki names the I2C interface; the Pi's I2C1 pins are the bus.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock (GPIO3, SCL1) to the PCA9685 and the light sensor.", ["I2C1 SCL"]),
]
PANTILT_BODY = [
    'kit.box("pca9685", 6.0, 6.0, 1.2, -14.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("tsl2581", 3.0, 3.0, 1.0, 8.0, -2.0, BT, P["ic"], 0.1)',
    'for _x, _t in ((-8.0, "S1"), (8.0, "S0")):',
    '    kit.box("servo_header_base", 7.62, 2.54, 2.5, _x, -22.0, BT, P["plastic"], 0.15)',
    '    for _i in range(3):',
    '        kit.box("servo_header_pin", 0.64, 0.64, 8.0, _x + (_i - 1) * 2.54, -22.0, BT + 0.5, P["gold"], 0.05)',
    '    kit.text(_t, 1.2, _x, -19.2, BT + 0.02, P["silk"])',
]
PANTILT_PARTS = [
    (part("pca9685", "PCA9685 PWM driver", "A 16-channel, 12-bit PWM controller on I2C (wiki). Its address is 0x40 by default (wiki). It drives the pan servo on S1 and the tilt servo on S0."), -14.0, -2.0, BT + 1.2),
    (part("tsl2581", "TSL2581 light sensor", "An ambient light sensor on the same I2C bus (wiki). Placed by eye."), 8.0, -2.0, BT + 1.0),
    (part("servo_headers", "Servo headers", "The 3-pin male servo headers S1 (pan) and S0 (tilt) (wiki). Two headers drawn; their exact place is by eye."), 0.0, -22.0, BT + 8.5),
]
PANTILT_SKETCH = '''
# Check that the PCA9685 on the Pan-Tilt HAT answers at its default address, 0x40 (the wiki's default address).
# Only the address is probed. No PWM register is written, so no servo moves.
from smbus2 import SMBus

with SMBus(1) as bus:
    try:
        bus.read_byte(0x40)
        print("0x40 answers: PCA9685 (pan servo on S1, tilt servo on S0)")
    except OSError:
        print("0x40 silent: check I2C is enabled and the HAT is seated")
'''
PANTILT_DATA = dict(
    name="Waveshare Pan-Tilt HAT", category="module",
    summary="A HAT with a PCA9685 PWM driver for a pan and a tilt servo, and an ambient light sensor, all on I2C.",
    interfaces=["I2C"],
    specs=[["Form factor", "56.6 x 65 mm (wiki product size)"],
           ["Driver", "PCA9685, 16 channels, 12-bit (wiki)"],
           ["Light sensor", "TSL2581 (wiki)"],
           ["I2C address", "PCA9685 0x40 by default (wiki)"],
           ["Servos", "pan servo on S1, tilt servo on S0 (wiki)"]],
    gotchas=["Enable I2C with raspi-config first.",
             "The wiki says not to fit the servos before testing: a servo that starts away from its start position can jam.",
             "The PCA9685 address pins are all 0 by default, which gives 0x40. Another board on the bus needs a different address."],
    model_notes="The product size 56.6 x 65 mm is the wiki's (drawn as a 65 x 56.6 HAT). The wiki gives no hole layout, so the HAT specification's holes are assumed. The I2C pins are the Pi's I2C1 pins (GPIO2 and GPIO3), because the wiki names the I2C interface. The chips and servo headers are placed by eye.",
    sources=[S("Waveshare wiki: Pan-Tilt HAT", WS + "Pan-Tilt_HAT", "product size 56.6 x 65 mm, PCA9685 and TSL2581 on I2C, PCA9685 address 0x40 by default, pan servo S1 and tilt servo S0"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 mm long outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3) and GPIO3 (pin 5)")],
    code=dict(title="Check the Pan-Tilt HAT PCA9685 address", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Waveshare 2-CH CAN FD HAT (HAT size, 65 x 56.5)
CANFD_PINS = [
    hp("GPIO9", 21, "sig_out", "MISO_0", "SPI0 data from CAN_0 to the Pi (GPIO9, MISO). The wiki's table lists MISO_0 on BCM 9.", ["SPI0 MISO"]),
    hp("GPIO10", 19, "sig_in", "MOSI_0", "SPI0 data from the Pi to CAN_0 (GPIO10, MOSI).", ["SPI0 MOSI"]),
    hp("GPIO11", 23, "sig_in", "SCK_0", "SPI0 clock from the Pi to CAN_0 (GPIO11, SCLK).", ["SPI0 SCLK"]),
    hp("GPIO8", 24, "sig_in", "CS_0", "Chip select for CAN_0 (GPIO8, CE0). The wiki's A mode (its default) uses SPI0-0, which is CE0.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_out", "INT_0", "Interrupt from CAN_0 (GPIO25). The wiki's A-mode overlay line is dtoverlay=mcp251xfd,spi0-0,interrupt=25.", ["CAN_0 interrupt"]),
    hp("GPIO19", 35, "sig_out", "MISO_1", "SPI1 data from CAN_1 to the Pi (GPIO19, SPI1 MISO).", ["SPI1 MISO"]),
    hp("GPIO20", 38, "sig_in", "MOSI_1", "SPI1 data from the Pi to CAN_1 (GPIO20, SPI1 MOSI).", ["SPI1 MOSI"]),
    hp("GPIO21", 40, "sig_in", "SCK_1", "SPI1 clock from the Pi to CAN_1 (GPIO21, SPI1 SCLK).", ["SPI1 SCLK"]),
    hp("GPIO18", 12, "sig_in", "CS_1", "Chip select for CAN_1 (GPIO18, SPI1 CE0). The wiki's A mode uses SPI1-0, which is SPI1 CE0 on GPIO18.", ["SPI1 CE0"]),
    hp("GPIO24", 18, "sig_out", "INT_1", "Interrupt from CAN_1 (GPIO24). The wiki's A-mode overlay line is dtoverlay=mcp251xfd,spi1-0,interrupt=24.", ["CAN_1 interrupt"]),
]
CANFD_BODY = [
    'kit.box("mcp2518fd_0", 6.0, 6.0, 1.2, -20.0, 6.0, BT, P["ic"], 0.1)',
    'kit.box("mcp2518fd_1", 6.0, 6.0, 1.2, -6.0, 6.0, BT, P["ic"], 0.1)',
    'kit.box("can_terminal_0", 10.0, 8.0, 9.0, 22.0, -6.0, BT, P["plastic"], 0.2)',
    'kit.box("can_terminal_1", 10.0, 8.0, 9.0, 22.0, -18.0, BT, P["plastic"], 0.2)',
]
CANFD_PARTS = [
    (part("mcp2518fd_0", "MCP2518FD CAN FD controller (CAN_0)", "The CAN FD controller for the first channel, on SPI0 with CE0 (wiki: CAN controller MCP2518FD). Placed by eye."), -20.0, 6.0, BT + 1.2),
    (part("mcp2518fd_1", "MCP2518FD CAN FD controller (CAN_1)", "The CAN FD controller for the second channel, on SPI1 (wiki). Placed by eye."), -6.0, 6.0, BT + 1.2),
    (part("can_terminal_0", "CAN_0 terminal", "The screw terminal for the first channel. Placed by eye."), 22.0, -6.0, BT + 9.0),
    (part("can_terminal_1", "CAN_1 terminal", "The screw terminal for the second channel. Placed by eye."), 22.0, -18.0, BT + 9.0),
]
CANFD_SKETCH = '''
# Show the state of the two CAN FD interfaces that the 2-CH CAN FD HAT creates with its device-tree overlays.
# The wiki's A-mode lines: dtoverlay=mcp251xfd,spi0-0,interrupt=25 and dtoverlay=mcp251xfd,spi1-0,interrupt=24.
# The interfaces appear as can0 and can1 (the usual naming). This only reads the kernel's status files; no frames are sent.
from pathlib import Path

for name in ("can0", "can1"):
    state = Path("/sys/class/net") / name / "operstate"
    if state.exists():
        print(name, "state:", state.read_text().strip())
    else:
        print(name, "is missing: check the dtoverlay lines in config.txt and reboot")
'''
CANFD_DATA = dict(
    name="Waveshare 2-CH CAN FD HAT", category="module",
    summary="A HAT with two CAN FD channels, each an MCP2518FD controller on SPI, in the default A mode that uses both SPI buses.",
    interfaces=["SPI", "CAN FD"],
    specs=[["Form factor", "65.0 x 56.5 mm (wiki)"],
           ["CAN controllers", "two MCP2518FD (wiki)"],
           ["Bus", "SPI: A mode (default) uses SPI0-0 and SPI1-0 (wiki)"],
           ["Interrupts", "GPIO25 (CAN_0) and GPIO24 (CAN_1) in A mode (wiki overlay lines)"]],
    gotchas=["A mode (the default) uses SPI0-0 for CAN_0 (CE0, GPIO8, interrupt GPIO25) and SPI1-0 for CAN_1 (GPIO18, interrupt GPIO24). Add the wiki's dtoverlay lines to config.txt.",
             "The wiki's table gives alternative CE and interrupt pins for each channel, chosen by 0 ohm resistors on the back. Changing a pin needs a matching dtoverlay line.",
             "The wiki says to keep A mode when stacking. B mode uses one SPI bus for both channels."],
    model_notes="The outline 65.0 x 56.5 mm is the wiki's (exact). The pin table and the default A-mode routes (CE0, GPIO25, GPIO18, GPIO24) come from the wiki. The Pi header positions are the Pi's own (Pi 4 datasheet). The wiki's table does not give 5 V or ground pins, so none are modelled. The controllers and terminals are placeholder boxes placed by eye.",
    sources=[S("Waveshare wiki: 2-CH CAN FD HAT", WS + "2-CH_CAN_FD_HAT", "65.0 x 56.5 mm, MCP2518FD x2, pin table (MISO_0 9, MOSI_0 10, SCK_0 11, CS_0 8, INT_0 25, MISO_1 19, MOSI_1 20, SCK_1 21, CS_1 SPI1 CE0 18, INT_1 24), A mode default and dtoverlay lines"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO8 to GPIO11, GPIO18 to GPIO21, GPIO24 and GPIO25")],
    code=dict(title="Check the two CAN FD interfaces", fqbn="python", libraries=[]),
)


# ------------------------------------------------------------------ Waveshare Current/Power Monitor HAT (pHAT size, 65 x 30)
CURMON_PINS = [
    hp("GPIO2", 3, "io", "SDA", "I2C data (GPIO2, SDA1) to the INA219 monitor. The wiki names the I2C/SMBus interface; the Pi's I2C1 pins are the bus.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock (GPIO3, SCL1) to the INA219 monitor.", ["I2C1 SCL"]),
]
CURMON_BODY = [
    'kit.box("ina219", 4.0, 4.0, 1.2, -14.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("load_terminals", 12.0, 8.0, 8.0, 20.0, -6.0, BT, P["plastic"], 0.2)',
]
CURMON_PARTS = [
    (part("ina219", "INA219 current and power monitor", "The monitor chip that reads voltage, current and power over I2C/SMBus (wiki). Placed by eye."), -14.0, -2.0, BT + 1.2),
    (part("load_terminals", "Monitored terminals", "The terminals for the monitored load (wiki). Placed by eye."), 20.0, -6.0, BT + 8.0),
]
CURMON_SKETCH = '''
# Scan I2C bus 1 and list the addresses that answer. The wiki names the INA219 monitor, but its address is not
# given on the page, so every address is probed. Only read probes are sent; no register is changed.
from smbus2 import SMBus

found = []
with SMBus(1) as bus:
    for addr in range(0x03, 0x78):
        try:
            bus.read_byte(addr)
            found.append(addr)
        except OSError:
            pass
print("answering addresses:", ", ".join(f"0x{a:02X}" for a in found) or "none")
'''
CURMON_DATA = dict(
    name="Waveshare Current/Power Monitor HAT", category="module",
    summary="A pHAT-size board with an INA219 that reads the voltage, current and power of a DC load over I2C.",
    interfaces=["I2C"],
    specs=[["Form factor", "65 x 30 mm (wiki)"],
           ["Monitor chip", "INA219 (wiki)"],
           ["Interface", "I2C / SMBus (wiki)"],
           ["Channels", "4-channel monitoring (wiki)"]],
    gotchas=["Enable I2C with raspi-config first.",
             "The wiki says the INA219 address cannot be changed on this board, so only one of these boards fits on a Pi.",
             "The wiki says the INA219 is for DC power monitoring only."],
    model_notes="The outline 65 x 30 mm is the wiki's (exact). The hole layout is the uHAT (pHAT) layout, assumed for this board. The I2C pins are the Pi's I2C1 pins (GPIO2 and GPIO3), because the wiki names the interface without pin numbers. The INA219 address is not on the wiki page, so the sketch probes every address rather than assuming one. The chip and terminals are placed by eye.",
    sources=[S("Waveshare wiki: Current/Power Monitor HAT", WS + "Current/Power_Monitor_HAT", "65 x 30 mm, INA219, I2C/SMBus, 4-channel monitoring, the address cannot be changed"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3) and GPIO3 (pin 5)")],
    code=dict(title="Scan the Current/Power Monitor HAT", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Pimoroni Inky pHAT (pHAT size, 65 x 30 x 8.5)
INKY_PINS = [
    hp("GPIO27", 13, "sig_in", "RESET", "Reset for the e-ink driver (GPIO27). The library's comment gives it as PIN13.", ["reset"]),
    hp("GPIO17", 11, "sig_out", "BUSY", "Busy line from the driver to the Pi (GPIO17). The library's comment gives it as PIN11.", ["busy"]),
    hp("GPIO22", 15, "sig_in", "DC", "Data/command select (GPIO22). The library's comment gives it as PIN15.", ["D/C"]),
    hp("GPIO8", 24, "sig_in", "CS", "Chip select (GPIO8, CE0). The library sets CS0_PIN = 8.", ["SPI0 CE0"]),
    hp("GPIO10", 19, "sig_in", "MOSI", "SPI data from the Pi (GPIO10, MOSI). The library sets MOSI_PIN = 10.", ["SPI0 MOSI"]),
    hp("GPIO11", 23, "sig_in", "SCLK", "SPI clock from the Pi (GPIO11, SCLK). The library sets SCLK_PIN = 11.", ["SPI0 SCLK"]),
]
INKY_BODY = [
    'kit.box("epaper_panel", 50.0, 24.0, 1.0, -4.0, -2.0, BT, kit.mat("epaper_white", (0.85, 0.85, 0.8), 0, .3), 0.0)',
    'kit.box("driver_chip", 5.0, 5.0, 1.2, 22.0, -6.0, BT, P["ic"], 0.1)',
]
INKY_PARTS = [
    (part("panel", "2.13 inch e-ink panel", "The black, white and red e-paper panel. The Pimoroni page gives 250 x 122 pixels for boards shipped from late 2020. Placed by eye."), -4.0, -2.0, BT + 1.0),
    (part("driver_chip", "SSD1608 driver", "The e-paper driver chip. The library file inky_ssd1608.py is for this driver. Placed by eye."), 22.0, -6.0, BT + 1.2),
]
INKY_SKETCH = '''
# Read the BUSY line of the Inky pHAT. The library's comment gives BUSY as GPIO17 (PIN11).
# This sketch only reads the line. It sends no panel commands, so the display is not updated.
from pathlib import Path
from gpiozero import DigitalInputDevice

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
busy = DigitalInputDevice(17)
print("BUSY (GPIO17) level:", int(busy.value))
'''
INKY_DATA = dict(
    name="Pimoroni Inky pHAT", category="module",
    summary="A pHAT-size e-ink display board on SPI0 with reset, data/command and busy lines. This model follows the SSD1608 driver of the 250 x 122 version.",
    interfaces=["SPI"],
    specs=[["Overall size", "65 x 30 x 8.5 mm, width x height x depth (Pimoroni product page)"],
           ["Display", "2.13 inch e-ink, 250 x 122 pixels on boards shipped from late 2020 (Pimoroni product page)"],
           ["Driver", "SSD1608 (library file inky_ssd1608.py)"],
           ["Interface", "SPI0 with DC, RESET and BUSY (library file)"]],
    gotchas=["The Pimoroni page says boards from late 2020 have the 250 x 122 SSD1608 panel. Older boards are 212 x 104 and use a different driver file, which this model does not follow.",
             "The library's chip select is GPIO8 (CE0). The Inky README says that the kernel can claim it; the README gives the dtoverlay=spi0-0cs line to free it.",
             "The library's pins are GPIO27 (reset), GPIO17 (busy) and GPIO22 (data/command). Do not share them."],
    model_notes="The overall size 65 x 30 x 8.5 mm is from the Pimoroni product page (exact as stated). The outline is drawn at the pHAT size, with the uHAT hole layout (assumed for this board). The pins come from the library file inky_ssd1608.py; its own comments give the physical pins 13, 11 and 15 for reset, busy and data/command, which match the Pi 4 header. The older 212 x 104 driver was not read, so it is not modelled. The panel and driver bodies are placed by eye.",
    sources=[S("Pimoroni product page: Inky pHAT", PIM_INKY_PAGE, "overall size 65 x 30 x 8.5 mm, 250 x 122 SSD1608 panel on boards from late 2020"),
             S("Pimoroni Inky library: inky_ssd1608.py", PIM_INKY_CODE, "RESET_PIN 27 (PIN13), BUSY_PIN 17 (PIN11), DC_PIN 22 (PIN15), CS0_PIN 8, MOSI 10, SCLK 11"),
             S("Pimoroni Inky README", PIM_INKY_README, "chip select on GPIO8 claimed by SPI0 CS0; dtoverlay=spi0-0cs"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "pHAT hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO8, GPIO10, GPIO11, GPIO17, GPIO22, GPIO27")],
    code=dict(title="Read the Inky pHAT BUSY line", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Pimoroni Display HAT Mini (65.5 x 35, stated size)
DHM_PINS = [
    hp("GPIO5", 29, "sig_out", "BUTTON_A", "Button A (GPIO5). The library sets a pull-up, so a press reads low.", ["button A"]),
    hp("GPIO6", 31, "sig_out", "BUTTON_B", "Button B (GPIO6). Active low, with a pull-up in the library.", ["button B"]),
    hp("GPIO16", 36, "sig_out", "BUTTON_X", "Button X (GPIO16). Active low, with a pull-up in the library.", ["button X"]),
    hp("GPIO24", 18, "sig_out", "BUTTON_Y", "Button Y (GPIO24). Active low, with a pull-up in the library.", ["button Y"]),
    hp("GPIO17", 11, "sig_in", "LED_R", "Red LED (GPIO17), driven by PWM in the library.", ["LED red"]),
    hp("GPIO27", 13, "sig_in", "LED_G", "Green LED (GPIO27), driven by PWM in the library.", ["LED green"]),
    hp("GPIO22", 15, "sig_in", "LED_B", "Blue LED (GPIO22), driven by PWM in the library.", ["LED blue"]),
    hp("GPIO13", 33, "sig_in", "BACKLIGHT", "Backlight (GPIO13), driven by PWM in the library.", ["backlight"]),
    hp("GPIO9", 21, "sig_in", "DC", "Data/command select for the display (GPIO9). The library sets SPI_DC = 9.", ["D/C"]),
    hp("GPIO7", 26, "sig_in", "CS", "Chip select for the display: the library uses SPI port 0 with chip select 1, which is CE1 (GPIO7).", ["SPI0 CE1"]),
]
DHM_BODY = [
    'kit.box("lcd_glass", 40.0, 30.0, 2.5, -6.0, -6.0, BT, kit.mat("lcd_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)',
    'kit.box("buttons", 14.0, 10.0, 3.0, 22.0, -12.0, BT, P["plastic"], 0.2)',
    'kit.box("rgb_led", 3.0, 3.0, 1.5, 26.0, 6.0, BT, P["ic"], 0.1)',
]
DHM_PARTS = [
    (part("lcd", "320 x 240 IPS LCD", "A 320 x 240 colour IPS display on SPI (product page). Its size and place on the board are placed by eye."), -6.0, -6.0, BT + 2.5),
    (part("buttons", "Four user buttons", "Buttons A, B, X and Y (library)."), 22.0, -12.0, BT + 3.0),
    (part("rgb_led", "RGB status LED", "An RGB LED driven by three PWM lines (library). Placed by eye."), 26.0, 6.0, BT + 1.5),
]
DHM_SKETCH = '''
# Print each press on the Display HAT Mini's four buttons. The library reads them active low with a pull-up:
# A = GPIO5, B = GPIO6, X = GPIO16, Y = GPIO24. gpiozero's Button uses the same wiring.
from signal import pause
from gpiozero import Button

NAMES = {5: "A", 6: "B", 16: "X", 24: "Y"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print("button", n, "pressed")
    buttons.append(button)

print("Press a button. Ctrl+C to stop.")
pause()
'''
DHM_DATA = dict(
    name="Pimoroni Display HAT Mini", category="module",
    summary="A 320 x 240 colour LCD on SPI with four buttons and an RGB LED, on a board a little taller than a pHAT.",
    interfaces=["SPI", "GPIO buttons", "PWM"],
    specs=[["Board size", "approx. 65.5 x 35 x 9 mm, width x height x depth (Pimoroni product page)"],
           ["Display", "320 x 240 IPS LCD on SPI (Pimoroni product page)"],
           ["Buttons", "A, B, X and Y on GPIO5, GPIO6, GPIO16 and GPIO24 (library)"],
           ["Backlight", "GPIO13, PWM (library)"]],
    gotchas=["The board is 35 mm tall, taller than a standard pHAT (Pimoroni product page). Check that your case fits it.",
             "The display's DC line is GPIO9, which is also SPI0 MISO on the header. Do not use the MISO line for another part on this board.",
             "The buttons are active low. The library turns on the pull-ups, so a press reads low."],
    model_notes="The outline 65.5 x 35 mm is the size the Pimoroni product page states (approximate, as the page says); it is not a HAT outline. The page does not give the header position or mounting holes, so the header is placed along the top edge, centred, and no holes are drawn. The pin numbers come from the library file, which uses BCM numbers; their physical pins come from the Pi 4 header. The display, buttons and LED bodies are placed by eye.",
    sources=[S("Pimoroni product page: Display HAT Mini", PIM_DHM_PAGE, "approx. 65.5 x 35 x 9 mm, 320 x 240 IPS LCD on SPI"),
             S("Pimoroni Display HAT Mini library: __init__.py", PIM_DHM_CODE, "BUTTON_A 5, BUTTON_B 6, BUTTON_X 16, BUTTON_Y 24, LED_R 17, LED_G 27, LED_B 22, BACKLIGHT 13, SPI_DC 9, SPI_CS 1 on SPI port 0"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO5, 6, 7, 9, 13, 16, 17, 22, 24 and 27")],
    code=dict(title="Print Display HAT Mini button presses", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Pimoroni Pirate Audio Headphone Amp and Line-out (pHAT size, 65 x 30.5)
PIRATE_PINS = [
    hp("GPIO5", 29, "sig_out", "BUTTON_1", "Playback button 1 (BCM 5). The product page says the buttons are active low.", ["button"]),
    hp("GPIO6", 31, "sig_out", "BUTTON_2", "Playback button 2 (BCM 6). Active low.", ["button"]),
    hp("GPIO16", 36, "sig_out", "BUTTON_3", "Playback button 3 (BCM 16). Active low.", ["button"]),
    hp("GPIO24", 18, "sig_out", "BUTTON_4", "Playback button 4 (BCM 24). Active low.", ["button"]),
    hp("GPIO25", 22, "sig_in", "DAC_ENABLE", "DAC enable (BCM 25). The product page says it must be driven high to enable the DAC.", ["DAC enable"]),
]
PIRATE_HP_BODY = [
    'kit.box("dac_amp", 8.0, 8.0, 1.5, -18.0, -3.0, BT, P["ic"], 0.1)',
    'kit.box("display", 26.0, 20.0, 2.5, -2.0, -6.0, BT, kit.mat("lcd_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)',
    'kit.box("buttons", 14.0, 6.0, 3.0, 20.0, -10.0, BT, P["plastic"], 0.2)',
    'kit.box("headphone_jack", 6.0, 8.0, 7.0, 24.0, -2.0, BT, P["plastic"], 0.2)',
]
PIRATE_HP_PARTS = [
    (part("dac_amp", "I2S DAC and headphone amplifier", "The audio chip on the board. The product page says it is an I2S DAC with a headphone amplifier and does not name the chip. Placed by eye."), -18.0, -3.0, BT + 1.5),
    (part("display", "Colour display", "The display on SPI. The product page does not give its size; the model's box is a placeholder placed by eye."), -2.0, -6.0, BT + 2.5),
    (part("buttons", "Playback buttons", "Four playback control buttons (product page). Placed by eye."), 20.0, -10.0, BT + 3.0),
    (part("headphone_jack", "Headphone jack", "The headphone output. Placed by eye."), 24.0, -2.0, BT + 7.0),
]
PIRATE_SKETCH = '''
# Print presses on the four playback buttons and drive the DAC enable line high.
# The product page: buttons are active low on BCM 5, 6, 16 and 24; the DAC enable line is BCM 25 and must be high.
from signal import pause
from gpiozero import Button, DigitalOutputDevice

dac_enable = DigitalOutputDevice(25, initial_value=True)
NAMES = {5: "button 1", 6: "button 2", 16: "button 3", 24: "button 4"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print(n, "pressed")
    buttons.append(button)

print("DAC enable (GPIO25) is high. Press a button. Ctrl+C to stop.")
pause()
'''
PIRATE_HP_DATA = dict(
    name="Pimoroni Pirate Audio Headphone Amp", category="module",
    summary="A pHAT-size audio board with an I2S DAC and headphone amplifier, a colour display on SPI and four playback buttons.",
    interfaces=["I2S", "SPI", "GPIO buttons"],
    specs=[["Overall size", "65 x 30.5 x 9.5 mm (Pimoroni product page)"],
           ["Audio", "I2S DAC with headphone amplifier; the page uses the hifiberry-dac overlay"],
           ["Buttons", "BCM 5, 6, 16 and 24, active low (product page)"],
           ["DAC enable", "BCM 25, driven high (product page)"],
           ["Display", "colour display on SPI (product page)"]],
    gotchas=["Drive GPIO25 high to enable the DAC. The page's own line for config.txt is gpio=25=op,dh.",
             "The buttons are active low on GPIO5, GPIO6, GPIO16 and GPIO24.",
             "The page does not number its I2S or SPI pins, so this model does not wire them. The audio and display software sets them up."],
    model_notes="The overall size 65 x 30.5 x 9.5 mm is from the Pimoroni product page (exact as stated); the outline is drawn at 65 x 30.5 with the uHAT hole layout, assumed for this board. The button and DAC enable pins come from the product page's text (BCM numbers, converted to header pins with the Pi 4 datasheet). The I2S and SPI pins are not numbered on the page, so they are not modelled. The DAC, display, buttons and jack are placed by eye.",
    sources=[S("Pimoroni product page: Pirate Audio Headphone Amp", PIM_PIRATE_HP, "overall size 65 x 30.5 x 9.5 mm; buttons active low on BCM 5, 6, 16, 24; DAC enable BCM 25 (gpio=25=op,dh)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "pHAT hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO5, 6, 16, 24 and 25")],
    code=dict(title="Print Pirate Audio button presses", fqbn="python", libraries=["gpiozero"]),
)

PIRATE_LO_BODY = [
    'kit.box("dac_amp", 8.0, 8.0, 1.5, -18.0, -3.0, BT, P["ic"], 0.1)',
    'kit.box("display", 26.0, 20.0, 2.5, -2.0, -6.0, BT, kit.mat("lcd_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)',
    'kit.box("buttons", 14.0, 6.0, 3.0, 20.0, -10.0, BT, P["plastic"], 0.2)',
    'kit.box("line_out", 6.0, 8.0, 7.0, 24.0, -2.0, BT, P["plastic"], 0.2)',
]
PIRATE_LO_PARTS = [
    (part("dac_amp", "I2S DAC", "The audio chip on the board. The product page says it is a high-quality I2S DAC for powered speakers and does not name the chip. Placed by eye."), -18.0, -3.0, BT + 1.5),
    (part("display", "Colour display", "The display on SPI. The product page does not give its size; the box is a placeholder placed by eye."), -2.0, -6.0, BT + 2.5),
    (part("buttons", "Playback buttons", "Four playback control buttons (product page). Placed by eye."), 20.0, -10.0, BT + 3.0),
    (part("line_out", "Line-out connector", "The line-out connector for powered speakers. Placed by eye."), 24.0, -2.0, BT + 7.0),
]
PIRATE_LO_DATA = dict(
    name="Pimoroni Pirate Audio Line-out", category="module",
    summary="A pHAT-size audio board with an I2S DAC for powered speakers, a colour display on SPI and four playback buttons.",
    interfaces=["I2S", "SPI", "GPIO buttons"],
    specs=[["Overall size", "65 x 30.5 x 9.5 mm (Pimoroni product page)"],
           ["Audio", "I2S DAC for powered speakers; the page uses the hifiberry-dac overlay"],
           ["Buttons", "BCM 5, 6, 16 and 24, active low (product page)"],
           ["DAC enable", "BCM 25, driven high (product page)"],
           ["Display", "colour display on SPI (product page)"]],
    gotchas=["Drive GPIO25 high to enable the DAC. The page's own line for config.txt is gpio=25=op,dh.",
             "The buttons are active low on GPIO5, GPIO6, GPIO16 and GPIO24.",
             "The page does not number its I2S or SPI pins, so this model does not wire them. The audio and display software sets them up."],
    model_notes="The overall size 65 x 30.5 x 9.5 mm is from the Pimoroni product page (exact as stated); the outline is drawn at 65 x 30.5 with the uHAT hole layout, assumed for this board. The button and DAC enable pins come from the product page's text (BCM numbers, converted with the Pi 4 datasheet). The page's Line-out product shares this text, so its pins match the Headphone Amp model. The I2S and SPI pins are not numbered, so they are not modelled. The DAC, display, buttons and connector are placed by eye.",
    sources=[S("Pimoroni product page: Pirate Audio Line-out", PIM_PIRATE_LO, "overall size 65 x 30.5 x 9.5 mm; buttons active low on BCM 5, 6, 16, 24; DAC enable BCM 25 (gpio=25=op,dh)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "pHAT hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO5, 6, 16, 24 and 25")],
    code=dict(title="Print Pirate Audio button presses", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Adafruit DC and Stepper Motor HAT (65 x 56 with components)
AF_DC_PINS = [
    hp("3V3", 1, "power", "3.3 V in", "3.3 V supply. The Adafruit guide says that when the HAT is connected by jumpers, GND and 3.3 V are needed in addition to SDA and SCL. Pin 1 is one of the header's 3.3 V pins.", accepts=[3.3, 3.3]),
    gnd("GND_6", 6),
    hp("GPIO2", 3, "io", "SDA", "I2C data (GPIO2, SDA1). The guide says only SDA and SCL are required to control the HAT.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock (GPIO3, SCL1). The guide says only SDA and SCL are required.", ["I2C1 SCL"]),
]
AF_DC_BODY = [
    'kit.box("pwm_chip", 6.0, 6.0, 1.2, -20.0, 6.0, BT, P["ic"], 0.1)',
    'kit.box("tb6612", 8.0, 8.0, 1.2, -6.0, 6.0, BT, P["ic"], 0.1)',
    'tblock("motor_terminals", 3, 8.0, -22.0)',
    'tblock("motor_terminals_2", 3, 24.0, -22.0)',
    'tblock("power_terminal", 2, -22.0, -22.0)',
]
AF_DC_PARTS = [
    (part("pwm_chip", "PWM driver chip", "The guide's dedicated PWM driver chip, controlled over I2C. Placed by eye."), -20.0, 6.0, BT + 1.2),
    (part("tb6612", "TB6612 motor driver", "The TB6612 motor driver: four H-bridges, 1.2 A per bridge (guide)."), -6.0, 6.0, BT + 1.2),
    (part("motor_terminals", "Motor terminal blocks", "The screw terminal blocks for the DC and stepper motors (product page: big terminal blocks for 18 to 26 AWG wire). Drawn as two 3-way blocks at 5.08 mm pitch along the bottom edge; the way count and grouping are by eye."), 16.0, -22.0, BT + 9.0),
    (part("power_terminal", "External power terminal", "The polarity-protected 2-pin screw terminal for 5 to 12 V external power (product page). Placed by eye."), -22.0, -22.0, BT + 9.0),
]
AF_DC_SKETCH = '''
# Check that the DC and Stepper Motor HAT answers on I2C bus 1 at address 0x60, the default in the Adafruit library.
# Only the address is probed. No motor is driven.
from smbus2 import SMBus

with SMBus(1) as bus:
    try:
        bus.read_byte(0x60)
        print("0x60 answers: DC and Stepper Motor HAT")
    except OSError:
        print("0x60 silent: check I2C is enabled and the HAT is seated")
'''
AF_DC_DATA = dict(
    name="Adafruit DC and Stepper Motor HAT", category="module",
    summary="A HAT that drives up to four DC motors or two stepper motors, with the PWM driver on I2C so only two Pi pins are used.",
    interfaces=["I2C"],
    specs=[["Form factor", "65 x 56 mm with components (Adafruit product page)"],
           ["Motor driver", "TB6612, four H-bridges, 1.2 A per bridge (guide)"],
           ["Motor supply", "4.5 to 13.5 V (guide)"],
           ["External power", "polarity-protected 5 to 12 V terminal (guide)"],
           ["Control", "I2C, default address 0x60 (Adafruit Motor HAT library)"]],
    gotchas=["Only SDA and SCL are needed for control. If you connect the HAT by jumpers, also connect GND and 3.3 V (guide).",
             "The motors need their own supply (4.5 to 13.5 V). The Pi cannot drive them alone.",
             "The guide says the HAT version with the header soldered in cannot be stacked. Use a stacking header if you need more HATs."],
    model_notes="The outline 65 x 56 mm with components is from the Adafruit product page (the page's stated size, not a board drawing). The hole layout is the HAT specification's, assumed for this board. The I2C pins are the Pi's I2C1 pins (GPIO2 and GPIO3), named by the guide as SDA and SCL. The 3.3 V and GND pins are named by the guide for jumper connections. The default address 0x60 comes from the Adafruit Motor HAT library's constructor. The chips and terminals are placed by eye. The terminal blocks are drawn blue; the product page only says their colour may vary.",
    sources=[S("Adafruit learn guide: DC and Stepper Motor HAT", AF_MOTOR_GUIDE, "SDA and SCL only, GND and 3.3 V for jumper connection, TB6612 with 1.2 A per bridge, 4.5 to 13.5 V motor supply, 5 to 12 V external power, stacking note"),
             S("Adafruit product page: DC and Stepper Motor HAT (2348)", AF_MOTOR_PAGE, "dimensions with components 65 mm x 56 mm x 13 mm"),
             S("Adafruit Motor HAT library: Adafruit_MotorHAT_Motors.py", AF_MOTOR_LIB, "constructor default addr = 0x60"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3), GPIO3 (pin 5), 3.3 V (pin 1) and GND (pin 6)")],
    code=dict(title="Check the Motor HAT address", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Adafruit 16-Channel PWM Servo HAT (65 x 56 with components)
AF_PWM_PINS = [
    hp("GPIO2", 3, "io", "SDA", "I2C data (GPIO2, SDA1). The guide says the HAT uses only two pins, I2C.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock (GPIO3, SCL1).", ["I2C1 SCL"]),
]
AF_PWM_BODY = [
    'kit.box("pwm_chip", 6.0, 6.0, 1.2, -16.0, 4.0, BT, P["ic"], 0.1)',
    'for _k in range(4):',
    '    servo_block("servo_headers", 4, -26.0 + _k * 13.0, -12.0)',
    'tblock("power_terminal", 2, 24.0, -21.0)',
]
AF_PWM_PARTS = [
    (part("pwm_chip", "12-bit PWM controller", "The guide's 16-channel, 12-bit PWM controller on I2C. Placed by eye."), -16.0, 4.0, BT + 1.2),
    (part("servo_headers", "16 servo headers", "Sixteen servo or PWM outputs: four 3 x 4 pin male header blocks (product page: the kit includes four 3x4 headers), each channel a row of three pins. Layout by eye."), -7.0, -12.0, BT + 8.5),
    (part("power_terminal", "Servo power terminal", "The 2-pin screw terminal block for the servo supply (product page: the kit includes a 2-pin terminal block; blue or black). Placed by eye."), 24.0, -21.0, BT + 9.0),
]
AF_PWM_SKETCH = '''
# Scan I2C bus 1 and list the addresses that answer. The guide says the HAT uses two pins (I2C) and does not
# give the chip's address on the page, so every address is probed. Only read probes are sent; no servo moves.
from smbus2 import SMBus

found = []
with SMBus(1) as bus:
    for addr in range(0x03, 0x78):
        try:
            bus.read_byte(addr)
            found.append(addr)
        except OSError:
            pass
print("answering addresses:", ", ".join(f"0x{a:02X}" for a in found) or "none")
'''
AF_PWM_DATA = dict(
    name="Adafruit 16-Channel PWM Servo HAT", category="module",
    summary="A HAT with a 12-bit PWM controller for 16 servos or PWM outputs, driven over I2C with two Pi pins.",
    interfaces=["I2C"],
    specs=[["Form factor", "65 x 56 mm with components (Adafruit product page)"],
           ["Channels", "16 servo or PWM outputs (guide)"],
           ["Resolution", "12-bit (guide)"],
           ["Control", "I2C, two pins (guide)"]],
    gotchas=["Only SDA and SCL are wired. The servos need their own 5 V supply, which the guide says the servos must accept (5 V).",
             "The guide says the servos must take 3.3 V logic signals.",
             "The guide does not give the chip's I2C address, so the sketch scans the bus instead of assuming one."],
    model_notes="The outline 65 x 56 mm with components is from the Adafruit product page (stated size). The hole layout is the HAT specification's, assumed for this board. The I2C pins are the Pi's I2C1 pins (GPIO2 and GPIO3), named by the guide as the two I2C pins. The chip, headers and terminal are placed by eye.",
    sources=[S("Adafruit learn guide: 16-Channel PWM/Servo HAT", AF_PWM_GUIDE, "16 servos or PWM outputs over I2C with two pins, 12-bit, servo power at 5 V and 3.3 V logic"),
             S("Adafruit product page: 16-Channel PWM / Servo HAT Mini Kit (2327)", AF_PWM_PAGE, "dimensions with components 65 mm x 56 mm x 13 mm"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3) and GPIO3 (pin 5)")],
    code=dict(title="Scan the PWM HAT I2C bus", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Waveshare 2.7 inch e-Paper HAT (85 x 56, stated size)
EPD27_PINS = [
    hp("3V3", 1, "power", "3.3 V in", "3.3 V power input. The wiki's Raspberry Pi table gives VCC on 3.3V; pin 1 is one of the header's 3.3 V pins.", accepts=[3.3, 3.3]),
    gnd("GND_6", 6),
    hp("GPIO10", 19, "sig_in", "DIN (MOSI)", "SPI data from the Pi to the panel (GPIO10, MOSI; the wiki's table says DIN).", ["SPI0 MOSI"]),
    hp("GPIO11", 23, "sig_in", "CLK (SCLK)", "SPI clock from the Pi to the panel (GPIO11, SCLK).", ["SPI0 SCLK"]),
    hp("GPIO8", 24, "sig_in", "CS (CE0)", "Chip select for the panel (GPIO8, CE0). Low selects the panel.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_in", "DC", "Data/command select from the Pi (GPIO25). Low for a command, high for data.", ["D/C"]),
    hp("GPIO17", 11, "sig_in", "RST", "Reset from the Pi (GPIO17).", ["reset"]),
    hp("GPIO24", 18, "sig_out", "BUSY", "Busy line from the panel to the Pi (GPIO24). The wiki's table lists it as BUSY.", ["busy"]),
]
EPD27_BODY = [
    'kit.box("panel", 70.42, 45.8, 0.98, 0.0, -2.0, BT, kit.mat("epaper", (0.74, 0.76, 0.72), 0, .6), 0.05)',
    'kit.box("driver_chip", 6.0, 6.0, 1.2, -39.0, -8.0, BT, P["ic"], 0.1)',
    'kit.box("panel_connector", 12.0, 3.0, 3.0, 26.0, -26.5, BT, P["plastic"], 0.2)',
]
EPD27_PARTS = [
    (part("panel", "e-Paper panel", "The 2.7 inch e-paper screen, 264 x 176 pixels, 70.42 x 45.8 x 0.98 mm (wiki). Shown lying on the driver board; its flat cable runs to the connector at the bottom edge."), 0.0, -2.0, BT + 0.98),
    (part("driver_chip", "Panel driver chip", "The chip on the driver board that drives the panel. The wiki text read does not name it. Placed by eye."), -39.0, -8.0, BT + 1.2),
    (part("panel_connector", "Panel flat-cable connector", "The connector for the flat cable to the 2.7 inch panel (264 x 176 pixels). Placed on the bottom edge by eye."), 26.0, -26.5, BT + 3.0),
]
EPD27_SKETCH = '''
# Check the SPI device and read the BUSY line of the 2.7 inch e-Paper HAT.
# Wiki table: DIN = MOSI (GPIO10), CLK = SCLK (GPIO11), CS = CE0 (GPIO8), DC = GPIO25, RST = GPIO17, BUSY = GPIO24.
# This sketch only reads the lines. It sends no panel commands, so the panel is not refreshed.
from pathlib import Path
from gpiozero import DigitalInputDevice

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
busy = DigitalInputDevice(24)
print("BUSY (GPIO24) level:", int(busy.value))
'''
EPD27_DATA = dict(
    name="Waveshare 2.7 inch e-Paper HAT", category="module",
    summary="A driver board for a 2.7 inch black and white e-paper panel (264 x 176), on SPI0 with a reset, a data/command pin and a busy pin. The board is larger than a HAT.",
    interfaces=["SPI"],
    specs=[["Driver board", "85 x 56 mm (wiki)"],
           ["Panel", "2.7 inch, 264 x 176 pixels (wiki)"],
           ["Panel outline", "70.42 x 45.8 x 0.98 mm, screen only (wiki)"],
           ["Interface", "SPI (wiki)"],
           ["Supply", "3.3 V on the wiki's Raspberry Pi table; the wiki's general spec line says 3.3 V / 5 V"]],
    gotchas=["Wire the pins as the wiki's Raspberry Pi table says: DIN to MOSI, CLK to SCLK, CS to CE0, DC to GPIO25, RST to GPIO17, BUSY to GPIO24.",
             "The wiki's general spec line says 5 V is required for power and signal, but its Raspberry Pi table gives VCC on 3.3V. This model follows the Pi table. Check the board's label before you connect it.",
             "Enable SPI with raspi-config first."],
    model_notes="The driver board size 85 x 56 mm is the wiki's (exact as stated). It is not a HAT size, and the wiki does not say where the 40-pin header sits on it, so the header is placed along the top edge, centred, as an assumption. No holes are drawn (the wiki gives none). The pin table is the wiki's Raspberry Pi table, with the Pi pin numbers taken from its Board column (they match the Pi 4 header). The panel is drawn as a flat box of the wiki screen size 70.42 x 45.8 x 0.98 mm, lying on the board centred near y = -2 clear of the header pads; where the real panel sits on the board is by eye. The driver chip and connector are placeholder boxes placed by eye.",
    sources=[S("Waveshare wiki: 2.7inch e-Paper HAT manual", WS + "2.7inch_e-Paper_HAT_Manual", "driver board 85 x 56 mm, panel 264 x 176, outline 70.42 x 45.8 x 0.98 mm, Raspberry Pi pin table (VCC 3.3V, GND, DIN MOSI pin 19, CLK SCLK pin 23, CS CE0 pin 24, DC GPIO25 pin 22, RST GPIO17 pin 11, BUSY GPIO24 pin 18)"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO8, GPIO10, GPIO11, GPIO17, GPIO24, GPIO25 and the 3.3 V and ground pins")],
    code=dict(title="Read the e-Paper BUSY line", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ emit everything
def emit_all():
    make("waveshare-7-5-epaper-hat", "Waveshare 7.5 inch e-Paper HAT.", PHAT | dict(H=30.2, socket_holes=True), EPD75_DATA,
         EPD75_PINS, EPD75_PARTS, EPD75_BODY, "epd_busy", EPD75_SKETCH)
    make("waveshare-2-7-epaper-hat", "Waveshare 2.7 inch e-Paper HAT.", geom(85.0, 56.0, 24.25, []) | dict(socket_holes=True), EPD27_DATA,
         EPD27_PINS, EPD27_PARTS, EPD27_BODY, "epd_busy", EPD27_SKETCH)
    make("waveshare-1-3-lcd-hat", "Waveshare 1.3 inch LCD HAT.", PHAT | dict(H=30.2), LCD13_DATA,
         LCD13_PINS, LCD13_PARTS, LCD13_BODY, "keys_joystick", LCD13_SKETCH)
    make("waveshare-rs485-can-hat-b", "Waveshare RS485/CAN HAT (B).", HAT, RSCANB_DATA,
         RSCANB_PINS, RSCANB_PARTS, RSCANB_BODY, "spi_buses", RSCANB_SKETCH)
    make("waveshare-environment-sensor-hat", "Waveshare Environment Sensor HAT.", PHAT, ENV_DATA,
         ENV_PINS, ENV_PARTS, ENV_BODY, "i2c_scan", ENV_SKETCH)
    make("waveshare-stepper-motor-hat", "Waveshare Stepper Motor HAT.", HAT | dict(H=56.0), STEP_DATA,
         STEP_PINS, STEP_PARTS, STEP_BODY, "pin_read", STEP_SKETCH)
    make("waveshare-power-management-hat", "Waveshare Power Management HAT.", HAT, PWRM_DATA,
         PWRM_PINS, PWRM_PARTS, PWRM_BODY, "shutdown_watch", PWRM_SKETCH)
    make("waveshare-rtc-watchdog-hat", "Waveshare RTC WatchDog HAT.", PHAT | dict(H=30.5), RTCWD_DATA,
         RTCWD_PINS, RTCWD_PARTS, RTCWD_BODY, "rtc_watchdog", RTCWD_SKETCH)
    make("waveshare-serial-expansion-hat", "Waveshare Serial Expansion HAT.", PHAT, SERIALX_DATA,
         SERIALX_PINS, SERIALX_PARTS, SERIALX_BODY, "address_check", SERIALX_SKETCH)
    make("waveshare-pan-tilt-hat", "Waveshare Pan-Tilt HAT.", HAT | dict(H=56.6, socket_holes=True, fns=[]), PANTILT_DATA,
         PANTILT_PINS, PANTILT_PARTS, PANTILT_BODY, "pca9685_check", PANTILT_SKETCH)
    make("waveshare-2ch-can-fd-hat", "Waveshare 2-CH CAN FD HAT.", HAT, CANFD_DATA,
         CANFD_PINS, CANFD_PARTS, CANFD_BODY, "can_state", CANFD_SKETCH)
    make("waveshare-current-power-monitor-hat", "Waveshare Current/Power Monitor HAT.", PHAT, CURMON_DATA,
         CURMON_PINS, CURMON_PARTS, CURMON_BODY, "i2c_probe", CURMON_SKETCH)
    make("pimoroni-inky-phat", "Pimoroni Inky pHAT.", PHAT, INKY_DATA,
         INKY_PINS, INKY_PARTS, INKY_BODY, "busy_read", INKY_SKETCH)
    make("pimoroni-display-hat-mini", "Pimoroni Display HAT Mini.", PHAT | dict(W=65.5, H=35.0, holes=[]), DHM_DATA,
         DHM_PINS, DHM_PARTS, DHM_BODY, "buttons", DHM_SKETCH)
    make("pimoroni-pirate-audio-headphone-amp", "Pimoroni Pirate Audio Headphone Amp.", PHAT | dict(H=30.5), PIRATE_HP_DATA,
         PIRATE_PINS, PIRATE_HP_PARTS, PIRATE_HP_BODY, "buttons_dac", PIRATE_SKETCH)
    make("pimoroni-pirate-audio-line-out", "Pimoroni Pirate Audio Line-out.", PHAT | dict(H=30.5), PIRATE_LO_DATA,
         PIRATE_PINS, PIRATE_LO_PARTS, PIRATE_LO_BODY, "buttons_dac", PIRATE_SKETCH)
    make("adafruit-dc-stepper-motor-hat", "Adafruit DC and Stepper Motor HAT.", HAT | dict(H=56.0, socket_holes=True, fns=[TBLOCK_FN]), AF_DC_DATA,
         AF_DC_PINS, AF_DC_PARTS, AF_DC_BODY, "motor_hat_check", AF_DC_SKETCH)
    make("adafruit-16-channel-pwm-servo-hat", "Adafruit 16-Channel PWM Servo HAT.", HAT | dict(H=56.0, socket_holes=True, fns=[SERVO_BLOCK_FN, TBLOCK_FN]), AF_PWM_DATA,
         AF_PWM_PINS, AF_PWM_PARTS, AF_PWM_BODY, "i2c_probe", AF_PWM_SKETCH)


if __name__ == "__main__":
    emit_all()
    print("wrote 18 HAT components")
