"""FT232RL USB to UART bridge (SSOP-28), SSOP-28. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint
Package_SO.pretty/SSOP-28_5.3x10.2mm_P0.65mm (exact). The body box is the nominal SSOP-28 size (approximate); the marking is illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PIN_IDS = ['TXD', 'DTR', 'RTS', 'VCCIO', 'RXD', 'RI', 'GND_A', 'NC_A', 'DSR', 'DCD', 'CTS', 'CBUS4', 'CBUS2', 'CBUS3', 'USBDP', 'USBDM', 'V3V3OUT', 'GND_B', 'RESET', 'VCC', 'GND_C', 'CBUS1', 'CBUS0', 'NC_B', 'AGND', 'TEST', 'OSCI', 'OSCO']
PADS = [(1, -3.5, 4.225, 1.9, 0.4), (2, -3.5, 3.575, 1.9, 0.4), (3, -3.5, 2.925, 1.9, 0.4), (4, -3.5, 2.275, 1.9, 0.4), (5, -3.5, 1.625, 1.9, 0.4), (6, -3.5, 0.975, 1.9, 0.4), (7, -3.5, 0.325, 1.9, 0.4), (8, -3.5, -0.325, 1.9, 0.4), (9, -3.5, -0.975, 1.9, 0.4), (10, -3.5, -1.625, 1.9, 0.4), (11, -3.5, -2.275, 1.9, 0.4), (12, -3.5, -2.925, 1.9, 0.4), (13, -3.5, -3.575, 1.9, 0.4), (14, -3.5, -4.225, 1.9, 0.4), (15, 3.5, -4.225, 1.9, 0.4), (16, 3.5, -3.575, 1.9, 0.4), (17, 3.5, -2.925, 1.9, 0.4), (18, 3.5, -2.275, 1.9, 0.4), (19, 3.5, -1.625, 1.9, 0.4), (20, 3.5, -0.975, 1.9, 0.4), (21, 3.5, -0.325, 1.9, 0.4), (22, 3.5, 0.325, 1.9, 0.4), (23, 3.5, 0.975, 1.9, 0.4), (24, 3.5, 1.625, 1.9, 0.4), (25, 3.5, 2.275, 1.9, 0.4), (26, 3.5, 2.925, 1.9, 0.4), (27, 3.5, 3.575, 1.9, 0.4), (28, 3.5, 4.225, 1.9, 0.4)]
W, L, H = 5.3, 10.2, 1.9
for n, x, y, sx, sy in PADS:
    kit.box("lead", sx, sy, 0.1, x, y, 0.0, P["tin"])
kit.box("body", W, L, H, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('FT232RL', 1.01, 0, 0, 0.1 + H + 0.01)
for n, x, y, sx, sy in PADS:
    if n <= 28:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
kit.part_anchor("die", 0, 0, 0.1 + H + 1.0)
kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, 0.1 + H + 0.2)
kit.export()
