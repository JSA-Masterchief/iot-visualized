"""Keyestudio reed switch module (Ks0038). Units: mm. Z up, board bottom at z=0.
The wiki gives the three-wire interface as -/+/S but no pin numbers, so the header order follows that text.
The board size is not on the wiki: the 30 x 20 mm outline is placed by eye. The glass reed capsule is a simple shape."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['NEG', 'POS', 'SIG'], -2.54, -7.40, BT, direction='x', label_side=1, label_text={'NEG': '-', 'POS': '+', 'SIG': 'S'})
kit.cyl("reed_capsule", 1.6, 12.0, -6.0, 3.0, BT + 1.0, P["crystal"], 16)
kit.part_anchor("reed_capsule", -6.0, 3.0, 3.6)
kit.export()
