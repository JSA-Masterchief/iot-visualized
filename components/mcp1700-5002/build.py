"""MCP1700 5.0 V LDO, SOT-23-3 (SMD). Units: mm.
Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
Package_TO_SOT_SMD.pretty/SOT-23-3.kicad_mod (exact); the body box is the nominal SOT-23 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['GND', 'VOUT', 'VIN']
PADS = [(1, -1.1375, 0.95, 1.325, 0.6), (2, -1.1375, -0.95, 1.325, 0.6), (3, 1.1375, 0.0, 1.325, 0.6)]
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", 1.6, 2.9, 1.1, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.15, 0.03, -1.6/2 + 0.2, 2.9/2 - 0.2, 0.1 + 1.1, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('MCP1700-5.0', 0.35, 0, 0, 0.1 + 1.1 + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + 1.1 + 1.0)
kit.part_anchor("notch", -1.6/2 + 0.2, 2.9/2 - 0.2, 0.1 + 1.1 + 0.2)
kit.export()
