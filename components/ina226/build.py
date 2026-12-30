"""INA226 36 V I2C current and power monitor (VSSOP-10 chip), MSOP-10. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/MSOP-10_3x3mm_P0.5mm (exact). The body box is the nominal MSOP-10 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['A1', 'A0', 'ALERT', 'SDA', 'SCL', 'VS', 'GND', 'VBUS', 'INN', 'INP']
PADS = [(1, -2.1, 1.0, 1.5, 0.35), (2, -2.1, 0.5, 1.5, 0.35), (3, -2.1, -0.0, 1.5, 0.35), (4, -2.1, -0.5, 1.5, 0.35), (5, -2.1, -1.0, 1.5, 0.35), (6, 2.1, -1.0, 1.5, 0.35), (7, 2.1, -0.5, 1.5, 0.35), (8, 2.1, -0.0, 1.5, 0.35), (9, 2.1, 0.5, 1.5, 0.35), (10, 2.1, 1.0, 1.5, 0.35)]
W, L, H = 3.0, 3.0, 0.95
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('INA226', 0.67, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 10:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
