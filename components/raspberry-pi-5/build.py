"""Raspberry Pi 5. Units: mm, Z up.
Board 85 x 56 mm (3.0 mm corner radius), four 2.7 mm holes at x = -39 / +19 and y = +/-24.5 mm, and the 2 x 20 header
centred at x = -10 mm, y = +24.5 mm: exact, from the Raspberry Pi mechanical drawing (raspberry-pi-5-mechanical-drawing.pdf).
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

kit.box("soc", 11.9, 12.2, 1.8, 15.5, 7.7, BT, P["ic"], 0.1)
kit.part_anchor("soc", 15.5, 7.7, BT + 1.8)
kit.box("rp1", 14.6, 10.3, 1.6, -10.2, 11.7, BT, P["ic"], 0.1)
kit.part_anchor("rp1", -10.2, 11.7, BT + 1.6)
kit.box("ram", 15.5, 16.8, 2.4, -10.2, -5.2, BT, P["ic"], 0.1)
kit.part_anchor("ram", -10.2, -5.2, BT + 2.4)
kit.box("usb_upper", 17.3, 12.7, 16.0, 37.2, 19.7, BT, P["steel"], 0.2)
kit.box("usb_lower", 17.3, 14.9, 16.0, 37.2, 2.3, BT, P["steel"], 0.2)
kit.part_anchor("usb_upper", 37.2, 19.7, BT + 16.0)
kit.part_anchor("usb_lower", 37.2, 2.3, BT + 16.0)
kit.box("ethernet", 17.1, 16.6, 13.3, 32.6, -17.8, BT, P["steel"], 0.2)
kit.part_anchor("ethernet", 32.6, -17.8, BT + 13.3)
kit.box("usb_c_power", 8.7, 8.4, 3.0, -31.7, -25.1, BT, P["steel"], 0.3)
kit.part_anchor("power", -31.7, -25.1, BT + 3.0)
kit.box("hdmi_0", 7.1, 8.1, 3.4, -16.4, -25.0, BT, P["steel"], 0.2)
kit.box("hdmi_1", 6.8, 8.1, 3.4, -3.3, -25.0, BT, P["steel"], 0.2)
kit.part_anchor("hdmi_0", -16.4, -25.0, BT + 3.4)
kit.part_anchor("hdmi_1", -3.3, -25.0, BT + 3.4)
kit.box("mipi_connector", 4.3, 10.8, 3.0, -40.3, 3.0, BT, P["plastic"], 0.1)
kit.part_anchor("mipi", -40.3, 3.0, BT + 3.0)
kit.box("fan_header", 2.6, 5.0, 3.0, 24.5, 21.0, BT, P["plastic"], 0.1)
kit.part_anchor("fan", 24.5, 21.0, BT + 3.0)

kit.export()
