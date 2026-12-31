"""Joy-IT SEN-MPU6050 gyroscope and accelerometer module. Units: mm. Z up, board bottom at z=0.
Board 25 x 20 mm (height 7 mm) is from the datasheet. The eight pins VCC, GND, SCL, SDA, XDA, XCL, AD0, INT are the manual's pin overview
(page 2) and its picture. The chip is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(25.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'XDA', 'XCL', 'AD0', 'INT'], -8.89, -7.40, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'XDA': 'XDA', 'XCL': 'XCL', 'AD0': 'AD0', 'INT': 'INT'})
kit.box("mpu6050_chip", 4.0, 4.0, 1.0, 3.0, 2.0, BT, P["ic"], 0.05)
kit.part_anchor("mpu6050_chip", 3.0, 2.0, 2.6)
kit.export()
