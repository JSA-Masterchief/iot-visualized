"""DFRobot Gravity digital peristaltic pump controller (DFR0523). Units: mm. Z up, board bottom at z=0, chip up.
Board 27.4 x 28.7 mm from the wiki. The five-pin header is placed by eye on the -Y edge in the wiki's numbered order:
1 D, 2 +, 3 -, 4 M-, 5 M. The pump head with its tube is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.4, 28.7, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'VCC', 'GND', 'MM', 'MP'], -5.08, -10.5, BT, direction='x', label_side=1, label_text={'D': 'D', 'VCC': '+', 'GND': '-', 'MM': 'M-', 'MP': 'M'})
kit.box("driver_ic", 6.0, 6.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("output_fet", 4.0, 3.0, 1.6, 7.0, -3.0, BT, P["ic"], 0.1)
kit.part_anchor("controller", 0.0, 2.0, 2.8)
kit.export()
