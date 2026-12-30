"""TPA2005D1 1.4 W class-D mono amplifier (MSOP-8 PowerPAD chip), MSOP-8-EP. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/MSOP-8-1EP_3x3mm_P0.65mm_EP1.68x1.88mm (exact). The body box is the nominal MSOP-8-EP size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['NSHUTDOWN', 'NC', 'INP', 'INN', 'VOP', 'VDD', 'GND', 'VON', 'PAD']
PADS = [(1, -2.15, 0.975, 1.45, 0.4), (2, -2.15, 0.325, 1.45, 0.4), (3, -2.15, -0.325, 1.45, 0.4), (4, -2.15, -0.975, 1.45, 0.4), (5, 2.15, -0.975, 1.45, 0.4), (6, 2.15, -0.325, 1.45, 0.4), (7, 2.15, 0.325, 1.45, 0.4), (8, 2.15, 0.975, 1.45, 0.4), (9, 0.0, -0.0, 1.68, 1.88)]
W, L, H = 3.0, 3.0, 0.95
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('TPA2005D1', 0.44, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 9:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
