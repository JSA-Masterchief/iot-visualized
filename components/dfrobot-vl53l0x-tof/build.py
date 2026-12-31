"""DFRobot Gravity VL53L0X time-of-flight distance sensor (SEN0245). Units: mm. Z up, board bottom at z=0, chip up.
The wiki gives the board only in inches (0.79 x 0.87 in); the model uses 20.1 x 22.1 mm converted from those figures.
The four-wire lead is placed by eye on the -Y edge. The optical window and chip are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.1, 22.1, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'C', 'GND', 'VCC'], -3.81, -9.5, BT, direction='x', label_side=1, label_text={'D': 'D', 'C': 'C', 'GND': '-', 'VCC': '+'})
kit.box("tof_chip", 4.0, 4.0, 1.2, 0.0, 1.0, BT, P["ic"], 0.1)
kit.box("window", 6.0, 2.0, 0.4, 0.0, 5.5, BT, P["plastic"], 0.1)
kit.cyl("emitter", 1.2, 0.8, -4.0, 4.0, BT, P["steel"], 16)
kit.part_anchor("sensor", 0.0, 1.0, 3.2)
kit.part_anchor("window", 0, 0, 4.0)
kit.export()
