"""Waveshare Servo Driver HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 30.0 mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under
the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 30.0, BT, (0.03, 0.14, 0.42), [(-29.0, -11.5), (29.0, -11.5), (-29.0, 11.5), (29.0, 11.5)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 11.5, -8.5, P["plastic"], 0.2)
# the socket is soldered through the board: its 40 pads show on top
for _c in range(20):
    for _r in (-1.27, 1.27):
        kit.box("socket_mouth", 1.5, 1.5, 0.06, -24.13 + _c * 2.54, 11.5 + _r, -8.56, P["ic"])
        kit.box("socket_contact", 0.9, 0.9, 0.1, -24.13 + _c * 2.54, 11.5 + _r, -8.6, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -24.13, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -24.13, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -21.59, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -21.59, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -19.05, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -19.05, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -16.51, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -16.51, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -13.97, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -13.97, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -11.43, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -11.43, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -8.89, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -8.89, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -6.35, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -6.35, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -3.81, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -3.81, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -1.27, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, -1.27, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 1.27, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 1.27, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 3.81, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 3.81, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 6.35, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 6.35, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 8.89, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 8.89, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 11.43, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 11.43, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 13.97, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 13.97, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 16.51, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 16.51, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 19.05, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 19.05, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 21.59, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 21.59, 12.77, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 24.13, 10.23, BT, P["gold"])
kit.box("pad", 1.7, 1.7, 0.06, 24.13, 12.77, BT, P["gold"])
kit.box("pca9685", 6.0, 6.0, 1.2, -14.0, -2.0, BT, P["ic"], 0.1)
# 16 channels: 16 columns x 3 male pins (signal, 5 V, GND), black base
kit.box("servo_headers_base", 40.64, 7.62, 2.5, 0.0, -10.0, BT, P["plastic"], 0.15)
for _i in range(16):
    for _j in range(3):
        kit.box("servo_header_pin", 0.64, 0.64, 8.0, -19.05 + _i * 2.54, -10.0 + (_j - 1) * 2.54, BT + 0.5, P["gold"], 0.05)
kit.pin_anchor("GPIO2", -21.59, 10.23, BT + 1.2)
kit.pin_anchor("GPIO3", -19.05, 10.23, BT + 1.2)
kit.part_anchor("pca9685", -14.0, -2.0, 2.8)
kit.part_anchor("servo_headers", 0.0, -10.0, 10.1)
kit.part_anchor("socket", 0.0, 11.5, -4.25)
# W9 review applied
kit.export()
