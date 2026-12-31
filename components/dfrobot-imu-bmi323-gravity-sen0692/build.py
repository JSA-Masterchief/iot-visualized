"""DFRobot Gravity BMI323 6-DOF IMU (SEN0692). Units: mm. Z up, board bottom at z=0.
PCB 32 x 27 mm from the wiki's table. Six pins on the -Y edge in the wiki's pin-table order: + (3.3-5 V), - (GND), C/R (SCL or RXD), D/T (SDA or TXD), INT1, INT2. The BMI323 chip is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'C_R', 'D_T', 'INT1', 'INT2'], -6.35, -11.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'C_R': 'C/R', 'D_T': 'D/T', 'INT1': 'INT1', 'INT2': 'INT2'})
kit.box("bmi323_chip", 3.0, 3.0, 0.9, 0.0, 4.0, BT, P["ic"], 0.1)
kit.part_anchor("bmi323_chip", 0.0, 4.0, 2.5)
kit.export()
