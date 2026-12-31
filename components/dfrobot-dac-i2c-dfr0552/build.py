"""DFRobot Gravity I2C 12-bit DAC module (DFR0552). Units: mm. Z up, board bottom at z=0, chip up.
Board 27 x 22 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's list order. The DAC
chip and the address switch are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'ADDR', 'VOUT'], -6.35, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D', 'ADDR': 'ADDR', 'VOUT': 'VOUT'})
kit.box("dac_chip", 4.0, 4.0, 1.0, -3.0, 2.0, BT, P["ic"], 0.1)
kit.box("addr_switch", 3.0, 2.0, 1.0, 5.0, 4.0, BT, P["plastic"], 0.1)
kit.part_anchor("dac", -3.0, 2.0, 2.7)
kit.part_anchor("addr", 5.0, 4.0, 2.9000000000000004)
kit.export()
