"""DFRobot Gravity SGP40 VOC air quality sensor (SEN0394). Units: mm. Z up, board bottom at z=0.
Board 20 x 22 mm from the wiki. The four-pin header is on the -Y edge in the wiki's numbered order: 1 VCC/+,
2 GND/-, 3 SCL/C, 4 SDA/D. The sensing chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D'})
kit.box("voc_sensor", 5.0, 5.0, 1.4, 0.0, 3.0, BT, P["ceramic"], 0.1)
kit.box("cap_block", 3.0, 3.0, 1.0, -5.0, 6.0, BT, P["ic"], 0.1)
kit.part_anchor("voc_sensor", 0.0, 3.0, 3.0)
kit.export()
