"""DFRobot Fermion SHT35 temperature and humidity sensor (SEN0333). Units: mm. Z up, board bottom at z=0.
Board 19 x 16 mm from the wiki. The six-pin header is on the -Y edge in the wiki's list order: SDA, SCL, GND,
VCC, INT, RST. The sensor chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(19.0, 16.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA', 'SCL', 'GND', 'VCC', 'INT', 'RST'], -6.35, -5.5, BT, direction='x', label_side=1, label_text={'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND', 'VCC': 'VCC', 'INT': 'INT', 'RST': 'RST'})
kit.box("sensor_die", 4.0, 4.0, 1.4, 0.0, 1.5, BT, P["ceramic"], 0.1)
kit.box("cap_block", 3.0, 3.0, 1.0, 5.5, -1.0, BT, P["ic"], 0.1)
kit.part_anchor("sht_sensor", 0.0, 1.5, 3.0)
kit.export()
