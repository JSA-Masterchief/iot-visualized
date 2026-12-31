"""DFRobot Fermion TCS3430 tristimulus colour sensor (SEN0403). Units: mm. Z up, board bottom at z=0.
Board 22 x 15 mm from the wiki. The six-pin header is on the -Y edge in the wiki's numbered order: 1 +, 2 -, 3 SCL,
4 SDA, 5 LED (drive LED), 6 INT. The colour chip is a block placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 15.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'LED', 'INT'], -6.35, -5.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA', 'LED': 'LED', 'INT': 'INT'})
kit.box("colour_ic", 4.5, 4.5, 1.2, -4.0, 1.5, BT, P["ic"], 0.1)
kit.box("lens", 3.0, 3.0, 0.8, 4.5, 1.5, BT, P["white"], 0.2)
kit.part_anchor("colour_ic", -4.0, 1.5, 2.8)
kit.part_anchor("lens", 4.5, 1.5, 2.4000000000000004)
kit.export()
