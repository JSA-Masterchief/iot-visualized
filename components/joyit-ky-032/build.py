"""Joy-IT KY-032 IR obstacle sensor module (SEN-KY032IR). Units: mm. Z up, board bottom at z=0.
Overall size 41 x 17 x 11 mm is from the datasheet. The four-pin header order is the Device Overview numbering
(1 GND, 2 +, 3 Out, 4 EN). The IR transmitter, IR receiver, potentiometers and LEDs are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(41.0, 17.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'OUT', 'EN'], -3.81, -5.90, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': '+', 'OUT': 'OUT', 'EN': 'EN'})
kit.cyl("ir_transmitter", 2.5, 4.0, 15.0, 3.0, BT, P["plastic"], 24)
kit.cyl("ir_receiver", 2.5, 4.0, -15.0, 3.0, BT, P["plastic"], 24)
kit.box("pot_sensitivity", 4.0, 4.0, 3.0, 0.0, 3.0, BT, P["steel"], 0.2)
kit.part_anchor("ir_transmitter", 15.0, 3.0, 5.6)
kit.part_anchor("ir_receiver", -15.0, 3.0, 5.6)
kit.part_anchor("pot_sensitivity", 0.0, 3.0, 4.6)
kit.export()
