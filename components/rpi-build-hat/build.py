"""Raspberry Pi Build HAT. Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.
Board 65.0 x 56.5 mm with the holes of the Raspberry Pi mechanical specification. The 2 x 20 socket is centred under
the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).
Chip, display and connector bodies are simplified boxes placed by eye unless the note says otherwise."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 56.5, BT, (0.02, 0.3, 0.1), [(-29.0, -24.75), (29.0, -24.75), (-29.0, 24.25), (29.0, 24.25)], hole_r=1.375)
kit.box("socket", 50.8, 5.08, 8.5, 0.0, 24.25, -8.5, P["plastic"], 0.2)
kit.box("port_a", 6.4, 12.8, 10.0, -30.4, 1.65, -10.0, P["plastic"], 0.2)
kit.box("port_b", 6.4, 12.8, 10.0, -30.4, -14.4, -10.0, P["plastic"], 0.2)
kit.box("port_c", 12.9, 6.4, 10.0, -18.55, -26.25, -10.0, P["plastic"], 0.2)
kit.box("port_d", 12.9, 6.4, 10.0, -2.65, -26.25, -10.0, P["plastic"], 0.2)
kit.box("barrel_jack", 9.5, 14.9, 11.0, 20.25, -23.2, -11.0, P["steel"], 0.2)
kit.pin_anchor("ID_SD", 8.89, 22.98, -4.25)
kit.pin_anchor("ID_SC", 8.89, 25.52, -4.25)
kit.pin_anchor("GPIO4", -16.51, 22.98, -4.25)
kit.pin_anchor("GPIO14", -16.51, 25.52, -4.25)
kit.pin_anchor("GPIO15", -13.97, 25.52, -4.25)
kit.part_anchor("port_a", -30.4, 1.65, -10.0)
kit.part_anchor("port_b", -30.4, -14.4, -10.0)
kit.part_anchor("port_c", -18.55, -26.25, -10.0)
kit.part_anchor("port_d", -2.65, -26.25, -10.0)
kit.part_anchor("barrel_jack", 20.25, -23.2, -11.0)
kit.part_anchor("socket", 0.0, 24.25, -4.25)
kit.export()
