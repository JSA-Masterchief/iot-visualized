"""CH9102F USB to serial bridge (QFN-24), QFN-24. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_DFN_QFN.pretty/QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm (exact). The body box is the nominal QFN-24 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['RI', 'GND', 'UDP', 'UDM', 'VIO', 'V3', 'VDD5', 'VBUS', 'RST', 'ACT', 'WAKEUP', 'TNOW', 'RXS', 'TXS', 'SUSPENDN', 'GPIO4', 'SUSPEND', 'CTS', 'RTS', 'RXD', 'TXD', 'DSR', 'DTR', 'DCD']
PADS = [(1, -1.9375, 1.25, 0.825, 0.25), (2, -1.9375, 0.75, 0.825, 0.25), (3, -1.9375, 0.25, 0.825, 0.25), (4, -1.9375, -0.25, 0.825, 0.25), (5, -1.9375, -0.75, 0.825, 0.25), (6, -1.9375, -1.25, 0.825, 0.25), (7, -1.25, -1.9375, 0.25, 0.825), (8, -0.75, -1.9375, 0.25, 0.825), (9, -0.25, -1.9375, 0.25, 0.825), (10, 0.25, -1.9375, 0.25, 0.825), (11, 0.75, -1.9375, 0.25, 0.825), (12, 1.25, -1.9375, 0.25, 0.825), (13, 1.9375, -1.25, 0.825, 0.25), (14, 1.9375, -0.75, 0.825, 0.25), (15, 1.9375, -0.25, 0.825, 0.25), (16, 1.9375, 0.25, 0.825, 0.25), (17, 1.9375, 0.75, 0.825, 0.25), (18, 1.9375, 1.25, 0.825, 0.25), (19, 1.25, 1.9375, 0.25, 0.825), (20, 0.75, 1.9375, 0.25, 0.825), (21, 0.25, 1.9375, 0.25, 0.825), (22, -0.25, 1.9375, 0.25, 0.825), (23, -0.75, 1.9375, 0.25, 0.825), (24, -1.25, 1.9375, 0.25, 0.825), (25, 0.0, -0.0, 2.6, 2.6)]
W, L, H = 4.0, 4.0, 0.8
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('CH9102F', 0.76, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 24:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
