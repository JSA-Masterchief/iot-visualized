"""STMicroelectronics P6KExxA / P6KExxCA (DS0681 Rev 9), DO-15 (JEDEC DO-204AC). Units: mm. Body 6.40 mm long and 3.24 mm dia, lead 0.80 mm dia (ST package table, typical values); lead spacing approximate."""
import kit
kit.start()
P = kit.palette()
Z = 1.62 + 0.5
kit.axial("body", 6.4, 1.62, 12.7, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.4)
kit.band("band", 1.7000000000000002, 1.6400000000000001, 1.5, Z, kit.mat("band", (0.75, 0.75, 0.75), 0.3, .45))
kit.part_anchor("band", 1.7000000000000002, 0, Z + 1.62 + 1.0)
kit.part_anchor("die", -0.6, 0, Z + 1.62 + 1.0)
kit.pin_anchor("A", -6.35, 0, -6.5)
kit.pin_anchor("K", 6.35, 0, -6.5)
kit.export()
