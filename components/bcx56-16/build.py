"""Nexperia BCX56 series (Rev 13), SOT89 (SC-62). Units: mm. Body 4.5 x 2.5 x 1.5 mm and 1.5 mm lead pitch (ordering table);
the drawing shows pins 3, 2, 1 left to right; the middle lead is the collector and joins the tab at the top. Pad shape simplified."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 4.5, 2.5, 1.5, 0, 0.3, 0.2, P["ic"], 0.1)
kit.box("tab", 1.8, 0.9, 0.25, 0, 1.85, 0.2, P["tin"])
kit.text('BL', 0.6, 0, 0.3, 1.72, P["silk"], 0)
kit.part_anchor("die", 0, 0.3, 2.4)
kit.part_anchor("tab", 0, 2.0, 0.9)
for pid, x in (("B", -1.5), ("C", 0.0), ("E", 1.5)):
    kit.box("lead_" + pid, 0.5 if pid != "C" else 0.9, 1.5, 0.2, x, -2.2, 0.0, P["tin"])
    kit.pin_anchor(pid, x, -2.8, 0.4)
kit.export()
