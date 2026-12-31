"""Joy-IT SBC-OLED01.3 1.3 inch OLED display (SH1106, SPI). Units: mm. Z up, board bottom at z=0.
Board 36 x 34 mm is from the datasheet (height 12 mm). Seven-pin header CS, DC, RES, MOSI, CLK, VCC, GND is read from the board in the
manual's wiring picture. The glass panel is a simple box placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(36.0, 34.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['CS', 'DC', 'RES', 'MOSI', 'CLK', 'VCC', 'GND'], -7.62, 14.40, BT, direction='x', label_side=-1, label_text={'CS': 'CS', 'DC': 'DC', 'RES': 'RES', 'MOSI': 'MOSI', 'CLK': 'CLK', 'VCC': 'VCC', 'GND': 'GND'})
kit.box("oled_panel", 30.0, 15.0, 1.2, 0.0, -2.0, BT, P["ic"], 0.1)
kit.part_anchor("oled_panel", 0.0, -2.0, 2.8)
kit.export()
