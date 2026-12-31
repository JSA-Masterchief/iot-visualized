"""DFRobot Gravity analog ORP sensor meter (SEN0165). Units: mm. Z up, board bottom at z=0.
Module 40 x 27 mm from the wiki. The three-pin header is on the -Y edge in the wiki's numbered order: 1 -, 2 +, 3 A.
The BNC probe lead is a cable and is not drawn. The zero-calibration button and the LED are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'OUT'], -2.54, -10.5, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'OUT': 'A'})
kit.box("meter_ic", 6.0, 6.0, 1.2, -6.0, 1.0, BT, P["ic"], 0.1)
kit.cyl("zero_button", 1.8, 1.0, 9.0, 3.0, BT, P["tin"], 16)
kit.cyl("power_led", 1.0, 0.8, 9.0, -4.0, BT, P["green"], 16)
kit.part_anchor("meter_ic", -6.0, 1.0, 2.8)
kit.part_anchor("zero_button", 9.0, 3.0, 2.6)
kit.export()
