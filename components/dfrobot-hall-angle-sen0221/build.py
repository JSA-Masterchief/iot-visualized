"""DFRobot Gravity 360 degree Hall angle sensor (SEN0221). Units: mm. Z up, board bottom at z=0, shaft up.
The wiki gives no body size, so the 30 x 22 mm board here is a PLACEHOLDER placed by eye, not a measured size. The
three-pin Gravity row is placed by eye in the wiki's numbered order (1 Signal, 2 VCC, 3 GND). The shaft and magnet
housing are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -9.5, BT, direction='x', label_side=1, label_text={'SIG': 'Signal', 'VCC': 'VCC', 'GND': 'GND'})
kit.cyl("magnet_housing", 6.0, 6.0, 0.0, 0.0, BT, P["plastic"], 32)
kit.cyl("shaft", 3.0, 8.0, 0.0, 0.0, BT + 6.0, P["steel"], 24)
kit.box("hall_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("sensor", 0.0, 0.0, 7.6)
kit.part_anchor("magnet_housing", 0, 0, 4.0)
kit.part_anchor("shaft", 0, 0, 4.0)
kit.export()
