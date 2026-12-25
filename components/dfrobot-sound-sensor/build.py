"""DFRobot Gravity analog sound level sensor (SEN0232). Units: mm. Z up, board bottom at z=0, microphone facing up.
Module size 60 x 43 mm from the wiki. The three-pin header is placed by eye on the bottom edge. The microphone is a
cylinder placed by eye; the wiki gives no size or drawing for it."""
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
fam.board(60.0, 43.0, BT, (0.02, 0.02, 0.025), holes=[], hole_r=1.6)
_ph_row(['A', 'VCC', 'GND'], -2.54, -18.5, BT, direction='x', label_side=-1, label_text={'A': 'A', 'VCC': '+', 'GND': '-'})
kit.cyl("microphone", 5.0, 4.0, 0.0, 6.0, BT, kit.mat("mic_cap", (0.55, 0.55, 0.58), 1, .35), 32)
kit.cyl("mic_mesh", 4.2, 0.2, 0.0, 6.0, BT + 4.0, P["mesh"], 32)
kit.box("amp_chip", 4.0, 4.0, 1.0, -15.0, -4.0, BT, P["ic"], 0.05)
fam.chip_text("SOUND", 1.3, 0.0, -10.0, BT + 0.02)
kit.part_anchor("microphone", 0.0, 6.0, 5.6)
kit.part_anchor("connector", -2.54, -18.5, 4.6)
kit.export()
