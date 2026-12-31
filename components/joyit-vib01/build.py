"""Joy-IT SEN-VIB01 analog piezoelectric vibration sensor. Units: mm. Z up, board bottom at z=0.
Overall size 36 x 20 mm is from the datasheet. Pin order G, NC, S is the label order in the manual picture. The piezo disc
(15 mm ceramic on a 20 mm metal plate, datasheet) is a simple disc placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(36.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['G', 'NC', 'S'], -12.00, 2.54, BT, direction='y', label_side=1, label_text={'G': 'G', 'NC': 'NC', 'S': 'S'})
kit.cyl("piezo_plate", 10.0, 0.4, 5.0, 0.0, BT, P["tin"], 32)
kit.cyl("piezo_ceramic", 7.5, 0.4, 5.0, 0.0, BT + 0.4, P["gold"], 32)
kit.part_anchor("piezo_disc", 5.0, 0.0, 2.4000000000000004)
kit.export()
