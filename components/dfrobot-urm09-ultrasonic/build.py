"""DFRobot Gravity URM09 analog ultrasonic sensor (SEN0307). Units: mm. Z up, board bottom at z=0, transducers up.
Board 47 x 22 mm from the wiki (1.85 x 0.87 in). The three-pin header is placed by eye on the front edge.
The two transducers are simplified cylinders placed by eye; the wiki gives no transducer size."""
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
fam.board(47.0, 22.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
_ph_row(['GND', 'VCC', 'A'], -2.54, -8.0, BT, direction='x', label_side=-1, label_text={'GND': '-', 'VCC': '+', 'A': 'A'})
kit.cyl("transducer_a", 6.5, 8.0, -11.0, 2.0, BT, P["steel"], 32)
kit.cyl("transducer_b", 6.5, 8.0, 11.0, 2.0, BT, P["steel"], 32)
kit.cyl("transducer_ring_a", 7.0, 0.8, -11.0, 2.0, BT, P["plastic"], 32)
kit.cyl("transducer_ring_b", 7.0, 0.8, 11.0, 2.0, BT, P["plastic"], 32)
fam.chip_text("URM09", 1.4, 0, 6.0, BT + 0.01)
kit.part_anchor("transducers", 0.0, 2.0, 9.6)
kit.part_anchor("connector", 0.0, -8.0, 4.6)
kit.export()
