"""DFRobot Gravity LED switch, five-pack unit (DFR0789). Units: mm. Z up, board bottom at z=0.
Board 27 x 26.5 mm from the wiki. Three pins on the -Y edge in the wiki's silk-screen order: D (control port),
+ (VCC), - (GND). The LED switch cap and driver chip are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 26.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'VCC', 'GND'], -2.54, -10.5, BT, direction='x', label_side=1, label_text={'D': 'D', 'VCC': '+', 'GND': '-'})
kit.cyl("cap", 9.0, 2.0, 0.0, 3.0, BT, P["red"], 32)
kit.box("driver_ic", 4.0, 4.0, 1.0, 0.0, -6.0, BT, P["ic"], 0.1)
kit.part_anchor("cap_button", 0.0, 3.0, 3.6)
kit.part_anchor("driver_ic", 0.0, -6.0, 2.6)
kit.export()
