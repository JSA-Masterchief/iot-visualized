"""DFRobot Gravity analog ADKeyboard module V2 (DFR0075). Units: mm. Z up, board bottom at z=0, keys up.
Module 40 x 33 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's order (S, VCC, GND).
The key switches and their resistor network are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 33.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -14.5, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("key_ic", 6.0, 6.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("key_pad", 30.0, 14.0, 1.0, 0.0, 9.0, BT, P["plastic"], 0.2)
kit.part_anchor("keys", 0.0, 9.0, 2.8)
kit.export()
