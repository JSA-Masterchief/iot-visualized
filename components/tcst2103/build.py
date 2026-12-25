"""Vishay TCST2103 transmissive optical sensor, leaded (through-hole) package. Units: mm.
Body 24.5 x 6.3 mm, 10.8 mm body height and 3.1 mm slot gap from the Vishay package drawing (6.550-5040.01-4).
Lead positions: 7.6 mm between the LED pair and the phototransistor pair, 2.54 mm between the two pins on each side,
from the drawing and the bottom-view labels. The slot arms, the flange and the lead length (drawn as 7.8 mm below the flange)
are approximate: the drawing gives the lead length only in the front view."""
import kit
kit.start()
P = kit.palette()
blk = kit.mat("housing_black", (0.02, 0.02, 0.025), 0, .6)
kit.box("flange", 24.5, 6.3, 3.3, 0, 0, 7.8, blk, 0.3)
kit.box("arm_led", 4.4, 6.3, 7.5, -3.75, 0, 11.1, blk, 0.3)
kit.box("arm_det", 4.4, 6.3, 7.5, 3.75, 0, 11.1, blk, 0.3)
kit.box("ir_led", 1.0, 1.6, 1.6, -1.8, 0, 14.0, kit.mat("ir_led", (0.2, 0.02, 0.02), 0, .3), 0.2)
kit.box("phototransistor", 1.0, 1.6, 1.6, 1.8, 0, 14.0, kit.mat("photo", (0.05, 0.05, 0.06), 0, .4), 0.2)
for x, y, nm in ((-3.8, 1.27, "A"), (-3.8, -1.27, "K"), (3.8, 1.27, "E"), (3.8, -1.27, "C")):
    kit.box(f"lead_{nm}", 0.4, 0.4, 7.8, x, y, 0, P["tin"])
    kit.pin_anchor(nm, x, y, -0.5)
kit.part_anchor("ir_led", -1.8, 0, 14.0)
kit.part_anchor("phototransistor", 1.8, 0, 14.0)
kit.part_anchor("housing", 0, 0, 18.6)
kit.export()
