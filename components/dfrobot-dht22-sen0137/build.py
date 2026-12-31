"""DFRobot Gravity DHT22 temperature and humidity sensor module (SEN0137). Units: mm. Z up, board bottom at z=0.
Module 38 x 20 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's numbered order.
The sensor body with its grille is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(38.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("dht_body", 12.0, 12.0, 5.0, 0.0, 2.0, BT, P["white"], 0.4)
kit.box("grille", 10.0, 10.0, 0.4, 0.0, 2.0, BT + 5.0, P["mesh"], 0.0)
kit.part_anchor("sensor", 0.0, 2.0, 7.1)
kit.part_anchor("grille", 0, 0, 4.0)
kit.export()
