"""Vishay NTCLE100E3103 10 kOhm NTC thermistor. Units: mm. Bead size and lead spacing approximate."""
import kit
kit.start()
P = kit.palette()
bead = kit.mat("epoxy_bead", (0.05, 0.05, 0.06), 0, .3)
kit.dome("bead_top", 1.7, 0, 0, 1.0, bead, 1.3)
kit.cyl("bead", 1.7, 1.0, 0, 0, 0.0, bead, 32)
kit.dome("bead_bottom", 1.7, 0, 0, 0.0, bead, 0.6).rotation_euler[0] = 3.1416
kit.box("ring", 3.6, 0.3, 0.2, 0, 0, 0.7, kit.mat("band_red", (0.7, 0.1, 0.05), 0, .5))
kit.part_anchor("bead", 0, 0, 4.0)
for x, nm in ((-1.25, "L1"), (1.25, "L2")):
    kit.box(f"lead_{nm}", 0.5, 0.5, 22.0, x, 0, -22.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -23.5)
kit.export()
