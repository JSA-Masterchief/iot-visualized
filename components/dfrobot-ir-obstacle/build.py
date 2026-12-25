"""DFRobot Gravity IR obstacle avoidance sensor (SEN0019). Units: mm. Z up, board bottom at z=0, lenses facing up.
Board 45 x 18 mm from the wiki. The three-pin header is placed by eye at one end. The IR emitter and receiver lenses
are cylinders placed by eye; the wiki gives no drawing with their positions."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(45.0, 18.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'OUT'], -2.54, -6.0, BT, direction='x', label_side=-1, label_text={'VCC': '5V', 'GND': 'GND', 'OUT': 'OUT'})
kit.cyl("ir_emitter", 2.5, 3.0, -9.0, 2.0, BT, kit.mat("ir_lens", (0.18, 0.12, 0.16), 0, .2), 24)
kit.cyl("ir_receiver", 2.5, 3.0, 9.0, 2.0, BT, kit.mat("ir_lens2", (0.18, 0.12, 0.16), 0, .2), 24)
fam.chip_text("IR", 1.2, 0.0, 6.0, BT + 0.02)
kit.part_anchor("emitter", -9.0, 2.0, 4.6)
kit.part_anchor("receiver", 9.0, 2.0, 4.6)
kit.part_anchor("connector", -2.54, -6.0, 4.6)
kit.export()
