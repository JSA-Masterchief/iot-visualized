"""Nordic nRF24L01+, QFN-20 4 x 4 mm. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad footprint QFN-20-1EP_4x4mm_P0.5mm_EP2.5x2.5mm (exact); body box is the nominal 4 x 4 x 0.9 mm outline; marking illustrative."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', -1.938, 1.0, 0.825, 0.25), ('2', -1.938, 0.5, 0.825, 0.25), ('3', -1.938, -0.0, 0.825, 0.25), ('4', -1.938, -0.5, 0.825, 0.25), ('5', -1.938, -1.0, 0.825, 0.25), ('6', -1.0, -1.938, 0.25, 0.825), ('7', -0.5, -1.938, 0.25, 0.825), ('8', 0.0, -1.938, 0.25, 0.825), ('9', 0.5, -1.938, 0.25, 0.825), ('10', 1.0, -1.938, 0.25, 0.825), ('11', 1.938, -1.0, 0.825, 0.25), ('12', 1.938, -0.5, 0.825, 0.25), ('13', 1.938, -0.0, 0.825, 0.25), ('14', 1.938, 0.5, 0.825, 0.25), ('15', 1.938, 1.0, 0.825, 0.25), ('16', 1.0, 1.938, 0.25, 0.825), ('17', 0.5, 1.938, 0.25, 0.825), ('18', 0.0, 1.938, 0.25, 0.825), ('19', -0.5, 1.938, 0.25, 0.825), ('20', -1.0, 1.938, 0.25, 0.825), ('21', 0.0, -0.0, 2.5, 2.5)]
PINPAD = {'CE': '1', 'CSN': '2', 'SCK': '3', 'MOSI': '4', 'MISO': '5', 'IRQ': '6', 'VDD_7': '7', 'VSS_8': '8', 'XC2': '9', 'XC1': '10', 'VDD_PA': '11', 'ANT1': '12', 'ANT2': '13', 'VSS_14': '14', 'VDD_15': '15', 'IREF': '16', 'VSS_17': '17', 'VDD_18': '18', 'DVDD': '19', 'VSS_20': '20'}
for n, x, y, w, h in PADS:
    kit.box("lead", w, h, 0.1, x, y, 0.0, P["tin"])
kit.box("body", 4.0, 4.0, 0.8, 0, 0, 0.1, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.06)
kit.cyl("pin1_dot", 0.2, 0.03, -1.4, 1.4, 0.9, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
fam.chip_text('nRF24L01+', 0.7, 0, -0.3, 0.91)
PADXY = {}
for n, x, y, w, h in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.3)
kit.part_anchor("die", 0, 0, 1.9)
kit.part_anchor("notch", -1.4, 1.4, 1.1)
kit.export()
