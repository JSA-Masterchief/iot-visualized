"""Waveshare 1.32 inch OLED module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Outline 32.6 x 28.3 mm and display 26.86 x 20.14 mm are from the wiki. The header is drawn by eye along one edge.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(32.6, 28.3, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'NC1', 'DC', 'NC2', 'RST'], -10.16, -11.65, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'NC1': 'NC1', 'DC': 'DC', 'NC2': 'NC2', 'RST': 'RST'})
kit.box("panel", 26.86, 20.14, 1.2, 0.0, 2.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 2.0, BT + 2.6)
kit.export()
