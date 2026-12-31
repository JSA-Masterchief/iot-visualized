"""Pololu micro metal gearmotor (100:1 HPCB 12V). Units: mm. Gearbox cross section 10 x 12 mm and shaft 9 mm long x 3 mm D from the product page; lengths and terminals approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("gearbox", 9.0, 10.0, 12.0, -6.0, 0, 0, P["steel"], 0.5)
kit.cyl("motor", 5.0, 15.0, 7.5, 0, 6.0, kit.mat("mm_can", (0.75, 0.75, 0.78), 1, .35), 32, axis="X")
kit.cyl("cap", 4.2, 1.5, 15.0, 0, 6.0, kit.mat("mm_cap", (0.05, 0.05, 0.05), 0, .6), 24, axis="X")
kit.cyl("shaft", 1.5, 9.0, -14.5, 0, 6.0, P["tin"], 24, axis="X")
kit.part_anchor("gearbox", -6.0, 0, 12.5)
kit.part_anchor("shaft", -19.0, 0, 6.0)
kit.part_anchor("motor", 8.0, 0, 11.5)
for nm, y in (("TERM_A", -2.0), ("TERM_B", 2.0)):
    kit.box(f"tab_{nm}", 4.0, 0.5, 1.2, 16.5, y, 5.4, P["gold"])
    kit.pin_anchor(nm, 20.0, y, 6.0)
kit.export()
