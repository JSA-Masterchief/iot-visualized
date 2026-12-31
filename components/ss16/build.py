"""Vishay SS12-SS16 (doc 88746), SMA (DO-214AC). Units: mm. Body 4.3 x 2.65 x 2.1 mm and overall length 5.1 mm from the Vishay package outline (mid-range of the
dimension tolerances). The cathode end carries a pale stripe like the drawing's 'Cathode Band'."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 4.3, 2.65, 2.1, 0, 0, 0.25, P["ic"], 0.08)
kit.box("band", 0.6, 2.65 + 0.02, 0.06, 4.3 / 2 - 0.55, 0, 0.25 + 2.1 - 0.01, P["silk"])
for s in (-1, 1):
    kit.box("foot", 1.0999999999999999, 2.12, 0.2, s * (4.3 / 2 + -0.15000000000000002), 0, 0.0, P["tin"])
kit.part_anchor("band", 4.3 / 2 - 0.55, 0, 0.25 + 2.1 + 0.4)
kit.part_anchor("die", -0.6, 0, 0.25 + 2.1 + 0.4)
kit.pin_anchor("A", -5.1 / 2, 0, -0.6)
kit.pin_anchor("K", 5.1 / 2, 0, -0.6)
kit.export()
