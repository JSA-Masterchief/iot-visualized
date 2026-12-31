"""DFRobot Gravity digital 16 A relay module (DFR0251). Units: mm. Z up, board bottom at z=0, relay up.
Module 47 x 32 x 27 mm from the wiki (the wiki gives the size without the shell). The board here uses 47 x 32 mm.
The seven-pin row is placed by eye on the -Y edge in the wiki's numbered order (1 to 7). The relay and the load
terminals are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(47.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'VCC', 'GND', 'NC', 'COM', 'NO', 'LED'], -7.62, -12.5, BT, direction='x', label_side=1, label_text={'D': 'D', 'VCC': '+', 'GND': '-', 'NC': 'NC', 'COM': 'COM', 'NO': 'NO', 'LED': 'LED'})
kit.box("relay_body", 22.0, 15.0, 20.0, 0.0, 2.0, BT, P["ic"], 0.3)
kit.box("load_terminals", 20.0, 8.0, 8.0, 0.0, 12.0, BT, P["plastic"], 0.3)
kit.part_anchor("relay", 0.0, 2.0, 22.6)
kit.part_anchor("terminals", 0.0, 12.0, 10.6)
kit.export()
