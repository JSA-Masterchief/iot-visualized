"""FeeTech FS90R continuous rotation micro servo. Units: mm. Body 23.2 x 12.5 x 22 mm (FeeTech drawing: A 23.2, B 12.5, C 22); tabs, horn, cable approximate."""
import kit
kit.start()
P = kit.palette()
blue = kit.mat("servo_body", (0.05, 0.08, 0.35), 0, .5)
kit.box("case", 23.2, 12.5, 22.0, 0, 0, 0, blue, 0.6)
kit.box("tabs", 32.6, 12.5, 2.0, 0, 0, 16.0, blue, 0.4)
kit.cyl("tower", 5.5, 4.0, -5.5, 0, 22.0, blue, 40)
kit.cyl("shaft", 2.4, 3.0, -5.5, 0, 22.0 + 4.0, P["tin"], 24)
kit.box("horn", 18.0, 6.0, 1.6, -5.5, 0, 22.0 + 6.0, kit.mat("horn", (0.95, 0.95, 0.93), 0, .5), 1.0)
kit.part_anchor("shaft", -5.5, 0, 22.0 + 9.0)
kit.part_anchor("gears", 4.0, 0, 22.0 * 0.6)
x0 = 23.2 / 2 + 30.0
cols = {"GND": (0.35, 0.18, 0.08), "VCC": (0.85, 0.08, 0.05), "SIG": (0.95, 0.55, 0.05)}
for i, (nm, col) in enumerate(cols.items()):
    y = -1.27 + i * 1.27
    kit.cyl(f"wire_{nm}", 0.5, 30.0, 23.2 / 2 + 15.0, y, 5.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="X")
    kit.pin_anchor(nm, x0 + 4.0, -2.54 + i * 2.54, 5.0)
kit.box("plug", 4.0, 7.6, 2.6, x0, 0, 3.7, P["plastic"], 0.2)
kit.part_anchor("plug", x0, 0, 7.0)
kit.export()
