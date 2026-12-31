"""DFRobot Fermion 8421 BCD rotary encoder, horizontal (DFR0722). Units: mm. Z up, board bottom at z=0.
Module 14 x 19 mm from the wiki. Six pins on the -Y edge in the wiki's numbered order: 1 '8', 2 '4', 3 '2', 4 '1' (BCD outputs),
5 C (common, to VCC), 6 X (common, to GND). The rotary switch body is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(14.0, 19.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['B8', 'B4', 'B2', 'B1', 'COMV', 'COMG'], -6.35, -7.0, BT, direction='x', label_side=1, label_text={'B8': '8', 'B4': '4', 'B2': '2', 'B1': '1', 'COMV': 'C', 'COMG': 'X'})
kit.cyl("selector", 5.0, 4.0, 0.0, 3.0, BT, P["plastic"], 24)
kit.part_anchor("selector", 0.0, 3.0, 5.6)
kit.export()
