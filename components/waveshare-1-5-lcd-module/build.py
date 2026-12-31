"""Waveshare 1.5 inch LCD module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Dimensions 28.5 x 35 mm and display 24.768 x 28.896 mm are from the wiki. The header is drawn by eye along one edge.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(28.5, 35.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'DC', 'RST', 'BL'], -8.89, -15.0, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST', 'BL': 'BL'})
kit.box("panel", 24.8, 28.9, 1.2, 0.0, 3.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 3.0, BT + 2.6)
kit.export()
