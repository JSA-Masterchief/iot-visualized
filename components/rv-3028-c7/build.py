"""RV-3028-C7 real-time clock module. Units: mm, Z up, top view. Pad centres and sizes: taken from the recommended solder pad layout of the Application Manual, section 8.1 (0.9 mm pitch, 0.5 x 0.8 mm pads, 1.2 mm between the rows). The body box is the nominal size (approximate)."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['CLKOUT', 'INT', 'SCL', 'SDA', 'VSS', 'VBACKUP', 'VDD', 'EVI']
PADS = [(1, -1.35, -0.6, 0.5, 0.8), (2, -0.45, -0.6, 0.5, 0.8), (3, 0.45, -0.6, 0.5, 0.8), (4, 1.35, -0.6, 0.5, 0.8), (5, 1.35, 0.6, 0.5, 0.8), (6, 0.45, 0.6, 0.5, 0.8), (7, -0.45, 0.6, 0.5, 0.8), (8, -1.35, 0.6, 0.5, 0.8)]
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", 3.2, 1.5, 0.8, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.05)
kit.cyl("pin1_dot", 0.12, 0.03, -1.35, -0.15, 0.1 + 0.8, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('3028', 0.5, 0, 0, 0.1 + 0.8 + 0.01)
for n, x, y, sx, sy in PADS:
    kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + 0.8 + 1.0)
kit.part_anchor("notch", -1.35, -0.15, 0.1 + 0.8 + 0.2)
kit.export()
