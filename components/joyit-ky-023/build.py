"""Joy-IT KY-023 joystick module (COM-KY023JM). Units: mm. Z up, board bottom at z=0.
Overall size 34 x 39 x 26 mm is from the datasheet. The five-pin header order is the Equipment Overview picture
(GND, +5V, VRx, VRy, SW, top to bottom). The stick, the knob and the board are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(34.0, 39.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'VRX', 'VRY', 'SW'], -5.08, -16.90, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': '+5V', 'VRX': 'VRx', 'VRY': 'VRy', 'SW': 'SW'})
kit.cyl("stick_base", 12.0, 6.0, 0.0, 2.0, BT, P["plastic"], 32)
kit.cyl("stick_top", 4.0, 14.0, 0.0, 2.0, BT + 6.0, P["steel"], 24)
kit.part_anchor("joystick_stick", 0.0, 2.0, 21.6)
kit.part_anchor("pot_x", -6.0, -4.0, 3.6)
kit.part_anchor("pot_y", 6.0, -4.0, 3.6)
kit.export()
