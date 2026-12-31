"""DFRobot Gravity BME688 AI environmental sensor (SEN0617). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki's module size. Four pins on the -Y edge in the wiki's pinout order: + (VCC 3.3~5V), - (GND), C (SCL), D (SDA). The BME688 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D'})
kit.box("bme688_chip", 3.0, 3.0, 0.9, 0.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("bme688_chip", 0.0, 4.0, 2.5)
kit.export()
