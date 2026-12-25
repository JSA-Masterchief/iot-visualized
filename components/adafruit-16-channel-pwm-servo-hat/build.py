"""Adafruit 16-Channel PWM Servo HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 56.0 mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,
2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 56.0, BT, (0.03, 0.14, 0.42), [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
# the socket is soldered through the board: its 40 pads show on top
for _c in range(20):
    for _r in (-1.27, 1.27):
        kit.box("socket_mouth", 1.5, 1.5, 0.06, -24.13 + _c * 2.54, 24.25 + _r, -8.56, P["ic"])
        kit.box("socket_contact", 0.9, 0.9, 0.1, -24.13 + _c * 2.54, 24.25 + _r, -8.6, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -24.13, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -24.13, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -21.59, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -21.59, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -19.05, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -19.05, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -16.51, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -16.51, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -13.97, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -13.97, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -11.43, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -11.43, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -8.89, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -8.89, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -6.35, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -6.35, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -3.81, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -3.81, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -1.27, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -1.27, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 1.27, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 1.27, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 3.81, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 3.81, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 6.35, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 6.35, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 8.89, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 8.89, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 11.43, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 11.43, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 13.97, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 13.97, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 16.51, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 16.51, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 19.05, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 19.05, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 21.59, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 21.59, 25.52, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 24.13, 22.98, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 24.13, 25.52, BT, P["gold"])
def servo_block(name, cols, x, y):
    """cols x 3 male header pins (0.1 in) on a black base, centred on (x, y)."""
    w = cols * 2.54
    kit.box(name + "_base", w, 7.62, 2.5, x, y, BT, P["plastic"], 0.15)
    for i in range(cols):
        for j in range(3):
            kit.box(name + "_pin", 0.64, 0.64, 8.0, x - w / 2 + 1.27 + i * 2.54, y + (j - 1) * 2.54, BT + 0.5, P["gold"], 0.05)
BLUE_TB = kit.mat("terminal_blue", (0.02, 0.12, 0.5), 0, .45)
def tblock(name, n, x, y, pitch=5.08, depth=8.0, h=9.0):
    """A screw terminal block: n ways, wire openings on the -y face, a screw head with a slot on top of each way."""
    w = n * pitch
    kit.box(name, w, depth, h, x, y, BT, BLUE_TB, 0.2)
    for i in range(n):
        cx = x - w / 2 + pitch * (i + 0.5)
        kit.cyl(name + "_screw", 1.8, 0.5, cx, y + 1.0, BT + h, P["steel"], 24)
        kit.box(name + "_slot", 2.6, 0.45, 0.2, cx, y + 1.0, BT + h + 0.5, P["ic"])
        kit.box(name + "_wire", 3.4, 0.3, 3.6, cx, y - depth / 2 - 0.05, BT + 2.4, P["ic"])
kit.box("pwm_chip", 6.0, 6.0, 1.2, -16.0, 4.0, BT, P["ic"], 0.1)
for _k in range(4):
    servo_block("servo_headers", 4, -26.0 + _k * 13.0, -12.0)
tblock("power_terminal", 2, 24.0, -21.0)
kit.pin_anchor("GPIO2", -21.59, 22.98, BT + 1.2)
kit.pin_anchor("GPIO3", -19.05, 22.98, BT + 1.2)
kit.part_anchor("pwm_chip", -16.0, 4.0, 2.8)
kit.part_anchor("servo_headers", -7.0, -12.0, 10.1)
kit.part_anchor("power_terminal", 24.0, -21.0, 10.6)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
