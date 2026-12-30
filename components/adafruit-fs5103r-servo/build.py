"""FeeTech FS5103R continuous rotation servo. Units: mm. Page lists 37 x 54 x 20 mm overall; the split into case and tabs is approximate."""
import kit
kit.start()
P = kit.palette()
blue = kit.mat("servo_body", (0.03, 0.03, 0.035), 0, .5)
kit.box("case", 40.0, 20.0, 37.0, 0, 0, 0, blue, 0.6)
kit.box("tabs", 54.0, 20.0, 2.0, 0, 0, 26.0, blue, 0.4)
kit.cyl("tower", 7.0, 4.0, -10.0, 0, 37.0, blue, 40)
kit.cyl("shaft", 2.4, 3.0, -10.0, 0, 37.0 + 4.0, P["tin"], 24)
kit.box("horn", 36.0, 6.0, 1.6, -10.0, 0, 37.0 + 6.0, kit.mat("horn", (0.95, 0.95, 0.93), 0, .5), 1.0)
kit.part_anchor("shaft", -10.0, 0, 37.0 + 9.0)
kit.part_anchor("gears", 8.0, 0, 37.0 * 0.6)
x0 = 40.0 / 2 + 30.0
cols = {"GND": (0.35, 0.18, 0.08), "VCC": (0.85, 0.08, 0.05), "SIG": (0.95, 0.55, 0.05)}
for i, (nm, col) in enumerate(cols.items()):
    y = -1.27 + i * 1.27
    kit.cyl(f"wire_{nm}", 0.5, 30.0, 40.0 / 2 + 15.0, y, 5.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="X")
    kit.pin_anchor(nm, x0 + 4.0, -2.54 + i * 2.54, 5.0)
kit.box("plug", 4.0, 7.6, 2.6, x0, 0, 3.7, P["plastic"], 0.2)
kit.part_anchor("plug", x0, 0, 7.0)
kit.export()
