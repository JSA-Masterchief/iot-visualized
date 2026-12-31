"""DFRobot Fermion SHT40 temperature and humidity sensor (SEN0428). Units: mm. Z up, board bottom at z=0.
Board 14 x 17 mm from the wiki. The four-pin header is on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND,
3 SCL, 4 SDA. The sensor chip is a block placed by eye. The M2 mounting holes are not drilled in this model."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(14.0, 17.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -5.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("sht40_die", 4.0, 4.0, 1.2, 0.0, 2.5, BT, P["ceramic"], 0.1)
kit.part_anchor("sht40_sensor", 0.0, 2.5, 2.8)
kit.export()
