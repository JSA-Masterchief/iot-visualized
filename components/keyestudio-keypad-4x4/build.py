"""Keyestudio large-button 4 x 4 matrix keypad (Ks0060). Units: mm. Z up, board bottom at z=0.
The wiki says 'connect module pin 1-8 in sequence to board digital pin 2-9', and its sketch takes rows on pins 1-4
and columns on pins 5-8. The board size is not on the wiki: the 50 x 50 mm outline is placed by eye. The 16 buttons
are simple shapes on a 4 x 4 grid."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(50.0, 50.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['R1', 'R2', 'R3', 'R4', 'C1', 'C2', 'C3', 'C4'], -8.89, -22.40, BT, direction='x', label_side=1, label_text={'R1': '1', 'R2': '2', 'R3': '3', 'R4': '4', 'C1': '5', 'C2': '6', 'C3': '7', 'C4': '8'})
buttons = []
for i in range(4):
    for j in range(4):
        kit.cyl('key_%d_%d' % (i, j), 3.5, 2.0, -7.5 + 5.0 * j, -2.5 + 5.0 * i, BT, P['plastic'], 24)
kit.part_anchor("keypad_grid", 0.0, 0.0, 3.6)
kit.export()
