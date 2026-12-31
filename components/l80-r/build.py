"""Quectel L80-R. Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', 6.5, -6.35, 1.9, 1.0, 0), ('12', -6.5, -6.35, 1.9, 1.0, 0), ('2', 6.5, -3.81, 1.9, 1.0, 0), ('11', -6.5, -3.81, 1.9, 1.0, 0), ('3', 6.5, -1.27, 1.9, 1.0, 0), ('10', -6.5, -1.27, 1.9, 1.0, 0), ('4', 6.5, 1.27, 1.9, 1.0, 0), ('9', -6.5, 1.27, 1.9, 1.0, 0), ('5', 6.5, 3.81, 1.9, 1.0, 0), ('8', -6.5, 3.81, 1.9, 1.0, 0), ('6', 6.5, 6.35, 1.9, 1.0, 0), ('7', -6.5, 6.35, 1.9, 1.0, 0)]
PINPAD = {'RXD1': '1', 'TXD1': '2', 'GND_3': '3', 'VCC': '4', 'V_BCKP': '5', 'PPS': '6', 'RSVD_7': '7', 'RSVD_8': '8', 'NC_9': '9', 'RESET': '10', 'RSVD_11': '11', 'GND_12': '12'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 16.0, 16.0, 0.8, 0.0, 0.0, 0.05, P['pcb_blue'], 0.05)
kit.box('patch', 12.0, 12.0, 2.2, 0, 0, 4.25, kit.mat('ceramic_patch', (0.45, 0.4, 0.3), 0, .5), 0.2)
kit.part_anchor('patch', 0, 0, 6.6)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 0.0, -8.5, 0.3)
kit.export()
