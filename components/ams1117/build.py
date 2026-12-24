"""AMS1117 low-dropout regulator, SOT-223. Units: mm. Package size from KiCad's SOT-223 footprint (approximate body height); pinout from the AMS datasheet."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 6.5, 3.5, 1.6, 0, 0, 0.1, P["ic"], 0.1)
kit.box("tab", 3.0, 1.6, 0.25, 0, 2.55, 0.0, P["tin"])
kit.text("AMS1117", 0.9, 0, 0.4, 1.71, kit.mat("ink", (0.62, 0.62, 0.6), 0, .6))
kit.text("3.3", 0.9, 0, -0.8, 1.71, kit.mat("ink", (0.62, 0.62, 0.6), 0, .6))
kit.part_anchor("tab", 0, 3.0, 1.2)
kit.part_anchor("die", 0, 0, 2.6)
for i, nm in enumerate(("GND", "VOUT", "VIN")):
    x = -2.3 + i * 2.3
    kit.box(f"leg_{nm}", 0.7, 1.8, 0.25, x, -2.6, 0.0, P["tin"])
    kit.pin_anchor(nm, x, -4.6 - (2.2 if i == 1 else 0), 0.3)
kit.export()
