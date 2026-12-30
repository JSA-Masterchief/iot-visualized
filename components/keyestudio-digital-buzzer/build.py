"""Keyestudio digital buzzer module (Ks0018). Units: mm. Z up, board bottom at z=0.
The photo labels are S, +, - from the top of the header. The wiki gives no board size: the 26 x 20 mm outline is
placed by eye. The round buzzer capsule is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(26.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'POS', 'NEG'], -2.54, -7.40, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'POS': '+', 'NEG': '-'})
kit.cyl("buzzer_cap", 6.5, 5.0, -3.0, 2.0, BT, P["plastic"], 32)
kit.part_anchor("buzzer", -3.0, 2.0, 6.6)
kit.export()
