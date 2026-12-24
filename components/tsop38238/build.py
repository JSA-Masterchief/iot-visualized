"""Vishay TSOP38238 IR receiver, 38 kHz. Units: mm.
Body 5.0 x 6.95 x 4.8 mm, pins 1 OUT, 2 GND, 3 VS (Vishay datasheet); 2.54 mm lead spacing from
KiCad Vishay_MINICAST-3Pin. Dome size approximate."""
import kit
kit.start()
P = kit.palette()
body = kit.box("body", 5.0, 4.8, 6.95, 0, 0, 0, P["plastic"], 0.3)
kit.cyl("lens_disc", 1.7, 0.9, 0, -2.4 - 0.45, 4.9, kit.mat("ir_dark", (0.03, 0.03, 0.04), 0, .2), 40, axis="Y")
kit.part_anchor("lens", 0, -4.4, 5.0)
kit.part_anchor("chip", 0, 1.0, 7.6)
for i, nm in enumerate(("OUT", "GND", "VS")):
    x = -2.54 + i * 2.54
    kit.box(f"lead_{nm}", 0.5, 0.4, 14.0, x, 0.6, -14.0, P["tin"])
    kit.pin_anchor(nm, x, 0.6, -15.5 - (2.5 if i == 1 else 0))
kit.export()
