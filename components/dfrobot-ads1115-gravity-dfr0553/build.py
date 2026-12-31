"""DFRobot Gravity I2C 16-bit ADC module with four analog channels (DFR0553). Units: mm. Z up, board bottom at z=0.
Board 32 x 32 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 + (VCC),
2 - (GND), 3 C (SCL), 4 D (SDA), 5 A (analog in), 6 ADDR (address switch). The ADC chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'AIN', 'ADDR'], -6.35, -12.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D', 'AIN': 'A', 'ADDR': 'ADDR'})
kit.box("adc_ic", 6.0, 6.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("addr_switch", 4.0, 3.0, 1.4, 9.0, -4.0, BT, P["ic"], 0.1)
kit.part_anchor("adc_chip", 0.0, 2.0, 2.8)
kit.part_anchor("addr_switch", 9.0, -4.0, 3.0)
kit.export()
