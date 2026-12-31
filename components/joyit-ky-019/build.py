"""Joy-IT KY-019 5 V relay module (COM-KY019RM). Units: mm. Z up, board bottom at z=0.
Board 26 x 38 mm is from the datasheet (height 18 mm). Header S, +, - along one edge; the NC, COM, NO screw terminal along the
opposite edge (board silk). The relay is a blue box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(26.0, 38.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -16.40, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': '+', 'GND': '-'})
fam.header_row(['NC', 'COM', 'NO'], -2.54, 15.00, BT, direction='x', label_side=-1, label_text={'NC': 'NC', 'COM': 'COM', 'NO': 'NO'})
kit.box("relay_body", 15.5, 19.0, 15.0, 0.0, 0.0, BT, P["pcb_blue"], 0.3)
kit.part_anchor("relay", 0.0, 0.0, 16.6)
kit.export()
