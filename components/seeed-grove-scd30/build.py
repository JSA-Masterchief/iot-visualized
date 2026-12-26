"""Seeed Grove CO2, temperature and humidity sensor (SCD30). Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 61.0, 42.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -17.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -17.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -17.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -17.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -17.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -17.3, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -17.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -17.3, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -17.3, BT + 6.4)
kit.box("scd30_body", 30.0, 22.0, 12.0, 0, 6.0, BT, P["white"], 0.3)
kit.box("vent", 20.0, 10.0, 1.0, 0, 6.0, BT + 12.0, P["plastic"], 0.1)
kit.part_anchor("sensor", 0, 6.0, BT + 6.0)
kit.part_anchor("vent", 0, 6.0, BT + 12.5)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
