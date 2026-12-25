"""DFRobot Fermion TB6612FNG dual DC motor driver breakout (DRI0044). Units: mm. Z up, board bottom at z=0, chip up.
Board 20 x 19.5 mm from the wiki. The twelve pins are placed by eye in two rows of six along the long edges, in the
wiki's numbering (1 to 6 on the top edge, 7 to 12 on the bottom edge). The driver chip is a simple box."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 19.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['DIR1', 'PWM1', 'PWM2', 'DIR2', 'GND_1', 'VCC'], -6.35, 8.5, BT, direction='x', label_side=-1, label_text={'DIR1': 'DIR1', 'PWM1': 'PWM1', 'PWM2': 'PWM2', 'DIR2': 'DIR2', 'GND_1': 'GND', 'VCC': 'VCC'})
fam.header_row(['M1', 'M1N', 'M2', 'M2N', 'GND_2', 'VM'], -6.35, -8.5, BT, direction='x', label_side=1, label_text={'M1': 'M1', 'M1N': 'M1-', 'M2': 'M2', 'M2N': 'M2-', 'GND_2': 'GND', 'VM': 'VM'})
kit.box("driver_ic", 8.0, 8.0, 1.2, 0.0, 0.0, BT, P["ic"], 0.1)
fam.chip_text("TB6612FNG", 0.9, 0.0, 0.0, BT + 1.25)
kit.part_anchor("driver", 0.0, 0.0, 3.2)
kit.export()
