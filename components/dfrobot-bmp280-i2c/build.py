"""DFRobot Gravity I2C BMP280 barometer sensor (SEN0226). Units: mm. Z up, board bottom at z=0, chip up.
Board 30 x 22 mm from the wiki. The four-pin Gravity row is placed by eye on the -Y edge in the wiki's pin order.
The sensor chip is a simple box."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC'], -3.81, -7.5, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("sensor_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
fam.chip_text("BMP280", 0.8, 0.0, 2.0, BT + 1.1)
kit.part_anchor("sensor", 0.0, 2.0, 3.2)
kit.export()
