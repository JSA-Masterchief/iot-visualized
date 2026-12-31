"""DFRobot Gravity TCS3430 tristimulus colour sensor (SEN0404). Units: mm. Z up, board bottom at z=0.
Board 22 x 27 mm from the wiki's dimension. Five pins on the -Y edge in the wiki's numbered order: 1 + (power), 2 - (power -), 3 SCL, 4 SDA, 5 LED (switch). The TCS3430 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'LED'], -5.08, -11.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA', 'LED': 'LED'})
kit.box("tcs_chip", 4.0, 4.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)
kit.part_anchor("tcs_chip", 0.0, 6.0, 2.6)
kit.export()
