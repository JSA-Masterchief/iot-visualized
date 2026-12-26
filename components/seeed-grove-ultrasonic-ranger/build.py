"""Seeed Grove ultrasonic ranger, 40 kHz. Units: mm. Z up, board bottom at z=0. Board outline is from the wiki where it gives a size; the rest is approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 50.0, 25.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -8.8, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -8.8, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -8.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -8.8, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -8.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -8.8, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -8.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -8.8, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -8.8, BT + 6.4)
kit.cyl("tx_can", 8.0, 13.0, -13.5, 2.0, BT, P["steel"], 48)
kit.cyl("rx_can", 8.0, 13.0, 13.5, 2.0, BT, P["steel"], 48)
kit.cyl("tx_mesh", 7.4, 0.1, -13.5, 2.0, BT + 13.0, P["mesh"], 48)
kit.cyl("rx_mesh", 7.4, 0.1, 13.5, 2.0, BT + 13.0, P["mesh"], 48)
kit.box("driver_chip", 4.0, 4.0, 1.0, 2.0, -7.0, BT, P["ic"], 0.05)
kit.part_anchor("transducers", 0, 2.0, BT + 14.0)
kit.part_anchor("chip", 2.0, -7.0, BT + 2.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
