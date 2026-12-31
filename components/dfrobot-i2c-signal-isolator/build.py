"""DFRobot Gravity I2C digital signal isolator (DFR0565). Units: mm. Z up, board bottom at z=0.
Board 42 x 32 mm from the wiki. The controller-side header (left) and the isolated side (right) are placed by eye.
Controller side pins 1-4: +, -, C, D. Isolated side pins 5-8: +, -, C, D."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -18.0, 7.6, BT, direction='y', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D'})
fam.header_row(['ISO_VCC', 'ISO_GND', 'ISO_SCL', 'ISO_SDA'], 18.0, 7.6, BT, direction='y', label_side=1, label_text={'ISO_VCC': '+', 'ISO_GND': '-', 'ISO_SCL': 'C', 'ISO_SDA': 'D'})
kit.box("ctrl_side", 10.0, 14.0, 1.2, -8.0, 0.0, BT, P["ic"], 0.1)
kit.box("barrier_ic", 6.0, 6.0, 1.0, 0.0, 0.0, BT, P["ic"], 0.1)
kit.box("iso_side", 10.0, 14.0, 1.2, 8.0, 0.0, BT, P["ic"], 0.1)
kit.part_anchor("controller_side", -8.0, 0.0, 2.8)
kit.part_anchor("isolated_side", 8.0, 0.0, 2.8)
kit.export()
