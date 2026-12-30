"""Adafruit 324 stepper (42 mm class). Units: mm. 42 mm square body, 31 mm hole spacing, 5 mm shaft 24 mm long from the page; body length (about 34 mm) from the datasheet."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 42.0, 42.0, 22.0, 0, 0, 6.0, kit.mat("st_body", (0.03, 0.03, 0.035), 0, .5), 0.8)
kit.box("front", 42.0, 42.0, 6.0, 0, 0, 28.0, P["steel"], 0.8)
kit.box("back", 42.0, 42.0, 6.0, 0, 0, 0.0, P["steel"], 0.8)
kit.cyl("boss", 11.0, 2.0, 0, 0, 34.0, P["steel"], 48)
kit.cyl("shaft", 2.5, 24.0, 0, 0, 34.0, P["tin"], 32)
for sx in (-15.5, 15.5):
    for sy in (-15.5, 15.5):
        kit.cyl("m3_hole", 1.5, 6.2, sx, sy, 28.0, kit.mat("void", (0, 0, 0), 0, 1), 16)
kit.part_anchor("shaft", 0, 0, 60.0)
kit.part_anchor("coils", 0, 21.5, 17.0)
kit.part_anchor("mount", 15.5, 15.5, 34.5)
cols = [("A1_RED", (0.85, 0.08, 0.05)), ("A2_YELLOW", (0.95, 0.85, 0.1)), ("B1_GREEN", (0.1, 0.65, 0.2)), ("B2_GRAY", (0.55, 0.55, 0.55))]
for i, (nm, col) in enumerate(cols):
    x = -3.81 + i * 2.54
    kit.cyl(f"wire_{nm}", 0.6, 22.0, x, 32.0, 3.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="Y")
    kit.pin_anchor(nm, x, 44.0, 3.0)
kit.export()
