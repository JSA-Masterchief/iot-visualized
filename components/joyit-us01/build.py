"""Joy-IT SEN-US01 ultrasonic distance sensor (HC-SR04 style). Units: mm. Z up, board bottom at z=0.
Outline 45.5 x 20.3 mm is from the datasheet. Pin order VCC, Trig, Echo, GND is the datasheet/manual table order. The two
transducer cans are simple cylinders placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(45.5, 20.3, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'TRIG', 'ECHO', 'GND'], -3.81, -7.55, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'TRIG': 'Trig', 'ECHO': 'Echo', 'GND': 'GND'})
kit.cyl("transducer_a", 8.0, 12.0, -11.0, 2.0, BT, P["tin"], 32)
kit.cyl("transducer_b", 8.0, 12.0, 11.0, 2.0, BT, P["tin"], 32)
kit.part_anchor("transducer_tx", -11.0, 2.0, 13.6)
kit.part_anchor("transducer_rx", 11.0, 2.0, 13.6)
kit.export()
