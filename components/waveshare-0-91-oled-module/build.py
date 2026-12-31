"""Waveshare 0.91 inch OLED module. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Module 36 x 12.5 mm from the wiki. The panel box is placed by eye: the wiki gives no active-area size. The 2.54 mm pitch and the header position are drawn by eye.
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(36.0, 12.5, BT, (0.03, 0.14, 0.42), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SDA', 'SCL'], -3.81, -3.75, BT, direction="x", label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SDA': 'SDA', 'SCL': 'SCL'})
kit.box("panel", 30.0, 8.0, 1.2, 0.0, 1.0, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", 0.0, 1.0, BT + 2.6)
kit.export()
