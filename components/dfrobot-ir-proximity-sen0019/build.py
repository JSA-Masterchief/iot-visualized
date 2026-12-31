"""DFRobot Gravity digital adjustable infrared proximity sensor (SEN0019). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 30 x 22 mm board here is a PLACEHOLDER placed by eye, not a measured size. The
three-wire lead is placed by eye on the -Y edge in the wiki's list order (5 V, GND, Signal). The emitter and receiver
are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SIG'], -2.54, -9.5, BT, direction='x', label_side=1, label_text={'VCC': '5V', 'GND': 'GND', 'SIG': 'S'})
kit.cyl("ir_emitter", 1.4, 1.2, -4.0, 4.0, BT, P["white"], 16)
kit.cyl("ir_receiver", 1.4, 1.2, 4.0, 4.0, BT, P["steel"], 16)
kit.box("sensor_ic", 6.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.part_anchor("sensor", 0.0, 2.0, 2.8)
kit.part_anchor("ir_emitter", 0, 0, 4.0)
kit.part_anchor("ir_receiver", 0, 0, 4.0)
kit.export()
