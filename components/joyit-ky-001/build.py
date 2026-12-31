"""Joy-IT KY-001 DS18B20 temperature module (SEN-KY001TS). Units: mm. Z up, board bottom at z=0.
Board 15 x 25 mm is from the datasheet (height 8 mm). Three-pin header -, +, S as printed on the board in the manual picture. The
DS18B20 is a TO-92 shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(15.0, 25.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['GND', 'VCC', 'SIG'], -2.54, -9.90, BT, direction='x', label_side=1, label_text={'GND': '-', 'VCC': '+', 'SIG': 'S'})
kit.cyl("ds18b20", 2.5, 4.5, 0.0, 3.0, BT, P["ic"], 24)
kit.part_anchor("ds18b20_chip", 0.0, 3.0, 6.1)
kit.export()
