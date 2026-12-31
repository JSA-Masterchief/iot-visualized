"""DFRobot URM13 high-sensitivity ultrasonic distance sensor (SEN0352). Units: mm. Z up, board bottom at z=0.
PLACEHOLDER OUTLINE: the wiki gives no board size on the page, so this 30 x 22 mm outline is a placeholder, not a measured size.
The eight pins are on a header on the -Y edge in the wiki's table order: VCC, GND, C/T, D/R, EN, BUSY, TRIG, ECHO.
The two transducers are drawn as cylinders placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'CT', 'DR', 'EN', 'BUSY', 'TRIG', 'ECHO'], -8.89, -8.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'CT': 'C/T', 'DR': 'D/R', 'EN': 'EN', 'BUSY': 'BUSY', 'TRIG': 'TRIG', 'ECHO': 'ECHO'})
kit.cyl("transducer_tx", 5.5, 4.0, -6.0, 3.0, BT, P["steel"], 28)
kit.cyl("transducer_rx", 5.5, 4.0, 6.0, 3.0, BT, P["steel"], 28)
kit.part_anchor("transducer", 0.0, 3.0, 5.6)
kit.export()
