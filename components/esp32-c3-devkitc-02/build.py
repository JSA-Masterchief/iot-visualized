"""ESP32-C3-DevKitC-02. Units: mm, Z up.
Board 25.40 x 38.91 mm, two rows of 15 pins at 2.54 mm pitch, rows 22.86 mm apart: exact (dimension drawing).
J1 (left column, pin 1 at the top) and J3 (right column, pin 1 at the top) from the guide's Header Block tables.
Approximate: the ESP32-C3-WROOM-02 module (17.6 x 13.3 mm, placed from the dimension drawing), the micro-USB connector
and the BOOT and RST buttons (positions read off the drawing). The RGB LED and the other chips are not modelled."""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 38.91
XL, XR = -11.43, 11.43
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_teal"])
for side, x in (("J1", XL), ("J3", XR)):
    for i in range(15):
        y = 17.78 - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x, y, BT + 0.6)
kit.box("module", 17.6, 13.3, 3.0, 0, 12.2, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 12.2, BT + 3.0)
kit.box("usb_port", 7.4, 7.2, 3.2, 0, -16.6, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -16.6, BT + 3.2)
kit.box("boot_btn", 3.3, 5.0, 1.6, -7.6, -16.5, BT, P["steel"], 0.2)
kit.part_anchor("boot", -7.6, -16.5, BT + 1.6)
kit.box("reset_btn", 3.3, 5.0, 1.6, 7.7, -16.5, BT, P["steel"], 0.2)
kit.part_anchor("reset", 7.7, -16.5, BT + 1.6)
kit.text("ESP32-C3", 1.2, 0, 3.0, BT + 0.02, P["silk"])
kit.export()
