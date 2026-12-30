"""Keyestudio MAX6675 K-type thermocouple converter module (Ks0169). Units: mm. Z up, board bottom at z=0.
Header labels on the wiki photo: GND, VCC, SCK, CS, SO (in that order). The wiki gives no board size: the 40 x 30 mm
outline is placed by eye. The two-way screw terminal for the thermocouple is a box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SCK', 'CS', 'SO'], -5.08, -12.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SCK': 'SCK', 'CS': 'CS', 'SO': 'SO'})
kit.box("max_ic", 6.0, 4.0, 1.5, -2.0, 2.0, BT, P["ic"], 0.1)
kit.box("tc_terminal", 8.0, 6.0, 4.0, 12.0, 9.0, BT, P["pcb_teal"], 0.2)
kit.part_anchor("max_chip", -2.0, 2.0, 3.1)
kit.part_anchor("tc_terminal", 12.0, 9.0, 5.6)
kit.export()
