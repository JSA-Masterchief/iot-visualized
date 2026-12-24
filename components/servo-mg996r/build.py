"""TowerPro MG996R servo. Units: mm. 40.7 x 19.7 x 42.9 mm from the datasheet; tabs, horn and cable approximate."""
import kit
kit.start()
P = kit.palette()
black = kit.mat("servo_black", (0.03, 0.03, 0.035), 0, .5)
kit.box("case", 40.7, 19.7, 36.0, 0, 0, 0, black, 0.6)
kit.box("tabs", 54.0, 19.7, 2.5, 0, 0, 27.0, black, 0.4)
for x in (-24.0, 24.0):
    for y in (-5.0, 5.0):
        kit.cyl("tab_hole", 2.2, 2.6, x, y, 26.95, kit.mat("void", (0, 0, 0), 0, 1), 20)
kit.cyl("tower", 7.0, 4.0, -10.0, 0, 36.0, black, 48)
kit.cyl("shaft", 2.9, 2.9, -10.0, 0, 40.0, P["tin"], 24)
kit.box("horn", 40.0, 7.0, 2.0, -10.0, 0, 42.9 - 2.0, kit.mat("horn", (0.95, 0.95, 0.93), 0, .5), 1.4)
kit.text("MG996R", 3.0, 6.0, -9.86, 18.0, P["silk"]).rotation_euler[0] = 1.5708
kit.part_anchor("shaft", -10.0, 0, 45.0)
kit.part_anchor("gears", 8.0, 0, 37.0)
cols = {"GND": (0.35, 0.18, 0.08), "VCC": (0.85, 0.08, 0.05), "SIG": (0.95, 0.55, 0.05)}
for i, (nm, col) in enumerate(cols.items()):
    y = -1.27 + i * 1.27
    kit.cyl(f"wire_{nm}", 0.55, 30.0, 20.35 + 15.0, y, 6.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="X")
x0 = 20.35 + 32.0
kit.box("plug", 4.0, 7.6, 2.6, x0, 0, 4.7, P["plastic"], 0.2)
for i, nm in enumerate(cols):
    kit.pin_anchor(nm, x0 + 4.0, -2.54 + i * 2.54, 6.0)
kit.part_anchor("plug", x0, 0, 8.5)
kit.export()
