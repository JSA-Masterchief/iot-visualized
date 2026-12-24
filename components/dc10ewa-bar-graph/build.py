"""Kingbright DC10EWA 10-segment bar graph, high efficiency red, gray face. Units: mm.
Body 25.4 x 10.16 x 8.0 mm, 2.54 mm pin pitch, pin rows 7.5 mm apart, and the 20 pins from the Kingbright drawing.
Pin 1 is at the anode-mark corner (bottom left in the drawing), the top row runs pins 20 to 11 left to right.
Segment bar shapes are approximate."""
import kit
kit.start()
P = kit.palette()
gray = kit.mat("face", (0.55, 0.55, 0.55), 0, .5)
kit.box("body", 25.4, 10.16, 8.0, 0, 0, 0, gray, 0.2)
red = kit.mat("seg_red", (0.9, 0.2, 0.05), 0.3, .4)
for n in range(10):
    x = (n - 4.5) * 2.54
    kit.box(f"seg_{n + 1}", 1.8, 5.08, 0.1, x, 0, 8.0, red)
kit.part_anchor("segments", 0, 0, 8.2)
for n in range(10):
    x = (n - 4.5) * 2.54
    kit.box(f"pin_P{n + 1}", 0.5, 0.5, 4.0, x, -3.75, -4.0, P["tin"])
    kit.pin_anchor(f"P{n + 1}", x, -3.75, -4.5)
    kit.box(f"pin_P{20 - n}", 0.5, 0.5, 4.0, x, 3.75, -4.0, P["tin"])
    kit.pin_anchor(f"P{20 - n}", x, 3.75, -4.5)
kit.export()
