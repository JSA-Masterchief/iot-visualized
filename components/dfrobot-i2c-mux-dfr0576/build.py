"""DFRobot Gravity digital 1-to-8 I2C multiplexer (DFR0576). Units: mm. Z up, board bottom at z=0, chips facing up.
Board 32 x 32 mm from the wiki. The five-pin header is placed by eye on the -Y edge. The switch chip (TCA9548A,
from the module datasheet) and the address dial switches are simple boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'RESET'], -5.08, -14.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA', 'RESET': 'RST'})
kit.box("switch_chip", 6.0, 6.0, 1.0, -3.0, 3.0, BT, P["ic"], 0.1)
fam.chip_text("TCA9548A", 0.8, -3.0, 3.0, BT + 1.05)
kit.box("dial_switches", 7.0, 4.0, 2.5, 10.0, 8.0, BT, P["plastic"], 0.2)
kit.box("dial_switch_a", 1.2, 1.2, 0.8, 8.0, 8.0, BT + 2.5, P["white"], 0.1)
kit.box("dial_switch_b", 1.2, 1.2, 0.8, 10.0, 8.0, BT + 2.5, P["white"], 0.1)
kit.box("dial_switch_c", 1.2, 1.2, 0.8, 12.0, 8.0, BT + 2.5, P["white"], 0.1)
kit.part_anchor("switch", -3.0, 3.0, 3.2)
kit.part_anchor("dials", 10.0, 8.0, 4.6)
# W9 review additions
for _r, _y in enumerate((-6.4, -8.9, -11.4)):
    for _k in range(8):
        kit.male_pin('port_pin', -13.5 + _k * 2.54, _y, BT, P['gold'], kit.mat('port_row_%d' % _r, [(0.75, 0.05, 0.05), (0.05, 0.2, 0.75), (0.05, 0.55, 0.15)][_r], 0, .5), below=True)
kit.export()
