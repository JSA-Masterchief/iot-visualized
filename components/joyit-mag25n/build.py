"""Joy-IT SEN-MAG25N electromagnet module (25 N). Units: mm. Z up, board bottom at z=0.
Size 46 x 27 x 21 mm is from the datasheet. Pin order GND, SIG, VCC is the board label order in the manual's wiring picture (page 3).
The magnet is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 46.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'SIG', 'VCC'], -2.54, -20.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'SIG': 'SIG', 'VCC': 'VCC'})
kit.cyl("magnet_shell", 10.0, 18.0, 0.0, 8.0, BT, P["steel"], 32)
kit.part_anchor("electromagnet", 0.0, 8.0, 19.6)
kit.export()
