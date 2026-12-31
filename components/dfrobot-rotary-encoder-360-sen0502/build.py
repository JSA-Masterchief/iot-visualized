"""DFRobot Gravity 360-degree rotary encoder module (SEN0502). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 30 x 30 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's numbered order: 1 VCC/+, 2 GND/-, 3 SCL/C, 4 SDA/D. The knob is a cylinder placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(30.0, 30.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -12.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC/+', 'GND': 'GND/-', 'SCL': 'SCL/C', 'SDA': 'SDA/D'})
kit.cyl("knob", 12.0, 10.0, 0.0, 0.0, BT, P["plastic"], 48)
kit.box("enc_chip", 4.0, 4.0, 1.0, -9.0, 9.0, BT, P["ic"], 0.1)
kit.part_anchor("knob", 0.0, 0.0, 11.6)
kit.part_anchor("enc_chip", -9.0, 9.0, 2.6)
kit.export()
