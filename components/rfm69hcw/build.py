"""RFM69HCW ISM transceiver module (433/868/915 MHz). Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', -7.525, 7.0, 2.95, 1.27, 0.0), ('2', -7.525, 5.0, 2.95, 1.27, 0.0), ('3', -7.525, 3.0, 2.95, 1.27, 0.0), ('4', -7.525, 1.0, 2.95, 1.27, 0.0), ('5', -7.525, -1.0, 2.95, 1.27, 0.0), ('6', -7.525, -3.0, 2.95, 1.27, 0.0), ('7', -7.525, -5.0, 2.95, 1.27, 0.0), ('8', -7.525, -7.0, 2.95, 1.27, 0.0), ('9', 7.525, -7.0, 2.95, 1.27, 0.0), ('10', 7.525, -5.0, 2.95, 1.27, 0.0), ('11', 7.525, -3.0, 2.95, 1.27, 0.0), ('12', 7.525, -1.0, 2.95, 1.27, 0.0), ('13', 7.525, 1.0, 2.95, 1.27, 0.0), ('14', 7.525, 3.0, 2.95, 1.27, 0.0), ('15', 7.525, 5.0, 2.95, 1.27, 0.0), ('16', 7.525, 7.0, 2.95, 1.27, 0.0)]
PINPAD = {'GND_1': '1', 'MISO': '2', 'MOSI': '3', 'SCK': '4', 'NSS': '5', 'RESET': '6', 'DIO5': '7', 'GND_8': '8', 'ANT': '9', 'GND_10': '10', 'DIO3': '11', 'DIO4': '12', 'VCC': '13', 'DIO0': '14', 'DIO1': '15', 'DIO2': '16'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 16.0, 16.0, 0.8, 0.0, 0.0, 0.05, P['pcb_blue'], 0.05)
kit.box('chip', 4.2, 4.2, 0.8, -3.2, 3.0, 0.85, P['ic'], 0.08)
kit.box('xtal', 3.2, 2.5, 0.7, 3.0, 4.5, 0.85, P['crystal'], 0.08)
kit.box('pa', 3.0, 3.0, 0.7, 3.2, -2.5, 0.85, P['ic'], 0.08)
kit.box('lc1', 1.6, 0.8, 0.5, -3.0, -3.0, 0.85, P['ceramic'], 0.05)
kit.box('lc2', 1.6, 0.8, 0.5, -3.0, -4.6, 0.85, P['ceramic'], 0.05)
kit.part_anchor('chip', -3.2, 3.0, 2.3)
fam.chip_text('RFM69HCW', 1.1, -3.2, 3.0, 1.66)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 0.0, -8.5, 0.3)
kit.export()
