"""Keyestudio MS1100 formaldehyde, benzene and VOC gas sensor module (KS0451). Units: mm. Z up, board bottom at z=0.
The wiki gives the module size as 33 x 18 x 9 mm, so the 33 x 18 mm outline is used. Header labels on the wiki photo,
top to bottom: AO, DO, VCC, GND. The sensing element is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(33.0, 18.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['AO', 'DO', 'VCC', 'GND'], -3.81, -6.40, BT, direction='x', label_side=1, label_text={'AO': 'AO', 'DO': 'DO', 'VCC': 'VCC', 'GND': 'GND'})
kit.cyl("sense_element", 4.0, 6.0, -6.0, 2.0, BT, P["mesh"], 24)
kit.part_anchor("sense_element", -6.0, 2.0, 7.6)
kit.export()
