"""DFRobot Gravity IR thermometer with the MLX90614 sensor (SEN0206). Units: mm. Z up, board bottom at z=0, sensor facing up.
Board 31.5 x 18 mm from the wiki. The four-pin header is placed by eye on the -Y edge. The round sensor can and the
window are simple shapes placed by eye; the wiki gives no drawing with their positions."""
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
fam.board(31.5, 18.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
_ph_row(['VCC', 'GND', 'SCL', 'SDA'], -3.81, -7.0, BT, direction='x', label_side=1, label_text={'VCC': 'VCC', 'GND': 'GND', 'SCL': 'SCL', 'SDA': 'SDA'})
kit.cyl("ir_can", 4.0, 4.0, 0.0, 1.0, BT, P["steel"], 24)
kit.cyl("ir_window", 3.0, 0.8, 0.0, 1.0, BT + 4.0, P["crystal"], 24)
fam.chip_text("MLX90614", 0.7, 0.0, -4.5, BT + 0.05)
kit.part_anchor("ir_sensor", 0.0, 1.0, 3.6)
kit.part_anchor("lens", 0.0, 1.0, 6.4)
kit.export()
