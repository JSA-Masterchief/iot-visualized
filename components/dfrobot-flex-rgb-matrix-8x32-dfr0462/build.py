"""DFRobot Gravity flexible 8x32 RGB LED matrix (DFR0462). Units: mm. Z up, board bottom at z=0.
Board 80 x 320 mm from the wiki's dimension line. Four pins on the -Y edge in the wiki's order: 5V, GND, DIN, DOUT. The LED panel is a shape placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(80.0, 320.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['PWR5V', 'GND', 'DIN', 'DOUT'], -3.81, -157.5, BT, direction='x', label_side=1, label_text={'PWR5V': '5V', 'GND': 'GND', 'DIN': 'DIN', 'DOUT': 'DOUT'})
kit.box("led_panel", 74.0, 314.0, 0.6, 0.0, 0.0, BT, P["plastic"], 0.1)
kit.part_anchor("led_panel", 0.0, 0.0, 2.2)
kit.export()
