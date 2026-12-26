"""Seeed Grove dust sensor (digital, low pulse occupancy). Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 59.0, 45.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -18.8, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -18.8, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", -3.0, -18.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -18.8, BT, P["gold"], 0.05)
kit.pin_anchor("NC", -1.0, -18.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -18.8, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", 1.0, -18.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -18.8, BT, P["gold"], 0.05)
kit.pin_anchor("GND", 3.0, -18.8, BT + 6.4)
kit.box("chamber", 40.0, 36.0, 20.0, 0, 0, BT, P["white"], 0.5)
kit.box("vent", 22.0, 12.0, 1.0, 0, 0, BT + 20.0, P["mesh"], 0.2)
kit.part_anchor("chamber", 0, 0, BT + 10.0)
kit.part_anchor("vent", 0, 0, BT + 20.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
