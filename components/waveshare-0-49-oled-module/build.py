"""Waveshare 0.49 inch OLED module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Board 15.50 x 13.00 mm and display 14.4 x 11.5 mm are from the wiki. The header position and pitch are drawn by eye (the wiki gives no pad drawing).
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(15.5, 13.0, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SDA', 'SCL'], -3.81, -4.0, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SDA': 'SDA', 'SCL': 'SCL'})
kit.box("panel", 14.4, 11.5, 1.2, 0.0, 1.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 1.0, BT + 2.6)
kit.export()
