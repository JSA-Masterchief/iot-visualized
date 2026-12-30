"""Keyestudio I2C 8x8 LED matrix module with HT16K33 driver (Ks0064). Units: mm. Z up, board bottom at z=0.
Pin order is the order of the photo labels on the wiki Pinout picture: SCL, SDA, GND, VCC. The board size is not on
the wiki, so the 40 x 26 mm outline is placed by eye. The 8x8 LED matrix and the HT16K33 chip are simple shapes."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 26.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['SCL', 'SDA', 'GND', 'VCC'], -3.81, -10.40, BT, direction='x', label_side=1, label_text={'SCL': 'SCL', 'SDA': 'SDA', 'GND': 'GND', 'VCC': 'VCC'})
kit.box("matrix", 20.0, 20.0, 3.0, 0.0, 3.0, BT, P["plastic"], 0.2)
kit.box("ht16k33", 9.0, 4.0, 1.4, 12.0, -2.0, BT, P["ic"], 0.1)
kit.part_anchor("matrix_display", 0.0, 3.0, 4.6)
kit.part_anchor("driver_chip", 12.0, -2.0, 3.0)
kit.export()
