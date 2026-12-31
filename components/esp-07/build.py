"""ESP-07 (ESP8266 Wi-Fi module, 16 pads). Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', -7.6, 4.9, 2.5, 1.0, 0.0), ('2', -7.6, 2.9, 2.5, 1.0, 0.0), ('3', -7.6, 0.9, 2.5, 1.0, 0.0), ('4', -7.6, -1.1, 2.5, 1.0, 0.0), ('5', -7.6, -3.1, 2.5, 1.0, 0.0), ('6', -7.6, -5.1, 2.5, 1.0, 0.0), ('7', -7.6, -7.1, 2.5, 1.0, 0.0), ('8', -7.6, -9.1, 2.5, 1.0, 0.0), ('9', 7.6, -9.1, 2.5, 1.0, 0.0), ('10', 7.6, -7.1, 2.5, 1.0, 0.0), ('11', 7.6, -5.1, 2.5, 1.0, 0.0), ('12', 7.6, -3.1, 2.5, 1.0, 0.0), ('13', 7.6, -1.1, 2.5, 1.0, 0.0), ('14', 7.6, 0.9, 2.5, 1.0, 0.0), ('15', 7.6, 2.9, 2.5, 1.0, 0.0), ('16', 7.6, 4.9, 2.5, 1.0, 0.0)]
PINPAD = {'RST': '1', 'ADC': '2', 'EN': '3', 'IO16': '4', 'IO14': '5', 'IO12': '6', 'IO13': '7', 'VCC': '8', 'GND': '9', 'IO15': '10', 'IO2': '11', 'IO0': '12', 'IO4': '13', 'IO5': '14', 'RXD': '15', 'TXD': '16'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 16.0, 21.2, 0.8, 0.0, 0.0, 0.05, P['pcb_blue'], 0.05)
kit.box('can', 14.6, 16.3, 2.15, 0.0, -2.15, 0.85, P['steel'], 0.06)
fam.chip_text('ESP-07', 1.9, 0.0, -2.15, 3.01)
kit.part_anchor('can', 0.0, -2.15, 4.0)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 0.0, -11.1, 0.3)
kit.export()
