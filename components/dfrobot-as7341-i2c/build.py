"""DFRobot Gravity AS7341 11-channel visible light sensor (SEN0364). Units: mm. Z up, board bottom at z=0, chip up.
Board 22 x 20 mm from the wiki. The four-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
sensor window and chip are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -7.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("spectral_chip", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("window", 6.0, 3.0, 0.4, 0.0, 4.5, BT, P["plastic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.8)
kit.part_anchor("window", 0, 0, 4.0)
kit.export()
