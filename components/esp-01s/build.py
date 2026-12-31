"""ESP-01S (ESP8266 Wi-Fi module, 2 x 4 header). Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', 0.0, -0.0, 1.5, 1.5, 0.8), ('2', 2.54, -0.0, 1.5, 1.5, 0.8), ('3', 5.08, -0.0, 1.5, 1.5, 0.8), ('4', 7.62, -0.0, 1.5, 1.5, 0.8), ('5', 0.0, -2.54, 1.5, 1.5, 0.8), ('6', 2.54, -2.54, 1.5, 1.5, 0.8), ('7', 5.08, -2.54, 1.5, 1.5, 0.8), ('8', 7.62, -2.54, 1.5, 1.5, 0.8)]
PINPAD = {'GND': '1', 'IO2': '2', 'IO0': '3', 'RXD': '4', 'TXD': '5', 'EN': '6', 'RST': '7', 'VCC': '8'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 14.4, 24.7, 0.8, 3.7, 8.31, 0.05, P['pcb_blue'], 0.05)
AM = kit.mat('ant_gold', (0.85, 0.65, 0.3), 1, .3)
kit.box('ant', 11.04, 0.3, 0.03, 3.7, 14.717, 0.85, AM)
kit.box('ant', 11.04, 0.3, 0.03, 3.7, 15.75, 0.85, AM)
kit.box('ant', 11.04, 0.3, 0.03, 3.7, 16.783, 0.85, AM)
kit.box('ant', 11.04, 0.3, 0.03, 3.7, 17.817, 0.85, AM)
kit.box('ant', 11.04, 0.3, 0.03, 3.7, 18.85, 0.85, AM)
kit.box('ant', 11.04, 0.3, 0.03, 3.7, 19.883, 0.85, AM)
kit.box('ant', 0.3, 1.033, 0.03, 9.22, 15.233, 0.85, AM)
kit.box('ant', 0.3, 1.033, 0.03, -1.82, 16.267, 0.85, AM)
kit.box('ant', 0.3, 1.033, 0.03, 9.22, 17.3, 0.85, AM)
kit.box('ant', 0.3, 1.033, 0.03, -1.82, 18.333, 0.85, AM)
kit.box('ant', 0.3, 1.033, 0.03, 9.22, 19.367, 0.85, AM)
kit.part_anchor('antenna', 3.7, 17.3, 1.85)
kit.box('can', 9.0, 11.0, 2.0, 3.7, 6.5, 0.85, P['steel'], 0.06)
kit.part_anchor('can', 3.7, 6.5, 3.2)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 3.7, -4.54, 0.3)
kit.export()
