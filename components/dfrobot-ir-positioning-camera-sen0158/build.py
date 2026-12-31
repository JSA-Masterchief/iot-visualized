"""DFRobot IR positioning camera (SEN0158). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki gives the size as '32 x 16 (cylinder shape)', which is not a flat outline, so this flat
32 x 16 mm block stands in for the body. The four wire leads come out of one edge in the wiki's list order:
VCC+ (red), SDA (yellow), SCL (green), GND (black). The lens and the image chip are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.0, 16.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'SDA', 'SCL', 'GND'], -3.81, -6.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC+', 'SDA': 'SDA', 'SCL': 'SCL', 'GND': 'GND'})
kit.cyl("lens", 6.0, 6.0, 0.0, 2.0, BT, P["crystal"], 28)
kit.box("image_ic", 4.0, 4.0, 1.0, -9.0, 1.0, BT, P["ic"], 0.1)
kit.part_anchor("camera_chip", -9.0, 1.0, 2.6)
kit.part_anchor("lens", 0.0, 2.0, 4.6)
kit.export()
