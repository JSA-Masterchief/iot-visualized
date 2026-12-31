"""DFRobot Gravity I2C triple axis accelerometer, LIS2DH (SEN0224). Units: mm. Z up, board bottom at z=0, chip up.
Board 26.2 x 26.2 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's pin order. The
accelerometer chip is a simple box."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(26.2, 26.2, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SDA', 'SCL'], -3.81, -10.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SDA': 'SDA', 'SCL': 'SCL'})
kit.box("accel_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
fam.chip_text("LIS2DH", 0.7, 0.0, 2.0, BT + 1.1)
kit.part_anchor("sensor", 0.0, 2.0, 3.2)
kit.export()
