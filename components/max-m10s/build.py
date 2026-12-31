"""u-blox MAX-M10S (GNSS receiver module). Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', 4.85, -4.4, 1.0, 0.8, 0), ('2', 4.85, -3.3, 1.0, 0.8, 0), ('3', 4.85, -2.2, 1.0, 0.8, 0), ('4', 4.85, -1.1, 1.0, 0.8, 0), ('5', 4.85, 0.0, 1.0, 0.8, 0), ('6', 4.85, 1.1, 1.0, 0.8, 0), ('7', 4.85, 2.2, 1.0, 0.8, 0), ('8', 4.85, 3.3, 1.0, 0.8, 0), ('9', 4.85, 4.4, 1.0, 0.8, 0), ('10', -4.85, 4.4, 1.0, 0.8, 0), ('11', -4.85, 3.3, 1.0, 0.8, 0), ('12', -4.85, 2.2, 1.0, 0.8, 0), ('13', -4.85, 1.1, 1.0, 0.8, 0), ('14', -4.85, 0.0, 1.0, 0.8, 0), ('15', -4.85, -1.1, 1.0, 0.8, 0), ('16', -4.85, -2.2, 1.0, 0.8, 0), ('17', -4.85, -3.3, 1.0, 0.8, 0), ('18', -4.85, -4.4, 1.0, 0.8, 0)]
PINPAD = {'GND_1': '1', 'TXD': '2', 'RXD': '3', 'TIMEPULSE': '4', 'EXTINT': '5', 'V_BCKP': '6', 'V_IO': '7', 'VCC': '8', 'RESET_N': '9', 'GND_10': '10', 'RF_IN': '11', 'GND_12': '12', 'LNA_EN': '13', 'VCC_RF': '14', 'VIO_SEL': '15', 'SDA': '16', 'SCL': '17', 'SAFEBOOT_N': '18'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 9.7, 10.1, 0.8, 0.0, 0.0, 0.05, P['pcb_blue'], 0.05)
kit.box('can', 8.8, 9.2, 1.65, 0.0, 0.0, 0.85, P['steel'], 0.06)
fam.chip_text('MAX-M10S', 1.14, 0.0, 0.0, 2.51)
kit.part_anchor('can', 0.0, 0.0, 3.5)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 0.0, -5.55, 0.3)
kit.export()
