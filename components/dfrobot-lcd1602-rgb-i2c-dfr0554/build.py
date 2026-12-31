"""DFRobot Gravity I2C 16x2 LCD with RGB backlight V2.0 (DFR0554). Units: mm. Z up, board bottom at z=0.
Board 87 x 32 mm from the wiki's dimension. Four pins on the -Y edge in the wiki's numbered order: 1 VCC (positive), 2 GND (negative), 3 SCL, 4 SDA. The LCD glass and backlight are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(87.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -13.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("lcd_panel", 80.0, 26.0, 1.2, 0.0, 0.0, BT, P["plastic"], 0.2)
kit.box("lcd_driver", 6.0, 6.0, 1.0, 30.0, -6.0, BT, P["ic"], 0.1)
kit.part_anchor("lcd_panel", 0.0, 0.0, 2.8)
kit.part_anchor("lcd_driver", 30.0, -6.0, 2.6)
kit.export()
