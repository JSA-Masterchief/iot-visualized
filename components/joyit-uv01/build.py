"""Joy-IT SEN-UV01 analog UV sensor (GUVA-S12SD). Units: mm. Z up, board bottom at z=0.
Board 28 x 12 mm is from the datasheet. The three pins VCC, OUT, GND are the order of the labels in the manual picture
(top to bottom). The photodiode window is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(28.0, 12.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'OUT', 'GND'], -12.00, 2.54, BT, direction='y', label_side=1, label_text={'VCC': 'VCC', 'OUT': 'OUT', 'GND': 'GND'})
kit.box("guva_window", 4.0, 4.0, 1.5, 4.0, 0.0, BT, P["white"], 0.1)
kit.part_anchor("uv_photodiode", 4.0, 0.0, 3.1)
kit.export()
