"""DFRobot Gravity PAJ7620U2 gesture sensor (SEN0315). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki. The four-pin Gravity header is on the -Y edge in the wiki's table order: D (SDA),
C (SCL), - (negative), + (positive). The gesture sensor chip and its optics are blocks placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'SDA': 'D', 'SCL': 'C', 'GND': '-', 'VCC': '+'})
kit.box("gesture_ic", 6.0, 6.0, 1.2, 0.0, 2.5, BT, P["ic"], 0.1)
kit.box("ir_window", 8.0, 2.0, 0.6, 0.0, 8.0, BT, P["crystal"], 0.1)
kit.part_anchor("gesture_ic", 0.0, 2.5, 2.8)
kit.export()
