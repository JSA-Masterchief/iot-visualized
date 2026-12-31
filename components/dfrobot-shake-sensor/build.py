"""DFRobot Gravity digital shake sensor (SEN0289). Units: mm. Z up, board bottom at z=0, chip up.
Board 30 x 22 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's list order
(VCC, GND, Digital). The shake switch and the two indicator LEDs are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DO'], -2.54, -9.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'DO': 'D'})
kit.cyl("shake_switch", 2.5, 3.0, 0.0, 2.0, BT, P["steel"], 24)
kit.cyl("power_led", 1.0, 0.8, -8.0, 6.0, BT, P["red"], 16)
kit.cyl("shake_led", 1.0, 0.8, 8.0, 6.0, BT, P["plastic"], 16)
kit.part_anchor("switch", 0.0, 2.0, 4.6)
kit.part_anchor("power_led", 0, 0, 4.0)
kit.part_anchor("shake_led", 0, 0, 4.0)
kit.export()
