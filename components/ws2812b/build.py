"""Worldsemi WS2812B, 5050 package (5.0 x 5.0 mm). Units: mm. Height and internal layout approximate; pin order from the datasheet."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 5.0, 5.0, 1.0, 0, 0, 0, kit.mat("white_body", (0.92, 0.92, 0.9), 0, .4), 0.1)
kit.cyl("cup", 1.9, 0.6, 0, 0, 1.0, kit.glass("resin", (0.95, 0.92, 0.85), 0.5), 48)
kit.box("ic", 1.0, 1.0, 0.1, 0.7, 0.6, 1.02, P["ic"])
for x, col in ((-0.7, (1, .1, .1)), (-0.7, (.1, 1, .2)), (-0.2, (.15, .3, 1))):
    pass
kit.box("led_r", 0.4, 0.4, 0.1, -0.7, 0.7, 1.02, kit.mat("r", (1, .1, .1), 0, .3))
kit.box("led_g", 0.4, 0.4, 0.1, -0.7, 0.0, 1.02, kit.mat("g", (.1, 1, .2), 0, .3))
kit.box("led_b", 0.4, 0.4, 0.1, -0.7, -0.7, 1.02, kit.mat("b", (.15, .3, 1), 0, .3))
kit.box("corner_mark", 0.6, 0.6, 0.02, -2.2, -2.2, 1.0, kit.mat("mark", (0.3, 0.3, 0.3), 0, .5))
kit.part_anchor("driver", 0.7, 0.6, 2.4)
kit.part_anchor("leds", -0.7, 0.0, 2.4)
pads = {"VDD": (-2.45, 1.6), "DOUT": (-2.45, -1.6), "VSS": (2.45, -1.6), "DIN": (2.45, 1.6)}
for nm, (x, y) in pads.items():
    kit.box(f"pad_{nm}", 0.8, 1.0, 0.1, x, y, -0.05, P["tin"])
    kit.pin_anchor(nm, x + (-2.6 if x < 0 else 2.6), y, 0.3)
kit.export()
