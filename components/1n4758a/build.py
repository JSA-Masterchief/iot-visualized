"""Vishay 1N4728A-1N4761A (doc 85816), DO-41 glass zener. Units: mm. Body from the datasheet outline. Lead spacing (10.16 mm) and lead diameter are approximate."""
import kit
kit.start()
P = kit.palette()
Z = 1.8
kit.axial("body", 4.1, 1.3, 10.16, Z, kit.mat("body", (0.02, 0.02, 0.025), 0, .45), P["tin"], 0.43)
kit.band("band", 0.44999999999999973, 1.32, 1.6, Z, kit.mat("band", (0.8, 0.8, 0.8), 0.3, .45))
kit.part_anchor("band", 0.44999999999999973, 0, Z + 2.2)
kit.part_anchor("die", -0.6, 0, Z + 2.2)
kit.pin_anchor("A", -5.08, 0, -10.0)
kit.pin_anchor("K", 5.08, 0, -10.0)
kit.export()
