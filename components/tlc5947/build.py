"""TLC5947 24-channel 12-bit PWM LED driver (HTSSOP-32), HTSSOP-32. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/HTSSOP-32-1EP_6.1x11mm_P0.65mm_EP5.2x11mm_Mask4.11x4.36mm (exact). The body box is the nominal HTSSOP-32 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['GND', 'BLANK', 'SCLK', 'SIN', 'OUT0', 'OUT1', 'OUT2', 'OUT3', 'OUT4', 'OUT5', 'OUT6', 'OUT7', 'OUT8', 'OUT9', 'OUT10', 'OUT11', 'OUT12', 'OUT13', 'OUT14', 'OUT15', 'OUT16', 'OUT17', 'OUT18', 'OUT19', 'OUT20', 'OUT21', 'OUT22', 'OUT23', 'SOUT', 'XLAT', 'IREF', 'VCC']
PADS = [(1, -3.65, 4.875, 1.2, 0.4), (2, -3.65, 4.225, 1.2, 0.4), (3, -3.65, 3.575, 1.2, 0.4), (4, -3.65, 2.925, 1.2, 0.4), (5, -3.65, 2.275, 1.2, 0.4), (6, -3.65, 1.625, 1.2, 0.4), (7, -3.65, 0.975, 1.2, 0.4), (8, -3.65, 0.325, 1.2, 0.4), (9, -3.65, -0.325, 1.2, 0.4), (10, -3.65, -0.975, 1.2, 0.4), (11, -3.65, -1.625, 1.2, 0.4), (12, -3.65, -2.275, 1.2, 0.4), (13, -3.65, -2.925, 1.2, 0.4), (14, -3.65, -3.575, 1.2, 0.4), (15, -3.65, -4.225, 1.2, 0.4), (16, -3.65, -4.875, 1.2, 0.4), (17, 3.65, -4.875, 1.2, 0.4), (18, 3.65, -4.225, 1.2, 0.4), (19, 3.65, -3.575, 1.2, 0.4), (20, 3.65, -2.925, 1.2, 0.4), (21, 3.65, -2.275, 1.2, 0.4), (22, 3.65, -1.625, 1.2, 0.4), (23, 3.65, -0.975, 1.2, 0.4), (24, 3.65, -0.325, 1.2, 0.4), (25, 3.65, 0.325, 1.2, 0.4), (26, 3.65, 0.975, 1.2, 0.4), (27, 3.65, 1.625, 1.2, 0.4), (28, 3.65, 2.275, 1.2, 0.4), (29, 3.65, 2.925, 1.2, 0.4), (30, 3.65, 3.575, 1.2, 0.4), (31, 3.65, 4.225, 1.2, 0.4), (32, 3.65, 4.875, 1.2, 0.4), (33, 0.0, -0.0, 5.2, 11.0)]
W, L, H = 6.1, 11.0, 1.1
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('TLC5947', 1.16, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 32:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
