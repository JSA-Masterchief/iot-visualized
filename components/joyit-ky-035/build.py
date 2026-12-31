"""Joy-IT KY-035 analog magnetic sensor (Bihor magnet sensor, AH49E Hall element). Units: mm. Z up, board bottom at z=0.
The PDF gives no board size, so the 30 x 20 mm outline is placed by eye. The three-pin header order is the
pin list in the manual (1 Ground, 2 +, 3 S). The Hall element is a simple shape."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -7.40, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'SIG': 'S'})
kit.box("ah49e_hall", 4.0, 3.0, 4.0, 0.0, 3.0, BT, P["ic"], 0.1)
kit.part_anchor("hall_element", 0.0, 3.0, 5.6)
kit.export()
