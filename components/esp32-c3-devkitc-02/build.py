"""ESP32-C3-DevKitC-02. Units: mm, Z up.
Board 25.40 x 38.91 mm, two rows of 15 pins at 2.54 mm pitch, rows 22.86 mm apart: exact (dimension drawing).
J1 (left column, pin 1 at the top) and J3 (right column, pin 1 at the top) from the guide's Header Block tables.
Approximate: the ESP32-C3-WROOM-02 module (17.6 x 13.3 mm, placed from the dimension drawing), the micro-USB connector
and the BOOT and RST buttons (positions read off the drawing). The RGB LED and the other chips are not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
W, H = 25.40, 38.91
XL, XR = -11.43, 11.43
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb"])
for side, x in (("J1", XL), ("J3", XR)):
    for i in range(15):
        y = 17.78 - i * 2.54
        kit.cyl("pad", 0.85, 0.04, x, y, BT, P["gold"], 20)
        kit.pin_anchor(f"{side}_{i + 1}", x, y, BT + 0.6)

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


rf_module(0, H / 2 + 5.75, 18.0, 20.0, 5.7, 3.2, "ESP32-C3-WROOM-02")
sot223(-2.2, 0.9)
qfn5(-2.5, -6.4)
kit.box("rgb_led", 2.0, 2.0, 0.8, 6.5, 3.1, BT, P["white"], 0.1)
usb_micro(0, -H / 2 - 0.9)
tact("boot_btn", -8.0, -16.6); tact("reset_btn", 7.5, -16.6)

kit.export()
