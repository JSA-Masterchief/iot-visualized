"""DFRobot Gravity tipping bucket rainfall sensor (SEN0575). Units: mm. Z up, board bottom at z=0.
PCB 32 x 37 mm from the wiki's specification table. Four pins on the -Y edge in the wiki's numbered order: 1 D/T (SDA or TX), 2 C/R (SCL or RX), 3 - (GND), 4 + (3.3V/5V). The bucket is a shape placed by eye (the wiki gives its size as 118 x 59 x 80 mm)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 37.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D_T', 'C_R', 'GND', 'VCC'], -3.81, -16.0, BT, direction='x', label_side=1, label_text={'D_T': 'D/T', 'C_R': 'C/R', 'GND': '-', 'VCC': '+'})
kit.cyl("bucket", 30.0, 14.0, 0.0, 6.0, BT + 2.0, P["plastic"], 48)
kit.part_anchor("bucket", 0.0, 6.0, 3.6)
kit.export()
