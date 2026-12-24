"""Raspberry Pi Zero 2 W. Units: mm. 65 x 30 mm board, holes 3.5 mm from each edge, 40-pin header centred
32.5 mm from the left edge with its centre line 3.5 mm from the top, connectors at 12.4, 41.4 and 54 mm along
the bottom edge (Raspberry Pi mechanical drawing). Chip shapes approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.0
W, H = 65.0, 30.0
fam.board(W, H, BT, (0.02, 0.3, 0.1), [(-W / 2 + 3.5, H / 2 - 3.5), (W / 2 - 3.5, H / 2 - 3.5), (-W / 2 + 3.5, -H / 2 + 3.5), (W / 2 - 3.5, -H / 2 + 3.5)], hole_r=1.375)
X0 = -W / 2 + 32.5 - 9.5 * 2.54
YC = H / 2 - 3.5
for n in range(1, 41):
    col = (n - 1) // 2
    inner = (n % 2 == 1)
    x = X0 + col * 2.54
    y = YC - 1.27 if inner else YC + 1.27
    kit.cyl("pad", 0.8, 0.04, x, y, BT, P["gold"], 20)
    kit.drill  # header holes are unpopulated on the Zero 2 W
    ly = y - 4.0 - (3.0 if col % 2 else 0) if inner else y + 3.0 + (3.0 if col % 2 else 0)
    kit.pin_anchor(f"P{n}", x, ly, BT + 0.6)
kit.box("rp3a0", 14.0, 14.0, 1.3, -6.0, -1.0, BT, P["ic"], 0.1)
kit.text("RP3A0", 1.6, -6.0, -1.0, BT + 1.32, P["silk"])
kit.part_anchor("soc", -6.0, -1.0, BT + 2.2)
kit.box("wifi_can", 9.0, 9.0, 1.3, 11.0, -1.0, BT, P["steel"], 0.1)
kit.part_anchor("wifi", 11.0, -1.0, BT + 2.2)
kit.box("sd_slot", 12.0, 11.5, 1.4, -W / 2 + 6.0, -1.0, BT, P["steel"], 0.1)
kit.part_anchor("sd", -W / 2 + 6.0, -1.0, BT + 2.4)
for nm, x, w in (("hdmi", 12.4, 11.2), ("usb", 41.4, 8.0), ("power", 54.0, 8.0)):
    kit.box(nm, w, 6.0, 3.0, -W / 2 + x, -H / 2 + 2.6, BT, P["steel"], 0.3)
    kit.part_anchor(nm, -W / 2 + x, -H / 2 + 2.6, BT + 4.0)
kit.box("camera_conn", 3.0, 17.0, 1.5, W / 2 - 2.0, -1.0, BT, P["plastic"], 0.1)
kit.text("Raspberry Pi Zero 2 W", 1.5, -14.0, 7.6, BT + 0.02, P["silk"])
kit.export()
