"""LMV324 quad low-voltage rail-to-rail op amp (SOIC-14), SOIC-14. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/SOIC-14_3.9x8.7mm_P1.27mm (exact). The body box is the nominal SOIC-14 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['OUT1', 'IN1N', 'IN1P', 'VCC', 'IN2P', 'IN2N', 'OUT2', 'OUT3', 'IN3N', 'IN3P', 'GND', 'IN4P', 'IN4N', 'OUT4']
PADS = [(1, -2.475, 3.81, 1.95, 0.6), (2, -2.475, 2.54, 1.95, 0.6), (3, -2.475, 1.27, 1.95, 0.6), (4, -2.475, -0.0, 1.95, 0.6), (5, -2.475, -1.27, 1.95, 0.6), (6, -2.475, -2.54, 1.95, 0.6), (7, -2.475, -3.81, 1.95, 0.6), (8, 2.475, -3.81, 1.95, 0.6), (9, 2.475, -2.54, 1.95, 0.6), (10, 2.475, -1.27, 1.95, 0.6), (11, 2.475, -0.0, 1.95, 0.6), (12, 2.475, 1.27, 1.95, 0.6), (13, 2.475, 2.54, 1.95, 0.6), (14, 2.475, 3.81, 1.95, 0.6)]
W, L, H = 3.9, 8.65, 1.6
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('LMV324', 0.87, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 14:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
