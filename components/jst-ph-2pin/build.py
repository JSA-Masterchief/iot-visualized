"""JST B2B-PH-K-S style 2-pin board header, 2.0 mm pitch. Units: mm. Pitch from the JST PH datasheet; the housing
size and the pin tails are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("housing", 6.0, 4.6, 6.0, 0, 0, 0, kit.mat("housing", (0.95, 0.95, 0.92), 0, .55), 0.2)
kit.part_anchor("housing", 0, 0, 6.0)
for x, nm in ((-1.0, "P1"), (1.0, "P2")):
    kit.box(f"pin_{nm}", 0.5, 0.5, 9.0, x, 0, -2.2, P["tin"])
    kit.pin_anchor(nm, x, 0, -3.6)
kit.export()
