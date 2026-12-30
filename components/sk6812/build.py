"""SK6812 addressable RGB LED (5050, 4-pin). Units: mm, Z up, top view. Pad centres and sizes: read from the datasheet's top-view drawing (page 3): a 5.0 mm body with two pads on each side; the pad size and spacing are estimated from the drawing's proportions and are approximate. The body box is the nominal size (approximate)."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['VSS', 'DIN', 'VDD', 'DOUT']
PADS = [(1, 2.55, -1.5, 0.7, 0.9), (2, 2.55, 1.5, 0.7, 0.9), (3, -2.55, 1.5, 0.7, 0.9), (4, -2.55, -1.5, 0.7, 0.9)]
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", 5.0, 5.0, 1.5, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.05)
kit.cyl("pin1_dot", 0.12, 0.03, 2.0, -2.0, 0.1 + 1.5, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('SK6812', 0.5, 0, 0, 0.1 + 1.5 + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + 1.5 + 1.0)
kit.part_anchor("notch", 2.0, -2.0, 0.1 + 1.5 + 0.2)
kit.export()
