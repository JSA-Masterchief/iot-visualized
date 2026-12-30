"""XL6009 4 A boost/buck-boost converter (TO-263-5), TO-263-5. Units: mm, Z up. Lead pad centres and sizes and the tab pad are from KiCad Package_TO_SOT_SMD.pretty/TO-263-5_TabPin3 (exact);
the body box is nominal (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['GND', 'EN', 'SW', 'VIN', 'FB']
PADS = [(1, -7.65, 3.4, 4.6, 1.1), (2, -7.65, 1.7, 4.6, 1.1), (3, -7.65, -0.0, 4.6, 1.1), (4, -7.65, -1.7, 4.6, 1.1), (5, -7.65, -3.4, 4.6, 1.1)]
TABS = [(1.5, -0.0, 9.4, 10.8)]
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
for x, y, sx, sy in TABS:
    kit.box("tab", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", 10.0, 9.8, 4.4, 0.5, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.3, 0.03, 0.5 - 10.0/2 + 0.5, 9.8/2 - 0.6, 0.1 + 4.4, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('XL6009', 1.04, 0.5, 0, 0.1 + 4.4 + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
if len(PIN_IDS) > 5:
    kit.pin_anchor(PIN_IDS[5], TABS[0][0], TABS[0][1], 0.3)
kit.part_anchor("die", 0.5, 0, 0.1 + 4.4 + 1.0)
kit.part_anchor("notch", 0.5 - 10.0/2 + 0.5, 9.8/2 - 0.6, 0.1 + 4.4 + 0.2)
kit.export()
