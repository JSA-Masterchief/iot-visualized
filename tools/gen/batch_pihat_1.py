"""Batch: Raspberry Pi HATs and pHATs (round 14, group pi-hats).

Eleven add-on boards whose pin use we could read in a source: Raspberry Pi Sense HAT and Build HAT (official),
Waveshare 2-CH CAN HAT, 2-CH RS485 HAT, 2-CH RS232 HAT, RS485/CAN HAT, 2.13 inch e-Paper HAT, Servo Driver HAT,
1.44 inch LCD HAT, 1.3 inch OLED HAT, and the Pimoroni Enviro + Air Quality board.

Sources are the Raspberry Pi HAT mechanical specification (hat-board-mechanical.pdf, 65 x 56.5 mm) and the uHAT
specification (uhat-board-mechanical.pdf, 65 x 30 mm, the pHAT size), the Raspberry Pi documentation repo (Sense HAT
and Build HAT pages), the kernel overlay for the Sense HAT, the Build HAT mechanical drawing, Waveshare wiki pin
tables, the Pimoroni Enviro schematic and the Raspberry Pi 4 datasheet (40-pin numbering). pinout.xyz is used as a
cross-check only.

Every board plugs onto the 40-pin header. Each HAT pin is named after the signal and the Pi pin it uses (GPIO number
and physical pin, e.g. GPIO10 = pin 19). Pins are placed at the Pi header's own positions in the 2x20 socket under the
board (pin 1 top left with the header along the top edge, the same layout as raspberry-pi-4-model-b). Wiring examples
go to raspberry-pi-4-model-b pins. Pins the sources do not use are left out.

    python tools/gen/batch_pihat_1.py      (from tools/gen or the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

PI4 = "raspberry-pi-4-model-b"
PI_DS = "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf"
HAT_MECH = "https://raw.githubusercontent.com/raspberrypi/hats/master/hat-board-mechanical.pdf"
UHAT_MECH = "https://raw.githubusercontent.com/raspberrypi/hats/master/uhat-board-mechanical.pdf"
DOCS = "https://raw.githubusercontent.com/raspberrypi/documentation/master/documentation/asciidoc/accessories/"
OVERLAY = "https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.6.y/arch/arm/boot/dts/overlays/rpi-sense-overlay.dts"
WS = "https://www.waveshare.com/wiki/"
PINOUT_XYZ = "https://pinout.xyz/pinout/enviro_plus"
ENVIRO_SCH = "https://cdn.shopify.com/s/files/1/0174/1800/files/enviro_plus_schematic.pdf?v=1666695786"
ENVIRO_PAGE = "https://shop.pimoroni.com/products/enviro-plus"

BT = 1.6                 # PCB thickness: a standard value, not from the sources
PITCH = 2.54             # 0.1 in header pitch (Pi 40-pin header)
ROW_HALF = 1.27          # the two header rows are 2.54 mm apart, so each is 1.27 mm from the header centre
COL0 = -24.13            # first column of the header (20 columns at 2.54 mm, centred on x = 0)

# Board geometry, board centred on the origin, header along the top edge (centre on the top mounting holes).
HAT = dict(W=65.0, H=56.5, HY=24.25, holes=[(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)],
           colour="(0.03, 0.14, 0.42)", mech=HAT_MECH,
           mech_text="65 x 56.5 mm outline, 58 x 49 mm mounting-hole spacing, 2.75 mm holes 3.5 mm from the edges, "
                     "the 2x20 header centred between the top holes")
PHAT = dict(W=65.0, H=30.0, HY=11.5, holes=[(-29.0, -11.5), (29.0, -11.5), (-29.0, 11.5), (29.0, 11.5)],
            colour="(0.03, 0.14, 0.42)", mech=UHAT_MECH,
            mech_text="65 x 30 mm outline (pHAT size), 58 x 23 mm hole spacing, 2.75 mm holes 3.5 mm from the bottom edge, "
                      "the 2x20 header centred between the top holes")
OFFICIAL_COLOUR = "(0.02, 0.3, 0.1)"


def pin_xy(no, hy):
    """Pi header position of pin `no` in board coordinates: pin 1 is the left pin of the row nearer the board centre."""
    col = (no - 1) // 2
    x = COL0 + col * PITCH
    y = hy - ROW_HALF if no % 2 == 1 else hy + ROW_HALF
    return round(x, 2), round(y, 2)


def hp(pid, no, kind, name, text, tags=(), wire=True, **kw):
    """A HAT pin: id `pid` (the signal name), Pi physical pin `no`, kind and text. wire=False leaves it out of wiring."""
    d = pin(pid, name, kind, text, [f"pin {no}", *tags], **kw)
    return dict(d=d, no=no, wire=wire)


def build_text(doc, g, body_lines, pins, parts):
    """build.py for one board. body_lines: kit.box calls for chips and connectors; parts: (id, x, y, z_top)."""
    W, H, HY = g["W"], g["H"], g["HY"]
    lines = [
        '"""' + doc + ' Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.',
        f'Board {W} x {H} mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under',
        'the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).',
        'Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""',
        'import kit, fam',
        'kit.start()',
        'P = kit.palette()',
        f'BT = {BT}',
        f'fam.board({W}, {H}, BT, {g["colour"]}, {g["holes"]}, hole_r=1.375)',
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


def gnd(pid, no):
    return hp(pid, no, "gnd", "GND", "Ground.")


# ------------------------------------------------------------------ Raspberry Pi Sense HAT
SENSE_PINS = [
    hp("GPIO2", 3, "io", "I2C1 SDA", "I2C1 data (GPIO2, the header's SDA1). Shared by the Sense HAT controller at 0x46 and the four sensor chips.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "I2C1 SCL", "I2C1 clock (GPIO3, the header's SCL1), the same bus as SDA.", ["I2C1 SCL"]),
    hp("GPIO23", 16, "sig_out", "Joystick interrupt", "Joystick interrupt line (GPIO23). The kernel overlay uses this pin as the joystick's interrupt.", ["joystick INT"]),
]
SENSE_BODY = [
    'kit.box("led_matrix", 20.0, 20.0, 2.0, -6.0, 6.0, BT, kit.mat("led_matrix_black", (0.02, 0.02, 0.025), 0, .3), 0.0)',
    'kit.box("joystick", 10.0, 10.0, 5.0, 22.0, -10.0, BT, P["plastic"], 0.2)',
    'kit.box("imu_lsm9ds1", 4.0, 4.0, 1.2, -22.0, -4.0, BT, P["ic"], 0.1)',
    'kit.box("pressure_lps25h", 2.5, 2.5, 1.0, -22.0, -14.0, BT, P["ic"], 0.1)',
]
SENSE_PARTS = [
    (part("led_matrix", "8 x 8 RGB LED matrix", "The 8 x 8 RGB LED display in the middle of the board. The kernel overlay makes it a framebuffer behind the Sense HAT controller at 0x46."), -6.0, 6.0, BT + 2.0),
    (part("joystick", "Five-button joystick", "Up, down, left, right and the centre press. It reports as an input device behind the controller at 0x46; the interrupt line is GPIO23."), 22.0, -10.0, BT + 5.0),
    (part("imu", "LSM9DS1 motion sensor", "Accelerometer, gyroscope and magnetometer. The overlay lists the magnetometer at 0x1C and the accelerometer/gyro at 0x6A."), -22.0, -4.0, BT + 1.2),
    (part("pressure", "LPS25H pressure sensor", "Barometric pressure sensor at 0x5C (kernel overlay)."), -22.0, -14.0, BT + 1.0),
]
SENSE_SKETCH = '''
# Scan the I2C bus that the Sense HAT uses (bus 1: GPIO2 SDA, GPIO3 SCL) and report which of its devices answer.
# The addresses come from the kernel overlay rpi-sense-overlay.dts. The Sense HAT docs use `i2cset -y -f 1 0x46`,
# so bus 1 is the right bus. No sensor registers are read: this only checks that each device answers.
from smbus2 import SMBus

EXPECTED = {
    0x46: "Sense HAT controller (LED matrix and joystick)",
    0x1C: "LSM9DS1 magnetometer",
    0x6A: "LSM9DS1 accelerometer and gyroscope",
    0x5C: "LPS25H pressure sensor",
}

with SMBus(1) as bus:
    for addr, name in EXPECTED.items():
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent:  {name}")
'''
SENSE_DATA = dict(
    name="Raspberry Pi Sense HAT", summary="The official HAT with an 8 x 8 RGB LED matrix, a five-button joystick and motion, pressure and humidity sensors on I2C.",
    interfaces=["I2C"],
    specs=[["Form factor", "Raspberry Pi HAT, 65 x 56.5 mm (HAT specification)"],
           ["Display", "8 x 8 RGB LED matrix (Raspberry Pi docs)"],
           ["Input", "Five-button joystick, interrupt on GPIO23 (kernel overlay)"],
           ["Sensors", "Gyroscope, accelerometer, magnetometer, temperature, pressure, humidity, colour and brightness (Raspberry Pi docs)"],
           ["I2C addresses", "0x46 controller, 0x1C and 0x6A LSM9DS1, 0x5C LPS25H (kernel overlay)"]],
    gotchas=["The Sense HAT is an I2C device on GPIO2 and GPIO3 (bus 1). Anything else on those pins shares its bus.",
             "The joystick uses GPIO23 as its interrupt. Another HAT on the same pin will fight it.",
             "The Raspberry Pi docs ask you to enable I2C first (raspi-config or dtparam=i2c_arm=on). Without it the HAT does not answer.",
             "The power pins are not named in the sources we read, so the model shows no power connection. The board still needs the header's 5 V or 3.3 V."],
    model_notes="Outline, holes and header position come from the Raspberry Pi HAT mechanical specification (exact); the Sense HAT's own drawing (on the Product Information Portal) was not read, so its board size is the HAT size. The I2C pins, the joystick interrupt on GPIO23 and the sensor addresses come from the kernel overlay rpi-sense-overlay.dts. The overlay lists the HTS221 humidity sensor but has it disabled; the docs list humidity, so it is not modelled as a part. The LED matrix, joystick, LSM9DS1 and LPS25H bodies are simplified boxes placed by eye. The power pins are not named in the sources read, so they are left out.",
    sources=[S("Raspberry Pi docs: Sense HAT hardware", DOCS + "sense-hat/hardware.adoc", "8 x 8 RGB LED matrix, five-button joystick, sensor list"),
             S("Raspberry Pi docs: Sense HAT software", DOCS + "sense-hat/software.adoc", "I2C enabled; the i2cset -y -f 1 0x46 example shows the controller on bus 1"),
             S("Sense HAT device tree overlay (rpi-sense-overlay.dts)", OVERLAY, "I2C1 device addresses 0x46, 0x1C, 0x6A, 0x5C, 0x5F (disabled); joystick interrupt on GPIO23"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline and mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO2 (pin 3), GPIO3 (pin 5) and GPIO23 (pin 16)")],
    code=dict(title="Scan the Sense HAT devices on I2C bus 1", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Raspberry Pi Build HAT
BUILD_PINS = [
    hp("ID_SD", 27, "io", "ID EEPROM SDA", "ID EEPROM data (GPIO0, the header's ID_SD). The Build HAT reserves it for its own EEPROM. Leave it alone.", ["ID_SD"], wire=False),
    hp("ID_SC", 28, "io", "ID EEPROM SCL", "ID EEPROM clock (GPIO1, the header's ID_SC). Reserved for the Build HAT's EEPROM.", ["ID_SC"], wire=False),
    hp("GPIO4", 7, "sig_in", "Reset", "GPIO4 is listed as Reset in the Build HAT docs table (the reset line the HAT uses; the docs give no timing).", ["reset"]),
    hp("GPIO14", 8, "sig_in", "Pi TX to HAT", "GPIO14 is the Pi's transmit pin. The Build HAT table lists it as Tx, so the data goes from the Pi to the HAT.", ["UART TX"]),
    hp("GPIO15", 10, "sig_out", "HAT TX to Pi", "GPIO15 is the Pi's receive pin. The Build HAT table lists it as Rx, so the HAT sends data back to the Pi on it. Logic level is not given in the sources, so no voltage is set.", ["UART RX"]),
]
BUILD_BODY = [
    'kit.box("port_a", 6.4, 12.8, 10.0, -30.4, 1.65, -10.0, P["plastic"], 0.2)',
    'kit.box("port_b", 6.4, 12.8, 10.0, -30.4, -14.4, -10.0, P["plastic"], 0.2)',
    'kit.box("port_c", 12.9, 6.4, 10.0, -18.55, -26.25, -10.0, P["plastic"], 0.2)',
    'kit.box("port_d", 12.9, 6.4, 10.0, -2.65, -26.25, -10.0, P["plastic"], 0.2)',
    'kit.box("barrel_jack", 9.5, 14.9, 11.0, 20.25, -23.2, -11.0, P["steel"], 0.2)',
]
BUILD_PARTS = [
    (part("port_a", "LEGO port A", "A LEGO Technic device port on the underside, on the left edge (position from the Build HAT drawing)."), -30.4, 1.65, -10.0),
    (part("port_b", "LEGO port B", "A LEGO Technic device port on the underside, on the left edge (position from the Build HAT drawing)."), -30.4, -14.4, -10.0),
    (part("port_c", "LEGO port C", "A LEGO Technic device port on the underside, on the bottom edge (position from the Build HAT drawing)."), -18.55, -26.25, -10.0),
    (part("port_d", "LEGO port D", "A LEGO Technic device port on the underside, on the bottom edge (position from the Build HAT drawing)."), -2.65, -26.25, -10.0),
    (part("barrel_jack", "8 V barrel jack", "The external 8 V supply that powers the HAT and the motors. Connect the official PSU or any 8 V supply able to give 48 W."), 20.25, -23.2, -11.0),
]
BUILD_SKETCH = '''
# Run motor A on port A of the Raspberry Pi Build HAT for two seconds at a low speed.
# The motor needs the 8 V supply on the barrel jack; the Pi alone cannot drive it. The library talks to the
# HAT's microcontroller over GPIO14 (TX) and GPIO15 (RX), so do not use those pins for anything else.
from buildhat import Motor

motor_a = Motor("A")
motor_a.run_for_seconds(2, speed=20)
print("motor A ran for 2 seconds")
'''
BUILD_DATA = dict(
    name="Raspberry Pi Build HAT", summary="The official HAT for LEGO Technic motors and sensors: four device ports, driven by the Build HAT's own microcontroller over a serial link on GPIO14 and GPIO15.",
    interfaces=["UART", "EEPROM (ID)"],
    specs=[["Form factor", "Raspberry Pi HAT, 65 x 56.5 mm (HAT specification and Build HAT drawing)"],
           ["Device ports", "Four LEGO Technic ports (Build HAT docs)"],
           ["Power", "8 V (plus or minus 10%) on a 5521 barrel connector, able to supply 48 W (Build HAT docs)"],
           ["HAT serial", "GPIO14 (Tx) and GPIO15 (Rx) to the Build HAT's controller (Build HAT docs)"],
           ["Pi GPIO used", "GPIO0 and GPIO1 (ID EEPROM), GPIO4 (reset), GPIO14, GPIO15 (Build HAT docs)"]],
    gotchas=["Do not connect anything to GPIO0, GPIO1, GPIO4, GPIO14 or GPIO15. The Build HAT uses them, and the docs say so.",
             "The motors need the external 8 V supply. A Pi power supply alone will not drive them, and the Build HAT cannot power Keyboard-series devices.",
             "The Build HAT sits 9 mm above the Pi with its parts on the underside (docs). A breadboard fits on top. With a tall header the GPIO pins are still usable.",
             "GPIO16 and GPIO17 (RTS and CTS) are listed as unused in the Build HAT table, so they are left out of this model."],
    model_notes="Outline, holes and header position come from the Raspberry Pi HAT mechanical specification and the Build HAT drawing (both exact). The four device ports and the barrel jack are placed from the Build HAT drawing's outline, so their positions are from the drawing; the drawing does not say whether it shows the top or the bottom, and the mirror in x is not checked (the header and holes are symmetric in x). Their height below the board is an estimate. The GPIO use comes from the Build HAT docs' table. The docs do not name the power pins, so no power pin is modelled.",
    sources=[S("Raspberry Pi docs: Build HAT, preparing the board", DOCS + "build-hat/preparing-build-hat.adoc", "GPIO0/1 ID EEPROM, GPIO4 reset, GPIO14 Tx, GPIO15 Rx, GPIO16/17 unused; 8 V barrel connector; components on the bottom"),
             S("Raspberry Pi docs: Build HAT mechanical drawing", DOCS + "build-hat/images/mech-build-hat.png", "65 x 56.5 mm outline, hole positions, port and barrel-jack positions used for the model"),
             S("Raspberry Pi docs: Build HAT Python motors", DOCS + "build-hat/py-motors.adoc", "buildhat Motor('A') and run_for_seconds(seconds, speed=...)"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes, header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of GPIO0 (pin 27), GPIO1 (pin 28), GPIO4 (pin 7), GPIO14 (pin 8), GPIO15 (pin 10)")],
    code=dict(title="Run motor A on the Build HAT", fqbn="python", libraries=["buildhat"]),
)


# ------------------------------------------------------------------ Waveshare 2-CH CAN HAT
CAN_PINS = [
    hp("5V", 2, "power", "5 V in", "5 V supply in (the wiki's table lists 5V power input and gives 5 V as the operating voltage). The wiki gives no range, so the model accepts only 5 V.", accepts=[5.0, 5.0]),
    gnd("GND_6", 6),
    hp("GPIO9", 21, "sig_out", "MISO", "SPI data from the CAN controllers to the Pi (GPIO9, MISO). Output at the HAT's VIO level, set to 3.3 V by the wiki.", ["SPI0 MISO"], drives_v=3.3),
    hp("GPIO10", 19, "sig_in", "MOSI", "SPI data from the Pi to the CAN controllers (GPIO10, MOSI).", ["SPI0 MOSI"]),
    hp("GPIO11", 23, "sig_in", "SCK", "SPI clock from the Pi (GPIO11, SCLK).", ["SPI0 SCLK"]),
    hp("GPIO8", 24, "sig_in", "CS_0", "Chip select for CAN_0 (GPIO8, CE0).", ["SPI0 CE0"]),
    hp("GPIO7", 26, "sig_in", "CS_1", "Chip select for CAN_1 (GPIO7, CE1).", ["SPI0 CE1"]),
    hp("GPIO23", 16, "sig_out", "INT_0", "Interrupt from CAN_0. The wiki says INT_0 is soldered to GPIO23 by default (GPIO22 is the alternative with a pad change).", ["CAN_0 interrupt"], drives_v=3.3),
    hp("GPIO25", 22, "sig_out", "INT_1", "Interrupt from CAN_1. The wiki says INT_1 is soldered to GPIO25 by default (GPIO24 is the alternative).", ["CAN_1 interrupt"], drives_v=3.3),
]
CAN_BODY = [
    'kit.box("mcp2515_0", 6.0, 6.0, 1.2, -14.0, 8.0, BT, P["ic"], 0.1)',
    'kit.box("mcp2515_1", 6.0, 6.0, 1.2, -2.0, 8.0, BT, P["ic"], 0.1)',
    'kit.box("can_terminal_0", 10.0, 8.0, 9.0, 24.0, -6.0, BT, P["plastic"], 0.2)',
    'kit.box("can_terminal_1", 10.0, 8.0, 9.0, 24.0, -18.0, BT, P["plastic"], 0.2)',
]
CAN_PARTS = [
    (part("mcp2515_0", "MCP2515 CAN controller (CAN_0)", "SPI CAN controller for the first CAN channel. It uses CS_0 (GPIO8) and INT_0 (GPIO23). Its transceiver is on the board."), -14.0, 8.0, BT + 1.2),
    (part("mcp2515_1", "MCP2515 CAN controller (CAN_1)", "SPI CAN controller for the second channel. It uses CS_1 (GPIO7) and INT_1 (GPIO25)."), -2.0, 8.0, BT + 1.2),
    (part("can_terminal_0", "CAN_0 screw terminal", "CAN_H, CAN_L and G for the first channel. The wiki's FAQ names pin G as the CAN ground."), 24.0, -6.0, BT + 9.0),
    (part("can_terminal_1", "CAN_1 screw terminal", "CAN_H, CAN_L and G for the second channel."), 24.0, -18.0, BT + 9.0),
]
CAN_SKETCH = '''
# Check the two CAN interfaces that the 2-CH CAN HAT creates. The wiki's config.txt adds
# dtoverlay=mcp2515-can1,... (interrupt 25) and dtoverlay=mcp2515-can0,... (interrupt 23), and the
# interfaces then show up as can0 and can1. This only reads the kernel's status files; no library is used.
from pathlib import Path

for name in ("can0", "can1"):
    state = Path("/sys/class/net") / name / "operstate"
    if state.exists():
        print(name, "state:", state.read_text().strip())
    else:
        print(name, "is missing: check the dtoverlay lines in config.txt and reboot")
'''
CAN_DATA = dict(
    name="Waveshare 2-CH CAN HAT", summary="A Raspberry Pi HAT with two CAN 2.0 channels, each an MCP2515 controller on SPI0 with an interrupt line.",
    interfaces=["SPI", "CAN"],
    specs=[["Form factor", "65.0 x 56.5 mm, 3.0 mm mounting holes (wiki)"],
           ["CAN controllers", "MCP2515, one per channel (wiki)"],
           ["CAN transceiver", "SN65HVD230 or SI65HVD230 (wiki)"],
           ["Operating voltage", "5 V (wiki)"],
           ["Logic level", "3.3 V or 5 V, set by a jumper (wiki)"]],
    gotchas=["Set the logic-level jumper to 3.3 V for the Pi. The wiki says VIO must be 3.3 V for the Raspberry Pi.",
             "INT_0 and INT_1 are on GPIO23 and GPIO25 by default. Moving one needs a solder change and a matching dtoverlay line (wiki).",
             "The wiki's FAQ says several 2-CH CAN HATs cannot be stacked. A 2-CH RS485 HAT can be stacked with it if the drivers do not conflict.",
             "The wiki's FAQ says CAN_H must join CAN_H and CAN_L must join CAN_L on linked boards. Reversing them stops communication."],
    model_notes="Outline and holes (65 x 56.5 mm) and the pin table come from the Waveshare wiki and the official HAT outline. The header positions are the Pi header's own (exact). The MCP2515 controllers and screw terminals are simplified boxes placed by eye. The transceivers are not modelled as separate parts because their placement is not in the sources read.",
    sources=[S("Waveshare wiki: 2-CH CAN HAT", WS + "2-CH_CAN_HAT", "65.0 x 56.5 mm, 5 V operating voltage, 3.3/5 V logic jumper, pin table (5V, GND, MISO GPIO9, MOSI GPIO10, SCK GPIO11, CS_0 GPIO8, CS_1 GPIO7, INT_0 GPIO23, INT_1 GPIO25), dtoverlay lines"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of the BCM GPIO pins used (pins 2, 6, 16, 19, 21, 22, 23, 24, 26)")],
    code=dict(title="Check the two CAN interfaces", fqbn="python", libraries=[]),
)


# ------------------------------------------------------------------ Waveshare 2-CH RS485 HAT and 2-CH RS232 HAT (same SC16IS752 bridge)
RS_CORE = [
    hp("5V", 2, "power", "VCC in", "Power input. The wiki's table lists 3.3 V/5 V; the model accepts 3.3 V to 5 V and takes the header's 5 V pin.", accepts=[3.3, 5.0]),
    gnd("GND_6", 6),
    hp("GPIO21", 40, "sig_in", "SCLK", "SPI1 clock from the Pi (GPIO21, the wiki's P21 SPI1 SCLK).", ["SPI1 SCLK"]),
    hp("GPIO20", 38, "sig_in", "MOSI", "SPI1 data from the Pi (GPIO20, the wiki's P20 SPI1 MOSI).", ["SPI1 MOSI"]),
    hp("GPIO19", 35, "sig_out", "MISO", "SPI1 data from the bridge to the Pi (GPIO19, the wiki's P19 SPI1 MISO). Logic level is not given, so no voltage is set.", ["SPI1 MISO"]),
    hp("GPIO18", 12, "sig_in", "CS", "SPI1 chip select for the bridge (GPIO18, the wiki's P18 SPI1 CS).", ["SPI1 CE0"]),
    hp("GPIO24", 18, "sig_out", "IRQ", "Interrupt output from the bridge (GPIO24). The wiki's overlay line is sc16is752-spi1,int_pin=24.", ["IRQ"]),
]
RS485_PINS = RS_CORE + [
    hp("GPIO27", 13, "sig_in", "EN1", "Channel 1 transmit enable, from the Pi: high for transmit, low for receive (wiki).", ["RS485 EN1"]),
    hp("GPIO22", 15, "sig_in", "EN2", "Channel 2 transmit enable, from the Pi: high for transmit, low for receive (wiki).", ["RS485 EN2"]),
]
RS485_BODY = [
    'kit.box("sc16is752", 7.0, 7.0, 1.4, -12.0, 8.0, BT, P["ic"], 0.1)',
    'kit.box("sp3485", 4.0, 4.0, 1.5, 2.0, 8.0, BT, P["ic"], 0.1)',
    'kit.box("terminal_1", 10.0, 8.0, 9.0, 24.0, -8.0, BT, P["plastic"], 0.2)',
    'kit.box("terminal_2", 10.0, 8.0, 9.0, 24.0, -20.0, BT, P["plastic"], 0.2)',
]
RS485_PARTS = [
    (part("sc16is752", "SC16IS752 dual UART", "A dual UART chip. It turns SPI1 into two serial channels, which the RS485 transceivers drive."), -12.0, 8.0, BT + 1.4),
    (part("sp3485", "SP3485 RS485 transceiver", "Turns the UART signal into an RS485 differential pair. The wiki names SP3485; the model shows one, though the board has two channels."), 2.0, 8.0, BT + 1.5),
    (part("terminal_1", "RS485 channel 1 terminal", "A and B terminals for channel 1."), 24.0, -8.0, BT + 9.0),
    (part("terminal_2", "RS485 channel 2 terminal", "A and B terminals for channel 2."), 24.0, -20.0, BT + 9.0),
]
RS485_SKETCH = '''
# Check that the 2-CH RS485 HAT's SC16IS752 overlay is in config.txt, then read the IRQ line on GPIO24.
# The wiki's overlay line is: dtoverlay=sc16is752-spi1,int_pin=24. The file is /boot/firmware/config.txt on newer
# Raspberry Pi OS and /boot/config.txt on older images, so both are checked.
from pathlib import Path
from gpiozero import DigitalInputDevice

found = False
for config in (Path("/boot/firmware/config.txt"), Path("/boot/config.txt")):
    if config.exists() and "sc16is752-spi1" in config.read_text():
        found = True
        break
print("sc16is752-spi1 overlay:", "found" if found else "not found (add it as the wiki says, then reboot)")

irq = DigitalInputDevice(24)
print("IRQ (GPIO24) level:", int(irq.value))
'''
RS485_DATA = dict(
    name="Waveshare 2-CH RS485 HAT", summary="A Raspberry Pi HAT with two isolated RS485 channels, bridged from SPI1 by an SC16IS752 dual UART.",
    interfaces=["SPI", "RS485"],
    specs=[["Form factor", "65 x 56.5 mm (wiki)"],
           ["UART bridge", "SC16IS752, SPI interface (wiki)"],
           ["RS485 transceiver", "SP3485 (wiki)"],
           ["Power", "3.3 V to 5 V (wiki table)"],
           ["Data rate", "Up to 921600 bps (wiki)"]],
    gotchas=["The bridge sits on SPI1. The wiki's overlay line sets it up, so add it to config.txt before the HAT is expected to appear.",
             "Each RS485 channel needs its enable pin set: high to transmit, low to receive (EN1 on GPIO27, EN2 on GPIO22).",
             "The wiki says it can stack with the 2-CH CAN HAT only if the drivers do not conflict. Check the interfaces before stacking.",
             "The wiki's FAQ recommends connecting GND between RS485 devices for long-distance runs."],
    model_notes="The outline is the official 65 x 56.5 mm HAT outline (the wiki says 65 x 56.5 mm). The pin table, SPI1 pins, IRQ and enable pins come from the wiki's pin table (exact, as listed). The header positions are the Pi's own. The bridge, transceiver and terminal blocks are simplified boxes placed by eye. The wiki's table gives the Pi side as BCM GPIO numbers with P-numbers, which were converted to header pins with the Pi 4 datasheet.",
    sources=[S("Waveshare wiki: 2-CH RS485 HAT", WS + "2-CH_RS485_HAT", "65 x 56.5 mm, SC16IS752 + SP3485, pin table (VCC, GND, SCLK P21, MOSI P20, MISO P19, CS P18, IRQ P24, EN1 P27, EN2 P22), dtoverlay sc16is752-spi1,int_pin=24"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO18 to GPIO24 and GPIO27 used by the HAT")],
    code=dict(title="Check the SC16IS752 overlay and the IRQ line", fqbn="python", libraries=["gpiozero"]),
)

RS232_PINS = RS_CORE
RS232_BODY = [
    'kit.box("sc16is752", 7.0, 7.0, 1.4, -12.0, 8.0, BT, P["ic"], 0.1)',
    'kit.box("rs232_port", 16.0, 12.0, 12.0, 20.0, -10.0, BT, P["plastic"], 0.2)',
]
RS232_PARTS = [
    (part("sc16is752", "SC16IS752 dual UART", "A dual UART chip on SPI1. It makes two serial channels for the RS232 interface."), -12.0, 8.0, BT + 1.4),
    (part("rs232_port", "RS232 port", "The RS232 connector on the board. The wiki's text does not name the connector type, so the box is a placeholder."), 20.0, -10.0, BT + 12.0),
]
RS232_SKETCH = RS485_SKETCH
RS232_DATA = dict(
    name="Waveshare 2-CH RS232 HAT", summary="A Raspberry Pi HAT with two RS232 channels, bridged from SPI1 by an SC16IS752 dual UART.",
    interfaces=["SPI", "RS232"],
    specs=[["Form factor", "65 x 56.5 mm (wiki)"],
           ["UART bridge", "SC16IS752, SPI interface (wiki)"],
           ["Power", "3.3 V to 5 V (wiki table)"],
           ["Overlay", "dtoverlay=sc16is752-spi1,int_pin=24 (wiki)"]],
    gotchas=["The bridge sits on SPI1. Add the overlay line from the wiki to config.txt, then reboot.",
             "RS232 levels are not TTL levels. Do not connect the RS232 port to the Pi's GPIO pins directly; use the HAT's own connector.",
             "The IRQ line is on GPIO24. Another HAT on that pin will conflict with it."],
    model_notes="Outline 65 x 56.5 mm and the pin table come from the Waveshare wiki; the header positions are the Pi's own. The RS232 connector type is not named in the wiki text read, so its box is a placeholder placed by eye. The bridge is drawn by eye.",
    sources=[S("Waveshare wiki: 2-CH RS232 HAT", WS + "2-CH_RS232_HAT", "65 x 56.5 mm, SC16IS752 SPI bridge, pin table (VCC, GND, SCLK P21, MOSI P20, MISO P19, CS P18, IRQ P24), dtoverlay line"),
             S("Raspberry Pi HAT mechanical specification", HAT_MECH, "65 x 56.5 mm outline, mounting holes and header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO18 to GPIO21 and GPIO24")],
    code=dict(title="Check the SC16IS752 overlay and the IRQ line", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare RS485/CAN HAT (pHAT size)
RSCAN_PINS = [
    hp("3V3", 1, "power", "3.3 V in", "3.3 V power input (wiki table: 3V3). The board runs at 3.3 V.", accepts=[3.3, 3.3]),
    gnd("GND_6", 6),
    hp("GPIO11", 23, "sig_in", "SCK", "SPI clock from the Pi to the MCP2515 (GPIO11, SCK).", ["SPI0 SCLK"]),
    hp("GPIO10", 19, "sig_in", "MOSI", "SPI data from the Pi to the MCP2515 (GPIO10, MOSI).", ["SPI0 MOSI"]),
    hp("GPIO9", 21, "sig_out", "MISO", "SPI data from the MCP2515 to the Pi (GPIO9, MISO). The board runs at 3.3 V, so the output is 3.3 V.", ["SPI0 MISO"], drives_v=3.3),
    hp("GPIO8", 24, "sig_in", "CS", "Chip select for the MCP2515 (GPIO8, CE0). The wiki labels it Data/Command selection.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_out", "INT", "Interrupt from the CAN controller (GPIO25). The wiki's table says Interrupt Output.", ["CAN interrupt"], drives_v=3.3),
    hp("GPIO14", 8, "io", "TXD", "The wiki's table lists TXD on the Pi side, which is GPIO14 (the Pi's UART TX). The text does not say which way each RS485 pin points, so no wire is drawn.", ["UART TX"], wire=False),
    hp("GPIO15", 10, "io", "RXD", "The wiki's table lists RXD on the Pi side, which is GPIO15 (the Pi's UART RX). The direction is not stated, so no wire is drawn.", ["UART RX"], wire=False),
    hp("GPIO4", 7, "sig_in", "RSE", "RS485 transmit/receive control from the Pi (GPIO4). The wiki's table says Tx/Rx Control; the polarity is not given, so do not rely on a level without testing.", ["RS485 control"]),
]
RSCAN_BODY = [
    'kit.box("mcp2515", 6.0, 6.0, 1.2, -20.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("sn65hvd230", 4.0, 4.0, 1.5, -8.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("sp3485", 4.0, 4.0, 1.5, 4.0, -2.0, BT, P["ic"], 0.1)',
    'kit.box("can_terminal", 9.0, 6.0, 8.0, 22.0, -6.0, BT, P["plastic"], 0.2)',
    'kit.box("rs485_terminal", 9.0, 6.0, 8.0, 22.0, 3.0, BT, P["plastic"], 0.2)',
]
RSCAN_PARTS = [
    (part("mcp2515", "MCP2515 CAN controller", "SPI CAN controller on SPI0 with CE0 (GPIO8) and INT on GPIO25."), -20.0, -2.0, BT + 1.2),
    (part("sn65hvd230", "CAN transceiver", "Turns the controller's signal into the CAN differential pair. The wiki names SN65HVD230 and also lists SIT65HVD230DR."), -8.0, -2.0, BT + 1.5),
    (part("sp3485", "SP3485 RS485 transceiver", "Turns the UART signal into an RS485 differential pair, with the TX/RX control on GPIO4."), 4.0, -2.0, BT + 1.5),
    (part("can_terminal", "CAN terminal", "CAN_H and CAN_L terminals."), 22.0, -6.0, BT + 8.0),
    (part("rs485_terminal", "RS485 terminal", "A and B terminals for RS485."), 22.0, 3.0, BT + 8.0),
]
RSCAN_SKETCH = '''
# Check the SPI bus and the interrupt line that the CAN part of the RS485/CAN HAT uses.
# Wiki pin table: MISO GPIO9, MOSI GPIO10, SCK GPIO11, CS on CE0 (GPIO8), INT on GPIO25.
# The MCP2515 is on SPI0, so /dev/spidev0.0 should exist once SPI is enabled. This reads the lines only.
from pathlib import Path
from gpiozero import DigitalInputDevice

spi = Path("/dev/spidev0.0")
print("SPI0 CE0 device:", "present" if spi.exists() else "missing (enable SPI in raspi-config)")
interrupt = DigitalInputDevice(25)
print("CAN interrupt line (GPIO25) level:", int(interrupt.value))
'''
RSCAN_DATA = dict(
    name="Waveshare RS485/CAN HAT", summary="A pHAT-size board with a CAN channel (MCP2515 on SPI0) and an RS485 transceiver on the Pi's UART.",
    interfaces=["SPI", "UART", "CAN", "RS485"],
    specs=[["Form factor", "65 x 30 mm (wiki)"],
           ["Operating voltage", "3.3 V (wiki)"],
           ["CAN controller", "MCP2515 (wiki)"],
           ["CAN transceiver", "SN65HVD230 (wiki; SIT65HVD230DR in the feature list)"],
           ["RS485 transceiver", "SP3485 (wiki)"]],
    gotchas=["The board is 3.3 V. Do not feed it 5 V on the header.",
             "The CAN interrupt is on GPIO25 and the chip select on CE0 (GPIO8). The MCP2515 driver needs both.",
             "The RS485 side uses the Pi's UART (GPIO14 and GPIO15) and GPIO4 for transmit/receive control. Use the wiki's software steps before you connect the bus.",
             "The wiki's table names the UART pins as the Pi's TXD and RXD without saying which way each pin points. No wire is drawn for them; check the schematic first."],
    model_notes="The 65 x 30 mm outline and the hole layout are the pHAT size from the Raspberry Pi uHAT mechanical specification (the pHAT size); the outline size is from the wiki. The pin table is the wiki's. The UART pins are shown but not wired, because the table does not say which way each pin points. The chips and terminals are simplified boxes placed by eye.",
    sources=[S("Waveshare wiki: RS485 CAN HAT", WS + "RS485_CAN_HAT", "65 x 30 mm, 3.3 V operating, MCP2515 and SN65HVD230, SP3485, pin table (3V3, GND, SCK GPIO11, MOSI GPIO10, MISO GPIO9, CS CE0, INT GPIO25, TXD, RXD, RSE GPIO4)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline, 58 x 23 mm hole spacing, 2.75 mm holes, header position"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO4, GPIO8 to GPIO11, GPIO14, GPIO15, GPIO25")],
    code=dict(title="Check the CAN SPI bus and interrupt line", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare 2.13 inch e-Paper HAT (pHAT size)
EPD_PINS = [
    hp("3V3", 17, "power", "3.3 V in", "3.3 V power input. The wiki's table gives the name 3.3V without a pin number; pin 17 is one of the header's 3.3 V pins.", accepts=[3.3, 3.3]),
    gnd("GND_20", 20),
    hp("GPIO10", 19, "sig_in", "DIN (MOSI)", "SPI data from the Pi to the panel (GPIO10, MOSI; the wiki's table says DIN).", ["SPI0 MOSI"]),
    hp("GPIO11", 23, "sig_in", "CLK (SCLK)", "SPI clock from the Pi to the panel (GPIO11, SCLK).", ["SPI0 SCLK"]),
    hp("GPIO8", 24, "sig_in", "CS (CE0)", "Chip select for the panel (GPIO8, CE0). Low selects the panel.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_in", "DC", "Data/command select from the Pi (GPIO25). Low for a command, high for data.", ["D/C"]),
    hp("GPIO17", 11, "sig_in", "RST", "Reset from the Pi (GPIO17).", ["reset"]),
    hp("GPIO24", 18, "sig_out", "BUSY", "Busy line from the panel to the Pi (GPIO24). The wiki's table lists it as BUSY.", ["busy"]),
]
EPD_BODY = [
    'kit.box("epaper_panel", 59.2, 29.2, 1.05, 0.0, 0.0, BT, kit.mat("epaper_white", (0.85, 0.85, 0.8), 0, .3), 0.0)',
]
EPD_PARTS = [
    (part("panel", "2.13 inch e-paper panel", "A 250 x 122 black and white e-paper panel (wiki). It is driven over SPI and only holds the picture when it is not refreshed."), 0.0, 0.0, BT + 1.05),
]
EPD_SKETCH = '''
# Check the SPI device and read the BUSY line of the 2.13 inch e-Paper HAT.
# Wiki table: DIN = MOSI (GPIO10), CLK = SCLK (GPIO11), CS = CE0 (GPIO8), DC = GPIO25, RST = GPIO17, BUSY = GPIO24.
# This sketch only reads the lines. It sends no panel commands, so the panel is not refreshed.
from pathlib import Path
from gpiozero import DigitalInputDevice

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
busy = DigitalInputDevice(24)
print("BUSY (GPIO24) level:", int(busy.value))
'''
EPD_DATA = dict(
    name="Waveshare 2.13 inch e-Paper HAT", category="module",
    summary="A pHAT-size driver board for a 2.13 inch black and white e-paper panel, on SPI0 with a reset, a data/command pin and a busy pin.",
    interfaces=["SPI"],
    specs=[["Driver board", "65 x 30.2 mm (wiki)"],
           ["Panel", "2.13 inch, 250 x 122 pixels (wiki)"],
           ["Panel outline", "59.2 x 29.2 x 1.05 mm (wiki)"],
           ["Operating voltage", "3.3 V (wiki table); the manual also says 3.3 V / 5 V"],
           ["Interface", "SPI (wiki)"]],
    gotchas=["Wire the pins as the wiki table says: DIN to MOSI, CLK to SCLK, CS to CE0, DC to GPIO25, RST to GPIO17, BUSY to GPIO24.",
             "Enable SPI with raspi-config first. The wiki checks /dev/spidev0.0 (or the ls /dev/spi* listing).",
             "The wiki warns that the screen is fragile: avoid dropping, bumping and pressing hard."],
    model_notes="The 65 x 30.2 mm board (exact, from the wiki) uses the pHAT outline and the uHAT hole layout. The pin table (VCC 3.3 V, DIN, CLK, CS, DC, RST, BUSY) is from the wiki's Raspberry Pi pinout table, with the Pi pin numbers converted to GPIO names. The panel is drawn with its outline from the wiki (59.2 x 29.2 x 1.05 mm), placed over the board. The table's 3.3 V and GND entries have no pin numbers; the pins chosen are one of each.",
    sources=[S("Waveshare wiki: 2.13 inch e-Paper HAT manual", WS + "2.13inch_e-Paper_HAT_Manual", "driver board 65 x 30.2 mm, panel 59.2 x 29.2 x 1.05 mm, 250 x 122, Raspberry Pi pin correspondence table (VCC 3.3V, GND, DIN MOSI, CLK SCLK, CS CE0, DC 25, RST 17, BUSY 24)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO8, GPIO10, GPIO11, GPIO17, GPIO24, GPIO25")],
    code=dict(title="Read the e-Paper BUSY line", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Waveshare Servo Driver HAT (pHAT size)
SERVO_PINS = [
    hp("GPIO2", 3, "io", "I2C1 SDA", "I2C1 data (GPIO2) to the PCA9685. The wiki says the board needs no other pins for control.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "I2C1 SCL", "I2C1 clock (GPIO3) to the PCA9685.", ["I2C1 SCL"]),
]
SERVO_BODY = [
    'kit.box("pca9685", 6.0, 6.0, 1.2, -14.0, -2.0, BT, P["ic"], 0.1)',
    '# 16 channels: 16 columns x 3 male pins (signal, 5 V, GND), black base',
    'kit.box("servo_headers_base", 40.64, 7.62, 2.5, 0.0, -10.0, BT, P["plastic"], 0.15)',
    'for _i in range(16):',
    '    for _j in range(3):',
    '        kit.box("servo_header_pin", 0.64, 0.64, 8.0, -19.05 + _i * 2.54, -10.0 + (_j - 1) * 2.54, BT + 0.5, P["gold"], 0.05)',
]
SERVO_PARTS = [
    (part("pca9685", "PCA9685 PWM driver", "A 16-channel, 12-bit PWM controller on I2C. Its address is 0x40 by default, and a second address 0x70 answers as ALLCALL (wiki)."), -14.0, -2.0, BT + 1.2),
    (part("servo_headers", "Servo header (16 channels)", "Sixteen channel headers, each with GND, 5 V and PWM pins for one servo. Power for the servos comes from the 5 V regulator (wiki)."), 0.0, -10.0, BT + 8.5),
]
SERVO_SKETCH = '''
# Scan I2C bus 1 for the PCA9685 on the Servo Driver HAT. The wiki says the default address is 0x40 and that
# the chip also answers as 0x70 (its ALLCALL address). Only addresses are checked; no PWM register is written.
from smbus2 import SMBus

with SMBus(1) as bus:
    for addr, name in ((0x40, "PCA9685 default address"), (0x70, "PCA9685 ALLCALL address")):
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent: {name}")
'''
SERVO_DATA = dict(
    name="Waveshare Servo Driver HAT", category="module",
    summary="A pHAT-size PCA9685 driver that gives 16 servo or PWM channels from two I2C pins.",
    interfaces=["I2C"],
    specs=[["Form factor", "65 x 30 mm (wiki)"],
           ["Driver", "PCA9685, 16 channels, 12-bit (wiki)"],
           ["Control", "I2C (wiki)"],
           ["I2C addresses", "0x40 default, 0x70 ALLCALL (wiki)"],
           ["Servo power", "5 V regulator, up to 3 A (wiki)"]],
    gotchas=["Power the servos from the board's 5 V regulator, which the wiki says can take a battery and gives up to 3 A.",
             "Enable I2C in raspi-config before the PCA9685 appears.",
             "Stacking several boards needs different addresses: solder the A0 to A4 resistors (wiki).",
             "The wiki says the board needs no other pins for control. Ground between the Pi and the servo supply still has to be shared."],
    model_notes="The 65 x 30 mm pHAT outline is the uHAT size (exact); the wiki gives 65 x 30 mm. The two I2C pins (GPIO2 and GPIO3) are the only header pins the wiki says the board uses; the wiki does not name a ground or power pin on the header, so none is wired. The PCA9685 and servo header are placed by eye.",
    sources=[S("Waveshare wiki: Servo Driver HAT", WS + "Servo_Driver_HAT", "65 x 30 mm, PCA9685, 16 channels, I2C only, default address 0x40 and 0x70 ALLCALL, 5 V regulator up to 3 A"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO2 (pin 3) and GPIO3 (pin 5)")],
    code=dict(title="Scan for the PCA9685 on I2C", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ Waveshare 1.44 inch LCD HAT and 1.3 inch OLED HAT (pHAT size)
KEYS_PINS = [
    hp("GPIO21", 40, "sig_out", "KEY1", "Push button KEY1 (GPIO21). The button pulls the pin to ground when pressed (the wiki's table lists it as KEY1; the wiring is a switch).", ["KEY1"]),
    hp("GPIO20", 38, "sig_out", "KEY2", "Push button KEY2 (GPIO20).", ["KEY2"]),
    hp("GPIO16", 36, "sig_out", "KEY3", "Push button KEY3 (GPIO16).", ["KEY3"]),
    hp("GPIO6", 31, "sig_out", "Joystick UP", "Joystick up (GPIO6).", ["joystick UP"]),
    hp("GPIO19", 35, "sig_out", "Joystick DOWN", "Joystick down (GPIO19).", ["joystick DOWN"]),
    hp("GPIO5", 29, "sig_out", "Joystick LEFT", "Joystick left (GPIO5).", ["joystick LEFT"]),
    hp("GPIO26", 37, "sig_out", "Joystick RIGHT", "Joystick right (GPIO26).", ["joystick RIGHT"]),
    hp("GPIO13", 33, "sig_out", "Joystick PRESS", "Joystick press (GPIO13).", ["joystick PRESS"]),
]
SPI_LCD_PINS = [
    hp("GPIO11", 23, "sig_in", "SCLK", "SPI clock from the Pi (GPIO11).", ["SPI0 SCLK"]),
    hp("GPIO10", 19, "sig_in", "MOSI", "SPI data from the Pi (GPIO10, MOSI).", ["SPI0 MOSI"]),
    hp("GPIO8", 24, "sig_in", "CS", "Chip select (GPIO8, CE0). Low selects the display.", ["SPI0 CE0"]),
]
LCD144_PINS = KEYS_PINS + SPI_LCD_PINS + [
    hp("GPIO25", 22, "sig_in", "DC", "Data/command select (GPIO25). Low for a command, high for data.", ["D/C"]),
    hp("GPIO27", 13, "sig_in", "RST", "Reset (GPIO27).", ["reset"]),
    hp("GPIO24", 18, "sig_in", "BL", "Backlight control (GPIO24). The wiki's table says BL; the model does not assume PWM.", ["backlight"]),
]
LCD144_BODY = [
    'kit.box("lcd_glass", 26.0, 26.0, 2.5, -14.0, 0.0, BT, kit.mat("lcd_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)',
    'kit.box("joystick", 9.0, 9.0, 5.0, 22.0, 2.0, BT, P["plastic"], 0.2)',
    'kit.box("keys", 12.0, 4.0, 3.0, 16.0, -10.0, BT, P["plastic"], 0.2)',
]
LCD144_PARTS = [
    (part("lcd", "1.44 inch LCD panel", "A 128 x 128 colour display on an ST7735S controller (wiki). Its size and place on the board are placed by eye."), -14.0, 0.0, BT + 2.5),
    (part("joystick", "Joystick", "Five switches: up, down, left, right and press."), 22.0, 2.0, BT + 5.0),
    (part("keys", "KEY1 to KEY3 buttons", "Three push buttons on the board."), 16.0, -10.0, BT + 3.0),
]
LCD144_SKETCH = '''
# Print a line for each key and joystick direction on the 1.44 inch LCD HAT.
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
LCD144_DATA = dict(
    name="Waveshare 1.44 inch LCD HAT", category="module",
    summary="A pHAT-size board with a 1.44 inch 128 x 128 colour LCD on SPI0, three keys and a five-way joystick.",
    interfaces=["SPI", "GPIO buttons"],
    specs=[["Form factor", "65 x 30.2 mm (wiki)"],
           ["Display", "1.44 inch, 128 x 128 pixels, ST7735S controller (wiki)"],
           ["Inputs", "KEY1 to KEY3 and a five-way joystick (wiki)"],
           ["Interface", "4-wire SPI, DC, RST and BL (wiki)"]],
    gotchas=["The display is SPI, so the header's SPI0 pins (GPIO10, GPIO11, GPIO8) must not be used for anything else.",
             "The keys and joystick use GPIO5, GPIO6, GPIO13, GPIO16, GPIO19, GPIO20, GPIO21 and GPIO26. Do not use those pins for other parts.",
             "The wiki's table has no power pin. Use the header's 3.3 V or 5 V as the board requires, and check the schematic first.",
             "The wiki's table has no ground pin either. Connect the Pi's ground to the board's ground before you power it."],
    model_notes="The 65 x 30.2 mm outline (wiki) uses the pHAT size and the uHAT hole layout. The pin table (keys, joystick, SPI0, DC, RST, BL) is the wiki's, with its BCM numbers converted to header pins. The power and ground pins are not in the wiki table, so none are modelled. The display, joystick and key bodies are placed by eye.",
    sources=[S("Waveshare wiki: 1.44 inch LCD HAT", WS + "1.44inch_LCD_HAT", "65 x 30.2 mm, ST7735S 128 x 128, pin table (KEY1 P21, KEY2 P20, KEY3 P16, joystick UP P6, DOWN P19, LEFT P5, RIGHT P26, PRESS P13, SCLK P11, MOSI P10, CS P8, DC P25, RST P27, BL P24)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO5, 6, 8, 10, 11, 13, 16, 19, 20, 21, 24, 25, 26, 27")],
    code=dict(title="Print key and joystick presses", fqbn="python", libraries=["gpiozero"]),
)

OLED_PINS = KEYS_PINS + [
    hp("GPIO11", 23, "sig_in", "SCLK", "SPI clock from the Pi (GPIO11). Used in the default SPI mode.", ["SPI0 SCLK"]),
    hp("GPIO10", 19, "sig_in", "MOSI", "SPI data from the Pi (GPIO10). Used in the default SPI mode.", ["SPI0 MOSI"]),
    hp("GPIO3", 5, "io", "SCL1", "I2C clock (GPIO3, SCL1). The wiki table lists it for the I2C option; the module's resistors select SPI or I2C.", ["I2C1 SCL"]),
    hp("GPIO2", 3, "io", "SDA1", "I2C data (GPIO2, SDA1). The wiki table lists it for the I2C option; the module's resistors select SPI or I2C.", ["I2C1 SDA"]),
    hp("GPIO24", 18, "sig_in", "DC", "Data/command select (GPIO24). In SPI mode the wiki ties it to this pin by default.", ["D/C"]),
    hp("GPIO8", 24, "sig_in", "CS", "Chip select (GPIO8, CE0). Low selects the display.", ["SPI0 CE0"]),
    hp("GPIO25", 22, "sig_in", "RST", "Reset (GPIO25).", ["reset"]),
]
OLED_BODY = [
    'kit.box("oled_glass", 30.0, 17.0, 2.0, -12.0, -1.0, BT, kit.mat("oled_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)',
    'kit.box("joystick", 9.0, 9.0, 5.0, 22.0, 2.0, BT, P["plastic"], 0.2)',
    'kit.box("keys", 12.0, 4.0, 3.0, 16.0, -10.0, BT, P["plastic"], 0.2)',
]
OLED_PARTS = [
    (part("oled", "1.3 inch OLED panel", "A 128 x 64 monochrome OLED on an SH1106 controller (wiki). Its size and place on the board are placed by eye."), -12.0, -1.0, BT + 2.0),
    (part("joystick", "Joystick", "Five switches: up, down, left, right and press."), 22.0, 2.0, BT + 5.0),
    (part("keys", "KEY1 to KEY3 buttons", "Three push buttons on the board."), 16.0, -10.0, BT + 3.0),
]
OLED_SKETCH = '''
# Read the three KEY buttons on the 1.3 inch OLED HAT and print each press.
# Wiki pins: KEY1 GPIO21, KEY2 GPIO20, KEY3 GPIO16. The wiki does not say how the buttons are wired; this sketch
# assumes each switch joins its pin to ground, which gpiozero's pull-up input expects. Check the schematic first.
from signal import pause
from gpiozero import Button
from pathlib import Path

print("SPI0 CE0 device:", "present" if Path("/dev/spidev0.0").exists() else "missing (enable SPI in raspi-config)")
NAMES = {21: "KEY1", 20: "KEY2", 16: "KEY3"}
buttons = []
for pin_no, name in NAMES.items():
    button = Button(pin_no)
    button.when_pressed = lambda n=name: print(n, "pressed")
    buttons.append(button)
print("Press a key. Ctrl+C to stop.")
pause()
'''
OLED_DATA = dict(
    name="Waveshare 1.3 inch OLED HAT", category="module",
    summary="A pHAT-size board with a 1.3 inch 128 x 64 monochrome OLED (SH1106) on SPI, three keys and a five-way joystick.",
    interfaces=["SPI", "I2C (option)", "GPIO buttons"],
    specs=[["Form factor", "65 x 30 mm (wiki)"],
           ["Display", "1.3 inch, 128 x 64 pixels, SH1106 (wiki)"],
           ["Interface", "SPI by default; I2C option set by the module's resistors (wiki)"],
           ["Inputs", "KEY1 to KEY3 and a five-way joystick (wiki)"]],
    gotchas=["The wiki lists SCL1 and SDA1 for the I2C option. Use SPI or I2C, not both: the module's resistors select one.",
             "The keys and joystick use GPIO5, GPIO6, GPIO13, GPIO16, GPIO19, GPIO20, GPIO21 and GPIO26. Keep those pins free.",
             "The wiki's table has no power or ground pin. Check the schematic before you power the board from the header.",
             "The screen is driven by the Pi's SPI0 pins (GPIO8, GPIO10, GPIO11) and needs its DC and RST lines (GPIO24, GPIO25)."],
    model_notes="The 65 x 30 mm outline (wiki) uses the pHAT size and the uHAT hole layout. The pin table is the wiki's (keys, joystick, SPI and I2C options, DC, CS and RST), with the BCM numbers converted to header pins. Power and ground are not in the wiki table, so none are modelled. The display, joystick and key bodies are placed by eye.",
    sources=[S("Waveshare wiki: 1.3 inch OLED HAT", WS + "1.3inch_OLED_HAT", "65 x 30 mm, SH1106 128 x 64, SPI and I2C options, pin table (keys P21, P20, P16; joystick P6, P19, P5, P26, P13; SCLK P11; MOSI P10; SCL1 P3; SDA1 P2; DC P24; CS P8; RST P25)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers for GPIO2, 3, 8, 10, 11, 16, 20, 21, 24, 25")],
    code=dict(title="Read the OLED HAT keys", fqbn="python", libraries=["gpiozero"]),
)


# ------------------------------------------------------------------ Pimoroni Enviro + Air Quality (pHAT size)
ENVIRO_PINS = [
    hp("3V3", 1, "power", "PI_3V3", "3.3 V from the Pi (PI_3V3 on the schematic). It feeds the pull-up resistors on the LCD reset and the gas heater switch (schematic).", accepts=[3.3, 3.3]),
    hp("5V", 2, "power", "PI_5V", "5 V from the Pi (PI_5V). It feeds the 3.3 V regulator for the sensors, and the particulate sensor (the schematic says under 100 mA at 5 V).", accepts=[5.0, 5.0]),
    gnd("GND_6", 6),
    hp("GPIO2", 3, "io", "SDA", "I2C data (GPIO2) for the BME280 (address 0x76), the LTR-559 and the ADS1015 (address 0x49), per the schematic.", ["I2C1 SDA"]),
    hp("GPIO3", 5, "io", "SCL", "I2C clock (GPIO3), the same bus as SDA.", ["I2C1 SCL"]),
    hp("GPIO27", 13, "sig_in", "PMS_RESET", "Reset for the PMS5003 particulate sensor (GPIO27), per the schematic and the pinout.xyz cross-check.", ["PMS5003 reset"]),
    hp("GPIO22", 15, "sig_in", "PMS_EN", "Enable for the PMS5003 particulate sensor (GPIO22).", ["PMS5003 enable"]),
    hp("GPIO14", 8, "sig_in", "TX", "UART transmit from the Pi (GPIO14, TX), passed to the PMS5003 sensor's receive pin.", ["UART TX"]),
    hp("GPIO15", 10, "sig_out", "RX", "UART receive to the Pi (GPIO15, RX), from the PMS5003 sensor's transmit pin.", ["UART RX"]),
    hp("GPIO10", 19, "sig_in", "MOSI", "SPI data from the Pi to the 0.96 inch LCD (GPIO10, MOSI).", ["SPI0 MOSI"]),
    hp("GPIO9", 21, "sig_in", "LCD_DC", "LCD data/command select (GPIO9). The schematic labels it LCD_DC and pinout.xyz as the LCD D/C pin.", ["LCD D/C"]),
    hp("GPIO11", 23, "sig_in", "SCLK", "SPI clock to the LCD (GPIO11, SCLK).", ["SPI0 SCLK"]),
    hp("GPIO8", 24, "sig_in", "LCD_CS", "Chip select for the LCD (GPIO8, CE0). The schematic labels it LCD_CS.", ["SPI0 CE0"]),
    hp("GPIO12", 32, "sig_in", "LCD_BL_EN", "LCD backlight enable (GPIO12). It switches the backlight transistor through a gate resistor.", ["backlight"]),
    hp("GPIO23", 16, "sig_out", "ADC_ALERT", "ADS1015 alert/ready line (GPIO23), per the schematic net name.", ["ADC alert"]),
    hp("GPIO24", 18, "sig_in", "HEATERS_EN", "Gas sensor heater enable (GPIO24). The MICS-6814 heaters turn on through a transistor.", ["heater enable"]),
    hp("GPIO18", 12, "sig_in", "MIC_BCLK", "I2S bit clock from the Pi to the microphone (GPIO18).", ["I2S BCLK"]),
    hp("GPIO19", 35, "sig_in", "MIC_LRCLK", "I2S word clock from the Pi to the microphone (GPIO19).", ["I2S LRCLK"]),
    hp("GPIO20", 38, "sig_out", "MIC_DATA", "I2S data from the microphone to the Pi (GPIO20).", ["I2S DIN"]),
]
ENVIRO_BODY = [
    'kit.box("bme280", 3.0, 3.0, 1.0, -25.0, -4.0, BT, P["ic"], 0.1)',
    'kit.box("ltr559", 2.0, 2.0, 1.0, -25.0, -10.0, BT, P["ic"], 0.1)',
    'kit.box("ads1015", 3.0, 3.0, 1.0, -16.0, -6.0, BT, P["ic"], 0.1)',
    'kit.box("mics6814", 10.0, 10.0, 6.0, 4.0, -5.0, BT, P["steel"], 0.2)',
    'kit.box("lcd", 22.0, 14.0, 2.5, 20.0, -4.0, BT, kit.mat("lcd_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)',
    'kit.box("mic", 4.0, 4.0, 1.2, -6.0, 6.0, BT, P["ic"], 0.1)',
    'kit.box("pms_connector", 8.0, 4.0, 6.0, 6.0, -13.0, BT, P["plastic"], 0.2)',
]
ENVIRO_PARTS = [
    (part("bme280", "BME280 temperature, humidity and pressure", "Environment sensor on I2C at address 0x76 (schematic)."), -25.0, -4.0, BT + 1.0),
    (part("ltr559", "LTR-559 light and proximity", "Ambient light and proximity sensor on the same I2C bus (schematic). Its address is not given in the schematic, so it is not stated."), -25.0, -10.0, BT + 1.0),
    (part("ads1015", "ADS1015 analog to digital converter", "ADC on I2C at address 0x49 (schematic). It reads the gas sensor's analog outputs (AIN0 to AIN3)."), -16.0, -6.0, BT + 1.0),
    (part("mics6814", "MICS-6814 gas sensor", "Analog NO2, CO and NH3 sensor. Its heaters are switched by HEATERS_EN (GPIO24). Placed by eye."), 4.0, -5.0, BT + 6.0),
    (part("lcd", "0.96 inch colour LCD", "A 160 x 80 colour display on SPI (pinout.xyz, schematic). Its reset line is not matched to a header pin in the schematic text read, so no reset pin is wired."), 20.0, -4.0, BT + 2.5),
    (part("mic", "I2S MEMS microphone", "A digital I2S microphone (schematic). It uses the clock and word select from the Pi and sends data back on GPIO20."), -6.0, 6.0, BT + 1.2),
    (part("pms_connector", "PMS5003 connector", "Cable connector for the PMS5003 particulate matter sensor (schematic J3). The sensor itself is not modelled."), 6.0, -13.0, BT + 6.0),
]
ENVIRO_SKETCH = '''
# Scan I2C bus 1 on the Enviro + Air Quality board and report the two addresses the schematic names:
# 0x76 for the BME280 and 0x49 for the ADS1015. The LTR-559 address is not given in the schematic, so it is not checked.
# Only addresses are read. No sensor register is changed.
from smbus2 import SMBus

EXPECTED = {0x76: "BME280 temperature, humidity and pressure", 0x49: "ADS1015 ADC (gas sensor channels)"}

with SMBus(1) as bus:
    for addr, name in EXPECTED.items():
        try:
            bus.read_byte(addr)
            print(f"0x{addr:02X} answers: {name}")
        except OSError:
            print(f"0x{addr:02X} silent:  {name}")
'''
ENVIRO_DATA = dict(
    name="Pimoroni Enviro + Air Quality", summary="A pHAT-size environment board with a BME280, a light and proximity sensor, a gas sensor, a microphone, a 0.96 inch LCD and a connector for a PMS5003 particulate sensor.",
    interfaces=["I2C", "SPI", "UART", "I2S"],
    specs=[["Form factor", "65 x 30 x 8.5 mm (Pimoroni product page)"],
           ["Sensors", "BME280, LTR-559, MICS-6814 gas sensor through ADS1015, I2S microphone (schematic)"],
           ["Display", "0.96 inch colour LCD, 160 x 80 pixels (pinout.xyz, schematic)"],
           ["I2C addresses", "0x76 BME280, 0x49 ADS1015 (schematic)"],
           ["Particulate connector", "PMS5003 cable, UART on GPIO14 and GPIO15 (pinout.xyz, schematic)"]],
    gotchas=["The board has two supply rails. The sensors run from a 3.3 V regulator fed by the 5 V pin, so the sensor 3.3 V is not the Pi's own 3.3 V pin.",
             "Each MICS-6814 heater target is 26 to 32 mA (the schematic's resistor notes). HEATERS_EN (GPIO24) switches them through a transistor; do not drive a heater from the pin.",
             "The PMS5003 connector shares GPIO14 and GPIO15 with the Pi's UART. Nothing else should use those two pins.",
             "The LCD reset line is not matched to a header pin in the schematic text we read, so the model does not wire it. Check the schematic before you rely on the LCD."],
    model_notes="Outline 65 x 30 x 8.5 mm from the Pimoroni product page; the hole layout is the uHAT (pHAT) size, which is the standard pHAT layout. Pin names and BCM pins come from the Enviro + Air Quality schematic PIM458 (net labels on the Pi connector J4); pinout.xyz was used as a cross-check for GPIO14, GPIO15, GPIO22, GPIO27 and the LCD pins. The LCD reset pin is not identified and is left out. The sensor and display bodies are simplified boxes placed by eye. The heaters are not modelled as a part. Power and ground come from the schematic's PI_3V3, PI_5V and GND nets.",
    sources=[S("Pimoroni product page: Enviro and Enviro + Air Quality", ENVIRO_PAGE, "65 x 30 x 8.5 mm, Enviro + Air Quality features (MICS6814 gas sensor, PMS5003 connector)"),
             S("Pimoroni schematic: Enviro + Air Quality (PIM458)", ENVIRO_SCH, "Pi connector J4 net labels (PI_3V3, PI_5V, SDA, SCL, PMS_RESET, PMS_EN, MOSI, LCD_DC, SCLK, LCD_CS, LCD_BL_EN, ADC_ALERT, HEATERS_EN, MIC_BCLK, MIC_LRCLK, MIC_DATA, TX, RX), ADS1015 0x49, BME280 0x76, 0.96 inch LCD"),
             S("pinout.xyz: Enviro Plus (cross-check only, CC BY-SA)", PINOUT_XYZ, "cross-check of GPIO14 and GPIO15 (PMS5003), GPIO22 and GPIO27 (PMS enable and reset), GPIO9 (LCD D/C), GPIO12 (backlight), GPIO8 (CE0)"),
             S("Raspberry Pi uHAT mechanical specification (pHAT size)", UHAT_MECH, "65 x 30 mm outline and hole layout"),
             S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of the Pi GPIO pins used")],
    code=dict(title="Scan for the BME280 and ADS1015", fqbn="python", libraries=["smbus2"]),
)


# ------------------------------------------------------------------ emit everything
def emit_all():
    make("rpi-sense-hat", "Raspberry Pi Sense HAT.", dict(HAT, colour=OFFICIAL_COLOUR), SENSE_DATA,
         SENSE_PINS, SENSE_PARTS, SENSE_BODY, "i2c_scan", SENSE_SKETCH)
    make("rpi-build-hat", "Raspberry Pi Build HAT.", dict(HAT, colour=OFFICIAL_COLOUR), BUILD_DATA,
         BUILD_PINS, BUILD_PARTS, BUILD_BODY, "run_motor", BUILD_SKETCH)
    make("waveshare-2ch-can-hat", "Waveshare 2-CH CAN HAT.", HAT, CAN_DATA,
         CAN_PINS, CAN_PARTS, CAN_BODY, "can_state", CAN_SKETCH)
    make("waveshare-2ch-rs485-hat", "Waveshare 2-CH RS485 HAT.", HAT, RS485_DATA,
         RS485_PINS, RS485_PARTS, RS485_BODY, "spi_irq", RS485_SKETCH)
    make("waveshare-2ch-rs232-hat", "Waveshare 2-CH RS232 HAT.", HAT, RS232_DATA,
         RS232_PINS, RS232_PARTS, RS232_BODY, "spi_irq_rs232", RS232_SKETCH)
    make("waveshare-rs485-can-hat", "Waveshare RS485/CAN HAT.", PHAT, RSCAN_DATA,
         RSCAN_PINS, RSCAN_PARTS, RSCAN_BODY, "can_spi_check", RSCAN_SKETCH)
    make("waveshare-2-13-epaper-hat", "Waveshare 2.13 inch e-Paper HAT.", PHAT, EPD_DATA,
         EPD_PINS, EPD_PARTS, EPD_BODY, "epd_busy", EPD_SKETCH)
    make("waveshare-servo-driver-hat", "Waveshare Servo Driver HAT.", PHAT | dict(socket_holes=True), SERVO_DATA,
         SERVO_PINS, SERVO_PARTS, SERVO_BODY, "pca9685_scan", SERVO_SKETCH)
    make("waveshare-1-44-lcd-hat", "Waveshare 1.44 inch LCD HAT.", PHAT, LCD144_DATA,
         LCD144_PINS, LCD144_PARTS, LCD144_BODY, "keys_joystick", LCD144_SKETCH)
    make("waveshare-1-3-oled-hat", "Waveshare 1.3 inch OLED HAT.", PHAT, OLED_DATA,
         OLED_PINS, OLED_PARTS, OLED_BODY, "keys_oled", OLED_SKETCH)
    make("pimoroni-enviro-plus-hat", "Pimoroni Enviro + Air Quality.", PHAT, ENVIRO_DATA,
         ENVIRO_PINS, ENVIRO_PARTS, ENVIRO_BODY, "i2c_scan", ENVIRO_SKETCH)


if __name__ == "__main__":
    emit_all()
    print("wrote 11 HAT components")
