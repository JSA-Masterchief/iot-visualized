"""Waveshare 0.96 inch OLED module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Module 26.0 x 26.0 mm and display 21.74 x 11.18 mm are from the wiki's specification list. The 2.54 mm header pitch and the header position are drawn by eye, because the wiki gives no pad drawing.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(26.0, 26.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'DC', 'RST'], -7.62, -10.5, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST'})
kit.box("panel", 21.74, 11.18, 1.2, 0.0, 2.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 2.0, BT + 2.6)
kit.export()
