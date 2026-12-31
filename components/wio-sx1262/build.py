"""Seeed Wio-SX1262. Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', -4.47, -5.8, 0.6, 2.2, 0), ('2', -3.2, -5.8, 0.6, 2.2, 0), ('3', -1.93, -5.8, 0.6, 2.2, 0), ('4', -0.66, -5.8, 0.6, 2.2, 0), ('5', 0.61, -5.8, 0.6, 2.2, 0), ('6', 1.88, -5.8, 0.6, 2.2, 0), ('7', 3.15, -5.8, 0.6, 2.2, 0), ('8', 4.42, -5.8, 0.6, 2.2, 0), ('12', -3.2, 5.8, 0.6, 2.2, 0), ('11', -1.93, 5.8, 0.6, 2.2, 0), ('10', -0.66, 5.8, 0.6, 2.2, 0), ('9', 0.61, 5.8, 0.6, 2.2, 0)]
PINPAD = {'RF_SW': '1', 'MISO': '2', 'MOSI': '3', 'SCK': '4', 'NRST': '5', 'NSS': '6', 'GND_7': '7', 'VCC': '8', 'ANT': '9', 'GND_10': '10', 'BUSY': '11', 'DIO1': '12'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 11.6, 11.0, 0.8, 0.0, 0.0, 0.05, P['pcb_teal'], 0.05)
kit.box('can', 6.4, 10.2, 2.1, -2.2, 0.0, 0.85, P['steel'], 0.06)
fam.chip_text('Wio-SX1262', 0.9, -2.2, 0.0, 2.96)
kit.part_anchor('can', -2.2, 0.0, 3.95)
kit.box('ufl', 2.6, 2.6, 1.0, 3.2, 3.4, 0.85, P['steel'], 0.1)
kit.cyl('ufl_ring', 0.8, 0.4, 3.2, 3.4, 1.85, P['gold'], 24)
kit.part_anchor('ufl', 3.2, 3.4, 2.7)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 0.0, -6.0, 0.3)
kit.export()
