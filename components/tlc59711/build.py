"""TLC59711 12-channel 16-bit PWM LED driver (HTSSOP-20), HTSSOP-20. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm_Mask2.96x2.96mm (exact). The body box is the nominal HTSSOP-20 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['IREF', 'GND', 'OUTR0', 'OUTG0', 'OUTB0', 'OUTR1', 'OUTG1', 'OUTB1', 'SDTI', 'SCKI', 'SCKO', 'SDTO', 'OUTR2', 'OUTG2', 'OUTB2', 'OUTR3', 'OUTG3', 'OUTB3', 'VCC', 'VREG']
PADS = [(1, -2.8625, 2.925, 1.575, 0.4), (2, -2.8625, 2.275, 1.575, 0.4), (3, -2.8625, 1.625, 1.575, 0.4), (4, -2.8625, 0.975, 1.575, 0.4), (5, -2.8625, 0.325, 1.575, 0.4), (6, -2.8625, -0.325, 1.575, 0.4), (7, -2.8625, -0.975, 1.575, 0.4), (8, -2.8625, -1.625, 1.575, 0.4), (9, -2.8625, -2.275, 1.575, 0.4), (10, -2.8625, -2.925, 1.575, 0.4), (11, 2.8625, -2.925, 1.575, 0.4), (12, 2.8625, -2.275, 1.575, 0.4), (13, 2.8625, -1.625, 1.575, 0.4), (14, 2.8625, -0.975, 1.575, 0.4), (15, 2.8625, -0.325, 1.575, 0.4), (16, 2.8625, 0.325, 1.575, 0.4), (17, 2.8625, 0.975, 1.575, 0.4), (18, 2.8625, 1.625, 1.575, 0.4), (19, 2.8625, 2.275, 1.575, 0.4), (20, 2.8625, 2.925, 1.575, 0.4), (21, 0.0, -0.0, 3.4, 6.5)]
W, L, H = 4.4, 6.5, 1.1
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('TLC59711', 0.73, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 20:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
