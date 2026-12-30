"""onsemi MMBTA92LT1 / MMBTA93LT1 high-voltage PNP transistor, SOT-23 (MMBTA92LT1/D). Units: mm. Simplified SOT-23: pins 1 and 2 on the -Y side (left, right), pin 3 on the +Y side (centre).
Body 2.9 x 1.3 x 1.0 mm; lead pitch 1.9 mm between pins 1 and 2 and to pin 3 offset by 0.95 mm, approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 2.9, 1.3, 1.0, 0, 0, 0.1, P["ic"], 0.1)
kit.text('A92', 0.45, 0, 0, 1.12, P["silk"], 0)
kit.part_anchor("die", 0, 0, 1.9)
xs = [(-0.95, -1.5), (0.95, -1.5), (0.0, 1.5)]
for i, (x, y) in enumerate(xs):
    kit.box("lead", 0.45, 0.9, 0.12, x, y, 0.0, P["tin"])
    kit.pin_anchor(['B', 'E', 'C'][i], x, y * 1.6, 0.4)
kit.export()
