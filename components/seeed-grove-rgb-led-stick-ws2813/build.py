"""Seeed Grove RGB LED stick (10 x WS2813 Mini). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 20.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -6.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -6.3, BT + 6.4)
kit.box("stick_board", 36.0, 6.0, 1.0, 0, 6, BT, P["pcb"], 0.1)
kit.box("stick_led_1", 2.0, 2.0, 1.0, -8, 6, BT + 1.0, P["white"], 0.2)
kit.box("stick_led_2", 2.0, 2.0, 1.0, -4, 6, BT + 1.0, P["white"], 0.2)
kit.box("stick_led_3", 2.0, 2.0, 1.0, 0, 6, BT + 1.0, P["white"], 0.2)
kit.box("stick_led_4", 2.0, 2.0, 1.0, 4, 6, BT + 1.0, P["white"], 0.2)
kit.box("stick_led_5", 2.0, 2.0, 1.0, 8, 6, BT + 1.0, P["white"], 0.2)
kit.part_anchor("ws2813_stick", 0, 6, BT + 2.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
