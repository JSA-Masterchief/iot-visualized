"""DFRobot Fermion BMP390L barometric pressure sensor (SEN0423). Units: mm. Z up, board bottom at z=0.
Module 15 x 20 mm from the wiki. Ten pins in two rows of five, in the wiki's numbered order: row one (top edge)
1 VCC, 2 3V3, 3 GND, 4 SCL, 5 SDA; row two (bottom edge) 6 SCK, 7 SDI, 8 SDO, 9 CS, 10 INT. The sensor is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(15.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'V33', 'GND', 'SCL', 'SDA'], -5.08, 7.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'V33': '3V3', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
fam.header_row(['SCK', 'SDI', 'SDO', 'CS', 'INT'], -5.08, -7.5, BT, direction='x', label_side=1, label_text={'SCK': 'SCK', 'SDI': 'SDI', 'SDO': 'SDO', 'CS': 'CS', 'INT': 'INT'})
kit.box("bmp390_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT, P["ceramic"], 0.1)
kit.part_anchor("pressure_sensor", 0.0, 0.0, 2.6)
kit.export()
