"""Vishay 1N5820 3 A Schottky, DO-201AD. Units: mm. Body 9.5 mm long and 5.3 mm across, lead 1.32 mm, from the
DO-201AD outline in the Vishay datasheet (values quoted as 0.375, 0.210 and 0.052 in). Lead spacing (15.24 mm)
and the bend are approximate."""
import kit
kit.start()
P = kit.palette()
Z = 2.7
kit.axial("body", 9.5, 2.65, 15.24, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.66)
kit.band("band", 3.2, 2.67, 1.2, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
kit.part_anchor("band", 3.2, 0, Z + 2.8)
kit.part_anchor("junction", -0.8, 0, Z + 2.8)
kit.pin_anchor("A", -7.62, 0, -9.5)
kit.pin_anchor("K", 7.62, 0, -9.5)
kit.export()
