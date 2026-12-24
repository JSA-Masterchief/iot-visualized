"""Same Sky (CUI) PJ-102AH DC power jack, 2.0 mm centre pin. Units: mm. Body size and pin positions approximate."""
import kit
kit.start()
P = kit.palette()
body = kit.box("body", 9.0, 14.4, 11.0, 0, 0, 0, P["plastic"], 0.4)
kit.cyl("mouth", 3.2, 0.6, 0, -7.4, 6.5, kit.mat("void", (0.0, 0.0, 0.0), 0, 1), 40, axis="Y")
kit.cyl("sleeve", 2.75, 3.0, 0, -6.0, 6.5, P["steel"], 40, axis="Y")
kit.cyl("centre_pin", 1.0, 9.0, 0, -3.0, 6.5, P["gold"], 24, axis="Y")
kit.part_anchor("centre", 0, -8.5, 6.5)
kit.part_anchor("sleeve", 0, -8.5, 10.0)
for nm, x, y in (("TIP", 0, 6.0), ("SLEEVE", 0, 0.0), ("SWITCH", 4.7, 3.0)):
    kit.box(f"tab_{nm}", 3.0 if nm != "SWITCH" else 0.5, 0.5 if nm != "SWITCH" else 3.0, 3.5, x, y, -3.5, P["tin"])
    kit.pin_anchor(nm, x + (4.0 if nm == "SWITCH" else -5.5), y, -4.0)
kit.export()
