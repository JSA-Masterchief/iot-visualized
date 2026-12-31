"""DFRobot Gravity digital infrared transmitter module (DFR0095). Units: mm. Z up, board bottom at z=0, LED up.
Module 30 x 22 mm from the wiki. The three-pin row is placed by eye on the -Y edge in the wiki's list order (GND, VCC,
D). The infrared emitter is a simple shape placed by eye. The wiki gives a JST PH2.0 socket."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'D'], -2.54, -9.5, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'VCC', 'D': 'D'})
kit.cyl("ir_emitter", 2.0, 2.5, 0.0, 5.0, BT, P["plastic"], 24)
kit.box("driver_ic", 4.0, 4.0, 1.0, 0.0, 0.0, BT, P["ic"], 0.1)
kit.part_anchor("emitter", 0.0, 5.0, 4.1)
kit.part_anchor("driver_ic", 0, 0, 4.0)
kit.export()
