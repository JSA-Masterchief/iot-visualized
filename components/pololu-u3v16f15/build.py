"""U3V16F15 step-up regulator (Pololu 4946). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 13.1, 8.1, BT, 0, 0, 0, kit.mat("pcb", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.cyl("pad", 0.85, 0.04, 5.000, 2.540, BT, P["gold"], 20)
kit.male_pin("h0", 5.000, 2.540, BT, P["gold"], P["plastic"])
kit.pin_anchor("VIN", 8.000, 2.540, BT + 0.8)
kit.cyl("pad", 0.85, 0.04, 5.000, 0.000, BT, P["gold"], 20)
kit.male_pin("h1", 5.000, 0.000, BT, P["gold"], P["plastic"])
kit.pin_anchor("GND", 8.000, 0.000, BT + 0.8)
kit.cyl("pad", 0.85, 0.04, 5.000, -2.540, BT, P["gold"], 20)
kit.male_pin("h2", 5.000, -2.540, BT, P["gold"], P["plastic"])
kit.pin_anchor("VOUT", 8.000, -2.540, BT + 0.8)
kit.box("boost", 3.0, 2.2, 1.0, 0.8, -0.5, BT, P["ic"], 0.05)
kit.part_anchor("boost", 0.8, -0.5, 2.4000000000000004)
kit.part_anchor("coil", -3.0, 0.5, 3.1)
kit.export()
