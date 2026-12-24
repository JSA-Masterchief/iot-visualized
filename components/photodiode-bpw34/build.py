"""Vishay BPW34 PIN photodiode. Units: mm. Body size and lead spacing approximate (flat 2-lead package)."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 5.4, 4.3, 3.2, 0, 0, 0, kit.glass("clear_epoxy", (0.85, 0.85, 0.8), 0.55), 0.2)
kit.box("chip", 2.75, 2.75, 0.3, 0, 0.2, 2.0, kit.mat("silicon", (0.12, 0.14, 0.25), 0.3, .25))
kit.box("frame", 5.0, 0.6, 0.3, 0, -1.6, 1.6, P["steel"])
kit.part_anchor("chip", 0, 0.2, 3.8)
for x, nm in ((-2.5, "A"), (2.5, "K")):
    kit.box(f"lead_{nm}", 0.5, 0.3, 14.0, x, -1.6, -14.0, P["tin"])
    kit.pin_anchor(nm, x, -1.6, -15.5)
kit.export()
