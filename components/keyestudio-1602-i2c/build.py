"""Keyestudio 1602 I2C LCD module (Ks0061). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 80 x 36 mm outline is placed by eye. The four-pin header order is the order
the wiki's pinout text lists: GND, VCC, SDA, SCL. The LCD window and I2C backpack chip are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(80.0, 36.0, BT, (0.02, 0.02, 0.025), holes=[(-35.0, 14.0), (35.0, 14.0)], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SDA', 'SCL'], -3.81, -15.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SDA': 'SDA', 'SCL': 'SCL'})
kit.box("lcd_glass", 62.0, 16.0, 1.2, 0.0, 3.0, BT, P["plastic"], 0.3)
kit.box("lcd_frame", 70.0, 26.0, 2.6, 0.0, 3.0, BT, P["steel"], 0.3)
kit.box("i2c_ic", 4.0, 4.0, 1.0, 26.0, -6.0, BT, P["ic"], 0.1)
kit.part_anchor("lcd_panel", 0.0, 3.0, 4.6)
kit.part_anchor("i2c_backpack", 26.0, -6.0, 2.8)
kit.export()
