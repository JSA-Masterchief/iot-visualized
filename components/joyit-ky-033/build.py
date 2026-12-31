"""Joy-IT KY-033 infrared line-tracking sensor module (SEN-KY033LT). Units: mm. Z up, board bottom at z=0.
Overall size 42 x 11 x 8 mm is from the datasheet. The three-pin header order is the Device Overview numbering
(GND, V+, S). The infrared emitter and receiver are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(42.0, 11.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -2.90, BT, direction='x', label_side=1, label_text={'GND': 'GND', 'VCC': 'V+', 'SIG': 'S'})
kit.cyl("ir_emitter", 2.0, 3.0, -8.0, 2.0, BT, P["plastic"], 24)
kit.cyl("ir_receiver", 2.0, 3.0, 8.0, 2.0, BT, P["plastic"], 24)
kit.part_anchor("ir_emitter", -8.0, 2.0, 4.6)
kit.part_anchor("ir_receiver", 8.0, 2.0, 4.6)
kit.export()
