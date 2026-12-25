"""DFRobot Gravity electrochemical oxygen sensor (SEN0322). Units: mm. Z up, board bottom at z=0, sensing cell on top.
# W9 review: board 37 x 27 mm with the sensor cell standing on it (total height 24.5 mm, wiki), Gravity PH connector at the front edge."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(37.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[(-15.5, 10.5), (15.5, 10.5), (-15.5, -10.5), (15.5, -10.5)], hole_r=1.6)
kit.cyl("sensing_cell", 10.5, 22.9, 0.0, 2.0, BT, kit.mat("o2_cell", (0.55, 0.62, 0.72), 0, .5), 40)
kit.cyl("cell_top", 9.5, 0.1, 0.0, 2.0, BT + 22.8, P["ic"], 40)
kit.box("ph_connector", 10.9, 6.0, 5.5, 0.0, -11.5, BT, P["white"], 0.2)
for pid, x in (("SDA", -3.0), ("SCL", -1.0), ("GND", 1.0), ("VCC", 3.0)):
    kit.pin_anchor(pid, x, -11.5, BT + 6.3)
kit.part_anchor("cell", 0.0, 2.0, BT + 23.0)
kit.part_anchor("board", -12.0, 8.0, BT + 0.5)
kit.part_anchor("connector", 0.0, -11.5, BT + 6.3)
kit.export()
