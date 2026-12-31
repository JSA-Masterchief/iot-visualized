"""DFRobot Fermion SGP40 VOC air quality sensor breakout (SEN0392). Units: mm. Z up, board bottom at z=0, chip up.
Board 18 x 11.5 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order.
The sensor package is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.0, 11.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -4.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("voc_chip", 3.0, 3.0, 1.0, 0.0, 1.5, BT, P["ic"], 0.1)
kit.box("vent_lid", 2.5, 2.5, 0.6, 0.0, 1.5, BT + 1.0, P["mesh"], 0.0)
kit.part_anchor("sensor", 0.0, 1.5, 3.2)
kit.part_anchor("vent_lid", 0, 0, 4.0)
kit.export()
