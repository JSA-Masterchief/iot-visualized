"""DFRobot Gravity ML8511 analog UV sensor (SEN0175). Units: mm. Z up, board bottom at z=0, sensor up.
Board 30 x 22 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's list order
(VCC, GND, Signal). The UV photodiode window is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SIG'], -2.54, -9.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SIG': 'S'})
kit.box("uv_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("uv_window", 4.0, 4.0, 0.3, 0.0, 4.5, BT, P["plastic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.8)
kit.part_anchor("uv_window", 0, 0, 4.0)
kit.export()
