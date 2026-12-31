"""Joy-IT SEN-DHT22 temperature and humidity module. Units: mm. Z up, board bottom at z=0.
The manual gives no dimensions, so the 20 x 30 mm board and the white sensor body are placed by eye. Pin order +, out, - is read from the
board picture in the manual (page 2, rendered at 6x)."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(20.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'OUT', 'GND'], -2.54, -12.40, BT, direction='x', label_side=1, label_text={'VCC': '+', 'OUT': 'out', 'GND': '-'})
kit.box("dht22_body", 15.0, 20.0, 7.0, 0.0, 4.0, BT, P["white"], 0.4)
kit.part_anchor("dht22_sensor", 0.0, 4.0, 8.6)
kit.export()
