"""DFRobot Fermion EC11 360 degree rotary encoder module (SEN0235). Units: mm. Z up, board bottom at z=0, shaft up.
Maximum outline 33.10 x 27.43 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered
order. The shaft and body are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(33.1, 27.43, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'A', 'B', 'C'], -5.08, -11.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'A': 'A', 'B': 'B', 'C': 'C'})
kit.cyl("shaft", 3.0, 8.0, 0.0, 0.0, BT + 1.0, P["plastic"], 32)
kit.box("encoder_body", 12.0, 12.0, 4.0, 0.0, 0.0, BT, P["steel"], 0.3)
kit.part_anchor("encoder", 0.0, 0.0, 6.6)
kit.part_anchor("shaft", 0, 0, 4.0)
kit.export()
