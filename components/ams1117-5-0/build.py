"""AMS1117-5.0 5.0 V fixed LDO, SOT-223 (SMD).
Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
Package_TO_SOT_SMD.pretty/SOT-223-3_TabPin2.kicad_mod (exact); the body box is the nominal SOT-223 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['GND', 'VOUT', 'VIN']
PADS = [(1, -3.15, 2.3, 2.0, 1.5), (2, -3.15, 0.0, 2.0, 1.5), (3, -3.15, -2.3, 2.0, 1.5)]
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("tab", 2.0, 3.8, 0.1, 3.15, 0.0, 0.0, P["tin"])
kit.box("body", 3.5, 6.5, 1.6, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -3.5/2 + 0.2, 6.5/2 - 0.3, 0.1 + 1.6, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('AMS1117-5.0', 0.9, 0, 0, 0.1 + 1.6 + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + 1.6 + 1.0)
kit.part_anchor("notch", -3.5/2 + 0.2, 6.5/2 - 0.3, 0.1 + 1.6 + 0.2)
kit.part_anchor("tab", 3.15, 0.0, 0.1 + 0.3)
kit.export()
