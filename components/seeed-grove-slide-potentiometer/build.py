"""Seeed Grove slide potentiometer (10 kohm). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 24.0, 60.0, BT, 0, 0, 0, kit.mat("pcb_grove_black", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -26.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -26.3, BT + 6.4)
kit.box("slide_track", 8.0, 30.0, 2.0, 0, 6, BT, P["steel"], 0.1)
kit.box("slider", 4.0, 6.0, 3.0, 0, 6, BT + 2.0, P["ic"], 0.1)
kit.part_anchor("pot", 0, 6, BT + 3.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
