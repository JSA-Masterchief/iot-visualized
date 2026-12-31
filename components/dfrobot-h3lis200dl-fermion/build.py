"""DFRobot Fermion H3LIS200DL triaxial accelerometer (SEN0408). Units: mm. Z up, board bottom at z=0.
Module 15 x 20 mm from the wiki. The eight-pin header runs down the left edge in the wiki's numbered order:
1 VCC (3V3), 2 GND, 3 SCL, 4 SDA, 5 INT2, 6 INT1, 7 CS, 8 SDO. The accelerometer chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(15.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT2', 'INT1', 'CS', 'SDO'], -5.0, 8.5, BT, direction='y', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'INT2': 'INT2', 'INT1': 'INT1', 'CS': 'CS', 'SDO': 'SDO'})
kit.box("h3lis_ic", 4.0, 4.0, 1.2, 2.5, -1.0, BT, P["ic"], 0.1)
kit.part_anchor("accel_chip", 2.5, -1.0, 2.8)
kit.export()
