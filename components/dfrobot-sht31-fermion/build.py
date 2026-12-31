"""DFRobot Fermion SHT31 digital temperature and humidity sensor (SEN0331). Units: mm. Z up, board bottom at z=0.
Outline 19 x 16 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's list order (SDA, SCL,
GND, VCC). The sensor chip is a simple box."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(19.0, 16.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC'], -3.81, -6.0, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("sht_chip", 3.0, 3.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.7)
kit.export()
