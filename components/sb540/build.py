"""Diodes Inc. SB540(LS) (DS43991), DO-201AD. Units: mm. Body size is the generic DO-201AD size (9.5 x 5.3 mm); lead spacing and lead diameter approximate."""
import kit
kit.start()
P = kit.palette()
Z = 2.65 + 0.5
kit.axial("body", 9.5, 2.65, 12.7, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.5)
kit.band("band", 1.5499999999999998, 2.67, 3.2, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
kit.part_anchor("band", 1.5499999999999998, 0, Z + 2.65 + 1.0)
kit.part_anchor("die", -0.6, 0, Z + 2.65 + 1.0)
kit.pin_anchor("A", -6.35, 0, -6.5)
kit.pin_anchor("K", 6.35, 0, -6.5)
kit.export()
