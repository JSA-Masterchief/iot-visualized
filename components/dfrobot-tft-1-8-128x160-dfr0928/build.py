"""DFRobot Fermion 1.8-inch 128x160 TFT with microSD slot (DFR0928). Units: mm. Z up, board bottom at z=0.
Board 34 x 55 mm from the wiki's module size. Ten pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 MISO, 6 CS, 7 RES, 8 DC, 9 BLK, 10 SDCS. The glass, driver and card slot are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(34.0, 55.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCLK', 'MOSI', 'MISO', 'CS', 'RES', 'DC', 'BLK', 'SDCS'], -11.43, -25.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCLK': 'SCLK', 'MOSI': 'MOSI', 'MISO': 'MISO', 'CS': 'CS', 'RES': 'RES', 'DC': 'DC', 'BLK': 'BLK', 'SDCS': 'SDCS'})
kit.box("tft_panel", 26.0, 35.0, 1.5, 0.0, 12.0, BT, P["plastic"], 0.2)
kit.box("sd_slot", 12.0, 12.0, 2.0, 0.0, -20.0, BT, P["steel"], 0.2)
kit.part_anchor("tft_panel", 0.0, 12.0, 3.1)
kit.part_anchor("sd_slot", 0.0, -20.0, 3.6)
kit.export()
