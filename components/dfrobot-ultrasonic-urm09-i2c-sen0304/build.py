"""DFRobot Gravity URM09 ultrasonic distance sensor, I2C (SEN0304). Units: mm. Z up, board bottom at z=0.
Board 47 x 22 mm from the wiki's max dimension. Four pins on the -Y edge in the wiki's pin-table order: VCC (power 3.3V-5.5V), GND, C (I2C SCL), D (I2C SDA). The two transducers are cylinders placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(47.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -8.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'C', 'SDA': 'D'})
kit.cyl("transducer_a", 8.0, 6.0, -10.0, 0.0, BT, P["steel"], 32)
kit.cyl("transducer_b", 8.0, 6.0, 10.0, 0.0, BT, P["steel"], 32)
kit.part_anchor("transducer_a", -10.0, 0.0, 7.6)
kit.part_anchor("transducer_b", 10.0, 0.0, 7.6)
kit.export()
