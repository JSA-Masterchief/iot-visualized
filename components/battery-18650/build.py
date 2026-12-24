"""Panasonic NCR18650B 18650 cell. Units: mm. Standard 18650 size (18 mm diameter, 65 mm length); terminal details approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("can", 9.0, 65.0, 0, 0, 0, kit.mat("wrap", (0.05, 0.35, 0.55), 0, .4), 64, axis="X")
kit.cyl("plus_cap", 3.5, 1.2, 33.1, 0, 0, P["steel"], 48, axis="X")
kit.cyl("minus_end", 8.7, 0.3, -32.65, 0, 0, P["steel"], 64, axis="X")
kit.cyl("ring", 8.9, 0.8, 31.0, 0, 0, kit.mat("insulator", (0.9, 0.9, 0.88), 0, .5), 64, axis="X")
t = kit.text("NCR18650B  3.6V", 3.0, 0, -9.05, 0, P["silk"]); t.rotation_euler[0] = 1.5708
kit.part_anchor("jelly", 0, 0, 10.5)
kit.pin_anchor("PLUS", 36.5, 0, 4.0)
kit.pin_anchor("MINUS", -36.0, 0, 4.0)
kit.export()
