"""DFRobot Fermion TMF8701 ToF distance sensor (SEN0429). Units: mm. Z up, board bottom at z=0.
Board 21 x 14.5 mm from the wiki's dimension. Eight pins on the -Y edge in the wiki's pin-table order: VCC (+), GND (-), SCL, SDA, INT, EN, PIN0, PIN1. The TMF8701 chip and its window are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(21.0, 14.5, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA', 'INT', 'EN', 'PIN0', 'PIN1'], -8.89, -4.75, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA', 'INT': 'INT', 'EN': 'EN', 'PIN0': 'PIN0', 'PIN1': 'PIN1'})
kit.box("tmf_chip", 4.0, 4.0, 1.0, -3.0, 3.0, BT, P["ic"], 0.1)
kit.box("tmf_window", 4.0, 3.0, 1.0, 5.0, 3.0, BT, P["plastic"], 0.2)
kit.part_anchor("tmf_chip", -3.0, 3.0, 2.6)
kit.part_anchor("tmf_window", 5.0, 3.0, 2.6)
kit.export()
