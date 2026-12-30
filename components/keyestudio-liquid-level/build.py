"""Keyestudio non-contact liquid level sensor (KS0346). Units: mm. Z up, board bottom at z=0.
Header labels on the wiki photo, top to bottom: S, V, G. The board size is not on the wiki: the 40 x 30 mm outline
is placed by eye. The 2-way plug on the left and the sensor pad are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -12.40, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': 'V', 'GND': 'G'})
kit.box("sense_ic", 5.0, 4.0, 1.2, -4.0, 6.0, BT, P["ic"], 0.1)
kit.box("sense_plug", 6.0, 8.0, 5.0, -14.0, 8.0, BT, P["white"], 0.4)
kit.part_anchor("sense_chip", -4.0, 6.0, 2.8)
kit.part_anchor("sense_plug", -14.0, 8.0, 4.1)
kit.export()
