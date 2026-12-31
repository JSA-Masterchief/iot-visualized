"""DFRobot Fermion SHTC3 temperature and humidity sensor (SEN0414). Units: mm. Z up, board bottom at z=0, chip up.
Board 14 x 17 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
sensor chip is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(14.0, 17.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -5.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("shtc3_chip", 3.0, 3.0, 1.0, 0.0, 1.5, BT, P["ic"], 0.1)
kit.part_anchor("sensor", 0.0, 1.5, 2.7)
kit.export()
