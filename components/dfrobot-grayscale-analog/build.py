"""DFRobot Gravity analog grayscale sensor (DFR0022). Units: mm. Z up, board bottom at z=0, sensor up.
Board 22 x 30 mm from the wiki. The three-wire lead is placed by eye on the -Y edge in the wiki's wire order. The
photodiode is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -13.5, BT, direction='x', label_side=1, label_text={'SIG': 'A', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("photo_ic", 4.0, 4.0, 1.0, 0.0, 4.0, BT, P["ic"], 0.1)
kit.cyl("photodiode", 2.0, 0.8, 0.0, 9.0, BT, P["plastic"], 24)
kit.part_anchor("sensor", 0.0, 4.0, 2.8)
kit.export()
