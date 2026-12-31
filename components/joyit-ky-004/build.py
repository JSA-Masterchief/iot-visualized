"""Joy-IT KY-004 button module (COM-KY004TM). Units: mm. Z up, board bottom at z=0.
Board size 15 x 26 mm is from the datasheet's overall dimensions. The header order is the photo's order
(Signal, +V, GND). The tact switch is a simple box."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(15.0, 26.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SIG', 'VCC', 'GND'], -2.54, -10.40, BT, direction='x', label_side=1, label_text={'SIG': 'S', 'VCC': '+', 'GND': '-'})
kit.box("tact_switch", 6.0, 6.0, 3.5, 0.0, 2.0, BT, P["ic"], 0.2)
kit.cyl("switch_cap", 2.2, 1.5, 0.0, 2.0, BT + 3.5, P["plastic"], 24)
kit.part_anchor("tact_switch", 0.0, 2.0, 5.1)
kit.export()
