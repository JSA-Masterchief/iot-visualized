"""DFRobot Fermion monochrome 0.91 inch 128 x 32 I2C OLED display (DFR0647). Units: mm. Z up, board bottom at z=0.
Module 41 x 12 mm from the wiki; the display area is 22.38 x 5.58 mm. The four-pin row is placed by eye on the -Y edge
in the wiki's numbered order. The panel is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(41.0, 12.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC'], -3.81, -4.0, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("oled_panel", 22.38, 5.58, 1.2, 2.0, 1.5, BT, P["ic"], 0.1)
kit.part_anchor("display", 2.0, 1.5, 3.2)
kit.export()
