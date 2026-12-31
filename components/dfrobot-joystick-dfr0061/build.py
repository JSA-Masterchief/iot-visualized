"""DFRobot Gravity analog joystick module (DFR0061). Units: mm. Z up, board bottom at z=0.
Module 39 x 35 mm from the wiki's specification table (its height is 30 mm). Three three-pin connectors, left to right
on the -Y edge in the wiki's pinout-image order: X (S, GND, VCC), Y (S, GND, VCC), Z (DATA, VCC, GND). The stick is a
cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(39.0, 35.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['X_S', 'X_GND', 'X_VCC'], -14.54, -15.0, BT, direction='x', label_side=1, label_text={'X_S': 'S', 'X_GND': 'GND', 'X_VCC': 'VCC'})
fam.header_row(['Y_S', 'Y_GND', 'Y_VCC'], -2.54, -15.0, BT, direction='x', label_side=1, label_text={'Y_S': 'S', 'Y_GND': 'GND', 'Y_VCC': 'VCC'})
fam.header_row(['Z_DATA', 'Z_VCC', 'Z_GND'], 9.46, -15.0, BT, direction='x', label_side=1, label_text={'Z_DATA': 'DATA', 'Z_VCC': 'VCC', 'Z_GND': 'GND'})
kit.cyl("stick_base", 9.0, 2.0, 0.0, 0.0, BT, P["plastic"], 36)
kit.cyl("stick", 3.0, 14.0, 0.0, 0.0, BT + 2.0, P["plastic"], 24)
kit.part_anchor("stick", 0.0, 0.0, 17.6)
kit.part_anchor("stick_base", 0.0, 0.0, 3.6)
kit.export()
