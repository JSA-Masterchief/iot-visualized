"""Keyestudio 8-channel 5 V relay module (Ks0059). Units: mm. Z up, board bottom at z=0.
The wiki gives no pin numbers and no board size, so the outline is placed by eye. The header order follows the wiki's
pin list: controlling ends first, then VCC, then GND. Each relay is a simple block."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(80.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['IN1', 'IN2', 'IN3', 'IN4', 'IN5', 'IN6', 'IN7', 'IN8', 'VCC', 'GND'], -11.43, -12.40, BT, direction='x', label_side=1, label_text={'IN1': '1', 'IN2': '2', 'IN3': '3', 'IN4': '4', 'IN5': '5', 'IN6': '6', 'IN7': '7', 'IN8': '8', 'VCC': '+', 'GND': '-'})
kit.box("relay_0", 8.0, 9.0, 14.0, -31.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_1", 8.0, 9.0, 14.0, -22.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_2", 8.0, 9.0, 14.0, -13.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_3", 8.0, 9.0, 14.0, -4.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_4", 8.0, 9.0, 14.0, 4.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_5", 8.0, 9.0, 14.0, 13.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_6", 8.0, 9.0, 14.0, 22.5, 6.0, BT, P["plastic"], 0.3)
kit.box("relay_7", 8.0, 9.0, 14.0, 31.5, 6.0, BT, P["plastic"], 0.3)
kit.part_anchor("relay_1", -31.5, 6.0, 8.6)
kit.part_anchor("relay_2", -22.5, 6.0, 8.6)
kit.export()
