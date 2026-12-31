"""DFRobot Gravity GP8211S I2C 15-bit DAC module (DFR1071). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki's specification table gives no board size on this page, so the 40 x 30 mm outline is a placeholder, not a measured size.
The six-pin header is on the -Y edge in the wiki's order: +, -, C, D (I2C), then VOUT and GND (output). The DAC chip is a block."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'PWR_GND', 'SCL', 'SDA', 'VOUT', 'OUT_GND'], -6.35, -11.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'PWR_GND': '-', 'SCL': 'C', 'SDA': 'D', 'VOUT0': 'VOUT0', 'VOUT1': 'VOUT1', 'VOUT': 'VOUT', 'OUT_GND': 'GND'})
kit.box("dac_ic", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("dac_chip", 0.0, 2.0, 2.8)
kit.export()
