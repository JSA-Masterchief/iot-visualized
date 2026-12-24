"""Raspberry Pi 3 Model B+. Units: mm, Z up.
Board 85 x 56 mm with 3 mm corners, four 2.7 mm holes at x = -39 / +19 and y = +/-24.5 mm (3.5 mm from the edges, 58 x 49 mm
spacing), and the 2 x 20 header centred at x = -10 mm, y = +24.5 mm: exact, from the Raspberry Pi 3 Model B+ mechanical
drawing (raspberry-pi-3-b-plus-mechanical-drawing.pdf). The connector and chip positions come from the same drawing; their
heights are the drawing's Z heights. Approximate: the sizes of the chips and the Wi-Fi can, read from the drawing by eye.
The micro-USB power input and the HDMI port are not drawn in the mechanical drawing, so they are not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 85.0, 56.0
HX, HY = -10.0, 24.5
fam.board(W, H, BT, (0.02, 0.3, 0.1), [(-39.0, 24.5), (19.0, 24.5), (-39.0, -24.5), (19.0, -24.5)], hole_r=1.35)
kit.box("header_body", 50.8, 5.08, 8.5, HX, HY, BT, P["plastic"], 0.2)
for n in range(1, 41):
    col = (n - 1) // 2
    inner = (n % 2 == 1)
    x = HX - 24.13 + col * 2.54
    y = HY - 1.27 if inner else HY + 1.27
    kit.box("pin", 0.64, 0.64, 8.5, x, y, BT, P["gold"], 0.06)
    kit.pin_anchor(f"P{n}", x, y, BT + 8.5)
kit.box("soc", 14.1, 14.3, 1.6, -15.3, 3.5, BT, P["ic"], 0.1)
kit.part_anchor("soc", -15.3, 3.5, BT + 1.6)
kit.box("lan", 10.6, 13.0, 1.2, -30.4, 14.7, BT, P["ic"], 0.1)
kit.part_anchor("lan", -30.4, 14.7, BT + 1.2)
kit.box("wifi_can", 14.3, 12.1, 6.5, -10.4, -23.5, BT, P["steel"], 0.2)
kit.part_anchor("wifi", -10.4, -23.5, BT + 6.5)
kit.box("usb_stack_top", 17.5, 13.3, 16.0, 36.0, 18.9, BT, P["steel"], 0.2)
kit.part_anchor("usb_top", 36.0, 18.9, BT + 16.0)
kit.box("usb_stack_mid", 17.5, 13.5, 16.0, 36.0, 1.1, BT, P["steel"], 0.2)
kit.part_anchor("usb_mid", 36.0, 1.1, BT + 16.0)
kit.box("ethernet", 21.0, 15.6, 13.5, 34.3, -17.9, BT, P["steel"], 0.2)
kit.part_anchor("ethernet", 34.3, -17.9, BT + 13.5)
kit.box("sd_slot", 7.6, 5.8, 1.5, -31.9, -26.1, BT, P["steel"], 0.2)
kit.part_anchor("sd", -31.9, -26.1, BT + 1.5)
kit.box("av_jack", 6.4, 6.0, 6.0, 10.9, -26.0, BT, P["steel"], 0.2)
kit.part_anchor("av", 10.9, -26.0, BT + 6.0)
kit.box("display_connector", 3.0, 22.5, 5.5, 2.8, -16.8, BT, P["plastic"], 0.1)
kit.part_anchor("display", 2.8, -16.8, BT + 5.5)
kit.box("camera_connector", 5.0, 22.5, 5.5, -39.2, 0.0, BT, P["plastic"], 0.1)
kit.part_anchor("camera", -39.2, 0.0, BT + 5.5)
kit.text("PI 3 B+", 2.4, 20.0, 12.0, BT + 0.02, P["silk"])
kit.export()
