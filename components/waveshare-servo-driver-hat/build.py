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
kit.box("pca9685", 6.0, 6.0, 1.2, -14.0, -2.0, BT, P["ic"], 0.1)
kit.box("servo_headers", 40.6, 2.54, 8.0, 0.0, -9.0, BT, P["plastic"], 0.2)
kit.pin_anchor("GPIO2", -21.59, 10.23, -4.25)
kit.pin_anchor("GPIO3", -19.05, 10.23, -4.25)
kit.part_anchor("pca9685", -14.0, -2.0, 2.8)
kit.part_anchor("servo_headers", 0.0, -9.0, 9.6)
kit.part_anchor("socket", 0.0, 11.5, -4.25)
kit.export()
