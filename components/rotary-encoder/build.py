"""Bourns PEC11R 12 mm incremental encoder with push switch. Units: mm. Body, shaft and pin positions approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 12.4, 13.4, 6.5, 0, 0, 0, P["steel"], 0.3)
kit.box("base", 12.4, 13.4, 1.2, 0, 0, 0, P["plastic"])
kit.cyl("bushing", 3.5, 5.0, 0, 0, 6.5, P["steel"], 48)
kit.cyl("shaft", 3.0, 10.0, 0, 0, 11.5, kit.mat("knurl", (0.7, 0.7, 0.72), 0.9, .4), 32)
kit.box("flat", 6.2, 1.0, 7.0, 0, 2.5, 14.5, kit.mat("void", (0.0, 0.0, 0.0), 0, 1))
kit.part_anchor("shaft", 0, 0, 22.5)
kit.part_anchor("contacts", 6.6, 0, 3.0)
for x, nm in ((-2.5, "A"), (0.0, "C"), (2.5, "B")):
    kit.box(f"pin_{nm}", 0.8, 0.3, 4.0, x, -7.5, -4.0, P["tin"])
    kit.pin_anchor(nm, x, -10.0 - (3.0 if nm == "C" else 0), -4.0)
for x, nm in ((-2.5, "SW1"), (2.5, "SW2")):
    kit.box(f"pin_{nm}", 0.8, 0.3, 4.0, x, 7.0, -4.0, P["tin"])
    kit.pin_anchor(nm, x, 10.0, -4.0)
kit.export()
