"""Joy-IT SBC-SoundModule (ISD1820 recorder). Units: mm. Z up, board bottom at z=0.
Board 43 x 39 mm and height 12 mm are from the datasheet. The six-pin header VCC, GND, FT, P-L, P-E, REC and the two speaker pads SP+, SP- are read
from the manual's picture (page 3). The microphone and three buttons are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(43.0, 39.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'FT', 'P_L', 'P_E', 'REC'], -17.00, 15.50, BT, direction='y', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'FT': 'FT', 'P_L': 'P-L', 'P_E': 'P-E', 'REC': 'REC'})
fam.header_row(['SP_POS', 'SP_NEG'], 17.00, -14.50, BT, direction='y', label_side=-1, label_text={'SP_POS': 'SP+', 'SP_NEG': 'SP-'})
kit.cyl("mic", 5.0, 5.5, 5.0, 8.0, BT, P["steel"], 32)
kit.box("button_rec", 6.0, 6.0, 3.5, -8.0, -13.0, BT, P["red"], 0.3)
kit.box("button_playe", 6.0, 6.0, 3.5, 0.0, -13.0, BT, P["ic"], 0.3)
kit.part_anchor("isd1820_chip", 0.0, 2.0, 3.1)
kit.part_anchor("microphone", 5.0, 8.0, 7.1)
kit.part_anchor("buttons", -4.0, -13.0, 5.1)
kit.export()
