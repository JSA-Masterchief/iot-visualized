"""DFRobot Gravity I2C LCD1602 with RGB backlight (DFR0464). Units: mm. Z up, board bottom at z=0, display facing up.
Overall size 87 x 32 x 13 mm from the wiki. The PCB outline is that size; the display window and the body are placed by eye.
The four-pin header position is placed by eye on the bottom edge."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(87.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
fam.header_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -13.0, BT, direction='x', label_side=-1, label_text={})
kit.box("lcd_body", 80.0, 26.0, 8.0, 0.0, 1.5, BT, kit.mat("lcd_glass", (0.10, 0.28, 0.62), 0, .25), 0.4)
kit.box("lcd_window", 72.0, 16.0, 0.4, 0.0, 1.5, BT + 8.0, kit.mat("lcd_panel", (0.12, 0.42, 0.85), 0, .2), 0.1)
kit.box("i2c_chip", 3.0, 3.0, 1.0, 36.0, -8.0, BT, P["ic"], 0.05)
fam.chip_text("LCD1602", 1.2, 0.0, 11.0, BT + 8.5)
kit.part_anchor("display", 0.0, 1.5, 9.6)
kit.part_anchor("i2c_board", 36.0, -8.0, 3.6)
kit.part_anchor("connector", -3.81, -13.0, 4.6)
kit.export()
