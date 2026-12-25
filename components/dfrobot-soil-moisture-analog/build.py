"""DFRobot Gravity analog soil moisture sensor (SEN0114). Units: mm. Z up, board bottom at z=0, the probe blade toward -X.
Overall size 60 x 20 x 5 mm from the wiki. The probe blade is a flat board 60 x 20 mm, with a 1.6 mm board and a
5 mm housing at the head. The three-pin header is placed by eye at the head end. The wiki gives no drawing."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(60.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['AOUT', 'GND', 'VCC'], 26.0, 2.54, BT, direction='y', label_side=1, label_text={'AOUT': 'A', 'GND': '-', 'VCC': '+'})
kit.box("housing", 9.0, 16.0, 3.4, 20.5, 0.0, BT, P["white"], 0.4)
kit.box("probe_chip", 3.0, 3.0, 1.0, 10.0, 0.0, BT, P["ic"], 0.05)
fam.chip_text("SOIL", 1.2, 0.0, -4.0, BT + 0.02)
kit.part_anchor("probe", -10.0, 0.0, 3.6)
kit.part_anchor("housing", 20.5, 0.0, 4.6)
kit.part_anchor("connector", 26.0, 2.54, 4.6)
kit.export()
