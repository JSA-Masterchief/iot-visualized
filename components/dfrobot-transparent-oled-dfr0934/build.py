"""DFRobot Fermion 1.51-inch transparent OLED display (DFR0934). Units: mm. Z up, board bottom at z=0.
Adapter 18 x 28 mm from the wiki's adapter size. Seven pins on the -Y edge in the wiki's numbered order: 1 VCC, 2 GND, 3 SCLK, 4 MOSI, 5 CS, 6 RES, 7 DC. The glass panel is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(18.0, 28.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCLK', 'MOSI', 'CS', 'RES', 'DC'], -7.62, -11.5, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCLK': 'SCLK', 'MOSI': 'MOSI', 'CS': 'CS', 'RES': 'RES', 'DC': 'DC'})
kit.box("oled_glass", 42.0, 27.0, 0.8, 0.0, 0.0, BT + 1.0, P["plastic"], 0.1)
kit.part_anchor("oled_glass", 0.0, 0.0, 3.4000000000000004)
kit.export()
