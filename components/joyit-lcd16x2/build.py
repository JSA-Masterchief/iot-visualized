"""Joy-IT SBC-LCD16x2 I2C 16x2 character LCD. Units: mm. Z up, board bottom at z=0.
Overall size 80 x 36 mm is from the datasheet (height 17 mm with the backpack). The four-pin header GND, VCC, SDA, SCL is the order
of the manual's connection table. The glass window and the backpack are simple boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(80.0, 36.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SDA', 'SCL'], -36.50, -15.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SDA': 'SDA', 'SCL': 'SCL'})
kit.box("lcd_glass", 64.0, 14.0, 6.0, 0.0, 4.0, BT, P["ic"], 0.2)
kit.box("i2c_backpack", 38.0, 6.0, 1.5, 0.0, -9.0, BT, P["silk"], 0.0)
kit.part_anchor("lcd_glass", 0.0, 4.0, 7.6)
kit.part_anchor("pcf8574at_backpack", 0.0, -9.0, 3.1)
kit.export()
