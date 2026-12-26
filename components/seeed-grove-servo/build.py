"""Seeed Grove servo, with the servo body on the module. Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 24.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -8.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -8.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -8.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -8.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -8.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -8.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -8.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -8.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -8.3, BT + 6.4)
kit.box("servo_body", 32.0, 11.5, 24.0, 0, 2.5, BT, P["plastic"], 0.3)
kit.cyl("horn", 4.0, 1.0, 0, 2.5, BT + 24.0, P["white"], 24)
kit.part_anchor("motor", 0, 2.5, BT + 12.0)
kit.part_anchor("horn", 0, 2.5, BT + 25.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
