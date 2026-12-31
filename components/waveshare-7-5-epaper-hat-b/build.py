"""Waveshare 7.5 inch e-Paper HAT (B). Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Driver board 65.0 x 30.2 mm and display 163.2 x 97.92 mm are from the wiki. The header is drawn by eye along one edge.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(65.0, 30.2, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'DIN', 'CLK', 'CS', 'DC', 'RST', 'BUSY', 'PWR'], -10.16, -12.6, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'DIN': 'DIN', 'CLK': 'CLK', 'CS': 'CS', 'DC': 'DC', 'RST': 'RST', 'BUSY': 'BUSY', 'PWR': 'PWR'})
kit.box("panel", 163.2, 97.92, 1.2, 0.0, 66.06, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 66.06, BT + 2.6)
kit.export()
