"""Raspberry Pi 4 Model B. Units: mm, Z up.
Board 85 x 56 mm (3.0 mm corner radius), four 2.7 mm holes at x = -39 / +19 and y = +/-24.5 mm, and the 2 x 20 header
centred at x = -10 mm, y = +24.5 mm: exact, from the Raspberry Pi mechanical drawing (raspberry-pi-4-mechanical-drawing.pdf).
Chip and connector bodies: placed at the drawing's positions with the drawing's envelope sizes; they are approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 85.0, 56.0
HX, HY = -10.0, 24.5
fam.board(W, H, BT, (0.02, 0.3, 0.1), [(-39.0, 24.5), (19.0, 24.5), (-39.0, -24.5), (19.0, -24.5)], hole_r=1.35)
kit.box("header_body", 50.8, 5.08, 2.5, HX, HY, BT, P["plastic"], 0.2)
for n in range(1, 41):
    col = (n - 1) // 2
    inner = (n % 2 == 1)
    x = HX - 24.13 + col * 2.54
    y = HY - 1.27 if inner else HY + 1.27
    kit.box("pin", 0.64, 0.64, 8.5, x, y, BT, P["gold"], 0.06)
    kit.pin_anchor(f"P{n}", x, y, BT + 8.5)

kit.box("soc", 11.5, 15.0, 1.6, 2.45, 4.2, BT, P["ic"], 0.1)
kit.part_anchor("soc", 2.45, 4.2, BT + 1.6)
kit.box("ram", 15.0, 15.0, 2.4, -13.2, 4.2, BT, P["ic"], 0.1)
kit.part_anchor("ram", -13.2, 4.2, BT + 2.4)
kit.box("usb_c_power", 21.3, 15.6, 13.5, 34.75, 17.7, BT, P["steel"], 0.2)
kit.part_anchor("power", 34.75, 17.7, BT + 13.5)
kit.box("hdmi_0", 17.3, 13.2, 16.0, 36.7, -1.1, BT, P["steel"], 0.2)
kit.box("hdmi_1", 17.3, 13.2, 16.0, 36.7, -19.1, BT, P["steel"], 0.2)
kit.part_anchor("hdmi", 36.7, -1.1, BT + 16.0)
kit.box("usb_a_1", 6.4, 7.5, 16.0, -16.4, -25.4, BT, P["steel"], 0.2)
kit.box("usb_a_2", 6.2, 7.5, 16.0, -2.9, -25.4, BT, P["steel"], 0.2)
kit.part_anchor("usb", -9.6, -25.4, BT + 16.0)
kit.box("ethernet", 8.6, 7.3, 3.2, -31.1, -25.3, BT, P["steel"], 0.2)
kit.part_anchor("ethernet", -31.1, -25.3, BT + 3.2)
kit.box("camera_connector", 3.3, 19.2, 5.5, -39.3, 1.65, BT, P["plastic"], 0.1)
kit.part_anchor("camera", -39.3, 1.65, BT + 5.5)
kit.box("display_connector", 4.0, 22.5, 5.5, 4.8, -16.8, BT, P["plastic"], 0.1)
kit.part_anchor("display", 4.8, -16.8, BT + 5.5)

kit.export()
