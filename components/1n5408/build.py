"""1N5408 3 A rectifier, DO-201AD. Units: mm. Body 9.5 mm long and 5.3 mm across from the Vishay drawing.
Lead spacing (15.24 mm) and lead diameter are approximate: the datasheet does not give them, and the leads are bent to fit."""
import kit
kit.start()
P = kit.palette()
Z = 2.7
kit.axial("body", 9.5, 2.65, 15.24, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.65)
kit.band("band", 3.2, 2.67, 1.2, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
kit.part_anchor("band", 3.2, 0, Z + 2.8)
kit.part_anchor("junction", -0.8, 0, Z + 2.8)
kit.pin_anchor("A", -7.62, 0, -9.5)
kit.pin_anchor("K", 7.62, 0, -9.5)
kit.export()
