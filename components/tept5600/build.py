"""Vishay TEPT5600 ambient light sensor, T-1 3/4 (5 mm) leaded. Units: mm.
Body diameter 5.0 mm, flange 5.75 mm and 2.54 mm lead spacing from the Vishay drawing 6.544-5185.03-4.
The C/E positions are the lead-end view of that drawing. The lens height is set so the top is 8.6 mm above the
flange plane. Lead length is shortened in the model (the drawing gives 34.8 mm overall)."""
import kit
kit.start()
P = kit.palette()
blk = kit.glass("epoxy_dark", (0.04, 0.04, 0.05), 0.9)
kit.cyl("flange", 2.875, 0.7, 0, 0, 0, blk, 48)
kit.cyl("body", 2.5, 5.45, 0, 0, 0.7, blk, 48)
kit.dome("lens", 2.45, 0, 0, 6.15, blk)
kit.box("die", 0.6, 0.6, 0.1, 0, 0, 0.9, P["steel"])
kit.part_anchor("die", 0, 0, 1.0)
kit.part_anchor("lens", 0, 0, 8.6)
for x, nm in ((-1.27, "C"), (1.27, "E")):
    kit.box(f"lead_{nm}", 0.5, 0.5, 15.0, x, 0, -15.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -15.5)
kit.export()
