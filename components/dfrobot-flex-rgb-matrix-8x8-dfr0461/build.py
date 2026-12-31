"""DFRobot Gravity flexible 8x8 RGB LED matrix (DFR0461). Units: mm. Z up, board bottom at z=0.
The wiki gives no dimension, so the 40 x 40 mm outline is a PLACEHOLDER. Four pins on the -Y edge in the wiki's order: 5V, GND, DIN, DOUT. The LEDs are shapes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(40.0, 40.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['PWR5V', 'GND', 'DIN', 'DOUT'], -3.81, -17.5, BT, direction='x', label_side=1, label_text={'PWR5V': '5V', 'GND': 'GND', 'DIN': 'DIN', 'DOUT': 'DOUT'})
kit.box("led_grid", 32.0, 32.0, 0.6, 0.0, 2.0, BT, P["plastic"], 0.1)
kit.box("driver_a", 3.0, 2.0, 1.0, -14.0, -12.0, BT, P["ic"], 0.1)
kit.part_anchor("led_grid", 0.0, 2.0, 2.2)
kit.part_anchor("driver_a", 0.0, 0.0, 2.6)
kit.export()
