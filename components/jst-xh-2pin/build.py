"""JST B2B-XH-A style 2-pin board header, 2.5 mm pitch. Units: mm. Pitch and 9.8 mm mounting height from the JST XH
datasheet; housing width, depth and the pin tails are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("housing", 7.5, 5.0, 9.8, 0, 0, 0, kit.mat("housing", (0.95, 0.95, 0.92), 0, .55), 0.2)
kit.part_anchor("housing", 0, 0, 9.8)
for x, nm in ((-1.25, "P1"), (1.25, "P2")):
    kit.box(f"pin_{nm}", 0.64, 0.64, 13.0, x, 0, -3.2, P["tin"])
    kit.pin_anchor(nm, x, 0, -4.6)
kit.export()
