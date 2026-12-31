"""Joy-IT KY-024 linear magnetic Hall sensor module (SEN-KY024LM). Units: mm. Z up, board bottom at z=0.
Overall size 45 x 15 x 14 mm is from the datasheet. The four-pin header order is the Equipment Overview picture
(A0, G, +, D0). The Hall element and the potentiometer are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(45.0, 15.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['A0', 'GND', 'VCC', 'D0'], -3.81, -4.90, BT, direction='x', label_side=1, label_text={'A0': 'A0', 'GND': 'G', 'VCC': '+', 'D0': 'D0'})
kit.box("hall_ic", 4.0, 4.0, 1.5, 0.0, 1.0, BT, P["ic"], 0.1)
kit.box("pot_body", 4.0, 4.0, 3.0, 11.0, 1.0, BT, P["steel"], 0.2)
kit.part_anchor("hall_sensor", 0.0, 1.0, 3.1)
kit.part_anchor("pot_threshold", 11.0, 1.0, 4.6)
kit.export()
