"""DFRobot Gravity vibration motor module (DFR0440). Units: mm. Z up, board bottom at z=0, motor on top.
Board 30 x 22 mm from the wiki. The three-pin header is placed by eye on the bottom edge. The motor body is a
cylinder placed by eye; the wiki gives no size for it."""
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
fam.board(30.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
_ph_row(['SIG', 'VCC', 'GND'], -2.54, -8.0, BT, direction='x', label_side=-1, label_text={'SIG': 'S', 'VCC': 'VCC', 'GND': 'GND'})
kit.cyl("motor_body", 5.0, 6.0, 4.0, 2.0, BT, kit.mat("motor_can", (0.72, 0.73, 0.75), 1, .35), 32)
kit.cyl("motor_cap", 5.2, 0.6, 4.0, 2.0, BT + 6.0, P["steel"], 32)
kit.box("driver_chip", 3.0, 3.0, 1.0, -7.0, 2.0, BT, P["ic"], 0.05)
fam.chip_text("VIB", 1.2, -7.0, 6.0, BT + 0.02)
kit.part_anchor("motor", 4.0, 2.0, 7.6)
kit.part_anchor("connector", -2.54, -8.0, 4.6)
kit.export()
