"""ESP32-DevKitM-1. Units: mm, Z up.
Board 25.40 x 43.81 mm, two rows of 17 pins at 2.54 mm pitch, rows 22.86 mm apart: exact (PCB layout PDF call-outs).
Pin order (top view, antenna at the top): left column pins 1-17 going down, right column pins 18-34 going up
(pin 18 at the bottom, pin 34 at the top), from the guide's pin layout image. Pin ids P1-P34 are the guide's numbers.
Approximate: the ESP32-MINI-1 module (12.4 x 13 mm, placed from the pin layout image), the micro-USB connector and
the BOOT and RST buttons. The antenna keep-out is not modelled."""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 43.81
XL, XR = -11.43, 11.43
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_teal"])
for no in range(1, 18):
    x, y = XL, 20.32 - (no - 1) * 2.54
    kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
    kit.pin_anchor(f"P{no}", x, y, BT + 0.6)
for no in range(18, 35):
    x, y = XR, -20.32 + (no - 18) * 2.54
    kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
    kit.pin_anchor(f"P{no}", x, y, BT + 0.6)
kit.box("module", 12.4, 13.0, 2.5, 0, 15.4, BT, P["steel"], 0.1)
kit.part_anchor("module", 0, 15.4, BT + 2.5)
kit.box("usb_port", 8.4, 6.0, 3.2, 0, -20.4, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -20.4, BT + 3.2)
kit.box("boot_btn", 3.2, 3.2, 1.6, -7.1, -18.1, BT, P["steel"], 0.2)
kit.part_anchor("boot", -7.1, -18.1, BT + 1.6)
kit.box("reset_btn", 3.2, 3.2, 1.6, 7.1, -18.1, BT, P["steel"], 0.2)
kit.part_anchor("reset", 7.1, -18.1, BT + 1.6)
kit.text("ESP32 DEVKITM-1", 1.2, 0, -2.0, BT + 0.02, P["silk"])
kit.export()
