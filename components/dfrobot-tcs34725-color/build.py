"""DFRobot Gravity TCS34725 RGB colour sensor (SEN0212). Units: mm. Z up, board bottom at z=0, chip up.
Board 18.5 x 23 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
colour chip and the white LED are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.5, 23.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'VCC', 'GND', 'LED', 'INT'], -6.35, -9.5, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'VCC': 'VCC', 'GND': 'GND', 'LED': 'LED', 'INT': 'INT'})
kit.box("colour_chip", 4.0, 4.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.cyl("white_led", 1.6, 1.6, 5.5, 5.0, BT, P["white"], 24)
kit.box("filter_strip", 12.0, 1.0, 0.3, 0.0, 6.0, BT, P["plastic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.8)
kit.part_anchor("led", 0, 0, 4.0)
kit.part_anchor("filter_strip", 0, 0, 4.0)
kit.export()
