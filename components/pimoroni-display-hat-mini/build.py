"""Pimoroni Display HAT Mini. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.5 x 35.0 mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,
2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.5, 35.0, BT, (0.03, 0.14, 0.42), [], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 11.5, -8.5, P["plastic"], 0.2)
kit.box("lcd_glass", 40.0, 30.0, 2.5, -6.0, -6.0, BT, kit.mat("lcd_glass_dark", (0.01, 0.01, 0.02), 0, .2), 0.0)
kit.box("buttons", 14.0, 10.0, 3.0, 22.0, -12.0, BT, P["plastic"], 0.2)
kit.box("rgb_led", 3.0, 3.0, 1.5, 26.0, 6.0, BT, P["ic"], 0.1)
kit.pin_anchor("GPIO5", 11.43, 10.23, -4.25)
kit.pin_anchor("GPIO6", 13.97, 10.23, -4.25)
kit.pin_anchor("GPIO16", 19.05, 12.77, -4.25)
kit.pin_anchor("GPIO24", -3.81, 12.77, -4.25)
kit.pin_anchor("GPIO17", -11.43, 10.23, -4.25)
kit.pin_anchor("GPIO27", -8.89, 10.23, -4.25)
kit.pin_anchor("GPIO22", -6.35, 10.23, -4.25)
kit.pin_anchor("GPIO13", 16.51, 10.23, -4.25)
kit.pin_anchor("GPIO9", 1.27, 10.23, -4.25)
kit.pin_anchor("GPIO7", 6.35, 12.77, -4.25)
kit.part_anchor("lcd", -6.0, -6.0, 4.1)
kit.part_anchor("buttons", 22.0, -12.0, 4.6)
kit.part_anchor("rgb_led", 26.0, 6.0, 3.1)
kit.part_anchor("socket", 0.0, 11.5, -4.25)
kit.export()
