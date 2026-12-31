"""DFRobot Fermion TMF8801 time-of-flight distance sensor (SEN0430). Units: mm. Z up, board bottom at z=0.
Board 21 x 14.5 mm from the wiki. The eight-pin 2.54 mm header is on the -Y edge in the wiki's table order:
VCC, GND, SCL, SDA, INT, EN, PIN0, PIN1. The optics are two windows drawn as blocks placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(21.0, 14.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT', 'EN', 'PIN0', 'PIN1'], -8.89, -4.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'SCL', 'SDA': 'SDA', 'INT': 'INT', 'EN': 'EN', 'PIN0': 'PIN0', 'PIN1': 'PIN1'})
kit.box("tof_ic", 5.0, 5.0, 1.4, -3.0, 2.5, BT, P["ic"], 0.1)
kit.box("emitter_window", 2.5, 2.5, 0.6, 4.5, 2.5, BT, P["crystal"], 0.1)
kit.part_anchor("tof_ic", -3.0, 2.5, 3.0)
kit.export()
