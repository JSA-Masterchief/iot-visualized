"""DFRobot Gravity photoelectric liquid level sensor FS-IR02 (SEN0205). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki gives no board size on the page, so this 30 x 20 mm outline is a placeholder.
Left connector (probe side): GND, GND, VCC, IN. Right connector (output side): OUT, VCC, GND. The probe cable is not drawn.
The two connector blocks are placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['LGND1', 'LGND2', 'LVCC', 'LIN'], -16.0, 7.0, BT, direction='y', label_side=1, label_text={'LGND1': 'GND', 'LGND2': 'GND', 'LVCC': 'VCC', 'LIN': 'IN'})
fam.header_row(['ROUT', 'RVCC', 'RGND'], 10.0, 7.0, BT, direction='y', label_side=1, label_text={'ROUT': 'OUT', 'RVCC': 'VCC', 'RGND': 'GND'})
kit.box("level_ic", 5.0, 5.0, 1.2, 0.0, 0.0, BT, P["ic"], 0.1)
kit.part_anchor("level_chip", 0.0, 0.0, 2.8)
kit.export()
