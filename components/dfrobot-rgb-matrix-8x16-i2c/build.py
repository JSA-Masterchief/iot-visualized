"""DFRobot Gravity I2C 8x16 RGB LED matrix panel (DFR0522). Units: mm. Z up, board bottom at z=0.
Panel 62 x 27 mm from the wiki. The four-pin header is placed by eye on the -Y edge in the wiki's order:
1 +, 2 -, 3 C (SCL), 4 D (SDA). The LED grid is a flat panel with the LEDs drawn as a grid of small blocks."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(62.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -10.5, BT, direction='x', label_side=1, label_text={'VCC': '+', 'GND': '-', 'SCL': 'C', 'SDA': 'D'})
kit.box("led_panel", 56.0, 20.0, 1.6, 0.0, 1.5, BT, P["plastic"], 0.3)
kit.box("driver_ic", 5.0, 5.0, 1.2, 22.0, 6.0, BT, P["ic"], 0.1)
kit.part_anchor("led_grid", 0.0, 1.5, 3.2)
kit.export()
