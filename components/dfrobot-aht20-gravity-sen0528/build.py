"""DFRobot Gravity AHT20 temperature and humidity sensor (SEN0528). Units: mm. Z up, board bottom at z=0.
Board 30 x 20.5 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's pinout order: + (power), - (negative), SCL, SDA. The AHT20 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -7.75, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("aht20_chip", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("aht20_chip", 0.0, 4.0, 2.6)
kit.export()
