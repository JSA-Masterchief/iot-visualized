"""DFRobot Gravity analog rotation sensor, 3600 degree (DFR0058). Units: mm. Z up, board bottom at z=0.
Board 50 x 22 mm from the wiki. The three-pin Gravity row is placed by eye on the -Y edge in the wiki's wire order.
The multi-turn sensor body is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(50.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SIG': 'A'})
kit.cyl("multi_turn_body", 9.0, 5.0, 0.0, 2.0, BT, P["plastic"], 40)
kit.cyl("dial", 6.0, 1.2, 0.0, 2.0, BT + 5.0, P["plastic"], 40)
kit.part_anchor("sensor", 0.0, 2.0, 7.6)
kit.part_anchor("dial", 0, 0, 4.0)
kit.export()
