"""Joy-IT KY-003 Hall magnetic field sensor (SEN-KY003HMS, A3144). Units: mm. Z up, board bottom at z=0.
Board 30 x 15 mm is from the datasheet (height 7 mm). Three-pin header -, +, S as printed on the board in the manual picture. The
A3144 is a TO-92 shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 15.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -4.90, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'SIG': 'S'})
kit.cyl("a3144", 2.5, 4.5, 0.0, 1.5, BT, P["ic"], 24)
kit.box("status_led", 3.0, 1.5, 0.8, 8.0, 1.5, BT, P["red"], 0.0)
kit.part_anchor("hall_sensor", 0.0, 1.5, 6.1)
kit.part_anchor("status_led", 8.0, 1.5, 2.4000000000000004)
kit.export()
