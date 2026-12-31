"""DFRobot Gravity IP68 waterproof I2C ambient light sensor (SEN0562). Units: mm. Z up, board bottom at z=0.
The wiki gives the connections as four wire colours, not a board, so the 30 x 22 mm outline is a PLACEHOLDER. Pins on the -Y edge in the wiki's colour order: green SDA, yellow SCL, blue GND, red VCC. The sensor head is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC'})
kit.cyl("sensor_head", 5.0, 8.0, 0.0, 8.0, BT, P["plastic"], 32)
kit.part_anchor("sensor_head", 0.0, 8.0, 2.1)
kit.export()
