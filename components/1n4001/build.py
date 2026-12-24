"""1N4001 rectifier, DO-41. Body 5.2 mm long, 2.7 mm across from the DO-41 outline in KiCad's footprint. Units: mm. Body size and bend spacing approximate unless noted in model_notes."""
import kit
kit.start()
P = kit.palette()
Z = 1.8
kit.axial("body", 5.2, 1.35, 10.16, Z, kit.mat("body", (0.03, 0.03, 0.03), 0, .45), P["tin"], 0.4)
kit.band("band", 1.9, 1.37, 0.7, Z, kit.mat("band", (0.9, 0.9, 0.9), 0.3, .45))
kit.part_anchor("band", 1.9, 0, Z + 2.2)
kit.part_anchor("junction", -0.6, 0, Z + 2.2)
kit.pin_anchor('A', -5.08, 0, -10.0)
kit.pin_anchor('K', 5.08, 0, -10.0)
kit.export()
