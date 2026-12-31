"""Waveshare 1.3 inch LCD module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Dimension 45 x 31 mm is from the wiki. The panel box is a placeholder by eye, and the header is drawn along one edge.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(45.0, 31.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'DC', 'RST', 'BL'], -8.89, -13.0, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST', 'BL': 'BL'})
kit.box("panel", 28.0, 28.0, 1.2, 0.0, 3.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 3.0, BT + 2.6)
kit.export()
