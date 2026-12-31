"""DFRobot Gravity DHT20 temperature and humidity sensor (SEN0497). Units: mm. Z up, board bottom at z=0.
Board 22 x 33 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's numbered order: 1 D (SDA), 2 C (SCL), 3 - (GND), 4 + (power). The sensor chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 33.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'C', 'GND', 'VCC'], -3.81, -14.0, BT, direction='x', label_side=1, label_text={'D': 'D', 'C': 'C', 'GND': '-', 'VCC': '+'})
kit.box("dht20_chip", 3.0, 3.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)
kit.part_anchor("dht20_chip", 0.0, 6.0, 2.6)
kit.export()
