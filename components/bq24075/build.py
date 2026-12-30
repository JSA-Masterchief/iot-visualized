"""BQ24075 1.5 A Li-ion charger with power path (VQFN-16), QFN-16. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_DFN_QFN.pretty/QFN-16-1EP_3x3mm_P0.5mm_EP1.9x1.9mm (exact). The body box is the nominal QFN-16 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['TS', 'BAT_A', 'BAT_B', 'CE', 'EN2', 'EN1', 'PGOOD', 'VSS', 'CHG', 'OUT_A', 'OUT_B', 'ILIM', 'IN', 'TMR', 'SYSOFF', 'ISET']
PADS = [(1, -1.5125, 0.75, 0.675, 0.25), (2, -1.5125, 0.25, 0.675, 0.25), (3, -1.5125, -0.25, 0.675, 0.25), (4, -1.5125, -0.75, 0.675, 0.25), (5, -0.75, -1.5125, 0.25, 0.675), (6, -0.25, -1.5125, 0.25, 0.675), (7, 0.25, -1.5125, 0.25, 0.675), (8, 0.75, -1.5125, 0.25, 0.675), (9, 1.5125, -0.75, 0.675, 0.25), (10, 1.5125, -0.25, 0.675, 0.25), (11, 1.5125, 0.25, 0.675, 0.25), (12, 1.5125, 0.75, 0.675, 0.25), (13, 0.75, 1.5125, 0.25, 0.675), (14, 0.25, 1.5125, 0.25, 0.675), (15, -0.25, 1.5125, 0.25, 0.675), (16, -0.75, 1.5125, 0.25, 0.675), (17, 0.0, -0.0, 1.9, 1.9)]
W, L, H = 3.0, 3.0, 0.8
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('BQ24075', 0.57, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 16:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
