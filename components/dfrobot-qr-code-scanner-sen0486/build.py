"""DFRobot Gravity 2D QR code scanner (SEN0486). Units: mm. Z up, board bottom at z=0.
The wiki gives no board size, so the 40 x 40 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's numbered order: 1 SDA/TX, 2 SCL/RX, 3 GND, 4 VCC. The scanner lens and ring are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 40.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SDA_TX', 'SCL_RX', 'GND', 'VCC'], -3.81, -17.5, BT, direction='x', label_side=1, label_text={'SDA_TX': 'SDA/TX', 'SCL_RX': 'SCL/RX', 'GND': 'GND', 'VCC': 'VCC'})
kit.cyl("scan_ring", 18.0, 4.0, 0.0, 0.0, BT, P["plastic"], 40)
kit.cyl("scan_lens", 4.0, 3.0, 0.0, 0.0, BT + 4.0, P["ic"], 24)
kit.part_anchor("scan_lens", 0.0, 0.0, 5.6)
kit.export()
