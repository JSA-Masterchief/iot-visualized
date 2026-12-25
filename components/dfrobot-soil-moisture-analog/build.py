"""DFRobot Gravity analog soil moisture sensor (SEN0114). Units: mm. Z up, board bottom at z=0, the probe blade toward -X.
Overall size 60 x 20 x 5 mm from the wiki. The probe blade is a flat board 60 x 20 mm, with a 1.6 mm board and a
5 mm housing at the head. The three-pin header is placed by eye at the head end. The wiki gives no drawing."""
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
fam.board(60.0, 20.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
_ph_row(['AOUT', 'GND', 'VCC'], 26.0, 2.54, BT, direction='y', label_side=1, label_text={'AOUT': 'A', 'GND': '-', 'VCC': '+'})
kit.box("housing", 9.0, 16.0, 3.4, 20.5, 0.0, BT, P["white"], 0.4)
kit.box("probe_chip", 3.0, 3.0, 1.0, 10.0, 0.0, BT, P["ic"], 0.05)
fam.chip_text("SOIL", 1.2, 0.0, -4.0, BT + 0.02)
kit.part_anchor("probe", -10.0, 0.0, 3.6)
kit.part_anchor("housing", 20.5, 0.0, 4.6)
kit.part_anchor("connector", 26.0, 2.54, 4.6)
kit.export()
