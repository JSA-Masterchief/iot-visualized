"""ESP32-C3-DevKitM-1. Units: mm, Z up.
Board 25.4 x 38.91 mm and the 2.54 mm pin pitch with the two pin rows 22.86 mm apart: exact, from the Espressif
dimension drawing (DIMENSION_ESP32-C3-DEVKITM-1_V1_20200915AA.pdf). Pad heights along each row, the module, the connectors and the small parts are
approximate, placed from the drawing and the board photos."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.4, 38.91
fam.board(W, H, BT, (0.02, 0.3, 0.1), [])
XL, XR = -22.86 / 2, 22.86 / 2
YTOP = 17.4
ROWS_L = 15
ROWS_R = 15
for side, x0, n in (("J1", XL, ROWS_L), ("J3", XR, ROWS_R)):
    for i in range(n):
        y = YTOP - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x0, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x0, y, BT + 0.6)

kit.box("module", 13.2, 16.6, 2.4, 0, 10.5, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 10.5, BT + 2.4)
kit.box("ldo", 4.0, 3.0, 1.6, -3.5, -2.0, BT, P["ic"], 0.05)
kit.part_anchor("ldo", -3.5, -2.0, BT + 1.6)
kit.box("rgb_led", 1.6, 1.6, 0.8, 4.5, -4.5, BT, P["white"], 0.1)
kit.part_anchor("rgb", 4.5, -4.5, BT + 0.8)
kit.box("usb_micro", 7.5, 5.0, 3.0, 0, -17.5, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -17.5, BT + 3.0)
kit.box("boot_btn", 3.2, 3.2, 1.6, -4.6, -12.5, BT, P["steel"], 0.2)
kit.part_anchor("boot", -4.6, -12.5, BT + 1.6)
kit.box("reset_btn", 3.2, 3.2, 1.6, 4.6, -12.5, BT, P["steel"], 0.2)
kit.part_anchor("reset", 4.6, -12.5, BT + 1.6)

kit.export()
