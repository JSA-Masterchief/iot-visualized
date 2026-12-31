"""Waveshare 1.54 inch e-Paper module (B). Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Driver board 48.0 x 33.0 mm and display 27.6 x 27.6 mm are from the wiki. The header is drawn by eye along one edge.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(48.0, 33.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'DC', 'RST', 'BUSY'], -8.89, -14.0, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST', 'BUSY': 'BUSY'})
kit.box("panel", 27.6, 27.6, 1.2, 0.0, 32.3, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 32.3, BT + 2.6)
kit.export()
