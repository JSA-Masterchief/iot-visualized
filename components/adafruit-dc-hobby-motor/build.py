"""Adafruit 711 DC hobby motor. Units: mm. Body 27.5 x 20 x 15 mm and shaft 8 mm long x 2 mm diameter from the page; tabs and end cap approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("can", 27.5, 20.0, 15.0, 0, 0, 0, kit.mat("m_can", (0.72, 0.73, 0.75), 1, .38), 5.0)
kit.box("cap", 4.0, 16.0, 11.0, 15.5, 0, 2.0, kit.mat("m_cap", (0.05, 0.05, 0.05), 0, .6), 1.0)
kit.cyl("boss", 3.0, 2.0, -14.5, 0, 7.5, P["steel"], 32, axis="X")
kit.cyl("shaft", 1.0, 8.0, -19.0, 0, 7.5, P["tin"], 24, axis="X")
kit.part_anchor("shaft", -23.5, 0, 7.5)
kit.part_anchor("can", 0, 0, 15.5)
for nm, y in (("LEAD_A", -4.0), ("LEAD_B", 4.0)):
    kit.box(f"tab_{nm}", 6.0, 1.0, 0.4, 19.0, y, 7.0, P["gold"])
    kit.pin_anchor(nm, 24.5, y, 7.2)
kit.export()
