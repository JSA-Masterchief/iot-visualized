"""Joy-IT SEN-BUMP01 bump sensor (micro switch with a lever). Units: mm. Z up, board bottom at z=0.
The datasheet size '2 x 6 x 25 mm' does not match the photo, so the 22 x 16 mm board is placed by eye. Pin order GND, VCC, OUT is
the label order printed on the board in the manual picture."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(16.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'OUT'], -2.54, -8.40, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'OUT': 'OUT'})
kit.box("switch_body", 10.0, 6.0, 6.0, 0.0, 4.0, BT, P["ic"], 0.2)
kit.box("switch_lever", 1.0, 10.0, 0.5, 0.0, 10.0, BT, P["tin"], 0.0)
kit.part_anchor("micro_switch", 0.0, 4.0, 7.6)
kit.part_anchor("status_led", 4.5, -2.0, 2.2)
kit.export()
