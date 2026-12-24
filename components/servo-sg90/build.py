"""TowerPro SG90 micro servo. Units: mm.
Body 22.2 x 11.8 mm and 31 mm overall height from the SG90 datasheet. Tab width, gear tower and the
cable are approximate; wire colours (brown GND, red +, orange signal) from the datasheet."""
import kit
kit.start()
P = kit.palette()
blue = kit.glass("servo_blue", (0.1, 0.3, 0.85), 0.8)
kit.box("case", 22.2, 11.8, 22.7, 0, 0, 0, blue, 0.4)
kit.box("tabs", 32.2, 11.8, 2.5, 0, 0, 15.9, blue, 0.3)
for x in (-14.0, 14.0):
    kit.cyl("tab_hole", 1.0, 2.6, x, 0, 15.85, P["plastic"], 20)
kit.cyl("tower", 5.9, 4.0, -5.2, 0, 22.7, blue, 48)
kit.cyl("shaft", 2.4, 3.6, -5.2, 0, 26.7, kit.mat("spline", (0.92, 0.92, 0.9), 0, .5), 24)
horn = kit.box("horn", 32.0, 5.5, 1.6, -5.2, 0, 29.4, kit.mat("horn", (0.95, 0.95, 0.93), 0, .5), 1.0)
kit.part_anchor("shaft", -5.2, 0, 31.8)
kit.part_anchor("motor", 5.0, 0, 9.0)
kit.part_anchor("pot", -5.2, 0, 13.0)
cols = {"GND": (0.35, 0.18, 0.08), "VCC": (0.85, 0.08, 0.05), "SIG": (0.95, 0.55, 0.05)}
for i, (nm, col) in enumerate(cols.items()):
    y = -1.27 + i * 1.27
    m = kit.mat(f"wire_{nm}", col, 0, .5)
    kit.cyl(f"wire_{nm}", 0.5, 30.0, 11.1 + 15.0, y, 4.0, m, 12, axis="X")
x0 = 11.1 + 30.0 + 2.0
kit.box("plug", 4.0, 7.6, 2.6, x0, 0, 2.7, P["plastic"], 0.2)
for i, nm in enumerate(cols):
    kit.pin_anchor(nm, x0 + 4.0, -2.54 + i * 2.54, 4.0)
kit.part_anchor("plug", x0, 0, 6.5)
kit.export()
