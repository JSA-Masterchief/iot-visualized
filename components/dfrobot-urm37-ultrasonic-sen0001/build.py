"""DFRobot Fermion URM37 ultrasonic distance sensor (SEN0001). Units: mm. Z up, board bottom at z=0, transducer up.
Board 22 x 51 mm from the wiki. The nine-pin header is placed by eye along the short edge at -Y. The transducer and
the controller are simple shapes placed by eye; the wiki gives no drawing with their positions."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(22.0, 51.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'NRST', 'ECHO', 'SERVO', 'COMP_TRIG', 'DAC_OUT', 'RXD', 'TXD'], -10.16, -22.0, BT, direction='x', label_side=1, label_text={'COMP_TRIG': 'COMP/TRIG', 'DAC_OUT': 'DAC', 'NRST': 'NRST', 'SERVO': 'SERVO', 'RXD': 'RXD', 'TXD': 'TXD'})
kit.cyl("transducer", 7.5, 5.0, 0, 9.0, BT, P["steel"], 36)
kit.cyl("transducer_ring", 8.0, 0.8, 0, 9.0, BT, P["plastic"], 36)
kit.box("controller", 8.0, 8.0, 1.2, 0, -6.0, BT, P["ic"], 0.1)
fam.chip_text("URM37", 1.1, 0.0, -6.0, BT + 1.25)
kit.part_anchor("transducer", 0.0, 9.0, 6.6)
kit.part_anchor("controller", 0.0, -6.0, 3.1)
kit.export()
