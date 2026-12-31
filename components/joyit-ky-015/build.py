"""Joy-IT KY-015 DHT11 temperature and humidity module (SEN-KY015TF). Units: mm. Z up, board bottom at z=0.
Board size 16 x 27 x 9 mm is from the datasheet (WxLxH). The three-pin header order is the manual's pin table
(1 Ground, 2 +, 3 S). The DHT11 chip and the blue housing are simple shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(16.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -10.90, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'SIG': 'S'})
kit.box("dht11_housing", 12.0, 12.0, 5.5, 0.0, 4.0, BT, P["white"], 0.4)
kit.part_anchor("dht11_chip", 0.0, 4.0, 7.1)
kit.export()
