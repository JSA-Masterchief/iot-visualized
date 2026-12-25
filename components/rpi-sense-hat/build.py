"""Raspberry Pi Sense HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 56.5 mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under
the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 56.5, BT, (0.02, 0.3, 0.1), [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
kit.box("led_matrix", 20.0, 20.0, 2.0, -6.0, 6.0, BT, kit.mat("led_matrix_black", (0.02, 0.02, 0.025), 0, .3), 0.0)
kit.box("joystick", 10.0, 10.0, 5.0, 22.0, -10.0, BT, P["plastic"], 0.2)
kit.box("imu_lsm9ds1", 4.0, 4.0, 1.2, -22.0, -4.0, BT, P["ic"], 0.1)
kit.box("pressure_lps25h", 2.5, 2.5, 1.0, -22.0, -14.0, BT, P["ic"], 0.1)
kit.pin_anchor("GPIO2", -21.59, 22.98, -4.25)
kit.pin_anchor("GPIO3", -19.05, 22.98, -4.25)
kit.pin_anchor("GPIO23", -6.35, 25.52, -4.25)
kit.part_anchor("led_matrix", -6.0, 6.0, 3.6)
kit.part_anchor("joystick", 22.0, -10.0, 6.6)
kit.part_anchor("imu", -22.0, -4.0, 2.8)
kit.part_anchor("pressure", -22.0, -14.0, 2.6)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
