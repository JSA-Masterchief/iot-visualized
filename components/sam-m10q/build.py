"""u-blox SAM-M10Q. Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', -5.7, 3.04, 1.8, 1.2, 0), ('6', -3.04, -5.7, 1.2, 1.8, 0), ('11', 5.7, -3.04, 1.8, 1.2, 0), ('16', 3.04, 5.7, 1.2, 1.8, 0), ('2', -5.7, 1.52, 1.8, 1.2, 0), ('7', -1.52, -5.7, 1.2, 1.8, 0), ('12', 5.7, -1.52, 1.8, 1.2, 0), ('17', 1.52, 5.7, 1.2, 1.8, 0), ('3', -5.7, -0.0, 1.8, 1.2, 0), ('8', 0.0, -5.7, 1.2, 1.8, 0), ('13', 5.7, 0.0, 1.8, 1.2, 0), ('18', -0.0, 5.7, 1.2, 1.8, 0), ('4', -5.7, -1.52, 1.8, 1.2, 0), ('9', 1.52, -5.7, 1.2, 1.8, 0), ('14', 5.7, 1.52, 1.8, 1.2, 0), ('19', -1.52, 5.7, 1.2, 1.8, 0), ('5', -5.7, -3.04, 1.8, 1.2, 0), ('10', 3.04, -5.7, 1.2, 1.8, 0), ('15', 5.7, 3.04, 1.8, 1.2, 0), ('20', -3.04, 5.7, 1.2, 1.8, 0)]
PINPAD = {'GND_1': '1', 'V_IO': '2', 'V_BCKP': '3', 'GND_4': '4', 'GND_5': '5', 'GND_6': '6', 'TIMEPULSE': '7', 'SAFEBOOT_N': '8', 'SDA': '9', 'GND_10': '10', 'GND_11': '11', 'SCL': '12', 'TXD': '13', 'RXD': '14', 'GND_15': '15', 'GND_16': '16', 'VCC': '17', 'RESET_N': '18', 'EXTINT': '19', 'GND_20': '20'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 15.5, 15.5, 0.8, 0.0, 0.0, 0.05, P['pcb_blue'], 0.05)
kit.box('patch', 12.5, 12.5, 2.5, 0, 0, 5.2, kit.mat('ceramic_patch', (0.45, 0.4, 0.3), 0, .5), 0.2)
kit.part_anchor('patch', 0, 0, 8.2)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 0.0, -8.25, 0.3)
kit.export()
