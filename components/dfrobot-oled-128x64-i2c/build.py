"""DFRobot Gravity I2C OLED 128 x 64 display (DFR0486). Units: mm. Z up, board bottom at z=0, glass up.
Module 41.20 x 26.20 mm from the wiki; the display area is 21.744 x 10.864 mm. The four-pin row is placed by eye on
the -Y edge in the wiki's numbered order. The display panel is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(41.2, 26.2, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -11.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("oled_panel", 21.744, 10.864, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("controller_ic", 3.0, 3.0, 0.8, -12.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("display", 0.0, 2.0, 3.2)
kit.part_anchor("controller", -12.0, 4.0, 2.6)
kit.export()
