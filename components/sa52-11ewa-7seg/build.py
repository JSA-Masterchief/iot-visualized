"""Kingbright SA52-11EWA 13.2 mm (0.52 in) single-digit 7-segment display, common anode, high efficiency red,
white diffused. Units: mm. Body 12.4 x 17.5 x 7.0 mm, two rows of five pins at 2.54 mm, rows 15.24 mm apart, from the
Kingbright package drawing. Pin map: top row 10 to 6 (left to right), bottom row 1 to 5. Segment shapes are approximate."""
import kit
kit.start()
P = kit.palette()
W_, H_, D_ = 12.4, 17.5, 7.0
kit.box("body", W_, H_, D_, 0, 0, 0, P["plastic"], 0.1)
seg_on = kit.glass("seg_red", (1.0, 0.08, 0.05), 0.95)
seg_off = kit.mat("seg_off", (0.16, 0.15, 0.14), 0, .6)
lit = set("abcdef")                      # shows a 0
segs = {"a": (0.8, 7.0, 6.0, 1.2), "g": (0.0, 0.0, 6.0, 1.2), "d": (-0.8, -7.0, 6.0, 1.2),
        "f": (-3.3, 3.6, 1.2, 6.0), "b": (4.2, 3.6, 1.2, 6.0), "e": (-4.2, -3.6, 1.2, 6.0), "c": (3.3, -3.6, 1.2, 6.0)}
for s, (x, y, w, h) in segs.items():
    o = kit.box(f"seg_{s}", w, h, 0.1, x, y, D_, seg_on if s in lit else seg_off)
    o.rotation_euler[2] = 0.17 if w < h else 0.0
kit.cyl("seg_dp", 0.75, 0.1, 5.0, -7.4, D_, seg_off, 24)
kit.part_anchor("segments", 0, 0, D_ + 1.5)
kit.part_anchor("dp", 5.0, -7.4, D_ + 1.2)
top = ["G", "F", "COM_8", "A", "B"]     # pins 10..6, left to right
bot = ["E", "D", "COM_3", "C", "DP"]    # pins 1..5, left to right
for row, names, y in ((0, bot, -7.62), (1, top, 7.62)):
    for i, nm in enumerate(names):
        x = -5.08 + i * 2.54
        kit.box(f"pin_{nm}", 0.5, 0.25, 6.0, x, y, -6.0, P["tin"])
        kit.pin_anchor(nm, x, y + (-1 if row == 0 else 1) * (2.5 if i % 2 == 0 else 5.5), -6.5)
kit.export()
