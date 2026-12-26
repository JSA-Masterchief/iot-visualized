"""Seeed Grove 16 x 2 LCD (I2C). Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 60.0, 40.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -16.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -16.3, BT + 6.4)
kit.box("panel", 50.0, 14.0, 4.0, 0, 6.0, BT, P["ic"], 0.2)
kit.box("lcd_glass", 44.0, 9.0, 0.3, 0, 6.0, BT + 4.0, kit.mat("lcd_glass", (0.12, 0.45, 0.25), 0, .15), 0.02)
kit.box("backpack", 6.0, 4.0, 1.0, 20.0, -8.0, BT, P["ic"], 0.05)
kit.part_anchor("panel", 0, 6.0, BT + 4.5)
kit.part_anchor("backpack", 20.0, -8.0, BT + 1.5)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
