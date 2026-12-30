"""Keyestudio 1.3 inch 128x64 OLED display with I2C pins (KS0532). Units: mm. Z up, board bottom at z=0.
The wiki gives the module size as 33 x 35 x 3 mm, so the outline uses that. Pin order is the order of the labels
printed under the module on the wiki photo: VCC, GND, SCL, SDA. The OLED glass and the driver are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(33.0, 35.0, BT, (0.02, 0.02, 0.025), holes=[(-12.0, 13.0), (12.0, 13.0)], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -14.90, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("oled_glass", 27.0, 15.0, 1.2, 0.0, 6.0, BT, P["plastic"], 0.3)
kit.box("oled_frame", 30.0, 22.0, 2.0, 0.0, 5.0, BT, P["steel"], 0.3)
kit.box("oled_ic", 4.0, 4.0, 1.0, 9.0, -6.0, BT, P["ic"], 0.1)
kit.part_anchor("oled_panel", 0.0, 6.0, 4.1)
kit.part_anchor("oled_driver", 9.0, -6.0, 2.8)
kit.export()
