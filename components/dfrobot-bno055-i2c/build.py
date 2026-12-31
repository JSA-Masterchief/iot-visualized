"""DFRobot Fermion BNO055 intelligent 9-axis sensor breakout (SEN0374). Units: mm. Z up, board bottom at z=0, chip up.
Board 19 x 21 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's list order (VCC, GND,
SCL, SDA, INT). The sensor chip is a simple box."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(19.0, 21.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT'], -5.08, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA', 'INT': 'INT'})
kit.box("imu_chip", 5.0, 5.0, 1.2, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.9000000000000004)
kit.export()
