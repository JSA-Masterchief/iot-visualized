"""Seeed Grove LCD RGB backlight (16 x 2). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 80.0, 36.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -14.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -14.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -14.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -14.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -14.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -14.3, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -14.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -14.3, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -14.3, BT + 6.4)
kit.box("lcd_panel", 70.0, 24.0, 4.0, 0, 6, BT, P["ic"], 0.2)
kit.box("lcd_window", 58.0, 14.0, 0.8, 0, 6, BT + 4.0, P["plastic"], 0.2)
kit.part_anchor("lcd", 0, 6, BT + 4.0)
kit.part_anchor("rgb", 20, 6, BT + 1.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
