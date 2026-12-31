"""DFRobot Gravity ENS160 air quality sensor (SEN0514). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki's product size. Four pins on the -Y edge in the wiki's numbered order: 1 + (power), 2 - (GND), 3 C (SCL), 4 D (SDA). The ENS160 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D'})
kit.box("ens160_chip", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("ens160_chip", 0.0, 4.0, 2.6)
kit.export()
