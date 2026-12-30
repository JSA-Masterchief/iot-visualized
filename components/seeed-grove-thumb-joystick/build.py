"""Seeed Grove thumb joystick. Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 30.0, 30.0, BT, 0, 0, 0, kit.mat("pcb_grove_black", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -11.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("A1", 1.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("A0", 3.0, -11.3, BT + 6.4)
kit.cyl("stick_base", 9.0, 5.0, 0, 0, BT, P["ic"], 32)
kit.cyl("stick", 2.5, 14.0, 0, 0, BT + 5.0, P["plastic"], 24)
kit.part_anchor("pot_x", 0, 0, BT + 3.0)
kit.part_anchor("pot_y", 0, 0, BT + 8.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
