"""Keyestudio PIR motion sensor module (KS0335). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 30 x 20 mm outline is placed by eye. The header order is the order of the photo
labels: negative, positive, S. The Fresnel lens dome and the PIR sensor are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['NEG', 'POS', 'SIG'], -2.54, -7.40, BT, direction='x', label_side=1, label_text={'NEG': '-', 'POS': '+', 'SIG': 'S'})
kit.cyl("fresnel_lens", 8.0, 4.0, 0.0, 3.0, BT, P["white"], 40)
kit.box("pir_sensor", 4.0, 4.0, 2.0, -6.0, 3.0, BT, P["ic"], 0.1)
kit.part_anchor("lens", 0.0, 3.0, 5.6)
kit.part_anchor("pir_sensor", -6.0, 3.0, 3.6)
kit.export()
