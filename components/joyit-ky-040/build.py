"""Joy-IT KY-040 rotary encoder module (COM-KY040RE). Units: mm. Z up, board bottom at z=0.
The PDF gives no board size, so the 30 x 20 mm outline is placed by eye. The header order is the Equipment
Overview picture (CLK, DT, SW, +, GND). The knob is a simple cylinder."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['CLK', 'DT', 'SW', 'VCC', 'GND'], -5.08, -7.40, BT, direction='x', label_side=1, label_text={'CLK': 'CLK', 'DT': 'DT', 'SW': 'SW', 'VCC': '+', 'GND': 'GND'})
kit.cyl("encoder_body", 7.0, 6.0, 0.0, 2.0, BT, P["steel"], 32)
kit.cyl("encoder_knob", 4.0, 3.0, 0.0, 2.0, BT + 6.0, P["plastic"], 24)
kit.part_anchor("encoder_knob", 0.0, 2.0, 10.6)
kit.part_anchor("encoder_body", 0, 0, 4.0)
kit.export()
