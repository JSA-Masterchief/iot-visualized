"""Waveshare 2.7 inch e-Paper HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 85.0 x 56.0 mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,
2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(85.0, 56.0, BT, (0.03, 0.14, 0.42), [], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
kit.box("driver_chip", 6.0, 6.0, 1.2, -30.0, -8.0, BT, P["ic"], 0.1)
kit.box("panel_connector", 12.0, 3.0, 3.0, 26.0, -20.0, BT, P["plastic"], 0.2)
kit.pin_anchor("3V3", -24.13, 22.98, -4.25)
kit.pin_anchor("GND_6", -19.05, 25.52, -4.25)
kit.pin_anchor("GPIO10", -1.27, 22.98, -4.25)
kit.pin_anchor("GPIO11", 3.81, 22.98, -4.25)
kit.pin_anchor("GPIO8", 3.81, 25.52, -4.25)
kit.pin_anchor("GPIO25", 1.27, 25.52, -4.25)
kit.pin_anchor("GPIO17", -11.43, 22.98, -4.25)
kit.pin_anchor("GPIO24", -3.81, 25.52, -4.25)
kit.part_anchor("driver_chip", -30.0, -8.0, 2.8)
kit.part_anchor("panel_connector", 26.0, -20.0, 4.6)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
