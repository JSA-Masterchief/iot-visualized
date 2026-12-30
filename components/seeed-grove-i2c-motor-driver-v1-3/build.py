"""Seeed Grove I2C motor driver V1.3. Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 40.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -16.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -16.3, BT + 6.4)
kit.box("l298_chip", 10.0, 8.0, 3.0, 0, 6, BT, P["ic"], 0.2)
kit.box("motor_terminal_a", 8.0, 6.0, 5.0, -12, -8, BT, P["tin"], 0.1)
kit.box("motor_terminal_b", 8.0, 6.0, 5.0, 12, -8, BT, P["tin"], 0.1)
kit.pin_anchor("MOTOR_PWR", -12, 6, BT + 2.0)
kit.part_anchor("l298", 0, 6, BT + 3.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
