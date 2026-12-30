"""Keyestudio MPU-6050 gyroscope and accelerometer module (Ks0170). Units: mm. Z up, board bottom at z=0.
The header labels are printed on the wiki photo: VCC, GND, SCL, SDA, XDA, XCL, AD0, INT (top to bottom).
The board size is not on the wiki: the 30 x 26 mm outline is placed by eye. The MPU-6050 chip is a simple shape."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 26.0, BT, (0.02, 0.02, 0.025), holes=[(-10.0, 9.0), (10.0, 9.0)], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'XDA', 'XCL', 'AD0', 'INT'], -8.89, -10.40, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'XDA': 'XDA', 'XCL': 'XCL', 'AD0': 'AD0', 'INT': 'INT'})
kit.box("mpu_ic", 4.0, 4.0, 1.0, 4.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("mpu_chip", 4.0, 2.0, 2.6)
kit.export()
