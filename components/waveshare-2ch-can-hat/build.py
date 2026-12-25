"""Waveshare 2-CH CAN HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 56.5 mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under
the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 56.5, BT, (0.03, 0.14, 0.42), [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
kit.box("mcp2515_0", 6.0, 6.0, 1.2, -14.0, 8.0, BT, P["ic"], 0.1)
kit.box("mcp2515_1", 6.0, 6.0, 1.2, -2.0, 8.0, BT, P["ic"], 0.1)
kit.box("can_terminal_0", 10.0, 8.0, 9.0, 24.0, -6.0, BT, P["plastic"], 0.2)
kit.box("can_terminal_1", 10.0, 8.0, 9.0, 24.0, -18.0, BT, P["plastic"], 0.2)
kit.pin_anchor("5V", -24.13, 25.52, -4.25)
kit.pin_anchor("GND_6", -19.05, 25.52, -4.25)
kit.pin_anchor("GPIO9", 1.27, 22.98, -4.25)
kit.pin_anchor("GPIO10", -1.27, 22.98, -4.25)
kit.pin_anchor("GPIO11", 3.81, 22.98, -4.25)
kit.pin_anchor("GPIO8", 3.81, 25.52, -4.25)
kit.pin_anchor("GPIO7", 6.35, 25.52, -4.25)
kit.pin_anchor("GPIO23", -6.35, 25.52, -4.25)
kit.pin_anchor("GPIO25", 1.27, 25.52, -4.25)
kit.part_anchor("mcp2515_0", -14.0, 8.0, 2.8)
kit.part_anchor("mcp2515_1", -2.0, 8.0, 2.8)
kit.part_anchor("can_terminal_0", 24.0, -6.0, 10.6)
kit.part_anchor("can_terminal_1", 24.0, -18.0, 10.6)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
