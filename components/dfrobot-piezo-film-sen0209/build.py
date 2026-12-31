"""DFRobot Gravity flexible piezo film vibration sensor (SEN0209). Units: mm. Z up, board bottom at z=0.
Converter board 27 x 22 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's numbered
order. The piezo film strip is a simple shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(27.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -9.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SIG': 'S'})
kit.box("converter_ic", 4.0, 4.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("piezo_film", 16.0, 6.0, 0.2, 0.0, 7.0, BT, P["plastic"], 0.0)
kit.part_anchor("converter", 0.0, 2.0, 2.8)
kit.part_anchor("film", 0.0, 7.0, 2.0)
kit.export()
