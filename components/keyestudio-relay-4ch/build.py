"""Keyestudio 4-channel relay module (Ks0058). Units: mm. Z up, board bottom at z=0.
The wiki gives no pin numbers and no board size, so the outline is placed by eye. The header order follows the wiki's
pin list: controlling ends first, then VCC, then GND. Each relay is a simple block."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(44.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['IN1', 'IN2', 'IN3', 'IN4', 'VCC', 'GND'], -6.35, -12.40, BT, direction='x', label_side=1, label_text={'IN1': '1', 'IN2': '2', 'IN3': '3', 'IN4': '4', 'VCC': '+', 'GND': '-'})
kit.box("relay_0", 8.0, 9.0, 14.0, -13.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_1", 8.0, 9.0, 14.0, -4.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_2", 8.0, 9.0, 14.0, 4.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_3", 8.0, 9.0, 14.0, 13.5, 6.0, BT, P["plastic"], 0.3)
kit.part_anchor("relay_1", -13.5, 6.0, 8.6)
kit.part_anchor("relay_2", -4.5, 6.0, 8.6)
kit.export()
