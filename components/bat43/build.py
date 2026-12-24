"""Vishay BAT43 Schottky, DO-35 (DO-204AH). Body 3.9 mm long from the Vishay drawing; body diameter approximate. Units: mm. Body size and bend spacing approximate unless noted in model_notes."""
import kit
kit.start()
P = kit.palette()
Z = 1.8
kit.axial("body", 3.9, 0.85, 10.16, Z, kit.mat("body", (0.92, 0.92, 0.9), 0, .45), P["tin"], 0.3)
kit.band("band", 1.9, 0.87, 0.7, Z, kit.mat("band", (0.1, 0.1, 0.1), 0.3, .45))
kit.part_anchor("band", 1.9, 0, Z + 2.2)
kit.part_anchor("junction", -0.6, 0, Z + 2.2)
kit.pin_anchor('A', -5.08, 0, -10.0)
kit.pin_anchor('K', 5.08, 0, -10.0)
kit.export()
