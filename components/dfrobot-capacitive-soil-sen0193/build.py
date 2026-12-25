"""DFRobot Gravity capacitive soil moisture sensor (SEN0193). Units: mm. Z up, board bottom at z=0, probe along X.
Probe board 98 x 23 mm from the wiki (3.86 x 0.905 in). The three-pin PH2.0 connector is at the +X end and its pin
order (GND, VCC, SIG) is from the schematic PDF. The sensing fingers, regulator and timer are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(98.0, 23.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND_1', 'VCC', 'SIG'], 44.0, 6.0, BT, direction='y', label_side=-1, label_text={'GND_1': 'GND', 'VCC': 'VCC', 'SIG': 'SIG'})
kit.box("sensing_fingers", 70.0, 14.0, 0.2, -10.0, 0.0, BT, P["gold"], 0.0)
kit.box("regulator", 3.5, 3.5, 1.2, 28.0, -4.0, BT, P["ic"], 0.1)
fam.chip_text("3.0V", 0.7, 28.0, -4.0, BT + 1.25)
kit.box("timer", 5.0, 4.0, 1.6, 18.0, 5.0, BT, P["ic"], 0.1)
fam.chip_text("555", 0.8, 18.0, 5.0, BT + 1.65)
kit.part_anchor("probe", -10.0, 0.0, 1.8)
kit.part_anchor("regulator", 28.0, -4.0, 3.0)
kit.part_anchor("timer", 18.0, 5.0, 3.4000000000000004)
kit.export()
