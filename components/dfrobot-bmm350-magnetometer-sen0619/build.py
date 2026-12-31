"""DFRobot Gravity BMM350 triple-axis magnetometer (SEN0619). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 25 x 20 mm outline is a PLACEHOLDER. Five pins on the -Y edge in the wiki's pin-table order: VCC, GND, SCL, SDA, INT. The BMM350 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(25.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT'], -5.08, -7.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'INT': 'INT'})
kit.box("bmm350_chip", 3.0, 3.0, 0.9, 0.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("bmm350_chip", 0.0, 4.0, 2.5)
kit.export()
