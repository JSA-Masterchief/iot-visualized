"""Sanyo SH2141-5541 14 mm stepper (double shaft). Units: mm. 14 mm square x 30 mm from the Pololu page; shaft length, flange and leads approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 14.0, 14.0, 26.0, 0, 0, 2.0, kit.mat("st_body", (0.03, 0.03, 0.035), 0, .5), 0.4)
kit.box("front", 14.0, 14.0, 2.0, 0, 0, 28.0, P["steel"], 0.3)
kit.box("back", 14.0, 14.0, 2.0, 0, 0, 0.0, P["steel"], 0.3)
kit.cyl("boss", 3.5, 1.0, 0, 0, 30.0, P["steel"], 32)
kit.cyl("shaft", 2.0, 10.0, 0, 0, 30.0, P["tin"], 24)
kit.cyl("rear_shaft", 2.0, 8.0, 0, 0, -8.0, P["tin"], 24)
kit.part_anchor("shaft", 0, 0, 41.0)
kit.part_anchor("coils", 0, 7.5, 15.0)
cols = [("RED", (0.85, 0.08, 0.05)), ("YELLOW", (0.95, 0.85, 0.1)), ("ORANGE", (0.95, 0.5, 0.05)), ("BLUE", (0.1, 0.2, 0.85))]
for i, (nm, col) in enumerate(cols):
    x = -3.81 + i * 2.54
    kit.cyl(f"wire_{nm}", 0.6, 22.0, x, 18.0, 3.0, kit.mat(f"w_{nm}", col, 0, .5), 12, axis="Y")
    kit.pin_anchor(nm, x, 30.0, 3.0)
kit.export()
