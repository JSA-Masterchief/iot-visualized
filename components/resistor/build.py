"""Carbon film resistor, 1/4 W (Yageo CFR-25), 220 Ohm. Units: mm.
Body 6.3 x 2.4 mm and 0.55 mm leads from the Yageo CFR datasheet; 10.16 mm bend spacing from KiCad
R_Axial_DIN0207. Band positions are approximate."""
import kit
kit.start()
P = kit.palette()
beige = kit.mat("beige", (0.78, 0.66, 0.48), 0, .6)
Z = 1.6
kit.axial("body", 6.3, 1.2, 10.16, Z, beige, P["tin"], 0.275)
for x, col in ((-2.1, (0.8, 0.05, 0.05)), (-1.2, (0.8, 0.05, 0.05)), (-0.3, (0.35, 0.18, 0.06)), (1.9, (0.85, 0.65, 0.2))):
    kit.band("band", x, 1.22, 0.55, Z, kit.mat(f"band{col}", col, 0.4 if col[0] > .8 and col[1] > .6 else 0, .5))
kit.part_anchor("bands", -1.2, 0, Z + 2.0)
kit.part_anchor("tolerance", 1.9, 0, Z + 2.0)
kit.pin_anchor("L1", -5.08, 0, -10.0)
kit.pin_anchor("L2", 5.08, 0, -10.0)
kit.export()
