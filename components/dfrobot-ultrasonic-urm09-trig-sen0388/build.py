"""DFRobot Gravity URM09 ultrasonic distance sensor, trigger/echo (SEN0388). Units: mm. Z up, board bottom at z=0.
Board 47 x 22 mm from the wiki's max dimension. Three pins on the -Y edge in the wiki's numbered order: 1 - (ground), 2 + (power input 3.3V-5.5V), 3 D (digital IO, TRIG/ECHO multiplexed). The two transducers are cylinders placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(47.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'D'], -2.54, -8.5, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'D': 'D'})
kit.cyl("transducer_a", 8.0, 6.0, -10.0, 0.0, BT, P["steel"], 32)
kit.cyl("transducer_b", 8.0, 6.0, 10.0, 0.0, BT, P["steel"], 32)
kit.part_anchor("transducer_a", -10.0, 0.0, 7.6)
kit.part_anchor("transducer_b", 10.0, 0.0, 7.6)
kit.export()
