"""Vishay 1N5817 Schottky barrier rectifier, DO-41. Units: mm. Body size and bend spacing from KiCad's DO-41 footprint."""
import kit
kit.start()
P = kit.palette()
Z = 1.8
kit.axial("body", 5.2, 1.35, 10.16, Z, kit.mat("body", (0.02, 0.02, 0.025), 0, .45), P["tin"], 0.43)
kit.band("band", 1.9, 1.37, 0.7, Z, kit.mat("band", (0.8, 0.8, 0.8), 0.3, .45))
kit.part_anchor("band", 1.9, 0, Z + 2.2)
kit.part_anchor("junction", -0.6, 0, Z + 2.2)
kit.pin_anchor('A', -5.08, 0, -10.0)
kit.pin_anchor('K', 5.08, 0, -10.0)
kit.export()
