"""TPS61023 3.7 A boost converter (SOT563, DRL), SOT-563. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_TO_SOT_SMD.pretty/SOT-563 (exact). The body box is the nominal SOT-563 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['FB', 'EN', 'VIN', 'GND', 'SW', 'VOUT']
PADS = [(1, -0.7125, 0.5, 0.675, 0.35), (2, -0.7125, -0.0, 0.675, 0.35), (3, -0.7125, -0.5, 0.675, 0.35), (4, 0.7125, -0.5, 0.675, 0.35), (5, 0.7125, -0.0, 0.675, 0.35), (6, 0.7125, 0.5, 0.675, 0.35)]
W, L, H = 1.2, 1.6, 0.55
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('TPS61023', 0.2, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 6:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
