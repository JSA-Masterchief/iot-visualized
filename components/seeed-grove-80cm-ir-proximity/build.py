"""Seeed Grove 80 cm infrared proximity sensor (GP2Y0A21YK). Units: mm. Z up. Body size approximate (wiki gives none)."""
import kit, fam
kit.start()
P = kit.palette()
kit.box("body", 40.0, 14.0, 14.0, 0, 0, 7.0, P["ic"], 0.2)
kit.box("lens_emit", 6.0, 6.0, 1.0, -8, 0, 14.5, P["white"], 0.2)
kit.box("lens_recv", 6.0, 6.0, 1.0, 8, 0, 14.5, P["white"], 0.2)
kit.box("jst_housing", 5.0, 4.0, 3.0, 0, -12, 3.0, P["white"], 0.2)
for i, pid in enumerate(["GND", "VCC", "SIG"]):
    x = -2.0 + 2.0 * i
    kit.box("jst_pin", 0.5, 0.5, 3.0, x, -12, 3.0, P["gold"], 0.05)
    kit.pin_anchor(pid, x, -15.0, 1.5)
kit.part_anchor("ir", 0, 0, 15.5)
kit.export()
