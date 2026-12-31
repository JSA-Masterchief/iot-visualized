"""Joy-IT KY-039 heartbeat sensor (SEN-KY039HS). Units: mm. Z up, board bottom at z=0.
Size 16 x 78 x 3 mm is from the datasheet. The module is a small board on a three-wire lead (white 5 V, grey GND, black A0
in the manual); the header stands in for the three leads. The IR pair is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(16.0, 78.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SIG'], -2.54, -36.40, BT, direction='x', label_side=1, label_text={'VCC': '5V', 'GND': 'GND', 'SIG': 'A0'})
kit.box("ir_pair", 8.0, 6.0, 3.0, 0.0, 30.0, BT, P["ic"], 0.2)
kit.part_anchor("ir_pair", 0.0, 30.0, 4.6)
kit.export()
