"""DFRobot Gravity analog rotation potentiometer, 300 degree (DFR0054). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 30 x 22 mm board here is a placeholder placed by eye, not a measured size. The
dial, the three-pin row and the potentiometer body are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'GND', 'PWR'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'GND': 'GND', 'PWR': 'VCC'})
kit.cyl("pot_body", 4.5, 4.0, 0.0, 2.0, BT, P["steel"], 32)
kit.cyl("dial", 3.0, 1.0, 0.0, 2.0, BT + 4.0, P["plastic"], 32)
kit.part_anchor("pot", 0.0, 2.0, 6.6)
kit.part_anchor("dial", 0, 0, 4.0)
kit.export()
