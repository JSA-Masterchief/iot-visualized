"""PCA9557 I/O expander (8 pins).
Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
SOIC-16_3.9x9.9mm_P1.27mm (exact). The body box is the nominal SOIC-16 outline (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['SCL', 'SDA', 'A0', 'A1', 'A2', 'P0', 'P1', 'GND', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'RESET', 'VCC']
PADS = [(1, -2.475, -4.445, 1.95, 0.6), (2, -2.475, -3.175, 1.95, 0.6), (3, -2.475, -1.905, 1.95, 0.6), (4, -2.475, -0.635, 1.95, 0.6), (5, -2.475, 0.635, 1.95, 0.6), (6, -2.475, 1.905, 1.95, 0.6), (7, -2.475, 3.175, 1.95, 0.6), (8, -2.475, 4.445, 1.95, 0.6), (9, 2.475, 4.445, 1.95, 0.6), (10, 2.475, 3.175, 1.95, 0.6), (11, 2.475, 1.905, 1.95, 0.6), (12, 2.475, 0.635, 1.95, 0.6), (13, 2.475, -0.635, 1.95, 0.6), (14, 2.475, -1.905, 1.95, 0.6), (15, 2.475, -3.175, 1.95, 0.6), (16, 2.475, -4.445, 1.95, 0.6)]
W, L, H = 3.9, 9.9, 1.6
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -1.782, -3.778, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('PCA9557', 0.9, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -1.782, -3.778, 0.1 + H + 0.2)
kit.export()
