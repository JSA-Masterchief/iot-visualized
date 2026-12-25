"""Bourns MF-R010 PTC resettable fuse, radial leaded. Units: mm.
Body diameter 7.4 mm max, height 12.7 mm max, lead spacing 5.1 mm (+/- 0.7), 7.6 mm minimum lead length and 0.51 mm leads,
from the Bourns MF-R product dimension table. The disc is modelled as a 3.1 mm thick cylinder above the 7.6 mm of leads."""
import kit
kit.start()
P = kit.palette()
blk = kit.mat("ptc_coating", (0.3, 0.3, 0.32), 0, .6)
kit.cyl("disc", 3.7, 3.1, 0, 0, 7.6, blk, 40)
kit.part_anchor("ptc", 0, 0, 9.2)
for x, nm in ((-2.55, "P1"), (2.55, "P2")):
    kit.cyl(f"lead_{nm}", 0.255, 7.6, x, 0, 0, P["tin"], 12)
    kit.pin_anchor(nm, x, 0, -0.5)
kit.export()
