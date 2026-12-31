"""Joy-IT KY-054 phototransistor module (SEN-KY054, HLPT550B5H5). Units: mm. Z up, board bottom at z=0.
Board 28 x 15 mm is from the datasheet (height 7 mm). Three-pin header S, +, - as drawn on the board in the manual picture. The
phototransistor is a simple cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(28.0, 15.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -4.90, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': '+', 'GND': '-'})
kit.cyl("phototransistor", 2.5, 5.0, 0.0, 2.0, BT, P["white"], 24)
kit.part_anchor("phototransistor", 0.0, 2.0, 6.6)
kit.export()
