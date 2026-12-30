"""Keyestudio 10 mm highlight full-colour RGB LED module (KS0459). Units: mm. Z up, board bottom at z=0.
Header labels on the wiki photo, top to bottom: G, B, R, V. The wiki gives no board size, so the 40 x 30 mm outline
is placed by eye. The 10 mm lens is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GRN', 'BLU', 'RED', 'COM'], -3.81, -12.40, BT, direction='x', label_side=1, label_text={'GRN': 'G', 'BLU': 'B', 'RED': 'R', 'COM': 'V'})
kit.cyl("rgb_lens", 5.0, 4.0, -4.0, 4.0, BT, P["white"], 32)
kit.part_anchor("rgb_lens", -4.0, 4.0, 5.6)
kit.export()
