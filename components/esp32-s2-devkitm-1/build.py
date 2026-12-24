"""ESP32-S2-DevKitM-1. Units: mm, Z up.
Board 25.40 x 54.00 mm, 21 header pins on each side at 2.54 mm pitch, the two rows 22.86 mm apart: exact, from the
ESP32-S2-DevKitM-1 dimension drawing (dl.espressif.com, V1 Dimensions PDF). Pin order: top view, 3V3 at the top of the
left row (J1) and GND at its bottom, GND at the top of the right row (J3) and RST second. Approximate: the module body,
the USB connector, the two buttons, placed from the same drawing."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 54.00
fam.board(W, H, BT, (0.02, 0.3, 0.1), [])
XL, XR = -22.86 / 2, 22.86 / 2
YTOP = 25.40
for side, x0, rows in (("J1", XL, 21), ("J3", XR, 21)):
    for i in range(rows):
        y = YTOP - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x0, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x0, y, BT + 0.6)
kit.box("module", 15.4, 15.1, 2.4, 0, 19.45, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 19.45, BT + 2.4)
kit.box("usb_port", 9.0, 7.0, 3.2, 0, -23.7, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -23.7, BT + 3.2)
kit.box("boot_btn", 3.2, 3.2, 1.6, -7.0, -23.5, BT, P["steel"], 0.2)
kit.part_anchor("boot", -7.0, -23.5, BT + 1.6)
kit.box("reset_btn", 3.2, 3.2, 1.6, 6.9, -23.5, BT, P["steel"], 0.2)
kit.part_anchor("reset", 6.9, -23.5, BT + 1.6)
kit.text("S2 DEVKITM-1", 1.4, 0, -4.0, BT + 0.02, P["silk"])
kit.export()
