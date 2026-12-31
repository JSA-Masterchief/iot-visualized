"""DFRobot Gravity non-contact digital liquid level sensor, Y25-T12V (SEN0204). Units: mm. Z up, board bottom at z=0.
Module 28 x 28 mm from the wiki (ABS housing). The three-wire lead is placed by eye on the -Y edge in the wiki's numbered
order (1 brown VCC, 2 yellow OUT, 3 blue GND). The sensing face is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(28.0, 28.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'OUT', 'GND'], -3.81, -12.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'OUT': 'OUT', 'GND': 'GND'})
kit.box("sensing_face", 20.0, 20.0, 1.0, 0.0, 0.0, BT, P["plastic"], 0.3)
kit.box("level_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT + 1.0, P["ic"], 0.1)
kit.part_anchor("sensor", 0.0, 0.0, 3.6)
kit.part_anchor("sensing_face", 0, 0, 4.0)
kit.export()
