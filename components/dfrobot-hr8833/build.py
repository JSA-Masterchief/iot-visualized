"""DFRobot Fermion HR8833 dual H-bridge DC motor driver (DRI0040). Units: mm. Z up, board bottom at z=0, chip up.
Module 18 x 13 mm from the wiki. The twelve pins are in two rows of six, placed by eye in the wiki's numbered order
(1 to 6 on the +Y row, 7 to 12 on the -Y row). The driver chip is a simple box."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.0, 13.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND_1', 'IB2', 'IB1', 'IA2', 'IA1'], -6.35, 5.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND_1': 'GND', 'IB2': 'IB2', 'IB1': 'IB1', 'IA2': 'IA2', 'IA1': 'IA1'})
fam.header_row(['VM', 'GND_2', 'MB1', 'MB2', 'MA2', 'MA1'], -6.35, -5.5, BT, direction='x', label_side=-1, label_text={'VM': 'VM', 'GND_2': 'GND', 'MB1': 'MB1', 'MB2': 'MB2', 'MA2': 'MA2', 'MA1': 'MA1'})
kit.box("driver_ic", 6.0, 6.0, 1.0, 0.0, 0.0, BT, P["ic"], 0.1)
fam.chip_text("HR8833", 0.7, 0.0, 0.0, BT + 1.1)
kit.part_anchor("driver", 0.0, 0.0, 3.1)
kit.export()
