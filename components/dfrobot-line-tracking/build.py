"""DFRobot Gravity digital line tracking sensor (SEN0017). Units: mm. Z up, board bottom at z=0, sensor down.
Module 10 x 28 mm from the wiki (the page gives 10 mm x 28 mm). The three-wire lead is placed by eye on the -Y edge
in the wiki's wire order. The infrared emitter and receiver are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(10.0, 28.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -11.5, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("ir_pair", 6.0, 6.0, 1.0, 0.0, 3.0, BT, P["ic"], 0.1)
kit.cyl("emitter", 1.2, 1.0, -1.5, 3.0, BT, P["white"], 16)
kit.cyl("receiver", 1.2, 1.0, 1.5, 3.0, BT, P["steel"], 16)
kit.part_anchor("sensor", 0.0, 3.0, 2.8)
kit.part_anchor("emitter", 0, 0, 4.0)
kit.part_anchor("receiver", 0, 0, 4.0)
kit.export()
