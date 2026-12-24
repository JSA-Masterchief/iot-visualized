"""Aluminium electrolytic capacitor, 100 uF, radial, 6.3 mm diameter (Nichicon UVR). Units: mm.
Diameter and the 2.5 mm lead spacing from KiCad CP_Radial_D6.3mm_P2.50mm; height approximate."""
import kit
kit.start()
P = kit.palette()
sleeve = kit.mat("sleeve", (0.05, 0.12, 0.35), 0, .45)
H = 11.0
kit.cyl("can", 3.15, H, 0, 0, 0.5, sleeve, 64)
kit.cyl("top", 2.9, 0.06, 0, 0, H + 0.5, P["steel"], 48)
for a in (0, 1.0472, 2.0944):            # the vent: a stamped Y on top
    v = kit.box("vent", 0.18, 2.6, 0.05, 0, 0, H + 0.56, P["plastic"])
    v.rotation_euler[2] = a
stripe = kit.box("minus_stripe", 1.6, 0.4, H - 0.6, -1.25, -3.05, 0.8, kit.mat("stripe", (0.75, 0.78, 0.85), 0, .5))
for i in range(4):
    kit.text("-", 1.4, -1.25, -3.3, 2.5 + i * 2.2, P["ic"])
kit.part_anchor("stripe", -1.25, -3.6, H * 0.6)
kit.part_anchor("vent", 0, 0, H + 1.4)
for x, nm, ln in ((-1.25, "MINUS", 16.0), (1.25, "PLUS", 19.0)):
    kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln + 0.6, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - 1.5)
kit.export()
