"""Diodes Inc. KBP206GL-KBP210GL (DS43645), KBP package. Units: mm. Front view, leads down: + ~ ~ - from left to right.
Body 14.5 x 3.5 x 10.4 mm, lead pitch 3.81 mm, lead length 14.5 mm (outline table mid values)."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 14.5, 3.5, 10.4, 0, 0, 0, P["ic"], 0.1)
kit.box("mark", 5.0, 0.3, 1.0, 0, -1.75, 6.5, P["silk"])
kit.part_anchor("body", 0, -1.8, 7.5)
kit.part_anchor("die", 0, 0, 5.5)
for pid, x in (("PLUS", -5.715), ("AC1", -1.905), ("AC2", 1.905), ("MINUS", 5.715)):
    kit.box("lead_" + pid, 0.8, 0.45, 14.5, x, 0, -14.5, P["tin"])
    kit.pin_anchor(pid, x, 0, -16.5)
kit.export()
