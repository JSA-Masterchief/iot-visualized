"""Adafruit 805 slide switch (SS-12E17 type). Units: mm. Body size approximate (not on the product page); pitch 0.1 inch from the page."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 8.6, 3.6, 3.5, 0, 0, 0, P["steel"], 0.2)
kit.box("slider", 3.0, 2.0, 2.5, -1.27, 0, 3.5, P["plastic"], 0.3)
kit.part_anchor("slider", -1.27, 0, 6.5)
kit.part_anchor("body", 3.0, 0, 3.6)
for nm, x in (("LEFT", -2.54), ("COMMON", 0.0), ("RIGHT", 2.54)):
    kit.box(f"pin_{nm}", 0.5, 0.5, 6.0, x, 0, -6.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -6.5)
kit.export()
