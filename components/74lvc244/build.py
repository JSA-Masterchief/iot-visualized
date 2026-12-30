"""SN74LVC244A octal buffer, 3-state (SOIC-20 wide, DW), SOIC-20W.
Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
Package_SO.pretty/SOIC-20W_7.5x12.8mm_P1.27mm.kicad_mod (exact). The body box is the nominal SOIC-20W size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
PIN_IDS = ['1OE', '1A1', '2Y4', '1A2', '2Y3', '1A3', '2Y2', '1A4', '2Y1', 'GND', '2A1', '1Y4', '2A2', '1Y3', '2A3', '1Y2', '2A4', '1Y1', '2OE', 'VCC']
P = kit.palette()
PADS = [(1, -4.65, 5.715, 2.05, 0.6), (2, -4.65, 4.445, 2.05, 0.6), (3, -4.65, 3.175, 2.05, 0.6), (4, -4.65, 1.905, 2.05, 0.6), (5, -4.65, 0.635, 2.05, 0.6), (6, -4.65, -0.635, 2.05, 0.6), (7, -4.65, -1.905, 2.05, 0.6), (8, -4.65, -3.175, 2.05, 0.6), (9, -4.65, -4.445, 2.05, 0.6), (10, -4.65, -5.715, 2.05, 0.6), (11, 4.65, -5.715, 2.05, 0.6), (12, 4.65, -4.445, 2.05, 0.6), (13, 4.65, -3.175, 2.05, 0.6), (14, 4.65, -1.905, 2.05, 0.6), (15, 4.65, -0.635, 2.05, 0.6), (16, 4.65, 0.635, 2.05, 0.6), (17, 4.65, 1.905, 2.05, 0.6), (18, 4.65, 3.175, 2.05, 0.6), (19, 4.65, 4.445, 2.05, 0.6), (20, 4.65, 5.715, 2.05, 0.6)]
W, L, H = 7.5, 12.8, 2.3
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('SN74LVC244A', 0.34, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
