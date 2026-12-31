"""DFRobot Gravity analog AC current signal converter (SEN0287). Units: mm. Z up, board bottom at z=0, chip up.
Board 32 x 27 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's numbered order.
The 3.5 mm input jack that takes the transformer probe is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -11.5, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'SIG': 'A'})
kit.box("convert_ic", 5.0, 5.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.cyl("probe_jack", 2.0, 5.0, 9.0, 6.0, BT, P["steel"], 24)
kit.part_anchor("converter", 0.0, 2.0, 2.8)
kit.part_anchor("probe_jack", 9.0, 6.0, 4.1)
kit.export()
