"""DFRobot Gravity PAV3015 air velocity sensor (SEN0639). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 30 x 30 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's pin-table order: VCC (DC 3.3V-5.5V input), GND, SCL, SDA. The sensor head is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -12.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.cyl("air_head", 8.0, 6.0, 0.0, 4.0, BT, P["steel"], 32)
kit.part_anchor("air_head", 0.0, 4.0, 7.6)
kit.export()
