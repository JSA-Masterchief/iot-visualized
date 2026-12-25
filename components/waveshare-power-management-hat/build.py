"""Waveshare Power Management HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 56.5 mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,
2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 56.5, BT, (0.03, 0.14, 0.42), [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
kit.box("atmega328p", 8.0, 8.0, 1.5, -16.0, -4.0, BT, P["ic"], 0.1)
kit.box("ph20_connector", 8.0, 6.0, 6.0, 20.0, -14.0, BT, P["plastic"], 0.2)
kit.box("usb_connector", 10.0, 6.0, 6.0, -26.0, -22.0, BT, P["plastic"], 0.2)
kit.pin_anchor("GPIO20", 21.59, 25.52, -4.25)
kit.pin_anchor("GPIO21", 24.13, 25.52, -4.25)
kit.part_anchor("atmega328p", -16.0, -4.0, 3.1)
kit.part_anchor("ph20_connector", 20.0, -14.0, 7.6)
kit.part_anchor("usb_connector", -26.0, -22.0, 7.6)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
