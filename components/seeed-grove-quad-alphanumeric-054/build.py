"""Seeed Grove 0.54 inch red quad alphanumeric display (HT16K33). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 60.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -26.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -26.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -26.3, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -26.3, BT + 6.4)
kit.box("disp_window", 34.0, 16.0, 3.0, 0, 14, BT, P["ic"], 0.3)
kit.box("ht_chip", 4.0, 4.0, 1.0, 0, 6, BT, P["ic"], 0.1)
kit.part_anchor("quad_display", 0, 14, BT + 3.0)
kit.part_anchor("ht16k33", 0, 6, BT + 1.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
