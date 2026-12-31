"""DFRobot Gravity analog ambient light sensor TEMT6000 (SEN0043). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki's specification table. Three pins on the -Y edge in the wiki's cable-colour order: black GND, red VCC, other (output). The TEMT6000 detector is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'OUT'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'OUT': 'OUT'})
kit.box("temt_body", 6.0, 5.0, 4.0, -9.0, 2.0, BT, P["ic"], 0.3)
kit.part_anchor("temt_body", -9.0, 2.0, 5.6)
kit.export()
