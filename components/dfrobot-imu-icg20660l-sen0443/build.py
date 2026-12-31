"""DFRobot Fermion ICG-20660L 6-axis IMU breakout (SEN0443). Units: mm. Z up, board bottom at z=0.
Board 22 x 15 mm from the wiki's dimensions. Eleven pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 3V3, 3 GND, 4 SCL, 5 SDA, 6 SCK, 7 SDI, 8 SDO, 9 CS, 10 INT, 11 FSY. The IMU chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 15.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'V33', 'GND', 'SCL', 'SDA', 'SCK', 'SDI', 'SDO', 'CS', 'INT', 'FSY'], -12.7, -5.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'V33': '3V3', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'SCK': 'SCK', 'SDI': 'SDI', 'SDO': 'SDO', 'CS': 'CS', 'INT': 'INT', 'FSY': 'FSY'})
kit.box("icg_chip", 4.0, 4.0, 1.0, 0.0, 3.0, BT, P["ic"], 0.1)
kit.part_anchor("icg_chip", 0.0, 3.0, 2.6)
kit.export()
