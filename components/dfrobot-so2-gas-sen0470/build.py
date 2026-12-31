"""DFRobot Gravity smart SO2 gas sensor (SEN0470). Units: mm. Z up, board bottom at z=0.
Adapter plate 37 x 32 mm from the wiki's specification table. Two headers on the -Y edge in the wiki's order. The Gravity header: 1 D/T (I2C SDA or UART TX), 2 C/R (I2C SCL or UART RX), 3 - (GND), 4 + (3.3-5V). The additional header: 1 VCC, 2 GND, 3 V0 (raw probe output), 4 ALA (threshold alarm), 5 NA (reserved). The gas probe is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(37.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D_T', 'C_R', 'GND', 'VCC'], -10.0, -13.5, BT, direction='x', label_side=1, label_text={'D_T': 'D/T', 'C_R': 'C/R', 'GND': '-', 'VCC': '+'})
fam.header_row(['AD_VCC', 'AD_GND', 'V0', 'ALA', 'NA'], 2.0, -13.5, BT, direction='x', label_side=1, label_text={'AD_VCC': 'VCC', 'AD_GND': 'GND', 'V0': 'V0', 'ALA': 'ALA', 'NA': 'NA'})
kit.cyl("probe", 8.0, 10.0, 0.0, 3.0, BT, P["mesh"], 32)
kit.box("gas_chip", 4.0, 4.0, 1.0, -12.0, 6.0, BT, P["ic"], 0.1)
kit.part_anchor("probe", 0.0, 3.0, 11.6)
kit.part_anchor("gas_chip", -12.0, 6.0, 2.6)
kit.export()
