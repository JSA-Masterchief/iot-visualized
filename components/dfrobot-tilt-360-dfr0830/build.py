"""DFRobot Gravity digital 360-degree tilt sensor (DFR0830). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 22 x 30 mm outline is a PLACEHOLDER. Three pins on the -Y edge in the wiki's order: D (digital output), + (power), - (ground). The steel ball switch is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['D', 'VCC', 'GND'], -2.54, -12.5, BT, direction='x', label_side=1, label_text={'D': 'D', 'VCC': '+', 'GND': '-'})
kit.cyl("ball_switch", 6.0, 8.0, 0.0, 0.0, BT, P["steel"], 32)
kit.box("ball_cap", 10.0, 10.0, 2.0, 0.0, 0.0, BT + 8.0, P["plastic"], 0.5)
kit.part_anchor("ball_switch", 0.0, 0.0, 2.1)
kit.part_anchor("ball_cap", 0.0, 0.0, 2.6)
kit.export()
