"""DFRobot Fermion 1.54-inch 240x240 IPS SPI TFT (DFR0649). Units: mm. Z up, board bottom at z=0.
Board 44 x 39 mm from the wiki's dimension. Nine pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 MISO, 6 CS, 7 RES, 8 DC, 9 BL. The glass and driver are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(44.0, 39.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCLK', 'MOSI', 'MISO', 'CS', 'RES', 'DC', 'BL'], -10.16, -17.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCLK': 'SCLK', 'MOSI': 'MOSI', 'MISO': 'MISO', 'CS': 'CS', 'RES': 'RES', 'DC': 'DC', 'BL': 'BL'})
kit.box("tft_panel", 30.0, 30.0, 1.5, 0.0, 4.0, BT, P["plastic"], 0.2)
kit.box("tft_driver", 5.0, 5.0, 1.0, -10.0, -10.0, BT, P["ic"], 0.1)
kit.part_anchor("tft_panel", 0.0, 4.0, 3.1)
kit.part_anchor("tft_driver", -10.0, -10.0, 2.6)
kit.export()
