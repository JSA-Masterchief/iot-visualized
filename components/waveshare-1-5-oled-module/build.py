"""Waveshare 1.5 inch OLED module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Dimensions 44.5 x 37 mm are from the wiki. The panel box is a placeholder by eye (the wiki gives no active-area size in mm).
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(44.5, 37.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'DC', 'RST'], -7.62, -16.0, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST'})
kit.box("panel", 34.0, 34.0, 1.2, 0.0, 2.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 2.0, BT + 2.6)
kit.export()
