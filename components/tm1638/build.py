"""TM1638 LED driver and key scan (SOP-28), SOIC-28W. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/SOIC-28W_7.5x17.9mm_P1.27mm (exact). The body box is the nominal SOIC-28W size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['K1', 'K2', 'K3', 'VDD_A', 'SEG1', 'SEG2', 'SEG3', 'SEG4', 'SEG5', 'SEG6', 'SEG7', 'SEG8', 'SEG9', 'SEG10', 'VDD_B', 'GRID8', 'GRID7', 'GND_A', 'GRID6', 'GRID5', 'GRID4', 'GRID3', 'GRID2', 'GRID1', 'GND_B', 'DIO', 'CLK', 'STB']
PADS = [(1, -4.65, 8.255, 2.05, 0.6), (2, -4.65, 6.985, 2.05, 0.6), (3, -4.65, 5.715, 2.05, 0.6), (4, -4.65, 4.445, 2.05, 0.6), (5, -4.65, 3.175, 2.05, 0.6), (6, -4.65, 1.905, 2.05, 0.6), (7, -4.65, 0.635, 2.05, 0.6), (8, -4.65, -0.635, 2.05, 0.6), (9, -4.65, -1.905, 2.05, 0.6), (10, -4.65, -3.175, 2.05, 0.6), (11, -4.65, -4.445, 2.05, 0.6), (12, -4.65, -5.715, 2.05, 0.6), (13, -4.65, -6.985, 2.05, 0.6), (14, -4.65, -8.255, 2.05, 0.6), (15, 4.65, -8.255, 2.05, 0.6), (16, 4.65, -6.985, 2.05, 0.6), (17, 4.65, -5.715, 2.05, 0.6), (18, 4.65, -4.445, 2.05, 0.6), (19, 4.65, -3.175, 2.05, 0.6), (20, 4.65, -1.905, 2.05, 0.6), (21, 4.65, -0.635, 2.05, 0.6), (22, 4.65, 0.635, 2.05, 0.6), (23, 4.65, 1.905, 2.05, 0.6), (24, 4.65, 3.175, 2.05, 0.6), (25, 4.65, 4.445, 2.05, 0.6), (26, 4.65, 5.715, 2.05, 0.6), (27, 4.65, 6.985, 2.05, 0.6), (28, 4.65, 8.255, 2.05, 0.6)]
W, L, H = 7.5, 17.9, 2.3
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('TM1638', 1.67, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 28:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
