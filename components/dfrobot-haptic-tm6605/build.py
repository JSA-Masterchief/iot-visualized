"""DFRobot Gravity TM6605 haptic motor driver for LRA motors (DRI0056). Units: mm. Z up, board bottom at z=0, chip up.
Board 30 x 20 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's list order (VCC, GND, C,
D). The driver chip is a simple box. Mounting holes are 3.0 mm diameter from the wiki."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[(-12.0, 7.0), (12.0, -7.0)], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -7.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'C', 'SDA': 'D'})
kit.box("driver_ic", 5.0, 5.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("driver", 0.0, 2.0, 2.7)
kit.export()
