"""onsemi 1N914 small-signal diode, DO-35 glass body (DO-204AH). Units: mm. Body about 4 x 2 mm, lead spacing 10 mm:
outline approximate (the sheet gives the package code, not the drawing)."""
import kit
kit.start()
P = kit.palette()
Z = 1.2
kit.axial("body", 4.0, 1.0, 10.0, Z, kit.mat("body", (0.85, 0.88, 0.9), 0, .2), P["tin"], 0.25)
kit.band("band", 1.6, 1.02, 0.6, Z, kit.mat("band", (0.02, 0.02, 0.02), 0.3, .45))
kit.part_anchor("band", 1.6, 0, Z + 1.6)
kit.part_anchor("die", -0.4, 0, Z + 1.6)
kit.pin_anchor("A", -5.0, 0, -6.0)
kit.pin_anchor("K", 5.0, 0, -6.0)
kit.export()
