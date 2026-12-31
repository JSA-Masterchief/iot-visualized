"""Vishay GBU8A-GBU8M (doc 88616), case GBU. Units: mm. Front view, leads down: - ~ ~ + from left to right; the + lead is next to the
bevelled corner. Body 22.1 wide x 18.5 tall x 3.4 thick, leads 17.8 mm long at 5.08 mm pitch (Vishay package outline, mid values)."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 22.1, 3.4, 18.5, 0, 0, 0, P["ic"], 0.12)
kit.box("mark", 8.0, 0.3, 1.2, 0, -1.7, 3.0, P["silk"])
kit.part_anchor("body", 0, -1.8, 12.0)
kit.part_anchor("die", 0, 0, 9.0)
for pid, x in (("MINUS", -7.62), ("AC1", -2.54), ("AC2", 2.54), ("PLUS", 7.62)):
    kit.box("lead_" + pid, 1.1, 0.55, 17.8, x, 0, -17.8, P["tin"])
    kit.pin_anchor(pid, x, 0, -19.8)
kit.export()
