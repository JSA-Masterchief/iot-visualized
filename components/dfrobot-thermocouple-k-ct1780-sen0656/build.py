"""DFRobot Gravity CT1780 1-Wire K-type thermocouple amplifier (SEN0656). Units: mm. Z up, board bottom at z=0.
PCB 44 x 22 mm from the wiki's PCB size. Five pins on the -Y edge in the wiki's numbered order: 1 + (VCC 3.3V~5.5V), 2 - (GND), 3 D (one-wire data), 4 BLUE- (thermocouple negative), 5 +RED (thermocouple positive). The amplifier chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(44.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'D', 'PROBE_NEG', 'PROBE_POS'], -5.08, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'D': 'D', 'PROBE_NEG': 'BLUE-', 'PROBE_POS': '+RED'})
kit.box("ct_chip", 5.0, 5.0, 1.0, 0.0, 6.0, BT, P["ic"], 0.1)
kit.part_anchor("ct_chip", 0.0, 6.0, 2.6)
kit.export()
