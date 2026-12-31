"""Waveshare 0.95 inch RGB OLED. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Outline 31.7 x 37 mm from the wiki. The header is drawn along one edge; the wiki calls it a curved horizontal pinheader, which this model does not copy.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(31.7, 37.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'NC', 'DIN', 'CLK', 'CS', 'DC', 'RST'], -8.89, -16.0, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'NC': 'NC', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST'})
kit.box("panel", 24.0, 16.0, 1.2, 0.0, 6.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 6.0, BT + 2.6)
kit.export()
