"""Waveshare 2.36 inch e-Paper module (G). Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Driver board 69.5 x 39.5 mm and display 52.096 x 29.568 mm are from the wiki. The header is drawn by eye along one edge.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(69.5, 39.5, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'DC', 'RST', 'BUSY'], -8.89, -17.25, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST', 'BUSY': 'BUSY'})
kit.box("panel", 52.1, 29.57, 1.2, 0.0, 1.5, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 1.5, BT + 2.6)
kit.export()
