"""A4988 stepper motor driver (QFN-28 chip), QFN-28. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_DFN_QFN.pretty/QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm (exact). The body box is the nominal QFN-28 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['OUT2B', 'ENABLE', 'GND1', 'CP1', 'CP2', 'VCP', 'NC1', 'VREG', 'MS1', 'MS2', 'MS3', 'RESET', 'ROSC', 'SLEEP', 'VDD', 'STEP', 'REF', 'GND2', 'DIR', 'NC2', 'OUT1B', 'VBB1', 'SENSE1', 'OUT1A', 'NC3', 'OUT2A', 'SENSE2', 'VBB2', 'PAD']
PADS = [(1, -2.45, 1.5, 0.8, 0.25), (2, -2.45, 1.0, 0.8, 0.25), (3, -2.45, 0.5, 0.8, 0.25), (4, -2.45, -0.0, 0.8, 0.25), (5, -2.45, -0.5, 0.8, 0.25), (6, -2.45, -1.0, 0.8, 0.25), (7, -2.45, -1.5, 0.8, 0.25), (8, -1.5, -2.45, 0.25, 0.8), (9, -1.0, -2.45, 0.25, 0.8), (10, -0.5, -2.45, 0.25, 0.8), (11, 0.0, -2.45, 0.25, 0.8), (12, 0.5, -2.45, 0.25, 0.8), (13, 1.0, -2.45, 0.25, 0.8), (14, 1.5, -2.45, 0.25, 0.8), (15, 2.45, -1.5, 0.8, 0.25), (16, 2.45, -1.0, 0.8, 0.25), (17, 2.45, -0.5, 0.8, 0.25), (18, 2.45, -0.0, 0.8, 0.25), (19, 2.45, 0.5, 0.8, 0.25), (20, 2.45, 1.0, 0.8, 0.25), (21, 2.45, 1.5, 0.8, 0.25), (22, 1.5, 2.45, 0.25, 0.8), (23, 1.0, 2.45, 0.25, 0.8), (24, 0.5, 2.45, 0.25, 0.8), (25, 0.0, 2.45, 0.25, 0.8), (26, -0.5, 2.45, 0.25, 0.8), (27, -1.0, 2.45, 0.25, 0.8), (28, -1.5, 2.45, 0.25, 0.8), (29, 0.0, -0.0, 3.35, 3.35)]
W, L, H = 5.0, 5.0, 0.8
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('A4988', 1.2, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 29:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
