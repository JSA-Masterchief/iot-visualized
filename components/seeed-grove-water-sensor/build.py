"""Seeed Grove water sensor (digital). Units: mm. Z up, board bottom at z=0. Outline approximate: the wiki gives no size for this module."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 20.0, 20.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 8.4, 4.4, 4.2, 0, -7.0, BT, P["white"], 0.2)
kit.box("grove_pin", 0.5, 0.5, 4.0, -3.0, -7.0, BT + 0.2, P["gold"], 0.05)
kit.pin_anchor("SIG", -3.0, -10.6, BT + 1.0)
kit.box("grove_pin", 0.5, 0.5, 4.0, -1.0, -7.0, BT + 0.2, P["gold"], 0.05)
kit.pin_anchor("NC", -1.0, -10.6, BT + 1.0)
kit.box("grove_pin", 0.5, 0.5, 4.0, 1.0, -7.0, BT + 0.2, P["gold"], 0.05)
kit.pin_anchor("VCC", 1.0, -10.6, BT + 1.0)
kit.box("grove_pin", 0.5, 0.5, 4.0, 3.0, -7.0, BT + 0.2, P["gold"], 0.05)
kit.pin_anchor("GND", 3.0, -10.6, BT + 1.0)
kit.box("comb_a", 0.6, 12.0, 0.1, -2.0, 4.0, BT, kit.mat("comb_gold", (0.85, 0.7, 0.35), 1, .3), 0.0)
kit.box("comb_b", 0.6, 12.0, 0.1, 2.0, 4.0, BT, kit.mat("comb_gold", (0.85, 0.7, 0.35), 1, .3), 0.0)
kit.part_anchor("wires", 0, 4.0, BT + 1.0)
kit.export()
