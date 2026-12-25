"""Waveshare RS485/CAN HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 30.0 mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under
the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 30.0, BT, (0.03, 0.14, 0.42), [(-29.0, -11.5), (29.0, -11.5), (-29.0, 11.5), (29.0, 11.5)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 11.5, -8.5, P["plastic"], 0.2)
kit.box("mcp2515", 6.0, 6.0, 1.2, -20.0, -2.0, BT, P["ic"], 0.1)
kit.box("sn65hvd230", 4.0, 4.0, 1.5, -8.0, -2.0, BT, P["ic"], 0.1)
kit.box("sp3485", 4.0, 4.0, 1.5, 4.0, -2.0, BT, P["ic"], 0.1)
kit.box("can_terminal", 9.0, 6.0, 8.0, 22.0, -6.0, BT, P["plastic"], 0.2)
kit.box("rs485_terminal", 9.0, 6.0, 8.0, 22.0, 3.0, BT, P["plastic"], 0.2)
kit.pin_anchor("3V3", -24.13, 10.23, -4.25)
kit.pin_anchor("GND_6", -19.05, 12.77, -4.25)
kit.pin_anchor("GPIO11", 3.81, 10.23, -4.25)
kit.pin_anchor("GPIO10", -1.27, 10.23, -4.25)
kit.pin_anchor("GPIO9", 1.27, 10.23, -4.25)
kit.pin_anchor("GPIO8", 3.81, 12.77, -4.25)
kit.pin_anchor("GPIO25", 1.27, 12.77, -4.25)
kit.pin_anchor("GPIO14", -16.51, 12.77, -4.25)
kit.pin_anchor("GPIO15", -13.97, 12.77, -4.25)
kit.pin_anchor("GPIO4", -16.51, 10.23, -4.25)
kit.part_anchor("mcp2515", -20.0, -2.0, 2.8)
kit.part_anchor("sn65hvd230", -8.0, -2.0, 3.1)
kit.part_anchor("sp3485", 4.0, -2.0, 3.1)
kit.part_anchor("can_terminal", 22.0, -6.0, 9.6)
kit.part_anchor("rs485_terminal", 22.0, 3.0, 9.6)
kit.part_anchor("socket", 0.0, 11.5, -4.25)
kit.export()
