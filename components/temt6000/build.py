"""Vishay TEMT6000X01 ambient light sensor, SMD, 4.0 x 2.0 x 1.05 mm. Units: mm.
Body and height from the Vishay package drawing (6.541-5053.01-4). Pad centres at +/- 1.225 mm and pad size 1.1 x 0.8 mm
from the recommended footprint on the same drawing. Emitter on the left, collector on the right."""
import kit
kit.start()
P = kit.palette()
blk = kit.glass("epoxy_dark", (0.04, 0.04, 0.05), 0.9)
kit.box("body", 4.0, 2.0, 1.05, 0, 0, 0.45, blk, 0.1)
kit.box("die", 0.9, 0.9, 0.05, 0, 0, 1.4, P["steel"])
kit.part_anchor("die", 0, 0, 1.5)
kit.part_anchor("lens", 0, 0, 1.5)
for x, nm in ((-1.225, "E"), (1.225, "C")):
    kit.box(f"pad_{nm}", 1.1, 0.8, 0.1, x, 0, 0.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -0.2)
kit.export()
