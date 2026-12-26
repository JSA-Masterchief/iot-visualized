"""Seeed Grove rotary angle sensor (10 kOhm, 300 degrees). Units: mm. Z up, board bottom at z=0. Board outline is from the wiki where it gives a size; the rest is approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 19.0, 19.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -5.8, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -5.8, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -5.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -5.8, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -5.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -5.8, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -5.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -5.8, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -5.8, BT + 6.4)
kit.cyl("pot_body", 9.0, 22.0, 0, 0, BT, P["plastic"], 48)
kit.cyl("shaft", 3.0, 6.0, 0, 0, BT + 22.0, P["steel"], 24)
kit.part_anchor("potentiometer", 0, 0, BT + 11.0)
kit.part_anchor("shaft", 0, 0, BT + 25.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
