"""Vishay TSAL6200 940 nm IR emitter, 5 mm (T-1 3/4). Units: mm. Lead spacing 2.54 mm from KiCad LED_D5.0mm; body height approximate."""
import kit
kit.start()
P = kit.palette()
ep = kit.glass("epoxy_blue", (0.35, 0.4, 0.95), 0.45)
kit.cyl("flange", 2.9, 1.0, 0, 0, 0, ep, 48)
kit.cyl("body", 2.5, 5.6, 0, 0, 1.0, ep, 48)
kit.dome("tip", 2.5, 0, 0, 6.6, ep)
kit.box("anvil", 1.4, 0.5, 4.4, -0.9, 0, 0.4, P["steel"])
kit.box("die", 0.4, 0.4, 0.2, -0.9, 0, 4.8, kit.mat("die_ir", (0.3, 0.05, 0.1), 0, .3))
kit.box("post", 0.8, 0.5, 4.2, 0.95, 0, 0.4, P["steel"])
kit.part_anchor("die", -0.9, 0, 6.6)
kit.part_anchor("lens", 0, 0, 9.3)
for x, nm, ln in ((-1.27, "K", 17.0), (1.27, "A", 19.0)):
    kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln + 0.6, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - 1.5)
kit.export()
