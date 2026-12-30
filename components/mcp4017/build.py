"""MCP4017 7-bit I2C digital rheostat (SC-70-6), SC-70-6. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_TO_SOT_SMD.pretty/SOT-363_SC-70-6 (exact). The body box is the nominal SC-70-6 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['VDD', 'VSS', 'SCL', 'SDA', 'B', 'W']
PADS = [(1, -0.8375, 0.65, 1.025, 0.35), (2, -0.8375, -0.0, 1.025, 0.35), (3, -0.8375, -0.65, 1.025, 0.35), (4, 0.8375, -0.65, 1.025, 0.35), (5, 0.8375, -0.0, 1.025, 0.35), (6, 0.8375, 0.65, 1.025, 0.35)]
W, L, H = 1.25, 2.0, 0.9
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('MCP4017', 0.24, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 6:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
