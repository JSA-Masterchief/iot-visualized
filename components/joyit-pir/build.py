"""Joy-IT SBC-PIR infrared motion sensor. Units: mm. Z up, board bottom at z=0.
Board 21 x 40 mm is from the datasheet. Pin order Sig, NC, VCC, GND is the numbering 1-4 in the manual's Device Overview. The
dome lens and the potentiometer are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(21.0, 40.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'NC', 'VCC', 'GND'], -3.81, -17.40, BT, direction='x', label_side=1, label_text={'SIG': 'Sig', 'NC': 'NC', 'VCC': 'VCC', 'GND': 'GND'})
kit.dome("fresnel", 9.0, 0.0, 7.0, BT, P["white"], 1.0)
kit.box("pot", 5.0, 5.0, 4.0, 5.0, -4.0, BT, P["pcb_blue"], 0.2)
kit.part_anchor("pir_lens", 0.0, 7.0, 10.6)
kit.part_anchor("pot_range", 5.0, -4.0, 5.6)
kit.export()
