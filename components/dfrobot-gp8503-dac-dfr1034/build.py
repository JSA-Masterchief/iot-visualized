"""DFRobot Gravity GP8503 2-channel 12-bit I2C DAC module (DFR1034). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki's specification table gives no board size on this page, so the 40 x 30 mm outline is a placeholder, not a measured size.
The seven-pin header is on the -Y edge in the wiki's order: +, -, C, D (I2C), then VOUT0, VOUT1 and GND. The 0-2.5V /
0-VCC range switch is a board jumper the wiki lists as a switch, not a header pin, so it is not drawn as a pin."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'PWR_GND', 'SCL', 'SDA', 'VOUT0', 'VOUT1', 'OUT_GND'], -7.62, -11.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'PWR_GND': '-', 'SCL': 'C', 'SDA': 'D', 'VOUT0': 'VOUT0', 'VOUT1': 'VOUT1', 'VOUT': 'VOUT', 'OUT_GND': 'GND'})
kit.box("dac_ic", 6.0, 6.0, 1.2, 0.0, 3.0, BT, P["ic"], 0.1)
kit.box("range_jumper", 4.0, 2.0, 1.0, -10.0, -6.0, BT, P["gold"], 0.1)
kit.part_anchor("dac_chip", 0.0, 3.0, 2.8)
kit.part_anchor("range_jumper", -10.0, -6.0, 2.6)
kit.export()
