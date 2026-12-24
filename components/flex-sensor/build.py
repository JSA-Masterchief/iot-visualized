"""Spectra Symbol flex sensor, stock 2.2 in. Units: mm. Width 6.35 mm from the datasheet; length and thickness approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("strip", 6.35, 56.0, 0.4, 0, 8.0, 0, kit.mat("flex_film", (0.12, 0.12, 0.16), 0.2, .35))
for k in range(22):
    kit.box("ink", 5.0, 1.3, 0.02, 0, 33.0 - k * 2.3, 0.4, kit.mat("ink_c", (0.25, 0.22, 0.2), 0, .5))
kit.box("base", 7.5, 8.0, 0.8, 0, -24.0, 0, P["plastic"])
kit.part_anchor("ink", 0, 10.0, 1.5)
for x, nm in ((-1.27, "L1"), (1.27, "L2")):
    kit.box(f"pin_{nm}", 0.6, 8.0, 0.4, x, -31.0, 0.2, P["tin"])
    kit.pin_anchor(nm, x, -36.0 - (0 if nm == "L1" else 3.0), 0.5)
kit.export()
