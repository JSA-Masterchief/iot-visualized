"""DFRobot Gravity I2C BME680 environmental sensor (SEN0248). Units: mm. Z up, board bottom at z=0, chip up.
Board 30 x 22 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's pin order. The sensor
chip and its metal lid are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -7.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D'})
kit.box("sensor_chip", 3.5, 3.5, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("lid", 3.0, 3.0, 1.0, 0.0, 2.0, BT + 1.2, P["steel"], 0.2)
kit.part_anchor("sensor", 0.0, 2.0, 4.0)
kit.part_anchor("lid", 0, 0, 4.0)
kit.export()
