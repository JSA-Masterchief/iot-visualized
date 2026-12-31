"""DFRobot Gravity linear Hall sensor (DFR1132). Units: mm. Z up, board bottom at z=0, chip up.
Board 27 x 32 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's numbered order (1 A,
2 VCC, 3 GND). The Hall chip, indicator LED and PH2.0 connector are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -13.5, BT, direction='x', label_side=1, label_text={'SIG': 'A', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("hall_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)
kit.cyl("indicator_led", 1.2, 0.8, 6.0, 10.0, BT, P["red"], 16)
kit.part_anchor("sensor", 0.0, 4.0, 2.7)
kit.part_anchor("indicator_led", 0, 0, 4.0)
kit.export()
