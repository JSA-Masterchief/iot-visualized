"""Waveshare 2.42 inch OLED module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Module 61.50 x 39.50 mm and display 55.01 x 27.49 mm are from the wiki. The header is drawn by eye along one edge.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(61.5, 39.5, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'NC', 'DC', 'ADDR', 'RST'], -10.16, -17.25, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'NC': 'NC', 'DC': 'DC', 'ADDR': 'ADDR', 'RST': 'RST'})
kit.box("panel", 55.01, 27.49, 1.2, 0.0, 3.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 3.0, BT + 2.6)
kit.export()
