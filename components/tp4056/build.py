"""TP4056 1 A Li-ion charger (SOP-8), SOP-8-EP. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/SOP-8-1EP_4.57x4.57mm_P1.27mm_EP4.57x4.45mm (exact). The body box is the nominal SOP-8-EP size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['TEMP', 'PROG', 'GND', 'VCC', 'BAT', 'STDBY', 'CHRG', 'CE']
PADS = [(1, -4.15, 1.905, 2.85, 0.7), (2, -4.15, 0.635, 2.85, 0.7), (3, -4.15, -0.635, 2.85, 0.7), (4, -4.15, -1.905, 2.85, 0.7), (5, 4.15, -1.905, 2.85, 0.7), (6, 4.15, -0.635, 2.85, 0.7), (7, 4.15, 0.635, 2.85, 0.7), (8, 4.15, 1.905, 2.85, 0.7), (9, 0.0, -0.0, 4.57, 4.45)]
W, L, H = 3.9, 4.9, 1.6
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('TP4056', 0.87, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 8:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
