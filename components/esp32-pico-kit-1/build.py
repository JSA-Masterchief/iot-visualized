"""ESP32-PICO-KIT-1. Units: mm, Z up.
Board 20.30 x 47.00 mm (PCB layout drawing). Two rows of 18 pins at 2.54 mm pitch: exact pitch. The row spacing of about
17.9 mm is approximate, read off the pin layout image (no figure is stated in the sources). Pin order (top view, USB at the
bottom): the left column is header J3 (pin 1 at the top), the right column is header J2 (pin 1 at the top), from the guide's
tables and pin layout image. Approximate: the ESP32-PICO-V3 module (7 x 7 mm, placed from the image), the micro-USB
connector, the USB-to-UART bridge and the EN and BOOT buttons."""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = 20.30, 47.00
XL, XR = -8.95, 8.95
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_teal"])
for side, x in (("J3", XL), ("J2", XR)):
    for i in range(18):
        y = 21.59 - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x, y, BT + 0.6)
kit.box("module", 7.0, 7.0, 2.2, 1.5, 11.0, BT, P["ic"], 0.1)
kit.part_anchor("module", 1.5, 11.0, BT + 2.2)
kit.box("bridge", 5.5, 5.5, 1.0, 0.5, -8.8, BT, P["ic"], 0.1)
kit.part_anchor("bridge", 0.5, -8.8, BT + 1.0)
kit.box("usb_port", 8.0, 6.0, 3.2, 0, -21.5, BT, P["steel"], 0.3)
kit.part_anchor("usb", 0, -21.5, BT + 3.2)
kit.box("en_btn", 3.5, 3.5, 1.6, -5.3, 2.3, BT, P["steel"], 0.2)
kit.part_anchor("en", -5.3, 2.3, BT + 1.6)
kit.box("boot_btn", 3.5, 3.5, 1.6, -5.3, -5.7, BT, P["steel"], 0.2)
kit.part_anchor("boot", -5.3, -5.7, BT + 1.6)
kit.text("PICO-KIT", 1.1, 0, 15.0, BT + 0.02, P["silk"], 1.5708)
kit.export()
