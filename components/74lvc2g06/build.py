"""SN74LVC2G06 dual inverter, open-drain outputs (SOT-23-6, DBV), SOT-23-6.
Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
Package_TO_SOT_SMD.pretty/SOT-23-6.kicad_mod (exact). The body box is the nominal SOT-23-6 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
PIN_IDS = ['1A', 'GND', '2A', '2Y', 'VCC', '1Y']
P = kit.palette()
PADS = [(1, -1.1375, 0.95, 1.325, 0.6), (2, -1.1375, 0.0, 1.325, 0.6), (3, -1.1375, -0.95, 1.325, 0.6), (4, 1.1375, -0.95, 1.325, 0.6), (5, 1.1375, 0.0, 1.325, 0.6), (6, 1.1375, 0.95, 1.325, 0.6)]
W, L, H = 1.6, 2.9, 1.1
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('SN74LVC2G06', 0.3, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
