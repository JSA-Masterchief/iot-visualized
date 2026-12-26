"""Seeed Grove moisture sensor (analog). Units: mm. Z up, board bottom at z=0. Board outline is from the wiki where it gives a size; the rest is approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 20.0, 60.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -26.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", -3.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", -1.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", 1.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", 3.0, -26.3, BT + 6.4)
kit.box("probe_a", 1.6, 24.0, 0.2, -3.5, 12.0, BT, kit.mat("probe_gold", (0.85, 0.7, 0.35), 1, .3), 0.02)
kit.box("probe_b", 1.6, 24.0, 0.2, 3.5, 12.0, BT, kit.mat("probe_gold", (0.85, 0.7, 0.35), 1, .3), 0.02)
kit.part_anchor("probes", 0, 12.0, BT + 1.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
