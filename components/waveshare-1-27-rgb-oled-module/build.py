"""Waveshare 1.27 inch RGB OLED module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Outline 25.708 x 19.28 mm from the wiki's single dimension. The header pitch and position are drawn by eye.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(25.708, 19.28, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'SCL', 'CS', 'DC', 'RST'], -7.62, -7.14, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'SCL': 'SCL', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST'})
kit.box("panel", 21.7, 15.3, 1.2, 0.0, 2.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 2.0, BT + 2.6)
kit.export()
