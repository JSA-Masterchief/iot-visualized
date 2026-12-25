"""DFRobot Gravity I2C LCD1602 with RGB backlight (DFR0464). Units: mm. Z up, board bottom at z=0, display facing up.
Overall size 87 x 32 x 13 mm from the wiki. The PCB outline is that size; the display window and the body are placed by eye.
The four-pin header position is placed by eye on the bottom edge."""
import kit, fam
# W9 review: Gravity connector helper

def _ph_row(pins, x0, y, t=1.6, pitch=2.54, direction="x", label_side=-1, label_text=None, **kw):
    """DFRobot Gravity JST-PH 2.0 mm connector (white housing) on the row the first model drew as a 0.1 in header; pin anchors sit above the housing."""
    n = len(pins)
    pp = kit.palette()
    span = (n - 1) * pitch
    wid = (n - 1) * 2.0 + 4.9
    if direction == "x":
        cx = x0 + span / 2
        kit.box("ph_connector", wid, 6.0, 5.5, cx, y, t, pp["white"], 0.2)
        for i, pid in enumerate(pins):
            kit.pin_anchor(pid, cx + (i - (n - 1) / 2) * 2.0, y, t + 6.3)
    else:
        cy = y - span / 2
        kit.box("ph_connector", 6.0, wid, 5.5, x0, cy, t, pp["white"], 0.2)
        for i, pid in enumerate(pins):
            kit.pin_anchor(pid, x0, cy + ((n - 1) / 2 - i) * 2.0, t + 6.3)
kit.start()
P = kit.palette()
BT = 1.6
fam.board(87.0, 32.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
_ph_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -13.0, BT, direction='x', label_side=-1, label_text={})
kit.box("lcd_body", 80.0, 26.0, 8.0, 0.0, 1.5, BT, kit.mat("lcd_glass", (0.10, 0.28, 0.62), 0, .25), 0.4)
kit.box("lcd_window", 72.0, 16.0, 0.4, 0.0, 1.5, BT + 8.0, kit.mat("lcd_panel", (0.12, 0.42, 0.85), 0, .2), 0.1)
kit.box("i2c_chip", 3.0, 3.0, 1.0, 36.0, -8.0, BT, P["ic"], 0.05)
fam.chip_text("LCD1602", 1.2, 0.0, 11.0, BT + 8.5)
kit.part_anchor("display", 0.0, 1.5, 9.6)
kit.part_anchor("i2c_board", 36.0, -8.0, 3.6)
kit.part_anchor("connector", -3.81, -13.0, 4.6)
kit.export()
