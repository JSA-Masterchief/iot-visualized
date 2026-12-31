"""Joy-IT SEN-GP2Y1014AU optical dust sensor. Units: mm. Z up, board bottom at z=0.
Overall size 46 x 33 mm is from the datasheet. The four pins OUT, ILED, GND, VCC are the label order in the manual's wiring
picture (top to bottom). The sensor housing is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(33.0, 46.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['OUT', 'ILED', 'GND', 'VCC'], 13.50, 10.00, BT, direction='y', label_side=-1, label_text={'OUT': 'OUT', 'ILED': 'ILED', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("dust_housing", 22.0, 30.0, 12.0, -3.0, 0.0, BT, P["ic"], 0.3)
kit.part_anchor("dust_sensor", -3.0, 0.0, 13.6)
kit.export()
