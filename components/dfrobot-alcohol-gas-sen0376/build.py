"""DFRobot Gravity factory calibrated electrochemical alcohol sensor (SEN0376). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 37 x 32 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's numbered order: 1 D/T (SDA or TX), 2 C/R (SCL or RX), 3 - (GND), 4 + (positive). The electrochemical cell is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(37.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D_T', 'C_R', 'GND', 'VCC'], -3.81, -13.5, BT, direction='x', label_side=1, label_text={'D_T': 'D/T', 'C_R': 'C/R', 'GND': '-', 'VCC': '+'})
kit.cyl("cell", 9.0, 6.0, 0.0, 6.0, BT, P["steel"], 32)
kit.part_anchor("cell", 0.0, 6.0, 7.6)
kit.export()
