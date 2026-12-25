"""Waveshare 2.13 inch e-Paper HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 30.0 mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under
the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 30.0, BT, (0.03, 0.14, 0.42), [(-29.0, -11.5), (29.0, -11.5), (-29.0, 11.5), (29.0, 11.5)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 11.5, -8.5, P["plastic"], 0.2)
kit.box("epaper_panel", 59.2, 29.2, 1.05, 0.0, 0.0, BT, kit.mat("epaper_white", (0.85, 0.85, 0.8), 0, .3), 0.0)
kit.pin_anchor("3V3", -3.81, 10.23, -4.25)
kit.pin_anchor("GND_20", -1.27, 12.77, -4.25)
kit.pin_anchor("GPIO10", -1.27, 10.23, -4.25)
kit.pin_anchor("GPIO11", 3.81, 10.23, -4.25)
kit.pin_anchor("GPIO8", 3.81, 12.77, -4.25)
kit.pin_anchor("GPIO25", 1.27, 12.77, -4.25)
kit.pin_anchor("GPIO17", -11.43, 10.23, -4.25)
kit.pin_anchor("GPIO24", -3.81, 12.77, -4.25)
kit.part_anchor("panel", 0.0, 0.0, 2.65)
kit.part_anchor("socket", 0.0, 11.5, -4.25)
kit.export()
