"""DFRobot Gravity I2C BMI160 6-axis inertial motion sensor (SEN0250). Units: mm. Z up, board bottom at z=0, chip up.
Board 22 x 27 mm from the wiki. The seven-pin row is placed by eye on the -Y edge in the wiki's list order (VCC, GND,
SCL, SDA, INT1, INT2, SDO). The IMU chip is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT1', 'INT2', 'SDO'], -7.62, -11.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D', 'INT1': 'INT1', 'INT2': 'INT2', 'SDO': 'SDO'})
kit.box("imu_chip", 4.5, 4.5, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.8)
kit.export()
