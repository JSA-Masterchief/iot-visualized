"""DFRobot Gravity I2C VEML7700 ambient light sensor (SEN0228). Units: mm. Z up, board bottom at z=0, chip up.
Board 30 x 22 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's pin order. The light
sensor window and chip are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC'], -3.81, -7.5, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("light_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("window", 3.0, 2.0, 0.4, 0.0, 5.0, BT, P["plastic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.8)
kit.part_anchor("window", 0, 0, 4.0)
kit.export()
