"""1N4148 small-signal diode, DO-35. Units: mm. Body size and lead spacing approximate (DO-35 glass package)."""
import kit
kit.start()
P = kit.palette()
Z = 1.2
kit.axial("body", 3.8, 0.9, 7.62, Z, kit.glass("glass_orange", (0.95, 0.45, 0.15), 0.55), P["tin"], 0.25)
kit.band("band", 1.3, 0.92, 0.5, Z, kit.mat("band_black", (0.02, 0.02, 0.02), 0, .5))
kit.part_anchor("band", 1.3, 0, Z + 1.8)
kit.part_anchor("junction", -0.3, 0, Z + 1.8)
kit.pin_anchor("A", -3.81, 0, -9.0)
kit.pin_anchor("K", 3.81, 0, -9.0)
kit.export()
