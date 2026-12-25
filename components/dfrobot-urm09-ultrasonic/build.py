"""DFRobot Gravity URM09 analog ultrasonic sensor (SEN0307). Units: mm. Z up, board bottom at z=0, transducers up.
Board 47 x 22 mm from the wiki (1.85 x 0.87 in). The three-pin header is placed by eye on the front edge.
The two transducers are simplified cylinders placed by eye; the wiki gives no transducer size."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(47.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'A'], -2.54, -8.0, BT, direction='x', label_side=-1, label_text={'GND': '-', 'VCC': '+', 'A': 'A'})
kit.cyl("transducer_a", 6.5, 8.0, -11.0, 2.0, BT, P["steel"], 32)
kit.cyl("transducer_b", 6.5, 8.0, 11.0, 2.0, BT, P["steel"], 32)
kit.cyl("transducer_ring_a", 7.0, 0.8, -11.0, 2.0, BT, P["plastic"], 32)
kit.cyl("transducer_ring_b", 7.0, 0.8, 11.0, 2.0, BT, P["plastic"], 32)
fam.chip_text("URM09", 1.4, 0, 6.0, BT + 0.01)
kit.part_anchor("transducers", 0.0, 2.0, 9.6)
kit.part_anchor("connector", 0.0, -8.0, 4.6)
kit.export()
