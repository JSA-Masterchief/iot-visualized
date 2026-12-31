"""DFRobot Gravity I2C K-type thermocouple module (DFR0558). Units: mm. Z up, board bottom at z=0.
Board 44 x 22 mm from the wiki. The six-pin header is placed by eye on the -Y edge in the wiki's numbered order:
1 VCC, 2 GND, 3 SCL, 4 SDA, 5 BLUE- (thermocouple negative), 6 RED+ (thermocouple positive). The probe is a cable and is not drawn."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(44.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'TCN', 'TCP'], -6.35, -7.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'TCN': 'BLUE-', 'TCP': 'RED+'})
kit.box("converter_ic", 6.0, 6.0, 1.2, -4.0, 2.0, BT, P["ic"], 0.1)
kit.box("amp_ic", 4.0, 4.0, 1.0, 6.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("converter", -4.0, 2.0, 2.8)
kit.part_anchor("probe_amp", 6.0, 2.0, 2.6)
kit.export()
