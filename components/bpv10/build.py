"""Vishay BPV10 silicon PIN photodiode, clear T-1 3/4 (5 mm) leaded package. Units: mm.
Body diameter 5.0 mm, flange 5.75 mm and the 8.6 mm height to the lens top from the Vishay drawing (6.544-5185.02-4).
The C (left) and A (right) lead positions are read from the top-view drawing. The lens is a 2.45 mm sphere. The lead
length is shortened in the model (the datasheet gives 34.8 mm overall)."""
import kit
kit.start()
P = kit.palette()
clear = kit.glass("epoxy_clear", (0.85, 0.9, 0.95), 0.3)
kit.cyl("flange", 2.875, 0.7, 0, 0, 0, clear, 48)
kit.cyl("body", 2.5, 5.45, 0, 0, 0.7, clear, 48)
kit.dome("lens", 2.45, 0, 0, 6.15, clear)
kit.box("die", 0.9, 0.9, 0.1, 0, 0, 0.9, P["steel"])
kit.part_anchor("die", 0, 0, 1.0)
kit.part_anchor("lens", 0, 0, 8.6)
for x, nm in ((-1.27, "C"), (1.27, "A")):
    kit.box(f"lead_{nm}", 0.5, 0.5, 15.0, x, 0, -15.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -15.5)
kit.export()
