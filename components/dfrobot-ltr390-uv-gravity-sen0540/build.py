"""DFRobot Gravity LTR390 UV light sensor (SEN0540). Units: mm. Z up, board bottom at z=0.
Board 32 x 27 mm from the wiki's dimension. Four pins on the -Y edge in the wiki's pinout order: D/T (SDA or TXD), C/R (SCL or RXD), - (power negative), + (power positive). The LTR390 chip and the DIP switch are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA_TXD', 'SCL_RXD', 'GND', 'VCC'], -3.81, -11.0, BT, direction='x', label_side=1, label_text={'SDA_TXD': 'D/T', 'SCL_RXD': 'C/R', 'GND': '-', 'VCC': '+'})
kit.box("ltr390_chip", 4.0, 4.0, 1.0, -6.0, 4.0, BT, P["ic"], 0.1)
kit.box("dip_switch", 6.0, 3.0, 2.5, 6.0, 6.0, BT, P["plastic"], 0.2)
kit.part_anchor("ltr390_chip", -6.0, 4.0, 2.6)
kit.part_anchor("dip_switch", 6.0, 6.0, 4.1)
kit.export()
