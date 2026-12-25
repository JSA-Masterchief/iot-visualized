"""Waveshare Stepper Motor HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 56.0 mm. The Pi header (2 x 20 socket) is centred under the header position, pin 1 top left,
2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 56.0, BT, (0.03, 0.14, 0.42), [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
kit.box("driver_1", 8.0, 8.0, 1.5, -18.0, -2.0, BT, P["ic"], 0.1)
kit.box("driver_2", 8.0, 8.0, 1.5, 2.0, -2.0, BT, P["ic"], 0.1)
kit.box("dip_switch", 10.0, 4.0, 3.0, 22.0, -10.0, BT, P["plastic"], 0.2)
kit.box("motor_terminal", 14.0, 6.0, 8.0, 22.0, 6.0, BT, P["plastic"], 0.2)
kit.pin_anchor("A1A2B1B2_DIR", 16.51, 22.98, -4.25)
kit.pin_anchor("A1A2B1B2_STEP", 19.05, 22.98, -4.25)
kit.pin_anchor("A1A2B1B2_ENABLE", 13.97, 25.52, -4.25)
kit.pin_anchor("A1A2B1B2_MODE_1", 19.05, 25.52, -4.25)
kit.pin_anchor("A1A2B1B2_MODE_2", -11.43, 22.98, -4.25)
kit.pin_anchor("A1A2B1B2_MODE_3", 21.59, 25.52, -4.25)
kit.pin_anchor("A3A4B3B4_DIR", -3.81, 25.52, -4.25)
kit.pin_anchor("A3A4B3B4_STEP", -11.43, 25.52, -4.25)
kit.pin_anchor("A3A4B3B4_ENABLE", -16.51, 22.98, -4.25)
kit.pin_anchor("A3A4B3B4_MODE_1", 24.13, 25.52, -4.25)
kit.pin_anchor("A3A4B3B4_MODE_2", -6.35, 22.98, -4.25)
kit.pin_anchor("A3A4B3B4_MODE_3", -8.89, 22.98, -4.25)
kit.part_anchor("driver_1", -18.0, -2.0, 3.1)
kit.part_anchor("driver_2", 2.0, -2.0, 3.1)
kit.part_anchor("dip_switch", 22.0, -10.0, 4.6)
kit.part_anchor("motor_terminal", 22.0, 6.0, 9.6)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
