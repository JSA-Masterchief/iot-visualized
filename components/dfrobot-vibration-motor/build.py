"""DFRobot Gravity vibration motor module (DFR0440). Units: mm. Z up, board bottom at z=0, motor on top.
Board 30 x 22 mm from the wiki. The three-pin header is placed by eye on the bottom edge. The motor body is a
cylinder placed by eye; the wiki gives no size for it."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -8.0, BT, direction='x', label_side=-1, label_text={'SIG': 'S', 'VCC': 'VCC', 'GND': 'GND'})
kit.cyl("motor_body", 5.0, 6.0, 4.0, 2.0, BT, kit.mat("motor_can", (0.72, 0.73, 0.75), 1, .35), 32)
kit.cyl("motor_cap", 5.2, 0.6, 4.0, 2.0, BT + 6.0, P["steel"], 32)
kit.box("driver_chip", 3.0, 3.0, 1.0, -7.0, 2.0, BT, P["ic"], 0.05)
fam.chip_text("VIB", 1.2, -7.0, 6.0, BT + 0.02)
kit.part_anchor("motor", 4.0, 2.0, 7.6)
kit.part_anchor("connector", -2.54, -8.0, 4.6)
kit.export()
