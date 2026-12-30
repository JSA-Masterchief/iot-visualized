"""Keyestudio single solid-state relay module (Ks0263). Units: mm. Z up, board bottom at z=0.
Header labels on the wiki photo, top to bottom: -, +, S. The wiki gives no board size, so the 40 x 30 mm outline is
placed by eye. The terminal block for the load and the solid-state relay body are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['NEG', 'POS', 'SIG'], -2.54, -12.40, BT, direction='x', label_side=1, label_text={'NEG': '-', 'POS': '+', 'SIG': 'S'})
kit.box("ssr_body", 10.0, 8.0, 5.0, -8.0, 6.0, BT, P["ic"], 0.2)
kit.box("load_terminal", 10.0, 9.0, 6.0, 12.0, 6.0, BT, P["pcb_teal"], 0.3)
kit.part_anchor("ssr_body", -8.0, 6.0, 6.6)
kit.part_anchor("load_terminal", 12.0, 6.0, 7.6)
kit.export()
