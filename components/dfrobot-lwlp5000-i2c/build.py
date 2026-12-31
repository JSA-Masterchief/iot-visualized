"""DFRobot Fermion LWLP5000 differential pressure sensor breakout (SEN0343). Units: mm. Z up, board bottom at z=0.
Board 14.5 x 24 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
pressure port and the sensor package are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(14.5, 24.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -9.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("pressure_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.cyl("port", 2.0, 5.0, 0.0, 8.0, BT, P["plastic"], 24)
kit.part_anchor("sensor", 0.0, 2.0, 2.7)
kit.part_anchor("port", 0, 0, 4.0)
kit.export()
