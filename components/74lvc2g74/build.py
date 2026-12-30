"""SN74LVC2G74 single D flip-flop with clear and preset (VSSOP-8, DCU), VSSOP-8.
Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
Package_SO.pretty/VSSOP-8_2.3x2mm_P0.5mm.kicad_mod (exact). The body box is the nominal VSSOP-8 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
PIN_IDS = ['CLK', 'D', 'QBAR', 'GND', 'Q', 'CLR', 'PRE', 'VCC']
P = kit.palette()
PADS = [(1, -1.4, 0.75, 1.25, 0.35), (2, -1.4, 0.25, 1.25, 0.35), (3, -1.4, -0.25, 1.25, 0.35), (4, -1.4, -0.75, 1.25, 0.35), (5, 1.4, -0.75, 1.25, 0.35), (6, 1.4, -0.25, 1.25, 0.35), (7, 1.4, 0.25, 1.25, 0.35), (8, 1.4, 0.75, 1.25, 0.35)]
W, L, H = 2.0, 2.1, 0.9
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('SN74LVC2G74', 0.3, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
