"""Seeed Grove PIR motion sensor (digital). Units: mm. Z up, board bottom at z=0. Board outline is from the wiki where it gives a size; the rest is approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 24.0, 30.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -11.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -11.3, BT + 6.4)
kit.dome("lens", 9.0, 0, 2.0, BT, kit.mat("pir_lens", (0.85, 0.87, 0.9), 0, .15), 0.6)
kit.box("pir_ic", 4.0, 4.0, 1.0, -6.0, -5.0, BT, P["ic"], 0.05)
kit.part_anchor("lens", 0, 2.0, BT + 5.0)
kit.part_anchor("sensor", -6.0, -5.0, BT + 2.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
