"""Kingbright WP7113F3C datasheet, T-1 3/4 (5 mm) lamp. Units: mm. Lead spacing 2.54 mm (datasheet drawing). The lens, flange and internal die are approximate:
the drawing gives the outer dimensions only. Both leads are drawn at equal length (the drawing shows equal leads)."""
import kit
kit.start()
P = kit.palette()
lens = kit.glass("epoxy", (0.35, 0.03, 0.03), 0.5)
kit.cyl("flange", 2.9, 1.0, 0, 0, 0, lens, 48)
kit.cyl("body", 2.5, 5.2, 0, 0, 1.0, lens, 48)
kit.dome("tip", 2.5, 0, 0, 1.0 + 5.2, lens)
kit.box("anvil", 1.4, 0.5, 3.6, -0.9, 0, 0.4, P["steel"])
kit.box("die", 0.35, 0.35, 0.2, -0.9, 0, 4.2, kit.mat("die", (1, 0.3, 0.2), 0, .3))
kit.box("post", 0.8, 0.5, 3.6, 0.95, 0, 0.4, P["steel"])
kit.part_anchor("die", -0.9, 0, 4.4)
kit.part_anchor("lens", 0.0, 0, 1.0 + 5.2 + 0.0)
for x, nm, ln in ((-1.27, "K", 17.0), (1.27, "A", 17.0)):
    kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln + 0.6, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - 1.5)
kit.export()
