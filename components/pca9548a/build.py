"""PCA9548A I2C multiplexer (8 channels).
Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
TSSOP-24_4.4x7.8mm_P0.65mm (exact). The body box is the nominal TSSOP-24 outline (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['A0', 'A1', 'RESET', 'SD0', 'SC0', 'SD1', 'SC1', 'SD2', 'SC2', 'SD3', 'SC3', 'GND', 'SD4', 'SC4', 'SD5', 'SC5', 'SD6', 'SC6', 'SD7', 'SC7', 'A2', 'SCL', 'SDA', 'VCC']
PADS = [(1, -2.8625, -3.575, 1.475, 0.4), (2, -2.8625, -2.925, 1.475, 0.4), (3, -2.8625, -2.275, 1.475, 0.4), (4, -2.8625, -1.625, 1.475, 0.4), (5, -2.8625, -0.975, 1.475, 0.4), (6, -2.8625, -0.325, 1.475, 0.4), (7, -2.8625, 0.325, 1.475, 0.4), (8, -2.8625, 0.975, 1.475, 0.4), (9, -2.8625, 1.625, 1.475, 0.4), (10, -2.8625, 2.275, 1.475, 0.4), (11, -2.8625, 2.925, 1.475, 0.4), (12, -2.8625, 3.575, 1.475, 0.4), (13, 2.8625, 3.575, 1.475, 0.4), (14, 2.8625, 2.925, 1.475, 0.4), (15, 2.8625, 2.275, 1.475, 0.4), (16, 2.8625, 1.625, 1.475, 0.4), (17, 2.8625, 0.975, 1.475, 0.4), (18, 2.8625, 0.325, 1.475, 0.4), (19, 2.8625, -0.325, 1.475, 0.4), (20, 2.8625, -0.975, 1.475, 0.4), (21, 2.8625, -1.625, 1.475, 0.4), (22, 2.8625, -2.275, 1.475, 0.4), (23, 2.8625, -2.925, 1.475, 0.4), (24, 2.8625, -3.575, 1.475, 0.4)]
W, L, H = 4.4, 7.8, 1.1
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -2.061, -3.039, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('PCA9548A', 0.9, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -2.061, -3.039, 0.1 + H + 0.2)
kit.export()
