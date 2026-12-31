"""DFRobot Fermion TCS3200 colour sensor breakout (SEN0101). Units: mm. Z up, board bottom at z=0.
Board 28.4 x 28.4 mm from the wiki. The eight pins sit on a 2.54 mm header on the -Y edge in the wiki's
numbering: S0 (1), S1 (2), OE (3), GND (4), VDD (5), OUT (6), S2 (7), S3 (8). The sensor chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(28.4, 28.4, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['S0', 'S1', 'OE', 'GND', 'VDD', 'OUT', 'S2', 'S3'], -8.89, -11.0, BT, direction='x', label_side=1, label_text={'S0': 'S0', 'S1': 'S1', 'OE': 'OE', 'GND': 'GND', 'VDD': 'VDD', 'OUT': 'OUT', 'S2': 'S2', 'S3': 'S3'})
kit.box("colour_ic", 6.0, 6.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("lens", 8.0, 8.0, 0.8, 0.0, 2.0, BT + 1.2, P["crystal"], 0.2)
kit.part_anchor("colour_ic", 0.0, 2.0, 2.8)
kit.part_anchor("lens", 0.0, 2.0, 3.6)
kit.export()
