"""Vishay TCRT5000 reflective optical sensor. Units: mm. Body 10.2 x 5.8 x 7 mm from the Vishay datasheet; lead positions approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 10.2, 5.8, 5.0, 0, 0, 0, P["plastic"], 0.2)
for x, nm, col in ((-2.4, "det", (0.02, 0.02, 0.02)), (2.4, "emit", (0.15, 0.25, 0.85))):
    kit.cyl(f"{nm}_lens", 1.6, 2.0, x, 0, 5.0, kit.glass(f"lens_{nm}", col, 0.7), 40)
    kit.dome(f"{nm}_dome", 1.6, x, 0, 7.0, kit.glass(f"lens_{nm}2", col, 0.7), 0.5)
kit.box("divider", 0.8, 5.8, 6.0, 0, 0, 0, P["plastic"])
kit.part_anchor("detector", -2.4, 0, 8.6)
kit.part_anchor("emitter", 2.4, 0, 8.6)
for x, y, nm in ((-3.8, 1.3, "C"), (-3.8, -1.3, "E"), (3.8, 1.3, "A"), (3.8, -1.3, "K")):
    kit.box(f"lead_{nm}", 0.5, 0.5, 14.0, x, y, -14.0, P["tin"])
    kit.pin_anchor(nm, x + (-2.5 if x < 0 else 2.5), y, -15.0)
kit.export()
