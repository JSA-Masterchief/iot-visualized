"""u-blox NEO-M9N-00B (GNSS receiver module). Units: mm, Z up, top view with pin 1 at the top left. See model_notes in component.json for what is exact."""
import kit, fam
kit.start()
P = kit.palette()
PADS = [('1', 6.1, -7.0, 1.0, 0.8, 0), ('2', 6.1, -5.9, 1.0, 0.8, 0), ('3', 6.1, -4.8, 1.0, 0.8, 0), ('4', 6.1, -3.7, 1.0, 0.8, 0), ('5', 6.1, -2.6, 1.0, 0.8, 0), ('6', 6.1, -1.5, 1.0, 0.8, 0), ('7', 6.1, -0.4, 1.0, 0.8, 0), ('8', 6.1, 2.6, 1.0, 0.8, 0), ('9', 6.1, 3.7, 1.0, 0.8, 0), ('10', 6.1, 4.8, 1.0, 0.8, 0), ('11', 6.1, 5.9, 1.0, 0.8, 0), ('12', 6.1, 7.0, 1.0, 0.8, 0), ('13', -6.1, 7.0, 1.0, 0.8, 0), ('14', -6.1, 5.9, 1.0, 0.8, 0), ('15', -6.1, 4.8, 1.0, 0.8, 0), ('16', -6.1, 3.7, 1.0, 0.8, 0), ('17', -6.1, 2.6, 1.0, 0.8, 0), ('18', -6.1, -0.4, 1.0, 0.8, 0), ('19', -6.1, -1.5, 1.0, 0.8, 0), ('20', -6.1, -2.6, 1.0, 0.8, 0), ('21', -6.1, -3.7, 1.0, 0.8, 0), ('22', -6.1, -4.8, 1.0, 0.8, 0), ('23', -6.1, -5.9, 1.0, 0.8, 0), ('24', -6.1, -7.0, 1.0, 0.8, 0)]
PINPAD = {'SAFEBOOT_N': '1', 'D_SEL': '2', 'TIMEPULSE': '3', 'EXTINT': '4', 'USB_DM': '5', 'USB_DP': '6', 'V_USB': '7', 'RESET_N': '8', 'VCC_RF': '9', 'GND_10': '10', 'RF_IN': '11', 'GND_12': '12', 'GND_13': '13', 'LNA_EN': '14', 'RSVD_15': '15', 'RSVD_16': '16', 'RSVD_17': '17', 'SDA': '18', 'SCL': '19', 'TXD': '20', 'RXD': '21', 'V_BCKP': '22', 'VCC': '23', 'GND_24': '24'}
for n, x, y, w, h, d in PADS:
    if d:
        kit.cyl('land', max(w, h) / 2, 0.05, x, y, 0.0, P['gold'], 20)
        kit.box('lead', 0.64, 0.64, 4.1, x, y, -3.0, P['gold'], 0.04)
    else:
        kit.box('pad', w, h, 0.05, x, y, 0.0, P['gold'])
kit.box('pcb', 12.2, 16.0, 0.8, 0.0, 0.0, 0.05, P['pcb_blue'], 0.05)
kit.box('can', 11.2, 15.0, 1.55, 0.0, 0.0, 0.85, P['steel'], 0.06)
fam.chip_text('NEO-M9N', 1.46, 0.0, 0.0, 2.41)
kit.part_anchor('can', 0.0, 0.0, 3.4)
PADXY = {}
for n, x, y, w, h, d in PADS:
    PADXY.setdefault(n, (x, y))
for pid, n in PINPAD.items():
    x, y = PADXY[n]
    kit.pin_anchor(pid, x, y, 0.4)
kit.part_anchor('pads', 0.0, -8.5, 0.3)
kit.export()
