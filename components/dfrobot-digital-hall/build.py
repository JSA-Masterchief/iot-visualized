"""DFRobot Gravity digital Hall sensor (SEN0185). Units: mm. Z up, board bottom at z=0, chip up.
Board 22 x 30 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's list order (GND, VCC,
Signal). The Hall chip and the on-board LED are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -13.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SIG': 'S'})
kit.box("hall_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)
kit.cyl("indicator_led", 1.2, 0.8, 6.0, 9.0, BT, P["red"], 16)
kit.part_anchor("sensor", 0.0, 4.0, 2.8)
kit.part_anchor("indicator_led", 0, 0, 4.0)
kit.export()
