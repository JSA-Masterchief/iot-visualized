"""MCP1825S-3302 3.3 V 500 mA LDO (SOT-223-3), SOT-223. Units: mm, Z up. Lead pad centres and sizes and the tab pad are from KiCad Package_TO_SOT_SMD.pretty/SOT-223-3_TabPin2 (exact);
the body box is nominal (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['IN', 'GND', 'OUT']
PADS = [(1, -3.15, 2.3, 2.0, 1.5), (2, -3.15, -0.0, 2.0, 1.5), (3, -3.15, -2.3, 2.0, 1.5)]
TABS = [(3.15, -0.0, 2.0, 3.8)]
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
for x, y, sx, sy in TABS:
    kit.box("tab", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", 3.5, 6.5, 1.6, 0.0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.3, 0.03, 0.0 - 3.5/2 + 0.5, 6.5/2 - 0.6, 0.1 + 1.6, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('MCP1825S-3302', 0.46, 0.0, 0, 0.1 + 1.6 + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
if len(PIN_IDS) > 3:
    kit.pin_anchor(PIN_IDS[3], TABS[0][0], TABS[0][1], 0.3)
kit.part_anchor("die", 0.0, 0, 0.1 + 1.6 + 1.0)
kit.part_anchor("notch", 0.0 - 3.5/2 + 0.5, 6.5/2 - 0.6, 0.1 + 1.6 + 0.2)
kit.export()
