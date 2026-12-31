"""Joy-IT SEN-HX711-01 load cell (1 kg) with HX711 amplifier board. Units: mm. Z up, board bottom at z=0.
The amplifier PCB is 34.2 x 20 x 3 mm (datasheet); the four-pin header VCC, GND, SCK, DT is along one edge and the four load cell wires
E+, E-, A-, A+ along the other (the cell itself, 80 x 15 x 14.2 mm, is on a 25 cm cable and not drawn). The HX711 chip is placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(34.2, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCK', 'DT'], -3.81, -7.40, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCK': 'SCK', 'DT': 'DT'})
fam.header_row(['E_POS', 'E_NEG', 'A_NEG', 'A_POS'], -3.81, 7.00, BT, direction='x', label_side=-1, label_text={'E_POS': 'E+', 'E_NEG': 'E-', 'A_NEG': 'A-', 'A_POS': 'A+'})
kit.box("hx711_chip", 5.0, 4.0, 1.5, 8.0, 0.0, BT, P["ic"], 0.05)
kit.part_anchor("hx711_chip", 8.0, 0.0, 3.1)
kit.export()
