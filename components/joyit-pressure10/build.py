"""Joy-IT SEN-Pressure10 thin-film pressure sensor (0 - 10 kg). Units: mm. Z up, board bottom at z=0.
Overall size 75 x 20 mm is from the datasheet; the board is placed at one end of the strip. Pin order G, V, S is the label order on
the board picture. The strip is a thin box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 28.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['G', 'V', 'S'], -2.54, -11.40, BT, direction='x', label_side=1, label_text={'G': 'G', 'V': 'V', 'S': 'S'})
kit.box("pressure_strip", 4.0, 47.0, 0.25, 0.0, 37.5, BT, P["white"], 0.0)
kit.part_anchor("pressure_strip", 0.0, 37.5, 1.85)
kit.export()
