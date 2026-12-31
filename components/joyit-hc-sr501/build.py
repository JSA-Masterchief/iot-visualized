"""Joy-IT SEN-HC-SR501 PIR motion sensor. Units: mm. Z up, board bottom at z=0.
Board 32 x 24 mm and height 23 mm are from the datasheet. The three pins GND, DATA, VCC are the labels in the manual's adjusting pictures. The dome
and the two potentiometers are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 24.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'DATA', 'VCC'], -2.54, -9.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'DATA': 'DATA', 'VCC': 'VCC'})
kit.dome("pir_dome", 11.0, 0.0, 3.0, BT, P["white"], 1.0)
kit.box("pot_a", 5.0, 5.0, 4.0, -10.0, -8.0, BT, P["amber"], 0.2)
kit.box("pot_b", 5.0, 5.0, 4.0, -4.0, -8.0, BT, P["amber"], 0.2)
kit.part_anchor("pir_lens", 0.0, 3.0, 12.6)
kit.part_anchor("pot_sensitivity", -10.0, -8.0, 5.6)
kit.part_anchor("pot_hold", -4.0, -8.0, 5.6)
kit.export()
