"""DFRobot Fermion 2.8-inch 320x240 TFT touchscreen with microSD (DFR0665). Units: mm. Z up, board bottom at z=0.
Module 80 x 50 mm from the wiki's module dimension. Twelve pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 MISO, 6 CS, 7 RES, 8 DC, 9 BL, 10 TOUCH_CS, 11 INT, 12 SDCS. The glass and driver are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(80.0, 50.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCLK', 'MOSI', 'MISO', 'CS', 'RES', 'DC', 'BL', 'TOUCH_CS', 'INT', 'SDCS'], -13.97, -22.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCLK': 'SCLK', 'MOSI': 'MOSI', 'MISO': 'MISO', 'CS': 'CS', 'RES': 'RES', 'DC': 'DC', 'BL': 'BL', 'TOUCH_CS': 'TOUCH_CS', 'INT': 'INT', 'SDCS': 'SDCS'})
kit.box("tft_panel", 57.6, 43.2, 1.5, 0.0, 0.0, BT, P["plastic"], 0.2)
kit.box("touch_pad", 60.0, 45.0, 0.4, 0.0, 0.0, BT + 1.5, P["mesh"], 0.05)
kit.box("sd_slot", 10.0, 8.0, 2.0, 30.0, -20.0, BT, P["steel"], 0.2)
kit.part_anchor("tft_panel", 0.0, 0.0, 3.1)
kit.part_anchor("touch_pad", 0.0, 0.0, 3.5)
kit.part_anchor("sd_slot", 30.0, -20.0, 3.6)
kit.export()
