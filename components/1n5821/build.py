"""onsemi 1N5820-1N5822 (1N5820/D), CASE 267 (DO-201AD). Units: mm. Body from the datasheet outline. Lead spacing (10.16 mm) and lead diameter are approximate."""
import kit
kit.start()
P = kit.palette()
Z = 1.8
kit.axial("body", 9.5, 2.65, 10.16, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.43)
kit.band("band", 1.5499999999999998, 2.67, 3.2, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
kit.part_anchor("band", 1.5499999999999998, 0, Z + 2.2)
kit.part_anchor("die", -0.6, 0, Z + 2.2)
kit.pin_anchor("A", -5.08, 0, -10.0)
kit.pin_anchor("K", 5.08, 0, -10.0)
kit.export()
