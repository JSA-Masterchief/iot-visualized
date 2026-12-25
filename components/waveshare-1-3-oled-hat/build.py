"""Waveshare 1.3 inch OLED HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 30.0 mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under
the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 30.0, BT, (0.03, 0.14, 0.42), [(-29.0, -11.5), (29.0, -11.5), (-29.0, 11.5), (29.0, 11.5)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 11.5, -8.5, P["plastic"], 0.2)
kit.box("oled_glass", 30.0, 17.0, 2.0, -12.0, -1.0, BT, kit.mat("oled_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)
kit.box("joystick", 9.0, 9.0, 5.0, 22.0, 2.0, BT, P["plastic"], 0.2)
kit.box("keys", 12.0, 4.0, 3.0, 16.0, -10.0, BT, P["plastic"], 0.2)
kit.pin_anchor("GPIO21", 24.13, 12.77, -4.25)
kit.pin_anchor("GPIO20", 21.59, 12.77, -4.25)
kit.pin_anchor("GPIO16", 19.05, 12.77, -4.25)
kit.pin_anchor("GPIO6", 13.97, 10.23, -4.25)
kit.pin_anchor("GPIO19", 19.05, 10.23, -4.25)
kit.pin_anchor("GPIO5", 11.43, 10.23, -4.25)
kit.pin_anchor("GPIO26", 21.59, 10.23, -4.25)
kit.pin_anchor("GPIO13", 16.51, 10.23, -4.25)
kit.pin_anchor("GPIO11", 3.81, 10.23, -4.25)
kit.pin_anchor("GPIO10", -1.27, 10.23, -4.25)
kit.pin_anchor("GPIO3", -19.05, 10.23, -4.25)
kit.pin_anchor("GPIO2", -21.59, 10.23, -4.25)
kit.pin_anchor("GPIO24", -3.81, 12.77, -4.25)
kit.pin_anchor("GPIO8", 3.81, 12.77, -4.25)
kit.pin_anchor("GPIO25", 1.27, 12.77, -4.25)
kit.part_anchor("oled", -12.0, -1.0, 3.6)
kit.part_anchor("joystick", 22.0, 2.0, 6.6)
kit.part_anchor("keys", 16.0, -10.0, 4.6)
kit.part_anchor("socket", 0.0, 11.5, -4.25)
kit.export()
