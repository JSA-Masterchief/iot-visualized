"""DRV8833 dual H-bridge motor driver (HTSSOP-16 chip), HTSSOP-16. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm_ThermalVias (exact). The body box is the nominal HTSSOP-16 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['NSLEEP', 'AOUT1', 'AISEN', 'AOUT2', 'BOUT2', 'BISEN', 'BOUT1', 'NFAULT', 'BIN1', 'BIN2', 'VCP', 'VM', 'GND', 'VINT', 'AIN2', 'AIN1', 'PPAD']
PADS = [(1, -2.8625, 2.275, 1.575, 0.4), (2, -2.8625, 1.625, 1.575, 0.4), (3, -2.8625, 0.975, 1.575, 0.4), (4, -2.8625, 0.325, 1.575, 0.4), (5, -2.8625, -0.325, 1.575, 0.4), (6, -2.8625, -0.975, 1.575, 0.4), (7, -2.8625, -1.625, 1.575, 0.4), (8, -2.8625, -2.275, 1.575, 0.4), (9, 2.8625, -2.275, 1.575, 0.4), (10, 2.8625, -1.625, 1.575, 0.4), (11, 2.8625, -0.975, 1.575, 0.4), (12, 2.8625, -0.325, 1.575, 0.4), (13, 2.8625, 0.325, 1.575, 0.4), (14, 2.8625, 0.975, 1.575, 0.4), (15, 2.8625, 1.625, 1.575, 0.4), (16, 2.8625, 2.275, 1.575, 0.4), (17, 0.0, -0.0, 2.5, 4.1)]
W, L, H = 4.4, 5.0, 1.1
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('DRV8833', 0.84, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 17:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
