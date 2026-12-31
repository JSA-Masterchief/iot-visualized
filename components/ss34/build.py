"""Vishay SS32-SS36 (doc 88751), SMC (DO-214AB). Units: mm. Body 6.6 x 6.0 x 2.4 mm and overall length 8.0 mm from the Vishay package outline (mid-range of the
dimension tolerances). The cathode end carries a pale stripe like the drawing's 'Cathode Band'."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 6.6, 6.0, 2.4, 0, 0, 0.25, P["ic"], 0.08)
kit.box("band", 0.6, 6.0 + 0.02, 0.06, 6.6 / 2 - 0.55, 0, 0.25 + 2.4 - 0.01, P["silk"])
for s in (-1, 1):
    kit.box("foot", 1.4000000000000001, 4.800000000000001, 0.2, s * (6.6 / 2 + 1.1102230246251565e-16), 0, 0.0, P["tin"])
kit.part_anchor("band", 6.6 / 2 - 0.55, 0, 0.25 + 2.4 + 0.4)
kit.part_anchor("die", -0.6, 0, 0.25 + 2.4 + 0.4)
kit.pin_anchor("A", -8.0 / 2, 0, -0.6)
kit.pin_anchor("K", 8.0 / 2, 0, -0.6)
kit.export()
