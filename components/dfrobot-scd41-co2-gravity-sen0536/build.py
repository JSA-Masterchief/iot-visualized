"""DFRobot Gravity SCD41 infrared CO2 sensor (SEN0536). Units: mm. Z up, board bottom at z=0.
Board 32 x 27 mm from the wiki's product size (32 x 27 x 8 mm). Four pins on the -Y edge in the wiki's numbered order: 1 VCC (+), 2 GND (-), 3 SCL, 4 SDA. The SCD41 module is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -11.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.box("scd41_module", 24.0, 20.0, 6.0, 0.0, 2.0, BT, P["steel"], 0.5)
kit.part_anchor("scd41_module", 0.0, 2.0, 7.6)
kit.export()
