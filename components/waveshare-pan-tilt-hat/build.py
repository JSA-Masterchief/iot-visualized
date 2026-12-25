"""Waveshare Pan-Tilt HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 56.6 mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,
2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 56.6, BT, (0.03, 0.14, 0.42), [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
kit.box("pca9685", 6.0, 6.0, 1.2, -14.0, -2.0, BT, P["ic"], 0.1)
kit.box("tsl2581", 3.0, 3.0, 1.0, 8.0, -2.0, BT, P["ic"], 0.1)
kit.box("servo_headers", 40.6, 2.54, 8.0, 0.0, -18.0, BT, P["plastic"], 0.2)
kit.pin_anchor("GPIO2", -21.59, 22.98, -4.25)
kit.pin_anchor("GPIO3", -19.05, 22.98, -4.25)
kit.part_anchor("pca9685", -14.0, -2.0, 2.8)
kit.part_anchor("tsl2581", 8.0, -2.0, 2.6)
kit.part_anchor("servo_headers", 0.0, -18.0, 9.6)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
