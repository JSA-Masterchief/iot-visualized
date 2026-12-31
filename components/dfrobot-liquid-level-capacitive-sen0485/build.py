"""DFRobot Gravity capacitive non-contact liquid level sensor (SEN0485). Units: mm. Z up, board bottom at z=0.
The wiki gives the connections as three wire colours and no board size, so the 30 x 20 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: green OUT, red VCC, black GND. The sensor pad is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['OUT', 'VCC', 'GND'], -2.54, -7.5, BT, direction='x', label_side=1, label_text={'OUT': 'OUT', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("sense_pad", 20.0, 10.0, 0.6, 0.0, 0.0, BT, P["steel"], 0.1)
kit.part_anchor("sense_pad", 0.0, 0.0, 2.2)
kit.export()
