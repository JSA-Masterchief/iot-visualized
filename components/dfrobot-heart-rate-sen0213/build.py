"""DFRobot Gravity analog heart rate monitor sensor (SEN0213). Units: mm. Z up, board bottom at z=0.
Board 35 x 22 mm from the wiki's specification table. The three-pin Gravity header is on the -Y edge in the wiki's
pinout-image order: GND, VCC, Analog out. The 3.5 mm biomedical jack is a fitting on the left edge, placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(35.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'AOUT'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'AOUT': 'A'})
kit.box("ppg_ic", 5.0, 5.0, 1.2, 0.0, 1.0, BT, P["ic"], 0.1)
kit.box("jack_3p5", 6.0, 6.0, 5.0, -13.0, 0.0, BT, P["steel"], 0.3)
kit.part_anchor("ppg_chip", 0.0, 1.0, 2.8)
kit.part_anchor("jack_3p5", -13.0, 0.0, 6.6)
kit.export()
