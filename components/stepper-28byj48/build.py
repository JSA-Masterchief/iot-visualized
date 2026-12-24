"""Kiatronics 28BYJ-48 5 V geared stepper. Units: mm. 28 mm body diameter (the '28' in the name); other dimensions approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("body", 14.0, 19.0, 0, 0, 0, P["steel"], 96)
kit.cyl("cap", 14.0, 0.6, 0, 0, 19.0, P["tin"], 96)
kit.box("ears", 42.0, 7.0, 0.8, 0, 0, 18.4, P["steel"])
for x in (-17.5, 17.5):
    kit.cyl("ear_hole", 2.1, 0.9, x, 0, 18.35, kit.mat("void", (0, 0, 0), 0, 1), 24)
kit.cyl("boss", 4.5, 1.5, 0, -8.0, 19.6, P["steel"], 48)
kit.cyl("shaft", 2.5, 8.0, 0, -8.0, 21.1, P["tin"], 32)
kit.box("shaft_flats", 3.0, 5.2, 6.0, 0, -8.0, 23.1, P["tin"])
kit.box("wire_box", 14.0, 6.0, 16.0, 0, 15.0, 1.5, kit.mat("blue_cover", (0.1, 0.3, 0.8), 0, .5), 0.5)
kit.part_anchor("shaft", 0, -8.0, 30.0)
kit.part_anchor("gears", 6.0, 3.0, 20.5)
cols = [("BLUE", (0.1, 0.3, 0.9)), ("PINK", (0.95, 0.5, 0.7)), ("YELLOW", (0.95, 0.85, 0.1)), ("ORANGE", (0.95, 0.5, 0.05)), ("RED", (0.85, 0.08, 0.05))]
for i, (nm, col) in enumerate(cols):
    x = -5.08 + i * 2.54
    kit.cyl(f"wire_{nm}", 0.5, 26.0, x, 18.0 + 13.0, 6.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="Y")
    kit.pin_anchor(nm, x, 46.0 + (0 if i % 2 == 0 else 3.5), 6.0)
kit.box("plug", 14.0, 4.0, 3.0, 0, 44.0, 4.5, kit.mat("white_plug", (0.9, 0.9, 0.88), 0, .5))
kit.export()
