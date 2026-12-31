"""DFRobot Gravity analog current-to-voltage converter, 4-20 mA (SEN0262). Units: mm. Z up, board bottom at z=0.
Board 30 x 22 mm from the wiki. The five-pin row is placed by eye on the -Y edge in the wiki's numbered order. The
120 ohm termination resistor and the converter chip are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG', 'IP', 'IM'], -5.08, -8.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'SIG': 'SIG', 'IP': 'I+', 'IM': 'I-'})
kit.box("converter_ic", 5.0, 5.0, 1.0, 0.0, 2.0, BT, P["ic"], 0.1)
kit.box("termination_res", 4.0, 2.0, 1.0, 6.0, 6.0, BT, P["ceramic"], 0.1)
kit.part_anchor("converter", 0.0, 2.0, 2.8)
kit.part_anchor("loop_terminals", 6.0, 6.0, 3.1)
kit.part_anchor("termination_res", 0, 0, 4.0)
kit.export()
