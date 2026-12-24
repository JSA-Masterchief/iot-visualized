"""Omron D2F ultra-subminiature basic switch, PCB straight terminals, general-purpose pin plunger. Units: mm.
Terminal row C, NO, NC at 5.08 mm pitch and the 12.8 x 5.8 mm footprint from the Omron Terminals/Appearances
drawing. The middle terminal is NO, from the front view labels. Body height, plunger and the pin length
(drawing gives 3.5 mm below the body) are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 12.8, 5.8, 6.5, 0, 0, 1.5, kit.mat("body", (0.05, 0.05, 0.05), 0, .45), 0.2)
kit.box("plunger_base", 2.0, 2.0, 1.0, 0, 0, 8.0, kit.mat("plunger", (0.85, 0.85, 0.82), 0, .5))
kit.cyl("plunger", 1.0, 1.0, 0, 0, 9.0, kit.mat("plunger", (0.85, 0.85, 0.82), 0, .5), 24)
kit.box("contacts", 6.0, 2.0, 1.0, 0, 0, 4.0, P["tin"])
kit.part_anchor("body", 0, 0, 8.0)
kit.part_anchor("plunger", 0, 0, 10.0)
kit.part_anchor("contacts", 0, 0, 4.5)
for x, nm in ((-5.08, "C"), (0.0, "NO"), (5.08, "NC")):
    kit.box(f"pin_{nm}", 0.4, 0.4, 4.0, x, 0, -2.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -2.5)
kit.export()
