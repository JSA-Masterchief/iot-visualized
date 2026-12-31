"""Joy-IT SEN-IR01 infrared distance sensor. Units: mm. Z up, board bottom at z=0.
The module is a sensor body on a three-wire lead: size 29,5 x 13 x 13,5 mm is from the datasheet and the wire order Vcc, GND, Data is the
manual's table. The model shows the body with a three-pin header at the end in place of the lead."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(29.5, 13.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DATA'], -2.54, -3.90, BT, direction='x', label_side=1, label_text={'VCC': 'Vcc', 'GND': 'GND', 'DATA': 'Data'})
kit.box("ir_window_a", 8.0, 3.0, 8.0, -8.0, 1.5, BT, P["ic"], 0.2)
kit.box("ir_window_b", 8.0, 3.0, 8.0, 8.0, 1.5, BT, P["ic"], 0.2)
kit.part_anchor("ir_sensor", 0.0, 1.5, 9.6)
kit.export()
