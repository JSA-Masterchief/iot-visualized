"""DFRobot Fermion STS35 digital temperature sensor (SEN0434). Units: mm. Z up, board bottom at z=0.
Board 20 x 17.5 mm from the wiki's size (20 x 17.5 x 2 mm). Six pins on the -Y edge in the wiki's numbered order: 1 RST, 2 ADDR, 3 SDA, 4 SCL, 5 GND, 6 VCC. The STS35 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 17.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['RST', 'ADDR', 'SDA', 'SCL', 'GND', 'VCC'], -6.35, -6.25, BT, direction='x', label_side=1, label_text={'RST': 'RST', 'ADDR': 'ADDR', 'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("sts35_chip", 3.0, 3.0, 0.9, 0.0, 3.0, BT, P["ic"], 0.1)
kit.part_anchor("sts35_chip", 0.0, 3.0, 2.5)
kit.export()
