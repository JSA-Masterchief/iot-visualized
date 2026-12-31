"""DFRobot Gravity to Qwiic I2C adapter (DFR1271). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki page gives no board size, so this 30 x 20 mm outline is a placeholder.
The four-pin Gravity header is on the -Y edge in the wiki's table order: VCC, GND, SCL, SDA. The two Qwiic
connectors are drawn as blocks placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -8.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("qwiic_a", 6.0, 4.0, 3.0, -6.0, -4.0, BT, P["plastic"], 0.2)
kit.box("qwiic_b", 6.0, 4.0, 3.0, 6.0, -4.0, BT, P["plastic"], 0.2)
kit.part_anchor("qwiic_a", -6.0, -4.0, 4.6)
kit.part_anchor("qwiic_b", 6.0, -4.0, 4.6)
kit.export()
