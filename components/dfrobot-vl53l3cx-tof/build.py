"""DFRobot Fermion VL53L3CX time-of-flight distance sensor breakout (SEN0378). Units: mm. Z up, board bottom at z=0.
Board 18 x 15 mm from the wiki. The six-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
emitter and receiver window is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.0, 15.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'XSHUT', 'GPIO1'], -6.35, -6.0, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA', 'XSHUT': 'XSHUT', 'GPIO1': 'GPIO1'})
kit.box("tof_chip", 4.0, 4.0, 1.2, 0.0, 1.0, BT, P["ic"], 0.1)
kit.box("window", 9.0, 2.0, 0.4, 0.0, 4.5, BT, P["plastic"], 0.1)
kit.part_anchor("sensor", 0.0, 1.0, 3.2)
kit.part_anchor("window", 0, 0, 4.0)
kit.export()
