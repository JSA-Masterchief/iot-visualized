"""Seeed Grove OLED 0.96 inch (SSD1315), I2C. Units: mm. Z up, board bottom at z=0. Board outline is from the wiki where it gives a size; the rest is approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 27.0, 27.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -9.8, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -9.8, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -9.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -9.8, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -9.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -9.8, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -9.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -9.8, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -9.8, BT + 6.4)
kit.box("oled_glass", 22.0, 11.5, 1.2, 0, 4.0, BT, kit.mat("oled_glass", (0.02, 0.05, 0.14), 0, .2), 0.05)
kit.box("ssd1315", 4.0, 4.0, 1.0, -7.0, -6.0, BT, P["ic"], 0.05)
fam.chip_text("SSD1315", 1.0, -7.0, -6.0, BT + 1.01)
kit.part_anchor("panel", 0, 4.0, BT + 2.0)
kit.part_anchor("driver", -7.0, -6.0, BT + 2.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
