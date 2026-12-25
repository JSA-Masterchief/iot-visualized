"""ESP32-DevKitM-1. Units: mm, Z up.
Board 25.40 x 43.81 mm, two rows of 17 pins at 2.54 mm pitch, rows 22.86 mm apart: exact (PCB layout PDF call-outs).
Pin order (top view, antenna at the top): left column pins 1-17 going down, right column pins 18-34 going up
(pin 18 at the bottom, pin 34 at the top), from the guide's pin layout image. Pin ids P1-P34 are the guide's numbers.
Approximate: the ESP32-MINI-1 module (12.4 x 13 mm, placed from the pin layout image), the micro-USB connector and
the BOOT and RST buttons. The antenna keep-out is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 43.81
XL, XR = -11.43, 11.43
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb"])
for no in range(1, 18):
    x, y = XL, 20.32 - (no - 1) * 2.54
    kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
    kit.pin_anchor(f"P{no}", x, y, BT + 0.6)
for no in range(18, 35):
    x, y = XR, -20.32 + (no - 18) * 2.54
    kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
    kit.pin_anchor(f"P{no}", x, y, BT + 0.6)

# ---- helpers (drawing-based placement; heights are typical values, not from the drawings)
modp = kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5)


def rf_module(cx, top, W, L, ant, th, label, name="module"):
    """Module with its PCB antenna end at y = top (past the board edge). PCB 0.8 mm, shield over L - ant."""
    cy = top - L / 2
    kit.box("module_pcb", W, L, 0.8, cx, cy, BT, modp)
    sl = L - ant
    scy = top - ant - sl / 2
    kit.box("rf_shield", W - 0.4, sl, th - 0.8, cx, scy, BT + 0.8, P["steel"], 0.2)
    fam.chip_text(label, 1.1, cx, scy, BT + th + 0.01, 1.5708)
    ay = top - ant / 2
    n = 5
    pts = [(cx - (W - 4) / 2, ay - 0.9)]
    for k in range(n):
        x0 = cx - (W - 4) / 2 + k * (W - 4) / n
        pts += [(x0, ay + 0.9), (x0 + (W - 4) / n / 2, ay + 0.9), (x0 + (W - 4) / n / 2, ay - 0.9), (x0 + (W - 4) / n, ay - 0.9)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if abs(x1 - x0) > 0.01:
            kit.box("antenna", abs(x1 - x0) + 0.35, 0.35, 0.03, (x0 + x1) / 2, y0, BT + 0.8, P["gold"])
        else:
            kit.box("antenna", 0.35, abs(y1 - y0) + 0.35, 0.03, x0, (y0 + y1) / 2, BT + 0.8, P["gold"])
    kit.part_anchor(name, cx, scy, BT + th + 0.8)


def tact(name, x, y, w=4.0, d=4.6, h=1.6):
    kit.box(name, w, d, h, x, y, BT, P["steel"], 0.15)
    kit.cyl(name + "_cap", 1.0, 0.5, x, y, BT + h, P["ic"], 20)
    kit.part_anchor(name.replace("_btn", ""), x, y, BT + h + 1.0)


def usb_micro(x, front, name="usb"):
    kit.box("usb_micro", 8.0, 5.7, 2.8, x, front + 2.85, BT, P["steel"], 0.2)
    kit.box("usb_micro_mouth", 6.0, 0.3, 1.5, x, front + 0.1, BT + 0.6, P["ic"])
    kit.part_anchor(name, x, front + 2.85, BT + 3.6)


def usb_c(x, front, name):
    kit.box("usb_c_" + name, 9.0, 7.3, 3.2, x, front + 3.65, BT, P["steel"], 0.5)
    kit.box("usb_c_mouth", 7.0, 0.3, 1.6, x, front + 0.1, BT + 0.8, P["ic"])
    kit.part_anchor(name, x, front + 3.65, BT + 4.0)


def sot223(x, y):
    kit.box("ldo", 3.5, 6.5, 1.6, x, y, BT, P["ic"], 0.1)
    kit.box("ldo_tab", 3.0, 3.0, 0.3, x + 3.0, y, BT, P["tin"])


def qfn5(x, y, name="uart_bridge"):
    kit.box(name, 5.0, 5.0, 0.9, x, y, BT, P["ic"], 0.05)
    for k in range(7):
        for s in (-1, 1):
            o = -1.8 + k * 0.6
            kit.box("qfn_pad", 0.3, 0.6, 0.05, x + o, y + s * 2.7, BT, P["tin"])
            kit.box("qfn_pad", 0.6, 0.3, 0.05, x + s * 2.7, y + o, BT, P["tin"])


def rgb(x, y, name="rgb"):
    kit.box("rgb_led", 2.0, 2.0, 0.8, x, y, BT, P["white"], 0.1)
    kit.part_anchor(name, x, y, BT + 1.6)


rf_module(0, H / 2 + 5.4, 13.2, 16.6, 4.1, 2.4, "ESP32-MINI-1")
usb_micro(0, -H / 2 - 0.7)
tact("boot_btn", -7.1, -18.1); tact("reset_btn", 7.1, -18.1)
kit.text("ESP32 DEVKITM-1", 1.2, 0, -2.0, BT + 0.02, P["silk"])

kit.export()
