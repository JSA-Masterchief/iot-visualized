"""onsemi 1N5817-1N5819 (1N5817/D), CASE 59 (DO-41). Units: mm. Body from the datasheet outline. Lead spacing (10.16 mm) and lead diameter are approximate."""
import kit
kit.start()
P = kit.palette()
Z = 1.8
kit.axial("body", 5.2, 1.35, 10.16, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.43)
kit.band("band", 0.7000000000000002, 1.37, 1.9, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
kit.part_anchor("band", 0.7000000000000002, 0, Z + 2.2)
kit.part_anchor("die", -0.6, 0, Z + 2.2)
kit.pin_anchor("A", -5.08, 0, -10.0)
kit.pin_anchor("K", 5.08, 0, -10.0)
kit.export()
